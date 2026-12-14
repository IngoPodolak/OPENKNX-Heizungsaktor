// Prüft die Bewertung des Messwandlers (HzaAdcGuard.h): Basis ohne Netz, Netzwiederkehr, keine Basis, echter Überstrom.
#include "HzaAdcGuard.h"
#include <cmath>
#include <cstdio>

static const int32_t LIMIT = 1638; // 8 A im groben Bereich (0,25 V/A, 12 Bit gegen 5 V)
static Hza::AdcGuard g;
static int fehler = 0, trips = 0;
static double t = 0; // ms

// n Messwerte (alle 2 ms) mit Wechselstrom der Amplitude amp (Rohwerte) um den Nullpunkt 2040; fest > -1: fester Wert
static void lauf(int n, bool ein, double amp, int fest = -1)
{
    uint32_t sum = 0;
    uint16_t cnt = 0;
    for (int i = 0; i < n; i++, t += 2)
    {
        int v = fest >= 0 ? fest : (int)lround(2040 + amp * sin(2 * M_PI * 50 * t / 1000.0));
        if (v < 20 && fest < 0) v = 20;     // Anschlag des Verstärkers
        if (v > 4075 && fest < 0) v = 4075;
        if (g.sample((uint16_t)v, ein, LIMIT)) trips++;
        sum += v;
        if (++cnt == 100) { g.window(sum, cnt); sum = 0; cnt = 0; }
    }
}

static void soll(const char *was, bool ok)
{
    printf("%-78s %s\n", was, ok ? "ok" : "FEHLER");
    if (!ok) fehler++;
}

int main()
{
    soll("Start: Wandler gilt noch nicht als bereit", !g.alive);
    lauf(49, false, 3);
    soll("nach 98 ms gültiger Werte noch nicht bereit", !g.alive);
    lauf(1, false, 3);
    soll("nach 100 ms bereit", g.alive);

    lauf(500, true, 250); // 1,5 A Spitze
    soll("Normalbetrieb 1,5 A: bereit, keine Auslösung", g.alive && trips == 0);

    lauf(2, true, 0, 0);
    soll("Netzausfall, 4 ms: noch bereit (einzelne Ausreißer zählen nicht)", g.alive);
    lauf(1, true, 0, 0);
    soll("Netzausfall, 6 ms: Basis als spannungslos erkannt", !g.alive);
    lauf(1000, true, 0, 0);
    soll("2 s ohne Netz mit eingeschalteten Kanälen: keine Kurzschluss-Auslösung", trips == 0 && !g.alive);
    soll("Nullpunkt blieb erhalten", g.zero > 1500 && g.zero < 2600);

    lauf(49, true, 250);
    soll("Netz zurück: nach 98 ms noch gesperrt", !g.alive);
    lauf(200, true, 250);
    soll("Netz zurück: bereit, keine falsche Auslösung", g.alive && trips == 0);

    lauf(100, true, 0, 4095);
    soll("Front ohne Basis (Wandler liest 4095): nicht bereit, keine Auslösung", !g.alive && trips == 0);
    lauf(100, false, 3);

    lauf(1, true, 0, 0);
    lauf(100, true, 250);
    soll("einzelner Ausreißer 0: bleibt bereit", g.alive && trips == 0);

    lauf(200, true, 1900); // etwa 9,3 A Spitze
    soll("echter Überstrom 9 A Spitze: Schutz löst aus", trips > 0);
    trips = 0;
    lauf(200, true, 3000); // Verstärker am Anschlag (20 / 4075), nicht 0 / 4095
    soll("Kurzschluss mit Verstärker am Anschlag: Schutz löst aus, Wandler bleibt bereit", trips > 0 && g.alive);
    trips = 0;
    lauf(200, false, 1900);
    soll("gleicher Strom bei ausgeschalteten Kanälen: keine Auslösung", trips == 0);

    printf("%s\n", fehler ? "FEHLER vorhanden" : "alle Prüfungen bestanden");
    return fehler ? 1 : 0;
}
