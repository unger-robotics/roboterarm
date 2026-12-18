// =============================================================================
// Etappe 1: Befehlsempfänger für den Arm (ANF-FW-01 bis ANF-FW-13)
// RC-Servo-Roboterarm · Seeed XIAO ESP32-S3 Plus + Waveshare Servo Driver HAT
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-11
//
// Hinein:        Textzeilen vom Mac über USB-seriell (115200 Baud), die Uhr millis()
// Verarbeitung:  je Durchlauf von loop(): Rampe oder Anlauf ausgeben, eine Zeile
//                lesen und zerlegen, Ereignisse in der Folge nach ANF-FW-13 durch den
//                Zustandsautomaten schicken, die Aktionen ausführen
// Heraus:        Servopulse an Kanal 0 bis 3, je Befehl genau eine Antwortzeile (ANF-FW-01)
// Beispiel:      "FREIGABE" ergibt "OK", danach schalten die vier Achsen im Abstand
//                von 1 s auf 90°; "FAHRE 1 95 20" ergibt "OK", Achse 1 fährt in
//                0,25 s auf 95°; "ZUSTAND" ergibt
//                "ZUSTAND BEREIT W 90.0 95.0 90.0 90.0 P 1500.0 1555.6 1500.0 1500.0
//                 FEHLER KEINER HALT ZIEL" (eine Zeile)
//
// Aufbau (CO5, Entwurf): main.cpp verbindet die Module
//   befehl    Zeile zerlegen                       lib/befehl, rein
//   zustand   Übergangstabelle, Vorrang ANF-FW-13         lib/zustand, rein
//   rampe     Sollwert über die Zeit                lib/rampe, rein
//   achsen    Tabelle, Endanschläge, Umrechnung     lib/achsen, rein
//   pwm       Takt, Pulsbreite in Zählwert          lib/pwm, rein
//   pca9685   I2C und Register                      src/pca9685, Hardware
// Die reinen Module prüft "pio test -d firmware -e native" ohne Hardware.
//
// Regeln: doku/projekt/rc-servo-code-regeln.md in der Fassung vor Commit ef69f02
// (git show ef69f02^:doku/projekt/rc-servo-code-regeln.md), für Etappe 1 C1 bis C29 und C36 bis C42.
// Herkunftsmarken (C11): ANF-... = doku/17, "doku/21: Zeile" = Tabelle in doku/21; siehe firmware/README.md.
// =============================================================================

#include <Arduino.h>
#include <achsen.h>
#include <befehl.h>
#include <rampe.h>
#include <stdarg.h>
#include <stdio.h>
#include <zustand.h>

#include "pca9685.h"

// -----------------------------------------------------------------------------
// Teil 1: Zeiten und Größen
// -----------------------------------------------------------------------------
constexpr uint32_t SERIELL_BAUD = 115200;     // [ANF-FW-01] bei nativem USB nur Formsache
constexpr uint32_t FUNKSTILLE_MS = 500;       // [ANF-FW-07] festgelegt am 03.12.2026
constexpr uint32_t ANLAUF_ABSTAND_MS = 1000;  // [ANF-FW-14, doku/21: 5-V-Regler] wie n in Etappe 0: Die Achsen
                                              // laufen nacheinander an, nie alle zugleich
constexpr uint8_t ACHSEN_PLAETZE = 4;         // [doku/21: Kanäle] zwei MG996R, zwei MG90S; achsen.cpp
                                              // prüft beim Übersetzen dieselbe Zahl
constexpr uint8_t ERSTE_ACHSE = 0;            // Anlauf beginnt bei Kanal 0 [doku/21: Kanäle]
constexpr size_t ZEILE_PLAETZE = 64;          // [gewählt] dreimal so lang wie der längste
                                              // sinnvolle Befehl "FAHRE 3 123.45 60.0"
// - 1, weil hinter dem letzten Zeichen das '\0' Platz braucht [C11]
constexpr size_t ZEILE_ZEICHEN_MAX = ZEILE_PLAETZE - 1;
constexpr size_t ZEILE_LEER = 0;              // [gewählt] Länge einer neuen Zeile
constexpr size_t ANTWORT_PLAETZE = 200;       // [gewählt] Zustandszeile hat etwa 90 Zeichen,
                                              // HILFE seit 2026-12-11 189 [gerechnet, Eintrag 32]
