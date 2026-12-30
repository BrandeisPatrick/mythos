"""The old observatory is an instrument for measuring loops. It registers one fewer than it did."""
import math
from .studio import *


def orrery(n):
    r=Random(11+n)
    iron=patina('Oxidized iron','#060d17','#152b45',6,.36,.38)
    stone=patina('Tiles','#15243a','#526477',4,.29,.67)
    brass=metal('#c48430',.33)
    lines=shine('#543dcd',.64)
    far_sky('#291335','#0c1423',(.39,'#725ac7'),1.52)
    for ix in range(-5,6):
        for iy in range(-4,10):
            block((ix*.94,iy*.94,-.068),(.924,.924,.121),stone,.013)
    for j in range(8):
        radius=.31+j*.227
        hoop((0,0,.007),radius,.007,brass if j%3 else lines,n=80)
        for k in range(28):
            a=k*tau/28+.36*j
            tick=V((sin(a),cos(a),0))
            beam(tick*radius,tick*(radius+.045+.042*(k%3==0)),(.008,.01),brass)
    side=(-1)**n
    # The wheel behind the subject remains stationary. Only its little balance weights fall.
    pivot=V((-side*1.31,4.88,3.43))
    for k in range(6):
        hoop(pivot,2.43+.31*k,.047 if k%3 else .105,iron if k%2 else brass,(90,0,0),n=84)
    for j in range(84):
        a=j*tau/84
        v=V((cos(a),0,sin(a)))
        beam(pivot+v*2.7,pivot+v*(3.31 if j%7 else 3.61),(.044,.064),brass)
        if j%7==0:bead(pivot+v*3.81,.083,lines)
    for s in (-1,1):
        for k in range(7):
            p=V((s*3.05,1+k*1.91,0))
            shaft(p,.31,r.uniform(3,8),r,iron,brass,lines)
    # Orbits and navigational marks carved into the dome.
    for k in range(19):
        a=V((r.uniform(-11,13),r.uniform(8,14),r.uniform(1.46,8.92)))
        for j in range(r.randint(4,7)):
            b=a+V((r.uniform(-.24,.96),r.uniform(.04,.29),r.uniform(-1,1)))
            bead(a,r.uniform(.03,.077),lines,n=8)
            tube([a,b],.013,lines,5)
            a=b
    return iron,brass,lines


def shaft(p,r,h,seed,iron,brass,lines):
    disk(p+V((0,0,h*.5)),r,h,iron,n=12)
    for j in range(4):
        z=h*(j+1)/4
        disk(p+V((0,0,z)),r*1.27,.16,brass,n=12)
    hoop(p+V((0,0,h+.49)),r*1.46,.031,brass,(90,0,0))
    bead(p+V((0,0,h+.49)),.096,lines)


