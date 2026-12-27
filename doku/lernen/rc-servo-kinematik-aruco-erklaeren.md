---
titel: "Vom Kamerabild zum Greifpunkt – Erklärung"
untertitel: "RC-Servo-Roboterarm, Teilaufgaben Positionen anfahren und Kamerakoordinaten umrechnen (B2, T1 bis T5, O7)"
tags: [kinematik, aruco-marker, passmarke, homographie, kontrollpunkt, koordinaten]
quelle:
  - "Unger, RC-Servo-Roboterarm – Anforderungen, Stand 2026-12-03"
  - "Loviscach, Projekt 2: RC-Servo-Roboterarm, Aufgabenstellung, Wintersemester 2026/27"
  - "OpenCV, Detection of ArUco Markers, Version 4.13.0"
---

# Vom Kamerabild zum Greifpunkt – Erklärung

**KI:** Claude Opus 5.5 · **Version:** 2026-12-06

> [!warning] Herkunft und Stand dieser Notiz
>
> Am 14.12.2026 aus dem Nachbarprojekt übernommen; die Notiz hat den Stand der Zeile oben und wird hier nicht fortgeschrieben. Marken wie A5, B2, E4, F7, O5, R6 oder T1 verweisen auf die frühere Notiz `rc-servo-anforderungen`, die es in diesem Repo nicht gibt. Heute gilt Dokument 17: F1 bis F14 heißen `ANF-FW-01` bis `ANF-FW-14`, B7 heißt `ANF-FW-15`, R6 ist `ANF-HW-03`; die gemessenen Werte stehen in Dokument 21. Die Skripte `scripts/aruco_*.py`, die Layout-Datei `scripts/aruco-layout.json`, die Blätter unter `druck/` und die Seite `docs/lernen/rc-servo-kinematik-aruco-erklaeren.html` liegen nicht in diesem Repo; das A4-Blatt mit denselben Passmarken-Mitten erzeugt heute `python3 -m vision.calibration --generate-sheet`. Heute rechnet `vision/calibration.py` die Homographie Pixel → mm und `drivers/kinematik_4dof.py` die Kinematik mit den Formeln aus Abschnitt 3; aus den Winkeln werden die Pulsbreiten dort über gemessene Stützstellentabellen statt über eine Gerade aus zwei Stellungen. Die Werte stehen in Dokument 21.

> [!note] Abweichungen vom heutigen Stand (14.12.2026)
>
> - **Bestückung:** Seit dem 13.12.2026 sitzen zwei MG996R (Kanal 0 Drehachse, Kanal 1 Unterarm) und zwei MG90S (Kanal 2 Oberarm, Kanal 3 Greifer) am Arm ([[rc-servo-stueckliste]]).
> - **Kanäle:** Geklärt ist Kanal 1 = Unterarm $\beta$, Kanal 2 = Oberarm $\alpha$ (Dokument 21, Zeile „Kanäle“).
> - **Drehachse:** Statt des angenommenen Abstands $a = \qty{45}{\milli\metre}$ in Beispielrechnung 2 liegt sie gemessen bei $(-2{,}6 \mid -25{,}5)\,\unit{\milli\metre}$ im Feld des A4-Kalibrierblatts (Dokument 21; `kinematics.drehachse_mm` in `config/waveshare_4dof.yaml`).
> - **Marker 10:** Am Greifer sitzt der Marker mit \qty{15}{\milli\metre} Kante vom dritten Blatt unten, mit dem Messschieber \qty{14,77}{\milli\metre} (Dokument 21 vor Commit ef69f02), in `experiments/kreisscheibe.py` wirksam \qty{14,51}{\milli\metre}. Das Blatt aus `python3 -m vision.calibration --generate-sheet` druckt einen Greifermarker mit \qty{20}{\milli\metre}.
> - **Längen:** „Von Gelenkmitte zu Gelenkmitte“ gilt nur für $L_1$ und $L_2$ (je \qty{80}{\milli\metre}). $d = \qty{48}{\milli\metre}$ und $e = \qty{10}{\milli\metre}$ sind waagerechter und senkrechter Versatz vom Handgelenk zum Greifpunkt. $h_0 = \qty{85}{\milli\metre}$ und $r_0 = \qty{2,7}{\milli\metre}$ sind wirksame Ersatzwerte, gemessen sind \qty{80}{\milli\metre} und \qty{15}{\milli\metre} (Kommentare in `config/waveshare_4dof.yaml`, `kinematics`).
> - **`estimatePoseSingleMarkers()`:** Die Funktion fehlt auch in der Umgebung dieses Repos, `opencv-contrib-python` 5.1.0 hat sie nicht in `cv2.aruco` [gemessen 2026-12-14, `dir(cv2.aruco)`]. Der Forumsbeitrag (Stack Overflow 2023) ist damit nicht mehr der einzige Beleg. Das Projekt rechnet die Lage von Marker 10 mit `solvePnP()` (`experiments/hand_messung.py`, `experiments/kreisscheibe.py`).

**Quelle:** Anforderungen des Projekts (Unger 2026a) mit den Zeilen A5, B2, B4, K1, K2, M4, O5 bis O9, R2, R8 bis R10, R13 und T1 bis T5 sowie dem Kasten zum Standpunkt; Aufgabenstellung (Loviscach o. J.), eine Seite ohne Abschnittsnummern, deshalb ohne Stelle; OpenCV (o. J.a, o. J.b) zu den ArUco-Markern; Waveshare (o. J.a, o. J.b) zum Arm; Fotos des aufgebauten Arms (Unger 2026b). Die Webseiten sind in Auszügen gelesen. Kinematik, Kalibrierfeld und alle Beispielrechnungen sind [KI-Ergänzung]; ihre Zahlen sind per Skript nachgerechnet.

