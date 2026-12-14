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
#define ETS_ModuleId_CLI 4
#define ETS_ModuleId_HZW 5
#define MAIN_FirmwareName "Heizungsaktor HZA-12"
#define MAIN_OpenKnxId 0xAF
#define MAIN_ApplicationNumber 18
#define MAIN_ApplicationVersion 6
#define MAIN_ApplicationEncoding iso-8859-15
#define MAIN_ParameterSize 1490
#define MAIN_MaxKoNumber 1159
#define MAIN_OrderNumber "HZA-12"
#define BASE_ModuleVersion 25
#define UCT_ModuleVersion 5
#define HZA_ModuleVersion 4
#define CLI_ModuleVersion 1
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
#define BASE_ModuleEnabled_CLI                   110      // 1 Bit, Bit 4
#define     BASE_ModuleEnabled_CLIMask 0x10
#define     BASE_ModuleEnabled_CLIShift 4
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
// CLI
#define ParamBASE_ModuleEnabled_CLI                   ((bool)(knx.paramByte(BASE_ModuleEnabled_CLI) & BASE_ModuleEnabled_CLIMask))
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
#define HZA_ParamBlockSize 14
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
#define HZA_ChRoom                              13      // 4 Bits, Bit 7-4
#define     HZA_ChRoomMask 0xF0
#define     HZA_ChRoomShift 4
#define HZA_ChRoomSystem                        13      // 1 Bit, Bit 3
#define     HZA_ChRoomSystemMask 0x08
#define     HZA_ChRoomSystemShift 3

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
// Raumtemperaturregelung
#define ParamHZA_ChRoom                              ((knx.paramByte(HZA_ParamCalcIndex(HZA_ChRoom)) & HZA_ChRoomMask) >> HZA_ChRoomShift)
// Heiz-/Kühlsystem des Raums
#define ParamHZA_ChRoomSystem                        ((bool)(knx.paramByte(HZA_ParamCalcIndex(HZA_ChRoomSystem)) & HZA_ChRoomSystemMask))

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

#define CLI_VisibleChannels                     299      // uint8_t
#define CLI_SummerWinterKo                      300      // 1 Bit, Bit 7
#define     CLI_SummerWinterKoMask 0x80
#define     CLI_SummerWinterKoShift 7
#define CLI_SummerWinterDate                    300      // 1 Bit, Bit 6
#define     CLI_SummerWinterDateMask 0x40
#define     CLI_SummerWinterDateShift 6
#define CLI_SummerWinterDayTemp                 300      // 1 Bit, Bit 5
#define     CLI_SummerWinterDayTempMask 0x20
#define     CLI_SummerWinterDayTempShift 5
#define CLI_AverageTempCalc                     301      // 4 Bits, Bit 7-4
#define     CLI_AverageTempCalcMask 0xF0
#define     CLI_AverageTempCalcShift 4
#define CLI_SendReadRequest                     301      // 1 Bit, Bit 3
#define     CLI_SendReadRequestMask 0x08
#define     CLI_SendReadRequestShift 3
#define CLI_AverageTempSummer                   302      // uint8_t
#define CLI_AverageDaysSummer                   303      // 4 Bits, Bit 7-4
#define     CLI_AverageDaysSummerMask 0xF0
#define     CLI_AverageDaysSummerShift 4
#define CLI_AverageTempWinter                   304      // uint8_t
#define CLI_AverageDaysWinter                   305      // 4 Bits, Bit 7-4
#define     CLI_AverageDaysWinterMask 0xF0
#define     CLI_AverageDaysWinterShift 4
#define CLI_SummerTimeStartDay                  306      // 24 Bits, Bit 31-8
#define     CLI_SummerTimeStartDayMask 0xFFFFFF00
#define     CLI_SummerTimeStartDayShift 8
#define CLI_WinterTimeStartDay                  309      // 24 Bits, Bit 31-8
#define     CLI_WinterTimeStartDayMask 0xFFFFFF00
#define     CLI_WinterTimeStartDayShift 8
#define CLI_SummerModeChange                    312      // 8 Bits, Bit 7-0
#define CLI_WinterModeChange                    313      // 8 Bits, Bit 7-0

// Anzahl der Räume
#define ParamCLI_VisibleChannels                     (knx.paramByte(CLI_VisibleChannels))
// Objekt
#define ParamCLI_SummerWinterKo                      ((bool)(knx.paramByte(CLI_SummerWinterKo) & CLI_SummerWinterKoMask))
// Datum
#define ParamCLI_SummerWinterDate                    ((bool)(knx.paramByte(CLI_SummerWinterDate) & CLI_SummerWinterDateMask))
// 24h Temperaturdurchschnitt
#define ParamCLI_SummerWinterDayTemp                 ((bool)(knx.paramByte(CLI_SummerWinterDayTemp) & CLI_SummerWinterDayTempMask))
// Berechnung
#define ParamCLI_AverageTempCalc                     (PT_CLIAverageTemperatureCalculation)((knx.paramByte(CLI_AverageTempCalc) & CLI_AverageTempCalcMask) >> CLI_AverageTempCalcShift)
// Leseanfrage zum Berechnungszeitpunkt senden
#define ParamCLI_SendReadRequest                     ((bool)(knx.paramByte(CLI_SendReadRequest) & CLI_SendReadRequestMask))
// Sommer bei ≥
#define ParamCLI_AverageTempSummer                   (knx.paramByte(CLI_AverageTempSummer))
// für
#define ParamCLI_AverageDaysSummer                   ((knx.paramByte(CLI_AverageDaysSummer) & CLI_AverageDaysSummerMask) >> CLI_AverageDaysSummerShift)
// Winter bei ≤
#define ParamCLI_AverageTempWinter                   (knx.paramByte(CLI_AverageTempWinter))
// für
#define ParamCLI_AverageDaysWinter                   ((knx.paramByte(CLI_AverageDaysWinter) & CLI_AverageDaysWinterMask) >> CLI_AverageDaysWinterShift)
// Sommerbetrieb ab
#define ParamCLI_SummerTimeStartDay                  ((knx.paramInt(CLI_SummerTimeStartDay) & CLI_SummerTimeStartDayMask) >> CLI_SummerTimeStartDayShift)
// Winterbetrieb ab
#define ParamCLI_WinterTimeStartDay                  ((knx.paramInt(CLI_WinterTimeStartDay) & CLI_WinterTimeStartDayMask) >> CLI_WinterTimeStartDayShift)
// Bei Sommerbetriebsstart Wechsel auf
#define ParamCLI_SummerModeChange                    (PT_CLIModeChange)(knx.paramByte(CLI_SummerModeChange))
// Bei Winterbetriebsstart Wechsel auf
#define ParamCLI_WinterModeChange                    (PT_CLIModeChange)(knx.paramByte(CLI_WinterModeChange))

#define CLI_KoWinter 40
#define CLI_KoWinterStatus 41
#define CLI_KoOutsideTemp 42
#define CLI_KoDayAverage 43

