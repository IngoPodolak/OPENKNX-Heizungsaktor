"""Erzeugt die ETS-Seiten der 1-Wire-Fühler (HeizungsaktorWire.share.xml und .templ.xml).
Die Raumregelung kommt seit 0.6 aus dem OpenKNX-Modul OFM-ClimateControl (scripts/klima_einbinden.py).
Nach Änderungen scripts/paket.py aufrufen."""
import io
import os
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lib','OFM-Heizungsaktor','src','')
A='%AID%'
def pid(n): return f'{A}_UP-%TT%%CC%{n:03d}'
def pref(n): return f'{pid(n)}_R-%TT%%CC%{n:03d}01'
def oid(n): return f'{A}_O-%TT%%CC%{n:03d}'
def oref(n): return f'{oid(n)}_R-%TT%%CC%{n:03d}01'
NAME=f'{A}_P-%TT%%CC%001'; NAMER=f'{NAME}_R-%TT%%CC%00101'
def flags(d): return ('ReadFlag="Disabled" WriteFlag="Enabled" CommunicationFlag="Enabled" TransmitFlag="Disabled" UpdateFlag="Enabled" ReadOnInitFlag="Disabled"' if d=='in'
                     else 'ReadFlag="Enabled" WriteFlag="Disabled" CommunicationFlag="Enabled" TransmitFlag="Enabled" UpdateFlag="Disabled" ReadOnInitFlag="Disabled"')
DD=' UIHint="DropDown"'
def enum(name,bits,items,dd=True):
    s=f'              <ParameterType Id="{A}_PT-{name}" Name="{name}">\n                <TypeRestriction Base="Value" SizeInBit="{bits}"{DD if dd else ""}>\n'
    for v,tx in items: s+=f'                  <Enumeration Text="{tx}" Value="{v}" Id="%ENID%" />\n'
    return s+'                </TypeRestriction>\n              </ParameterType>\n'
def gid(n): return f'{A}_UP-%TT%{n:05d}'
def gref(n): return f'{gid(n)}_R-%TT%{n:05d}01'
def goid(n): return f'{A}_O-%TT%{n:05d}'
def goref(n): return f'{goid(n)}_R-%TT%{n:05d}01'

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