Auf der Seite `docs/lernen/rc-servo-kinematik-aruco-erklaeren.html` kannst du die Seitenansicht vorwärts und rückwärts rechnen, einen Kegel auf das Feld setzen, eine Kamera mit Neigung, Rauschen und Verzeichnung nachstellen, die Kontrollpunkte prüfen und Höhenversatz und Winkelfehler durchspielen; dazu kommt ein Quiz mit acht Fragen.

## 1 Die Frage

**Wie findet der Arm einen Kegel auf der Grundplatte, obwohl seine RC-Servos nicht zurückmelden, wo sie stehen?**

Die Aufgabenstellung fragt, ob ein Roboterarm aus preisgünstigen Servos nur Spielzeug ist oder für mehr taugt. Als Beispiel nennt sie Roboterarm und Webcam, die bunte Halmakegel nach Farben sortieren (Loviscach o. J.). Zwei ihrer Teilaufgaben gehören zusammen: vorgegebene Positionen anfahren und Kamerakoordinaten auf Raumkoordinaten umrechnen (Loviscach o. J.). Das Projekt hat daraus Anforderungen gemacht. Der Arm fährt einen Punkt der Arbeitsfläche an, der in Millimetern angegeben ist (Unger 2026a, B2). Die Umrechnung vom Bild auf die Grundplatte stützt sich auf mindestens vier Passmarken mit bekannter Lage (Unger 2026a, T1).

Der Bausatz passt dazu. Die Aufgabenstellung verlangt Servos aus einem Montagekit und nennt eine Webcam; eine Zahl der Achsen oder eine Tiefenkamera kommen nicht vor (Loviscach o. J.). Der Arm Waveshare 17257 hat vier Freiheitsgrade, einen MG996R und drei MG90S (Unger 2026a, R2).

Ein RC-Servo bekommt seinen Sollwinkel als Pulsbreite. Ob er dort ankommt, meldet er nicht zurück. Die Software kennt deshalb nur Sollwerte, nicht die wirkliche Stellung [KI-Ergänzung]. Daraus entsteht die Leitfrage.

Zwei Punkte sind im Projekt noch offen und werden hier nicht entschieden. Offen ist, ob der Arm einen Punkt über inverse Kinematik oder über angelernte Stützstellen anfährt (Unger 2026a, O7). Offen ist auch die Skizze mit Nullpunkt und Achsrichtungen des Koordinatensystems (Unger 2026a, T5). Die Erklärung zeigt den Weg über die Kinematik und macht für die Skizze einen Vorschlag.

## 2 Was man dafür braucht

Der Weg vom Kamerabild zum Greifpunkt hat fünf Teilvorgänge [KI-Ergänzung]:

1. Einmessen: Die Kamera lernt einmal, wie Bildpunkte und Punkte der Grundplatte zusammenhängen.
2. Finden: Die Erkennung liefert den Standpunkt eines Kegels in Pixeln (Unger 2026a, K2). Wie sie das tut, ist nicht Thema dieser Erklärung.
3. Umrechnen: Aus dem Bildpunkt wird ein Punkt der Grundplatte in mm.
4. Rückwärts rechnen: Aus dem Punkt werden drei Winkel.
5. Stellen und kontrollieren: Aus jedem Winkel wird eine Pulsbreite, und die Kamera sieht nach, wo der Greifer wirklich steht.

**Passmarke:** Eine Passmarke ist ein Zeichen, dessen Lage auf der Grundplatte bekannt ist. Die Umrechnung braucht mindestens vier davon (Unger 2026a, T1).

**ArUco-Marker:** Ein ArUco-Marker ist ein schwarzes Quadrat mit einem Muster aus schwarzen und weißen Feldern; ein solches Feld heißt Modul. Der Detektor von OpenCV, einer Programmbibliothek für Bildverarbeitung, gibt zu jedem gefundenen Marker zwei Dinge zurück: die Lage seiner vier Ecken im Bild, in fester Reihenfolge, und seine Nummer (OpenCV o. J.a, Abschn. „Marker Detection“). Ein ArUco-Marker taugt deshalb als Passmarke, die ein Programm ohne Hilfe findet [KI-Ergänzung].

**Wörterbuch:** Ein Wörterbuch ist ein fester Satz von Markern gleicher Größe. `DICT_4X4_50` enthält 50 Marker mit $4 \times 4$ Bits und ist die Voreinstellung des Detektors (OpenCV o. J.b). Ein kleines Wörterbuch und große Marker vergrößern den Abstand zwischen den Mustern; die Marker werden dadurch seltener verwechselt (University of Melbourne o. J., mit Verweis auf die Anleitung von OpenCV).

**Homographie:** Eine Homographie ist die Umrechnung zwischen zwei Ebenen, hier zwischen der Bildebene der Kamera und der Grundplatte. Vier Passmarken liefern 16 Punktpaare aus Bildpunkt und Plattenpunkt; daraus rechnet OpenCV die Homographie [KI-Ergänzung].

**Kontrollpunkt:** Ein Kontrollpunkt ist ein Punkt mit bekannter Lage, der keine Passmarke ist. An mindestens fünf Kontrollpunkten darf der errechnete Ort höchstens $\qty{3}{\milli\metre}$ vom wahren abweichen (Unger 2026a, T3).

**Kinematik:** Die Kinematik beschreibt, wie Gelenkwinkel und Ort zusammenhängen, ohne nach Kräften zu fragen. Vorwärts rechnet sie von den Winkeln zum Ort, rückwärts vom Ort zu den Winkeln. Die Rückwärtsrechnung heißt auch inverse Kinematik [KI-Ergänzung].

Die Seitenansicht zeigt den Arm in der Ebene, in der er sich hebt und streckt (Schema mit frei gewählten Längen und Winkeln [KI-Ergänzung]):

