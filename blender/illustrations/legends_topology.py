"""Dragons of the old observatory. Follow the spine all the way back to its first scale."""
from .studio import *


def quartz():
    return patina('Glacial slate','#132038','#656592',5,.326,.31,(1.261,.871,.59),.057)


def midnight(s):
    far_sky('#383044','#161439',(.492,'#9198be'),2.14)
    shower((0,4.211*s,.736*s),(2.316*s,1.491*s,2.143*s),shine('#dcdbff',2.13),
        seed=91,n=94,lean=.421)
    return quartz(),metal('#af7e53'),metal('#263544')


def ticks(center,r,brass,crystal,tilt=(0,0,0)):
    objects=set(bpy.data.objects)
    center=V(center)
    hoop(center,r,r*.034,brass,n=64)
    hoop(center,r*.874,r*.008,brass,n=64)
    for j in range(40):
        axis=V((cos(tau*j/40),sin(tau*j/40),0))
        beam(center+axis*r*.889,center+axis*r*(1.189 if j%5==0 else .962),(.021*r,.046*r),brass)
        if j%5==0:
            bead(center+axis*r*1.143,.052*r,crystal)
    pieces=set(bpy.data.objects)-objects
    group(pieces,center,tilt,'Meridian')
    return pieces


def distant_instruments(s):
    slate,brass,iron=midnight(s)
    for j in range(9):
        h=(.36+.851*sin(j*4.732))*s
        q=V(((j-4)*.674*s,2.619*s,h))
        disk(q-V((0,0,1.61))*s,.189*s,3.227*s,slate,n=11)
        disk(q,.281*s,.14*s,iron,n=13)
        if j%2==0:
            hoop(q+V((0,0,.483))*s,.41*s,.032*s,brass,(90,0,13*j))
            bead(q+V((0,0,.483))*s,.092*s,iron)
    return slate,brass,iron


def compass(q,r,angle):
    # The needle has one bright end which follows the animal's gaze.
    q=V(q)
    brass=metal('#ad7e3a')
    rim=metal('#151838')
    detail(disk(q,r,.21*r,rim,n=48))
    for v in (1,.841):
        detail(hoop(q+V((0,0,.126*r)),r*v,.036*r,brass))
    x=V((cos(angle),sin(angle),0))
    y=V((-sin(angle),cos(angle),0))
    for side in (-1,1):
        base=q+V((0,0,.176*r))
        tip=base+x*r*.827*side
        detail(mesh([base+y*.159*r,base-y*.159*r,tip,base+V((0,0,.147*r))],
            [(0,3,2),(2,3,1)],brass if side==1 else metal('#cadbf1'),False,'Compass needle'))
    detail(bead(q+V((0,0,.311*r)),.077*r,shine('#ffca4d',3.16)))

def light_scales(p,s,reach=1):
    detail(lamp('POINT',p+V((-.044,-.091,.041))*s,'#6cfaff',.088*s*s,size=.095*s))
    body_light((0,0,.531*s),s,'#ae6eff',key='#fff0e3',reach=reach,ev=-1.347)


def standing_pool(i):
    action,t,yaw,tilt,rise,roll,lens=[('stance',17,34,14,28,-11,38),
        ('attack',21,-21,-8,17,21,44),('summon',51,21,24,36,-16,39),
        ('idle',40,-18,27,37,19,32),('stance',60,-27,37,24,-11,32),('summon',59,13,15,34,-24,39)][i]
    h=hero_at('torulon',action,t,yaw,(0,0,.141),tilt=(tilt,0),
        angles=[('head',-7,4,-yaw*.31),('jaw',7,0,0)])
    if i>=3:
        turn(h,'head',x=17,y=-3,z=-13)
        turn(h,'jaw',x=13)
    p=joint(h,'head')
    framing([h],1.113,1.241,rise,roll,lens,y=.043,look=p,stop=2.041)
    s=2.551
    stone,_,_=distant_instruments(s)
    water=patina('Pool','#0c2440','#2e476b',6,.214,.51,(.661,2.127,1.213),.051)
    disk((0,0,-.126),3.14,.236,water,n=72)
    for r in (2.644,2.81,2.994):hoop((0,0,0),r,.071,stone)
    points_=points(h)
    contact=V(points_[np.argmin(points_[:,2])])
    contact.z=.017
    # First circular ripple, before the compass has finished a turn.
    for r in [.274,.533,.712]:
        detail(hoop(contact,r,.006,shine('#b7fcff',1.941)))
    if i<3:compass(V((.146,-.151,.069)),.342,.576)
    else:compass(V((.171,.416,.069)),.357,-.871)
    burst(contact,(0,0,.918),shine('#82eaff',2.671),.058,.346,10)
    light_scales(p,s)
    return bodies(h)


