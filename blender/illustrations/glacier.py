"""One set of tracks. Glacendra drives her glaive through a breaking ice sheet."""
from .shot import points,frame,focus,turn,joint,project,V,D
from .cast import ice_lance
from .sets import *
from math import tau,sqrt
from mathutils.noise import fractal
import numpy as np


def prism(at,vector,radius,mats,ran,spin=0):
    direction=V(vector)
    turn=V((0,0,1)).rotation_difference(direction.normalized())
    size=direction.length
    v=[]
    n=5
    for extent,k in [(0,.6),(.27,1),(.79,.69)]:
        for i in range(n):
            a=i*tau/n+spin
            loc=V((k*radius*cos(a),k*radius*sin(a),size*extent*ran.uniform(.87,1.04)))
            v.append(V(at)+turn@loc)
    v.append(V(at)+direction)
    faces=[tuple(reversed(range(n)))]
    for i in range(n):
        j=(i+1)%n
        faces.extend([(i,j,j+n,i+n),(i+n,j+n,j+2*n,i+2*n),(i+2*n,j+2*n,3*n)])
    o=mesh(v,faces,mats[0],False,'Cracking ice')
    for m in mats[1:]:o.data.materials.append(m)
    for i,p in enumerate(o.data.polygons):
        p.material_index=ran.choice([0,0,0,1,2] if i%3 else [1,1,2])
    return o


def deep_fault(path):
    # Vary the width of the exposed face and grow hairline cracks from the joints.
    ice=solid('#141a2b',.14,.41)
    pool=solid('#0a3f66',.32,.57,glow='#037bdb',power=.57)
    pale=solid('#6abbec',.16,.38,glow='#1cf5ff',power=1.52)
    lip=shine('#b9f8ff',2.36)
    rand=Random(71)
    def seam(line,base,light):
        m=len(line)
        bottom=[]
        for j,pt in enumerate(line):
            along=(line[min(m-1,j+1)]-line[max(0,j-1)]).normalized()
            across=V((-along.y,along.x,0))
            depth=base*(1-j/m)**.77*rand.uniform(.36,1.38)
            for step,z in ((-1,.011),(-.64,.003),(-.26,.001),(.711,.014),(1,.021)):
                bottom.append(pt+across*depth*step+V((0,0,z)))
        for col,mat in enumerate((ice,pool,pale if light else pool,lip if light else pale)):
            faces=[(j,j+5,j+6,j+1) for j in range(col,len(bottom)-5,5)]
            o=mesh(bottom,faces,mat,False,'Depth in the ice')
            o['spot colour']=True
    line=[path[0]]
    for a,b in zip(path,path[1:]):
        for f in [.37,.74]:
            line.append(a.lerp(b,f)+V((rand.uniform(-.036,.036),rand.uniform(-.072,.072),0)))
        line.append(b)
    seam(line,.095,True)
    for n in (2,7,8,11,13,17,20,24):
        trail=[line[n]]
        side=1 if n%2 else -1
        angle=rand.uniform(.42,1.54)*side
        for _ in range(rand.choice([4,6,8])):
            angle+=rand.uniform(-.72,.65)
            trail.append(trail[-1]+V((cos(angle),sin(angle),0))*rand.uniform(.082,.29))
        seam(trail,rand.uniform(.019,.052),n%3!=1)
        branch=[trail[2]]
        for _ in range(3):
            branch.append(branch[-1]+V((rand.uniform(.09,.21),side*rand.uniform(-.023,.1),0)))
        seam(branch,.018,False)


