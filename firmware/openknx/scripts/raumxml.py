"""Erzeugt die ETS-Seiten der Raumregler (HeizungsaktorRaum.share.xml und .templ.xml).
Die vielen gleichartigen Einträge je Raum und Gerät entstehen hier aus Tabellen; nach Änderungen scripts/paket.py aufrufen."""
import io
import os
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib','OFM-Heizungsaktor','src','')
A='%AID%'
def pid(n): return f'{A}_UP-%TT%%CC%{n:03d}'
def pref(n): return f'{pid(n)}_R-%TT%%CC%{n:03d}01'
def oid(n): return f'{A}_O-%TT%%CC%{n:03d}'
def oref(n): return f'{oid(n)}_R-%TT%%CC%{n:03d}01'
NAME=f'{A}_P-%TT%%CC%001'; NAMER=f'{NAME}_R-%TT%%CC%00101'

# ---- Parameter je Raum: (Nr, Name, Typ, Offset, BitOffset, Text, Wert, Suffix)
P=[]
def p(n,name,typ,off,bit,text,val,suf=None): P.append((n,name,typ,off,bit,text,val,suf))
p(2,'Active','OnOffYesNo',0,0,'Raum verwenden','1')
p(3,'Mode','HZRMode',0,1,'Betriebsart','0')
p(4,'ShiftType','HZRShiftType',0,3,'Sollwertverschiebung über','0')
p(5,'WindowAction','HZRWindowAction',0,5,'Bei offenem Fenster','0')
p(6,'FanUse','OnOffYesNo',0,6,'Lüftungsstufen ausgeben (Gebläsekonvektor)','0')
p(7,'HumidityBlock','OnOffYesNo',0,7,'Flächenkühlung bei hoher Luftfeuchte sperren','1')
p(8,'BoostMode','HZRBoostMode',1,0,'Boost-Ausgang','0')
p(9,'FanStages','HZRFanStages',1,2,'Anzahl der Lüftungsstufen','3')
p(10,'StartMode','HZRStartMode',1,4,'Betriebsmodus nach dem ersten Start','1')
p(11,'Base','HZRTemp',2,0,'Basis-Sollwert (Komfort Heizen)','21','°C')
p(12,'Deadzone','HZRDelta',6,0,'Abstand Komfort Kühlen zum Basis-Sollwert','3','K')
p(13,'StandbyDelta','HZRDelta',10,0,'Absenkung/Anhebung im Standby','2','K')
p(14,'NightDelta','HZRDelta',14,0,'Absenkung/Anhebung in der Nacht','3','K')
p(15,'FrostTemp','HZRTemp',18,0,'Sollwert Frostschutz','7','°C')
p(16,'HeatTemp','HZRTemp',22,0,'Sollwert Hitzeschutz','35','°C')
p(17,'ShiftMax','HZRDelta',26,0,'Sollwertverschiebung höchstens ±','3','K')
p(18,'BoostDelta','HZRDelta',30,0,'Boost selbsttätig starten ab einer Abweichung von','2','K')
p(19,'WindowDelay','HZRSeconds',34,0,'Fenster offen: Umschalten nach','60','s')
p(20,'BoostMinutes','HZRBoostMinutes',36,0,'Boost-Dauer höchstens','30','min')
p(21,'HumiditySet','ValueDpt5001',37,0,'Luftfeuchte Soll','60','%')
p(22,'HumidityLimit','ValueDpt5001',38,0,'Flächenkühlung sperren ab','65','%')
p(23,'Emergency','ValueDpt5001',39,0,'Stellwert Heizen, wenn die Ist-Temperatur ausbleibt','30','%')
OUT=['A','B','C','D']
for i,l in enumerate(OUT):
    b=40+i*3; n=30+i*5
    p(n,f'Out{l}Type','HZROutType',b,0,f'Gerät {l}','1' if i==0 else '0')
    p(n+1,f'Out{l}Func','HZROutFunc',b,3,'Verwendung','0')
    p(n+2,f'Out{l}Channel','HZROutChannel',b+1,0,'Wirkt auf','0')
    p(n+3,f'Out{l}Offset','HZRStage',b+2,0,'Als zweite Stufe: Sollwert-Abstand (0 = gleichzeitig)','0','× 0,1 K')
p(60,'TempSource','HZRSource',52,0,'Ist-Temperatur kommt von','0')
p(61,'DewSource','HZRSource',53,0,'Temperatur der Kühlfläche oder des Vorlaufs kommt von','0')
p(62,'DewUse','OnOffYesNo',54,0,'Taupunktschutz: Flächenkühlung sperren, bevor Kondensat entsteht','0')
p(63,'DewMargin','HZRDelta',55,0,'Sicherheitsabstand zum Taupunkt','2','K')
SIZE=59*8

