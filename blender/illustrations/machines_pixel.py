"""The Last Level. Behind the cabinet glass every surface, even a wave, has corners."""
from .machines_bench import *


def chip(p,s,m,lit=False,turn=0):
    o=block(p,(s,s,s),m,s*.034,'Tile',rot=(0,0,turn))
    return detail(o) if lit else o


def tiles():
    far_sky('#6a6a82','#121937',(.47,'#d9f3ff'),2.76)
    return (solid('#181e36',.47,.16),solid('#536385',.52,.25),solid('#8eabc8',.49,.21),
            shine('#63ecff',3.16),shine('#ff9112',5.97),shine('#ffebac',7.41))


def road(m,steps=12,rows=12,w=.41,base=0,offset=0,fall=0,seed=15):
    rand=Random(seed)
    for j in range(rows):
        y=(j-rows*.5+.5)*w
        for i in range(steps):
            x=(i-steps*.5+.5)*w+offset
            z=base-w*.5-fall*max(0,j-rows*.59)
            shade=m[1] if rand.random()<.63 else m[0]
            chip((x,y,z),w*.985,shade)
            if j==0 and i%3==0:block((x,y,base-w*1.53),(.901*w,.92*w,1.2*w),m[0])
    if not fall:block((offset,0,base-w*.71),(w*steps,w*rows,.47*w),m[0])


def towers(m,seed=61,gap=0):
    rand=Random(seed)
    # Screens of slate at greater distance have fewer divisions.
    for j in range(2):
        for i in range(-7,8):
            x=i*1.18
            y=4.41+j*3.31
            h=rand.randrange(1,16)*.53 if abs(x)>gap else .33
            shade=m[rand.randrange(0,2)]
            block((x,y,h*.5-2.26),(1.14,1.23,h+4.41),shade,.024)
            for k in range(3):
                if rand.random()<.53:chip((x+(k-1)*.35,y-.29,h+.094),.34,shade)
            for k in range(2):
                if rand.random()<.59:
                    z=rand.uniform(.1,.79)*h
                    block((x,y-.63,z),(.76,.041,.29),m[2])
                    block((x,y-.66,z),(.47,.053,.13),m[3])


def shardburst(p,w,length,height,paints,count=29,seed=19,center=(0,0,0)):
    rand=Random(seed)
    for i in range(count):
        angle=tau*i/count
        d=V((cos(angle)*length,sin(angle)*length,rand.uniform(-.29*height,height)))+V(center)
        q=V(p)+d*rand.uniform(.31,1.19)
        chip(q,w*rand.uniform(.33,1),rand.choice(paints),True,rand.uniform(-18,37))


def corner_beam(p,q,w,m,steps=17):
    p,q=V(p),V(q)
    for i in range(steps):
        u=i/steps
        v=p.lerp(q,u)
        v=V([round(s/w)*w for s in v])
        chip(v,w,m,True)


def warm(h,p,span=3.38,ev=-1.33,side=1):
    flood(p,.096*span**2,'#ff9622',.132*span)
    body_light((0,0,span*.46),span,'#81dfff',reach=side,ev=ev)


