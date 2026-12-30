"""Last Hall. The winter surf brings back the longship and all its crew."""
from .studio import *


def timber():
    return patina('Timber','#1c1423','#684332',5,.62,.04,(2,2,.31),.044)


def frost():
    return patina('Frost','#808ca2','#eef6ff',4,.61,.08,(1.31,.51,2),.051)


def spruce(p,r,wood,needles,snow):
    disk(p+V((0,0,.46*r)),.027*r,.952*r,wood,n=7)
    for row in range(4):
        k=.27-row*.036
        pt=p+V((0,0,.169+row*.171))*r
        lathe('Firs',pt,[(0,.056*r),(k*r,0),(.018*r,.391*r)],needles,9,smooth=False)
        if row>0:
            lathe('Snow',pt+V((0,0,.053*r)),[(0,.012*r),(k*.96*r,0),(0,.367*r)],snow,9,smooth=False)


def timberline(s,slope=0):
    pine=solid('#152338',.74)
    wood=timber()
    snow=frost()
    stone=patina('Icebound rock','#212433','#756f73',6,.73,.05,(1,1,2.55),.047)
    far_sky('#374052','#183651',(.481,'#f7f6ef'),4.14)
    rng=Random(37)
    for k in range(-4,6):
        z=s*rng.uniform(.93,2.8)
        x=k*1.163*s
        slab((x,9.08*s,-.3*s),1.4*s,z,k+82,stone)
        slab((x,9.08*s,z-.72*s),.89*s,1.05*s,k+82,snow)
    for k in range(-7,8):
        depth=rng.uniform(2.51,6.14)
        x=(.432*k+rng.uniform(-.26,.26))*s
        spruce(V((x,depth*s,s*(slope*depth-.22))),rng.uniform(.87,2.37)*s,wood,pine,snow)
    return stone,snow,wood


def powder(p,s,dir=1):
    flakes=shine('#eefbff',2.51)
    rng=Random(35+dir)
    for j in range(21):
        r=s*rng.uniform(.019,.061)
        v=V((rng.random()**.8*dir,rng.random()*.67,rng.random()**1.51*.64))*s
        bead(p+v,(r*1.6,r,r*.934),flakes,n=6)
        if j%4==0:
            v2=v+V((.41*s*dir,.36*s,.13*s))
            tube(path_curve(p,p+v2*.61+V((0,0,.21*s)),p+v2),np.linspace(.034*s,.003*s,23),flakes,6)


def winter_lantern(p,s,wood):
    iron=metal('#242b35')
    beam(p-V((0,0,.53))*s,p,(.074*s,.074*s),wood,.009*s)
    for z in (-.052,.216):
        disk(p+V((0,0,z))*s,s*.131,.036*s,iron,n=8)
    detail(disk(p+V((0,0,.088))*s,s*.101,.271*s,shine('#ffac5f',4.6),n=8))
    lathe('Lamp hood',p+V((0,0,.213*s)),[(.18*s,0),(.029*s,.13*s)],iron,8,smooth=False)
    detail(lamp('POINT',p+V((0,-.18,.11))*s,'#ff8124',.37*s*s,size=.121*s))


def sledge(i):
    action,t,yaw,rise,roll,lens=[('attack',28,29,11,-27,33),('summon',30,-38,19,24,37),
        ('attack',33,54,14,-19,42)][i]
    h=hero_at('ursvald',action,t,yaw,angles=[('head',-3,5,-yaw*.3),('paw.R',9,7,0)])
    p=joint(h,'head')
    framing([h],1.132,1.24,rise,roll,lens,y=-.066,look=p,stop=1.83)
    _,snow,wood=timberline(1.37,.147)
    block((0,.37,-.334),(13,19,.58),snow,.005,rot=(8,0,0))
    # Two pairs of old tracks on the slope. This is his ninth run.
    ice=solid('#728fb1',.32)
    for n in range(-1,2):
        for side in (-1,1):
            trail=[V((.127*side+n*.49+.592*sin(t*2.16),t,t*.141-.041)) for t in np.linspace(.15,4.,37)]
            tube(trail,.026,ice,6)
        if n:winter_lantern(V((n*1.473,1.618,.813)),1.05,wood)
    for side in (-1,1):
        powder(V((side*.433,-.13,.012)),.561,side)
    body_light((0,0,.591),1.64,'#71d5ff',key='#ffe0bb',ev=-1.74)
    return bodies(h)


