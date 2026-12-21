"""M5.3. Gleicher Bildausschnitt für den GitHub-Detektor und lokal laufendes Ollama.
Ohne --lokal wird nur die OpenCV-Spalte gefüllt. Bilder bleiben auf dem Rechner.
"""
import argparse, base64, csv, http.client, json, math, sys, time
from pathlib import Path
from dataclasses import replace
import cv2 as cv
from Bildvergleich import KLASSEN, LICHT

MODELL="qwen3-vl:8b-instruct"
AUFTRAG=("Welche Farbe hat der einzelne aufrecht stehende Halmakegel? Antworte mit genau einem Wort "
         "aus Rot, Gelb, Lila, Blau, Grün, Schwarz, Leer oder Unklar. Bei leerem Feld antworte Leer. "
         "Bei mehreren Kegeln oder Zweifeln antworte Unklar.")
def lade(pfad,flaeche):
    bild=cv.imread(str(pfad))
    if bild is None: raise ValueError(f"Bild fehlt oder unlesbar: {pfad}")
    if flaeche:
        x,y,b,h=flaeche
        if min(x,y)<0 or min(b,h)<1 or x+b>bild.shape[1] or y+h>bild.shape[0]:
            raise ValueError("Ausschnitt liegt außerhalb des Bildes.")
        bild=bild[y:y+h,x:x+b].copy()
    return bild

def lokal(bild,limit):
    ok,buffer=cv.imencode(".png",bild)
    if not ok: raise ValueError("PNG-Kodierung fehlgeschlagen.")
    body={"model":MODELL,"stream":False,"options":{"temperature":0},
          "messages":[{"role":"user","content":AUFTRAG,
          "images":[base64.b64encode(buffer).decode('ascii')]}]}
    con=http.client.HTTPConnection("127.0.0.1",11434,timeout=limit)
    try:
        con.request("POST","/api/chat",json.dumps(body),{"Content-Type":"application/json"})
        antwort=con.getresponse()
        if antwort.status!=200:raise RuntimeError(f"Ollama meldet HTTP {antwort.status}")
        wort=json.loads(antwort.read())["message"]["content"].strip()
        return wort if wort in KLASSEN else "Unklar"
    finally:
        con.close()

def auswerten(det,bild):
    det.reset()
    kandidaten=det.detect(bild)
    if not kandidaten:return "Leer"
    if len(kandidaten)!=1:return "Unklar"
    return kandidaten[0].color if kandidaten[0].color in KLASSEN else "Unklar"

def messen(call,limit):
    start=time.monotonic()
    try:
        klasse=call()
        grund=""
    except (OSError,ValueError,RuntimeError,KeyError,AttributeError,TypeError,http.client.HTTPException,cv.error) as e:
        klasse,grund="Unklar",type(e).__name__
    dt=time.monotonic()-start
    if dt>limit:klasse,grund="Unklar","Zeitlimit"
    return klasse,round(dt*1000,2),grund

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo",type=Path,default=Path(__file__).resolve().parent/"Referenz")
    p.add_argument("--liste",type=Path,required=True)
    p.add_argument("--bilder",type=Path,required=True)
    p.add_argument("--ausgabe",type=Path,required=True)
    p.add_argument("--hsv-config",type=Path,help="Optionale Kopie der Projekt-YAML mit vorab festgelegten Grenzwerten.")
    p.add_argument("--feld",nargs=4,type=int,metavar=("X","Y","BREITE","HOEHE"))
    p.add_argument("--lokal",action="store_true",help="Qwen für dieselben Pixel nur auf 127.0.0.1 verwenden.")
    p.add_argument("--warmup",type=Path)
    p.add_argument("--limit",type=float,default=120)
    a=p.parse_args()
    if not math.isfinite(a.limit) or a.limit<=0:p.error("Zeitlimit in Sekunden muss positiv sein.")
    if a.lokal and not a.warmup:p.error("Für den Modelltest ein unabhängiges Einstellbild per --warmup angeben.")
    sys.path.insert(0,str(a.repo.resolve()))
    from vision.peg_detector import PegDetector,PegDetectorConfig
    cfg=PegDetectorConfig.from_yaml(a.hsv_config or a.repo/'config/waveshare_4dof.yaml')
    det=PegDetector(replace(cfg,temporal_window=1,memory_enabled=False))
    with a.liste.open(encoding="utf-8-sig",newline="") as f:rows=list(csv.DictReader(f,delimiter=";"))
    if not rows:p.error("Liste enthält keine Bilder.")
    ids=set()
    form=None
    for row in rows:
        k=row['Bild_ID']
        if not k or Path(k).name!=k or k in ids or row['Licht'] not in LICHT or row['Referenz'] not in KLASSEN:
            p.error(f"ID, Lichtlage oder Referenz fehlen oder sind ungültig bei {k}.")
        datei=a.bilder/(k+".png")
        if a.warmup and a.warmup.resolve()==datei.resolve():p.error("Einstellbild gehört zum Prüfsatz.")
        if not datei.is_file():p.error(f"{datei} fehlt.")
        ids.add(k)
    if a.warmup:
        bild=lade(a.warmup,a.feld)
        auswerten(det,bild)
        if a.lokal:
            ergebnis,ms,grund=messen(lambda:lokal(bild,a.limit),a.limit)
            if grund:p.error(f"Aufwärmaufruf fehlgeschlagen ({grund}). Kein Prüflauf.")
            print("Aufwärmaufruf",ms,"ms",ergebnis)
    with a.ausgabe.open("x",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames="Bild_ID Licht Referenz OpenCV KI OpenCV_ms KI_ms Notiz".split(),delimiter=";")
        writer.writeheader()
        for row in rows:
            k=row["Bild_ID"]
            bild=lade(a.bilder/(k+".png"),a.feld)
            if form is None:form=bild.shape
            if form!=bild.shape:raise ValueError("Verschiedene Bildgrößen. Reihe unvollständig.")
            cvk,tc,ec=messen(lambda:auswerten(det,bild),a.limit)
            kik,tk,ek=messen(lambda:lokal(bild,a.limit),a.limit) if a.lokal else ("","","KI offen")
            writer.writerow(dict(Bild_ID=k,Licht=row["Licht"],Referenz=row["Referenz"],
                                 OpenCV=cvk,KI=kik,OpenCV_ms=tc,KI_ms=tk,
                                 Notiz=f"OpenCV {ec} / KI {ek} / Ausschnitt {a.feld or 'ganz'}"))
            f.flush()
    print(len(rows),"Bilder ·",MODELL if a.lokal else "Nur OpenCV. KI-Felder noch offen.")
if __name__=="__main__":main()