![Seitenansicht des Arms mit Winkeln und Längen](../images/lernen/rc-servo-kinematik-aruco-erklaeren-seitenansicht.svg){.hoch}

**So liest man die Seitenansicht:** Die Drehachse steht senkrecht auf der Grundplatte. Von der Schulter führt der Oberarm zum Ellbogen, der Unterarm weiter zum Handgelenk und der Greifer von dort zum Greifpunkt P. Orange sind die Größen, die gemessen oder gerechnet werden.

Die Größen der Seitenansicht [KI-Ergänzung]:

| Zeichen | Bedeutung |
|-------|------------------------------------------------------|
| $\theta$ | Drehwinkel um die Drehachse, in der Draufsicht gemessen |
| $\alpha$ | Winkel des Oberarms zur Waagerechten |
| $\beta$ | Winkel des Unterarms zur Waagerechten; negativ, wenn er nach unten zeigt |
| $h_0$ | Höhe der Schulter über der Grundplatte |
| $r_0$ | waagerechter Abstand der Schulter von der Drehachse |
| $L_1$, $L_2$ | Länge von Oberarm und Unterarm, von Gelenkmitte zu Gelenkmitte |
| $d$ | waagerechter Abstand vom Handgelenk zum Greifpunkt |
| $e$ | Strecke, um die der Greifpunkt unter dem Handgelenk hängt |
| $r$, $z$ | Ausladung (Abstand von der Drehachse) und Höhe des Greifpunkts über der Grundplatte |

**Zylinderkoordinaten:** Die Drehachse dreht die ganze Seitenansicht um den Winkel $\theta$. In der Armebene bleiben dadurch nur zwei Größen übrig: die Ausladung $r$ und die Höhe $z$ [KI-Ergänzung].

**Parallelogramm:** Die Fotos des Arms zeigen am Oberarm zwei parallele Stäbe und am Ellbogen eine Dreieckslasche (Unger 2026b). Solche Parallelstäbe halten den Greifer waagerecht, egal wie der Arm steht [KI-Ergänzung]. Dazu kommt eine Annahme [KI-Ergänzung]: Ein Armservo stellt den Oberarm, das andere stellt über Koppelstangen den Unterarm gegen die Waagerechte. Dann bleibt $\beta$ gleich, wenn sich nur der Oberarm hebt. Welches der beiden Armservos an Kanal 1 und 2 (Unger 2026a, R13) den Oberarm bewegt, ist ebenfalls offen.

Die Draufsicht zeigt, wie Kalibrierfeld und Arm zueinander liegen (Vorschlag für die Skizze nach T5 [KI-Ergänzung]):

![Draufsicht: Kalibrierfeld, Koordinaten und Lage des Arms](../images/lernen/rc-servo-kinematik-aruco-erklaeren-draufsicht.svg){.hoch}

**So liest man die Draufsicht:** Der Ursprung O liegt im Schnitt von Grundlinie und Mittellinie. Die x-Achse zeigt nach rechts, die y-Achse vom Arm weg. Der Arm steht unterhalb des Blatts; seine Drehachse D liegt auf der verlängerten Mittellinie im Abstand $a$ von der Grundlinie. Die Quadrate ID 0 bis ID 3 sind die Passmarken, P1 bis P5 die Kontrollpunkte, K ist ein Kegel.

So hängen die Begriffe zusammen:

![Concept Map: vom Kegel auf der Grundplatte bis zum Greifer am Zielpunkt](../images/lernen/rc-servo-kinematik-aruco-erklaeren-conceptmap.svg){.hoch}

**So liest man die Concept Map:** Oben stehen die drei Dinge, die die Kamera sieht: Kegel, Passmarken und Kontrollpunkte. Die Homographie macht aus einem Bildpunkt einen Plattenpunkt. Die Rückwärtsrechnung braucht dazu den Abstand $a$ und die Armlängen und liefert die Winkel. Die Kalibrierung macht aus jedem Winkel eine Pulsbreite. Orange sind die Stellen, an denen geprüft werden muss.

## 3 Ursache und Wirkung

Die Wirkkette zeigt vier Abläufe:

![Wirkkette: Kamera einmessen, Kegel anfahren, Störung durch die Höhe und Kontrolle am Greifer](../images/lernen/rc-servo-kinematik-aruco-erklaeren-wirkkette.svg){.hoch}

**So liest man die Wirkkette:** Zeile 1 läuft einmal und gilt, solange Kamera, Arm und Passmarken ihre Lage zueinander behalten (Unger 2026a, A5). Zeile 2 läuft für jeden Kegel. Zeile 3 zeigt, was die Höhe über der Platte stört. Zeile 4 gleicht aus, dass die Servos ihre Stellung nicht melden.

**Zeile 1, Einmessen:** Das gedruckte Feld liegt auf der Grundplatte. Die Kamera sieht die vier Passmarken, und der Detektor liefert ihre Ecken in Pixeln. Weil die Plattenkoordinaten derselben Ecken bekannt sind, lässt sich die Homographie rechnen. Die Kontrollpunkte zeigen danach, ob sie stimmt: Der errechnete Ort darf höchstens $\qty{3}{\milli\metre}$ vom wahren abweichen (Unger 2026a, T3).

**Zeile 2, vom Standpunkt zum Plattenpunkt:** Die Erkennung liefert den Standpunkt des Kegels in Pixeln, die Homographie macht daraus den Plattenpunkt $(x \mid y)$ in mm. Das Feld zählt ab dem Ursprung O, die Kinematik ab der Drehachse D. Steht der Arm wie in der Draufsicht, liegt D im Feld bei $(0 \mid -a)$. Von der Drehachse aus gesehen hat der Plattenpunkt deshalb die Koordinaten $x$ und $y + a$ [KI-Ergänzung]. Daraus folgen Ausladung und Drehwinkel:

