---
title: "Welches Wissen braucht man für die Konstruktion von Robotikteilen?"
untertitel: "Vom RC-Servoarm zur geprüften Konstruktion"
stand: "2026-12-20"
sprache: de
projekt: "RC-Servo-Roboterarm"
module: [M01, M02, M03, M04, M05, M06, M07, M08, M09, M10, M11, M12]
---

# Welches Wissen braucht man für die Konstruktion von Robotikteilen?

**Wie muss ein Armglied ausgelegt sein, damit der Greifer auch unter Last seine Position erreicht und die Verbindung über viele Bewegungen zuverlässig hält?**

Am RC-Servoarm lässt sich diese Frage in drei Schritten beantworten. Zuerst klärt eine Messung, wie weit der Greifer nachgibt. Dann zeigt ein einzeln geprüfter Stab, welchen Anteil die Biegung haben kann. Erst am montierten Arm lässt sich beurteilen, wie sich das Bauteil zusammen mit Servo, Gelenken und Greifer verhält.

> **Entscheidung am Beispiel.** Darf sich ein Vollstab bei 2 N Endkraft höchstens 0,50 mm absenken, scheidet die Variante mit 4 mm Dicke rechnerisch aus. Die Variante mit 8 mm erreicht rund 0,39 mm und kommt für den Versuch infrage. Die Grenze ist eine Lernannahme. Wie lange das Druckteil hält, bleibt zu prüfen.

Die mechanische Konstruktion verbindet Maschinenbau, Robotik und Mechatronik. Beim 3D-Druck kommt eine weitere Frage hinzu. Wie verändern Druckrichtung, Wandaufbau und Temperatur die Eigenschaften des fertigen Teils?

| Konstruktionsfrage | Fachgebiet | Ergebnis |
|---|---|---|
| Wo und in welcher Richtung greifen Kräfte an? | Physik und Statik | Freikörperbild mit Kräften und Momenten |
| Wie weit gibt das Teil nach? | Elastostatik | Berechnete und gemessene Verschiebung in mm |
| Wo könnte es versagen? | Festigkeitslehre und Werkstoffkunde | Kritische Stelle, Lastfall und geeigneter Vergleichswert |
| Wie passen die Teile zusammen? | Maschinenelemente und Konstruktionslehre | Gelenkschnitt, Maße und Toleranzen |
| Erreicht der Greifer sein Ziel auch in Bewegung? | Kinematik, Dynamik und Regelung | Bahn, Zeitverlauf, Antriebsmoment und Positionsfehler |
| Wie lässt sich die Funktion wiederholt herstellen? | Fertigung und Messtechnik | Druckprofil, Prüfanweisung und Messprotokoll |

