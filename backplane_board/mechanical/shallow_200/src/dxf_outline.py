"""Draw the specified board perimeter, NPTH supports and datum crosses, in mm, front view."""
from dimensions import *
import ezdxf
d=ezdxf.new('R2010');d.units=4
for name,col in [('EDGE',7),('SUPPORT_NPTH',1),('SOCKET_DATUM',5),('J1_DATUM',3)]:
    d.layers.new(name,dxfattribs={'color':col})
m=d.modelspace()
p=[(2,0),(W-2,0),(W,2),(W,H-2),(W-2,H),(2,H),(0,H-2),(0,2)]
m.add_lwpolyline(p,close=True,dxfattribs={'layer':'EDGE'})
for x,z in FIX:m.add_circle((x-X0,z-Z0),1.6,dxfattribs={'layer':'SUPPORT_NPTH'})
for key,x,z,_ in SOCKETS:
    x-=X0;z-=Z0
    for a,b in [((x-2,z),(x+2,z)),((x,z-2),(x,z+2))]:m.add_line(a,b,dxfattribs={'layer':'SOCKET_DATUM'})
for x in (J1X,J1X-5.08):m.add_circle((x-X0,J1Z-Z0),.65,dxfattribs={'layer':'J1_DATUM'})
d.saveas(ROOT/'backplane_outline.dxf')
