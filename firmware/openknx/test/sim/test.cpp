#include "HeizungsaktorModul.h"
Knx knx; OKX openknx;
extern float simLoad[12]; extern bool simMains; extern uint16_t simButtons; extern uint32_t simLed[14];
static void setBits(int off, uint8_t mask, uint8_t shift, uint8_t v){ knx.par[off] = (knx.par[off] & ~mask) | ((v<<shift)&mask); }
#define CH(i,idx) ((idx) + HZA_ParamBlockOffset + (i)*HZA_ParamBlockSize)
static void chan(int i,bool act,bool sw,bool no,bool det,int start,bool lock,int em,int lv){
  setBits(CH(i,HZA_ChActive),HZA_ChActiveMask,HZA_ChActiveShift,act); setBits(CH(i,HZA_ChInput),HZA_ChInputMask,HZA_ChInputShift,sw);
  setBits(CH(i,HZA_ChValve),HZA_ChValveMask,HZA_ChValveShift,no); setBits(CH(i,HZA_ChDetect),HZA_ChDetectMask,HZA_ChDetectShift,det);
  setBits(CH(i,HZA_ChStatusSend),HZA_ChStatusSendMask,HZA_ChStatusSendShift,1); setBits(CH(i,HZA_ChStart),HZA_ChStartMask,HZA_ChStartShift,start);
  setBits(CH(i,HZA_ChLockUse),HZA_ChLockUseMask,HZA_ChLockUseShift,lock); knx.par[CH(i,HZA_ChEmergencyValue)]=em; knx.par[CH(i,HZA_ChLockValue)]=lv; }
static HeizungsaktorModul &M = openknxHeizungsaktorModul;
static uint16_t lastWord=0xffff; static uint32_t onMs[12]; static uint32_t t0;
struct Peek : Hza::Base {};
static void run(uint32_t ms){ Peek b; for(uint32_t e=simMillis+ms; simMillis<e; simMillis+=5){ M.loop(true); uint16_t w=b.outputs();
   for(int k=0;k<12;k++) if(w>>k&1) onMs[k]+=5;
   if(w!=lastWord){ printf("  [%7.1fs] Ausgaenge %03X\n", simMillis/1000.0, w); lastWord=w; } } }
static void send(int ko, double v, uint8_t raw=0){ GroupObject &g=knx.getGroupObject(ko); g.v=v; g.raw[0]=raw; M.processInputKo(g); }
#define KO(i,idx) ((idx)+HZA_KoBlockOffset+(i)*HZA_KoBlockSize)
int main(){
  knx.par[HZA_VisibleChannels]=12; knx.par[HZA_FrontControl]=0; setBits(HZA_FrontControl,HZA_FrontControlMask,HZA_FrontControlShift,1);
  setBits(HZA_ValveProtect,HZA_ValveProtectMask,HZA_ValveProtectShift,0); setBits(HZA_SummerObject,HZA_SummerObjectMask,HZA_SummerObjectShift,1);
  setBits(HZA_CurrentSend,HZA_CurrentSendMask,HZA_CurrentSendShift,0); setBits(HZA_DemandSend,HZA_DemandSendMask,HZA_DemandSendShift,1);
  knx.par[HZA_PwmCycle]=10; knx.par[HZA_ProtectDays]=7; knx.par[HZA_ProtectMinutes]=5; knx.par[HZA_MonitorTime]=30; knx.par[HZA_ManualTimeout]=2; knx.par[HZA_StatusCycle]=0;
  knx.par[HZA_CurrentMinChange]=0; knx.par[HZA_CurrentMinChange+1]=50; knx.par[HZA_CurrentCycle]=0;
  for(int i=0;i<12;i++) chan(i, i<8, false, i==6, true, 0, i==1, 30, 0);
  float loads[12]={8,90,0,2500,9000,90,90,90,90,90,90,90}; for(int i=0;i<12;i++) simLoad[i]=loads[i];
  M.setup(true); M.processAfterStartupDelay();
  puts("== 1: Start, Kanal 7 ist stromlos offen (muss einschalten)"); run(5000);
  puts("== 2: Kanal 1 = 100 %, Kanal 2 = 50 %, Kanal 3 = 100 % (kein Antrieb)");
  send(KO(0,HZA_KoChValue),0,255); send(KO(1,HZA_KoChValue),0,128); send(KO(2,HZA_KoChValue),0,255);
  for(int k=0;k<12;k++) onMs[k]=0; t0=simMillis; run(20*60*1000);
  printf("   Einschaltdauer in 20 min: K1 %.0f %%, K2 %.0f %%, K3 %.0f %%, K7 %.0f %%\n", onMs[0]/12000.0, onMs[1]/12000.0, onMs[2]/12000.0, onMs[6]/12000.0);
  puts("== 3: Sperre Kanal 2 (Wert 0 %)"); send(KO(1,HZA_KoChLock),1); run(3000);
  puts("== 4: Kanal 4 mit 2,5 A Last (Effektivwert über 1,8 A, Spitze unter 6 A)"); send(KO(3,HZA_KoChValue),0,255); run(15000);
  puts("== 5: Kanal 5 mit 9 A Last (Spitzenwert)"); send(KO(4,HZA_KoChValue),0,255); run(15000);
  puts("== 6: Stoerungen zuruecksetzen, Kanal 4/5 auf 0"); send(KO(3,HZA_KoChValue),0,0); send(KO(4,HZA_KoChValue),0,0); send(HZA_KoFaultReset,1); run(3000);
  puts("== 7: Antriebsspannung (Sicherung) faellt 5 s aus"); simMains=false; run(5000); simMains=true; run(6000);
  puts("== 8: Handbetrieb: HAND, dann Taste Kanal 8, Rueckfall nach 2 min"); simButtons=1; run(100); simButtons=0; run(100); simButtons=1<<8; run(100); simButtons=0; run(3000);
  printf("   LED HAND %06X, LED Kanal 8 %06X, LED Kanal 3 %06X\n", simLed[1], simLed[9], simLed[4]); run(125000);
  puts("== 9: Sommerbetrieb ein"); send(HZA_KoSummer,1); run(3000);
  puts("== 10: Sommer aus, 31 min kein Telegramm -> Notbetrieb 30 %"); send(HZA_KoSummer,0); for(int k=0;k<12;k++) onMs[k]=0; run(31*60*1000); run(20*60*1000);
  printf("   Einschaltdauer in den 51 min: K1 %.0f %%, K6 %.0f %%\n", onMs[0]/30600.0, onMs[5]/30600.0);
  return 0; }
