// Nachbildung der Hardware: jeder Kanal hat eine Last (mA), Messfenster alle 200 ms
#include "HzaHardware.h"
#include "HzaOneWire.h"
uint32_t simMillis=0; float simBaseId=1.65f; float simLoad[12]; bool simMains=true; uint16_t simButtons=0; float simNoise=1.5f;
static uint16_t word=0; static uint32_t lastWin=0; static bool trip=false; static uint16_t tripW=0; uint32_t simLed[14];
namespace Hza {
 void Base::begin(){} void Base::outputs(uint16_t w){word=w&0xfff;} uint16_t Base::outputs(){return word;} void Base::keepAlive(){checkBaseId();}
 static BasisKennung::Pruefung simKennung{BasisKennung::Basis::Heizungsaktor}; static uint32_t simKennungMs=0;
 void Base::checkBaseId(){ if(simKennung.freigegeben()) return; if(simKennung.runden() && simMillis-simKennungMs < (simKennung.fehler()?1000u:20u)) return; simKennungMs=simMillis;
   float v[16]; for(float&x:v) x=simBaseId; simKennung.runde(v,16); }
 bool Base::released(){ return simKennung.freigegeben(); } const BasisKennung::Pruefung &Base::kennung(){ return simKennung; } void Base::start(){}
 bool Base::enabled(){return simMains && simKennung.freigegeben();} float Base::baseIdVolt(){return simBaseId;}
 bool Base::takeTrip(uint16_t&w){ float i=0; for(int k=0;k<12;k++) if(word>>k&1) i+=simLoad[k]; if(simMains && i*1.414f>HZA_PEAK_LIMIT_MA){tripW=word;word=0;trip=true;} if(!trip)return false; w=tripW; trip=false; return true; }
 bool Base::takeMeasurement(Measurement&m){ if(simMillis-lastWin<200) return false; lastWin=simMillis; float i=0; for(int k=0;k<12;k++) if(word>>k&1) i+=simLoad[k]; if(!simMains) i=0;
   m.endMillis=simMillis; m.rmsFine=sqrtf(i*i+simNoise*simNoise); m.rmsCoarse=i; m.peak=i*1.414f; m.fineClipped=i>120; m.zeroFine=2048; m.zeroCoarse=2048; return true; }
 void Front::begin(){} void Front::led(uint8_t i,uint8_t r,uint8_t g,uint8_t b){simLed[i]=r<<16|g<<8|b;} void Front::show(){} void Front::dark(){} uint16_t Front::buttons(){return simButtons;}
}

// 1-Wire: vier Fühler mit festen Seriennummern (aufsteigend), Temperaturen aus simWire[]
float simWire[4]={NAN,NAN,NAN,NAN};
uint16_t simOutputs(){ return word; }
namespace Hza {
 void OneWire::begin(){ _present=true; _count=4; for(int i=0;i<4;i++){ uint8_t a[8]={0x28,(uint8_t)(0x11+i),0x22,0x33,0x44,0x55,(uint8_t)(0xA0+i),0}; memcpy(_rom[i],a,8); _temp[i]=NAN; } }
 void OneWire::loop(uint32_t now){ for(int i=0;i<4;i++){ _temp[i]=simWire[i]; _tempMs[i]=now; } if(_scanDue){ _scanDue=false; _scanDone=true; } }
 bool OneWire::scanFinished(){ bool d=_scanDone; _scanDone=false; return d; }
 void OneWire::serialText(uint8_t i,char*o){ static const char h[]="0123456789ABCDEF"; for(int k=0;k<6;k++){ uint8_t b=_rom[i][6-k]; o[k*2]=h[b>>4]; o[k*2+1]=h[b&15]; } o[12]=0; }
}
