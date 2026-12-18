---
title: "Firmware Stufe 0: XIAO ESP32-S3 + Waveshare Servo Driver HAT (Protokoll für drivers/waveshare_4dof.py)"
date: 2026-12-12
projekt: "Projekt 2 – RC-Servo-Roboterarm"
kategorie: "Firmware & Protokoll"
tags:
  - roboterarm
  - waveshare-4dof
  - esp32s3
  - pca9685
  - serial-protokoll
---

# Firmware Stufe 0 (Waveshare 17257)

Dieser Ordner enthält die Firmware, die auf dem Arm läuft (PlatformIO, Arduino-Framework, Etappe 1, Stand 2026-12-11): `platformio.ini`, `src/` (Ablauf, PCA9685), `lib/` (achsen, befehl, pwm, rampe, zustand) und `test/` (Komponententests). Sie ist ein reiner Befehlsempfänger ohne Ablauflogik; die Abläufe plant der Python-Treiber. Die frühere Arduino-Skizze `esp32s3_waveshare_4dof.ino` mit `PING`/`PWM`/`CH`/`STOP` ist entfallen; sie lief nie auf dem Arm.

`drivers/waveshare_4dof.py` (Klasse `ESP32SerialTransport`) und die Nachbildung `SimulatedESP32Transport` müssen zum Protokoll unten passen; das Zerlegen der Antworten steht in `drivers/rc_servo_protokoll.py`. Wer das Format ändert, ändert Firmware (`src/main.cpp`, `lib/befehl/`), Protokollmodul, Nachbildung und Tests zusammen. Die Endanschläge stehen nur in `lib/achsen/achsen.cpp`; nach einem Umbau dort bewusst weiten, neu bauen, mit `PULS` neu ausmessen und die Werte mit Herkunft eintragen.

Die Marken in den Kommentaren verweisen auf die Dokumente in `doku/`: `[ANF-FW-07]`, `[ANF-HW-03]` und `[AK-01]` auf `doku/docs/17_anforderungsspezifikation_modulare_roboterarm_plattform.md` (Firmware-Regeln in Abschnitt 4.4), `[doku/21: Kanäle]` auf die gleichnamige Zeile der Tabelle „Was jetzt im Code steht“ in `doku/docs/21_stufe0_messwerte_stueckliste_datenblaetter.md`, `[doku/20: …]` auf `doku/docs/20_mess_sicherheits_und_evaluationskonzept.md` und `[C21]` auf `doku/projekt/rc-servo-code-regeln.md` in der Fassung vor Commit ef69f02 (`git show ef69f02^:doku/projekt/rc-servo-code-regeln.md`). Bis zum 13.12.2026 hießen die Firmware-Regeln F1 bis F14 (frühere Notiz `rc-servo-anforderungen`). Die Herleitung des Takts auf `doku/lernen/rc-servo-aufgabe-oszillator.md` und `doku/messungen/rc-servo-oszilloskop.md`.

## Bauen und Hochladen

Im Wurzelordner dieses Repos:

```zsh
pio test -d firmware -e native          # Komponententests ohne Hardware (38 Fälle)
pio run -d firmware                     # bauen für den XIAO
pio run -d firmware -t upload           # bauen und hochladen (Board seeed_xiao_esp32s3, 16 MB)
pio device list                         # Port, z. B. /dev/cu.usbmodem101 -> config/waveshare_4dof.yaml
pio device monitor -d firmware          # Befehle von Hand, 115200 Baud (Strg+C beendet)
```

Feste Versionen: Plattform `espressif32` 9.0.0, Arduino-ESP32 4.0.0, Adafruit PWM Servo Driver 3.0.3, Adafruit BusIO 1.17.4; Tests mit `native` 1.2.1 und Unity 2.6.1. Monitor und Treiber können den Port nicht zugleich öffnen. Im Monitor zählt jede Zeile als Lebenszeichen; Fahrten von Hand dort nur kurz, sonst hält die Firmware nach 0,5 s Funkstille an.

## Aufbau und Versorgung

| Quelle | Ziel | Hinweis |
| :--- | :--- | :--- |
| XIAO `D4` (GPIO 5) | HAT `SDA` | Pull-up 4,7 kΩ nach XIAO-3V3 (der HAT hat keine) |
| XIAO `D5` (GPIO 6) | HAT `SCL` | Pull-up 4,7 kΩ nach XIAO-3V3 |
| XIAO `GND` | HAT `GND` | gemeinsame Masse |
| Labornetzteil PeakTech 6225 A | HAT `VIN` über XT60 | **12,0 V, Strombegrenzung 1,4 A** (ANF-HW-03, seit 2026-12-11); VIN verträgt 6 bis 12 V, nie höher |
| Servos | Kanäle 0 bis 3 | 0 Drehachse (MG996R), 1 Armgelenk links = Unterarm (MG996R seit 2026-12-13, vorher MG90S), 2 Armgelenk rechts = Oberarm (MG90S), 3 Greifer (MG90S) |

