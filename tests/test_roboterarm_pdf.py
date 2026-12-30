"""PDF-Export mit echten Zeichnungsblättern und qpdf, ohne FreeCAD oder Hardware."""
import json
import re
import shutil
import subprocess
import unittest
from importlib import import_module
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

pdf = import_module("Konstruktion-3D-Druck.Roboterarm-17257.Quellen.roboterarm_pdf")
ZEICHNUNG = Path(pdf.__file__).resolve().parents[1] / pdf.DATEINAME


def seiteninhalte(qpdf, datei):
    """Die eigentlichen Zeichenbefehle in Seitenreihenfolge, unabhängig von Objektnummern."""
    daten = json.loads(subprocess.check_output([qpdf, "--json=2", "--json-stream-data=inline", datei]))
    objekte = daten["qpdf"][1]
    return [[objekte["obj:" + ref]["stream"]["data"] for ref in seite["contents"]]
            for seite in daten["pages"]]


class TestRoboterarmPDF(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.qpdf = pdf.finde_qpdf()
        except RuntimeError as fehler:
            raise unittest.SkipTest(str(fehler)) from fehler

    def setUp(self):
        tmp = TemporaryDirectory(prefix="Test mit Leerzeichen ")
        self.addCleanup(tmp.cleanup)
        self.ziel = Path(tmp.name)
        self.gesamt = self.ziel / pdf.DATEINAME
        self.gesamt.write_bytes(b"bisherige Zeichnung")
        subprocess.run([self.qpdf, "--object-streams=disable", "--split-pages",
                        ZEICHNUNG, self.ziel / "Blatt-%d.pdf"], check=True)
        self.blaetter = sorted(self.ziel.glob("Blatt-*.pdf"))

    def test_bestand_und_reihenfolge(self):
        pdf.pruefe_pdf(self.qpdf, ZEICHNUNG, 3)
        pdf.exportiere_zeichnung(self.qpdf, self.ziel, self.blaetter, shutil.copyfile)
        self.assertEqual(seiteninhalte(self.qpdf, self.gesamt), seiteninhalte(self.qpdf, ZEICHNUNG))
        self.assertFalse(list(self.ziel.glob(".zeichnung-*")))

    def pruefe_abbruch(self, fehler, muster):
        with self.assertRaisesRegex(fehler, muster):
            pdf.exportiere_zeichnung(self.qpdf, self.ziel, self.blaetter, shutil.copyfile)
        self.assertEqual(self.gesamt.read_bytes(), b"bisherige Zeichnung")
        self.assertFalse(list(self.ziel.glob(".zeichnung-*")))

    def test_warnung_im_trailer(self):
        blatt = self.blaetter[1]
        kopf, trailer = blatt.read_bytes().rsplit(b"trailer", 1)
        blatt.write_bytes(kopf + b"trailer" + re.sub(rb"/Size \d+", b"/Size 1", trailer))
        self.pruefe_abbruch(RuntimeError, "Status 3")

    def test_mehrseitiges_einzelblatt(self):
        self.blaetter[2] = ZEICHNUNG
        self.pruefe_abbruch(ValueError, "3 statt 1")

    def test_gedrehtes_blatt(self):
        gedreht = self.ziel / "gedreht.pdf"
        subprocess.run([self.qpdf, self.blaetter[0], "--rotate=90", gedreht], check=True)
        self.blaetter[0] = gedreht
        self.pruefe_abbruch(ValueError, "A3-Querformat")

    def test_fehlendes_blatt(self):
        self.blaetter.pop()
        self.pruefe_abbruch(ValueError, "genau 3")

    def test_unvollstaendige_gesamtdatei(self):
        ausfuehren = pdf._ausfuehren

        def ohne_letztes_blatt(qpdf, *argumente):
            if "--pages" in argumente:
                # Einen erfolgreichen, aber unvollständigen Zusammenbau nachstellen.
                argumente = (*argumente[:-3], *argumente[-2:])
            return ausfuehren(qpdf, *argumente)

        with patch.object(pdf, "_ausfuehren", ohne_letztes_blatt):
            self.pruefe_abbruch(ValueError, "2 statt 3")