def crown(n):
    """Three little cubes click together. The first boss wakes above them."""
    clip,t,yaw,rise,roll,lens=[
        ('summon',56,-39,11,-8,43),('idle',33,34,17,9,40),
        ('attack',27,-28,16,16,47),('summon',58,42,1,15,44),
        ('summon',57,16,18,-14,45),('attack',42,-11,11,8,52),
        ('idle',18,-19,8,16,44),('summon',57,-14,23,-18,45),
        ('idle',18,-15,11,9,43),('summon',57,-9,12,-7,49),
        ('attack',31,-21,7,15,46),('idle',25,-16,7,-14,43)][n]
    h=hero_at('draxelor',clip,t,yaw,scale=.834)
    if n>=4:
        s=1 if yaw>0 else -1
        turn(h,'neck1',x=11,z=s*11)
        turn(h,'head',x=7,z=-s*11)
        for wing,d in [('.L',1),('.R',-1)]:
            turn(h,'wing1'+wing,x=7,y=-d*(19 if n!=5 else 39),z=-yaw*.87)
        if n>=8:
            turn(h,'head',x=-4,z=-17)
            turn(h,'jaw',x=21 if n in [8,11] else 2)
            turn(h,'wing1.R',x=-8,y=8,z=-15)
        place(h)
    portrait(h,'head',roll,rise,lens,width=1.139,height=1.25,y=.076)
    m=tiles()
    towers(m,gap=2.8)
    road(m,14,12,w=.413)
    # The battlements split along their seams as the final floor takes his weight.
    for s in [-1,1]:
        for j in range(3):
            x=s*(2.13+j*.58)
            y=1.86+j*.67
            z=(j+2)*.46
            block((x,y,z*.5),(.94,.92,z),m[0])
            for i in range(2):chip((x+s*(i-.5)*.45,y-.19,z+.21),.443,m[1+i%2])
        shardburst((2.23*s,.86,.71),.17,1.12,1.47,[m[1],m[2]],19,17+s)
    gold=patina('Lit amber','#f15b08','#ffb521',3,.32,.36)
    row=V((0,-1.57,.21)) if n<8 else V((-.36 if n in [9,11] else .24,-1.36,.21))
    for j in [-1,0,1]:
        p=row+V((j*.43,0,0))
        chip(p,.382,gold,True)
        detail(block(p+V((0,-.196,0)),(.3,.017,.28),m[4],.018))
    for s in [-1,1]:
        p=joint(h,'paw.L' if s==1 else 'paw.R')
        corner_beam(row+V((.45*s,0,.21)),p,.08,m[4],11)
    warm(h,row+V((0,-.29,.64)),4.13)
    return bodies(h)


def cache(n):
    """The save point is a mimic. Its long gold tongue grabs the key off the vault floor."""
    clip,t,yaw,rise,roll,lens=[
        ('summon',53,32,17,14,42),('idle',32,-36,12,-12,43),
        ('attack',65,19,27,7,43),('idle',0,-19,20,23,44)][n]
    h=hero_at('gelbit',clip,t,yaw,scale=1.23)
    portrait(h,'lid',roll,rise,lens,width=1.1,y=.09)
    m=tiles()
    road(m,15,14,w=.36)
    for arch in range(3):
        y=1.92+arch*1.74
        for s in [-1,1]:
            block((s*2.36,y,1.44),(.96,.38,3.12),m[0])
            for i in range(5):
                block((s*2.37,y-.22,i*.624),(.64,.11,.42),m[1])
            for j in range(5):
                x=s*(2.16-j*.49)
                z=2.73+(.5*j if j<3 else 1.47)
                chip((x,y,z),.69,m[0])
                chip((x,y-.28,z),.34,m[2])
    p=edge_point(h,'tip',(0,-1,0))
    p.z=max(.09,p.z)
    metal=solid('#ffa030',.38,.39)
    for i in range(6):chip(p+V((i*.145,-.19,0)),.14,metal,True)
    for i in (0,2):chip(p+V((i*.145,-.33,0)),.14,metal,True)
    for i in range(3):
        for j in range(3):
            if (i,j)!=(1,1):chip(p+V(((6+i)*.145,-.19+(j-1)*.145,0)),.14,metal,True)
    for s in [-1,1]:
        for j in range(5):
            x=1.72*s
            y=j*.53-.47
            z=.21 if j%2==1 else .34
            chip((x,y,z),.49,m[1])
            detail(block((x,y,z+.261),(.31,.31,.04),m[4]))
    shardburst((0,0,1.36),.076,1.21,.98,[m[4],m[3]],18)
    warm(h,p+V((0,0,.51)),2.98)
    flood(joint(h,'lid')+V((0,-.51,.08)),.39)
    return bodies(h)


