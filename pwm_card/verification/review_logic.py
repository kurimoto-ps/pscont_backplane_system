"""Run after check.py from pwm_card. Static Boolean model; does not simulate timing."""
import csv
from itertools import product
from pathlib import Path
import re
from collections import defaultdict
import xml.etree.ElementTree as ET

D=Path('verification')
nets=defaultdict(dict)
with (D/'pins.csv').open(encoding='utf-8-sig') as f:
    for r,p,n in list(csv.reader(f))[1:]:
        nets[r][int(p) if p.isdigit() else p]=n
def expect(ref, mapping):
    for k,v in mapping.items():
        assert nets[ref][k]==v,(ref,k,v,nets[ref][k])
def seq(ref, names):
    table=dict(enumerate(names.split(),1))
    assert nets[ref]==table,(ref,nets[ref],table)

seq('J2','NC NC 3V3 SWDIO GND SWCLK GND SWO NC NC NC NRST VCP_RX VCP_TX')
expect('U3',{76:'SWDIO',77:'SWCLK',90:'SWO',14:'NRST',79:'VCP_TX',80:'VCP_RX',95:'Net-(U3A-BOOT0)'})
seq('J3','REAL 3V3 TEST')
seq('J5','RX_AUX GND SYNC RUN GND')
for i,base in enumerate(['HP1','HP2','HP3','HP4','HP5','HP6','H_SYNC','H_RUN',
                         'HA1','HA2','HA3','HA4','HA5','HA6','H_READY','H_AUX']):
    p=(i//4)*10+(i%4)*2+1
    expect('J4',{p:base+'_P',p+1:base+'_N',10*(i//4)+9:'GND',10*(i//4)+10:'GND'})
seq('U6','3V3 MISO SLOT_OK_N 3V3 GND GND GND GND NC NC NC NC B_OK_N B_OK_P B_MISO_P B_MISO_N')
for ref in ['U4','U5','U48','U50']:
    expect(ref,{9:'GND',12:'GND',13:'3V3',16:'3V3'})
for ref in ['U47','U49']:
    expect(ref,{1:'3V3',4:'3V3',5:'GND',8:'GND'})
for i in range(6):
    dr=28+2*i
    tx='U'+str(dr+1)
    rx='U'+str(40+i)
    a='ANODE'+str(i+1)
    light='LIGHT'+str(i+1)
    vo='VO'+str(i+1)
    assert nets[tx]=={1:a,2:'GND',3:'GND',4:'GND',5:'NC',8:'NC'}
    assert nets[rx]=={1:vo,2:'GND',3:'5V',4:vo,5:'NC',8:'NC'}
    pull=f'Net-(U{dr}-1A)'
    seq('U'+str(dr),f'{pull} {light} {a} GND {a} {pull} {light} 5V')
    seq('R'+str(33+5*i),'5V '+pull)
    for j in range(34,38):
        seq('R'+str(j+5*i),'5V '+a)
    seq('C'+str(57+i),'5V GND')
    expect('U48' if i<4 else 'U50',{[15,14,11,10][i%4]:'RXS'+str(i+1)})
    expect('U47' if i<4 else 'U49',{[2,3,6,7][i%4]:'PWM_N'+str(i+1)})
expect('U49',{6:'SYNC',7:'RUN'})
expect('U50',{11:'RX_RDY_N',10:'RX_AUX'})
seq('U21','GND HEART MCU_OK GND WD_OK Net-(U21-CEXT) Net-(U21-RC) 3V3')
seq('U20','ARM_CLK 3V3 NC GND ARMED ARM_EN 3V3 3V3')
for i in range(6):
    seq('U'+str(i+11),f'CLR_CLK 3V3 FLT{i+1} GND OK{i+1} GOOD{i+1} 3V3 3V3')
seq('U1','Net-(U1-VIN) GND 3V3')
seq('U2','Net-(U1-VIN) GND 5V')
assert set(nets['F1'].values())=={'VIN12','Net-(U1-VIN)'}
for i in range(1,70):
    if i in (7,38):continue
    rail='Net-(U1-VIN)' if i<=2 else '5V' if i in (5,6,42,43) or 45<=i<=62 else '3V3'
    seq('C'+str(i),rail+' GND')
seq('C7','NRST GND')
seq('C38','Net-(U21-RC) Net-(U21-CEXT)')
for i,n in enumerate('PWM1 PWM2 PWM3 PWM4 PWM5 PWM6 CLR_CLK ARM_CLK MCU_OK HEART'.split(),6):
    seq('R'+str(i),n+' GND')
print('PASS: rails, C1..69, J2/3/4/5, LVDS enables, 6 TX/RX stages, latch D/PRE and inhibit nets')

# Evaluate gates using actual pin-to-net names. NC outputs do not drive another net.
def put(n,name,val):
    if name!='NC':
        assert name not in n,name
        n[name]=val
def inv(n,u):
    t=nets['U'+str(u)]
    for a,y in [(1,2),(3,4),(5,6),(9,8),(11,10),(13,12)]:
        if t[y]!='NC':put(n,t[y],not n[t[a]])
def mux(n,u,groups):
    t=nets['U'+str(u)]
    for a,b,y in groups:
        put(n,t[y],not n[t[15]] and n[t[b if n[t[1]] else a]])
def gates(n,u,groups=range(4)):
    t=nets['U'+str(u)]
    for i in groups:
        a,b,y=[(1,2,3),(4,5,6),(9,10,8),(12,13,11)][i]
        put(n,t[y],n[t[a]] and n[t[b]])
def bits(n,prefix,values):
    n.update({prefix+str(i+1):v for i,v in enumerate(values)})
def read(n,prefix):
    return tuple(n[prefix+str(i)] for i in range(1,7))
count=0
for state in product([False,True],repeat=16):
    real,test,ready,mcu=state[:4]
    n=dict(REAL=real,TEST=test,RX_RDY_N=not ready,MCU_OK=mcu,PERMIT_N=True,LOCAL_OK=False,GND=False)
    bits(n,'VO',state[4:10]);bits(n,'RXS',state[10:])
    for u in [7,8,46]:inv(n,u)
    gates(n,17,[0,1,2])
    group=[(2,3,4),(5,6,7),(11,10,9),(14,13,12)]
    mux(n,9,group);mux(n,10,group[:3])
    gates(n,17,[3])
    assert n['READY']==(mcu and (real!=test) and (real or ready))
    assert read(n,'GOOD')==tuple(not a for a in (state[10:] if test else state[4:10]))
    count+=1
print('PASS: feedback and mode selection',count,'states')
count=0
seq('U53','Net-(U53-SENSE) GND 3V3 3V3 Net-(U53-CT) P5_OK')
seq('U54','P5_OK WD_OK GND WD_PWR 3V3')
seq('C88','Net-(U53-CT) GND')
seq('C89','3V3 GND')
seq('C90','3V3 GND')
seq('R79','5V Net-(U53-SENSE)')
seq('R80','GND Net-(U53-SENSE)')
seq('R81','P5_OK 3V3')
def power_gate(n):
    t=nets['U54']
    put(n,t[4],n[t[1]] and n[t[2]])
for state in product([False,True],repeat=14):
    ready,wd,permit,armed,real,ref_ok,lock_ok=state[:7]
    ok=state[7:13];power=state[13]
    n=dict(P5_OK=power,READY=ready,WD_OK=wd,REF_OK=ref_ok,LOCK_OK=lock_ok,PERMIT_N=not permit,ARMED=armed,REAL_VALID=real,
           RX_RDY_N=True,TEST=False,REAL=real,GND=False)
    bits(n,'OK',ok)
    power_gate(n);gates(n,22,[3,2]);gates(n,18);gates(n,19,[0,1,2]);inv(n,8);gates(n,19,[3]);gates(n,22,[0,1])
    local=power and ready and wd and ref_ok and lock_ok and all(ok)
    run=local and permit and armed
    assert n['SLOT_OK_N']==(not local) and n['ARM_EN']==(local and permit)
    assert n['RUN']==run and n['OPT_EN']==(run and real)
    for cmd in product([False,True],repeat=6):
        y=n.copy();bits(y,'PWM',cmd)
        for u in [23,24,25,26]:gates(y,u)
        inv(y,27)
        assert read(y,'LIGHT')==tuple(b and real and run for b in cmd)
        assert read(y,'PWM_N')==tuple(not (b and run) for b in cmd)
        count+=1
print('PASS: steady-state inhibits, SLOT_OK_N and output polarity',count,'states')
# Verify local patterns, including mounting holes that have no signal pin.
for key in ['FTSH_107_01_L_DV_K_A','HFBR_1522ETZ','HFBR_2522ETZ']:
    text=Path('PWM.pretty',key+'.kicad_mod').read_text()
    if key.startswith('FTSH'):
        rows=re.findall(r'\(pad "(\d+)" smd rect\(at ([-.\d]+) ([-.\d]+)\)\(size 0.74 2.79\)\(layers "F.Cu" "F.Paste" "F.Mask"\)',text)
        assert len(rows)==14
        for i,x,y in rows:
            assert abs(float(x)-((int(i)-1)//2-3)*1.27)<1e-6
            assert float(y)==(2.035 if int(i)%2 else -2.035)
        assert sorted(re.findall(r'np_thru_hole circle\(at ([-.\d]+) 0\)\(size 1.02 1.02\)\(drill 1.02\)',text))==['-3.175','3.175']
    else:
        rows=re.findall(r'\(pad "(\d+)" thru_hole \w+\(at ([-.\d]+) ([-.\d]+)\)\(size 1.8 1.8\)\(drill 1\)',text)
        assert {int(i):(float(x),float(y)) for i,x,y in rows}=={1:(0,0),2:(-2.54,0),3:(-5.08,0),4:(-7.62,0),5:(-7.62,7.7),8:(0,7.7)}
print('PASS: J2 14 pads and two pegs, HFBR horizontal pin pattern')
parts=ET.parse(D/'pwm6.xml').findall('components/comp')
actual={c.get('ref'):(c.findtext('fields/field[@name="MPN"]'),c.findtext('footprint')) for c in parts}
listed={}
for row in csv.DictReader(open('BOM.csv',encoding='utf-8-sig')):
    refs=row['参照番号'].split(', ')
    assert len(refs)==int(row['1枚']) and len(refs)*12==int(row['12枚'])
    for ref in refs:
        if ref=='J3 shunt':continue
        assert ref not in listed
        listed[ref]=(row['MPN'],row['フットプリント候補'])
assert actual==listed and len(listed)==255
print('PASS: schematic vs BOM MPN, footprint and quantity for 255 parts; J3 shunt separate')

with open('../backplane_board/slot_links.csv',encoding='utf-8-sig') as f:
    links=list(csv.DictReader(f))
signals=dict(zip('REFCLK SYNC SCLK CS_N MOSI MISO SLOT_OK_N RUN_PERMIT_N'.split(),
                 'B_REF B_SYNC B_SCK B_CS B_MOSI B_MISO B_OK B_PERMIT'.split()))
assert len(links)==96 and len({(r['slot'],r['signal']) for r in links})==96
assert {r['pwm_ref'] for r in links}=={'J'+str(i) for i in range(11,23)}
for r in links:
    base=signals[r['signal']]
    expect('J1',{r['pwm_p']:base+'_P',r['pwm_n']:base+'_N'})
    assert r['direction']==('PWM_TO_M' if base in ('B_OK','B_MISO') else 'M_TO_PWM')
    assert r['termination_ohms']=='100'
print('PASS: 96 pair assignments and directions vs one-master slot_links.csv')

# SI5342D-D-GM top view, Skyworks Rev 1.2 tables 9.1 and 9.2.
seq('U51','NC NC GND NC Net-(U51-XA) Net-(U51-XB) NC 3V3 3V3 NC NC GND CLK_SDA CLK_SCL GND GND NC 3V3 NC Net-(U51-OUT0) 1V8 NC NC NC NC 3V3 LOCK_OK NC 3V3 REF_OK NC 1V8 NC 3V3 NC NC GND 3V3 1V8 1V8 NC NC Net-(U51-IN0) Net-(U51-IN0b) GND')
seq('U52','1V8 NC GND 3V3 NC 3V3 GND')
seq('Y1','3V3 GND Net-(Y1-OUT) 3V3')
expect('U3',{12:'HSE12',65:'CLK_SCL',66:'CLK_SDA'})
seq('U22','ARMED ARM_EN RUN RUN REAL_VALID OPT_EN GND WD_SYNC WD_PWR Net-(U22-3B) Net-(U22-3B) REF_OK LOCK_OK 3V3')
expect('U19',{5:'WD_SYNC'})
for i,ns in enumerate(['REFCLK Net-(C70-~-Pad1)','Net-(Y1-OUT) Net-(C72-~-Pad1)','Net-(C72-~-Pad1) Net-(C73-~-Pad2)','CLK_SCL 3V3','CLK_SDA 3V3','Net-(U51-OUT0) HSE12','REF_OK GND','LOCK_OK GND'],71):
    seq(f'R{i}',ns)
for i,ns in enumerate(['Net-(C70-~-Pad1) Net-(U51-IN0)','GND Net-(U51-IN0b)','Net-(C72-~-Pad1) Net-(U51-XA)','GND Net-(C73-~-Pad2)','GND Net-(U51-XB)']+['3V3 GND']*7+['1V8 GND']*4+['GND 3V3','1V8 GND'],70):
    seq(f'C{i}',ns)
print('PASS: U51, U52, Y1, C70..87, R71..78, MCU clock, I2C and hardware inhibit')
def pattern(fp):
    s=Path('PWM.pretty',fp+'.kicad_mod').read_text()
    return [(n,*map(float,(pos+' '+dim).split())) for n,pos,dim in re.findall(r'\(pad "(\d*)" smd rect\(at ([^)]*)\)\(size ([^)]*)\)',s)]
q=pattern('Skyworks_QFN44')
for i in range(1,45):
    j=(i-1)%11
    x,y,w,h=[(-3.45,j*.5-2.5,.85,.3),(j*.5-2.5,3.45,.3,.85),(3.45,2.5-j*.5,.85,.3),(2.5-j*.5,-3.45,.3,.85)][(i-1)//11]
    assert q[i-1]==(str(i),x,y,w,h)
assert q[44:]==[('45',0,0,5.3,5.3)]+[('',x,y,1.25,1.25) for x in (-1.8,0,1.8) for y in (-1.8,0,1.8)]
assert pattern('ECS_3225MV')==[(str(i),x,y,1.4,1.2) for i,(x,y) in enumerate([(-1.1,.8),(1.1,.8),(1.1,-.8),(-1.1,-.8)],1)]
assert pattern('TI_DRV0006A')==[(str(i),x,y,.45,.3) for i,(x,y) in enumerate([(-.975,-.65),(-.975,0),(-.975,.65),(.975,.65),(.975,0),(.975,-.65)],1)]+[('7',0,0,1,1.6),('',0,-.45,1,.7),('',0,.45,1,.7)]
print('PASS: U51/U52/Y1 pad numbers, XY, dimensions and exposed-pad paste windows')

# Sequence model. The asynchronous clear dominates CLK. Assumes ideal supplies,
# a detected undervoltage, all other conditions good and no setup/hold violations.
for real in (False,True):
    armed=False
    last=False
    for power,clk,want in [(True,False,False),(True,True,True),(False,True,False),
                           (True,True,False),(True,False,False),(True,True,True)]:
        n=dict(P5_OK=power,WD_OK=True,READY=True,REF_OK=True,LOCK_OK=True,
               PERMIT_N=False,REAL_VALID=real,RX_RDY_N=True,TEST=not real,REAL=real,GND=False)
        bits(n,'OK',[True]*6)
        power_gate(n);gates(n,22,[3,2]);gates(n,18);gates(n,19,[0,1,2]);inv(n,8);gates(n,19,[3])
        if not n[nets['U20'][6]]:armed=False
        elif clk and not last:armed=True
        last=clk
        n['ARMED']=armed
        gates(n,22,[0,1])
        assert n['RUN']==want and n['OPT_EN']==(want and real) and n['SLOT_OK_N']!=power
print('PASS: detected 5 V loss clears U20; no restart with ARM_CLK held high, both modes')
for part,pads in {
    'TI_DSE0006A':[(-.55,-.5,.8,.25),(-.6,0,.7,.25),(-.6,.5,.7,.25),(.6,.5,.7,.25),(.6,0,.7,.25),(.6,-.5,.7,.25)],
    'TI_DBV0005A':[(-1.3,-.95,1.1,.6),(-1.3,0,1.1,.6),(-1.3,.95,1.1,.6),(1.3,.95,1.1,.6),(1.3,-.95,1.1,.6)]
}.items():
    source=Path('PWM.pretty',part+'.kicad_mod').read_text()
    lines=[l for l in source.splitlines() if l.startswith('(pad ')]
    assert len(lines)==len(pads)
    for i,(line,xywh) in enumerate(zip(lines,pads),1):
        assert line.startswith(f'(pad "{i}" smd roundrect')
        assert '(layers "F.Cu" "F.Paste" "F.Mask")' in line
        assert '(solder_mask_margin 0.05)' in line
        assert tuple(map(float,re.findall(r'[-.0-9]+',line.split('(at ')[1].split('(layers')[0])))==xywh
print('PASS U53/U54 pad numbering, XY, dimensions, paste and mask')
for sense in (1.15,1.157):
    d=.001+25e-6*45
    thresholds=[sense*(1+.01*k)*(1+47*(1+d*k)/(14.7*(1-d*k)))+.0047*(1+d*k)*k for k in (-1,0,1)]
    assert min(thresholds)>4.75 and max(thresholds)<4.93
    print('5V estimated Vmin, nominal, Vmax at resistor temperatures 0..70 C:',*[round(x,5) for x in thresholds])
