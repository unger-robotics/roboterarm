---
title: "Stufe 0: Messwerte, Stückliste und Datenblätter im Code"
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Hardware & Messung"
tags:
  - roboterarm
  - waveshare-4dof
  - messung
  - kinematik
  - stueckliste
  - datenblatt
---

# Stufe 0: Messwerte, Stückliste und Datenblätter im Code

**KI:** Claude Opus 5.5, von Jan Unger gepromptet · **Version:** 2026-12-14

Die Messungen am aufgebauten Waveshare-17257-Arm (03.12. bis 11.12.2026) liegen seit dem 12.12.2026 in diesem Repo, zusammen mit Stückliste, Datenblättern, Anforderungen, Plänen, Code-Regeln und der Firmware. Das Repo ist eigenständig; es braucht keinen anderen Ordner. Der Stufe-0-Treiber rechnet mit diesen Werten, nicht mehr mit Annahmen aus dem Gesamtplan (Dokument 09) und der Anforderungsspezifikation (Dokument 17).

## Übernommene Unterlagen

| Ordner              | Inhalt                                                                                                                                                                                                                                                                                                                                                                                          |
|:--------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `hardware/`         | [[rc-servo-stueckliste]]: acht bestellte Artikel für 172,14 €, vorhandene Teile, Verträglichkeit von Netzteil, HAT, Kamera und Kegeln (md und pdf)                                                                                                                                                                                                                                              |
| `messungen/`        | [[rc-servo-messblatt-arm]] (Armmaße Teil A, Servozuordnung Teil B, Gelenkwinkel Teil C, Greifer Teil E), [[rc-servo-achsenbereiche]] (Endanschläge), [[rc-servo-oszilloskop]] (PWM-Takt), [[befehle]] (Konsole), `rc-servo-arm-3d.html`, `stellen.json` (G1, A1, W0, W175)                                                                                                                                |
| `datenblatt/`       | Servo Driver HAT (Handbuch, Schaltplan), PCA9685, RT9193, MP1584, I²C-Spezifikation (NXP 2021), Waveshare-17257-Datenblatt und Montageanleitung, XIAO-ESP32-S3-Pinbelegung und Hardware-Bericht, Stativ NEEWER TL253A, Lampe, C270-Stativadapter (STL), Federkraftmesser                                                                                                                        |
| `images/messungen/` | Oszilloskopbilder, C270-Einstellbilder, Fotos zu Teil C (`teil_c1/`, `teil_c2/`), Seiten- und Draufsicht des Messblatts, Fotos zum Umsetztest (`AK-01`); ohne Videos und HEIC                                                                                                                                                                                                                   |
| `projekt/`          | [[rc-servo-plaene]] (Schaltpläne, Funktionspläne, Zustandsdiagramm der Firmware), [[rc-servo-code-regeln]] (V-Modell; die Regeln C1–C42 stehen in der Fassung vor Commit ef69f02, `git show ef69f02^:doku/projekt/rc-servo-code-regeln.md`), je md und pdf; Bilder in `images/plaene/`. Die frühere Notiz `rc-servo-anforderungen` aus dem Nachbarprojekt ist am 13.12.2026 entfallen: Ihre Firmware-Regeln stehen als `ANF-FW-01` bis `ANF-FW-15` in Dokument 17, ihre gemessenen Randbedingungen in der Tabelle unten |
| `lernen/`           | [[rc-servo-aufgabe-oszillator]]: Herleitung des PWM-Takts (Prescaler, $25{,}848\,\text{MHz}$)                                                                                                                                                                                                                                                                                                   |
| `../firmware/`      | Firmware Etappe 1 (PlatformIO): `src/`, `lib/`, `test/` mit 38 Komponententests                                                                                                                                                                                                                                                                                                                 |

Die Messnotizen nennen noch Mitschriften `firmware/monitor/*.tsv` und Python-Skripte, die nicht übernommen sind; die Werte daraus stehen in den Notizen selbst.

## Was jetzt im Code steht

