// =============================================================================
// Modul achsen, Rumpf. Schnittstelle und Erklärung: achsen.h
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-13
// =============================================================================
#include "achsen.h"

#include <math.h>
#include <stdio.h>

// -----------------------------------------------------------------------------
// Achsentabelle (ANF-FW-02): eine Zeile je Achse, Index = Kanal [doku/21: Kanäle, C26]
//
// Umrechnung Winkel -> Pulsbreite nach dem Handbuch des HAT: 500 µs = 0°,
// 1500 µs = 90°, 2500 µs = 180° [Waveshare 2018, S. 13], also 11,1 µs je Grad.
// Für MG996R und MG90S liegt kein Datenblatt vor; die Winkel sind deshalb
// Nennwinkel, keine Gelenkwinkel am Arm. Gemessen sind 10,8 bis 12,3 µs je
// Grad (Achse 0), etwa 11,0 (Achse 1) und 9,7 (Achse 2) mit der Kamera [gemessen 2026-12-10],
// aus Fotos 12,5 (Achse 1) und 11,5 (Achse 2) [gemessen 2026-12-11, doku/messungen/
// rc-servo-messblatt-arm.md, Teil C];
// die genaue Umrechnung in Gelenkwinkel gehört auf den Mac (Etappe 4).
//
// Endanschläge nach doku/21: Endanschläge [gemessen 2026-12-10], Werte und Kamerabilder in
// doku/messungen/2026-12-10_notizen-anschlaege.md. Sie stehen hier in µs, so
// wie sie gemessen sind, und nur hier (ANF-FW-03): FAHRE und PULS prüfen gegen dieselben
// Werte, der Mac fragt sie über HILFE ab. Die Grenzen in Grad für FAHRE rechnet
// achseWinkelGrenzen() daraus: [gerechnet] (µs - 500) * 180 / 2000.
// Muss nach einem Umbau neu ausgemessen werden, wird die Tabelle hier bewusst
// geweitet und die Firmware neu gebaut (firmware/README.md).
//
// Die Startstellung ist die Stellung nach FREIGABE; 90° = 1500 µs ist die
// Montagestellung aus Etappe 0 [firmware/README.md].
// -----------------------------------------------------------------------------
constexpr uint8_t KANAL_DREHACHSE = 0;    // [doku/21: Kanäle] MG996R
constexpr uint8_t KANAL_ARMGELENK_LI = 1; // [doku/21: Kanäle] MG996R seit 2026-12-13, links mit Blick vom XIAO zum Greifer
constexpr uint8_t KANAL_ARMGELENK_RE = 2; // [doku/21: Kanäle] MG90S
constexpr uint8_t KANAL_GREIFER = 3;      // [doku/21: Kanäle] MG90S
constexpr float STUETZ_A_GRAD = 0.0f;      // [Waveshare 2018, S. 13] 500 µs = 0°
constexpr float STUETZ_A_US = 500.0f;      // [Waveshare 2018, S. 13]
constexpr float STUETZ_B_GRAD = 180.0f;    // [Waveshare 2018, S. 13] 2500 µs = 180°
constexpr float STUETZ_B_US = 2500.0f;     // [Waveshare 2018, S. 13]
constexpr float MONTAGE_GRAD = 90.0f;      // [Waveshare 2018, S. 13] 1500 µs = 90°,
                                           // Montagestellung aus Etappe 0

