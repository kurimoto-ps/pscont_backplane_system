"""Orthographic assembly views from FreeCAD's review mesh. Run with vtk and numpy."""
from pathlib import Path
import sys,json,os
from collections import defaultdict
import numpy as np
import vtk
from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from dimensions import *
tmp=Path(os.environ.get('SHALLOW_WORK',str(ROOT/'_review')))
items=json.loads((tmp/'mesh.json').read_text())
def draw(filename,items,eye):
    rend=vtk.vtkRenderer();rend.SetBackground(.985,.99,1)
    verts=[];polys=defaultdict(list)
    for name,c,v,f in items:
        v=np.array(v);t=np.array(f,dtype=np.int64);verts.append(v)
        pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(v.astype('d'),deep=True))
        cell=vtk.vtkCellArray();cell.SetData(numpy_to_vtkIdTypeArray(np.arange(0,3*len(f)+1,3,dtype=np.int64),deep=True),numpy_to_vtkIdTypeArray(t.ravel(),deep=True))
        mesh=vtk.vtkPolyData();mesh.SetPoints(pts);mesh.SetPolys(cell);polys[c].append(mesh)
    for c,ls in polys.items():
        a=vtk.vtkAppendPolyData()
        for obj in ls:a.AddInputData(obj)
        a.Update()
        m=vtk.vtkPolyDataMapper();m.SetInputConnection(a.GetOutputPort());act=vtk.vtkActor();act.SetMapper(m)
        prop=act.GetProperty();prop.SetColor(*[int(c[i:i+2],16)/255 for i in (0,2,4)])
        prop.SetAmbient(.38);prop.SetDiffuse(.62);prop.SetSpecular(.12);rend.AddActor(act)
    pts=np.vstack(verts);ez=np.array(eye)/np.linalg.norm(eye)
    ex=np.cross([0,0,1],ez);ex/=np.linalg.norm(ex);ey=np.cross(ez,ex)
    proj=np.array([ex,ey,ez]);coords=pts@proj.T;mi,ma=coords.min(0),coords.max(0)
    center=((mi+ma)/2)@proj;w,h=1200,850;scale=max((ma[0]-mi[0])*h/w,ma[1]-mi[1])*.54
    cam=rend.GetActiveCamera();cam.SetPosition(*(center+ez*1200));cam.SetFocalPoint(*center);cam.SetViewUp(*ey);cam.ParallelProjectionOn();cam.SetParallelScale(scale)
    win=vtk.vtkRenderWindow();win.SetOffScreenRendering(True);win.SetSize(w,h);win.SetMultiSamples(4);win.AddRenderer(rend);rend.ResetCameraClippingRange();win.Render()
    im=vtk.vtkWindowToImageFilter();im.SetInput(win);im.Update();wr=vtk.vtkPNGWriter();wr.SetFileName(str(tmp/(filename+'.png')));wr.SetInputConnection(im.GetOutputPort());wr.Write();win.Finalize()
draw('front',items,(.44,-1,.42))
draw('rear',items,(-.44,1,.44))
# Cut the actual local solids to expose the terminal and its four support points.
from mechanics import box,board,rib,terminal,shift,cyl,Y
clip=box(3,170,45,55,33,53)
near=[]
def detail(name,shape,color):
    poly,faces=shape.common(clip).tessellate(.09)
    near.append((name,color,[[p.x,p.y,p.z] for p in poly],faces))
detail('PCB',board(),'398570');detail('J1',terminal(),'63a94a')
for x in (10.,50.45):
    detail('support',shift(rib(),x=x),'788b9e')
    for z in (58.,85.):
        detail('collar',cyl((x,BP_Y+T,z),Y,3.,6).cut(cyl((x,BP_Y+T,z),Y,1.65,6)),'d6ac60')
draw('terminal_detail',near,(-.43,1,.37))
