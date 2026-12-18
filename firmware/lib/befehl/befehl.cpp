// =============================================================================
// Modul befehl, Rumpf. Schnittstelle und Erklärung: befehl.h
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
// =============================================================================
#include "befehl.h"

#include <ctype.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

// -----------------------------------------------------------------------------
// Befehlstabelle (C28): Wort, Art, Zahl der Argumente
// -----------------------------------------------------------------------------
struct BefehlWort {
    const char *wort;
    BefehlArt art;
    uint8_t argumente;
};

static constexpr uint8_t OHNE_ARGUMENTE = 0;    // [gewählt] Befehl ohne Zahlen
static constexpr uint8_t FAHRT_ARGUMENTE = 3;   // [ANF-FW-02, ANF-FW-04] Achse, Ziel, Tempo

static const BefehlWort BEFEHLE[] = {
    {"FREIGABE", BEFEHL_FREIGABE, OHNE_ARGUMENTE},
    {"SPERREN", BEFEHL_SPERREN, OHNE_ARGUMENTE},
    {"STOPP", BEFEHL_STOPP, OHNE_ARGUMENTE},
    {"ZUSTAND", BEFEHL_ZUSTAND, OHNE_ARGUMENTE},
    {"HILFE", BEFEHL_HILFE, OHNE_ARGUMENTE},
    {"FAHRE", BEFEHL_FAHRE, FAHRT_ARGUMENTE},
    {"PULS", BEFEHL_PULS, FAHRT_ARGUMENTE},
};
static constexpr uint8_t ANZAHL_BEFEHLE = sizeof(BEFEHLE) / sizeof(BEFEHLE[0]);

// Platz für Befehlswort und drei Argumente; weitere Wörter werden nur gezählt
static constexpr uint8_t WOERTER_MAX = 4;     // [gerechnet] 1 Befehlswort + FAHRT_ARGUMENTE
static constexpr uint8_t BEFEHLSWORT = 1;     // [gewählt] Zahl der Wörter vor den Argumenten
static constexpr uint8_t WORT_BEFEHL = 0;     // Stelle des Befehlsworts
static constexpr uint8_t WORT_ACHSE = 1;      // Stelle der Achse
static constexpr uint8_t WORT_WERT = 2;       // Stelle von Winkel oder Pulsbreite
static constexpr uint8_t WORT_TEMPO = 3;      // Stelle des Tempos
static_assert(WOERTER_MAX == BEFEHLSWORT + FAHRT_ARGUMENTE, "Platz fuer alle Woerter");

static constexpr char TRENNER[] = " \t";      // [gewählt] Leerzeichen und Tabulator
static constexpr uint8_t KEINE_WOERTER = 0;   // [gewählt] leere Zeile
static constexpr float ACHSE_KLEINSTE = 0.0f; // [gewählt] kleinster Wert von uint8_t
static constexpr float ACHSE_GROESSTE = 255.0f; // [gewählt] größter Wert von uint8_t

// Hinein:        Wort aus der Zeile
// Verarbeitung:  mit strtof lesen; gültig nur, wenn das ganze Wort gelesen wurde
//                und eine endliche Zahl herauskommt (nicht "nan", nicht "inf")
// Heraus:        true und die Zahl, sonst false
// Beispiel:      "95.5" ergibt true und 95.5; "9x" und "nan" ergeben false
static bool liesZahl(const char *wort, float *zahl) {
    char *ende = nullptr;
    const float gelesen = strtof(wort, &ende);
    const bool ganz_gelesen = (ende != wort) && (*ende == '\0');
    const bool endlich = isfinite(gelesen);
    if (!ganz_gelesen || !endlich) {
        return false;
    }
    *zahl = gelesen;
    return true;
}

// Hinein:        Wort aus der Zeile
// Verarbeitung:  wie liesZahl; dazu ganzzahlig und zwischen 0 und 255
// Heraus:        true und die Achse, sonst false
// Beispiel:      "1" ergibt true und 1; "1.5", "-1" und "300" ergeben false
static bool liesAchse(const char *wort, uint8_t *achse) {
    float zahl = 0.0f;
    const bool gelesen = liesZahl(wort, &zahl);
    if (!gelesen) {
        return false;
    }
    const bool ganzzahlig = (zahl == floorf(zahl));
    if (!ganzzahlig || zahl < ACHSE_KLEINSTE || zahl > ACHSE_GROESSTE) {
        return false;
    }
    *achse = (uint8_t)zahl;
    return true;
}

BefehlFehler befehlZerlegen(char *zeile, Befehl *befehl) {
    // Großbuchstaben, damit "fahre" und "FAHRE" gleich gelten
    const size_t laenge = strlen(zeile);
    for (size_t stelle = 0; stelle < laenge; stelle++) {
        zeile[stelle] = (char)toupper((unsigned char)zeile[stelle]);
    }

    // In Wörter zerlegen; strtok_r schreibt '\0' hinter jedes Wort
    char *woerter[WOERTER_MAX] = {};
    uint8_t anzahl = 0;
    char *rest = nullptr;
    char *wort = strtok_r(zeile, TRENNER, &rest);
    while (wort != nullptr) {
        if (anzahl < WOERTER_MAX) {
            woerter[anzahl] = wort;
        }
        anzahl++;
        wort = strtok_r(nullptr, TRENNER, &rest);
    }
    if (anzahl == KEINE_WOERTER) {
        return BEFEHL_LEER;
    }

    // Befehlswort in der Tabelle suchen (C28); alles Übrige ist ein Fehler (C20)
    const BefehlWort *eintrag = nullptr;
    for (uint8_t index = 0; index < ANZAHL_BEFEHLE; index++) {
        const bool gleich = (strcmp(woerter[WORT_BEFEHL], BEFEHLE[index].wort) == 0);
        if (gleich) {
            eintrag = &BEFEHLE[index];
        }
    }
    if (eintrag == nullptr) {
        return BEFEHL_UNBEKANNT;
    }
    const uint8_t argumente = anzahl - BEFEHLSWORT;
    if (argumente != eintrag->argumente) {
        return BEFEHL_ARGUMENTE;
    }

    // Argumente lesen, erst in lokale Variablen: Bei einem Fehler bleibt *befehl unverändert
    Befehl neu = {eintrag->art, 0, 0.0f, 0.0f};
    if (eintrag->argumente == FAHRT_ARGUMENTE) {
        const bool achse_ok = liesAchse(woerter[WORT_ACHSE], &neu.achse);
        const bool wert_ok = liesZahl(woerter[WORT_WERT], &neu.wert);
        const bool tempo_ok = liesZahl(woerter[WORT_TEMPO], &neu.tempo);
        if (!achse_ok || !wert_ok || !tempo_ok) {
            return BEFEHL_ZAHL;
        }
    }
    *befehl = neu;
    return BEFEHL_OK;
}

const char *befehlFehlerName(BefehlFehler fehler) {
    const char *name = "INTERN"; // [C20] Zweig für alles Übrige
    switch (fehler) {
    case BEFEHL_OK:
        name = "KEINER";
        break;
    case BEFEHL_LEER:
        name = "LEER";
        break;
    case BEFEHL_UNBEKANNT:
        name = "UNBEKANNT";
        break;
    case BEFEHL_ARGUMENTE:
        name = "ARGUMENTE";
        break;
    case BEFEHL_ZAHL:
        name = "ZAHL";
        break;
    default:
        name = "INTERN";
        break;
    }
    return name;
}
