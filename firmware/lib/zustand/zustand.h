// =============================================================================
// Modul zustand: Zustandsautomat der Firmware (C23, ANF-FW-05, ANF-FW-06, ANF-FW-07, ANF-FW-10 bis ANF-FW-13)
// RC-Servo-Roboterarm, Etappe 1 · KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
//
// Hinein:        der Zustand jetzt und ein Ereignis (Befehl, PCA-Fehler, Funkstille,
//                Ziel erreicht)
// Verarbeitung:  in der Übergangstabelle nachsehen; die Tabelle ist die aus dem
//                Zustandsdiagramm in doku/projekt/rc-servo-plaene.md
// Heraus:        neuer Zustand, auszuführende Aktion und Haltegrund (ANF-FW-11)
// Beispiel:      (FAHRT, STOPP) ergibt BEREIT, ANHALTEN, Haltegrund STOPP;
//                (GESPERRT, FAHRBEFEHL) ergibt GESPERRT, ABLEHNEN
//
// Die Aktion führt main.cpp aus; scheitert sie am PCA9685, meldet main.cpp das als
// neues Ereignis PCA_FEHLER. Kommen mehrere Ereignisse im selben Durchlauf von
// loop(), legt zustandReihenfolge() fest, in welcher Folge sie wirken (ANF-FW-13).
// Reines Modul, prüfbar mit "pio test -e native".
// =============================================================================
#ifndef ZUSTAND_H_INCLUDED
#define ZUSTAND_H_INCLUDED

#include <stdint.h>

enum Zustand {
    ZUSTAND_GESPERRT, // nimmt keine Fahrbefehle an, Ausgänge aus, wenn erreichbar
    ZUSTAND_BEREIT,   // Ausgänge an, Arm hält, wartet auf Befehl
    ZUSTAND_FAHRT,    // eine Achse fährt als Rampe zum Ziel
    ZUSTAND_ANZAHL    // Zahl der Zustände, Größe der Tabelle
};

enum Ereignis {
    EREIGNIS_PCA_FEHLER,            // PCA9685 antwortet nicht oder Vorteiler falsch
    EREIGNIS_FREIGABE,
    EREIGNIS_SPERREN,
    EREIGNIS_STOPP,
    EREIGNIS_ZUSTAND,
    EREIGNIS_HILFE,
    EREIGNIS_FAHRBEFEHL,            // FAHRE oder PULS, Ziel innerhalb der Grenzen
    EREIGNIS_FAHRBEFEHL_UNGUELTIG,  // FAHRE oder PULS, Ziel oder Tempo außerhalb (ANF-FW-03)
    EREIGNIS_FUNKSTILLE,            // in Fahrt 500 ms keine Zeile vom Mac (ANF-FW-07)
    EREIGNIS_ZIEL,                  // die Rampe hat ihr Ziel erreicht
    EREIGNIS_ANZAHL                 // Zahl der Ereignisse, Größe der Tabelle
};

enum Aktion {
    AKTION_KEINE,
    AKTION_EINRICHTEN,     // PCA9685 einrichten, Achsen nacheinander einschalten
    AKTION_AUSGAENGE_AUS,  // Rampe vergessen, alle Ausgänge aus
    AKTION_ANHALTEN,       // Rampe an der erreichten Stelle beenden, Signal bleibt
    AKTION_FAHRT_STARTEN,  // Rampe zum geprüften Ziel starten
    AKTION_ZUSTAND_MELDEN, // Zustandszeile senden (ANF-FW-11)
    AKTION_HILFE_MELDEN,   // Hilfezeile senden
    AKTION_OK_MELDEN,      // nur "OK" senden
    AKTION_ABLEHNEN        // Fehlertext senden, nichts ändern (ANF-FW-01, ANF-FW-12)
};

enum Haltegrund {
    HALT_KEINER,      // noch keine Fahrt beendet, oder eine Fahrt läuft
    HALT_ZIEL,
    HALT_STOPP,
    HALT_FUNKSTILLE,
    HALT_SPERREN,
    HALT_PCA,
    HALT_BLEIBT       // kein neuer Haltegrund, der alte gilt weiter
};

struct Entscheidung {
    Zustand neu;
    Aktion aktion;
    Haltegrund halt;
};

// Was in einem Durchlauf von loop() anliegt; befehl gilt nur, wenn befehl_da
struct Eingaenge {
    bool pca_fehler;
    bool befehl_da;
    Ereignis befehl;
    bool funkstille;
    bool ziel_erreicht;
};

// Hinein, Verarbeitung, Heraus, Beispiel: siehe Kopf der Datei
Entscheidung zustandEntscheide(Zustand alt, Ereignis ereignis);

// Hinein:        was im Durchlauf anliegt, Platz für die Liste
// Verarbeitung:  die anliegenden Ereignisse in der Folge nach ANF-FW-13 aufschreiben:
//                PCA-Fehler, empfangener Befehl, Funkstille, Ziel erreicht
// Heraus:        Zahl der Ereignisse in liste
// Beispiel:      PCA-Fehler und Ziel erreicht ergeben 2: PCA_FEHLER, ZIEL
uint8_t zustandReihenfolge(const Eingaenge &eingaenge, Ereignis *liste, uint8_t plaetze);

// Hinein:        Zustand oder Haltegrund
// Verarbeitung:  Name in einer Fallunterscheidung suchen
// Heraus:        Name für die Zustandszeile
// Beispiel:      ZUSTAND_FAHRT ergibt "FAHRT", HALT_FUNKSTILLE ergibt "FUNKSTILLE"
const char *zustandName(Zustand zustand);
const char *zustandHaltName(Haltegrund halt);

#endif
