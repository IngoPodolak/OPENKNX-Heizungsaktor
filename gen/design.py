"""HZA-12 – KNX-Heizungsaktor 12-fach, 6 TE, 24-230 V AC/DC.
Single source of truth: parts, nets and placement for both boards."""
from paths import GEN, ROOT, KICAD, LIBDIR, FAB, CASE, pcb_path, board_dir
from dataclasses import dataclass, field

KLIB = '/usr/share/kicad/footprints/'
HLIB = str(LIBDIR)

# ----------------------------------------------------------------- part types
# pins: list of (number, name, side)  side: L/R/T/B for box symbols; for 2-pin parts use '2p'
PT = {}


def pt(key, sym, pins, fp, val='', mpn='', lcsc='', desc=''):
    PT[key] = dict(key=key, sym=sym, pins=pins, fp=fp, val=val or key, mpn=mpn, lcsc=lcsc, desc=desc)


def two(a='1', b='2'):
    return [(a, '', 'T'), (b, '', 'B')]


# passives  (sym = drawing style)
pt('R0603', 'R', two(), 'Resistor_SMD:R_0603_1608Metric')
pt('R1206', 'R', two(), 'Resistor_SMD:R_1206_3216Metric')
pt('C0603', 'C', two(), 'Capacitor_SMD:C_0603_1608Metric')
pt('R0402', 'R', two(), 'Resistor_SMD:R_0402_1005Metric')
pt('C0402', 'C', two(), 'Capacitor_SMD:C_0402_1005Metric')
pt('C0805', 'C', two(), 'Capacitor_SMD:C_0805_2012Metric')
pt('C1206', 'C', two(), 'Capacitor_SMD:C_1206_3216Metric')
pt('CPOL', 'CP', two(), 'Capacitor_SMD:CP_Elec_5x5.4', mpn='100uF/10V Elko SMD 5x5,4 (z. B. Honor RVT1A101M0505)', lcsc='C3347')
pt('LED_G', 'LED', [('1', 'K', 'B'), ('2', 'A', 'T')], 'LED_SMD:LED_0603_1608Metric', 'grün', 'LED 0603 grün', 'C72043')
pt('LED_R', 'LED', [('1', 'K', 'B'), ('2', 'A', 'T')], 'LED_SMD:LED_0603_1608Metric', 'rot', 'LED 0603 rot', 'C2286')
pt('B5819W', 'D', [('1', 'K', 'B'), ('2', 'A', 'T')], 'Diode_SMD:D_SOD-123', 'B5819W', 'B5819W 40V 1A Schottky', 'C8598')
pt('FB1206', 'R', two(), 'Inductor_SMD:L_1206_3216Metric', 'Ferrit', 'Ferritperle 1206, ca. 120 Ohm @ 100 MHz, >= 1,5 A (z. B. BLM31PG121SN1L); ersatzweise 0 Ohm', 'C85841')
pt('ZD15', 'DZ', [('1', 'K', 'T'), ('2', 'A', 'B')], 'Diode_SMD:D_SOD-323', '15V', 'MM3Z15VB / BZT52C15S (SOD-323)', '')
pt('TR5_4A', 'F', two(), 'Fuse:Fuseholder_TR5_Littelfuse_No560_No460', 'TR5 4A F', 'Littelfuse TR5 Sockel 560 + Sicherung 370 4 A flink (Schmelzintegral 6,7 A²s, schützt die Triacs)', '')
pt('F2410_500mA', 'F', two(), 'HZA:Fuse_2410_6125Metric', '0,5A T 250V', 'SMD-Sicherung 2410 (6,1 x 2,5 mm) 0,5A träge 250V AC, z. B. JDT JFC2410-0500TS oder Bourns SF-2410SP050W-2', 'C136377')
pt('MOV431', 'RV', two(), 'Varistor:RV_Disc_D12mm_W4.2mm_P7.5mm', '10D431K', 'Varistor 10D431K (275 VAC)', '')
pt('MOV561', 'RV', two(), 'Varistor:RV_Disc_D7mm_W3.4mm_P5mm', '07D561K', 'Varistor 07D561K (350 VAC)', '')
pt('SW', 'SW', two(), 'Button_Switch_SMD:SW_SPST_PTS810', 'Taster', 'Taster SMD 4,2x3,2 (PTS810 o. kompatibel)', 'C116501')
pt('RN4', 'RN', [('1', 'R1a', 'L'), ('8', 'R1b', 'R'), ('2', 'R2a', 'L'), ('7', 'R2b', 'R'),
                 ('3', 'R3a', 'L'), ('6', 'R3b', 'R'), ('4', 'R4a', 'L'), ('5', 'R4b', 'R')],
   'Resistor_SMD:R_Array_Convex_4x0603')

# semis / ICs (box symbols)
pt('IPN60R600P7S', 'Q', [('1', 'G', 'L'), ('2', 'D', 'T'), ('3', 'S', 'B')], 'HZA:SOT-223-3_TabPin2_HV',
   'IPN60R600P7S', 'Infineon IPN60R600P7S 600V 0,6Ohm SOT-223', 'C152668')
pt('ABS10', 'U', [('3', '~1', 'L'), ('4', '~2', 'L'), ('1', '+', 'R'), ('2', '-', 'R')], 'Diode_SMD:Diode_Bridge_Diotec_ABS',
   'ABS10', 'Brückengleichrichter ABS10 1000V 1A', '')
pt('BC847BPN', 'U', [('2', 'B1(npn)', 'L'), ('6', 'C1(npn)', 'R'), ('1', 'E1(npn)', 'R'),
                     ('5', 'B2(pnp)', 'L'), ('4', 'E2(pnp)', 'R'), ('3', 'C2(pnp)', 'R')], 'Package_TO_SOT_SMD:SOT-363_SC-70-6',
   'BC847BPN', 'Nexperia BC847BPN NPN/PNP SOT-363', '')
pt('TLP3910', 'U', [('1', 'A', 'L'), ('3', 'K', 'L'), ('2', 'NC', 'L'), ('6', 'VO+', 'R'), ('4', 'VO-', 'R'), ('5', 'NC', 'R')],
   'Package_SO:SO-6L_10x3.84mm_P1.27mm', 'TLP3910', 'Toshiba TLP3910 Photovoltaik-MOSFET-Treiber SO6L 5kV', '')
pt('LTV814S', 'U', [('1', 'A1', 'L'), ('2', 'A2', 'L'), ('4', 'C', 'R'), ('3', 'E', 'R')],
   'Package_DIP:SMDIP-4_W9.53mm_Clearance8mm', 'LTV-814S', 'Lite-On LTV-814S AC-Optokoppler', 'C125118')
pt('BSS126', 'Q', [('1', 'G', 'L'), ('3', 'D', 'T'), ('2', 'S', 'B')], 'Package_TO_SOT_SMD:SOT-23',
   'BSS126', 'Infineon BSS126 600V Depletion SOT-23', '')
