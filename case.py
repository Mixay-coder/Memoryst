import struct
from manifold3d import Manifold as M,CrossSection as C
import math,json
from pathlib import Path
from math import sin,cos,pi
def slab(x,y,z,w,d,h,r=0):
 s=C.square((w-2*r,d-2*r),True)
 if r:s=s.offset(r,quality=96)
 return s.extrude(h).translate((x,y,z))
def cyl(x,y,z,r,h):return M.cylinder(h,r,quality=96).translate((x,y,z))
def bezel(w,d,z,h,r,b):
 sections=[]
 for t in range(9):
  a=t*pi/16
  inset=b*(1-sin(a))
  sections.extend([slab(0,0,z+b*(1-cos(a)),w-2*inset,d-2*inset,.005,r-inset),slab(0,0,z+h-.005-b*(1-cos(a)),w-2*inset,d-2*inset,.005,r-inset)])
 return M.batch_hull(sections)
black=0x202327;rubber=0x33373b;rim=0x72787d;silver=0xc4c6c8;ink=0x090c0e;mint=0x7ef4cc
# Все размеры в мм. Геометрия электроники упрощена.
objs=[];checked=[]
def add(name,m,c,z,check=True):
 assert m.volume()>0,name
 if check:
  for n,b in checked:
   v=(b^m).volume()
   assert v<.00001,(name,n,v)
  checked.append((name,m))
 objs.append((m,c,z))
base=bezel(48,27,0,20,5,2.7)-slab(0,0,18,55,33,6)-slab(0,0,1.4,45,24,24,3.4)
for s in [-1,1]:
 base+=slab(25*s,0,0,8.6,25,3,2)-slab(26*s,0,-1,2.8,21,6,.45)-slab(0,0,1.4,45,24,24,3.4)
 base+=slab(0,11.4*s,1.35,37,1.7,6.25,.4)
# Отверстия на торце у USB и карты
base-=slab(-9,-12,8.85,12,5,5.4)
base-=slab(-8.2,-12,15.25,13,5,3.3)
tray=slab(0,0,7.6,38,23.3,1.2,2)-slab(.5,9,7,3.6,7,3,.6)
lid=bezel(48,27,16,3.5,5,1.65)-slab(0,0,15,51,30,3)
for s in [-1,1]:
 x=20.6*s
 post=cyl(x,0,7.6,2.55,10.4)+slab(22.1*s,0,7.6,2.2,4.7,10.4,.4)
 base+=post-cyl(x,0,10,.85,9)
 tray-=cyl(x,0,7,2.95,3)
 lid-=cyl(x,0,17,1.15,4)+cyl(x,0,18.75,2.05,2)
 add('M2'+str(s),cyl(x,0,18.8,1.85,.64)-slab(x,0,19.18,2.7,.48,1),rim,61)
for i in range(5):
 for j in range(3):lid-=cyl(-12+1.6*i,5.2+j*1.6,17,.51,4)
for y,r in [(-5,4.55),(5,3.4)]:
 lid-=cyl(10,y,17,r,4)+cyl(3.2,y,17,1.7,4)
 cap=cyl(10,y,16.45,1.5,.9)+cyl(10,y,17.2,r+.6,.65)+cyl(10,y,17.75,r-.3,1.75)
 if y<0:
  for x in [8.6,10,11.4]:cap-=slab(x,y,19.05,.72,3.6,1,.34)
 else:cap-=cyl(10,y,19,1,1)
 add('mark' if y<0 else 'record',cap,0x535b60 if y<0 else 0xb85238,43)
add('base',base,black,0)
add('lid',lid,0x35393e,53)
add('tray',tray,0x63696c,13)
add('ROBITON',bezel(31,20,1.5,5,1,.8).translate((2.4,0,0)),silver,6)
add('PCM',slab(-12,0,6.5,2,19,.25,.5),0xd99f31,6)
add('JST reserve',slab(-17.15,0,1.5,7,17,5,.65),0xe6e1d7,6)
# Плата управления 15 на 20
add('FR4',slab(9,0,10.3,15,20,1.6,.6),0x255d52,26)
for y in [-5,5]:
 add('switch',slab(10,y,11.9,6,6,3.2,.35)+cyl(10,y,15.1,1.7,1.1),ink,26)
 add('LED',cyl(3.2,y,11.9,1.5,7.55),0xe23729 if y>0 else 0x37b783,26)
 add('support',slab(9,1.74*y,8.8,14,2,1.5,.45),rim,13)
 for x in [6,14]:
  for a in [-2,2]:add('pad',cyl(x,y+a,11.9,.7,.08),0xd6ac60,26)
