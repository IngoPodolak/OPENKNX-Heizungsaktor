#include "HeizungsaktorRaum.h"
#include <math.h>

#define CONTROL_INTERVAL 30 // Sekunden zwischen zwei Reglerschritten

static inline uint8_t percentToRaw(uint8_t pct) { return (uint8_t)(((uint16_t)pct * 255 + 50) / 100); }

// Regelparameter je Geräteart: Proportionalbereich (K) und Nachstellzeit (min)
static const float XP[] = {0, 5, 5, 5, 4, 0};
static const float TN[] = {0, 240, 240, 150, 90, 0};

HeizungsaktorRaum::HeizungsaktorRaum(uint8_t index)
{
    _channelIndex = index;
}

const std::string HeizungsaktorRaum::name()
{
    return "HZA-Raum";
}

void HeizungsaktorRaum::setup(bool configured, bool visible)
{
    _active = configured && visible && ParamHZR_ChActive;
    if (!_active) return;

    _modeHc = ParamHZR_ChMode;
    _shiftType = ParamHZR_ChShiftType;
    _windowProtect = ParamHZR_ChWindowAction;
    _fanUse = ParamHZR_ChFanUse;
    _fanStages = constrain(ParamHZR_ChFanStages, 1, 3);
    _humidityBlock = ParamHZR_ChHumidityBlock;
    _boostMode = ParamHZR_ChBoostMode;
    _base = constrain(ParamHZR_ChBase, 5.0f, 40.0f);
    _deadzone = constrain(ParamHZR_ChDeadzone, 0.5f, 10.0f);
    _standbyDelta = constrain(ParamHZR_ChStandbyDelta, 0.0f, 10.0f);
    _nightDelta = constrain(ParamHZR_ChNightDelta, 0.0f, 10.0f);
    _frost = constrain(ParamHZR_ChFrostTemp, 5.0f, 40.0f);
    _heatProtect = constrain(ParamHZR_ChHeatTemp, 5.0f, 40.0f);
    _shiftMax = constrain(ParamHZR_ChShiftMax, 0.0f, 10.0f);
    _boostDelta = constrain(ParamHZR_ChBoostDelta, 0.5f, 10.0f);
    _windowDelay = ParamHZR_ChWindowDelay;
    _boostMaxSec = (uint32_t)max((uint8_t)1, (uint8_t)ParamHZR_ChBoostMinutes) * 60;
    _humiditySet = ParamHZR_ChHumiditySet;
    _humidityLimit = ParamHZR_ChHumidityLimit;
    _emergency = min((uint8_t)100, (uint8_t)ParamHZR_ChEmergency);
    _tempSource = min((uint8_t)16, (uint8_t)ParamHZR_ChTempSource);
    _dewSource = min((uint8_t)16, (uint8_t)ParamHZR_ChDewSource);
    _dewUse = ParamHZR_ChDewUse;
    _dewMargin = constrain(ParamHZR_ChDewMargin, 0.0f, 10.0f);
    uint8_t start = ParamHZR_ChStartMode;
    _mode = (start >= HVAC_COMFORT && start <= HVAC_NIGHT) ? start : HVAC_COMFORT;

    _out[0].type = ParamHZR_ChOutAType;
    _out[0].func = ParamHZR_ChOutAFunc;
    _out[0].channel = ParamHZR_ChOutAChannel;
    _out[0].offset = ParamHZR_ChOutAOffset / 10.0f;
    _out[1].type = ParamHZR_ChOutBType;
    _out[1].func = ParamHZR_ChOutBFunc;
    _out[1].channel = ParamHZR_ChOutBChannel;
    _out[1].offset = ParamHZR_ChOutBOffset / 10.0f;
    _out[2].type = ParamHZR_ChOutCType;
    _out[2].func = ParamHZR_ChOutCFunc;
    _out[2].channel = ParamHZR_ChOutCChannel;
    _out[2].offset = ParamHZR_ChOutCOffset / 10.0f;
    _out[3].type = ParamHZR_ChOutDType;
    _out[3].func = ParamHZR_ChOutDFunc;
    _out[3].channel = ParamHZR_ChOutDChannel;
    _out[3].offset = ParamHZR_ChOutDOffset / 10.0f;
    for (uint8_t i = 0; i < HZA_ROOM_OUTPUTS; i++)
    {
        if (_out[i].type > 5) _out[i].type = 0;
        if (_out[i].channel > 12) _out[i].channel = 0;
    }
    _cooling = _modeHc == 1;
}