constexpr int32_t VSNPRINTF_OK_AB = 0;        // [ISO C, vsnprintf] negativ heißt Fehler
constexpr uint8_t EREIGNIS_PLAETZE = 4;       // [ANF-FW-13] je Quelle höchstens ein Ereignis
constexpr int32_t KEINE_ZEICHEN = 0;          // [Arduino-ESP32 4.0.0, HWCDC.cpp,
                                              // available, Z. 942] Zahl der wartenden Zeichen

// -----------------------------------------------------------------------------
// Teil 2: Laufzeitzustand, nur in dieser Datei sichtbar (static, C6, C8)
// -----------------------------------------------------------------------------
static Zustand zustand = ZUSTAND_GESPERRT;    // [ANF-FW-05] nach dem Start gesperrt
static Haltegrund haltegrund = HALT_KEINER;   // [ANF-FW-11] warum die letzte Fahrt endete
static PcaFehler fehlerursache = PCA_OK;      // [ANF-FW-11] warum gesperrt wurde
static bool pca_fehler_offen = false;         // Fehler erkannt, noch nicht verarbeitet

static float puls_us[ACHSEN_PLAETZE] = {};    // Sollwert je Achse in µs
static bool achse_an[ACHSEN_PLAETZE] = {};    // bekommt diese Achse einen Puls?
static uint8_t anlauf_achse = ACHSEN_PLAETZE; // nächste Achse im Anlauf; PLAETZE = fertig
static uint32_t anlauf_ms = 0;                // millis() beim letzten Einschalten

static uint8_t fahrt_achse = ERSTE_ACHSE;     // die eine Achse, die fährt [ANF-FW-04]
static Rampe rampe = {};
static uint32_t letzte_zeile_ms = 0;          // millis() bei der letzten Zeile [ANF-FW-07]

static char zeile[ZEILE_PLAETZE] = {};        // die Zeile, die gerade ankommt [C21]
static size_t zeile_laenge = ZEILE_LEER;
static bool zeile_zu_lang = false;

// Ergebnis der Prüfung eines Fahrbefehls, für den Fehlertext beim Ablehnen
static AchsFehler fahr_fehler = ACHSE_OK;
static AchsZiel fahr_ziel = {};
static uint8_t fahr_achse_befehl = ERSTE_ACHSE;

// -----------------------------------------------------------------------------
// Teil 3: Antworten (ANF-FW-01: je Befehl genau eine Zeile, nur ASCII)
// -----------------------------------------------------------------------------

// Hinein:        Puffer mit Platz, bisherige Länge, Format und Werte wie bei printf
// Verarbeitung:  mit vsnprintf hinten anhängen, nie über den Platz hinaus (C21)
// Heraus:        true, wenn alles gepasst hat; laenge zeigt hinter das letzte Zeichen
// Beispiel:      leerer Puffer, "OK" ergibt true und laenge 2; zu wenig Platz ergibt false
static bool haenge(char *puffer, size_t platz, size_t *laenge, const char *format, ...) {
    if (*laenge >= platz) {
        return false;
    }
    va_list werte;
    va_start(werte, format);
    const int32_t geschrieben = vsnprintf(puffer + *laenge, platz - *laenge, format, werte);
    va_end(werte);
    if (geschrieben < VSNPRINTF_OK_AB) {
        return false;
    }
    *laenge += (size_t)geschrieben;
    return *laenge < platz;
}

// Hinein:        eine fertige Zeile oder nullptr, wenn sie nicht gepasst hat
// Verarbeitung:  mit '\n' über USB senden; kein Serial.printf, weil es über 64 Zeichen
//                Speicher anfordert (C25) [Arduino-ESP32 4.0.0, Print.cpp, printf, Z. 47, 58]
// Heraus:        genau eine Zeile; hat sie nicht gepasst, "FEHLER INTERN"
static void sende(const char *text, bool passt) {
    if (!passt) {
        Serial.print("FEHLER INTERN\n");
        return;
    }
    Serial.print(text);
    Serial.print("\n");
}

// Hinein:        Format und Werte wie bei printf
// Verarbeitung:  in einen festen Puffer schreiben (C21)
// Heraus:        eine Zeile über USB
// Beispiel:      antworte("OK") sendet "OK\n"
static void antworte(const char *format, ...) {
    char puffer[ANTWORT_PLAETZE] = {};
    va_list werte;
    va_start(werte, format);
    const int32_t laenge = vsnprintf(puffer, sizeof(puffer), format, werte);
    va_end(werte);
    const bool passt = (laenge >= VSNPRINTF_OK_AB) && ((size_t)laenge < sizeof(puffer));
    sende(puffer, passt);
}