def double_lock(i):
    action,t,yaw,tilt,rise,roll,lens=[('idle',26,-29,21,26,16,39),
        ('stance',51,31,12,19,-24,46),('summon',65,-19,17,32,15,37),
        ('summon',67,-16,12,19,17,34),('idle',47,19,18,32,9,38),('stance',79,-24,23,11,13,39)][i]
    h=hero_at('catenyx',action,t,yaw,(0,0,.493),tilt=(tilt,0),
        angles=[('head',-7,-3,8),('jaw',8,0,0)])
    p=joint(h,'head')
    framing([h],1.119,1.308,rise,roll,lens,y=.066,look=p,stop=2.39)
    stone,brass,iron=midnight(2.841)
    block((0,.316,-.224),(14,11,.426),stone)
    ticks((-.93 if i<3 else 1.71,2.88,1.139),1.841,brass,iron,(79,15,39))
    for sign in (-1,1):
        q=V((sign*1.64,.74,.09))
        disk(q,.261,.734,iron)
        hoop(q+V((0,0,.289)),.286,.042,brass)
        for n in range(6):
            a=V((sign*(.716+.331*n),-.444+.11*n,.106+.017*n))
            hoop(a,.193,.037,iron,(90 if n%2 else 0,-14,11))
    # An iron chain has just opened where its two links pulled apart.
    burst(V((-.74,-.51,.131)),(0,-.27,1.23),shine('#ffbf59',3.716),.081,.391,13)
    detail(lamp('POINT',(-.716,-.421,.179),'#ffbf34',.523,size=.171))
    light_scales(p,2.972,-1)
    return bodies(h)


def three_strands(i):
    action,t,yaw,tilt,rise,roll,lens=[('idle',32,33,19,22,15,39),('stance',96,-20,29,21,-16,39),
        ('summon',53,16,13,27,-22,44),('stance',84,26,13,36,-11,33),
        ('idle',99,-22,23,24,16,35),('summon',58,15,14,31,19,41)][i]
    h=hero_at('trefyrn',action,t,yaw,(0,0,.232),tilt=(tilt,4),
        angles=[('head',-4,6,-yaw*.31),('jaw',7,0,0)])
    p=joint(h,'head')
    framing([h],1.113,1.291,rise,roll,lens,y=.021,look=p,stop=2.679)
    _,brass,_=distant_instruments(3.274)
    plank=patina('Balcony','#33232a','#804447',4,.57,.061,(.37,5.783,1),.047)
    for j in range(-9,9):block((0,j*.33,-.126),(11,.321,.236),plank,.011)
    for sign in (-1,1):
        block((2.51*sign,1.76,.977),(.26,.31,1.95),plank,.017)
        for j in range(2):
            q=V((2.51*sign,1.76,1.426+j*.131))
            hoop(q,.219,.061,brass)
            end=V((1.19*sign,.11,.541))
            tube(path_curve(q,(1.641*sign,.061,.836),end),.047,plank,8)
            for k in range(4):
                fiber=end+V((-.21*sign,.11*k,.211*(k-2)))
                tube([end,fiber],[.019,.002],plank,6)
    # A king's coronet is still tangled in the rope left by the sailors.
    ring=V((.343,-1.064,.138)) if i<3 else V((-.167,-.64,.18))
    detail(hoop(ring,.489,.051,brass))
    for j in range(7):
        q=ring+V((cos(tau*j/7),sin(tau*j/7),0))*.489
        detail(lathe('Point',q,[(.111,0),(.017,.319)],brass,7))
    light_scales(p,3.928,1)
    return bodies(h)


scenes={'torulon':standing_pool,'catenyx':double_lock,'trefyrn':three_strands}


