// =============================================================================
// Modul achsen: Achsentabelle, Software-Endanschläge, Winkel in Pulsbreite
// RC-Servo-Roboterarm, Etappe 1 · KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-11
//
// Hinein:        Achse 0 bis 3 und ein Ziel: Winkel in Grad mit Tempo in Grad je
//                Sekunde (FAHRE) oder Pulsbreite in µs mit Tempo in µs je Sekunde (PULS)
// Verarbeitung:  Achse, Endanschläge und Tempo prüfen, für FAHRE und PULS dieselben
//                Endanschläge (ANF-FW-03); Winkel linear zwischen zwei Stützpunkten der
//                Tabelle in Pulsbreite umrechnen
// Heraus:        Ziel der Rampe in µs und µs je Sekunde, oder ein Fehlercode;
//                bei einem Fehler bleibt das Ziel unverändert (ANF-FW-03: ablehnen, nicht kürzen)
// Beispiel:      achseZielFahre(2, 95.0, 20.0) ergibt ACHSE_OK, Kanal 2, 1555.6 µs,
//                222.2 µs/s; achseZielFahre(1, 120.0, 20.0) ergibt
//                ACHSE_WINKEL_AUSSERHALB (Achse 1 nur 9 bis 85,5°);
//                achseZielPuls(1, 1500, 50) ergibt ACHSE_PULS_AUSSERHALB (nur 600 bis 1450 µs)
//
// Die Tabelle selbst steht am Anfang von achsen.cpp (ANF-FW-02). Reines Modul: kein
// Arduino, keine Hardware, deshalb mit "pio test -e native" auf dem Mac prüfbar.
// =============================================================================
#ifndef ACHSEN_H_INCLUDED
#define ACHSEN_H_INCLUDED

#include <stddef.h>
#include <stdint.h>

enum AchsFehler {
    ACHSE_OK,
    ACHSE_UNBEKANNT,         // Achse nicht in der Tabelle [C26]
    ACHSE_WINKEL_AUSSERHALB, // FAHRE jenseits der Software-Endanschläge [ANF-FW-03]
    ACHSE_PULS_AUSSERHALB,   // PULS jenseits der Endanschläge oder der harten Grenzen [ANF-FW-03]
    ACHSE_TEMPO_AUSSERHALB   // Tempo zu klein oder zu groß
};

// Eine Zeile der Achsentabelle, so wie sie in achsen.cpp steht
struct Achse {
    uint8_t kanal;          // Ausgang am PCA9685 [doku/21: Kanäle]
    const char *name;       // für HILFE und zum Prüfen der Belegung am Aufbau
    float stuetz_a_grad;    // erster Stützpunkt: Winkel ...
    float stuetz_a_us;      // ... und Pulsbreite dazu
    float stuetz_b_grad;    // zweiter Stützpunkt: Winkel ...
    float stuetz_b_us;      // ... und Pulsbreite dazu
    float puls_unten_us;    // Software-Endanschlag unten in µs, so wie gemessen [ANF-FW-03, doku/21: Endanschläge]
    float puls_oben_us;     // Software-Endanschlag oben in µs [ANF-FW-03, doku/21: Endanschläge]
    float start_grad;       // Stellung nach FREIGABE
};

// Ziel einer Rampe, immer in Pulsbreite: FAHRE und PULS laufen damit gleich
struct AchsZiel {
    uint8_t kanal;
    float puls_us;
    float tempo_us_je_s;
};

// Hinein:        nichts
// Verarbeitung:  Zeilen der Tabelle zählen
// Heraus:        Zahl der Achsen
// Beispiel:      ergibt 4 [doku/21: Kanäle]
uint8_t achseAnzahl();

// Hinein:        Achse und Zeiger auf eine Zeile
// Verarbeitung:  Index prüfen [C26], dann die Zeile kopieren
// Heraus:        ACHSE_OK und die Zeile, oder ACHSE_UNBEKANNT
// Beispiel:      (3, &zeile) ergibt ACHSE_OK und zeile.name "Greifer (MG90S)"
AchsFehler achseZeile(uint8_t achse, Achse *zeile);