# STEP Seeed. X -> -Y, Z -> -X, Y -> Z. Без камеры
def box(n,v,c):
 x,y,z,X,Y,Z=v
 add(n,slab(-15.11-(z+Z)/2,2.15-(x+X)/2,9.25+y,Z-z,X-x,Y-y),c,26)
box('XIAO',[-8.673,-.25,-15.001,12.282,1,2.779],0x104638)
usb=slab(-8.991,12.855,4.359,8.94,3.21,7.3,1.56)-slab(-8.991,12.855,6,8.2,2.52,6,1.22)
add('USB',usb.rotate((90,0,0)),silver,26)
add('tongue',slab(-8.991,-8.6,12.59,6.6,5.2,.53,.2),ink,26)
box('shield',[-5.028,1,-12.411,5.572,3,.189],rim)
box('socket',[-8.192,1,-8.263,-5.252,3.88,.337],ink)
box('Sense',[-8.973,3.93,-14.501,5.703,5.18,2.279],0x204636)
box('SD port',[.108,5.18,-12.085,5.608,6.6,-.685],silver)
box('microSD',[.33,6.6,-12.517,15.39,8.25,-1.337],ink)
box('FPC',[-8.093,5.18,-14.18,-3.543,7.18,2.02],rim)
for x in [-17.2,-.8]:
 for i in range(7):add('gold',cyl(x,9.2-i*2.54,10.25,.52,.06),0xdba856,26)
# Сквозной ремешок. Сечение ленты 20 x 1,2
p=[(26,-.75),(26,4.2),(31,4.2)]
p+=[(31+6*sin(i*pi/40),-1.8+6*cos(i*pi/40)) for i in range(1,21)]
p+=[(37*cos(i*pi/112),-1.8-48*sin(i*pi/112)) for i in range(1,57)]
p=p+[(-x,y) for x,y in reversed(p[:-1])]
c=C([list(reversed(p))])
belt=(c.offset(.6,quality=48)-c.offset(-.6,quality=48)).extrude(20).rotate((90,0,0)).translate((0,10,0))
for y in [-9.3,9.3]:
 edge=(c.offset(.72,quality=48)-c.offset(.60,quality=48)).extrude(.6).rotate((90,0,0)).translate((0,y+.3,0))
 add('seam',edge,0x272932,-9)
add('strap',belt,0x353942,-9)
def mesh(m):
 a=m.to_mesh();return [a.vert_properties[:,:3].round(4).tolist(),a.tri_verts.tolist()]
Path('assembly.json').write_text(json.dumps([[mesh(m),c,k,n] for (n,_),(m,c,k) in zip(checked,objs)]))
def save(name,m):
    mesh=m.to_mesh()
    with Path(name+'.stl').open('wb') as f:
        f.write(struct.pack('<80sI',b'Memoryst mm',len(mesh.tri_verts)))
        for tri in mesh.tri_verts:
            pts=mesh.vert_properties[tri,:3]
            import numpy as np
            v=np.cross(pts[1]-pts[0],pts[2]-pts[0])
            f.write(struct.pack('<12fH',*(v/np.linalg.norm(v)),*pts.flatten(),0))
    print(name,m.bounding_box(),m.volume())
save('base',base)
save('lid',lid.rotate((180,0,0)).translate((0,0,19.5)))
save('tray',(tray+sum([m for n,m in checked if n=='support'],M())).translate((0,0,-7.6)))
for n in ('mark','record'):save(n,dict(checked)[n].rotate((180,0,0)).translate((-10,-5 if n=='mark' else 5,19.5)))
save('closed',base+lid+dict(checked)['mark']+dict(checked)['record'])
