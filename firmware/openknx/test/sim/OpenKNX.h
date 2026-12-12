#pragma once
#include "Arduino.h"
#include <map>
#include <string.h>
struct Dpt { int m, s, i; Dpt(int a=0,int b=0,int c=0):m(a),s(b),i(c){} };
#define DPT_Switch Dpt(1,1)
#define DPT_Alarm Dpt(1,5)
#define DPT_Trigger Dpt(1,17)
#define DPT_Value_Curr Dpt(9,21)
struct KNXValue { double v; const char *t=nullptr; KNXValue(double x=0):v(x){} KNXValue(const char *x):v(0),t(x){} operator bool() const {return v!=0;} operator float() const {return (float)v;} };
struct GroupObject {
  uint16_t n=0; double v=0; uint8_t raw[4]={0}; int sent=0;
  uint16_t asap(){return n;}
  KNXValue value(const Dpt&){return KNXValue(v);}
  bool value(const KNXValue&x,const Dpt&){v=x.v;raw[0]=(uint8_t)x.v;sent++; if(x.t) printf("  [%7.1fs] KO %3u = \"%s\"\n", simMillis/1000.0, n, x.t); else printf("  [%7.1fs] KO %3u = %g\n", simMillis/1000.0, n, v); return true;}
  bool valueCompare(const KNXValue&x,const Dpt&d){ if(x.v==v && sent) return false; return value(x,d);}
  uint8_t* valueRef(){return raw;}
};
enum ParamFloatEncodings { Float_Enc_DPT9 = 0, Float_Enc_IEEE754Single = 1, Float_Enc_IEEE754Double = 2 };
struct Knx { uint8_t par[1024]={0}; std::map<int,GroupObject> go;
  uint8_t paramByte(int i){return par[i];} uint8_t* paramData(int i){return &par[i];} float paramFloat(int i,int){ uint8_t b[4]={par[i+3],par[i+2],par[i+1],par[i]}; float f; memcpy(&f,b,4); return f; } uint16_t paramWord(int i){return par[i]<<8|par[i+1];}
  GroupObject& getGroupObject(int n){ go[n].n=n; return go[n]; } };
extern Knx knx;
namespace OpenKNX {
  struct Base { virtual const std::string name()=0; virtual const std::string logPrefix(){return name();} virtual ~Base(){} };
  struct Module : Base { virtual const std::string version()=0; virtual void setup(bool){} virtual void loop(bool){} virtual void processInputKo(GroupObject&){}
    virtual void processAfterStartupDelay(){} virtual void savePower(){} virtual bool restorePower(){return true;} virtual uint16_t flashSize(){return 0;}
    virtual void writeFlash(){} virtual void readFlash(const uint8_t*,const uint16_t){} virtual void showHelp(){} virtual bool processCommand(const std::string,bool){return false;} };
  struct Channel : Base { uint8_t _channelIndex=0; };
}
struct Flash { uint8_t b[256]; int w=0,r=0; void writeByte(uint8_t v){b[w++]=v;} uint8_t readByte(){return b[r++];}
  void writeFloat(float f){memcpy(b+w,&f,4);w+=4;} float readFloat(){float f; memcpy(&f,b+r,4); r+=4; return f;} };
struct Console { void printHelpLine(const char*,const char*){} };
struct OKX { Flash flash; Console console; };
extern OKX openknx;
#define logInfoP(...) do{ printf("  [%7.1fs] ", simMillis/1000.0); printf(__VA_ARGS__); printf("\n"); }while(0)
#define logErrorP(...) do{ printf("  [%7.1fs] FEHLER ", simMillis/1000.0); printf(__VA_ARGS__); printf("\n"); }while(0)
#define logDebugP(...) do{}while(0)
