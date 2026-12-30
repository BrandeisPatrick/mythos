"""Orbital Dock. It takes a strong magnet to keep a station from flying apart."""
from .machines_bench import *


def vault():
    far_sky('#333d5c','#16192b',(.51,'#b8d0dc'),2.7)
    return alloy(),shine('#38d3ff',6.16),metal('#d46c26',.27)


def cold(p,s,side=1,ev=-1.04):
    body_light(p,s,'#5fd4ff',key='#f3f6ff',reach=side,ev=ev)
    lamp('AREA',V(p)+V((.31,.97,.519))*s,'#96a5bd',1.43*s*s,to=p,size=s*2.22)


def streak(p,end,r,tint='#1bbfff',seed=27):
    begin=set(bpy.data.objects)
    bolt(p,end,tint,r,8.48,.33,2,seed,12)
    for o in set(bpy.data.objects)-begin:detail(o)


def bearings(p,r,n,steel):
    p=V(p)
    for j in range(n):
        a=tau*j/n
        detail(bead(p+V((cos(a),sin(a),0))*r,r*.061,steel,n=10))


def lathe_room(m,r,z,depth,segments=10):
    a,b,c,d=m
    for i in range(4):
        y=depth+i*r*.82
        p=V((0,y,z))
        for w,s,shade in [(r,.21,a),(r*.93,.094,b),(r*.91,.046,d)]:
            hoop(p,w,s,shade,(90,0,0),n=54)
        for j in range(segments):
            t=tau*j/segments
            at=p+V((cos(t),0,sin(t)))*r
            block(at,(.54,r*.51,.31),a,.047,rot=(0,-t*180/pi,0))
            beam(at,at+V((0,r*.82,0)),(.16,.269),b,.016)


def flurry(n):
    """The first magnet pulls an entire workshop off its pegs."""
    clip,t,yaw,rise,roll,lens=[
        ('idle',31,33,3,18,41),('summon',55,-29,9,-14,38),
        ('attack',17,-9,21,14,46),('idle',81,21,-6,-8,42)][n]
    h=hero_at('gaussel',clip,t,yaw,(0,0,.54),scale=1.62)
    portrait(h,'body',roll,rise,lens,width=1.036,height=1.247,y=.051)
    m,azure,copper=vault()
    a,b,c,d=m
    deck(0,m,angle=16)
    block((0,2.16,1.71),(12,.42,6.89),a)
    for i in range(13):
        x=i*.53-3.18
        block((x,1.93,1.87),(.482,.15,3.21),c,.022)
        for j in range(6):
            z=.49+j*.518
            block((x,1.85,z),(.413,.123,.434),b,.013)
            block((x,1.74,z+.08),(.29,.156,.057),a,.008)
    # The socket wrench is on its way up. Everything else is about to follow.
    p=V((-.88,-.226,.652))
    for i in range(2):
        start=set(bpy.data.objects)
        root=p+V((1.83*i,.38*(i%2),.18*i))
        block(root,(.109,.119,.754),b,.037)
        hoop(root+V((0,0,-.46)),.103,.037,b,(90,0,0),n=8)
        for s in [-1,1]:
            beam(root+V((0,0,.287)),root+V((.158*s,0,.491)),(.148,.12),b,.032)
            beam(root+V((s*.158,0,.478)),root+V((s*.158,0,.634)),(.127,.117),b,.027)
        group(set(bpy.data.objects)-start,root,(7,32-61*i,-12+25*i),'Loose spanner')
    rng=Random(21)
    for i in range(17):
        s=1 if i%2 else -1
        z=rng.uniform(.14,2.11)
        tip=V((s*(1.57-.19*z),rng.uniform(-.38,.44),z))
        if i%3==2:hoop(tip,.094,.039,b,(rng.randrange(20,87),0,0),n=6)
        else:
            v=V((s*.057,0,-.17))
            tube([tip,tip+v],.029,b,8)
            disk(tip,.059,.057,b,(0,s*14,0),n=6)
        if i%4==0:
            stroke(tip+V((.12*s,.28,-.64)),tip+V((.12*s,.12,-.29)),tip,.013,azure)
    for s in [-1,1]:
        streak(joint(h,'nut'),joint(h,'hair.L' if s==1 else 'hair.R'),.012,seed=16+s)
    flood(joint(h,'nut'),.075,'#37d5ff')
    cold((0,0,1.94),2.83,ev=-1.26)
    return bodies(h)


