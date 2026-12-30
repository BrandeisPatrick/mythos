"""The city below the crater. A scale, a shield and a debt passed between riders."""
from .studio import *
from .nest import curling_fire,straw
from .glacier import prism


def kiln_materials():
    rock=patina('Cooled basalt','#130d24','#434355',3.1,.64,.15,(3,1.6,1.8),.11)
    brick=patina('Old wall','#271e36','#895d4a',5,.75,.07,(1.6,1.26,1.9),.061)
    dust=patina('Ash','#68667a','#928678',4.6,.91)
    return rock,brick,dust


def burnt_city(k,seed,behind=True):
    rng=Random(seed+741)
    slate,wall,dust=kiln_materials()
    opening=solid('#160d1e')
    sky=far_sky('#433546','#17122e',(.479,'#f4aa9e'),2.41,depth=108)
    sky.scale=(2,1,3)
    for r in range(3):
        y=(5.8+r*3.91)*k
        for i in range(-9,10):
            x=i*y*.11
            w=rng.uniform(.39,.71)*y*.143
            h=k*rng.uniform(.62,2.82)*(r+1)*.72+(.79 if abs(i)>=4 else -.92)*k
            slab((x,y,-1.51*k),w,h+1.57*k,i+17*r,slate)
    # Each breach opens a view through a second wall to the smouldering town.
    glow=shine('#ff6e1b',2.34)
    for j in range(-7,8):
        x=(j+.36)*1.54*k
        y=k*rng.uniform(4.7,7.31)
        h=k*(rng.uniform(.24,1.25)+abs(x/k)*.32)
        tower=j%3==1
        width=k*(.75 if tower else 1.29)
        if tower:
            lathe('Turret',(x,y,-k),[(width,-k),(width*.88,h+k*.26),(width*.71,h+k)],wall,10,smooth=False)
            lathe('Bell tower',(x,y,h),[(width*.93,0),(width*.13,k*1.61),(.0,2*k)],slate,10,smooth=False)
            for d in range(9):
                a=tau*d/9
                p=V((x+width*.64*cos(a),y+width*.64*sin(a),h-.23*k))
                block(p,(.19*k,.17*k,.33*k),opening)
            continue
        block((x,y,h*.5-k),(width,k,h+2*k),wall)
        for i in range(5):
            height=rng.uniform(.14,.37)*k
            block((x+width*(i-2)/5,y-.32*k,h+height*.5),(.19*width,.36*k,height),slate)
        for i in range(3):
            for n in range(3):
                p=(x+width*(i-1)*.21,y-.51*k,h-.52*k-n*.49*k)
                b=block(p,(.123*k,.043*k,.248*k),glow if rng.random()<.13 else opening)
                if b.data.materials[0]==glow:detail(b)
    if behind:
        for side in (-1,1):
            for j in range(19):
                x=k*side*rng.uniform(1.2,2.94)
                y=k*rng.uniform(.84,5.16)
                h=k*rng.uniform(.27,1.07)*abs(x/k)**.5
                slab((x,y,-k*1.12),.31*k,h+k*1.14,j+43,slate)
    # Smoke curls away from the tall roofs. Narrow tapes of cinder pick up the backlight.
    mist=shine('#abb6d3',.92,.117)
    for j in range(14):
        at=V((rng.uniform(-3.72,3.53),rng.uniform(3.5,6.81),rng.uniform(1.21,2.54)))*k
        path=[at+V((1.6*t-.18*sin(16*t),.31*t,1.63*t))*k for t in np.linspace(0,1,24)]
        smoke=tube(path,[k*(.019+.172*t) for t in np.linspace(0,1,24)],mist,7)
        smoke.visible_shadow=False
    return slate,wall,dust