// Achse 0, Drehachse: 575 bis 2500 µs, 3 Uhr bis etwa 178°. Mit der Kamera in
// 25-µs-Schritten gemessen, kein Anschlag: 575 µs = -0,4°, 2475 µs = 175,5°;
// 2500 µs ist die Grenze des MG996R [gemessen 2026-12-12]. Vorher 750 bis
// 2400 µs, Strom 0,034 bis 0,045 A ohne Anstieg [gemessen 2026-12-10].
constexpr float DREH_UNTEN_US = 575.0f;    // [gemessen 2026-12-12] = 6,75°, 3 Uhr
constexpr float DREH_OBEN_US = 2500.0f;    // [gemessen 2026-12-12] = 180°
// Achse 1, Armgelenk links: 600 bis 1450 µs. Kleinere Pulse senken den
// Greifer. Seit 2026-12-13 ein MG996R statt des MG90S, der unter Last nur noch
// bis etwa 700 µs kam. Der MG996R dreht unter etwa 600 µs nicht weiter: Von
// 500 auf 600 µs bewegten sich weder Hebel noch Unterarm, die Kamera sah 1,5°
// statt etwa 8°; bei 500 µs 0,029 A am Netzteil (12 V), Servo kalt, also kein
// Anschlag [gemessen 2026-12-13]. Vorher mit dem MG90S 500 µs ohne Anschlag,
// höchstens 0,099 A. Oben 1450 µs, weil der MG90S bei 1500 µs von unten
// angefahren brummte (0,09 bis 0,14 A) [gemessen 2026-12-10]. Der MG996R
// brummt bei 1450 µs von unten nicht, 0,036 A [gemessen 2026-12-13].
constexpr float LINKS_UNTEN_US = 600.0f;   // [gemessen 2026-12-13] = 9°
constexpr float LINKS_OBEN_US = 1450.0f;   // [gemessen 2026-12-10] = 85,5°
// [gewählt] Startstellung = obere Grenze: von den erlaubten Stellungen die
// nächste zur Montagestellung 1500 µs, die selbst außerhalb liegt. Nach
// FREIGABE kommt der Arm meist von unten; brummt Achse 1, fährt der Mac sie
// kurz tiefer und zurück (Anfahrt von oben, 0,032 A statt 0,111 A).
constexpr float LINKS_START_GRAD = STUETZ_A_GRAD // [gerechnet] (1450 - 500) * 180 / 2000 = 85,5°
    + (LINKS_OBEN_US - STUETZ_A_US) * (STUETZ_B_GRAD - STUETZ_A_GRAD) / (STUETZ_B_US - STUETZ_A_US);
// Achse 2, Armgelenk rechts: 950 bis 2325 µs. Kleinere Pulse ziehen den Arm
// ein; ab 900 µs steigt der Strom (0,073 A), bei 850 µs gibt das Gestänge
// nach. Bis 2200 µs gleichmäßig, 0,057 A [gemessen 2026-12-10]. Darüber mit der
// Kamera bis 2325 µs, ruckelnd; bei 2350 µs keine Bewegung mehr [gemessen 2026-12-12].
constexpr float RECHTS_UNTEN_US = 950.0f;  // [gemessen 2026-12-10] = 40,5°
constexpr float RECHTS_OBEN_US = 2325.0f;  // [gemessen 2026-12-12] = 164,25°
// Achse 3, Greifer: 1200 µs zu (Spalt 1 bis 2 mm), 1800 µs ganz offen
// (55 mm an der Spitze). Kegel hält ab 1250 µs [gemessen 2026-12-10].
constexpr float GREIFER_UNTEN_US = 1200.0f; // [gemessen 2026-12-10] = 63°
constexpr float GREIFER_OBEN_US = 1800.0f;  // [gemessen 2026-12-10] = 117°

