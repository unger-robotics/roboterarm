---
titel: "RC-Servo-Roboterarm – Buchauszug Schäuffele und Zurawka: V-Modell und Test"
typ: buchauszug
tags: [roboterarm, rc-servo, v-modell, test, integration]
verwandt: ["[[rc-servo-anforderungen]]", "[[rc-servo-code-regeln]]"]
status: entwurf
---

# RC-Servo-Roboterarm – Buchauszug Schäuffele und Zurawka: V-Modell und Test

**KI:** Claude Opus 5.5 · **Version:** 2026-12-03

> [!warning] Herkunft und Stand dieser Notiz
>
> Am 14.12.2026 aus dem Nachbarprojekt übernommen; die Notiz hat den Stand der Zeile oben und wird hier nicht fortgeschrieben. Marken wie A5, B2, E4, F7, O5, R6 oder T1 verweisen auf die frühere Notiz `rc-servo-anforderungen`, die es in diesem Repo nicht gibt. Heute gilt Dokument 17: F1 bis F14 heißen `ANF-FW-01` bis `ANF-FW-14`, B7 heißt `ANF-FW-15`, R6 ist `ANF-HW-03`; die gemessenen Werte stehen in Dokument 21. Die Regeln C1 bis C42 stehen in der Fassung der Code-Regeln vor Commit ef69f02 (`git show ef69f02^:doku/projekt/rc-servo-code-regeln.md`).

> [!note] Berichtigt am 14.12.2026
>
> Zwei Stellen sind auf den heutigen Stand gebracht: die Abgrenzung von Verifikation und Validierung (Abschnitt „Grenzen“, mit S. 181–182) und die SiL-Umgebung der Firmware (Tabelle „Beispiel“). Der übrige Text hat den Stand der Zeile oben.

## Leitfrage und Einordnung

**Leitfrage:** Wie komme ich im V-Modell von der Anforderung zum bestandenen Test?

Gebraucht in jeder Etappe für die Code-Regeln C1 bis C4. Die Nummern stehen in [[rc-servo-anforderungen]] (03.12.2026) und [[rc-servo-code-regeln]] (03.12.2026).

## Was das Buch sagt

**Kapitel 4, Kernprozess:**

- Der Kernprozess hat die Form eines V. Links wird von den Benutzeranforderungen bis zur Implementierung immer feiner spezifiziert, rechts wird stufenweise integriert und getestet. Von jeder Stufe links gehen Test- oder Anwendungsfälle zur Teststufe gegenüber, die Ergebnisse zurück. So wird jede Stufe gegen die Vorgabe ihrer eigenen Ebene geprüft (Schäuffele & Zurawka 2024, S. 186, Abb. 4.1).
- Schon beim Spezifizieren der logischen Systemarchitektur werden Anwendungsfälle festgelegt, weil sie die Grundlage des späteren Systemtests sind (Schäuffele & Zurawka 2024, S. 193).
- Geprüft wird von unten nach oben: zuerst Komponententests, dann Integrations-, System- und Akzeptanztests. Integration und Test gehören zusammen, weil jede Stufe Teile zusammenfügt und dann ihr Zusammenspiel prüft (Schäuffele & Zurawka 2024, S. 228).
- Fehlt eine Komponente noch, wird sie als **virtuelle Komponente** durch ein Modell nachgebildet und später schrittweise durch die reale ersetzt. So überträgt sich die Verspätung eines Teils nicht auf die ganze Integration (Schäuffele & Zurawka 2024, S. 232–233).
- Eine Simulation beantwortet nur die Fragen, die vorher gestellt wurden, weil jedes Modell unvollständig ist. Die **Validierung** gelingt deshalb letztlich nur im Akzeptanztest in der realen Betriebsumgebung aus Sicht des Benutzers (Schäuffele & Zurawka 2024, S. 235–236).

**Kapitel 5.3 und 5.4:** 5.3.8 ergänzt nur, dass sich eine Spezifikation durch Simulation früh prüfen lässt (Schäuffele & Zurawka 2024, S. 287). 5.4 behandelt Festpunktarithmetik und Software-Architektur im Steuergerät und beantwortet die Leitfrage nicht.

**Kapitel 5.5, Integration und Test:** Bei der **Software-in-the-Loop-Simulation** (SiL) läuft die fertige Software-Komponente in einer nachgebildeten Umgebung auf dem PC. Das Zeitverhalten des Steuergeräts wird im Modell nachgebildet, an die Ausführung werden keine Echtzeitanforderungen gestellt. Komponententests gelingen so früh, weil kein Steuergerät nötig ist (Schäuffele & Zurawka 2024, S. 334–335).

## Was daraus für das Projekt folgt

Die Tabelle überträgt die Aussagen auf Anforderungen und Code-Regeln:

