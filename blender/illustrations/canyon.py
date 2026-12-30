"""Fossil Canyon. The warm amber in the plates is the last light the valley gets."""
from .studio import *
from .glacier import prism


def mesa(at,k,rng,sediment,cap):
    p=V(at)
    center=p.copy()
    h=rng.uniform(.85,1.24)
    n=11
    bands=[(0,1.23),(.19,1.11),(.35,.82),(.36,.83),(.65,.746),
           (.68,.81),(.695,.603),(.894,.556),(.9,.601),(1,.59)]
    width=[rng.uniform(.79,1.21) for j in range(n)]
    v=[]
    for z,r in bands:
        for j in range(n):
            a=tau*j/n
            at=center+k*V((cos(a)*r*width[j]*.36+z*.08,sin(a)*r*width[j]*.31,
                                    h*(z+.024*cos(a*3+.24))))
            v.append(at)
    for j in range(len(bands)-1):
        start=n*j
        mesh(v[start:start+2*n],[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)],
             cap if j in (2,5,7) else sediment,False,'Sandstone bed')
    mesh(v[-n:],[tuple(range(n))],cap,False,'Flat top')


def frond(p,h,shade,seed):
    r=Random(seed)
    root=V(p)
    for leaf in range(7):
        a=tau*(leaf+r.random())/7
        up=V((0,0,1))
        d=V((cos(a),sin(a),0))
        cross=up.cross(d).normalized()
        k=h*r.uniform(.41,1)
        line=path_curve(root,root+up*k,root+d*k*.81+up*k*.52,11)
        tube(line,[k*.021*(1-j/11) for j in range(11)],shade,5)
        verts=[]
        for j in range(1,10):
            t=j/11
            c=line[j]
            v=(line[j+1]-c).normalized()
            for sign in [-1,1]:
                tip=c+k*(cross*(.16*sign*sin(t*pi))+v*.184-up*t*.057)
                verts.extend([c,c+v*k*.064,tip])
        mesh(verts,[(j,j+1,j+2) for j in range(0,len(verts),3)],shade,False,'Fern')


def canyon(k,seed,wind=1,bones=False):
    rng=Random(76+seed)
    sky=far_sky('#d0ad9c','#334b61',(.531,'#ffe0ad'),2.12,depth=157)
    sky.scale=(3,1,4)
    stone=patina('Siltstone','#2a2233','#956133',3.4,.83,.043,(1.32,1.26,6.37),.062)
    cliff=patina('Shale','#603025','#957851',4,.62,.091,(.86,.61,5.76),.11)
    dust=patina('Dust','#52404c','#a68960',6,.876,.062,(.81,.74,1.1),.087)
    block((0,0,-k*.32),(33*k,26*k,.63*k),dust)
    leaf=solid('#223338',.61)
    for j in range(2):
        for ix in range(-4,5):
            x=ix*1.41+.641*sin(3*ix+seed)
            y=4.23+3.5*j+rng.uniform(0,1.94)
            size=rng.uniform(1.71,3.61)+1.16*j
            if abs(x)<1.37:size*=.561
            mesa(V((x,y,0))*k,size*k,rng,stone,cliff)
    for side in [-1,1]:
        for j in range(9):
            x=rng.uniform(1.29,2.76)
            y=rng.uniform(.63,3.12)
            slab(V((x*side,y,-.04))*k,.31*k,rng.uniform(.27,1.7)*k,seed*11+j,stone)
        frond(V((side*.84,.71,-.016))*k,rng.uniform(.37,.84)*k,leaf,seed+side)
    for j in range(33):
        a=tau*rng.random()
        r=k*rng.uniform(.41,1.34)
        slab((r*cos(a),r*sin(a),-.03*k),rng.uniform(.024,.089)*k,rng.uniform(.013,.078)*k,seed+j,cliff)
    if bones:
        ivory=solid('#d4c89d')
        for side in [-1,1]:
            for j in range(6):
                y=k*(1.37+.26*j)
                a=V((1.171*side,y/k,-.21))*k
                b=V((1.84*side,y/k+.24,1.62))*k
                c=V((.59*side,y/k+.14,1.46))*k
                rib=path_curve(a,b,c,21)
                tube(rib,[.057*k*(1-t*.87) for t in np.linspace(0,1,len(rib))],ivory,8)
    fog=shine('#ffeac8',1.53,.121)
    for j in range(7):
        p=V((rng.uniform(-1,1),rng.uniform(.53,2.01),rng.uniform(.15,.57)))*k
        bead(p,(1.3*k,.26*k,.133*k),fog,n=16).visible_shadow=False
    return stone,dust