def bough(p,q,r,wood,snow):
    top=V((0,0,1.))
    line=path_curve(p,p.lerp(q,.439)-top*r*.71,q)
    diam=np.linspace(r,.632*r,23)
    tube(line,diam,wood,13)
    tube([v+top*d*.759 for v,d in zip(line,diam)],diam*.39,snow,9)


def gossip(i):
    action,t,yaw,rise,roll,lens=[('attack',20,-43,-6,-13,42),('summon',28,53,7,16,45),
        ('summon',7,-55,13,18,38)][i]
    h=hero_at('skvaldur',action,t,yaw,(0,0,.146 if i!=1 else .02),angles=[
        ('head',-3,-7,-yaw*.17),('ear.L',7,13,7),('tail3',-7,8,4),('tail5',9,0,0)])
    p=joint(h,'head')
    framing([h],1.082,1.303,rise,roll,lens,y=.044,look=p,stop=1.92)
    _,snow,wood=timberline(2.23)
    side=1 if yaw<0 else -1
    # He springs off the last branch before the squirrel's winter stash.
    start=V((side*1.76,1.06,-.027))
    end=V((-side*1.29,-.47,-.147))
    tube([start+V((0,0,-5.2)),start,start+V((side*.48,0,5.13))],[.891,.63,.524],wood)
    bough(start,end,.319,wood,snow)
    for j in range(3):
        a=V((-side*(.24+j*.4),.641,1.9+j*.49))
        bough(start+V((0,0,j*.5+1.81)),a,.073,wood,snow)
    for n in range(8):
        a=tau*n/8
        p0=V((-.931*side+.233*cos(a),-.27+.19*sin(a),.054))
        tube([p0,p0+V((.21*side,-.023,.159))],[.041,.009],wood,n=6)
    powder(V((side*.361,-.07,.095)),.511,side)
    shower((.06,.88,1.23),(1.93,1.81,1.62),shine('#fff6e1',2.81),n=39,lean=.92)
    body_light((0,0,1.2),2.22,'#ffd780',reach=-side,ev=-1.48)
    return bodies(h)


def waterline(s):
    water=patina('Black surf','#172132','#2d3547',7,.224,.52,(.43,1.85,2),.127)
    snow=frost()
    rock=patina('Black basalt','#1b1b28','#515668',4,.77,.09,(1,1,2.13),.028)
    block((0,3*s,-.18*s),(27*s,33*s,.34*s),water)
    far_sky('#523353','#1c2538',(.472,'#d4def3'),3.1)
    for side in (-1,1):
        for i in range(9):
            p=V(((1.48+i*.871)*side,3.42-.56*i,-.04))*s
            h=s*(.53+.6*cos(i*2.15)+i*.136)
            slab(p,1.6*s,h,75+i,rock)
            slab(p+V((0,0,h*.76)),.83*s,h*.27,75+i,snow)
    foam=shine('#e7f1ff',1.4)
    rng=Random(63)
    for j in range(81):
        v=V((rng.uniform(-2.8,2.81),rng.uniform(-1.61,2.74),-.01))*s
        bead(v,(rng.uniform(.029,.229)*s,.012*s,.002*s),foam,n=8)
    return snow,rock