| Größe                   | Wert                                                                                                                                                                                                               | Datei                                                 |
|:------------------------|:-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|:------------------------------------------------------|
| Versorgung              | $12{,}0\,\text{V}$, Strombegrenzung $1{,}4\,\text{A}$ (`ANF-HW-03`), vorher hier $9\,\text{V}/2\,\text{A}$                                                                                                         | `config/waveshare_4dof.yaml` → `hardware`             |
| Firmware                | `firmware/` (PlatformIO), Befehle `FREIGABE`, `PULS`, `ZUSTAND`, `STOPP`, `SPERREN`, `HILFE`, `FAHRE`                                                                                                              | `firmware/README.md`, `drivers/rc_servo_protokoll.py` |
| I2C-Bus                 | SDA an D4/GPIO5 (blaue Leitung), SCL an D5/GPIO6 (grüne Leitung), je $4{,}7\,\text{k}\Omega$ nach XIAO-3V3; der PCA9685 antwortet unter `0x40` [gemessen 2026-12-03, I2C-Scan]                                     | `hardware`, `firmware/src/pca9685.cpp`                |
| PCA9685-Takt            | Oszillator $25{,}848\,\text{MHz}$ statt $25\,\text{MHz}$ [gemessen 2026-12-03, Oszilloskop], Vorteiler 125, also $50{,}08\,\text{Hz}$                                                                              | `hardware.pca9685_osc_hz`, `firmware/lib/pwm/pwm.cpp` |
| 5-V-Regler              | Schaltregler des HAT, höchstens $3\,\text{A}$ für alle Servos zusammen; deshalb fährt eine Achse zur Zeit (`ANF-FW-04`), und die Achsen schalten im Abstand von $1\,\text{s}$ zu (`ANF-FW-14`)                     | `hardware.servo_driver`, `firmware/src/main.cpp`      |
| Kanäle                  | 0 Drehachse (MG996R), 1 Unterarm $\beta$ (MG996R seit 13.12.2026, vorher MG90S), 2 Oberarm $\alpha$, 3 Greifer; vorher war 1/2 als Schulter/Ellbogen vertauscht                                                    | `servos`                                              |
| Endanschläge            | 575–2500 (seit 12.12.2026, vorher 750–2400), 600–1450 (seit 13.12.2026, vorher 500–1450), 950–2325 (seit 12.12.2026, vorher 2200), 1200–1800 µs                                                                    | `servos`; im Betrieb aus `HILFE`                      |
| Armmaße                 | $L_1 = L_2 = 80\,\text{mm}$, $d = 48\,\text{mm}$, $e = 10\,\text{mm}$; wirksam $h_0 = 85\,\text{mm}$ (gemessen $80$) und $r_0 = 2{,}7\,\text{mm}$ (vorher $11{,}4$), beide am 13.12.2026 beim Greifen nachgestellt | `kinematics`                                          |
| Drehachse               | $(-2{,}6 \mid -25{,}5)\,\text{mm}$ im Feld des A4-Kalibrierblatts (seit 13.12.2026, vorher $(-3{,}1 \mid -30{,}6)$), Versatz Achse 0 $-2{,}3^\circ$ (Achse 0 fährt ihr Ziel immer von unten an)                    | `kinematics`, `safety.ueberschwingen_dreh_us`         |
| Gelenkwinkel            | Stützstellen je Achse (31, 8 und 11 Punkte), Kopplung $0{,}158$                                                                                                                                                    | `kinematics`, `drivers/kinematik_4dof.py`             |
| Greifer                 | $1235\,\text{µs}$ gegriffen, $1450\,\text{µs}$ offen zum Anfahren ($6$ bis $8\,\text{mm}$ Spiel)                                                                                                                   | `gripper`                                             |
| Greifpunkt zu Marker 10 | $33\,\text{mm}$ vor, Marker $53\,\text{mm}$ über dem Tisch, wenn die Backen auf $16\,\text{mm}$ stehen (seit 13.12.2026, vorher $50$)                                                                              | `vision_calibration`, `workspace_scan`                |
| Passmarken              | Mitten $(\pm 120 \mid 25)$ und $(\pm 120 \mid 160)\,\text{mm}$, Kante $30\,\text{mm}$                                                                                                                              | `vision_calibration.board_corner_coords_mm`           |

Die Namen in der ersten Spalte sind zugleich Marken: `[doku/21: Kanäle]` in einem Kommentar von Firmware, Treiber oder Config meint die Zeile „Kanäle“ dieser Tabelle, `[doku/21: Fahren]` den Punkt „Fahren“ im nächsten Abschnitt. `ANF-…` und `AK-…` verweisen auf Dokument 17, FMEA `F1`–`F11` und `M1`–`M6` auf Dokument 20, `C…` auf die Regeln C1–C42 in [[rc-servo-code-regeln]] (Fassung vor Commit ef69f02: `git show ef69f02^:doku/projekt/rc-servo-code-regeln.md`).

Die Umrechnung vom Ort zum Arm (Messblatt Teil A und C):

$$
R = r_0 + L_1 \cos\alpha + L_2 \cos\beta + d, \qquad z = h_0 + L_1 \sin\alpha + L_2 \sin\beta - e
$$

$$
\alpha = \alpha_\text{Tabelle}(u_2) + k \cos\alpha_\text{Tabelle}\,(\beta - \beta_\text{Bezug}), \qquad k = 0{,}158,\ \beta_\text{Bezug} = -1{,}8^\circ
$$

Die Probe liegt in `tests/test_kinematik_4dof.py` (mit dem Stand bis 12.12.2026: MG90S an Achse 1, alte Drehachse): Die Orte G1 $(0 \mid 120 \mid 15)\,\text{mm}$ und A1 $(-81{,}5 \mid 98 \mid 15)\,\text{mm}$ ergeben die angelernten Pulsbreiten $(1545, 500, 2180)$ und $(1900, 500, 2180)\,\text{µs}$ auf $5\,\text{µs}$ genau.

## Folgen für Planer und Messreihen