def kick(at,side,k,seed=23):
    r=Random(seed)
    ochre=solid('#7b5838',.71)
    sun=shine('#fec576',1.86)
    for i in range(29):
        t=r.random()
        dx=t*r.uniform(.16,.683)
        p=V(at)+k*V((side*dx,r.uniform(-.07,.23),.012+t*t*r.uniform(.04,.463)))
        h=r.uniform(.007,.041)*k
        slab(p,h,h*1.18,i,ochre)
        if i%3==0:
            spark=detail(tube([p,p+k*V((.061*side,.03,.017))],[.003*k,.0001],sun,5))
            spark.visible_shadow=False


def gate(p,k,r):
    # Splinters are still following the arc of the blow.
    timber=patina('Sun-dried cedar','#583d2a','#c59155',6,.81,.08,(1.72,.76,.24),.16)
    metal_band=metal('#47392f')
    for j in range(16):
        d=1 if j%2 else -1
        base=p+k*V((r.uniform(-.52,.23),r.uniform(-.14,.19),d*r.uniform(.041,.24)))
        size=k*r.uniform(.24,.72)
        slab(base,.024*k,.063*k,j,timber)
        beam(base,base+V((-size*.58,.017,size*d)),(.063*k,.061*k),timber,.014)
    for side in (-1,1):
        v=p+V((k*.61*side,.66*k,-p.z))
        block(v+V((0,0,.79*k)),(.267*k,.29*k,1.617*k),timber,.018)
        for j in range(3):block(v+V((0,0,k*(.24+.51*j))),(.278*k,.31*k,.057*k),metal_band,.017)
    beam(p+V((-.612,.71,.79))*k,p+V((.622,.71,1.12))*k,(.11*k,.14*k),timber,.024)


photos={
 'stegorin':[('summon',41,53,8,-12),('attack',32,-43,17,11),('defend',23,-59,-2,13),('summon',47,34,11,-26),('attack',28,-34,4,16)],
 'ankylord':[('attack',33,-52,17,-17),('summon',39,39,11,21),('attack',45,31,28,-14),('attack',38,-20,11,-17),('attack',41,73,16,-24),('summon',44,-57,16,-13),('attack',21,33,9,18),('defend',17,46,14,17),('summon',36,-36,11,-31),('defend',21,39,16,32),('summon',45,-25,16,-24)],
 'domelet':[('attack',32,-21,1,-17),('summon',42,-33,6,11),('attack',35,-46,17,-12),('attack',34,-39,7,-17),('attack',36,-52,0,9),('summon',36,-39,-8,-11),('attack',26,36,12,18),('summon',43,-19,11,-16)],
 'pipraptor':[('summon',17,36,3,17),('attack',13,53,6,-17),('attack',26,-44,9,14)],
 'tricerion':[('defend',13,31,-4,-12),('summon',43,-24,11,-16),('attack',30,16,-3,13)],
 'regnath':[('summon',42,32,-7,-21),('attack',36,-28,9,14),('attack',25,-22,1,-9),('summon',42,64,4,-15),('attack',21,-55,-7,14),('attack',28,-51,11,-31),('summon',49,36,3,21),('summon',53,-51,-13,13),('attack',29,-31,2,-28),('summon',53,-32,-10,22),('attack',31,34,3,22)]
}