// Hinein:        nichts
// Verarbeitung:  je Achse Winkel und Pulsbreite anhängen, "-" für eine Achse ohne Puls
// Heraus:        die Zustandszeile (ANF-FW-11)
// Beispiel:      "ZUSTAND GESPERRT W - - - - P - - - - FEHLER KEINER HALT KEINER"
static void antworteZustand() {
    char puffer[ANTWORT_PLAETZE] = {};
    size_t laenge = ZEILE_LEER;
    bool passt = haenge(puffer, sizeof(puffer), &laenge, "ZUSTAND %s W", zustandName(zustand));
    for (uint8_t achse = 0; achse < ACHSEN_PLAETZE; achse++) {
        float winkel_grad = 0.0f;
        const AchsFehler fehler = achseWinkel(achse, puls_us[achse], &winkel_grad);
        if (achse_an[achse] && fehler == ACHSE_OK) {
            passt = passt && haenge(puffer, sizeof(puffer), &laenge, " %.1f", winkel_grad);
        } else {
            passt = passt && haenge(puffer, sizeof(puffer), &laenge, " -");
        }
    }
    passt = passt && haenge(puffer, sizeof(puffer), &laenge, " P");
    for (uint8_t achse = 0; achse < ACHSEN_PLAETZE; achse++) {
        if (achse_an[achse]) {
            passt = passt && haenge(puffer, sizeof(puffer), &laenge, " %.1f", puls_us[achse]);
        } else {
            passt = passt && haenge(puffer, sizeof(puffer), &laenge, " -");
        }
    }
    passt = passt && haenge(puffer, sizeof(puffer), &laenge, " FEHLER %s HALT %s",
                            pcaFehlerName(fehlerursache), zustandHaltName(haltegrund));
    sende(puffer, passt);
}

// Hinein:        nichts
// Verarbeitung:  Befehle und die Grenzen aus der Achsentabelle zusammenstellen
// Heraus:        eine Zeile "HILFE ..."
// Beispiel:      "HILFE FREIGABE SPERREN STOPP ZUSTAND HILFE FAHRE <achse> <grad> <grad/s>
//                PULS <achse> <us> <us/s> GRENZEN 6.8 180.0 9.0 85.5 ... PULS 575 2500
//                600 1450 950 2325 1200 1800": nach GRENZEN die Endanschläge je Achse in
//                Grad für FAHRE, nach PULS dieselben in µs (ANF-FW-03); der Mac liest sie hier ab
static void antworteHilfe() {
    char puffer[ANTWORT_PLAETZE] = {};
    size_t laenge = ZEILE_LEER;
    bool passt = haenge(puffer, sizeof(puffer), &laenge,
                        "HILFE FREIGABE SPERREN STOPP ZUSTAND HILFE FAHRE <achse> <grad> "
                        "<grad/s> PULS <achse> <us> <us/s> ");
    // Datenteil aus achsen, Format festgehalten in test_achsen [ANF-FW-03]
    passt = passt && achseGrenzenText(puffer + laenge, sizeof(puffer) - laenge);
    sende(puffer, passt);
}