$$
r = \sqrt{x^2 + (y + a)^2}, \qquad \theta = \mathrm{atan2}(y + a,\; x)
$$

Die Funktion atan2 ist ein Arkustangens mit zwei Eingaben. Sie erkennt am Vorzeichen beider Eingaben, in welchem Viertel der Winkel liegt. Geradeaus, also entlang der Mittellinie, ist $\theta = \qty{90}{\degree}$.

**Zeile 2, vom Plattenpunkt zu den Winkeln:** Gegeben sind jetzt $r$ und die Greifhöhe $z$, gesucht sind $\alpha$ und $\beta$. Die Rechnung geht in drei Schritten [KI-Ergänzung]:

1. Greifer und Sockel abziehen: $r' = r - r_0 - d$ und $z' = z - h_0 + e$. Übrig bleibt die Lage des Handgelenks, von der Schulter aus gesehen. Seine Entfernung von der Schulter ist $c = \sqrt{r'^2 + z'^2}$.
2. Schulter, Ellbogen und Handgelenk bilden ein Dreieck mit den Seiten $L_1$, $L_2$ und $c$. Der Kosinussatz liefert aus drei Seiten eines Dreiecks einen seiner Winkel. Damit folgt $\alpha = \mathrm{atan2}(z', r') + \arccos\frac{L_1^2 + c^2 - L_2^2}{2 L_1 c}$.
3. Vom Ellbogen zum Handgelenk: $\beta = \mathrm{atan2}(z' - L_1 \sin\alpha,\; r' - L_1 \cos\alpha)$.

Erreichbar ist ein Punkt nur, wenn $c$ nicht größer ist als $L_1 + L_2$. Sonst hat der Arkuskosinus keine Lösung, und die Software muss einen Fehler melden [KI-Ergänzung].

**Zeile 2, die Gegenprobe vorwärts:** Jedes Armstück trägt einen waagerechten Anteil bei, nämlich Länge mal Kosinus des Winkels, und einen senkrechten, nämlich Länge mal Sinus. Die Anteile werden addiert [KI-Ergänzung]:

$$
r = r_0 + L_1 \cos\alpha + L_2 \cos\beta + d
$$

$$
z = h_0 + L_1 \sin\alpha + L_2 \sin\beta - e
$$

Weil der Greifer waagerecht bleibt, zählt $d$ ganz zur Ausladung und $e$ ganz zur Höhe. Setzt man die Winkel aus der Rückwärtsrechnung hier ein, müssen wieder $r$ und $z$ herauskommen.

**Zeile 2, von den Winkeln zu den Pulsbreiten:** Nullpunkt und Drehrichtung jedes Servos sind unbekannt, bis sie gemessen sind. Zwei bekannte Stellungen je Achse legen eine Gerade fest, die aus einem Winkel eine Pulsbreite macht [KI-Ergänzung]. Diese Messung gehört zur offenen Frage nach Pulsbreiten und Winkelbereich jeder Achse (Unger 2026a, O5).

**Zeile 3, Störung durch die Höhe:** Die Homographie gilt nur für die Ebene der Grundplatte. Ein Punkt über der Platte erscheint im Bild weiter außen, als er steht. Mit Kamerahöhe $H$, Höhe $h$ des Punkts und Abstand $r$ von der Bildmitte gilt für den Versatz $\Delta r = r \cdot h / (H - h)$ (Unger 2026a, Kasten „Der Standpunkt ist nicht die Bildmitte des Kegels“). Das betrifft die Spitze eines Kegels, der $\qty{24}{\milli\metre}$ hoch ist (Unger 2026a, R9), und ebenso einen Marker am Greifer [KI-Ergänzung]. Die Umrechnung muss diesen Versatz berücksichtigen (Unger 2026a, T4).

**Zeile 4, Kontrolle:** Ein ArUco-Marker am Greifer zeigt der Kamera, wo der Greifer wirklich steht. Der Vergleich mit dem gerechneten Ort ergibt die Abweichung. Fährt der Arm dieselbe Position viele Male an, zeigt die Streuung dieser Orte die Wiederholgenauigkeit (Unger 2026a, M4). Die Anforderung nennt dafür Marken auf dem Millimeterblock; der Marker am Greifer wäre ein zweiter Weg zum selben Kennwert [KI-Ergänzung].

## 4 Beispiel oder Messung

Dieser Abschnitt enthält keine Messung am Aufbau, sondern zwei hypothetische Beispielrechnungen, den Vorschlag für das Kalibrierfeld mit einer Prüfung per Skript und die Liste der Messungen, die noch fehlen.

**Beispielrechnung 1, vorwärts und zurück:** Die Rechnung nutzt angenommene Maße, keine gemessenen [KI-Ergänzung]:

| Größe | Wert |
|--------------|------------------------------|
| $h_0$ | $\qty{60}{\milli\metre}$ |
| $L_1$, $L_2$ | je $\qty{80}{\milli\metre}$ |
| $d$ | $\qty{60}{\milli\metre}$ |
| $r_0$, $e$ | $\qty{0}{\milli\metre}$ |
| $\alpha$, $\beta$ | $\qty{60}{\degree}$, $\qty{-30}{\degree}$ |

Vorwärts ergibt das:

$$
r = \qty{80}{\milli\metre} \cdot \num{0,5} + \qty{80}{\milli\metre} \cdot \num{0,866} + \qty{60}{\milli\metre} = \qty{169,3}{\milli\metre}
$$

$$
z = \qty{60}{\milli\metre} + \qty{80}{\milli\metre} \cdot \num{0,866} - \qty{80}{\milli\metre} \cdot \num{0,5} = \qty{89,3}{\milli\metre}
$$

