---
titel: "Lernschritt: Wie ein Modell aus Messwerten lernt"
untertitel: "Vorhersage, Fehler und Gleichgewicht am Beispiel von Achse 1 des Roboterarms"
tags: [lineare-regression, gradientenabstieg, gewicht, residuum, lernrate, überanpassung]
quelle: "Projekt RC-Servo-Roboterarm, Achsenbereiche, Werte vom 10.12.2026"
---

# Lernschritt: Wie ein Modell aus Messwerten lernt

**KI:** Claude Opus 5.6 · **Version:** 2026-12-28

**Quelle:** Belegt sind die drei Winkel von Achse 1 (Unger 2026a). Gemessen sind davon zwei, der Winkel bei \qty{1120}{\micro\second} stammt aus der Achsenanzeige. Rechnungen, Erklärungen und Vergleiche stammen aus dem Chat mit der KI vom 28.12.2026 [KI-Ergänzung].

## 1 Konkrete Frage

**Wie findet ein Modell selbst heraus, welcher Winkel zu welcher Pulsbreite gehört, und warum hört das Lernen nach etwa 18 Schritten auf?**

Am Roboterarm bekommt der Servo von Achse 1 eine Pulsbreite, und der Unterarm stellt sich auf einen Winkel ein. Wer den Greifer genau setzen will, muss diesen Winkel vorher kennen. Das Modell sagt ihn voraus, die Messung zeigt, wo der Arm wirklich steht. Lernen heißt: Der Unterschied zwischen beiden wird Schritt für Schritt kleiner.

## 2 Benötigte Grundlagen

### Drei Vorgänge auseinanderhalten

1. **Messen:** Der echte Arm liefert den Istwert.
2. **Vorhersagen:** Das Modell rechnet den Sollwert aus.
3. **Lernen:** Aus dem Unterschied wird das Modell verbessert.

### Die Begriffe

- **Modell:** eine Rechenvorschrift, die aus einem Eingang (Pulsbreite) einen Ausgang (Winkel) macht. Gemeint ist hier weder die 3D-Form noch die Formeln der Physik.
- **Gewicht** $w$: die Stellschraube des Modells. Mit Gewichtskraft hat es nichts zu tun. Es sagt, wie stark ein Eingang ins Gewicht fällt, also auf das Ergebnis wirkt. Bei nur einem Eingang ist es die Steigung der Geraden, hier in Grad je \qty{100}{\micro\second}.
- **Nullstellung:** Bei \qty{1400}{\micro\second} soll der Unterarm waagerecht stehen, also bei \qty{0}{\degree}. Das ist im Modell fest angenommen.
- **Abstand** $x$: wie weit die Pulsbreite $t$ von der Nullstellung entfernt ist, gezählt in Schritten von \qty{100}{\micro\second}.

### Die Messwerte

Drei Punkte von Achse 1, noch mit dem MG90S (Unger 2026a). Die Winkel bei 1450 und \qty{600}{\micro\second} sind mit der Kamera gemessen, aber nur ungefähr. Der Winkel bei \qty{1120}{\micro\second} ist nicht gemessen: Er stand in der Achsenanzeige, dort ohne das Minuszeichen. Zum Üben zählt er hier wie ein Messwert:

| Pulsbreite $t$ | Abstand zur Nullstellung | Abstand $x$ | Winkel |
|---------------:|----------------:|----------:|---------------:|
| \qty{1450}{\micro\second} | \qty{+50}{\micro\second} | $+0{,}5$ | \qty{+5}{\degree} |
| \qty{1120}{\micro\second} | \qty{-280}{\micro\second} | $-2{,}8$ | \qty{-25,5}{\degree} |
| \qty{600}{\micro\second} | \qty{-800}{\micro\second} | $-8$ | \qty{-72}{\degree} |

Negativ heißt: Der Unterarm zeigt nach unten.

## 3 Ursache und Wirkung

Ein Lernschritt besteht immer aus denselben drei Teilen:

![Ein Lernschritt: vorhersagen, vergleichen, verstellen](../images/lernen/rc-servo-lernschritt-erklaeren-wirkkette.svg){.hoch}

**So liest man die Wirkkette:** Zeile 1 rechnet den Sollwert aus. Zeile 2 vergleicht ihn mit der Messung und bestimmt, wie stark dieser Punkt am Gewicht zieht. Zeile 3 fasst die Züge aller Punkte zusammen und verstellt das Gewicht, danach beginnt alles von vorn.