def fracture(point,ran,deep=False):
    # The seam has a deep black lip, a blue subsurface core and a thin edge of froth.
    colors=[solid('#091a30',.3),shine('#03adff',.896),shine('#8bfaff',3.38)]
    pieces=[solid('#337cad',.21,.31),solid('#d7f2fc',.31,.13),solid('#2080b5',.31,.34,glow='#22c5e5',power=.26)]
    for i in range(9):
        line=[V(point)]
        angle=tau*(i+.33)/9
        h=ran.uniform(.28,.69)
        for j in range(9):
            angle+=ran.uniform(-.64,.66)
            line.append(line[-1]+V((cos(angle),sin(angle),0))*h*ran.uniform(.5,1.23))
        for k,mat in enumerate(colors):
            offset=(k-1)*.017
            verts=[]
            for j,p in enumerate(line):
                thickness=ran.uniform(.028,.073)*(1-j/10)**1.7*(1 if k==0 else .43 if k==1 else .14)
                for scale in [-1,1]:verts.append(p+V((sin(angle),-cos(angle),0))*(thickness*scale+offset)+V((0,0,.005*k)))
            mesh(verts,[(i,i+1,i+3,i+2) for i in range(0,len(verts)-2,2)],mat,False,'Crack')
    for i in range(47):
        a=ran.uniform(0,tau)
        height=ran.uniform(.24,1)**1.7
        direction=V((cos(a),sin(a),ran.uniform(.24,2.2))).normalized()
        p=V(point)+V((cos(a),sin(a),0))*ran.uniform(.16,.89)
        if i%2:
            p+=direction*ran.uniform(.15,1.2)
            height*=.29
        chip=prism(p,direction*height,height*ran.uniform(.063,.163),pieces,ran,a)
        chip['spot colour']=True
    # Let a single fault carry the eye from the blade to the lower right corner.
    front=V(point)
    where=[front]
    for dx,dy in [(.39,.03),(.64,-.31),(.28,.084),(.71,-.38),(.76,.26),(.39,-.078),(.16,.013),(.69,.23),(.88,.22),(.95,-.06)]:
        front=front+V((dx,dy,0))
        where.append(front)
    if deep:deep_fault(where)
    for dot,d in [] if deep else [(2,-1),(4,1),(5,-1),(6,1),(7,-1)]:
        p=where[dot]
        q=p+V((.233,d*.34,0))
        u=q+V((.34,d*.16,0))
        for flip in (1,-1):
            trail=tube([p,q,u,u+V((.27,d*flip*.22,0))],[.025,.018,.009,.002],shine('#52dfff',2.9),7)
            trail['spot colour']=True
    for size,tint,lift in [] if deep else [(.058,shine('#03669f',1.35),.011),(.031,shine('#47edff',3.5),.015),(.009,shine('#ffffff',5),.018)]:
        stroke=[]
        for i,p in enumerate(where):
            w=size*(1-.085*i)
            stroke.extend([p+V((.14*w,-w,lift)),p+V((-.14*w,w,lift))])
        line=mesh(stroke,[(i,i+2,i+3,i+1) for i in range(0,len(stroke)-2,2)],tint,False,'Fissure')
        line['spot colour']=True
    white=shine('#edffff',6)
    glint(point+V((.015,-.12,.18)),.47,white,-12)
    for k in range(7):
        a=k*tau/7
        p=V(point)+V((cos(a),sin(a),ran.uniform(.1,1)))*ran.uniform(.28,.92)
        glint(p,ran.uniform(.026,.085),white,15)


def ranges(y,base,height,seed,slate,snow):
    r=Random(seed)
    m1=solid(slate,.55)
    m2=solid(snow,.77)
    m3=solid('#b3d5e6')
    # Hand-shaped fault lines on the lit side of each peak.
    for j in range(26):
        x=(j-13)*y*.117
        top=V((x+r.uniform(-2,2),y,base+r.uniform(.37,1)*height))
        verts=[top];width=y*r.uniform(.081,.215)
        for row in range(1,6):
            for i in range(19):
                a=2*pi*i/19
                k=row/5*r.uniform(.8,1.12)
                verts.append(V((x+width*k*cos(a),y+width*k*sin(a),top.z-(top.z+1)*k)))
        faces=[];which=[]
        for i in range(19):
            k=(i+1)%19
            faces.append((0,k+1,i+1));which.append(1)
            for t in range(4):
                a,b=1+19*t+i,1+19*t+k
                faces.extend([(a,b,a+19),(a+19,b,b+19)])
                which.extend([1 if t==0 and i%3 else 0,r.choice([0,0,1]) if t<2 else 0])
        mountain=mesh(verts,faces,m1,False,'Split peak')
        mountain.data.materials.append(m2)
        mountain.data.materials.append(m3)
        for index,poly in enumerate(mountain.data.polygons):poly.material_index=which[index]


def mountain_wind():
    # Rows of pines recede from the wind on the high ground.
    r=Random(48)
    green=solid('#253448',.64)
    snow=solid('#90a6b4',.72)
    for i in range(90):
        x=r.choice([-1,1])*r.uniform(4.62,14)
        y=r.uniform(7,16)
        height=r.uniform(.76,3.85)
        w=height*.109
        for a,k in enumerate([.61,.45,.33,.24,.13]):
            base=height*(.36+a*.125)
            lathe('Needles',(x,y,base),[(w*k*1.67,0),(w*k*.78,height*.14),(.0,height*.39)],green,7,smooth=False)
            lathe('Frost',(x,y,base+.14*height),[(w*k*.91,0),(.0,height*.28)],snow,7,smooth=False)
    for j in range(13):
        y=r.uniform(9.2,15.2)
        veil=shine('#c0d3ea',1.6,r.uniform(.018,.091))
        fog=bead((r.uniform(-4,4),y,r.uniform(.9,3.13)),(9.31,.58,r.uniform(.47,1.26)),veil,n=28)
        fog.visible_shadow=False
    for i in range(5):
        x=r.uniform(-2.6,3.5)
        y=r.uniform(-.22,5)
        z=r.uniform(.18,.41)
        steam=shine('#c1efff',1.2,.043)
        bead((x,y,z),(1.91,.33,.05),steam).visible_shadow=False


