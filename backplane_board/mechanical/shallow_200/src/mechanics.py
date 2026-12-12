"""Build individually orderable bends, an assembly STEP and review triangles. Run in FreeCAD Python."""
import os,sys,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dimensions import *
import FreeCAD as FC, Part
V=FC.Vector
X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1)
def box(x,y,z,dx,dy,dz):
    return Part.makeBox(dx,dy,dz,V(x,y,z))
def cyl(p,axis,r,h):
    return Part.makeCylinder(r,h,V(*p),axis)
def bend(p,a,b,ax,length):
    p=V(*p)
    def v(r,c,s): return p+a*(r*c)+b*(r*s)
    k=2**-.5
    wire=Part.Wire([Part.Arc(v(2,1,0),v(2,k,k),v(2,0,1)).toShape(),Part.makeLine(v(2,0,1),v(4,0,1)),Part.Arc(v(4,0,1),v(4,k,k),v(4,1,0)).toShape(),Part.makeLine(v(4,1,0),v(2,1,0))])
    return Part.Face(wire).extrude(ax*length)
def union(seq):
    return seq[0].multiFuse(seq[1:]).removeSplitter() if len(seq)>1 else seq[0]
def cut(sh,tools):
    return sh.cut(Part.makeCompound(tools)).removeSplitter()
def shift(sh,x=0,y=0,z=0):
    out=sh.copy();out.translate(V(x,y,z));return out
def horizontal_slot(x,y,z,L,W,depth,axis):
    # elongated along X in a Y-normal sheet or along Y in a Z-normal sheet
    if axis=='Y':
        r=W/2;off=(L-W)/2
        return union([box(x-off,y,z-r,2*off,depth,W),cyl((x-off,y,z),Y,r,depth),cyl((x+off,y,z),Y,r,depth)])
    r=W/2;off=(L-W)/2
    return union([box(x-r,y-off,z,W,2*off,depth),cyl((x,y-off,z),Z,r,depth),cyl((x,y+off,z),Z,r,depth)])
def rib():
    w=RIB_W; edge=w/2; flat=edge-4
    y=RIB_Y
    pieces=[box(-flat,y,LO+4,flat*2,2,HI-LO-8)]
    for sign in [-1,1]:
        pieces += [bend((sign*flat,y+4,LO+8),X*sign,-Y,Z,HI-LO-16),
          box((edge-2) if sign==1 else -edge,y+4,LO+8,2,RIB_D-4,HI-LO-16)]
    # Tabs widened beyond the bend line. Relief on each longitudinal corner.
    for z,sign in [(LO,-1),(HI,1)]:
        pieces += [box(-5.75,y,(z+4 if sign==-1 else z-7),11.5,2,3),
                   bend((-5.75,y+4,z-sign*4),-Y,Z*sign,X,11.5),
                   box(-5.75,y+4,z if sign==-1 else z-2,11.5,RIB_D-4,2)]
    body=union(pieces)
    holes=[cyl((0,y-1,z),Y,1.7,4) for z in RIB_Z]
    holes.extend([cyl((0,y+10.5,z),Z,1.7,4) for z in [LO-1,HI-3]])
    return cut(body,holes)
def tray():
    # Developed sheet with side and front return bends, bend relief at the corners.
    l,r=-3.5,430.22
    z=LO
    pieces=[box(l+4,6,z-2,r-l-8,194,2)]
    for side,sign in [(l,-1),(r,1)]:
        pieces += [bend((side-sign*4,7,z+2),X*sign,-Z,Y,193),
                   box(side if sign==-1 else side-2,7,z+2,2,193,16)]
    holes=[]
    for _,hp,_,gx in SLOTS:
        for y in (31.,152.):
            holes.append(cyl((gx,y,z-3),Z,2.,4))
    for gx in RIBS: holes.append(cyl((gx,RIB_Y+10.5,z-3),Z,1.7,4))
    # Alternate long open air passages between guide bodies.
    for s,t in zip(SLOTS,SLOTS[1:]):
        span=t[3]-s[3];cx=(s[3]+t[3])/2
        holes.append(horizontal_slot(cx,80,z-3,118,min(19.,span-11.5),4,'Z'))
    for cx in [14.,32.]: holes.append(horizontal_slot(cx,81,z-3,116,10,4,'Z'))
    for x in BAR_X: holes.append(cyl((x,12,z-3),Z,1.7,4))
    for x in (l-1,r-3):
        for y in SIDE_Y: holes.append(cyl((x,y,z+10),X,2.25,4))
    return cut(union(pieces),holes)