def jointed(n):
    """Seven pieces have found their socket over the chasm. The eighth is still turning."""
    clip,t,yaw,rise,roll,lens=[
        ('idle',17,-32,27,9,44),('idle',23,19,36,-11,41),
        ('attack',22,-47,26,-20,46),('idle',78,-21,18,19,43)][n]
    h=hero_at('quadrixel',clip,t,yaw,(0,0,.31),scale=1.88)
    portrait(h,'q101',roll,rise,lens,width=1.04,height=1.28,y=.143)
    m=tiles()
    towers(m,34,1.81)
    # Side walls leave precisely one two by two gap over the void.
    for j in range(-5,6):
        for i in range(-5,6):
            if abs(i)<=1 and abs(j)<=1:continue
            x,y=i*.72,j*.72
            chip((x,y,-.38),.699,m[0 if i*j%3 else 1])
            if abs(i)==2 and abs(j)<2 or abs(j)==2 and abs(i)<2:
                detail(block((x,y,-.02),(.62,.61,.041),m[3]))
    block((0,0,-1.48),(3.3,3.3,.07),m[0])
    for s in [-1,1]:
        shardburst((s*1.21,.67,.03),.14,.81,.86,[m[1],m[3]],13,42+s)
    p=joint(h,'q101')
    warm(h,p+V((0,-.54,.82)),2.77,ev=-1.51,side=-1)
    flood((0,0,.032),.42,'#1bbdff')
    return bodies(h)


def gate(m,p,width,k,opening=0):
    p=V(p)
    for sign in (-1,1):
        off=sign*width/2
        block(p+V((off,0,1.97*k)),(.47*k,.83*k,4.2*k),m[0],.015)
        for j in range(7):
            z=.36+.565*j
            block(p+V((off,-.19*k,z*k)),(.652*k,.77*k,.45*k),m[1],.011)
            chip(p+V((off,-.61*k,z*k)),.156*k,m[2])
        for j in range(3):
            q=p+V((off,-.14*k,(.06+.97*j)*k))
            block(q,(.81*k,.94*k,.19*k),m[0])
        if opening:
            w=(width*.5-opening)
            for j in range(9):
                block(p+V((off-w*.5*sign,.33*k,(j+.5)*.43*k)),(w,.35*k,.416*k),m[0 if j%2 else 1])
    block(p+V((0,0,4.02*k)),(width+.46*k,.92*k,.54*k),m[0])
    for j in range(6):
        v=V((width*(j/5-.5),-.26*k,4.42*k))
        chip(p+v,.42*k,m[1])
    block(p+V((0,-.43*k,4.08*k)),(width,.14*k,.21*k),m[3])