- **Arbeitsraum.** Mit den Endanschlägen erreicht der Greifpunkt den Tisch in Greifhöhe ($z = 16\,\text{mm}$) nur auf einem Ring von etwa $154{,}5$ bis $176\,\text{mm}$ um die Drehachse; in Transithöhe $z = 55\,\text{mm}$ reicht er von $133{,}5$ bis $202\,\text{mm}$ [gerechnet mit `drivers/kinematik_4dof.py`, Stand 2026-12-13 nach dem Umsetzen]. Innen begrenzt Achse 1 bei $600\,\text{µs}$, außen Achse 2 bei $2325\,\text{µs}$. Das „Halbmond-Band“ aus Dokument 13 ist also auf Stufe 0 ein schmaler Ring.
- **Sortierzonen.** Die Zonen in `llm_planner.sorting_zones_mm` liegen deshalb mittig auf $R = 170\,\text{mm}$ (seit 13.12.2026, vorher $154\,\text{mm}$): links bei $125^\circ$ bis $145^\circ$, Mitte bei $86^\circ$ und $94^\circ$, rechts bei $35^\circ$ bis $55^\circ$ (Feldwinkel, $0^\circ = +x$). Kegel zum Sortieren gehören auf den Ring zwischen etwa $60^\circ$ und $80^\circ$ oder $100^\circ$ und $120^\circ$. Abgelegt wird in Greifhöhe ($z_\text{place} = 16\,\text{mm}$), wie beim Umsetztest (`AK-01`).
- **Fahren.** Die Firmware fährt eine Achse zur Zeit. Der Treiber hebt mit Achse 1 zuerst und von oben, zieht Achse 2 vor dem Drehen ein und senkt zuletzt. Achse 2 und Achse 0 kommen immer von unten an ihr Ziel ($50$ bzw. $40\,\text{µs}$ darunter, `safety.ueberschwingen_rechts_us` und `ueberschwingen_dreh_us`). Alle Zwischenstellungen prüft er vorher gegen $z_\text{min}$. Tempo $100\,\text{µs/s}$ bei `speed = 0.5`, wie am Arm erprobt.
- **E-Stop.** `emergency_stop()` sendet `SPERREN` (Stopp-Kategorie 0): Der Arm wird kraftlos und kann absinken. `reset_emergency_stop()` sendet `FREIGABE`, danach fährt der Arm die Startstellung an.

## Servotausch an Achse 1 (13.12.2026)

**Anlass.** Am 12.12.2026 kam der MG90S an Kanal 1 (Unterarm $\beta$) unter Last nur noch bis etwa $650$ bis $730\,\text{µs}$. Beim Anheben aus dieser Stellung blockierte er ($0{,}4\,\text{A}$ bei $12\,\text{V}$ am Netzteil). Ohne Last lief er bis $600\,\text{µs}$. Am 11.12.2026 kam er mit Last noch bis $600\,\text{µs}$. Vermutlich hat ihn das wiederholte Blockieren geschwächt. Foto der Stellung vom 12.12.2026: `images/messungen/klemmstelle-2026-12-12.jpg`. Mit einer unteren Grenze von $700\,\text{µs}$ wäre in Greifhöhe nur $R = 181 \ldots 188{,}5\,\text{mm}$ geblieben.

**Tausch.** Kanal 1 trägt jetzt einen MG996R, wie die Drehachse. Gestänge und Hebel sind dieselben. Der Hebel ist in der Startstellung $1450\,\text{µs}$ aufgesteckt.

**Erprobung [gemessen 2026-12-13]:**

- Ohne Gestänge dreht der MG996R von $500$ bis $1450\,\text{µs}$ etwa $90^\circ$ (Augenmaß). Der Nennwert der Firmware ist $85{,}5^\circ$, der alte MG90S im Arm schaffte $79{,}4^\circ$.
- Mit Gestänge fuhr Achse 1 mit $50\,\text{µs/s}$ in Stufen $1450 \to 1300 \to 1000 \to 700 \to 600 \to 500\,\text{µs}$ und zurück auf $1450\,\text{µs}$. Alle Stufen liefen sauber, auch das Anheben aus der tiefsten Stellung, an dem der MG90S blockiert hatte. Die Versorgung brach dabei nicht ein.
- **Beobachtung am Arm:** Bei gleichem Gestänge läuft der MG996R sauberer und entspannter als der MG90S und zieht weniger Strom. Abgelesen am Netzteil (ganzer Arm, alle vier Achsen haltend): $0{,}029\,\text{A}$ bei $500\,\text{µs}$ und $12\,\text{V}$, $0{,}18\,\text{A}$ bei $600\,\text{µs}$ (rund um ein kurzes Umstellen auf $9\,\text{V}$ abgelesen, Spannung dabei nicht sicher). Zum Vergleich der blockierende MG90S: $0{,}4\,\text{A}$. Das Gehäuse des MG996R blieb kalt.
- **Unteres Ende.** Von $500$ auf $600\,\text{µs}$ bewegten sich weder Hebel noch Unterarm. Unter etwa $600\,\text{µs}$ dreht der MG996R also nicht weiter, und zwar ohne Anschlag: kaum Strom, Servo kalt. Die Kamera sah zwischen $600$ und $500\,\text{µs}$ nur $1{,}5^\circ$. Deshalb gilt jetzt der Endanschlag $600 \ldots 1450\,\text{µs}$ in Firmware, YAML und Treiber. Die obere Grenze $1450\,\text{µs}$ stammt vom Brummen des MG90S.
- **Oberes Ende [gemessen 2026-12-13].** Von unten in Schritten von $50\,\text{µs}$ mit $150\,\text{µs/s}$ auf $1450\,\text{µs}$ gefahren, brummt der MG996R nicht; am Netzteil stehen $0{,}036\,\text{A}$, bei $1400\,\text{µs}$ $0{,}025\,\text{A}$, ebenfalls ohne Brummen. Die Grenze $1450\,\text{µs}$ ist damit für den MG996R geprüft. Der MG90S hatte von unten angefahren mit $0{,}09$ bis $0{,}14\,\text{A}$ gebrummt. Der Treiber fährt Achse 1 weiter von oben an, weil ihre Tabelle so gemessen ist.
- **Tabelle** (`experiments/achse1_messen.py`, Kamera, Achse 2 bei $1500$ und $1700\,\text{µs}$, Mittel): $600/800/1000/1100/1200/1300/1400/1450\,\text{µs} = -71{,}3/-56{,}4/-38{,}5/-30{,}6/-22{,}0/-14{,}5/-7{,}9/-7{,}1^\circ$. Der Hebel sitzt bei $1450\,\text{µs}$ also auf etwa $\beta = -7^\circ$ statt auf $0^\circ$. Die Abtriebswelle des MG996R hat 25 Zähne [gemessen 2026-12-14, vom Nutzer gezählt; Tower Pro nennt keine Zahl], ein Zahn sind also $360^\circ / 25 = 14{,}4^\circ$ [gerechnet]. Rohdaten: `data/achse1_messen_20261213_121831.csv`.
- **Hinweis Versorgung.** Wird ein Servo bei eingeschalteter Versorgung angesteckt, kann die Spannung kurz einbrechen. Der PCA9685 startet dann neu, und die Firmware sperrt mit `FEHLER PCA_VORTEILER`. Servos deshalb nur bei ausgeschaltetem Netzteil stecken.

