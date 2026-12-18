---
title: "Videoanalyse: Erster Greif- und Umsetztest am 4-DOF-Arm"
frage_nr: 12
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Experiment & Analyse"
frage: "Kannst du Videos ansehen"
anhaenge:
  - "IMG_8112.MOV"
tags:
  - roboterarm
  - videoanalyse
  - waveshare-17257
  - aruco
  - greiftest
---

# Videoanalyse: Erster Greif- und Umsetztest am 4-DOF-Arm

**KI:** Gemini (Antwort im Chat), überarbeitet von Claude Opus 5.5, von Jan Unger gepromptet

> **Frage:** Kannst du Videos ansehen?  
> **Anhang:** `IMG_8112.MOV` ($33{,}2\text{ s}$)

## Beobachteter Ablauf im Video
* **Setup:** Blauer Waveshare 4-DOF-Arm auf Holzplatte vor einem mit Kreppband fixierten Kalibrierblatt mit ArUco-Markern in den Ecken (ideal für die Homographie).
* **0:00–0:07:** Ruhige Anfahrt an den gelben Holzspielkegel, präziser Griff direkt am Hals unter dem Köpfchen, sauberes Anheben.
* **0:08–0:17:** Sehr gleichmäßige, weiche Schwenkbewegung nach links über den Rand des Papiers hinaus – ohne starkes Ruckeln oder Aufschwingen der Servos (geschwenkt wird mit Achse 0, einem MG996R, nicht mit einem der kleinen MG90S).
* **0:18:** Ganz links fällt der Kegel aus ca. $2\text{--}3\text{ cm}$ Höhe aus dem Greifer auf die Tischplatte (bleibt aber stabil stehen).
* **0:19–0:26:** Der Arm greift den Kegel bei `0:20` direkt erneut, bringt ihn zurück aufs Papier und setzt ihn ab.
* **0:27–0:32:** Greifer öffnet sauber und fährt hoch – der Kegel steht stabil.

## 3 technische Auffälligkeiten & Verbesserungen

> [!note] Stand 14.12.2026
>
> Die Ursachen unten sind aus einem einzigen Video von \qty{33}{\second} geschlossen und nicht am Arm geprüft. Ob Durchbiegung oder glatte Backen das Fallenlassen bei 0:18 auslösten, ist offen. Später setzte der Arm den Kegel mit der Schließstellung \qty{1235}{\micro\second} zehnmal von zehn um (Dokument 21, Umsetztest AK-01).

1. **Durchhängendes Greifer-Kabel:** Das braun-rot-orange Servokabel vom Greifer hängt in einer tiefen Schlaufe knapp über dem Papier. Bei mehreren Kegeln auf dem Feld besteht die Gefahr, Nachbarkegel umzuwerfen $\rightarrow$ Kabel locker mit 1–2 kleinen Kabelbindern oder Tape entlang des oberen Alu-Gestänges führen.
2. **Kurzes Fallenlassen bei `0:18` ganz links:** Am äußeren Rand ist der Arm weit ausgestreckt – klassischer Mix aus leichtem $z$-Höhenfehler (Durchbiegung am langen Hebelarm) und glatten Metallbacken auf lackiertem Holz $\rightarrow$ dünner Streifen Gummi/Moosgummi oder Isolierband innen auf den Backen verhindert Durchrutschen.
3. **Sichtbare Arbeitsraumgrenze:** Am äußersten linken Rand wird der Gelenkwinkel bereits sehr flach und das mechanische Spiel spürbar. Insgesamt laufen Bewegungssteuerung und Kinematik für den günstigen 4-DOF-Arm bereits ruhig.