def loosen(i):
    if i>=19:return unbind(i-19)
    # Follow the open jaw lifting away from its tail. Let the thread carry just the last scale.
    key,t,yaw,tilt,rise,roll,lens=[
        ('catenyx',12,9,17,14,-17,36),('catenyx',23,-41,12,18,21,50),
        ('trefyrn',18,19,4,-9,10,37),('trefyrn',22,-28,0,26,-13,47),
        ('catenyx',8,0,8,22,12,41),('catenyx',15,-12,34,7,-19,47),
        ('trefyrn',17,-21,26,4,-19,46),('trefyrn',21,-39,-24,14,-4,47),
        ('catenyx',13,21,9,38,15,43),('trefyrn',13,-17,9,24,-31,36),
        ('trefyrn',14,-15,3,27,-15,44),('catenyx',12,-18,2,16,-24,39),
        ('trefyrn',16,-29,0,28,-36,39),('trefyrn',13,22,0,33,51,52),('trefyrn',25,29,7,-12,-46,41),
        ('trefyrn',16,-31,2,29,-38,42),('trefyrn',15,-24,3,26,-27,41),('trefyrn',17,-36,7,22,-47,49),('trefyrn',17,-36,7,22,-47,49)][i]
    h=hero_at(key,'untie',t,yaw,(0,0,.31),tilt=(tilt,0),angles=[('head',-8,7,9),('jaw',7,0,0)])
    if i>=10:
        turn(h,'head',x=-22,z=17)
    elif i>=5:
        turn(h,'head',x=7,z=-5)
    if i>=15:
        turn(h,'head',x=7,z=-10)
    head=joint(h,'head')
    eyeline=joint(h,'head',1)
    tail=joint(h,'aE') if i>=10 else joint(h,'aZ',1)
    cam=framing([h],1.126,1.384,rise,roll,lens,x=-.003 if i>=15 else .018,y=.018 if i>=18 else .071 if i>=15 else .021,look=head,stop=2.74)
    print('DRAFT',key,project(head),project(eyeline),project(tail))
    orrery(i)
    light=shine('#6eeeff',3.61)
    white=shine('#dffbff',7.06)
    glow=shine('#6183ff',1.75,.47)
    rope=(eyeline+tail)*.5
    direction=V((.12,-.096,.4))
    for j in () if i>=10 else (-1,0,1):
        stroke(tail,rope+V((.09*j,-.27,.23*j)),eyeline,.005 if j else .021,white if j==0 else light)
    burst(tail,(0,0,.38),light,.22,.38,9)
    for j in range(2):
        glint(tail+V((0,-.143,.0)),.17 if j else .251,light if j else glow,angle=-13)
    detail(lamp('POINT',tail+V((-.124,-.112,.158)),'#55dfff',.41 if i>=10 else 1.37,size=.29))
    detail(lamp('POINT',eyeline+V((-.042,-.236,.125)),'#c4c6ff',.081 if i>=10 else .87,size=.23))
    body_light(head,2.39,'#985aff',key='#d5ebff',ev=-1.24 if i>=5 else -.68)
    if i>=10:
        unspool(h,tail,cam,eyeline,i)
    elif i>=5:
        pulse=shine('#1beeee',2.91)
        cold=shine('#2e62ec',2.18)
        knot=joint(h,'a1')
        chain=sorted((n for n in h['rig'].pose.bones.keys() if n[0]=='a' and n[1:].isdigit()),key=lambda n:int(n[1:]))
        pins=[joint(h,n) for n in chain]
        # The path is taken from the actual vertebrae along one of the coils.
        for j in range(3):
            color=light if j==1 else cold
            glow=pins[:]
            for k in range(len(pins)):
                a=pins[min(k+1,len(pins)-1)]-pins[max(k-1,0)]
                lateral=a.cross(cam.location-pins[k]).normalized()
                glow[k]+=lateral*(.156+j*.041)+V((0,.042,.024*j))
            detail(tube(glow,[.001+(.012 if j==1 else .006)*sin(pi*t)**.74 for t in np.linspace(0,1,len(pins))],color,5))
        p=tail.lerp(eyeline,.1)
        a=(tail-pins[-1]).normalized()
        # A narrow bright band travels the last inches of the tip as it slips free.
        for n in range(4):
            ring=detail(hoop(p+a*(n-.2)*.063,.167+n*.014,.014 if n==1 else .006,pulse))
            ring.rotation_euler=a.to_track_quat('Z','X').to_euler()
        burst(p,-a,white,.18,.56,14)
        detail(lamp('POINT',p+V((-.016,-.238,.097)),'#13ffd0',1.65,size=.18))
    if i>=15:broken_shackle(cam,tail,h,i)
    return bodies(h)


def broken_shackle(cam,tail,h,take):
    # Matched halves of a brass cuff separate at the open end of the loop.
    brass=patina('Cuff','#ae5435','#f6cd69',5,.25,.66,(1,1,1),.008)
    ice=shine('#deffff',3.7)
    start=joint(h,'a0')
    along=(start-tail).normalized()
    u=along.cross(V((0,-1,0))).normalized()
    v=along.cross(u)
    for side in [-1,1]:
        center=tail+u*side*(.213 if take>=18 else .159)
        for segment in range(10):
            a=(segment/10-.5)*pi
            b=a+.1*pi
            vector=(u*cos(a)+v*sin(a))*side
            after=(u*cos(b)+v*sin(b))*side
            p=center+vector*.225
            q=center+after*.225
            for shift in (-.054,.054):
                detail(tube([p+shift*along,q+shift*along],.018,brass,7))
            detail(mesh([p-.052*along,q-.052*along,q+.052*along,p+.052*along],[(0,1,2,3)],brass,False,'Clasp'))
            if segment%3==0:detail(bead(p,.035,brass,n=9))
        detail(glint(center+u*side*.257,.114,ice,angle=4))
    detail(lamp('POINT',tail+V((0,-.4,.12)),'#ffca4e',.38,size=.24))
    bpy.context.scene.view_settings.exposure=-1.72 if take>=18 else -1.54