void HeizungsaktorRaum::restore(float base, float shift, uint8_t mode)
{
    if (!_active) return;
    if (base >= 5 && base <= 40) _base = base;
    if (fabsf(shift) <= _shiftMax) _shift = shift;
    if (mode >= HVAC_COMFORT && mode <= HVAC_PROTECT) _mode = mode;
}

void HeizungsaktorRaum::setShift(float k)
{
    if (isnan(k)) return;
    _shift = constrain(k, -_shiftMax, _shiftMax);
}

void HeizungsaktorRaum::processInputKo(GroupObject &ko, const HzaRoomGlobal &g)
{
    if (!_active) return;
    _dirty = true; // nach jedem Telegramm sofort neu rechnen, nicht erst im nächsten Reglerschritt
    switch (HZR_KoCalcIndex(ko.asap()))
    {
        case HZR_KoChTempIst:
        {
            float t = (float)ko.value(Dpt(9, 1));
            if (_tempSource == 0 && t > -40 && t < 80)
            {
                _temp = t;
                _tempSec = g.nowSec;
            }
            break;
        }
        case HZR_KoChHumIst:
            _humidity = (float)ko.value(Dpt(9, 7));
            _humiditySec = g.nowSec;
            break;
        case HZR_KoChSurfaceTemp:
            if (_dewSource == 0)
            {
                _surface = (float)ko.value(Dpt(9, 1));
                _surfaceSec = g.nowSec;
            }
            break;
        case HZR_KoChSetBase:
        {
            float t = (float)ko.value(Dpt(9, 1));
            if (t >= 5 && t <= 40) _base = t;
            break;
        }
        case HZR_KoChHumSet:
        {
            float h = (float)ko.value(Dpt(9, 7));
            if (h >= 10 && h <= 100) _humiditySet = h;
            break;
        }
        case HZR_KoChShiftK:
            if (_shiftType == 0) setShift((float)ko.value(Dpt(9, 2)));
            break;
        case HZR_KoChShiftCount:
            if (_shiftType == 1) setShift((int8_t)ko.valueRef()[0] * 0.5f);
            break;
        case HZR_KoChShiftStep:
            if (_shiftType == 2) setShift(_shift + ((bool)ko.value(DPT_Switch) ? 0.5f : -0.5f));
            break;
        case HZR_KoChHvacMode:
        {
            uint8_t m = ko.valueRef()[0];
            if (m >= HVAC_COMFORT && m <= HVAC_PROTECT) _mode = m;
            break;
        }
        case HZR_KoChPresence:
            // Präsenz schaltet nur zwischen Komfort und Standby; Nacht und Schutz bleiben
            if (_mode == HVAC_COMFORT || _mode == HVAC_STANDBY) _mode = (bool)ko.value(DPT_Switch) ? HVAC_COMFORT : HVAC_STANDBY;
            break;
        case HZR_KoChWindow1:
        case HZR_KoChWindow2:
        {
            uint8_t w = HZR_KoCalcIndex(ko.asap()) == HZR_KoChWindow1 ? 0 : 1;
            bool before = _window[0] || _window[1];
            _window[w] = (bool)ko.value(DPT_Switch);
            if (!before && (_window[0] || _window[1])) _windowSinceSec = g.nowSec;
            break;
        }
        case HZR_KoChFanManual:
            _fanManual = min(_fanStages, ko.valueRef()[0]);
            break;
        case HZR_KoChBoostIn:
            if (_boostMode == 0) break;
            if ((bool)ko.value(DPT_Switch))
            {
                if (!_boost && !_cooling && !_windowActive && _effMode != HVAC_PROTECT)
                {
                    _boost = true;
                    _boostSinceSec = g.nowSec;
                }
            }
            else if (_boost)
            {
                _boost = false;
                _boostEnded = true;
                _boostEndSec = g.nowSec;
            }
            break;
    }
}

uint8_t HeizungsaktorRaum::effectiveMode(const HzaRoomGlobal &g)
{
    bool open = _window[0] || _window[1];
    _windowActive = open && (g.nowSec - _windowSinceSec) >= _windowDelay;
    uint8_t m = _mode;
    if (_windowActive)
    {
        // nur absenken, nie anheben: Nacht oder Schutz bleiben bestehen
        uint8_t w = _windowProtect ? HVAC_PROTECT : HVAC_STANDBY;
        if (w > m) m = w;
    }
    return m;
}

