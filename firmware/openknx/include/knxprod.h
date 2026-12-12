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
#define MAIN_FirmwareName "Heizungsaktor HZA-12"
#define MAIN_OpenKnxId 0xAF
#define MAIN_ApplicationNumber 18
#define MAIN_ApplicationVersion 1
#define MAIN_ApplicationEncoding iso-8859-15
#define MAIN_ParameterSize 173
#define MAIN_MaxKoNumber 111
#define MAIN_OrderNumber "HZA-12"
#define BASE_ModuleVersion 25
#define UCT_ModuleVersion 5
#define HZA_ModuleVersion 1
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

#define HZA_KoSummer 20
#define HZA_KoDemand 21
#define HZA_KoMaxValue 22
#define HZA_KoTotalCurrent 23
#define HZA_KoFaultAny 24
#define HZA_KoFaultSupply 25
#define HZA_KoFaultReset 26
#define HZA_KoManualActive 27
#define HZA_KoEmergencyActive 28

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

#define HZA_ChannelCount 12

// Parameter per channel
#define HZA_ParamBlockOffset 125
#define HZA_ParamBlockSize 4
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

// deprecated
#define HZA_KoOffset 40

// Communication objects per channel (multiple occurrence)
#define HZA_KoBlockOffset 40
#define HZA_KoBlockSize 6

#define HZA_KoCalcNumber(index) (index + HZA_KoBlockOffset + _channelIndex * HZA_KoBlockSize)
#define HZA_KoCalcIndex(number) ((number >= HZA_KoCalcNumber(0) && number < HZA_KoCalcNumber(HZA_KoBlockSize)) ? (number - HZA_KoBlockOffset) % HZA_KoBlockSize : -1)
#define HZA_KoCalcChannel(number) ((number >= HZA_KoBlockOffset && number < HZA_KoBlockOffset + HZA_ChannelCount * HZA_KoBlockSize) ? (number - HZA_KoBlockOffset) / HZA_KoBlockSize : -1)

#define HZA_KoChValue 0
#define HZA_KoChSwitch 1
#define HZA_KoChLock 2
#define HZA_KoChStatusValue 3
#define HZA_KoChStatusOpen 4
#define HZA_KoChFault 5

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
