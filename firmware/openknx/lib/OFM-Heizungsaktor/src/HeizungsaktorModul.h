#pragma once
#include "HeizungsaktorKanal.h"
#include "HzaHardware.h"
#include "HzaOneWire.h"
#include "OpenKNX.h"
#include "knxprod.h"

#define HZA_FLASH_VERSION 3
#define HZA_DETECT_MIN_MA 3.0f       // kleinerer Stromanstieg beim Einschalten = Antrieb fehlt
#define HZA_INRUSH_LIMIT_MA 2700.0f  // darüber wird kein weiterer Kanal zugeschaltet
#define HZA_SWITCH_GAP_MS 500        // Abstand zwischen zwei Einschaltvorgängen
#define HZA_LED_LEVEL 20             // Helligkeit der Lichtpunkte (0..255), die Front hängt am Bus

class HeizungsaktorModul : public OpenKNX::Module
{
  public:
    const std::string name() override;
    const std::string version() override;

    void setup(bool configured) override;
    void loop(bool configured) override;
    void processInputKo(GroupObject &ko) override;
    void processAfterStartupDelay() override;

    void savePower() override;
    bool restorePower() override;

    uint16_t flashSize() override;
    void writeFlash() override;
    void readFlash(const uint8_t *data, const uint16_t size) override;

    void showHelp() override;
    bool processCommand(const std::string cmd, bool diagnoseKo) override;

  private:
    void handleButtons(uint32_t now);
    void handleMeasurement(uint32_t now);
    void reportBaseId();
    bool _baseIdOkLogged = false;
    uint32_t _baseIdErrorMs = 0;
    void handleSupply(uint32_t now);
    void handleProtect();
    void schedule(uint32_t now);
    void sendStatus(uint32_t now);
    void updateLeds(uint32_t now);
    void onTrip(uint16_t word, uint32_t now);
    void onOverloadRms(uint32_t now);
    void penalize(uint8_t channel, uint32_t now);
    void allOff(uint32_t now);
    void resetFaults();
    void setManual(bool on);
    void printStatus();
    void handleRooms();
    void handleWire(uint32_t now);
    void mapSensors();
    void handleBalance();
    void startRun(bool on);
    void finishRun();

    Hza::Base _base;
    Hza::Front _front;
    HeizungsaktorKanal *_ch[HZA_CHANNELS] = {};
    HzaGlobal _g;
    // Raumtemperaturregelung: OpenKNX-Modul OFM-ClimateControl, je Kanal Raum (1..12, 0 = keiner) und System
    uint8_t _room[HZA_CHANNELS] = {};
    uint8_t _roomSys[HZA_CHANNELS] = {};
    uint32_t _roomSec = 0;
    float _wireTemp[16]; // 1-Wire-Fühler 1..16, NAN = kein Wert

    // 1-Wire-Fühler: Platz 1..16 aus der ETS, zugeordnet zu einem gefundenen Fühler
    struct Sensor
    {
        bool active = false;
        bool hasSerial = false;
        char serial[13] = {};
        float offset = 0;
        int8_t index = -1; // Nummer in der Liste der gefundenen Fühler
        float temp = NAN;
        float sent = NAN;
        uint32_t sentSec = 0;
        int8_t sentFault = -1;
        float sentSpread = NAN;
        uint32_t spreadSec = 0;
    };
    Hza::OneWire _wire;
    Sensor _sensor[HZA_WIRE_MAX];
    uint8_t _sensors = 0;
    uint32_t _wireCycleSec = 300;
    float _wireChange = 0.5f;
    uint8_t _supplySlot = 0; // Platz des Vorlauf-Fühlers, 0 = keiner
    bool _announce = true;      // Seriennummern nach der nächsten Suche senden
    int8_t _announceIndex = -1;
    uint32_t _announceMs = 0;
    uint32_t _wireSec = 0;

    // Hydraulischer Abgleich
    float _spreadCool = 3;
    uint32_t _balancePauseSec = 600;
    uint32_t _runSec = 3600;
    uint32_t _runStartSec = 0;
    int8_t _sentRun = -1;

    // Einstellungen aus der ETS
    uint8_t _visible = HZA_CHANNELS;
    bool _frontControl = true;
    bool _valveProtect = false;
    bool _summerObject = false;
    bool _currentSend = false;
    bool _demandSend = false;
    uint32_t _protectIntervalSec = 7 * 86400;
    uint32_t _protectDurationSec = 300;
    uint32_t _manualTimeoutSec = 0;
    uint32_t _statusCycleSec = 0;
    uint32_t _currentCycleSec = 0;
    uint16_t _currentMinChange = 50;

    // Zeit
    uint32_t _secMs = 0;
    uint32_t _fastMs = 0;
    uint32_t _slowMs = 0;

    // Schalten und Antriebserkennung
    uint32_t _lastChangeMs = 0;
    int8_t _lastOnCh = -1;
    uint8_t _roundRobin = 0;
    int8_t _detectCh = -1;
    uint32_t _detectT0 = 0;
    float _detectBase = 0;
    float _detectSum = 0;
    uint8_t _detectWindows = 0;

    // Messung
    float _noiseSq = 0;
    bool _noiseValid = false;
    float _currentMa = 0;
    float _peakMa = 0;
    bool _clipped = false;
    uint32_t _windowEndMs = 0;
    uint16_t _zeroFine = 0, _zeroCoarse = 0;

    // Störungen
    bool _supplyOk = false;
    uint32_t _supplyChangeMs = 0;
    uint8_t _tripCount = 0;
    uint32_t _tripWindowMs = 0;

    // Front
    uint16_t _btnPrev = 0;
    uint16_t _btnState = 0;
    uint32_t _handDownMs = 0;
    bool _handLongDone = false;
    uint32_t _manualSinceSec = 0;
    bool _powerSave = false;

    // Ventilschutz
    bool _protectRunning = false;
    uint32_t _protectNextSec = 0;
    uint32_t _protectStartSec = 0;

    // Senden
    bool _sendAll = false;
    uint32_t _statusSentSec = 0;
    uint32_t _currentSentSec = 0;
    uint32_t _currentSentMs = 0;
    float _currentSent = -1000;
    bool _currentSentOnce = false;
};

extern HeizungsaktorModul openknxHeizungsaktorModul;