# ---- Objekte je Raum: (Nr, Name, Größe, Text, DPT, Richtung)
O=[(1,'TempIst','2 Bytes','Temperatur Ist','DPST-9-1','in'),(2,'HumIst','2 Bytes','Luftfeuchte Ist','DPST-9-7','in'),
(3,'SetBase','2 Bytes','Temperatur Soll (Basis-Sollwert setzen)','DPST-9-1','in'),(4,'SetStatus','2 Bytes','Temperatur Soll aktuell','DPST-9-1','out'),
(5,'HumSet','2 Bytes','Luftfeuchte Soll','DPST-9-7','in'),(6,'HumHigh','1 Bit','Luftfeuchte über Soll','DPST-1-5','out'),
(7,'ShiftK','2 Bytes','Sollwertverschiebung (K)','DPST-9-2','in'),(8,'ShiftCount','1 Byte','Sollwertverschiebung (Schritte 0,5 K)','DPST-6-10','in'),
(9,'ShiftStep','1 Bit','Sollwertverschiebung (1 = wärmer, 0 = kälter)','DPST-1-7','in'),(10,'ShiftStatusK','2 Bytes','Status Sollwertverschiebung (K)','DPST-9-2','out'),
(11,'ShiftStatusCount','1 Byte','Status Sollwertverschiebung (Schritte 0,5 K)','DPST-6-10','out'),(12,'HvacMode','1 Byte','Betriebsmodus','DPST-20-102','in'),
(13,'HvacStatus','1 Byte','Status Betriebsmodus','DPST-20-102','out'),(14,'Presence','1 Bit','Präsenz (1 = Komfort, 0 = Standby)','DPST-1-18','in'),
(15,'Window1','1 Bit','Fensterkontakt 1 (1 = offen)','DPST-1-19','in'),(16,'Window2','1 Bit','Fensterkontakt 2 (1 = offen)','DPST-1-19','in'),
(17,'FanStage','1 Byte','Lüftungsstufe','DPST-5-10','out'),(18,'FanPercent','1 Byte','Lüftungsstufe in Prozent','DPST-5-1','out'),
(19,'FanManual','1 Byte','Lüftungsstufe vorgeben (0 = Automatik)','DPST-5-10','in'),(20,'BoostIn','1 Bit','Boost starten/beenden','DPST-1-1','in'),
(21,'BoostOut','1 Bit','Boost-Ausgang','DPST-1-1','out'),(22,'Fault','1 Bit','Störung Ist-Temperatur','DPST-1-5','out'),
(23,'OutA','1 Byte','Stellwert Gerät A','DPST-5-1','out'),(24,'OutB','1 Byte','Stellwert Gerät B','DPST-5-1','out'),
(25,'OutC','1 Byte','Stellwert Gerät C','DPST-5-1','out'),(26,'OutD','1 Byte','Stellwert Gerät D','DPST-5-1','out'),
(27,'SurfaceTemp','2 Bytes','Temperatur Kühlfläche/Vorlauf','DPST-9-1','in'),(28,'DewPoint','2 Bytes','Taupunkt','DPST-9-1','out'),(29,'DewAlarm','1 Bit','Taupunktalarm (Flächenkühlung gesperrt)','DPST-1-5','out')]
def flags(d): return ('ReadFlag="Disabled" WriteFlag="Enabled" CommunicationFlag="Enabled" TransmitFlag="Disabled" UpdateFlag="Enabled" ReadOnInitFlag="Disabled"' if d=='in'
                     else 'ReadFlag="Enabled" WriteFlag="Disabled" CommunicationFlag="Enabled" TransmitFlag="Enabled" UpdateFlag="Disabled" ReadOnInitFlag="Disabled"')
num={n:n for n,*_ in P}
N={name:n for n,name,*_ in P}
ON={name:n for n,name,*_ in O}
def PR(name,ind=1): return f'<ParameterRefRef RefId="{pref(N[name])}" IndentLevel="{ind}" />'
def OR(name): return f'<ComObjectRefRef RefId="{oref(ON[name])}" />'
def SEP(t,h='Headline'): return f'<ParameterSeparator Id="{A}_PS-nnn" Text="{t}" UIHint="{h}" />'
def CH(name,body): return f'<choose ParamRefId="{pref(N[name])}">{body}</choose>'
def W(test,body): return f'<when test="{test}">{body}</when>'

