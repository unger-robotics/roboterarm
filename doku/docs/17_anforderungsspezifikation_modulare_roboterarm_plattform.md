---
title: "Anforderungsspezifikation: Modulare Roboterarm-Plattform (4-DOF → SO(101))"
frage_nr: 17
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Anforderungsspezifikation"
frage: "formuliere anforderung welche hardware, 3DDruckdatei, Einheitliche Python-Schnittstelle und Upgrade-sichere Einkaufslogik für den SO(101)"
anhaenge: []
tags:
  - roboterarm
  - anforderungen
  - spezifikation
  - so101
  - python-schnittstelle
  - 3d-druck
---

# Anforderungsspezifikation: Modulare Roboterarm-Plattform (4-DOF → SO(101))

> **Frage:** Formuliere Anforderungen (Hardware, 3D-Druckdateien, einheitliche Python-Schnittstelle, upgradesichere Einkaufslogik für den SO(101)).

Diese Spezifikation legt fest, welche Hardware, 3D-Druckteile, Software und Einkäufe das Sortierprojekt mit dem 4-DOF-Arm (vier Freiheitsgrade) zum Abschluss braucht und wie es ohne Doppelkäufe auf einen selbstgedruckten **6-DOF SO(101) Follower-Arm** umsteigt, mit der Option auf ein **Leader-Follower-System**.

Die IDs sind je Präfix fortlaufend nummeriert. Bei `ANF-HW` und `ANF-3D` beginnt jeder Unterabschnitt einen eigenen Zehnerblock (01 Bestand bzw. Basis-Dateien, 10 Stufe 1 bzw. Zusatzteile, 20 Stufe 2); die Nummern dazwischen sind nicht vergeben. Die Abnahmekriterien in Abschnitt 5 (`ANF-QA`) heißen `AK-01` bis `AK-05`.

## 0. Bezug zur Aufgabenstellung (`ANF-AUF`)

Die Aufgabe (`projekt/RC-Servo-Roboterarm.pdf`; Dokument 19, Quellen: Loviscach o. J.) fragt, ob ein Arm aus RC-Servos nur Spielzeug ist oder für mehr taugt. Als Beispiel nennt sie das Sortieren bunter Halmakegel nach Farben mit Arm und Webcam. Sie verlangt nur Stufe 0. Stufe 1 und 2 (Abschnitte 2.2, 2.3 und 3) sind eine eigene Erweiterung. Dieser Abschnitt ist am 2026-12-13 ergänzt.

| Punkt der Aufgabe | Anforderung | Nachweis | Stand 2026-12-13 |
| :---------------- | :---------- | :--------------------- | :------------- |
| Auswahl eines Montagekits | `ANF-AUF-01` | Dokument 03 (drei Kits), Dokument 11 (Arbeitsräume) | Begründung für den Bericht fehlt |
| Zusammenbau des Roboterarms | – | Dokument 09, Phase 1; Dokument 21, Abschnitt „Servotausch an Achse 1“ | aufgebaut |
| Verdrahtung, Stromversorgung | `ANF-HW-03`, `ANF-FW-05`, `ANF-FW-14` | Dokument 21 (Zeilen Versorgung, I2C-Bus, 5-V-Regler), `firmware/README.md`, `projekt/rc-servo-plaene.md` | gebaut und gemessen |
| Kräfte, Drehmomente | `ANF-AUF-02` | M1 in Dokument 20 | offen |
| Elastizität | `ANF-AUF-02` | M2 in Dokument 20 | offen |
| Wiederholgenauigkeit | `ANF-AUF-02` | M3 in Dokument 20; auf Stufe 0 mit `experiments/kreisscheibe.py` | Messfahrten mit je einer Anfahrt pro Punkt liegen unter `data/`; zehn Anfahrten je Punkt und Auswertung nach M3 offen |
| Anfahren vorgegebener Positionen | `ANF-SW-03`, `ANF-SW-06`, `ANF-FW-02` bis `ANF-FW-04` | Umsetztest AK-01 | erfüllt, 10 von 10 am 2026-12-13 |
| Objekterkennung im Kamerabild | `ANF-AUF-03` | M5 in Dokument 20 | Erkennung mit OpenCV gebaut (`vision/peg_detector.py`); Vergleich offen |
| Kamera- auf Raumkoordinaten | `ANF-SW-03` | `vision/calibration.py` (Homographie über das ArUco-Feld) | gebaut |
| Bewegungsablauf beschreiben, planen, ausführen | `ANF-SW-01`, `ANF-SW-06`, `ANF-AUF-04` | `ai/llm_planner.py`, M6 in Dokument 20 | Trockenlauf mit Regel-Planer am 2026-12-12; Lauf am Arm mit LLM offen |
| Sortieren nach Farben | `ANF-AUF-04` | AK-04 | offen |
| KI einsetzen und erklären | `ANF-AUF-05` | Entscheidungslog, Dokument 20, Abschnitt 5 | Log gebaut |
| Frage „Spielzeug oder mehr?“ | `ANF-AUF-06` | M6 in Dokument 20 | offen |
| Python auf dem Computer, Mikrocontroller für die Servos | `ANF-FW-08` | `firmware/`, `drivers/waveshare_4dof.py` | gebaut |

