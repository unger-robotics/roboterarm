// Komponententest zustand (C2, C23, C37, ANF-FW-12, ANF-FW-13), ohne Hardware: pio test -e native -f test_zustand
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
// Jede Zeile der Übergangstabelle in doku/projekt/rc-servo-plaene.md ist ein Testfall.
#include <unity.h>
#include <zustand.h>

static constexpr uint8_t PLAETZE = 4; // [gewählt] höchstens vier Ereignisse je Durchlauf

void setUp() {}
void tearDown() {}

static void pruefe(Zustand alt, Ereignis ereignis, Zustand neu, Aktion aktion, Haltegrund halt) {
    const Entscheidung entscheidung = zustandEntscheide(alt, ereignis);
    TEST_ASSERT_EQUAL(neu, entscheidung.neu);
    TEST_ASSERT_EQUAL(aktion, entscheidung.aktion);
    TEST_ASSERT_EQUAL(halt, entscheidung.halt);
}

// Ein Durchlauf von loop() ohne Hardware: Ereignisse in der Folge nach ANF-FW-13 anwenden,
// jede Aktion gelingt. Heraus: Zustand und Haltegrund danach, Aktionen in aktionen.
static Zustand durchlauf(Zustand zustand, const Eingaenge &eingaenge, Haltegrund *halt,
                         Aktion *aktionen) {
    Ereignis liste[PLAETZE] = {};
    const uint8_t anzahl = zustandReihenfolge(eingaenge, liste, PLAETZE);
    for (uint8_t index = 0; index < anzahl; index++) {
        const Entscheidung entscheidung = zustandEntscheide(zustand, liste[index]);
        zustand = entscheidung.neu;
        aktionen[index] = entscheidung.aktion;
        if (entscheidung.halt != HALT_BLEIBT) {
            *halt = entscheidung.halt;
        }
    }
    return zustand;
}

static void test_gesperrt() {
    pruefe(ZUSTAND_GESPERRT, EREIGNIS_FREIGABE, ZUSTAND_BEREIT, AKTION_EINRICHTEN, HALT_BLEIBT);
    pruefe(ZUSTAND_GESPERRT, EREIGNIS_FAHRBEFEHL, ZUSTAND_GESPERRT, AKTION_ABLEHNEN, HALT_BLEIBT);
    pruefe(ZUSTAND_GESPERRT, EREIGNIS_FAHRBEFEHL_UNGUELTIG, ZUSTAND_GESPERRT, AKTION_ABLEHNEN,
           HALT_BLEIBT);
    pruefe(ZUSTAND_GESPERRT, EREIGNIS_SPERREN, ZUSTAND_GESPERRT, AKTION_AUSGAENGE_AUS,
           HALT_BLEIBT);
    pruefe(ZUSTAND_GESPERRT, EREIGNIS_STOPP, ZUSTAND_GESPERRT, AKTION_OK_MELDEN, HALT_BLEIBT);
}

static void test_bereit() {
    pruefe(ZUSTAND_BEREIT, EREIGNIS_FAHRBEFEHL, ZUSTAND_FAHRT, AKTION_FAHRT_STARTEN, HALT_KEINER);
    pruefe(ZUSTAND_BEREIT, EREIGNIS_FAHRBEFEHL_UNGUELTIG, ZUSTAND_BEREIT, AKTION_ABLEHNEN,
           HALT_BLEIBT); // [ANF-FW-03]
    pruefe(ZUSTAND_BEREIT, EREIGNIS_SPERREN, ZUSTAND_GESPERRT, AKTION_AUSGAENGE_AUS, HALT_BLEIBT);
    pruefe(ZUSTAND_BEREIT, EREIGNIS_PCA_FEHLER, ZUSTAND_GESPERRT, AKTION_AUSGAENGE_AUS,
           HALT_BLEIBT); // [ANF-FW-10]
    pruefe(ZUSTAND_BEREIT, EREIGNIS_FREIGABE, ZUSTAND_BEREIT, AKTION_ABLEHNEN, HALT_BLEIBT);
    pruefe(ZUSTAND_BEREIT, EREIGNIS_STOPP, ZUSTAND_BEREIT, AKTION_OK_MELDEN, HALT_BLEIBT);
}

