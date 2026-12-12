#pragma once
// 1-Wire über den DS2484 (I2C, Adresse 0x18) auf der Controllerfront: bis zu 16 Temperaturfühler DS18B20.
// Der Ablauf ist in kleine Schritte zerlegt, damit die Hauptschleife nie lange blockiert.
#include <Arduino.h>

#define HZA_WIRE_MAX 16
#define HZA_PIN_SDA 16
#define HZA_PIN_SCL 17

namespace Hza
{
    class OneWire
    {
      public:
        void begin();
        void loop(uint32_t nowMs);
        bool present() { return _present; }       // DS2484 antwortet
        uint8_t count() { return _count; }        // gefundene Fühler
        const uint8_t *rom(uint8_t i) { return _rom[i]; } // 8 Byte: Familie, 6 Byte Seriennummer, Prüfsumme
        float temperature(uint8_t i) { return _temp[i]; } // NAN = kein gültiger Wert
        uint32_t age(uint8_t i, uint32_t nowMs) { return nowMs - _tempMs[i]; }
        void rescan() { _scanDue = true; }
        bool scanFinished(); // einmal true nach jeder vollständigen Suche
        // Seriennummer als 12 Hex-Zeichen (ohne Familie und Prüfsumme), höchstwertiges Byte zuerst
        void serialText(uint8_t i, char *out13);

      private:
        bool cmd(const uint8_t *data, uint8_t n);
        bool status(uint8_t &st);
        bool waitIdle(uint8_t &st);
        bool reset();
        bool writeByte(uint8_t v);
        bool readByte(uint8_t &v);
        bool select(const uint8_t *rom);
        bool searchNext();
        bool readSensor(uint8_t i);
        static uint8_t crc8(const uint8_t *data, uint8_t n);

        bool _present = false;
        uint8_t _count = 0;
        uint8_t _rom[HZA_WIRE_MAX][8] = {};
        float _temp[HZA_WIRE_MAX];
        uint32_t _tempMs[HZA_WIRE_MAX] = {};
        uint8_t _fail[HZA_WIRE_MAX] = {};

        enum State : uint8_t { IDLE, SEARCH, CONVERT, WAIT, READ } _state = IDLE;
        uint32_t _stateMs = 0;
        uint32_t _lastConvertMs = 0;
        uint32_t _lastScanMs = 0;
        bool _scanDue = true;
        bool _scanDone = false;
        uint8_t _index = 0;
        // Suche
        uint8_t _searchRom[8] = {};
        int8_t _lastDiscrepancy = -1;
        bool _lastDevice = false;
        uint8_t _found = 0;
        uint8_t _newRom[HZA_WIRE_MAX][8] = {};
    };
} // namespace Hza