* **ANF-AUF-01 (Kit-Auswahl begründen):** Der Bericht begründet die Wahl des Waveshare 17257. Der Arm ist vorhanden und kostet nichts zusätzlich (Abschnitt 1). Dokument 03 nennt für dieses Kit die Nachteile (kleine MG90S, kein kippbares Handgelenk), Dokument 11 den schmalen Arbeitsraum. Seit 2026-12-13 trägt Achse 1 einen MG996R; MG90S sitzen nur noch an Achse 2 und am Greifer (Dokument 21, Abschnitt „Servotausch an Achse 1“). Diese Grenzen gehören zur Antwort auf die Leitfrage.
* **ANF-AUF-02 (vier Messgrößen):** Für Stufe 0 liegen Kraft, Drehmoment, Elastizität und Wiederholgenauigkeit je als Messreihe vor, mit Rohdaten als CSV unter `data/`, Messunsicherheit und Diagramm. Die Verfahren sind M1 bis M3 in Dokument 20.
  * Offen vor M1: Der $2\,\text{N}$-Kraftmesser bringt an $150\,\text{mm}$ Hebelarm höchstens $0{,}30\,\text{N}\cdot\text{m}$ auf. Die Produktseiten von Tower Pro nennen bei $4{,}8\,\text{V}$ als Blockiermoment für den MG996R $9{,}4\,\text{kg}\cdot\text{cm}$, also $0{,}92\,\text{N}\cdot\text{m}$, und für den MG90S $1{,}8\,\text{kg}\cdot\text{cm}$, also $0{,}18\,\text{N}\cdot\text{m}$ (Quellen in der Stückliste: Tower Pro o. J.a, o. J.b, Specification; abgerufen am 14.12.2026). Die Datei `datenblatt/Waveshare_17257_Robot_Arm_Datenblatt.pdf` ist eine Zusammenstellung ohne Verfasser und Datum und wird nicht mehr zitiert. Achse 1 trägt seit 2026-12-13 einen MG996R statt des MG90S. Nach dieser Rechnung bringt der Kraftmesser den MG996R an Achse 1 nicht zum Nachgeben ($0{,}30 < 0{,}92\,\text{N}\cdot\text{m}$), einen MG90S wie an Achse 2 dagegen schon ($0{,}30 > 0{,}18\,\text{N}\cdot\text{m}$). Die Rechnung lässt Gestänge und Eigengewicht weg; am Arm ist das vor der Messung zu prüfen [gerechnet 2026-12-13, Werte 2026-12-14 auf Tower Pro umgestellt, KI-Ergänzung].