def shield_at(p,r,rot,wood):
    iron=metal('#687683',.44)
    prev=set(bpy.data.objects)
    disk(p,r,.14*r,wood)
    hoop(p,r,.062*r,iron,n=32)
    bead(p,(.197*r,.197*r,.251*r),iron)
    for j in range(13):
        a=tau*j/13
        bead(p+V((.893*cos(a),.893*sin(a),.07))*r,.03*r,iron,n=6)
    group(set(bpy.data.objects)-prev,p,rot,'Shield')


def beach_warden(i):
    clip,t,yaw,rise,roll,lens=[('summon',44,49,18,9,47),('idle',36,-46,23,-15,43),
        ('summon',23,54,16,-7,37)][i]
    h=hero_at('skaldvegg',clip,t,yaw,angles=[('head',8,4,-yaw*.32),
        ('rear2',11,4,7),('fin.L',-7,0,-12)])
    p=joint(h,'head')
    framing([h],1.064,1.19,rise,roll,lens,y=.068,look=p,stop=1.87)
    _,rock=waterline(2.62)
    wood=timber()
    # A gap at the rear. An abandoned shield has just washed ashore.
    side=1 if yaw<0 else -1
    p0=V((side*.31,-1.11,.103))
    shield_at(p0,.533,(13,11,18),wood)
    slab((-1.171,1.31,-.16),.57,.37,38,rock)
    for j in range(3):
        x=1.6+j*.68
        beam((x,2.31,-.17),(x+.312,2.31,.95+j*.37),(.19,.23),wood,.014)
    for q in (-1,1):
        powder(V((q*.744,.33,.067)),.831,q)
    body_light((0,0,.827),2.91,'#81ddff',key='#ffd8a9',reach=side,ev=-1.39)
    return bodies(h)


scenes={'ursvald':sledge,'skvaldur':gossip,'skaldvegg':beach_warden}


def longhall(s,x,y,wood,snow):
    # A bow-shaped roof, an iron ridge, a row of firelit windows.
    dark=solid('#25212c')
    iron=metal('#503e31')
    warm=shine('#ffba69',2.9)
    origin=V((x,y,0))
    block(origin+V((0,0,.456))*s,(2.043*s,3.074*s,1.06*s),dark)
    for side in (-1,1):
        for k in range(5):
            q=origin+V((side*(.157+.19*k),-1.562,.446))*s
            block(q,(.062*s,.083*s,.91*s),wood,.014*s)
            if k<4:
                detail(block(q+V((side*.089,-.012,.229))*s,(.132*s,.039*s,.261*s),warm))
        for n in range(6):
            a=origin+V((side*1.21,n*.687-1.795,.743))*s
            b=origin+V((-side*.187,n*.687-1.795,2.084))*s
            beam(a,b,(.13*s,.13*s),wood,.021*s)
        block(origin+V((side*.59,0,1.33))*s,(1.72*s,3.47*s,.107*s),iron,rot=(0,side*44,0))
        block(origin+V((side*.64,0,1.376))*s,(1.72*s,3.49*s,.064*s),snow,rot=(0,side*44,0))
    block(origin+V((0,-1.563,.43))*s,(.303*s,.088*s,.87*s),wood,.021*s)
    beam(origin+V((0,-1.821,1.95))*s,origin+V((0,1.89,1.93))*s,(.092*s,.093*s),wood,.01*s)


