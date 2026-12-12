"""Machine and inspect the tray and rail interfaces in the common rack datum."""
import csv
from dimensions import *
with (ROOT/'metal_datums.csv').open('w',encoding='utf-8-sig',newline='') as stream:
    c=csv.writer(stream);c.writerow(['feature','part','slot_or_index','X_mm','Y_mm','Z_mm','size_mm','axis'])
    for s,hp,width,x in SLOTS:
        for name,z in [('SH01',LO),('SH04',HI)]:
            for y in (31.,152.):c.writerow(['guide hole',name,s,round(x,3),y,z,'dia4','Z'])
        for name,z in [('SH06',5.425),('SH07',261.275)]:
            c.writerow(['front retention',name,s,round(hp*HP+7.62,3),0,z,'M2.5x0.45','Y'])
    for i,x in enumerate(RIBS,1):
        for name,z in [('SH01',LO),('SH04',HI)]:
            c.writerow(['rib end',name,i,x,round(RIB_Y+10.5,3),z,'dia3.4','Z'])
    for name,x in [('SH02',-19.19),('SH05',445.91)]:
        for z in RACK_Z:c.writerow(['rack ear',name,'',x,0.,z,'10x7 horizontal','Y'])
    for name,x in [('SH02',-4.5),('SH05',431.22)]:
        for z in (LO+10,HI-10):
            for y in SIDE_Y:c.writerow(['tray fixing',name,'',x,y,round(z,3),'6.5x4.5 vertical','X'])
