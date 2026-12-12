#include "HeizungsaktorModul.h"
#include <math.h>

HeizungsaktorModul openknxHeizungsaktorModul;

static inline uint8_t percentToRaw(uint8_t pct) { return (uint8_t)(((uint16_t)pct * 255 + 50) / 100); }

const std::string HeizungsaktorModul::name()
{
    return "Heizungsaktor";
}

const std::string HeizungsaktorModul::version()
{
    return "0.4";
}

// ---------------------------------------------------------------- Start

void HeizungsaktorModul::setup(bool configured)
{
    _g.configured = configured;
    if (configured)
    {
        _visible = min((uint8_t)HZA_CHANNELS, (uint8_t)ParamHZA_VisibleChannels);
        _frontControl = ParamHZA_FrontControl;
        _valveProtect = ParamHZA_ValveProtect;
        _summerObject = ParamHZA_SummerObject;
        _currentSend = ParamHZA_CurrentSend;
        _demandSend = ParamHZA_DemandSend;
        _g.pwmCycleSec = (uint32_t)constrain(ParamHZA_PwmCycle, 5, 60) * 60;
        _protectIntervalSec = (uint32_t)constrain(ParamHZA_ProtectDays, 1, 30) * 86400;
        _protectDurationSec = (uint32_t)constrain(ParamHZA_ProtectMinutes, 3, 15) * 60;
        _g.monitorSec = (uint32_t)ParamHZA_MonitorTime * 60;
        _manualTimeoutSec = (uint32_t)ParamHZA_ManualTimeout * 60;
        _statusCycleSec = (uint32_t)ParamHZA_StatusCycle * 60;
        _currentMinChange = max((uint16_t)5, (uint16_t)ParamHZA_CurrentMinChange);
        _currentCycleSec = (uint32_t)ParamHZA_CurrentCycle * 60;
        _spreadCool = constrain(ParamHZA_SpreadCool, 1.0f, 25.0f);
        _balancePauseSec = (uint32_t)constrain(ParamHZA_BalancePause, 2, 60) * 60;
        _runSec = (uint32_t)constrain(ParamHZA_RunMinutes, 20, 240) * 60;
    }
    _protectNextSec = _protectIntervalSec;

    // Raumregler
    _rg.configured = configured;
    if (configured)
    {
        _rooms = min((uint8_t)HZR_ChannelCount, (uint8_t)ParamHZR_VisibleRooms);
        _rg.monitorSec = (uint32_t)ParamHZR_TempMonitor * 60;
        _rg.cycleSec = (uint32_t)ParamHZR_OutputCycle * 60;
    }
    // 1-Wire-Fühler
    if (configured)
    {
        _sensors = min((uint8_t)HZA_WIRE_MAX, (uint8_t)ParamHZW_VisibleSensors);
        _wireCycleSec = (uint32_t)ParamHZW_SendCycle * 60;
        _wireChange = max((uint8_t)1, (uint8_t)ParamHZW_SendChange) / 10.0f;
        _supplySlot = ParamHZW_Supply;
        for (uint8_t _channelIndex = 0; _channelIndex < _sensors; _channelIndex++)
        {
            Sensor &s = _sensor[_channelIndex];
            s.active = ParamHZW_ChActive;
            s.offset = constrain(ParamHZW_ChOffset, -5.0f, 5.0f);
            // Seriennummer: 12 Hex-Zeichen, Leerzeichen und Striche werden überlesen
            const uint8_t *text = ParamHZW_ChAddress;
            uint8_t n = 0;
            for (uint8_t k = 0; k < 12 && text[k]; k++)
            {
                char c = toupper((char)text[k]);
                if (isxdigit(c)) s.serial[n++] = c;
            }
            s.serial[n] = 0;
            s.hasSerial = n == 12;
        }
        if (_sensors) _wire.begin();
    }

    for (uint8_t i = 0; i < HZR_ChannelCount; i++)
    {
        _room[i] = new HeizungsaktorRaum(i);
        _room[i]->setup(configured, i < _rooms);
    }

    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        _ch[i] = new HeizungsaktorKanal(i);
        _ch[i]->setup(configured, i < _visible);
    }

    _front.begin();
    _base.begin();
    _secMs = _fastMs = _slowMs = _lastChangeMs = _supplyChangeMs = millis();

    logInfoP("Kennung der Grundplatine: %.2f V (Heizungsaktor: etwa 1,65 V)", _base.baseIdVolt());
    if (!configured) logInfoP("Nicht programmiert: nur Handbetrieb an der Front (Taste HAND)");
}

void HeizungsaktorModul::processAfterStartupDelay()
{
    _g.afterStartup = true;
    _rg.afterStartup = true;
    _sendAll = true;
}

// ---------------------------------------------------------------- Hauptschleife