**Direkteinstieg** · [Biegeversuch](#biegeversuch-mit-4-und-8-mm) · [Filamentwahl](#welches-filament-passt-zu-welcher-aufgabe) · [Technische Zeichnung](#was-muss-auf-die-zeichnung) · [FEM](#was-rechnet-die-fem) · [Zwölf Module](#8-weiterbildungsplan-in-zwölf-modulen) · [Messblatt](#messblatt-für-den-ersten-biegeversuch) · [Lesepfad](#9-lesepfad-und-quellen)

## 1. Vom Greifer zur Kraft am Gelenk

### Was die Halteprobe tatsächlich zeigt

Bei der Halteprobe **M1.1 vom 16. Dezember 2026** hing eine Gesamtmasse von 14 g am Greifer. Der wirksame Hebelarm betrug 130 mm. Die beiden Reihen mit jeweils drei Läufen erfassten unterschiedliche Größen.

| Messreihe | Beobachtung | Aussage |
|---|---|---|
| A · Höhe und Strom | Nach 5 s unter Last sank die abgelesene Höhe von 140 auf 139 mm. Die Netzteilanzeige stieg von 17 auf 18 mA. | Die Messkante bewegte sich um 1 mm. Die Stromanzeige erfasst den gesamten versorgten Aufbau. |
| B · Rückstellung | Vor der Belastung 141 mm, unter Last 139 mm, 5 s nach Entlastung wieder 141 mm. | Die Absenkung betrug 2 mm. Bei einer Skalenteilung von 1 mm war anschließend kein Restversatz erkennbar. |

Die beiden Absenkungen bleiben getrennt. Das Lineal erfasst die Bewegung der Messkante am ganzen Arm. Dazu können die Biegung der Glieder, das Spiel im Getriebe, die Nachgiebigkeit der Halterung und die Reaktion des Servos beitragen. Ein separater Biegeversuch hilft, den Anteil des Armglieds einzugrenzen.

### M1.3 · Was ändert ein längerer Hebelarm?

Ein **Freikörperbild** zeigt das gedanklich freigeschnittene Bauteil mit allen äußeren Kräften und Momenten. In der Seitenansicht greift die Gewichtskraft senkrecht nach unten an. Der wirksame Hebelarm $a$ ist der kürzeste Abstand der Schulterachse zur Wirkungslinie dieser Kraft. Bei einer senkrechten Schnur wird er waagerecht gemessen.

Die Masse umfasst Gewicht, Faden und Schlaufe. Mit der angenommenen Erdbeschleunigung $g = 9{,}81\,\mathrm{m/s^2}$ folgt für die Gewichtskraft

$$F_G=m g=0{,}014\,\mathrm{kg}\cdot 9{,}81\,\mathrm{m/s^2}=0{,}13734\,\mathrm{N}.$$

Für den Betrag des zusätzlichen Schulterdrehmoments gilt $M_S=F_G a$.

| Hebelarm $a$ | Vorhersage bei 14 g | Bedeutung |
|---:|---:|---|
| 100 mm | 13,73 N·mm | Erster Vergleichspunkt |
| 130 mm | 17,85 N·mm | Stellung aus der Halteprobe |
| 150 mm | 20,60 N·mm | 50 % mehr Zusatzmoment als bei 100 mm |

**Versuchsauftrag.** Bei gleicher Armstellung die Last an verschiedenen Punkten des Unterarms anbringen. Für jeden Punkt den tatsächlichen Hebelarm, die Höhe vor und unter Last sowie die Höhe nach Entlastung festhalten. Falls ein Kraftmesser die Gewichtslast ersetzt, die Zugrichtung einzeichnen und den senkrechten Abstand zur neuen Wirkungslinie bestimmen. Mit der gemessenen Kraft rechnen.

**Auswertung.** Die Tabelle enthält berechnete Momente. Ein aus denselben Größen erzeugtes Diagramm prüft die Rechnung. Eine unabhängige Beobachtung liefert die gemessene Höhenänderung. Für das gesamte Haltemoment kommen die Eigengewichte der Glieder und des Greifers mit ihren jeweiligen Hebelarmen hinzu.

## 2. Mathematik, Physik und Bewegung

### Welche Mathematik wird zuerst gebraucht?

| Kenntnis | Aufgabe am Roboterarm | Selbstkontrolle |
|---|---|---|
| Einheiten, Potenzen und Umstellen | Masse in Kraft umrechnen und aus einer zulässigen Absenkung die Dicke bestimmen | 17,85 N·mm entsprechen 0,01785 N·m. |
| Geometrie und Trigonometrie | Hebelarme aus Längen und Winkeln berechnen | Bei senkrechter Gewichtskraft zählt die waagerechte Projektion. |
| Vektoren und Gleichungen | Kräfte zerlegen und Lagerreaktionen aus dem Gleichgewicht ermitteln | Die Summen aller Kräfte und Momente verschwinden im statischen Gleichgewicht. |
| Funktionen und Diagramme | Die Absenkung über Kraft und Dicke auftragen | Eine Verdopplung der Kraft verdoppelt im linearen Modell die Absenkung. |
| Statistik und Messunsicherheit | Wiederholungen, Streuung, Auflösung und systematische Abweichungen beurteilen | Mehrere Messungen an einer Probe und mehrere unabhängig gedruckte Proben getrennt auswerten. |
| Matrizen und Koordinatensysteme | Positionen zwischen Gelenk, Greifer und Kamera umrechnen | Eine bekannte Stellung vorwärts und rückwärts umrechnen. |
| Differential- und Integralrechnung | Aus dem Winkelverlauf Geschwindigkeit und Beschleunigung bestimmen, verteilte Lasten zusammenfassen | Bei gleichförmiger Drehung um eine feste Achse bleibt die Winkelgeschwindigkeit konstant. |

Für den Einstieg genügen Einheiten, Algebra und eine maßstäbliche Skizze. Matrizen werden bei mehreren Koordinatensystemen wichtig. Für die spätere Simulation kommen lineare Gleichungssysteme und die numerische Lösung von Bewegungsgleichungen hinzu.

### Welche Kräfte entstehen beim Anfahren?

**Statik** behandelt den ruhenden Arm. Die Gleichgewichtsbedingungen $\sum \vec F=0$ und $\sum \vec M=0$ liefern die Lagerreaktionen. Ein außergewöhnlich langer Hebelarm kann auch bei kleiner Nutzlast ein großes Moment erzeugen.

**Kinematik** beschreibt die Bewegung geometrisch. Für zwei Glieder in einer Ebene sei $q_1$ der Winkel zur Waagerechten und $q_2$ der zweite Winkel relativ zum ersten Glied. Dann ergeben sich die Koordinaten der Spitze aus

$$x=l_1\cos q_1+l_2\cos(q_1+q_2),$$

$$y=l_1\sin q_1+l_2\sin(q_1+q_2).$$

**Rechenprobe.** Für zwei angenommene Gliedlängen von je 100 mm und die Winkel 0° und 90° liegt die Spitze bei (100 mm, 100 mm). Bei 0° und 0° liegt sie bei (200 mm, 0 mm). Eine senkrechte Last an der Spitze erzeugt in der zweiten Stellung das doppelte Schulterdrehmoment. Die Beispielmaße sind frei gewählt.

**Dynamik** berücksichtigt zusätzlich die Trägheit. Für einen starren Körper um eine feste Achse beträgt das zur Winkelbeschleunigung benötigte Moment $M_J=J\alpha$. Dabei ist $J$ das Massenträgheitsmoment in kg·m² und $\alpha$ die Winkelbeschleunigung in rad/s². Für mehrere bewegte Glieder kommen Kopplungen zwischen den Gelenken hinzu.

**Mechatronik** verbindet Mechanik, Elektronik und Regelung. Bei identischer Zielstellung einmal langsam und einmal schneller anfahren. Sollwinkel, tatsächliche Spitzenposition, Versorgungsspannung, Strom und Zeit bis zur Beruhigung gemeinsam erfassen. Für die Wiederholgenauigkeit die Streuung der Endpositionen vergleichen. Für die Genauigkeit zusätzlich die Abweichung vom Sollpunkt bestimmen.

## 3. Steifigkeit, Festigkeit und Lebensdauer

### Welche Anforderung ist entscheidend?

| Eigenschaft | Frage | Geeigneter Nachweis |
|---|---|---|
| Steifigkeit | Bleibt die Absenkung im erlaubten Bereich? | Verschiebung in mm bei festgelegter Last, Temperatur und Zeit |
| Statische Festigkeit | Kommt es zu bleibender Verformung, Riss oder Bruch? | Beanspruchung mit geeigneten Werkstoff- oder Bauteilwerten derselben Belastungsart vergleichen |
| Stabilität | Kann ein schlankes, gedrücktes Teil seitlich ausknicken? | Geometrie, Lagerung, Drucklast und Anfangsverformung untersuchen |
| Ermüdung | Wie verändert sich das Bauteil bei wiederholter Bewegung? | Definierte Lastwechsel, Anzahl der Zyklen und Abbruchkriterien dokumentieren |
| Kriechen | Wandert die Greiferspitze unter konstanter Last mit der Zeit? | Verschiebung über die Haltezeit und Rückstellung nach Entlastung aufzeichnen |

Ein Bauteil kann nach dem Entlasten vollständig zurückfedern und während des Greifens trotzdem zu weit nachgeben. Deshalb beginnt die Auslegung mit einer messbaren Anforderung an die Funktion.

### Biegeversuch mit 4 und 8 mm

Für den Vergleich dient ein **Kragarm**, also ein einseitig fest eingespannter Balken mit freiem Ende. Die Kürzel V4 und V8 bezeichnen rechteckige Vollstäbe. Die Dicke $h$ liegt in Biegerichtung. Die folgenden Werte gehören zum separaten Rechenmodell. Sie erlauben keine Aussage über die zulässige Last des realen Servos.

| Eingangsgröße | Modellannahme |
|---|---|
| Freie Länge $L$ | 100 mm von der Einspannung bis zum Lastangriff |
| Breite $b$ und Dicke $h$ | 20 mm breit, 4 oder 8 mm dick |
| Endkraft $F$ | Insgesamt 2 N quer zur Längsachse, in der 3D-Rechnung über die freie Stirnfläche verteilt |
| Elastizitätsmodul $E$ | 2 000 N/mm² als angenommener Wert für die Materialsteifigkeit |
| Querkontraktionszahl $\nu$ | 0,35 für die 3D-Rechnung. Sie beschreibt die seitliche Dehnung bei Längsbelastung. |
| Gültigkeitsbereich | Kleine Verformungen, gleichmäßiger Vollquerschnitt, richtungsunabhängiges und linear elastisches Material. Eigengewicht und Gelenkspiel bleiben unberücksichtigt. |

### Handrechnung für V4

1. **Biegemoment.** An der Einspannung ist das Moment am größten. Sein Betrag ist $M=FL=2\cdot100=200\,\mathrm{N\,mm}$.
2. **Flächenträgheitsmoment.** Je mehr Querschnittsfläche weit von der Biegeachse entfernt liegt, desto größer wird das Flächenträgheitsmoment. Für den rechteckigen Querschnitt gilt $I=bh^3/12=20\cdot4^3/12=106{,}67\,\mathrm{mm^4}$.
3. **Widerstandsmoment.** Für die äußerste Faser gilt $W=I/(h/2)=bh^2/6=53{,}33\,\mathrm{mm^3}$.
4. **Biegespannung.** Der Betrag der maximalen Nennspannung beträgt $\sigma_\mathrm{b}=M/W=3{,}75\,\mathrm{N/mm^2}=3{,}75\,\mathrm{MPa}$.
5. **Absenkung.** Die Balkenformel nach Euler und Bernoulli liefert am freien Ende $f=FL^3/(3EI)=3{,}125\,\mathrm{mm}$.

Nach Einsetzen des Querschnitts wird sichtbar, warum die Dicke so stark wirkt.

$$f=\frac{4FL^3}{Ebh^3}\qquad \sigma_\mathrm{b}=\frac{6FL}{bh^2}$$

| Größe bei 2 N | V4 · 4 mm | V8 · 8 mm | Wirkung der Verdopplung |
|---|---:|---:|---|
| Flächenträgheitsmoment | 106,67 mm⁴ | 853,33 mm⁴ | achtfach |
| Widerstandsmoment | 53,33 mm³ | 213,33 mm³ | vierfach |
| Biegespannung | 3,7500 MPa | 0,9375 MPa | ein Viertel |
| Absenkung nach Balkenformel | 3,1250 mm | 0,3906 mm | ein Achtel |
| Volumen des Vollstabs | 8 cm³ | 16 cm³ | doppelt |

Bei gleicher Dichte verdoppelt sich auch die Masse. Das erhöht am bewegten Arm den Momentenbedarf. Für eine leichtere Lösung lohnt sich ein zusätzlicher Vergleich mit einem verrippten oder hohlen Profil. Dann sind Querschnitt, Gewicht und Druckbarkeit neu zu bewerten.

### Interaktiver Versuch · Wie dick muss der Stab sein?

**Aufgabe.** In der begleitenden Datei `Robotikteile-konstruieren.html` die Dicke von 4 auf 8 mm ändern und die Endkraft zunächst bei 2 N belassen. Danach bei gleicher Dicke die Kraft halbieren. Die Anzeige berechnet die Balkenformel. Die gespeicherten Werte der dreidimensionalen Simulation bleiben unverändert.

<!-- BIEGERECHNER -->

**Kontrollrechnung ohne Rechner.** Als Beispiel soll die Absenkung höchstens 0,50 mm betragen. Umstellen der Balkenformel ergibt

$$h_\mathrm{min}=\sqrt[3]{\frac{4FL^3}{Eb f_\mathrm{zul}}}=\sqrt[3]{400\,\mathrm{mm^3}}\approx 7{,}368\,\mathrm{mm}.$$

| Angenommene tatsächliche Dicke | Absenkung bei 2 N | Urteil zur Beispielgrenze |
|---|---:|---|
| 7,3 mm | 0,5141 mm | überschritten |
| 7,4 mm | 0,4936 mm | eingehalten |
| 7,5 mm | 0,4741 mm | eingehalten |

**Konsequenz für die Zeichnung.** Bei 7,4 ± 0,1 mm kann die Dicke auf 7,3 mm sinken. Damit wäre die Vorgabe im Rechenmodell verfehlt. Bei 7,5 ± 0,1 mm bleibt der ungünstigste Dickenwert bei 7,4 mm. Die verbleibende rechnerische Reserve von rund 0,0064 mm ist sehr klein. Werkstoffstreuung, Einspannung und Messunsicherheit sind darin noch unberücksichtigt. Für den ersten Vergleich mit dem vorhandenen Modell ist V8 die aussagekräftigere Probe.

## 4. Maschinenelemente und Konstruktionslehre

### Vom Loch zur funktionierenden Verbindung

Eine Bohrung kann eine Schraube durchlassen, einen Bolzen führen oder eine Lagerbuchse aufnehmen. Daraus ergeben sich unterschiedliche Anforderungen an Durchmesser, Lage, Oberfläche und umgebende Wand. Zuerst muss feststehen, welche Teile sich relativ zueinander bewegen dürfen.

| Bauteil oder Verbindung | Benötigtes Wissen | Prüfaufgabe am Roboter |
|---|---|---|
| Schraube | Vorspannkraft, Anziehdrehmoment, Reibung, Setzen | Kontaktfläche unter dem Schraubenkopf untersuchen. Bleibt die Klemmung nach einer Haltezeit erhalten? |
| Gewindeeinsatz | Einbauverfahren, Vorloch, Wandstärke, Auszugs- und Verdrehwiderstand | Nach Herstellergeometrie ein Probestück fertigen. Auf Risse, Schiefstand und Mitdrehen prüfen. |
| Kugellager | Radial- und Axiallast, Lagersitz, Spiel, Lebensdauer | Geplante Lasten und Schwenkwinkel mit den Herstellerangaben abgleichen. |
| Gleitlager | Flächenpressung, Gleitgeschwindigkeit, Verschleiß, Schmierung | Buchse und Gegenfläche auswählen. Spiel und Reibung vor und nach einer Bewegungsreihe vergleichen. |
| Welle | Drehmomentübertragung, Biegung, Torsion, Kerbwirkung | Am angetriebenen Gelenk den Weg des Drehmoments bis zur Nabe einzeichnen. |
| Achse oder Bolzen | Lagerkräfte, Biegung, Scherung und Sicherung | Für ein frei drehendes Gelenk die Abstützung und axiale Sicherung skizzieren. |
| Zahnräder | Modul, Zähnezahlen, Übersetzung, Zahnkräfte, Flankenspiel | Drehrichtung und Übersetzung bestimmen. Umkehrspiel an der Spitze messen. |
| Zahnriemen | Riementeilung, Vorspannung, Zugkräfte und Lagerlast | Vorsehen, wie der Riemen gespannt werden kann und wo die Zugkräfte wirken. |
| Feder | Federkennlinie, Vorspannung und nutzbarer Weg | Bei einer linearen Feder die Kraftänderung aus Federkonstante und Weg bestimmen. |
| Kupplung | Drehmoment, Fluchtfehler, Versatz und Verdrehsteifigkeit | Die zulässigen Wellenversätze prüfen und die Wirkung von Spiel auf die Position abschätzen. |
| Gehäuse oder Servohalter | Versteifung, Montage, Wärmeabfuhr und Kabelweg | Schraubwerkzeug, Stecker, Kabelbewegung und Kollisionsfreiheit in beiden Endlagen prüfen. |
| Passung | Grenzmaße, Spiel, Übergang oder Übermaß | Größtes und kleinstes Spiel bestimmen. Gedrucktes Passstück vor der Baugruppe messen. |

**Welle oder Achse?** Eine Welle überträgt ein Drehmoment. Eine Achse trägt oder führt drehende Teile und kann selbst mitdrehen. Entscheidend für die Zuordnung ist die Funktion im Kraftfluss.

### Rechenprobe für eine Spielpassung

Ein vereinfachtes Beispiel verwendet eine Bohrung von 6,10 bis 6,20 mm und einen Bolzen von 5,98 bis 6,00 mm. Die Maße dienen der Übung und stellen keine allgemeine Empfehlung für gedruckte Lager dar.

- Kleinstes Durchmesserspiel aus kleinster Bohrung und größtem Bolzen ergibt 6,10 − 6,00 = **0,10 mm**.
- Größtes Durchmesserspiel aus größter Bohrung und kleinstem Bolzen ergibt 6,20 − 5,98 = **0,22 mm**.

Bei ideal runden, konzentrischen Teilen beträgt der radiale Spalt die Hälfte des jeweiligen Durchmesserspiels. Unrunde Bohrungen, raue Oberflächen oder gegeneinander versetzte Lagerstellen können die Bewegung auch bei passenden Durchmesserwerten behindern.

## 5. Werkstoffwahl und 3D-Druck

### Welche Kennwerte entscheiden?

| Kennwert | Einheit oder Prüfbedingung | Bedeutung für den Entwurf |
|---|---|---|
| Elastizitätsmodul $E$ | MPa oder N/mm² | Wie stark verformt sich das Material im elastischen Bereich? |
| Zug- oder Biegefestigkeit | MPa, mit Prüfverfahren und Probenrichtung | Welche Beanspruchung erreichte die jeweilige Probe im Versuch? Zug- und Biegewerte getrennt beurteilen. |
| Bruchdehnung | % | Wie weit dehnt sich eine Zugprobe bis zum Bruch? |
| Dichte | g/cm³ | Welche Masse trägt das Gelenk bei diesem Materialvolumen? |
| Kriechverhalten | Dehnung oder Weg bei angegebener Last, Zeit und Temperatur | Wie verändert sich die Position während einer längeren Haltephase? |
| Wärmeformbeständigkeit | °C unter definierter Prüflast | Wie empfindlich ist die Form gegenüber Wärme unter den Prüfbedingungen? Die zulässige Einsatztemperatur muss separat beurteilt werden. |
| Ermüdungsverhalten | Beanspruchungsamplitude, Mittelspannung und Lastspielzahl | Welche wiederholte Beanspruchung decken die vorliegenden Versuche ab? |

Für die Auslegung zählt der Kennwert einer vergleichbaren Probe. Datenblattwerte eines spritzgegossenen Prüfkörpers lassen sich nur eingeschränkt auf eine gedruckte Halterung übertragen. Auch eine hohe Zugfestigkeit garantiert keine kleine Durchbiegung.

### Welches Filament passt zu welcher Aufgabe?

Die Tabelle dient der Vorauswahl für den Filamentdruck. Die konkrete Materialsorte, das Druckprofil und der Versuch entscheiden über die Eignung.

| Filament | Sinnvoller erster Einsatz | Was vor dem Einsatz zu prüfen ist |
|---|---|---|
| PLA · Polylactid | Maßprobe, Bohrlehre, steifer Vergleichsstab bei Raumtemperatur | Wärme in Motornähe, Kerben und Stoßbelastung |
| PETG · glykolmodifizierter Polyester | Halter oder Gehäuse mit Bedarf an Zähigkeit | Tatsächliche Steifigkeit, Kriechen unter Schraubenköpfen und Temperatur |
| ASA · Acrylester-Styrol-Acrylnitril | Außengehäuse mit Sonneneinstrahlung | Verzug, Maßhaltigkeit und Anforderungen des Herstellers an den Druckprozess |
| PA · Polyamid | Verschleißbeanspruchte Führung oder beweglicher Anschlag als Versuchsteil | Feuchteaufnahme, Maßänderung, Reibpaarung und Verschleiß |
| TPU · thermoplastisches Polyurethan | Greiferauflage, elastischer Anschlag oder Kabelschutz | Härte, Rückstellung, Reibung und bleibende Verformung |

**Anisotropie** bedeutet, dass Eigenschaften von der Richtung abhängen. Je nach Druckaufbau kann die Probe quer zum Schichtverbund weniger Zugkraft aufnehmen als in Richtung der Druckbahnen. Beim Kragarm liegen die größten Biegenormalspannungen an den äußeren Fasern nahe der Einspannung. Dort ist zu prüfen, ob die Zugseite durch lange Bahnen gestützt wird oder ob die Belastung Schichten auseinanderzieht.

**Kriechen** ist die zeitabhängige Verformung unter anhaltender Belastung. Wenn sich der Arm bei gleichbleibender Last langsam weiter absenkt, kann Kriechen beteiligt sein. Bei einer verschraubten Kunststoffaufnahme kann zusätzlich die Vorspannkraft sinken. Das Abnehmen der Spannung bei festgehaltener Dehnung heißt **Spannungsrelaxation**.

### Wie wird der Druckversuch vergleichbar?

| Einfluss | Im Protokoll festhalten | Kontrollfrage |
|---|---|---|
| Druckrichtung | Lage der Bauteilachsen zur Bauplatte und Richtung der Bahnen | Wie liegen die Schichten zur Zugseite? |
| Schichthöhe und Außenwände | Höhe in mm, Bahnbreite, Wandzahl, Deck- und Bodenschichten | Wie viel Material liegt weit von der neutralen Faser entfernt? |
| Fülldichte und Füllmuster | Prozentwert, Muster, Vorschau des geschnittenen Querschnitts und Istmasse | Wie unterscheidet sich der Innenaufbau vom gerechneten Vollstab? |
| Düsentemperatur und Schichthaftung | Düsen- und Betttemperatur, Kühlung, Geschwindigkeit und Bruchbild, falls vorhanden | Gibt es Hinweise auf schlecht verbundene Schichten? |
| Materialfeuchte | Hersteller, Sorte, Charge, Lagerung und gegebenenfalls Trocknung nach Datenblatt | Sind die Materialzustände vergleichbar? |
| Bauteilgeometrie | Tatsächliche Dicke, Breite, Radien, Bohrungen und freie Länge | Kann die Maßabweichung den Unterschied erklären? |
| Umgebung und Belastungszeit | Raum- oder Bauteiltemperatur, Lastdauer und Dauer der Entlastung | Sind alle Werte zum selben Zeitpunkt und bei vergleichbarer Temperatur erfasst? |

**Versuchsfolge.** In der ersten Reihe nur die Dicke ändern. In der zweiten Reihe mit einer Dicke die Druckrichtung vergleichen. Danach die Zahl der Außenwände verändern und die Masse mit erfassen. Beim Materialvergleich zwischen PLA und PETG die jeweils geeigneten Druckprofile dokumentieren. So bleibt erkennbar, welche Kombination aus Werkstoff und Herstellverfahren untersucht wurde.

## 6. FreeCAD, technische Zeichnung und FEM

### Welche Datei beantwortet welche Frage?

Das **CAD-Modell** beschreibt die Geometrie. CAD steht für rechnergestütztes Konstruieren. Die **technische Zeichnung** legt fest, welche Merkmale bei Fertigung und Prüfung einzuhalten sind. Die **Finite-Elemente-Methode**, kurz FEM, berechnet eine Näherung für das Verhalten unter festgelegten Lasten und Randbedingungen.

In FreeCAD entsteht die Geometrie beispielsweise aus einer bemaßten Skizze und einer Aufpolsterung. Die vorhandenen Vollstäbe verwenden einen parametrischen Quader. Länge, Breite und Höhe lassen sich als Maße ändern. Der Arbeitsbereich **TechDraw** erzeugt daraus Ansichten und Bemaßungen. Der Arbeitsbereich **FEM** verwaltet unter anderem Material, Einspannung, Lasten, Netz und Ergebnisse.

### Was muss auf die Zeichnung?

- **Funktion und Bezug.** Die Einspannseite und die Fläche für die Dickenmessung eindeutig kennzeichnen. Die Seitenansicht muss zeigen, welche Richtung die Dicke bezeichnet.
- **Gestalt.** Ansichten und bei Bedarf Schnitte für Bohrungen, Einsätze, Lagersitze und Radien wählen. Funktionsmaße nur einmal eindeutig festlegen.
- **Maße und Grenzwerte.** Länge, Breite, Dicke und ihre erforderlichen Toleranzen angeben. Bei zwei Bohrungen auch Durchmesser und Lage zu geeigneten Bezügen festlegen.
- **Herstellung.** Werkstoff, Ausführung, erforderliche Nacharbeit und funktionswichtige Druckvorgaben in Zeichnung oder verknüpfter Fertigungsanweisung nennen.
- **Identifikation.** Benennung, Zeichnungsnummer, Änderungsstand, Maßstab, Maßeinheit und Datum im Schriftfeld festhalten.

**Wichtig für den Versuch.** Das vorhandene Modell bildet 100 mm freie Länge ab. Wenn die Probe 20 mm tief zwischen Backen eingespannt wird, benötigt sie bei stirnseitigem Lastangriff insgesamt 120 mm Länge. Wer einen 100-mm-Stab um 20 mm einspannt, erhält nur 80 mm freie Länge. Die berechnete Absenkung sinkt dann auf $(80/100)^3=0{,}512$ des ursprünglichen Werts. Für V4 wären das 1,600 mm statt 3,125 mm.

### Was rechnet die FEM?

Die FEM unterteilt den Körper in kleine Elemente. Die Elemente teilen sich Knoten, an denen das Programm hier die Verschiebungen bestimmt. Daraus berechnet es Dehnungen und Spannungen. Das Ergebnis hängt von Geometrie, Materialmodell, Lastangriff, Einspannung und Netz ab.

1. Geometrie und Einheiten kontrollieren. Die linke Stirnfläche ist im Beispiel in allen drei Raumrichtungen festgehalten.
2. Material zuweisen und die Last von **insgesamt 2 N** auf die rechte Stirnfläche verteilen.
3. Volumennetz erzeugen und an Bohrungen oder starken Geometrieänderungen gezielt verfeinern.
4. Gleichgewicht prüfen. Die Einspannung muss betragsmäßig 2 N und 200 N·mm aufnehmen.
5. Die **mittlere Absenkung der belasteten Stirnfläche** über mehrere Netzstufen vergleichen. Die größte lokale Spannung benötigt eine eigene Konvergenzprüfung.
6. Zuerst die Vollstäbe mit der Handrechnung prüfen. Anschließend den Einfluss der Bohrungen und der realen Einspannung untersuchen.

| Modell | Geometrie | Balkenformel | 3D-FEM · mittlere Absenkung | 3D-FEM · maximale Vergleichsspannung |
|---|---|---:|---:|---:|
| V4 | 4 mm, voll | 3,1250 mm | 3,0552 mm | 3,691 MPa |
| V8 | 8 mm, voll | 0,3906 mm | 0,3847 mm | 0,909 MPa |
| B4 | 4 mm, zwei Bohrungen | – | 3,1340 mm | 7,205 MPa |
| B8 | 8 mm, zwei Bohrungen | – | 0,3960 mm | 1,983 MPa |

**Einordnung der Ergebnisse.** Die Werte stammen aus den vier gespeicherten Netzstudien. Die FEM liegt bei V4 rund 2,23 % und bei V8 rund 1,50 % unter der jeweiligen Balkenrechnung. Beim letzten Verfeinern änderte sich die mittlere Absenkung in allen vier Fällen um weniger als 0,23 %. Diese Zahl beschreibt die Netzänderung im Modell. Sie sagt nichts über die Abweichung vom realen Druckteil aus.

**Warum die Bohrungen wichtig sind.** Bei B4 steigt die mittlere Absenkung gegenüber V4 nur um rund 2,6 %. Der höchste ausgewertete Spannungswert steigt dagegen von 3,691 auf 7,205 MPa. Die beiden freien Bohrungen mit je 3,4 mm Durchmesser wirken örtlich als Kerben. Ihre Mittelpunkte liegen 10 und 90 mm von der Einspannung entfernt, jeweils mittig zur Breite. Ein eingesetzter Bolzen würde den Kraftfluss verändern und erfordert ein anderes Modell.

Die von-Mises-Vergleichsspannung fasst mehrere Spannungskomponenten in einem Wert zusammen. Hier stammt das Maximum aus gemittelten Knotenspannungen. Für einen Schichtbruch kann eine andere Größe maßgebend sein, etwa die Zugspannung quer zu den Schichten. Für eine belastbare Aussage zur Festigkeit fehlen passende richtungsabhängige Grenzwerte und Versuche.

### Was liegt im FreeCAD-Paket vor?

Im vorhandenen [FreeCAD-Paket zum Biegeversuch](Roboterarm-FreeCAD-FEM/README.md) liegen V4 und V8 direkt im Hauptordner. B4 und B8 befinden sich im Unterordner `Zusatz-mit-Bohrungen`.

| Unterlage | Inhalt und Verwendung |
|---|---|
| `.FCStd` | Vier parametrische FreeCAD-Modelle mit TechDraw-Seite und FEM-Analyse, einschließlich Werkstoff, Netz, Einspannung, Last und Ergebnissen |
| [Vergleich und Zeichnungen als PDF](Roboterarm-FreeCAD-FEM/01-Vergleich-und-Zeichnungen.pdf) | S. 1–3 erläutern die Rechnung. S. 4–7 enthalten die technischen Zeichnungen. Für Maßstab 1:1 mit 100 % drucken und das 100-mm-Maß prüfen. |
| `.step` und `.3mf` | CAD-Austauschmodell und Dreiecksnetz in mm für die Druckvorbereitung. Die 3MF-Dateien im Paket enthalten kein Druckprofil. |
| `FEM/` | Netzstudien, Knotentabellen, Ergebnisfelder und Eingabedateien für einen optionalen CalculiX-Lauf |
| `Quellen/berechnen.py` | Python-Programm, das die gespeicherten Ergebnisse für die vier vorgesehenen Geometrien berechnet hat |
| `README.md` | Bedienung, Modellannahmen, Rechenweg und Hinweise zur Neuberechnung |

**Nach einer CAD-Änderung** die Zeichnung samt Schriftfeld prüfen, die Lastflächen kontrollieren, neu vernetzen und erneut rechnen. Das Python-Programm übernimmt Änderungen an der FCStd-Datei nicht automatisch. FreeCAD unterstützt den Gleichungslöser CalculiX. Im vorhandenen Paket wurde dessen Eingabeexport geprüft. Ein zusätzlicher CalculiX-Rechenlauf ist nicht dokumentiert.

## 7. Werkzeuge und Dateiformate

### Wie lässt sich die Arbeit mit KiCad auf FreeCAD übertragen?

Für dieses Lernprojekt übernimmt **FreeCAD** die mechanische Konstruktion. **KiCad** bleibt die Entwicklungsumgebung für Schaltplan und Leiterplatte. Beide Programme sind quelloffen. Die Modellierung und die Fertigungsdaten hängen vom jeweiligen Fachgebiet ab.

| Aufgabe | Elektronik mit KiCad | Mechanik mit FreeCAD |
|---|---|---|
| Entwurf | Schaltplan mit Bauteilen und Netzen | Skizze mit Maßen und geometrischen Bedingungen |
| Räumliche Ausführung | Leiterplattenkontur, Bauteilposition und Leiterbahnen | Volumenkörper, Bohrungen, Rippen und Baugruppe |
| Bearbeitbare Dateien | `.kicad_pro` für Projekteinstellungen, `.kicad_sch` für den Schaltplan, `.kicad_pcb` für das Layout | `.FCStd` für Geometrie, Konstruktionsschritte und gegebenenfalls Zeichnungen und Analysen |
| Automatisierung | `kicad-cli` für Prüfungen und Exporte, bei Bedarf Python und passende Schnittstelle | FreeCAD-Python, Makros oder separate parametrische Modelle mit CadQuery |
| Übergabe zwischen den Fachgebieten | Bestückte Leiterplatte als STEP-Modell exportieren | STEP-Modell einlesen, Schraublöcher und Bauraum prüfen |
| Prüfung | Elektrische Regeln und Layoutregeln | Maße, Kollisionsfreiheit, Bewegung, Festigkeit und Montage |
| Fertigung | Typisch Gerber- und Bohrdaten, bei Bestückung zusätzlich Stückliste und Positionsdaten | 3MF oder STL an den Slicer, anschließend druckerspezifische Maschinendaten |
| Änderungsverfolgung | Git für die Versionsverwaltung, GitHub bei Bedarf als Plattform | Git für Skripte und Dokumentation, zusammengehörige CAD- und Exportstände kennzeichnen |

**Praxisaufgabe am Servohalter.** Die Leiterplatte aus KiCad als STEP importieren. Befestigungsbohrungen, Stecker, Kabelbiegeraum und Werkzeugzugang prüfen. Fehlende 3D-Modelle der Bauteile ergänzen oder den benötigten Platz ausdrücklich als Reservierung modellieren. Danach den Halter in beiden Endlagen des Arms auf Kollision kontrollieren.

### Welche Dateien sind wirklich erforderlich?

| Datei oder Werkzeug | Wann sinnvoll? |
|---|---|
| `.FCStd` | Bearbeitbares Original dieses FreeCAD-Projekts. Bei einer skriptbasierten Konstruktion zusätzlich das erzeugende Skript sichern. |
| `.py` oder `.FCMacro` | Wenn Parameter, Prüfungen oder Exporte automatisch erzeugt und später reproduziert werden sollen |
| STEP | Bei Austausch von Volumengeometrie. Den vollständigen parametrischen Modellbaum im Original aufbewahren. |
| PDF | Für bemaßte Zeichnungen, Prüfmerkmale und die Weitergabe eines festen Änderungsstands |
| 3MF | Für den Slicer. Eine Modelldatei kann nur Geometrie enthalten. Ein gespeichertes Slicer-Projekt kann zusätzlich Profile und Einstellungen enthalten. |
| STL | Als Ausweichformat für Dreiecksnetze. Beim Import die Längeneinheit anhand eines bekannten Maßes prüfen. |
| G-Code oder maschinenspezifisches Format | Nach Auswahl von Drucker, Düse, Material und Druckprofil. Vor der Fertigung die Schichtvorschau prüfen. |

Der **Slicer** zerlegt das Modell in Schichten und plant die Druckbahnen. Für das Projekt eignen sich etwa PrusaSlicer oder OrcaSlicer. Python oder MATLAB dienen der Rechnung und Messauswertung. C++ mit PlatformIO kann die Mikrocontroller-Ansteuerung übernehmen. Markdown eignet sich für Versuchsprotokolle und Entscheidungen.

**KI sinnvoll einsetzen.** Codex oder Claude Code können ein Skript für wiederkehrende Varianten erstellen. Die Aufgabenbeschreibung braucht Maße, Einheiten, Bezugssystem, erlaubte Parameter und prüfbare Sollwerte. Für V4 und V8 eignet sich dieser Auftrag.

> Erzeuge in FreeCAD zwei getrennte Vollstäbe mit 100 mm Länge in X, 20 mm Breite in Y und 4 beziehungsweise 8 mm Dicke in Z. Prüfe vor dem Export die Außenmaße und die Volumina von 8 000 und 16 000 mm³. Stoppe den Export bei Abweichungen. Dokumentiere die Parameter und speichere jede Variante unter einem eigenen Namen.

Anschließend die Maße am erneut geöffneten Modell, an der Zeichnung und in der exportierten Datei vergleichen.

### Welche Norm hilft bei welcher Aufgabe?

| Referenz | Anwendungsbereich |
|---|---|
| [DIN EN ISO/ASTM 52900:2022-03](https://www.dinmedia.de/de/norm/din-en-iso-astm-52900/344258696) | Grundlagen und Begriffe der additiven Fertigung |
| [DIN EN ISO/ASTM 52910:2020-02](https://www.dinmedia.de/de/norm/din-en-iso-astm-52910/314069785) | Anforderungen, Richtlinien und Empfehlungen zur Konstruktion für die additive Fertigung |
| [DIN EN ISO 129-1:2022-02](https://www.dinmedia.de/de/norm/din-en-iso-129-1/333197796) | Grundlagen zur Angabe von Maßen und Toleranzen. Die funktional erforderlichen Grenzwerte ergeben sich aus dem Entwurf. |
| [ISO 10303-1:2024](https://www.iso.org/standard/83105.html) | Überblick und Grundprinzipien der Normenreihe ISO 10303 zum Austausch von Produktdaten, bekannt als STEP |
| [ISO/IEC 25422:2025](https://www.iso.org/standard/90283.html) | Zentrale Spezifikation und Erweiterungen des Dateiformats 3MF |

Die Übersicht ordnet die veröffentlichten Anwendungsbereiche ein. Eine vollständige Normprüfung der Zeichnungen war kein Bestandteil des Beispiels.

## 8. Weiterbildungsplan in zwölf Modulen

Die Kennungen **M01 bis M12** bezeichnen die Konstruktionsthemen. Die zweistelligen Nummern in der zweiten Spalte verweisen auf die 20 Lernmodule des Gesamtplans. **M1.1 und M1.3** sind dagegen einzelne Messversuche am Servoarm.

| Modul | Gesamtplan | Praktische Aufgabe | Nachweis zum Abschluss |
|---|---|---|---|
| M01 · Kräfte und Drehmomente | 02, 05 | Die 14-g-Last versetzen oder mit dem Kraftmesser senkrecht zur Hebelrichtung ziehen. | Drei wirksame Hebelarme, Kräfte und berechnete Momente mit Einheiten |
| M02 · Statik und Schwerpunkt | 02, 07 | Greifer, Last und Armglieder getrennt freischneiden. Zwei Armstellungen vergleichen. | Kräfteplan mit Schwerpunktlagen und nachvollziehbarem Schulterdrehmoment |
| M03 · Elastizität und Biegung | 03, 10 | V4 und V8 bei gleicher freier Länge berechnen und messen. | Kraft-Weg-Diagramm und begründeter Vergleich mit dem theoretischen Faktor 8 |
| M04 · Festigkeitslehre | 03, 10, 20 | Kritische Stellen an V4 und B4 markieren. Passende Werkstoffdaten und Grenzen des Nachweises ermitteln. | Gegenüberstellung von Nennspannung, lokaler Spannung und möglicher Versagensart |
| M05 · Werkstoffkunde | 03, 19 | Je eine Serie aus PLA und PETG bei gleicher Geometrie vergleichen. | Masse, Kurzzeitabsenkung und Verhalten während der Haltezeit |
| M06 · Fertigungstechnik | 19, 20 | Druckrichtung und Wandzahl in getrennten Reihen ändern. | Dokumentiertes Druckprofil, Istmaße und Vergleich mehrerer Proben |
| M07 · Maschinenelemente | 05, 07, 19 | Eine feste Schraubverbindung und eine bewegliche Bolzenverbindung entwerfen. | Zwei Schnittzeichnungen mit Kraftfluss, Grenzmaßen und Sicherung |
| M08 · FreeCAD und Python | 11, 18, 19 | Den Servoarm parametrisch modellieren und eine Maßänderung automatisieren. | Wieder geöffnete Modelle mit geprüften Maßen, TechDraw-Zeichnung und reproduzierbarem Export |
| M09 · Kinematik | 05, 06 | Aus zwei Winkelpaaren die Spitzenposition berechnen und am Raster kontrollieren. | Soll- und Istkoordinaten, Abweichungen und zugehörige Hebelarme |
| M10 · Dynamik | 07, 08 | Dieselbe Zielposition mit zwei Bewegungsprofilen anfahren. | Zeitverlauf, Überschwingen, Strom und Endposition für beide Profile |
| M11 · FEM | 03, 10, 11, 20 | Reaktionskräfte und Netzstudie prüfen, anschließend Rechnung, FEM und Messung vergleichen. | Tabelle mit identischen Lastfällen und erklärten Abweichungen |
| M12 · Systementwicklung | 19, 20 | Eigenes Armglied mit Halter, Gelenk und Greifer aufbauen. | Prüfbericht zu Funktion, Position, Wiederholbarkeit und noch offenen Dauerprüfungen |

**Empfohlener Einstieg.** M01 und M02 am vorhandenen Arm bearbeiten. Für M03 die vorbereiteten Modelle verwenden. Wer die Probe selbst fertigt, zieht die Maßänderung aus M08 und die Druckdokumentation aus M06 vor. M04 und M11 anschließend gemeinsam auswerten. M12 führt die Einzelergebnisse am montierten System zusammen.

### Einheitliche Lernmethode für jedes Modul

1. **Funktion klären.** Welche physikalische Wirkung entscheidet über Erfolg oder Misserfolg? Prüfgröße und Zielwert festlegen.
2. **Zusammenhang herleiten.** Skizze anfertigen, Größen mit Einheiten versehen und die Annahmen der Formel nennen.
3. **Von Hand rechnen.** Eine Vorhersage und einen einfachen Grenzfall berechnen, etwa die Absenkung bei null Zusatzlast.
4. **Konstruieren.** Das Teil in FreeCAD modellieren. Bei KI-Unterstützung Parameter, Kontrollmaße und Grenzfälle vorgeben.
5. **Simulieren.** Mit Python, MATLAB oder FEM genau die Größe bestimmen, die später gemessen wird.
6. **Fertigen.** Material, Druckprofil, Ausrichtung, Revisionsstand und Istmaße dokumentieren.
7. **Messen.** Aufbau, Nullwert, Belastungsdauer, Wiederholungen und Rohwerte erfassen.
8. **Vergleichen.** Abweichung berechnen und die Aussagekraft des Messverfahrens beurteilen.
9. **Verbessern.** Einen Einfluss gezielt ändern und die Wiederholungsprüfung unter gleichen Bedingungen durchführen.
10. **Dokumentieren.** Entscheidung, Begründung, offene Fragen und den nächsten Versuch festhalten.

### Messblatt für den ersten Biegeversuch

**Aufbau.** Die Probe fest und reproduzierbar einspannen. Die freie Länge bis zur Wirkungslinie der Kraft messen. Eine Ablesung an der Einspannung hilft, eine Bewegung der Vorrichtung zu erkennen. Die Kraft schrittweise aufbringen. Bei Rissen, nachlassender Klemmung oder unerwartetem Verhalten den Versuch beenden.

**Messmittel.** Bei 1 N ergibt die Balkenrechnung für V8 nur 0,1953 mm Absenkung. Eine Millimeterskala kann diese Änderung nicht zuverlässig unterscheiden. Für diesen Versuch bietet sich eine Messuhr mit 0,01 mm Auflösung an. Messkraft, Steifigkeit der Halterung und tatsächliche Messunsicherheit zusätzlich prüfen.

**Vorschlag für eine Vergleichsreihe.** Je Probe zunächst drei Lastwechsel mit gleicher Haltezeit durchführen. Beispielsweise jeweils 5 s nach Belastung und 5 s nach Entlastung ablesen. Für Kriechen eine gesonderte längere Zeitreihe planen. Mit mehreren unabhängig gedruckten Proben lässt sich die Streuung der Fertigung untersuchen.

| Probe und Lauf | Istmaße b × h × L in mm | Kraft in N | Nullwert in mm | Unter Last in mm | Entlastet in mm | Haltezeit in s |
|---|---|---:|---:|---:|---:|---:|
| V4 · 1 | … | … | … | … | … | … |
| V8 · 1 | … | … | … | … | … | … |
| … | … | … | … | … | … | … |

Die Absenkung ist der Betrag der Differenz zwischen Lastwert und Nullwert. Der verbleibende Versatz ergibt sich aus der Ablesung nach Entlastung gegenüber dem Nullwert. Für einen von null verschiedenen Rechenwert gilt

$$\mathrm{Abweichung}=\frac{f_\mathrm{Messung}-f_\mathrm{Rechnung}}{f_\mathrm{Rechnung}}\cdot100\,\%.$$

**Entscheidung im Lernversuch.** Liegt der Messwert einschließlich der angesetzten Unsicherheit vollständig unter oder auf dem zulässigen Höchstwert, gilt die Anforderung für diesen Versuch als erfüllt. Liegt das gesamte Intervall darüber, ist sie verfehlt. Schneidet es die Grenze, bleibt das Ergebnis offen. So würde etwa ein angenommener Messwert von 0,48 ± 0,04 mm den Bereich 0,44 bis 0,52 mm abdecken. Für die Beispielgrenze von 0,50 mm wäre das Urteil offen.

Die **Verifikation** prüft, ob der Stab die festgelegte Absenkung einhält. Die **Validierung** klärt anschließend am vollständigen Arm, ob der Greifer das Werkstück unter den vorgesehenen Einsatzbedingungen zuverlässig erreicht, hält und ablegt.

## 9. Lesepfad und Quellen

### Welche Seiten helfen bei der nächsten Entscheidung?

Die Fachbibliothek des Gesamtplans verzeichnet 60 Titel. Die folgenden zwei Lehrbücher sind als geplante Ergänzungen berücksichtigt. Alle Seitenzahlen beziehen sich auf die genannten Lehrbuchausgaben.

- **Gross, Hauger, Schröder und Wall** · [Technische Mechanik 2 – Elastostatik](https://link.springer.com/book/10.1007/978-3-662-68423-8), 15. Auflage 2024. [Verlagsverzeichnis](https://link.springer.com/content/pdf/bfm%3A978-3-662-68423-8/1).
- **Spura, Fleischer, Wittel und Jannasch** · [Roloff/Matek Maschinenelemente](https://link.springer.com/book/10.1007/978-3-658-46492-9), 27. Auflage 2025. [Verlagsverzeichnis](https://link.springer.com/content/pdf/bfm%3A978-3-658-46492-9/1).

| Schritt | Fundstelle | Aufgabe nach der Lektüre |
|---|---|---|
| 1 · Hebelarm und Schwerpunkt | Vorhandener Gross TM1, 16. Aufl., Abschn. 3.1.2 und 3.1.4 ab S. 44 und 49, Abschn. 4.2 ab S. 85 | Freikörperbild der 14-g-Probe und getrennte Momente von Last und Eigengewicht |
| 2 · Elastizität und Biegung | Gross TM2, [Kap. 1](https://link.springer.com/chapter/10.1007/978-3-662-68423-8_1) ab S. 1, [Kap. 4](https://link.springer.com/chapter/10.1007/978-3-662-68423-8_4), Abschn. 4.2–4.5 ab S. 80, 96, 100 und 103 | V4 und V8 mit dem tatsächlichen Querschnitt berechnen |
| 3 · Spannung und Festigkeit | Gross TM2, [Abschn. 3.3](https://link.springer.com/chapter/10.1007/978-3-662-68423-8_3) ab S. 73 und Roloff/Matek, [Abschn. 3.7.2–3.7.3](https://link.springer.com/chapter/10.1007/978-3-658-46492-9_3) ab S. 76 und 78 | Nennspannung, örtliche Spannung und Lastwechsel unterscheiden |
| 4 · Toleranzen und Passungen | Roloff/Matek, [Kap. 2](https://link.springer.com/chapter/10.1007/978-3-658-46492-9_2), S. 23–40, besonders Abschn. 2.2.3 und 2.2.5 ab S. 31 und 33 | Grenzmaße für die Dicke und Spiel einer Bolzenverbindung ermitteln |
| 5 · Schraube oder Bolzen | Roloff/Matek, [Kap. 8](https://link.springer.com/chapter/10.1007/978-3-658-46492-9_8), Abschn. 8.2.2 und 8.3.1 ab S. 250 und 258, [Kap. 9](https://link.springer.com/chapter/10.1007/978-3-658-46492-9_9), Abschn. 9.2.2 und 9.2.3 ab S. 312 und 316 | Eine Klemmstelle und ein bewegliches Gelenk im Schnitt darstellen |
| 6 · Achse, Welle und Lager | Roloff/Matek, [Kap. 11](https://link.springer.com/chapter/10.1007/978-3-658-46492-9_11) ab S. 391, [Kap. 14](https://link.springer.com/chapter/10.1007/978-3-658-46492-9_14) ab S. 551 und [Kap. 15](https://link.springer.com/chapter/10.1007/978-3-658-46492-9_15) ab S. 611 | Lagerreaktionen bestimmen und Wälz- oder Gleitlager begründet auswählen |
| 7 · Verdrehung und Bewegung | Gross TM2, [Abschn. 5.2](https://link.springer.com/chapter/10.1007/978-3-662-68423-8_5) ab S. 161 und vorhandener Mareczek, Band 1, Kap. 5 ab S. 209 | Die elastische Verdrehung der Welle und das Beschleunigungsmoment getrennt bewerten |

**Abgleich mit dem Gesamtplan.** Nach der dort verwendeten Bewertung verbessern die Ergänzungen die Lernmöglichkeiten für M04 und M07. Acht von zwölf Themen gelten dann als gut abgedeckt. M05, M06 und M11 brauchen zusätzlich Materialdaten, Druckversuche und praktische FEM-Übungen. Für M08 bleibt eine Lücke im Buchbestand, die sich mit der FreeCAD-Dokumentation und eigener Modellarbeit bearbeiten lässt.

### Herkunft und Aussagekraft

- **Eigene Messungen.** Die Halteprobe M1.1 steht mit statischen Lastmomenten im [3D-Modell des Arms](../doku/messungen/rc-servo-arm-3d.html), die Messungen am Arm im [Messblatt](../doku/messungen/rc-servo-messblatt-arm.md).
- **Theorie.** [Engineering Statics zur Momentenbildung](https://engineeringstatics.org/moment-of-force.html) und [University of Memphis zu Balkenformeln](https://www.ce.memphis.edu/4122/notes/pdfs/beam_deflections_and_slopes.pdf) ergänzen die Lehrbücher. Die Grenzwerte und Zahlenbeispiele für Dicke, Passung und Messunsicherheit sind didaktische Annahmen.
- **Simulation.** Abschnitt 6 verwendet die jeweils feinste Netzstufe der vier Dateien `FEM/Netzstudie.json` des verlinkten FreeCAD-Pakets. Es liegen hier keine gemessenen Absenkungen gedruckter V4- oder V8-Proben vor.
- **Fachliteratur zum Kriechen.** Adibeig, Vakili-Tahami und Saeimi-Sadigh (2023) untersuchten experimentell und numerisch den Einfluss von Aufbau- und Bahnrichtung auf gedruckte PLA-Proben. [Publikation und Zusammenfassung](https://pubmed.ncbi.nlm.nih.gov/37467555/). Die dort untersuchten Proben liefern keine Grenzwerte für diesen Roboterarm.
- **Druckpraxis.** Prusa erläutert [Filamente](https://help.prusa3d.com/de/filament-material-guide), [Schichten und Konturen](https://help.prusa3d.com/de/article/schichten-und-konturen_1748) und [3MF-Projekte](https://help.prusa3d.com/de/article/projekte-als-3mf-speichern_1773). Die Herstellerinformationen dienen der Orientierung. Konkrete Druckparameter richten sich nach dem verwendeten Produkt.
- **Software.** [FreeCAD und Python](https://www.freecad.org/features/), [Einstieg in TechDraw](https://www.freecad.org/news/tutorial-getting-started-with-techdraw/), [FreeCAD FEM und CalculiX](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/FEM_CalculiX.md), [KiCad-Projektdateien](https://docs.kicad.org/master/de/kicad/kicad.html) und [KiCad-Kommandozeile](https://docs.kicad.org/master/en/cli/cli.html).

