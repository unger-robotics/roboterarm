// Komponententest pwm (C2, C37), ohne Hardware: pio test -e native -f test_pwm
// KI-Nutzung: Claude Opus 5.5 · Version: 2026-12-03
// Erwartungswerte [gerechnet, Aufgabe 1 und 2] und [gemessen 2026-12-03, Messung 2]
#include <pwm.h>
#include <unity.h>

static constexpr float GENAU_US = 0.05f; // [gewählt] eine Nachkommastelle wie im Monitor

void setUp() {}
void tearDown() {}

static void test_zaehlwerte_aus_etappe_0() {
    uint16_t zaehlwert = 0;
    TEST_ASSERT_TRUE(pwmZaehlwert(1400.0f, &zaehlwert));
    TEST_ASSERT_EQUAL_UINT16(287, zaehlwert); // [gerechnet, Messung 3]
    TEST_ASSERT_TRUE(pwmZaehlwert(1500.0f, &zaehlwert));
    TEST_ASSERT_EQUAL_UINT16(308, zaehlwert); // [gerechnet, Aufgabe 2]
    TEST_ASSERT_TRUE(pwmZaehlwert(1600.0f, &zaehlwert));
    TEST_ASSERT_EQUAL_UINT16(328, zaehlwert); // [gerechnet, Messung 3]
}

static void test_ausserhalb_der_periode() {
    uint16_t zaehlwert = 99;
    TEST_ASSERT_FALSE(pwmZaehlwert(25000.0f, &zaehlwert)); // länger als die Periode
    TEST_ASSERT_FALSE(pwmZaehlwert(-1.0f, &zaehlwert));
    TEST_ASSERT_EQUAL_UINT16(99, zaehlwert); // unverändert [C18]
}

static void test_puls_am_stift() {
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 1501.4f, pwmPuls(308)); // [gerechnet, Aufgabe 2]
    TEST_ASSERT_FLOAT_WITHIN(GENAU_US, 4.87f, pwmPuls(1));
}

static void test_vorteiler() {
    TEST_ASSERT_EQUAL_UINT8(125, pwmVorteiler()); // [gemessen 2026-12-03, Messung 2]
}

int main() {
    UNITY_BEGIN();
    RUN_TEST(test_zaehlwerte_aus_etappe_0);
    RUN_TEST(test_ausserhalb_der_periode);
    RUN_TEST(test_puls_am_stift);
    RUN_TEST(test_vorteiler);
    return UNITY_END();
}
