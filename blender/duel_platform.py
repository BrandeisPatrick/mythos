"""The Last Shore's folding slate arena. Run blender -b -t 1 -P blender/duel_platform.py.

One Blender mesh, with a narrow raised brass course around each of twenty sockets.
The board axes match the island mesh. Vertex alpha carries the finish to Unity.
"""
from math import cos, sin, pi
from pathlib import Path
import gzip
import random
import struct

import bpy

root = Path(__file__).resolve().parents[1]
target = root / "unity/Mythos/Assets/Mythos/Resources/Encounter.bytes"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
rng = random.Random(5389)
vertices, triangles, face_colors = [], [], []
coal, dark, base, slate = '1a2332', '263448', '465366', '646e7b'
rim, bronze, brass, foil = '8a9098', '876749', 'd1a66b', 'fae2ad'
def shade(color, s):
    return bytes(max(0, min(255, round(n*s))) for n in bytes.fromhex(color)).hex()

def print_color(color, kind):
    return bytes.fromhex(color)+bytes([kind])

def face(a, b, c, color, kind=0):
    off = len(vertices)
    vertices.extend((a, b, c))
    triangles.append((off, off+1, off+2))
    face_colors.append(print_color(color, kind))

def ring(x, y, radius, n=48, start=0):
    return [(x+radius*cos(start+2*pi*i/n), y+radius*sin(start+2*pi*i/n)) for i in range(n)]

def cut(x, y, width, height, corner):
    a, b = width*.5, height*.5
    c = min(corner, a*.85, b*.85)
    points = [(-a+c,-b), (a-c,-b), (a,-b+c), (a,b-c),
              (a-c,b), (-a+c,b), (-a,b-c), (-a,-b+c)]
    return [(x+u, y+v) for u,v in points]

def zring(points, z):
    return [(x,y,z) for x,y in points]

def faceplate(points, z, color, kind=0):
    points = zring(points, z)
    for i in range(2, len(points)):
        face(points[0], points[i-1], points[i], color, kind)

def band(outside, z0, inside, z1, color, kind=0):
    a, b = zring(outside,z0), zring(inside,z1)
    for i in range(len(a)):
        j = (i+1)%len(a)
        face(a[i],a[j],b[j],color,kind)
        face(a[i],b[j],b[i],color,kind)

def block(x, y, width, height, cutaway, bottom, top, color, bevel=.04, kind=0):
    bevel = min(bevel, (top-bottom)*.8)
    a = cut(x,y,width,height,cutaway)
    b = cut(x,y,width-bevel*2,height-bevel*2,cutaway*.86)
    band(a,bottom,a,top-bevel,shade(color,.62),kind)
    band(a,top-bevel,b,top,shade(color,1.18),kind)
    faceplate(b,top,color,kind)

def border(x,y,width,height,cutaway,z,t,color,kind=0):
    band(cut(x,y,width,height,cutaway),z,
         cut(x,y,width-2*t,height-2*t,max(.02,cutaway-t*.58)),z,color,kind)

def course(x,y,outer,inner,z,color,kind=0,n=48):
    band(ring(x,y,outer,n),z,ring(x,y,inner,n),z,color,kind)

def segment(x,y,start,end,r1,r2,z,color,kind=0):
    def radial(a,r): return (x+r*cos(a),y+r*sin(a))
    faceplate([radial(start,r1),radial(end,r1),radial(end,r2),radial(start,r2)],z,color,kind)

# Plinth and the broad, individually cut flagstones running under the sockets.
block(0,0,20.86,17.12,1.05,-1.48,-.25,dark,.12)
block(0,0,20.63,16.94,.96,-.272,-.15,bronze,.047,88)
block(0,0,20.86,17.06,1.12,-.162,-.064,coal,.052)
block(0,0,20.45,16.78,1.04,-.075,-.036,base,.031)
border(0,0,20.72,16.96,1.11,-.025,.090,brass,88)
border(0,0,20.10,16.40,.81,-.024,.036,rim)
for s in [-1, 1]:
    for row in range(2):
        y=s*(3.1+3.6*row)
        for n in range(5):
            x=(n-2)*3
            tone=shade(slate, rng.uniform(.91,1.025))
            block(x,y,2.98,3.53 if row==0 else 3.29,.11,-.051,-.008,tone,.027)
            # Recessed border, brass corners and a dark card bed. The hand stays readable above it.
            w, h = (2.19,2.92) if row==0 else (1.99,2.66)
            faceplate(cut(x,y,w+.18,h+.19,.23),-.001,shade(dark,1.24))
            border(x,y,w+.16,h+.17,.224,.004,.047,shade(rim,.92))
            faceplate(cut(x,y,w,h,.17),.011,shade(tone,.82))
            border(x,y,w-.135,h-.135,.13,.018,.028,shade(rim,.94))
            for sy in (-1,1):
                faceplate(cut(x,y+sy*(h*.5+.042),.56,.058,.02),.018,brass,88)
    for s2 in (-1,1):
        x=s2*8.76
        for row in range(2):
            y=s*(3.1+row*3.6)
            block(x,y,2.37,3.52 if row==0 else 3.10,.18 if row==0 else .43,-.042,-.004,shade(base,1.1),.035)
            border(x,y,2.18,3.28 if row==0 else 2.91,.18 if row==0 else .43,.005,.037,rim)
        # Slim coloured lines track the player's own half, even under the life panels.
        faceplate(cut(s2*10.11,s*4.36,.078,5.28,.023),.003,'ebddb9',192 if s<0 else 232)
    for x in [-6,-3,0,3,6]:
        faceplate(cut(x,s*8.15,2.86,.096,.04),.024,'eac987',192 if s<0 else 232)