void HeizungsaktorModul::loop(bool configured)
{
    _base.keepAlive(); // ohne diesen Aufruf stellt der Zeitgeber die Wächter-Impulse ein

    uint32_t now = millis();
    while (now - _secMs >= 1000)
    {
        _secMs += 1000;
        _g.nowSec++;
    }

    if (_sensors) handleWire(now);

    if (_g.nowSec != _roomSec)
    {
        _roomSec = _g.nowSec;
        handleBalance();
        handleRooms();
    }

    handleMeasurement(now);

    if (now - _fastMs >= 10)
    {
        _fastMs = now;
        handleButtons(now);
    }

    if (now - _slowMs >= 50)
    {
        _slowMs = now;
        handleSupply(now);
        handleProtect();
        if (_g.manual && _manualTimeoutSec && (_g.nowSec - _manualSinceSec) >= _manualTimeoutSec) setManual(false);
        for (uint8_t i = 0; i < HZA_CHANNELS; i++)
            _ch[i]->update(_g);
        schedule(now);
        sendStatus(now);
        if (!_powerSave) updateLeds(now);
    }
}

void HeizungsaktorModul::processInputKo(GroupObject &ko)
{
    uint16_t asap = ko.asap();
    if (asap == HZA_KoSummer)
    {
        if (_summerObject) _g.summer = (bool)ko.value(DPT_Switch);
        return;
    }
    if (asap == HZA_KoRunStart)
    {
        startRun((bool)ko.value(DPT_Switch));
        return;
    }
    if (asap == HZA_KoFaultReset)
    {
        if ((bool)ko.value(DPT_Trigger)) resetFaults();
        return;
    }
    if (asap == HZW_KoScan)
    {
        if ((bool)ko.value(DPT_Trigger))
        {
            _wire.rescan();
            _announce = true;
        }
        return;
    }
    if (asap == HZR_KoHeatCool)
    {
        _rg.heatingByObject = (bool)ko.value(DPT_Switch);
        return;
    }
    int16_t room = HZR_KoCalcChannel(asap);
    if (room >= 0 && room < _rooms)
    {
        _rg.nowSec = _g.nowSec;
        _room[room]->processInputKo(ko, _rg);
        return;
    }
    int16_t channel = HZA_KoCalcChannel(asap);
    if (channel >= 0 && channel < _visible) _ch[channel]->processInputKo(ko, _g);
}

// ---------------------------------------------------------------- Messung und Überstrom

void HeizungsaktorModul::handleMeasurement(uint32_t now)
{
    uint16_t tripWord;
    if (_base.takeTrip(tripWord)) onTrip(tripWord, now);

    Hza::Measurement m;
    if (!_base.takeMeasurement(m)) return;

    bool enabled = _base.enabled();
    float rms = m.fineClipped ? m.rmsCoarse : m.rmsFine;
    float sq = rms * rms;

    // Rauschen des Messzweigs: gemessen, solange alle Kanäle aus sind, und quadratisch abgezogen
    if (enabled && !m.fineClipped && _base.outputs() == 0 && (now - _lastChangeMs) > 600)
    {
        _noiseSq = _noiseValid ? (_noiseSq * 0.9f + sq * 0.1f) : sq;
        _noiseValid = true;
    }
    float corrected = m.fineClipped ? sq : (sq - _noiseSq);
    _currentMa = enabled ? sqrtf(fmaxf(0, corrected)) : 0;
    _peakMa = enabled ? m.peak : 0;
    _clipped = m.fineClipped;
    _windowEndMs = m.endMillis;
    _zeroFine = m.zeroFine;
    _zeroCoarse = m.zeroCoarse;

    if (enabled && _base.outputs() && rms > HZA_RMS_LIMIT_MA) onOverloadRms(now);

    // Antriebserkennung: zwei Messfenster, die vollständig nach dem Einschalten liegen
    if (_detectCh >= 0 && (int32_t)(m.endMillis - HZA_WINDOW_MS - (_detectT0 + 150)) >= 0)
    {
        _detectSum += _currentMa;
        if (++_detectWindows >= 2)
        {
            HeizungsaktorKanal *ch = _ch[_detectCh];
            if (ch->energized && enabled && !_clipped)
            {
                float delta = _detectSum / 2 - _detectBase;
                ch->lastDeltaMa = delta;
                bool missing = delta < HZA_DETECT_MIN_MA;
                if (missing && !(ch->faults() & HZA_FAULT_MISSING))
                    logErrorP("Kanal %u: kein Stromanstieg beim Einschalten (%.1f mA) - Antrieb fehlt?", _detectCh + 1, delta);
                ch->fault(HZA_FAULT_MISSING, missing);
            }
            _detectCh = -1;
        }
    }
}

void HeizungsaktorModul::allOff(uint32_t now)
{
    _base.outputs(0);
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
        _ch[i]->energized = false;
    _detectCh = -1;
    _lastChangeMs = now;
}

void HeizungsaktorModul::penalize(uint8_t channel, uint32_t now)
{
    HeizungsaktorKanal *ch = _ch[channel];
    if (++ch->overloadCount >= 3)
    {
        ch->fault(HZA_FAULT_OVERLOAD, true);
        logErrorP("Kanal %u: dreimal Überstrom - Kanal gesperrt, bis die Störung zurückgesetzt wird", channel + 1);
    }
    else
        ch->blockedUntilMs = max((uint32_t)1, now + 1000);
}

