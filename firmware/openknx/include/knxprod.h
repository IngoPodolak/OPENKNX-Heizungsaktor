#pragma once


#define paramDelay(time) (uint32_t)( \
            (time & 0xC000) == 0xC000 ? (time & 0x3FFF) * 100 : \
            (time & 0xC000) == 0x0000 ? (time & 0x3FFF) * 1000 : \
            (time & 0xC000) == 0x4000 ? (time & 0x3FFF) * 60000 : \
            (time & 0xC000) == 0x8000 ? ((time & 0x3FFF) > 1000 ? 3600000 : \
                                         (time & 0x3FFF) * 3600000 ) : 0 )
                                             
#define ETS_ModuleId_NONE 0
#define ETS_ModuleId_BASE 1
#define ETS_ModuleId_UCT 2
#define ETS_ModuleId_HZA 3
#define ETS_ModuleId_HZR 4
#define ETS_ModuleId_HZW 5
#define MAIN_FirmwareName "Heizungsaktor HZA-12"
#define MAIN_OpenKnxId 0xAF
#define MAIN_ApplicationNumber 18
#define MAIN_ApplicationVersion 5
#define MAIN_ApplicationEncoding iso-8859-15
#define MAIN_ParameterSize 1274
#define MAIN_MaxKoNumber 1159
#define MAIN_OrderNumber "HZA-12"
#define BASE_ModuleVersion 25
#define UCT_ModuleVersion 5
#define HZA_ModuleVersion 4
#define HZR_ModuleVersion 4
#define HZW_ModuleVersion 4
// Parameter with single occurrence


#define BASE_StartupDelayBase                     0      // 2 Bits, Bit 7-6
#define     BASE_StartupDelayBaseMask 0xC0
#define     BASE_StartupDelayBaseShift 6
#define BASE_StartupDelayTime                     0      // 14 Bits, Bit 13-0
#define     BASE_StartupDelayTimeMask 0x3FFF
#define     BASE_StartupDelayTimeShift 0
#define BASE_HeartbeatDelayBase                   2      // 2 Bits, Bit 7-6
#define     BASE_HeartbeatDelayBaseMask 0xC0
#define     BASE_HeartbeatDelayBaseShift 6
#define BASE_HeartbeatDelayTime                   2      // 14 Bits, Bit 13-0
#define     BASE_HeartbeatDelayTimeMask 0x3FFF
#define     BASE_HeartbeatDelayTimeShift 0
#define BASE_Timezone                             4      // 5 Bits, Bit 7-3
#define     BASE_TimezoneMask 0xF8
#define     BASE_TimezoneShift 3
#define BASE_CombinedTimeDate                     4      // 1 Bit, Bit 2
#define     BASE_CombinedTimeDateMask 0x04
#define     BASE_CombinedTimeDateShift 2
#define BASE_SummertimeAll                        4      // 2 Bits, Bit 1-0
#define     BASE_SummertimeAllMask 0x03
#define     BASE_SummertimeAllShift 0
#define BASE_SummertimeDE                         4      // 2 Bits, Bit 1-0
#define     BASE_SummertimeDEMask 0x03
#define     BASE_SummertimeDEShift 0
#define BASE_SummertimeWorld                      4      // 2 Bits, Bit 1-0
#define     BASE_SummertimeWorldMask 0x03
#define     BASE_SummertimeWorldShift 0
#define BASE_SummertimeKO                         4      // 2 Bits, Bit 1-0
#define     BASE_SummertimeKOMask 0x03
#define     BASE_SummertimeKOShift 0
#define BASE_TimezoneCustom                       5      // char*, 63 Byte
#define     BASE_TimezoneCustomLength 63
#define BASE_Latitude                            69      // float (4 Byte)
#define BASE_Longitude                           73      // float (4 Byte)
#define BASE_Diagnose                            78      // 1 Bit, Bit 7
#define     BASE_DiagnoseMask 0x80
#define     BASE_DiagnoseShift 7
#define BASE_Watchdog                            78      // 1 Bit, Bit 6
#define     BASE_WatchdogMask 0x40
#define     BASE_WatchdogShift 6
#define BASE_ReadTimeDate                        78      // 1 Bit, Bit 5
#define     BASE_ReadTimeDateMask 0x20
#define     BASE_ReadTimeDateShift 5
#define BASE_HeartbeatExtended                   78      // 1 Bit, Bit 4
#define     BASE_HeartbeatExtendedMask 0x10
#define     BASE_HeartbeatExtendedShift 4
#define BASE_InternalTime                        78      // 1 Bit, Bit 3
#define     BASE_InternalTimeMask 0x08
#define     BASE_InternalTimeShift 3
#define BASE_ManualSave                          78      // 3 Bits, Bit 2-0
#define     BASE_ManualSaveMask 0x07
#define     BASE_ManualSaveShift 0
#define BASE_PeriodicSave                        79      // 8 Bits, Bit 7-0
#define BASE_Info1LedFunc                        80      // 16 Bits, Bit 15-0
#define BASE_Info2LedFunc                        82      // 16 Bits, Bit 15-0
#define BASE_Info3LedFunc                        84      // 16 Bits, Bit 15-0
#define BASE_DefaultLedFunc                      86      // 1 Bit, Bit 7
#define     BASE_DefaultLedFuncMask 0x80
#define     BASE_DefaultLedFuncShift 7
#define BASE_Dummy                               109      // uint8_t
#define BASE_ModuleEnabled_UCT                   110      // 1 Bit, Bit 6
#define     BASE_ModuleEnabled_UCTMask 0x40
#define     BASE_ModuleEnabled_UCTShift 6
#define BASE_ModuleEnabled_HZA                   110      // 1 Bit, Bit 5
#define     BASE_ModuleEnabled_HZAMask 0x20
#define     BASE_ModuleEnabled_HZAShift 5
#define BASE_ModuleEnabled_HZR                   110      // 1 Bit, Bit 4
#define     BASE_ModuleEnabled_HZRMask 0x10
#define     BASE_ModuleEnabled_HZRShift 4
#define BASE_ModuleEnabled_HZW                   110      // 1 Bit, Bit 3
#define     BASE_ModuleEnabled_HZWMask 0x08
#define     BASE_ModuleEnabled_HZWShift 3

