// Test-Firmware HZA-12 (Grundplatine v3.0 mit Universal-Front, Triac) – Inbetriebnahme ohne KNX.
// Kanaltaster schalten die Ausgänge, die Lichtpunkte zeigen den Zustand, der Summenstrom wird gemessen
// und über USB (serielle Schnittstelle) ausgegeben. Der Wächter der Basis wird laufend bedient.
#include <stdio.h>
#include <math.h>
#include "pico/stdlib.h"
#include "hardware/spi.h"
#include "hardware/i2c.h"
#include "hardware/adc.h"
#include "hardware/pio.h"
#include "hardware/clocks.h"
#include "ws2812.pio.h"

// ---- Anschlüsse des RP2040 (common/controllerfront, Abschnitt 4)
#define PIN_MISO 4
#define PIN_CS_ADC 5
#define PIN_SCK 6
#define PIN_MOSI 7
#define PIN_LED_DATA 8
#define PIN_PROG_LED 9
#define PIN_PROG_BTN 10
#define PIN_IN_CLK 11
#define PIN_IN_LOAD 12
#define PIN_IN_DATA 13
#define PIN_IRQ 22          // Rückmeldung /OE der Basis: 0 = Ausgänge freigegeben (Universal-Front: GPIO 22)
#define PIN_LATCH 15
#define PIN_SDA 16
#define PIN_SCL 17

#define N_CH 12
#define N_LED 14            // 0 NETZ, 1 HAND, 2..13 Kanal 1..12
#define HELL 24             // Helligkeit der Lichtpunkte (0..255) – niedrig halten, die Front hängt am Bus

// Strommessung: Messwiderstand 50 mOhm, Verstärkung 19,6 (fein) und 5 (grob), 12 Bit gegen 5 V
// Grundplatine v4.0: Stromwandler 1000:1, Bürde 200 Ohm; fein x48 (9,6 V/A), grob 0,2 V/A; MCP3202 gegen 3,3 V
#define MA_FEIN (3300.0f / 4096.0f / 9.6f)
#define MA_GROB (3300.0f / 4096.0f / 0.2f)
#define I_MAX_EFF_MA 1800.0f
#define I_MAX_SPITZE_MA 6000.0f

static uint16_t kanaele;        // Bit 0 = Kanal 1
static uint16_t stoerung;       // Kanäle, die wegen Überstrom abgeschaltet wurden
static bool waechter_test;      // true = keine LATCH-Impulse (Wächter muss abschalten)
static float i_eff_ma, i_spitze_ma;
static int mittel_fein, mittel_grob;
static bool grob_bereich;

// ---------------------------------------------------------------- Lichtpunkte
static PIO pio = pio0;
static uint32_t led[N_LED];     // 0x00RRGGBB

static void led_init(void) {
    uint off = pio_add_program(pio, &ws2812_program);
    pio_gpio_init(pio, PIN_LED_DATA);
    pio_sm_set_consecutive_pindirs(pio, 0, PIN_LED_DATA, 1, true);
    pio_sm_config c = ws2812_program_get_default_config(off);
    sm_config_set_sideset_pins(&c, PIN_LED_DATA);
    sm_config_set_out_shift(&c, false, true, 24);
    sm_config_set_fifo_join(&c, PIO_FIFO_JOIN_TX);
    sm_config_set_clkdiv(&c, (float)clock_get_hz(clk_sys) / (800000.0f * 10));
    pio_sm_init(pio, 0, off, &c);
    pio_sm_set_enabled(pio, 0, true);
}

static void led_zeigen(void) {
    for (int i = 0; i < N_LED; i++) {
        uint32_t c = led[i];
        uint32_t grb = ((c >> 8) & 0xff) << 16 | ((c >> 16) & 0xff) << 8 | (c & 0xff);
        pio_sm_put_blocking(pio, 0, grb << 8);
    }
}

static uint32_t farbe(uint8_t r, uint8_t g, uint8_t b) { return (uint32_t)r << 16 | (uint32_t)g << 8 | b; }

