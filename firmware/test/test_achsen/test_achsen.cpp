// Komponententest achsen (C2, C37), ohne Hardware: pio test -e native -f test_achsen
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-11
// Erwartungswerte [gerechnet] mit der vorläufigen Tabelle: 500 µs + Winkel * 2000 µs / 180°
#include <achsen.h>
#include <unity.h>

static constexpr float GENAU_US = 0.01f;    // [gewählt] Rundungsrest von float
static constexpr float GENAU_GRAD = 0.001f; // [gewählt]

void setUp() {}
void tearDown() {}

static void test_anzahl_und_belegung() {
    TEST_ASSERT_EQUAL_UINT8(4, achseAnzahl()); // [doku/21: Kanäle]
    Achse zeile = {};
    TEST_ASSERT_EQUAL(ACHSE_OK, achseZeile(3, &zeile));
    TEST_ASSERT_EQUAL_UINT8(3, zeile.kanal); // [doku/21: Kanäle]
    TEST_ASSERT_EQUAL_STRING("Greifer (MG90S)", zeile.name);
    TEST_ASSERT_EQUAL(ACHSE_UNBEKANNT, achseZeile(4, &zeile)); // [C26] Kanal 4
}

static void test_neutral_und_endanschlaege() {
    float puls_us = 0.0f;
    TEST_ASSERT_EQUAL(ACHSE_OK, achsePulsbreite(0, 90.0f, &puls_us));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 1500.0f, puls_us); // [Waveshare 2018, S. 13]
    TEST_ASSERT_EQUAL(ACHSE_OK, achsePulsbreite(0, 6.75f, &puls_us));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 575.0f, puls_us); // [gemessen 2026-12-12] 3 Uhr
    TEST_ASSERT_EQUAL(ACHSE_OK, achsePulsbreite(0, 180.0f, &puls_us));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 2500.0f, puls_us); // [gemessen 2026-12-12] Grenze MG996R
    TEST_ASSERT_EQUAL(ACHSE_OK, achsePulsbreite(1, 9.0f, &puls_us));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 600.0f, puls_us); // [gemessen 2026-12-13] MG996R
    TEST_ASSERT_EQUAL(ACHSE_OK, achsePulsbreite(1, 85.5f, &puls_us));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 1450.0f, puls_us);
    TEST_ASSERT_EQUAL(ACHSE_OK, achsePulsbreite(2, 40.5f, &puls_us));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 950.0f, puls_us);
    TEST_ASSERT_EQUAL(ACHSE_OK, achsePulsbreite(2, 164.25f, &puls_us));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 2325.0f, puls_us); // [gemessen 2026-12-12]
    TEST_ASSERT_EQUAL(ACHSE_OK, achsePulsbreite(3, 63.0f, &puls_us));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 1200.0f, puls_us);
    TEST_ASSERT_EQUAL(ACHSE_OK, achsePulsbreite(3, 117.0f, &puls_us));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 1800.0f, puls_us);
}

static void test_ausserhalb_wird_abgelehnt_nicht_gekuerzt() {
    float puls_us = 1234.0f; // Merker: darf sich nicht ändern
    TEST_ASSERT_EQUAL(ACHSE_WINKEL_AUSSERHALB, achsePulsbreite(1, 120.0f, &puls_us)); // [ANF-FW-03]
    TEST_ASSERT_EQUAL(ACHSE_WINKEL_AUSSERHALB, achsePulsbreite(1, 8.9f, &puls_us));
    TEST_ASSERT_EQUAL(ACHSE_WINKEL_AUSSERHALB, achsePulsbreite(1, 0.0f, &puls_us)); // 500 µs, bis 2026-12-12 erlaubt
    TEST_ASSERT_EQUAL(ACHSE_WINKEL_AUSSERHALB, achsePulsbreite(1, 85.6f, &puls_us));
    TEST_ASSERT_EQUAL(ACHSE_WINKEL_AUSSERHALB, achsePulsbreite(1, 90.0f, &puls_us)); // brummt
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 1234.0f, puls_us);
    TEST_ASSERT_EQUAL(ACHSE_UNBEKANNT, achsePulsbreite(4, 90.0f, &puls_us));
}