def unspool(h,tail,cam,eye,take):
    # The tapered end, aE, is the last point of the running line. Follow it out of the open loop.
    start=joint(h,'a0')
    k=tail.lerp(start,.5)
    k.y+=.24
    k.z+=.41
    ink=shine('#1849e6',2.42,.58)
    glow=shine('#40ffd8',2.85,.79)
    core=shine('#e2ffcf',4.16)
    direction=(start-tail).normalized()
    segment=tail.lerp(k,.12)
    for j in range(4):
        ring=detail(hoop(tail+direction*.052*j,.216-j*.034,.013 if j==2 else .006,glow))
        ring.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
    for i in (-1,0,1):
        stroke(tail,k+V((i*.17,0,-i*.15)),start,.009 if i else .026,core if i==0 else ink)
    burst(segment,-direction,core,.14,.42,9 if take>=18 else 19)
    detail(lamp('POINT',tail+V((0,-.18,.16)),'#03efbb',1.02,size=.15))
    detail(lamp('SPOT',tail+V((.08,0,.27)),'#2bbaff',3.86,to=eye,size=.22,angle=59,blend=.72))
    # Fine concentric lines in the floor reflect the change of the instrument.
    for i in range(6):
        rr=.87+i*.064
        angle=i*pi/3
        p=V((tail.x,tail.y,.046))
        path=[p+rr*V((cos(q),sin(q),0)) for q in np.linspace(angle,angle+pi*.6,24)]
        detail(tube(path,.006 if i%2 else .021,ink if i%2 else glow,6))