// Hinein:        Achse, Winkel in Grad, Tempo in Grad je Sekunde
// Verarbeitung:  Achse, Tempo und Endanschläge prüfen; Winkel und Tempo umrechnen
// Heraus:        ACHSE_OK und das Ziel in µs, sonst ein Fehlercode
// Beispiel:      siehe Kopf der Datei
AchsFehler achseZielFahre(uint8_t achse, float winkel_grad, float tempo_grad_je_s,
                          AchsZiel *ziel);

// Hinein:        Achse, Pulsbreite in µs, Tempo in µs je Sekunde
// Verarbeitung:  Achse prüfen, dann die harten Pulsgrenzen 500 bis 2500 µs als äußere
//                Prüfung, dann die Endanschläge der Achse (ANF-FW-03), zuletzt das Tempo
// Heraus:        ACHSE_OK und das Ziel, sonst ein Fehlercode
// Beispiel:      (0, 1700, 50) ergibt ACHSE_OK; (0, 2401, 50) und (0, 2600, 50) ergeben
//                ACHSE_PULS_AUSSERHALB
AchsFehler achseZielPuls(uint8_t achse, float puls_us, float tempo_us_je_s, AchsZiel *ziel);

// Hinein:        Achse
// Verarbeitung:  die Endanschläge aus der Tabelle in µs mit der Geraden durch die beiden
//                Stützpunkte in Grad umrechnen; erst malnehmen, dann teilen, damit die
//                gemessenen µs-Werte genau die Grad aus der Tabelle in achsen.cpp ergeben
// Heraus:        ACHSE_OK und die Grenzen in Grad, sonst ACHSE_UNBEKANNT
// Beispiel:      (1, ...) ergibt 9,0 und 85,5 Grad (600 und 1450 µs)
AchsFehler achseWinkelGrenzen(uint8_t achse, float *unten_grad, float *oben_grad);

// Hinein:        Puffer und sein Platz in Zeichen, mit Platz für das Ende '\0'
// Verarbeitung:  die Endanschläge aller vier Achsen in festem Format schreiben, erst in
//                Grad mit einer Nachkommastelle (FAHRE), dann in µs ganz (PULS) [ANF-FW-03];
//                der Mac liest den Teil hinter PULS (drivers/rc_servo_protokoll.py,
//                zerlege_hilfe), deshalb hält test_achsen das Format fest
// Heraus:        true, wenn alles gepasst hat; sonst false, der Puffer ist dann unvollständig
// Beispiel:      ergibt "GRENZEN 6.8 180.0 9.0 85.5 40.5 164.2 63.0 117.0 PULS 575 2500
//                600 1450 950 2325 1200 1800" (eine Zeile, 90 Zeichen)
bool achseGrenzenText(char *puffer, size_t platz);

// Hinein:        Achse und Winkel in Grad
// Verarbeitung:  wie achseZielFahre, aber ohne Tempo
// Heraus:        ACHSE_OK und die Pulsbreite, sonst ein Fehlercode
// Beispiel:      (0, 90) ergibt 1500 µs; (0, 6.75) ergibt 575 µs (Endanschlag, 3 Uhr)
AchsFehler achsePulsbreite(uint8_t achse, float winkel_grad, float *puls_us);

// Hinein:        Achse und Pulsbreite in µs
// Verarbeitung:  Umkehrung der Geraden durch die beiden Stützpunkte, ohne Grenzen;
//                dient der Zustandszeile (ANF-FW-11)
// Heraus:        ACHSE_OK und der Winkel, sonst ACHSE_UNBEKANNT
// Beispiel:      (0, 1500) ergibt 90 Grad; (0, 2000) ergibt 135 Grad
AchsFehler achseWinkel(uint8_t achse, float puls_us, float *winkel_grad);

#endif
