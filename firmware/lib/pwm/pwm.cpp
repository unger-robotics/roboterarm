// =============================================================================
// Modul pwm, Rumpf. Schnittstelle und Erklärung: pwm.h
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
// Die Zahlen und ihre Herkunft sind aus Etappe 0 übernommen (Teil 3 und 5 der
// alten main.cpp, Herleitung in firmware/README.md unter "Herkunft der Zahlen").
// =============================================================================
#include "pwm.h"

#include <math.h>

// Oszillatortakt aus der Messung, nicht der Datenblattwert 25 MHz [NXP 2009, S. 3]:
//   F_OSZ = 4096 * (Vorteiler + 1) / gemessene Periodendauer
// [NXP 2009, S. 13, MODE1 Bit EXTCLK] nach dem Takt aufgelöst. Messung mit
// Vorteiler 121: Frequenzzähler im Mittel 51,7259 Hz
// -> 4096 * 122 * 51,7259 Hz = 25 848 053 Hz, abgerundet auf 25 848 000 Hz.
static constexpr uint32_t F_OSZ_HZ = 25848000;      // [gemessen 2026-12-03], [doku/21: PCA9685-Takt];
                                                    // doku/messungen/rc-servo-oszilloskop.md
static constexpr uint32_t PWM_FREQ_HZ = 50;         // [Annahme] bei RC-Servos üblich;
                                                    // [Waveshare 2018, S. 13] verlangt 50 Hz;
                                                    // [Spanner 2019, S. 62]: etwa 50 Hz
static constexpr uint32_t SCHRITTE_JE_PERIODE = 4096; // [NXP 2009, S. 24, Gl. 1] 12-Bit-Zähler
static constexpr float US_JE_SEKUNDE = 1000000.0f;  // Einheitenumrechnung
static constexpr uint32_t VORTEILER_MIN = 3;        // [NXP 2009, S. 24, Abschn. 7.3.5]
static constexpr uint32_t VORTEILER_MAX = 255;      // [NXP 2009, S. 24, Tab. 7] 8 Bit

// Hinein:        zaehler und nenner, nenner größer als 0
// Verarbeitung:  vor dem Teilen den halben Nenner addieren [C11, C14]
// Heraus:        zaehler / nenner, gerundet, ,5 aufwärts
// Beispiel:      (25 848 000, 204 800) ergibt 126; (7, 2) ergibt 4
static constexpr uint64_t teileGerundet(uint64_t zaehler, uint64_t nenner) {
    return (zaehler + nenner / 2) / nenner;
}
static_assert(teileGerundet(25848000, 204800) == 126, "Beispiel teileGerundet"); // [C37]
static_assert(teileGerundet(7, 2) == 4, "Beispiel teileGerundet, halbe aufwaerts"); // [C37]

// Gleichung 1 [NXP 2009, S. 24]: Vorteiler = round( F_OSZ / (4096 * f_PWM) ) - 1
//   TAKTE_JE_SCHRITT = round( 25 848 000 / (4096 * 50) ) = round(126,21) = 126
static constexpr uint32_t TAKTE_JE_SCHRITT =
    (uint32_t)teileGerundet(F_OSZ_HZ, (uint64_t)SCHRITTE_JE_PERIODE * PWM_FREQ_HZ);
// - 1, weil der Baustein Vorteiler + 1 Takte zählt [NXP 2009, S. 24, Gl. 1]
static constexpr uint32_t VORTEILER = TAKTE_JE_SCHRITT - 1;
static_assert(VORTEILER >= VORTEILER_MIN && VORTEILER <= VORTEILER_MAX,
              "Vorteiler ausserhalb 3 bis 255 [NXP 2009, S. 24]");
static_assert(VORTEILER == 125, "Vorteiler"); // [gerechnet, Aufgabe 1]

// Zählschritte je µs: F_OSZ / (1 000 000 * TAKTE_JE_SCHRITT)
//   = 25 848 000 / 126 000 000 = 0,205143; ein Schritt dauert also 4,87 µs
static constexpr float SCHRITTE_JE_US = (float)F_OSZ_HZ / (US_JE_SEKUNDE * TAKTE_JE_SCHRITT);
static constexpr float SCHRITTE_MIN = 0.0f; // [NXP 2009, S. 15, Abschn. 7.3.3] Zähler läuft ab 0

bool pwmZaehlwert(float puls_us, uint16_t *zaehlwert) {
    const float schritte = puls_us * SCHRITTE_JE_US;
    const bool zahl = isfinite(schritte);
    if (!zahl || schritte < SCHRITTE_MIN) {
        return false; // [C18] nicht still kürzen
    }
    const uint32_t gerundet = (uint32_t)lroundf(schritte); // [C11] Gleitkomma rundet lroundf
    // Ein Zählwert muss in die Periode passen: 0 bis 4095 [NXP 2009, S. 24]
    if (gerundet >= SCHRITTE_JE_PERIODE) {
        return false;
    }
    *zaehlwert = (uint16_t)gerundet;
    return true;
}

float pwmPuls(uint16_t zaehlwert) {
    return (float)zaehlwert / SCHRITTE_JE_US;
}

uint8_t pwmVorteiler() {
    return (uint8_t)VORTEILER;
}

uint32_t pwmOszillatorHz() {
    return F_OSZ_HZ;
}

uint32_t pwmFrequenzHz() {
    return PWM_FREQ_HZ;
}
