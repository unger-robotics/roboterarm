// =============================================================================
// Modul pca9685, Rumpf. Schnittstelle und Erklärung: pca9685.h
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
// =============================================================================
#include "pca9685.h"

#include <Adafruit_PWMServoDriver.h>
#include <Arduino.h>
#include <Wire.h>
#include <pwm.h>

// -----------------------------------------------------------------------------
// I2C-Bus und Register (aus Etappe 0, Teil 2)
// -----------------------------------------------------------------------------
static constexpr uint8_t PIN_SDA = 5;           // [doku/21: I2C-Bus] D4 = GPIO5, blaue Leitung
static constexpr uint8_t PIN_SCL = 6;           // [doku/21: I2C-Bus] D5 = GPIO6, grüne Leitung
static constexpr uint32_t I2C_TAKT_HZ = 100000; // [gewählt] Standard-mode, Höchstwert
                                                // 100 kHz [NXP 2009, S. 39, Tab. 14]
static constexpr uint8_t PCA_ADRESSE = 0x40;    // [doku/21: I2C-Bus] I2C-Scan 2026-12-03
static constexpr uint8_t I2C_OK = 0;            // [Arduino-ESP32 4.0.0, Wire.cpp,
                                                // endTransmission, Z. 438] "0: success"
static constexpr uint8_t SETPWM_OK = 0;         // [Adafruit 3.0.3, Adafruit_PWMServoDriver.cpp,
                                                // setPWM, Z. 233] "0 if successful"
static constexpr uint16_t EINSCHALT_SCHRITT = 0; // [gewählt] Puls beginnt am Periodenanfang
                                                // [Adafruit 3.0.3, ..., setPWM, Z. 231]
static constexpr uint8_t REG_ALL_LED_OFF_H = 0xFD; // [NXP 2009, S. 24, Tab. 7]
static constexpr uint8_t BIT_FULL_OFF = 0x10;   // [NXP 2009, S. 24, Tab. 7] Bit 4 "full OFF"
static constexpr uint8_t KANAELE = 16;          // [NXP 2009, S. 1] 16 Ausgänge

static Adafruit_PWMServoDriver pca(PCA_ADRESSE, Wire);

// Zuletzt gesendeter Zählwert je Kanal; gueltig = false heißt: Ausgang ist aus,
// beim nächsten Setzen wird auf jeden Fall gesendet
static uint16_t gesendet_zaehlwert[KANAELE] = {};
static bool gesendet_gueltig[KANAELE] = {};

// Hinein:        nichts
// Verarbeitung:  Adresse senden, ohne Daten; der PCA9685 bestätigt mit ACK
// Heraus:        true, wenn er unter 0x40 antwortet
// Beispiel:      mit Servoversorgung true, ohne false
static bool antwortet() {
    Wire.beginTransmission(PCA_ADRESSE);
    const uint8_t i2c_ergebnis = Wire.endTransmission();
    return i2c_ergebnis == I2C_OK;
}

// Hinein:        nichts
// Verarbeitung:  alle Merker "gesendet" löschen
// Heraus:        nichts
// Beispiel:      danach sendet pcaSetzePuls an jedem Kanal sicher den ersten Wert
static void vergissGesendet() {
    for (uint8_t kanal = 0; kanal < KANAELE; kanal++) {
        gesendet_gueltig[kanal] = false;
    }
}

PcaFehler pcaAlleAus() {
    // Laut Datenblatt der schnellste Weg [NXP 2009, S. 14, Fußnote 1]. OE liegt auf
    // dem HAT fest an GND [Waveshare 2022], darüber geht es also nicht.
    vergissGesendet();
    Wire.beginTransmission(PCA_ADRESSE);
    Wire.write(REG_ALL_LED_OFF_H);
    Wire.write(BIT_FULL_OFF);
    const uint8_t i2c_ergebnis = Wire.endTransmission();
    if (i2c_ergebnis != I2C_OK) {
        return PCA_ANTWORTET_NICHT;
    }
    return PCA_OK;
}

PcaFehler pcaStarten() {
    Wire.begin(PIN_SDA, PIN_SCL, I2C_TAKT_HZ);
    return pcaAlleAus(); // ANF-FW-05: alte Pulse aus der Zeit vor dem Reset stoppen
}

PcaFehler pcaEinrichten() {
    // Reihenfolge wie in Etappe 0 (ANF-FW-05, ANF-FW-10):
    //  - begin() setzt RESTART; hatte der HAT während eines XIAO-Resets Strom, liefen
    //    sonst alte Pulse wieder an [NXP 2009, S. 14]. Deshalb vorher alles aus.
    //  - setPWMFreq rechnet den Vorteiler selbst in Gleitkomma; deshalb wird er
    //    zurückgelesen und mit pwmVorteiler() verglichen.
    //  - Gegentakt (totem pole) ist der Grundwert [NXP 2009, S. 15, Tab. 5].
    const bool pca_antwortet = antwortet();
    if (!pca_antwortet) {
        return PCA_ANTWORTET_NICHT;
    }
    const PcaFehler aus = pcaAlleAus();
    if (aus != PCA_OK) {
        return aus;
    }
    const bool begonnen = pca.begin();
    if (!begonnen) {
        return PCA_ANTWORTET_NICHT;
    }
    pca.setOscillatorFrequency(pwmOszillatorHz());
    pca.setPWMFreq(pwmFrequenzHz());
    pca.setOutputMode(true);
    vergissGesendet();
    return pcaPruefen();
}

PcaFehler pcaPruefen() {
    const bool pca_antwortet = antwortet();
    if (!pca_antwortet) {
        return PCA_ANTWORTET_NICHT;
    }
    const uint8_t vorteiler_gelesen = pca.readPrescale();
    if (vorteiler_gelesen != pwmVorteiler()) {
        return PCA_VORTEILER_FALSCH;
    }
    return PCA_OK;
}

PcaFehler pcaSetzePuls(uint8_t kanal, float puls_us) {
    if (kanal >= KANAELE) {
        return PCA_ZAEHLWERT; // [C26] Index prüfen
    }
    uint16_t zaehlwert = 0;
    const bool passt = pwmZaehlwert(puls_us, &zaehlwert);
    if (!passt) {
        return PCA_ZAEHLWERT;
    }
    const bool unveraendert = gesendet_gueltig[kanal] && (gesendet_zaehlwert[kanal] == zaehlwert);
    if (unveraendert) {
        return PCA_OK; // Der Servo sieht denselben Puls; I2C bleibt frei
    }
    const uint8_t setpwm_ergebnis = pca.setPWM(kanal, EINSCHALT_SCHRITT, zaehlwert);
    if (setpwm_ergebnis != SETPWM_OK) {
        gesendet_gueltig[kanal] = false;
        return PCA_ANTWORTET_NICHT;
    }
    gesendet_zaehlwert[kanal] = zaehlwert;
    gesendet_gueltig[kanal] = true;
    return PCA_OK;
}

const char *pcaFehlerName(PcaFehler fehler) {
    const char *name = "INTERN";
    switch (fehler) {
    case PCA_OK:
        name = "KEINER";
        break;
    case PCA_ANTWORTET_NICHT:
        name = "PCA_ANTWORTET_NICHT";
        break;
    case PCA_VORTEILER_FALSCH:
        name = "PCA_VORTEILER";
        break;
    case PCA_ZAEHLWERT:
        name = "PCA_ZAEHLWERT";
        break;
    default:
        name = "INTERN"; // [C20]
        break;
    }
    return name;
}
