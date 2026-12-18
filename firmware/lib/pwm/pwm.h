// =============================================================================
// Modul pwm: Takt des PCA9685, Pulsbreite in Zählwert (doku/21: PCA9685-Takt, aus Etappe 0 Teil 3)
// RC-Servo-Roboterarm, Etappe 1 · KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
//
// Hinein:        Pulsbreite in µs oder Zählwert in Schritten
// Verarbeitung:  mit der Dauer eines Zählschritts teilen oder malnehmen; die Dauer
//                folgt aus dem gemessenen Oszillatortakt 25,848 MHz [doku/21: PCA9685-Takt] und dem
//                Vorteiler für 50 Hz
// Heraus:        Zählwert, Pulsbreite am Stift oder Vorteiler
// Beispiel:      1500 µs ergeben 308 Schritte; 308 Schritte ergeben 1501,4 µs;
//                der Vorteiler ist 125
//
// Herausgelöst aus dem Modul pca9685, damit die Rechnung ohne Hardware mit
// "pio test -e native" prüfbar ist. Herleitung: doku/lernen/rc-servo-aufgabe-oszillator.md
// =============================================================================
#ifndef PWM_H_INCLUDED
#define PWM_H_INCLUDED

#include <stdint.h>

// Hinein:        Pulsbreite in µs
// Verarbeitung:  durch die Dauer eines Zählschritts teilen, mit lroundf runden [C11]
// Heraus:        true und der Zählwert, wenn er in eine Periode passt; sonst false
// Beispiel:      1400, 1500, 1600 µs ergeben 287, 308, 328; 25 000 µs ergibt false
bool pwmZaehlwert(float puls_us, uint16_t *zaehlwert);

// Hinein:        Zählwert in Schritten
// Verarbeitung:  mit der Dauer eines Zählschritts malnehmen
// Heraus:        Pulsbreite in µs, so wie sie am Stift ankommt
// Beispiel:      308 ergibt 1501,4 µs; 1 ergibt 4,87 µs
float pwmPuls(uint16_t zaehlwert);

// Hinein:        nichts
// Verarbeitung:  Gleichung 1 des Datenblatts [NXP 2009, S. 24], beim Übersetzen gerechnet
// Heraus:        Vorteiler für das Register PRE_SCALE
// Beispiel:      ergibt 125 [gerechnet, Aufgabe 1]
uint8_t pwmVorteiler();

// Hinein:        nichts
// Verarbeitung:  Konstanten ausgeben, für HILFE
// Heraus:        Oszillatortakt und Wiederholrate in Hz
// Beispiel:      ergibt 25 848 000 und 50
uint32_t pwmOszillatorHz();
uint32_t pwmFrequenzHz();

#endif