t=io.StringIO()
t.write(f'''<?xml version="1.0" encoding="utf-8"?>
<KNX xmlns:op="http://github.com/OpenKNX/OpenKNXproducer" xmlns="http://knx.org/xml/project/20">
  <ManufacturerData>
    <Manufacturer RefId="M-00FA">
      <ApplicationPrograms>
        <ApplicationProgram Id="{A}" ProgramType="ApplicationProgram" MaskVersion="MV-07B0" Name="HRT" LoadProcedureStyle="MergedProcedure" PeiType="0" DefaultLanguage="de" DynamicTableManagement="false" Linkable="true" MinEtsVersion="4.0" ApplicationNumber="0" ApplicationVersion="0" ReplacesVersions="0">
          <Static>
            <Parameters>
              <Parameter Id="{NAME}" Name="Ch%C%Name" ParameterType="{A}_PT-Text40Byte" Text="Bezeichnung des Raums" Value="" />
              <Union SizeInBit="{SIZE}">
                <Memory CodeSegment="{A}_RS-04-00000" Offset="0" BitOffset="0" />
''')
for n,name,typ,off,bit,text,val,suf in P:
    s=f' SuffixText="{suf}"' if suf else ''
    t.write(f'                <Parameter Id="{pid(n)}" Name="Ch%C%{name}" ParameterType="{A}_PT-{typ}" Offset="{off}" BitOffset="{bit}" Text="{text}" Value="{val}"{s} />\n')
t.write('              </Union>\n            </Parameters>\n            <ParameterRefs>\n')
t.write(f'              <ParameterRef Id="{NAMER}" RefId="{NAME}" />\n')
for n,*_ in P: t.write(f'              <ParameterRef Id="{pref(n)}" RefId="{pid(n)}" />\n')
t.write('            </ParameterRefs>\n            <ComObjectTable>\n')
# Reserve-Objekt am Blockende: 50 Objekte je Raum (Objektnummern 400 + 50·(Raum − 1))
t.write('              <ComObject Id="%AID%_O-%TT%%CC%099" Name="Ch%C%Reserve" Number="%K49%" ObjectSize="1 Bit" Text="Reserve" FunctionText="Reserve" ReadFlag="Disabled" WriteFlag="Disabled" CommunicationFlag="Disabled" TransmitFlag="Disabled" UpdateFlag="Disabled" ReadOnInitFlag="Disabled" DatapointType="DPST-1-1" />\n')
for n,name,size,text,dpt,d in O:
    t.write(f'              <ComObject Id="{oid(n)}" Name="Ch%C%{name}" Number="%K{n-1}%" ObjectSize="{size}" Text="{text}" FunctionText="Raum %C%: {"Eingang" if d=="in" else "Ausgang"}" {flags(d)} DatapointType="{dpt}" />\n')
t.write('            </ComObjectTable>\n            <ComObjectRefs>\n')
for n,name,size,text,dpt,d in O:
    t.write(f'              <ComObjectRef Id="{oref(n)}" RefId="{oid(n)}" Text="Raum %C%: {{{{0:}}}} {text}" FunctionText="Raum %C%" TextParameterRefId="{NAMER}" />\n')
t.write('            </ComObjectRefs>\n          </Static>\n          <Dynamic>\n            <ChannelIndependentBlock>\n')
outs=''
for i,l in enumerate(OUT):
    outs+=SEP(f'Heiz-/Kühlgerät {l}')+PR(f'Out{l}Type')+CH(f'Out{l}Type',W('!=0',
        PR(f'Out{l}Func',2)+PR(f'Out{l}Channel',2)+PR(f'Out{l}Offset',2)+OR(f'Out{l}')))
body=(SEP('Raum %C%')+f'<ParameterRefRef RefId="{NAMER}" IndentLevel="1" />'+PR('Active')+CH('Active',W('1',
  SEP('Regelung')+PR('Mode')+PR('StartMode')+PR('TempSource')
  +CH('TempSource',W('0',OR('TempIst')))+OR('SetBase')+OR('SetStatus')+OR('HvacMode')+OR('HvacStatus')+OR('Presence')+OR('Fault')
  +SEP('Sollwerte')+PR('Base')
  +CH('Mode',W('!=0',PR('Deadzone')+PR('HeatTemp')))
  +PR('StandbyDelta')+PR('NightDelta')
  +CH('Mode',W('!=1',PR('FrostTemp')+PR('Emergency')))
  +SEP('Sollwertverschiebung')+PR('ShiftType')+PR('ShiftMax')
  +CH('ShiftType',W('0',OR('ShiftK')+OR('ShiftStatusK'))+W('1',OR('ShiftCount')+OR('ShiftStatusCount'))+W('2',OR('ShiftStep')+OR('ShiftStatusK')))
  +SEP('Fensterkontakte')+PR('WindowAction')+PR('WindowDelay')+OR('Window1')+OR('Window2')
  +SEP('Luftfeuchte')+PR('HumiditySet')+OR('HumIst')+OR('HumSet')+OR('HumHigh')
  +CH('Mode',W('!=0',PR('HumidityBlock')+CH('HumidityBlock',W('1',PR('HumidityLimit',2)
     +SEP('Gilt für Fußboden und Decke im Kühlbetrieb. Ohne Feuchtewert wird nicht gesperrt - ein Taupunktwächter am Kühlkreis bleibt nötig.','Information')))))
  +CH('Mode',W('!=0',SEP('Taupunktschutz')+PR('DewUse')+CH('DewUse',W('1',PR('DewSource',2)+CH('DewSource',W('0',OR('SurfaceTemp')))+PR('DewMargin',2)+OR('DewPoint')+OR('DewAlarm')
     +SEP('Der Taupunkt wird aus Ist-Temperatur und Luftfeuchte des Raums berechnet. Am besten die Vorlauftemperatur des Kühlkreises messen - dort entsteht zuerst Kondensat. Fehlt ein Messwert, bleibt die Flächenkühlung gesperrt.','Information')))))
  +outs
  +SEP('Lüftung')+PR('FanUse')+CH('FanUse',W('1',PR('FanStages',2)+OR('FanStage')+OR('FanPercent')+OR('FanManual')))
  +SEP('Boost (z. B. elektrischer Handtuchheizkörper am Schaltaktor)')+PR('BoostMode')
  +CH('BoostMode',W('!=0',PR('BoostMinutes',2)+OR('BoostIn')+OR('BoostOut'))+W('2',PR('BoostDelta',2)))
  )))