**Folgen.** Der Ring in Greifhöhe reichte damals über $R \approx 162{,}5 \ldots 188{,}5\,\text{mm}$ (vorher $151 \ldots 188{,}5\,\text{mm}$; nach dem Nachstellen von $r_0$, siehe unten, $157 \ldots 183{,}5\,\text{mm}$; heute $154{,}5 \ldots 176\,\text{mm}$, Stand 13.12.2026). Sortierzonen und Testpunkte liegen deshalb mittig auf dem Ring. Die angelernten Stellen G1 und A1 vom 10.12.2026 liegen innerhalb des inneren Rands des Rings; die Tests prüfen sie weiter mit dem Stand vom 12.12.2026 (MG90S, alte Drehachse).

**Drehachse neu gemessen [gemessen 2026-12-13].** `experiments/drehachse_messen.py`: Der Arm ist gestreckt ($z = 55\,\text{mm}$, Spitze $R = 170\,\text{mm}$), Achse 0 fährt $700 \ldots 2400\,\text{µs}$ auf- und abwärts, 28 Orte von Marker 10. Der Kreis durch diese Orte hat seine Mitte bei $(-2{,}6 \mid -25{,}5)\,\text{mm}$, $5{,}1\,\text{mm}$ neben der alten $(-3{,}1 \mid -30{,}6)\,\text{mm}$. Radius $131{,}1\,\text{mm}$, Rest $0{,}34\,\text{mm}$ RMS. Der Winkel um die neue Achse liegt im Mittel $2{,}2^\circ$ im Uhrzeigersinn neben der Tabelle (je Puls $-0{,}9$ bis $-4{,}2^\circ$). Der Versatz `achse0_versatz_grad` stand deshalb damals auf $-2{,}6^\circ$ statt $-0{,}4^\circ$ (heute $-2{,}3^\circ$, Stand 13.12.2026, siehe Umsetztest). Die Umkehrspanne von Achse 0 beträgt im Mittel $1{,}1^\circ$, höchstens $1{,}7^\circ$. Rohdaten: `data/drehachse_20261213_124142.csv`.

**Kreisscheibe in Greifhöhe [gemessen 2026-12-13].** $z = 15\,\text{mm}$, Feldwinkel $45/70/90/110/135^\circ$, $R = 163{,}5 \ldots 187{,}5\,\text{mm}$, 25 Punkte, alle angefahren und mit Kamera gemessen. Vor der neuen Drehachse: Fehler im Mittel $9{,}8\,\text{mm}$, größter $13{,}5\,\text{mm}$; radial $-0{,}9\,\text{mm}$, tangential $-9{,}5\,\text{mm}$ (im Uhrzeigersinn); Marker 10 im Mittel $56{,}3\,\text{mm}$ hoch statt $50\,\text{mm}$, die Spitze also etwa $6\,\text{mm}$ zu hoch. Rohdaten: `data/kreisscheibe_20261213_123057.csv`.

**Kontrolle mit neuer Drehachse und neuem Versatz [gemessen 2026-12-13].** Dasselbe Raster, 25 von 25 Punkten gemessen. Fehler im Mittel $6{,}7\,\text{mm}$ statt $9{,}8\,\text{mm}$, größter $10{,}9\,\text{mm}$ statt $13{,}5\,\text{mm}$. Tangential im Mittel $-2{,}8\,\text{mm}$ statt $-9{,}5\,\text{mm}$, je Winkel aber verschieden: bei $45^\circ$ und $70^\circ$ etwa $-6$ bis $-7\,\text{mm}$, bei $90^\circ$ bis $135^\circ$ $-1$ bis $+1\,\text{mm}$. Das passt zur Form der Tabelle von Achse 0 (je Puls $-0{,}9$ bis $-4{,}2^\circ$ neben der Tabelle, siehe oben). Radial liegt die Spitze jetzt im Mittel $5{,}2\,\text{mm}$ zu weit innen, innen ($R = 163{,}5$) etwa $9\,\text{mm}$, außen ($187{,}5$) etwa $2{,}5\,\text{mm}$. Die Pulse für Achse 1 und 2 sind dieselben wie vorher, und bei $90^\circ$ landet die Spitze am selben Ort ($y \approx 129\,\text{mm}$). Die alte Drehachse lag $5\,\text{mm}$ weiter vom Feld weg und hat diesen radialen Fehler des Modells verdeckt. Marker 10 im Mittel $56{,}9\,\text{mm}$ hoch. Rohdaten: `data/kreisscheibe_20261213_124400.csv`.