def hall(n):
    """Medusync glides by. Two isolated chronometers in a server hall agree at last."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',50,-41,-7,-19,41),('idle',66,32,7,16,46),
        ('attack',40,48,1,11,42),('summon',30,11,-11,14,38)][n]
    h=hero_at('medusync',clip,t,yaw,(0,0,.68),scale=1.21)
    portrait(h,'heart',roll,rise,lens,width=1.08,height=1.36)
    m,azure,copper=vault()
    a,b,c,d=m
    deck(0,m)
    for s in [-1,1]:
        for j in range(7):
            x=s*2.31
            y=.331+j*1.49
            block((x,y,1.78),(1.04,1.44,5.26),a,.074)
            for k in range(9):
                z=.189+k*.46
                block((s*1.79,y,z),(.12,1.24,.39),c,.012)
                block((s*1.71,y,z+.09),(.04,.94,.036),b)
                block((s*1.71,y-.444,z-.086),(.05,.093,.032),d)
            if j in (1,3):
                p=V((s*1.574,y-.71,2.69+.41*s))
                disk(p,.52,.09,b,(90,0,0))
                disk(p+V((0,-.061,0)),.479,.05,c,(90,0,0))
                for k in range(12):
                    angle=tau*k/12
                    q=p+V((.396*cos(angle),-.091,.396*sin(angle)))
                    block(q,(.052,.027,.052),d)
                for k in [.24,2.21]:
                    q=p+V((0,-.111,0))
                    beam(q,q+V((cos(k),0,sin(k)))*(.243 if k>1 else .371),(.038,.049),d)
                tip=joint(h,'thread'+str(1+s)+'_3')
                if j==1:stroke(tip,tip+V((s*.72,.83,-.41)),p,.023,azure)
        block((s*.96,4.8,4.54),(.09,14.71,.078),d)
    p=joint(h,'heart')
    flood(p+V((0,0,-.33)),.24,'#0cd3ff')
    cold((0,0,1.84),2.96,side=-1,ev=-1.16)
    return bodies(h)


def hoist(n):
    """Two poles on a flying crane lift an engine out of a flooded shaft."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',15,38,22,-11,47),('idle',21,-29,31,-9,43),
        ('attack',24,-13,21,19,42),('summon',24,28,19,21,45)][n]
    h=hero_at('coilopter',clip,t,yaw,(0,0,1.28),scale=.84)
    portrait(h,'hull',roll,rise,lens,width=1.114,height=1.08,y=.134)
    m,azure,copper=vault()
    a,b,c,d=m
    dark=patina('Water','#0a1729','#435164',7,.18,.24,(.96,1.67,.07),.031)
    block((0,0,-.26),(10,16,.51),dark)
    for s in [-1,1]:
        x=s*2.12
        for j in range(8):
            block((x,j-2.0,.19),(.94,.94,.41),a,.03)
            block((x,j-2.0,.41),(.21,.73,.048),d)
        for j in range(4):
            y=1.39+j*2.27
            block((x,y,1.9),(.33,.31,5.31),a,.04)
            beam((x,y,2.71),(s*.51,y,4.36),(.22,.24),c,.019)
            block((0,y,4.27),(4.51,.34,.21),b,.012)
            tube(path_curve((x,y,4.16),(s*.36,y,2.16),(-x,y,4.01)),.033,c,6)
    p=V((0,-.28,.46))
    # Cooling fins trail water as they surface.
    disk(p,.626,.71,c)
    for j in range(6):
        z=-.29+j*.11
        o=hoop(p+V((0,0,z)),.622,.062,copper if j%2 else b)
        if j%2:detail(o)
    for s in [-1,1]:
        q=p+V((s*.42,0,.35))
        tip=joint(h,'duct.L' if s==1 else 'duct.R')
        beam_glow(tip,q,.073,'#31d8ff',4.67)
        flood(q,.147,'#3ad1ff')
        for j in range(5):
            u=p+V((s*(.57+.063*j),-.31-.07*j,-.21))
            stroke(u,u+V((s*.13,0,-.12)),u+V((s*.19,0,-.26)),.021,d)
    cold((0,0,1.94),3.69,ev=-1.23)
    return bodies(h)


