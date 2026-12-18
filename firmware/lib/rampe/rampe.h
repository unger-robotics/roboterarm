// =============================================================================
// Modul rampe: Sollwert über die Zeit (ANF-FW-04, ANF-FW-06, C24)
// RC-Servo-Roboterarm, Etappe 1 · KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
//
// Hinein:        eine Rampe (Startwert, Zielwert, Tempo je Sekunde, Startzeit in ms)
//                und die Uhrzeit jetzt in ms
// Verarbeitung:  Weg = Tempo mal verstrichene Zeit; ist der Weg mindestens so lang
//                wie der Abstand vom Start zum Ziel, ist die Rampe fertig
// Heraus:        der Sollwert zur Zeit jetzt und true, wenn das Ziel erreicht ist
// Beispiel:      Start 0, Ziel 5, Tempo 20 je s, Start bei 0 ms: nach 100 ms 2 und
//                false, nach 300 ms 5 und true (Schreibtischtest in rampe.cpp, C39)
//
// Die Rampe wartet nie: Sie rechnet bei jedem Aufruf aus der Uhr neu (C24). Die
// Einheit ist ihr gleich; die Firmware rechnet in µs Pulsbreite und µs je s.
// Reines Modul, prüfbar mit "pio test -e native".
// =============================================================================
#ifndef RAMPE_H_INCLUDED
#define RAMPE_H_INCLUDED

#include <stdint.h>

struct Rampe {
    float start;          // Sollwert beim Start der Fahrt
    float ziel;           // Sollwert am Ende der Fahrt
    float tempo_je_s;     // Änderung je Sekunde, immer positiv
    uint32_t start_ms;    // Uhrzeit beim Start, aus millis()
};

// Hinein, Verarbeitung, Heraus, Beispiel: siehe Kopf der Datei
bool rampeWert(const Rampe &rampe, uint32_t jetzt_ms, float *wert);

#endif
