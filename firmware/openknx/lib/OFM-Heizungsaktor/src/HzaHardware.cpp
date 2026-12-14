#include "HzaHardware.h"
#include "HzaWs2812.pio.h"
#include "hardware/clocks.h"
#include "hardware/gpio.h"
#include "hardware/pio.h"
#include "hardware/spi.h"
#include "hardware/sync.h"
#include "pico/time.h"
#include <math.h>

// Messwiderstand 50 mOhm, Verstärkung 19,6 (fein) und 5 (grob), 12 Bit gegen 5 V
#define MA_FINE (5000.0f / 4096.0f / 0.98f)
#define MA_COARSE (5000.0f / 4096.0f / 0.25f)
#define TICKS_PER_WINDOW HZA_WINDOW_MS
#define ALIVE_TIMEOUT_MS 2000
#define PEAK_LIMIT_COUNTS ((int32_t)(HZA_PEAK_LIMIT_MA / MA_COARSE)) // Rohwert-Abstand vom Nullpunkt

namespace
{
    struct Sum
    {
        uint32_t s;
        uint64_t q;
        uint16_t n, min, max;
    };

    volatile uint16_t outWord = 0;
    volatile uint32_t aliveMs = 0;
    volatile bool running = false;

    Sum fine, coarse;
    uint16_t tick = 0;
    uint8_t latchDiv = 0;
    uint16_t zeroCoarse = 2048;
    uint8_t peakCount = 0;

    // Lebenszeichen des Messwandlers. Ist die Basis ohne Netzspannung, hält der Isolator (ISO7762F) seine Ausgänge
    // zur Front auf low: die Rückmeldung meldet dann fälschlich "freigegeben" und der Wandler liefert genau 0.
    // Steckt keine Basis, liest die Front 4095. Der Verstärker selbst erreicht beide Endwerte nie (Ruhelage etwa 2048).
    volatile bool adcAlive = false;
    uint8_t railCount = 0, liveCount = 0;
    inline bool atRail(uint16_t a) { return a < 4 || a > 4091; }

    // Übergabe an die Hauptschleife
    volatile bool snapReady = false;
    Sum snapFine, snapCoarse;
    uint32_t snapEnd = 0;
    volatile bool tripped = false;
    volatile uint16_t tripWord = 0;

    repeating_timer_t timer;

    inline void sumReset(Sum &m)
    {
        m.s = 0;
        m.q = 0;
        m.n = 0;
        m.min = 4095;
        m.max = 0;
    }

    inline void sumAdd(Sum &m, uint16_t a)
    {
        m.s += a;
        m.q += (uint32_t)a * a;
        m.n++;
        if (a < m.min) m.min = a;
        if (a > m.max) m.max = a;
    }

    // MCP3202, 12 Bit. Die Abfrage läuft auch durch das Schieberegister des TLC5925,
    // deshalb wird vor jedem LATCH-Impuls das Ausgangswort neu geschoben.
    inline uint16_t __not_in_flash_func(adcRead)(uint8_t channel)
    {
        uint8_t tx[3] = {0x01, (uint8_t)(0xA0 | (channel << 6)), 0}, rx[3];
        gpio_put(HZA_PIN_CS_ADC, 0);
        spi_write_read_blocking(spi0, tx, rx, 3);
        gpio_put(HZA_PIN_CS_ADC, 1);
        return (uint16_t)(((rx[1] & 0x0f) << 8) | rx[2]);
    }

    inline void __not_in_flash_func(writeOutputs)(uint16_t word, bool latch)
    {
        uint8_t w[2] = {(uint8_t)(word >> 8), (uint8_t)word}; // Bit n = Ausgang n des TLC5925 = Kanal n+1
        spi_write_blocking(spi0, w, 2);
        if (latch)
        {
            // LATCH ruht auf low; die fallende Flanke bedient den Wächter
            gpio_put(HZA_PIN_LATCH, 1);
            busy_wait_us_32(3);
            gpio_put(HZA_PIN_LATCH, 0);
        }
    }