def have_pass(low=False):
    far_sky('#774561','#021443',(.455,'#ffe8c8'),3.8)
    ranges(38,-.5,15,8,'#457caa','#fae4cb')
    ranges(23,-.4,7.5,17,'#1d486b','#aed5f4')
    cliff=patina('Basalt','#14314b','#365273',3,.63)
    snow=patina('Snow','#d0e9ff','#ffffff',2,.82)
    r=Random(479)
    for side in (-1,1):
        for j in range(38):
            x=side*r.uniform(3.7,7.6)
            y=r.uniform(-1.2,15)
            h=r.uniform(.1,1.08)+.45*max(abs(x)-4,0)
            if abs(x)>5:h*=1.69
            a=r.uniform(.24,.97)
            prism((x,y,-.18),(side*r.uniform(-.7,.7),r.uniform(-.5,.5),h),a,[cliff,cliff,snow],r,r.random()*9)
    bridge(cliff,snow,low)
    drifts(snow)
    mountain_wind()


def reinforce(h,hit):
    from .cast import shaft
    xyz=shaft(h)
    wrist=joint(h,'hand.R')
    axis=(wrist-hit).normalized()
    projection=(xyz-np.array(hit))@np.array(axis)
    tube_pts=xyz[(projection>1.83)&(projection<2.39)]
    if len(tube_pts)<8:return
    mean=tube_pts.mean(0)
    _,axes=np.linalg.eigh(np.cov(tube_pts.T))
    axis=V(axes[:,2])
    if axis.z<0:axis.negate()
    start=V(mean)-axis*.74
    end=V(mean)+axis*.60
    tube([start,end],.061,solid('#741429',.42,.2),20)
    tangent=axis.cross(V((0,0,1))).normalized()
    normal=axis.cross(tangent)
    lines=solid('#d3ecff',.25,.60,glow='#70d7ff',power=.87)
    for j in range(5):
        p=start.lerp(end,.06+.21*j)
        tube([p,p+axis*.065],.063,lines,22)
    for j in [-1,1]:
        v=V((j*.04,-.03,.01))
        v=(v-axis*axis.dot(v)).normalized()*.055
        tube([start+v,end+v],.012,lines,10)
    glint(start+V((0,-.062,0)),.115,shine('#e4fdff',4.7),angle=-7)