* **ANF-AUF-03 (Erkennung vergleichen):** Die Kegel werden mit OpenCV im HSV-Farbraum erkannt, in den sechs Farben aus `ANF-HW-02`. Die Aufgabe stellt OpenCV oder multimodales LLM als Frage; beide zu vergleichen ist eine eigene Entscheidung. Ob ein multimodales LLM das besser kann, beantwortet der Vergleich M5 auf denselben Bildern.
* **ANF-AUF-04 (Sortierziel Stufe 0):** Sechs Farben gehen in zwei Zonen: Rot, Gelb und Lila nach links; Blau, Grün und Schwarz nach rechts [gewählt 2026-12-13]. So steht es in `DEFAULT_COLOR_TO_ZONE` in `ai/llm_planner.py`. Jede der beiden Zonen hat drei Ablageplätze auf dem Ring mit $R = 170\,\text{mm}$ (`sorting_zones_mm` in `config/waveshare_4dof.yaml`); ein Lauf fasst also höchstens drei Kegel je Zone. Die Zone `mitte` mit zwei Plätzen ist keiner Farbe zugeordnet.
* **ANF-AUF-05 (KI erklären):** Jede Entscheidung des Planers steht mit Begründung (`reason`), dem Urteil der Schutzschicht und den ausgeführten Schritten im Entscheidungslog unter `data/llm_logs/`. Der Bericht erklärt daran, was das LLM entscheidet und was fest programmiert ist; das Raster dazu steht in Dokument 20, Abschnitt 5.
* **ANF-AUF-06 (Leitfrage):** Der Bericht beantwortet die Frage „Spielzeug oder mehr?“ mit den Ergebnissen aus M1 bis M6; die Bilanz steht in M6.

## 1. System- & Beschaffungslogik (upgradesichere Stufen)

| Stufe | Ausbauziel | Neue Hardware | Geschätzte Zusatzkosten | Weiterverwendung |
| :--------- | :---------- | :-------------- | :----------- | :--------------- |
| **Stufe 0 (aktuell)** | Abschluss 4-DOF-Projekt (Workspace-Heatmap, Messungen, OpenCV + LLM-Sortierung) | Keine (Waveshare 17257, XIAO ESP32-S3 Plus, Labornetzteil, Kamera-Setup vorhanden; am Arm seit 2026-12-13 MG996R an Achse 0 und 1, MG90S an Achse 2 und am Greifer) | **$172{,}14\,\text{€}$**, schon bestellt (`hardware/rc-servo-stueckliste.md`); sie zählen in der Kostenbilanz von M6 mit (Dokument 20). Der zweite MG996R stammt aus dem eigenen Vorrat und geht ohne Preis ein [gewählt 2026-12-14] | Vision, Homographie, Heatmap-Skript und LLM-Planer laufen unverändert gegen `RobotArmBase` (den Arbeitsraum der Stufe 0 misst aber `experiments/kreisscheibe.py`, siehe AK-01); Kinematik, Kalibrierwerte und die Messprogramme der Stufe 0 sind armspezifisch |
| **Stufe 1 (Folgeprojekt)** | Aufbau **1× SO(101) Follower-Arm** (6 DOF, $12\,\text{V}$, Encoder-Feedback) | $6\times 12\,\text{V}$-Bus-Servos ($1:345$), $1\times$ Bus-Servo-Adapter, Kleinteile, PLA+ | **$\approx 170\,\text{€}$** | Komplettes Kamera-, Stativ-, Kegel- & Netzteil-Setup; Python-Logik oberhalb von `RobotArmBase` |
| **Stufe 2 (Option)** | Erweiterung um **1× SO(101) Leader-Arm** (Teleoperation & Imitation Learning) | $6\times 7{,}4\,\text{V}$-Leader-Servos ($1\times 1:345$, $2\times 1:191$, $3\times 1:147$), $1\times$ 2. Bus-Adapter, $5\,\text{V}$-Versorgung, PLA+ | **$\approx 160\,\text{€}$** *(Gesamt $\approx 330\,\text{€}$)* | Der Follower-Arm aus Stufe 1 bleibt mechanisch und elektrisch unverändert |

## 2. Hardware-Anforderungen (`ANF-HW`)

