"""Run from pwm_card after re-exporting verification/pwm6.xml with KiCad 10."""
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter, defaultdict
import os,csv,re
xml=ET.parse('verification/pwm6.xml')
parts={a.get('ref'):a for a in xml.findall('components/comp')}
nodes=defaultdict(dict)
nets={}
for net in xml.findall('nets/net'):
    n=net.get('name').split('/')[-1]
    terms=[(a.get('ref'),a.get('pin')) for a in net.findall('node')]
    if n.startswith('unconnected-'):
        assert len(terms)==1
        n='NC'
    else:
        assert len(terms)>1,(n,terms)
        nets[n]=terms
    for r,p in terms:
        assert p not in nodes[r]
        nodes[r][p]=n
def check(ref, pin, net):
    assert nodes[ref][str(pin)]==net,(ref,pin,net,nodes[ref][str(pin)])
def refs(mpn):
    return [r for r,c in parts.items() if c.findtext('fields/field[@name="MPN"]')==mpn]
def num(r):return int(r[1:])
for r,c in parts.items():
    lib,n=c.findtext('footprint').split(':')
    fp=(Path('.') if lib=='PWM' else Path(os.environ['KICAD10_FOOTPRINT_DIR']))/(lib+'.pretty')/(n+'.kicad_mod')
    pads=set(re.findall(r'\(pad "([^"]+)"',fp.read_text()))
    assert pads==set(nodes[r]),(r,pads.symmetric_difference(nodes[r]))
for i,p in enumerate([69,70,71,72,51,52],1):
    check('U3',p,'PWM'+str(i))
    check('U3',[15,16,17,18,20,21][i-1],'FLT'+str(i))
for p,n in [(12,'REFCLK'),(93,'SYNC'),(26,'CS_N'),(27,'SCLK'),(28,'MISO'),(29,'MOSI')]:check('U3',p,n)
fixture=Path('../test_adapters/jparc_bench_adapter/verification/pin_connectivity.csv')
bench={a['Pin']:a for a in csv.DictReader(fixture.open(encoding='utf-8-sig')) if a['Reference']=='J2'}
assert len(bench)==len(nodes['J1'])==48
bp='B_REF B_SYNC B_SCK B_CS B_MOSI B_MISO B_OK B_PERMIT'.split()
with open('verification/J1_J2.csv','w',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['Card J1','Adapter J2','Fixture group','Card net','Card direction','Termination'])
    for p,a in bench.items():
        i=int(p[1:]);v=a['Rail_or_NC']
        n={'+12V':'VIN12','NC':'NC','GND':'GND'}.get(v)
        direction=term='-'
        if n is None:
            n=bp[i-1]+dict(a='_P',b='_N')[p[0]]
            direction='OUT' if i in [6,7] else 'IN'
            term='adapter' if direction=='OUT' else 'card'
        check('J1',p,n)
        w.writerow([p,p,a['Group'],n,direction,term])
termset=Counter(frozenset(nodes[r].values()) for r in refs('RC0603FR-07100RL'))
for mp,groups in [('DS90LV048ATMTC/NOPB',[(2,1,15),(3,4,14),(6,5,11),(7,8,10)]),('DS90LV047ATMTC/NOPB',[(15,16,2),(14,13,3),(11,12,6),(10,9,7)])]:
    for r in refs(mp):
        for p,n,y in groups:
            a=nodes[r][str(p)]
            if a=='NC':continue
            assert a.endswith('_P')
            b=a[:-1]+'N';check(r,n,b)
            assert termset[frozenset([a,b])]==int('048' in mp)
            if a[:-2] in bp:
                check(r,y,dict(zip(bp,'REFCLK SYNC SCLK CS_N MOSI MISO SLOT_OK_N PERMIT_N'.split()))[a[:-2]])
assert len(termset)==14
for i,r in enumerate(sorted(refs('SN74LVC1G74DCUT'),key=num)[:6],1):
    for p,n in [(1,'CLR_CLK'),(3,'FLT'+str(i)),(5,'OK'+str(i)),(6,'GOOD'+str(i))]:check(r,p,n)