def mirror_garden(i):
    action,t,yaw,tilt,rise,roll,lens=[('stance',81,29,13,21,-14,42),('idle',0,-19,3,24,11,39),
        ('summon',72,16,18,16,21,44),('idle',40,18,-6,26,13,39),
        ('stance',34,-12,3,31,-17,46),('summon',79,-21,-6,17,-11,47)][i]
    h=hero_at('tetranyx',action,t,yaw,(0,0,.41),tilt=(tilt,4),
        angles=[('head',-8,-4,-yaw*.25),('jaw',9,0,0)])
    if i>=3:
        turn(h,'head',x=14,z=-5)
    p=joint(h,'head')
    framing([h],1.103,1.287,rise,roll,lens,y=.037,look=p,stop=2.816)
    slate,_,iron=midnight(4.16)
    # Four mirrors. Turn them a quarter turn and their empty frames still agree.
    wall=metal('#59697f',.16)
    for k in range(6):
        a=tau*(k+.31)/6
        v=V((sin(a),cos(a),0))
        q=V((3.26*cos(a),3.441,2.17+1.731*sin(a)))
        block(q,(2.21,.116,3.196),wall,.017,rot=(-14,90-a*180/pi,11))
        beam(q-v*1.83,q+v*1.88,(.127,.136),iron)
    block((0,0,-.139),(17,12,.226),slate)
    glass=metal('#bad5e4',.174)
    rng=Random(11)
    # A single mirror has just come apart beneath the lowest loop.
    xyz=points(h)
    c=V(xyz[np.argmin(xyz[:,2])])
    c.z=.042
    for q in (c,c+V((.127,0,-.017))):hoop(q,1.343,.063,iron)
    for k in range(19):
        a=tau*k/19
        dr=V((cos(a),sin(a),0))
        v=c+dr*rng.uniform(.58,1.18)+V((0,0,.119+rng.random()**2*.644))
        blade=V((-.163*sin(a),.163*cos(a),-.076))
        detail(mesh([v-blade,v+dr*rng.uniform(.32,.841),v+blade,v+V((0,0,.242))],
            [(0,1,3),(1,2,3),(2,0,3),(0,2,1)],glass,False,'Broken mirror'))
    burst(c,(0,0,1.14),shine('#a2ffff',2.31),.137,.741,14)
    detail(lamp('POINT',c+V((.147,-.216,.26)),'#5fc5ff',2.317,size=.249))
    light_scales(p,4.003,1)
    return bodies(h)


def navigator(i):
    action,t,yaw,tilt,rise,roll,lens=[('stance',28,-21,9,18,11,43),
        ('summon',62,14,12,21,-17,39),('idle',96,-12,4,31,16,42),('idle',44,13,-3,31,9,47),('summon',67,-17,2,34,-16,43),
        ('stance',22,-23,3,26,16,39)][i]
    h=hero_at('pentavyrn',action,t,yaw,(0,0,.263),tilt=(tilt,-6),
        angles=[('head',-6,4,-yaw*.38),('jaw',9,0,0)])
    if i>=3:
        turn(h,'head',x=21,z=9 if i==3 else -14)
    p=joint(h,'head')
    framing([h],1.127,1.334,rise,roll,lens,y=.052,look=p,stop=2.769)
    stone,brass,iron=midnight(4.124)
    # The celestial navigator has lost a single bead on its orbit.
    disk((0,0,-.28),5.661,.52,stone)
    for r in (1.226,2.379,3.014,4.26):
        hoop((0,0,.05),r,.048,brass,n=68)
    rng=Random(33)
    for k in range(8):
        a=tau*k/8+.146
        q=V((3.139*cos(a),3.161*sin(a),.136))
        disk(q,.219,.361,iron)
        bead(q+V((0,0,.281)),rng.uniform(.076,.319),brass)
    for k in (-1,1):
        path=[V((4.28*cos(t),3.703*sin(t),1.146+1.771*sin(t*k*.721+1.31))) for t in np.linspace(.04,pi,37)]
        tube(path,.057,brass,n=10)
        for j in (3,9,18,28,35):bead(path[j],rng.uniform(.114,.351),iron)
    v=V((.141,-.312,.776)) if i<3 else V((.067,0,1.578))
    detail(bead(v,.261,metal('#ffd369')))
    detail(hoop(v,.351,.027,brass,(23,21,0)))
    detail(lamp('POINT',v+V((.176,-.221,.27)),'#ffc145',1.336,size=.169))
    light_scales(p,4.297,-1)
    return bodies(h)