// Spitzenwertschutz hat im Zeitgeber ausgelöst: alle Ausgänge sind bereits aus
void HeizungsaktorModul::onTrip(uint16_t word, uint32_t now)
{
    logErrorP("Überstrom (Spitzenwert über %u mA): alle Kanäle abgeschaltet", HZA_PEAK_LIMIT_MA);
    int8_t culprit = (_lastOnCh >= 0 && (now - _ch[_lastOnCh]->onSinceMs) < 5000) ? _lastOnCh : -1;
    allOff(now);
    if (culprit >= 0)
    {
        penalize(culprit, now);
        return;
    }
    // kein eindeutiger Verursacher: alle beteiligten Kanäle kurz sperren, nach drei Auslösungen in einer Minute dauerhaft
    if ((now - _tripWindowMs) > 60000)
    {
        _tripWindowMs = now;
        _tripCount = 0;
    }
    bool lock = ++_tripCount >= 3;
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        if (!(word >> i & 1)) continue;
        if (lock)
            _ch[i]->fault(HZA_FAULT_OVERLOAD, true);
        else
            _ch[i]->blockedUntilMs = max((uint32_t)1, now + 1000);
    }
}

// Effektivwert über der Grenze: den zuletzt eingeschalteten Kanal wieder abschalten
void HeizungsaktorModul::onOverloadRms(uint32_t now)
{
    int8_t latest = -1;
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
        if (_ch[i]->energized && (latest < 0 || (int32_t)(_ch[i]->onSinceMs - _ch[latest]->onSinceMs) > 0)) latest = i;
    if (latest < 0) return;
    logErrorP("Überstrom (Effektivwert über %u mA): Kanal %u abgeschaltet", HZA_RMS_LIMIT_MA, latest + 1);
    _ch[latest]->energized = false;
    _base.outputs(_base.outputs() & ~(1u << latest));
    if (_detectCh == latest) _detectCh = -1;
    _lastChangeMs = now;
    penalize(latest, now);
}

void HeizungsaktorModul::resetFaults()
{
    logInfoP("Störungen zurückgesetzt");
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        _ch[i]->fault(HZA_FAULT_MISSING | HZA_FAULT_OVERLOAD, false);
        _ch[i]->overloadCount = 0;
        _ch[i]->blockedUntilMs = 0;
    }
    _tripCount = 0;
}

// Gefundene Fühler den Plätzen aus der ETS zuordnen: zuerst nach Seriennummer, dann füllen
// Plätze ohne Seriennummer in aufsteigender Reihenfolge mit den übrigen Fühlern auf.
void HeizungsaktorModul::mapSensors()
{
    bool used[HZA_WIRE_MAX] = {};
    char text[13];
    for (uint8_t i = 0; i < _sensors; i++)
    {
        Sensor &s = _sensor[i];
        s.index = -1;
        if (!s.active || !s.hasSerial) continue;
        for (uint8_t k = 0; k < _wire.count(); k++)
        {
            _wire.serialText(k, text);
            if (!used[k] && strcmp(text, s.serial) == 0)
            {
                s.index = k;
                used[k] = true;
                break;
            }
        }
    }
    for (uint8_t i = 0; i < _sensors; i++)
    {
        Sensor &s = _sensor[i];
        if (!s.active || s.hasSerial) continue;
        int8_t best = -1;
        char bestText[13] = "";
        for (uint8_t k = 0; k < _wire.count(); k++)
        {
            if (used[k]) continue;
            _wire.serialText(k, text);
            if (best < 0 || strcmp(text, bestText) < 0)
            {
                best = k;
                strcpy(bestText, text);
            }
        }
        if (best >= 0)
        {
            s.index = best;
            used[best] = true;
        }
    }
}