static constexpr Achse ACHSEN[] = {
    // kanal, name, stütz_a grad, µs, stütz_b grad, µs, ende unten µs, oben µs, start grad
    {KANAL_DREHACHSE, "Drehachse (MG996R)", STUETZ_A_GRAD, STUETZ_A_US, STUETZ_B_GRAD, STUETZ_B_US,
     DREH_UNTEN_US, DREH_OBEN_US, MONTAGE_GRAD},
    {KANAL_ARMGELENK_LI, "Armgelenk links (MG996R)", STUETZ_A_GRAD, STUETZ_A_US, STUETZ_B_GRAD, STUETZ_B_US,
     LINKS_UNTEN_US, LINKS_OBEN_US, LINKS_START_GRAD},
    {KANAL_ARMGELENK_RE, "Armgelenk rechts (MG90S)", STUETZ_A_GRAD, STUETZ_A_US, STUETZ_B_GRAD, STUETZ_B_US,
     RECHTS_UNTEN_US, RECHTS_OBEN_US, MONTAGE_GRAD},
    {KANAL_GREIFER, "Greifer (MG90S)", STUETZ_A_GRAD, STUETZ_A_US, STUETZ_B_GRAD, STUETZ_B_US,
     GREIFER_UNTEN_US, GREIFER_OBEN_US, MONTAGE_GRAD},
};
static constexpr uint8_t ANZAHL_ACHSEN = sizeof(ACHSEN) / sizeof(ACHSEN[0]);
static_assert(ANZAHL_ACHSEN == 4, "eine Zeile je Servo"); // [doku/21: Kanäle] zwei MG996R, zwei MG90S (seit 2026-12-13)

// -----------------------------------------------------------------------------
// Harte Grenzen, für alle Achsen gleich
// -----------------------------------------------------------------------------
// Pulsbreite: äußere Prüfung für PULS und Probe für die Tabelle. Spanner
// nennt 1 bis 2 ms für die Endausschläge [Spanner 2019, S. 62]; das Handbuch
// des HAT 0,5 bis 2,5 ms [Waveshare 2018, S. 13]. Bis 2026-12-10 galt der engere
// Bereich. [gemessen 2026-12-10] 1000 bis 2000 µs liegen bei allen drei Gelenken
// vor den Anschlägen (Achse 0: -46° bis +46° bei Anschlägen von Hand -86°/+94°;
// Achse 1: bei 1000 µs -46°, Anschlag unten -110°), Strom höchstens 0,083 A;
// Werte in doku/messungen/2026-12-10_notizen-anschlaege.md. Deshalb jetzt der
// Bereich des Handbuchs. Seit 2026-12-11 prüft PULS zusätzlich die Endanschläge (ANF-FW-03);
// die harte Grenze greift dann nur noch, wenn die Tabelle selbst falsch wäre.
static constexpr float PULS_MIN_US = 500.0f;  // [Waveshare 2018, S. 13]
static constexpr float PULS_MAX_US = 2500.0f; // [Waveshare 2018, S. 13]

// Tempo der Rampe (ANF-FW-04). [gewählt] langsam genug, dass ein Mensch beim Zusehen
// mit STOPP eingreifen kann: 60 °/s ist eine Vierteldrehung in 1,5 s.
static constexpr float TEMPO_MIN_GRAD_JE_S = 1.0f;   // [gewählt] sichtbar langsam
static constexpr float TEMPO_MAX_GRAD_JE_S = 60.0f;  // [gewählt] siehe oben
static constexpr float TEMPO_MIN_US_JE_S = 1.0f;     // [gewählt] wie oben, für PULS
static constexpr float TEMPO_MAX_US_JE_S = 200.0f;   // [gewählt] mit der vorläufigen
                                                     // Tabelle 18 °/s, für Messfahrten

// -----------------------------------------------------------------------------
// Prüfung beim Übersetzen: Jeder Endanschlag liegt innerhalb der harten Grenzen,
// unten liegt unter oben, und die Startstellung liegt zwischen den Endanschlägen.
// -----------------------------------------------------------------------------
static constexpr float pulsAusZeile(const Achse &zeile, float winkel_grad) {
    const float anteil = (winkel_grad - zeile.stuetz_a_grad)
                       / (zeile.stuetz_b_grad - zeile.stuetz_a_grad);
    return zeile.stuetz_a_us + anteil * (zeile.stuetz_b_us - zeile.stuetz_a_us);
}