def front_bar():
    cap=14.425;left=.5;length=425.72
    shape=union([box(left,4,cap-2,length,13,2),bend((left,4,cap-4),-Y,Z,X,length),box(left,0,1.8,length,2,cap-4-1.8)])
    return cut(shape,[cyl((x,-1,5.425),Y,1.025,4) for x in PANEL_HOLES]+[cyl((x,12,cap-3),Z,1.7,4) for x in BAR_X])
def side():
    # Left cheek and rack fixing ear are one bent piece.
    face=box(-5.5,2,1.,2.,198,264.70)
    ear=box(-27.94,-2,1.,20.44,2,264.7)
    sheet=union([face,ear,bend((-7.5,2,1),X,-Y,Z,264.7)])
    holes=[horizontal_slot(-19.19,-3,z,10,7,4,'Y') for z in RACK_Z]
    for z in (LO+10,HEIGHT-LO-10):
        for y in SIDE_Y:
            # width 4.5, overall height 6.5, permits tray alignment by +/-1 mm.
            holes += [union([cyl((-6.5,y,z-1),X,2.25,4),cyl((-6.5,y,z+1),X,2.25,4),box(-6.5,y-2.25,z-1,4,4.5,2)])]
    for z in (48.,59.):
        holes.append(box(-6.5,185.,z,4,7.,3.))
    holes.append(cyl((-6.5,181.,32.),X,2.25,4))
    return cut(sheet,holes)
def board():
    vs=[(X0+2,Z0),(X0+W-2,Z0),(X0+W,Z0+2),(X0+W,Z0+H-2),(X0+W-2,Z0+H),(X0+2,Z0+H),(X0,Z0+H-2),(X0,Z0+2)]
    wire=Part.makePolygon([V(x,BP_Y,z) for x,z in vs+[vs[0]]])
    holes=[cyl((x,BP_Y-1,z),Y,1.6,4) for x,z in FIX]
    holes.extend(cyl((x,BP_Y-1,J1Z),Y,.65,4) for x in (J1X,J1X-5.08))
    return cut(Part.Face(wire).extrude(Y*T),holes)
def guide():
    # Installation envelope with the running groove and two locating feet.
    u=box(-2.525,20,LO,10.1,143.,8)
    groove=box(-1.05,19.,LO+6.,2.1,145.,3)
    return union([u.cut(groove)]+[cyl((0,cy,LO-6),Z,1.75,6) for cy in (31.,152.)])
def mirz(s): return s.mirror(V(0,0,HEIGHT/2),Z)
def mirx(s): return s.mirror(V(213.36,0,0),X)
def writepart(name,obj):
    assert obj.isValid() and len(obj.Solids)==1,(name,len(obj.Solids))
    out=ROOT/'sheet_metal'/f'{name}.step';obj.exportStep(str(out))
    q=Part.read(str(out));assert len(q.Solids)==1 and q.isValid(),name
def terminal():
    model=Path(os.environ.get('KICAD10_3DMODEL_DIR',r'C:\Program Files\KiCad\10.0\share\kicad\3dmodels'))/'TerminalBlock_Phoenix.3dshapes/TerminalBlock_Phoenix_MKDS-3-2-5.08_1x02_P5.08mm_Horizontal.step'
    # Rear mounted, local CAD +X reverse world X, +Y points towards +Z, +Z rear.
    sh=Part.read(str(model))
    sh.rotate(V(),Z,180);sh.rotate(V(),X,-90)
    sh.translate(V(J1X,BP_Y+T,J1Z))
    return sh