Rückwärts zur Probe: Aus $r$ und $z$ folgen $r' = \qty{109,3}{\milli\metre}$, $z' = \qty{29,3}{\milli\metre}$ und $c = \qty{113,1}{\milli\metre}$. Der erste Teil des Winkels ist $\mathrm{atan2}(z', r') = \qty{15}{\degree}$. Weil $L_1$ und $L_2$ gleich lang sind, kürzt sich der Bruch im zweiten Teil zu $\frac{c}{2 L_1}$, also $\arccos\frac{\num{113,1}}{160} = \qty{45}{\degree}$. Zusammen ergibt das $\alpha = \qty{60}{\degree}$. Schritt 3 liefert $\beta = \mathrm{atan2}(\num{-40},\; \num{69,3}) = \qty{-30}{\degree}$. Die Rechnung führt also zu den Ausgangswinkeln zurück.

**Beispielrechnung 2, vom Feld zum Arm:** Der Abstand $a = \qty{45}{\milli\metre}$ ist angenommen [KI-Ergänzung]. Der Kegel K steht wie in der Draufsicht bei $(-60 \mid 110)$. Dann ist $y + a = \qty{155}{\milli\metre}$, also $r = \sqrt{60^2 + 155^2}\,\unit{\milli\metre} = \qty{166,2}{\milli\metre}$ und $\theta = \qty{111,2}{\degree}$. Der Arm muss sich von der Mittellinie aus etwas nach links drehen.

**Vorschlag, das Kalibrierfeld:** Das Kalibrierfeld ist ein Blatt mit vier ArUco-Markern als Passmarken in den Ecken [KI-Ergänzung]. Es gibt das Feld in zwei Größen, beide mit dem Wörterbuch `DICT_4X4_50`. Die Mitten der Passmarken in mm stehen in der Datei `scripts/aruco-layout.json`:

| Passmarke | Lage | A4, Kante $\qty{30}{\milli\metre}$ | A3, Kante $\qty{40}{\milli\metre}$ |
|--------|--------------|----------------|----------------|
| ID 0 | oben links | $(-120 \mid 160)$ | $(-180 \mid 240)$ |
| ID 1 | oben rechts | $(120 \mid 160)$ | $(180 \mid 240)$ |
| ID 2 | unten rechts | $(120 \mid 25)$ | $(180 \mid 30)$ |
| ID 3 | unten links | $(-120 \mid 25)$ | $(-180 \mid 30)$ |

Die Ecken einer Passmarke liegen eine halbe Kantenlänge neben ihrer Mitte. Der Detektor liefert sie in der Folge oben links, oben rechts, unten rechts, unten links. In derselben Folge stehen sie in der Layout-Datei.

Die Kontrollpunkte des Felds in mm:

| Blatt | Kontrollpunkte |
|-----|----------------------------------------------------------|
| A4 | P1 $(0 \mid 50)$, P2 $(0 \mid 100)$, P3 $(-70 \mid 75)$, P4 $(70 \mid 75)$, P5 $(0 \mid 135)$ |
| A3 | P1 $(0 \mid 50)$, P2 $(0 \mid 100)$, P3 $(0 \mid 150)$, P4 $(0 \mid 200)$, P5 $(-100 \mid 75)$, P6 $(100 \mid 75)$, P7 $(-100 \mid 175)$, P8 $(100 \mid 175)$ |

Das Feld ist nur schwarz und grau gedruckt, damit die Farberkennung der Kegel nicht darauf anspricht.

Ein drittes Blatt enthält 18 Marker zum Ausschneiden, etwa für den Greifer. Jede Nummer kommt nur einmal vor, und keine steht zugleich auf dem Kalibrierfeld:

| Kante | Nummern | Anzahl |
|------------|----------------|--------|
| $\qty{15}{\milli\metre}$ | ID 10 bis 14 | 5 |
| $\qty{20}{\milli\metre}$ | ID 15 bis 18 | 4 |
| $\qty{25}{\milli\metre}$ | ID 19 bis 22 | 4 |
| $\qty{30}{\milli\metre}$ | ID 23 bis 25 | 3 |
| $\qty{40}{\milli\metre}$ | ID 26 und 27 | 2 |

**Prüfung per Skript, keine Messung:** Das Skript `scripts/aruco_pruefen.py` rastert die fertigen PDFs, sucht die Marker und stellt eine schräge Kamerasicht nach. Ergebnis vom 05.12.2026 [KI-Ergänzung]:

| Prüfung | A4 | A3 |
|------------------------------------------|------------|------------|
| Passmarken im PDF erkannt | 4 von 4 | 4 von 4 |
| größte Abweichung einer Ecke im PDF | $\qty{0,28}{\milli\metre}$ | $\qty{0,28}{\milli\metre}$ |
| größter Fehler an einem Kontrollpunkt, Kamerabild $640 \times 480$ | $\qty{0,35}{\milli\metre}$ | $\qty{0,33}{\milli\metre}$ |
| größter Fehler an einem Kontrollpunkt, Kamerabild $1280 \times 720$ | $\qty{0,22}{\milli\metre}$ | $\qty{0,21}{\milli\metre}$ |
| Kante einer Passmarke im Kamerabild, in Pixeln | 42 und 73 | 41 und 70 |

Auf dem dritten Blatt wurden alle 18 Marker erkannt. Die größte Abweichung einer Kante beträgt $\qty{0,17}{\milli\metre}$.

**Vorgeschlagener Versuch, Feld aufstellen:**

1. Mit $\qty{100}{\percent}$ drucken („tatsächliche Größe“), nicht „an Seite anpassen“.
2. Das Kontrollmaß auf dem Blatt nachmessen. Es muss $\qty{100}{\milli\metre}$ lang sein.
3. Das Blatt plan auf die Grundplatte kleben, die gestrichelte Verlängerung der Mittellinie auf die Drehachse des Arms gerichtet.
4. Den Abstand $a$ von der Drehachse zur Grundlinie messen.
5. Die Kontrollpunkte nach T3 prüfen: errechneten Ort mit dem Aufdruck vergleichen.