// Sommer- / Winterbetrieb
#define KoCLI_Winter                              (knx.getGroupObject(CLI_KoWinter))
// Sommer- / Winterbetrieb Status
#define KoCLI_WinterStatus                        (knx.getGroupObject(CLI_KoWinterStatus))
// Außentemperatur
#define KoCLI_OutsideTemp                         (knx.getGroupObject(CLI_KoOutsideTemp))
// 
#define KoCLI_DayAverage                          (knx.getGroupObject(CLI_KoDayAverage))

#define CLI_ChannelCount 12

// Parameter per channel
#define CLI_ParamBlockOffset 314
#define CLI_ParamBlockSize 75
#define CLI_ParamCalcIndex(index) (index + CLI_ParamBlockOffset + _channelIndex * CLI_ParamBlockSize)

#define CLI_CHChannelDisabled                    0      // 1 Bit, Bit 7
#define     CLI_CHChannelDisabledMask 0x80
#define     CLI_CHChannelDisabledShift 7
#define CLI_CHKOForRelativTempChange             0      // 1 Bit, Bit 6
#define     CLI_CHKOForRelativTempChangeMask 0x40
#define     CLI_CHKOForRelativTempChangeShift 6
#define CLI_CHModeSelectionTurnOn                0      // 1 Bit, Bit 5
#define     CLI_CHModeSelectionTurnOnMask 0x20
#define     CLI_CHModeSelectionTurnOnShift 5
#define CLI_CHTargetLimitHandling                0      // 1 Bit, Bit 4
#define     CLI_CHTargetLimitHandlingMask 0x10
#define     CLI_CHTargetLimitHandlingShift 4
#define CLI_CHModeFeedbackReturnOff              0      // 1 Bit, Bit 3
#define     CLI_CHModeFeedbackReturnOffMask 0x08
#define     CLI_CHModeFeedbackReturnOffShift 3
#define CLI_CHRelativTempChangeHeating           1      // 8 Bits, Bit 7-0
#define CLI_CHTargetMinHeating                   2      // float (2 Byte)
#define CLI_CHTargetMaxHeating                   4      // float (2 Byte)
#define CLI_CHTargetDefaultHeating               6      // float (2 Byte)
#define CLI_CHTargetMinCooling                   8      // float (2 Byte)
#define CLI_CHTargetMaxCooling                  10      // float (2 Byte)
#define CLI_CHTargetDefaultCooling              12      // float (2 Byte)
#define CLI_CHInitTemp                          14      // 4 Bits, Bit 7-4
#define     CLI_CHInitTempMask 0xF0
#define     CLI_CHInitTempShift 4
#define CLI_CHDefaultMode                       15      // 8 Bits, Bit 7-0
#define CLI_CHInitMode                          16      // 4 Bits, Bit 7-4
#define     CLI_CHInitModeMask 0xF0
#define     CLI_CHInitModeShift 4
#define CLI_CHInitPower                         17      // 4 Bits, Bit 7-4
#define     CLI_CHInitPowerMask 0xF0
#define     CLI_CHInitPowerShift 4
#define CLI_CHDefaultPower                      17      // 1 Bit, Bit 3
#define     CLI_CHDefaultPowerMask 0x08
#define     CLI_CHDefaultPowerShift 3
#define CLI_CH2TargetTemp                       17      // 1 Bit, Bit 2
#define     CLI_CH2TargetTempMask 0x04
#define     CLI_CH2TargetTempShift 2
#define CLI_CHRelativTempChangeCooling          18      // 8 Bits, Bit 7-0
#define CLI_CHControlMode1                      20      // 4 Bits, Bit 7-4
#define     CLI_CHControlMode1Mask 0xF0
#define     CLI_CHControlMode1Shift 4
#define CLI_CHControlTemperature1               20      // 4 Bits, Bit 3-0
#define     CLI_CHControlTemperature1Mask 0x0F
#define     CLI_CHControlTemperature1Shift 0
#define CLI_CHFullPowerOff1                     21      // 1 Bit, Bit 7
#define     CLI_CHFullPowerOff1Mask 0x80
#define     CLI_CHFullPowerOff1Shift 7
#define CLI_CHWaitTimeAfterPowerUp1             21      // 7 Bits, Bit 6-0
#define     CLI_CHWaitTimeAfterPowerUp1Mask 0x7F
#define     CLI_CHWaitTimeAfterPowerUp1Shift 0
#define CLI_CHPIPreset1                         22      // 4 Bits, Bit 7-4
#define     CLI_CHPIPreset1Mask 0xF0
#define     CLI_CHPIPreset1Shift 4
#define CLI_CHPII1                              23      // uint8_t
#define CLI_CHPID1                              24      // uint8_t
#define CLI_CHTargetTempRounding1               25      // 4 Bits, Bit 7-4
#define     CLI_CHTargetTempRounding1Mask 0xF0
#define     CLI_CHTargetTempRounding1Shift 4
#define CLI_CHIsActive1                         25      // 2 Bits, Bit 3-2
#define     CLI_CHIsActive1Mask 0x0C
#define     CLI_CHIsActive1Shift 2
#define CLI_CHPWM1                              26      // uint16_t
#define CLI_CHControlMode2                      28      // 4 Bits, Bit 7-4
#define     CLI_CHControlMode2Mask 0xF0
#define     CLI_CHControlMode2Shift 4
#define CLI_CHControlTemperature2               28      // 4 Bits, Bit 3-0
#define     CLI_CHControlTemperature2Mask 0x0F
#define     CLI_CHControlTemperature2Shift 0
#define CLI_CHFullPowerOff2                     29      // 1 Bit, Bit 7
#define     CLI_CHFullPowerOff2Mask 0x80
#define     CLI_CHFullPowerOff2Shift 7
#define CLI_CHWaitTimeAfterPowerUp2             29      // 7 Bits, Bit 6-0
#define     CLI_CHWaitTimeAfterPowerUp2Mask 0x7F
#define     CLI_CHWaitTimeAfterPowerUp2Shift 0
#define CLI_CHPIPreset2                         30      // 4 Bits, Bit 7-4
#define     CLI_CHPIPreset2Mask 0xF0
#define     CLI_CHPIPreset2Shift 4
#define CLI_CHPII2                              31      // uint8_t
#define CLI_CHPID2                              32      // uint8_t
#define CLI_CHTargetTempRounding2               33      // 4 Bits, Bit 7-4
#define     CLI_CHTargetTempRounding2Mask 0xF0
#define     CLI_CHTargetTempRounding2Shift 4
#define CLI_CHIsActive2                         33      // 2 Bits, Bit 3-2
#define     CLI_CHIsActive2Mask 0x0C
#define     CLI_CHIsActive2Shift 2
#define CLI_CHPWM2                              34      // uint16_t
#define CLI_CHCoolDeviceSelection               36      // 4 Bits, Bit 7-4
#define     CLI_CHCoolDeviceSelectionMask 0xF0
#define     CLI_CHCoolDeviceSelectionShift 4
#define CLI_CHCoolDeactiveInWinter              37      // 1 Bit, Bit 7
#define     CLI_CHCoolDeactiveInWinterMask 0x80
#define     CLI_CHCoolDeactiveInWinterShift 7
#define CLI_CHHeatDeviceSelection               38      // 4 Bits, Bit 7-4
#define     CLI_CHHeatDeviceSelectionMask 0xF0
#define     CLI_CHHeatDeviceSelectionShift 4
#define CLI_CHHeatDeactiveInSummer              39      // 1 Bit, Bit 7
#define     CLI_CHHeatDeactiveInSummerMask 0x80
#define     CLI_CHHeatDeactiveInSummerShift 7
#define CLI_CHDehumDeviceSelection              40      // 4 Bits, Bit 7-4
#define     CLI_CHDehumDeviceSelectionMask 0xF0
#define     CLI_CHDehumDeviceSelectionShift 4
#define CLI_CHFanDeviceSelection                42      // 4 Bits, Bit 7-4
#define     CLI_CHFanDeviceSelectionMask 0xF0
#define     CLI_CHFanDeviceSelectionShift 4
#define CLI_CHAutoDeviceSelection               44      // 4 Bits, Bit 7-4
#define     CLI_CHAutoDeviceSelectionMask 0xF0
#define     CLI_CHAutoDeviceSelectionShift 4
#define CLI_CHAutoCoolDeviceSelection           45      // 4 Bits, Bit 7-4
#define     CLI_CHAutoCoolDeviceSelectionMask 0xF0
#define     CLI_CHAutoCoolDeviceSelectionShift 4
#define CLI_CHAutoHeatDeviceSelection           45      // 4 Bits, Bit 3-0
#define     CLI_CHAutoHeatDeviceSelectionMask 0x0F
#define     CLI_CHAutoHeatDeviceSelectionShift 0
#define CLI_CHAutoDehumDeviceSelection          46      // 4 Bits, Bit 7-4
#define     CLI_CHAutoDehumDeviceSelectionMask 0xF0
#define     CLI_CHAutoDehumDeviceSelectionShift 4
#define CLI_CHAutoFanDeviceSelection            46      // 4 Bits, Bit 3-0
#define     CLI_CHAutoFanDeviceSelectionMask 0x0F
#define     CLI_CHAutoFanDeviceSelectionShift 0
#define CLI_CHBehaviorOnDeviceChange            47      // 4 Bits, Bit 7-4
#define     CLI_CHBehaviorOnDeviceChangeMask 0xF0
#define     CLI_CHBehaviorOnDeviceChangeShift 4
#define CLI_CHCoolingWinterAllowed              47      // 1 Bit, Bit 3
#define     CLI_CHCoolingWinterAllowedMask 0x08
#define     CLI_CHCoolingWinterAllowedShift 3
#define CLI_CHHeatingSummerAllowed              47      // 1 Bit, Bit 2
#define     CLI_CHHeatingSummerAllowedMask 0x04
#define     CLI_CHHeatingSummerAllowedShift 2
#define CLI_CHFallbackAutoWaitTimeDelayBase     48      // 2 Bits, Bit 7-6
#define     CLI_CHFallbackAutoWaitTimeDelayBaseMask 0xC0
#define     CLI_CHFallbackAutoWaitTimeDelayBaseShift 6
#define CLI_CHFallbackAutoWaitTimeDelayTime     48      // 14 Bits, Bit 13-0
#define     CLI_CHFallbackAutoWaitTimeDelayTimeMask 0x3FFF
#define     CLI_CHFallbackAutoWaitTimeDelayTimeShift 0
#define CLI_CHHysteresisCooling                 50      // 4 Bits, Bit 7-4
#define     CLI_CHHysteresisCoolingMask 0xF0
#define     CLI_CHHysteresisCoolingShift 4
#define CLI_CHHysteresisHeating                 50      // 4 Bits, Bit 3-0
#define     CLI_CHHysteresisHeatingMask 0x0F
#define     CLI_CHHysteresisHeatingShift 0
#define CLI_CHWindowOpenEnabled                 51      // 1 Bit, Bit 7
#define     CLI_CHWindowOpenEnabledMask 0x80
#define     CLI_CHWindowOpenEnabledShift 7
#define CLI_CHWindowOpenCondition1              52      // 4 Bits, Bit 7-4
#define     CLI_CHWindowOpenCondition1Mask 0xF0
#define     CLI_CHWindowOpenCondition1Shift 4
#define CLI_CHWindowOpenAction1                 52      // 4 Bits, Bit 3-0
#define     CLI_CHWindowOpenAction1Mask 0x0F
#define     CLI_CHWindowOpenAction1Shift 0
#define CLI_CHWindowOpenDelayBase1              53      // 2 Bits, Bit 7-6
#define     CLI_CHWindowOpenDelayBase1Mask 0xC0
#define     CLI_CHWindowOpenDelayBase1Shift 6
#define CLI_CHWindowOpenDelayTime1              53      // 14 Bits, Bit 13-0
#define     CLI_CHWindowOpenDelayTime1Mask 0x3FFF
#define     CLI_CHWindowOpenDelayTime1Shift 0
#define CLI_CHWindowOpenTempCorrection1         55      // 8 Bits, Bit 7-0
#define CLI_CHWindowOpenCondition2              56      // 4 Bits, Bit 7-4
#define     CLI_CHWindowOpenCondition2Mask 0xF0
#define     CLI_CHWindowOpenCondition2Shift 4
#define CLI_CHWindowOpenAction2                 56      // 4 Bits, Bit 3-0
#define     CLI_CHWindowOpenAction2Mask 0x0F
#define     CLI_CHWindowOpenAction2Shift 0
#define CLI_CHWindowOpenDelayBase2              57      // 2 Bits, Bit 7-6
#define     CLI_CHWindowOpenDelayBase2Mask 0xC0
#define     CLI_CHWindowOpenDelayBase2Shift 6
#define CLI_CHWindowOpenDelayTime2              57      // 14 Bits, Bit 13-0
#define     CLI_CHWindowOpenDelayTime2Mask 0x3FFF
#define     CLI_CHWindowOpenDelayTime2Shift 0
#define CLI_CHWindowOpenTempCorrection2         59      // 8 Bits, Bit 7-0
#define CLI_CHWindowOpenCondition3              60      // 4 Bits, Bit 7-4
#define     CLI_CHWindowOpenCondition3Mask 0xF0
#define     CLI_CHWindowOpenCondition3Shift 4
#define CLI_CHWindowOpenAction3                 60      // 4 Bits, Bit 3-0
#define     CLI_CHWindowOpenAction3Mask 0x0F
#define     CLI_CHWindowOpenAction3Shift 0
#define CLI_CHWindowOpenDelayBase3              61      // 2 Bits, Bit 7-6
#define     CLI_CHWindowOpenDelayBase3Mask 0xC0
#define     CLI_CHWindowOpenDelayBase3Shift 6
#define CLI_CHWindowOpenDelayTime3              61      // 14 Bits, Bit 13-0
#define     CLI_CHWindowOpenDelayTime3Mask 0x3FFF
#define     CLI_CHWindowOpenDelayTime3Shift 0
#define CLI_CHWindowOpenTempCorrection3         63      // 8 Bits, Bit 7-0
#define CLI_CHWindowOpenCondition4              64      // 4 Bits, Bit 7-4
#define     CLI_CHWindowOpenCondition4Mask 0xF0
#define     CLI_CHWindowOpenCondition4Shift 4
#define CLI_CHWindowOpenAction4                 64      // 4 Bits, Bit 3-0
#define     CLI_CHWindowOpenAction4Mask 0x0F
#define     CLI_CHWindowOpenAction4Shift 0
#define CLI_CHWindowOpenDelayBase4              65      // 2 Bits, Bit 7-6
#define     CLI_CHWindowOpenDelayBase4Mask 0xC0
#define     CLI_CHWindowOpenDelayBase4Shift 6
#define CLI_CHWindowOpenDelayTime4              65      // 14 Bits, Bit 13-0
#define     CLI_CHWindowOpenDelayTime4Mask 0x3FFF
#define     CLI_CHWindowOpenDelayTime4Shift 0
#define CLI_CHWindowOpenTempCorrection4         67      // 8 Bits, Bit 7-0
#define CLI_CHWindowOpenCondition5              68      // 4 Bits, Bit 7-4
#define     CLI_CHWindowOpenCondition5Mask 0xF0
#define     CLI_CHWindowOpenCondition5Shift 4
#define CLI_CHWindowOpenAction5                 68      // 4 Bits, Bit 3-0
#define     CLI_CHWindowOpenAction5Mask 0x0F
#define     CLI_CHWindowOpenAction5Shift 0
#define CLI_CHWindowOpenDelayBase5              69      // 2 Bits, Bit 7-6
#define     CLI_CHWindowOpenDelayBase5Mask 0xC0
#define     CLI_CHWindowOpenDelayBase5Shift 6
#define CLI_CHWindowOpenDelayTime5              69      // 14 Bits, Bit 13-0
#define     CLI_CHWindowOpenDelayTime5Mask 0x3FFF
#define     CLI_CHWindowOpenDelayTime5Shift 0
#define CLI_CHWindowOpenTempCorrection5         71      // 8 Bits, Bit 7-0
#define CLI_CHWindowClose                       72      // 1 Bit, Bit 7
#define     CLI_CHWindowCloseMask 0x80
#define     CLI_CHWindowCloseShift 7
#define CLI_CHWindowCloseWaitTimeDelayBase      73      // 2 Bits, Bit 7-6
#define     CLI_CHWindowCloseWaitTimeDelayBaseMask 0xC0
#define     CLI_CHWindowCloseWaitTimeDelayBaseShift 6
#define CLI_CHWindowCloseWaitTimeDelayTime      73      // 14 Bits, Bit 13-0
#define     CLI_CHWindowCloseWaitTimeDelayTimeMask 0x3FFF
#define     CLI_CHWindowCloseWaitTimeDelayTimeShift 0

