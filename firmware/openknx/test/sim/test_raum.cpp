// Ablauf-Simulation der Raumregler: drei Räume, gemischter Betrieb, Kühlung über einen gemeinsamen Kanal
#include "HeizungsaktorModul.h"
Knx knx; OKX openknx;
extern float simLoad[12]; extern bool simMains; extern float simWire[2];
static void bits(int off, uint8_t mask, uint8_t shift, uint8_t v){ knx.par[off] = (knx.par[off] & ~mask) | ((v<<shift)&mask); }
static void flt(int off, float f){ uint8_t b[4]; memcpy(b,&f,4); knx.par[off]=b[3]; knx.par[off+1]=b[2]; knx.par[off+2]=b[1]; knx.par[off+3]=b[0]; }
#define R(i,idx) ((idx) + HZR_ParamBlockOffset + (i)*HZR_ParamBlockSize)
#define RB(i,n,v) bits(R(i,HZR_Ch##n), HZR_Ch##n##Mask, HZR_Ch##n##Shift, v)
#define C(i,idx) ((idx) + HZA_ParamBlockOffset + (i)*HZA_ParamBlockSize)
#define KR(i,idx) ((idx)+HZR_KoBlockOffset+(i)*HZR_KoBlockSize)
static HeizungsaktorModul &M = openknxHeizungsaktorModul;
static void room(int i,int mode,int boost,bool fan){
  RB(i,Active,1); RB(i,Mode,mode); RB(i,ShiftType,0); RB(i,WindowAction,0); RB(i,FanUse,fan); RB(i,HumidityBlock,1); RB(i,BoostMode,boost); RB(i,FanStages,3); RB(i,StartMode,1);
  flt(R(i,HZR_ChBase),21); flt(R(i,HZR_ChDeadzone),3); flt(R(i,HZR_ChStandbyDelta),2); flt(R(i,HZR_ChNightDelta),3); flt(R(i,HZR_ChFrostTemp),7); flt(R(i,HZR_ChHeatTemp),35);
  flt(R(i,HZR_ChShiftMax),3); flt(R(i,HZR_ChBoostDelta),2); knx.par[R(i,HZR_ChWindowDelay)]=0; knx.par[R(i,HZR_ChWindowDelay)+1]=60; knx.par[R(i,HZR_ChBoostMinutes)]=30;
  knx.par[R(i,HZR_ChHumiditySet)]=60; knx.par[R(i,HZR_ChHumidityLimit)]=65; knx.par[R(i,HZR_ChEmergency)]=30; }
struct Peek : Hza::Base {};
static uint16_t lastWord=0xffff;
static void run(uint32_t ms){ Peek b; for(uint32_t e=simMillis+ms; simMillis<e; simMillis+=10){ M.loop(true); uint16_t w=b.outputs();
   if(w!=lastWord){ printf("  [%7.1fs] Ausgaenge %03X\n", simMillis/1000.0, w); lastWord=w; } } }