**Radialer Fehler nachgestellt [gemessen 2026-12-13].** $r_0$ stand damals auf $6{,}2\,\text{mm}$ statt $11{,}4\,\text{mm}$ (heute $2{,}7\,\text{mm}$, Stand 13.12.2026); das ist der mittlere radiale Fehler der Kontrollfahrt. Damit verschiebt sich der Ring im Modell auf $R \approx 157 \ldots 183{,}5\,\text{mm}$ in Greifhöhe und $132 \ldots 207{,}5\,\text{mm}$ in Transithöhe; die Pulse für einen Punkt in der Mitte des Rings bleiben fast gleich. Sortierzonen, Demo-Kegel und Testpunkte liegen deshalb jetzt mittig auf $R = 170\,\text{mm}$. Geprüft wurden auch Korrekturen der Tabellen (Versatz oder Steigung von Achse 1 unter $1000\,\text{µs}$ bzw. Achse 2 über $2200\,\text{µs}$). Sie hätten den Gang über den Radius kleiner gemacht, widersprechen aber der Kameramessung von Achse 1 oder verschlechtern die Höhe; deshalb nur $r_0$.

Die Kreisscheibe danach (gleiche Winkel, $R = 158{,}5 \ldots 182{,}5\,\text{mm}$, 25 von 25 gemessen): Fehler im Mittel $3{,}8\,\text{mm}$, größter $7{,}7\,\text{mm}$; radial im Mittel $+0{,}4\,\text{mm}$, von $-2{,}1\,\text{mm}$ innen bis $+2{,}9\,\text{mm}$ außen; tangential bei $45^\circ$ und $70^\circ$ noch $-4$ bis $-7{,}5\,\text{mm}$ (Tabelle von Achse 0), bei $90^\circ$ bis $135^\circ$ höchstens $1{,}5\,\text{mm}$. Marker 10 im Mittel $56{,}3\,\text{mm}$ hoch. Ob die Spitze wirklich etwa $6\,\text{mm}$ zu hoch steht, ist offen: Die Kippung des Markers streut zwischen $3$ und $24^\circ$, und schon $12^\circ$ Kippung verschieben die Höhe der Spitze gegenüber dem Marker um etwa $7\,\text{mm}$. Rohdaten: `data/kreisscheibe_20261213_125755.csv`.


## Umsetztest AK-01 nach dem Servotausch (13.12.2026)

**Ziel.** Die angelernten Stellen G1 und A1 vom 10.12.2026 liegen seit dem Servotausch innerhalb des inneren Rands des Rings. Der Umsetztest nach `AK-01` (zehnmal umsetzen, in der früheren Notiz B6) sollte deshalb mit neuen Stellen auf dem Ring wieder laufen, diesmal aus Orten in mm und nicht aus angelernten Pulsbreiten.

**Neue Stellen [gewählt 2026-12-13].** G1 $(0 \mid 144{,}5)\,\text{mm}$ auf der y-Achse des Blatts, A1 $(-87{,}6 \mid 121{,}7)\,\text{mm}$, beide auf $R = 170\,\text{mm}$ um die Drehachse, $30^\circ$ auseinander (`doku/messungen/stellen.json`). Gefahren wird mit `experiments/umsetzen.py`: erst Ruhestellung, dann je Umsetzung den festen Zustandsautomaten mit neun Schritten (FSM) aus `ai/llm_planner.py`, Transithöhe $55\,\text{mm}$, `speed` $0{,}5$. Mit `--kamera` misst die C270 bei jedem Absenken auf Greifhöhe Marker 10 und rechnet die Spitze gegen die Stelle; `--zeigen G1` fährt zum Anlernen auf eine Stelle und lässt den Arm dort stehen.

**Erster Lauf: nicht gegriffen.** Mit $h_0 = 80$, $r_0 = 6{,}2\,\text{mm}$ und Versatz $-2{,}6^\circ$ fuhr der Arm zehn von zehn Umsetzungen ohne Abbruch, griff den Kegel aber nicht: Die Backen schlossen neben dem Kegel oder darüber (`data/umsetzen_20261213_131354.csv`).

**Nachgestellt, von Hand an G1 gemessen [gemessen 2026-12-13].** Schritt für Schritt, jeweils mit `--zeigen G1` und Messung von Hand (Geodreieck, Blick auf die y-Achse):

| Schritt | Beobachtung                                                                                         | Änderung                                                                                                                                                                |
|:--------|:----------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 1       | Backen $20\,\text{mm}$ hoch (am besten $16$), Marker $59\,\text{mm}$, Spitze $25\,\text{mm}$ offen  | $h_0$ $80 \to 75\,\text{mm}$ (falsche Richtung), Greifhöhe $15 \to 16\,\text{mm}$                                                                                       |
| 2       | noch höher und $3\,\text{mm}$ zu weit links (Fotos unten)                                           | $h_0$ $75 \to 85\,\text{mm}$; Versatz $-2{,}6 \to -1{,}6^\circ$; Achse 0 fährt ihr Ziel jetzt immer von unten an ($40\,\text{µs}$ darunter, Umkehrspanne $1{,}1^\circ$) |
| 3       | Höhe $16\,\text{mm}$ passt, Marker $53\,\text{mm}$ (Kamera $52{,}0$), $2\,\text{mm}$ zu weit rechts | Versatz $-1{,}6 \to -2{,}3^\circ$ ($1\,\text{mm}$ bei $R = 170\,\text{mm}$ sind $0{,}34^\circ$); `h_marker_mm` $50 \to 53$                                              |
| 4       | Probe, umgesetzt; Kegel aber zu weit vorn an der Greiferspitze                                      | $r_0$ $6{,}2 \to 4{,}2\,\text{mm}$                                                                                                                                      |
| 5       | Probe mit Kamera, besser, Kegel im vorderen Drittel der Backen                                      | $r_0$ $4{,}2 \to 2{,}7\,\text{mm}$                                                                                                                                      |
| 6       | Probe mit Kamera, greift mittig                                                                     | –                                                                                                                                                                       |

