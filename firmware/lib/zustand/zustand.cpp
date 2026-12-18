// =============================================================================
// Modul zustand, Rumpf. Schnittstelle und Erklärung: zustand.h
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
// =============================================================================
#include "zustand.h"

// Kürzel, damit die Tabelle in eine Zeile je Ereignis passt
static constexpr Zustand GES = ZUSTAND_GESPERRT;
static constexpr Zustand BER = ZUSTAND_BEREIT;
static constexpr Zustand FAH = ZUSTAND_FAHRT;

// -----------------------------------------------------------------------------
// Übergangstabelle (C23): eine Zeile je Zustand, eine Spalte je Ereignis.
// Sie folgt der Tabelle "Zustandsdiagramm Firmware" in doku/projekt/rc-servo-plaene.md.
// Was dort "jeder andere Befehl" heißt, ist hier ABLEHNEN mit Fehlertext (ANF-FW-01, ANF-FW-12).
// FUNKSTILLE und ZIEL gibt es nur in Fahrt; in den anderen Zuständen tun sie nichts.
// -----------------------------------------------------------------------------
static const Entscheidung TABELLE[ZUSTAND_ANZAHL][EREIGNIS_ANZAHL] = {
    // GESPERRT
    {
        {GES, AKTION_KEINE, HALT_BLEIBT},          // PCA_FEHLER: bleibt gesperrt [ANF-FW-10]
        {BER, AKTION_EINRICHTEN, HALT_BLEIBT},     // FREIGABE [ANF-FW-05, ANF-FW-10]
        {GES, AKTION_AUSGAENGE_AUS, HALT_BLEIBT},  // SPERREN geht immer [ANF-FW-12]
        {GES, AKTION_OK_MELDEN, HALT_BLEIBT},      // STOPP geht immer [ANF-FW-12]
        {GES, AKTION_ZUSTAND_MELDEN, HALT_BLEIBT}, // ZUSTAND [ANF-FW-11]
        {GES, AKTION_HILFE_MELDEN, HALT_BLEIBT},   // HILFE
        {GES, AKTION_ABLEHNEN, HALT_BLEIBT},       // FAHRBEFEHL: "gesperrt" [ANF-FW-01, ANF-FW-12]
        {GES, AKTION_ABLEHNEN, HALT_BLEIBT},       // FAHRBEFEHL_UNGUELTIG
        {GES, AKTION_KEINE, HALT_BLEIBT},          // FUNKSTILLE: nur in Fahrt
        {GES, AKTION_KEINE, HALT_BLEIBT},          // ZIEL: nur in Fahrt
    },
    // BEREIT
    {
        {GES, AKTION_AUSGAENGE_AUS, HALT_BLEIBT},  // PCA_FEHLER [ANF-FW-10]
        {BER, AKTION_ABLEHNEN, HALT_BLEIBT},       // FREIGABE: schon bereit [ANF-FW-12]
        {GES, AKTION_AUSGAENGE_AUS, HALT_BLEIBT},  // SPERREN [ANF-FW-12]
        {BER, AKTION_OK_MELDEN, HALT_BLEIBT},      // STOPP: nichts zu halten
        {BER, AKTION_ZUSTAND_MELDEN, HALT_BLEIBT}, // ZUSTAND [ANF-FW-11]
        {BER, AKTION_HILFE_MELDEN, HALT_BLEIBT},   // HILFE
        {FAH, AKTION_FAHRT_STARTEN, HALT_KEINER},  // FAHRBEFEHL [ANF-FW-02, ANF-FW-04]
        {BER, AKTION_ABLEHNEN, HALT_BLEIBT},       // FAHRBEFEHL_UNGUELTIG [ANF-FW-03]
        {BER, AKTION_KEINE, HALT_BLEIBT},          // FUNKSTILLE: nur in Fahrt
        {BER, AKTION_KEINE, HALT_BLEIBT},          // ZIEL: nur in Fahrt
    },
    // FAHRT
    {
        {GES, AKTION_AUSGAENGE_AUS, HALT_PCA},     // PCA_FEHLER [ANF-FW-10, ANF-FW-11]
        {FAH, AKTION_ABLEHNEN, HALT_BLEIBT},       // FREIGABE: Rampe läuft weiter [ANF-FW-12]
        {GES, AKTION_AUSGAENGE_AUS, HALT_SPERREN}, // SPERREN: Rampe hält, PWM aus [ANF-FW-12]
        {BER, AKTION_ANHALTEN, HALT_STOPP},        // STOPP [ANF-FW-06]
        {FAH, AKTION_ZUSTAND_MELDEN, HALT_BLEIBT}, // ZUSTAND, zugleich Lebenszeichen [ANF-FW-07]
        {FAH, AKTION_HILFE_MELDEN, HALT_BLEIBT},   // HILFE
        {FAH, AKTION_ABLEHNEN, HALT_BLEIBT},       // FAHRBEFEHL: nur eine Achse [ANF-FW-04, ANF-FW-12]
        {FAH, AKTION_ABLEHNEN, HALT_BLEIBT},       // FAHRBEFEHL_UNGUELTIG [ANF-FW-12]
        {BER, AKTION_ANHALTEN, HALT_FUNKSTILLE},   // FUNKSTILLE [ANF-FW-07]
        {BER, AKTION_KEINE, HALT_ZIEL},            // ZIEL [ANF-FW-04, ANF-FW-11]
    },
};