def sentry(n):
    """The last knight raises his mount as the portcullis drops behind them."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',17,35,2,11,44),('defend',27,-34,9,-16,48),
        ('summon',36,31,-3,-13,47),('attack',22,-42,12,17,42)][n]
    h=hero_at('voxalier',clip,t,yaw,(0,0,.24 if t in (17,22) else .02),scale=.94)
    portrait(h,'torso',roll,rise,lens,width=1.114,height=1.39)
    m=tiles()
    road(m,14,17,.51)
    gate(m,(.56,2.96,0),5.52,1.51,.91)
    for j in range(14):
        p=V((-.61+j*.291,2.53,4.41))
        block(p,(.18,.18,3.09),m[0],.011)
        for k in range(3):chip(p+V((0,0,-1.6-k*.12)),.17-.04*k,m[1])
    for s in [-1,1]:
        for i in range(5):
            block((2.43*s,-.87+i*.87,.49),(.67,.76,.91),m[0])
            if i%2:chip((2.43*s,-.87+i*.87,1.14),.42,m[3])
        shardburst((s*.51,.68,.13),.113,.85,.67,[m[2],m[3]],19,94+s)
    tip=edge_point(h,'scythe',(0,0,1))
    burst(tip,(0,0,.41),m[3],.24,.89,10)
    flood(tip,.67,'#15beff')
    flood((-.9,2.03,3.04),.64,'#019cff')
    body_light((0,0,1.94),4.12,'#b1fcff',key='#bee5ff',ev=-.94,reach=-1)
    return bodies(h)


def tide(n):
    """Pinxel breaks the line between map and sea, one tile at a time."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',14,22,18,-16,47),('attack',20,-17,12,15,42),
        ('summon',53,31,11,13,44),('attack',11,-19,27,-10,39)][n]
    h=hero_at('pinxel',clip,t,yaw,scale=1.11)
    portrait(h,'hips',roll,rise,lens,width=1.129,y=.051)
    m=tiles()
    towers(m,28,2.34)
    shallow=solid('#4c7080',.18,.51)
    deep=solid('#184069',.29,.36)
    rng=Random(82)
    for i in range(-9,10):
        for j in range(-7,10):
            y=.32*j
            d=y+.079*i
            z=.224*max(0,3-abs(j-5)) if d>0 else .013
            if d>0:z+=rng.choice([0,.08,.175])
            mat=deep if d>-.71 else m[rng.randrange(2)]
            if d>0:mat=shallow if rng.random()<.73 else m[2]
            if z>.61:mat=m[3] if rng.random()<.37 else m[2]
            block((i*.32,y,z-.651),(.31,.31,1.264),mat,.007)
    tip=joint(h,'claw.L',.19)
    for s in [-1,1]:
        shardburst((s*.84,0,.44),.088,.94,1.03,[m[2],m[3]],24,49+s)
    for j in range(4):
        v=V((.05*j,.021,.18*j+.26))
        chip(tip+v,.131,m[4],True,turn=j*31)
    flood(tip,.17)
    body_light((0,0,1.27),3.28,'#ffda8b',key='#ccecff',ev=-1.19,reach=-1)
    return bodies(h)


def last_life(n):
    """The third vault block above a lava shaft rises on its own cushion of sparks."""
    clip,t,yaw,rise,roll,lens=[
        ('idle',43,27,16,-16,41),('idle',18,-31,9,15,44),
        ('summon',41,-18,21,8,38),('idle',78,9,-3,22,46)][n]
    h=hero_at('cabochip',clip,t,yaw,(0,0,.31),scale=1.83)
    portrait(h,'gem',roll,rise,lens,width=1.07,height=1.24,y=.11)
    m=tiles()
    gate(m,(0,3.49,-2.8),3.67,1.07,.71)
    for x in [-2,-1,0,1,2]:
        z=-3.39 if x==0 else -.34
        block((x*1.07,0,z-1.9),(1.03,1.19,3.8),m[0])
        chip((x*1.07,0,z),1.029,m[1])
        if x:chip((x*1.07,-.48,z+.3),.231,m[2])
    for s in [-1,1]:
        for j in range(5):
            x=s*1.71
            y=-.71+j*.631
            block((x,y,-1.407),(.86,.623,2.68),m[0 if j%2 else 1])
        shardburst((s*.43,0,.13),.09,.73,.49,[m[1],m[4]],15,29+s)
    detail(block((0,0,-.52),(.96,1.16,.12),m[4]))
    for i in range(4):
        x=(i-1.5)*.124
        corner_beam((x,.02,-.4),(.061*i,0,.42),.069,m[5],14)
    warm(h,(0,0,.37),2.31,ev=-1.44)
    return bodies(h)