t.write(f'''              <choose ParamRefId="{A}_UP-%TT%00001_R-%TT%0000101">
                <when test="&gt;=%C%">
                  <ParameterBlock Id="{A}_PB-nnn" Text="Raum %C%: {{{{0: ...}}}}" TextParameterRefId="{NAMER}" ShowInComObjectTree="true">
                    {body}
                  </ParameterBlock>
                </when>
              </choose>
            </ChannelIndependentBlock>
          </Dynamic>
        </ApplicationProgram>
      </ApplicationPrograms>
    </Manufacturer>
  </ManufacturerData>
</KNX>
''')
open(S+'HeizungsaktorRaum.templ.xml','w').write(t.getvalue())

DD=' UIHint="DropDown"'
def enum(name,bits,items,dd=True):
    s=f'              <ParameterType Id="{A}_PT-{name}" Name="{name}">\n                <TypeRestriction Base="Value" SizeInBit="{bits}"{DD if dd else ""}>\n'
    for v,tx in items: s+=f'                  <Enumeration Text="{tx}" Value="{v}" Id="%ENID%" />\n'
    return s+'                </TypeRestriction>\n              </ParameterType>\n'
types=(enum('HZRMode',2,[(0,'nur Heizen'),(1,'nur Kühlen'),(2,'Heizen und Kühlen, Umschaltung über Objekt'),(3,'Heizen und Kühlen, selbsttätig nach Temperatur')])
+enum('HZRShiftType',2,[(0,'2 Byte Temperaturdifferenz in K (z. B. MDT)'),(1,'1 Byte Zählwert, Schritt 0,5 K (z. B. Gira)'),(2,'1 Bit wärmer/kälter, Schritt 0,5 K')])
+enum('HZRWindowAction',1,[(0,'auf Standby schalten'),(1,'auf Frost-/Hitzeschutz schalten')],False)
+enum('HZRBoostMode',2,[(0,'nicht verwenden'),(1,'nur über Objekt'),(2,'über Objekt und selbsttätig')])
+enum('HZRFanStages',2,[(1,'1'),(2,'2'),(3,'3')])
+enum('HZRStartMode',2,[(1,'Komfort'),(2,'Standby'),(3,'Nacht')])
+enum('HZROutType',3,[(0,'nicht verwendet'),(1,'Fußbodenheizung/-kühlung (PI, 5 K / 240 min)'),(2,'Deckenheizung/-kühlung (PI, 5 K / 240 min)'),(3,'Heizkörper (PI, 5 K / 150 min)'),(4,'Konvektor / Gebläsekonvektor (PI, 4 K / 90 min)'),(5,'Zweipunkt (ein/aus, Hysterese 0,5 K)')])
+enum('HZROutFunc',2,[(0,'Heizen'),(1,'Kühlen'),(2,'Heizen und Kühlen')])
+enum('HZRSource',8,[(0,'Objekt')]+[(k,f'1-Wire-Fühler {k}') for k in range(1,17)])
+enum('HZROutChannel',4,[(0,'nur das Objekt Stellwert (anderes Gerät)')]+[(k,f'Kanal {k} dieses Aktors (und Objekt)') for k in range(1,13)])
+f'''              <ParameterType Id="{A}_PT-HZRNumRooms" Name="HZRNumRooms">
                <TypeNumber SizeInBit="8" Type="unsignedInt" minInclusive="0" maxInclusive="%N%" />
              </ParameterType>
              <ParameterType Id="{A}_PT-HZRTemp" Name="HZRTemp">
                <TypeFloat Encoding="IEEE-754 Single" minInclusive="5" maxInclusive="40" />
              </ParameterType>
              <ParameterType Id="{A}_PT-HZRDelta" Name="HZRDelta">
                <TypeFloat Encoding="IEEE-754 Single" minInclusive="0" maxInclusive="10" />
              </ParameterType>
              <ParameterType Id="{A}_PT-HZRSeconds" Name="HZRSeconds">
                <TypeNumber SizeInBit="16" Type="unsignedInt" minInclusive="0" maxInclusive="3600" />
              </ParameterType>
              <ParameterType Id="{A}_PT-HZRBoostMinutes" Name="HZRBoostMinutes">
                <TypeNumber SizeInBit="8" Type="unsignedInt" minInclusive="1" maxInclusive="240" />
              </ParameterType>
              <ParameterType Id="{A}_PT-HZRStage" Name="HZRStage">
                <TypeNumber SizeInBit="8" Type="unsignedInt" minInclusive="0" maxInclusive="50" />
              </ParameterType>
              <ParameterType Id="{A}_PT-HZRMinutes" Name="HZRMinutes">
                <TypeNumber SizeInBit="8" Type="unsignedInt" minInclusive="0" maxInclusive="255" />
              </ParameterType>
''')
gp=[(1,'VisibleRooms','HZRNumRooms',0,'Anzahl der Räume mit Regler','0',' von %N%'),(2,'TempMonitor','HZRMinutes',1,'Überwachung der Ist-Temperatur (0 = aus)','120','min'),(3,'OutputCycle','HZRMinutes',2,'Stellwerte und Sollwerte zyklisch senden (0 = nur bei Änderung)','10','min')]
def gid(n): return f'{A}_UP-%TT%{n:05d}'
def gref(n): return f'{gid(n)}_R-%TT%{n:05d}01'
def goid(n): return f'{A}_O-%TT%{n:05d}'
def goref(n): return f'{goid(n)}_R-%TT%{n:05d}01'
s=f'''<?xml version="1.0" encoding="utf-8"?>
<KNX xmlns:op="http://github.com/OpenKNX/OpenKNXproducer" xmlns="http://knx.org/xml/project/20">
  <ManufacturerData>
    <Manufacturer RefId="M-00FA">
      <ApplicationPrograms>
        <ApplicationProgram Id="{A}" ApplicationNumber="200" ApplicationVersion="1" ProgramType="ApplicationProgram" MaskVersion="MV-07B0" Name="HZR" LoadProcedureStyle="MergedProcedure" PeiType="0" DefaultLanguage="de" DynamicTableManagement="false" Linkable="false" MinEtsVersion="4.0">
          <Static>
            <ParameterTypes>
{types}            </ParameterTypes>
            <Parameters>
              <Union SizeInBit="24">
                <Memory CodeSegment="{A}_RS-04-00000" Offset="0" BitOffset="0" />
'''
for n,name,typ,off,text,val,suf in gp:
    s+=f'                <Parameter Id="{gid(n)}" Name="{name}" ParameterType="{A}_PT-{typ}" Offset="{off}" BitOffset="0" Text="{text}" Value="{val}" SuffixText="{suf}" />\n'