// ---------------------------------------------------------------- Taster (2 x 74HC165)
// Rückgabe: Bit 0 = HAND, Bit 1..12 = Kanal 1..12, 1 = gedrückt
static uint16_t taster_lesen(void) {
    gpio_put(PIN_IN_LOAD, 0); sleep_us(2); gpio_put(PIN_IN_LOAD, 1); sleep_us(2);
    uint16_t v = 0;
    for (int i = 0; i < 16; i++) {
        v = (uint16_t)(v << 1) | (gpio_get(PIN_IN_DATA) ? 1 : 0);
        gpio_put(PIN_IN_CLK, 1); sleep_us(2); gpio_put(PIN_IN_CLK, 0); sleep_us(2);
    }
    // erste 8 Bit: Baustein U7 Eingänge H..A = Kanal 7..1, HAND; danach U8: frei, frei, frei, Kanal 12..8
    uint16_t in = (uint16_t)((v >> 8) | ((v & 0x1f) << 8));
    return (uint16_t)(~in) & 0x1fff;
}

// ---------------------------------------------------------------- Basis: Ausgaberegister und Messwandler
static void basis_schreiben(void) {
    uint8_t w[2] = { (uint8_t)(kanaele >> 8), (uint8_t)kanaele };   // Bit n = Ausgang n des TLC5925 = Kanal n+1
    spi_write_blocking(spi0, w, 2);
    if (!waechter_test) {                                              // Übernahme; fallende Flanke bedient den Wächter
        gpio_put(PIN_LATCH, 1); sleep_us(3); gpio_put(PIN_LATCH, 0);
    }
}

static int adc_lesen(int kanal) {                                      // MCP3202, 12 Bit
    uint8_t tx[3] = { 0x01, (uint8_t)(0xA0 | (kanal << 6)), 0 }, rx[3];
    gpio_put(PIN_CS_ADC, 0);
    spi_write_read_blocking(spi0, tx, rx, 3);
    gpio_put(PIN_CS_ADC, 1);
    return ((rx[1] & 0x0f) << 8) | rx[2];
}

// Messfenster 200 ms (10 Netzperioden bei 50 Hz, 12 bei 60 Hz): Mittelwert = Nullpunkt, Streuung = Effektivwert
static struct { int64_t s, q; int n, min, max; } mf, mg;

static void messen(void) {
    static int z;
    int a = adc_lesen(0);
    mf.s += a; mf.q += (int64_t)a * a; mf.n++;
    if (a < mf.min) mf.min = a;
    if (a > mf.max) mf.max = a;
    if ((++z & 1) == 0) {
        int b = adc_lesen(1);
        mg.s += b; mg.q += (int64_t)b * b; mg.n++;
        if (b < mg.min) mg.min = b;
        if (b > mg.max) mg.max = b;
    }
}

static void fenster_auswerten(void) {
    if (mf.n < 10 || mg.n < 10) return;
    float m1 = (float)mf.s / mf.n, m2 = (float)mg.s / mg.n;
    float e1 = sqrtf(fmaxf(0, (float)mf.q / mf.n - m1 * m1)), e2 = sqrtf(fmaxf(0, (float)mg.q / mg.n - m2 * m2));
    mittel_fein = (int)m1; mittel_grob = (int)m2;
    grob_bereich = mf.min < 60 || mf.max > 4035;                     // feiner Bereich am Anschlag
    i_eff_ma = grob_bereich ? e2 * MA_GROB : e1 * MA_FEIN;
    float sp = fmaxf(mg.max - m2, m2 - mg.min) * MA_GROB;
    i_spitze_ma = grob_bereich ? sp : fmaxf(mf.max - m1, m1 - mf.min) * MA_FEIN;
    mf.s = mf.q = mf.n = 0; mf.min = 4095; mf.max = 0;
    mg.s = mg.q = mg.n = 0; mg.min = 4095; mg.max = 0;
    if (kanaele && (i_eff_ma > I_MAX_EFF_MA || i_spitze_ma > I_MAX_SPITZE_MA)) {
        stoerung |= kanaele; kanaele = 0; basis_schreiben();
        printf("UEBERSTROM: %.0f mA eff, %.0f mA Spitze -> alle Kanaele aus\n", i_eff_ma, i_spitze_ma);
    }
}

// ---------------------------------------------------------------- 1-Wire über DS2484 (ein Fühler DS18B20)
#define DS 0x18
static bool ds_warten(uint8_t *st) {
    for (int i = 0; i < 50; i++) {
        if (i2c_read_timeout_us(i2c0, DS, st, 1, false, 5000) != 1) return false;
        if (!(*st & 1)) return true;
        sleep_us(200);
    }
    return false;
}
static bool ds_cmd(const uint8_t *b, int n) { return i2c_write_timeout_us(i2c0, DS, b, n, false, 5000) == n; }
static bool ow_reset(void) { uint8_t c = 0xB4, st; return ds_cmd(&c, 1) && ds_warten(&st) && (st & 2); }
static bool ow_write(uint8_t v) { uint8_t c[2] = { 0xA5, v }, st; return ds_cmd(c, 2) && ds_warten(&st); }
static bool ow_read(uint8_t *v) {
    uint8_t c = 0x96, st, p[2] = { 0xE1, 0xE1 };
    if (!ds_cmd(&c, 1) || !ds_warten(&st) || !ds_cmd(p, 2)) return false;
    bool ok = i2c_read_timeout_us(i2c0, DS, v, 1, false, 5000) == 1;
    uint8_t s[2] = { 0xE1, 0xF0 }; ds_cmd(s, 2);
    return ok;
}

