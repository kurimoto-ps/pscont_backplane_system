"""Fit checks on the manufactured solids and nominal card/fastener envelopes."""
from mechanics import *
from itertools import combinations
def fit():
    f=ROOT/'sheet_metal'
    tray0=Part.read(str(f/'SH01_tray.step'));tray1=Part.read(str(f/'SH04_upper_tray.step'))
    left=Part.read(str(f/'SH02_cheek.step'));right=Part.read(str(f/'SH05_right_cheek.step'))
    ribshape=Part.read(str(f/'SH03_rib.step'))
    bars=[Part.read(str(f/(name+'.step'))) for name in ('SH06_lower_front_bar','SH07_upper_front_bar')]
    ribs=[shift(ribshape,x=i) for i in RIBS]
    bp=board();term=terminal()
    def no(a,b,label):
        if a.BoundBox.intersect(b.BoundBox):
            vol=a.common(b).Volume
            if vol>.01:raise ValueError((label,vol))
    for a,b in combinations([*bars,tray0,tray1,left,right,*ribs,bp,term],2):no(a,b,'metal / PCB / terminal')
    for key,hp,w,gx in SLOTS:
        card=box(gx-.8,2,16.675,1.6,160,233.35)
        for shape in [shift(guide(),x=gx),shift(mirz(guide()),x=gx),*bars,tray0,tray1,bp]:
            no(card,shape,key+' card/guide/frame')
    # Front screw heads max OD6, rear sleeves OD6. Check every socket outline.
    for sid,bx,z,m in SOCKETS:
        w,h=(16,94.9) if m else (10.6,55)
        env=box(bx-w/2,BP_Y-11.6,z-h/2,w,11.6,h)
        for x,zz in FIX:no(cyl((x,BP_Y-2.4,zz),Y,3.,2.4),env,sid+' screw')
    qa={'sheet_parts':7,'sheet_instances':26,'cards_checked':len(SLOTS),
        'socket_envelopes_checked':len(SOCKETS),'standoff_locations':len(FIX),
        'nominal_guide_bottom_gap_mm':round(HI-LO-12,3),
        'dry_fit_total_play_mm':round(HI-LO-12-233.35,3),
        'rack_depth_mm':round(left.BoundBox.YMax,3),'terminal_depth_mm':round(term.BoundBox.YMax,3),
        'rigid_interference_volume_limit_mm3':.01,'result':'passed'}
    print(json.dumps(qa,indent=2))
if __name__=='__main__':fit()