def breaking(i):
    h,cam,hit=ice_lance(i)
    separate=i>=7
    deep=i>=6
    if deep:i=5
    rise,roll,lens=[(9,-14,47),(5,-20,42),(15,5,34),(12,-13,42),(10,1,41),(7,-12,36)][i]
    cam=frame(h,1.116,1.206,rise=rise,roll=roll,lens=lens,y=.073,x=.027)
    bpy.context.scene.view_settings.exposure=-.70
    bpy.context.scene.view_settings.look='AgX - Very High Contrast'
    focus(cam,joint(h,'head'),.73)
    print('DRAFT pose',project(joint(h,'head')),project(hit),cam.location,flush=True)
    ink(h,'#111b3a',.92)
    have_pass(separate)
    shelf=patina('Frozen lake','#07172f','#183553',2.4,.25,.24,(1,2,1),.014)
    block((0,6,-.224),(28,37,.432),shelf)
    r=Random(61)
    flakes=solid('#c5e6ef',.86,glow='#cae7ff',power=.57)
    for j in range(480):
        x=r.uniform(-6,6)
        y=r.uniform(-4.3,7)
        z=r.uniform(.2,8.45)
        q=r.uniform(.003,.026)*(1.3 if y< -3 else 1)
        a=bead((x,y,z),(q,q*.82,q*1.6),flakes,n=6)
        a.rotation_euler=(.2,1.18,.12)
        a.visible_shadow=False
    for side in [-1,1]:
        for i in range(102):
            cx=side*r.uniform(2.77,5.7)
            cy=r.uniform(-4.02,10.2)
            prism((cx,cy,-.032),(r.uniform(-.11,.11),r.uniform(-.06,.04),r.uniform(.047,.23)),
                r.uniform(.086,.35),[shelf,shelf,flakes],r,r.random()*5)
    for foot in ('ffoot.L','ffoot.R','hfoot.L','hfoot.R'):
        p=joint(h,foot,1)
        for i in range(29):
            t=r.random()
            at=p+V((t*.67+r.uniform(-.1,.1),t*.69+r.uniform(-.06,.06),.012+t*r.uniform(0,.31)))
            at.z=max(.021,at.z)
            bead(at,(.011+t*.032,.018+t*.022,.011+t*.017),flakes,n=6)
    start=set(bpy.data.objects)
    fracture(hit,r,deep)
    gl=next((m for m in bpy.data.materials if m.name.startswith('glow')),None)
    if gl:
        for p in gl.node_tree.nodes:
            if p.type=='BSDF_PRINCIPLED':p.inputs['Emission Strength'].default_value=.4
    accent=set(bpy.data.objects)-start
    start=set(bpy.data.objects)
    reinforce(h,hit)
    for o in set(bpy.data.objects)-start:o['spot colour']=True
    lamp('POINT',hit+V((0,.08,.25)),'#03baff',.62,size=.21)
    lamp('AREA',hit+V((-.32,.41,.29)),'#00dfff',.84,to=(0,0,3),size=1.32)
    lamp('SUN',(-8,5,7),'#ffba98',5.69,to=(0,0,0),size=.75)
    lamp('AREA',(4.1,2.72,6.3),'#bbfcff',15.2,to=(0,0,3),size=3)
    lamp('AREA',(-4.4,-4.2,5.3),'#fff2d2',8.15,to=(0,0,2.54),size=1.84)
    lamp('AREA',(2.4,-4.8,2.42),'#507aff',3.8,to=(0,0,3.1),size=3)
    lamp('SPOT',(-2.9,-3.7,4.5),'#9ce5ff',9.0,to=joint(h,'head'),size=.49,angle=22,blend=.8)
    lamp('SPOT',hit+V((0,-.56,.91)),'#10ceff',16.72,to=joint(h,'head'),size=.25,angle=40,blend=.68)['spot colour']=True
    return h['body']+[o for o in accent if o.name.startswith(('Cracking ice','Glint')) and
                      all(abs(project(o.matrix_world@V(v))[0])<.58 and abs(project(o.matrix_world@V(v))[1])<.76 for v in o.bound_box)]


def bridge(stone,snow,low=False):
    # A ruined mountain road on the far shore.
    r=Random(475)
    shadow=patina('Carved ashlar','#22324d','#354354',2,.64)
    for span in range(-3,4):
        if span==0:continue
        x=span*3.45-1.03
        y=12+.17*x
        z=(.73 if low else 2.12)+.034*x
        tower=span in (-1,2)
        for side in [-1,1]:
            col=x+side*1.72
            block((col,y,z*.51),(.73,1.1,z*1.07),stone,.049,'Carry the arch')
            for shelf in (.67,z-.12,z+.14):
                block((col,y,shelf),(.92,1.18,.114),shadow,.018)
        for j in range(24):
            angle=pi*(j+.5)/24
            at=V((x+cos(angle)*1.55,y,z+sin(angle)*1.55))
            block(at,(.243,.92,.537),r.choice((stone,shadow)),.014,'Keystone',(0,90-angle*180/pi,0))
            height=z+1.874-at.z
            if height>.24:
                block((at.x,at.y,at.z+height*.5),(.22,.876,height),stone)
        for j in (-1,1):
            block((x,y+j*.48,z+1.90),(3.57,.21,.22),stone,.016)
            block((x,y+j*.48,z+2.038),(3.57,.27,.067),snow,.026)
        if tower:
            z+=2.08
            at=x+1.69
            for x1 in [at-.17,at+.28,at+.93]:
                k=r.uniform(.28,.77)
                lathe('Gate',(x1,y,z-.42),[(.51,-.28),(.38,.12),(.33,1+k),(.43,1.1+k),(.39,1.24+k)],shadow,12,smooth=False)
                lathe('Roof',(x1,y,z+1.24+k),[(.49,0),(.17,.62),(.054,1.27),(.0,1.63)],stone,9,smooth=False)
                for n in (-1,0,1):
                    block((x1+n*.17,y-.344,z+.98),(.048,.041,.328),snow)


def drifts(material):
    for side in [-1,1]:
        pts=[]
        for j in range(110):
            y=-5+j*.171
            for i in range(27):
                x=2.98+i*.132+.48*sin(y*.7)+.15*sin(y*1.2)
                z=.075*(i-3)+fractal(V((x*1.36,y*1.3,side)),.93,2.3,5)*(.039+.033*i)
                pts.append((side*x,y,z))
        faces=[(a,a+1,a+28,a+27) for a in range(27*109) if a%27<26]
        mesh(pts,faces if side>0 else [f[::-1] for f in faces],material,True,'Snow blown against the bank')
