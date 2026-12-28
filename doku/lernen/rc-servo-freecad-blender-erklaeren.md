---
titel: "FreeCAD, Blender und Three.js am Roboterarm"
untertitel: "Konstruieren, zeigen, rechnen und lernen lassen"
typ: referenz
tags: [roboterarm, freecad, blender, threejs, animation, simulation, deep-learning]
verwandt: ["[[rc-servo-lernschritt-erklaeren]]", "[[Robotikteile-konstruieren]]"]
status: entwurf
toc: false
---

# FreeCAD, Blender und Three.js am Roboterarm

**KI:** Claude Opus 5.6 · **Version:** 2026-12-28

**Leitfrage:** Welches Programm brauchst du wofür, und woher weiß der Arm, wie er sich bewegen soll?

**Kurze Antwort:** FreeCAD baut Teile, die passen. Blender macht Bilder und Filme, die gut aussehen. Three.js macht eine Seite, auf der du selbst drehst. Die Bewegung gibst du vor (Animation), lässt sie ausrechnen (Simulation) oder lässt sie aus Beispielen lernen (Deep Learning).

Aussagen mit Quelle stehen mit Kurzbeleg im Text. Alle übrigen Erklärungen, Vergleiche und Fragen sind [KI-Ergänzung].

## Wofür braucht man das?

Der Greifer soll neue Backen bekommen, die genau auf deine Spielkegel passen. Bevor du druckst, willst du vier Dinge wissen. Für jede Frage gibt es ein eigenes Werkzeug:

| Frage | In der Werkstatt | Am Rechner |
|:------------------------------|:--------------------------------|:------------------------------|
| Passt das Teil? | Zeichnung mit Maßen | FreeCAD |
| Wie sieht es fertig aus? | Film für den Kunden | Blender |
| Wie bewegt es sich? | Schnittmodell zum Kurbeln | Three.js, HTML-Seite |
| Hält es die Last? | Probefahrt mit Beladung | Simulation |

**Wo der Vergleich endet:** Ein Schnittmodell aus Metall zeigt das echte Getriebe. Ein 3D-Modell zeigt nur, was du eingegeben hast, auch ein falsches Maß.

## FreeCAD: für alles, was passen muss

- **Greifer:** Backen, die auf deine Spielkegel ($\qtyproduct{24 x 12}{\milli\metre}$) zugeschnitten sind.
- **Halter:** für Servos oder den XIAO. Die Webcam bleibt, wie sie ist, solange das Projekt läuft, weil alles auf ihre Höhe eingestellt ist.
- **Gehäuse:** KiCad gibt deine Knotenplatine als STEP-Datei aus. In FreeCAD baust du das Gehäuse darum herum, mit passenden Bohrungen und Ausschnitten.
- **SO(101)-Arm:** Die Druckdateien gibt es fertig. FreeCAD brauchst du nur, wenn du Teile anpassen willst.

Passt ein Teil nach dem Probedruck nicht, änderst du ein Maß, und das Modell rechnet sich neu. In der Fachsprache heißt das **parametrisch**: Das Modell merkt sich nicht nur die Form, sondern auch die Maße dahinter. An deinem Arm siehst du das in `Roboterarm-17257.FCStd` in der Tabelle „Masse“.

> [!warning] SO(101) auf dem Anycubic Mega S
>
> Die beiden fertigen Druckplatten brauchen ein Bett von $\qtyproduct{220 x 220}{\milli\metre}$ oder $\qtyproduct{205 x 250}{\milli\metre}$ (TheRobotStudio o. J.). Dein Mega S hat $\qtyproduct{210 x 210}{\milli\metre}$ (Anycubic o. J.). Drucke deshalb die Einzelteile aus `STL/SO101/Individual`, und davor die Passlehre aus `STL/Gauges`.

## Blender: für alles, was gut aussehen soll

- schöne Bilder des Arms für Doku, Präsentation oder GitHub
- Animationen, die zeigen, wie sich die Achsen bewegen
- frei geformte Dinge wie Figuren

So sieht das bei dir aus:

![Beide Bilder kommen aus Blender. Links der Arm nach deinen Maßen, rechts das Zahnradpaar aus getriebe.py.](../images/lernen/rc-servo-freecad-blender-erklaeren-blender.jpg){width=100%}

## So greift es ineinander

Von deinem Original in FreeCAD führen drei Wege weiter:

![Drucken, zeigen, selbst bewegen. Auf den Pfeilen steht das Dateiformat.](../images/lernen/rc-servo-freecad-blender-erklaeren-wege.svg){.hoch}

**Warum nur in diese Richtung?** STEP überträgt genaue Körper, zum Beispiel „Bohrung mit $\qty{3}{\milli\metre}$ Durchmesser“. STL und glTF übertragen nur ein Netz aus kleinen Dreiecken. Das ist wie ein Gipsabdruck: Die Form ist da, die Maßzahlen und Bauschritte sind weg. Deshalb bleibt FreeCAD immer dein Original. Ändert sich ein Maß, änderst du es dort und gibst das Netz neu aus.

## Die Seite zum Selbstbewegen

Die HTML-Seite ist eine Schleife aus drei Schritten:

![Beispiel für Achse 0. Der Winkel steht so in deiner Messtabelle.](../images/lernen/rc-servo-freecad-blender-erklaeren-regler.svg){.hoch}

1. **Regler:** Du stellst die Pulsbreite in $\unit{\micro\second}$ ein, wie am echten Servo.
2. **Rechnung:** JavaScript macht daraus einen Winkel. In `Roboterarm-17257-Simulation.html` stecken dafür 50 Stützstellen aus deinen Messtabellen für Achse 0 bis 2 (Unger 2026a).
3. **Zeichnung:** Die kostenlose Bibliothek Three.js dreht die Teile und zeichnet das Bild sofort neu.

Alles liegt in einer einzigen HTML-Datei, deshalb brauchst du zum Öffnen nur einen Browser.

**HTML oder Blender?**

- **HTML:** Der Betrachter bewegt selbst. Das ist gut zum Verstehen und Ausprobieren. Später kann die Seite auch die Stellung des echten Arms live zeigen.
- **Blender:** Es entsteht ein fertiger Film mit echt wirkendem Metall und Licht.
- **Beides zusammen:** Ein Modell aus Blender lässt sich als glTF speichern und in eine HTML-Seite einbauen. Auch Keyframe-Animationen gehen dabei mit (Blender o. J.).

## So animierst du in Blender

### Getriebe

Du drehst nur das Antriebsrad. Das zweite Rad bekommt eine Formel, in Blender heißt sie **Driver**. In `getriebe.py` hat das kleine Rad 18 und das große 36 Zähne:

$$\text{Winkel}_2 = -\,\text{Winkel}_1 \cdot \frac{18}{36}$$

Drehst du das kleine Rad um $\qty{90}{\degree}$, dreht sich das große um $\qty{-45}{\degree}$. Das Minus steht für die Gegenrichtung. Im Skript kommt noch ein fester Startwinkel dazu, damit Zahn und Lücke zueinander passen.

### Greifarm

Üblich ist eine Kette: Sockel → Oberarm → Unterarm → Greifer. Jedes Teil hängt am vorherigen und macht dessen Bewegung mit. Du legst Stellungen zu bestimmten Zeitpunkten fest, die **Keyframes**, und Blender rechnet die Bewegung dazwischen.

Dein Arm ist ein Sonderfall, weil ein Gestänge den Greifer waagerecht hält. Deshalb hängen die Glieder in `Roboterarm-17257.blend` nicht aneinander, sondern folgen Formeln. Du verstellst nur vier Werte am Objekt „Steuerung“: Drehen, Oberarm, Unterarm und Backen.

### Starten auf dem Mac

**Getriebe:**

1. Blender öffnen, oben auf **Scripting** klicken.
2. **Open** wählen, `getriebe.py` laden und auf das Dreieck (**Run Script**) drücken.
3. Maus über die 3D-Ansicht halten, **Leertaste** drücken.
4. Film speichern: **Render > Render Animation**. Er landet auf dem Schreibtisch.

**Roboterarm:** `Roboterarm-17257.blend` öffnen und die **Leertaste** drücken. Der Film landet neben der Datei. Zähnezahl, Kegelorte und Winkel stehen jeweils oben im Skript.