s+='              </Union>\n            </Parameters>\n            <ParameterRefs>\n'
for n,*_ in gp: s+=f'              <ParameterRef Id="{gref(n)}" RefId="{gid(n)}" />\n'
s+=f'''            </ParameterRefs>
            <ComObjectTable>
              <ComObject Id="{goid(1)}" Name="HeatCool" Number="0" ObjectSize="1 Bit" Text="Umschaltung Heizen/Kühlen (1 = Heizen, 0 = Kühlen)" FunctionText="Regler: Eingang" {flags('in')} DatapointType="DPST-1-100" />
              <ComObject Id="{goid(2)}" Name="CoolDemand" Number="1" ObjectSize="1 Bit" Text="Kühlanforderung (mindestens ein Raum kühlt)" FunctionText="Regler: Ausgang" {flags('out')} DatapointType="DPST-1-1" />
              <ComObject Id="{goid(3)}" Name="HeatDemand" Number="2" ObjectSize="1 Bit" Text="Heizanforderung der Regler (mindestens ein Raum heizt)" FunctionText="Regler: Ausgang" {flags('out')} DatapointType="DPST-1-1" />
            </ComObjectTable>
            <ComObjectRefs>
              <ComObjectRef Id="{goref(1)}" RefId="{goid(1)}" />
              <ComObjectRef Id="{goref(2)}" RefId="{goid(2)}" />
              <ComObjectRef Id="{goref(3)}" RefId="{goid(3)}" />
            </ComObjectRefs>
          </Static>
          <Dynamic>
            <Channel Id="{A}_CH-%PREFIX%" Number="%PREFIX%" Name="Main" Text="Raumregler">
              <ParameterBlock Id="{A}_PB-nnn" Name="Settings" Text="Allgemein" ShowInComObjectTree="true">
                <ParameterSeparator Id="{A}_PS-nnn" Text="Raumtemperaturregler" UIHint="Headline" />
                <ParameterSeparator Id="{A}_PS-nnn" Text="Jeder Raum regelt bis zu vier Heiz- oder Kühlgeräte. Ein Gerät kann ein Kanal dieses Aktors sein oder über das Objekt Stellwert ein anderes Gerät ansteuern. Wirken mehrere Räume auf denselben Kanal (z. B. Kühlung je Stockwerk), gilt der höchste Stellwert. Kanäle, die ein Regler ansteuert, beachten ihr eigenes Stellwert-Objekt nicht mehr." UIHint="Information" />
                <ParameterRefRef RefId="{gref(1)}" IndentLevel="1" />
                <choose ParamRefId="{gref(1)}">
                  <when test="&gt;0">
                    <ParameterRefRef RefId="{gref(2)}" IndentLevel="1" />
                    <ParameterSeparator Id="{A}_PS-nnn" Text="Kommt für einen Raum länger als diese Zeit keine Ist-Temperatur, meldet er eine Störung und heizt mit seinem Notwert. Der Fühler muss dafür zyklisch senden - sonst die Überwachung ausschalten." UIHint="Information" />
                    <ParameterRefRef RefId="{gref(3)}" IndentLevel="1" />
                    <ComObjectRefRef RefId="{goref(1)}" />
                    <ComObjectRefRef RefId="{goref(2)}" />
                    <ComObjectRefRef RefId="{goref(3)}" />
                  </when>
                </choose>
              </ParameterBlock>
              <op:include href="HeizungsaktorRaum.templ.xml" xpath="//Dynamic/ChannelIndependentBlock/*" type="template" prefix="HZR" IsInner="true" />
            </Channel>
          </Dynamic>
        </ApplicationProgram>
      </ApplicationPrograms>
    </Manufacturer>
  </ManufacturerData>
</KNX>
'''
open(S+'HeizungsaktorRaum.share.xml','w').write(s)
print('ok', len(P), len(O))