def mage(n):
    """Nine tiles leave Tesserax's hand. The last one still shows the ember underneath."""
    t,yaw,rise,roll,lens=[
        (34,11,7,-17,42),(39,-23,13,11,39),(31,45,3,-11,45),(28,-15,18,11,43),(34,18,4,-14,42),
        (33,-4,7,-12,44),(34,14,11,13,46)][n]
    h=hero_at('tesserax','attack',t,yaw,scale=1.19)
    portrait(h,'head',roll,rise,lens,width=1.067,height=1.31,y=.069,x=-.075 if n>=4 else 0)
    m=tiles()
    road(m,15,16,.47)
    purple=solid('#7623bd',.34,.13)
    blue=solid('#1599ca',.41,.27)
    glyph=shine('#ad51fa',4.19)
    for s in [-1,1]:
        for j in range(4):
            y=j*1.07+.41
            block((s*2.47,y,1.73),(.82,.87,5.17),m[0])
            for row in range(5):
                z=row*.827+.37
                block((2.06*s,y,z),(.046,.74,.73),m[1])
                for k in range(3):
                    chip((s*2.03,y+(k-1)*.181,z),.127,m[2])
            block((0,y,4.32),(5.51,.31,.58),m[0])
    # One picture in relief. Each wafer has a quarter of the same blue border.
    p=joint(h,'hand.L',.86)+V((.02,-.61,-.21))
    for j in range(9):
        x,z=j%3-1,j//3-1
        q=p+V((x*.287,-.19 if j==4 else .14*z,z*.287))
        size=.207 if j!=4 else .273
        if j==2:q+=V((.23,.34,-.12))
        if n>=4:q+=V((-.16,.15,.07))
        detail(block(q,(size,.083,size),m[4] if j==4 else purple if j%2 else blue,.008,
                     rot=(4,19+x*18+z*13,4)))
        if j==4:
            chip(q+V((0,-.046,0)),.132,m[5],True)
            burst(q,(.13,0,.17),glyph,.29,.66,11)
    flood(p,.32,'#d385ff')
    top=joint(h,'staff',.91)
    flood(top,.14,'#2bd3ff')
    body_light((0,0,1.47),3.61,'#bf5efd',key='#e5f3ff',ev=-1.23,reach=-1)
    return bodies(h)


def regrowth(n):
    """Rotorix pulls the last orange feather out of a chimney of hot ash."""
    clip,t,yaw,rise,roll,lens=[
        ('summon',45,-16,-6,-8,46),('attack',30,19,8,18,43),
        ('idle',61,-26,17,-16,39),('summon',61,32,3,16,47)][n]
    h=hero_at('rotorix',clip,t,yaw,(0,0,.34),scale=.94)
    turn(h,'head',x=7,z=-16 if yaw<0 else 17)
    portrait(h,'head',roll,rise,lens,width=1.118,height=1.344,y=.096)
    m=tiles()
    towers(m,83,2.57)
    rng=Random(93)
    for j in range(-4,5):
        for i in range(-4,5):
            x,y=i*.56,j*.56
            a=sqrt(x*x+y*y)
            if a<1.14:continue
            z=.31 if a<1.73 else rng.choice([-.16,-.35,-.5])
            chip((x,y,z-.29),.528,m[0 if rng.random()<.34 else 1])
            if a<1.76:block((x,y,-1.21),(.515,.519,1.74),m[0])
    detail(block((0,0,-.29),(2.66,2.66,.18),m[4]))
    for s in [-1,1]:
        shardburst((.23*s,0,.81),.114,1.49,1.04,[m[4],m[5]],26,42+s)
        for j in [0,1]:
            a=V((s*(.34+j*.41),0,.23))
            b=joint(h,'t'+str(j+1)+'2',.72)
            corner_beam(a,b,.103,m[4],13)
    warm(h,(.14,-.04,.37),4.39,ev=-1.21)
    return bodies(h)


