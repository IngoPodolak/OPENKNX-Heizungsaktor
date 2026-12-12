#include "HeizungsaktorKanal.h"

// DPT 5.001 wird hier bewusst roh behandelt: 0..255 auf dem Bus entsprechen 0..100 %
static inline uint8_t rawToPercent(uint8_t raw) { return (uint8_t)(((uint16_t)raw * 100 + 127) / 255); }
static inline uint8_t percentToRaw(uint8_t pct) { return (uint8_t)(((uint16_t)pct * 255 + 50) / 100); }

HeizungsaktorKanal::HeizungsaktorKanal(uint8_t index)
{
    _channelIndex = index;
}

const std::string HeizungsaktorKanal::name()
{
    return "HZA-Kanal";
}

void HeizungsaktorKanal::setup(bool configured, bool visible)
{
    if (!configured)
    {
        // nicht programmiert: alle Kanäle als stromlos geschlossene Antriebe, nur Handbedienung
        _active = true;
        _switchInput = false;
        _valveNO = false;
        _detect = false;
        _statusSend = false;
        _lockUse = false;
        _start = 0;
        _input = 0;
        return;
    }
    _active = visible && ParamHZA_ChActive;
    _switchInput = ParamHZA_ChInput;
    _valveNO = ParamHZA_ChValve;
    _detect = ParamHZA_ChDetect;
    _statusSend = ParamHZA_ChStatusSend;
    _lockUse = ParamHZA_ChLockUse;
    _start = ParamHZA_ChStart;
    _emergencyValue = min((uint8_t)100, (uint8_t)ParamHZA_ChEmergencyValue);
    _lockValue = min((uint8_t)100, (uint8_t)ParamHZA_ChLockValue);
    _returnSensor = min((uint8_t)16, (uint8_t)ParamHZA_ChReturnSensor);
    _balance = _returnSensor && ParamHZA_ChBalance;
    _spreadTarget = constrain(ParamHZA_ChSpreadTarget, 1.0f, 25.0f);
    _returnLimit = constrain(ParamHZA_ChReturnLimit, 0.0f, 70.0f);
    _input = (_start == 1) ? _emergencyValue : 0;
}

void HeizungsaktorKanal::regulate(bool on, uint8_t value, bool cooling)
{
    _regulated = on;
    _regValue = min((uint8_t)100, value);
    _cooling = cooling;
}

void HeizungsaktorKanal::restoreInput(uint8_t value)
{
    if (_start == 2 && !_hasTelegram) _input = min((uint8_t)100, value);
}

void HeizungsaktorKanal::processInputKo(GroupObject &ko, const HzaGlobal &g)
{
    if (!_active) return;
    switch (HZA_KoCalcIndex(ko.asap()))
    {
        case HZA_KoChValue:
            if (_switchInput) break;
            _input = rawToPercent(ko.valueRef()[0]);
            _hasTelegram = true;
            _lastTelegramSec = g.nowSec;
            logDebugP("Stellwert %u %%", _input);
            break;
        case HZA_KoChSwitch:
            if (!_switchInput) break;
            _input = (bool)ko.value(DPT_Switch) ? 100 : 0;
            _hasTelegram = true;
            _lastTelegramSec = g.nowSec;
            logDebugP("Schalten %u", _input ? 1 : 0);
            break;
        case HZA_KoChLock:
            if (!_lockUse) break;
            _locked = (bool)ko.value(DPT_Switch);
            logDebugP("Sperre %u", _locked);
            break;
    }
}