def great_knot(i):
    action,t,yaw,tilt,rise,roll,lens=[('summon',79,11,5,16,7,46),
        ('idle',61,-18,11,21,-14,48),('stance',22,17,9,18,9,41),('idle',27,9,-8,26,-6,47),
        ('stance',101,-12,-5,29,-16,47),('summon',91,18,-2,31,16,43)][i]
    h=hero_at('nodurath',action,t,yaw,(0,0,.37),tilt=(tilt,0),
        angles=[('head',-9,-3,-yaw*.16),('jaw',7,0,0)])
    if i>=3:
        turn(h,'head',x=12,z=-12 if i==4 else 9)
    p=joint(h,'head')
    framing([h],1.138,1.376,rise,roll,lens,y=.034,look=p,stop=3.532)
    _,brass,iron=distant_instruments(4.76)
    # The last rope bridge to the observatory has just snapped in two.
    wood=patina('Broken causeway','#352635','#644646',3,.72,.076,(.43,3.71,.99),.026)
    for j in range(7):
        y=-.861-j*.777
        block((0,y,-.121+j*.007),(4.22,.67,.226),wood,.042,rot=(0,j*.39,3.83*cos(j)))
    for sign in (-1,1):
        q=V((sign*2.281,-.963,.697))
        block(q,(.283,.264,1.866),wood,.02)
        for dz in (.36,.56):
            hoop(q+V((0,0,dz)),.232,.076,iron)
            start=q+V((0,0,dz))
            end=V((sign*2.753,.357,1.821+dz))
            tube(path_curve(start,start+V((sign*.461,.954,.163)),end),.067,brass,8)
            for n in range(5):
                d=V((.083*n-.156,.312,.3-.101*n))
                tube([end,end+d],[.022,.003],brass,n=6)
            tube([start,start+V((0,-6.431,-.362))],.097,iron,n=7)
    heart=joint(h,'heart')
    detail(lamp('AREA',heart+V((0,-1.81,-.64)),'#51ffcb',8.612,to=heart,size=1.471))
    for j in range(11):
        q=V((1.263*cos(j*tau/11),-.416,1.136+.136*sin(j*tau/11)))
        stroke(q,q.lerp(heart,.37)+V((.846*cos(j*tau/11),0,.974)),heart,.016,shine('#a6ffe3',2.13))
    light_scales(p,5.68,1)
    return bodies(h)


scenes.update({'tetranyx':mirror_garden,'pentavyrn':navigator,'nodurath':great_knot})


def floor_of_orbits(i):
    # A small dragon lifts every brass weight from the orrery at once.
    h=hero_at('torulon','stance',[39,68,79][i],[-24,28,16][i],(0,0,.33),tilt=(19,3),
        angles=[('head',11,0,-6),('jaw',13,0,0)])
    p=joint(h,'head')
    framing([h],.856,1.102,[31,26,37][i],[-9,14,6][i],42,y=.049,look=p,stop=2.66)
    stone,brass,iron=distant_instruments(2.143)
    disk((0,0,-.106),2.913,.167,stone)
    ticks((0,0,.021),1.713,iron,brass)
    for r in (.631,1.11,1.871):
        detail(hoop((0,0,.043),r,.013,shine('#5fdfa6',2.413)))
    for j in range(7):
        a=tau*j/7+.261
        v=V((1.423*cos(a),1.423*sin(a),.029))
        q=v+V((0,0,.497+.314*sin(a*2.053)))
        detail(bead(q,.117+.051*(j%2),brass))
        stroke(v,v.lerp(q,.627),q,.009,shine('#afecff',3.174))
        detail(hoop(v,.162,.014,shine('#66eada',2.861)))
    detail(lamp('POINT',(0,0,.271),'#5afaff',.831,size=.261))
    light_scales(p,2.576,-1)
    return bodies(h)