def messenger(i):
    action,t,yaw,rise,roll,lens=[('attack',22,-49,13,24,37),('summon',21,39,-11,-17,42),
        ('attack',13,42,26,-25,36),('summon',29,-58,11,14,46),
        ('summon',17,53,13,-11,43),('attack',21,29,-6,-23,41),
        ('summon',24,17,4,-26,42),('attack',21,-28,14,22,37),('summon',30,23,-8,14,43)][i]
    h=hero_at('hrafnor',action,t,yaw,(0,0,2.33),
         angles=[('wa.L',-12,8 if i<3 else -16,-16),('wa.R',17,12 if i<3 else 31,11),
             ('head',9 if i<3 else 4,-7,-yaw*.12 if i<3 else 3),('tail1',-22,0,0)])
    if i>=6:
        turn(h,'wa.R',x=-24,y=-7,z=-8)
        turn(h,'wa.L',x=8,y=-14,z=-10)
        turn(h,'head',x=-5,y=-3,z=-14 if i==7 else 13)
        turn(h,'la.R',x=-9,z=-13)
    p=joint(h,'head')
    framing([h],1.127,1.34,rise,roll,lens,y=.063,look=p,stop=2.19)
    _,snow,wood=timberline(3.31)
    block((0,0,-.169),(23.,29.,.31),snow)
    longhall(1.539,-1.591,3.043,wood,snow)
    longhall(1.93,3.357,4.68,wood,snow)
    # He brushes the snow from the roof, the tidings secret beneath his foot.
    gold=metal('#eb9a39')
    leather=solid('#92291c')
    a=joint(h,'lc.R',.78)
    band=a+V((-.069,-.063,-.141))
    detail(disk(band,.13,.584,leather,(13,-64,4),14))
    detail(hoop(band,.137,.022,gold,(13,-64,4)))
    detail(tube([a,band],.018,gold,n=7))
    beam((-2.471,.921,1.058),(.09,1.26,2.54),(.23,.18),wood,.02)
    beam((2.1,.921,1.28),(-.231,1.26,2.54),(.23,.18),wood,.02)
    powder(V((-.26,1.32,2.31)),1.11,-1)
    shower((0,1.,3.21),(3.28,2.17,2.31),shine('#e5f7ff',1.71),lean=-1.09,n=63)
    body_light((0,0,3.21),3.34,'#83ecff',key='#ffe0a8',ev=-1.28)
    return bodies(h)


def chain_between(a,b,r,iron):
    tangent=(b-a).normalized()
    span=(b-a).length
    step=max(2,round(span/r/1.78))
    v=V((0,1,0))
    normal=tangent.cross(v).normalized()
    for i in range(step):
        center=a.lerp(b,i/step)
        side=normal if i%2==0 else normal.cross(tangent)
        path=[center+(tangent*cos(t)*1.32+side*sin(t)*.83)*r for t in np.linspace(0,tau,21)]
        detail(tube(path,.219*r,iron,8))


def chainbreaker(i):
    action,t,yaw,rise,roll,lens=[('attack',31,-48,6,-18,46),('summon',49,-41,-5,-9,43),
        ('attack',19,51,18,19,38),('attack',27,61,15,21,52),
        ('attack',33,-52,21,-13,47),('summon',33,-49,12,-11,43)][i]
    h=hero_at('vargrim',action,t,yaw,(0,0,.211 if action=='attack' else .009),
        angles=[('tail1',16,2,-9),('neck2',2,1,-yaw*.24),('head',1 if i<3 else 8,7,-yaw*.21),('link2',-8,14,9)])
    p=joint(h,'head')
    framing([h],1.127,1.282,rise,roll,lens,y=.047,look=p,stop=2.32)
    rock,snow,_=timberline(3.196)
    block((0,0,-.226),(23.,21.,.423),snow)
    for side in (-1,1):
        for j in range(3):
            slab((side*(1.714+j*.39),3.214,.01),.633,1.746+j*.859,j+3,rock)
    # One end still hangs from the collar, the other rips out of the snow.
    side=1 if yaw<0 else -1
    anchor=V((side*1.47,-1.37,.147)) if i<3 else V((side*1.04,-.758,-.25))
    iron=metal('#353042')
    disk(anchor,.264,.73,iron,n=9)
    hoop(anchor+V((0,0,.309)),.267,.04,iron,(90,0,0))
    start=joint(h,'link3',.99)
    end=anchor+V((0,0,.42))
    knot=start.lerp(end,.164 if i<3 else .257)
    chain_between(knot,end,.129,iron)
    burst(start,(-side*.63,0,.03),shine('#ffd586',4.13),.074,.39,12)
    detail(glint(start,.167,shine('#fffceb',3.47),38))
    detail(lamp('POINT',start+V((0,-.19,0)),'#ffb336',.52,size=.17))
    powder(anchor,.937,side)
    body_light((0,0,1.34),3.14,'#a6ebff',reach=side,ev=-1.57)
    return bodies(h)


