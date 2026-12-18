// Komponententest befehl (C2, C19 bis C21, C37), ohne Hardware: pio test -e native -f test_befehl
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
#include <befehl.h>
#include <stdio.h>
#include <unity.h>

static constexpr float GENAU = 0.0001f; // [gewählt] Rundungsrest von float
static constexpr size_t PLATZ = 64;     // [gewählt] wie die Zeile in main.cpp

void setUp() {}
void tearDown() {}

// Zerlegt eine Kopie, weil befehlZerlegen die Zeile verändert
static BefehlFehler zerlege(const char *text, Befehl *befehl) {
    char zeile[PLATZ] = {};
    snprintf(zeile, sizeof(zeile), "%s", text);
    return befehlZerlegen(zeile, befehl);
}

static void test_beispiel_aus_dem_kopf() {
    Befehl befehl = {};
    TEST_ASSERT_EQUAL(BEFEHL_OK, zerlege("fahre 1 95.5 20", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_FAHRE, befehl.art);
    TEST_ASSERT_EQUAL_UINT8(1, befehl.achse);
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 95.5f, befehl.wert);
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 20.0f, befehl.tempo);
    TEST_ASSERT_EQUAL(BEFEHL_ZAHL, zerlege("FAHRE 1 x 20", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_UNBEKANNT, zerlege("TANZE", &befehl));
}

static void test_befehle_ohne_argumente() {
    Befehl befehl = {};
    TEST_ASSERT_EQUAL(BEFEHL_OK, zerlege("FREIGABE", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_FREIGABE, befehl.art);
    TEST_ASSERT_EQUAL(BEFEHL_OK, zerlege("  sperren  ", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_SPERREN, befehl.art);
    TEST_ASSERT_EQUAL(BEFEHL_OK, zerlege("Stopp", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_STOPP, befehl.art);
    TEST_ASSERT_EQUAL(BEFEHL_OK, zerlege("ZUSTAND", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_ZUSTAND, befehl.art);
    TEST_ASSERT_EQUAL(BEFEHL_OK, zerlege("HILFE", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_HILFE, befehl.art);
}

static void test_puls() {
    Befehl befehl = {};
    TEST_ASSERT_EQUAL(BEFEHL_OK, zerlege("PULS 0 1700 50", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_PULS, befehl.art);
    TEST_ASSERT_EQUAL_UINT8(0, befehl.achse);
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 1700.0f, befehl.wert);
}

static void test_zahl_der_argumente() {
    Befehl befehl = {};
    TEST_ASSERT_EQUAL(BEFEHL_ARGUMENTE, zerlege("FAHRE 1 90", &befehl));     // eins fehlt [C19]
    TEST_ASSERT_EQUAL(BEFEHL_ARGUMENTE, zerlege("FAHRE 1 90 20 5", &befehl)); // eins zu viel
    TEST_ASSERT_EQUAL(BEFEHL_ARGUMENTE, zerlege("STOPP JETZT", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_ARGUMENTE, zerlege("FAHRE 1 2 3 4 5 6 7 8 9", &befehl));
}

static void test_ungueltige_zahlen() {
    Befehl befehl = {};
    TEST_ASSERT_EQUAL(BEFEHL_ZAHL, zerlege("FAHRE 1.5 90 20", &befehl)); // Achse nicht ganz
    TEST_ASSERT_EQUAL(BEFEHL_ZAHL, zerlege("FAHRE -1 90 20", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_ZAHL, zerlege("FAHRE 300 90 20", &befehl)); // passt nicht in uint8_t
    TEST_ASSERT_EQUAL(BEFEHL_ZAHL, zerlege("FAHRE 1 9x 20", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_ZAHL, zerlege("FAHRE 1 nan 20", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_ZAHL, zerlege("FAHRE 1 90 inf", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_ZAHL, zerlege("FAHRE 1 90,5 20", &befehl)); // Komma statt Punkt
}

static void test_achse_vier_ist_formal_gueltig() {
    // Ob es Achse 4 gibt, prüft das Modul achsen (ANF-FW-03, C26), nicht das Zerlegen
    Befehl befehl = {};
    TEST_ASSERT_EQUAL(BEFEHL_OK, zerlege("FAHRE 4 90 20", &befehl));
    TEST_ASSERT_EQUAL_UINT8(4, befehl.achse);
}

static void test_fehler_laesst_befehl_unveraendert() {
    Befehl befehl = {BEFEHL_STOPP, 2, 1.0f, 2.0f};
    TEST_ASSERT_EQUAL(BEFEHL_ZAHL, zerlege("FAHRE 1 x 20", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_STOPP, befehl.art);
    TEST_ASSERT_EQUAL_UINT8(2, befehl.achse);
}

static void test_leer() {
    Befehl befehl = {};
    TEST_ASSERT_EQUAL(BEFEHL_LEER, zerlege("", &befehl));
    TEST_ASSERT_EQUAL(BEFEHL_LEER, zerlege("   \t ", &befehl));
}

static void test_fehlernamen() {
    TEST_ASSERT_EQUAL_STRING("ZAHL", befehlFehlerName(BEFEHL_ZAHL));
    TEST_ASSERT_EQUAL_STRING("UNBEKANNT", befehlFehlerName(BEFEHL_UNBEKANNT));
    TEST_ASSERT_EQUAL_STRING("ARGUMENTE", befehlFehlerName(BEFEHL_ARGUMENTE));
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_beispiel_aus_dem_kopf);
    RUN_TEST(test_befehle_ohne_argumente);
    RUN_TEST(test_puls);
    RUN_TEST(test_zahl_der_argumente);
    RUN_TEST(test_ungueltige_zahlen);
    RUN_TEST(test_achse_vier_ist_formal_gueltig);
    RUN_TEST(test_fehler_laesst_befehl_unveraendert);
    RUN_TEST(test_leer);
    RUN_TEST(test_fehlernamen);
    return UNITY_END();
}