def scoria(k,rock,seed=7):
    lava=shine('#ff5914',2.46)
    rand=Random(seed)
    for j in range(3):
        for i in range(19):
            x=k*(i-9)*.19
            y=(j-1)*1.21*k+.073*k*sin(i*1.68)
            z=-k*.077
            slab((x,y,z-.19*k),.198*k,.224*k,seed+i,rock)
    block((0,.33*k,-.214*k),(6.2*k,3.41*k,.41*k),rock)
    for j in range(73):
        a=rand.random()*tau
        p=V((cos(a),sin(a),-.014))*rand.uniform(.33,1.69)*k
        q=p+V((.03,.012,.067))*rand.uniform(.41,3)*k
        if j%7==1:
            detail(tube([p,q],[.024*k,.013*k],lava,6))
        else:
            slab(p,.051*k,.049*k,j,rock)
    for i in range(63):
        theta=tau*i/63
        position=V((cos(theta),sin(theta),0))*rand.uniform(1.49,2.69)*k
        h=k*rand.uniform(.73,1.15)
        slab(position-V((0,0,h+.04)),.43*k,h,i+604,rock)
    block((0,0,-2*k),(27*k,25*k,3.56*k),rock)
    return lava


def scales_in_wind(at,k,seed,n,curve):
    r=Random(seed)
    skin=patina('Shed scale','#540f17','#9f1632',5,.37,.54)
    edge=solid('#ffab53',.31,.62,glow='#d76200',power=.32)
    before=set(bpy.data.objects)
    for j in range(n):
        t=(j+.31)/n
        dx,dy,dz=curve(t)
        p=V(at)+V((dx,dy,dz))*k
        radius=k*r.uniform(.053,.138)
        u=V((cos(11*t),sin(11*t),0))
        up=V((0,0,1))
        ax=V((u.y,-u.x,.62*sin(6*t)))
        poly=[p+(u*x+up*y+ax*z)*radius for x,y,z in [(0,-1,0),(-.59,-.15,0),(-.5,.55,0),(0,.77,0),(.5,.55,0),(.59,-.15,0),(0,0,.36)]]
        detail(mesh(poly,[(6,(a+1)%6,a) for a in range(6)],skin,True,'Unpaid scale'))
        detail(tube(poly[:2]+poly[2:6]+[poly[0]],radius*.054,edge,6))
        detail(tube([poly[0],poly[6],poly[3]],[.002,.007,.002],edge,6))
    return set(bpy.data.objects)-before


def last_scale(i):
    # A flight of scales thrown against the shield, one still missing at the brow.
    clip,t,yaw,rise,roll,lens=[
        ('defend',24,38,-7,-12,37),('attack',24,32,2,12,39),('attack',34,-35,-14,-21,35),
        ('summon',26,-18,9,-7,47),('summon',47,26,-13,18,36),
        ('summon',23,8,-9,-17,34),('summon',33,-9,1,-14,43),('attack',23,28,5,-3,47),('defend',33,17,6,-17,41)][i]
    h=hero_at('dravenna',clip,t,yaw,angles=[('neck',3,2,5),('head',6,-4,-11),
        ('capeL1',16,0,-13),('capeM2',11,0,-16),('capeR1',11,0,-24)])
    if i>=5:
        turn(h,'head',x=9,y=-4,z=9)
        turn(h,'upper.R',z=10)
        turn(h,'hand.R',x=-9,y=-2,z=-8)
        turn(h,'capeL1',z=-23,x=13)
    face=joint(h,'head')
    shield=joint(h,'hand.L',.61)
    tip=farthest(h,'hand.R')
    cam=framing([h],1.119,1.49,rise,roll,lens,y=-.015,look=face,stop=1.48)
    print('DRAFT',project(face),project(shield),project(tip))
    rock,wall,stone=burnt_city(2.08,7)
    scoria(1.42,rock)
    # Fallen arch stones, edges still white-hot where they took the blow.
    for j in (-1,1):
        p=(j*1.8,.891,.52)
        block(p,(.76,.87,1.43),wall,.043,'Parapet',(14,j*32,6))
        for k in range(3):
            beam((p[0]+j*.054*k,.511,.07),(p[0]+j*.38+.14*k,.53,1.22),(.13,.14),stone)
    r=Random(412)
    fire=shine('#ff680d',3.77)
    sun=shine('#fff3c1',6.4)
    k=shield+V((.068,-.122,.063))
    if i>=5:
        pts=attachment(h,'fore.L')
        k=V(pts[(pts[:,1]-pts[:,0]*.14+.4*(pts[:,2]-shield.z)**2).argmin()])+V((.009,-.043,.04))
    flecks=scales_in_wind(k,.914,12,12,lambda t:(.89*t-.42*t*t,-.08+.41*t,1.24*t+.33*sin(t*4.41)))
    burst(k,(.71,0,.15),fire,.21,.41,9)
    detail(glint(k,.134,sun,angle=17))
    for j in range(2):
        a=V((r.uniform(-1.76,-1.13),.74,.094))
        marks=set(bpy.data.objects)
        curling_fire(a,1.58+j*.95,-.13)
        for o in set(bpy.data.objects)-marks:detail(o)
    detail(lamp('POINT',k+V((0,-.1,.15)),'#ff8723',.38,size=.13))
    detail(lamp('SPOT',face+V((-1.15,-1.04,.43)),'#ffe7cf',.54,to=face,size=.3,angle=26,blend=.74))
    shower((0,.06,1.56),(2.82,1.52,2.6),fire,lean=.93)
    body_light((0,0,1.68),2.68,'#ff912e',ev=-1.46)
    detail(lamp('AREA',(2.31,-1.61,3.61),'#65bdff',1.18,to=shield,size=1.7))
    return bodies(h)+covered_area(flecks)


