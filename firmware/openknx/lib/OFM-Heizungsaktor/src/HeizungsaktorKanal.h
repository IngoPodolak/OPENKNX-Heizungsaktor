#pragma once
#include "OpenKNX.h"
#include "knxprod.h"

// Zustand, der für alle Kanäle gilt (vom Modul je Durchlauf gefüllt)
struct HzaGlobal
{
    bool configured = false;
    bool afterStartup = false;
    bool manual = false;      // Handbetrieb an der Front
    bool summer = false;      // Sommerbetrieb: alle Ventile zu
    uint32_t nowSec = 0;      // Sekunden seit Start
    uint32_t pwmCycleSec = 900;
    uint32_t monitorSec = 0;  // 0 = keine Überwachung
    int8_t protectChannel = -1; // Kanal, dessen Ventil gerade für den Ventilschutz geöffnet wird
    bool measureRun = false;    // Abgleich-Messlauf: Kreise mit Rücklauf-Fühler bleiben offen
};

#define HZA_FAULT_MISSING 0x01  // beim Einschalten fließt kein Strom: Antrieb fehlt oder Leitung unterbrochen
#define HZA_FAULT_OVERLOAD 0x02 // wegen Überstrom abgeschaltet und gesperrt

class HeizungsaktorKanal : public OpenKNX::Channel
{
  public:
    HeizungsaktorKanal(uint8_t index);
    const std::string name() override;

    void setup(bool configured, bool visible);
    void processInputKo(GroupObject &ko, const HzaGlobal &g);
    // berechnet Stellwert und Soll-Zustand des Ausgangs
    void update(const HzaGlobal &g);
    void sendStatus(const HzaGlobal &g, bool force);

    bool active() { return _active; }
    bool detect() { return _detect; }
    uint8_t value() { return _value; }           // wirksamer Stellwert 0..100 %
    uint8_t inputValue() { return _input; }      // zuletzt empfangener Stellwert
    void restoreInput(uint8_t value);            // Wert vor dem Busausfall
    bool wantEnergized() { return _want; }       // Triac soll leiten
    bool valveOpen() { return _open; }           // Ventil wird gerade geöffnet
    bool emergency() { return _emergency; }
    bool locked() { return _locked; }
    // Ansteuerung durch einen Raumregler: ersetzt den Stellwert vom Bus
    void regulate(bool on, uint8_t value, bool cooling);
    bool regulated() { return _regulated; }
    bool cooling() { return _regulated && _cooling; }
    uint8_t faults() { return _faults; }
    void fault(uint8_t mask, bool on);

    // Rücklauf und Abgleich
    uint8_t returnSensor() { return _returnSensor; } // 1..16, 0 = keiner
    bool balance() { return _balance; }
    float spreadTarget() { return _spreadTarget; }
    float returnLimit() { return _returnLimit; }
    uint32_t openSinceSec() { return _openSinceSec; }
    bool forcedOpen() { return _forced; } // Handbetrieb, Ventilschutz oder Messlauf
    void sendBalance(const HzaGlobal &g, bool force);
    bool rtlBlock = false;      // Rücklauf über dem Grenzwert
    bool balanceBlock = false;  // Kreis durchgewärmt, Pause
    uint32_t balanceSinceSec = 0;
    uint32_t balancePauseSec = 600;
    uint32_t demandSec = 0, allowedSec = 0; // für den freigegebenen Anteil
    float runSum = 0;           // Messlauf: Summe der Spreizung
    uint32_t runCount = 0;
    int16_t hint = -1;          // Ergebnis des Messlaufs in Prozent, -1 = keines

    // Handbetrieb: 0 = Automatik, 1 = zu, 2 = auf
    uint8_t manualState() { return _manual; }
    void manualToggle();
    void manualClear() { _manual = 0; }

    // vom Modul geführt: Zustand des Ausgangs und Überlast-Verwaltung
    bool energized = false;
    uint32_t onSinceMs = 0;
    uint8_t overloadCount = 0;
    uint32_t blockedUntilMs = 0; // Wiedereinschaltsperre nach Überstrom (0 = keine)
    float lastDeltaMa = -1;      // zuletzt gemessener Stromanstieg beim Einschalten

  private:
    // aus der ETS (oder Vorgaben, solange das Gerät nicht programmiert ist)
    bool _active = true;
    bool _switchInput = false;
    bool _valveNO = false;
    bool _detect = false;
    bool _statusSend = false;
    bool _lockUse = false;
    uint8_t _start = 0;
    uint8_t _emergencyValue = 30;
    uint8_t _lockValue = 0;
    uint8_t _returnSensor = 0;
    bool _balance = false;
    float _spreadTarget = 5;
    float _returnLimit = 0;
    uint32_t _openSinceSec = 0;
    bool _forced = false;
    uint8_t _sentShare = 255;
    int16_t _sentHint = -2;
    int8_t _sentBlock = -1;

    uint8_t _input = 0;
    bool _hasTelegram = false;
    uint32_t _lastTelegramSec = 0;
    bool _locked = false;
    bool _regulated = false;
    bool _cooling = false;
    uint8_t _regValue = 0;
    bool _emergency = false;
    uint8_t _manual = 0;
    uint8_t _value = 0;
    bool _open = false;
    bool _want = false;
    uint8_t _faults = 0;
    uint8_t _sentFault = 0xff;
};