    // läuft jede Millisekunde
    bool __not_in_flash_func(onTick)(repeating_timer_t *)
    {
        if (!running) return true;

        sumAdd(fine, adcRead(0));
        if (tick & 1)
        {
            uint16_t b = adcRead(1);
            sumAdd(coarse, b);
            bool rail = atRail(b);
            if (rail)
            {
                liveCount = 0;
                if (railCount < 3 && ++railCount >= 3) adcAlive = false; // nach 6 ms: Basis ohne Spannung
            }
            else if (!adcAlive && ++liveCount >= 50) // 100 ms lang gültige Werte
            {
                adcAlive = true;
                railCount = 0;
            }
            else if (adcAlive)
                railCount = 0;
            // Spitzenwertschutz: zwei Messwerte in Folge über der Grenze (nicht, wenn der Wandler gar nicht antwortet)
            int32_t d = (int32_t)b - zeroCoarse;
            if (d < 0) d = -d;
            if (outWord && adcAlive && !rail && d > PEAK_LIMIT_COUNTS)
            {
                if (++peakCount >= 2)
                {
                    tripWord = outWord;
                    outWord = 0;
                    tripped = true;
                    peakCount = 0;
                    latchDiv = 10; // sofort ausgeben
                }
            }
            else
                peakCount = 0;
        }

        if (++latchDiv >= 10)
        {
            latchDiv = 0;
            bool alive = (to_ms_since_boot(get_absolute_time()) - aliveMs) < ALIVE_TIMEOUT_MS;
            // hängt die Hauptschleife, gibt es keine Impulse mehr: der Wächter der Basis schaltet ab
            writeOutputs(alive ? outWord : 0, alive);
        }

        if (++tick >= TICKS_PER_WINDOW)
        {
            tick = 0;
            if (coarse.n && adcAlive)
            {
                // Nullpunkt nur aus glaubhaften Werten nachführen, sonst löst der Schutz nach Netzwiederkehr falsch aus
                uint16_t z = (uint16_t)(coarse.s / coarse.n);
                if (z > 1500 && z < 2600) zeroCoarse = z;
            }
            snapFine = fine;
            snapCoarse = coarse;
            snapEnd = to_ms_since_boot(get_absolute_time());
            snapReady = true;
            sumReset(fine);
            sumReset(coarse);
        }
        return true;
    }
} // namespace

namespace Hza
{
    void Base::begin()
    {
        gpio_init(HZA_PIN_LATCH);
        gpio_put(HZA_PIN_LATCH, 0);
        gpio_set_dir(HZA_PIN_LATCH, GPIO_OUT);
        gpio_init(HZA_PIN_CS_ADC);
        gpio_put(HZA_PIN_CS_ADC, 1);
        gpio_set_dir(HZA_PIN_CS_ADC, GPIO_OUT);
        gpio_init(HZA_PIN_IRQ);
        gpio_set_dir(HZA_PIN_IRQ, GPIO_IN);
        gpio_pull_up(HZA_PIN_IRQ);

        spi_init(spi0, 500 * 1000); // Modus 0, 8 Bit, höchstwertiges Bit zuerst
        gpio_set_function(HZA_PIN_MISO, GPIO_FUNC_SPI);
        gpio_set_function(HZA_PIN_SCK, GPIO_FUNC_SPI);
        gpio_set_function(HZA_PIN_MOSI, GPIO_FUNC_SPI);

        sumReset(fine);
        sumReset(coarse);
        outWord = 0;
        aliveMs = to_ms_since_boot(get_absolute_time());
        writeOutputs(0, false); // erst das Ausgangswort, der erste Impuls kommt aus dem Zeitgeber
        running = true;
        add_repeating_timer_us(-1000, onTick, nullptr, &timer);

        analogReadResolution(12);
    }

    void Base::outputs(uint16_t word)
    {
        outWord = word & 0x0fff;
    }

    uint16_t Base::outputs()
    {
        return outWord;
    }

    void Base::keepAlive()
    {
        aliveMs = to_ms_since_boot(get_absolute_time());
    }

    bool Base::enabled()
    {
        // Rückmeldung low = Wächter gibt frei; zusätzlich muss der Messwandler antworten (siehe adcAlive)
        return adcAlive && !gpio_get(HZA_PIN_IRQ);
    }

