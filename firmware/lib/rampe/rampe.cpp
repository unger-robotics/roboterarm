// =============================================================================
// Modul rampe, Rumpf. Schnittstelle und Erklärung: rampe.h
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
//
// Schreibtischtest (C39), zugleich Testfall in test/test_rampe (C37):
// Start 0, Ziel 5, Tempo 20 je s, start_ms 0
//   jetzt_ms | vergangen_ms | weg | abstand | wert | fertig
//   0        | 0            | 0   | 5       | 0    | nein
//   100      | 100          | 2   | 5       | 2    | nein
//   200      | 200          | 4   | 5       | 4    | nein
//   300      | 300          | 6   | 5       | 5    | ja: weg >= abstand, also das Ziel
// Abwärts (Start 5, Ziel 0) zieht die Rampe den Weg ab statt ihn zu addieren.
// =============================================================================
#include "rampe.h"

#include <math.h>

static constexpr float MS_JE_SEKUNDE = 1000.0f; // Einheitenumrechnung

bool rampeWert(const Rampe &rampe, uint32_t jetzt_ms, float *wert) {
    // Vorzeichenlose Differenz: stimmt auch, wenn millis() nach 49,7 Tagen
    // überläuft, weil uint32_t modulo 2^32 rechnet (Test "ueberlauf")
    const uint32_t vergangen_ms = jetzt_ms - rampe.start_ms;
    const float weg = rampe.tempo_je_s * (float)vergangen_ms / MS_JE_SEKUNDE;
    const float abstand = fabsf(rampe.ziel - rampe.start);
    if (weg >= abstand) {
        *wert = rampe.ziel; // nicht über das Ziel hinaus
        return true;
    }
    if (rampe.ziel >= rampe.start) {
        *wert = rampe.start + weg;
    } else {
        *wert = rampe.start - weg;
    }
    return false;
}
