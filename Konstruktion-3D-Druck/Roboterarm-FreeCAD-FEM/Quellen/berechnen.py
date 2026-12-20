"""Lineare statische FEM. Python 3 mit NumPy und SciPy.
Start: python berechnen.py --ausgabe Ergebnisse
Einheiten mm, N, MPa. Die Rechnung ist von FreeCAD und CalculiX unabhängig.
"""
import os
for lib in ["OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"]:
    os.environ[lib]="1"
import argparse
import csv
import json
from itertools import product
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

L, BREITE, E, NU, KRAFT = 100., 20., 2000., .35, 2.
# Eckknoten und Kantenmitten nach der Nummerierung des C3D20-Elements.
CORNERS=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
                  [-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],float)
EDGES=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
REF=np.vstack([CORNERS,[(CORNERS[i]+CORNERS[j])/2 for i,j in EDGES]])


def balken(h,n=10):
    """Euler-Bernoulli, zwei Freiheitsgrade je Knoten. Auslenkung nach unten positiv."""
    a=L/n
    I=BREITE*h**3/12
    ke=E*I/a**3*np.array([[12,6*a,-12,6*a],[6*a,4*a*a,-6*a,2*a*a],
                          [-12,-6*a,12,-6*a],[6*a,2*a*a,-6*a,4*a*a]])
    K=np.zeros((2*n+2,2*n+2))
    for j in range(0,n*2,2):
        K[j:j+4,j:j+4]+=ke
    P=np.zeros(2*n+2)
    P[-2]=KRAFT
    u=np.zeros_like(P)
    u[2:]=np.linalg.solve(K[2:,2:],P[2:])
    R=K@u-P
    x=np.linspace(0,L,n+1)
    assert np.allclose(u[::2],KRAFT*x**2*(3*L-x)/(6*E*I))
    assert np.allclose(R[:2],[-KRAFT,-KRAFT*L])
    return np.column_stack((x,-u[::2],-u[1::2],KRAFT*(L-x),KRAFT*(L-x)*h/(2*I)))


def netz(h,n,nz,loch):
    """Strukturiertes Netz, um die beiden Bohrungen jeweils vier Ringsegmente."""
    xyz=[]; keys={}; connect=[]
    def add(x,y,z):
        pt=tuple(round(float(q),10) for q in (x,y,z))
        if pt not in keys:
            keys[pt]=len(xyz)
            xyz.append(pt)
        return keys[pt]
    def sweep(xy):
        for k in range(nz):
            connect.append([add(x,y,(k+(z+1)/2)*h/nz) for (x,y),z in zip(xy,REF[:,2])])
    a=20/n
    for i,j in product(range(n if loch else 0,4*n if loch else 5*n),range(n)):
        sweep([((i+(u+1)/2)*a,(j+(v+1)/2)*a) for u,v in REF[:,:2]])
    if loch:
        # Geometrisch abgestufte Radien für feinere Bohrungsränder.
        nr=n//2+1
        for xc,side,i,j in product((10.,90.),range(4),range(nr),range(n)):
            xy=[]
            for u,v in REF[:,:2]:
                t=(i+(u+1)*.5)/nr
                t=(np.exp(t*1.35)-1)/np.expm1(1.35)
                x,y=10.,10.*(2*(j+(v+1)*.5)/n-1)
                for _ in range(side):
                    x,y=-y,x
                factor=t+(1-t)*1.7/np.hypot(x,y)
                xy.append((xc+factor*x,10.+factor*y))
            sweep(xy)
    return np.array(xyz),np.array(connect,dtype=np.int32)


def dshape(p):
    """Ableitungen der 20 quadratischen Serendipity-Formfunktionen."""
    out=np.empty((3,20))
    for j,q in enumerate(REF):
        m=1+p*q
        for a in range(3):
            b,c=(a+1)%3,(a+2)%3
            if j<8:
                out[a,j]=q[a]*m[b]*m[c]*(p@q-2+m[a])/8
            elif q[a]==0:
                out[a,j]=-p[a]*m[b]*m[c]/2
            else:
                r=b if q[b]==0 else c
                s=c if r==b else b
                out[a,j]=q[a]*(1-p[r]**2)*m[s]/4
    assert np.allclose(out.sum(axis=1),0)
    assert np.allclose(out@REF,np.eye(3))
    return out