static void test_fahrt() {
    pruefe(ZUSTAND_FAHRT, EREIGNIS_ZIEL, ZUSTAND_BEREIT, AKTION_KEINE, HALT_ZIEL);
    pruefe(ZUSTAND_FAHRT, EREIGNIS_STOPP, ZUSTAND_BEREIT, AKTION_ANHALTEN, HALT_STOPP); // [ANF-FW-06]
    pruefe(ZUSTAND_FAHRT, EREIGNIS_FUNKSTILLE, ZUSTAND_BEREIT, AKTION_ANHALTEN,
           HALT_FUNKSTILLE); // [ANF-FW-07]
    pruefe(ZUSTAND_FAHRT, EREIGNIS_FAHRBEFEHL, ZUSTAND_FAHRT, AKTION_ABLEHNEN, HALT_BLEIBT);
    pruefe(ZUSTAND_FAHRT, EREIGNIS_FREIGABE, ZUSTAND_FAHRT, AKTION_ABLEHNEN, HALT_BLEIBT);
    pruefe(ZUSTAND_FAHRT, EREIGNIS_SPERREN, ZUSTAND_GESPERRT, AKTION_AUSGAENGE_AUS, HALT_SPERREN);
    pruefe(ZUSTAND_FAHRT, EREIGNIS_PCA_FEHLER, ZUSTAND_GESPERRT, AKTION_AUSGAENGE_AUS, HALT_PCA);
}

static void test_zustand_und_hilfe_in_jedem_zustand() {
    for (uint8_t index = 0; index < ZUSTAND_ANZAHL; index++) {
        const Zustand zustand = (Zustand)index;
        pruefe(zustand, EREIGNIS_ZUSTAND, zustand, AKTION_ZUSTAND_MELDEN, HALT_BLEIBT); // [ANF-FW-11]
        pruefe(zustand, EREIGNIS_HILFE, zustand, AKTION_HILFE_MELDEN, HALT_BLEIBT);
    }
}

static void test_stopp_und_sperren_gehen_immer() {
    // [ANF-FW-12]: In keinem Zustand wird STOPP oder SPERREN abgelehnt
    for (uint8_t index = 0; index < ZUSTAND_ANZAHL; index++) {
        const Zustand zustand = (Zustand)index;
        TEST_ASSERT_NOT_EQUAL(AKTION_ABLEHNEN, zustandEntscheide(zustand, EREIGNIS_STOPP).aktion);
        const Entscheidung sperren = zustandEntscheide(zustand, EREIGNIS_SPERREN);
        TEST_ASSERT_EQUAL(ZUSTAND_GESPERRT, sperren.neu);
        TEST_ASSERT_EQUAL(AKTION_AUSGAENGE_AUS, sperren.aktion);
    }
}

static void test_unbekannter_index_fuehrt_in_gesperrt() {
    const Entscheidung entscheidung = zustandEntscheide(ZUSTAND_ANZAHL, EREIGNIS_STOPP);
    TEST_ASSERT_EQUAL(ZUSTAND_GESPERRT, entscheidung.neu); // [C20, C26]
    TEST_ASSERT_EQUAL(AKTION_AUSGAENGE_AUS, entscheidung.aktion);
}

static void test_reihenfolge_f13() {
    const Eingaenge alle = {true, true, EREIGNIS_STOPP, true, true};
    Ereignis liste[PLAETZE] = {};
    TEST_ASSERT_EQUAL_UINT8(4, zustandReihenfolge(alle, liste, PLAETZE));
    TEST_ASSERT_EQUAL(EREIGNIS_PCA_FEHLER, liste[0]);
    TEST_ASSERT_EQUAL(EREIGNIS_STOPP, liste[1]);
    TEST_ASSERT_EQUAL(EREIGNIS_FUNKSTILLE, liste[2]);
    TEST_ASSERT_EQUAL(EREIGNIS_ZIEL, liste[3]);

    const Eingaenge zwei = {true, false, EREIGNIS_STOPP, false, true};
    TEST_ASSERT_EQUAL_UINT8(2, zustandReihenfolge(zwei, liste, PLAETZE)); // Beispiel im Kopf
    TEST_ASSERT_EQUAL(EREIGNIS_PCA_FEHLER, liste[0]);
    TEST_ASSERT_EQUAL(EREIGNIS_ZIEL, liste[1]);

    const Eingaenge keins = {false, false, EREIGNIS_STOPP, false, false};
    TEST_ASSERT_EQUAL_UINT8(0, zustandReihenfolge(keins, liste, PLAETZE));

    TEST_ASSERT_EQUAL_UINT8(1, zustandReihenfolge(alle, liste, 1)); // nie über den Platz
    TEST_ASSERT_EQUAL(EREIGNIS_PCA_FEHLER, liste[0]);
}