// Zeitbasis
#define ParamBASE_StartupDelayBase                    ((knx.paramByte(BASE_StartupDelayBase) & BASE_StartupDelayBaseMask) >> BASE_StartupDelayBaseShift)
// Zeit
#define ParamBASE_StartupDelayTime                    (knx.paramWord(BASE_StartupDelayTime) & BASE_StartupDelayTimeMask)
// Zeit (in Millisekunden)
#define ParamBASE_StartupDelayTimeMS                  (paramDelay(knx.paramWord(BASE_StartupDelayTime)))
// Zeitbasis
#define ParamBASE_HeartbeatDelayBase                  ((knx.paramByte(BASE_HeartbeatDelayBase) & BASE_HeartbeatDelayBaseMask) >> BASE_HeartbeatDelayBaseShift)
// Zeit
#define ParamBASE_HeartbeatDelayTime                  (knx.paramWord(BASE_HeartbeatDelayTime) & BASE_HeartbeatDelayTimeMask)
// Zeit (in Millisekunden)
#define ParamBASE_HeartbeatDelayTimeMS                (paramDelay(knx.paramWord(BASE_HeartbeatDelayTime)))
// Zeitzone
#define ParamBASE_Timezone                            ((knx.paramByte(BASE_Timezone) & BASE_TimezoneMask) >> BASE_TimezoneShift)
// Empfangen über
#define ParamBASE_CombinedTimeDate                    ((bool)(knx.paramByte(BASE_CombinedTimeDate) & BASE_CombinedTimeDateMask))
// Sommerzeit ermitteln durch
#define ParamBASE_SummertimeAll                       (knx.paramByte(BASE_SummertimeAll) & BASE_SummertimeAllMask)
// Sommerzeit ermitteln durch
#define ParamBASE_SummertimeDE                        (knx.paramByte(BASE_SummertimeDE) & BASE_SummertimeDEMask)
// Sommerzeit ermitteln durch
#define ParamBASE_SummertimeWorld                     (knx.paramByte(BASE_SummertimeWorld) & BASE_SummertimeWorldMask)
// Sommerzeit ermitteln durch
#define ParamBASE_SummertimeKO                        (knx.paramByte(BASE_SummertimeKO) & BASE_SummertimeKOMask)
// POSIX TZ-String
#define ParamBASE_TimezoneCustom                      (knx.paramData(BASE_TimezoneCustom))
#define ParamBASE_TimezoneCustomStr                   (knx.paramString(BASE_TimezoneCustom, BASE_TimezoneCustomLength))
// Breitengrad
#define ParamBASE_Latitude                            (knx.paramFloat(BASE_Latitude, Float_Enc_IEEE754Single))
// Längengrad
#define ParamBASE_Longitude                           (knx.paramFloat(BASE_Longitude, Float_Enc_IEEE754Single))
// Diagnoseobjekt anzeigen
#define ParamBASE_Diagnose                            ((bool)(knx.paramByte(BASE_Diagnose) & BASE_DiagnoseMask))
// Watchdog aktivieren
#define ParamBASE_Watchdog                            ((bool)(knx.paramByte(BASE_Watchdog) & BASE_WatchdogMask))
// Bei Neustart vom Bus lesen
#define ParamBASE_ReadTimeDate                        ((bool)(knx.paramByte(BASE_ReadTimeDate) & BASE_ReadTimeDateMask))
// Erweitertes "In Betrieb"
#define ParamBASE_HeartbeatExtended                   ((bool)(knx.paramByte(BASE_HeartbeatExtended) & BASE_HeartbeatExtendedMask))
// InternalTime
#define ParamBASE_InternalTime                        ((bool)(knx.paramByte(BASE_InternalTime) & BASE_InternalTimeMask))
// Manuelles speichern
#define ParamBASE_ManualSave                          (knx.paramByte(BASE_ManualSave) & BASE_ManualSaveMask)
// Zyklisches speichern
#define ParamBASE_PeriodicSave                        (knx.paramByte(BASE_PeriodicSave))
// Info1
#define ParamBASE_Info1LedFunc                        (knx.paramWord(BASE_Info1LedFunc))
// Info2
#define ParamBASE_Info2LedFunc                        (knx.paramWord(BASE_Info2LedFunc))
// Info3
#define ParamBASE_Info3LedFunc                        (knx.paramWord(BASE_Info3LedFunc))
// 
#define ParamBASE_DefaultLedFunc                      ((bool)(knx.paramByte(BASE_DefaultLedFunc) & BASE_DefaultLedFuncMask))
// 
#define ParamBASE_Dummy                               (knx.paramByte(BASE_Dummy))
// UCT
#define ParamBASE_ModuleEnabled_UCT                   ((bool)(knx.paramByte(BASE_ModuleEnabled_UCT) & BASE_ModuleEnabled_UCTMask))
// HZA
#define ParamBASE_ModuleEnabled_HZA                   ((bool)(knx.paramByte(BASE_ModuleEnabled_HZA) & BASE_ModuleEnabled_HZAMask))
// HZR
#define ParamBASE_ModuleEnabled_HZR                   ((bool)(knx.paramByte(BASE_ModuleEnabled_HZR) & BASE_ModuleEnabled_HZRMask))
// HZW
#define ParamBASE_ModuleEnabled_HZW                   ((bool)(knx.paramByte(BASE_ModuleEnabled_HZW) & BASE_ModuleEnabled_HZWMask))

#define BASE_KoHeartbeat 1
#define BASE_KoTime 2
#define BASE_KoDate 3
#define BASE_KoDateTime 4
#define BASE_KoIsSummertime 5
#define BASE_KoManualSave 6
#define BASE_KoDiagnose 7

// In Betrieb
#define KoBASE_Heartbeat                           (knx.getGroupObject(BASE_KoHeartbeat))
// Uhrzeit
#define KoBASE_Time                                (knx.getGroupObject(BASE_KoTime))
// Datum
#define KoBASE_Date                                (knx.getGroupObject(BASE_KoDate))
// Uhrzeit/Datum
#define KoBASE_DateTime                            (knx.getGroupObject(BASE_KoDateTime))
// Sommerzeit aktiv
#define KoBASE_IsSummertime                        (knx.getGroupObject(BASE_KoIsSummertime))
// Speichern
#define KoBASE_ManualSave                          (knx.getGroupObject(BASE_KoManualSave))
// Diagnose
#define KoBASE_Diagnose                            (knx.getGroupObject(BASE_KoDiagnose))



