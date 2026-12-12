// Ablauf-Simulation Rücklauf/Abgleich: Vorlauf 35 Grad, drei Heizkreise mit unterschiedlicher Spreizung
// (Kreis 1 kurz: 2 K, Kreis 2: 5,5 K, Kreis 3 lang: 8 K). Einfaches Modell: bei offenem Ventil nähert sich der
// Rücklauf dem Wert Vorlauf minus Spreizung, bei geschlossenem kühlt er Richtung 22 Grad ab.
#include "HeizungsaktorModul.h"
Knx knx; OKX openknx;
extern float simLoad[12]; extern float simWire[4]; uint16_t simOutputs();
static void bits(int off, uint8_t mask, uint8_t shift, uint8_t v){ knx.par[off] = (knx.par[off] & ~mask) | ((v<<shift)&mask); }
static void flt(int off, float f){ uint8_t b[4]; memcpy(b,&f,4); knx.par[off]=b[3]; knx.par[off+1]=b[2]; knx.par[off+2]=b[1]; knx.par[off+3]=b[0]; }
#define C(i,idx) ((idx) + HZA_ParamBlockOffset + (i)*HZA_ParamBlockSize)
#define KO(i,idx) ((idx)+HZA_KoBlockOffset+(i)*HZA_KoBlockSize)
static HeizungsaktorModul &M = openknxHeizungsaktorModul;
static const float drop[3]={2.0f,5.5f,8.0f};
static uint32_t openMs[3];
static void run(uint32_t ms){ for(uint32_t e=simMillis+ms; simMillis<e; simMillis+=10){ M.loop(true);
    if(simMillis%1000==0){ uint16_t w=simOutputs(); for(int k=0;k<3;k++){ bool open=w>>k&1; float goal=open?35-drop[k]:22, tau=open?120:900;
        simWire[k+1]+= (goal-simWire[k+1])/tau; if(open) openMs[k]+=1000; } } } }
static void send(int ko, double v, uint8_t raw=0){ GroupObject &g=knx.getGroupObject(ko); g.v=v; g.raw[0]=raw; M.processInputKo(g); }
int main(){
  knx.par[HZA_VisibleChannels]=3; knx.par[HZA_PwmCycle]=10; knx.par[HZA_ProtectDays]=7; knx.par[HZA_ProtectMinutes]=5; flt(HZA_SpreadCool,3); knx.par[HZA_BalancePause]=10; knx.par[HZA_RunMinutes]=20;
  knx.par[HZW_VisibleSensors]=4; knx.par[HZW_SendCycle]=0; knx.par[HZW_SendChange]=50; knx.par[HZW_Supply]=1;
  for(int i=0;i<4;i++){ int o=HZW_ParamBlockOffset+i*HZW_ParamBlockSize; bits(o+HZW_ChActive,HZW_ChActiveMask,HZW_ChActiveShift,1); flt(o+HZW_ChOffset,0); }
  for(int i=0;i<3;i++){ bits(C(i,HZA_ChActive),HZA_ChActiveMask,HZA_ChActiveShift,1); knx.par[C(i,HZA_ChReturnSensor)]=2+i; flt(C(i,HZA_ChSpreadTarget),5); flt(C(i,HZA_ChReturnLimit),0);
     bits(C(i,HZA_ChBalance),HZA_ChBalanceMask,HZA_ChBalanceShift,1); simLoad[i]=90; }
  simWire[0]=35; simWire[1]=simWire[2]=simWire[3]=22;
  M.setup(true); M.processAfterStartupDelay();
  puts("== 1: alle drei Kreise 100 %, selbsttaetiger Abgleich, 3 Stunden");
  for(int i=0;i<3;i++) send(KO(i,HZA_KoChValue),0,255);
  run(3*3600*1000);
  printf("   Ventil offen: Kreis 1 %.0f %%, Kreis 2 %.0f %%, Kreis 3 %.0f %% der Zeit; Ruecklauf %.1f / %.1f / %.1f\n", openMs[0]/108000.0, openMs[1]/108000.0, openMs[2]/108000.0, simWire[1], simWire[2], simWire[3]);
  puts("== 2: Messlauf (20 min, alle offen), Ergebnis = empfohlener Durchfluss");
  send(HZA_KoRunStart,1); run(21*60*1000);
  puts("== 3: Vorlauf faellt auf 22 Grad (Waermeerzeuger aus): der Abgleich darf nicht mehr sperren");
  simWire[0]=22; for(int k=0;k<3;k++) openMs[k]=0; run(3600*1000);
  printf("   Ventil offen: %.0f / %.0f / %.0f %%\n", openMs[0]/36000.0, openMs[1]/36000.0, openMs[2]/36000.0);
  M.processCommand("hza", false);
  return 0; }