### 2.1 Bestandshardware (verbindliche Wiederverwendung)
* **ANF-HW-01 (Kamera & Optik):** Die vorhandene Kamera über dem Tisch (Logitech C270 HD, Stativhalterung, $2\,\text{m}$-USB-Verlängerung, NEEWER TL253A + DS001 Tischstativ) muss ohne Umbau für Stufe 0 und Stufe 1 nutzbar bleiben.
* **ANF-HW-02 (Prüf- & Sortierobjekte):** Das Greifsystem muss die vorhandenen Holzspielkegel ($24 \times 12\,\text{mm}$, 6 Farben: Blau, Rot, Grün, Gelb, Schwarz, Lila) greifen können. Bezug für Kalibrierung und Messung sind die vorhandenen Mittel: DIN-A3-Millimeterblock, DIN-A4-ArUco-Kalibrierfeld und $2\,\text{N}$-Kraftmesser.
* **ANF-HW-03 (Stromversorgung):** Das vorhandene Labornetzteil (max. $30\,\text{V} / 5\,\text{A}$) dient in Stufe 0 und Stufe 1 als geregelte Spannungsquelle mit aktiver Strombegrenzung und Überspannungsschutz. In Stufe 0 liefert es $12{,}0\,\text{V}$ am Waveshare-HAT mit Strombegrenzung $1{,}4\,\text{A}$ (seit 2026-12-11, so in `config/waveshare_4dof.yaml` und `firmware/README.md`). Bis dahin stand hier der Planwert $9\,\text{V}$; betrieben war der Arm vom 2026-12-05 bis 2026-12-11 mit $7{,}0\,\text{V}$ und $2{,}4\,\text{A}$ (`messungen/rc-servo-messblatt-arm.md`). In Stufe 1 liefert es $12{,}0\,\text{V}$ am SO(101)-Bus-Adapter.
* **ANF-HW-04 (Fertigung):** Alle mechanischen Kunststoffteile müssen auf dem vorhandenen 3D-Drucker **Anycubic Mega S** (Bauraum $210 \times 210 \times 205\,\text{mm}$) gefertigt werden können.

### 2.2 Neue Hardware – Stufe 1: SO(101) Follower-Arm
* **ANF-HW-10 (Antriebe Follower):** $6\times$ serielle Bus-Servos **Feetech STS3215** oder baugleiche **Waveshare ST3215**:
  * Betriebsspannung: $U = 12\,\text{V}$
  * Getriebeuntersetzung: $i = 1:345$ (Drehmoment $M \approx 30\,\text{kg}\cdot\text{cm} \approx 2{,}94\,\text{N}\cdot\text{m}$)
  * Sensorik: integrierter 12-Bit-Magnetencoder ($360^\circ$, Auflösung $\approx 0{,}088^\circ$), Rückmeldung von Ist-Position, Geschwindigkeit, Last/Strom und Temperatur.
* **ANF-HW-11 (Bus-Schnittstelle):** $1\times$ serielles Bus-Servo-Adapterboard (USB-C/UART auf 3-Pin-Bus, z. B. *Waveshare Bus Servo Adapter A*), das die $12\,\text{V}$-Leistungsversorgung von der USB-Datenleitung zum PC trennt. Offen: ob damit eine galvanische Trennung verlangt ist; dass der Adapter A galvanisch trennt, ist nicht belegt.
* **ANF-HW-12 (Verbindungselemente):** Passende 3-Pin-Daisy-Chain-Servokabel, metrisches Schraubensortiment (M2/M3 nach SO-101-BOM) sowie zwei Tischklemmen.

### 2.3 Optionale Erweiterung – Stufe 2: SO(101) Leader-Arm
* **ANF-HW-20 (Antriebe Leader):** $6\times 7{,}4\,\text{V}$-Bus-Servos (Feetech STS3215) mit den Untersetzungen der offiziellen SO-101-Stückliste: $1:191$ an Gelenk 1 und 3, $1:345$ an Gelenk 2, $1:147$ an Gelenk 4, 5 und am Greifer. Die kleineren Untersetzungen machen die Führung von Hand leichtgängig.
* **ANF-HW-21 (Zweite Schnittstelle):** $1\times$ zweites Bus-Servo-Adapterboard (USB-UART) sowie separate $5\,\text{V}$-Versorgung für den Leader (die $7{,}4\,\text{V}$-Servos laufen dort an $5\,\text{V}$) für parallelen Betrieb an zwei USB-Ports.

## 3. Anforderungen an 3D-Druckdateien & Fertigung (`ANF-3D`)