float HeizungsaktorRaum::heatSetpoint()
{
    if (_effMode == HVAC_PROTECT) return _frost;
    float s = _base + _shift;
    if (_effMode == HVAC_STANDBY) s -= _standbyDelta;
    if (_effMode == HVAC_NIGHT) s -= _nightDelta;
    return s;
}

float HeizungsaktorRaum::coolSetpoint()
{
    if (_effMode == HVAC_PROTECT) return _heatProtect;
    float s = _base + _deadzone + _shift;
    if (_effMode == HVAC_STANDBY) s += _standbyDelta;
    if (_effMode == HVAC_NIGHT) s += _nightDelta;
    return s;
}

// Taupunkt aus Raumtemperatur und Luftfeuchte (Magnus-Formel). Die Flächenkühlung wird gesperrt, bevor die
// gemessene Fläche bzw. der Vorlauf den Taupunkt erreicht - und auch dann, wenn ein Messwert fehlt.
void HeizungsaktorRaum::dewPoint(const HzaRoomGlobal &g)
{
    bool fresh = g.monitorSec == 0;
    bool humOk = !isnan(_humidity) && _humidity > 1 && (fresh || (g.nowSec - _humiditySec) <= g.monitorSec);
    bool tempOk = !isnan(_temp) && (fresh || (g.nowSec - _tempSec) <= g.monitorSec);
    if (humOk && tempOk)
    {
        float x = logf(_humidity / 100.0f) + 17.62f * _temp / (243.12f + _temp);
        _dew = 243.12f * x / (17.62f - x);
    }
    else
        _dew = NAN;
    if (!_dewUse)
    {
        _dewBlock = false;
        return;
    }
    bool surfOk = !isnan(_surface) && (_dewSource > 0 || fresh || (g.nowSec - _surfaceSec) <= g.monitorSec);
    if (isnan(_dew) || !surfOk)
        _dewBlock = true;
    else if (_surface < _dew + _dewMargin)
        _dewBlock = true;
    else if (_surface >= _dew + _dewMargin + 1.0f)
        _dewBlock = false; // 1 K Hysterese bis zur Freigabe
}

void HeizungsaktorRaum::control(const HzaRoomGlobal &g, float dt)
{
    // Heizen oder Kühlen
    if (_modeHc == 0)
        _cooling = false;
    else if (_modeHc == 1)
        _cooling = true;
    else if (_modeHc == 2)
        _cooling = !g.heatingByObject;
    else if (!isnan(_temp))
    {
        if (_temp >= coolSetpoint()) _cooling = true;
        if (_temp <= heatSetpoint()) _cooling = false;
    }

    // Überwachung der Ist-Temperatur
    bool valid = !isnan(_temp) && (g.monitorSec == 0 || (g.nowSec - _tempSec) <= g.monitorSec);
    _tempFault = !valid && (g.monitorSec > 0) && (g.nowSec > g.monitorSec || !isnan(_temp));

    dewPoint(g);
    bool humidityBlocks = _cooling && ((_humidityBlock && !isnan(_humidity) && _humidity >= _humidityLimit) || (_dewUse && _dewBlock));

    for (uint8_t i = 0; i < HZA_ROOM_OUTPUTS; i++)
    {
        Output &o = _out[i];
        if (!o.type) continue;
        bool used = o.func == 2 || (o.func == 1) == _cooling;
        if (!used || (humidityBlocks && (o.type == 1 || o.type == 2)))
        {
            o.value = 0;
            o.integral = 0;
            continue;
        }
        if (!valid)
        {
            // ohne Messwert: Heizen mit dem Notwert (Frostschutz), Kühlen aus
            o.value = (_tempFault && !_cooling) ? _emergency : 0;
            o.integral = 0;
            continue;
        }
        // Regelabweichung; als zweite Stufe greift das Gerät erst mit Abstand zum Sollwert ein
        float e = _cooling ? (_temp - (coolSetpoint() + o.offset)) : ((heatSetpoint() - o.offset) - _temp);
        if (o.type == 5)
        {
            if (e > 0.25f) o.value = 100;
            if (e < -0.25f) o.value = 0;
            continue;
        }
        float p = e / XP[o.type] * 100.0f;
        o.integral += p * dt / (TN[o.type] * 60.0f);
        // Begrenzung des I-Anteils, damit der Regler nach langer Abweichung nicht überschwingt
        if (o.integral > 100) o.integral = 100;
        if (o.integral < 0) o.integral = 0;
        if (p + o.integral > 100) o.integral = max(0.0f, 100.0f - p);
        float v = p + o.integral;
        o.value = (uint8_t)constrain(v, 0.0f, 100.0f);
    }
}