def bmatrix(points,dn):
    # J: natürliche Koordinaten in den Zeilen, physikalische in den Spalten.
    J=dn@points
    det=np.linalg.det(J)
    assert np.min(det)>0
    gx,gy,gz=np.moveaxis(np.linalg.inv(J)@dn,1,0)
    B=np.zeros((len(points),6,60))
    B[:,0,::3]=gx
    B[:,1,1::3]=gy
    B[:,2,2::3]=gz
    B[:,3,::3]=gy; B[:,3,1::3]=gx
    B[:,4,1::3]=gz; B[:,4,2::3]=gy
    B[:,5,::3]=gz; B[:,5,2::3]=gx
    return B,det


def elastizitaet():
    mu=E/(2*(1+NU))
    lam=2*mu*NU/(1-2*NU)
    D=np.eye(6)*mu
    D[:3,:3]=np.eye(3)*2*mu+lam
    return D


def last(X,T,h):
    # Konsistente Knotenkräfte einer konstanten Schubtraktion auf x = 100.
    # Für die quadratische Achtknotenfläche gelten -1/12 und +1/3.
    P=np.zeros_like(X)
    for row in T:
        end=np.flatnonzero(X[row,0]==L)
        if len(end)==8:
            f=row[end]
            area=np.ptp(X[f,1])*np.ptp(X[f,2])
            P[f,2]-=KRAFT*area/(BREITE*h)*np.where(end<8,-1/12,1/3)
    assert np.allclose(P.sum(axis=0),[0,0,-KRAFT])
    assert np.allclose(np.cross(X-[0,10,h/2],P).sum(axis=0),[0,KRAFT*L,0])
    return P


def analyse(h,n,nz,loch):
    X,T=netz(h,n,nz,loch)
    el=X[T]
    dofs=(3*T[:,:,None]+np.arange(3,dtype=np.int32)).reshape(-1,60)
    # Gleich geformte Elemente nur einmal integrieren.
    _,sel,inv=np.unique((el-el[:,:1]).round(8).reshape(len(el),-1),
                        axis=0,return_index=True,return_inverse=True)
    unique=el[sel]; D=elastizitaet()
    Ke=np.zeros((len(unique),60,60))
    g,w=np.polynomial.legendre.leggauss(3)
    volume=0.
    for idx in product(range(3),repeat=3):
        q=list(idx)
        B,det=bmatrix(unique,dshape(g[q]))
        fac=det*w[q].prod()
        Ke+=(B.swapaxes(1,2)@(D@B))*fac[:,None,None]
        volume+=fac[inv].sum()
    ideal=(L*BREITE-(2*np.pi*1.7**2 if loch else 0))*h
    assert abs(volume/ideal-1)<1e-4
    m=X.size
    K=coo_matrix((Ke[inv].ravel(),(np.repeat(dofs,60,axis=1).ravel(),
                  np.tile(dofs,(1,60)).ravel())),shape=(m,m)).tocsr()
    P=last(X,T,h)
    U=np.zeros(m)
    fixed=X[:,0]==0
    free=np.flatnonzero(np.repeat(~fixed,3))
    U[free]=spsolve(K[free,:][:,free].tocsc(),P.ravel()[free],permc_spec='MMD_AT_PLUS_A')
    res=(K@U-P.ravel()).reshape(-1,3)
    assert np.max(np.abs(res[~fixed]))<1e-7
    R=res[fixed].sum(0)
    M=np.cross(X[fixed]-[0,10,h/2],res[fixed]).sum(0)
    assert np.allclose(R,[0,0,KRAFT],atol=1e-7)
    assert np.allclose(M,[0,-L*KRAFT,0],atol=1e-6)
    # Spannungen aus den Ableitungen direkt an den Knoten, arithmetisch
    # über angrenzende Elemente gemittelt. Schubdehnungen als Tensorwerte.
    strain=np.zeros((len(X),6)); count=np.bincount(T.ravel())
    ue=U[dofs]
    for j,p in enumerate(REF):
        B,_=bmatrix(unique,dshape(p))
        np.add.at(strain,T[:,j],np.einsum('eij,ej->ei',B[inv],ue))
    strain/=count[:,None]
    S=strain@D.T
    strain[:,3:]/=2
    U=U.reshape(-1,3)
    vm=np.sqrt(.5*((S[:,0]-S[:,1])**2+(S[:,1]-S[:,2])**2+(S[:,2]-S[:,0])**2)+3*(S[:,3:]**2).sum(1))
    # Arbeitskonjugierte mittlere Verschiebung der Stirnfläche.
    avg=(U*P).sum()/KRAFT
    assert 0<avg<5.
    info=dict(h=h,bohrung=loch,n=n,nz=nz,knoten=len(X),elemente=len(T),volumen=float(volume),
              spitze_mm=float(avg),uz_max_mm=float(abs(U[:,2]).max()),vm_max_mpa=float(vm.max()),
              rz_N=float(R[2]),my_Nmm=float(M[1]),residuum_N=float(abs(res[~fixed]).max()))
    return dict(X=X,T=T,P=P,U=U,S=S,eps=strain,vm=vm),info