**Vorgeschlagene Messung, Längen des Arms:** Die Kinematik braucht sechs Längen. Gemessen wird von Gelenkmitte zu Gelenkmitte, mit dem Messschieber auf $\qty{0,5}{\milli\metre}$ genau [KI-Ergänzung]:

| Zeichen | Von … bis | Wert |
|------|--------------------------------------------------|----------|
| $h_0$ | Grundplatte bis Mitte Schulterdrehpunkt (unteres Lager des Oberarms) | |
| $L_1$ | Schulterdrehpunkt bis Ellbogendrehpunkt | |
| $L_2$ | Ellbogendrehpunkt bis Handgelenk (Lager an der Greiferplatte) | |
| $d$ | Handgelenk bis Greifpunkt zwischen den Backen, waagerecht | |
| $e$ | Handgelenk bis Unterkante der Backen, senkrecht | |
| $r_0$ | Drehachse (Mitte der Alu-Nabe am MG996R) bis Schulterdrehpunkt, waagerecht | |

> [!tip] Lochabstand messen
>
> Von der linken Kante der einen Schraube bis zur linken Kante der anderen messen. Dann stimmt der Abstand der Mitten, ohne dass man die Mitte treffen muss.

Das Maßbild von Waveshare nennt $\qty{86,2}{\milli\metre}$ am Oberarm und $\qty{167}{\milli\metre}$ vom Ellbogen bis zur Greiferspitze (Waveshare o. J.a, Maßbild). Vermutlich ist das erste Maß $L_1$; das zweite taugt nur als Kontrolle für $L_2 + d$ [KI-Ergänzung]. Beide ersetzen die eigene Messung nicht.

**Vorgeschlagene Messung, Pulsbreiten:** Gesucht ist je Stellung die Pulsbreite in $\unit{\micro\second}$. Das ist die Messung zu den offenen Punkten O5 und O6 (Unger 2026a); die Stellungen sind ein Vorschlag [KI-Ergänzung]:

| Achse | Stellung | Pulsbreite |
|----------|------------------------------------------------|----------|
| Drehachse | Arm zeigt geradeaus, $\theta = \qty{90}{\degree}$ | |
| Drehachse | Arm zeigt nach links, $\theta = \qty{180}{\degree}$ | |
| Oberarm | senkrecht, $\alpha = \qty{90}{\degree}$ | |
| Oberarm | nach vorn geneigt, $\alpha = \qty{45}{\degree}$ | |
| Unterarm | waagerecht, $\beta = \qty{0}{\degree}$ | |
| Unterarm | nach unten geneigt, $\beta = \qty{-30}{\degree}$ | |
| alle drei | kleinste und größte Pulsbreite, bevor die Mechanik anschlägt | |
| Greifer | offen und geschlossen, dazu die Öffnungsweite | |

Derselbe Versuch klärt die Annahme zum Parallelogramm: nur ein Armservo bewegen und beobachten, ob der Unterarm seinen Winkel zur Grundplatte behält.

## 5 Grenzen

Grenzen des Wegs [KI-Ergänzung]:

- **Soll statt Ist:** Die Rechnung liefert den Ort, an dem der Greifer stehen soll. Weil die Servos nichts zurückmelden, bleibt offen, ob er dort steht.
- **Winkelfehler wirkt als Bogen:** Ein Fehler von $\qty{1}{\degree}$ verschiebt den Greifer bei $\qty{170}{\milli\metre}$ Ausladung um rund $\qty{3}{\milli\metre}$, denn $\qty{170}{\milli\metre} \cdot \frac{\pi}{180} \approx \qty{3}{\milli\metre}$. Je weiter der Arm ausfährt, desto größer wird der Fehler. Er muss kleiner bleiben als das Spiel des Greifers (Unger 2026a, B4).
- **Spiel und Durchbiegung:** Getriebespiel und die Last am Greifer kommen dazu. Waveshare stuft den Bausatz selbst als Einsteigergerät ein, mit dem keine Präzisionssteuerung möglich ist (Waveshare o. J.b, FAQ).
- **Eine Ebene:** Die Homographie gilt nur für die Grundplatte. Bei $\qty{400}{\milli\metre}$ Kamerahöhe und $\qty{200}{\milli\metre}$ Abstand von der Bildmitte erscheint ein Punkt in $\qty{20}{\milli\metre}$ Höhe rund $\qty{10,5}{\milli\metre}$ zu weit außen (hypothetische Rechnung mit der Formel aus Abschnitt 3).
- **Keine Verzeichnung:** Die Homographie kennt keine Verzeichnung des Objektivs. Wie groß der Fehler am Bildrand ist, zeigen erst die Kontrollpunkte.
- **Nachgestellte Kamera:** Die Prüfung per Skript rechnet ohne Verzeichnung, ohne ungleiches Licht und ohne gewelltes Papier. Die Kamera hängt senkrecht über der Arbeitsfläche und hat einen festen Fokus (Unger 2026a, R8); die Schärfe lässt sich also nur über den Abstand ändern. Die Prüfung zeigt deshalb nur, dass Blatt, Layout-Datei und Rechnung zusammenpassen.
- **Lage des Markers im Raum:** Soll die Lage eines Markers im Raum bestimmt werden, nimmt die Anleitung von OpenCV die Funktion `solvePnP()`. Sie braucht die Kameramatrix und die Verzeichnungswerte aus einer Kamerakalibrierung (OpenCV o. J.a, Abschn. „Pose Estimation“). Die ältere Funktion `estimatePoseSingleMarkers()` gibt es nach einem Forumsbeitrag seit Version 4.7 nicht mehr (Stack Overflow 2023).
- **Modell des Arms:** Stellt das zweite Armservo den Unterarm nicht gegen die Waagerechte, sondern gegen den Oberarm, gelten die Formeln für $\beta$ nicht.
- **Tiefenkamera:** Eine Tiefenkamera misst zu jedem Bildpunkt den Abstand. Hier bringt sie wenig, weil alle Kegel auf der Grundplatte stehen und ihre Höhe bekannt ist. Sinnvoll würde sie erst bei gestapelten oder verschieden hohen Objekten.