def wid(n): return f'{A}_UP-%TT%%CC%{n:03d}'
def wref(n): return f'{wid(n)}_R-%TT%%CC%{n:03d}01'
WN=f'{A}_P-%TT%%CC%001'; WNR=f'{WN}_R-%TT%%CC%00101'
w=f'''<?xml version="1.0" encoding="utf-8"?>
<KNX xmlns:op="http://github.com/OpenKNX/OpenKNXproducer" xmlns="http://knx.org/xml/project/20">
  <ManufacturerData>
    <Manufacturer RefId="M-00FA">
      <ApplicationPrograms>
        <ApplicationProgram Id="{A}" ProgramType="ApplicationProgram" MaskVersion="MV-07B0" Name="HWT" LoadProcedureStyle="MergedProcedure" PeiType="0" DefaultLanguage="de" DynamicTableManagement="false" Linkable="true" MinEtsVersion="4.0" ApplicationNumber="0" ApplicationVersion="0" ReplacesVersions="0">
          <Static>
            <Parameters>
              <Parameter Id="{WN}" Name="Ch%C%Name" ParameterType="{A}_PT-Text40Byte" Text="Bezeichnung (z. B. Vorlauf EG)" Value="" />
              <Union SizeInBit="136">
                <Memory CodeSegment="{A}_RS-04-00000" Offset="0" BitOffset="0" />
                <Parameter Id="{wid(2)}" Name="Ch%C%Active" ParameterType="{A}_PT-OnOffYesNo" Offset="0" BitOffset="0" Text="Fühler verwenden" Value="1" />
                <Parameter Id="{wid(3)}" Name="Ch%C%Address" ParameterType="{A}_PT-HZWAddress" Offset="1" BitOffset="0" Text="Seriennummer (12 Zeichen; leer = nächster freier Fühler)" Value="" />
                <Parameter Id="{wid(4)}" Name="Ch%C%Offset" ParameterType="{A}_PT-HZWOffset" Offset="13" BitOffset="0" Text="Abgleich" Value="0" SuffixText="K" />
              </Union>
            </Parameters>
            <ParameterRefs>
              <ParameterRef Id="{WNR}" RefId="{WN}" />
              <ParameterRef Id="{wref(2)}" RefId="{wid(2)}" />
              <ParameterRef Id="{wref(3)}" RefId="{wid(3)}" />
              <ParameterRef Id="{wref(4)}" RefId="{wid(4)}" />
            </ParameterRefs>
            <ComObjectTable>
              <ComObject Id="%AID%_O-%TT%%CC%099" Name="Ch%C%Reserve" Number="%K9%" ObjectSize="1 Bit" Text="Reserve" FunctionText="Reserve" ReadFlag="Disabled" WriteFlag="Disabled" CommunicationFlag="Disabled" TransmitFlag="Disabled" UpdateFlag="Disabled" ReadOnInitFlag="Disabled" DatapointType="DPST-1-1" />
              <ComObject Id="{oid(1)}" Name="Ch%C%Temp" Number="%K0%" ObjectSize="2 Bytes" Text="Temperatur" FunctionText="Fühler %C%: Ausgang" {flags('out')} DatapointType="DPST-9-1" />
              <ComObject Id="{oid(2)}" Name="Ch%C%Fault" Number="%K1%" ObjectSize="1 Bit" Text="Störung Fühler" FunctionText="Fühler %C%: Ausgang" {flags('out')} DatapointType="DPST-1-5" />
              <ComObject Id="{oid(3)}" Name="Ch%C%Spread" Number="%K2%" ObjectSize="2 Bytes" Text="Spreizung zum Vorlauf" FunctionText="Fühler %C%: Ausgang" {flags('out')} DatapointType="DPST-9-2" />
            </ComObjectTable>
            <ComObjectRefs>
              <ComObjectRef Id="{oref(1)}" RefId="{oid(1)}" Text="Fühler %C%: {{{{0:}}}} Temperatur" FunctionText="Fühler %C%" TextParameterRefId="{WNR}" />
              <ComObjectRef Id="{oref(2)}" RefId="{oid(2)}" Text="Fühler %C%: {{{{0:}}}} Störung Fühler" FunctionText="Fühler %C%" TextParameterRefId="{WNR}" />
              <ComObjectRef Id="{oref(3)}" RefId="{oid(3)}" Text="Fühler %C%: {{{{0:}}}} Spreizung zum Vorlauf" FunctionText="Fühler %C%" TextParameterRefId="{WNR}" />
            </ComObjectRefs>
          </Static>
          <Dynamic>
            <ChannelIndependentBlock>
              <choose ParamRefId="{A}_UP-%TT%00001_R-%TT%0000101">
                <when test="&gt;=%C%">
                  <ParameterBlock Id="{A}_PB-nnn" Text="Fühler %C%: {{{{0: ...}}}}" TextParameterRefId="{WNR}" ShowInComObjectTree="true">
                    <ParameterSeparator Id="{A}_PS-nnn" Text="1-Wire-Fühler %C%" UIHint="Headline" />
                    <ParameterRefRef RefId="{WNR}" IndentLevel="1" />
                    <ParameterRefRef RefId="{wref(2)}" IndentLevel="1" />
                    <choose ParamRefId="{wref(2)}">
                      <when test="1">
                        <ParameterRefRef RefId="{wref(3)}" IndentLevel="1" />
                        <ParameterRefRef RefId="{wref(4)}" IndentLevel="1" />
                        <ComObjectRefRef RefId="{oref(1)}" />
                        <ComObjectRefRef RefId="{oref(2)}" />
                        <choose ParamRefId="{A}_UP-%TT%00004_R-%TT%0000401">
                          <when test="!=0">
                            <ComObjectRefRef RefId="{oref(3)}" />
                          </when>
                        </choose>
                      </when>
                    </choose>
                  </ParameterBlock>
                </when>
              </choose>
            </ChannelIndependentBlock>
          </Dynamic>
        </ApplicationProgram>
      </ApplicationPrograms>
    </Manufacturer>
  </ManufacturerData>
</KNX>
'''
open(S+'HeizungsaktorWire.templ.xml','w').write(w)
wp=[(1,'VisibleSensors','HZWNum',0,0,'Anzahl der 1-Wire-Fühler (DS18B20)','0',' von %N%'),(2,'SendCycle','HZWMinutes',1,0,'Temperaturen zyklisch senden (0 = nur bei Änderung)','5','min'),
    (3,'SendChange','HZWChange',2,0,'Senden bei Änderung um','5','× 0,1 K'),(4,'Supply','HZWSlot',3,0,'Vorlauf-Fühler (Bezug für die Spreizung)','0',None)]