def run():
    (ROOT/'sheet_metal').mkdir(exist_ok=True)
    topbottom=tray();l=side();u=rib();fb=front_bar()
    # Symmetric stock can be rotated into position; both sides have cable tie slots.
    working={'SH01_tray':topbottom,'SH02_cheek':l,'SH03_rib':u,'SH06_lower_front_bar':fb,'SH07_upper_front_bar':mirz(fb)}
    for name,obj in working.items(): writepart(name,obj)
    entries=[]
    def add(n,s,c):entries.append((n,s,c))
    add('Lower tray',topbottom,'a3b3bf');add('Upper tray',mirz(topbottom),'a3b3bf')
    add('Lower front retainer',fb,'94aabe');add('Upper front retainer',mirz(fb),'94aabe')
    barsp=cyl((0,12,LO),Z,3,2).cut(cyl((0,12,LO),Z,1.65,2))
    for i,x in enumerate(BAR_X):
        add('Front spacer lower %02d'%i,shift(barsp,x=x),'d2a961');add('Front spacer upper %02d'%i,shift(mirz(barsp),x=x),'d2a961')
    add('Left cheek',l,'8195a5');add('Right cheek',mirx(l),'8195a5')
    add('Backplane',board(),'318071')
    for i,x in enumerate(RIBS):add('Support %02d'%(i+1),shift(u,x=x),'607a91')
    sp=cyl((0,BP_Y+T,0),Y,3.,6).cut(cyl((0,BP_Y+T,0),Y,1.65,6))
    for i,(x,z) in enumerate(FIX):add('Spacer %02d'%(i+1),shift(sp,x=x,z=z),'d2a961')
    for key,bx,z,m in SOCKETS:
        w,h,dep=(16,94.9,11.6) if m else (10.6,55.,11.6)
        add('Socket '+key,box(bx-w/2,BP_Y-dep,z-h/2,w,dep,h),'dbd1ab')
    g=guide()
    for key,hp,hpw,x in SLOTS:
        add('Guide lower '+key,shift(g,x=x),'484e53')
        add('Guide upper '+key,shift(mirz(g),x=x),'484e53')
    term=terminal();add('J1 Phoenix MKDS 1711725',term,'55a44c')
    doc=FC.newDocument('shallow')
    for i,(name,sh,col) in enumerate(entries):
        ob=doc.addObject('Part::Feature','Item%03d'%i);ob.Label=name;ob.Shape=sh
    doc.recompute()
    import Import
    Import.export(doc.Objects,str(ROOT/'crate_assembly.step'))
    # Triangles for illustrated review, never used as manufacturing geometry.
    tmp=Path(os.environ.get('SHALLOW_WORK',str(ROOT/'_review')));tmp.mkdir(exist_ok=True,parents=True)
    mesh=[]
    for name,s,col in entries:
        v,f=s.tessellate(.18)
        mesh.append((name,col,[[round(p.x,3),round(p.y,3),round(p.z,3)] for p in v],f))
    (tmp/'mesh.json').write_text(json.dumps(mesh),'utf-8')
    bounds=term.BoundBox
    qa={'stock':{name:round(s.Volume,2) for name,s in working.items()},
        'terminal_xyz_bounds':[round(v,3) for v in [bounds.XMin,bounds.XMax,bounds.YMin,bounds.YMax,bounds.ZMin,bounds.ZMax]],
        'guide_planes':[LO+6,HI-6],'support_x':RIBS,'pcb_supports':len(FIX),'rib_count':len(RIBS)}
    assert bounds.YMax<200
    for name,s,c in entries:
        if name.startswith('Support') or 'cheek' in name:
            assert term.common(s).Volume<.01, name
    # The upper and right mirrored sheets with non-symmetric features require their own files.
    writepart('SH04_upper_tray',mirz(topbottom));writepart('SH05_right_cheek',mirx(l))
    (tmp/'qa.json').write_text(json.dumps(qa,indent=2),'utf-8')
if __name__=='__main__':run()