Das wirksame $h_0 = 85\,\text{mm}$ und $r_0 = 2{,}7\,\text{mm}$ sind keine Maße des Arms, sondern fassen die Fehler der Tabellen in der Mitte des Rings zusammen. Gemessen ist $h_0 = 80\,\text{mm}$; die Backen standen bei $z = 15\,\text{mm}$ rund $5\,\text{mm}$ zu hoch, die Kreisscheibe hatte das schon angedeutet (Marker $56\,\text{mm}$ statt $50\,\text{mm}$).

![Seitenansicht: Greifer an G1 zu hoch](../images/messungen/rc-servo-b6-greifer-zu-hoch-seitenansicht-2026-12-13.jpg)

![Draufsicht: Greifer an G1 links neben der y-Achse](../images/messungen/rc-servo-b6-greifer-zu-hoch-draufsicht-2026-12-13.jpg)

**Ergebnis: zehn von zehn [gemessen 2026-12-13].** Mit Kegel (Halma) auf G1, Start aus der Ruhestellung, fünfmal G1 → A1 und fünfmal zurück: Der Arm hat den Kegel zehnmal von zehn sauber gegriffen und abgelegt (gezählt vom Nutzer). Pulse G1 $1571/752/2296\,\text{µs}$, A1 $1907/751/2296\,\text{µs}$. Eine Umsetzung dauert $30{,}6\,\text{s}$, die erste mit Fahrt aus der Ruhestellung $43{,}1\,\text{s}$. Die Kamera hat bei allen 20 Absenkungen Marker 10 gesehen:

| Größe                        | Mittel              | Standardabweichung  | Bereich                           |
|:-----------------------------|:--------------------|:--------------------|:----------------------------------|
| Spitze radial vor der Stelle | $+4{,}3\,\text{mm}$ | $0{,}40\,\text{mm}$ | $+3{,}6 \ldots +5{,}3\,\text{mm}$ |
| Spitze tangential            | $-0{,}7\,\text{mm}$ | $0{,}64\,\text{mm}$ | $-1{,}5 \ldots +0{,}6\,\text{mm}$ |
| Höhe Marker 10               | $53{,}3\,\text{mm}$ | $1{,}5\,\text{mm}$  | $51{,}1 \ldots 56{,}6\,\text{mm}$ |

Die Kamera rechnet die Spitze $33\,\text{mm}$ vor Marker 10 (`d_tip_mm`). Gemessen ist dieser Abstand am 11.12.2026 von der Markermitte zur Achse des gegriffenen Kegels ([[rc-servo-messblatt-arm]], Teil E), nicht zum vorderen Ende der Backen. Offen: woher die $+4{,}3\,\text{mm}$ radial kommen. Wichtiger als der Mittelwert ist die Streuung: Über zehn Umsetzungen (fünf hin, fünf zurück) bleibt der Arm radial und seitlich unter $1\,\text{mm}$ (Standardabweichung) und höchstens $2{,}1\,\text{mm}$ auseinander. Seitlich am weitesten daneben lag die Spitze jeweils beim Greifen an G1 ($-1{,}1$ bis $-1{,}5\,\text{mm}$). Rohdaten: `data/umsetzen_20261213_134334.csv`, Fotos und Video daneben; Proben `data/umsetzen_20261213_133809.csv`, `…_133849.csv` ($r_0 = 4{,}2$), `…_134150.csv` ($r_0 = 2{,}7$).

**Folgen.** Der Ring in Greifhöhe reicht mit $h_0 = 85$ und $r_0 = 2{,}7\,\text{mm}$ nur noch über etwa $154{,}5 \ldots 176\,\text{mm}$ und ist damit $21{,}5\,\text{mm}$ breit. Sortierzonen und Demo-Kegel auf $R = 170\,\text{mm}$ bleiben erreichbar. Die Kreisscheibe legt in Greifhöhe je Winkel nur noch sieben Radien im Vorgabeschritt `--dr` von $3\,\text{mm}$ auf den Ring, mit $6\,\text{mm}$ wie in den Läufen oben vier [gerechnet mit `experiments/kreisscheibe.py`, Stand 2026-12-13].

## Prüfung bei 0° und 175° (13.12.2026)

**Ablauf.** Ob $h_0 = 85\,\text{mm}$ und $r_0 = 2{,}7\,\text{mm}$ auch abseits von G1 passen, prüft eine Fahrt auf drei Stellen auf $R = 170\,\text{mm}$ in Greifhöhe $16\,\text{mm}$, jeweils mit geschlossenem Greifer: G1 ($90^\circ$), W0 ($0^\circ$, 3 Uhr) und W175 ($175^\circ$). $180^\circ$ ist nicht erreichbar, weil Achse 0 bei $2500\,\text{µs}$ endet (laut Tabelle $177{,}8^\circ$, mit dem Versatz $-2{,}3^\circ$ also $175{,}5^\circ$ [gerechnet, `achse0_tabelle`]). Gefahren wird mit `python3 -m experiments.umsetzen --driver waveshare_4dof --zeigen W0 --greifer zu --kamera`. `--zeigen` nimmt jetzt jede Stelle aus `doku/messungen/stellen.json` an. Höhe und Seitenversatz misst der Nutzer von Hand.

