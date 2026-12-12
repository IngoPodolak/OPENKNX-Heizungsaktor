// Nachbildung der Hardware: jeder Kanal hat eine Last (mA), Messfenster alle 200 ms
#include "HzaHardware.h"
#include "HzaOneWire.h"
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

// 1-Wire: zwei Fühler mit festen Seriennummern, Temperaturen aus simWire[]
float simWire[2]={NAN,NAN}; static bool scanned=false;
namespace Hza {
 void OneWire::begin(){ _present=true; _count=2; uint8_t a[8]={0x28,0x11,0x22,0x33,0x44,0x55,0xAA,0}, b[8]={0x28,0x66,0x77,0x88,0x99,0x00,0x0B,0}; memcpy(_rom[0],a,8); memcpy(_rom[1],b,8); _temp[0]=_temp[1]=NAN; }
 void OneWire::loop(uint32_t now){ for(int i=0;i<2;i++){ _temp[i]=simWire[i]; _tempMs[i]=now; } if(_scanDue){ _scanDue=false; _scanDone=true; } }
 bool OneWire::scanFinished(){ bool d=_scanDone; _scanDone=false; return d; }
 void OneWire::serialText(uint8_t i,char*o){ static const char h[]="0123456789ABCDEF"; for(int k=0;k<6;k++){ uint8_t b=_rom[i][6-k]; o[k*2]=h[b>>4]; o[k*2+1]=h[b&15]; } o[12]=0; }
}