static void lauf(uint32_t ms);

static void fuehler_lesen(void) {
    uint8_t r = 0xF0;
    if (!ds_cmd(&r, 1)) { printf("1-Wire: DS2484 antwortet nicht\n"); return; }
    sleep_ms(2);
    if (!ow_reset()) { printf("1-Wire: kein Fuehler gefunden\n"); return; }
    ow_write(0xCC); ow_write(0x44);
    lauf(800);
    if (!ow_reset()) { printf("1-Wire: Fuehler antwortet nicht mehr\n"); return; }
    ow_write(0xCC); ow_write(0xBE);
    uint8_t lo = 0, hi = 0;
    if (ow_read(&lo) && ow_read(&hi)) printf("1-Wire: %.2f Grad C (gilt nur bei genau einem Fuehler)\n", (int16_t)(hi << 8 | lo) / 16.0f);
    else printf("1-Wire: Lesefehler\n");
}

// ---------------------------------------------------------------- Anzeige und Ausgabe
static float mess_v(int kanal, float teiler) { adc_select_input(kanal); return adc_read() * 3.3f / 4096.0f * teiler; }

// Basis bereit: Wächter gibt frei UND der Messwandler antwortet (Ruhelage um 2048; ohne Basis 4095, defekt 0).
// Grundplatine v4.0: Die Basis hängt am Bus, der Wandler antwortet auch ohne Antriebsspannung.
static bool basis_bereit(void) { return !gpio_get(PIN_IRQ) && mittel_grob > 1500 && mittel_grob < 2600; }

static void anzeige(bool blink) {
    bool basis_ok = basis_bereit();
    led[0] = basis_ok ? farbe(0, HELL, 0) : farbe(HELL, 0, 0);          // NETZ: gruen = Basis freigegeben
    led[1] = farbe(HELL, HELL / 2, 0);                                  // HAND: Test-Firmware ist immer Handbetrieb
    for (int k = 0; k < N_CH; k++) {
        if (stoerung >> k & 1) led[2 + k] = blink ? farbe(HELL, 0, 0) : 0;
        else led[2 + k] = (kanaele >> k & 1) ? farbe(0, HELL, 0) : 0;
    }
    led_zeigen();
    gpio_put(PIN_PROG_LED, waechter_test);
}

static void status(void) {
    printf("Kanaele %03x  I=%7.1f mA eff (%s, Spitze %.0f mA)  Null fein/grob %d/%d  Basis %s  Bus %.1f V  5V %.2f V  Kennung %.2f V\n",
           kanaele, i_eff_ma, grob_bereich ? "grob" : "fein", i_spitze_ma, mittel_fein, mittel_grob,
           basis_bereit() ? "frei" : (gpio_get(PIN_IRQ) ? "GESPERRT" : "Wandler antwortet nicht"), mess_v(0, 11.0f), mess_v(1, 2.0f), mess_v(2, 1.0f));
}

static void hilfe(void) {
    printf("\nHZA-12 Test-Firmware (Grundplatine v3.0, Universal-Front)\n"
           " 1-9, a, b, c  Kanal 1-12 umschalten      0  alle aus\n"
           " t  Selbsttest: jeder Kanal 3 s ein, Strom wird angezeigt\n"
           " w  Waechter-Test: 3 s keine Impulse -> Basis muss sperren (NETZ rot)\n"
           " o  1-Wire-Fuehler lesen                  ?  diese Hilfe\n"
           "Taster: Kanal = umschalten, HAND = alle aus und Stoerung loeschen, PROG = Selbsttest\n\n");
}

// ---------------------------------------------------------------- Ablauf
static uint16_t taster_alt;
static bool will_selbsttest;