def turn_of_day(name,i):
    n=list(photos).index(name)
    action,when,yaw,rise,roll=photos[name][i]
    s=1 if yaw>0 else -1
    h=hero_at(name,action,when,yaw,angles=[('neck',-6 if n in (4,5) else 4,0,-7*s),
        ('head',2 if n in (2,3) else -7,3,-7*s),('tail2',-6,3,11*s),('tail4',-9,-4,17*s)])
    if i>=3:
        turn(h,'head',x=-6,z=-17*s if n==5 else -13*s)
        turn(h,'tail2',x=5,y=13,z=18*s)
        turn(h,'tail3',y=-6,z=13*s)
    size=[1.933,2.36,1.69,1.63,3.16,3.96][n]
    k=size
    eye=joint(h,'head')
    snout=joint(h,'head',1.01)
    weapon=farthest(h,'tail5') if n==1 else eye
    framing([h],1.111,1.34 if i>=8 else 1.31,rise,roll,37 if i>=8 else 56 if i>=3 else 34 if n in (1,3,5) else 43,x=.014*s,y=.016 if i>=8 else .076,
              look=eye,stop=2.17)
    r=Random(24+n)
    cliff,dust=canyon(k,n,bones=n in (0,4,5))
    foot=joint(h,'foot.L' if s<0 else 'foot.R',1)
    kick(foot,-s,k,131+n)
    if n==0:
        frond(V((k*.13,0,.12)),k*.693,solid('#2f593d'),178)
        slab((0,.24,.02),k*.89,k*-.32,13,cliff)
    elif n==1:
        gate(weapon+V((0,.51,.07)),k*.71,r)
        burst(weapon,(-s,.2,.12),shine('#ffc644',3.45),.167,.34*k,15)
        detail(glint(weapon+V((0,-.12,.02)),.072*k,shine('#fffab3',3.85)))
    elif n==2:
        if i>=5:
            gate(snout+V((.013,.91,.09)),k*.792,r)
            for j in range(16):
                dy=r.uniform(-.33,.11)
                p=snout+V((r.uniform(-.41,.51),dy,.642+r.random()*.66))
                beam(p,p+V((r.uniform(-.67,.59),.21,.227)),(.071,.073),cliff)
        else:gate(snout+V((.19,-.12,.21)) if i>=3 else snout,k*.73 if i>=3 else k,r)
        detail(glint(snout+V((-.17,-.14,.12)),.077*k,shine('#fffca5',3.41)))
    elif n==3:
        broken=joint(h,'foot.R',1)
        for j in range(12):
            a=tau*j/12
            v=V((cos(a)*.61,sin(a)*.46,r.uniform(.01,.42)))
            p=broken+v
            slab(p,.111,.11,j,solid('#dfccaa'))
        for side in (-1,1):
            bead((side*.76,.53,.219),(.184,.173,.287),solid('#dfca8d'))
    elif n==4:
        lamp('SUN',(2,9,3),'#ffba22',4.61,to=(0,0,.11),size=.028)
        source=eye+V((-.071,1.41,.77))
        detail(rays(source,[(V((k*t,-1.61,.015)),V((k*(t+.17),-1.61,.021))) for t in [-.61,-.18,.24]],shine('#ffd544',2.21,.141)))
    else:
        # A startled flock points back toward the gap where he appeared.
        bird=solid('#151922')
        for j in range(14):
            x=r.uniform(-1.31,1.17)
            a=V((x,2.31,1.96-.57*abs(x)+r.uniform(-.19,.23)))*k
            for side in [-1,1]:
                mesh([a,a+V((side*.042,.024,.034))*k,a+V((side*.122,.012,-.013))*k],[(0,1,2)],bird,False,'Flight')
    body_light((0,0,k*.63),k*1.18,'#ffab29',ev=-1.372)
    detail(lamp('AREA',(1.1*k,-.53*k,1.42*k),'#6eccff',k*k*.557,to=eye,size=.98*k))
    detail(lamp('SPOT',eye+V((-.67,-.7,.41))*k,'#ffd8b4',k*k*.187,to=eye,size=.231*k,angle=32))
    print('CREST',project(eye),project(weapon))
    return bodies(h)