## 6 Anwendung

**Antwort auf die Leitfrage:** Der Arm findet den Kegel über zwei Umrechnungen. Die Kamera sagt über die Homographie, wo der Kegel auf der Grundplatte steht. Die Kinematik sagt, welche Winkel den Greifer dorthin bringen. Was die Servos nicht melden, misst die Kamera am Marker des Greifers nach.

Was das für die Anforderungen bedeutet [KI-Ergänzung]:

| Anforderung | Beitrag |
|--------------|--------------------------------------------------|
| T1 | vier ArUco-Marker als Passmarken, Lage in der Layout-Datei |
| T3 | fünf Kontrollpunkte auf A4, acht auf A3 |
| T4 | Versatz durch die Höhe benannt; die Korrektur ist noch zu schreiben |
| T5 | Vorschlag für Nullpunkt und Achsen; die Festlegung steht aus |
| B2, O7 | Rückwärtsrechnung als einer der beiden Wege; die Entscheidung steht aus |
| M4 | Marker am Greifer als zweiter Weg zur Wiederholgenauigkeit |
| O5, O6 | Liste der Stellungen, an denen die Pulsbreiten zu messen sind |

Zwei Skripte erzeugen und prüfen die Blätter. Aufruf im Projektordner:

```bash
.venv/bin/python scripts/aruco_kalibrierfeld.py
.venv/bin/python scripts/aruco_pruefen.py
.venv/bin/python -m unittest discover -s scripts -v
```

Diese Dateien gehören dazu:

| Datei | Inhalt |
|--------------------------------|----------------------------------------|
| `scripts/aruco_kalibrierfeld.py` | erzeugt die drei PDFs und die Layout-Datei |
| `scripts/aruco_pruefen.py` | prüft Erkennung und Maße der PDFs; braucht `pdftoppm` |
| `scripts/test_aruco_kalibrierfeld.py` | Tests ohne Drucker und Kamera |
| `scripts/aruco-layout.json` | Koordinaten aller Passmarken, Ecken und Kontrollpunkte |
| `druck/ArUco-Kalibrierfeld-A4.pdf` | Kalibrierfeld A4 quer |
| `druck/ArUco-Kalibrierfeld-A3.pdf` | Kalibrierfeld A3 quer |
| `druck/ArUco-Greifermarker-A4.pdf` | Marker zum Ausschneiden |

**So arbeitet das Erzeugerskript:** Es prüft zuerst die Maße: genug Passmarken und Kontrollpunkte, alles im Druckbereich, keine Nummer doppelt. Dann holt es sich das Muster jedes Markers von OpenCV, als Feld aus $6 \times 6$ Modulen: vier Bits je Kante und ringsum ein schwarzer Rand. Jedes schwarze Modul setzt es als Rechteck mit festem Maß in mm ins PDF. Dadurch entstehen keine Pixelbilder, die Kanten bleiben scharf und die Maße stimmen. Am Ende schreibt es dieselben Koordinaten in die Layout-Datei, damit Blatt und Bildverarbeitung nicht auseinanderlaufen.

**So arbeitet das Prüfskript:** Es wandelt jedes PDF in ein Rasterbild, lässt den Detektor die Marker suchen und vergleicht die gefundenen Ecken mit der Layout-Datei. Danach stellt es eine schräge Kamerasicht nach: Es verzerrt das Bild perspektivisch, macht es unscharf und verrauscht es. In diesem Bild rechnet es aus den Ecken der Passmarken die Homographie und damit die Kontrollpunkte zurück in mm. Die Strecke zum wahren Ort ist der Fehler der Umrechnung.

## Kernaussagen

1. Die Homographie macht aus einem Bildpunkt einen Punkt der Grundplatte. Sie braucht mindestens vier Passmarken und gilt nur für diese eine Ebene (Unger 2026a, T1 und T4).
2. Kontrollpunkte, die keine Passmarken sind, zeigen, ob die Umrechnung stimmt (Unger 2026a, T3).
3. Die Drehachse trennt die Kinematik: $\theta$ für die Richtung, $r$ und $z$ in der Armebene [KI-Ergänzung].
4. Vorwärts genügen Sinus und Kosinus, rückwärts hilft ein Dreieck mit dem Kosinussatz [KI-Ergänzung].
5. Die Rechnung kennt nur Sollwerte. Erst die Kamera zeigt, wo der Greifer wirklich steht [KI-Ergänzung].

Eselsbrücke [KI-Ergänzung]: Die Kamera sagt wo, die Kinematik sagt wie, der Marker am Greifer sagt, ob es stimmt.

## Verständnisfragen

1. (Grundbegriff) Was beschreiben $r$ und $z$?
2. (Grundbegriff) Worin unterscheiden sich Passmarke und Kontrollpunkt?
3. (Ursache und Wirkung) Was geschieht in Beispielrechnung 1 mit $r$, wenn $\alpha$ von $\qty{60}{\degree}$ auf $\qty{90}{\degree}$ steigt, und warum?
4. (Ursache und Wirkung) Ein Kegel steht auf einem $\qty{20}{\milli\metre}$ hohen Podest. Warum liefert die Homographie einen falschen Ort, und in welche Richtung?
5. (Übertragung) In der Werkstatt wird die Frontkamera eines Fahrzeugs nach dem Scheibentausch neu kalibriert. Dazu steht eine Kalibriertafel in festem Abstand vor dem Fahrzeug, ausgerichtet an seiner Längsachse. Welche Rolle spielt die Tafel, verglichen mit dem Kalibrierfeld, und was folgt, wenn sie $\qty{20}{\milli\metre}$ seitlich versetzt steht?