### Vorhersage

Das Modell multipliziert Gewicht und Abstand:

$$\text{Vorhersage} = w \cdot x$$

### Fehler

Der Fehler ist der Unterschied zwischen Istwert und Sollwert:

$$\text{Fehler} = \text{Messung} - \text{Vorhersage}$$

Jeder Messpunkt bekommt dabei seine eigene Vorhersage.

### Zug

Ein Punkt zieht umso stärker am Gewicht, je größer sein Fehler ist und je weiter er von der Nullstellung entfernt liegt. Das ist wie beim Drehmoment: Der Fehler ist die Kraft, der Abstand ist der Hebelarm.

$$\text{Zug} = \text{Fehler} \cdot \text{Abstand}$$

### Richtung

Das Vorzeichen sagt, wohin gedreht wird:

- Fehler und Abstand haben **gleiche** Vorzeichen: Das Gewicht wird größer.
- Fehler und Abstand haben **verschiedene** Vorzeichen: Das Gewicht wird kleiner.

### Korrektur

Am Anfang ist das Gewicht nur geraten, hier $w = 2$. Jeder Lernschritt holt \qty{40}{\percent} der restlichen Strecke bis zum besten Wert. Dieser Anteil heißt **Lernrate** und ist frei gewählt.

So dreht sich die Gerade an die Messpunkte heran:

![Die Gerade des Modells vor und nach dem Lernen](../images/lernen/rc-servo-lernschritt-erklaeren-gerade.svg){.hoch}

**So liest man das Bild:** Die drei Punkte sind die Messwerte, sie bleiben fest. Beweglich ist nur die Gerade. Sie geht immer durch \qty{0}{\degree} bei \qty{1400}{\micro\second} und wird mit jedem Schritt steiler, bis sie nahe an allen Punkten liegt.

### Warum die Schritte immer kleiner werden

Trägt man den Fehler über dem Gewicht auf, entsteht ein Tal:

![Das Fehlertal: Jeder Kreis ist ein Lernschritt](../images/lernen/rc-servo-lernschritt-erklaeren-fehlertal.svg){.hoch}

**So liest man das Fehlertal:** Links am steilen Hang ist der Fehler groß, dadurch ist auch der Schritt groß. Je flacher es wird, desto kleiner fällt die Korrektur aus. Am Talboden ist das Gefälle null, deshalb bleibt das Gewicht stehen.

In Zahlen:

| Lernschritt | Gewicht $w$ | mittlerer Fehler | nächste Korrektur |
|---------:|---------:|------------:|------------:|
| Start | $2{,}00$ | \qty{26,6}{\degree} | $+2{,}81$ |
| 1 | $4{,}81$ | \qty{16,1}{\degree} | $+1{,}68$ |
| 3 | $7{,}50$ | \qty{5,9}{\degree} | $+0{,}61$ |
| 10 | $8{,}97$ | \qty{0,4}{\degree} | $+0{,}02$ |
| 18 | $9{,}01$ | \qty{0,3}{\degree} | $+0{,}0003$ |

## 4 Beispiel: von Hand nachgerechnet

### Der erste Lernschritt

Startwert $w = 2$. Der Abstand steht in Schritten von \qty{100}{\micro\second}:

| Pulsbreite | Vorhersage $w \cdot x$ | Fehler | Zug |
|----------:|----------:|----------:|----------:|
| \qty{1450}{\micro\second} | \qty{+1,0}{\degree} | \qty{+4,0}{\degree} | $+2{,}0$ |
| \qty{1120}{\micro\second} | \qty{-5,6}{\degree} | \qty{-19,9}{\degree} | $+55{,}7$ |
| \qty{600}{\micro\second} | \qty{-16,0}{\degree} | \qty{-56,0}{\degree} | $+448{,}0$ |

1. Züge addieren: $2{,}0 + 55{,}7 + 448{,}0 = 505{,}7$
2. Abstände quadrieren und addieren: $0{,}25 + 7{,}84 + 64 = 72{,}09$
3. Restliche Strecke: $\frac{505{,}7}{72{,}09} \approx 7{,}015$
4. Davon \qty{40}{\percent}: $0{,}4 \cdot 7{,}015 \approx 2{,}81$
5. Neues Gewicht: $2 + 2{,}81 = 4{,}81$