// Kanal deaktivieren (zu Testzwecken)
#define ParamCLI_CHChannelDisabled                   ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHChannelDisabled)) & CLI_CHChannelDisabledMask))
// Objekt für relative Solltemperaturänderung
#define ParamCLI_CHKOForRelativTempChange            ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHKOForRelativTempChange)) & CLI_CHKOForRelativTempChangeMask))
// Modus Auswahl schaltet EIN
#define ParamCLI_CHModeSelectionTurnOn               ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHModeSelectionTurnOn)) & CLI_CHModeSelectionTurnOnMask))
// Bei ungültiger Solltemperaturvorgabe
#define ParamCLI_CHTargetLimitHandling               (PT_CLITargetLimitHandling)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHTargetLimitHandling)) & CLI_CHTargetLimitHandlingMask) >> CLI_CHTargetLimitHandlingShift)
// 'Modus Aktueller Status' bei AUS
#define ParamCLI_CHModeFeedbackReturnOff             (PT_CLIModeFeedback)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHModeFeedbackReturnOff)) & CLI_CHModeFeedbackReturnOffMask) >> CLI_CHModeFeedbackReturnOffShift)
// Erhöhen / Verringern um
#define ParamCLI_CHRelativTempChangeHeating          (knx.paramByte(CLI_ParamCalcIndex(CLI_CHRelativTempChangeHeating)))
// Minimal
#define ParamCLI_CHTargetMinHeating                  (knx.paramFloat(CLI_ParamCalcIndex(CLI_CHTargetMinHeating), Float_Enc_DPT9))
// Maximal
#define ParamCLI_CHTargetMaxHeating                  (knx.paramFloat(CLI_ParamCalcIndex(CLI_CHTargetMaxHeating), Float_Enc_DPT9))
// Initialwert
#define ParamCLI_CHTargetDefaultHeating              (knx.paramFloat(CLI_ParamCalcIndex(CLI_CHTargetDefaultHeating), Float_Enc_DPT9))
// Minimal
#define ParamCLI_CHTargetMinCooling                  (knx.paramFloat(CLI_ParamCalcIndex(CLI_CHTargetMinCooling), Float_Enc_DPT9))
// Maximal
#define ParamCLI_CHTargetMaxCooling                  (knx.paramFloat(CLI_ParamCalcIndex(CLI_CHTargetMaxCooling), Float_Enc_DPT9))
// Initialwert
#define ParamCLI_CHTargetDefaultCooling              (knx.paramFloat(CLI_ParamCalcIndex(CLI_CHTargetDefaultCooling), Float_Enc_DPT9))
// Nach Gerätestart
#define ParamCLI_CHInitTemp                          (PT_CLIInit)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHInitTemp)) & CLI_CHInitTempMask) >> CLI_CHInitTempShift)
// Initialwert
#define ParamCLI_CHDefaultMode                       (PT_CLIDefaultHVAC)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHDefaultMode)))
// Nach Gerätestart
#define ParamCLI_CHInitMode                          (PT_CLIInit)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHInitMode)) & CLI_CHInitModeMask) >> CLI_CHInitModeShift)
// Nach Gerätestart
#define ParamCLI_CHInitPower                         (PT_CLIInit)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHInitPower)) & CLI_CHInitPowerMask) >> CLI_CHInitPowerShift)
// Initialwert
#define ParamCLI_CHDefaultPower                      ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHDefaultPower)) & CLI_CHDefaultPowerMask))
// Getrennte Solltemperatur für Heiz- und Kühlbetrieb
#define ParamCLI_CH2TargetTemp                       ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CH2TargetTemp)) & CLI_CH2TargetTempMask))
// Erhöhen / Verringern um
#define ParamCLI_CHRelativTempChangeCooling          (knx.paramByte(CLI_ParamCalcIndex(CLI_CHRelativTempChangeCooling)))
// Modusauswahl über
#define ParamCLI_CHControlMode1                      (PT_CLIControlMode)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHControlMode1)) & CLI_CHControlMode1Mask) >> CLI_CHControlMode1Shift)
// Temperaturregelung über
#define ParamCLI_CHControlTemperature1               (PT_CLIControlTemperature)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHControlTemperature1)) & CLI_CHControlTemperature1Mask)
// Objekt zum vollständigen Ein-/Ausschalten
#define ParamCLI_CHFullPowerOff1                     ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHFullPowerOff1)) & CLI_CHFullPowerOff1Mask))
// Wartezeit nach Einschalten
#define ParamCLI_CHWaitTimeAfterPowerUp1             (PT_CLIWaitTimeAfterPowerUp)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHWaitTimeAfterPowerUp1)) & CLI_CHWaitTimeAfterPowerUp1Mask)
// Heizungstyp
#define ParamCLI_CHPIPreset1                         (PT_CLIPIPreset)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHPIPreset1)) & CLI_CHPIPreset1Mask) >> CLI_CHPIPreset1Shift)
// Proportional
#define ParamCLI_CHPII1                              (knx.paramByte(CLI_ParamCalcIndex(CLI_CHPII1)))
// Nachstellzeit
#define ParamCLI_CHPID1                              (knx.paramByte(CLI_ParamCalcIndex(CLI_CHPID1)))
// Maximale Genauigkeit der Solltemperatur
#define ParamCLI_CHTargetTempRounding1               ((knx.paramByte(CLI_ParamCalcIndex(CLI_CHTargetTempRounding1)) & CLI_CHTargetTempRounding1Mask) >> CLI_CHTargetTempRounding1Shift)
// Ist Aktiv Rückmeldung
#define ParamCLI_CHIsActive1                         (PT_CLIIsActive)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHIsActive1)) & CLI_CHIsActive1Mask) >> CLI_CHIsActive1Shift)
// Pulsweitenmodulation Periode
#define ParamCLI_CHPWM1                              (knx.paramWord(CLI_ParamCalcIndex(CLI_CHPWM1)))
// Modusauswahl über
#define ParamCLI_CHControlMode2                      (PT_CLIControlMode)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHControlMode2)) & CLI_CHControlMode2Mask) >> CLI_CHControlMode2Shift)
// Temperaturregelung über
#define ParamCLI_CHControlTemperature2               (PT_CLIControlTemperature)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHControlTemperature2)) & CLI_CHControlTemperature2Mask)
// Objekt zum vollständigen Ein-/Ausschalten
#define ParamCLI_CHFullPowerOff2                     ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHFullPowerOff2)) & CLI_CHFullPowerOff2Mask))
// Wartezeit nach Einschalten
#define ParamCLI_CHWaitTimeAfterPowerUp2             (PT_CLIWaitTimeAfterPowerUp)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHWaitTimeAfterPowerUp2)) & CLI_CHWaitTimeAfterPowerUp2Mask)
// Heizungstyp
#define ParamCLI_CHPIPreset2                         (PT_CLIPIPreset)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHPIPreset2)) & CLI_CHPIPreset2Mask) >> CLI_CHPIPreset2Shift)
// Proportional
#define ParamCLI_CHPII2                              (knx.paramByte(CLI_ParamCalcIndex(CLI_CHPII2)))
// Nachstellzeit
#define ParamCLI_CHPID2                              (knx.paramByte(CLI_ParamCalcIndex(CLI_CHPID2)))
// Maximale Genauigkeit der Solltemperatur
#define ParamCLI_CHTargetTempRounding2               ((knx.paramByte(CLI_ParamCalcIndex(CLI_CHTargetTempRounding2)) & CLI_CHTargetTempRounding2Mask) >> CLI_CHTargetTempRounding2Shift)
// Ist Aktiv Rückmeldung
#define ParamCLI_CHIsActive2                         (PT_CLIIsActive)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHIsActive2)) & CLI_CHIsActive2Mask) >> CLI_CHIsActive2Shift)
// Pulsweitenmodulation Periode
#define ParamCLI_CHPWM2                              (knx.paramWord(CLI_ParamCalcIndex(CLI_CHPWM2)))
// Durch
#define ParamCLI_CHCoolDeviceSelection               (PT_CLIDeviceSelection)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHCoolDeviceSelection)) & CLI_CHCoolDeviceSelectionMask) >> CLI_CHCoolDeviceSelectionShift)
// Kühlen im Winterbetrieb gesperrt
#define ParamCLI_CHCoolDeactiveInWinter              ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHCoolDeactiveInWinter)) & CLI_CHCoolDeactiveInWinterMask))
// Durch
#define ParamCLI_CHHeatDeviceSelection               (PT_CLIDeviceSelection)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHHeatDeviceSelection)) & CLI_CHHeatDeviceSelectionMask) >> CLI_CHHeatDeviceSelectionShift)
// Heizen im Sommerbetrieb gesperrt
#define ParamCLI_CHHeatDeactiveInSummer              ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHHeatDeactiveInSummer)) & CLI_CHHeatDeactiveInSummerMask))
// Durch
#define ParamCLI_CHDehumDeviceSelection              (PT_CLIDeviceSelection)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHDehumDeviceSelection)) & CLI_CHDehumDeviceSelectionMask) >> CLI_CHDehumDeviceSelectionShift)
// Durch
#define ParamCLI_CHFanDeviceSelection                (PT_CLIDeviceSelection)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHFanDeviceSelection)) & CLI_CHFanDeviceSelectionMask) >> CLI_CHFanDeviceSelectionShift)
// Durch
#define ParamCLI_CHAutoDeviceSelection               (PT_CLIDeviceSelection)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHAutoDeviceSelection)) & CLI_CHAutoDeviceSelectionMask) >> CLI_CHAutoDeviceSelectionShift)
// Kühlen Auswahl durch
#define ParamCLI_CHAutoCoolDeviceSelection           (PT_CLIAutomaticDevice)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHAutoCoolDeviceSelection)) & CLI_CHAutoCoolDeviceSelectionMask) >> CLI_CHAutoCoolDeviceSelectionShift)
// Heizen Auswahl durch
#define ParamCLI_CHAutoHeatDeviceSelection           (PT_CLIAutomaticDevice)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHAutoHeatDeviceSelection)) & CLI_CHAutoHeatDeviceSelectionMask)
// Entfeuchten Auswahl durch
#define ParamCLI_CHAutoDehumDeviceSelection          (PT_CLIAutomaticDevice)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHAutoDehumDeviceSelection)) & CLI_CHAutoDehumDeviceSelectionMask) >> CLI_CHAutoDehumDeviceSelectionShift)
// Ventilator Auswahl durch
#define ParamCLI_CHAutoFanDeviceSelection            (PT_CLIAutomaticDevice)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHAutoFanDeviceSelection)) & CLI_CHAutoFanDeviceSelectionMask)
// Manuelle Änderung am Kühl-/Heizsystem
#define ParamCLI_CHBehaviorOnDeviceChange            (PT_CLIBehaviorDeviceChange)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHBehaviorOnDeviceChange)) & CLI_CHBehaviorOnDeviceChangeMask) >> CLI_CHBehaviorOnDeviceChangeShift)
// Kühlen im Winterbetrieb erlaubt
#define ParamCLI_CHCoolingWinterAllowed              ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHCoolingWinterAllowed)) & CLI_CHCoolingWinterAllowedMask))
// Heizen im Sommerbetrieb erlaubt
#define ParamCLI_CHHeatingSummerAllowed              ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHHeatingSummerAllowed)) & CLI_CHHeatingSummerAllowedMask))
// 
#define ParamCLI_CHFallbackAutoWaitTimeDelayBase     ((knx.paramByte(CLI_ParamCalcIndex(CLI_CHFallbackAutoWaitTimeDelayBase)) & CLI_CHFallbackAutoWaitTimeDelayBaseMask) >> CLI_CHFallbackAutoWaitTimeDelayBaseShift)
// 
#define ParamCLI_CHFallbackAutoWaitTimeDelayTime     (knx.paramWord(CLI_ParamCalcIndex(CLI_CHFallbackAutoWaitTimeDelayTime)) & CLI_CHFallbackAutoWaitTimeDelayTimeMask)
//  (in Millisekunden)
#define ParamCLI_CHFallbackAutoWaitTimeDelayTimeMS   (paramDelay(knx.paramWord(CLI_ParamCalcIndex(CLI_CHFallbackAutoWaitTimeDelayTime))))
// Hysterese Kühlen
#define ParamCLI_CHHysteresisCooling                 (PT_CLIHysteresis)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHHysteresisCooling)) & CLI_CHHysteresisCoolingMask) >> CLI_CHHysteresisCoolingShift)
// Hysterese Heizen
#define ParamCLI_CHHysteresisHeating                 (PT_CLIHysteresis)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHHysteresisHeating)) & CLI_CHHysteresisHeatingMask)
// Fenster offen Behandlung
#define ParamCLI_CHWindowOpenEnabled                 ((bool)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenEnabled)) & CLI_CHWindowOpenEnabledMask))
// Ausführen
#define ParamCLI_CHWindowOpenCondition1              (PT_CLIWindowOpenCondition)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenCondition1)) & CLI_CHWindowOpenCondition1Mask) >> CLI_CHWindowOpenCondition1Shift)
// Aktion
#define ParamCLI_CHWindowOpenAction1                 (PT_CLIWindowOpenAction)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenAction1)) & CLI_CHWindowOpenAction1Mask)
// Nach Einheit
#define ParamCLI_CHWindowOpenDelayBase1              ((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayBase1)) & CLI_CHWindowOpenDelayBase1Mask) >> CLI_CHWindowOpenDelayBase1Shift)
// Nach
#define ParamCLI_CHWindowOpenDelayTime1              (knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayTime1)) & CLI_CHWindowOpenDelayTime1Mask)
// Nach (in Millisekunden)
#define ParamCLI_CHWindowOpenDelayTime1MS            (paramDelay(knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayTime1))))
// Kühlbetrieb plus / Heizbetrieb minus
#define ParamCLI_CHWindowOpenTempCorrection1         (knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenTempCorrection1)))
// Ausführen
#define ParamCLI_CHWindowOpenCondition2              (PT_CLIWindowOpenCondition)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenCondition2)) & CLI_CHWindowOpenCondition2Mask) >> CLI_CHWindowOpenCondition2Shift)
// Aktion
#define ParamCLI_CHWindowOpenAction2                 (PT_CLIWindowOpenAction)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenAction2)) & CLI_CHWindowOpenAction2Mask)
// Nach Einheit
#define ParamCLI_CHWindowOpenDelayBase2              ((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayBase2)) & CLI_CHWindowOpenDelayBase2Mask) >> CLI_CHWindowOpenDelayBase2Shift)
// Nach
#define ParamCLI_CHWindowOpenDelayTime2              (knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayTime2)) & CLI_CHWindowOpenDelayTime2Mask)
// Nach (in Millisekunden)
#define ParamCLI_CHWindowOpenDelayTime2MS            (paramDelay(knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayTime2))))
// Kühlbetrieb plus / Heizbetrieb minus
#define ParamCLI_CHWindowOpenTempCorrection2         (knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenTempCorrection2)))
// Ausführen
#define ParamCLI_CHWindowOpenCondition3              (PT_CLIWindowOpenCondition)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenCondition3)) & CLI_CHWindowOpenCondition3Mask) >> CLI_CHWindowOpenCondition3Shift)
// Aktion
#define ParamCLI_CHWindowOpenAction3                 (PT_CLIWindowOpenAction)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenAction3)) & CLI_CHWindowOpenAction3Mask)
// Nach Einheit
#define ParamCLI_CHWindowOpenDelayBase3              ((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayBase3)) & CLI_CHWindowOpenDelayBase3Mask) >> CLI_CHWindowOpenDelayBase3Shift)
// Nach
#define ParamCLI_CHWindowOpenDelayTime3              (knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayTime3)) & CLI_CHWindowOpenDelayTime3Mask)
// Nach (in Millisekunden)
#define ParamCLI_CHWindowOpenDelayTime3MS            (paramDelay(knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayTime3))))
// Kühlbetrieb plus / Heizbetrieb minus
#define ParamCLI_CHWindowOpenTempCorrection3         (knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenTempCorrection3)))
// Ausführen
#define ParamCLI_CHWindowOpenCondition4              (PT_CLIWindowOpenCondition)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenCondition4)) & CLI_CHWindowOpenCondition4Mask) >> CLI_CHWindowOpenCondition4Shift)
// Aktion
#define ParamCLI_CHWindowOpenAction4                 (PT_CLIWindowOpenAction)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenAction4)) & CLI_CHWindowOpenAction4Mask)
// Nach Einheit
#define ParamCLI_CHWindowOpenDelayBase4              ((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayBase4)) & CLI_CHWindowOpenDelayBase4Mask) >> CLI_CHWindowOpenDelayBase4Shift)
// Nach
#define ParamCLI_CHWindowOpenDelayTime4              (knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayTime4)) & CLI_CHWindowOpenDelayTime4Mask)
// Nach (in Millisekunden)
#define ParamCLI_CHWindowOpenDelayTime4MS            (paramDelay(knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayTime4))))
// Kühlbetrieb plus / Heizbetrieb minus
#define ParamCLI_CHWindowOpenTempCorrection4         (knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenTempCorrection4)))
// Ausführen
#define ParamCLI_CHWindowOpenCondition5              (PT_CLIWindowOpenCondition)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenCondition5)) & CLI_CHWindowOpenCondition5Mask) >> CLI_CHWindowOpenCondition5Shift)
// Aktion
#define ParamCLI_CHWindowOpenAction5                 (PT_CLIWindowOpenAction)(knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenAction5)) & CLI_CHWindowOpenAction5Mask)
// Nach Einheit
#define ParamCLI_CHWindowOpenDelayBase5              ((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayBase5)) & CLI_CHWindowOpenDelayBase5Mask) >> CLI_CHWindowOpenDelayBase5Shift)
// Nach
#define ParamCLI_CHWindowOpenDelayTime5              (knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayTime5)) & CLI_CHWindowOpenDelayTime5Mask)
// Nach (in Millisekunden)
#define ParamCLI_CHWindowOpenDelayTime5MS            (paramDelay(knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowOpenDelayTime5))))
// Kühlbetrieb plus / Heizbetrieb minus
#define ParamCLI_CHWindowOpenTempCorrection5         (knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowOpenTempCorrection5)))
// Aktionen rückgängig
#define ParamCLI_CHWindowClose                       (PT_CLIWindowClose)((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowClose)) & CLI_CHWindowCloseMask) >> CLI_CHWindowCloseShift)
// 
#define ParamCLI_CHWindowCloseWaitTimeDelayBase      ((knx.paramByte(CLI_ParamCalcIndex(CLI_CHWindowCloseWaitTimeDelayBase)) & CLI_CHWindowCloseWaitTimeDelayBaseMask) >> CLI_CHWindowCloseWaitTimeDelayBaseShift)
// 
#define ParamCLI_CHWindowCloseWaitTimeDelayTime      (knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowCloseWaitTimeDelayTime)) & CLI_CHWindowCloseWaitTimeDelayTimeMask)
//  (in Millisekunden)
#define ParamCLI_CHWindowCloseWaitTimeDelayTimeMS    (paramDelay(knx.paramWord(CLI_ParamCalcIndex(CLI_CHWindowCloseWaitTimeDelayTime))))

