#pragma once
// Bewertung der Rohwerte des groben Strombereichs (MCP3202, 12 Bit): Lebenszeichen des Messwandlers,
// Spitzenwertschutz und Nullpunkt. Reine Rechnung ohne Hardwarezugriff, damit sie am PC prüfbar ist (test/sim).
//
// Grundplatine v4.0: Die Basis wird über die Front aus dem Bus versorgt, der Wandler antwortet immer mit der Ruhelage
// um 2048 (1,65 V). Steckt keine Basis, liest die Front 4095; liefert der Wandler genau 0, ist die Basis defekt.
// (v3.x: Ohne Netzspannung hielt der Isolator ISO7762F MISO auf low, der Wandler lieferte dann 0.)
// Das Messsignal erreicht beide Endwerte nur bei Kurzschluss (über 8 A Spitze).
#include <stdint.h>

namespace Hza
{
    struct AdcGuard
    {
        volatile bool alive = false; // Wandler antwortet glaubhaft
        uint16_t zero = 2048;        // Nullpunkt des groben Bereichs
        uint8_t railCount = 0, liveCount = 0, peakCount = 0;

        static inline bool atRail(uint16_t a) { return a < 4 || a > 4091; }

        // ein Messwert (alle 2 ms); Rückgabe true = Spitzenwertschutz löst aus (zwei Werte in Folge über der Grenze)
        inline bool sample(uint16_t b, bool outputsOn, int32_t limitCounts)
        {
            bool rail = atRail(b);
            if (rail)
            {
                liveCount = 0;
                if (railCount < 3 && ++railCount >= 3) alive = false; // nach 6 ms: Basis ohne Spannung oder nicht gesteckt
            }
            else if (alive)
                railCount = 0;
            else if (++liveCount >= 50) // 100 ms lang gültige Werte
            {
                alive = true;
                railCount = 0;
            }
            int32_t d = (int32_t)b - zero;
            if (d < 0) d = -d;
            if (outputsOn && alive && !rail && d > limitCounts)
            {
                if (++peakCount >= 2)
                {
                    peakCount = 0;
                    return true;
                }
            }
            else
                peakCount = 0;
            return false;
        }

        // Ende eines Messfensters: Nullpunkt nur aus glaubhaften Werten nachführen,
        // sonst löst der Schutz nach Netzwiederkehr falsch aus
        inline void window(uint32_t sum, uint16_t n)
        {
            if (!n || !alive) return;
            uint16_t z = (uint16_t)(sum / n);
            if (z > 1500 && z < 2600) zero = z;
        }
    };
} // namespace Hza