void HeizungsaktorRaum::fan()
{
    if (!_fanUse)
    {
        _fanStage = 0;
        return;
    }
    if (_fanManual)
    {
        _fanStage = _fanManual;
        return;
    }
    uint8_t v = 0;
    for (uint8_t i = 0; i < HZA_ROOM_OUTPUTS; i++)
        if (_out[i].type == 4 && _out[i].value > v) v = _out[i].value;
    // Stufen gleichmäßig über den Stellwert, mit 5 % Hysterese beim Zurückschalten
    uint8_t up = v == 0 ? 0 : min(_fanStages, (uint8_t)(1 + (uint16_t)(v - 1) * _fanStages / 100));
    uint8_t vh = v > 95 ? 100 : v + 5;
    uint8_t down = v == 0 ? 0 : min(_fanStages, (uint8_t)(1 + (uint16_t)(vh - 1) * _fanStages / 100));
    if (up > _fanStage)
        _fanStage = up;
    else if (down < _fanStage)
        _fanStage = down;
}

void HeizungsaktorRaum::boost(const HzaRoomGlobal &g)
{
    if (_boostMode == 0)
    {
        _boost = false;
        return;
    }
    bool possible = !_cooling && !_windowActive && _effMode != HVAC_PROTECT && !isnan(_temp);
    if (_boost)
    {
        if (!possible || _temp >= heatSetpoint() || (g.nowSec - _boostSinceSec) >= _boostMaxSec)
        {
            _boost = false;
            _boostEnded = true;
            _boostEndSec = g.nowSec;
        }
    }
    else if (_boostMode == 2 && possible && (heatSetpoint() - _temp) >= _boostDelta)
    {
        // selbsttätig, aber frühestens 10 min nach dem letzten Boost
        if (!_boostEnded || (g.nowSec - _boostEndSec) >= 600)
        {
            _boost = true;
            _boostSinceSec = g.nowSec;
        }
    }
}

bool HeizungsaktorRaum::heatDemand()
{
    if (!_active || _cooling) return false;
    for (uint8_t i = 0; i < HZA_ROOM_OUTPUTS; i++)
        if (_out[i].value) return true;
    return false;
}

bool HeizungsaktorRaum::coolDemand()
{
    if (!_active || !_cooling) return false;
    for (uint8_t i = 0; i < HZA_ROOM_OUTPUTS; i++)
        if (_out[i].value) return true;
    return false;
}

void HeizungsaktorRaum::loop(const HzaRoomGlobal &g)
{
    if (!_active) return;
    // Messwerte von 1-Wire-Fühlern am Aktor übernehmen
    if (_tempSource)
    {
        float t = g.wireTemp[_tempSource - 1];
        if (!isnan(t))
        {
            if (isnan(_temp) || fabsf(t - _temp) >= 0.1f) _dirty = true;
            _temp = t;
            _tempSec = g.nowSec;
        }
    }
    if (_dewSource)
    {
        float t = g.wireTemp[_dewSource - 1];
        if (_dewUse && isnan(t) != isnan(_surface)) _dirty = true;
        _surface = t;
    }
    uint8_t mode = effectiveMode(g);
    if (mode != _effMode || g.heatingByObject != _lastHeating) _dirty = true;
    _effMode = mode;
    _lastHeating = g.heatingByObject;
    if (_first || ++_controlDiv >= CONTROL_INTERVAL)
    {
        control(g, _first ? 0 : CONTROL_INTERVAL); // Reglerschritt mit I-Anteil
        _controlDiv = 0;
    }
    else if (_dirty)
        control(g, 0); // nur der P-Anteil folgt sofort
    _dirty = false;
    _humidityHigh = !isnan(_humidity) && (_humidityHigh ? _humidity > _humiditySet - 3 : _humidity > _humiditySet);
    fan();
    boost(g);
    send(g);
    _first = false;
}