## Animation, Simulation, Deep Learning

Woher weiß der Arm, wie er sich bewegen soll? Es gibt drei Antworten:

| | Du gibst vor | Heraus kommt | Kegel mit 200 g |
|:----------------------|:----------------------|:------------------------|:------------------------|
| **Animation** | Stellungen, Zeiten | ein Film | geht mühelos hoch |
| **Simulation** | Massen, Kräfte | was die Physik macht | Achse 2 gibt auf |
| **Deep Learning** | viele Beispiele | ein gelerntes Modell | kennt nur Geübtes |

Den Unterschied zwischen den ersten beiden siehst du in deiner Simulation direkt. Der durchsichtige Schatten ist die Animation, der blaue Arm die Simulation:

![Links hält der Arm 26 g und sinkt kaum. Rechts soll er 200 g anheben: Der Schatten steigt, der blaue Arm bleibt am Tisch.](../images/lernen/rc-servo-freecad-blender-erklaeren-simulation.jpg){width=100%}

Der Schatten fährt genau dorthin, wo er soll. Beim blauen Arm zieht das Gewicht am Hebel, und der Servo hält wie eine Feder dagegen, höchstens bis zu seinem Blockiermoment. An Achse 2 sitzt nur ein kleiner MG90S, deshalb gibt sie zuerst auf.

### Drei Bedeutungen von „Modell“

- **3D-Modell:** die Form, zum Beispiel in FreeCAD.
- **Simulationsmodell:** Formeln der Physik mit Massen, Hebeln und Kräften.
- **Modell im Deep Learning:** eine Rechenvorschrift mit Stellschrauben, den **Gewichten**. Mit Gewichtskraft haben sie nichts zu tun.

### So lernt ein Modell

Am Beispiel von Achse 1, noch mit dem alten Servo MG90S:

1. **Raten:** Bei $\qty{600}{\micro\second}$ sagt das Modell $\qty{-16}{\degree}$.
2. **Vergleichen:** Die Kamera zeigte ungefähr $\qty{-72}{\degree}$. Der Fehler beträgt also $\qty{56}{\degree}$.
3. **Verstellen:** Das Gewicht wird so verändert, dass der Fehler kleiner wird.
4. **Wiederholen:** Das geht weiter, bis der Fehler kaum noch sinkt.

Am Ende stehen etwa $\qty{9}{\degree}$ je $\qty{100}{\micro\second}$, also rund $\qty{11}{\micro\second}$ je Grad. Deep Learning macht dasselbe mit sehr vielen Gewichten in vielen Schichten („deep“ heißt tief). So wird aus einem Kamerabild zum Beispiel „roter Kegel, links“. Den ganzen Rechenweg zeigt [[rc-servo-lernschritt-erklaeren]].

### Beim SO(101): vormachen statt programmieren

Mit dem Leader-Arm führst du die Bewegung, der Follower-Arm macht sie sofort nach. LeRobot zeichnet beides samt Kamerabild auf, trainiert daraus ein Modell, und danach fährt der Follower allein. Empfohlen sind mindestens 50 Vorführungen, etwa 10 je Greifort, und eine Kamera, die sich nicht bewegt (Hugging Face o. J.). Der Leader-Arm kann auch einen simulierten Roboter führen (NVIDIA o. J.).

## Grenzen

- **Animation:** Sie kennt keine Kräfte, im Film hebt der Arm auch $\qty{5}{\kilo\gram}$. Ein schöner Film beweist also nicht, dass der echte Arm es kann.
- **Simulation:** Spiel und Haftreibung fehlen, deshalb weicht der echte Arm ab. Bei 26 g sagt sie $\qty{1,7}{\milli\metre}$ Durchhang, gemessen hast du $\qty{1}{\milli\metre}$ (Unger 2026b). Für 50 g sagt sie $\qty{3,2}{\milli\metre}$, möglich sind $\qtyrange{1,9}{7,1}{\milli\metre}$. Das musst du noch nachmessen.
- **Deep Learning:** Das Modell kennt nur die Beispiele. Bei Licht oder Farben, die darin fehlten, wird es unzuverlässig.
- **Lernbeispiel:** Einer der drei Übungspunkte von Achse 1 ist gerechnet, nicht gemessen. Seit dem Tausch auf den MG996R gelten außerdem neue Messwerte, das alte Gewicht passt nicht mehr.
- **Maße:** Einige Maße des Arms stammen aus Fotos und können etwa $\qty{2}{\milli\metre}$ danebenliegen. Zum Anschauen reicht das, zum Drucken nicht. Was noch fehlt, steht in `Roboterarm-17257-Messplan.pdf`.
- **Skripte:** Getestet sind sie mit Blender 5.3.1, aber ohne Programmfenster und nicht auf einem Mac.

