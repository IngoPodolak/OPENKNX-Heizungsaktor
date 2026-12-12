// Nachbildung der Hardware: jeder Kanal hat eine Last (mA), Messfenster alle 200 ms
#include "HzaHardware.h"
uint32_t simMillis=0; float simLoad[12]; bool simMains=true; uint16_t simButtons=0; float simNoise=1.5f;
static uint16_t word=0; static uint32_t lastWin=0; static bool trip=false; static uint16_t tripW=0; uint32_t simLed[14];
namespace Hza {
 void Base::begin(){} void Base::outputs(uint16_t w){word=w&0xfff;} uint16_t Base::outputs(){return word;} void Base::keepAlive(){}
 bool Base::enabled(){return simMains;} float Base::baseIdVolt(){return 1.65f;}
 bool Base::takeTrip(uint16_t&w){ float i=0; for(int k=0;k<12;k++) if(word>>k&1) i+=simLoad[k]; if(simMains && i*1.414f>8000){tripW=word;word=0;trip=true;} if(!trip)return false; w=tripW; trip=false; return true; }
 bool Base::takeMeasurement(Measurement&m){ if(simMillis-lastWin<200) return false; lastWin=simMillis; float i=0; for(int k=0;k<12;k++) if(word>>k&1) i+=simLoad[k]; if(!simMains) i=0;
   m.endMillis=simMillis; m.rmsFine=sqrtf(i*i+simNoise*simNoise); m.rmsCoarse=i; m.peak=i*1.414f; m.fineClipped=i>1700; m.zeroFine=2048; m.zeroCoarse=2048; return true; }
 void Front::begin(){} void Front::led(uint8_t i,uint8_t r,uint8_t g,uint8_t b){simLed[i]=r<<16|g<<8|b;} void Front::show(){} void Front::dark(){} uint16_t Front::buttons(){return simButtons;}
}