for i,r in enumerate(sorted(refs('HFBR-1522ETZ'),key=num),1):
    check(r,1,'ANODE'+str(i));check(r,2,'GND')
for i,r in enumerate(sorted(refs('HFBR-2522ETZ'),key=num),1):
    for p,n in [(1,'VO'+str(i)),(2,'GND'),(3,'5V'),(4,'VO'+str(i))]:check(r,p,n)
with open('verification/pins.csv','w',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['Ref','Pin','Net'])
    for r,pp in nodes.items():
        for p,n in pp.items():w.writerow([r,p,n])
print(len(parts),'parts,',sum(map(len,nodes.values())),'pins incl. NC,',len(nets),'connected nets')
print('PASS: pad number sets, J1 vs fixture, PWM / SPI / REFCLK / SYNC, 14 LVDS terminations, fault latches, optical signal pins')

# DS12288 Rev 6 Fig 9 (top view), SCES586E Table 4-1 and SCES794G Fig 5-1.
expected={
'STM32G474VBT6':"""PE2 PE3 PE4 PE5 PE6 VBAT PC13 PC14 PC15 PF9 PF10 PF0 PF1 NRST PC0 PC1 PC2 PC3 PF2 PA0 PA1 PA2 VSS VDD PA3
PA4 PA5 PA6 PA7 PC4 PC5 PB0 PB1 PB2 VSSA VREF+ VDDA PE7 PE8 PE9 PE10 PE11 PE12 PE13 PE14 PE15 PB10 VSS VDD PB11
PB12 PB13 PB14 PB15 PD8 PD9 PD10 PD11 PD12 PD13 PD14 PD15 VSS VDD PC6 PC7 PC8 PC9 PA8 PA9 PA10 PA11 PA12 VSS VDD
PA13 PA14 PA15 PC10 PC11 PC12 PD0 PD1 PD2 PD3 PD4 PD5 PD6 PD7 PB3 PB4 PB5 PB6 PB7 BOOT0 PB9 PE0 PE1 VSS VDD""",
'SN74LVC1G123DCTT':'A B CLR_N GND Q CEXT RC VCC',
'SN74LVC1G74DCUT':'CLK D Q_N GND Q CLR_N PRE_N VCC'}
for m,seq in expected.items():
    pins=xml.findall(f'libparts/libpart[@part="{m}"]/pins/pin')
    assert {int(p.get('num')):p.get('name') for p in pins}==dict(enumerate(seq.split(),1))
for n in [6,24,36,37,49,64,75,100]:check('U3',n,'3V3')
for n in [23,35,48,63,74,99]:check('U3',n,'GND')
check('C68',1,'3V3');check('C68',2,'GND')
assert len(refs('SN74LVC1G74DCUT'))==7
for name,side,spacing,pitch,length,width in [
    ('ST_LQFP100',25,15.5,.5,1.2,.3),('TI_DCU0008A',4,3.1,.5,.85,.3),('TI_DCT0008A',4,3.8,.65,1.1,.4)]:
    txt=Path('PWM.pretty',name+'.kicad_mod').read_text()
    pads=re.findall(r'\(pad "(\d+)" smd rect\(at (.*?)\)\(size (.*?)\)\(layers "F.Cu" "F.Paste" "F.Mask"\)',txt)
    assert len(pads)==(100 if side==25 else 8)
    for i,(num,at,size) in enumerate(pads):
        assert int(num)==i+1
        edge,idx=divmod(i,side)
        if side==4:edge*=2
        x,y=map(float,at.split())
        for _ in range(edge):x,y=-y,x
        assert abs(x+spacing/2)<1e-6 and abs(y-(idx-(side-1)/2)*pitch)<1e-6
        assert tuple(map(float,size.split()))==((width,length) if edge%2 else (length,width))
print('PASS: three revised pinouts, U3 supplies, 116 local pad positions / sizes / layers')
