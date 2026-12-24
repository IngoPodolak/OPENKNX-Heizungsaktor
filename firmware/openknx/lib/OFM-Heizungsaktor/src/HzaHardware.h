#pragma once
// Treiber für die Hardware des HZA-12: Grundplatine (Triac-Ausgänge, Wächter, Summenstrommessung)
// und Controllerfront (Lichtpunkte, Taster). Siehe firmware/README.md, "Regeln für die Basis".
#include <Arduino.h>
#include "BasisKennung.h" // common/firmware: Kennung der Grundplatine (X1.14)

#define HZA_CHANNELS 12
#define HZA_LEDS 14 // 0 NETZ, 1 HAND, 2..13 Kanal 1..12

// Anschlüsse des RP2040 auf der Controllerfront
#define HZA_PIN_MISO 4
#define HZA_PIN_CS_ADC 5
#define HZA_PIN_SCK 6
#define HZA_PIN_MOSI 7
#define HZA_PIN_LED_DATA 8
#define HZA_PIN_IN_CLK 11
#define HZA_PIN_IN_LOAD 12
#define HZA_PIN_IN_DATA 13
#define HZA_PIN_IRQ 22 // Rückmeldung /OE der Basis: low = Ausgänge freigegeben, high = Wächter hat gesperrt.
                       // Base::enabled() prüft zusätzlich, ob der Messwandler antwortet (ohne gesteckte Basis liest die Front 4095).
#define HZA_PIN_LATCH 15
#define HZA_PIN_BASE_ID 28

// Grenzen der Strommessung und des Überstromschutzes
#define HZA_PEAK_LIMIT_MA 6000  // Spitzenwert im groben Bereich -> sofort alle Kanäle aus (Messbereich ±8,2 A)
#define HZA_RMS_LIMIT_MA 1800   // Effektivwert über ein Messfenster (Feinsicherung 2 A flink)
#define HZA_WINDOW_MS 200       // Messfenster: 10 Netzperioden bei 50 Hz, 12 bei 60 Hz

namespace Hza
{
    struct Measurement
    {
        uint32_t endMillis; // Ende des Messfensters
        float rmsFine;      // mA, feiner Bereich (bis etwa 1,7 A effektiv), enthält das Rauschen
        float rmsCoarse;    // mA, grober Bereich
        float peak;         // mA, größter Betrag im Fenster
        bool fineClipped;   // feiner Bereich war am Anschlag
        uint16_t zeroFine;  // Nullpunkt (Rohwert, Soll etwa 2048)
        uint16_t zeroCoarse;
    };

    class Base
    {
      public:
        void begin();
        // Bit 0 = Kanal 1 ... Bit 11 = Kanal 12; ein gesetztes Bit zündet den Triac dauernd
        void outputs(uint16_t word);
        uint16_t outputs();
        // muss aus der Hauptschleife regelmäßig aufgerufen werden; bleibt der Aufruf länger als 2 s aus,
        // werden keine Wächter-Impulse mehr gesendet und die Basis schaltet nach ca. 0,5 s alles ab
        void keepAlive();
        // true = Basis hat Netzspannung und der Wächter gibt die Ausgänge frei
        bool enabled();
        bool takeMeasurement(Measurement &m);
        // true = der Spitzenwertschutz hat ausgelöst; alle Ausgänge sind bereits aus
        bool takeTrip(uint16_t &wordAtTrip);
        float baseIdVolt();
        // Kennung der Grundplatine. Bis zur Freigabe laufen weder SPI noch Zeitgeber: kein Schieben, kein LATCH-Impuls,
        // der Wächter der Basis hält alle Triacs aus. Passt die Kennung nicht, bleibt es dabei (keepAlive prüft weiter).
        bool released();
        const BasisKennung::Pruefung &kennung();

      private:
        void checkBaseId();
        void start();
    };

    class Front
    {
      public:
        void begin();
        void led(uint8_t index, uint8_t r, uint8_t g, uint8_t b);
        void show();
        void dark(); // alle Lichtpunkte sofort aus (Busausfall)
        // Bit 0 = HAND, Bit 1..12 = Kanal 1..12; 1 = gedrückt
        uint16_t buttons();

      private:
        uint32_t _led[HZA_LEDS] = {};
        uint32_t _shown[HZA_LEDS] = {};
        bool _dirty = true;
        int _sm = -1;
    };
} // namespace Hza