Alle drei Züge sind positiv, also ziehen alle Punkte in Richtung „größer“.

### Das Ziel: alle drei Punkte mit dem gelernten Gewicht

Mit $w = 9{,}015$ sieht die Rechnung so aus. Der Zug ist hier Fehler in Grad mal Hebelarm in Mikrosekunden, gerundet und ohne Vorzeichen:

| Pulsbreite | Vorhersage | Fehler | Zug und Richtung |
|----------:|------------:|------------:|:----------------|
| \qty{1450}{\micro\second} | \qty{+4,51}{\degree} | \qty{+0,49}{\degree} | 25, will größer |
| \qty{1120}{\micro\second} | \qty{-25,24}{\degree} | \qty{-0,26}{\degree} | 72, will größer |
| \qty{600}{\micro\second} | \qty{-72,12}{\degree} | \qty{+0,12}{\degree} | 97, will kleiner |

Ausführlich für \qty{600}{\micro\second}:

1. Abstand: $600 - 1400 = -800$, also $x = -8$
2. Vorhersage: $9{,}015 \cdot (-8) = -72{,}12$
3. Fehler: $-72 - (-72{,}12) = +0{,}12$

Die Züge heben sich auf, denn $25 + 72 = 97$:

![Am Ziel stehen die Züge der drei Messpunkte im Gleichgewicht](../images/lernen/rc-servo-lernschritt-erklaeren-waage.svg){.hoch}

**So liest man die Waage:** Links liegen die beiden Punkte, die ein größeres Gewicht wollen, rechts der eine, der ein kleineres will. Beide Seiten ziehen gleich stark, deshalb bewegt sich nichts mehr. Der Fehler ist also nicht null, sondern im Gleichgewicht.

### Warum ein Fehler übrig bleibt

Jeder Punkt hätte gern sein eigenes Gewicht: $10{,}0$ bei \qty{1450}{\micro\second}, $9{,}1$ bei \qty{1120}{\micro\second} und $9{,}0$ bei \qty{600}{\micro\second}. Eine einzige Stellschraube kann das nicht allen recht machen. Es bleibt ein Kompromiss mit einem mittleren Fehler von

$$\frac{0{,}49 + 0{,}26 + 0{,}12}{3} \approx \qty{0,3}{\degree}$$

Der Punkt bei \qty{600}{\micro\second} setzt sich fast durch, weil er den längsten Hebelarm hat.

### Was ein falscher Messwert anrichtet

Angenommen, bei \qty{600}{\micro\second} wird \qty{-76}{\degree} statt \qty{-72}{\degree} abgelesen. Die Vorhersage bleibt zunächst \qty{-72,12}{\degree}, der Fehler springt aber von \qty{+0,12}{\degree} auf \qty{-3,88}{\degree}. Sein Zug beträgt jetzt rund $3{,}88 \cdot 800 \approx 3100$ und zeigt in Richtung „größer“. Damit ziehen alle drei Punkte in dieselbe Richtung, und das Gewicht wächst von $9{,}02$ auf $9{,}46$. Dort steht die Waage wieder:

| Pulsbreite | Fehler | Zug und Richtung |
|----------:|------------:|:----------------|
| \qty{1450}{\micro\second} | \qty{+0,27}{\degree} | 14, will größer |
| \qty{1120}{\micro\second} | \qty{+0,99}{\degree} | 276, will kleiner |
| \qty{600}{\micro\second} | \qty{-0,33}{\degree} | 262, will größer |

Der mittlere Fehler steigt von \qty{0,3}{\degree} auf \qty{0,5}{\degree}. Der Punkt bei \qty{1120}{\micro\second} passt jetzt schlechter, obwohl sich an ihm nichts geändert hat.

Die gleiche Abweichung von \qty{4}{\degree} bei \qty{1450}{\micro\second} hätte das Gewicht nur um $0{,}03$ statt um $0{,}44$ verschoben. Der Hebelarm ist dort 16-mal kürzer (\qty{50}{\micro\second} statt \qty{800}{\micro\second}).

### Zwei Stellen, an denen man leicht danebengreift