static void test_ziel_fahre_beispiel_aus_dem_kopf() {
    AchsZiel ziel = {};
    TEST_ASSERT_EQUAL(ACHSE_OK, achseZielFahre(2, 95.0f, 20.0f, &ziel));
    TEST_ASSERT_EQUAL_UINT8(2, ziel.kanal);
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 1555.556f, ziel.puls_us); // 500 + 95 * 2000 / 180
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 222.222f, ziel.tempo_us_je_s); // 20 * 2000 / 180
    TEST_ASSERT_EQUAL(ACHSE_WINKEL_AUSSERHALB, achseZielFahre(1, 120.0f, 20.0f, &ziel));
    TEST_ASSERT_EQUAL(ACHSE_WINKEL_AUSSERHALB, achseZielFahre(3, 120.0f, 20.0f, &ziel));
}

static void test_tempo_grenzen() {
    AchsZiel ziel = {};
    TEST_ASSERT_EQUAL(ACHSE_OK, achseZielFahre(0, 90.0f, 1.0f, &ziel));
    TEST_ASSERT_EQUAL(ACHSE_OK, achseZielFahre(0, 90.0f, 60.0f, &ziel));
    TEST_ASSERT_EQUAL(ACHSE_TEMPO_AUSSERHALB, achseZielFahre(0, 90.0f, 0.0f, &ziel));
    TEST_ASSERT_EQUAL(ACHSE_TEMPO_AUSSERHALB, achseZielFahre(0, 90.0f, 61.0f, &ziel));
    TEST_ASSERT_EQUAL(ACHSE_TEMPO_AUSSERHALB, achseZielFahre(0, 90.0f, -5.0f, &ziel));
}

// Endanschläge je Achse nach doku/21: Endanschläge in µs [gemessen 2026-12-10, Achse 0 2026-12-12, Achse 1 2026-12-13], wie in achsen.cpp
static constexpr float ENDE_US[4][2] = {
    {575.0f, 2500.0f}, {600.0f, 1450.0f}, {950.0f, 2325.0f}, {1200.0f, 1800.0f}};
static constexpr float SCHRITT_US = 1.0f; // [gewählt] 1 µs jenseits der Grenze

static void test_ziel_puls_endanschlaege_je_achse() {
    // [ANF-FW-03] PULS jenseits des Endanschlags wird abgelehnt, nicht gekürzt
    for (uint8_t achse = 0; achse < 4; achse++) {
        AchsZiel ziel = {9, 1234.0f, 56.0f}; // Merker: darf sich nicht ändern
        const float unten_us = ENDE_US[achse][0];
        const float oben_us = ENDE_US[achse][1];
        TEST_ASSERT_EQUAL(ACHSE_PULS_AUSSERHALB,
                          achseZielPuls(achse, unten_us - SCHRITT_US, 50.0f, &ziel));
        TEST_ASSERT_EQUAL(ACHSE_PULS_AUSSERHALB,
                          achseZielPuls(achse, oben_us + SCHRITT_US, 50.0f, &ziel));
        TEST_ASSERT_EQUAL_UINT8(9, ziel.kanal);
        TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 1234.0f, ziel.puls_us);
        TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 56.0f, ziel.tempo_us_je_s);
    }
    // Achse 1 über 1450 µs brummt [gemessen 2026-12-10]; bis 2026-12-10 lief das durch
    AchsZiel ziel = {};
    TEST_ASSERT_EQUAL(ACHSE_PULS_AUSSERHALB, achseZielPuls(1, 1500.0f, 50.0f, &ziel));
    TEST_ASSERT_EQUAL(ACHSE_PULS_AUSSERHALB, achseZielPuls(1, 1700.0f, 50.0f, &ziel));
}

