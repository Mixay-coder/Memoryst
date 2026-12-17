"""Memoryst. Размеры в мм. Запуск из папки модели: python case.py (manifold3d, numpy)."""
from manifold3d import Manifold as M,CrossSection as C
import struct
from pathlib import Path
def slab(x,y,z,w,d,h,r=0):
    section=C.square((w-2*r,d-2*r),True)
    if r: section=section.offset(r,quality=48)
    return section.extrude(h).translate((x,y,z))
def hole(x,y,z,r,h):
    return M.cylinder(h,r,quality=48).translate((x,y,z))
# Петли для сквозного ремешка
base=slab(0,0,0,46.4,35,18.5,2.4)-slab(0,0,1.5,43.6,32.2,19,1)
for k in [-1,1]:
    base+=slab(k*25,0,0,8,26,4,1.8)-slab(k*25.8,0,-1,2.8,21,6,.55)
# USB, перегородка и опоры монтажной платы
base-=slab(-11.5,-17,2,12,5,6)
base+=slab(-1,0,1.4,1.2,24,9)
for x in [-1.15,21.15]:
    base+=slab(x,0,1.4,1.3,21,9.1)
lid=slab(0,0,18.5,46.4,35,1.5,2.4)
for x,y,r in [(10,-7,4.6),(10,5,3.2),(6,12,1.65),(14,12,1.65)]:
    lid-=hole(x,y,18,r,3)
for j in range(5):lid-=hole(-16+2.2*j,-2,18,.72,3)
for x in [-12,11]:lid+=slab(x,15.2,16.9,13,1.2,1.7)
# Условные объёмы деталей
board=slab(-11.5,-5.3,1.6,17.8,21,15)
battery=slab(10,0,1.6,20,31,5)
panel=slab(10,1,10.5,21.4,26,1.6)
for y in [-7,5]:panel+=slab(10,y,12.1,6,6,4.3)

# Две стойки под пробное крепление крышки винтами М2.
for x in [-17,-6]:
    base+=hole(x,10,1.4,2.7,17.1)-hole(x,10,11,0.85,9)
    lid-=hole(x,10,18,1.15,3)+hole(x,10,19.2,2.05,2)
# Кнопки с внутренними буртиками. Между штоком и выключателем 0,25 мм.
def cap(y,r):
    return hole(10,y,16.65,1.55,1.15)+hole(10,y,17.7,r+.65,.7)+hole(10,y,18.3,r-.3,1.7)
mark=cap(-7,4.6)-slab(10,-7,19.6,4,.85,1,.25)
record=cap(5,3.2)-hole(10,5,19.6,1,1)
parts=[base,lid,board,battery,panel,mark,record]
for i,a in enumerate(parts):
    assert a.volume()>0 and len(a.decompose())==1
    for b in parts[:i]:assert (a^b).volume()<1e-5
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
save('lid',lid.rotate((180,0,0)).translate((0,0,20)))

for name,m in [('mark',mark),('record',record)]:
    save(name,m.rotate((180,0,0)).translate((-10,-7 if name=='mark' else 5,20)))
save('layout',base+board+battery+panel.translate((0,0,7))+(mark+record+lid).translate((0,0,17)))
save('closed',base+lid+mark+record)