void HeizungsaktorModul::handleWire(uint32_t now)
{
    _wire.loop(now);
    if (_wire.scanFinished())
    {
        mapSensors();
        if (_announce)
        {
            _announce = false;
            _announceIndex = 0;
            logInfoP("1-Wire: %u Fühler gefunden%s", _wire.count(), _wire.present() ? "" : " (DS2484 antwortet nicht)");
        }
    }
    // Seriennummern nacheinander als Text senden: "Nummer:Seriennummer"
    if (_announceIndex >= 0 && _g.afterStartup && (now - _announceMs) >= 500)
    {
        _announceMs = now;
        if (_announceIndex < _wire.count())
        {
            char text[15], serial[13];
            _wire.serialText(_announceIndex, serial);
            snprintf(text, sizeof(text), "%u:%s", _announceIndex + 1, serial);
            logInfoP("1-Wire-Fühler %s, %.1f °C", text, _wire.temperature(_announceIndex));
            KoHZW_Found.value(text, Dpt(16, 1));
            _announceIndex++;
        }
        else
            _announceIndex = -1;
    }

    if (_wireSec == _g.nowSec) return;
    _wireSec = _g.nowSec;
    for (uint8_t _channelIndex = 0; _channelIndex < HZA_WIRE_MAX; _channelIndex++)
    {
        Sensor &s = _sensor[_channelIndex];
        float t = NAN;
        if (_channelIndex < _sensors && s.active && s.index >= 0 && _wire.age(s.index, now) < 120000) t = _wire.temperature(s.index);
        s.temp = isnan(t) ? NAN : t + s.offset;
        _rg.wireTemp[_channelIndex] = s.temp;
        if (_channelIndex >= _sensors || !s.active || !_g.afterStartup) continue;

        bool cyclic = _wireCycleSec && (_g.nowSec - s.sentSec) >= _wireCycleSec;
        if (!isnan(s.temp) && (isnan(s.sent) || cyclic || fabsf(s.temp - s.sent) >= _wireChange))
        {
            KoHZW_ChTemp.value(s.temp, Dpt(9, 1));
            s.sent = s.temp;
            s.sentSec = _g.nowSec;
        }
        // Störung erst melden, wenn der Fühler 2 min nach dem Start noch fehlt
        bool fault = isnan(s.temp) && _g.nowSec > 120;
        if (s.sentFault != (int8_t)fault)
        {
            KoHZW_ChFault.value(fault, DPT_Alarm);
            s.sentFault = fault;
        }
    }

    // Spreizung: Vorlauf minus eigener Wert, für jeden Fühler außer dem Vorlauf selbst
    if (!_supplySlot || _supplySlot > _sensors || !_g.afterStartup) return;
    float supply = _rg.wireTemp[_supplySlot - 1];
    if (isnan(supply)) return;
    for (uint8_t _channelIndex = 0; _channelIndex < _sensors; _channelIndex++)
    {
        Sensor &s = _sensor[_channelIndex];
        if (_channelIndex == _supplySlot - 1 || !s.active || isnan(s.temp)) continue;
        float spread = supply - s.temp;
        bool cyclic = _wireCycleSec && (_g.nowSec - s.spreadSec) >= _wireCycleSec;
        if (isnan(s.sentSpread) || cyclic || fabsf(spread - s.sentSpread) >= _wireChange)
        {
            KoHZW_ChSpread.value(spread, Dpt(9, 2));
            s.sentSpread = spread;
            s.spreadSec = _g.nowSec;
        }
    }
}

// ---------------------------------------------------------------- Rücklauf und hydraulischer Abgleich
//
// Die Stellantriebe kennen nur auf und zu - der Durchfluss eines Kreises lässt sich nicht drosseln.
// Abgeglichen wird deshalb über die Zeit: Ist ein Kreis durchgewärmt (Spreizung unter dem Sollwert),
// schließt sein Ventil für eine Pause und lässt das Wasser den längeren Kreisen.

void HeizungsaktorModul::startRun(bool on)
{
    if (on == _g.measureRun) return;
    if (on)
    {
        if (!_supplySlot)
        {
            logErrorP("Messlauf nicht möglich: kein Vorlauf-Fühler gewählt (1-Wire, Allgemein)");
            return;
        }
        for (uint8_t i = 0; i < HZA_CHANNELS; i++)
        {
            _ch[i]->runSum = 0;
            _ch[i]->runCount = 0;
            _ch[i]->hint = -1;
        }
        _runStartSec = _g.nowSec;
        _g.measureRun = true;
        logInfoP("Abgleich-Messlauf gestartet: alle Kreise mit Rücklauf-Fühler bleiben %u min offen", (unsigned)(_runSec / 60));
    }
    else
    {
        _g.measureRun = false;
        logInfoP("Abgleich-Messlauf abgebrochen");
    }
}

void HeizungsaktorModul::finishRun()
{
    _g.measureRun = false;
    logInfoP("Abgleich-Messlauf beendet. Empfohlener Durchfluss je Kreis in %% des jetzigen (unter 100 = Ventil weiter zudrehen):");
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        HeizungsaktorKanal *ch = _ch[i];
        if (!ch->active() || !ch->returnSensor()) continue;
        if (ch->runCount < 120)
        {
            logInfoP("Kanal %2u: kein Ergebnis (Fühler oder Vorlauf ohne brauchbaren Wert)", i + 1);
            continue;
        }
        float spread = ch->runSum / ch->runCount;
        float target = ch->cooling() ? _spreadCool : ch->spreadTarget();
        // gleiche Wärmeleistung vorausgesetzt gilt Durchfluss x Spreizung = konstant
        float percent = constrain(spread / target * 100.0f, 10.0f, 250.0f);
        ch->hint = (int16_t)lroundf(percent);
        logInfoP("Kanal %2u: Spreizung %.1f K (Soll %.1f K) -> Durchfluss auf etwa %d %%", i + 1, spread, target, ch->hint);
    }
}