// Hinein:        Zustand vor dem Ereignis und das Ereignis
// Verarbeitung:  den passenden Fehlertext wählen (ANF-FW-01, ANF-FW-03, ANF-FW-12)
// Heraus:        eine Zeile "FEHLER ..."
// Beispiel:      in GESPERRT nach Netzteil aus: "FEHLER GESPERRT PCA_ANTWORTET_NICHT";
//                in BEREIT "FAHRE 1 120 20": "FEHLER WINKEL_AUSSERHALB 1 9.0 85.5",
//                "PULS 1 1500 50": "FEHLER PULS_AUSSERHALB 1 600 1450"
static void antworteAblehnung(Zustand alt, Ereignis ereignis) {
    if (alt == ZUSTAND_GESPERRT) {
        antworte("FEHLER GESPERRT %s", pcaFehlerName(fehlerursache));
        return;
    }
    if (alt == ZUSTAND_FAHRT) {
        antworte("FEHLER IN_FAHRT"); // [ANF-FW-04, ANF-FW-12] die Rampe läuft weiter
        return;
    }
    if (ereignis == EREIGNIS_FREIGABE) {
        antworte("FEHLER SCHON_BEREIT");
        return;
    }
    const bool anlauf_laeuft = (anlauf_achse < ACHSEN_PLAETZE);
    if (anlauf_laeuft) {
        antworte("FEHLER ANLAUF");
        return;
    }
    Achse eintrag = {};
    float unten_grad = 0.0f;
    float oben_grad = 0.0f;
    switch (fahr_fehler) {
    case ACHSE_UNBEKANNT:
        antworte("FEHLER ACHSE %u", fahr_achse_befehl); // [C26]
        break;
    case ACHSE_WINKEL_AUSSERHALB:
        achseWinkelGrenzen(fahr_achse_befehl, &unten_grad, &oben_grad);
        antworte("FEHLER WINKEL_AUSSERHALB %u %.1f %.1f", fahr_achse_befehl, unten_grad,
                 oben_grad); // [ANF-FW-03]
        break;
    case ACHSE_PULS_AUSSERHALB:
        achseZeile(fahr_achse_befehl, &eintrag);
        antworte("FEHLER PULS_AUSSERHALB %u %.0f %.0f", fahr_achse_befehl,
                 eintrag.puls_unten_us, eintrag.puls_oben_us); // [ANF-FW-03] wie bei FAHRE
        break;
    case ACHSE_TEMPO_AUSSERHALB:
        antworte("FEHLER TEMPO_AUSSERHALB");
        break;
    default:
        antworte("FEHLER INTERN"); // [C20]
        break;
    }
}

// -----------------------------------------------------------------------------
// Teil 4: Ausgänge setzen
// -----------------------------------------------------------------------------

// Hinein:        Achse und Pulsbreite in µs
// Verarbeitung:  Sollwert merken, über pca9685 senden; ein Fehler wird gemerkt
//                und im nächsten Schritt als Ereignis PCA_FEHLER verarbeitet
// Heraus:        true, wenn der PCA9685 den Wert angenommen hat
// Beispiel:      (1, 1555.6) sendet Zählwert 319 an Kanal 1
static bool setzePuls(uint8_t achse, float puls) {
    Achse eintrag = {};
    const AchsFehler bekannt = achseZeile(achse, &eintrag);
    if (bekannt != ACHSE_OK || achse >= ACHSEN_PLAETZE) {
        pca_fehler_offen = true;
        fehlerursache = PCA_ZAEHLWERT; // [C18] kann nicht vorkommen, nur Schutz
        return false;
    }
    const PcaFehler ergebnis = pcaSetzePuls(eintrag.kanal, puls);
    if (ergebnis != PCA_OK) {
        pca_fehler_offen = true;
        fehlerursache = ergebnis;
        return false;
    }
    puls_us[achse] = puls;
    return true;
}

// Hinein:        Achse
// Verarbeitung:  Startstellung aus der Achsentabelle in Pulsbreite umrechnen und setzen
// Heraus:        die Achse hält ihre Startstellung, achse_an wird true
// Beispiel:      Achse 0 bekommt 90°, also 1500 µs (vorläufige Tabelle)
static void schalteEin(uint8_t achse) {
    Achse eintrag = {};
    achseZeile(achse, &eintrag);
    float puls = 0.0f;
    const AchsFehler fehler = achsePulsbreite(achse, eintrag.start_grad, &puls);
    if (fehler != ACHSE_OK) {
        pca_fehler_offen = true;
        fehlerursache = PCA_ZAEHLWERT; // [C18] Startstellung außerhalb: Tabelle prüfen
        return;
    }
    const bool gesetzt = setzePuls(achse, puls);
    if (gesetzt) {
        achse_an[achse] = true;
    }
}

// Hinein:        nichts
// Verarbeitung:  alle Achsen als "aus" merken, Anlauf beenden
// Heraus:        nichts; ZUSTAND zeigt danach "-" für jede Achse
static void vergissAchsen() {
    for (uint8_t achse = 0; achse < ACHSEN_PLAETZE; achse++) {
        achse_an[achse] = false;
    }
    anlauf_achse = ACHSEN_PLAETZE;
}