void HeizungsaktorKanal::update(const HzaGlobal &g)
{
    if (!_active)
    {
        _value = 0;
        _open = false;
        _want = false;
        _emergency = false;
        return;
    }

    // Überwachung: bleibt der Stellwert länger als die eingestellte Zeit aus, gilt der Notwert
    // (entfällt, wenn ein Raumregler den Kanal führt - der überwacht seine Ist-Temperatur selbst)
    _emergency = !_regulated && g.configured && g.monitorSec > 0 && (g.nowSec - _lastTelegramSec) > g.monitorSec;

    // Rangfolge: Handbetrieb, Ventilschutz, Sperre, Raumregler, Sommerbetrieb, Notbetrieb, Stellwert vom Bus
    _forced = true;
    if (g.manual && _manual)
        _value = (_manual == 2) ? 100 : 0;
    else if (g.protectChannel == (int8_t)_channelIndex)
        _value = 100;
    else if (g.measureRun && _returnSensor)
        _value = 100;
    else
        _forced = false;

    if (_forced)
    {
    }
    else if (_lockUse && _locked)
        _value = _lockValue;
    else if (_regulated)
        _value = _regValue;
    else if (g.summer)
        _value = 0;
    else if (_emergency)
        _value = _emergencyValue;
    else
        _value = _input;

    // Pulsweitenmodulation über die Zykluszeit; die Kanäle sind gegeneinander versetzt,
    // damit nicht alle Antriebe gleichzeitig einschalten
    if (_value == 0)
        _open = false;
    else if (_value >= 100)
        _open = true;
    else
    {
        uint32_t cycle = max((uint32_t)60, g.pwmCycleSec);
        uint32_t pos = (g.nowSec + (uint32_t)_channelIndex * cycle / HZA_ChannelCount) % cycle;
        _open = pos < (cycle * _value / 100);
    }

    // Rücklaufbegrenzung und Abgleich schließen das Ventil vorübergehend; der Stellwert bleibt bestehen
    if (!_forced && (rtlBlock || balanceBlock)) _open = false;
    if (!_open)
        _openSinceSec = 0;
    else if (!_openSinceSec)
        _openSinceSec = max((uint32_t)1, g.nowSec);

    // stromlos geschlossen: Strom = Ventil auf; stromlos offen: Strom = Ventil zu
    _want = _open != _valveNO;
    if (_faults & HZA_FAULT_OVERLOAD) _want = false;
}

void HeizungsaktorKanal::fault(uint8_t mask, bool on)
{
    if (on)
        _faults |= mask;
    else
        _faults &= ~mask;
}

void HeizungsaktorKanal::manualToggle()
{
    // erster Druck: Ventil auf, danach abwechselnd zu / auf
    _manual = (_manual == 2) ? 1 : 2;
}

void HeizungsaktorKanal::sendBalance(const HzaGlobal &g, bool force)
{
    if (!g.configured || !g.afterStartup || !_active || !_returnSensor) return;
    bool block = rtlBlock || balanceBlock;
    if (force || _sentBlock != (int8_t)block)
    {
        KoHZA_ChReturnBlock.value(block, DPT_Switch);
        _sentBlock = block;
    }
    // freigegebener Anteil: wie viel der angeforderten Zeit das Ventil offen bleiben durfte
    if (demandSec >= 600)
    {
        uint8_t share = (uint8_t)(allowedSec * 100 / demandSec);
        if (force || _sentShare == 255 || abs((int)share - (int)_sentShare) >= 3)
        {
            KoHZA_ChBalanceShare.value((uint8_t)(((uint16_t)share * 255 + 50) / 100), Dpt(5, 10));
            _sentShare = share;
        }
    }
    if (hint >= 0 && (force || hint != _sentHint))
    {
        KoHZA_ChBalanceHint.value((uint8_t)min((int16_t)255, hint), Dpt(5, 10));
        _sentHint = hint;
    }
}

void HeizungsaktorKanal::sendStatus(const HzaGlobal &g, bool force)
{
    if (!g.configured || !g.afterStartup || !_active) return;

    if (_statusSend)
    {
        uint8_t raw = percentToRaw(_value);
        bool open = _value > 0;
        if (force)
        {
            KoHZA_ChStatusValue.value(raw, Dpt(5, 10));
            KoHZA_ChStatusOpen.value(open, DPT_Switch);
        }
        else
        {
            KoHZA_ChStatusValue.valueCompare(raw, Dpt(5, 10));
            KoHZA_ChStatusOpen.valueCompare(open, DPT_Switch);
        }
    }

    bool f = _faults != 0;
    if (force || _sentFault != (uint8_t)f)
    {
        KoHZA_ChFault.value(f, DPT_Alarm);
        _sentFault = f;
    }
}
