# Messdaten · Herkunft und Geltung

Die beiden CSV-Dateien stammen aus dem [Datenordner zum GitHub-Stand 4ecfa8c](https://github.com/unger-robotics/roboterarm/tree/4ecfa8cc6a7c8d50a5ce1aed691ece101ebbfbbf/data). Trennzeichen ist das Semikolon. Die Punktnotation der Quelle bleibt erhalten.

- `ring_test_20261213_184441.csv` enthält 15 geplante Kombinationen aus Winkel und Radius. Sechs Zeilen mit „gefahren = ja“ enthalten eine Höhenmessung. Leere Werte bei abgelehnten Punkten sind keine Nullen. Die Mittelwerte für R = 160 und 170 mm betragen 14,33 und 16,67 mm.
- `umsetzen_20261213_134334.csv` enthält zehn Umsetzungen G1 ↔ A1, je eine Beobachtung beim Greifen und Ablegen. Die 20 Punkte sind paarweise an die Bewegungen gebunden. Die Stichprobenstreuung beschreibt die Positionen. Sie liefert keine 20 unabhängigen Sortierversuche.

Für die Halteproben vom 16.12.2026 sind die protokollierten Reihen in der Arbeitsmappe „Bestand“ und auf Blatt 3 enthalten. A und B bei 14 g haben unterschiedliche Startwerte und unterschiedliche Messgrößen. Für 26 g ergibt sich in allen drei Phasen 14 mA. Fehlende Werte bleiben leer.