Entscheidung zustandEntscheide(Zustand alt, Ereignis ereignis) {
    // Index prüfen, bevor er in die Tabelle zeigt [C26]
    const bool zustand_gueltig = (alt < ZUSTAND_ANZAHL);
    const bool ereignis_gueltig = (ereignis < EREIGNIS_ANZAHL);
    if (!zustand_gueltig || !ereignis_gueltig) {
        const Entscheidung abgelehnt = {GES, AKTION_AUSGAENGE_AUS, HALT_BLEIBT};
        return abgelehnt; // [C20] Unbekanntes führt in den sicheren Zustand
    }
    return TABELLE[alt][ereignis];
}

uint8_t zustandReihenfolge(const Eingaenge &eingaenge, Ereignis *liste, uint8_t plaetze) {
    // Vorrang nach ANF-FW-13, von oben nach unten
    struct Kandidat {
        bool liegt_an;
        Ereignis ereignis;
    };
    const Kandidat kandidaten[] = {
        {eingaenge.pca_fehler, EREIGNIS_PCA_FEHLER},
        {eingaenge.befehl_da, eingaenge.befehl},
        {eingaenge.funkstille, EREIGNIS_FUNKSTILLE},
        {eingaenge.ziel_erreicht, EREIGNIS_ZIEL},
    };
    const uint8_t anzahl_kandidaten = sizeof(kandidaten) / sizeof(kandidaten[0]);
    uint8_t anzahl = 0;
    for (uint8_t index = 0; index < anzahl_kandidaten; index++) {
        const bool platz = (anzahl < plaetze);
        if (kandidaten[index].liegt_an && platz) {
            liste[anzahl] = kandidaten[index].ereignis;
            anzahl++;
        }
    }
    return anzahl;
}

const char *zustandName(Zustand zustand) {
    const char *name = "INTERN";
    switch (zustand) {
    case ZUSTAND_GESPERRT:
        name = "GESPERRT";
        break;
    case ZUSTAND_BEREIT:
        name = "BEREIT";
        break;
    case ZUSTAND_FAHRT:
        name = "FAHRT";
        break;
    default:
        name = "INTERN"; // [C20]
        break;
    }
    return name;
}

const char *zustandHaltName(Haltegrund halt) {
    const char *name = "INTERN";
    switch (halt) {
    case HALT_KEINER:
        name = "KEINER";
        break;
    case HALT_ZIEL:
        name = "ZIEL";
        break;
    case HALT_STOPP:
        name = "STOPP";
        break;
    case HALT_FUNKSTILLE:
        name = "FUNKSTILLE";
        break;
    case HALT_SPERREN:
        name = "SPERREN";
        break;
    case HALT_PCA:
        name = "PCA";
        break;
    default:
        name = "INTERN"; // [C20], auch HALT_BLEIBT: steht nie in der Zustandszeile
        break;
    }
    return name;
}