#define HZA_VisibleChannels                     114      // uint8_t
#define HZA_FrontControl                        115      // 1 Bit, Bit 7
#define     HZA_FrontControlMask 0x80
#define     HZA_FrontControlShift 7
#define HZA_ValveProtect                        115      // 1 Bit, Bit 6
#define     HZA_ValveProtectMask 0x40
#define     HZA_ValveProtectShift 6
#define HZA_SummerObject                        115      // 1 Bit, Bit 5
#define     HZA_SummerObjectMask 0x20
#define     HZA_SummerObjectShift 5
#define HZA_CurrentSend                         115      // 1 Bit, Bit 4
#define     HZA_CurrentSendMask 0x10
#define     HZA_CurrentSendShift 4
#define HZA_DemandSend                          115      // 1 Bit, Bit 3
#define     HZA_DemandSendMask 0x08
#define     HZA_DemandSendShift 3
#define HZA_PwmCycle                            116      // uint8_t
#define HZA_ProtectDays                         117      // uint8_t
#define HZA_ProtectMinutes                      118      // uint8_t
#define HZA_MonitorTime                         119      // uint8_t
#define HZA_ManualTimeout                       120      // uint8_t
#define HZA_StatusCycle                         121      // uint8_t
#define HZA_CurrentMinChange                    122      // uint16_t
#define HZA_CurrentCycle                        124      // uint8_t
#define HZA_SpreadCool                          125      // float (4 Byte)
#define HZA_BalancePause                        129      // uint8_t
#define HZA_RunMinutes                          130      // uint8_t

// Verwendete Kanäle
#define ParamHZA_VisibleChannels                     (knx.paramByte(HZA_VisibleChannels))
// Handbedienung an der Front erlauben
#define ParamHZA_FrontControl                        ((bool)(knx.paramByte(HZA_FrontControl) & HZA_FrontControlMask))
// Ventilschutz (Festsitzschutz)
#define ParamHZA_ValveProtect                        ((bool)(knx.paramByte(HZA_ValveProtect) & HZA_ValveProtectMask))
// Objekt Sommerbetrieb verwenden
#define ParamHZA_SummerObject                        ((bool)(knx.paramByte(HZA_SummerObject) & HZA_SummerObjectMask))
// Summenstrom senden
#define ParamHZA_CurrentSend                         ((bool)(knx.paramByte(HZA_CurrentSend) & HZA_CurrentSendMask))
// Wärmeanforderung und höchsten Stellwert senden
#define ParamHZA_DemandSend                          ((bool)(knx.paramByte(HZA_DemandSend) & HZA_DemandSendMask))
// PWM-Zykluszeit
#define ParamHZA_PwmCycle                            (knx.paramByte(HZA_PwmCycle))
// Ventilschutz alle
#define ParamHZA_ProtectDays                         (knx.paramByte(HZA_ProtectDays))
// Ventil dabei öffnen für
#define ParamHZA_ProtectMinutes                      (knx.paramByte(HZA_ProtectMinutes))
// Überwachung der Stellwerte (0 = aus)
#define ParamHZA_MonitorTime                         (knx.paramByte(HZA_MonitorTime))
// Handbetrieb endet selbsttätig nach (0 = nie)
#define ParamHZA_ManualTimeout                       (knx.paramByte(HZA_ManualTimeout))
// Status zyklisch senden (0 = nur bei Änderung)
#define ParamHZA_StatusCycle                         (knx.paramByte(HZA_StatusCycle))
// Senden bei Änderung um
#define ParamHZA_CurrentMinChange                    (knx.paramWord(HZA_CurrentMinChange))
// Summenstrom zyklisch senden (0 = nur bei Änderung)
#define ParamHZA_CurrentCycle                        (knx.paramByte(HZA_CurrentCycle))
// Soll-Spreizung im Kühlbetrieb (Rücklauf minus Vorlauf)
#define ParamHZA_SpreadCool                          (knx.paramFloat(HZA_SpreadCool, Float_Enc_IEEE754Single))
// Abgleich: Ventil schließen für höchstens
#define ParamHZA_BalancePause                        (knx.paramByte(HZA_BalancePause))
// Dauer des Messlaufs
#define ParamHZA_RunMinutes                          (knx.paramByte(HZA_RunMinutes))

#define HZA_KoSummer 20
#define HZA_KoDemand 21
#define HZA_KoMaxValue 22
#define HZA_KoTotalCurrent 23
#define HZA_KoFaultAny 24
#define HZA_KoFaultSupply 25
#define HZA_KoFaultReset 26
#define HZA_KoManualActive 27
#define HZA_KoEmergencyActive 28
#define HZA_KoRunStart 29
#define HZA_KoRunActive 30

// Sommerbetrieb (1 = alle Ventile schließen)
#define KoHZA_Summer                              (knx.getGroupObject(HZA_KoSummer))
// Wärmeanforderung (mindestens ein Ventil geöffnet)
#define KoHZA_Demand                              (knx.getGroupObject(HZA_KoDemand))
// Höchster Stellwert aller Kanäle
#define KoHZA_MaxValue                            (knx.getGroupObject(HZA_KoMaxValue))
// Summenstrom
#define KoHZA_TotalCurrent                        (knx.getGroupObject(HZA_KoTotalCurrent))
// Sammelstörung
#define KoHZA_FaultAny                            (knx.getGroupObject(HZA_KoFaultAny))
// Störung Grundplatine (Netzteil ohne Spannung oder Wächter)
#define KoHZA_FaultSupply                         (knx.getGroupObject(HZA_KoFaultSupply))
// Störungen zurücksetzen
#define KoHZA_FaultReset                          (knx.getGroupObject(HZA_KoFaultReset))
// Handbetrieb aktiv
#define KoHZA_ManualActive                        (knx.getGroupObject(HZA_KoManualActive))
// Notbetrieb aktiv (Stellwert ausgeblieben)
#define KoHZA_EmergencyActive                     (knx.getGroupObject(HZA_KoEmergencyActive))
// Abgleich-Messlauf starten (1) / abbrechen (0)
#define KoHZA_RunStart                            (knx.getGroupObject(HZA_KoRunStart))
// Abgleich-Messlauf läuft
#define KoHZA_RunActive                           (knx.getGroupObject(HZA_KoRunActive))

#define HZA_ChannelCount 12

// Parameter per channel
#define HZA_ParamBlockOffset 131
#define HZA_ParamBlockSize 13
#define HZA_ParamCalcIndex(index) (index + HZA_ParamBlockOffset + _channelIndex * HZA_ParamBlockSize)

