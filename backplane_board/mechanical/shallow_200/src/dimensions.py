"""Shallow 6U rack. X right viewed from front, Y towards rear, Z upwards, mm."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HP,HEIGHT = 5.08,266.70
W,H = 425.28,233.35
X0,Z0 = .72,16.675
BP_Y,T = 175.24,1.60
LO,HI = 10.425,256.275
BAR_X=(10.,71.,140.,213.36,286.,355.,416.72)
RIB_Y = BP_Y+T+6
RIB_D,RIB_W = 17.0,14.5
RIB_Z = (34.675,58.,85.,98.675,114.85,151.85,168.025,232.025)
J1X,J1Z = 28.,72.
SIDE_Y = (24.,82.,148.,190.)
RACK_Z = (22.225,66.675,200.025,244.475)
SLOTS=[]
SOCKETS=[]
FIX=set()
for group,start in [('A',10),('B',46)]:
    for off,name in [(0,'P1'),(4,'P2'),(8,'P3'),(12,'M'),(20,'P4'),(24,'P5'),(28,'P6'),(32,'DAC')]:
        hp = start+off
        x = hp*HP
        master = name=='M'
        plane = x + (7.77 if master else 5.00)
        bx=plane+(.8+(4.02 if master else 3.85))
        sid=group+'-'+name
        SLOTS.append((sid,hp,8 if master else 4,plane))
        centers=[('U',200.025),('L',66.675)] if master else [('',133.35)]
        for tag,z in centers:
            SOCKETS.append((sid+tag,bx,z,master))
            for hx in (x-.35, x+24.8 if master else x+4*HP-.35):
                for hz in ((z-32,z+32) if master else (z-18.5,z+18.5)):
                    FIX.add((round(hx,3),round(hz,3)))
FIX.update([(10.,58.),(10.,85.),(50.45,58.),(50.45,85.)])
FIX=sorted(FIX)
RIBS=sorted({v[0] for v in FIX})
PANEL_HOLES=[round(hp*HP+7.62,3) for _,hp,_,_ in SLOTS]
assert min(b-a for a,b in zip(RIBS,RIBS[1:])) > RIB_W
assert all(round(z,3) in RIB_Z for x,z in FIX)
def beam():
    # Conservative planar U idealization without corner material overcredit.
    # Use only the straight rear side strips (drop web and bends entirely).
    I=2*2*(RIB_D-4)**3/12
    L=HI-LO
    E=205000.
    # calculate paired equal point loads (left rib carries half 320 N)
    deflection=lambda a, P: P*a*(3*L**2-4*a**2)/(24*E*I)
    # master sockets are symmetric around mid-height
    a=66.675-LO
    return I,deflection(a,80.)
