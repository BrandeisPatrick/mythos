"""Construction tools shared by the machine worlds. A unit is about a third of a portrait."""
from .studio import *


def alloy():
    return (patina('Forged steel','#151b24','#3e4751',5,.42,.52,(1.78,.21,1.12),.01),
            patina('Galvanized plate','#647486','#b9bdc0',5,.37,.64,(.36,3,1.4),.006),
            solid('#0e141d',.52,.31),
            shine('#d5eef6',2.93))


def edge_point(h,name,axis):
    v=attachment(h,name,.4)
    n=np.asarray(axis)
    d=v@n
    return V(v[d>=max(d)-.013].mean(0))


def local(h,name,d):
    return joint(h,name)+h['root'].matrix_world.to_3x3()@V(d)


def deck(z,materials,seed=12,start=-6,end=11,span=1.37,angle=0):
    dark,tin,gap,light=materials
    base=set(bpy.data.objects)
    rand=Random(seed)
    block((0,2,z-.148),(31,27,.26),gap)
    for i in range(-4,5):
        for j in range(start,end):
            x,y=i*span,j*span
            block((x,y,z-.06),(span-.025,span-.024,.12),
                  dark if rand.random()<.83 else tin,.014,'Tarmac tile')
            if i in (-1,1):
                block((x+.42*i*span,y,z),(.039,.91*span,.003),tin)
                if j%2==0:block((x+.48*i*span,y,z),(.031,.26*span,.004),light)
    if angle:group(set(bpy.data.objects)-base,(0,0,z),(0,0,angle),'Landing strip')


def flood(at,power,tint='#ffae36',size=.41):
    return detail(lamp('POINT',at,tint,power,size=size))


def vapor(at,direction,span=.4,mat=None,count=12,seed=8):
    rand=Random(seed)
    if not mat:mat=shine('#dae8fa',1.68,.133)
    for i in range(count):
        d=i/count
        p=V(at)+V(direction)*d
        s=span*(.14+.86*d)
        p+=V([rand.uniform(-.51,.51)*s for k in range(3)])
        o=bead(p,(s,s*.77,s*rand.uniform(.37,.96)),mat,n=9)
        o.visible_shadow=False


def rubble(at,diameter,throw,height,mat,n=14,seed=27):
    rand=Random(seed)
    for i in range(n):
        a=tau*i/n+rand.uniform(-.15,.15)
        u=rand.uniform(.23,1)
        p=V(at)+V((cos(a)*throw*u,sin(a)*throw*u,height*rand.random()**2))
        h=rand.uniform(.19,1)*diameter
        slab(p,h*.69,h,seed+i,mat)


def hangar(at,k,material,lean=0):
    """Split gate on the spaceport perimeter."""
    a,b,c,d=material
    start=set(bpy.data.objects)
    for s in [-1,1]:
        x=s*2.15
        block((x,.3,2.65),(1.74,1.92,5.33),a,.128)
        block((x,-.73,2.74),(1.43,.48,5.28),c,.079)
        for i in range(4):
            block((x,-.989,.72+i*1.26),(1.33,.22,1.19),b,.046)
            block((x-s*.49,-1.106,.84+i*1.26),(.039,.04,.72),d)
        beam((s*.94,0,3.71),(x,0,5.23),(.73,.76),c,.03)
        for j in range(3):
            block((s*(1.43+j*.38),-1.088,4.97),(.264,.071,.077),d)
        block((s*4.9,.41,1.7),(4.2,1.4,3.4),a,.09)
        for j in range(4):
            block((s*4.9,-.311,j*.67+.5),(4.21,.14,.46),b,.024)
    block((0,.62,4.81),(4.46,1.41,1.22),a,.116)
    for i in range(8):block((0,.48,i*.47), (2.81,.41,.411),a,.018)
    block((0,.19,3.96),(1.53,.21,.109),d)
    door=group(set(bpy.data.objects)-start,(0,0,0),(0,0,lean),'Pressure gate')
    door.scale=(k,)*3
    door.location=at


def box(at,size,materials,rot=(0,0,0),tint=False):
    a,b,c,d=materials
    p=V(at)
    x,y,z=size
    build=set(bpy.data.objects)
    block(p,size,a,min(size)*.055,'Cargo')
    for s in [-1,1]:
        block(p+V((0,0,s*z*.42)),(1.05*x,1.03*y,.084*z),c,.013)
        block(p+V((.415*x*s,0,0)),(x*.085,1.064*y,1.046*z),b,.024)
        for j in (-1,1):
            block(p+V((x*.414*s,-.539*y,j*z*.42)),(x*.059,.035*y,.094*z),c,.009)
        block(p+V((x*s*.505,0,0)),(.036*x,y*.64,z*.54),c,.014)
        for j in range(6):
            block(p+V((x*s*.53,0,(j-2.5)*z*.085)),(.047*x,y*.57,z*.037),a)
    block(p+V((0,-y*.51,0)),(x*.654,.054*y,z*.69),c,.011)
    for j in range(5):block(p+V(((j-2)*x*.127,-y*.549,0)),(.094*x,.053*y,z*.568),a,.007)
    block(p+V((0,-y*.58,.212*z)),(.184*x,.02*y,.032*z),d)
    pieces=set(bpy.data.objects)-build
    if tint:
        for o in pieces:detail(o)
    return group(pieces,p,rot,'Armoured freight case')


def portrait(h,focus_joint,roll,rise,lens,width=1.11,height=1.43,x=0,y=.016,stop=1.62):
    p=joint(h,focus_joint) if isinstance(focus_joint,str) else V(focus_joint)
    return framing([h],width,height,rise,roll,lens,x,y,look=p,stop=stop)
