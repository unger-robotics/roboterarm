# Datenblätter und Herstellerunterlagen

Die Unterlagen der Hersteller sind urheberrechtlich geschützt und liegen deshalb nicht im Repository. Die Notizen nennen sie mit ihrem Dateinamen unter `datenblatt/`. Wer sie nachlesen will, lädt sie beim Hersteller und legt sie mit diesem Namen hier ab; `.gitignore` hält sie lokal.

| Datei | Unterlage | Bezug |
|:--|:--|:--|
| `Servo_Driver_HAT_User_Manual_EN.pdf` | Waveshare (2018): *Servo Driver HAT. User Manual.* 13 Seiten, 04.09.2018 | [waveshare.com/wiki/Servo_Driver_HAT](https://www.waveshare.com/wiki/Servo_Driver_HAT) |
| `Servo_Driver_HAT_Schematic_.pdf` | Waveshare (2022): *Servo Driver HAT Schematic.* Schaltplan, 18.07.2022 | [files.waveshare.com](https://files.waveshare.com/upload/a/a2/Servo_Driver_HAT_Schematic_.pdf) |
| `Robot_arm_kit_assembly_en.pdf` | Waveshare (2019): *Robot Arm Assembly.* Aufbauanleitung zum Bausatz 17257 | [waveshare.com/wiki/Robot_Arm_for_Pi](https://www.waveshare.com/wiki/Robot_Arm_for_Pi) |
| `Waveshare_17257_Robot_Arm_Datenblatt.pdf` | *Technisches Datenblatt & Spezifikationen. Waveshare 17257.* Zusammenstellung ohne Verfasser und Datum, keine Unterlage von Waveshare | Produktseite [waveshare.com/robot-arm-for-pi.htm](https://www.waveshare.com/robot-arm-for-pi.htm) |
| `PCA96_datasheet.pdf` | NXP Semiconductors (2009): *PCA9685.* Product data sheet PCA9685_2, Rev. 02, 16.07.2009 | NXP |
| `nxp_2021_i2c_specification.pdf` | NXP Semiconductors (2021): *I²C-bus specification and user manual* | NXP |
| `RT9193.pdf` | Richtek: Datenblatt des Spannungsreglers RT9193 | Richtek |
| `MP1584.pdf` | Monolithic Power Systems: Datenblatt des Abwärtswandlers MP1584 | MPS |
| `Seeed_XIAO_ESP32-S3_Pinbelegung.png` | Pinbelegung des XIAO ESP32-S3 | [wiki.seeedstudio.com](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) |
| `Instrukcja-obslugi-NEEWER-TL253A-DS001.pdf` | NEEWER (2023): *Table Top Stand With DS001 Telescopic Arm. Instruction Manual.* Version 1.0 | NEEWER |
| `asset-13316117_Product_Datasheet_…_GU4_en.pdf` | LEDVANCE (2025): *LED Superstar MR11 35 36° DIM 4.5W 927 GU4.* Product datasheet | LEDVANCE |
| `Federkraftmesser.png` | Bild zum Kraftmesser 2 N, Wiemann Lehrmittel, Artikel W-70365 | Wiemann Lehrmittel |
| `Logitech C270 to Tripod Adapter v 0.6.stl` | Druckvorlage Stativadapter für die C270, fremde Vorlage | – |

`xiao_esp32s3_pro.md` ist eine eigene Messung (Hardware-Bericht des Boards) und liegt im Repository.

## Herkunft der Konstruktionsmaße

Waveshare [Bausatz 17257](https://www.waveshare.com/robot-arm-for-pi.htm) und [Montageanleitung und Wiki](https://www.waveshare.com/wiki/Robot_Arm_for_Pi) identifizieren die Referenz. Die parametrischen Körper, Zeichnungen und FEM-Parallelmodelle sind eigene Lernkonstruktionen. Vereinfachungen und Schätzungen stehen in den jeweiligen Modellbeschreibungen. Es wird keine vom Hersteller geprüfte Maßhaltigkeit vorausgesetzt.

Weitere Originalquellen sind [PCA9685](https://www.nxp.com/docs/en/data-sheet/PCA9685.pdf), [I²C UM10204](https://www.nxp.com/docs/en/user-guide/UM10204.pdf), [Richtek RT9193](https://www.richtek.com/Products/Linear%20Regulator/Single%20Output%20Linear%20Regulator/RT9193) und [MPS MP1584](https://www.monolithicpower.com/en/mp1584.html). Die unbestätigte Datenblatt-Zusammenstellung und der fremde Stativadapter sind keine freigegebenen Projektdaten.
