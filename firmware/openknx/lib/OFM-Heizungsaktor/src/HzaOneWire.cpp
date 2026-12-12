#include "HzaOneWire.h"
#include <Wire.h>
#include <math.h>

#define DS2484 0x18
#define CONVERT_INTERVAL_MS 30000 // alle 30 s messen
#define SCAN_INTERVAL_MS 600000   // alle 10 min nach neuen Fühlern suchen
#define FAMILY_DS18B20 0x28

namespace Hza
{
    void OneWire::begin()
    {
        for (uint8_t i = 0; i < HZA_WIRE_MAX; i++)
            _temp[i] = NAN;
        Wire.setSDA(HZA_PIN_SDA);
        Wire.setSCL(HZA_PIN_SCL);
        Wire.setClock(100000);
        Wire.setTimeout(20);
        Wire.begin();
        uint8_t rst = 0xF0; // Baustein zurücksetzen
        _present = cmd(&rst, 1);
        if (_present)
        {
            delay(2);
            uint8_t cfg[2] = {0xD2, 0xE1}; // aktiver Pull-up ein
            cmd(cfg, 2);
        }
    }

    bool OneWire::cmd(const uint8_t *data, uint8_t n)
    {
        Wire.beginTransmission(DS2484);
        Wire.write(data, n);
        return Wire.endTransmission() == 0;
    }

    bool OneWire::status(uint8_t &st)
    {
        if (Wire.requestFrom(DS2484, 1) != 1) return false;
        st = Wire.read();
        return true;
    }

    // wartet, bis der Baustein den laufenden 1-Wire-Schritt beendet hat (höchstens etwa 5 ms)
    bool OneWire::waitIdle(uint8_t &st)
    {
        for (uint8_t i = 0; i < 25; i++)
        {
            if (!status(st)) return false;
            if (!(st & 0x01)) return true;
            delayMicroseconds(200);
        }
        return false;
    }

    bool OneWire::reset()
    {
        uint8_t c = 0xB4, st;
        return cmd(&c, 1) && waitIdle(st) && (st & 0x02); // Bit 1: ein Teilnehmer hat geantwortet
    }

    bool OneWire::writeByte(uint8_t v)
    {
        uint8_t c[2] = {0xA5, v}, st;
        return cmd(c, 2) && waitIdle(st);
    }

    bool OneWire::readByte(uint8_t &v)
    {
        uint8_t c = 0x96, st;
        if (!cmd(&c, 1) || !waitIdle(st)) return false;
        uint8_t p[2] = {0xE1, 0xE1}; // Lesezeiger auf das Datenregister
        if (!cmd(p, 2)) return false;
        if (Wire.requestFrom(DS2484, 1) != 1) return false;
        v = Wire.read();
        uint8_t s[2] = {0xE1, 0xF0}; // Lesezeiger zurück auf das Statusregister
        return cmd(s, 2);
    }

    uint8_t OneWire::crc8(const uint8_t *data, uint8_t n)
    {
        uint8_t crc = 0;
        while (n--)
        {
            uint8_t b = *data++;
            for (uint8_t i = 0; i < 8; i++)
            {
                uint8_t mix = (crc ^ b) & 0x01;
                crc >>= 1;
                if (mix) crc ^= 0x8C;
                b >>= 1;
            }
        }
        return crc;
    }

    bool OneWire::select(const uint8_t *rom)
    {
        if (!reset() || !writeByte(0x55)) return false;
        for (uint8_t i = 0; i < 8; i++)
            if (!writeByte(rom[i])) return false;
        return true;
    }

    // ein Durchgang der 1-Wire-Suche: findet den nächsten Teilnehmer (rund 40 ms)
    bool OneWire::searchNext()
    {
        if (_lastDevice) return false;
        if (!reset() || !writeByte(0xF0)) return false;
        int8_t lastZero = -1;
        for (uint8_t bit = 0; bit < 64; bit++)
        {
            uint8_t byteNo = bit >> 3, mask = 1 << (bit & 7);
            // Richtung bei einer Verzweigung: wie beim letzten Mal, an der letzten Verzweigung jetzt die 1
            bool dir;
            if ((int8_t)bit < _lastDiscrepancy)
                dir = _searchRom[byteNo] & mask;
            else
                dir = (int8_t)bit == _lastDiscrepancy;
            uint8_t c[2] = {0x78, (uint8_t)(dir ? 0x80 : 0x00)}, st;
            if (!cmd(c, 2) || !waitIdle(st)) return false;
            bool id = st & 0x20, cmp = st & 0x40, taken = st & 0x80;
            if (id && cmp) return false; // niemand antwortet
            if (!id && !cmp && !taken) lastZero = bit;
            if (taken)
                _searchRom[byteNo] |= mask;
            else
                _searchRom[byteNo] &= ~mask;
        }
        _lastDiscrepancy = lastZero;
        if (lastZero < 0) _lastDevice = true;
        return crc8(_searchRom, 7) == _searchRom[7];
    }