#define HZA_ChActive                             0      // 1 Bit, Bit 7
#define     HZA_ChActiveMask 0x80
#define     HZA_ChActiveShift 7
#define HZA_ChInput                              0      // 1 Bit, Bit 6
#define     HZA_ChInputMask 0x40
#define     HZA_ChInputShift 6
#define HZA_ChValve                              0      // 1 Bit, Bit 5
#define     HZA_ChValveMask 0x20
#define     HZA_ChValveShift 5
#define HZA_ChDetect                             0      // 1 Bit, Bit 4
#define     HZA_ChDetectMask 0x10
#define     HZA_ChDetectShift 4
#define HZA_ChStatusSend                         0      // 1 Bit, Bit 3
#define     HZA_ChStatusSendMask 0x08
#define     HZA_ChStatusSendShift 3
#define HZA_ChStart                              0      // 2 Bits, Bit 2-1
#define     HZA_ChStartMask 0x06
#define     HZA_ChStartShift 1
#define HZA_ChLockUse                            0      // 1 Bit, Bit 0
#define     HZA_ChLockUseMask 0x01
#define     HZA_ChLockUseShift 0
#define HZA_ChEmergencyValue                     1      // uint8_t
#define HZA_ChLockValue                          2      // uint8_t
#define HZA_ChReturnSensor                       3      // 8 Bits, Bit 7-0
#define HZA_ChSpreadTarget                       4      // float (4 Byte)
#define HZA_ChReturnLimit                        8      // float (4 Byte)
#define HZA_ChBalance                           12      // 1 Bit, Bit 7
#define     HZA_ChBalanceMask 0x80
#define     HZA_ChBalanceShift 7

// Kanal verwenden
#define ParamHZA_ChActive                            ((bool)(knx.paramByte(HZA_ParamCalcIndex(HZA_ChActive)) & HZA_ChActiveMask))
// Ansteuerung
#define ParamHZA_ChInput                             ((bool)(knx.paramByte(HZA_ParamCalcIndex(HZA_ChInput)) & HZA_ChInputMask))
// Stellantrieb
#define ParamHZA_ChValve                             ((bool)(knx.paramByte(HZA_ParamCalcIndex(HZA_ChValve)) & HZA_ChValveMask))
// Prüfen, ob ein Stellantrieb angeschlossen ist
#define ParamHZA_ChDetect                            ((bool)(knx.paramByte(HZA_ParamCalcIndex(HZA_ChDetect)) & HZA_ChDetectMask))
// Status senden
#define ParamHZA_ChStatusSend                        ((bool)(knx.paramByte(HZA_ParamCalcIndex(HZA_ChStatusSend)) & HZA_ChStatusSendMask))
// Nach Busspannungswiederkehr bis zum ersten Telegramm
#define ParamHZA_ChStart                             ((knx.paramByte(HZA_ParamCalcIndex(HZA_ChStart)) & HZA_ChStartMask) >> HZA_ChStartShift)
// Sperrobjekt verwenden
#define ParamHZA_ChLockUse                           ((bool)(knx.paramByte(HZA_ParamCalcIndex(HZA_ChLockUse)) & HZA_ChLockUseMask))
// Notwert
#define ParamHZA_ChEmergencyValue                    (knx.paramByte(HZA_ParamCalcIndex(HZA_ChEmergencyValue)))
// Stellwert bei Sperre
#define ParamHZA_ChLockValue                         (knx.paramByte(HZA_ParamCalcIndex(HZA_ChLockValue)))
// Rücklauf-Fühler dieses Heizkreises
#define ParamHZA_ChReturnSensor                      (knx.paramByte(HZA_ParamCalcIndex(HZA_ChReturnSensor)))
// Soll-Spreizung Heizen (Vorlauf minus Rücklauf)
#define ParamHZA_ChSpreadTarget                      (knx.paramFloat(HZA_ParamCalcIndex(HZA_ChSpreadTarget), Float_Enc_IEEE754Single))
// Rücklauftemperatur begrenzen auf (0 = aus)
#define ParamHZA_ChReturnLimit                       (knx.paramFloat(HZA_ParamCalcIndex(HZA_ChReturnLimit), Float_Enc_IEEE754Single))
// Selbsttätiger Abgleich über die Spreizung
#define ParamHZA_ChBalance                           ((bool)(knx.paramByte(HZA_ParamCalcIndex(HZA_ChBalance)) & HZA_ChBalanceMask))

// deprecated
#define HZA_KoOffset 100

// Communication objects per channel (multiple occurrence)
#define HZA_KoBlockOffset 100
#define HZA_KoBlockSize 20

#define HZA_KoCalcNumber(index) (index + HZA_KoBlockOffset + _channelIndex * HZA_KoBlockSize)
#define HZA_KoCalcIndex(number) ((number >= HZA_KoCalcNumber(0) && number < HZA_KoCalcNumber(HZA_KoBlockSize)) ? (number - HZA_KoBlockOffset) % HZA_KoBlockSize : -1)
#define HZA_KoCalcChannel(number) ((number >= HZA_KoBlockOffset && number < HZA_KoBlockOffset + HZA_ChannelCount * HZA_KoBlockSize) ? (number - HZA_KoBlockOffset) / HZA_KoBlockSize : -1)

#define HZA_KoChReserve 19
#define HZA_KoChValue 0
#define HZA_KoChSwitch 1
#define HZA_KoChLock 2
#define HZA_KoChStatusValue 3
#define HZA_KoChStatusOpen 4
#define HZA_KoChFault 5
#define HZA_KoChBalanceShare 6
#define HZA_KoChBalanceHint 7
#define HZA_KoChReturnBlock 8

// Reserve
#define KoHZA_ChReserve                           (knx.getGroupObject(HZA_KoCalcNumber(HZA_KoChReserve)))
// Stellwert
#define KoHZA_ChValue                             (knx.getGroupObject(HZA_KoCalcNumber(HZA_KoChValue)))
// Schalten (1 = Ventil öffnen)
#define KoHZA_ChSwitch                            (knx.getGroupObject(HZA_KoCalcNumber(HZA_KoChSwitch)))
// Sperren
#define KoHZA_ChLock                              (knx.getGroupObject(HZA_KoCalcNumber(HZA_KoChLock)))
// Status Stellwert
#define KoHZA_ChStatusValue                       (knx.getGroupObject(HZA_KoCalcNumber(HZA_KoChStatusValue)))
// Status Ventil (1 = geöffnet oder taktend)
#define KoHZA_ChStatusOpen                        (knx.getGroupObject(HZA_KoCalcNumber(HZA_KoChStatusOpen)))
// Störung (Antrieb fehlt oder Überlast)
#define KoHZA_ChFault                             (knx.getGroupObject(HZA_KoCalcNumber(HZA_KoChFault)))
// Abgleich: freigegebener Anteil der Heizzeit
#define KoHZA_ChBalanceShare                      (knx.getGroupObject(HZA_KoCalcNumber(HZA_KoChBalanceShare)))
// Messlauf: empfohlener Durchfluss in % des jetzigen
#define KoHZA_ChBalanceHint                       (knx.getGroupObject(HZA_KoCalcNumber(HZA_KoChBalanceHint)))
// Rücklauf: Ventil vorübergehend geschlossen
#define KoHZA_ChReturnBlock                       (knx.getGroupObject(HZA_KoCalcNumber(HZA_KoChReturnBlock)))