slot=enum('HZWSlot',8,[(0,'keiner (keine Spreizung)')]+[(k,f'Fühler {k}') for k in range(1,17)])
w=f'''<?xml version="1.0" encoding="utf-8"?>
<KNX xmlns:op="http://github.com/OpenKNX/OpenKNXproducer" xmlns="http://knx.org/xml/project/20">
  <ManufacturerData>
    <Manufacturer RefId="M-00FA">
      <ApplicationPrograms>
        <ApplicationProgram Id="{A}" ApplicationNumber="200" ApplicationVersion="1" ProgramType="ApplicationProgram" MaskVersion="MV-07B0" Name="HZW" LoadProcedureStyle="MergedProcedure" PeiType="0" DefaultLanguage="de" DynamicTableManagement="false" Linkable="false" MinEtsVersion="4.0">
          <Static>
            <ParameterTypes>
{slot}              <ParameterType Id="{A}_PT-HZWNum" Name="HZWNum">
                <TypeNumber SizeInBit="8" Type="unsignedInt" minInclusive="0" maxInclusive="%N%" />
              </ParameterType>
              <ParameterType Id="{A}_PT-HZWMinutes" Name="HZWMinutes">
                <TypeNumber SizeInBit="8" Type="unsignedInt" minInclusive="0" maxInclusive="255" />
              </ParameterType>
              <ParameterType Id="{A}_PT-HZWChange" Name="HZWChange">
                <TypeNumber SizeInBit="8" Type="unsignedInt" minInclusive="1" maxInclusive="50" />
              </ParameterType>
              <ParameterType Id="{A}_PT-HZWAddress" Name="HZWAddress">
                <TypeText SizeInBit="96" />
              </ParameterType>
              <ParameterType Id="{A}_PT-HZWOffset" Name="HZWOffset">
                <TypeFloat Encoding="IEEE-754 Single" minInclusive="-5" maxInclusive="5" />
              </ParameterType>
            </ParameterTypes>
            <Parameters>
              <Union SizeInBit="32">
                <Memory CodeSegment="{A}_RS-04-00000" Offset="0" BitOffset="0" />
'''
for n,name,typ,off,bit,text,val,suf in wp:
    sx=f' SuffixText="{suf}"' if suf else ''
    w+=f'                <Parameter Id="{gid(n)}" Name="{name}" ParameterType="{A}_PT-{typ}" Offset="{off}" BitOffset="{bit}" Text="{text}" Value="{val}"{sx} />\n'