pt('ACS724', 'U', [('1', 'IP+', 'L'), ('2', 'IP+', 'L'), ('3', 'IP+', 'L'), ('4', 'IP+', 'L'),
                   ('5', 'IP-', 'L'), ('6', 'IP-', 'L'), ('7', 'IP-', 'L'), ('8', 'IP-', 'L'),
                   ('10', 'VCC', 'R'), ('12', 'VIOUT', 'R'), ('13', 'FILTER', 'R'), ('15', 'GND', 'R'),
                   ('11', 'NC', 'R'), ('14', 'NC', 'R'), ('9', 'NC', 'R'), ('16', 'NC', 'R')],
   'Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm', 'ACS724KMATR-12AB-T', 'Allegro ACS724KMA ±12A Hall, verstärkte Isolation', 'C3684546')
pt('HLK2M05', 'U', [('1', 'AC', 'L'), ('2', 'AC', 'L'), ('4', '+Vo', 'R'), ('3', '-Vo', 'R')],
   'Converter_ACDC:Converter_ACDC_Hi-Link_HLK-2Mxx', 'HLK-2M05', 'Hi-Link HLK-2M05 230VAC->5V 2W', 'C209909')
TLC_PINS = [('2', 'SDI', 'L'), ('3', 'CLK', 'L'), ('4', 'LE', 'L'), ('21', '~OE', 'L'), ('23', 'R-EXT', 'L'),
            ('24', 'VDD', 'L'), ('1', 'GND', 'L'), ('22', 'SDO', 'L')] + [(str(5 + i), f'OUT{i}', 'R') for i in range(16)]
pt('TLC5925', 'U', TLC_PINS, 'Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm', 'TLC5925', 'TI TLC5925IPWR 16-Kanal Konstantstrom-Senke', 'C527433')
pt('HDR2x8', 'J', [(str(i), str(i), 'L' if i % 2 else 'R') for i in range(1, 17)],
   'Connector_PinHeader_2.54mm:PinHeader_2x08_P2.54mm_Vertical', 'Stiftleiste 2x8', 'Stiftleiste 2x8 RM2,54 (für 16-pol. Flachbandkabel)', 'C68234')
pt('HDR2x8B', 'J', [(str(i), str(i), 'L' if i % 2 else 'R') for i in range(1, 17)],
   'Connector_PinHeader_2.54mm:PinHeader_2x08_P2.54mm_Vertical', 'Stiftleiste 2x8 (Unterseite)', 'Stiftleiste 2x8 RM2,54', 'C68234')
for n in (2, 3, 4, 12):
    pt(f'WAGO{n}', 'J', [(str(i), str(i), 'L') for i in range(1, n + 1)], f'HZA:WAGO_2601-11{n:02d}_1x{n:02d}_P3.50mm_Lever',
       f'WAGO 2601-11{n:02d}', f'WAGO 2601-11{n:02d} Hebelklemme 1,5mm² RM3,5 0°', '')
pt('KNX', 'J', [('1', 'KNX+', 'L'), ('2', 'KNX-', 'L')], 'HZA:KNX_Connector', 'KNX', 'KNX-Busklemme rot/schwarz (WAGO 243-211)', '')
pt('NANOBCU', 'U', [('1', 'KNX+', 'L'), ('2', 'GND', 'L'), ('3', 'SAVE', 'R'), ('4', 'RX', 'R'), ('5', 'TX', 'R'),
                    ('6', '3V3', 'R'), ('7', 'VCC2', 'R')],
   'Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Vertical', 'NanoBCU V2', 'OpenKNX NanoBCU V2 (NCN5130) – Buchsenleiste 1x7', '')
RP_PINS = [('1', 'IOVDD', 'T'), ('10', 'IOVDD', 'T'), ('22', 'IOVDD', 'T'), ('33', 'IOVDD', 'T'), ('42', 'IOVDD', 'T'),
           ('49', 'IOVDD', 'T'), ('23', 'DVDD', 'T'), ('50', 'DVDD', 'T'), ('44', 'VREG_VIN', 'T'), ('45', 'VREG_VOUT', 'T'),
           ('48', 'USB_VDD', 'T'), ('43', 'ADC_AVDD', 'T'), ('57', 'GND', 'B'), ('19', 'TESTEN', 'B'),
           ('20', 'XIN', 'L'), ('21', 'XOUT', 'L'), ('24', 'SWCLK', 'L'), ('25', 'SWDIO', 'L'), ('26', 'RUN', 'L'),
           ('46', 'USB_DM', 'L'), ('47', 'USB_DP', 'L'),
           ('51', 'QSPI_SD3', 'L'), ('52', 'QSPI_SCLK', 'L'), ('53', 'QSPI_SD0', 'L'), ('54', 'QSPI_SD2', 'L'),
           ('55', 'QSPI_SD1', 'L'), ('56', 'QSPI_SS', 'L')]
_gp = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 7, 6: 8, 7: 9, 8: 11, 9: 12, 10: 13, 11: 14, 12: 15, 13: 16, 14: 17, 15: 18,
       16: 27, 17: 28, 18: 29, 19: 30, 20: 31, 21: 32, 22: 34, 23: 35, 24: 36, 25: 37, 26: 38, 27: 39, 28: 40, 29: 41}
RP_GPIO_PIN = _gp
RP_PINS += [(str(p), f'GPIO{g}', 'R') for g, p in sorted(_gp.items())]
pt('RP2040', 'U', RP_PINS, 'Package_DFN_QFN:QFN-56-1EP_7x7mm_P0.4mm_EP3.2x3.2mm', 'RP2040', 'Raspberry Pi RP2040', 'C2040')
pt('W25Q16', 'U', [('1', '~CS', 'L'), ('6', 'CLK', 'L'), ('5', 'DI(IO0)', 'L'), ('2', 'DO(IO1)', 'L'),
                   ('3', '~WP(IO2)', 'R'), ('7', '~HOLD(IO3)', 'R'), ('8', 'VCC', 'R'), ('4', 'GND', 'R')],
   'Package_SO:SOIC-8_5.23x5.23mm_P1.27mm', 'W25Q16JVSSIQ', 'Winbond W25Q16JVSSIQ 16Mbit QSPI', 'C82317')
pt('XTAL12', 'Y', [('1', 'X1', 'L'), ('3', 'X2', 'R'), ('2', 'GND', 'B'), ('4', 'GND', 'B')],
   'Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm', '12MHz', 'Quarz 12MHz 3225 (X322512MSB4SI)', 'C9002')