def skiff(p,s,wood):
    # A shallow faering, its sail reefed as the cliffs move.
    dark=metal('#474253')
    ivory=solid('#efbe8c')
    for j in range(5):
        path=[p+V((x,.11*cos(x*2.11),.171*x*x+.036*j))*s for x in np.linspace(-.96,.96,19)]
        tube(path,.046*s,wood,n=7)
    for x in (-1,1):
        tube(path_curve(p+V((.77*x,0,.239))*s,p+V((1.21*x,0,.403))*s,
                     p+V((1.21*x,0,.65))*s),.064*s,wood,7)
    for j in range(5):
        disk(p+V((j*.289-.58,-.073,.119))*s,.138*s,.037*s,dark,(90,0,0))
    beam(p,p+V((0,0,1.56))*s,(.046*s,.044*s),wood)
    beam(p+V((-.771,0,1.121))*s,p+V((.7,0,.983))*s,(.092*s,.096*s),ivory)
    detail(mesh([p+V((.01,0,1.556))*s,p+V((-.691,-.08,1.417))*s,p+V((0,0,1.39))*s],
           [(0,1,2)],solid('#9b4226'),False,'Pennant'))


def breathing_cliff(i):
    action,t,yaw,rise,roll,lens=[('summon',61,-36,11,-11,43),('attack',26,28,13,18,39),
        ('idle',83,38,9,12,42),('summon',69,36,16,9,41),('attack',17,-24,21,-14,42),
        ('attack',41,-32,9,8,46)][i]
    h=hero_at('verdorm',action,t,yaw,angles=[('head',9,-3,-yaw*.35),('jaw',4,0,0),('barb1.L',-7,5,-7)])
    p=joint(h,'head')
    framing([h],1.129,1.261,rise,roll,lens,y=.112,look=p,stop=3.91)
    snow,_=waterline(5.33)
    if i<3:skiff(V((-.91 if yaw>0 else .76,-2.367,-.003)),.66,timber())
    else:skiff(V((-.21 if yaw>0 else .36,-2.423,-.003)),.634,timber())
    rng=Random(88)
    # The coast is shedding islands of ice.
    for j in range(23):
        t=j*tau/23
        width=rng.uniform(.13,.32)
        slab((2.32*cos(t),2.27*sin(t),-.073),width,rng.uniform(.08,.24),j+37,snow)
    for side in (-1,1):powder(V((side*1.76,-.947,.082)),1.06,side)
    body_light((0,0,2.164),4.696,'#72eaff',key='#ffe7cd',reach=-1,ev=-1.47)
    return bodies(h)


def barrow(s,snow,stone):
    # The megalithic grave left open to the aurora.
    for k in range(-2,3):
        q=V((k*.571,1.479,.012))*s
        block(q,(.303*s,.45*s,1.193*s),stone,.047*s,rot=(0,5*k,0))
    block((0,1.47*s,.716*s),(2.19*s,.666*s,.238*s),stone,.056*s,rot=(0,-7,0))
    block((0,1.47*s,.873*s),(1.91*s,.595*s,.121*s),snow,.036*s,rot=(0,-7,0))
    block((0,0,-.1*s),(9*s,6*s,.18*s),snow)
    for j in range(3):
        glow=shine(['#2ebba7','#217aa0','#72cfb3'][j],1.48,.46)
        coords=[]
        for t in np.linspace(-4.3,4.3,49):
            z=2.+.46*cos(t+j*.391)+j*.26+.216*sin(t*1.731)
            a=V((t,4.3,z))*s
            coords.extend([a,a+V((.181,0,.512+.177*sin(t*6.71)))*s])
        detail(mesh(coords,[(n,n+2,n+3,n+1) for n in range(0,len(coords)-2,2)],glow,True,'Aurora'))