## Mindmap

![Mindmap: vom Bild zum Greifer](../images/lernen/rc-servo-kinematik-aruco-erklaeren-mindmap.svg){.hoch}

**So liest man die Mindmap:** In der Mitte steht das Thema. Die sechs Äste folgen gegen den Uhrzeigersinn dem Weg der Erklärung: Passmarken, Homographie, Kontrollpunkte, Kinematik, Kalibrierung und Grenzen. An jedem Ast hängen die Schlüsselwörter, die man dazu wissen muss.

## Musterantworten

1. $r$ ist der Abstand des Greifpunkts von der Drehachse, $z$ seine Höhe über der Grundplatte (Abschnitt 2).
2. Aus den Passmarken wird die Umrechnung gerechnet, an den Kontrollpunkten wird sie geprüft. Ein Kontrollpunkt darf deshalb keine Passmarke sein, sonst prüft die Umrechnung sich selbst (Abschnitt 2; Unger 2026a, T1 und T3).
3. Der Anteil $L_1 \cos\alpha$ fällt von $\qty{40}{\milli\metre}$ auf null, weil der Oberarm senkrecht steht. Die Ausladung sinkt dadurch um $\qty{40}{\milli\metre}$ auf $\qty{129,3}{\milli\metre}$ (Abschnitte 3 und 4).
4. Die Homographie gilt nur für die Ebene der Grundplatte. Der Kegel steht höher, die Kamera sieht ihn schräg, und er erscheint weiter außen, von der Bildmitte weg. Bei $\qty{400}{\milli\metre}$ Kamerahöhe und $\qty{200}{\milli\metre}$ Abstand sind das rund $\qty{10,5}{\milli\metre}$ (Abschnitte 3 und 5; Unger 2026a, T4).
5. Die Tafel ist die Passmarke des Fahrzeugs: ein Zeichen mit bekannter Lage, an dem die Kamera ihr Koordinatensystem ausrichtet. Steht sie versetzt, übernimmt die Kamera den Versatz als Fehler ihrer Blickrichtung. Hypothetische Rechnung: Bei $\qty{1500}{\milli\metre}$ Abstand der Tafel entsprechen $\qty{20}{\milli\metre}$ einem Winkel von rund $\qty{0,76}{\degree}$. In $\qty{50}{\metre}$ Entfernung sind das rund $\qty{0,67}{\metre}$ seitlich, weil ein Winkelfehler als Bogen wirkt (Abschnitt 5) [KI-Ergänzung].

# Quellen

Loviscach, J. (o. J.): *Projekt 2: RC-Servo-Roboterarm.* Aufgabenstellung, Wintersemester 2026/27, 1 S. Bielefeld. Datei `RC-Servo-Roboterarm.pdf`. Online unter [j3l7h.de](https://j3l7h.de/lectures/2627ws/Projekt_2/RC-Servo-Roboterarm.pdf). Abgerufen am 03.12.2026.

OpenCV (o. J.a): *Detection of ArUco Markers.* Anleitung, OpenCV 4.13.0. Online unter [docs.opencv.org, Anleitung](https://docs.opencv.org/4.13.0/d5/dae/tutorial_aruco_detection.html). Abgerufen am 05.12.2026.

OpenCV (o. J.b): *cv::aruco::ArucoDetector Class Reference.* OpenCV 4.13.0. Online unter [docs.opencv.org, Klassenbeschreibung](https://docs.opencv.org/4.13.0/d2/d1a/classcv_1_1aruco_1_1ArucoDetector.html). Abgerufen am 05.12.2026.

Stack Overflow (2023): *Why OpenCV 4.7.0 removed estimatePoseSingleMarkers?* Forumsbeitrag, Frage 76515924, gelesen in der Kopie von [kiwix.lema.org](https://kiwix.lema.org/stackoverflow.com_en_all_2023-11/questions/76515924/why-opencv-4-7-0-removed-estimateposesinglemarkers), Stand 11/2023. Abgerufen am 05.12.2026.

Unger, J. (2026a): *RC-Servo-Roboterarm – Anforderungen.* Projektunterlage, Projekt RC-Servo-Roboterarm, Datei `rc-servo-anforderungen.md`, Stand 03.12.2026.

Unger, J. (2026b): *Waveshare-Arm auf dem Arbeitstisch.* Eigene Fotos, drei Aufnahmen vom 05.12.2026, Dateien `IMG_8038.jpg` bis `IMG_8040.jpg`. Projekt RC-Servo-Roboterarm.

University of Melbourne (o. J.): *ArUco Marker Detection.* Kursunterlage ASClinic. Online unter [people.eng.unimelb.edu.au](https://people.eng.unimelb.edu.au/pbeuchat/asclinic/software/building_block_aruco_detection.html). Abgerufen am 05.12.2026.

Waveshare (o. J.a): *Robot Arm for Pi. 4-DOF Metal Robot Arm Kit for Raspberry Pi.* Produktseite mit Maßbild „Abmessungen“. Online unter [waveshare.com](https://www.waveshare.com/robot-arm-for-pi.htm). Abgerufen am 05.12.2026.

Waveshare (o. J.b): *Robot Arm for Pi.* Waveshare Wiki, Abschnitt FAQ. Online unter [waveshare.com/wiki](https://www.waveshare.com/wiki/Robot_Arm_for_Pi). Abgerufen am 05.12.2026.