- **Zug und Winkel verwechseln:** Der Zug 72 gehört zum Punkt bei \qty{1120}{\micro\second}. Der Winkel \qty{-72}{\degree} gehört zum Punkt bei \qty{600}{\micro\second}. Die gleiche Zahl ist Zufall.
- **Vorhersagen vermischen:** Bei \qty{1450}{\micro\second} ist die Vorhersage \qty{+4,51}{\degree} und nicht \qty{-72,12}{\degree}. Schnelle Kontrolle: Nahe an der Nullstellung können Winkel und Fehler nur klein sein.

### Der direkte Weg ohne Schritte

Bei nur einem Gewicht geht es auch in einer Rechnung:

1. Abstand mal Messung, alles addiert: $2{,}5 + 71{,}4 + 576 = 649{,}9$
2. Abstand mal Abstand, alles addiert: $0{,}25 + 7{,}84 + 64 = 72{,}09$
3. Teilen: $\frac{649{,}9}{72{,}09} \approx 9{,}015$

Das Ergebnis ist derselbe tiefste Punkt. Bei Millionen Gewichten in vielen Schichten gibt es so eine direkte Formel nicht mehr, deshalb geht man dort in kleinen Schritten bergab.

## 5 Grenzen

- **Messfehler:** Das Modell lernt auch falsch abgelesene Winkel mit. Punkte weit außen wirken am stärksten, deshalb diese mehrmals messen und den Mittelwert nehmen.
- **Überanpassung (Overfitting):** Mit zwei Stellschrauben sinkt der mittlere Fehler nur von \qty{0,29}{\degree} auf \qty{0,26}{\degree}. Mit drei Stellschrauben geht eine Kurve genau durch alle drei Punkte, der Fehler ist null. Besser ist das Modell damit nicht unbedingt, weil es die Ablesefehler mitlernt.
- **Messbereich:** Gemessen ist nur zwischen \qty{600}{\micro\second} und \qty{1450}{\micro\second}. Außerhalb ist die Vorhersage nicht geprüft.
- **Herkunft der Punkte:** Die Fotomessung vom 11.12.2026 ergab andere Winkel, \qty{0,0}{\degree} bei \qty{1450}{\micro\second} und \qty{-65,6}{\degree} bei \qty{600}{\micro\second} (Unger 2026b). Das gelernte Gewicht ist deshalb ein Rechenbeispiel und keine Kalibrierung für den Arm.
- **Anderer Servo:** Die Werte stammen vom MG90S. Seit dem Tausch gegen den MG996R müssen die Punkte neu gemessen und das Gewicht neu gelernt werden.
- **Mehr Lernschritte helfen nicht:** Am Talboden ändert sich nichts mehr. Weiter helfen nur genauere und zusätzliche Messpunkte.
- **Grenzen der Vergleiche:** Waage, Hebelarm und Tal zeigen nur, wie gerechnet wird. Im Servo wirkt keine solche Kraft, und die Kugel im Tal hat keinen Schwung.

## 6 Anwendung

**Antwort auf die Leitfrage:** Das Modell rät ein Gewicht, vergleicht seine Vorhersage mit der Messung und verstellt das Gewicht in die Richtung, die den Fehler verkleinert. Nach etwa 18 Schritten heben sich die Züge aller Messpunkte auf. Dann ist der kleinste mögliche Fehler für diese eine Stellschraube erreicht.

**Für den Roboterarm:** Das gelernte Gewicht entspricht rund \qty{11}{\micro\second} je Grad. Der kleinste Schritt der Servo-Ansteuerung beträgt bei \qty{50}{\hertz} etwa \qty{4,9}{\micro\second}, das sind \qty{0,44}{\degree}. Mit \qty{0,3}{\degree} ist das Modell im Mittel also genauer, als der Servo angesteuert werden kann. Vorhergesagt ist damit der Winkel des Unterarms. Den Ort des Greifers rechnet man danach aus den Winkeln und Armlängen aus (Vorwärtskinematik).

**In der Werkstatt** würde man sagen: Eine Kennlinie wurde kalibriert. Das Modell liefert den Sollwert, die Messung den Istwert.

**So heißen die Schritte in Mathematik und Informatik:**

