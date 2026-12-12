#pragma once
#include "OpenKNX.h"
#include "knxprod.h"
#include <math.h>

#define HZA_ROOM_OUTPUTS 4

// Betriebsmodus wie KNX DPT 20.102
enum HzaHvac : uint8_t { HVAC_COMFORT = 1, HVAC_STANDBY = 2, HVAC_NIGHT = 3, HVAC_PROTECT = 4 };

struct HzaRoomGlobal
{
    bool configured = false;
    bool afterStartup = false;
    bool heatingByObject = true; // Umschaltobjekt: true = Heizen
    uint32_t nowSec = 0;
    uint32_t monitorSec = 3600;  // Überwachung der Ist-Temperatur, 0 = aus
    uint32_t cycleSec = 600;     // zyklisches Senden, 0 = aus
    float wireTemp[16]; // 1-Wire-Fühler 1..16, NAN = kein Wert
    HzaRoomGlobal()
    {
        for (uint8_t i = 0; i < 16; i++)
            wireTemp[i] = NAN;
    }
};

// Raumtemperaturregler: ein Raum mit bis zu vier Heiz-/Kühlgeräten
class HeizungsaktorRaum : public OpenKNX::Channel
{
  public:
    HeizungsaktorRaum(uint8_t index);
    const std::string name() override;

    void setup(bool configured, bool visible);
    void processInputKo(GroupObject &ko, const HzaRoomGlobal &g);
    void loop(const HzaRoomGlobal &g); // einmal je Sekunde

    bool active() { return _active; }
    bool cooling() { return _cooling; }
    uint8_t outputValue(uint8_t i) { return _out[i].value; }
    uint8_t outputChannel(uint8_t i) { return _out[i].type ? _out[i].channel : 0; } // 1..12, 0 = keiner
    bool heatDemand();
    bool coolDemand();
    void print();

    // Speicher (Busausfall)
    float base() { return _base; }
    float shift() { return _shift; }
    uint8_t mode() { return _mode; }
    void restore(float base, float shift, uint8_t mode);

  private:
    struct Output
    {
        uint8_t type = 0;    // 0 aus, 1 Fußboden, 2 Decke, 3 Heizkörper, 4 Konvektor, 5 Zweipunkt
        uint8_t func = 0;    // 0 Heizen, 1 Kühlen, 2 beides
        uint8_t channel = 0; // 1..12 oder 0
        float offset = 0;    // Sollwert-Abstand als zweite Stufe (K)
        float integral = 0;
        uint8_t value = 0;
        uint8_t sent = 255;
    };

    float heatSetpoint();
    float coolSetpoint();
    uint8_t effectiveMode(const HzaRoomGlobal &g);
    void control(const HzaRoomGlobal &g, float dt);
    void fan();
    void boost(const HzaRoomGlobal &g);
    void send(const HzaRoomGlobal &g);
    void setShift(float k);
    void dewPoint(const HzaRoomGlobal &g);

    // Einstellungen
    bool _active = false;
    uint8_t _modeHc = 0; // 0 Heizen, 1 Kühlen, 2 über Objekt, 3 selbsttätig
    uint8_t _shiftType = 0;
    bool _windowProtect = false;
    bool _fanUse = false;
    uint8_t _fanStages = 3;
    bool _humidityBlock = true;
    uint8_t _boostMode = 0;
    float _deadzone = 3, _standbyDelta = 2, _nightDelta = 3, _frost = 7, _heatProtect = 35, _shiftMax = 3, _boostDelta = 2;
    uint16_t _windowDelay = 60;
    uint32_t _boostMaxSec = 1800;
    float _humidityLimit = 65;
    uint8_t _emergency = 30;
    uint8_t _tempSource = 0; // 0 = Objekt, 1..16 = 1-Wire-Fühler
    uint8_t _dewSource = 0;
    bool _dewUse = false;
    float _dewMargin = 2;
    Output _out[HZA_ROOM_OUTPUTS];

    // Zustand
    float _base = 21;
    float _shift = 0;
    uint8_t _mode = HVAC_COMFORT;
    float _temp = NAN;
    uint32_t _tempSec = 0;
    bool _tempFault = false;
    float _humidity = NAN;
    uint32_t _humiditySec = 0;
    float _surface = NAN; // Temperatur der Kühlfläche oder des Vorlaufs
    uint32_t _surfaceSec = 0;
    float _dew = NAN;
    bool _dewBlock = false;
    float _sentDew = NAN;
    int8_t _sentDewAlarm = -1;
    float _humiditySet = 60;
    bool _humidityHigh = false;
    bool _window[2] = {false, false};
    uint32_t _windowSinceSec = 0;
    bool _windowActive = false;
    bool _cooling = false;
    uint8_t _effMode = HVAC_COMFORT;
    uint8_t _controlDiv = 0;
    uint8_t _fanStage = 0;
    uint8_t _fanManual = 0;
    bool _boost = false;
    uint32_t _boostSinceSec = 0;
    uint32_t _boostEndSec = 0;
    bool _boostEnded = false;

    // zuletzt gesendet
    float _sentSetpoint = NAN;
    float _sentShift = NAN;
    uint8_t _sentMode = 0;
    uint8_t _sentFan = 255;
    int8_t _sentBoost = -1, _sentFault = -1, _sentHumHigh = -1;
    uint32_t _cycleSec = 0;
    bool _first = true;
    bool _dirty = false;
    bool _lastHeating = true;
};