def vault_of_blades(n):
    """The sixteen swords find their old places in the arc of Axivorn's wings."""
    clip,t,yaw,rise,roll,lens=[
        ('summon',57,-29,9,-14,46),('attack',15,21,6,16,42),
        ('idle',33,-27,17,8,43),('summon',55,24,15,-12,39),
        ('summon',58,-19,3,-13,41),('attack',8,14,5,17,48)][n]
    h=hero_at('polarion',clip,t,yaw,scale=.93)
    if n!=1:turn(h,'head',x=11,z=9 if yaw<0 else -9)
    if n>=3:
        turn(h,'jaw',x=11)
        turn(h,'head',x=-10,z=-4)
        for suffix,s in [('.L',1),('.R',-1)]:
            turn(h,'wa'+suffix,y=-s*14,z=-.41*yaw)
    portrait(h,'head',roll,rise,lens,width=1.14,height=1.401,stop=2.32)
    m,azure,copper=vault()
    a,b,c,d=m
    deck(-.43,m,angle=16)
    # A bank of clamps below the broken floor. Count the empty sockets on each side.
    disk((0,0,-.26),2.66,.46,a,n=16)
    disk((0,0,-.061),2.48,.126,b,n=16)
    disk((0,0,-.014),2.19,.052,c,n=16)
    for i in range(16):
        angle=tau*(i+.5)/16
        x,y=cos(angle),sin(angle)
        p=V((2.24*x,2.24*y,.019))
        block(p,(.481,.257,.16),a,.017,rot=(0,0,angle*180/pi))
        block(p+V((0,0,.086)),(.391,.079,.041),c,.009,rot=(0,0,angle*180/pi))
        detail(block(p+V((0,0,.117)),(.316,.032,.021),azure,.005,rot=(0,0,angle*180/pi)))
    for s,wing in [(-1,'.R'),(1,'.L')]:
        for i in range(5):
            x=s*(2.57+i*.76)
            y=2.27+i*1.26
            beam((x,y,-.6),(x*.97,y,5.81),(.448,.73),a,.06)
            block((x,y-.43,3.72),(.21,.048,2.05),d)
        # Current leaves the last three sockets as the sword feathers close.
        for i in range(3):
            p=joint(h,'k'+str(3+i)+wing)
            q=V((s*(2.19-.12*i),1.12-.74*i,.111))
            v=p.lerp(q,.51)+V((s*.83,.64,-.76))
            stroke(q,v,p,.027 if i==0 else .011,azure)
            burst(q,(s*.28,0,1.26),azure,.086,1.09 if n<3 else .48,9,46+i)
        flood((s*1.21,-.19,.16),.44,'#27c5ff')
    block((0,6.81,2.67),(7.63,.34,6.28),shine('#e7f5ff',3.19))
    for j in range(6):
        block((0,6.51,.41+j*1.06),(7.63,.14,.083),b)
    if n>=3:
        lathe_room(m,3.94,2.87,2.8,17)
        flood((-.33,-1.64,2.17),.33,'#ffc766')
    cold((0,0,1.83),4.57,side=-1 if n in [1,3] else 1,ev=-1.13)
    return bodies(h)