// deprecated
#define CLI_KoOffset 400

// Communication objects per channel (multiple occurrence)
#define CLI_KoBlockOffset 400
#define CLI_KoBlockSize 50

#define CLI_KoCalcNumber(index) (index + CLI_KoBlockOffset + _channelIndex * CLI_KoBlockSize)
#define CLI_KoCalcIndex(number) ((number >= CLI_KoCalcNumber(0) && number < CLI_KoCalcNumber(CLI_KoBlockSize)) ? (number - CLI_KoBlockOffset) % CLI_KoBlockSize : -1)
#define CLI_KoCalcChannel(number) ((number >= CLI_KoBlockOffset && number < CLI_KoBlockOffset + CLI_ChannelCount * CLI_KoBlockSize) ? (number - CLI_KoBlockOffset) / CLI_KoBlockSize : -1)

#define CLI_KoCReserve 49
#define CLI_KoCModeSelection 0
#define CLI_KoCModeSelectionFb 1
#define CLI_KoCPower 2
#define CLI_KoCPowerFb 3
#define CLI_KoCTargetTemp 4
#define CLI_KoCTargetTempFb 5
#define CLI_KoCTargetTempRelativ 6
#define CLI_KoCRoomTemp 7
#define CLI_KoCActiveMode 8
#define CLI_KoCAutoReqHeat 9
#define CLI_KoCAutoReqCool 10
#define CLI_KoCAutoReqDehum 11
#define CLI_KoCAutoReqFan 12
#define CLI_KoCKo13 13
#define CLI_KoCKo14 14
#define CLI_KoCKo15 15
#define CLI_KoCKo16 16
#define CLI_KoCKo17 17
#define CLI_KoCKo18 18
#define CLI_KoCKo19 19
#define CLI_KoCKo20 20
#define CLI_KoCDev1Power 21
#define CLI_KoCDev1Set 22
#define CLI_KoCDev1PWM 23
#define CLI_KoCDev1SetFb 24
#define CLI_KoCDev1RoomTemp 25
#define CLI_KoCDev1IsActive 26
#define CLI_KoCKo26 27
#define CLI_KoCKo27 28
#define CLI_KoCKo28 29
#define CLI_KoCKo29 30
#define CLI_KoCKo30 31
#define CLI_KoCKo31 32
#define CLI_KoCKo32 33
#define CLI_KoCKo33 34
#define CLI_KoCDev2Power 35
#define CLI_KoCDev2Set 36
#define CLI_KoCDev2PWM 37
#define CLI_KoCDev2SetFb 38
#define CLI_KoCDev2RoomTemp 39
#define CLI_KoCDev2IsActive 40
#define CLI_KoCWindowOpen 41
#define CLI_KoCWindowOpenAlarm 42