### 3.1 Basis-Dateien (SO-101-Struktur)
* **ANF-3D-01 (Offizielle Dateibasis):** Verwendung der offiziellen Open-Source-STL-/STEP-Dateien des **SO-ARM101** (*TheRobotStudio/SO-ARM100*, Unterordner `SO101`) statt des älteren SO-100.
* **ANF-3D-02 (Bauraumaufteilung für Anycubic Mega S):** Keine offiziellen Sammel-Druckplatten verwenden (je $216 \times 215\,\text{mm}$, größer als das Bett des Mega S, Dokument 15); Einzel-STLs auf 2–3 Druckplatten innerhalb maximal $200 \times 200\,\text{mm}$ anordnen.
* **ANF-3D-03 (Materialwahl):** Steifes **PLA+** (oder Standard-PLA) vorgeschrieben; **PETG ausgeschlossen** (niedrigerer E-Modul $\Rightarrow$ stärkere Durchbiegung).
* **ANF-3D-04 (Slicer-Vorgaben):** Düse $0{,}4\,\text{mm}$, Schichthöhe $0{,}2\,\text{mm}$, Wandlinien $3\text{--}4$, Infill $20\text{--}25\,\%$ Gyroid/Kubisch (Greiferbacken $50\text{--}100\,\%$), Supports nur $> 45^\circ$ und nicht in waagerechten Schraubenlöchern.
* **ANF-3D-05 (Passform-Kalibrierung):** Vorab exakt ein Servo-Halterungsteil als Testdruck auf dem Mega S fertigen (`Initial Layer Horizontal Expansion` ggf. $-0{,}1\,\text{mm}$ bis $-0{,}2\,\text{mm}$).

### 3.2 Projektspezifische 3D-Zusatzteile
* **ANF-3D-10 (Kegel-Greiferbacken):** Austauschbare Greifbacken mit vertikaler V-Nut oder $12\,\text{mm}$-Halbrundprofil für selbstzentrierendes Greifen der $24 \times 12\,\text{mm}$ großen Holzspielkegel.
* **ANF-3D-11 (ArUco-Marker-Halterung):** Reproduzierbar montierbare, ebene Trägerplatte am Endeffektor für identische Workspace-Heatmaps auf beiden Armen.
* **ANF-3D-12 (Kabelmanagement):** Aufsteckbare Kabel-Clips, um Servoleitungen oberhalb der Kegelhöhe ($h = 24\,\text{mm}$) zu führen.

## 4. Software-Anforderungen: Einheitliche Python-Schnittstelle (`ANF-SW`)

### 4.1 Architektur- und Entkopplungsanforderungen
* **ANF-SW-01 (Hardware-Abstraktion):** OpenCV-Objekterkennung, Homographie, Workspace-Heatmap und LLM-Ablaufsteuerung programmieren ausschließlich gegen `RobotArmBase`. Der Umsetztest (`umsetzen.py`) bewegt den Arm nur über `RobotArmBase` (`move_to`, `set_gripper`, `home`, `emergency_stop`), nutzt aber für Anlernen, Kamerakontrolle und Fehlermeldung Attribute von `Waveshare4DOFArm` (`cfg`, `inverse_kinematics_us`, `letzter_fehler`); die Kameramessungen sammelt die Hülle `MessArm` in `umsetzen.py`. Ausgenommen sind die Messprogramme, die den Arm der Stufe 0 selbst vermessen (Endanschläge, Tabellen je Achse, Drehachse, Ring): Sie sind an den Waveshare-Treiber gebunden. Vier fahren Pulsbreiten über `move_pulses` an (`achse1_messen`, `achse2_bereich`, `drehachse_messen`, `drehbereich`), drei weitere sind auf `Waveshare4DOFArm` festgelegt (`kreisscheibe`, `ring_test`, `positionen_wiederholen`). Mit `umsetzen.py` brauchen damit acht der elf Programme unter `experiments/` den Waveshare-Treiber (Stand 2026-12-13); `hand_messung` und `kamera_ausrichten` lesen daraus nur die Konfiguration, `workspace_heatmap` läuft gegen `RobotArmBase`.
* **ANF-SW-02 (Austauschbarkeit):** Für alles oberhalb von `RobotArmBase` wechselt man von Stufe 0 auf Stufe 1 allein, indem man Treiberklasse und Konfigurationsdatei tauscht (`config/waveshare_4dof.yaml` gegen `config/so101_follower.yaml`).
* **ANF-SW-03 (Einheitliches Koordinatensystem):** Alle kartesischen Koordinaten $(x, y, z) \in \mathbb{R}^3$ einheitlich in $\text{mm}$ im Welt-/Tischkoordinatensystem.
* **ANF-SW-04 (Normierte Greifersteuerung):** Normierter Parameter $\text{open\_ratio} \in [0{,}0,\; 1{,}0]$ ($0{,}0$ = Kegel sicher gegriffen ohne Überlast, $1{,}0$ = maximal sinnvoll geöffnet).
* **ANF-SW-05 (Optionale Telemetrie):** `ArmState` liefert bei Bus-Servos reale Ist-Winkel, Motorlast und Temperatur; bei offenen PWM-Servos sauber `None` bzw. `has_feedback = False`.
* **ANF-SW-06 (Sicherheit & Soft-Limits):** Prüfung über `is_reachable`, normierte Rampengeschwindigkeit $\text{speed} \in (0{,}0,\; 1{,}0]$ sowie sofortiger `emergency_stop`.