def splice(i):
    # A pair of paths feeds the same opening knot from opposite spindles.
    h=hero_at('trefyrn','tie',[31,42,49,47,51,56][i],[-23,29,-14,23,-27,-17][i],(0,0,.618),tilt=(21,6),
        angles=[('head',4,3,-7),('jaw',7,0,0)])
    if i>=3:
        turn(h,'head',x=11,z=10 if i==3 else -7)
    p=joint(h,'head')
    framing([h],1.027,1.164,[19,26,18,37,33,24][i],[16,-14,12,-21,16,-8][i],42,y=.108,look=p,stop=2.36)
    stone,brass,iron=midnight(3.461)
    block((0,1.143,-.182),(23,21,.33),stone)
    for j in range(-3,4):
        x=j*1.711
        beam((x,4.762,-.16),(x,4.762,7.441),(.176,.139),iron)
        hoop((x,4.43,2.311+.612*sin(j)),1.161,.157,iron,(90,0,0))
    dest=joint(h,'a29' if i<3 else 'a13')
    for side in (-1,1):
        q=V((1.136*side,-.917 if i<3 else -1.317,.236))
        detail(disk(q,.421,.543,brass))
        for dz in (-.141,-.031,.079,.189):
            detail(hoop(q+V((0,0,dz)),.426,.04,shine('#ab82ff',2.147)))
        mid=V((2.361*side,-.446,1.471))
        color='#8369ff' if side<0 else '#2adab7'
        stroke(q,mid,dest,.093,shine(color,2.686))
        stroke(q,mid+V((0,-.071,.093)),dest,.031,shine('#eeffff',3.133))
    burst(dest,(0,0,.31),shine('#ccffef',3.669),.148,.611,11,26)
    detail(lamp('POINT',dest+V((0,-.34,.12)),'#7bfff2',1.071,size=.241))
    light_scales(p,3.662,-1)
    return bodies(h)


def two_free(i):
    t=i%3
    left=hero_at('torulon','idle',[9,27,31][t], [31,18,27][t],(-1.276,-.347,.317),.967,
        tilt=(23,-8),angles=[('head',14,-4,11),('jaw',11,0,0)])
    right=hero_at('torulon','stance',[42,68,53][t],[-32,-19,-23][t],(1.173,.316,1.113 if t==0 else .716),
        .987,tilt=(26,14),angles=[('head',7,3,-11),('jaw',17,0,0)])
    if i>=3:
        turn(left,'head',x=-13,z=24)
        turn(right,'head',x=-15,z=-26)
    p=joint(left,'head')
    framing([left,right],1.128,1.231,[28,33,19][t],[-21,27,18][t],39,y=.018,look=p,stop=3.14)
    stone,brass,iron=midnight(3.346)
    block((0,0,-.243),(14,19,.476),stone)
    # The double gate has come open. An empty spool is still turning between them.
    for side in (-1,1):
        pos=V((side*2.371,2.071,1.213))
        block(pos,(3.23,.351,4.184),stone,.034,rot=(0,0,side*27))
        for j in range(4):
            q=pos+V((-.83*side,-.833,j*.86-.739))
            disk(q,.277,.131,brass,rot=(90,0,0))
    if i>=3:
        for row in range(3):
            for side in (-1,1):
                x=side*(2.083+.716*row)
                v=V((x,2.914,.257))
                disk(v,.248,6.363,iron,n=13)
                hoop(v+V((0,0,2.071)),.273,.037,brass)
        for j in range(3):
            hoop((.331,3.381,.746),3.176+.396*j,.101,iron,(90,0,0))
        block((0,4.12,2.81),(7.41,.241,7.326),shine('#dbfaee',1.81))
    spool=V((0,-.683,.187))
    detail(disk(spool,.337,.369,metal('#b49958')))
    for dz in (-.109,.174):detail(hoop(spool+V((0,0,dz)),.344,.037,iron))
    for side in (-1,1):
        q=spool+V((side*.971,.643,.144))
        stroke(spool,spool+V((side*.393,-.427,.196)),q,.031,shine('#afffe4',2.314))
    burst(spool,(.17,0,1.116),shine('#84ffe6',3.016),.19,.832,11,9)
    detail(lamp('POINT',spool+V((0,0,.481)),'#6ffff1',2.146,size=.271))
    light_scales(p,3.483)
    return bodies(left,right)


scenes.update({'field_topology':floor_of_orbits,'make_topology':splice,'sign_topology':two_free})