void HeizungsaktorRaum::send(const HzaRoomGlobal &g)
{
    if (!g.configured || !g.afterStartup) return;
    bool cyclic = g.cycleSec && (g.nowSec - _cycleSec) >= g.cycleSec;
    bool force = cyclic || isnan(_sentSetpoint);
    if (force) _cycleSec = g.nowSec;

    float sp = _cooling ? coolSetpoint() : heatSetpoint();
    if (force || fabsf(sp - _sentSetpoint) >= 0.05f)
    {
        KoHZR_ChSetStatus.value(sp, Dpt(9, 1));
        _sentSetpoint = sp;
    }
    if (isnan(_sentShift) || fabsf(_shift - _sentShift) >= 0.05f)
    {
        if (_shiftType == 1)
            KoHZR_ChShiftStatusCount.value((int8_t)lroundf(_shift / 0.5f), Dpt(6, 10));
        else
            KoHZR_ChShiftStatusK.value(_shift, Dpt(9, 2));
        _sentShift = _shift;
    }
    if (_sentMode != _effMode)
    {
        KoHZR_ChHvacStatus.value(_effMode, Dpt(5, 10));
        _sentMode = _effMode;
    }
    if (_sentFault != (int8_t)_tempFault)
    {
        KoHZR_ChFault.value(_tempFault, DPT_Alarm);
        _sentFault = _tempFault;
    }
    if (_sentHumHigh != (int8_t)_humidityHigh)
    {
        KoHZR_ChHumHigh.value(_humidityHigh, DPT_Alarm);
        _sentHumHigh = _humidityHigh;
    }
    if (_dewUse)
    {
        if (!isnan(_dew) && (force || isnan(_sentDew) || fabsf(_dew - _sentDew) >= 0.3f))
        {
            KoHZR_ChDewPoint.value(_dew, Dpt(9, 1));
            _sentDew = _dew;
        }
        bool alarm = _cooling && _dewBlock;
        if (_sentDewAlarm != (int8_t)alarm)
        {
            KoHZR_ChDewAlarm.value(alarm, DPT_Alarm);
            _sentDewAlarm = alarm;
        }
    }
    if (_fanUse && (force || _sentFan != _fanStage))
    {
        KoHZR_ChFanStage.value(_fanStage, Dpt(5, 10));
        KoHZR_ChFanPercent.value(percentToRaw((uint8_t)((uint16_t)_fanStage * 100 / _fanStages)), Dpt(5, 10));
        _sentFan = _fanStage;
    }
    if (_boostMode && (force || _sentBoost != (int8_t)_boost))
    {
        KoHZR_ChBoostOut.value(_boost, DPT_Switch);
        _sentBoost = _boost;
    }
    for (uint8_t i = 0; i < HZA_ROOM_OUTPUTS; i++)
    {
        Output &o = _out[i];
        if (!o.type) continue;
        // bei Änderung um mindestens 3 % sowie immer beim Erreichen von 0 % und 100 %
        int d = (int)o.value - (int)o.sent;
        bool change = o.sent == 255 || abs(d) >= 3 || (o.value != o.sent && (o.value == 0 || o.value == 100));
        if (!force && !change) continue;
        knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChOutA + i)).value(percentToRaw(o.value), Dpt(5, 10));
        o.sent = o.value;
    }
}

void HeizungsaktorRaum::print()
{
    if (!_active) return;
    static const char *modes[] = {"?", "Komfort", "Standby", "Nacht", "Schutz"};
    logInfoP("Raum %2u: Ist %.1f, Soll %.1f (%s, %s%s), Verschiebung %+.1f K, Feuchte %.0f %%, Stellwerte %u/%u/%u/%u %%, Lüfter %u, Boost %u, Taupunkt %.1f (Fläche %.1f)%s%s",
             _channelIndex + 1, _temp, _cooling ? coolSetpoint() : heatSetpoint(), modes[_effMode <= 4 ? _effMode : 0], _cooling ? "Kühlen" : "Heizen",
             _windowActive ? ", Fenster offen" : "", _shift, _humidity, _out[0].value, _out[1].value, _out[2].value, _out[3].value, _fanStage, _boost, _dew, _surface,
             (_dewUse && _dewBlock) ? ", Taupunktsperre" : "", _tempFault ? ", Ist-Temperatur fehlt" : "");
}