### 4.2 Verbindliche Schnittstellendefinition (`drivers/base.py`)

Geplant war der Dateiname `robot_interface.py`; gebaut ist `drivers/base.py` mit denselben Signaturen [geprüft 2026-12-13]:

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Sequence


@dataclass(frozen=True)
class ArmState:
    """Einheitliche Zustandsrückmeldung (bei PWM-Armen ggf. teilweise None)."""
    joint_angles_deg: tuple[float, ...]
    tcp_xyz_mm: Optional[tuple[float, float, float]] = None
    gripper_open_ratio: Optional[float] = None
    joint_loads: Optional[tuple[float, ...]] = None
    temperatures_c: Optional[tuple[float, ...]] = None


class RobotArmBase(ABC):
    """Gemeinsame Schnittstelle für Waveshare 4-DOF (Stufe 0) und SO(101) (Stufe 1)."""

    @property
    @abstractmethod
    def name(self) -> str: ...

    @property
    @abstractmethod
    def has_feedback(self) -> bool: ...

    @abstractmethod
    def connect(self) -> None: ...

    @abstractmethod
    def disconnect(self) -> None: ...

    @abstractmethod
    def is_reachable(self, x: float, y: float, z: float) -> bool: ...

    @abstractmethod
    def move_to(self, x: float, y: float, z: float, speed: float = 0.5) -> bool: ...

    @abstractmethod
    def move_joints(self, angles_deg: Sequence[float], speed: float = 0.5) -> bool: ...

    @abstractmethod
    def set_gripper(self, open_ratio: float) -> None: ...

    @abstractmethod
    def home(self) -> None: ...

    @abstractmethod
    def emergency_stop(self) -> None: ...

    def get_state(self) -> Optional[ArmState]:
        return None
