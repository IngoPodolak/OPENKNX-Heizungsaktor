// Falsche Grundplatine: Kennung X1.14 passt nicht -> alle Ausgänge gesperrt, NETZ blinkt rot, Fehler im Protokoll
#include "HeizungsaktorModul.h"
#include <assert.h>
Knx knx; OKX openknx;
extern float simLoad[12]; extern bool simMains; extern uint16_t simButtons; extern uint32_t simLed[14]; extern float simBaseId;
static HeizungsaktorModul &M = openknxHeizungsaktorModul;
struct Peek : Hza::Base {};
static void setBits(int off, uint8_t mask, uint8_t shift, uint8_t v){ knx.par[off] = (knx.par[off] & ~mask) | ((v<<shift)&mask); }
#define CH(i,idx) ((idx) + HZA_ParamBlockOffset + (i)*HZA_ParamBlockSize)
#define KO(i,idx) ((idx)+HZA_KoBlockOffset+(i)*HZA_KoBlockSize)
static void send(int ko, double v, uint8_t raw=0){ GroupObject &g=knx.getGroupObject(ko); g.v=v; g.raw[0]=raw; M.processInputKo(g); }
// läuft ms Millisekunden; zählt Zeit mit Ausgängen an und ob NETZ rot an/aus war
static uint32_t run(uint32_t ms, bool &rot, bool &dunkel){ Peek b; uint32_t on=0; rot=dunkel=false;
  for(uint32_t e=simMillis+ms; simMillis<e; simMillis+=5){ M.loop(true); if(b.outputs() && b.enabled()) on+=5;
    if(simLed[0]==(uint32_t)HZA_LED_LEVEL<<16) rot=true; if(simLed[0]==0) dunkel=true; } return on; }
int main(){
  knx.par[HZA_VisibleChannels]=12; setBits(HZA_FrontControl,HZA_FrontControlMask,HZA_FrontControlShift,1);
  setBits(HZA_ValveProtect,HZA_ValveProtectMask,HZA_ValveProtectShift,0); knx.par[HZA_PwmCycle]=10; knx.par[HZA_MonitorTime]=30; knx.par[HZA_ManualTimeout]=2;
  for(int i=0;i<12;i++){ setBits(CH(i,HZA_ChActive),HZA_ChActiveMask,HZA_ChActiveShift,1); setBits(CH(i,HZA_ChValve),HZA_ChValveMask,HZA_ChValveShift,i==6); simLoad[i]=90; }
  bool rot, dunkel;
  // Dimmer-Basis (4,7 kΩ), Schaltaktor-Basis (0 V), keine Basis (3,3 V), Wert in der Lücke (1,36 V)
  const float falsch[] = {1.05f, 0.0f, 3.3f, 1.36f};
  simBaseId = falsch[0]; M.setup(true); M.processAfterStartupDelay();
  Peek b;
  for (float v : falsch) {
    simBaseId = v;
    send(KO(0,HZA_KoChValue),0,255); send(KO(1,HZA_KoChValue),0,255);    // Stellwerte 100 %
    simButtons=1; run(100,rot,dunkel); simButtons=0; run(100,rot,dunkel); simButtons=1<<3; run(100,rot,dunkel); simButtons=0;   // Handbetrieb, Taste Kanal 3
    uint32_t on = run(15000, rot, dunkel);
    assert(!b.released() && b.kennung().fehler());
    assert(on == 0 && !b.enabled());
    assert(rot && dunkel);   // NETZ blinkt rot
    printf("Kennung %.2f V (%s): gesperrt, NETZ blinkt rot\n", v, BasisKennung::name(b.kennung().erkannt()));
  }
  simBaseId = 1.65f; run(4000, rot, dunkel);
  assert(b.released() && b.enabled());
  printf("Kennung 1,65 V: freigegeben\n");
  puts("Kennung: alle Prüfungen bestanden");
}