static void test_ziel_puls_innerhalb_wie_bisher() {
    // Genau auf dem Endanschlag und dazwischen läuft PULS wie bisher
    for (uint8_t achse = 0; achse < 4; achse++) {
        AchsZiel ziel = {};
        TEST_ASSERT_EQUAL(ACHSE_OK, achseZielPuls(achse, ENDE_US[achse][0], 50.0f, &ziel));
        TEST_ASSERT_FLOAT_WITHIN(GENAU_US, ENDE_US[achse][0], ziel.puls_us);
        TEST_ASSERT_EQUAL(ACHSE_OK, achseZielPuls(achse, ENDE_US[achse][1], 50.0f, &ziel));
        TEST_ASSERT_FLOAT_WITHIN(GENAU_US, ENDE_US[achse][1], ziel.puls_us);
        TEST_ASSERT_EQUAL_UINT8(achse, ziel.kanal); // [doku/21: Kanäle]
    }
    AchsZiel ziel = {};
    TEST_ASSERT_EQUAL(ACHSE_OK, achseZielPuls(1, 1400.0f, 50.0f, &ziel)); // Ruhe, von oben
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 1400.0f, ziel.puls_us);
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 50.0f, ziel.tempo_us_je_s);
}

static void test_ziel_puls_harte_grenzen() {
    // Die harte Grenze 500 bis 2500 µs [Waveshare 2018, S. 13] bleibt als äußere Prüfung
    AchsZiel ziel = {};
    TEST_ASSERT_EQUAL(ACHSE_PULS_AUSSERHALB, achseZielPuls(0, 2501.0f, 50.0f, &ziel));
    TEST_ASSERT_EQUAL(ACHSE_PULS_AUSSERHALB, achseZielPuls(1, 499.0f, 50.0f, &ziel));
    TEST_ASSERT_EQUAL(ACHSE_TEMPO_AUSSERHALB, achseZielPuls(0, 1700.0f, 201.0f, &ziel));
    TEST_ASSERT_EQUAL(ACHSE_UNBEKANNT, achseZielPuls(4, 1500.0f, 50.0f, &ziel));
}

static void test_grenzen_text_fuer_hilfe() {
    // [ANF-FW-03] Datenteil der Antwort auf HILFE; roboterarm/test_protokoll.py, HilfeTest,
    // liest dieselbe Zeichenkette. Ändert sich das Format, schlagen beide Seiten fehl.
    char puffer[200] = {}; // [gewählt] wie ANTWORT_PLAETZE in main.cpp
    TEST_ASSERT_TRUE(achseGrenzenText(puffer, sizeof(puffer)));
    TEST_ASSERT_EQUAL_STRING("GRENZEN 6.8 180.0 9.0 85.5 40.5 164.2 63.0 117.0 "
                             "PULS 575 2500 600 1450 950 2325 1200 1800",
                             puffer);
    // 90 Zeichen und das Ende: passt genau in 91 Plätze, nicht in 90 (C21); mit den
    // 98 Zeichen davor in main.cpp sind es 188 von 200 [gerechnet]
    char genau[91] = {};
    TEST_ASSERT_TRUE(achseGrenzenText(genau, sizeof(genau)));
    char knapp[90] = {};
    TEST_ASSERT_FALSE(achseGrenzenText(knapp, sizeof(knapp)));
}

static void test_winkel_aus_puls() {
    float winkel_grad = 0.0f;
    TEST_ASSERT_EQUAL(ACHSE_OK, achseWinkel(0, 1500.0f, &winkel_grad));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_GRAD, 90.0f, winkel_grad);
    TEST_ASSERT_EQUAL(ACHSE_OK, achseWinkel(0, 2000.0f, &winkel_grad));
    TEST_ASSERT_FLOAT_WITHIN(GENAU_GRAD, 135.0f, winkel_grad); // [Waveshare 2018, S. 13]
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_anzahl_und_belegung);
    RUN_TEST(test_neutral_und_endanschlaege);
    RUN_TEST(test_ausserhalb_wird_abgelehnt_nicht_gekuerzt);
    RUN_TEST(test_ziel_fahre_beispiel_aus_dem_kopf);
    RUN_TEST(test_tempo_grenzen);
    RUN_TEST(test_ziel_puls_endanschlaege_je_achse);
    RUN_TEST(test_ziel_puls_innerhalb_wie_bisher);
    RUN_TEST(test_ziel_puls_harte_grenzen);
    RUN_TEST(test_grenzen_text_fuer_hilfe);
    RUN_TEST(test_winkel_aus_puls);
    return UNITY_END();
}