// Umkehrung: erst malnehmen, dann teilen. So ergeben die gemessenen µs genau die
// Grad aus den Kommentaren oben, z. B. (1450 - 500) * 180 = 171000, / 2000 = 85,5;
// alle Zwischenwerte sind in float genau darstellbar [gerechnet].
static constexpr float winkelAusZeile(const Achse &zeile, float puls_us) {
    return zeile.stuetz_a_grad
         + (puls_us - zeile.stuetz_a_us) * (zeile.stuetz_b_grad - zeile.stuetz_a_grad)
         / (zeile.stuetz_b_us - zeile.stuetz_a_us);
}

static constexpr bool tabelleStimmig() {
    for (uint8_t achse = 0; achse < ANZAHL_ACHSEN; achse++) {
        const Achse &zeile = ACHSEN[achse];
        const bool unten_ok = zeile.puls_unten_us >= PULS_MIN_US
                           && zeile.puls_unten_us <= PULS_MAX_US;
        const bool oben_ok = zeile.puls_oben_us >= PULS_MIN_US
                          && zeile.puls_oben_us <= PULS_MAX_US
                          && zeile.puls_oben_us > zeile.puls_unten_us;
        const bool start_ok = zeile.start_grad >= winkelAusZeile(zeile, zeile.puls_unten_us)
                           && zeile.start_grad <= winkelAusZeile(zeile, zeile.puls_oben_us);
        const bool kanal_ok = zeile.kanal == achse; // [doku/21: Kanäle] Index = Kanal
        if (!unten_ok || !oben_ok || !start_ok || !kanal_ok) {
            return false;
        }
    }
    return true;
}
static_assert(tabelleStimmig(), "Achsentabelle: Endanschlag ausserhalb der Pulsgrenzen");

// -----------------------------------------------------------------------------
// Öffentliche Funktionen, Erklärung in achsen.h
// -----------------------------------------------------------------------------
uint8_t achseAnzahl() {
    return ANZAHL_ACHSEN;
}

AchsFehler achseZeile(uint8_t achse, Achse *zeile) {
    if (achse >= ANZAHL_ACHSEN) {
        return ACHSE_UNBEKANNT;
    }
    *zeile = ACHSEN[achse];
    return ACHSE_OK;
}

AchsFehler achseWinkelGrenzen(uint8_t achse, float *unten_grad, float *oben_grad) {
    if (achse >= ANZAHL_ACHSEN) {
        return ACHSE_UNBEKANNT;
    }
    const Achse &zeile = ACHSEN[achse];
    *unten_grad = winkelAusZeile(zeile, zeile.puls_unten_us);
    *oben_grad = winkelAusZeile(zeile, zeile.puls_oben_us);
    return ACHSE_OK;
}

bool achseGrenzenText(char *puffer, size_t platz) {
    float grad[ANZAHL_ACHSEN][2] = {};
    for (uint8_t achse = 0; achse < ANZAHL_ACHSEN; achse++) {
        achseWinkelGrenzen(achse, &grad[achse][0], &grad[achse][1]);
    }
    // Ein Format für alle vier Achsen; static_assert oben sichert die Zahl 4 [doku/21: Kanäle]
    const int geschrieben = snprintf(
        puffer, platz,
        "GRENZEN %.1f %.1f %.1f %.1f %.1f %.1f %.1f %.1f PULS %.0f %.0f %.0f %.0f %.0f %.0f %.0f %.0f",
        grad[0][0], grad[0][1], grad[1][0], grad[1][1], grad[2][0], grad[2][1], grad[3][0],
        grad[3][1], ACHSEN[0].puls_unten_us, ACHSEN[0].puls_oben_us, ACHSEN[1].puls_unten_us,
        ACHSEN[1].puls_oben_us, ACHSEN[2].puls_unten_us, ACHSEN[2].puls_oben_us,
        ACHSEN[3].puls_unten_us, ACHSEN[3].puls_oben_us);
    // snprintf: negativ heißt Fehler, ab platz ist abgeschnitten [ISO C, snprintf] (C21)
    return geschrieben >= 0 && (size_t)geschrieben < platz;
}

