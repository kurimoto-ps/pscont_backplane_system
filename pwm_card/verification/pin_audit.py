"""From pwm_card: python3 verification/pin_audit.py [st.xml gpio.xml ze.dtsi]
Optional upstream files in sources_rev07.csv order. Pins from DS12288 + ST XML.
Aliases are schematic spellings. Keep the expected pin maps under version control.
"""
import csv, hashlib, re, sys, xml.etree.ElementTree as ET
from pathlib import Path
v=Path('verification')
def read(f):
    with f.open(encoding='utf-8-sig') as stream:
        return list(csv.reader(stream))[1:]
x=ET.parse(v/'pwm6.xml')
nets={(r,int(p)):n for r,p,n in read(v/'pins.csv') if r.startswith(('U','Y','TP'))}
devices={c.get('ref'):c.find('libsource').get('part') for c in x.findall('components/comp') if c.get('ref')[0] in 'UY'}
expected={
'TPS389001DSER':'SENSE GND MR_N VDD CT RESET_N',
'SN74LVC1G08DBVR':'A B GND Y VCC',
'TSR_1_2433':'VIN GND VOUT',
'TSR_2_2450':'VIN GND VOUT',
'74LVC08APW_118':'1A 1B 1Y 2A 2B 2Y GND 3Y 3A 3B 4Y 4A 4B VCC',
'SN74AHCT08PWR':'1A 1B 1Y 2A 2B 2Y GND 3Y 3A 3B 4Y 4A 4B VCC',
'74LVC14APW_118':'1A 1Y 2A 2Y 3A 3Y GND 4Y 4A 5Y 5A 6Y 6A VCC',
'DS90LV047ATMTC_NOPB':'EN D1 D2 VCC GND D3 D4 EN_N D- D+ C+ C- B- B+ A+ A-',
'DS90LV048ATMTC_NOPB':'A- A+ B+ B- C- C+ D+ D- EN_N Y4 Y3 GND VCC Y2 Y1 EN',
'SN74LVC157APWR':'SEL 1A 1B 1Y 2A 2B 2Y GND 3Y 3B 3A 4Y 4B 4A EN_N VCC',
'SN74LVC1G74DCUT':'CLK D Q_N GND Q CLR_N PRE_N VCC',
'SN74LVC1G123DCTT':'A B CLR_N GND Q CEXT RC VCC',
'SN75451BDR':'1A 1B 1Y GND 2Y 2A 2B VCC',
'HFBR_1522ETZ':'A K GND GND TAB - - TAB',
'HFBR_2522ETZ':'VO GND VCC RL TAB - - TAB',
'SI5342D_D_GM':('IN1 IN1b IN_SEL0 X1 XA XB X2 VDDA VDDA IN2 IN2b OEb SDA SCLK A1 A0 RSTb '
                'VDDO0 OUT0b OUT0 VDD NC VDDO1 OUT1b OUT1 VDDS LOLb LOS_XAXBb VDDS LOS0b LOS1b '
                'VDD INTRb VDDS LOS2b LOS3b IN_SEL1 I2C_SEL VDD VDD IN3 IN3b IN0 IN0b EP_/_GND'),
'TLV75718PDRVR':'OUT NC GND EN NC IN EP',
'ECS_3225MV_480_CN_TR':'OE GND OUT VDD'}
mcu=read(v/'u3.csv')
assert len(mcu)==100 and [int(r[0]) for r in mcu]==list(range(1,101))
expected['STM32G474VBT6']=' '.join({'14':'NRST','95':'BOOT0'}.get(n,port.split('-')[0]) for n,port,*_ in mcu)
assert set(devices.values())==set(expected)
rows=[]
for ref in sorted(devices,key=lambda r:(r[0],int(r[1:]))):
    name=devices[ref]
    pins=x.findall(f'libparts/libpart[@part="{name}"]/pins/pin')
    actual={int(p.get('num')):p.get('name') for p in pins}
    spec={i:a for i,a in enumerate(expected[name].split(),1) if a!='-'}
    assert len(pins)==len(spec) and actual==spec,(ref,actual,spec)
    for i in spec:
        rows.append([ref,name,str(i),spec[i],nets[ref,i]])
assert rows==read(v/'ic_pins.csv'), 'Pin or circuit changed. Review against reference before updating snapshot.'
print('PASS',len(devices),'U/Y devices,',len(rows),'pins including NC and exposed pads')
for i in range(6):
    for j,net in enumerate([f'ANODE{i+1}',f'VO{i+1}','GND']):
        assert nets[f'TP{3*i+j+1}',1]==net
        assert nets[f'U{(29+i*2) if not j else (40+i)}',max(1,j)]==net
print('PASS TP1..18 vs actual TX.1 RX.1 RX.2')
used=set()
for n,port,net,signal,af in mcu:
    assert nets['U3',int(n)]==net
    if net not in ('NC','GND','3V3'):
        assert port not in used and signal
        used.add(port)
# Dedicated pins and GPIO signalling, independent of KiCad and the AF table.
control = {
    15:'FLT1',16:'FLT2',17:'FLT3',18:'FLT4',20:'FLT5',21:'FLT6',
    22:'CLR_CLK',25:'MCU_OK',30:'ARM_CLK',31:'HEART',32:'TEST',33:'REAL',
    34:'RUN',47:'RX_RDY_N',73:'PERMIT_N'}
for n,net in control.items():
    assert nets['U3',n]==net
    assert mcu[n-1][3]==('GPIO_Output' if n in (22,25,30,31) else 'GPIO_Input')
assert len(used)==36
assert len({int(mcu[n-1][1][2:]) for n in (34,26,73)})==3
for n in (15,16):
    assert mcu[n-1][1][2:]==mcu[n+4][1][2:]  # PC0/1, PA0/1 share EXTI
print('PASS GPIO control and EXTI2/4/12. Poll latched FLT inputs, EXTI0/1 shared.')
print('PASS U3 100 pads,',len(used),'distinct used signals')
if len(sys.argv)==1:
    print('Upstream XML/DTS not loaded. Pass 3 source paths to repeat AF verification.')
    sys.exit()
files=list(map(Path,sys.argv[1:]))
assert len(files)==3
for f,row in zip(files,read(v/'sources_rev07.csv')[:3]):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==row[2],f
st,gpio=[ET.parse(f) for f in files[:2]]
ze=files[2].read_text()
assert {'SPI1','I2C4','HRTIM1','UART4'} <= {p.get('InstanceName') for p in st.findall('{*}IP')}
count=0
for n,port,net,signal,af in mcu:
    pin=st.find(f'{{*}}Pin[@Position="{n}"]')
    assert pin.get('Name')==port
    if af or signal=='RCC_OSC_IN':
        assert pin.find(f'{{*}}Signal[@Name="{signal}"]') is not None,(n,signal)
    if af:
        val=gpio.find(f'{{*}}GPIO_Pin[@Name="{port}"]/{{*}}PinSignal[@Name="{signal}"]/{{*}}SpecificParameter[@Name="GPIO_AF"]/{{*}}PossibleValue')
        assert val.text.startswith('GPIO_'+af+'_'),(port,signal,val.text)
        if not signal.startswith('SYS_'):
            label=(signal+'_'+port).lower()
            assert re.search(label+r':\s*'+label+r"\s*\{\s*pinmux\s*=\s*<STM32_PINMUX\('"+port[1]+"', "+port[2:]+", "+af+r"\)>",ze),label
            count+=1
assert count==15
print('PASS ST LQFP100 positions, OSC_IN, 18 AF incl. SWD/SWO, 15 Zephyr pinctrl mappings')