def eruption(i):
    # One held breath. The ledge fractures before the jaws open.
    clip,t,yaw,rise,roll,lens=[
        ('attack',22,-34,-13,13,37),('attack',31,31,3,-10,45),('summon',48,-29,-7,16,38),
        ('defend',33,42,11,-18,47),('summon',40,36,6,7,42),
        ('attack',20,26,6,-13,45),('attack',26,-28,7,14,36),('summon',45,25,4,8,43),('attack',25,-38,14,-18,47),('summon',44,-14,3,-8,44),('summon',46,15,6,-14,42),('attack',38,-22,7,-18,38),('summon',39,5,6,-18,41),('summon',45,22,11,7,45),('attack',32,28,6,19,48),('attack',40,26,13,-12,35),('attack',35,46,17,13,39),('attack',42,14,11,-12,44),('summon',42,-12,-7,18,38)][i]
    h=hero_at('cindermaw',clip,t,yaw,angles=[('neck2',6,0,11),('head',15,-4,-7),
        ('warm.L',-22,9,4),('warm.R',18,-7,-6),('jaw',8,0,0),('tail1',14,-6,-11)])
    if i>=5:
        turn(h,'head',x=12,z=16 if yaw<0 else -12)
        turn(h,'warm.R',x=-34,y=24)
        turn(h,'warm.L',x=-22,y=-14)
        turn(h,'wfore.L',z=-12)
        turn(h,'neck2',x=12)
        turn(h,'jaw',x=-17)
        turn(h,'warm.R',y=11,z=-14)
        turn(h,'warm.L',y=-10,z=16)
    if i>=12:
        b=bone(h,'jaw')
        b.rotation_mode='XYZ'
        b.rotation_euler=Euler((.31,0,0))
        refresh()
        turn(h,'head',x=-11,z=-22)
        turn(h,'neck2',x=-6,z=-9)
        turn(h,'warm.R',x=9,y=16,z=-11)
    if i>=15:
        turn(h,'neck2',x=-20,z=14)
        turn(h,'neck4',x=-28,z=19)
        turn(h,'head',x=-12,z=17)
        turn(h,'warm.R',x=-16,y=-21,z=14)
        turn(h,'warm.L',x=18,y=21,z=-16)
    head=joint(h,'head',1)
    cam=framing([h],1.147,1.31,rise,roll,lens,x=-.015,y=.03,look=head,stop=1.54)
    print('DRAFT',project(head))
    rock,wall,dust=burnt_city(4.6,13)
    scoria(3.17,rock)
    # Magma visible beneath the heaved slabs.
    for k in range(11):
        a=k*tau/11
        p=V((cos(a),sin(a),0))
        start=p*1.04+V((0,0,.047))
        rng=Random(371+k)
        path=[start+p*z+V((rng.uniform(-.16,.19),rng.uniform(-.19,.19),.003)) for z in np.arange(0,5,.38)]
        trail=detail(tube(path,[.043*(1-j/len(path)) for j in range(len(path))],shine('#ff8711',2.67),6))
        if k%2:
            detail(lamp('POINT',start+V((0,0,.38)),'#ff420c',1.27,size=.38))
    light=shine('#ff7011',3.6)
    before=set(bpy.data.objects)
    for side in (-1,1):
        for j in range(4):
            p=V((side*(2.06+j*.34),1.82,.05))
            curling_fire(p,2.7+j*1.46,side*.23)
    for o in set(bpy.data.objects)-before:detail(o)
    detail(lamp('POINT',head+V((0,-.31,-.36)),'#ff7911',.97,size=.21))
    if i>=5:
        tip=joint(h,'head',3.11)
        mouth=tip.lerp(joint(h,'jaw',2.19),.57)
        mark=set(bpy.data.objects)
        curling_fire(mouth,1.82,.47 if i>=12 or yaw>0 else -.47)
        for ob in set(bpy.data.objects)-mark: detail(ob)
        print('Mouth',project(tip),project(mouth))
    shower((0,-1.17,3.74),(5,3,5.4),light,n=119,lean=-.34)
    body_light((0,0,3.31),4.24,'#ff6517',ev=-1.36)
    detail(lamp('AREA',(3.34,-4.44,6.89),'#3e9aff',7.71,to=head,size=2.21))
    return bodies(h)