#define HZR_VisibleRooms                        287      // uint8_t
#define HZR_TempMonitor                         288      // uint8_t
#define HZR_OutputCycle                         289      // uint8_t

// Anzahl der Räume mit Regler
#define ParamHZR_VisibleRooms                        (knx.paramByte(HZR_VisibleRooms))
// Überwachung der Ist-Temperatur (0 = aus)
#define ParamHZR_TempMonitor                         (knx.paramByte(HZR_TempMonitor))
// Stellwerte und Sollwerte zyklisch senden (0 = nur bei Änderung)
#define ParamHZR_OutputCycle                         (knx.paramByte(HZR_OutputCycle))

#define HZR_KoHeatCool 40
#define HZR_KoCoolDemand 41
#define HZR_KoHeatDemand 42

// Umschaltung Heizen/Kühlen (1 = Heizen, 0 = Kühlen)
#define KoHZR_HeatCool                            (knx.getGroupObject(HZR_KoHeatCool))
// Kühlanforderung (mindestens ein Raum kühlt)
#define KoHZR_CoolDemand                          (knx.getGroupObject(HZR_KoCoolDemand))
// Heizanforderung der Regler (mindestens ein Raum heizt)
#define KoHZR_HeatDemand                          (knx.getGroupObject(HZR_KoHeatDemand))

#define HZR_ChannelCount 12

// Parameter per channel
#define HZR_ParamBlockOffset 290
#define HZR_ParamBlockSize 59
#define HZR_ParamCalcIndex(index) (index + HZR_ParamBlockOffset + _channelIndex * HZR_ParamBlockSize)

#define HZR_ChActive                             0      // 1 Bit, Bit 7
#define     HZR_ChActiveMask 0x80
#define     HZR_ChActiveShift 7
#define HZR_ChMode                               0      // 2 Bits, Bit 6-5
#define     HZR_ChModeMask 0x60
#define     HZR_ChModeShift 5
#define HZR_ChShiftType                          0      // 2 Bits, Bit 4-3
#define     HZR_ChShiftTypeMask 0x18
#define     HZR_ChShiftTypeShift 3
#define HZR_ChWindowAction                       0      // 1 Bit, Bit 2
#define     HZR_ChWindowActionMask 0x04
#define     HZR_ChWindowActionShift 2
#define HZR_ChFanUse                             0      // 1 Bit, Bit 1
#define     HZR_ChFanUseMask 0x02
#define     HZR_ChFanUseShift 1
#define HZR_ChHumidityBlock                      0      // 1 Bit, Bit 0
#define     HZR_ChHumidityBlockMask 0x01
#define     HZR_ChHumidityBlockShift 0
#define HZR_ChBoostMode                          1      // 2 Bits, Bit 7-6
#define     HZR_ChBoostModeMask 0xC0
#define     HZR_ChBoostModeShift 6
#define HZR_ChFanStages                          1      // 2 Bits, Bit 5-4
#define     HZR_ChFanStagesMask 0x30
#define     HZR_ChFanStagesShift 4
#define HZR_ChStartMode                          1      // 2 Bits, Bit 3-2
#define     HZR_ChStartModeMask 0x0C
#define     HZR_ChStartModeShift 2
#define HZR_ChBase                               2      // float (4 Byte)
#define HZR_ChDeadzone                           6      // float (4 Byte)
#define HZR_ChStandbyDelta                      10      // float (4 Byte)
#define HZR_ChNightDelta                        14      // float (4 Byte)
#define HZR_ChFrostTemp                         18      // float (4 Byte)
#define HZR_ChHeatTemp                          22      // float (4 Byte)
#define HZR_ChShiftMax                          26      // float (4 Byte)
#define HZR_ChBoostDelta                        30      // float (4 Byte)
#define HZR_ChWindowDelay                       34      // uint16_t
#define HZR_ChBoostMinutes                      36      // uint8_t
#define HZR_ChHumiditySet                       37      // uint8_t
#define HZR_ChHumidityLimit                     38      // uint8_t
#define HZR_ChEmergency                         39      // uint8_t
#define HZR_ChOutAType                          40      // 3 Bits, Bit 7-5
#define     HZR_ChOutATypeMask 0xE0
#define     HZR_ChOutATypeShift 5
#define HZR_ChOutAFunc                          40      // 2 Bits, Bit 4-3
#define     HZR_ChOutAFuncMask 0x18
#define     HZR_ChOutAFuncShift 3
#define HZR_ChOutAChannel                       41      // 4 Bits, Bit 7-4
#define     HZR_ChOutAChannelMask 0xF0
#define     HZR_ChOutAChannelShift 4
#define HZR_ChOutAOffset                        42      // uint8_t
#define HZR_ChOutBType                          43      // 3 Bits, Bit 7-5
#define     HZR_ChOutBTypeMask 0xE0
#define     HZR_ChOutBTypeShift 5
#define HZR_ChOutBFunc                          43      // 2 Bits, Bit 4-3
#define     HZR_ChOutBFuncMask 0x18
#define     HZR_ChOutBFuncShift 3
#define HZR_ChOutBChannel                       44      // 4 Bits, Bit 7-4
#define     HZR_ChOutBChannelMask 0xF0
#define     HZR_ChOutBChannelShift 4
#define HZR_ChOutBOffset                        45      // uint8_t
#define HZR_ChOutCType                          46      // 3 Bits, Bit 7-5
#define     HZR_ChOutCTypeMask 0xE0
#define     HZR_ChOutCTypeShift 5
#define HZR_ChOutCFunc                          46      // 2 Bits, Bit 4-3
#define     HZR_ChOutCFuncMask 0x18
#define     HZR_ChOutCFuncShift 3
#define HZR_ChOutCChannel                       47      // 4 Bits, Bit 7-4
#define     HZR_ChOutCChannelMask 0xF0
#define     HZR_ChOutCChannelShift 4
#define HZR_ChOutCOffset                        48      // uint8_t
#define HZR_ChOutDType                          49      // 3 Bits, Bit 7-5
#define     HZR_ChOutDTypeMask 0xE0
#define     HZR_ChOutDTypeShift 5
#define HZR_ChOutDFunc                          49      // 2 Bits, Bit 4-3
#define     HZR_ChOutDFuncMask 0x18
#define     HZR_ChOutDFuncShift 3
#define HZR_ChOutDChannel                       50      // 4 Bits, Bit 7-4
#define     HZR_ChOutDChannelMask 0xF0
#define     HZR_ChOutDChannelShift 4
#define HZR_ChOutDOffset                        51      // uint8_t
#define HZR_ChTempSource                        52      // 8 Bits, Bit 7-0
#define HZR_ChDewSource                         53      // 8 Bits, Bit 7-0
#define HZR_ChDewUse                            54      // 1 Bit, Bit 7
#define     HZR_ChDewUseMask 0x80
#define     HZR_ChDewUseShift 7
#define HZR_ChDewMargin                         55      // float (4 Byte)