// Reserve
#define KoCLI_CReserve                            (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCReserve)))
// {{0:HVAC %C%}}: Modus Auswahl
#define KoCLI_CModeSelection                      (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCModeSelection)))
// {{0:HVAC %C%}}: Modus Aktuelle Auswahl
#define KoCLI_CModeSelectionFb                    (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCModeSelectionFb)))
// {{0:HVAC %C%}}: Ein/Aus
#define KoCLI_CPower                              (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCPower)))
// {{0:HVAC %C%}}: Aktueller Ein/Aus Zustand
#define KoCLI_CPowerFb                            (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCPowerFb)))
// {{0:HVAC %C%}}: Solltemperatur
#define KoCLI_CTargetTemp                         (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCTargetTemp)))
// {{0:HVAC %C%}}: Aktuelle Solltemperatur
#define KoCLI_CTargetTempFb                       (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCTargetTempFb)))
// {{0:HVAC %C%}}: Solltemperatur verringern/erhöhen
#define KoCLI_CTargetTempRelativ                  (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCTargetTempRelativ)))
// {{0:HVAC %C%}}: Raumtemperatur
#define KoCLI_CRoomTemp                           (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCRoomTemp)))
// {{0:HVAC %C%}}: Aktiver Modus
#define KoCLI_CActiveMode                         (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCActiveMode)))
// {{0:HVAC %C%}}: Anforderung Heizen für Automatik
#define KoCLI_CAutoReqHeat                        (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCAutoReqHeat)))
// {{0:HVAC %C%}}: Anforderung Kühlen für Automatik
#define KoCLI_CAutoReqCool                        (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCAutoReqCool)))
// {{0:HVAC %C%}}: Anforderung Entfeuchtung für Automatik
#define KoCLI_CAutoReqDehum                       (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCAutoReqDehum)))
// {{0:HVAC %C%}}: Anforderung Lüfter für Automatik
#define KoCLI_CAutoReqFan                         (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCAutoReqFan)))
// 
#define KoCLI_CKo13                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo13)))
// 
#define KoCLI_CKo14                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo14)))
// 
#define KoCLI_CKo15                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo15)))
// 
#define KoCLI_CKo16                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo16)))
// 
#define KoCLI_CKo17                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo17)))
// 
#define KoCLI_CKo18                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo18)))
// 
#define KoCLI_CKo19                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo19)))
// 
#define KoCLI_CKo20                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo20)))
// {{0:HVAC %C% Kühl-/Heizsystem 1}}: Strom
#define KoCLI_CDev1Power                          (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev1Power)))
// {{0:HVAC %C% Kühl-/Heizsystem 1}}: Solltemperatur
#define KoCLI_CDev1Set                            (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev1Set)))
// {{0:HVAC Kühl-/Heizsystem 1 %C%}}: Pulsweitenmodulation
#define KoCLI_CDev1PWM                            (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev1PWM)))
// {{0:HVAC %C% Kühl-/Heizsystem 1}}: Solltemperatur Rückmeldung
#define KoCLI_CDev1SetFb                          (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev1SetFb)))
// 
#define KoCLI_CDev1RoomTemp                       (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev1RoomTemp)))
// 
#define KoCLI_CDev1IsActive                       (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev1IsActive)))
// 
#define KoCLI_CKo26                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo26)))
// 
#define KoCLI_CKo27                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo27)))
// 
#define KoCLI_CKo28                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo28)))
// 
#define KoCLI_CKo29                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo29)))
// 
#define KoCLI_CKo30                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo30)))
// 
#define KoCLI_CKo31                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo31)))
// 
#define KoCLI_CKo32                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo32)))
// 
#define KoCLI_CKo33                               (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCKo33)))
// {{0:HVAC %C%: Kühl-/Heizsystem 2}}: Strom
#define KoCLI_CDev2Power                          (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev2Power)))
// {{0:HVAC %C%: Kühl-/Heizsystem 2}}: Solltemperatur
#define KoCLI_CDev2Set                            (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev2Set)))
// {{0:HVAC Kühl-/Heizsystem 2 %C%}}: Pulsweitenmodulation
#define KoCLI_CDev2PWM                            (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev2PWM)))
// {{0:HVAC %C%: Kühl-/Heizsystem 2}}: Solltemperatur Rückmeldung
#define KoCLI_CDev2SetFb                          (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev2SetFb)))
// 
#define KoCLI_CDev2RoomTemp                       (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev2RoomTemp)))
// 
#define KoCLI_CDev2IsActive                       (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCDev2IsActive)))
// {{0:HVAC %C%}}: Fenster offen
#define KoCLI_CWindowOpen                         (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCWindowOpen)))
// {{0:HVAC %C%}}: Fenster offen Alarm
#define KoCLI_CWindowOpenAlarm                    (knx.getGroupObject(CLI_KoCalcNumber(CLI_KoCWindowOpenAlarm)))