def unbind(i):
    # Two single-loop cards regain separate bodies as the linked pair comes undone.
    t,yaw,bend,separation,angle,rise,roll,reverse=[
        (9,28,21,1.39,51,6,4,False),(5,42,12,1.54,21,17,14,False),
        (14,12,39,1.27,72,17,28,True),(12,66,31,1.50,49,31,-10,False),
        (3,37,18,1.41,27,14,-21,False),
        (12,29,41,1.35,35,8,-14,False),(16,17,58,1.41,27,4,-23,False),
        (13,38,47,1.49,31,19,11,False),(11,43,16,1.57,21,10,-23,False),(14,32,8,1.41,41,7,12,True),
        (14,21,52,1.81,58,3,1,False),(13,47,56,1.73,41,3,3,False),
        (14,17,77,1.59,48,2,9,False),(16,22,42,1.68,58,-5,-18,False),
        (15,10,54,1.64,68,9,-13,False),
        (14,38,62,2.24,44,4,-8,False),(14,45,59,2.33,46,4,-12,False),
        (14,42,81,2.22,52,3,-9,False),(14,44,68,2.34,43,0,-19,False),
        (16,47,45,2.18,42,1,-25,False),(16,36,57,2.39,34,-7,-23,False),
        (17,42,52,2.39,46,2,-17,False),(16,46,23,2.45,39,1,-33,False),
        (16,47,45,2.18,42,1,-25,False),
        (16,49,36,1.77,45,-2,-24,False),(15,47,37,1.59,51,0,-33,False),
        (17,39,38,1.84,54,-3,-27,False),(15,52,47,1.68,49,1,-18,False),(16,37,49,2.34,42,2,-24,False),(16,42,45,2.48,46,3,-18,False),(17,39,38,2.42,54,-3,-27,False)][i]
    a=hero_at('torulon','untie',t,yaw,tilt=(angle,0))
    b=hero_at('torulon','untie',t,yaw if i>=5 else -yaw,tilt=(angle if i>=5 else -angle,0))
    for k,h in enumerate([a,b]):
        turn(h,'head',x=(11 if i>=5 else -12 if k==0 else 11),z=(19 if i>=5 else -15 if k==1 else 7))
        turn(h,'jaw',x=16)
        axis=V((0,-1,0))
        delta=(joint(h,'head')-joint(h,'aE'))
        # Rotate around the lens until the two heads fly away from each other, the loose tips inside.
        desired=(90-bend if k==0 else -90-bend)*pi/180
        now=math.atan2(delta.z,delta.x)
        from mathutils import Quaternion
        root=h['root']
        root.rotation_mode='QUATERNION'
        root.rotation_quaternion=Quaternion(axis,desired-now)@root.rotation_quaternion
        refresh()
    upper,lower=(b,a) if reverse else (a,b)
    for k,h in [(1,upper),(-1,lower)]:
        place(h,k*(.059 if i>=5 else .23),k*.21,0)
        center=V((points(h).min(0)+points(h).max(0))*.5)
        move(h,(0,0,2.51+separation*k*.56-center.z))
        if i>=5:
            theta=(1 if k>0 else -1)*.24
            turn(h,'head',z=theta*57)
    if i>=19:
        move(b,(-.196,.06,-.071))
        turn(b,'head',x=-7,z=-17)
    if i>=24:
        # Offset the performers in depth to leave a final crossing as the tails pull free.
        move(a,(-.082,-.26,.042))
        move(b,(.098,.27,.003))
        turn(a,'head',x=-11,z=-13)
        turn(b,'head',x=-14,z=16)
    s,t=[joint(h,'aE') for h in (a,b)]
    cross=s.lerp(t,.5)
    cam=framing([a,b],1.121,1.407 if i in (19,23) else 1.482 if i>=15 else 1.501,rise,roll,47,x=0,y=0,look=cross,stop=2.29)
    print('DRAFT two',project(s),project(t),project(joint(a,'head')),project(joint(b,'head')))
    orrery(i)
    pulse=shine('#ffe377',5.7)
    core=shine('#e2fffb',4.2)
    if i>=15:cross=V((-.098,-.72,2.45)) if i>=19 else V((0,-1.31,2.51))
    if i>=24:
        links=[cross+V((.31*sin(a),-.16-.12*cos(a),.193*sin(a*2))) for a in np.linspace(.32,2*pi-.33,72)]
        feather_paths(links,.032,shine('#ffac13',3.5),2)
    for k,p in enumerate((s,t)):
        q=cross if i>=23 else p.lerp(cross,.82)
        for off in (0,1,-1):
            ctrl=p.lerp(q,.47)+V((.141*(-1)**k,.026,.117*off))
            stroke(p,ctrl,q,(.034 if not off else .018) if i==23 else (.022 if not off else .014),pulse if off else core)
    if 10<=i<=23:
        # Broken links fly out from the centre. A warm light catches the two free ends.
        brass=patina('Broken catch','#e45b0e','#fcbd18',5,.29,.73)
        if i<15:cross=(V((0,0,2.51))*.59+cross*.41)
        for sign in (-1,1):
            p=cross+V((.18*sign,-.17,.097*sign))
            if i>=19:
                p+=V((.014,.127,sign*.057))
            for segment in range(8):
                angle=(segment/8-.5)*pi
                t=angle+pi/8
                p1=p+V((sign*cos(angle)*.27,0,.28*sin(angle)))
                p2=p+V((sign*cos(t)*.27,0,.28*sin(t)))
                detail(tube([p1,p2],.061 if i>=19 else .043,brass,8))
                if segment%2==0:detail(bead(p1,.048,brass,n=8))
        detail(lamp('POINT',cross+V((0,-.56,.04)),'#ffae32',.37 if i>=19 else 1.71,size=.31))
    detail(glint(cross,.25 if i==23 else .35,core,-17))
    burst(cross,(0,0,0),pulse,.21,.517,8 if i==23 else 12)
    detail(lamp('POINT',cross,'#56defe',2.37,size=.37))
    body_light(cross,2.82,'#9854ff',key='#ddedff',ev=-1.87 if i>=19 else -1.39 if i>=15 else -1.06)
    return bodies(a,b)


scenes={'way_topology':loosen}
