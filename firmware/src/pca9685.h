// =============================================================================
// Modul pca9685: I2C-Bus und PCA9685 auf dem Servo Driver HAT (doku/21: I2C-Bus, ANF-FW-05, ANF-FW-10)
// RC-Servo-Roboterarm, Etappe 1 · KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
//
// Hinein:        Aufrufe aus main.cpp: starten, einrichten, prüfen, Puls setzen, aus
// Verarbeitung:  Register des PCA9685 über die Adafruit-Bibliothek und Wire lesen und
//                schreiben; einen Zählwert nur senden, wenn er sich geändert hat
// Heraus:        PCA_OK oder ein Fehlercode; Servopulse an den Kanälen 0 bis 3
// Beispiel:      pcaEinrichten() mit Servoversorgung ergibt PCA_OK, Vorteiler 125;
//                ohne XT60 ergibt es PCA_ANTWORTET_NICHT
//
// Aus Etappe 0 übernommen (Teil 2 und 5 der alten main.cpp). Die Rechnung von
// Pulsbreite in Zählwert steht im reinen Modul pwm, damit sie ohne Hardware prüfbar ist.
// =============================================================================
#ifndef PCA9685_H_INCLUDED
#define PCA9685_H_INCLUDED

#include <stdint.h>

enum PcaFehler {
    PCA_OK,
    PCA_ANTWORTET_NICHT,  // kein ACK unter 0x40: Servoversorgung aus oder Leitung offen
    PCA_VORTEILER_FALSCH, // antwortet, aber der Vorteiler stimmt nicht: neu gestartet
    PCA_ZAEHLWERT         // Pulsbreite passt nicht in eine Periode; Schutz nach C18
};

// Hinein:        nichts; einmal in setup()
// Verarbeitung:  I2C an GPIO5/GPIO6 starten, alle Ausgänge aus (ANF-FW-05)
// Heraus:        PCA_OK, oder PCA_ANTWORTET_NICHT ohne Servoversorgung
// Beispiel:      nach einem Reset mit Servoversorgung PCA_OK, kein Puls an den Stiften
PcaFehler pcaStarten();

// Hinein:        nichts; bei FREIGABE
// Verarbeitung:  antwortet er? Alle Ausgänge aus, BEVOR die Bibliothek schreibt;
//                begin(); Takt, 50 Hz und Gegentakt setzen; Vorteiler zurücklesen
// Heraus:        PCA_OK, wenn der Vorteiler stimmt; sonst ein Fehlercode
// Beispiel:      Servoversorgung an: PCA_OK; XT60 gezogen: PCA_ANTWORTET_NICHT
PcaFehler pcaEinrichten();

// Hinein:        nichts; vor jedem Fahrbefehl und jeder Zustandsabfrage (ANF-FW-10)
// Verarbeitung:  antwortet er, und steht der Vorteiler noch auf seinem Wert?
// Heraus:        PCA_OK oder ein Fehlercode
// Beispiel:      Netzteil kurz aus und wieder an: PCA_VORTEILER_FALSCH, denn nach
//                dem Einschalten steht er auf 0x1E [NXP 2009, S. 24, Tab. 7]
PcaFehler pcaPruefen();

// Hinein:        Kanal 0 bis 15 und Pulsbreite in µs
// Verarbeitung:  in den Zählwert umrechnen (Modul pwm); nur senden, wenn er sich
//                seit dem letzten Senden an diesem Kanal geändert hat
// Heraus:        PCA_OK, PCA_ANTWORTET_NICHT oder PCA_ZAEHLWERT
// Beispiel:      (0, 1500.0) sendet 308; ein zweites (0, 1501.0) sendet nichts,
//                denn auch das ergibt 308
PcaFehler pcaSetzePuls(uint8_t kanal, float puls_us);

// Hinein:        nichts
// Verarbeitung:  Bit "full OFF" in ALL_LED_OFF_H, ein Zugriff für alle 16 Ausgänge
// Heraus:        PCA_OK oder PCA_ANTWORTET_NICHT
// Beispiel:      nach SPERREN: an allen Kanälen dauerhaft LOW
PcaFehler pcaAlleAus();

// Hinein:        ein Fehlercode
// Verarbeitung:  Name in einer Fallunterscheidung suchen
// Heraus:        Name für die Antwortzeile
// Beispiel:      PCA_OK ergibt "KEINER", PCA_VORTEILER_FALSCH ergibt "PCA_VORTEILER"
const char *pcaFehlerName(PcaFehler fehler);

#endif