// Hinein:        Uhrzeit jetzt
// Verarbeitung:  läuft ein Anlauf und ist ANLAUF_ABSTAND_MS um, die nächste Achse einschalten
// Heraus:        nichts; nach der letzten Achse ist anlauf_achse = ACHSEN_PLAETZE
// Schreibtischtest (C39), FREIGABE bei 0 ms, Achse 0 schon eingeschaltet:
//   jetzt_ms | anlauf_achse vorher | jetzt - anlauf_ms | Wirkung
//   500      | 1                   | 500               | nichts
//   1000     | 1                   | 1000              | Achse 1 ein, anlauf_achse 2
//   2000     | 2                   | 1000              | Achse 2 ein, anlauf_achse 3
//   3000     | 3                   | 1000              | Achse 3 ein, anlauf_achse 4: fertig
static void anlaufWeiter(uint32_t jetzt_ms) {
    const bool anlauf_laeuft = (anlauf_achse < ACHSEN_PLAETZE);
    if (!anlauf_laeuft) {
        return;
    }
    const uint32_t seit_ms = jetzt_ms - anlauf_ms;
    if (seit_ms < ANLAUF_ABSTAND_MS) {
        return;
    }
    schalteEin(anlauf_achse);
    anlauf_achse++;
    anlauf_ms = jetzt_ms;
}

// Hinein:        Uhrzeit jetzt
// Verarbeitung:  Sollwert der Rampe rechnen und an die fahrende Achse senden (C24)
// Heraus:        true, wenn die Rampe ihr Ziel erreicht hat
static bool rampeAusgeben(uint32_t jetzt_ms) {
    float wert = 0.0f;
    const bool fertig = rampeWert(rampe, jetzt_ms, &wert);
    setzePuls(fahrt_achse, wert);
    return fertig;
}

// -----------------------------------------------------------------------------
// Teil 5: Zeile lesen und Befehl in ein Ereignis übersetzen
// -----------------------------------------------------------------------------

// Hinein:        Zeichen aus dem USB-Puffer
// Verarbeitung:  Zeichen sammeln bis '\n', '\r' überspringen; was über
//                ZEILE_ZEICHEN_MAX hinausgeht, verwerfen und merken (C21)
// Heraus:        true, wenn eine ganze Zeile in zeile steht; wartet nie (C24)
static bool leseZeile() {
    while (Serial.available() > KEINE_ZEICHEN) {
        const char zeichen = (char)Serial.read();
        if (zeichen == '\n') {
            zeile[zeile_laenge] = '\0';
            return true;
        }
        if (zeichen == '\r') {
            continue;
        }
        if (zeile_laenge < ZEILE_ZEICHEN_MAX) {
            zeile[zeile_laenge] = zeichen;
            zeile_laenge++;
        } else {
            zeile_zu_lang = true;
        }
    }
    return false;
}

// Hinein:        ein zerlegter Befehl
// Verarbeitung:  Fahrbefehle mit der Achsentabelle prüfen (ANF-FW-03) und das Ergebnis für
//                Antwort und Fahrtbeginn merken; andere Befehle direkt zuordnen
// Heraus:        das Ereignis für den Zustandsautomaten
// Beispiel:      FAHRE 1 120 20 ergibt FAHRBEFEHL_UNGUELTIG, fahr_fehler WINKEL_AUSSERHALB
static Ereignis ereignisAus(const Befehl &befehl) {
    Ereignis ereignis = EREIGNIS_HILFE;
    switch (befehl.art) {
    case BEFEHL_FREIGABE:
        ereignis = EREIGNIS_FREIGABE;
        break;
    case BEFEHL_SPERREN:
        ereignis = EREIGNIS_SPERREN;
        break;
    case BEFEHL_STOPP:
        ereignis = EREIGNIS_STOPP;
        break;
    case BEFEHL_ZUSTAND:
        ereignis = EREIGNIS_ZUSTAND;
        break;
    case BEFEHL_HILFE:
        ereignis = EREIGNIS_HILFE;
        break;
    case BEFEHL_FAHRE:
    case BEFEHL_PULS:
        fahr_achse_befehl = befehl.achse;
        if (befehl.art == BEFEHL_FAHRE) {
            fahr_fehler = achseZielFahre(befehl.achse, befehl.wert, befehl.tempo, &fahr_ziel);
        } else {
            fahr_fehler = achseZielPuls(befehl.achse, befehl.wert, befehl.tempo, &fahr_ziel);
        }
        if (fahr_fehler == ACHSE_OK && anlauf_achse >= ACHSEN_PLAETZE) {
            ereignis = EREIGNIS_FAHRBEFEHL;
        } else {
            ereignis = EREIGNIS_FAHRBEFEHL_UNGUELTIG;
        }
        break;
    default:
        ereignis = EREIGNIS_FAHRBEFEHL_UNGUELTIG; // [C20] wird abgelehnt
        break;
    }
    return ereignis;
}

