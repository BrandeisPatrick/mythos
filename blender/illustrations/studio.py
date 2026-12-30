"""Shared workbench for the miniature sets, lighting and performers."""
from .shot import pose,frame,focus,points,project,joint,bone,move,turn,adjust,floor,vertices
from .sets import *
from .cast import reach
from art import bolt,flame,rocks,sparks,camera
from math import sqrt,tau
from mathutils.noise import fractal
import numpy as np


def place(h,x=0,y=0,z=0,anchor=None):
    """Set the feet on a mark without introducing a camera-space stretch."""
    p=points(h)
    pivot=joint(h,anchor) if anchor else V((p.max(0)+p.min(0))*.5)
    return move(h,V((x-pivot.x,y-pivot.y,z-p.min(0)[2])))


def hero_at(key,clip,t,yaw,xyz=(0,0,0),scale=1,tilt=(0,0),angles=(),anchor=None):
    h=pose(key,clip,t,yaw,scale,tilt)
    for name,x,y,z in angles:turn(h,name,x,y,z)
    ink(h,'#161c32',.78)
    return place(h,*xyz,anchor=anchor)


def bodies(*actors):
    return [o for h in actors for o in h['body']]


def framing(heroes,width=1.09,height=1.47,rise=4,roll=0,lens=42,x=0,y=.01,look=None,stop=1.6,yaw=0):
    all_figures={'body':bodies(*heroes)}
    cam=frame(all_figures,width,height,rise=rise,roll=roll,lens=lens,x=x,y=y,yaw=yaw)
    if look is not None:focus(cam,look,stop)
    return cam


def detail(o):
    o['spot colour']=True
    return o


def body_light(at,span,rim,key='#fff2db',reach=1,ev=-.32):
    """Light a small subject at its own scale. Negative reach moves the key to its right."""
    sc=bpy.context.scene
    sc.view_settings.look='AgX - Very High Contrast'
    sc.view_settings.exposure=ev
    q=V(at)
    for tint,direction,level,diameter in [(key,(-.84*reach,-1.41,1.23),1.44,.71),
        (rim,(.61*reach,.72,.61),2.67,.58),('#bce3ff',(1.21*reach,-1.13,.24),.48,1.12)]:
        detail(lamp('AREA',q+V(direction)*span,tint,level*span*span,to=q,size=diameter*span))
    lamp('SUN',(-1.83*reach,2.41,2.62),'#ffe6be',1.97,to=(0,0,.3),size=.81)


def path_curve(a,b,c,n=23):
    a,b,c=V(a),V(b),V(c)
    return [a*(1-t)**2+b*2*t*(1-t)+c*t*t for t in np.linspace(0.,1.,n)]


def stroke(a,b,c,diameter,mat,n=23,w=6):
    return detail(tube(path_curve(a,b,c,n),[.0006+diameter*sin(pi*t)**.55 for t in np.linspace(0,1,n)],mat,w))


def burst(at,axis,mat,lo,hi,number=12,seed=91):
    rand=Random(seed)
    for i in range(number):
        a=i*tau/number+rand.uniform(-.13,.13)
        step=V((sin(a),rand.uniform(-.7,.7),cos(a)))+V(axis)
        start=V(at)+step*rand.uniform(lo*.21,lo)
        end=start+step*rand.uniform(.076,.81)*hi
        detail(tube([start,end],[hi*rand.uniform(.007,.027),hi*.001],mat,6)).visible_shadow=False


def theater(hue='#1d2135'):
    far_sky('#514858','#132643',(.49,'#a2adc2'),1)
    return patina('Rock',hue,'#626b7f',3,.73,.12,(1.12,.54,1.52),.071)


def slab(at,span,h,k,material,name='Shard'):
    rand=Random(k)
    base=[V((cos(i*pi/3),sin(i*pi/3),0))*span*rand.uniform(.61,1.34) for i in range(6)]
    crest=V((rand.uniform(-.51,.43)*span,rand.uniform(-.31,.28)*span,h))
    corners=[V(at)+p for p in base]+[V(at)+crest+p*rand.uniform(.29,.91)+V((0,0,h*rand.uniform(-.22,.16))) for p in base]
    sides=[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
    return mesh(corners,sides+[tuple(range(5,-1,-1)),tuple(range(6,12))],material,False,name)


def covered_area(faces):
    """Select a few named objects that actually cross the card. Exclude long pieces of scenery."""
    refresh()
    result=[]
    for o in faces:
        pts=[project(o.matrix_world@V(corner)) for corner in o.bound_box]
        if max(abs(p.x) for p in pts)<.635 and max(abs(p.y) for p in pts)<.857:result.append(o)
    return result


def attachment(h,name,weight=.88):
    """Evaluated surface points that travel rigidly with this joint."""
    parts=[]
    for m,world in vertices(h):
        group=m.vertex_groups.get(name)
        if not group:continue
        ids=[p.index for p in m.data.vertices if any(v.group==group.index and v.weight>=weight for v in p.groups)]
        if ids:parts.append(world[ids])
    if not parts:raise ValueError('Check geometry at '+name)
    return np.vstack(parts)


def farthest(h,name,center=None):
    p=attachment(h,name)
    if center is None:center=joint(h,name)
    return V(p[np.linalg.norm(p-np.array(center),axis=1).argmax()])


def feather_paths(points,width,mat,step=12):
    """Smooth the joins of a trail that follows a rig or a curved surface."""
    path=[V(p) for p in points]
    curve=[]
    for j in range(len(path)-1):
        a,b,c,d=path[max(0,j-1)],path[j],path[j+1],path[min(len(path)-1,j+2)]
        for i in range(step):
            t=i/step
            curve.append(.5*((b*2)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t))
    curve.append(path[-1])
    return detail(tube(curve,[.0005+width*sin(pi*t)**.56 for t in np.linspace(0.,1.,len(curve))],mat,7))


def shower(center,span,mat,seed=48,n=67,lean=.066):
    r=Random(seed)
    for j in range(n):
        place=V(center)+V([r.uniform(-s,s) for s in span])
        size=r.uniform(.55,1.67)*span[2]*.00176
        q=detail(bead(place,(size*1.4,size,size*(1.5+r.random()*1.43)),mat,n=6))
        q.visible_shadow=False
        q.rotation_euler=Euler((lean*r.uniform(.33,1.37),lean*r.uniform(.74,1.26),0))


def beam_glow(p,q,r,color,amount=3.45,core='#fffbe6'):
    for rad,clr,intensity,alpha in [(r*2.31,color,amount*.34,.15),(r,color,amount,.73),(r*.31,core,amount*1.85,1)]:
        q1=detail(tube([p,q],[rad,rad*.61],shine(clr,intensity,alpha),8))
        q1.visible_shadow=False