    bool Base::takeMeasurement(Measurement &m)
    {
        if (!snapReady) return false;
        uint32_t irq = save_and_disable_interrupts();
        Sum f = snapFine, c = snapCoarse;
        uint32_t end = snapEnd;
        snapReady = false;
        restore_interrupts(irq);
        if (f.n < 10 || c.n < 10) return false;

        float mf = (float)f.s / f.n, mc = (float)c.s / c.n;
        float vf = (float)((double)f.q / f.n) - mf * mf, vc = (float)((double)c.q / c.n) - mc * mc;
        m.endMillis = end;
        m.rmsFine = sqrtf(fmaxf(0, vf)) * MA_FINE;
        m.rmsCoarse = sqrtf(fmaxf(0, vc)) * MA_COARSE;
        m.fineClipped = f.min < 60 || f.max > 4035;
        float pc = fmaxf(c.max - mc, mc - c.min) * MA_COARSE;
        float pf = fmaxf(f.max - mf, mf - f.min) * MA_FINE;
        m.peak = m.fineClipped ? pc : pf;
        m.zeroFine = (uint16_t)mf;
        m.zeroCoarse = (uint16_t)mc;
        return true;
    }

    bool Base::takeTrip(uint16_t &wordAtTrip)
    {
        if (!tripped) return false;
        uint32_t irq = save_and_disable_interrupts();
        wordAtTrip = tripWord;
        tripped = false;
        restore_interrupts(irq);
        return true;
    }

    float Base::baseIdVolt()
    {
        return analogRead(HZA_PIN_BASE_ID) * 3.3f / 4096.0f;
    }

    // ------------------------------------------------------------------ Front

    void Front::begin()
    {
        pinMode(HZA_PIN_IN_CLK, OUTPUT);
        digitalWrite(HZA_PIN_IN_CLK, LOW);
        pinMode(HZA_PIN_IN_LOAD, OUTPUT);
        digitalWrite(HZA_PIN_IN_LOAD, HIGH);
        pinMode(HZA_PIN_IN_DATA, INPUT);

        // WS2812-Kette über PIO 1 (PIO 0 bleibt für den Arduino-Kern frei)
        _sm = pio_claim_unused_sm(pio1, false);
        if (_sm < 0) return;
        uint offset = pio_add_program(pio1, &ws2812_program);
        pio_gpio_init(pio1, HZA_PIN_LED_DATA);
        pio_sm_set_consecutive_pindirs(pio1, _sm, HZA_PIN_LED_DATA, 1, true);
        pio_sm_config c = ws2812_program_get_default_config(offset);
        sm_config_set_sideset_pins(&c, HZA_PIN_LED_DATA);
        sm_config_set_out_shift(&c, false, true, 24);
        sm_config_set_fifo_join(&c, PIO_FIFO_JOIN_TX);
        sm_config_set_clkdiv(&c, (float)clock_get_hz(clk_sys) / (800000.0f * 10));
        pio_sm_init(pio1, _sm, offset, &c);
        pio_sm_set_enabled(pio1, _sm, true);
    }

    void Front::led(uint8_t index, uint8_t r, uint8_t g, uint8_t b)
    {
        if (index >= HZA_LEDS) return;
        uint32_t grb = (uint32_t)g << 16 | (uint32_t)r << 8 | b;
        if (_led[index] != grb)
        {
            _led[index] = grb;
            _dirty = true;
        }
    }

    void Front::show()
    {
        if (_sm < 0 || !_dirty) return;
        for (uint8_t i = 0; i < HZA_LEDS; i++)
        {
            pio_sm_put_blocking(pio1, _sm, _led[i] << 8);
            _shown[i] = _led[i];
        }
        _dirty = false;
    }

    void Front::dark()
    {
        for (uint8_t i = 0; i < HZA_LEDS; i++)
            _led[i] = 0;
        _dirty = true;
        show();
    }

    uint16_t Front::buttons()
    {
        digitalWrite(HZA_PIN_IN_LOAD, LOW);
        delayMicroseconds(2);
        digitalWrite(HZA_PIN_IN_LOAD, HIGH);
        delayMicroseconds(2);
        uint16_t v = 0;
        for (uint8_t i = 0; i < 16; i++)
        {
            v = (uint16_t)(v << 1) | (digitalRead(HZA_PIN_IN_DATA) ? 1 : 0);
            digitalWrite(HZA_PIN_IN_CLK, HIGH);
            delayMicroseconds(2);
            digitalWrite(HZA_PIN_IN_CLK, LOW);
            delayMicroseconds(2);
        }
        // erste 8 Bit: erster Baustein, Eingänge H..A = Kanal 7..1, HAND; danach zweiter: frei, frei, frei, Kanal 12..8
        uint16_t in = (uint16_t)((v >> 8) | ((v & 0x1f) << 8));
        return (uint16_t)(~in) & 0x1fff;
    }
} // namespace Hza