## Kernaussagen

- FreeCAD bleibt dein Original. Blender, Browser und Drucker bekommen nur Kopien.
- Animation zeigt, was du vorgibst.
- Simulation berechnet, was die Physik daraus macht.
- Deep Learning findet die Regel selbst aus Beispielen.
- Ob es stimmt, zeigt in allen drei Fällen erst der echte Arm.

## Verständnisfragen

1. Was heißt „parametrisch“, und was hast du nach einem Probedruck davon?
2. Welche drei Bedeutungen hat das Wort „Modell“ in dieser Notiz?
3. Warum gehst du mit einer Änderung nicht von Blender zurück nach FreeCAD?
4. Warum hebt der Schatten den Kegel mit 200 g, der blaue Arm aber nicht?
5. Ein Sensorhalter am Bus ist gebrochen, und du willst einen neuen bauen. Die Kollegen sollen sehen, wie er montiert wird. Welche Werkzeuge nimmst du wofür?

## Musterantworten

1. Das Modell speichert die Maße hinter der Form. Du änderst ein Maß, und alles, was davon abhängt, rechnet sich neu.
2. Form in 3D, Formeln der Physik und eine Rechenvorschrift mit gelernten Gewichten.
3. In Blender kommt nur ein Dreiecksnetz an. Maßzahlen und Bauschritte fehlen, eine Bohrung ist dort keine Bohrung mehr.
4. Der Schatten ist reine Animation und kennt kein Gewicht. Beim blauen Arm verlangt der Hebel mehr Moment, als der MG90S an Achse 2 aufbringt.
5. FreeCAD für den Halter, weil Bohrungen und Abstände passen müssen. Blender oder eine HTML-Seite für die Montage, weil es dort ums Zeigen geht. Für die Haltbarkeit eine Festigkeitsrechnung und danach ein Versuch am Bus, weil Vibration und Alterung in einem schönen Bild nicht vorkommen.

# Quellen

Anycubic (o. J.): *i3 Mega S.* Produktseite mit technischen Daten, [store.anycubic.com](https://store.anycubic.com/collections/mega-series/products/i3-mega-s-1). Auszug gelesen am 28.12.2026.

Blender (o. J.): *glTF 2.0.* Blender Manual, [docs.blender.org](https://docs.blender.org/manual/en/dev/addons/scene_gltf2.html). Auszug gelesen am 28.12.2026.

Hugging Face (o. J.): *Imitation Learning on Real-World Robots.* LeRobot-Dokumentation, [huggingface.co](https://huggingface.co/docs/lerobot/il_robots). Abgerufen am 28.12.2026.

NVIDIA (o. J.): *LeRobot: Background and Community.* Kurs Sim-to-Real SO-101, [docs.nvidia.com](https://docs.nvidia.com/learning/physical-ai/sim-to-real-so-101/latest/04-lerobot.html). Auszug gelesen am 28.12.2026.

TheRobotStudio (o. J.): *SO-ARM100.* README mit Druckdateien für den SO-101, [github.com](https://github.com/TheRobotStudio/SO-ARM100). Abgerufen am 28.12.2026.

Unger, J. (2026a): *Kinematik des Arms.* Projekt RC-Servo-Roboterarm, Datei `config/waveshare_4dof.yaml`, Abschnitt `kinematics`, Stand 27.12.2026.

Unger, J. (2026b): *Halteproben M1.1 und M1.2.* Eigene Messung am Roboterarm, Lineal, 16.12.2026.