static void send(int ko, double v, uint8_t raw=0){ GroupObject &g=knx.getGroupObject(ko); g.v=v; g.raw[0]=raw; M.processInputKo(g); }
int main(){
  knx.par[HZA_VisibleChannels]=12; knx.par[HZA_PwmCycle]=10; knx.par[HZA_ProtectDays]=7; knx.par[HZA_ProtectMinutes]=5;
  bits(HZA_DemandSend,HZA_DemandSendMask,HZA_DemandSendShift,1);
  for(int i=0;i<12;i++){ bits(C(i,HZA_ChActive),HZA_ChActiveMask,HZA_ChActiveShift,1); bits(C(i,HZA_ChStatusSend),HZA_ChStatusSendMask,HZA_ChStatusSendShift,0); simLoad[i]=90; }
  knx.par[HZR_VisibleRooms]=3; knx.par[HZR_TempMonitor]=60; knx.par[HZR_OutputCycle]=0;
  // Raum 1 (Bad): nur Heizen; Fußboden auf Kanal 1, Heizkörper als zweite Stufe (1 K Abstand) auf Kanal 2, Boost selbsttätig
  room(0,0,2,false); RB(0,OutAType,1); RB(0,OutAFunc,0); RB(0,OutAChannel,1); RB(0,OutBType,3); RB(0,OutBFunc,0); RB(0,OutBChannel,2); knx.par[R(0,HZR_ChOutBOffset)]=10;
  // Raum 2: Heizen über Fußboden (Kanal 3), Kühlen über Decke (Kanal 4, gemeinsam mit Raum 3), Umschaltung über Objekt
  room(1,2,0,false); RB(1,OutAType,1); RB(1,OutAFunc,0); RB(1,OutAChannel,3); RB(1,OutBType,2); RB(1,OutBFunc,1); RB(1,OutBChannel,4);
  // Raum 3: Kühlen über Decke (Kanal 4), Gebläsekonvektor Heizen und Kühlen nur über Objekt, Lüftungsstufen
  room(2,2,0,true); RB(2,OutAType,2); RB(2,OutAFunc,1); RB(2,OutAChannel,4); RB(2,OutBType,4); RB(2,OutBFunc,2); RB(2,OutBChannel,0);
  // 1-Wire: Platz 1 = Vorlauf (Seriennummer eingetragen), Platz 2 = Rücklauf (leer -> nächster freier Fühler), sendet seine Spreizung
  knx.par[HZW_VisibleSensors]=2; knx.par[HZW_SendCycle]=0; knx.par[HZW_SendChange]=5; knx.par[HZW_Supply]=1;
  for(int i=0;i<2;i++){ int o=HZW_ParamBlockOffset+i*HZW_ParamBlockSize; bits(o+HZW_ChActive,HZW_ChActiveMask,HZW_ChActiveShift,1); flt(o+HZW_ChOffset,0); }
  memcpy(&knx.par[HZW_ParamBlockOffset+HZW_ChAddress],"aa5544332211",12);
  // Raum 2: Taupunktschutz mit dem Vorlauf-Fühler (Platz 1), Abstand 2 K
  RB(1,DewUse,1); knx.par[R(1,HZR_ChDewSource)]=1; flt(R(1,HZR_ChDewMargin),2);
  simWire[0]=35; simWire[1]=30;
  M.setup(true); M.processAfterStartupDelay();
  puts("== 1: Heizbetrieb. Raum 1 hat 18,5 Grad (Soll 21): Fussboden, Heizkoerper und Boost; Raum 2 20,5; Raum 3 21,5");
  send(KR(0,HZR_KoChTempIst),18.5); send(KR(1,HZR_KoChTempIst),20.5); send(KR(2,HZR_KoChTempIst),21.5); run(40000);
  puts("== 2: Raum 1 erreicht 20,3 Grad (Heizkoerper-Stufe hat Soll 20,0 -> zu), spaeter 21,2 (Boost aus)");
  send(KR(0,HZR_KoChTempIst),20.3); run(40000); send(KR(0,HZR_KoChTempIst),21.2); run(40000);
  puts("== 3: Sollwertverschiebung +1,5 K in Raum 2 (Soll 22,5), dann Fenster auf: nach 60 s Standby (Soll 20,5)");
  send(KR(1,HZR_KoChShiftK),1.5); run(35000); send(KR(1,HZR_KoChWindow1),1); run(100000); send(KR(1,HZR_KoChWindow1),0); run(35000);
  puts("== 4: Nachtbetrieb Raum 2 (Modus 3), dann Praesenz-Objekt (darf Nacht nicht aufheben), dann Komfort");
  send(KR(1,HZR_KoChHvacMode),0,3); run(35000); send(KR(1,HZR_KoChPresence),1); run(5000); send(KR(1,HZR_KoChHvacMode),0,1); run(35000);
  puts("== 5: Umschaltung auf Kuehlen. Raum 2 26 Grad, Raum 3 27 Grad (Soll 24): Decke Kanal 4 = hoechster Wert, Luefter Raum 3");
  send(HZR_KoHeatCool,0); send(KR(1,HZR_KoChShiftK),0); send(KR(1,HZR_KoChTempIst),26); send(KR(2,HZR_KoChTempIst),27); run(40000);
  puts("== 6: Feuchte Raum 3 70 % und Raum 2 70 %: Deckenkuehlung gesperrt, Konvektor laeuft weiter");
  send(KR(2,HZR_KoChHumIst),70); send(KR(1,HZR_KoChHumIst),70); run(40000);
  puts("== 7: Feuchte wieder 50 %; Luefter von Hand auf Stufe 1, dann Automatik");
  send(KR(2,HZR_KoChHumIst),50); send(KR(1,HZR_KoChHumIst),50); run(40000); send(KR(2,HZR_KoChFanManual),1,1); run(3000); send(KR(2,HZR_KoChFanManual),0,0); run(3000);
  puts("== 7b: Taupunkt Raum 2 (26 Grad, 50 % -> 14,8 Grad). Vorlauf 18 Grad: frei; 16 Grad: gesperrt; 17,5: noch gesperrt; 18: frei; Fuehler faellt aus: gesperrt");
  simWire[0]=18; simWire[1]=21; run(5000); simWire[0]=16; run(35000); simWire[0]=17.5; run(35000); simWire[0]=18; run(35000); simWire[0]=NAN; run(35000); simWire[0]=18; run(35000);
  puts("== 8: Langzeit: Raum 3 bleibt 2 h bei 25,0 Grad (1 K ueber Soll) - Stellwert des Konvektors steigt durch den I-Anteil");
  send(KR(2,HZR_KoChTempIst),25.0); for(int k=0;k<4;k++){ run(30*60*1000); printf("   nach %d min: Konvektor %g (roh)\n",(k+1)*30, knx.getGroupObject(KR(2,HZR_KoChOutB)).v); }
  puts("== 9: Ist-Temperatur Raum 1 bleibt aus (Ueberwachung 60 min) -> Stoerung, Heizen mit Notwert 30 %");
  send(HZR_KoHeatCool,1); run(70*60*1000);
  M.processCommand("hza", false);
  return 0; }