void HeizungsaktorModul::handleBalance()
{
    float supply = _supplySlot ? _rg.wireTemp[_supplySlot - 1] : NAN;

    if (_g.measureRun && (_g.nowSec - _runStartSec) >= _runSec) finishRun();
    bool runTail = _g.measureRun && (_g.nowSec - _runStartSec) + 600 >= _runSec; // gewertet werden die letzten 10 min

    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        HeizungsaktorKanal *ch = _ch[i];
        uint8_t slot = ch->returnSensor();
        if (!ch->active() || !slot)
        {
            ch->rtlBlock = ch->balanceBlock = false;
            continue;
        }
        float ret = _rg.wireTemp[slot - 1];
        bool cooling = ch->cooling();
        float spread = cooling ? (ret - supply) : (supply - ret); // NAN, wenn ein Wert fehlt
        // Abgleich nur, wenn die Anlage wirklich Wärme bzw. Kälte liefert
        bool plausible = !isnan(spread) && (cooling ? supply <= 21.0f : supply >= 24.0f);

        // Rücklaufbegrenzung (nur Heizen): schließen am Grenzwert, wieder öffnen 2 K darunter
        if (ch->returnLimit() <= 0 || cooling || isnan(ret))
            ch->rtlBlock = false;
        else if (ret >= ch->returnLimit())
            ch->rtlBlock = true;
        else if (ret <= ch->returnLimit() - 2.0f)
            ch->rtlBlock = false;

        // Messlauf: Spreizung bei offenem Ventil mitteln
        if (runTail && plausible && ch->valveOpen())
        {
            ch->runSum += spread;
            ch->runCount++;
        }

        // selbsttätiger Abgleich
        float target = cooling ? _spreadCool : ch->spreadTarget();
        if (!ch->balance() || _g.measureRun || !plausible)
            ch->balanceBlock = false;
        else if (!ch->balanceBlock)
        {
            // erst urteilen, wenn das Ventil 3 min offen ist und das Wasser den Fühler erreicht hat
            uint32_t open = ch->openSinceSec();
            if (open && (_g.nowSec - open) >= 180 && !ch->forcedOpen() && spread < target)
            {
                // Pause so lang, dass der Anteil der offenen Zeit etwa Spreizung / Soll-Spreizung beträgt
                float pause = (float)(_g.nowSec - open) * (target - spread) / max(0.5f, spread);
                ch->balancePauseSec = (uint32_t)constrain(pause, 120.0f, (float)_balancePauseSec);
                ch->balanceBlock = true;
                ch->balanceSinceSec = _g.nowSec;
            }
        }
        else if ((_g.nowSec - ch->balanceSinceSec) >= ch->balancePauseSec)
            ch->balanceBlock = false;

        // freigegebener Anteil der angeforderten Zeit (gleitend über etwa 2 h)
        if (ch->value() > 0 && !ch->forcedOpen())
        {
            ch->demandSec++;
            if (!ch->rtlBlock && !ch->balanceBlock) ch->allowedSec++;
            if (ch->demandSec >= 7200)
            {
                ch->demandSec /= 2;
                ch->allowedSec /= 2;
            }
        }
    }
}

// Raumregler: einmal je Sekunde rechnen und die Stellwerte auf die Kanäle dieses Aktors geben.
// Wirken mehrere Räume auf denselben Kanal, gilt der höchste Stellwert.
void HeizungsaktorModul::handleRooms()
{
    if (!_rooms) return;
    _rg.nowSec = _g.nowSec;
    bool on[HZA_CHANNELS] = {}, cooling[HZA_CHANNELS] = {};
    uint8_t value[HZA_CHANNELS] = {};
    _heatDemand = _coolDemand = false;
    for (uint8_t r = 0; r < _rooms; r++)
    {
        HeizungsaktorRaum *room = _room[r];
        if (!room->active()) continue;
        room->loop(_rg);
        if (room->heatDemand()) _heatDemand = true;
        if (room->coolDemand()) _coolDemand = true;
        for (uint8_t i = 0; i < HZA_ROOM_OUTPUTS; i++)
        {
            uint8_t c = room->outputChannel(i);
            if (!c) continue;
            c--;
            on[c] = true;
            if (room->outputValue(i) > value[c])
            {
                value[c] = room->outputValue(i);
                cooling[c] = room->cooling();
            }
        }
    }
    for (uint8_t c = 0; c < HZA_CHANNELS; c++)
        _ch[c]->regulate(on[c], value[c], cooling[c]);
}

// Rückmeldung der Basis: fehlt die Netzspannung am Netzteil oder hat der Wächter abgeschaltet, sind alle Ausgänge gesperrt
void HeizungsaktorModul::handleSupply(uint32_t now)
{
    bool enabled = _base.enabled();
    if (enabled == _supplyOk)
    {
        _supplyChangeMs = now;
        return;
    }
    if ((now - _supplyChangeMs) < 300) return;
    _supplyOk = enabled;
    _supplyChangeMs = now;
    logInfoP(enabled ? "Grundplatine bereit" : "Grundplatine gesperrt: Netzteil ohne Spannung oder Wächter hat abgeschaltet");
    // nach der Rückkehr gestaffelt neu einschalten
    allOff(now);
}

// ---------------------------------------------------------------- Ausgänge