// Raum verwenden
#define ParamHZR_ChActive                            ((bool)(knx.paramByte(HZR_ParamCalcIndex(HZR_ChActive)) & HZR_ChActiveMask))
// Betriebsart
#define ParamHZR_ChMode                              ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChMode)) & HZR_ChModeMask) >> HZR_ChModeShift)
// Sollwertverschiebung über
#define ParamHZR_ChShiftType                         ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChShiftType)) & HZR_ChShiftTypeMask) >> HZR_ChShiftTypeShift)
// Bei offenem Fenster
#define ParamHZR_ChWindowAction                      ((bool)(knx.paramByte(HZR_ParamCalcIndex(HZR_ChWindowAction)) & HZR_ChWindowActionMask))
// Lüftungsstufen ausgeben (Gebläsekonvektor)
#define ParamHZR_ChFanUse                            ((bool)(knx.paramByte(HZR_ParamCalcIndex(HZR_ChFanUse)) & HZR_ChFanUseMask))
// Flächenkühlung bei hoher Luftfeuchte sperren
#define ParamHZR_ChHumidityBlock                     ((bool)(knx.paramByte(HZR_ParamCalcIndex(HZR_ChHumidityBlock)) & HZR_ChHumidityBlockMask))
// Boost-Ausgang
#define ParamHZR_ChBoostMode                         ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChBoostMode)) & HZR_ChBoostModeMask) >> HZR_ChBoostModeShift)
// Anzahl der Lüftungsstufen
#define ParamHZR_ChFanStages                         ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChFanStages)) & HZR_ChFanStagesMask) >> HZR_ChFanStagesShift)
// Betriebsmodus nach dem ersten Start
#define ParamHZR_ChStartMode                         ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChStartMode)) & HZR_ChStartModeMask) >> HZR_ChStartModeShift)
// Basis-Sollwert (Komfort Heizen)
#define ParamHZR_ChBase                              (knx.paramFloat(HZR_ParamCalcIndex(HZR_ChBase), Float_Enc_IEEE754Single))
// Abstand Komfort Kühlen zum Basis-Sollwert
#define ParamHZR_ChDeadzone                          (knx.paramFloat(HZR_ParamCalcIndex(HZR_ChDeadzone), Float_Enc_IEEE754Single))
// Absenkung/Anhebung im Standby
#define ParamHZR_ChStandbyDelta                      (knx.paramFloat(HZR_ParamCalcIndex(HZR_ChStandbyDelta), Float_Enc_IEEE754Single))
// Absenkung/Anhebung in der Nacht
#define ParamHZR_ChNightDelta                        (knx.paramFloat(HZR_ParamCalcIndex(HZR_ChNightDelta), Float_Enc_IEEE754Single))
// Sollwert Frostschutz
#define ParamHZR_ChFrostTemp                         (knx.paramFloat(HZR_ParamCalcIndex(HZR_ChFrostTemp), Float_Enc_IEEE754Single))
// Sollwert Hitzeschutz
#define ParamHZR_ChHeatTemp                          (knx.paramFloat(HZR_ParamCalcIndex(HZR_ChHeatTemp), Float_Enc_IEEE754Single))
// Sollwertverschiebung höchstens ±
#define ParamHZR_ChShiftMax                          (knx.paramFloat(HZR_ParamCalcIndex(HZR_ChShiftMax), Float_Enc_IEEE754Single))
// Boost selbsttätig starten ab einer Abweichung von
#define ParamHZR_ChBoostDelta                        (knx.paramFloat(HZR_ParamCalcIndex(HZR_ChBoostDelta), Float_Enc_IEEE754Single))
// Fenster offen: Umschalten nach
#define ParamHZR_ChWindowDelay                       (knx.paramWord(HZR_ParamCalcIndex(HZR_ChWindowDelay)))
// Boost-Dauer höchstens
#define ParamHZR_ChBoostMinutes                      (knx.paramByte(HZR_ParamCalcIndex(HZR_ChBoostMinutes)))
// Luftfeuchte Soll
#define ParamHZR_ChHumiditySet                       (knx.paramByte(HZR_ParamCalcIndex(HZR_ChHumiditySet)))
// Flächenkühlung sperren ab
#define ParamHZR_ChHumidityLimit                     (knx.paramByte(HZR_ParamCalcIndex(HZR_ChHumidityLimit)))
// Stellwert Heizen, wenn die Ist-Temperatur ausbleibt
#define ParamHZR_ChEmergency                         (knx.paramByte(HZR_ParamCalcIndex(HZR_ChEmergency)))
// Gerät A
#define ParamHZR_ChOutAType                          ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutAType)) & HZR_ChOutATypeMask) >> HZR_ChOutATypeShift)
// Verwendung
#define ParamHZR_ChOutAFunc                          ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutAFunc)) & HZR_ChOutAFuncMask) >> HZR_ChOutAFuncShift)
// Wirkt auf
#define ParamHZR_ChOutAChannel                       ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutAChannel)) & HZR_ChOutAChannelMask) >> HZR_ChOutAChannelShift)
// Als zweite Stufe: Sollwert-Abstand (0 = gleichzeitig)
#define ParamHZR_ChOutAOffset                        (knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutAOffset)))
// Gerät B
#define ParamHZR_ChOutBType                          ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutBType)) & HZR_ChOutBTypeMask) >> HZR_ChOutBTypeShift)
// Verwendung
#define ParamHZR_ChOutBFunc                          ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutBFunc)) & HZR_ChOutBFuncMask) >> HZR_ChOutBFuncShift)
// Wirkt auf
#define ParamHZR_ChOutBChannel                       ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutBChannel)) & HZR_ChOutBChannelMask) >> HZR_ChOutBChannelShift)
// Als zweite Stufe: Sollwert-Abstand (0 = gleichzeitig)
#define ParamHZR_ChOutBOffset                        (knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutBOffset)))
// Gerät C
#define ParamHZR_ChOutCType                          ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutCType)) & HZR_ChOutCTypeMask) >> HZR_ChOutCTypeShift)
// Verwendung
#define ParamHZR_ChOutCFunc                          ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutCFunc)) & HZR_ChOutCFuncMask) >> HZR_ChOutCFuncShift)
// Wirkt auf
#define ParamHZR_ChOutCChannel                       ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutCChannel)) & HZR_ChOutCChannelMask) >> HZR_ChOutCChannelShift)
// Als zweite Stufe: Sollwert-Abstand (0 = gleichzeitig)
#define ParamHZR_ChOutCOffset                        (knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutCOffset)))
// Gerät D
#define ParamHZR_ChOutDType                          ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutDType)) & HZR_ChOutDTypeMask) >> HZR_ChOutDTypeShift)
// Verwendung
#define ParamHZR_ChOutDFunc                          ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutDFunc)) & HZR_ChOutDFuncMask) >> HZR_ChOutDFuncShift)
// Wirkt auf
#define ParamHZR_ChOutDChannel                       ((knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutDChannel)) & HZR_ChOutDChannelMask) >> HZR_ChOutDChannelShift)
// Als zweite Stufe: Sollwert-Abstand (0 = gleichzeitig)
#define ParamHZR_ChOutDOffset                        (knx.paramByte(HZR_ParamCalcIndex(HZR_ChOutDOffset)))
// Ist-Temperatur kommt von
#define ParamHZR_ChTempSource                        (knx.paramByte(HZR_ParamCalcIndex(HZR_ChTempSource)))
// Temperatur der Kühlfläche oder des Vorlaufs kommt von
#define ParamHZR_ChDewSource                         (knx.paramByte(HZR_ParamCalcIndex(HZR_ChDewSource)))
// Taupunktschutz: Flächenkühlung sperren, bevor Kondensat entsteht
#define ParamHZR_ChDewUse                            ((bool)(knx.paramByte(HZR_ParamCalcIndex(HZR_ChDewUse)) & HZR_ChDewUseMask))
// Sicherheitsabstand zum Taupunkt
#define ParamHZR_ChDewMargin                         (knx.paramFloat(HZR_ParamCalcIndex(HZR_ChDewMargin), Float_Enc_IEEE754Single))