def hatch(n):
    """Lodegar shears a cable and bites into the floor of the elevator cage."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',35,65,18,17,44),('idle',28,-26,-3,-16,41),
        ('summon',27,-44,22,-19,38),('summon',29,-44,12,-19,42),
        ('idle',44,-21,17,19,41)][n]
    h=hero_at('lodegar',clip,t,yaw,scale=1.021)
    portrait(h,'inner',roll,rise,lens,width=1.12,height=1.26,y=.061)
    m,azure,copper=vault()
    a,b,c,d=m
    deck(-.32,m,angle=-13)
    for s in [-1,1]:
        block((s*2.29,1.67,2.34),(.38,.29,6.7),a,.024)
        for j in range(10):
            p=V((s*2.29,1.42,-.24+.66*j))
            block(p,(.236,.17,.57),b,.014)
            block(p+V((0,-.11,.09)),(.136,.05,.159),c,.01)
        block((s*1.23,.12,-.16),(2.37,5.37,.34),b,.02,rot=(0,0,-11))
        for j in range(9):
            block((s*1.12,j*.41-1.63,.024),(2.06,.279,.044),a,.018,rot=(0,0,-11))
            block((s*1.75,j*.41-1.69,.051),(.19,.094,.04),d)
    p=points(h)
    q=V(p[p[:,2].argmin()])
    for s in [-1,1]:
        end=V((s*2.22,1.28,.36))
        t=q+V((s*.37,-.13,.29))
        tube(path_curve(t,V((s*1.36,-1.06,.09)),end),.07,c,9)
        for i in range(5):
            v=t+V((-.21*s,.023*i,.16*i-.24))
            detail(tube([v,t],.013,copper,7))
        burst(t,(s*.43,-.12,.41),shine('#ffc94d',7.42),.043,.91,18,22+s)
        flood(t,.123,'#ffa936')
    for i in range(4):
        block((0,4.37,.26+1.648*i),(14,.24,.121),b)
    for i in range(-6,7):
        block((i*.74,4.56,1.64),(.169,.28,8.21),a)
    if n>=3:
        p=joint(h,'inner')
        verts=attachment(h,'wheel')
        for i in range(5):
            a=tau*i/5
            q=V(verts[(verts@np.array((cos(a),0,sin(a)))).argmax()])
            streak(p,p.lerp(q,.65),.017,seed=88+i)
    flood(joint(h,'inner'),.48,'#05e6ff')
    cold((0,0,1.49),3.39,ev=-1.28)
    return bodies(h)


def winding(n):
    """Solenake has wound itself around the last lit filament in the factory."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',33,39,9,-11,43),('attack',36,-26,12,14,48),
        ('idle',27,49,21,12,41),('attack',55,-34,3,-8,43)][n]
    h=hero_at('solenake',clip,t,yaw,scale=1.21)
    portrait(h,'head',roll,rise,lens,width=1.083,height=1.36,y=.021)
    m,azure,copper=vault()
    a,b,c,d=m
    deck(-.48,m)
    core=joint(h,'core')
    foot=V((core.x,core.y,0))
    disk(foot-V((0,0,.31)),1.46,.51,a)
    disk(foot-V((0,0,.06)),1.31,.126,c)
    hoop(foot,1.17,.038,b)
    for i in range(9):
        p=foot+V((0,0,-.115+i*.118))
        detail(hoop(p,.226,.031,copper))
    p=foot+V((0,0,1.27))
    detail(disk(p,.187,1.114,shine('#ffb82b',5.23)))
    detail(disk(p,.044,1.146,shine('#fffdd9',11.42)))
    detail(disk(p+V((0,0,.576)),.211,.085,copper))
    for s in [-1,1]:
        for i in range(5):
            q=V((s*(1.93+i*.59),1.78+i*.73,.67))
            disk(q,.281,2.01,a)
            for j in range(6):
                hoop(q+V((0,0,j*.153)),.287,.044,b)
            disk(q+V((0,0,1.34)),.151,.768,c)
            tube(path_curve(q+V((0,0,1.71)),q+V((-.33*s,0,1.96)),
                            q+V((-.37*s,0,3.68))),.037,c,8)
    flood(p+V((0,0,.29)),.447,'#ffb72b')
    cold((0,0,1.44),3.23,ev=-1.19)
    return bodies(h)