void HeizungsaktorModul::schedule(uint32_t now)
{
    if (!_supplyOk)
    {
        if (_base.outputs()) allOff(now);
        return;
    }
    if (_detectCh >= 0)
    {
        if ((now - _detectT0) < 2000) return; // Messung läuft, solange nichts anderes schalten
        _detectCh = -1;
    }

    // Ausschalten sofort und für alle Kanäle zugleich
    uint16_t word = _base.outputs();
    bool changed = false;
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        HeizungsaktorKanal *ch = _ch[i];
        if (ch->energized && (now - ch->onSinceMs) > 60000) ch->overloadCount = 0;
        if (ch->energized && !ch->wantEnergized())
        {
            ch->energized = false;
            word &= ~(1u << i);
            changed = true;
        }
    }
    if (changed)
    {
        _base.outputs(word);
        _lastChangeMs = now;
        return;
    }

    // Einschalten gestaffelt: ein Kanal je Schritt, und nicht in einen hohen Einschaltstrom hinein
    if ((now - _lastChangeMs) < HZA_SWITCH_GAP_MS) return;
    if (_currentMa > HZA_INRUSH_LIMIT_MA) return;
    if (!_noiseValid && (now - _lastChangeMs) < 1500) return; // erst das Rauschen des Messzweigs erfassen
    bool cleanWindow = (int32_t)(_windowEndMs - HZA_WINDOW_MS - _lastChangeMs) >= 0;
    for (uint8_t n = 0; n < HZA_CHANNELS; n++)
    {
        uint8_t i = (_roundRobin + n) % HZA_CHANNELS;
        HeizungsaktorKanal *ch = _ch[i];
        if (ch->energized || !ch->wantEnergized()) continue;
        if (ch->blockedUntilMs)
        {
            if ((int32_t)(now - ch->blockedUntilMs) < 0) continue;
            ch->blockedUntilMs = 0;
        }
        bool detect = ch->detect() && _noiseValid && !_clipped;
        if (detect && !cleanWindow) return; // auf ein ungestörtes Messfenster als Bezug warten
        ch->energized = true;
        ch->onSinceMs = now;
        _base.outputs(word | (1u << i));
        _lastChangeMs = now;
        _lastOnCh = i;
        _roundRobin = i + 1;
        if (detect)
        {
            _detectCh = i;
            _detectT0 = now;
            _detectBase = _currentMa;
            _detectSum = 0;
            _detectWindows = 0;
        }
        return;
    }
}

// Ventilschutz: alle paar Tage jedes Ventil nacheinander für einige Minuten öffnen
void HeizungsaktorModul::handleProtect()
{
    if (!_g.configured || !_valveProtect)
    {
        _g.protectChannel = -1;
        return;
    }
    if (!_protectRunning && _g.nowSec >= _protectNextSec)
    {
        _protectRunning = true;
        _protectStartSec = _g.nowSec;
        _protectNextSec = _g.nowSec + _protectIntervalSec;
        logInfoP("Ventilschutz beginnt");
    }
    if (_protectRunning)
    {
        uint32_t index = (_g.nowSec - _protectStartSec) / _protectDurationSec;
        if (index >= _visible)
        {
            _protectRunning = false;
            _g.protectChannel = -1;
        }
        else
            _g.protectChannel = (int8_t)index;
    }
}

// ---------------------------------------------------------------- Front

void HeizungsaktorModul::setManual(bool on)
{
    if (_g.manual == on) return;
    _g.manual = on;
    _manualSinceSec = _g.nowSec;
    if (!on)
        for (uint8_t i = 0; i < HZA_CHANNELS; i++)
            _ch[i]->manualClear();
    logInfoP(on ? "Handbetrieb ein" : "Handbetrieb aus");
}

void HeizungsaktorModul::handleButtons(uint32_t now)
{
    uint16_t raw = _front.buttons();
    bool stable = raw == _btnPrev;
    _btnPrev = raw;
    if (!stable) return;
    uint16_t pressed = raw & ~_btnState, released = ~raw & _btnState;
    _btnState = raw;
    if (_powerSave || (_g.configured && !_frontControl)) return;

    // HAND kurz: Handbetrieb ein/aus; HAND 3 s halten: Störungen zurücksetzen
    if (pressed & 1)
    {
        _handDownMs = now;
        _handLongDone = false;
    }
    if ((raw & 1) && !_handLongDone && (now - _handDownMs) >= 3000)
    {
        _handLongDone = true;
        resetFaults();
    }
    if ((released & 1) && !_handLongDone) setManual(!_g.manual);

    if (!_g.manual) return;
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        if (!(pressed >> (i + 1) & 1) || !_ch[i]->active()) continue;
        _ch[i]->manualToggle();
        _manualSinceSec = _g.nowSec;
    }
}

void HeizungsaktorModul::updateLeds(uint32_t now)
{
    const uint8_t H = HZA_LED_LEVEL;
    bool blink = (now / 400) & 1;

    // NETZ: grün = bereit, blau = bereit, aber noch nicht programmiert, rot = Grundplatine gesperrt
    if (!_supplyOk)
        _front.led(0, H, 0, 0);
    else if (_g.configured)
        _front.led(0, 0, H, 0);
    else
        _front.led(0, 0, 0, H);

    // HAND: gelb = Handbetrieb
    if (_g.manual)
        _front.led(1, H, H / 2, 0);
    else
        _front.led(1, 0, 0, 0);

    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        HeizungsaktorKanal *ch = _ch[i];
        uint8_t r = 0, g = 0, b = 0;
        if (ch->active())
        {
            if (_g.manual && ch->manualState())
            {
                r = ch->valveOpen() ? H : H / 4;
                g = r / 2;
            }
            else if (ch->valveOpen() && ch->cooling())
            {
                g = H / 2; // türkis = Ventil offen, Kühlbetrieb
                b = H;
            }
            else if (ch->valveOpen())
                g = H;
            else if (ch->value() > 0)
                g = H / 5; // Stellwert über 0, gerade Pause im Takt
            else if (ch->locked())
                b = H / 2;

            if ((ch->faults() & HZA_FAULT_OVERLOAD) || ((ch->faults() & HZA_FAULT_MISSING) && blink))
            {
                r = blink ? H : 0;
                g = 0;
                b = 0;
            }
        }
        _front.led(2 + i, r, g, b);
    }
    _front.show();
}