| In dieser Notiz | Fachbegriff |
|----------------------------|--------------------------------|
| Gerade an Messpunkte anpassen | lineare Regression |
| Fehler (Messung minus Vorhersage) | Residuum |
| Höhe im Fehlertal | Verlustfunktion (Loss) |
| Züge aller Punkte zusammen | Gradient, er zeigt mit umgekehrtem Vorzeichen bergauf |
| Schritt für Schritt ins Tal | Gradientenabstieg |
| \qty{40}{\percent} je Schritt | Lernrate |
| tiefster Punkt, Gleichgewicht | Lösung der Methode der kleinsten Quadrate |
| Lernen mit bekannten Antworten | überwachtes Lernen |

Ein großes neuronales Netz macht im Kern dasselbe, nur mit sehr vielen Gewichten in vielen Schichten gleichzeitig.

## 7 Kernaussagen

- Das Gewicht sagt, wie stark ein Eingang auf das Ergebnis wirkt. Mit Gewichtskraft hat es nichts zu tun.
- Der Fehler ist Messung minus Vorhersage, und jeder Messpunkt hat seine eigene Vorhersage.
- Fehler mal Abstand ergibt den Zug. Das Vorzeichen gibt die Richtung der Korrektur an.
- Das Lernen endet nicht beim Fehler null, sondern im Gleichgewicht der Züge.
- Ein falscher Messwert weit außen verstellt das Modell am stärksten.

## 8 Verständnisfragen

1. (Grundbegriff) Was sagt das Gewicht in diesem Modell aus, und warum hat es nichts mit Gewichtskraft zu tun?
2. (Grundbegriff) Wie berechnet man Vorhersage und Fehler für einen Messpunkt?
3. (Ursache und Wirkung) Warum werden die Lernschritte zum Ende hin immer kleiner?
4. (Ursache und Wirkung) Warum bleibt am Ende ein Fehler übrig, obwohl nichts mehr gelernt wird?
5. (Übertragung) Für einen Drucksensor am Bus soll aus drei Messpunkten eine Gerade gelernt werden. Der Punkt beim höchsten Druck wurde falsch abgelesen. Was passiert mit dem Modell, und was ist zu tun?

## 9 Mindmap

Die Begriffe dieser Notiz im Zusammenhang:

![Mindmap zum Lernschritt](../images/lernen/rc-servo-lernschritt-erklaeren-mindmap.svg){width=75%}

**So liest man die Mindmap:** Von „Vorhersage“ aus im Gegenuhrzeigersinn folgen die Äste dem Ablauf eines Lernschritts bis zum Stillstand. Der letzte Ast nennt, was das gelernte Modell unzuverlässig macht.

## 10 Musterantworten

1. Das Gewicht sagt, wie viel Grad der Unterarm sich je \qty{100}{\micro\second} bewegt. Es ist eine Rechenzahl, die angibt, wie stark der Eingang wirkt, und keine Kraft.
2. Zuerst den Abstand zur Nullstellung bilden, dann Gewicht mal Abstand rechnen. Der Fehler ist Messung minus Vorhersage. Beispiel bei \qty{1120}{\micro\second}: $9{,}015 \cdot (-2{,}8) \approx -25{,}24$ und $-25{,}5 - (-25{,}24) = -0{,}26$.
3. Die Korrektur ist immer derselbe Anteil der restlichen Strecke. Je näher das Gewicht am besten Wert liegt, desto kürzer ist diese Strecke, und desto kleiner wird der Schritt.
4. Jeder Messpunkt verlangt ein etwas anderes Gewicht, es gibt aber nur eine Stellschraube. Am Ziel heben sich die Züge auf, die einzelnen Fehler bleiben bestehen.
5. Der Punkt beim höchsten Druck hat den längsten Hebelarm. Er verstellt das Gewicht deshalb stark, und auch richtig gemessene Punkte passen danach schlechter. Abhilfe: den Punkt mehrmals messen, den Mittelwert nehmen und das Gewicht neu bestimmen.

# Quellen

Unger, J. (2026a): *Achsenbereiche: was die Servos anfahren können.* Eigene Messung vom 10.12.2026. Winkel des Unterarms über der Pulsbreite, Kamera C270 mit Marker 10; dazu die Prüfung der Achsenanzeige. Projekt RC-Servo-Roboterarm, Notiz [[rc-servo-achsenbereiche]].

Unger, J. (2026b): *Messblatt des Arms, Teil C.* Eigene Messung vom 11.12.2026. Winkel des Unterarms über der Pulsbreite, aus Fotos. Projekt RC-Servo-Roboterarm, Notiz [[rc-servo-messblatt-arm]].