| Stelle                                      | Puls Achse 0      | Backen (von Hand) | Marker 10 (von Hand) | seitlich (von Hand)                                                                                             | Kamera                                                                    |
|:--------------------------------------------|:------------------|:------------------|:---------------------|:----------------------------------------------------------------------------------------------------------------|:--------------------------------------------------------------------------|
| W0 $(167{,}4 \mid -25{,}5)$, $0^\circ$      | $605\,\text{µs}$  | $18\,\text{mm}$   | $55\,\text{mm}$      | passt                                                                                                           | Marker $62{,}4\,\text{mm}$, seitlich $-6{,}8\,\text{mm}$                  |
| G1 $(0 \mid 144{,}5)$, $90^\circ$           | $1571\,\text{µs}$ | $18\,\text{mm}$   | $55\,\text{mm}$      | passt                                                                                                           | Marker $54{,}1\,\text{mm}$, radial $+5{,}6$, seitlich $-2{,}3\,\text{mm}$ |
| W175 $(-172{,}0 \mid -10{,}7)$, $175^\circ$ | $2494\,\text{µs}$ | $17\,\text{mm}$   | $53\,\text{mm}$      | $y \approx -20\,\text{mm}$ statt $-10{,}7\,\text{mm}$, also $\approx 9\,\text{mm}$ zu weit Richtung $180^\circ$ | keine Messung: Passmarken 0–3 verdeckt                                    |

Achse 1 und 2 stehen an allen drei Stellen auf $751 \ldots 752$ bzw. $2296\,\text{µs}$ [gemessen 2026-12-13].

**Höhe und Radius passen über den ganzen Drehbereich.** Die Backen stehen an allen drei Stellen auf $17 \ldots 18\,\text{mm}$, also gleichmäßig $1 \ldots 2\,\text{mm}$ über dem Soll. Nach dem Umsetztest waren es an G1 noch $16\,\text{mm}$ (Marker $53\,\text{mm}$). Der Ringtest am selben Abend (Abschnitt „Ringtest in Greifhöhe“) fand bei $R = 170\,\text{mm}$ im Mittel $16{,}7\,\text{mm}$, also $0{,}7\,\text{mm}$ über dem Soll. $h_0$ bleibt deshalb $85\,\text{mm}$; der Ersatzwert $87\,\text{mm}$ ist nicht nötig. Bei W0 sah die Kamera am Bildrand Marker 10 um $7\,\text{mm}$ zu hoch und $7\,\text{mm}$ zu weit seitlich. Außerhalb des A4-Blatts gilt deshalb nur die Messung von Hand.

**Am 9-Uhr-Ende dreht Achse 0 etwas zu weit [gemessen 2026-12-13].** Zuerst sah es an W175 so aus, als stünde der Greifer etwa $7\,\text{mm}$ zu kurz. Bezug war dabei die Mitte eines Winkels, der seitlich an der Grundplatte anlag. Diese Mitte liegt aber nicht auf der Linie durch die Drehachse ($y = -25{,}5\,\text{mm}$), sondern laut Foto etwa $7 \ldots 12\,\text{mm}$ darunter. Bei $0^\circ$ und $90^\circ$ fiel das nicht auf. Mit dem Winkel an der gedruckten Grundlinie $y = 0$ (Foto unten) liegt die Greifermitte an W175 bei $y \approx -20\,\text{mm}$ statt $-10{,}7\,\text{mm}$. Bei $R = 170\,\text{mm}$ steht sie also bei etwa $178^\circ$ statt $175^\circ$ und rund $9\,\text{mm}$ zu weit Richtung $180^\circ$. Die Kamera zeigt dieselbe Richtung, nur schwächer: `experiments/drehachse_messen.py` mit Pulsen bis $2500\,\text{µs}$ (Arm gestreckt, $z = 55\,\text{mm}$, 24 Punkte) ergab über $2400\,\text{µs}$ $+0{,}8 \ldots +1{,}6^\circ$ gegen Tabelle und Versatz, bei $2494\,\text{µs}$ also etwa $176{,}4^\circ$. Bis $2300\,\text{µs}$ liegt die Abweichung bei höchstens $\pm 1{,}2^\circ$. Drehachse dabei $(-2{,}3 \mid -25{,}8)\,\text{mm}$, $0{,}4\,\text{mm}$ neben dem Wert in der YAML; Rest $0{,}41\,\text{mm}$, Umkehrspanne im Mittel $0{,}08^\circ$. Das ist nicht die Umkehrspanne des Servos: Seit dem Umsetztest fährt der Treiber Achse 0 auch in der Abwärtsreihe jeden Puls von unten an (`move_pulses` → `_plane` in `drivers/waveshare_4dof.py`); die $0{,}08^\circ$ zeigen, dass das wirkt. Rohdaten: `data/drehachse_20261213_141129.csv`. Die Tabelle von Achse 0 bleibt vorerst, wie sie ist: Laut Nutzer passt die Stellung für den Zweck. Die Sortierzonen reichen ohnehin nur bis $145^\circ$ ($\le 2200\,\text{µs}$), und dort stimmen Tabelle und Messung.

![Erster Bezug: Winkel seitlich an der Grundplatte, Mitte des Schenkels als 180°-Linie](../images/messungen/rc-servo-w175-bezug-grundplatte-2026-12-13.jpg)

![Zweiter Bezug: Winkel an der Grundlinie y = 0, Greifermitte an W175 etwa 20 mm darunter](../images/messungen/rc-servo-w175-bezug-grundlinie-2026-12-13.jpg)