// ---------------------------------------------------------------- Rückmeldungen

void HeizungsaktorModul::sendStatus(uint32_t now)
{
    if (!_g.configured || !_g.afterStartup) return;

    bool force = _sendAll;
    if (_statusCycleSec && (_g.nowSec - _statusSentSec) >= _statusCycleSec) force = true;
    if (force) _statusSentSec = _g.nowSec;
    _sendAll = false;

    uint8_t maxValue = 0;
    bool anyFault = !_supplyOk, anyEmergency = false, heat = false;
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        HeizungsaktorKanal *ch = _ch[i];
        ch->sendStatus(_g, force);
        ch->sendBalance(_g, force);
        if (!ch->active()) continue;
        if (ch->value() > maxValue) maxValue = ch->value();
        if (ch->value() > 0 && !ch->cooling()) heat = true;
        if (ch->faults()) anyFault = true;
        if (ch->emergency()) anyEmergency = true;
    }

    if (force)
    {
        if (_demandSend)
        {
            KoHZA_Demand.value(heat, DPT_Switch);
            KoHZA_MaxValue.value(percentToRaw(maxValue), Dpt(5, 10));
        }
        KoHZA_FaultAny.value(anyFault, DPT_Alarm);
        KoHZA_FaultSupply.value(!_supplyOk, DPT_Alarm);
        if (_frontControl) KoHZA_ManualActive.value(_g.manual, DPT_Switch);
        if (_g.monitorSec) KoHZA_EmergencyActive.value(anyEmergency, DPT_Alarm);
    }
    else
    {
        if (_demandSend)
        {
            KoHZA_Demand.valueCompare(heat, DPT_Switch);
            KoHZA_MaxValue.valueCompare(percentToRaw(maxValue), Dpt(5, 10));
        }
        KoHZA_FaultAny.valueCompare(anyFault, DPT_Alarm);
        KoHZA_FaultSupply.valueCompare(!_supplyOk, DPT_Alarm);
        if (_frontControl) KoHZA_ManualActive.valueCompare(_g.manual, DPT_Switch);
        if (_g.monitorSec) KoHZA_EmergencyActive.valueCompare(anyEmergency, DPT_Alarm);
    }

    if (_sentRun != (int8_t)_g.measureRun || force)
    {
        KoHZA_RunActive.value(_g.measureRun, DPT_Switch);
        _sentRun = _g.measureRun;
    }

    if (_rooms)
    {
        if (force)
        {
            KoHZR_CoolDemand.value(_coolDemand, DPT_Switch);
            KoHZR_HeatDemand.value(_heatDemand, DPT_Switch);
        }
        else
        {
            KoHZR_CoolDemand.valueCompare(_coolDemand, DPT_Switch);
            KoHZR_HeatDemand.valueCompare(_heatDemand, DPT_Switch);
        }
    }

    // Summenstrom: bei Änderung (höchstens alle 2 s) und zyklisch
    if (_currentSend)
    {
        bool cyclic = _currentCycleSec && (_g.nowSec - _currentSentSec) >= _currentCycleSec;
        bool change = fabsf(_currentMa - _currentSent) >= _currentMinChange && (now - _currentSentMs) >= 2000 && _detectCh < 0;
        if (!_currentSentOnce || cyclic || change)
        {
            KoHZA_TotalCurrent.value(roundf(_currentMa), DPT_Value_Curr);
            _currentSent = _currentMa;
            _currentSentSec = _g.nowSec;
            _currentSentMs = now;
            _currentSentOnce = true;
        }
    }
}

// ---------------------------------------------------------------- Busausfall und Speicher

void HeizungsaktorModul::savePower()
{
    // Die Front wird vom Bus versorgt: Lichtpunkte aus, damit die Energie zum Speichern reicht.
    // Die Ausgänge schaltet der Wächter der Basis ab, sobald die Front stehen bleibt.
    _powerSave = true;
    _front.dark();
}

bool HeizungsaktorModul::restorePower()
{
    _powerSave = false;
    return true;
}

uint16_t HeizungsaktorModul::flashSize()
{
    return 2 + HZA_CHANNELS + HZR_ChannelCount * 9;
}