def the_ship_wakes(i):
    action,t,yaw,rise,roll,lens=[('attack',32,46,16,8,46),('summon',51,-42,13,-13,37),
        ('attack',40,-53,21,14,43),('summon',46,-31,18,-8,43),('attack',36,39,11,13,47),
        ('summon',55,-55,21,14,43)][i]
    h=hero_at('drakhavn',action,t,yaw,angles=[('head',9,2,-yaw*.24),
        ('neck3',2,-2,-yaw*.09),('jaw',6,0,0),('tail3',-3,0,14)])
    p=joint(h,'head')
    framing([h],1.138,1.36 if i<3 else 1.192,rise,roll,lens,y=.043 if i<3 else .091,look=p,stop=3.62)
    stone=theater()
    snow=frost()
    barrow(6.46,snow,stone)
    for side in (-1,1):
        powder(V((2.29*side,.07,.051)),1.982,side)
        slab((3.47*side,.217,-.291),.716,1.38,13+side,stone)
    # The king's circlet did not board the departing ship.
    spot=V((.117,-2.864,.13)) if i<3 else V((.41,-2.174,.195))
    brass=metal('#cd9138')
    detail(hoop(spot,.457,.058,brass,(9,5,-8)))
    for j in range(8):
        a=tau*j/8
        q=spot+V((.457*cos(a),.457*sin(a),.07*sin(a)))
        detail(lathe('Circlet',q,[(.084,0),(.018,.264 if j%2 else .191)],brass,9))
    detail(lamp('POINT',spot+V((.231,-.64,.81)),'#ffb535',1.619,size=.51))
    body_light((0,0,3.36),7.327,'#56fac7',key='#ffdcad',ev=-1.37)
    return bodies(h)


scenes.update({'hrafnor':messenger,'vargrim':chainbreaker,'verdorm':breathing_cliff,'drakhavn':the_ship_wakes})


def last_hall(i):
    # Firelight returns to the empty hall. A single shield wakes all the others.
    action,t,yaw,rise,roll=[('summon',42,-53,9,-8),('idle',33,46,13,12),('summon',51,32,-1,-6)][i]
    h=hero_at('skaldvegg',action,t,yaw,angles=[('head',6,-7,-yaw*.24)])
    p=joint(h,'head')
    framing([h],.978,1.062,rise,roll,41,y=-.137,look=p,stop=2.17)
    wood=timber()
    theater()
    roof=patina('Rafters','#171b26','#5b4337',4,.69,.07,(1,1,.36),.036)
    ice=shine('#bceaff',2.81,.86)
    ember=shine('#ffb75d',3.31)
    block((0,5.29,1.77),(17,.389,6),wood)
    for k in range(-9,10):
        block((k*.337,0,-.137),(.331,11,.257),wood,.021)
    for side in (-1,1):
        for j in range(5):
            x=side*2.274
            y=-.627+1.237*j
            block((x,y,1.507),(.242,.311,3.16),roof,.018)
            beam((x,y,2.78),(-x*.14,y,4.34),(.213,.147),wood,.02)
            shield_at(V((x-side*.218,y-.33,1.78)),.613,(90,0,side*-39),wood)
            if j>0:winter_lantern(V((x-side*.622,y-.296,.467)),1.03,wood)
            q=V((x-side*.228,y-.335,1.78))
            detail(hoop(q,.646,.026,ice,(90,0,side*-39)))
            detail(lamp('POINT',q+V((-.27*side,-.37,0)),'#4bc4ff',.81,size=.34))
        k=V((side*.93,-1.2,.071))
        a=k+V((side*.781,.11,.386))
        b=k+V((side*.671,2.84,1.61))
        stroke(k,a,b,.022,ice)
        burst(k,(.47*side,0,.613),ice,.093,.474,9,11+side)
    for j in range(11):
        block((.31*(j-5),5.04,2.372),(.183,.073,1.26),ember)
    detail(lamp('AREA',(0,3.5,2.01),'#ffb553',3.684,to=p,size=1.633))
    body_light((0,0,.882),2.682,'#57d9ff',key='#ffecc7',ev=-1.47)
    return bodies(h)