def debt(i):
    # On the day the city was repaid, only one shadow left its ramparts.
    t,face,rise,roll,long=[
        (22,16,-6,-13,39),(25,-22,-9,17,46),(31,-38,8,13,39),
        (35,27,16,24,32),(40,-24,-5,-18,41),(28,7,-16,-7,33),(37,34,23,19,36),(35,-24,17,-25,36),(43,-32,1,-19,36),(29,-25,-3,22,41)][i]
    fly=t<33
    h=hero_at('ashkarion','attack',t,face,xyz=(0,0,1.16 if fly else 0),
              angles=[('head',8,-2,-face*.47),('wing1.L',-12,7,11),('wing2.R',9,4,-19),
                      ('wing2.L',-4,-10,-8),('tail2',-13,-4,-8),('tail3',-7,-10,11)])
    p=joint(h,'head')
    blade=farthest(h,'sword')
    framing([h],1.123,1.409,rise,roll,long,y=.036,look=p,stop=1.68)
    rock,wall,stone=burnt_city(3.38,21,False)
    # A single beam of light breaks between battlements.
    for j in range(-6,7):
        x=1.46*j-.57
        top=-.06*sin(4*j)
        block((x,1.41,top-.57),(1.45,7.36,1.14),wall,.081)
        if abs(x)>1.43:
            block((x,3.86,.69),(1.46,.73,1.52),wall,.054)
            block((x,3.86,1.83),(1.04,.62,.86),rock,.039)
            block((x,3.68,1.31),(1.48,.99,.21),stone,.016)
    for j in (-1,1):
        for n in range(3):
            a=V((j*(.61+n*1.47),3.92+n*.06,.04))
            mark=set(bpy.data.objects)
            curling_fire(a,6.43+n*1.39,-.28)
            for ob in set(bpy.data.objects)-mark:detail(ob)
    hot=shine('#ff9c1b',3.85)
    if fly:
        scales_in_wind((0,1,.12),1.64,89,17,lambda s:(sin(7*s)*1.63,cos(s*7)*.64,s*1.49))
        detail(lamp('SPOT',(-1.01,4.7,7.81),'#ff6416',257,to=(1.7,-2.4,0),size=.51,angle=42))
        detail(glint(blade,.215,shine('#ffffeb',3.42),-14))
    else:
        if i>=6:
            for n in range(5):
                for j in range(-4,5):
                    block((1.61*j+(n%2)*.68,-3.24-n*1.45,-.49),(1.58,1.44,.95),wall,.051)
        change=set(bpy.data.objects)
        bolt(V((blade.x,blade.y,.04)),(0,1.41,.043),'#ff7819',r=.039,forks=3,rough=.043,power=4.0)
        for ob in set(bpy.data.objects)-change:detail(ob)
        burst(blade,(0,0,.73),hot,.061,1.17,23)
    body_light((0,0,3.43),4.74,'#ff7413',ev=-1.51)
    detail(lamp('AREA',(3.11,-3.38,7.61),'#76c3ff',7.78,to=p,size=2.47))
    detail(lamp('SPOT',p+V((-1.63,-1.98,.53)),'#fffbb9',3.63,to=p,size=.53,angle=29))
    return bodies(h)