// deprecated
#define HZR_KoOffset 400

// Communication objects per channel (multiple occurrence)
#define HZR_KoBlockOffset 400
#define HZR_KoBlockSize 50

#define HZR_KoCalcNumber(index) (index + HZR_KoBlockOffset + _channelIndex * HZR_KoBlockSize)
#define HZR_KoCalcIndex(number) ((number >= HZR_KoCalcNumber(0) && number < HZR_KoCalcNumber(HZR_KoBlockSize)) ? (number - HZR_KoBlockOffset) % HZR_KoBlockSize : -1)
#define HZR_KoCalcChannel(number) ((number >= HZR_KoBlockOffset && number < HZR_KoBlockOffset + HZR_ChannelCount * HZR_KoBlockSize) ? (number - HZR_KoBlockOffset) / HZR_KoBlockSize : -1)

#define HZR_KoChReserve 49
#define HZR_KoChTempIst 0
#define HZR_KoChHumIst 1
#define HZR_KoChSetBase 2
#define HZR_KoChSetStatus 3
#define HZR_KoChHumSet 4
#define HZR_KoChHumHigh 5
#define HZR_KoChShiftK 6
#define HZR_KoChShiftCount 7
#define HZR_KoChShiftStep 8
#define HZR_KoChShiftStatusK 9
#define HZR_KoChShiftStatusCount 10
#define HZR_KoChHvacMode 11
#define HZR_KoChHvacStatus 12
#define HZR_KoChPresence 13
#define HZR_KoChWindow1 14
#define HZR_KoChWindow2 15
#define HZR_KoChFanStage 16
#define HZR_KoChFanPercent 17
#define HZR_KoChFanManual 18
#define HZR_KoChBoostIn 19
#define HZR_KoChBoostOut 20
#define HZR_KoChFault 21
#define HZR_KoChOutA 22
#define HZR_KoChOutB 23
#define HZR_KoChOutC 24
#define HZR_KoChOutD 25
#define HZR_KoChSurfaceTemp 26
#define HZR_KoChDewPoint 27
#define HZR_KoChDewAlarm 28

