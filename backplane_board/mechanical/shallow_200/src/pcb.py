"""Run with KiCad 10 Python. Board origin = upper left of the PCB, viewed from the cards."""
from pathlib import Path
import math,sys,csv
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dimensions import *
import pcbnew as k
import os
libs=Path(os.environ.get('KICAD10_FOOTPRINT_DIR',r'C:\Program Files\KiCad\10.0\share\kicad\footprints'))
b=k.BOARD()
mm=k.FromMM
def vec(x,y): return k.VECTOR2I(mm(x),mm(y))
def xy(x,z):return (round(x-X0,5),round(Z0+H-z,5))
def line(a,c,layer):
    s=k.PCB_SHAPE();s.SetShape(k.SHAPE_T_SEGMENT);s.SetStart(vec(*a));s.SetEnd(vec(*c));s.SetWidth(mm(.05));s.SetLayer(layer);b.Add(s)
def put(lib,name,ref,value,at,angle=0,rear=False):
    fp=k.FootprintLoad(str((ROOT/'library' if lib=='BP_Land' else libs)/(lib+'.pretty')),name)
    assert fp is not None,name
    fp.SetFPIDAsString(lib+':'+name);fp.SetReference(ref);fp.SetValue(value);b.Add(fp)
    if rear:fp.SetLayerAndFlip(k.B_Cu)
    fp.SetOrientationDegrees(angle);fp.SetPosition(vec(*at));fp.SetLocked(True)
    fp.Value().SetVisible(False);fp.Reference().SetVisible(False)
    return fp
def txt(msg,x,z,size=1.45,rear=False):
    t=k.PCB_TEXT(b);t.SetText(msg);t.SetLayer(k.B_SilkS if rear else k.F_SilkS)
    t.SetMirrored(rear);t.SetTextSize(vec(size,size));t.SetTextThickness(mm(.2));t.SetPosition(vec(*xy(x,z)));b.Add(t)
outline=[(2,0),(W-2,0),(W,2),(W,H-2),(W-2,H),(2,H),(0,H-2),(0,2)]
for a,c in zip(outline,outline[1:]+outline[:1]):line(a,c,k.Edge_Cuts)
b.GetDesignSettings().SetBoardThickness(mm(T))
# Mechanically controlled placement; complete A/B electrical netlist is a separate revision.
pinlist=[]
for i,(s,x,z,master) in enumerate(SOCKETS,start=2):
    px,py=xy(x,z)
    if master:
        f=put('BP_Land','HARBUS64_02021602804','J'+str(i),'02021602804',(px,py-39.37),90)
    else:
        f=put('Connector_DIN','DIN41612_C2_3x16_Female_Vertical_THT','J'+str(i),'09232486825',(px-2.54,py-19.05))
    f.SetLibDescription(s+' backplane receptacle');txt(s,x,z+(-49 if master and z>130 else 49 if master else 30),1.1)
    centerpads=[p for p in f.Pads() if p.GetNumber().lower().startswith('b')]
    u=sum(k.ToMM(p.GetPosition().x) for p in centerpads)/len(centerpads)
    v=sum(k.ToMM(p.GetPosition().y) for p in centerpads)/len(centerpads)
    assert abs(u-px)<.001 and abs(v-py)<.001,(s,u,v,px,py)
    pinlist.append([f.GetReference(),s,f.GetValue(),round(x,3),round(z,3),px,py])
fp=put('TerminalBlock_Phoenix','TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal','J1','1711725',xy(J1X,J1Z),0,True)
# Face the wire-entry edge down and set pad 2 to the left in the front-view drawing.
p2=fp.FindPadByNumber('2')
if k.ToMM(p2.GetPosition().x)>xy(J1X,J1Z)[0]:fp.SetOrientationDegrees(180)
assert (p2.GetPosition()-vec(*xy(J1X-5.08,J1Z))).EuclideanNorm()<10
for num,netname in [('1','+12V_IN'),('2','0V_IN')]:
    n=k.NETINFO_ITEM(b,netname);b.Add(n);fp.FindPadByNumber(num).SetNet(n)
txt('J1   12 V DC',J1X-2.54,J1Z+11,1.55,True)
txt('+12',J1X+1,J1Z-10,1.2,True);txt('0V',J1X-7,J1Z-10,1.2,True)
for i,(x,z) in enumerate(FIX):
    px,py=xy(x,z)
    f=put('MountingHole','MountingHole_3.2mm_M3','H'+str(i+1),'M3 spacer',(px,py))
    rule=k.ZONE(b);rule.SetIsRuleArea(True);rule.SetLayerSet(k.LSET.AllCuMask(b.GetCopperLayerCount()));rule.SetZoneName(f.GetReference()+' fastener')
    for fn in [rule.SetDoNotAllowTracks,rule.SetDoNotAllowVias,rule.SetDoNotAllowPads,rule.SetDoNotAllowZoneFills]:fn(True)
    rule.SetDoNotAllowFootprints(False);o=rule.Outline();o.NewOutline()
    for j in range(48):
        a=2*math.pi*j/48;o.Append(mm(px+3.7*math.cos(a)),mm(py+3.7*math.sin(a)))
    o.NewHole()
    for j in range(48):
        a=-2*math.pi*j/48;o.Append(mm(px+1.7*math.cos(a)),mm(py+1.7*math.sin(a)),0,0)
    b.Add(rule)
txt('PSCONT  /  A + B',42.,212.,2.6);txt('MECHANICAL PLACEMENT',44.,205.,1.5)
k.SaveBoard(str(ROOT/'backplane_shallow_200.kicad_pcb'),b)
with (ROOT/'socket_centers.csv').open('w',encoding='utf-8-sig',newline='') as out:
    c=csv.writer(out);c.writerow(['ref','slot','MPN','rack_x_b_row_mm','rack_z_mid_mm','kicad_x_mm','kicad_y_mm']);c.writerows(pinlist)
with (ROOT/'pcb_mounts.csv').open('w',encoding='utf-8-sig',newline='') as out:
    c=csv.writer(out);c.writerow(['ref','rack_x_mm','rack_z_mm','kicad_x_mm','kicad_y_mm','hole_mm','copper_keepout_radius_mm'])
    for i,(x,z) in enumerate(FIX):c.writerow(['H'+str(i+1),x,z,*xy(x,z),3.2,3.7])
