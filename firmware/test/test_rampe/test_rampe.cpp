// Komponententest rampe (C2, C37, C39), ohne Hardware: pio test -e native -f test_rampe
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
// Erwartungswerte [gerechnet] aus dem Schreibtischtest in rampe.cpp
#include <rampe.h>
#include <unity.h>

static constexpr float GENAU = 0.0001f; // [gewählt] Rundungsrest von float

void setUp() {}
void tearDown() {}

static void test_schreibtischtest_aufwaerts() {
    const Rampe rampe = {0.0f, 5.0f, 20.0f, 0};
    float wert = -1.0f;
    TEST_ASSERT_FALSE(rampeWert(rampe, 0, &wert));
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 0.0f, wert);
    TEST_ASSERT_FALSE(rampeWert(rampe, 100, &wert));
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 2.0f, wert);
    TEST_ASSERT_FALSE(rampeWert(rampe, 200, &wert));
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 4.0f, wert);
    TEST_ASSERT_TRUE(rampeWert(rampe, 300, &wert)); // gerechnet 6, gekappt auf das Ziel
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 5.0f, wert);
}

static void test_abwaerts() {
    const Rampe rampe = {1600.0f, 1400.0f, 100.0f, 1000};
    float wert = 0.0f;
    TEST_ASSERT_FALSE(rampeWert(rampe, 1500, &wert)); // 0,5 s * 100 µs/s = 50 µs
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 1550.0f, wert);
    TEST_ASSERT_TRUE(rampeWert(rampe, 3000, &wert)); // 2 s reichen genau für 200 µs
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 1400.0f, wert);
}

static void test_schon_am_ziel() {
    const Rampe rampe = {1500.0f, 1500.0f, 50.0f, 7};
    float wert = 0.0f;
    TEST_ASSERT_TRUE(rampeWert(rampe, 7, &wert));
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 1500.0f, wert);
}

static void test_ueberlauf_von_millis() {
    // Start 100 ms vor dem Überlauf von uint32_t, jetzt 100 ms danach: 200 ms vergangen
    const uint32_t kurz_vor_ueberlauf_ms = 0xFFFFFFFFu - 99u;
    const Rampe rampe = {0.0f, 100.0f, 100.0f, kurz_vor_ueberlauf_ms};
    float wert = 0.0f;
    TEST_ASSERT_FALSE(rampeWert(rampe, 100u, &wert));
    TEST_ASSERT_FLOAT_WITHIN(GENAU, 20.0f, wert);
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_schreibtischtest_aufwaerts);
    RUN_TEST(test_abwaerts);
    RUN_TEST(test_schon_am_ziel);
    RUN_TEST(test_ueberlauf_von_millis);
    return UNITY_END();
}