#define HZW_VisibleSensors                      1214      // uint8_t
#define HZW_SendCycle                           1215      // uint8_t
#define HZW_SendChange                          1216      // uint8_t
#define HZW_Supply                              1217      // 8 Bits, Bit 7-0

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
#define HZW_ParamBlockOffset 1218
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
enum class PT_CLIInit
{
    Saved = 0,
    ReadFromBus = 1,
    ReadFromBusOrSaved = 2
};

enum class PT_CLIHVAC
{
    Off = 6,
    Auto = 0,
    Heating = 1,
    Cooling = 3,
    Fan = 9,
    Dehumification = 14
};

enum class PT_CLIDefaultHVAC
{
    DependentOnSeason = 254,
    Off = 6,
    Auto = 0,
    Heating = 1,
    Cooling = 3,
    Fan = 9,
    Dehumification = 14
};

enum class PT_CLIModeChange
{
    Deactivated = 255,
    Off = 6,
    Auto = 0,
    Heating = 1,
    Cooling = 3,
    Fan = 9,
    Dehumification = 14
};

enum class PT_CLIHysteresis
{
    Hysteresis0_5 = 0,
    Hysteresis1_0 = 1,
    Hysteresis2_0 = 2
};

enum class PT_CLIControlMode
{
    HVAC = 0,
    HVAC_AND_POWER = 1,
    ONE_OBJECT_PER_MODE = 2
};