# Two end stations for the actual walking actors and a continuous band of stone between them.
block(0,0,19.66,2.55,.28,-.053,-.016,base,.036)
for s in [-1,1]:
    for y in [-1,1]:
        for i in range(3):
            block(s*(2.76+2.41*i),y*.62,2.39,1.22,.08,-.019,-.001,
                  shade(slate,.84+.045*rng.random()),.018)
        faceplate(cut(5*s,1.223*y,6.87,.041,.012),.013,brass,88)
        faceplate(cut(4.32*s,.141*y,5.46,.052,.016),.012,'ada58a',88)
    x=10.18*s
    seat=192 if s<0 else 232
    a=ring(x,0,1.47,12,pi/12)
    b=ring(x,0,1.31,12,pi/12)
    band(a,-1.05,a,-.28,coal)
    band(a,-.28,b,-.15,brass,88)
    band(b,-.15,b,.034,bronze,88)
    faceplate(b,.034,dark)
    course(x,0,1.26,1.17,.043,brass,88)
    course(x,0,1.086,.98,.046,foil,seat)
    faceplate(ring(x,0,.951),.045,slate)
    for j in range(16):
        segment(x,0,j*pi/8-.028,j*pi/8+.028,1.165,1.089,.051,foil,88)
    # Horizontal sockets for Field spells on opposing sides.
    border(s*7.78,s*.17,2.0,1.45,.17,.03,.053,brass,88)
    faceplate(cut(s*7.78,s*.17,1.86,1.28,.134),.031,dark)
    # The two shallow stone stairs give the near edge a visible point of contact with the terrain.
    for k in range(3):
        z=-.155-k*.162
        block(0,s*(8.52+.23*k),3.7+.44*k,.49,.12,-1.21,z,slate,.038)
        border(0,s*(8.52+.23*k),3.62+.44*k,.39,.086,z+.012,.034,bronze,88)

# Wind rose. The facets point along the two approach paths.
faceplate(ring(0,0,1.47,72),.018,dark)
course(0,0,1.443,1.396,.023,brass,88,72)
course(0,0,1.24,1.20,.025,rim,0,72)
for j in range(32):
    angle=j*pi/16
    segment(0,0,angle-.024,angle+.024,1.37,1.25 if j%4==0 else 1.316,.032,brass,88)
for j in range(8):
    a=j*pi/4
    r=1.20 if j%2==0 else .78
    tip=(r*cos(a),r*sin(a),.036)
    left=(.41*cos(a-.39),.41*sin(a-.39),.036)
    right=(.41*cos(a+.39),.41*sin(a+.39),.036)
    face((0,0,.049),left,tip,bronze,88)
    face((0,0,.049),tip,right,brass,88)
faceplate(ring(0,0,.245,8),.052,coal)
course(0,0,.22,.125,.055,foil,88,16)
faceplate(ring(0,0,.104,8),.054,'afebe9',132)

mesh=bpy.data.meshes.new("Marked slate")
mesh.from_pydata(vertices,[],triangles)
mesh.update()
colors=mesh.color_attributes.new(name="Stone",type="BYTE_COLOR",domain="CORNER")
for i,col in enumerate(face_colors):
    for k in range(3):
        colors.data[3*i+k].color_srgb=[n/255 for n in col[:3]]+[1.]
obj=bpy.data.objects.new("Encounter",mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='VERTEX'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'build'/'DuelPlatform.blend'))
raw=bytearray(struct.pack('<I',len(mesh.polygons)))
for poly, col in zip(mesh.polygons,face_colors):
    assert poly.area>0, (poly.index, tuple(mesh.vertices[poly.vertices[0]].co))
    for index in poly.vertices:
        raw.extend(struct.pack('<3f',*mesh.vertices[index].co))
    raw.extend(col)
target.write_bytes(gzip.compress(raw,compresslevel=9,mtime=0))
print('Story platform',len(triangles),'triangles',target.stat().st_size,'bytes')