// -----------------------------------------------------------------------------
// Teil 6: Ereignis verarbeiten, die eine Stelle für Übergänge (C23)
// -----------------------------------------------------------------------------

// Hinein:        ein Ereignis, ob es aus einer Zeile kommt, Uhrzeit jetzt
// Verarbeitung:  zustandEntscheide fragen, Zustand und Haltegrund übernehmen,
//                die Aktion ausführen; nur ein Ereignis aus einer Zeile wird beantwortet
// Heraus:        neuer Zustand, Ausgänge, höchstens eine Antwortzeile
// Beispiel:      (STOPP, aus Zeile) in FAHRT: BEREIT, Haltegrund STOPP, Antwort "OK"
static void verarbeite(Ereignis ereignis, bool aus_zeile, uint32_t jetzt_ms) {
    const Zustand alt = zustand;
    const Entscheidung entscheidung = zustandEntscheide(alt, ereignis);
    zustand = entscheidung.neu;
    if (entscheidung.halt != HALT_BLEIBT) {
        haltegrund = entscheidung.halt;
    }

    PcaFehler ergebnis = PCA_OK;
    switch (entscheidung.aktion) {
    case AKTION_KEINE:
        if (aus_zeile) {
            antworte("FEHLER INTERN"); // [C20] kein Befehl führt hierher
        }
        break;
    case AKTION_EINRICHTEN:
        ergebnis = pcaEinrichten();
        fehlerursache = ergebnis;
        if (ergebnis != PCA_OK) {
            verarbeite(EREIGNIS_PCA_FEHLER, false, jetzt_ms); // zurück nach GESPERRT [ANF-FW-10]
            antworte("FEHLER %s", pcaFehlerName(ergebnis));
            break;
        }
        vergissAchsen();
        anlauf_achse = ERSTE_ACHSE;
        schalteEin(anlauf_achse); // erste Achse sofort, die anderen in anlaufWeiter()
        anlauf_achse++;
        anlauf_ms = jetzt_ms;
        antworte("OK");
        break;
    case AKTION_AUSGAENGE_AUS:
        vergissAchsen();
        ergebnis = pcaAlleAus();
        if (ergebnis != PCA_OK) {
            fehlerursache = ergebnis;
        }
        if (aus_zeile && ergebnis == PCA_OK) {
            antworte("OK");
        }
        if (aus_zeile && ergebnis != PCA_OK) {
            antworte("FEHLER %s", pcaFehlerName(ergebnis)); // gesperrt, aber nicht aus [ANF-FW-10]
        }
        break;
    case AKTION_ANHALTEN:
        // puls_us hält schon die erreichte Stelle; das Signal bleibt an [ANF-FW-06]
        if (aus_zeile) {
            antworte("OK");
        }
        break;
    case AKTION_FAHRT_STARTEN:
        fahrt_achse = fahr_achse_befehl;
        rampe.start = puls_us[fahrt_achse];
        rampe.ziel = fahr_ziel.puls_us;
        rampe.tempo_je_s = fahr_ziel.tempo_us_je_s;
        rampe.start_ms = jetzt_ms;
        letzte_zeile_ms = jetzt_ms; // [ANF-FW-07] die Uhr für die Funkstille beginnt jetzt
        antworte("OK");
        break;
    case AKTION_ZUSTAND_MELDEN:
        antworteZustand();
        break;
    case AKTION_HILFE_MELDEN:
        antworteHilfe();
        break;
    case AKTION_OK_MELDEN:
        antworte("OK");
        break;
    case AKTION_ABLEHNEN:
        antworteAblehnung(alt, ereignis);
        break;
    default:
        if (aus_zeile) {
            antworte("FEHLER INTERN"); // [C20]
        }
        break;
    }
}

// -----------------------------------------------------------------------------
// Teil 7: Start und Hauptschleife
// -----------------------------------------------------------------------------

// Hinein:        nichts; läuft einmal nach Reset oder Hochladen
// Verarbeitung:  USB starten, I2C starten, alle Ausgänge aus (ANF-FW-05)
// Heraus:        Zustand GESPERRT, kein Puls, keine Ausgabe (ANF-FW-01: nur Antworten)
void setup() {
    Serial.begin(SERIELL_BAUD);
    const PcaFehler ergebnis = pcaStarten();
    fehlerursache = ergebnis; // ohne Servoversorgung: ZUSTAND nennt den Grund
}