w+='              </Union>\n            </Parameters>\n            <ParameterRefs>\n'
for n,*_ in wp: w+=f'              <ParameterRef Id="{gref(n)}" RefId="{gid(n)}" />\n'
w+=f'''            </ParameterRefs>
            <ComObjectTable>
              <ComObject Id="{goid(1)}" Name="Scan" Number="0" ObjectSize="1 Bit" Text="Fühler suchen und Seriennummern senden" FunctionText="1-Wire: Eingang" {flags('in')} DatapointType="DPST-1-17" />
              <ComObject Id="{goid(2)}" Name="Found" Number="1" ObjectSize="14 Bytes" Text="Gefundener Fühler (Seriennummer)" FunctionText="1-Wire: Ausgang" {flags('out')} DatapointType="DPST-16-1" />
            </ComObjectTable>
            <ComObjectRefs>
              <ComObjectRef Id="{goref(1)}" RefId="{goid(1)}" />
              <ComObjectRef Id="{goref(2)}" RefId="{goid(2)}" />
            </ComObjectRefs>
          </Static>
          <Dynamic>
            <Channel Id="{A}_CH-%PREFIX%" Number="%PREFIX%" Name="Main" Text="1-Wire-Fühler">
              <ParameterBlock Id="{A}_PB-nnn" Name="Settings" Text="Allgemein" ShowInComObjectTree="true">
                <ParameterSeparator Id="{A}_PS-nnn" Text="Temperaturfühler am 1-Wire-Anschluss" UIHint="Headline" />
                <ParameterSeparator Id="{A}_PS-nnn" Text="Bis zu 16 Fühler DS18B20, z. B. ein Vorlauf und je Heizkreis ein Rücklauf. Jeder Fühler hat eine feste Seriennummer. Über das Objekt 'Fühler suchen' sendet das Gerät die Nummern aller angeschlossenen Fühler nacheinander als Text (im Gruppenmonitor ablesen, 12 Zeichen). Bleibt die Seriennummer leer, bekommt der Platz den nächsten noch nicht zugeordneten Fühler in aufsteigender Reihenfolge - das reicht bei einem einzelnen Fühler, bei mehreren die Nummern eintragen." UIHint="Information" />
                <ParameterRefRef RefId="{gref(1)}" IndentLevel="1" />
                <choose ParamRefId="{gref(1)}">
                  <when test="&gt;0">
                    <ParameterRefRef RefId="{gref(2)}" IndentLevel="1" />
                    <ParameterRefRef RefId="{gref(3)}" IndentLevel="1" />
                    <ComObjectRefRef RefId="{goref(1)}" />
                    <ComObjectRefRef RefId="{goref(2)}" />
                    <ParameterSeparator Id="{A}_PS-nnn" Text="Spreizung" UIHint="Headline" />
                    <ParameterRefRef RefId="{gref(4)}" IndentLevel="1" />
                    <ParameterSeparator Id="{A}_PS-nnn" Text="Ist ein Vorlauf-Fühler gewählt, sendet jeder andere Fühler zusätzlich seine Spreizung (Vorlauf minus eigener Wert), z. B. je Heizkreis-Rücklauf." UIHint="Information" />
                  </when>
                </choose>
              </ParameterBlock>
              <op:include href="HeizungsaktorWire.templ.xml" xpath="//Dynamic/ChannelIndependentBlock/*" type="template" prefix="HZW" IsInner="true" />
            </Channel>
          </Dynamic>
        </ApplicationProgram>
      </ApplicationPrograms>
    </Manufacturer>
  </ManufacturerData>
</KNX>
'''
open(S+'HeizungsaktorWire.share.xml','w').write(w)
print('1-Wire ok')