| Aussage im Buch | Bezug | Folge für Code oder Messung [KI-Ergänzung] |
|:-------------|:-----|:------------------------------------|
| Testfälle gehen nach rechts, Ergebnisse zurück (S. 186) | C2, C4 | C2 und C4 haben damit eine Buchstelle. Der Testfall steht vor dem Code, weil er aus der Spalte „Prüfung“ der Anforderung folgt. |
| Prüfen von unten nach oben (S. 228) | C3 | Die Reihenfolge in C3 ist damit belegt. Dass eine Stufe erst nach bestandener Stufe darunter beginnt, sagt das Buch nicht; die Marke bleibt. |
| Virtuelle Komponenten, SiL ohne Echtzeit (S. 233, 335) | D3, C30, C31 | D3 ist SiL im Sinn des Buchs: Python läuft mit gespeicherten Bildern und nachgebildeter Schnittstelle. Zeitverhalten wie F6 und C24 prüft erst der Test am XIAO, weil SiL ohne Echtzeitanforderung läuft. |
| Validierung nur in realer Umgebung (S. 235–236) | S6, S7, K7 | Abgenommen wird am echten Arm mit echten Kegeln und der festen Beleuchtung, nicht mit gespeicherten Bildern allein. |

## Beispiel: der Stopp nach F6 durch das V

Die Tabelle führt eine Anforderung von links nach rechts durch das V. Testfälle und Grenzen stehen fest, bevor Code entsteht (C1, C2) [KI-Ergänzung]:

| Teststufe | Prüfling und Umgebung | Testfall | Bestanden, wenn |
|:----------|:---------------|:---------------|:---------------|
| Komponente (SiL) | Module `rampe` und `zustand` auf dem Mac, Zeit nachgebildet (seit dem 13.12.2026 Umgebung `native`: `pio test -d firmware -e native`, etwa `test_durchlauf_stopp_vor_ziel`) | Stopp nach der Hälfte der Fahrt | der Sollwinkel danach gleich bleibt |
| Integration | XIAO mit PCA9685, Servo ohne Last | Stopp im seriellen Monitor | die Pulsbreite am Oszilloskop gleich bleibt |
| System | Mac, XIAO, Arm | Abbruch per Taste (S5) | der Arm steht und das Protokoll den Abbruch zeigt |
| Akzeptanz | Abnahmelauf mit Kegeln (S6) | Abbruch mitten im Greifvorgang | der Arm steht und kein Kegel fällt unkontrolliert |

Fällt der Integrationstest durch, geht das Ergebnis zurück an die technische Systemarchitektur: Geprüft wird erst, ob der Stopp überhaupt bis zur Firmware kommt, dann der Code (C4).

## Grenzen

Das Buch beschreibt Serienentwicklung im Fahrzeug mit vielen Partnern, Freigaben und Prüfständen. Im Projekt arbeitet eine Person, Beschreibungsdateien und Freigaben entfallen. „Kalibrierung“ heißt im Buch das späte Abstimmen der Parameter im Fahrzeug (Schäuffele & Zurawka 2024, S. 234–235). In T2 meint das Wort dagegen die Umrechnung vom Bild auf die Arbeitsfläche [KI-Ergänzung]. Verifikation und Validierung grenzt das Buch ab: Komponenten-, Integrations- und Systemtest zählen zur Verifikation, der Akzeptanztest zur Validierung (Schäuffele & Zurawka 2024, S. 182). Begründet wird die Trennung damit, dass in den meisten Projekten die Spezifikationsfehler überwiegen (Schäuffele & Zurawka 2024, S. 181). Das stützt C4: Fällt ein Test durch, wird zuerst die Vorgabe geprüft, dann der Code [KI-Ergänzung, Übertragung]. Bis zum 14.12.2026 stand hier, der gelesene Teil grenze beides nicht ab; das war falsch.

## Verständnisprobe

**Was passiert, wenn der Komponententest der Rampe im SiL besteht, der Stopp am Arm aber trotzdem zu spät wirkt?** Kurzantwort: Im SiL läuft die Software ohne Echtzeitanforderung, ihr Zeitverhalten ist nur nachgebildet (Schäuffele & Zurawka 2024, S. 334–335). Ein `delay()` oder ein langer I2C-Zugriff fällt erst im Integrationstest auf. Der Fehler gehört auf die Stufe, die ihn findet, und geht von dort zurück an die Vorgabe (C4).

**Was passiert, wenn die Abnahme nur mit gespeicherten Bildern läuft?** Kurzantwort: Sie beantwortet nur die Fragen, die in den Bildern stecken (Schäuffele & Zurawka 2024, S. 235). Glanzlichter bei anderem Licht (K7) oder ein verrutschtes Stativ (A5) bleiben unentdeckt.

# Quellen

Schäuffele, J.; Zurawka, T. (2024): *Automotive Software Engineering. Grundlagen, Prozesse, Methoden und Werkzeuge.* 7. Aufl. Wiesbaden: Springer Vieweg. DOI 10.1007/978-3-658-43543-1.