AchsFehler achsePulsbreite(uint8_t achse, float winkel_grad, float *puls_us) {
    float unten_grad = 0.0f;
    float oben_grad = 0.0f;
    if (achseWinkelGrenzen(achse, &unten_grad, &oben_grad) != ACHSE_OK) {
        return ACHSE_UNBEKANNT;
    }
    const Achse &zeile = ACHSEN[achse];
    // isfinite fängt NaN ab: Mit NaN wäre jeder Vergleich unten falsch [C19]
    const bool zahl = isfinite(winkel_grad);
    if (!zahl || winkel_grad < unten_grad || winkel_grad > oben_grad) {
        return ACHSE_WINKEL_AUSSERHALB; // [ANF-FW-03] ablehnen, nicht kürzen
    }
    *puls_us = pulsAusZeile(zeile, winkel_grad); // Gleitkomma [C14]
    return ACHSE_OK;
}

AchsFehler achseZielFahre(uint8_t achse, float winkel_grad, float tempo_grad_je_s,
                          AchsZiel *ziel) {
    float puls_us = 0.0f;
    const AchsFehler fehler = achsePulsbreite(achse, winkel_grad, &puls_us);
    if (fehler != ACHSE_OK) {
        return fehler;
    }
    const bool tempo_zahl = isfinite(tempo_grad_je_s);
    if (!tempo_zahl || tempo_grad_je_s < TEMPO_MIN_GRAD_JE_S
        || tempo_grad_je_s > TEMPO_MAX_GRAD_JE_S) {
        return ACHSE_TEMPO_AUSSERHALB;
    }
    const Achse &zeile = ACHSEN[achse];
    // Steigung der Geraden in µs je Grad; fabsf, weil das Tempo keine Richtung hat
    const float us_je_grad = fabsf((zeile.stuetz_b_us - zeile.stuetz_a_us)
                                   / (zeile.stuetz_b_grad - zeile.stuetz_a_grad));
    ziel->kanal = zeile.kanal;
    ziel->puls_us = puls_us;
    ziel->tempo_us_je_s = tempo_grad_je_s * us_je_grad;
    return ACHSE_OK;
}

AchsFehler achseZielPuls(uint8_t achse, float puls_us, float tempo_us_je_s, AchsZiel *ziel) {
    if (achse >= ANZAHL_ACHSEN) {
        return ACHSE_UNBEKANNT;
    }
    const bool puls_zahl = isfinite(puls_us);
    if (!puls_zahl || puls_us < PULS_MIN_US || puls_us > PULS_MAX_US) {
        return ACHSE_PULS_AUSSERHALB; // äußere Prüfung, harte Grenze
    }
    const Achse &zeile = ACHSEN[achse];
    if (puls_us < zeile.puls_unten_us || puls_us > zeile.puls_oben_us) {
        return ACHSE_PULS_AUSSERHALB; // [ANF-FW-03] Endanschlag der Achse: ablehnen, nicht kürzen
    }
    const bool tempo_zahl = isfinite(tempo_us_je_s);
    if (!tempo_zahl || tempo_us_je_s < TEMPO_MIN_US_JE_S || tempo_us_je_s > TEMPO_MAX_US_JE_S) {
        return ACHSE_TEMPO_AUSSERHALB;
    }
    ziel->kanal = zeile.kanal;
    ziel->puls_us = puls_us;
    ziel->tempo_us_je_s = tempo_us_je_s;
    return ACHSE_OK;
}

AchsFehler achseWinkel(uint8_t achse, float puls_us, float *winkel_grad) {
    if (achse >= ANZAHL_ACHSEN) {
        return ACHSE_UNBEKANNT;
    }
    const Achse &zeile = ACHSEN[achse];
    const float anteil = (puls_us - zeile.stuetz_a_us) / (zeile.stuetz_b_us - zeile.stuetz_a_us);
    *winkel_grad = zeile.stuetz_a_grad + anteil * (zeile.stuetz_b_grad - zeile.stuetz_a_grad);
    return ACHSE_OK;
}
