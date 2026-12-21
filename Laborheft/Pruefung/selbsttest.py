"""Selbsttest im entpackten Laborprojekt. Keine Kamera, keine Treiber und keine Modellabfrage."""
import math,sys,json,csv,unittest,ast
from pathlib import Path
import xml.etree.ElementTree as ET
import cv2 as cv
import nbformat
root=Path(__file__).resolve().parents[1]
for ordner in ['M5','M6','Rechenhilfen']:sys.path.insert(0,str(root/ordner))
import Kameraplan as kp
import Bildvergleich as bv
from Logvergleich import protokoll

class Labor(unittest.TestCase):
    def test_notebook(self):
        doc=nbformat.read(root/'Rechenhilfen/Roboterarm-Kameralabor.ipynb',as_version=4)
        nbformat.validate(doc)
        for z in doc.cells:
            if z.cell_type=='code':
                compile(z.source,'<Zelle>','exec',flags=ast.PyCF_ALLOW_TOP_LEVEL_AWAIT)
                self.assertFalse(any(o.output_type=='error' for o in z.outputs))
    def test_grafiken(self):
        s=list((root/'Grafiken').glob("*.svg"))
        self.assertEqual(len(s),6)
        for f in s:
            xml=ET.parse(f).getroot()
            self.assertEqual(xml.get('viewBox'),'0 0 1920 1080')
            self.assertTrue(len(xml.findall('.//{*}text'))>=25)
            self.assertFalse(xml.findall('.//{*}image'))
    def test_feld(self):
        det=cv.aruco.ArucoDetector(cv.aruco.getPredefinedDictionary(cv.aruco.DICT_4X4_50))
        for f in (root/'M5').glob('Leerfeld*.png'):
            a=cv.imread(str(f))
            ecken,ids,_=det.detectMarkers(a)
            self.assertEqual(sorted(ids.ravel().tolist()),[0,1,2,3])
            for nr,poly in zip(ids.ravel(),ecken):
                u,v=poly.reshape(4,2).mean(axis=0)+0.5
                q=u*297/a.shape[1]-148.5,190-v*210/a.shape[0]
                self.assertLess(math.dist(q,kp.PASS['P'+str(nr+1)]),0.4)
    def test_koordinaten(self):
        mat=kp.homography([r[1:5] for r in kp.EXAMPLE[:4]])
        for r in kp.EXAMPLE[4:9]:
            self.assertLess(math.dist(kp.project(mat,*r[1:3]), r[3:5]),1e-6)
        x,y=kp.project(mat,520,126)
        q=x*.94,92+(y-92)*.94
        self.assertLess(math.dist(q,(56.4,134.3)),1e-6)
        self.assertEqual(tuple(round(x,2) for x in kp.polar(*q)),(170.34,69.74))
        self.assertEqual(kp.ZONES['rechts'],(55,45,35))
        with self.assertRaises(ValueError):kp.homography([[0,0,1,1]]*4)
    def test_fehler(self):
        with self.assertRaises(ValueError):kp.analyse(kp.EXAMPLE,400,0,92,3)
        with self.assertRaises(ValueError):bv.wilson(3,2)
    def test_statistik(self):
        self.assertEqual(bv.mcnemar(3,4),1.0)
        self.assertEqual(bv.mcnemar(0,0),1.0)
        self.assertAlmostEqual(bv.mcnemar(0,6),.03125)
        self.assertEqual(tuple(round(x*100) for x in bv.wilson(9,10)),(60,98))
    def test_log(self):
        log=root/'Simulation/data/llm_logs/decision_log_20261221_152242.json'
        daten=list(protokoll(log))
        self.assertEqual([z['OK'] for z in daten],[9,9,0])
        self.assertEqual([z['Zone'] for z in daten],['links','rechts','–'])
        self.assertEqual({z['Planer'] for z in daten},{'rule_based_fallback'})
    def test_bildliste(self):
        with (root/'M5/Bildvergleich.csv').open(encoding='utf-8-sig',newline='') as f:
            zeilen=list(csv.DictReader(f,delimiter=';'))
        self.assertEqual(len({z["Bild_ID"] for z in zeilen}),105)
        for l in bv.LICHT:self.assertEqual(sum(z["Licht"]==l for z in zeilen),35)
if __name__=="__main__":unittest.main(verbosity=2)