static void schritt_10ms(void) {
    static int n;
    uint16_t t = taster_lesen(), neu = t & ~taster_alt;
    taster_alt = t;
    if (neu & 1) { kanaele = 0; stoerung = 0; }
    for (int k = 0; k < N_CH; k++)
        if (neu >> (k + 1) & 1) { stoerung &= ~(1u << k); kanaele ^= 1u << k; }
    static bool prog_alt;
    bool prog = !gpio_get(PIN_PROG_BTN);
    if (prog && !prog_alt) will_selbsttest = true;
    prog_alt = prog;
    basis_schreiben();
    n++;
    if (n % 5 == 0) anzeige((n / 25) & 1);
    if (n % 20 == 0) fenster_auswerten();
    if (n % 100 == 0) status();
}

// läuft ms Millisekunden lang weiter (Messen alle 0,5 ms, Basis und Taster alle 10 ms)
static void lauf(uint32_t ms) {
    static absolute_time_t t_mess, t_zyklus;
    absolute_time_t ende = make_timeout_time_ms(ms);
    do {
        if (time_reached(t_mess)) { t_mess = make_timeout_time_us(500); messen(); }
        if (time_reached(t_zyklus)) { t_zyklus = make_timeout_time_ms(10); schritt_10ms(); }
    } while (!time_reached(ende));
}

static void selbsttest(void) {
    printf("Selbsttest: Ruhestrom %.1f mA\n", i_eff_ma);
    for (int k = 0; k < N_CH && !stoerung; k++) {
        kanaele = 1u << k;
        lauf(3000);
        printf("  Kanal %2d: %7.1f mA\n", k + 1, i_eff_ma);
        kanaele = 0;
        lauf(600);
    }
    printf("Selbsttest fertig\n");
}

int main(void) {
    stdio_init_all();
    gpio_init(PIN_LATCH); gpio_put(PIN_LATCH, 0); gpio_set_dir(PIN_LATCH, GPIO_OUT);
    gpio_init(PIN_CS_ADC); gpio_put(PIN_CS_ADC, 1); gpio_set_dir(PIN_CS_ADC, GPIO_OUT);
    gpio_init(PIN_IRQ); gpio_pull_up(PIN_IRQ);
    gpio_init(PIN_PROG_LED); gpio_set_dir(PIN_PROG_LED, GPIO_OUT);
    gpio_init(PIN_PROG_BTN); gpio_pull_up(PIN_PROG_BTN);
    gpio_init(PIN_IN_CLK); gpio_put(PIN_IN_CLK, 0); gpio_set_dir(PIN_IN_CLK, GPIO_OUT);
    gpio_init(PIN_IN_LOAD); gpio_put(PIN_IN_LOAD, 1); gpio_set_dir(PIN_IN_LOAD, GPIO_OUT);
    gpio_init(PIN_IN_DATA);
    spi_init(spi0, 500 * 1000);                                        // Modus 0, 8 Bit, höchstwertiges Bit zuerst
    gpio_set_function(PIN_MISO, GPIO_FUNC_SPI); gpio_set_function(PIN_SCK, GPIO_FUNC_SPI);
    gpio_set_function(PIN_MOSI, GPIO_FUNC_SPI);
    gpio_pull_up(PIN_MISO);
    i2c_init(i2c0, 100 * 1000);
    gpio_set_function(PIN_SDA, GPIO_FUNC_I2C); gpio_set_function(PIN_SCL, GPIO_FUNC_I2C);
    gpio_pull_up(PIN_SDA); gpio_pull_up(PIN_SCL);
    adc_init(); adc_gpio_init(26); adc_gpio_init(27); adc_gpio_init(28);
    led_init();
    mf.min = mg.min = 4095;
    taster_alt = 0x1fff;                                               // beim Einschalten gedrückte Taster zählen nicht
    hilfe();
    for (;;) {
        lauf(10);
        int c = getchar_timeout_us(0);
        if (c >= '1' && c <= '9') { kanaele ^= 1u << (c - '1'); stoerung &= ~(1u << (c - '1')); }
        else if (c >= 'a' && c <= 'c') { kanaele ^= 1u << (c - 'a' + 9); stoerung &= ~(1u << (c - 'a' + 9)); }
        else if (c == '0') { kanaele = 0; stoerung = 0; }
        else if (c == '?' || c == 'h') hilfe();
        else if (c == 'o') fuehler_lesen();
        else if (c == 't') will_selbsttest = true;
        else if (c == 'w') {
            printf("Waechter-Test: 3 s ohne Impulse ...\n");
            waechter_test = true; lauf(3000); waechter_test = false;
            printf("... Impulse laufen wieder\n");
        }
        if (will_selbsttest) { will_selbsttest = false; selbsttest(); }
    }
}