scenes={k:lambda i,k=k:turn_of_day(k,i) for k in photos}

def breakfast(i):
    # One scavenger will become Regnath. Keep the meal and the new silhouette in one view.
    yaw,t,rise,roll=[(-48,30,13,7),(-21,40,-4,-12),(28,22,7,-16)][i]
    baby=hero_at('pipraptor','attack',t,yaw,xyz=(-.4,-1.47,.02),angles=[('neck',21,-8,7),('head',18,6,7)])
    ace=hero_at('regnath','summon',39,yaw*.63,(.74,2.23,.31),.798,
               angles=[('head',13,0,-yaw*.33),('tail1',-8,2,17)])
    prey=hero_at('engrenix','defend',31,15,scale=.61,tilt=(67,0))
    at=joint(baby,'head',1)
    place(prey,at.x,at.y,.04)
    # A petrified rival. Broken jewels are visibly inanimate.
    for ob in prey['body']:
        for slot in ob.material_slots:slot.material=metal('#705440')
    framing([baby,ace,prey],1.113,1.41,rise,roll,41,y=.078,look=at,stop=2.07)
    cliff,dust=canyon(2.81,38,bones=True)
    faint=solid('#94520c',.67,.23,glow='#ffa313',power=1.24)
    for ob in ace['body']:
        for slot in ob.material_slots:slot.material=faint
    scales=[at,joint(baby,'hips'),joint(ace,'hips'),joint(ace,'head')]
    feather_paths(scales,.093,shine('#ffbf29',2.67))
    burst(at,(0,0,.7),shine('#ff9637',3.84),.087,.43,13)
    body_light(at,3.23,'#ffb812',ev=-1.5)
    return bodies(baby,ace,prey)


def twice(i):
    h=hero_at('tricerion','attack',[27,32,36][i],[25,-28,18][i],angles=[('head',-11,-5,2)])
    p=joint(h,'head')
    framing([h],.993,1.26,8,[8,-12,21][i],41,y=.071,look=p,stop=2.11)
    cliff,dust=canyon(2.71,13)
    # Two distinct sweeping cuts, not a second dinosaur.
    for side in (-1,1):
        start=p+V((-2.11,-.33,1.74+.47*side))
        ctrl=p+V((side*1.46,-1.11,.91))
        end=p+V((2.11,-1.31,-1.93+side*.87))
        stroke(start,ctrl,end,.047,shine('#ed6a13',2.9))
        stroke(start,ctrl,end,.013,shine('#ffec6e',3.36))
        kick(end,-1,1.04,142+side)
    body_light(p,3.27,'#ff8834',ev=-1.53)
    return bodies(h)


def preserve(i):
    h=hero_at('stegorin','summon',41,71,xyz=(0,0,.137))
    k=2.16
    framing([h],.864,1.01,[31,10,17][i],[12,4,-9][i],36,y=-.094)
    stone,dust=canyon(k,301,bones=True)
    # The great amber spine of the valley runs through the same ridge as the live herd.
    r=Random(189)
    for j in range(17):
        t=j/16
        c=V((-3.1+5.42*t,1.08+1.08*sin(pi*t),.09))
        resin=solid('#ffab1f',.27,.31,glow='#ed6b14',power=1.37)
        hgt=.45+2.65*sin(t*pi)**1.36
        detail(prism(c,V((.36*cos(t*pi),-.58,hgt)),.38,[resin,resin,shine('#fbc614',1.78)],r))
        detail(lamp('POINT',c+V((0,-.16,.34)),'#ffad04',.46,size=.26))
    for j in range(5):
        side=1 if j%2 else -1
        a=V((r.uniform(-.82,.81),.04,.07))
        b=V((side*.51,-1.51,.08))
        c=V((side*2.53,-2.71,.08))
        stroke(a,b,c,.019,shine('#fbc42f',2.63))
    body_light((0,0,.91),2.43,'#ffb039',ev=-1.45)
    return bodies(h)


scenes.update({'make_dino':breakfast,'sign_dino':twice,'field_dino':preserve})