// Reserve
#define KoHZR_ChReserve                           (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChReserve)))
// Temperatur Ist
#define KoHZR_ChTempIst                           (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChTempIst)))
// Luftfeuchte Ist
#define KoHZR_ChHumIst                            (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChHumIst)))
// Temperatur Soll (Basis-Sollwert setzen)
#define KoHZR_ChSetBase                           (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChSetBase)))
// Temperatur Soll aktuell
#define KoHZR_ChSetStatus                         (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChSetStatus)))
// Luftfeuchte Soll
#define KoHZR_ChHumSet                            (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChHumSet)))
// Luftfeuchte über Soll
#define KoHZR_ChHumHigh                           (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChHumHigh)))
// Sollwertverschiebung (K)
#define KoHZR_ChShiftK                            (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChShiftK)))
// Sollwertverschiebung (Schritte 0,5 K)
#define KoHZR_ChShiftCount                        (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChShiftCount)))
// Sollwertverschiebung (1 = wärmer, 0 = kälter)
#define KoHZR_ChShiftStep                         (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChShiftStep)))
// Status Sollwertverschiebung (K)
#define KoHZR_ChShiftStatusK                      (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChShiftStatusK)))
// Status Sollwertverschiebung (Schritte 0,5 K)
#define KoHZR_ChShiftStatusCount                  (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChShiftStatusCount)))
// Betriebsmodus
#define KoHZR_ChHvacMode                          (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChHvacMode)))
// Status Betriebsmodus
#define KoHZR_ChHvacStatus                        (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChHvacStatus)))
// Präsenz (1 = Komfort, 0 = Standby)
#define KoHZR_ChPresence                          (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChPresence)))
// Fensterkontakt 1 (1 = offen)
#define KoHZR_ChWindow1                           (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChWindow1)))
// Fensterkontakt 2 (1 = offen)
#define KoHZR_ChWindow2                           (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChWindow2)))
// Lüftungsstufe
#define KoHZR_ChFanStage                          (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChFanStage)))
// Lüftungsstufe in Prozent
#define KoHZR_ChFanPercent                        (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChFanPercent)))
// Lüftungsstufe vorgeben (0 = Automatik)
#define KoHZR_ChFanManual                         (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChFanManual)))
// Boost starten/beenden
#define KoHZR_ChBoostIn                           (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChBoostIn)))
// Boost-Ausgang
#define KoHZR_ChBoostOut                          (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChBoostOut)))
// Störung Ist-Temperatur
#define KoHZR_ChFault                             (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChFault)))
// Stellwert Gerät A
#define KoHZR_ChOutA                              (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChOutA)))
// Stellwert Gerät B
#define KoHZR_ChOutB                              (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChOutB)))
// Stellwert Gerät C
#define KoHZR_ChOutC                              (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChOutC)))
// Stellwert Gerät D
#define KoHZR_ChOutD                              (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChOutD)))
// Temperatur Kühlfläche/Vorlauf
#define KoHZR_ChSurfaceTemp                       (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChSurfaceTemp)))
// Taupunkt
#define KoHZR_ChDewPoint                          (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChDewPoint)))
// Taupunktalarm (Flächenkühlung gesperrt)
#define KoHZR_ChDewAlarm                          (knx.getGroupObject(HZR_KoCalcNumber(HZR_KoChDewAlarm)))

#define HZW_VisibleSensors                      998      // uint8_t
#define HZW_SendCycle                           999      // uint8_t
#define HZW_SendChange                          1000      // uint8_t
#define HZW_Supply                              1001      // 8 Bits, Bit 7-0

// Anzahl der 1-Wire-Fühler (DS18B20)
#define ParamHZW_VisibleSensors                      (knx.paramByte(HZW_VisibleSensors))
// Temperaturen zyklisch senden (0 = nur bei Änderung)
#define ParamHZW_SendCycle                           (knx.paramByte(HZW_SendCycle))
// Senden bei Änderung um
#define ParamHZW_SendChange                          (knx.paramByte(HZW_SendChange))
// Vorlauf-Fühler (Bezug für die Spreizung)
#define ParamHZW_Supply                              (knx.paramByte(HZW_Supply))

#define HZW_KoScan 50
#define HZW_KoFound 51

// Fühler suchen und Seriennummern senden
#define KoHZW_Scan                                (knx.getGroupObject(HZW_KoScan))
// Gefundener Fühler (Seriennummer)
#define KoHZW_Found                               (knx.getGroupObject(HZW_KoFound))

#define HZW_ChannelCount 16

// Parameter per channel
#define HZW_ParamBlockOffset 1002
#define HZW_ParamBlockSize 17
#define HZW_ParamCalcIndex(index) (index + HZW_ParamBlockOffset + _channelIndex * HZW_ParamBlockSize)

#define HZW_ChActive                             0      // 1 Bit, Bit 7
#define     HZW_ChActiveMask 0x80
#define     HZW_ChActiveShift 7
#define HZW_ChAddress                            1      // char*, 12 Byte
#define     HZW_ChAddressLength 12
#define HZW_ChOffset                            13      // float (4 Byte)

// Fühler verwenden
#define ParamHZW_ChActive                            ((bool)(knx.paramByte(HZW_ParamCalcIndex(HZW_ChActive)) & HZW_ChActiveMask))
// Seriennummer (12 Zeichen; leer = nächster freier Fühler)
#define ParamHZW_ChAddress                           (knx.paramData(HZW_ParamCalcIndex(HZW_ChAddress)))
#define ParamHZW_ChAddressStr                        (knx.paramString(HZW_ParamCalcIndex(HZW_ChAddress), HZW_ChAddressLength))
// Abgleich
#define ParamHZW_ChOffset                            (knx.paramFloat(HZW_ParamCalcIndex(HZW_ChOffset), Float_Enc_IEEE754Single))

// deprecated
#define HZW_KoOffset 1000

// Communication objects per channel (multiple occurrence)
#define HZW_KoBlockOffset 1000
#define HZW_KoBlockSize 10

#define HZW_KoCalcNumber(index) (index + HZW_KoBlockOffset + _channelIndex * HZW_KoBlockSize)
#define HZW_KoCalcIndex(number) ((number >= HZW_KoCalcNumber(0) && number < HZW_KoCalcNumber(HZW_KoBlockSize)) ? (number - HZW_KoBlockOffset) % HZW_KoBlockSize : -1)
#define HZW_KoCalcChannel(number) ((number >= HZW_KoBlockOffset && number < HZW_KoBlockOffset + HZW_ChannelCount * HZW_KoBlockSize) ? (number - HZW_KoBlockOffset) / HZW_KoBlockSize : -1)

#define HZW_KoChReserve 9
#define HZW_KoChTemp 0
#define HZW_KoChFault 1
#define HZW_KoChSpread 2

// Reserve
#define KoHZW_ChReserve                           (knx.getGroupObject(HZW_KoCalcNumber(HZW_KoChReserve)))
// Temperatur
#define KoHZW_ChTemp                              (knx.getGroupObject(HZW_KoCalcNumber(HZW_KoChTemp)))
// Störung Fühler
#define KoHZW_ChFault                             (knx.getGroupObject(HZW_KoCalcNumber(HZW_KoChFault)))
// Spreizung zum Vorlauf
#define KoHZW_ChSpread                            (knx.getGroupObject(HZW_KoCalcNumber(HZW_KoChSpread)))


// enumeration types


#ifdef MAIN_FirmwareRevision
#ifndef FIRMWARE_REVISION
#define FIRMWARE_REVISION MAIN_FirmwareRevision
#endif
#endif
#ifdef MAIN_FirmwareName
#ifndef FIRMWARE_NAME
#define FIRMWARE_NAME MAIN_FirmwareName
#endif
#endif