def weightless(n):
    """The dock's magnetic needles bow as Fluxara passes overhead."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',10,-21,34,-21,41),('summon',41,34,33,19,41),
        ('idle',14,26,46,12,45),('attack',9,-28,38,-19,42),
        ('attack',10,12,28,14,44)][n]
    h=hero_at('fluxara',clip,t,yaw,(0,0,.971),scale=1.17)
    portrait(h,'front',roll,rise,lens,width=1.121,height=1.34,y=.074)
    m,azure,copper=vault()
    a,b,c,d=m
    deck(0,m,angle=21)
    for i in [-2,-1,0,1,2]:
        for j in range(-1,5):
            if n>=3 and (j>2 or i==0):continue
            root=V(((1.29 if n>=3 else 1.19)*i,1.18*j,.084))
            disk(root,.456,.127,b)
            disk(root+V((0,0,.082)),.392,.082,c)
            hoop(root+V((0,0,.136)),.32,.024,d)
            toward=V((0,0,1.74))-root
            toward.normalize()
            p=root+V((0,0,.156))+toward*.57
            tube([root+V((0,0,.11)),p],[.084,.041],a,8)
            detail(tube([p-toward*.21,p],[.043,.016],copper,7))
            if j in [0,-1] and i!=0:
                stroke(p,p+toward*.46,joint(h,'front'),.013,azure)
    for i in range(4):
        y=2.24+i*1.64
        block((0,y,3.31),(9,.22,.21),a)
        block((0,y,3.17),(6,.16,.11),d)
    flood(joint(h,'front')-V((0,0,.179)),.481,'#26d7ff')
    cold((0,0,1.38),3.99,side=-1,ev=-1.14)
    return bodies(h)


def platform(n):
    """A charging platform returns the last reserve of its induction coils to the dragon."""
    yaw,rise,roll,lens=[(31,14,-8,43),(-16,21,13,43),(24,24,-13,47)][n]
    h=hero_at('polarion','summon',64,yaw,(0,0,.57),scale=.751)
    turn(h,'jaw',x=8)
    portrait(h,'head',roll,rise,lens,width=.997,height=1.126,y=.138,stop=2.47)
    m,azure,copper=vault()
    a,b,c,d=m
    # The slotted magnetic laboratory stands round an open cutaway coil.
    deck(-.68,m,angle=-8)
    lathe_room(m,3.71,2.83,3.14,13)
    disk((0,0,-.11),1.751,1.08,c)
    disk((0,0,.47),1.94,.181,b)
    detail(disk((0,0,.561),1.74,.019,solid('#0b2649',.36,.56)))
    for j in range(6):
        detail(hoop((0,0,-.473+j*.14),1.756,.069,copper))
    for i in range(10):
        theta=tau*(i+.5)/10
        v=V((cos(theta),sin(theta),0))
        p=v*1.961
        block(p,(.311,.47,1.11),a,.032,rot=(0,0,theta*180/pi))
        detail(block(p+v*.16,(.026,.19,.92),azure,.008,rot=(0,0,theta*180/pi)))
    detail(hoop((0,0,.573),1.632,.029,azure))
    for i,k in enumerate(['flf','frf','hlf','hrf']):
        q=joint(h,k)
        p=V((q.x,q.y,.579))
        streak(p,p+V((.17,.017,.703)),.016,seed=39+i)
        flood(p+V((0,0,.106)),.138,'#1cbbff')
    cold((0,0,2.03),3.87,ev=-1.11)
    return bodies(h)


def salvage(n):
    """The magnet fits beneath the beetle, leaving a clean gap where it lay on the scrap heap."""
    yaw,rise,roll,lens=[(27,11,12,44),(-14,16,-19,46),(7,8,14,47)][n]
    h=hero_at('coilopter','idle',64,yaw,(0,.21,1.87),scale=.811,tilt=(11,-14))
    low=hero_at('gaussel','idle',39,yaw-6,(0,-.36,.36),scale=.78,tilt=(8,-11))
    framing([h,low],1.096,1.284,rise,roll,lens,y=.031,look=joint(low,'nut'),stop=2.64)
    m,azure,copper=vault()
    a,b,c,d=m
    deck(0,m,angle=15)
    rng=Random(36)
    # Odd bearings, cracked rods and shafts of the tools left on the floor.
    for i in range(57):
        x=rng.uniform(.71,2.96)*(-1 if i%2 else 1)
        y=rng.uniform(-1.56,2.97)
        z=rng.uniform(.03,.37)
        radius=rng.uniform(.092,.346)
        p=V((x,y,z))
        if i%3==0:
            hoop(p,radius,.068,b,(rng.uniform(0,90),rng.uniform(0,90),0),n=8)
        else:
            block(p,(radius*2,radius*.58,radius*.91),a if i%2 else b,.018,
                  rot=tuple(rng.uniform(-90,90) for k in range(3)))
    for side in [-1,1]:
        for j in range(5):
            box((side*2.39,j*1.47+.81,.67),(1.31,1.39,1.28),m,(0,0,side*8))
        for i in range(2):
            p=V((side*(1.79+i*.21),1.49+i*.73,2.69))
            tube([p,p+V((0,0,3.06))],.021,c,7)
            hoop(p,.21,.049,a,(90,0,0))
        p=joint(low,'hair.L' if side==1 else 'hair.R')
        q=joint(h,'hull')+V((.24*side,-.15,-.21))
        streak(p,q,.023,seed=32+side)
        burst(q,(side*.84,-.04,-.21),azure,.054,.843,11,35+side)
        flood(p.lerp(q,.68),.186,'#32d3ff')
    cold((0,0,1.86),3.44,side=-1)
    return bodies(h,low)


scenes={
    'gaussel':flurry, 'medusync':hall, 'coilopter':hoist,
    'polarion':vault_of_blades, 'lodegar':hatch, 'solenake':winding,
    'fluxara':weightless, 'field_tech':platform, 'sign_tech':salvage,
}