// Hinein:        Zeichen vom Mac und die Uhr millis()
// Verarbeitung:  1. Ausgabe: in FAHRT die Rampe, in BEREIT den Anlauf weiterführen
//                2. Eingabe: eine Zeile lesen und zerlegen; vor FAHRE, PULS und ZUSTAND
//                   den PCA9685 prüfen (ANF-FW-10)
//                3. Ereignisse in der Folge nach ANF-FW-13 verarbeiten
// Heraus:        was die Aktionen tun; loop() wartet nie (C24)
// Schreibtischtest (C39), FAHRE 1 95 20 bei 0 ms aus 90° (1500 µs), Tempo 222,2 µs/s,
// der Mac fragt alle 100 ms ZUSTAND:
//   jetzt_ms | Zeile   | Rampe       | Ereignisse          | danach
//   0        | FAHRE   | -           | FAHRBEFEHL          | FAHRT, "OK"
//   100      | ZUSTAND | 1522.2, nein| ZUSTAND             | FAHRT, Zustandszeile
//   200      | ZUSTAND | 1544.4, nein| ZUSTAND             | FAHRT, Zustandszeile
//   250      | -       | 1555.6, ja  | ZIEL                | BEREIT, Haltegrund ZIEL
// Ohne ZUSTAND ab 0 ms: bei 501 ms FUNKSTILLE; hier ist das Ziel vorher erreicht.
void loop() {
    const uint32_t jetzt_ms = millis();

    // 1. Ausgabe
    bool ziel_erreicht = false;
    if (zustand == ZUSTAND_FAHRT) {
        ziel_erreicht = rampeAusgeben(jetzt_ms);
    }
    if (zustand == ZUSTAND_BEREIT) {
        anlaufWeiter(jetzt_ms);
    }

    // 2. Eingabe
    const bool zeile_da = leseZeile();
    bool befehl_da = false;
    Ereignis befehl_ereignis = EREIGNIS_HILFE;
    if (zeile_da) {
        letzte_zeile_ms = jetzt_ms; // [ANF-FW-07] jede Zeile ist ein Lebenszeichen
        Befehl befehl = {};
        const BefehlFehler form = befehlZerlegen(zeile, &befehl);
        if (zeile_zu_lang) {
            antworte("FEHLER ZU_LANG"); // [C21]
        } else if (form == BEFEHL_LEER) {
            // leere Zeile: kein Befehl, keine Antwort
        } else if (form != BEFEHL_OK) {
            antworte("FEHLER %s", befehlFehlerName(form)); // [C19, C20]
        } else {
            befehl_da = true;
            befehl_ereignis = ereignisAus(befehl);
            const bool braucht_pruefung = (befehl.art == BEFEHL_FAHRE)
                                       || (befehl.art == BEFEHL_PULS)
                                       || (befehl.art == BEFEHL_ZUSTAND);
            if (braucht_pruefung && zustand != ZUSTAND_GESPERRT && !pca_fehler_offen) {
                const PcaFehler geprueft = pcaPruefen(); // [ANF-FW-10]
                if (geprueft != PCA_OK) {
                    pca_fehler_offen = true;
                    fehlerursache = geprueft;
                }
            }
        }
        zeile_laenge = ZEILE_LEER;
        zeile_zu_lang = false;
    }

    // 3. Ereignisse in der Folge nach ANF-FW-13
    const uint32_t still_ms = jetzt_ms - letzte_zeile_ms;
    const bool funkstille = (zustand == ZUSTAND_FAHRT) && !zeile_da && (still_ms > FUNKSTILLE_MS);
    const Eingaenge eingaenge = {pca_fehler_offen, befehl_da, befehl_ereignis, funkstille,
                                 ziel_erreicht};
    pca_fehler_offen = false;
    Ereignis liste[EREIGNIS_PLAETZE] = {};
    const uint8_t anzahl = zustandReihenfolge(eingaenge, liste, EREIGNIS_PLAETZE);
    for (uint8_t index = 0; index < anzahl; index++) {
        const bool aus_zeile = befehl_da && (liste[index] == befehl_ereignis);
        verarbeite(liste[index], aus_zeile, jetzt_ms);
    }
}