void HeizungsaktorModul::writeFlash()
{
    openknx.flash.writeByte(HZA_FLASH_VERSION);
    openknx.flash.writeByte(HZA_CHANNELS);
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
        openknx.flash.writeByte(_ch[i] ? _ch[i]->inputValue() : 0);
    // je Raum: Basis-Sollwert, Sollwertverschiebung, Betriebsmodus
    for (uint8_t i = 0; i < HZR_ChannelCount; i++)
    {
        openknx.flash.writeFloat(_room[i] ? _room[i]->base() : 21.0f);
        openknx.flash.writeFloat(_room[i] ? _room[i]->shift() : 0.0f);
        openknx.flash.writeByte(_room[i] ? _room[i]->mode() : 1);
    }
}

void HeizungsaktorModul::readFlash(const uint8_t *data, const uint16_t size)
{
    if (size < 2 + HZA_CHANNELS + HZR_ChannelCount * 9) return;
    if (openknx.flash.readByte() != HZA_FLASH_VERSION) return;
    if (openknx.flash.readByte() != HZA_CHANNELS) return;
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        uint8_t value = openknx.flash.readByte();
        if (_ch[i]) _ch[i]->restoreInput(value);
    }
    for (uint8_t i = 0; i < HZR_ChannelCount; i++)
    {
        float base = openknx.flash.readFloat();
        float shift = openknx.flash.readFloat();
        uint8_t mode = openknx.flash.readByte();
        if (_room[i]) _room[i]->restore(base, shift, mode);
    }
}

// ---------------------------------------------------------------- Konsole (USB)

void HeizungsaktorModul::showHelp()
{
    openknx.console.printHelpLine("hza", "Zustand des Heizungsaktors anzeigen");
    openknx.console.printHelpLine("hza reset", "Störungen zurücksetzen");
    openknx.console.printHelpLine("hza abgleich", "Abgleich-Messlauf starten; hza abgleich stop bricht ab");
    openknx.console.printHelpLine("hza wire", "1-Wire-Fühler neu suchen und anzeigen");
    openknx.console.printHelpLine("hza hand", "Handbetrieb ein/aus");
    openknx.console.printHelpLine("hza <1-12>", "im Handbetrieb: Ventil des Kanals auf/zu");
}

void HeizungsaktorModul::printStatus()
{
    logInfoP("Grundplatine %s, Strom %.0f mA eff (Spitze %.0f mA, %s), Nullpunkt %u/%u, Rauschen %.1f mA",
             _supplyOk ? "bereit" : "GESPERRT", _currentMa, _peakMa, _clipped ? "grob" : "fein", _zeroFine, _zeroCoarse, sqrtf(_noiseSq));
    logInfoP("Handbetrieb %u, Sommer %u, Ventilschutz-Kanal %d, Ausgänge 0x%03X", _g.manual, _g.summer, _g.protectChannel + 1, _base.outputs());
    for (uint8_t i = 0; i < HZA_CHANNELS; i++)
    {
        HeizungsaktorKanal *ch = _ch[i];
        if (!ch->active()) continue;
        logInfoP("Kanal %2u: Stellwert %3u %%, Ventil %s, Ausgang %u, Störung %u, Stromanstieg %.1f mA%s%s",
                 i + 1, ch->value(), ch->valveOpen() ? "auf" : "zu ", ch->energized, ch->faults(), ch->lastDeltaMa,
                 ch->emergency() ? ", Notbetrieb" : "", ch->locked() ? ", gesperrt" : "");
        if (ch->returnSensor())
            logInfoP("          Rücklauf %.1f °C%s%s, freigegeben %u %%, Messlauf-Empfehlung %d %%", _rg.wireTemp[ch->returnSensor() - 1],
                     ch->rtlBlock ? ", Rücklaufbegrenzung" : "", ch->balanceBlock ? ", Abgleich-Pause" : "",
                     ch->demandSec ? (unsigned)(ch->allowedSec * 100 / ch->demandSec) : 100, ch->hint);
    }
    for (uint8_t i = 0; i < _rooms; i++)
        _room[i]->print();
    for (uint8_t i = 0; i < _sensors; i++)
        if (_sensor[i].active) logInfoP("Fühler %u: %.1f °C%s", i + 1, _sensor[i].temp, _sensor[i].index < 0 ? " (nicht gefunden)" : "");
}

bool HeizungsaktorModul::processCommand(const std::string cmd, bool diagnoseKo)
{
    if (cmd.substr(0, 3) != "hza") return false;
    if (cmd == "hza")
        printStatus();
    else if (cmd == "hza abgleich")
        startRun(true);
    else if (cmd == "hza abgleich stop")
        startRun(false);
    else if (cmd == "hza wire")
    {
        if (!_sensors) logInfoP("1-Wire ist in der ETS nicht eingeschaltet (Anzahl der Fühler = 0)");
        _wire.rescan();
        _announce = true;
    }
    else if (cmd == "hza reset")
        resetFaults();
    else if (cmd == "hza hand")
        setManual(!_g.manual);
    else if (cmd.length() >= 5 && cmd.length() <= 6)
    {
        int channel = atoi(cmd.substr(4).c_str());
        if (channel < 1 || channel > HZA_CHANNELS || !_g.manual)
            logInfoP("Kanal 1-12 angeben; nur im Handbetrieb (hza hand)");
        else
        {
            _ch[channel - 1]->manualToggle();
            _manualSinceSec = _g.nowSec;
        }
    }
    else
        return false;
    return true;
}