```

### 4.3 Modulstruktur im Projekt-Repository (Stand 2026-12-13)

Den vollständigen Baum mit allen Dateien enthält `README.md`; hier die wichtigsten Module:

```text
roboterarm/
├── config/
│   ├── waveshare_4dof.yaml    # Stufe 0: gemessene Kinematik, Endanschläge, Versorgung, Vision, Planer
│   └── so101_follower.yaml    # Stufe 1: 6-DOF-Parameter, Servo-IDs 1..6, Greifer-Lastgrenze
├── drivers/
│   ├── base.py                # RobotArmBase & ArmState (verbindlicher Vertrag)
│   ├── waveshare_4dof.py      # Stufe 0: Zeilenprotokoll zum XIAO ESP32-S3 Plus, fährt Pulsbreiten je Achse
│   ├── kinematik_4dof.py      # Stufe 0: gemessene Tabellen Pulsbreite -> Winkel, Kopplung, Drehachse
│   ├── rc_servo_protokoll.py  # Zeilenformat der Firmware (ZUSTAND, HILFE)
│   └── so101_follower.py      # Stufe 1: Bus-Treiber, bisher nur am nachgebildeten Bus getestet
├── firmware/                  # Stufe 0: Befehlsempfänger auf dem XIAO (PlatformIO), Abschnitt 4.4
├── vision/
│   ├── calibration.py         # ArUco-Homographie + Parallaxenkorrektur
│   └── peg_detector.py        # OpenCV HSV-Erkennung + Set-of-Mark Annotator
├── ai/
│   └── llm_planner.py         # Function Calling gegen RobotArmBase, Schutzschicht, Entscheidungslog
├── experiments/
│   ├── workspace_heatmap.py   # M3 gegen RobotArmBase (kartesisches Raster, siehe AK-02)
│   ├── umsetzen.py            # Umsetztest AK-01
│   ├── kreisscheibe.py        # Stufe 0: Polarraster um die Drehachse
│   └── ...                    # acht weitere Mess- und Hilfsprogramme der Stufe 0
├── templates/                 # DIN-Diagrammvorlage, Messprotokoll-Vorlage
└── tests/                     # zehn Testdateien, 54 Tests
```

### 4.4 Firmware Stufe 0: Befehlsempfänger auf dem XIAO (`ANF-FW`)

Die Firmware in `firmware/` ist ein reiner Befehlsempfänger ohne Ablauflogik. Die Zeilen `ANF-FW-01` bis `ANF-FW-14` führen die Regeln F1 bis F14 der früheren Notiz `rc-servo-anforderungen` (aus dem Nachbarprojekt, am 2026-12-13 entfallen) unter gleicher Nummer weiter, `ANF-FW-15` die Regel B7. Sie beschreiben die Firmware so, wie sie in Etappe 1 gebaut ist (`firmware/README.md`, `firmware/lib/zustand/zustand.cpp`). Die Marken in Firmware, Treiber und Config verweisen hierher; die gemessenen Werte dazu stehen in Dokument 21.

* **ANF-FW-01 (Zeilenprotokoll):** Textbefehle über USB-seriell mit $115200\,\text{Baud}$; je Befehl genau eine Antwortzeile (`OK`, `FEHLER …` oder die Zustandszeile). Die Firmware sendet nie von sich aus.
* **ANF-FW-02 (Achsentabelle):** Jede Achse fährt einzeln, mit `FAHRE` auf einen Nennwinkel oder mit `PULS` auf eine Pulsbreite. Die Umrechnung steht je Achse in einer Tabelle am Anfang von `firmware/lib/achsen/achsen.cpp`.
* **ANF-FW-03 (Software-Endanschläge):** Ein Fahrbefehl außerhalb der Endanschläge seiner Achse wird abgelehnt und nicht gekürzt; das gilt für `FAHRE` und für `PULS`. Die Endanschläge stehen nur in der Achsentabelle; zusätzlich gilt für `PULS` die harte Grenze von $500$ bis $2500\,\text{µs}$.
* **ANF-FW-04 (Rampe, eine Achse):** Jede Bewegung läuft als Rampe mit vorgegebenem Tempo. Es fährt immer nur eine Achse; ein Fahrbefehl während einer Fahrt wird abgelehnt (`FEHLER IN_FAHRT`), die Rampe läuft weiter.
* **ANF-FW-05 (gesperrt nach dem Start):** Nach Einschalten oder Neustart bewegt sich nichts: Zustand `GESPERRT`, alle PWM-Ausgänge aus, bis `FREIGABE` kommt.
* **ANF-FW-06 (Stopp):** `STOPP` hält die laufende Rampe an der erreichten Stelle an. Das Signal bleibt an, der Arm hält.
* **ANF-FW-07 (Funkstille):** Kommt in einer Fahrt $500\,\text{ms}$ lang keine Zeile vom Mac, hält die Firmware an und merkt den Haltegrund (`HALT FUNKSTILLE`). Der Treiber fragt deshalb in jeder Fahrt alle $0{,}1\,\text{s}$ `ZUSTAND`; das ist der Watchdog aus FMEA F4 in Dokument 20.
* **ANF-FW-08 (keine Ablauflogik):** Bild, Erkennung und Planung liegen auf dem Mac (`RC-Servo-Roboterarm.pdf`). Die Firmware kennt Winkel und Grenzen, aber keine Kegel.
* **ANF-FW-09 (Build):** Das Projekt baut und lädt mit PlatformIO ohne Handarbeit; Board, Framework und Bibliotheken stehen mit fester Version in `firmware/platformio.ini`.
* **ANF-FW-10 (PCA9685-Fehler):** Antwortet der PCA9685 nicht oder stimmt sein Vorteiler nicht, meldet die Firmware den Fehler und sperrt. Sie prüft das vor jedem Fahrbefehl und bei jeder Zustandsabfrage und richtet den Baustein bei der nächsten `FREIGABE` neu ein.
* **ANF-FW-11 (Zustandszeile):** `ZUSTAND` liefert Zustand, Sollwinkel und Pulsbreite je Achse, Fehlerursache und Haltegrund. Ein Ereignis ohne offenen Befehl (Ziel erreicht, Funkstille, PCA-Fehler) steht in der nächsten Abfrage.
* **ANF-FW-12 (sichere Befehle gehen immer):** `STOPP`, `SPERREN` und `ZUSTAND` wirken in jedem Zustand. `SPERREN` schaltet die Ausgänge ab, der Arm wird kraftlos. Ein Fahrbefehl oder eine `FREIGABE` im falschen Zustand wird mit Fehlertext abgelehnt.
* **ANF-FW-13 (Vorrang):** Fallen in einem Durchlauf mehrere Ereignisse zusammen, gilt die Folge PCA-Fehler, empfangener Befehl, Funkstille, Ziel erreicht.
* **ANF-FW-14 (Zuschalten):** Bei `FREIGABE` richtet die Firmware den PCA9685 ein und schaltet die vier Achsen nacheinander im Abstand von $1\,\text{s}$ auf ihre Startstellung. Sie steht dabei schon in `BEREIT`, lehnt Fahrbefehle aber mit `FEHLER ANLAUF` ab, bis die letzte Achse zugeschaltet ist. Die frühere Regel F14 sah das Zuschalten als Fahrt mit $500\,\text{ms}$ Abstand vor und einen Wechsel nach `GESPERRT`, wenn es unterbrochen wird; so ist die Firmware nicht gebaut.
* **ANF-FW-15 (Schnittstelle auf dem Mac):** Der Treiber sendet den nächsten Befehl erst, wenn die Antwort auf den vorigen da ist. Bleibt sie länger als $250\,\text{ms}$ aus, meldet er eine Zeitüberschreitung (`serial.timeout_s` in `config/waveshare_4dof.yaml`); eine verspätete Antwort ordnet er dem älteren Befehl zu.

## 5. Abnahmekriterien (`ANF-QA`)

* **AK-01 (Stufe 0 – Schnittstellen-Beweis):** Der $10\times$-Umsetztest (`experiments/umsetzen.py`) läuft vollständig über `Waveshare4DOFArm(RobotArmBase)` ohne direkte Serial-Aufrufe im Hauptskript. Eine Umsetzung gilt als gelungen, wenn der Arm den Kegel greift, zur anderen Stelle trägt und dort abstellt und der Kegel steht. Erfüllt am 2026-12-13 mit 10 von 10, gezählt vom Nutzer (Dokument 21, Abschnitt „Umsetztest AK-01 nach dem Servotausch“). Bis 2026-12-13 verlangte AK-01 auch `workspace_heatmap.py` am 4-DOF-Arm. Dessen kartesisches Raster trifft den Ring in Greifhöhe nur an 6 von 35 Punkten; deshalb misst Stufe 0 den Arbeitsraum mit `experiments/kreisscheibe.py` (Dokument 20, M3).
* **AK-02 (Stufe 1 – Vergleichbarkeit):** Dasselbe Heatmap-Skript erzeugt ohne Codeänderung eine 2D-Fehlerkarte für den `SO101FollowerArm` auf demselben Kalibrierfeld. Vergleichbar heißt nach Dokument 20, M3: dasselbe Skript, dasselbe Raster und dieselbe Farbskala ($0$ bis $10\,\text{mm}$). Offen: Stufe 0 hat keine Karte auf diesem Raster. Für den Vergleich braucht es entweder dasselbe Polarraster auf Stufe 1 oder die gemeinsamen Punkte in Transithöhe ($z = 55\,\text{mm}$, 19 von 35).
* **AK-03 (Stufe 1 $\rightarrow$ 2 – Null-Verschwendung):** Beim späteren Hinzufügen des Leader-Arms wird kein einziges Bauteil aus Stufe 1 ersetzt oder ausgemustert.
* **AK-04 (Stufe 0 – Sortierlauf):** Mindestens zehn Pick-and-Place-Zyklen nach M6 (Dokument 20) laufen durch; für jeden umgesetzten Kegel wird festgehalten, ob er in der Zone seiner Farbe nach `ANF-AUF-04` liegt. Der Lauf geht über Kamera, Erkennung, Planer, Schutzschicht und `RobotArmBase`; das Entscheidungslog nach `ANF-AUF-05` liegt vor. Berichtet wird die Quote mit den Fehlerursachen; eine Mindestquote ist nicht festgelegt.
* **AK-05 (Stufe 0 – Messgrößen):** Die Messreihen M1 bis M3 nach `ANF-AUF-02` liegen mit Rohdaten, Messunsicherheit und Diagramm vor.