enum class PT_CLIControlTemperature
{
    TargetTemperature = 0,
    Setpoint = 1,
    PulseWidthModulation = 2,
    FakeSetTemperature = 3
};

enum class PT_CLIWaitTimeAfterPowerUp
{
    WaitTime1s = 0,
    WaitTime5s = 1,
    WaitTime10s = 2,
    WaitTime20s = 3,
    WaitTime30s = 4
};

enum class PT_CLIAverageTemperatureCalculation
{
    EveryHour = 0,
    MannheimHours = 1,
    MinMaxAverage = 2,
    GroupObjectDailyAverage = 3
};

enum class PT_CLIDeviceSelection
{
    Disabled = 0,
    CoolingHeatingSystem1 = 1,
    CoolingHeatingSystem2 = 2,
    CoolingHeatingSystem1And2 = 3
};

enum class PT_CLIDeviceSelectionFix
{
    CLI_DeviceName = 0,
    ExternalCoolingHeatingSystem = 1
};

enum class PT_CLIWindowOpenCondition
{
    Disabled = 0,
    IfHeating = 1,
    IfCooling = 2,
    IfHeatingOrCooling = 3,
    Always = 4
};

enum class PT_CLIWindowOpenAction
{
    SetpointAdjustment = 0,
    RevertSetpointAdjustment = 1,
    DisableHeatingCooling = 2,
    DisableHeatingCoolingOnlyInAuto = 3,
    EnableHeatingCooling = 4,
    DoNotForwardRoomTemperatureChange = 5,
    ForwardRoomTemperatureChange = 6,
    WindowOpenAlarm = 7,
    WindowOpenAlarmActiveHeatingCooling = 8
};

enum class PT_CLIWindowClose
{
    RoomTempStable = 0,
    WaitTime = 1
};

enum class PT_CLIPIPreset
{
    FloorHeating = 0,
    Radiator = 1,
    AirHeating = 2,
    Custom = 15
};

enum class PT_CLITargetLimitHandling
{
    MinMax = 0,
    Ignore = 1
};

enum class PT_CLIAutomaticDevice
{
    Disabled = 0,
    OpenKNXAutomatic = 1,
    RequestByGroupObject = 2
};

enum class PT_CLIIsActive
{
    Calculated = 0,
    FeedbackOnOff = 1,
    FeedbackPercent = 2
};

enum class PT_CLIBehaviorDeviceChange
{
    LeavesAutomaticModeTemp = 0,
    LeavesAutomaticMode = 1,
    OpenKNXOverridesSelection = 2
};

enum class PT_CLIModeFeedback
{
    ReturnLastActiveMode = 0,
    ReturnOff = 1
};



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