def playfield(n):
    """A long trail of lit tiles crosses the level and reaches the dragon's feet."""
    t,yaw,rise,roll,lens=[
        (57,14,27,11,41),(58,-29,19,-13,47),(58,-16,12,9,46)][n]
    h=hero_at('draxelor','summon',t,yaw,scale=.73)
    portrait(h,'chest',roll,rise,lens,width=.986,height=1.061,y=.183)
    m=tiles()
    towers(m,39,1.84)
    for i in range(-4,5):
        for j in range(-7,5):
            x,y=i*.496,j*.496
            k=abs(i)+j
            z=-.261 if k<4 else -.261-.29*(k-3)
            chip((x,y,z),.476,m[(i+j)%2])
            if abs(i)==1 and j<0 or i==0 and j<-1:
                detail(block((x,y,z+.244),(.393,.398,.029),m[4] if i==0 else m[3]))
        if i in (-4,4):
            for j in range(4):
                y=j*1.31-.97
                block((x,y,.56),(.41,.41,1.34),m[0])
                chip((x,y,1.29),.347,m[3],True)
    for s in [-1,1]:
        q=joint(h,'paw.L' if s==1 else 'paw.R')
        corner_beam((s*.53,-.77,.11),q,.071,m[3],16)
        flood((s*.48,-1.67,.23),.31,'#04fbff')
    warm(h,(0,-1.24,.37),3.62)
    return bodies(h)


def start(n):
    """One coin drops through a brass slot and the first little crab jumps free."""
    t,yaw,rise,roll,lens=[
        (52,-19,7,8,39),(52,31,13,-11,43),(56,12,24,8,44),(52,24,18,16,49),
        (52,-18,18,-14,44),(54,19,14,19,47)][n]
    h=hero_at('pinxel','summon',t,yaw,(0,0,.29),scale=.811)
    portrait(h,'hips',roll,rise,lens,width=1.018,height=.83,y=-.235 if n<3 else -.218)
    m=tiles()
    towers(m,17,1.8)
    road(m,12,11,.35)
    gold=patina('Coin brass','#e48511','#ffd84c',4,.34,.38,(1.41,.67,.21),.009)
    rim=solid('#964411',.27,.38)
    p=V((-.23 if n!=1 else .21,.29,2.39)) if n<3 else V((-.41 if n==3 else .32,.97,2.62))
    # The token is made of stepped square channels, including the rim.
    parts=[]
    for i in range(-5,6):
        for j in range(-5,6):
            r=i*i+j*j
            if r>30:continue
            q=p+V((i*.119,0,j*.119))
            k=gold if 17<=r<=29 or 3<r<13 else rim
            if r<4:k=m[4]
            parts.append(detail(block(q,(.117,.178 if r>19 else .135,.117),k,.009)))
    group(parts,p,(0,17,-34 if n!=1 else 39),'Arcade token')
    detail(block(p+V((0,0,-.884)),(1.74,.34,.101),gold,.02))
    detail(block(p+V((0,0,-.83)),(1.46,.17,.023),rim,.013))
    if n>=3:
        for j in range(5):
            block(p+V((0,.43,-1.13-.42*j)),(2.37,.98,.39),m[0],.024)
            for s in [-1,1]:
                block(p+V((s*1.18,.16,-1.13-.42*j)),(.29,.74,.38),m[1],.011)
        for k in range(7):
            detail(block(p+V(((k-3)*.31,-.09,-1.14)),(.23,.07,.118),m[4]))
    for s in [-1,1]:
        corner_beam(p+V((.48*s,0,-.86)),joint(h,'arm.L' if s==1 else 'arm.R'),.055,m[4],18)
        shardburst((s*.69,.31,1.66),.066,.79,.52,[m[3],m[4]],14,28+s)
    warm(h,p+V((0,-.61,-.46)),2.57)
    return bodies(h)


scenes={
    'draxelor':crown, 'gelbit':cache, 'quadrixel':jointed,
    'voxalier':sentry, 'pinxel':tide, 'cabochip':last_life,
    'tesserax':mage, 'rotorix':regrowth, 'field_pixel':playfield,
    'sign_pixel':start,
}
