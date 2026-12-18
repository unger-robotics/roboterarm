// =============================================================================
// Modul befehl: eine Textzeile in einen Befehl zerlegen (ANF-FW-01, C19 bis C21, C28)
// RC-Servo-Roboterarm, Etappe 1 · KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-11
//
// Hinein:        eine Zeile ohne Zeilenende, als veränderbare Zeichenkette
// Verarbeitung:  in Großbuchstaben wandeln, an Leerzeichen zerlegen, das erste Wort
//                in der Befehlstabelle suchen, Zahl der Argumente prüfen, jedes
//                Argument als Zahl lesen; die Zeile wird dabei verändert
// Heraus:        BEFEHL_OK und der Befehl, sonst ein Fehlercode; nur die Form wird
//                geprüft, Achse und Grenzen prüft das Modul achsen (ANF-FW-03)
// Beispiel:      "fahre 1 95.5 20" ergibt BEFEHL_OK, FAHRE, Achse 1, Wert 95.5,
//                Tempo 20; "FAHRE 1 x 20" ergibt BEFEHL_ZAHL; "TANZE" BEFEHL_UNBEKANNT
//
// Befehlsformat (ANF-FW-01, festgelegt in Etappe 1):
//   FREIGABE                          PCA9685 einrichten, Achsen nacheinander ein
//   SPERREN                           Rampe halten, alle Ausgänge aus
//   STOPP                             Rampe an der erreichten Stelle anhalten
//   ZUSTAND                           Zustandszeile (ANF-FW-11)
//   HILFE                             eine Zeile mit allen Befehlen und den Endanschlägen
//                                     je Achse (ANF-FW-03), Format aus achseGrenzenText()
//   FAHRE <achse> <grad> <grad/s>     eine Achse als Rampe auf einen Winkel
//   PULS  <achse> <µs> <µs/s>         eine Achse als Rampe auf eine Pulsbreite innerhalb
//                                     der Endanschläge (ANF-FW-03)
// Reines Modul, prüfbar mit "pio test -e native".
// =============================================================================
#ifndef BEFEHL_H_INCLUDED
#define BEFEHL_H_INCLUDED

#include <stdint.h>

enum BefehlArt {
    BEFEHL_FREIGABE,
    BEFEHL_SPERREN,
    BEFEHL_STOPP,
    BEFEHL_ZUSTAND,
    BEFEHL_HILFE,
    BEFEHL_FAHRE,
    BEFEHL_PULS
};

enum BefehlFehler {
    BEFEHL_OK,
    BEFEHL_LEER,       // nur Leerzeichen: kein Befehl, keine Antwort
    BEFEHL_UNBEKANNT,  // erstes Wort nicht in der Tabelle [C20]
    BEFEHL_ARGUMENTE,  // falsche Zahl der Argumente [C19]
    BEFEHL_ZAHL        // Argument ist keine gültige Zahl [C19]
};

struct Befehl {
    BefehlArt art;
    uint8_t achse;  // nur FAHRE und PULS
    float wert;     // Winkel in Grad (FAHRE) oder Pulsbreite in µs (PULS)
    float tempo;    // Grad je s (FAHRE) oder µs je s (PULS)
};

// Hinein, Verarbeitung, Heraus, Beispiel: siehe Kopf der Datei
BefehlFehler befehlZerlegen(char *zeile, Befehl *befehl);

// Hinein:        ein Fehlercode
// Verarbeitung:  Name in einer Fallunterscheidung suchen
// Heraus:        Name als Zeichenkette für die Antwort "FEHLER <Name>"
// Beispiel:      BEFEHL_ZAHL ergibt "ZAHL"
const char *befehlFehlerName(BefehlFehler fehler);

#endif