def inp(file,data):
    X,T,P=data['X'],data['T'],data['P']
    with file.open('w',encoding='ascii') as o:
        o.write('*HEADING\nRobot arm - mm, N, MPa - full integration\n*NODE\n')
        for i,(x,y,z) in enumerate(X,1):
            o.write(f'{i}, {x:.11g}, {y:.11g}, {z:.11g}\n')
        o.write('*ELEMENT, TYPE=C3D20, ELSET=ARM\n')
        for i,row in enumerate(T,1):
            o.write(','.join(map(str,[i,*(row[:15]+1)]))+',\n')
            o.write(','.join(map(str,row[15:]+1))+'\n')
        for name,ids in [('FIX',np.where(X[:,0]==0)[0]+1),('ENDLOAD',np.where(X[:,0]==L)[0]+1)]:
            o.write(f'*NSET,NSET={name}\n')
            for i in range(0,len(ids),12):o.write(','.join(map(str,ids[i:i+12]))+'\n')
        o.write(f'*MATERIAL,NAME=IDEAL\n*ELASTIC\n{E},{NU}\n*SOLID SECTION,ELSET=ARM,MATERIAL=IDEAL\n')
        o.write('*BOUNDARY\nFIX,1,3\n*STEP\n*STATIC\n*CLOAD\n')
        for j in np.nonzero(P[:,2])[0]:
            o.write(f'{j+1},3,{P[j,2]:.12g}\n')
        o.write('*NODE FILE\nU,RF\n*EL FILE\nS,E\n*NODE PRINT,NSET=ENDLOAD\nU\n*NODE PRINT,NSET=FIX,TOTALS=YES\nRF\n*END STEP\n')


def run(dest,holes):
    for h in (4,8):
        name=('B' if holes else 'V')+str(h)
        folder=dest/name
        folder.mkdir(exist_ok=True,parents=True)
        if not holes:
            arr=balken(h)
            np.savetxt(folder/'Balken-10.csv',arr,delimiter=';',fmt='%.10g',comments='',
                       header='x_mm;uz_mm;Neigung_rad;Biegemoment_Nmm;Biegespannung_MPa')
        records=[]
        for n,nz in [(4,1),(6,2),(8,3)]:
            data,stats=analyse(h,n,nz,holes)
            print(name,stats,flush=True)
            records.append(stats)
        (folder/'Netzstudie.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
        np.savez_compressed(folder/'Felder.npz',**data)
        inp(folder/(name+'.inp'),data)
        np.savetxt(folder/'Knoten.csv',np.column_stack([np.arange(1,len(data['X'])+1),data['X'],data['U'],data['S'],data['vm'],data['P'][:,2]]),
                   delimiter=';',fmt='%.10g',comments='',header='ID;x_mm;y_mm;z_mm;ux_mm;uy_mm;uz_mm;Sxx_MPa;Syy_MPa;Szz_MPa;Sxy_MPa;Syz_MPa;Sxz_MPa;vonMises_MPa;Fz_N')


if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--ausgabe',type=Path,default=Path('Ergebnisse'))
    opts=arg.parse_args()
    for bohrungen in [False,True]:
        run(opts.ausgabe,bohrungen)