Der PCA9685 läuft mit dem gemessenen Takt 25,848 MHz, Vorteiler 125, also 50,08 Hz (`doku/messungen/rc-servo-oszilloskop.md`).

## Protokoll (115200 Baud, eine Zeile mit `\n`, genau eine Antwort je Zeile)

| Befehl | Wirkung | Antwort |
| :--- | :--- | :--- |
| `FREIGABE` | PCA9685 einrichten, Achsen 0 bis 3 im Abstand von 1 s auf die Startstellung schalten (90°; Achse 1 auf 1450 µs) | `OK`, `FEHLER PCA_ANTWORTET_NICHT`, `FEHLER SCHON_BEREIT` |
| `SPERREN` | Rampe anhalten, alle Ausgänge aus: Der Arm wird kraftlos | `OK` |
| `STOPP` | laufende Rampe an der erreichten Stelle anhalten, das Signal bleibt | `OK` |
| `ZUSTAND` | Zustandszeile | `ZUSTAND <GESPERRT\|BEREIT\|FAHRT> W <4 Winkel> P <4 µs> FEHLER <ursache> HALT <grund>` |
| `HILFE` | Befehle und Endanschläge je Achse | `HILFE … GRENZEN <8 Grad> PULS <8 µs>` |
| `FAHRE <achse> <grad> <grad/s>` | eine Achse auf einen Nennwinkel, 1 bis 60 °/s | `OK` oder `FEHLER …` |
| `PULS <achse> <us> <us/s>` | eine Achse auf eine Pulsbreite innerhalb ihrer Endanschläge, 1 bis 200 µs/s | `OK` oder `FEHLER …` |

Regeln, die der Treiber einhält:

- **Eine Achse zur Zeit.** Ein Fahrbefehl während `FAHRT` ergibt `FEHLER IN_FAHRT`. Der Treiber fährt deshalb jede Zielstellung als Folge von Einzelfahrten.
- **Funkstille (ANF-FW-07).** Kommt 500 ms lang keine Zeile, hält die Firmware die Fahrt an (`HALT FUNKSTILLE`). Der Treiber fragt deshalb in jeder Fahrt alle 0,1 s `ZUSTAND` und nimmt nur `HALT ZIEL` als Erfolg.
- **Endanschläge (ANF-FW-03).** Pulsbreiten außerhalb werden abgelehnt, nie gekürzt: `FEHLER PULS_AUSSERHALB <a> <min> <max>`. Der Treiber liest die Grenzen bei `connect()` mit `HILFE` und prüft jeden Plan vorher.
- **Achse 1 von oben.** Von unten angefahren brummte der MG90S (`doku/messungen/rc-servo-messblatt-arm.md`, Abschnitt „Was schon gemessen ist“). Der Treiber fährt ein höheres Ziel erst 50 µs darüber an; für den MG996R (seit 2026-12-13) beibehalten. Der MG996R brummt bei 1450 µs auch von unten nicht (0,036 A am Netzteil) [gemessen 2026-12-13]; die Regel bleibt, weil die Tabelle von Achse 1 von oben gemessen ist.
- **Nach Start und Reset** steht die Firmware in `GESPERRT`, alle Ausgänge sind aus.

| Achse | Endanschläge | Ruhestellung | Herkunft |
| :--- | :--- | :--- | :--- |
| 0 Drehachse | 575 bis 2500 µs (3 Uhr bis etwa 178°) | 1500 µs | [gemessen 2026-12-12], doku/21: Endanschläge |
| 1 Unterarm (links) | 600 bis 1450 µs | 1400 µs, von oben | MG996R: unten [gemessen 2026-12-13], darunter dreht der Servo nicht weiter; oben [gemessen 2026-12-10, MG90S], doku/21: Endanschläge |
| 2 Oberarm (rechts) | 950 bis 2325 µs | 1500 µs | [gemessen 2026-12-10, oben 2026-12-12], doku/21: Endanschläge |
| 3 Greifer | 1200 (zu) bis 1800 µs (offen) | 1500 µs; Greifen 1235 µs, Anfahren 1450 µs | [gemessen 2026-12-11], doku/21: Greifer |

Weitere Fehlertexte: `FEHLER UNBEKANNT`, `ARGUMENTE`, `ZAHL`, `ZU_LANG`, `GESPERRT <ursache>`, `ANLAUF`, `ACHSE <a>`, `WINKEL_AUSSERHALB`, `TEMPO_AUSSERHALB`, `PCA_VORTEILER`.