def wake(i):
    # A raven calls from the ship's brow while a wolf wakes it from below.
    side=1 if i==0 else -1
    ship=hero_at('drakhavn','summon',[37,45,52][i],side*[39,48,32][i],(0,.238,1.697),.836,
        angles=[('head',13,0,-21*side),('neck3',5,0,9*side)])
    mouth=joint(ship,'head',.7)
    wolf=hero_at('vargrim','summon',47,side*-48,(side*1.63,-1.41,.01),.846)
    bird=hero_at('hrafnor','summon',26,side*31,(-side*1.483,-1.069,.61),.537)
    framing([ship,wolf,bird],1.116,1.294,[-1,9,3][i],[9,-9,-13][i],46,y=.018,look=mouth,stop=4.8)
    stone=theater()
    snow=frost()
    barrow(5.619,snow,stone)
    for source in [joint(wolf,'head'),joint(bird,'head')]:
        end=joint(ship,'body')
        sign=1 if source.x>0 else -1
        q=source.lerp(end,.63)+V((sign*.927,-.416,.441))
        t=source+V((0,0,.318))
        stroke(t,q,end,.081,shine('#52ffbd',3.72))
        stroke(t+V((.09,0,0)),q+V((.35,0,0)),end,.022,shine('#a6ffec',5.71))
        burst(q,(0,0,1),shine('#c5ffdf',4.2),.181,.71,11)
    detail(lamp('AREA',(0,-.684,1.987),'#47ffcc',9.64,to=mouth,size=3.173))
    body_light((0,0,3.266),6.777,'#93fbb4',key='#ffe7cf',ev=-1.62)
    return bodies(ship,wolf,bird)


def long_winter(i):
    # Even the serpent that ringed the world is trapped under the breaking ice.
    action,t,yaw,rise,roll=[('defend',32,-39,17,-15),('summon',62,38,32,13),('defend',24,36,13,-11)][i]
    h=hero_at('verdorm',action,t,yaw,angles=[('jaw',14,0,0)])
    p=joint(h,'head')
    framing([h],1.063,1.17,rise,roll,38,y=.018,look=p,stop=2.33)
    waterline(4.61)
    rng=Random(94)
    glass=patina('Ice','#33467b','#79d3f6',2,.169,.39,(1.17,.48,.713),.051)
    for n in range(23):
        a=n*tau/23
        q=V((2.264*cos(a),2.073*sin(a),-.07))
        span=(.413+.17*rng.random())
        height=(.781+1.71*rng.random())*(1.36+.91*sin(a))
        detail(slab(q,span,height,103+n,glass))
        tip=q+V((-.236*cos(a),-.236*sin(a),height))
        stroke(q,q.lerp(tip,.65),tip,.039,shine('#bdfeff',3.63))
    for j in range(91):
        a=V((rng.uniform(-3.61,2.65),rng.uniform(-1.682,2.271),rng.uniform(-.06,5.67)))
        d=V((-.481,.044,-.774))*rng.uniform(.167,1.17)
        tube([a,a+d],[.008,.022],shine('#eaffff',1.68,.624),4)
    shower((0,0,2.55),(3.86,2.75,3.37),shine('#fdffff',2.16),n=84,lean=.69)
    detail(lamp('AREA',(1.419,-1.281,.319),'#4bebff',8.276,to=p,size=2.263))
    body_light((0,0,1.677),4.681,'#9eedff',ev=-1.78)
    return bodies(h)


scenes.update({'field_norse':last_hall,'make_norse':wake,'sign_norse':long_winter})