pt('USBC', 'J', [('A4', 'VBUS', 'L'), ('B9', 'VBUS', 'L'), ('A9', 'VBUS', 'L'), ('B4', 'VBUS', 'L'),
                 ('A6', 'D+', 'R'), ('B6', 'D+', 'R'), ('A7', 'D-', 'R'), ('B7', 'D-', 'R'),
                 ('A5', 'CC1', 'R'), ('B5', 'CC2', 'R'), ('A8', 'SBU1', 'R'), ('B8', 'SBU2', 'R'),
                 ('A1', 'GND', 'L'), ('B1', 'GND', 'L'), ('A12', 'GND', 'L'), ('B12', 'GND', 'L'), ('S1', 'SHIELD', 'L')],
   'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'USB-C', 'HRO TYPE-C-31-M-12', 'C165948')
pt('USBLC6', 'U', [('1', 'IO1', 'L'), ('3', 'IO2', 'L'), ('6', 'IO1', 'R'), ('4', 'IO2', 'R'), ('5', 'VBUS', 'T'), ('2', 'GND', 'B')],
   'Package_TO_SOT_SMD:SOT-23-6', 'USBLC6-2SC6', 'ST USBLC6-2SC6 ESD', 'C7519')
pt('ME6211', 'U', [('1', 'VIN', 'L'), ('3', 'EN', 'L'), ('5', 'VOUT', 'R'), ('2', 'GND', 'B'), ('4', 'NC', 'R')],
   'Package_TO_SOT_SMD:SOT-23-5', 'ME6211C33M5G', 'Microne ME6211C33M5G-N LDO 3,3V', 'C82942')
pt('74HC165', 'U', [('1', '~PL', 'L'), ('2', 'CP', 'L'), ('15', '~CE', 'L'), ('10', 'DS', 'L'),
                    ('11', 'D0', 'L'), ('12', 'D1', 'L'), ('13', 'D2', 'L'), ('14', 'D3', 'L'),
                    ('3', 'D4', 'L'), ('4', 'D5', 'L'), ('5', 'D6', 'L'), ('6', 'D7', 'L'),
                    ('9', 'Q7', 'R'), ('7', '~Q7', 'R'), ('16', 'VCC', 'R'), ('8', 'GND', 'R')],
   'Package_SO:SOIC-16_3.9x9.9mm_P1.27mm', '74HC165D', 'Nexperia 74HC165D', 'C5613')
pt('DS2484', 'U', [('1', 'SLPZ', 'L'), ('2', 'SDA', 'L'), ('3', 'SCL', 'L'), ('6', 'VCC', 'R'), ('5', 'IO', 'R'), ('4', 'GND', 'R')],
   'Package_TO_SOT_SMD:SOT-23-6', 'DS2484R+T', 'Analog Devices DS2484 I2C->1-Wire Master', 'C124886')
pt('ESD2', 'U', [('1', 'L1', 'L'), ('2', 'L2', 'L'), ('3', 'GND', 'R')], 'Package_TO_SOT_SMD:SOT-23',
   'PESD5V0S2BT', 'Nexperia PESD5V0S2BT,215 2-fach ESD', 'C49338')
pt('XIAO', 'U', [('1', 'D0/GP26/A0', 'L'), ('2', 'D1/GP27/A1', 'L'), ('3', 'D2/GP28/A2', 'L'), ('4', 'D3/GP29/A3', 'L'),
                  ('5', 'D4/GP6/SDA', 'L'), ('6', 'D5/GP7/SCL', 'L'), ('7', 'D6/GP0/TX', 'L'),
                  ('8', 'D7/GP1/RX', 'R'), ('9', 'D8/GP2/SCK', 'R'), ('10', 'D9/GP4/MISO', 'R'), ('11', 'D10/GP3/MOSI', 'R'),
                  ('12', '3V3', 'R'), ('13', 'GND', 'R'), ('14', '5V', 'R')],
   'HZA:XIAO_RP2040', 'XIAO RP2040', 'Seeed Studio XIAO RP2040 (RP2040, 2MB Flash, USB-C)', '')
pt('WS2812', 'LED', [('3', 'DIN', 'L'), ('1', 'DOUT', 'R'), ('4', 'VDD', 'T'), ('2', 'GND', 'B')],
   'LED_SMD:LED_WS2812B-2020_PLCC4_2.0x2.0mm', 'WS2812B-2020', 'Worldsemi WS2812B-2020 adressierbare RGB-LED 2x2 mm', 'C965555')
pt('PCA9555', 'U', [('22', 'SCL', 'L'), ('23', 'SDA', 'L'), ('1', '~INT', 'L'), ('21', 'A0', 'L'), ('2', 'A1', 'L'), ('3', 'A2', 'L'),
                     ('24', 'VDD', 'T'), ('12', 'VSS', 'B')] + [(str(4 + i), f'IO0_{i}', 'R') for i in range(8)]
   + [(str(13 + i), f'IO1_{i}', 'R') for i in range(8)],
   'Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm', 'PCA9555PW', 'NXP/TI PCA9555PW 16-bit I2C-Portexpander mit Pull-ups', '')
pt('AHCT125', 'U', [('2', 'A', 'L'), ('1', '~OE', 'L'), ('4', 'Y', 'R'), ('5', 'VCC', 'T'), ('3', 'GND', 'B')],
   'Package_TO_SOT_SMD:SOT-23-5', '74AHCT1G125', 'SN74AHCT1G125DBVR Pegelwandler 3,3->5 V', 'C7484')
pt('USBCV', 'J', [('A4', 'VBUS', 'L'), ('B9', 'VBUS', 'L'), ('A9', 'VBUS', 'L'), ('B4', 'VBUS', 'L'),
                  ('A6', 'D+', 'R'), ('B6', 'D+', 'R'), ('A7', 'D-', 'R'), ('B7', 'D-', 'R'),
                  ('A5', 'CC1', 'R'), ('B5', 'CC2', 'R'), ('A8', 'SBU1', 'R'), ('B8', 'SBU2', 'R'),
                  ('A1', 'GND', 'L'), ('B1', 'GND', 'L'), ('A12', 'GND', 'L'), ('B12', 'GND', 'L'), ('S1', 'SHIELD', 'L')],
   'Connector_USB:USB_C_Receptacle_G-Switch_GT-USB-7051x', 'USB-C vertikal', 'G-Switch GT-USB-7051A USB-C senkrecht (nach vorne)', 'C2843970')
pt('ISO7762', 'U', [('1', 'VCC1', 'L'), ('2', 'INA', 'L'), ('3', 'INB', 'L'), ('4', 'INC', 'L'), ('5', 'IND', 'L'),
                    ('6', 'OUTE', 'L'), ('7', 'OUTF', 'L'), ('8', 'GND1', 'L'),
                    ('16', 'VCC2', 'R'), ('15', 'OUTA', 'R'), ('14', 'OUTB', 'R'), ('13', 'OUTC', 'R'), ('12', 'OUTD', 'R'),
                    ('11', 'INE', 'R'), ('10', 'INF', 'R'), ('9', 'GND2', 'R')],
   'HZA:SOIC-16W_7.5x10.3mm_P1.27mm_8mm', 'CA-IS3762LW', 'Chipanalog CA-IS3762LW 6-Kanal-Digitalisolator 4/2, verstärkt, Ausfallzustand low (Ersatz: TI ISO7762FDWR, C5216457)', 'C528660')
pt('MCP3202', 'U', [('1', '~CS', 'L'), ('2', 'CH0', 'L'), ('3', 'CH1', 'L'), ('4', 'VSS', 'L'),
                    ('8', 'VDD', 'R'), ('7', 'CLK', 'R'), ('6', 'DOUT', 'R'), ('5', 'DIN', 'R')],
   'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', 'MCP3202-CI/SN', 'Microchip MCP3202-CI/SN 12-bit ADC 2 Kanäle SPI (SOIC-8)', 'C56997')
pt('LVC1G123', 'U', [('1', '~A', 'L'), ('2', 'B', 'L'), ('3', '~CLR', 'L'), ('4', 'GND', 'L'),
                     ('8', 'VCC', 'R'), ('7', 'RCext', 'R'), ('6', 'Cext', 'R'), ('5', 'Q', 'R')],
   'HZA:TSSOP-8_3x3mm_P0.65mm_SOT505-2', '74LVC1G123DP', 'Nexperia 74LVC1G123DP,125 retriggerbares Monoflop (Wächter), TSSOP-8 SOT505-2 (bisher TI SN74LVC1G123DCTR/C123302, nicht ausreichend lieferbar)', 'C513291')
pt('LVC1G04', 'U', [('2', 'A', 'L'), ('4', 'Y', 'R'), ('5', 'VCC', 'T'), ('3', 'GND', 'B'), ('1', 'NC', 'L')],
   'Package_TO_SOT_SMD:SOT-23-5', 'SN74LVC1G04DBV', 'Inverter', 'C7827')
pt('HDR2x7', 'J', [(str(i), str(i), 'L' if i % 2 else 'R') for i in range(1, 15)],
   'Connector_PinHeader_2.54mm:PinHeader_2x07_P2.54mm_Vertical', 'X1 2x7', 'Stiftleiste 2x7 RM2,54 mit langen Stiften, Stiftende 19-22 mm über der Platine (X1, Stapelabstand 24 mm)', '')
pt('W25Q128', 'U', [('1', '~CS', 'L'), ('6', 'CLK', 'L'), ('5', 'DI(IO0)', 'L'), ('2', 'DO(IO1)', 'L'),
                    ('3', '~WP(IO2)', 'R'), ('7', '~HOLD(IO3)', 'R'), ('8', 'VCC', 'R'), ('4', 'GND', 'R')],
   'Package_SO:SOIC-8_5.23x5.23mm_P1.27mm', 'W25Q128JVSIQ', 'Winbond W25Q128JVSIQ 128Mbit QSPI', 'C97521')
pt('TRIAC_DPAK', 'Q', [('1', 'T1', 'L'), ('2', 'T2', 'R'), ('3', 'G', 'L')], 'Package_TO_SOT_SMD:TO-252-2',
   'BT137S-600E', 'WeEn BT137S-600E Triac 600 V 8 A, Zündstrom 10 mA, DPAK', 'C114448')
pt('R2512', 'R', two(), 'Resistor_SMD:R_2512_6332Metric')
pt('NETTIE', 'NT', two(), 'NetTie:NetTie-2_SMD_Pad0.5mm', 'Netzbrücke', 'Kupferbrücke auf der Platine (kein Bauteil)', '')
pt('MCP6002', 'U', [('1', 'OUTA', 'R'), ('2', 'INA-', 'L'), ('3', 'INA+', 'L'), ('4', 'VSS', 'B'),
                    ('5', 'INB+', 'L'), ('6', 'INB-', 'L'), ('7', 'OUTB', 'R'), ('8', 'VDD', 'T')],
   'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', 'MCP6002-I/SN', 'Microchip MCP6002T-I/SN 2-fach-Operationsverstärker, Rail-to-Rail', 'C7377')
pt('TP', 'TP', [('1', '', 'T')], 'TestPoint:TestPoint_Pad_D1.0mm', 'TP', 'Testpunkt')
pt('MH', 'MH', [], 'MountingHole:MountingHole_2.7mm_M2.5', 'M2.5', 'Befestigungsloch')


@dataclass
class Comp:
    ref: str
    part: str
    nets: dict
    val: str = ''
    pos: tuple = None   # (x, y, rot, side 'F'/'B')
    group: str = ''
    lcsc: str = None


class Board:
    def __init__(self, name, w, h):
        self.name, self.w, self.h = name, w, h
        self.comps = []
        self.netclass = {}       # net -> class
        self.groups = []         # ordered group names (schematic sections)

    def add(self, ref, part, nets, val='', pos=None, group='', lcsc=None):
        assert part in PT, part
        assert ref not in [x.ref for x in self.comps], ref
        for p in nets:
            assert p in [x[0] for x in PT[part]['pins']], (ref, part, p)
        c = Comp(ref, part, nets, val or PT[part]['val'], pos, group, lcsc)
        self.comps.append(c)
        if group and group not in self.groups:
            self.groups.append(group)
        return c

    def nets(self):
        s = set()
        for c in self.comps:
            s |= set(v for v in c.nets.values() if v)
        return sorted(s)


# ============================================================== BASE BOARD
OUT_X = [13.75 + 7.0 * k for k in range(6)] + [57.25 + 7.0 * k for k in range(6)]   # Klemmenpol A je Kanal
TRIAC_Y = (21.7, 33.9)     # Ursprung des DPAK: obere Reihe (ungerade Kanäle) / untere Reihe (gerade Kanäle)


def base_board():
    """Grundplatine HZA-12 v2.0: Triac-Ausgänge wie bei gekauften Heizungsaktoren.
    Die Logik der Basis (TLC5925, Messwandler, Wächter) liegt auf dem Potential der Ventilspannung Ux:
    +5 V der Basis = Ux hinter Sicherung und Messwiderstand = gemeinsamer Anschluss T1 aller Triacs.
    Der TLC5925 zieht den Zündstrom direkt aus den Gates. Einzige Trennung zu KNX/Front: ISO7762 (verstärkt, 8 mm).
    Unten (Eingänge): [KNX-Insel: 1-Wire, KNX, X1 am linken Rand] · L L N N · Netzteil (stehend) · Ux Ux Nx Nx.
    Oben: Kanäle 1-12.  X1 liegt seit v3.0 links (Universal-Controllerfront, direkt gesteckt)."""
    B = Board('HZA12_Base', 101.0, 86.0)
    W, H = B.w, B.h
    hv = B.netclass

    # ---------------- oben: 12 Kanäle A/N (Abgänge)
    j2, j3 = {}, {}
    for k in range(6):
        j2[str(2 * k + 1)] = f'OUT{k+1}'
        j2[str(2 * k + 2)] = 'NX'
        j3[str(2 * k + 1)] = f'OUT{k+7}'
        j3[str(2 * k + 2)] = 'NX'
    B.add('J2', 'WAGO12', j2, 'K1-K6 (A/N)', (13.75, 0.0, 0, 'F'), 'Klemmen')
    B.add('J3', 'WAGO12', j3, 'K7-K12 (A/N)', (57.25, 0.0, 0, 'F'), 'Klemmen')
    # ---------------- unten (Eingänge, 180° gedreht, Ursprung = Pol 1)
    B.add('J1', 'WAGO4', {'1': 'NX', '2': 'NX', '3': 'UX_IN', '4': 'UX_IN'}, 'Ux Ux Nx Nx', (98.1, H, 180, 'F'), 'Klemmen')
    B.add('J4', 'WAGO4', {'1': 'N_IN', '2': 'N_IN', '3': 'L_IN', '4': 'L_IN'}, 'L L N N', (79.65, H, 180, 'F'), 'Klemmen')

    # ---------------- Ux-Eingang: Sicherung (flink, schützt die Triacs), Varistor, Messwiderstand
    B.add('F1', 'TR5_4A', {'1': 'UX_IN', '2': 'UX_FU'}, 'TR5 4A F', (94.0, 64.54, 90, 'F'), 'Ux-Eingang')
    B.add('RV1', 'MOV431', {'1': 'NX', '2': 'UX_FU'}, '10D431K', (98.0, 55.0, 180, 'F'), 'Ux-Eingang')
    B.add('R3', 'R2512', {'1': 'UX_FU', '2': 'UX_F'}, '50mR 1%', (91.5, 49.3, 180, 'F'), 'Strommessung')
    B.add('NT1', 'NETTIE', {'1': 'UX_F', '2': '+5V'}, '', (87.0, 47.0, 180, 'F'), 'Strommessung')

    # ---------------- Strommessung: Differenzverstärker um +5 V herum, zwei Bereiche (Verstärkung 19,6 und 5)
    #   U_aus = U(+5V)/2 + G * (U(UX_FU) - U(UX_F));  Messwandler misst gegen +5 V (verhältnisgleich)
    g = 'Strommessung'
    B.add('U9', 'MCP6002', {'1': 'I_FINE_A', '2': 'AM_A', '3': 'AP_A', '4': 'GND', '5': 'AP_B', '6': 'AM_B',
                            '7': 'I_GROB_A', '8': '+5V'}, 'MCP6002', (80.5, 50.5, 180, 'F'), g)
    B.add('C30', 'C0603', {'1': '+5V', '2': 'GND'}, '100nF', (84.0, 47.0, 180, 'F'), g)
    B.add('R31', 'R0603', {'1': 'UX_FU', '2': 'AP_A'}, '5.1k', (86.0, 55.2, 180, 'F'), g)
    B.add('R32', 'R0603', {'1': 'UX_F', '2': 'AM_A'}, '5.1k', (86.0, 52.2, 180, 'F'), g)
    B.add('R33', 'R0603', {'1': 'AM_A', '2': 'I_FINE_A'}, '100k', (75.0, 49.2, 90, 'F'), g)
    B.add('R34', 'R0603', {'1': '+5V', '2': 'AP_A'}, '200k', (78.0, 55.4, 0, 'F'), g)
    B.add('R35', 'R0603', {'1': 'AP_A', '2': 'GND'}, '200k', (81.5, 55.4, 0, 'F'), g)
    B.add('R36', 'R0603', {'1': 'UX_FU', '2': 'AP_B'}, '20k', (86.0, 56.7, 180, 'F'), g)
    B.add('R37', 'R0603', {'1': 'UX_F', '2': 'AM_B'}, '20k', (86.0, 53.7, 180, 'F'), g)
    B.add('R38', 'R0603', {'1': 'AM_B', '2': 'I_GROB_A'}, '100k', (75.0, 52.6, 90, 'F'), g)
    B.add('R39', 'R0603', {'1': '+5V', '2': 'AP_B'}, '200k', (78.0, 57.0, 0, 'F'), g)
    B.add('R40', 'R0603', {'1': 'AP_B', '2': 'GND'}, '200k', (81.5, 57.0, 0, 'F'), g)
    B.add('R41', 'R0603', {'1': 'I_FINE_A', '2': 'I_FINE'}, '1k', (56.6, 57.4, 0, 'F'), g)
    B.add('C31', 'C0603', {'1': 'I_FINE', '2': 'GND'}, '10nF', (56.6, 59.0, 0, 'F'), g)
    B.add('R42', 'R0603', {'1': 'I_GROB_A', '2': 'I_GROB'}, '1k', (56.6, 60.6, 0, 'F'), g)
    B.add('C32', 'C0603', {'1': 'I_GROB', '2': 'GND'}, '10nF', (56.6, 62.2, 0, 'F'), g)
    B.add('U6', 'MCP3202', {'1': 'B_CS_ADC', '2': 'I_FINE', '3': 'I_GROB', '4': 'GND', '8': '+5V', '7': 'B_SCK',
                            '6': 'B_MISO', '5': 'B_MOSI'}, 'MCP3202', (62.3, 60.9, 0, 'F'), g)
    B.add('C5', 'C0603', {'1': '+5V', '2': 'GND'}, '100nF', (62.3, 56.9, 0, 'F'), g)

    # ---------------- 12 Triac-Kanäle: T1 = UX_F (= +5 V), T2/Kühlfahne = Abgang, Gate über 120 Ω an den TLC5925
    for i in range(12):
        k = i + 1
        x = OUT_X[i]
        y = TRIAC_Y[i % 2]
        g = f'Kanal {k}'
        B.add(f'Q{k}', 'TRIAC_DPAK', {'1': 'UX_F', '2': f'OUT{k}', '3': f'G{k}'}, '', (x, y, 90, 'F'), g)
        B.add(f'R{100+k}', 'R0603', {'1': 'UX_F', '2': f'G{k}'}, '1k', (x, y + 5.9, 0, 'F'), g)
        B.add(f'R{200+k}', 'R0603', {'1': f'G{k}', '2': f'GD{k}'}, '120R', (x + 2.28, 45.0, 270, 'F'), g)

    # ---------------- 230-V-Versorgung (L/N) -> HLK-2M05 auf der Unterseite (einziges Teil unten)
    B.add('RV2', 'MOV561', {'1': 'N_IN', '2': 'L_F'}, '07D561K', (64.7, 81.9, 180, 'F'), 'Netzteil')
    B.add('F2', 'F2410_500mA', {'1': 'L_IN', '2': 'L_F'}, '0,5A T', (55, 79, 90, 'F'), 'Netzteil')
    B.add('PS1', 'HLK2M05', {'1': 'N_IN', '2': 'L_F', '3': 'GND', '4': 'V5_RAW'}, 'HLK-2M05 (Unterseite)',
          (64.7, 71.1, 180, 'B'), 'Netzteil')
    B.add('L1', 'FB1206', {'2': 'V5_RAW', '1': '+5V'}, 'Ferrit 120R/2A', (76.0, 61.0, 0, 'F'), 'Netzteil')
    B.add('C2', 'C1206', {'1': '+5V', '2': 'GND'}, '22uF', (80.0, 61.0, 90, 'F'), 'Netzteil')
    B.add('C3', 'CPOL', {'1': 'V5_RAW', '2': 'GND'}, '100uF/10V', (68.0, 54.0, 0, 'F'), 'Netzteil')

    # ---------------- Ausgabe: TLC5925 zieht den Zündstrom (18,75 V / R1 = 19 mA je Kanal) aus den Gates
    B.add('U2', 'TLC5925', dict({'2': 'B_MOSI', '3': 'B_SCK', '4': 'B_LATCH', '21': 'OE_N', '23': 'REXT_B',
                                 '24': '+5V', '1': 'GND'}, **{str(5 + i): f'GD{i+1}' for i in range(12)}),
          'TLC5925', (48.0, 52.5, 270, 'F'), 'Ausgabe')
    B.add('R1', 'R0603', {'1': 'REXT_B', '2': 'GND'}, '1k', (43.0, 57.6, 0, 'F'), 'Ausgabe')
    B.add('R2', 'R0603', {'1': '+5V', '2': 'OE_N'}, '10k', (25.0, 56.5, 0, 'F'), 'Ausgabe')
    B.add('C1', 'C0603', {'1': '+5V', '2': 'GND'}, '100nF', (53.4, 57.6, 0, 'F'), 'Ausgabe')
    # ---------------- Wächter: fehlen die LATCH-Impulse, sperrt /OE -> kein Zündstrom -> alle Triacs aus
    B.add('U7', 'LVC1G123', {'1': 'B_LATCH', '2': '+5V', '3': '+5V', '4': 'GND', '8': '+5V', '7': 'WD_RC', '6': 'WD_C',
                             '5': 'WD_Q'}, 'Wächter', (30.5, 58.5, 0, 'F'), 'Wächter')
    B.add('R7', 'R0603', {'1': '+5V', '2': 'WD_RC'}, '470k', (30.5, 61.3, 0, 'F'), 'Wächter')
    B.add('C7', 'C0603', {'1': 'WD_C', '2': 'WD_RC'}, '1uF', (34.0, 59.0, 90, 'F'), 'Wächter', lcsc='C15849')
    B.add('U8', 'LVC1G04', {'2': 'WD_Q', '4': 'OE_N', '5': '+5V', '3': 'GND'}, '', (25.0, 59.0, 0, 'F'), 'Wächter')
    B.add('C8', 'C0603', {'1': '+5V', '2': 'GND'}, '100nF', (25.0, 61.5, 0, 'F'), 'Wächter')
    # Isolator ISO7762F (Ausgänge bei fehlender Versorgung low): Seite 1 (links) = KNX-Insel, Seite 2 (rechts) = Logik auf Ux
    # Pinbelegung nach TI-Datenblatt SLLSER1: 1 VCC1, 2-5 INA-IND, 6 OUTE, 7 OUTF, 8 GND1,
    # 9 GND2, 10 INF, 11 INE, 12-15 OUTD-OUTA, 16 VCC2.  Kanäle: A LATCH, B SCK, C MOSI, D CS_ADC (-> Basis),
    # F MISO, E Rückmeldung /OE (<- Basis; F_IRQ low = Ausgänge freigegeben ODER Basis ohne 5 V (F-Typ), high = Wächter gesperrt; die Firmware prüft deshalb zusätzlich den Messwandler)
    B.add('U5', 'ISO7762', {'1': 'F_3V3', '2': 'F_LATCH', '3': 'F_SCK', '4': 'F_MOSI', '5': 'F_CS_ADC', '6': 'F_IRQ',
                            '7': 'F_MISO', '8': 'GNDK',
                            '16': '+5V', '15': 'B_LATCH', '14': 'B_SCK', '13': 'B_MOSI', '12': 'B_CS_ADC', '11': 'OE_N',
                            '10': 'B_MISO', '9': 'GND'},
          'CA-IS3762LW', (31.5, 79.0, 0, 'F'), 'Isolator')
    B.add('C6', 'C0603', {'1': '+5V', '2': 'GND'}, '100nF', (38.0, 72.0, 90, 'F'), 'Isolator')
    B.add('C9', 'C0603', {'1': 'F_3V3', '2': 'GNDK'}, '100nF', (24.0, 71.6, 0, 'F'), 'KNX-Insel')

    # ---------------- KNX-Insel (SELV, KNX-Seite): X1, KNX-Klemme, 1-Wire, Kennung
    B.add('J5', 'HDR2x7', {'1': 'KNX_P', '2': 'KNX_N', '3': 'GNDK', '4': 'GNDK', '5': 'F_5V', '6': 'F_3V3',
                           '7': 'F_SCK', '8': 'F_MOSI', '9': 'F_MISO', '10': 'F_CS_ADC', '11': 'F_LATCH', '12': 'F_IRQ',
                           '13': 'OW_IO', '14': 'BASE_ID'}, 'X1 zur Controllerfront', (2.83, 47.1, 0, 'F'), 'KNX-Insel')
    B.add('J7', 'KNX', {'1': 'KNX_P', '2': 'KNX_N'}, 'KNX', (19.45, 79.25, 90, 'F'), 'KNX-Insel')  # Pole nebeneinander, Leitung von unten
    B.add('J6', 'WAGO3', {'1': 'OW_VDD', '2': 'OW_IO', '3': 'GNDK'}, '1-Wire VDD/DQ/GND', (11.05, H, 180, 'F'), 'KNX-Insel')
    B.add('U4', 'ESD2', {'1': 'OW_IO', '2': 'OW_VDD', '3': 'GNDK'}, '', (4.0, 67.3, 90, 'F'), 'KNX-Insel')
    B.add('R6', 'R0402', {'1': 'F_3V3', '2': 'OW_VDD'}, '4.7R', (5.6, 65.0, 0, 'F'), 'KNX-Insel')
    B.add('R8', 'R0402', {'1': 'GNDK', '2': 'BASE_ID'}, '10k', (2.6, 65.0, 0, 'F'), 'KNX-Insel')

    for n in B.nets():
        if n == 'NX' or n.startswith('OUT'):
            hv[n] = 'HV'              # volle Ventilspannung gegen die übrige Basis
        elif n in ('UX_IN', 'UX_FU', 'UX_F'):
            hv[n] = 'UX'              # Laststrom, gleiches Potential wie die Logik
        elif n in ('L_IN', 'N_IN', 'L_F'):
            hv[n] = 'NETZ'
        elif n in ('KNX_P', 'KNX_N', 'GNDK', 'F_5V', 'F_3V3', 'OW_IO', 'OW_VDD', 'BASE_ID') or n.startswith('F_'):
            hv[n] = 'KNX'
        elif n in ('+5V', 'GND', 'V5_RAW'):
            hv[n] = 'PWR'
        else:
            hv[n] = 'Default'
    return B


# ============================================================== FRONT BOARD (OpenKNX-Controllerfront, 6 TE)
CH_PITCH = 76.0 / 12
LED_X = [13.5 + CH_PITCH / 2 + CH_PITCH * i for i in range(12)]
X_DEV = 95.25          # Gerätespalte (NETZ / HAND)
Y_LED, Y_BTN = 20.0, 27.0


def front_board():
    """Controllerfront 6 TE nach common/controllerfront (Designrichtlinie 4. Fassung)."""
    F = Board('HZA12_Front', 101.0, 43.0)
    # ---- KNX + Versorgung (nur Bus)
    F.add('J3', 'NANOBCU', {'1': 'KNX_P', '2': 'GND', '3': 'KNX_SAVE', '4': 'BCU_RX', '5': 'BCU_TX', '7': '+5V'},
          'NanoBCU V2 (VCC2 5V)', (38.5, 39.0, 90, 'B'), 'KNX')
    F.add('J1', 'HDR2x7', {'1': 'KNX_P', '2': 'GND', '3': 'GND', '4': 'GND', '5': '+5V', '6': '+3V3',
                           '7': 'SPI_SCK', '8': 'SPI_MOSI', '9': 'SPI_MISO', '10': 'CS_ADC', '11': 'LATCH', '12': 'IRQ',
                           '13': 'OW_IO', '14': 'BASE_ID'}, 'X1 zur Basis', (72.0, 39.4, 90, 'B'), 'X1')
    F.add('R11', 'R0402', {'1': 'KNX_TX', '2': 'BCU_RX'}, '1k', (32.0, 33.6, 0, 'F'), 'KNX')
    F.add('R12', 'R0402', {'1': 'BCU_TX', '2': 'KNX_RX'}, '1k', (32.0, 35.0, 0, 'F'), 'KNX')
    F.add('R13', 'R0402', {'1': 'KNX_P', '2': 'VBUS_DIV'}, '100k', (36.0, 33.6, 0, 'F'), 'KNX')
    F.add('R14', 'R0402', {'1': 'VBUS_DIV', '2': 'GND'}, '10k', (36.0, 35.0, 0, 'F'), 'KNX')
    F.add('R15', 'R0402', {'1': '+5V', '2': 'V5_DIV'}, '10k', (39.6, 33.6, 0, 'F'), 'KNX')
    F.add('R16', 'R0402', {'1': 'V5_DIV', '2': 'GND'}, '10k', (39.6, 35.0, 0, 'F'), 'KNX')
    F.add('R17', 'R0402', {'1': '+3V3', '2': 'BASE_ID'}, '10k', (43.2, 33.6, 0, 'F'), 'X1')
    F.add('R18', 'R0402', {'1': '+3V3', '2': 'IRQ'}, '10k', (43.2, 35.0, 0, 'F'), 'X1')
    F.add('C10', 'C0805', {'1': '+5V', '2': 'GND'}, '10uF', (47.0, 34.3, 90, 'F'), 'Versorgung')
    F.add('U4', 'ME6211', {'1': '+5V', '3': '+5V', '5': '+3V3', '2': 'GND'}, 'ME6211C33', (51.0, 34.3, 0, 'F'), 'Versorgung')
    F.add('C11', 'C0805', {'1': '+3V3', '2': 'GND'}, '10uF', (55.0, 34.3, 90, 'F'), 'Versorgung')
    # ---- RP2040 (einziger Controller)
    GP = {0: 'KNX_TX', 1: 'KNX_RX', 2: 'KNX_SAVE', 4: 'SPI_MISO', 5: 'CS_ADC', 6: 'SPI_SCK', 7: 'SPI_MOSI',
          8: 'LED_DATA', 9: 'PROG_LED', 10: 'PROG_BTN', 11: 'IN_CLK', 12: 'IN_LOAD', 13: 'IN_DATA', 14: 'IRQ',
          15: 'LATCH', 16: 'I2C_SDA', 17: 'I2C_SCL', 26: 'VBUS_DIV', 27: 'V5_DIV', 28: 'BASE_ID'}
    rp = {'57': 'GND', '19': 'GND', '20': 'XIN', '21': 'XOUT', '26': 'RUN', '46': 'USB_DM', '47': 'USB_DP',
          '51': 'QSPI_SD3', '52': 'QSPI_SCLK', '53': 'QSPI_SD0', '54': 'QSPI_SD2', '55': 'QSPI_SD1', '56': 'QSPI_SS',
          '44': '+3V3', '45': '1V1', '23': '1V1', '50': '1V1', '48': '+3V3', '43': '+3V3'}
    for p in ('1', '10', '22', '33', '42', '49'):
        rp[p] = '+3V3'
    for g, n in GP.items():
        rp[str(RP_GPIO_PIN[g])] = n
    F.add('U1', 'RP2040', rp, 'RP2040', (27.0, 8.0, 0, 'F'), 'MCU')
    F.add('U2', 'W25Q128', {'1': 'QSPI_SS', '6': 'QSPI_SCLK', '5': 'QSPI_SD0', '2': 'QSPI_SD1', '3': 'QSPI_SD2',
                            '7': 'QSPI_SD3', '8': '+3V3', '4': 'GND'}, 'W25Q128JVSIQ', (16.0, 5.6, 0, 'F'), 'MCU')
    F.add('Y1', 'XTAL12', {'1': 'XIN', '3': 'XOUT', '2': 'GND', '4': 'GND'}, '12MHz', (24.0, 14.4, 0, 'F'), 'MCU')
    F.add('C40', 'C0402', {'1': 'XIN', '2': 'GND'}, '15pF', (21.0, 14.4, 90, 'F'), 'MCU', lcsc='C1548')
    F.add('C41', 'C0402', {'1': 'XOUT', '2': 'GND'}, '15pF', (27.0, 14.4, 90, 'F'), 'MCU', lcsc='C1548')
    for k, (x, y) in enumerate([(21.6, 6.0), (21.6, 8.0), (21.6, 10.0), (32.4, 9.0), (32.4, 11.0), (29.6, 12.8),
                                (23.0, 2.6), (25.4, 2.6), (12.0, 9.6)]):
        side = 'B' if k in (0, 1, 2, 6, 7) else 'F'   # links und oben auf der Unterseite: Platz für GPIO0–11 und QSPI
        F.add(f'C{42+k}', 'C0402', {'1': '+3V3' if k != 4 else '1V1', '2': 'GND'}, '100nF', (x, y, 0, side), 'MCU')
    F.add('C51', 'C0603', {'1': '+3V3', '2': 'GND'}, '1uF', (31.0, 2.6, 0, 'F'), 'MCU', lcsc='C15849')
    F.add('C52', 'C0603', {'1': '1V1', '2': 'GND'}, '1uF', (33.6, 5.0, 90, 'F'), 'MCU', lcsc='C15849')
    F.add('R20', 'R0402', {'1': '+3V3', '2': 'RUN'}, '10k', (32.4, 13.0, 0, 'F'), 'MCU')
    F.add('R21', 'R0402', {'1': 'QSPI_SS', '2': 'BOOT_N'}, '1k', (12.0, 2.0, 0, 'F'), 'MCU')
    # ---- Servicefeld links: PROG-LED, PROG, USB-C, BOOT, RESET
    F.add('D4', 'LED_R', {'2': 'PROG_A', '1': 'GND'}, 'PROG', (6.75, Y_LED, 90, 'F'), 'Servicefeld')
    F.add('R22', 'R0402', {'1': 'PROG_LED', '2': 'PROG_A'}, '1k', (9.4, Y_LED - 2.6, 0, 'F'), 'Servicefeld')
    F.add('SW14', 'SW', {'1': 'PROG_BTN', '2': 'GND'}, 'PROG', (6.75, Y_BTN, 0, 'F'), 'Servicefeld')
    F.add('R23', 'R0402', {'1': '+3V3', '2': 'PROG_BTN'}, '10k', (11.6, Y_BTN + 2.6, 0, 'F'), 'Servicefeld')
    F.add('J2', 'USBCV', {'A4': 'VBUS', 'B9': 'VBUS', 'A9': 'VBUS', 'B4': 'VBUS', 'A6': 'USB_DP_C', 'B6': 'USB_DP_C',
                          'A7': 'USB_DM_C', 'B7': 'USB_DM_C', 'A5': 'CC1', 'B5': 'CC2', 'A1': 'GND', 'B1': 'GND',
                          'A12': 'GND', 'B12': 'GND', 'S1': 'GND'}, 'USB-C', (6.75, 33.2, 0, 'F'), 'Servicefeld')
    F.add('SW15', 'SW', {'1': 'BOOT_N', '2': 'GND'}, 'BOOT', (3.6, 39.6, 0, 'F'), 'Servicefeld')
    F.add('SW16', 'SW', {'1': 'RUN', '2': 'GND'}, 'RESET', (10.0, 39.6, 0, 'F'), 'Servicefeld')
    F.add('U3', 'USBLC6', {'1': 'USB_DP_C', '6': 'USB_DP_C', '3': 'USB_DM_C', '4': 'USB_DM_C', '5': 'VBUS', '2': 'GND'},
          'USBLC6-2SC6', (15.4, 33.4, 0, 'F'), 'USB')
    F.add('R24', 'R0402', {'1': 'USB_DP_C', '2': 'USB_DP'}, '27R', (18.4, 32.6, 0, 'F'), 'USB', lcsc='C25100')
    F.add('R25', 'R0402', {'1': 'USB_DM_C', '2': 'USB_DM'}, '27R', (18.4, 34.2, 0, 'F'), 'USB', lcsc='C25100')
    F.add('R26', 'R0402', {'1': 'CC1', '2': 'GND'}, '5.1k', (12.0, 36.4, 0, 'F'), 'USB', lcsc='C25905')
    F.add('R27', 'R0402', {'1': 'CC2', '2': 'GND'}, '5.1k', (15.4, 36.4, 0, 'F'), 'USB', lcsc='C25905')
    F.add('D3', 'B5819W', {'2': 'VBUS', '1': '+5V'}, 'B5819W', (22.0, 36.6, 0, 'F'), 'USB')
    # ---- RGB-Kette: NETZ, HAND, Kanal 1..12
    F.add('U9', 'AHCT125', {'1': 'GND', '2': 'LED_DATA', '3': 'GND', '4': 'WS_5V', '5': '+5V'}, '74AHCT1G125',
          (89.0, 12.0, 0, 'F'), 'Anzeige')
    F.add('R3', 'R0402', {'1': 'WS_5V', '2': 'WS0'}, '33R', (91.6, 12.0, 90, 'F'), 'Anzeige')
    F.add('C3', 'C0603', {'1': '+5V', '2': 'GND'}, '100nF', (86.0, 12.0, 90, 'F'), 'Anzeige')
    chain = [('D31', X_DEV, 13.0, 'NETZ'), ('D32', X_DEV, Y_LED, 'HAND')] + \
            [(f'D{10+k}', x, Y_LED, f'K{k}') for k, x in enumerate(LED_X, 1)]
    prev = 'WS0'
    for n, (ref, x, y, lab) in enumerate(chain):
        nxt = f'WS{n+1}' if n < len(chain) - 1 else 'WS_END'
        F.add(ref, 'WS2812', {'3': prev, '1': nxt, '4': '+5V', '2': 'GND'}, f'WS2812B-2020 {lab}', (x, y, 0, 'F'), 'Anzeige')
        F.add(f'C{20+n}', 'C0402', {'1': '+5V', '2': 'GND'}, '100nF', (x, y - 2.2, 0, 'F'), 'Anzeige')
        prev = nxt
    # ---- Taster: HAND + 12 Kanäle -> 2x 74HC165
    ins = ['HAND_BTN'] + [f'BTN{k}' for k in range(1, 13)] + ['+3V3', '+3V3', '+3V3']
    F.add('SW13', 'SW', {'1': 'HAND_BTN', '2': 'GND'}, 'HAND', (X_DEV, Y_BTN, 0, 'F'), 'Taster')
    for k, x in enumerate(LED_X, 1):
        F.add(f'SW{k}', 'SW', {'1': f'BTN{k}', '2': 'GND'}, f'K{k}', (x, Y_BTN, 0, 'F'), 'Taster')
    order = ['11', '12', '13', '14', '3', '4', '5', '6']
    fa = {'1': 'IN_LOAD', '2': 'IN_CLK', '15': 'GND', '10': 'IN_CHAIN', '9': 'IN_DATA', '16': '+3V3', '8': 'GND'}
    fb = {'1': 'IN_LOAD', '2': 'IN_CLK', '15': 'GND', '10': 'GND', '9': 'IN_CHAIN', '16': '+3V3', '8': 'GND'}
    for i, p in enumerate(order):
        fa[p] = ins[i]
        fb[p] = ins[8 + i]
    F.add('U7', '74HC165', fa, '74HC165D', (50.0, 7.0, 90, 'F'), 'Taster')
    F.add('U8', '74HC165', fb, '74HC165D', (70.0, 7.0, 90, 'F'), 'Taster')
    F.add('C18', 'C0603', {'1': '+3V3', '2': 'GND'}, '100nF', (50.0, 2.0, 0, 'F'), 'Taster')
    F.add('C19', 'C0603', {'1': '+3V3', '2': 'GND'}, '100nF', (70.0, 2.0, 0, 'F'), 'Taster')
    pulls = ['HAND_BTN'] + [f'BTN{k}' for k in range(1, 13)] + ['PROG_BTN_X', 'X1', 'X2']
    for a in range(4):
        nets = {}
        for j in range(4):
            nets[str(j + 1)] = '+3V3'
            nm = pulls[4 * a + j]
            nets[str(8 - j)] = nm if not nm.startswith(('PROG_BTN_X', 'X')) else '+3V3'
        F.add(f'RN{a+1}', 'RN4', nets, '10k', [(40.0, 8.0), (60.0, 8.0), (78.0, 8.0), (82.0, 8.0)][a] + (90, 'F'), 'Taster',
              lcsc='C29718')
    # ---- 1-Wire-Master (Sensorklemme auf der Basis)
    F.add('U10', 'DS2484', {'1': '+3V3', '2': 'I2C_SDA', '3': 'I2C_SCL', '6': '+3V3', '5': 'OW_IO', '4': 'GND'}, 'DS2484',
          (40.0, 14.6, 0, 'F'), '1-Wire')
    F.add('R60', 'R0402', {'1': '+3V3', '2': 'I2C_SDA'}, '4.7k', (43.4, 13.8, 0, 'F'), '1-Wire')
    F.add('R61', 'R0402', {'1': '+3V3', '2': 'I2C_SCL'}, '4.7k', (43.4, 15.2, 0, 'F'), '1-Wire')
    F.add('C60', 'C0402', {'1': '+3V3', '2': 'GND'}, '100nF', (37.0, 14.6, 90, 'F'), '1-Wire')
    F.add('H1', 'MH', {}, 'M2.5', (97.5, 38.0, 0, 'F'), 'Mechanik')
    F.add('H2', 'MH', {}, 'M2.5', (90.5, 38.0, 0, 'F'), 'Mechanik')
    for n in F.nets():
        F.netclass[n] = 'Default'
    return F


if __name__ == '__main__':
    for b in (base_board(), front_board()):
        print(b.name, len(b.comps), 'parts', len(b.nets()), 'nets')