static void test_durchlauf_pca_fehler_vor_stopp_und_ziel() {
    // In Fahrt fallen PCA-Fehler, STOPP und Ziel zusammen: Der PCA-Fehler gewinnt,
    // STOPP bekommt trotzdem seine Antwort "OK" (ANF-FW-01), das Ziel ändert nichts mehr.
    const Eingaenge eingaenge = {true, true, EREIGNIS_STOPP, false, true};
    Haltegrund halt = HALT_KEINER;
    Aktion aktionen[PLAETZE] = {};
    const Zustand danach = durchlauf(ZUSTAND_FAHRT, eingaenge, &halt, aktionen);
    TEST_ASSERT_EQUAL(ZUSTAND_GESPERRT, danach);
    TEST_ASSERT_EQUAL(HALT_PCA, halt);
    TEST_ASSERT_EQUAL(AKTION_AUSGAENGE_AUS, aktionen[0]);
    TEST_ASSERT_EQUAL(AKTION_OK_MELDEN, aktionen[1]);
    TEST_ASSERT_EQUAL(AKTION_KEINE, aktionen[2]);
}

static void test_durchlauf_stopp_vor_ziel() {
    const Eingaenge eingaenge = {false, true, EREIGNIS_STOPP, false, true};
    Haltegrund halt = HALT_KEINER;
    Aktion aktionen[PLAETZE] = {};
    TEST_ASSERT_EQUAL(ZUSTAND_BEREIT, durchlauf(ZUSTAND_FAHRT, eingaenge, &halt, aktionen));
    TEST_ASSERT_EQUAL(HALT_STOPP, halt); // nicht ZIEL
}

static void test_durchlauf_funkstille_vor_ziel() {
    const Eingaenge eingaenge = {false, false, EREIGNIS_STOPP, true, true};
    Haltegrund halt = HALT_KEINER;
    Aktion aktionen[PLAETZE] = {};
    TEST_ASSERT_EQUAL(ZUSTAND_BEREIT, durchlauf(ZUSTAND_FAHRT, eingaenge, &halt, aktionen));
    TEST_ASSERT_EQUAL(HALT_FUNKSTILLE, halt);
}

static void test_namen() {
    TEST_ASSERT_EQUAL_STRING("FAHRT", zustandName(ZUSTAND_FAHRT));
    TEST_ASSERT_EQUAL_STRING("GESPERRT", zustandName(ZUSTAND_GESPERRT));
    TEST_ASSERT_EQUAL_STRING("FUNKSTILLE", zustandHaltName(HALT_FUNKSTILLE));
    TEST_ASSERT_EQUAL_STRING("KEINER", zustandHaltName(HALT_KEINER));
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_gesperrt);
    RUN_TEST(test_bereit);
    RUN_TEST(test_fahrt);
    RUN_TEST(test_zustand_und_hilfe_in_jedem_zustand);
    RUN_TEST(test_stopp_und_sperren_gehen_immer);
    RUN_TEST(test_unbekannter_index_fuehrt_in_gesperrt);
    RUN_TEST(test_reihenfolge_f13);
    RUN_TEST(test_durchlauf_pca_fehler_vor_stopp_und_ziel);
    RUN_TEST(test_durchlauf_stopp_vor_ziel);
    RUN_TEST(test_durchlauf_funkstille_vor_ziel);
    RUN_TEST(test_namen);
    return UNITY_END();
}