def impatient(i):
    # The cook had one bucket left. The egg found it.
    clip,t,yaw,rise,roll,lens=[('attack',24,-27,12,14,48),('attack',33,20,19,-8,41),
        ('summon',39,-12,6,-4,43),('idle',60,21,4,16,40),('idle',62,15,16,11,47),('summon',40,-19,22,-8,42),('idle',32,-8,11,-13,55)][i]
    h=hero_at('ovember',clip,t,yaw)
    for j,deg in enumerate((-3,9,-8,4,-3,7,-9)):turn(h,'leaf'+str(j),x=deg,z=deg*.32)
    if i>=2:turn(h,'cap',x=-12 if i<=3 else -4,y=-4)
    cp=joint(h,'core',.64)
    framing([h],1.002,1.299,rise,roll,lens,y=.096,look=cp,stop=1.34)
    fire=shine('#ffc224',1.75)
    rock=theater()
    elm=patina('Floorboards','#411e12','#b76931',4.4,.57,.11,(11,.64,1),.028)
    band=metal('#687084')
    for j in range(-9,10):
        block((j*.291,.4,-.078),(.285,8,.15),elm,.014)
    for j in range(-4,5):
        p=V((1.16*j,1.96,.59))
        block(p,(1.094,.24,3.31),elm,.024)
        if j==0:
            block((p.x,p.y-.24,1.28),(.92,.079,.96),solid('#f7e7c9'),.014,'Calendar',(2,3,8))
            block((p.x,p.y-.296,1.69),(.93,.058,.18),solid('#981812'),.013,'Top leaf',(2,3,8))
            for y in range(4):
                for x in range(5):
                    block(((x-2)*.147,p.y-.29,1.46-.143*y),(.092,.041,.089),band,.006)
        elif j%2:
            block((p.x,p.y-.23,1.41),(.16,.32,3.57),rock)
    # A tin milk pail is tipping. Its handle is caught in the jagged opening.
    s=-1 if yaw>0 else 1
    bound=V((cp.x+s*.31,cp.y-.50,cp.z-.7))
    bound.z=.268
    if i>=4:
        # The pail has already hit the floor, handle bent by the bite.
        bound=V((s*.715,-.674,.21))
    before=set(bpy.data.objects)
    pot=lathe('Dented tin',bound,[(0,0),(.224,0),(.317,.46),(.329,.49),(.291,.49),(.213,.029),(0,.029)],band,32,rot=(46,23*s,0))
    for k in (0,.38,.47):
        where=bound+pot.rotation_euler.to_matrix()@V((0,0,k))
        hoop(where,.23+k*.199,.017,metal('#dccda2'),rot=(46,23*s,0))
    left=bound+V((-.25,-.26,.26))
    right=bound+V((.25,-.26,.26))
    grabbed=cp+V((0,-.46,-.14))
    if i>=4:grabbed=bound+V((-.18*s,-.32,.427))
    feather_paths([left,left+V((-.046,0,.22)),grabbed,right+V((.04,0,.21)),right],.027,band)
    for o in set(bpy.data.objects)-before:detail(o)
    burst(grabbed,(s,0,0),fire,.06,.18,9)
    detail(glint(grabbed,.093,shine('#fffec4',2.98),11))
    for n in range(8):
        a=tau*n/8
        p=V((.67*cos(a),.51*sin(a),.01))+bound*.92
        p.z=.018
        bead(p,(.113,.162,.011),solid('#fff6d2'))
    detail(lamp('POINT',grabbed+V((.04,-.061,.05)),'#ffb21d',.18,size=.111))
    body_light((0,0,1.11),1.73,'#fda136',ev=-1.33)
    return bodies(h)


scenes={'dravenna':last_scale,'cindermaw':eruption,'ashkarion':debt,'ovember':impatient}