**Für Messungen von Hand gilt:** Bezug ist immer die gedruckte Grundlinie $y = 0$ bzw. die Mittellinie $x = 0$ des Blatts, nie die Grundplatte. Nur so passen Hand, Kamera und Planer zusammen.

## Ringtest in Greifhöhe (13.12.2026)

**Messung [gemessen 2026-12-13].** `experiments/ring_test.py` mit `--winkel 45 90 135` fuhr je Winkel die Radien $160$ und $170\,\text{mm}$ in Greifhöhe $z = 16\,\text{mm}$ an. $153\,\text{mm}$ (Achse 1 unter $600\,\text{µs}$) sowie $180$ und $187\,\text{mm}$ (Achse 2 über $2325\,\text{µs}$) lehnte der Treiber wie gerechnet ab. Die Höhe der Greiferspitze über dem Blatt ist mit dem Geodreieck auf ganze Millimeter abgelesen:

| Radius           | Achse 1 / 2             | $45^\circ$      | $90^\circ$      | $135^\circ$     | Mittel              | gegen Soll $16\,\text{mm}$ |
|:-----------------|:------------------------|:----------------|:----------------|:----------------|:--------------------|:---------------------------|
| $160\,\text{mm}$ | $652 / 2256\,\text{µs}$ | $15\,\text{mm}$ | $14\,\text{mm}$ | $14\,\text{mm}$ | $14{,}3\,\text{mm}$ | $-1{,}7\,\text{mm}$        |
| $170\,\text{mm}$ | $751 / 2296\,\text{µs}$ | $16\,\text{mm}$ | $17\,\text{mm}$ | $17\,\text{mm}$ | $16{,}7\,\text{mm}$ | $+0{,}7\,\text{mm}$        |

Achse 0 stand bei $1069$, $1582$ und $2058\,\text{µs}$.

**Bewertung.** In der Mitte des Rings, wo Sortierzonen und Kegel liegen, passt die Höhe auf etwa $1\,\text{mm}$; das bestätigt den Umsetztest. Nach innen sinkt die Spitze: Auf $10\,\text{mm}$ Radius ändert sich die Höhe um etwa $2{,}3\,\text{mm}$, bei allen drei Winkeln in dieselbe Richtung. Der Gang hängt also am Radius, nicht an der Drehung; er kommt von Achse 1 und 2, aus ihren Tabellen oder aus dem Modell. Geradlinig verlängert stünde die Spitze am inneren Rand des Rings ($154{,}5\,\text{mm}$) etwa $13\,\text{mm}$ und am äußeren ($176\,\text{mm}$) etwa $18\,\text{mm}$ hoch [gerechnet, Gerade durch die zwei Mittel]. Der Greifer stößt damit nirgends auf dem Ring auf den Tisch. Der Ableseschritt von $1\,\text{mm}$ ist so groß wie die Streuung zwischen den Winkeln; genauer lässt sich der Gang mit dem Geodreieck nicht bestimmen.

**Folge.** $h_0$, $r_0$ und die Tabellen bleiben, wie sie sind. Kegel und Ablagezonen bleiben auf $R = 170\,\text{mm}$ und nicht an den Rändern des Rings.

**Rohdaten.** `data/ring_test_20261213_184441.csv`. Die Höhen waren als „15 mm“ eingegeben. Das Programm las die Einheit nicht und schrieb die Eingabe nur in die Spalte `bemerkung`; die Werte sind in `z_gemessen_mm` nachgetragen. Seitdem nimmt `ring_test.py` die Einheit an.

## Stand eingefroren: `stufe0-ms1` (13.12.2026)

Mit dem Ringtest ist Schritt 1 der Roadmap (`doku/projekt/rc-servo-roadmap.md`) für Kinematik und Endanschläge abgeschlossen. Der Stand trägt den Git-Tag `stufe0-ms1`. Bis MS2 (Messreihen M1 bis M3) bleibt Folgendes unverändert:

- `kinematics` in `config/waveshare_4dof.yaml` mit den Vorgabewerten in `drivers/kinematik_4dof.py`: $h_0 = 85\,\text{mm}$, $r_0 = 2{,}7\,\text{mm}$, Drehachse $(-2{,}6 \mid -25{,}5)\,\text{mm}$, Stützstellentabellen und Kopplung von Achse 1 und 2.
- Die Endanschläge in YAML, Treiber und Firmware (`firmware/lib/achsen/achsen.cpp`): Achse 0 $575 \ldots 2500\,\text{µs}$, Achse 1 $600 \ldots 1450\,\text{µs}$, Achse 2 $950 \ldots 2325\,\text{µs}$, Greifer $1200 \ldots 1800\,\text{µs}$.

Ob sich etwas geändert hat, zeigt `git diff stufe0-ms1 -- config/ drivers/ firmware/`. Muss doch etwas geändert werden, gelten die Messreihen davor nicht mehr für den neuen Stand; dann neu messen und einen neuen Tag setzen. Auch die Logikversorgung des PCA9685 ist geprüft: $3{,}3\,\text{V}$ an VDD des PCA9685 bei abgezogenem XIAO und kein Durchgang zwischen P4 Pin 1 und VDD [gemessen 2026-12-13, `doku/projekt/rc-servo-plaene.md`]. Der ESP32-S3 auf dem XIAO bekommt seine $3{,}3\,\text{V}$ dagegen über USB vom Mac. Damit ist Schritt 1 ganz erledigt und MS1 erreicht.