    bool OneWire::readSensor(uint8_t i)
    {
        if (!select(_rom[i]) || !writeByte(0xBE)) return false;
        uint8_t sp[9];
        for (uint8_t k = 0; k < 9; k++)
            if (!readByte(sp[k])) return false;
        if (crc8(sp, 8) != sp[8]) return false;
        int16_t raw = (int16_t)((sp[1] << 8) | sp[0]);
        float t = raw / 16.0f;
        if (t < -55 || t > 125 || (raw == 0x0550 && sp[6] == 0x0C)) return false; // 85 °C = Einschaltwert, keine Messung
        _temp[i] = t;
        return true;
    }

    void OneWire::serialText(uint8_t i, char *out13)
    {
        static const char hex[] = "0123456789ABCDEF";
        for (uint8_t k = 0; k < 6; k++)
        {
            uint8_t b = _rom[i][6 - k];
            out13[k * 2] = hex[b >> 4];
            out13[k * 2 + 1] = hex[b & 15];
        }
        out13[12] = 0;
    }

    bool OneWire::scanFinished()
    {
        bool d = _scanDone;
        _scanDone = false;
        return d;
    }

    void OneWire::loop(uint32_t nowMs)
    {
        if (!_present) return;
        switch (_state)
        {
            case IDLE:
                if (_scanDue || (nowMs - _lastScanMs) >= SCAN_INTERVAL_MS)
                {
                    _scanDue = false;
                    _lastScanMs = nowMs;
                    _lastDiscrepancy = -1;
                    _lastDevice = false;
                    _found = 0;
                    memset(_searchRom, 0, 8);
                    _state = SEARCH;
                }
                else if (_count && (nowMs - _lastConvertMs) >= CONVERT_INTERVAL_MS)
                    _state = CONVERT;
                break;

            case SEARCH:
                if (_found < HZA_WIRE_MAX && searchNext())
                {
                    if (_searchRom[0] == FAMILY_DS18B20) memcpy(_newRom[_found++], _searchRom, 8);
                    break; // nächster Teilnehmer im nächsten Durchlauf
                }
                // Suche beendet: Tabelle nur übernehmen, wenn sie sich geändert hat (Messwerte bleiben sonst erhalten)
                if (_found != _count || memcmp(_newRom, _rom, (size_t)_found * 8) != 0)
                {
                    memcpy(_rom, _newRom, sizeof(_rom));
                    _count = _found;
                    for (uint8_t i = 0; i < HZA_WIRE_MAX; i++)
                    {
                        _temp[i] = NAN;
                        _fail[i] = 0;
                    }
                    _lastConvertMs = nowMs - CONVERT_INTERVAL_MS;
                }
                _scanDone = true;
                _state = IDLE;
                break;

            case CONVERT:
            {
                // alle Fühler gleichzeitig messen lassen; starker Pull-up für Fühler ohne eigene Versorgung
                uint8_t cfg[2] = {0xD2, 0xA5};
                cmd(cfg, 2);
                if (reset() && writeByte(0xCC) && writeByte(0x44))
                {
                    _stateMs = nowMs;
                    _state = WAIT;
                }
                else
                    _state = IDLE;
                _lastConvertMs = nowMs;
                break;
            }

            case WAIT:
                if ((nowMs - _stateMs) >= 800)
                {
                    _index = 0;
                    _state = READ;
                }
                break;

            case READ:
                if (_index < _count)
                {
                    if (readSensor(_index))
                    {
                        _tempMs[_index] = nowMs;
                        _fail[_index] = 0;
                    }
                    else if (++_fail[_index] >= 3)
                        _temp[_index] = NAN; // dreimal in Folge nicht lesbar
                    _index++;
                }
                else
                    _state = IDLE;
                break;
        }
    }
} // namespace Hza
