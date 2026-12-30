"""Sunrise on the long stair. Statues that wake before their makers."""
from .studio import *


def stonework(wet=False):
    return patina('Limestone','#343042','#9d9988',4,.33 if wet else .82,
                  .12,(1,1.3,1.65),.043)


def column(x,y,z,height,width,mat):
    p=V((x,y,z))
    r=width*.5
    block(p+V((0,0,r*.18)),(r*2.93,r*2.93,r*.36),mat,r*.035)
    for h in (0,height):
        lathe('Moulding',p+V((0,0,h)),[(1.36*r,r*.32),(r*1.33,.52*r),(r,.71*r)],mat)
    lathe('Column',p,[(r,.52*r),(r*.91,height+r*.37)],mat,20,smooth=False)
    for j in range(14):
        a=tau*j/14
        v=V((cos(a),sin(a),0))*r
        tube([p+v*.998+V((0,0,r*.69)),p+v*.908+V((0,0,height+.38*r))],r*.05,mat,6)
    block(p+V((0,0,height+r*.81)),(r*2.91,r*2.91,r*.38),mat,.035*r)


def hill_temples(s,stone):
    # The distant temple facades sit below the top city.
    far_sky('#626875','#152033',(.55,'#fff6db'),2.8)
    for k,(x,y,z) in enumerate([(-4,6.4,1.45),(3.62,6.8,1.06),(.27,11,2.06)]):
        c=V((x,y,z))*s
        slab(c-V((0,0,6*s)),1.82*s,5.89*s,k+41,stone)
        block(c,(2.61*s,2.9*s,.31*s),stone)
        for j in range(6):disk(c+V((.426*(j-2.5),-1.28,.62))*s,s*.082,s*.94,stone,n=10)
        block(c+V((0,0,1.12))*s,(2.65*s,3*s,.22*s),stone)
        for d in (-1,1):
            block(c+V((d*.67,0,1.392))*s,(1.49*s,3.14*s,.147*s),stone,rot=(0,d*15,0))


def sea(s,z=0):
    # Ripples pressed into an undulating sheet, brightest near the crest.
    blue=patina('Wind on the bay','#152238','#45687d',6,.19,.47,(.43,3,.82),.13)
    wave=lambda x,y:z+s*(.04*sin(4*y+.8*cos(x*4.38))+.035*cos(1.3*x+y*3)+.013*sin(14*y+x*7))
    n=75
    pts=[(x*s,y*s,wave(x,y)) for x in np.linspace(-9,9,n) for y in np.linspace(-6,17,n)]
    mesh(pts,[(k,k+n,k+n+1,k+1) for k in range(n*n-n) if k%n!=n-1],blue,True,'The bay')
    white=shine('#c9ebff',1.2)
    rng=Random(52)
    for _ in range(80):
        x,y=rng.uniform(-2,2),rng.uniform(-1.33,2.6)
        bead((x*s,y*s,wave(x,y)+.02*s),(rng.uniform(.016,.13)*s,.011*s,.003*s),white,n=7)


def splash(p,side,s=1):
    foam=shine('#c7efff',2.55)
    mist=shine('#cfe2ff',1.51,.71)
    rng=Random(97+side)
    for k in range(13):
        end=p+V((side*rng.uniform(.14,.81),rng.uniform(-.19,.44),rng.uniform(.04,.46)))*s
        top=end.lerp(p,.48)+V((0,0,rng.uniform(.22,.75)*s))
        tube(path_curve(p,top,end),np.linspace(.042*s,.004*s,23),mist,6)
        for j in range(3):
            pt=end+(end-top)*(.21*j)+V((0,0,.076*(j+1)*s))
            bead(pt,rng.uniform(.006,.039)*s,foam,n=6)


def out_of_the_net(i):
    clip,t,yaw,rise,roll,lens=[
        ('summon',45,-26,21,-14,37),('idle',28,23,8,12,45),('attack',44,-15,29,17,39),
        ('summon',56,-14,26,-19,43),('summon',43,4,17,12,41),('idle',77,-16,31,18,35)][i]
    h=hero_at('amphorax',clip,t,yaw,angles=[('jar',-4,8,-3),('arm1_2',-32,8,-9),
        ('arm2_3',0,-37,8),('arm6_2',0,31,6),('arm5_3',-25,0,-6)] + ([('arm0_2',-4,0,19),
        ('arm7_2',-4,0,-12),('arm6_3',12,22,4),('arm3_1',32,-14,-30),('arm4_2',30,4,17)] if i>=3 else []))
    eye=joint(h,'eye.L')
    framing([h],1.13,1.27,rise,roll,lens,y=-.033,look=eye,stop=1.81)
    stone=stonework(True)
    hill_temples(2.1,stone)
    sea(3,-.02)
    # A fishing net dragged ashore with him has just parted on a piling.
    post=patina('Old wood','#1e1321','#a29782',4,.76,.03,(4,4,.34),.036)
    rope=solid('#c69b59')
    for side in (-1,1):
        q=V((side*1.83,1.21,.62))
        disk(q,.19,2.18,post,n=11)
        for dz in (.5,.596,.678):hoop(q+V((0,0,dz)),.198,.042,rope)
        piece=V((side*1.26,-.78,.01))
        splash(piece,side,.92)
    for i in range(9):
        for j in (-1,1):
            line=[]
            for k in range(21):
                t=k/20
                x=j*(1.81-t*(.24+i*.116))
                y=1.19+t*1.06
                line.append((x,y,1.22*(1-t)+t*(1.-i*.119)-.3*sin(pi*t)))
            tube(line,.02,rope,5)
            tube([(j*(1.81-t*(.24+u*.116)),1.19+t*1.06,1.22*(1-t)+t*(1.-u*.119)-.3*sin(pi*t))
                for u in range(9) for t in [(i+1)/9]],.016,rope,5)
    # One rope floats forward, following the twist of a reaching arm.
    tip=joint(h,'arm0_5')
    tube(path_curve((-1.8,1.17,1.21),(-1.78,-1.63,-.84),tip),.03,rope,8)
    body_light(eye+V((0,0,-.62)),3.1,'#ffc141',ev=-1.47)
    detail(lamp('AREA',(-1.27,-.63,.09),'#68cfff',1.17,to=eye,size=1.1))
    return bodies(h)


def rampart(s):
    rock=stonework()
    hill_temples(s*1.32,rock)
    for u in range(-3,4):
        for j in range(-2,5):
            block((u*.46*s,j*.54*s,-.19*s),(.447*s,.531*s,.372*s),rock,s*.014)
    for j in range(7):
        x=(j-3)*.61*s
        block((x,1.28*s,.135*s),(.6*s,.51*s,.29*s),rock,.011*s)
        if j%2==0:block((x,1.28*s,.45*s),(.57*s,.46*s,.379*s),rock,.021*s)
    return rock


def arrow(a,b,s):
    a,b=V(a),V(b)
    d=(b-a).normalized()
    tail=b-d*s*.097
    wood=patina('Cedar','#50311a','#977138',3)
    detail(tube([a,b],.017*s,wood,7))
    detail(tube([a+d*.12*s,a],[.043*s,.001],metal('#bac5cd'),4))
    for k in (-1,1):
        detail(mesh([b,tail-d*.19*s,tail-d*.06*s+V((0,0,k*.068*s)),b+V((0,0,k*.043*s))],
                    [(0,1,2,3)],solid('#9f3825'),False,'Fletching'))


def night_watch(i):
    clip,t,yaw,rise,roll,lens=[
        ('summon',39,27,-4,-13,38),('attack',16,-34,8,14,41),('attack',23,17,-10,7,34),
        ('summon',41,24,5,-19,37),('attack',16,35,-9,14,42),('attack',13,-20,3,-8,37)][i]
    h=hero_at('strixaspis',clip,t,yaw,angles=[('head',3,-7,-yaw*.42),
            ('wing1.L',7,-13 if i<3 else -5,-7),('wing1.R',-17,-9 if i<3 else -31,5)])
    p=joint(h,'head')
    framing([h],1.076,1.29,rise,roll,lens,x=.037,y=.05,look=p,stop=1.73)
    rampart(2.81)
    # A single arrow has just been turned aside by the old gold repair.
    pts=attachment(h,'head')
    hit=V(pts[np.argmin(pts[:,1]+.61*pts[:,0]+.71*pts[:,2])])
    arrow(hit,hit+V((-1.02,-.73,-.47)),1.37)
    if i<3:arrow((.59,-.35,.026),(1.77,-.77,.98),1.52)
    burst(hit,(-.61,0,.36),shine('#ffd440',4.7),.072,.39,9)
    detail(glint(hit+V((0,-.1,0)),.194,shine('#fffdc1',3.4),13))
    detail(lamp('POINT',hit+V((0,-.18,0)),'#ff7d1b',.26,size=.12))
    body_light(p,2.48,'#ffd57b',reach=-1,ev=-1.54)
    return bodies(h)


def atelier(s):
    stone=stonework()
    wood=patina('Oak','#191329','#65371e',3,.68,.083,(1,1,.23),.058)
    block((0,0,-.075*s),(8*s,7*s,.15*s),stone)
    for side in (-1,1):
        for j in range(5):
            p=V((side*1.02,.146+j*.53,.9))*s
            block(p,(.124*s,.136*s,2.8*s),wood,.013*s)
            block(p+V((-side*.516*s,0,.954*s)),(1.165*s,.14*s,.158*s),wood,.009*s,rot=(0,side*23,0))
        for j in range(3):
            q=V((side*(.757+j*.181),.921,-.03))*s
            block(q,(.36*s,.4*s,(j+1.2)*.51*s),stone,.023*s)
    for j in range(-4,5):
        if j%3==0:continue
        block((j*.32*s,2.08*s,.71*s),(.264*s,.279*s,2.32*s),stone,.006)
    far_sky('#49586b','#4a5672',(.53,'#fafcff'),3.71)
    return stone,wood


def mallet(p,s,wood):
    orig=set(bpy.data.objects)
    disk(p,.09*s,.93*s,wood,n=10)
    disk(p+V((0,0,.427*s)),.18*s,.604*s,wood,(0,90,0),n=12)
    ring=metal('#565264')
    for x in (-.218,.218):hoop(p+V((x*s,0,.427*s)),.183*s,.018*s,ring,(0,90,0),n=12)
    group(set(bpy.data.objects)-orig,p,(0,78,-18),'Mallet')


def stone_foal(i):
    clip,t,yaw,rise,roll,lens=[('summon',37,-42,0,-9,42),('attack',21,28,-6,14,41),
        ('idle',17,-34,12,9,36),('summon',44,34,2,12,39),('attack',26,-19,10,-23,43),('idle',36,39,-7,-9,47)][i]
    h=hero_at('aurippos',clip,t,yaw,angles=[('wing1.L',10,-14 if i<3 else 1,2),('wing1.R',-3,14 if i<3 else 7,-5),
        ('fore.L',12,0,0),('arm.R',-12,0,4),('head',7,1,-yaw*.36)])
    p=joint(h,'head')
    framing([h],1.073,1.263 if i<3 else 1.36,rise,roll,lens,y=.071 if i<3 else .032,look=p,stop=2.19)
    stone,wood=atelier(3.31)
    mallet(V((-.59,-1.31 if i<3 else -.97,.193)),1.11,wood)
    if i<3:slab((.86,-.67,0),.54,.73,67,stone)
    rng=Random(54)
    for j in range(17):
        a=rng.uniform(0,tau)
        q=V((1.16*cos(a),1.07*sin(a),.14+rng.random()**2*1.54))
        detail(slab(q,rng.uniform(.04,.154),rng.uniform(.095,.27),j,stone))
    # The fracture radiates from the uncarved block.
    for side in ((-1,1) if i<3 else ()):
        stroke((0,-.15,.75),(.816*side,.13,.827),(1.97*side,.64,2.426),.041,shine('#ffe083',3.1))
    detail(lamp('POINT',(.66,-.29,1.04),'#ffac16',1.63,size=.47))
    body_light((0,0,1.86),3.47,'#ffc12a',ev=-1.51)
    return bodies(h)


scenes={'amphorax':out_of_the_net,'strixaspis':night_watch,'aurippos':stone_foal}


def brazier(p,r):
    stone=patina('Fireclay','#331513','#263338')
    ember=shine('#ff630d',3.6)
    detail(lathe('Crucible',p,[(0,0),(.51*r,0),(.93*r,.73*r),(r,.8*r),
                (r*.974,r*.91),(r*.898,r*.91),(r*.86,.67*r)],stone,18))
    detail(disk(p+V((0,0,.76*r)),.86*r,.02*r,ember))
    detail(lamp('POINT',p+V((0,0,r*1.04)),'#ff741c',1.1*r*r,size=r*.42))
    return p+V((0,0,r*.87))


def lion_at_the_forge(i):
    t,yaw,rise,roll,lens=[(23,-42,10,-17,40),(20,32,4,18,42),(25,53,17,8,46),
        (22,45,12,13,56),(23,-55,13,-25,50),(21,49,18,-13,45)][i]
    h=hero_at('trileon','attack',t,yaw,(0,0,.19),angles=[('neck',5,3,-yaw*.21),('head',7 if i<3 else -4,-7,-yaw*.31),
        ('up.L',11 if i<3 else 26,2,8),('up.R',-17,0,-6),('tail1',-12 if i<3 else 27,3,5),('tail3',-17,0,11)])
    p=joint(h,'head')
    framing([h],1.12,1.245,rise,roll,lens,y=.098 if i<3 else .109,look=p,stop=2.24)
    stone=stonework()
    iron=metal('#242834')
    block((0,1.4,-.091),(12,11,.17),stone)
    # The broken doors of a crowded foundry.
    for side in (-1,1):
        x=1.46*side
        column(x,2.46,-.1,3.44,.33,stone)
        for n in range(9):
            block((x+side*(1.21+.23*(n%2)),2.42,n*.42),(2.34,.49,.408),stone,.02)
        for j in range(5):
            block((x+side*(j*.136-.08),2.96,1.6),(.145,.13,3.2),iron,.012,rot=(0,side*12,-8))
        for z in (.52,1.93):
            beam((x-.51,2.82,z),(x+.87,2.82,z+.17*side),(.09,.045),iron)
    far_sky('#202537','#1c183d',(.477,'#ffc78a'),3.6)
    for j in (range(3) if i<3 else (0,)):
        x=[-.81,.92,1.19][j] if i<3 else (.09 if i!=4 else .69)
        q=brazier(V((x,[-.77,.31,-.62][j],.01)),[.56,.42,.31][j])
        burst(q,(.39,0,1.1),shine('#ffae1b',4.2),.116,.351,10,27+j)
    # The last molten seam still drips between the stone chest and bronze flank.
    waist=joint(h,'hips').lerp(joint(h,'chest'),.69)
    light=shine('#ffb427',3.92)
    for j in range(3):
        a=waist+V(((j-1)*.133,-.147,.09))
        end=a+V((-.32 if yaw>0 else .32,.13,-.66-.16*j))
        stroke(a,a.lerp(end,.59)+V((-.08,0,.12)),end,.021,light)
        detail(bead(end,(.018,.02,.041),light))
    detail(lamp('POINT',waist+V((0,-.33,-.33)),'#ff9c27',.96,size=.18))
    body_light((0,0,1.18),2.98,'#ff6018',reach=-1,ev=-1.53)
    return bodies(h)


scenes['trileon']=lion_at_the_forge


def long_stair(s,mat):
    # Broken stair off the crest of the hill.
    for row in range(-6,7):
        for k in range(-3,4):
            p=V((.386*(k+row%2*.5),row*.247,.057*min(row,-1)))*s
            block(p,(.381*s,.244*s,.113*s),mat,.006*s)
    for side in [-1,1]:
        for j in (0,1,2):
            x=s*side*(.91+j*.07)
            column(x,s*(.357+j*.752),0,s*[.34,1.06,1.72][j],.283*s,mat)


def broken_gable(i):
    clip,t,yaw,rise,roll,lens=[('summon',50,38,-3,9,39),('attack',31,-32,8,-9,46),
                              ('idle',45,-41,11,16,42),('summon',47,-23,3,-11,38),('attack',20,28,9,6,42),('summon',42,-28,0,-14,51),
                              ('summon',46,-13,8,-9,42),('attack',23,14,6,-12,42),('idle',34,15,12,7,46)][i]
    h=hero_at('stylodrax',clip,t,yaw,angles=[('wing1.L',7,-15 if i<3 else -7,6 if i<3 else 22),('wing1.R',-13,17 if i<3 else 1,6 if i<3 else -9),
        ('head',10,-3,-yaw*.21 if i<3 else -2),('neck3',6,-3,6 if i<3 else -4),('tail4',12,5,7),('jaw',4,0,0)])
    if i>=6:
        turn(h,'wing1.R',y=-26,z=22)
        turn(h,'wing1.L',y=17,z=-14)
        turn(h,'neck3',z=-9 if i!=7 else 9)
        turn(h,'head',z=-13 if i!=7 else 5)
        turn(h,'up.L',x=-33,z=9)
        turn(h,'low.L',x=12)
    p=joint(h,'head')
    framing([h],1.14,1.344,rise,roll,lens,y=.032,look=p,stop=2.87)
    stone=stonework()
    long_stair(3.72,stone)
    hill_temples(4.45,stone)
    rng=Random(19)
    for j in range(20 if i<3 else 6):
        side=(-1)**j
        x=side*rng.uniform(.86,2.36)
        slab((x,-1.71+rng.random()*3,rng.uniform(.046,.811)),.196,.39,j,stone)
    # A crack opens in the stair where a column should still be standing.
    dest=joint(h,'fpaw.R' if yaw>0 else 'fpaw.L')
    q=V((dest.x,dest.y,.07))
    light=shine('#ffb82b',3.93)
    for k in range(6):
        a=k*tau/6+.56
        dirs=[V((cos(a+rng.random()*.74),sin(a+rng.random()*.74),-.018))*rng.uniform(.23,.73)
            for _ in range(4)]
        pts=[q]
        for d in dirs:
            nxt=pts[-1]+d
            nxt.z=.038+min(nxt.y+.54,0)*.23
            pts.append(nxt)
        detail(tube(pts,[.059,.049,.031,.019,.001],light,5))
    burst(q,(0,0,1),light,.21,.737,14,9)
    detail(lamp('POINT',q+V((0,-.12,.12)),'#ffa837',2.1,size=.33))
    body_light((0,0,2.31),5.21,'#ffc636',ev=-1.62)
    return bodies(h)


scenes['stylodrax']=broken_gable


def sea_gate(s,stone):
    # One open gap in a breakwater of squared marble and bronze chains.
    for side in (-1,1):
        for j in range(4):
            q=V((side*(.857+.632*j),1.18+j*.128,-.046))*s
            if j>0:
                path=[]
                for t in np.linspace(0,1,26):
                    path.append(q+V((-side*.632*t,-t*.128,.731-.252*sin(pi*t)))*s)
                tube(path,.024*s,metal('#56331e'),7)
            column(q.x,q.y,q.z,s*(1.53 if j==0 else 1.06),.35*s,stone)
            block(q,(s*.67,s*.83,s*.32),stone,.036*s)
    far_sky('#212339','#495068',(.501,'#ffecc1'),4.1)


def dawn_team(i):
    action,t,yaw,rise,roll,lens=[('summon',39,18,-6,11,39),('attack',30,-22,17,-9,44),
                              ('attack',22,24,8,14,36),('summon',50,-16,4,-16,40)][i]
    h=hero_at('heliantheon',action,t,yaw,angles=[('nb0',-3,4,-9),('nb1',4,-3,3),('nb2',8,2,-3),('nb3',-5,6,8)])
    p=joint(h,'hd1')
    framing([h],1.127,1.385,rise,roll,lens,y=.021,look=p,stop=2.7)
    marble=stonework(True)
    sea_gate(3.64,marble)
    sea(4.64,.003)
    # Strands of abandoned reins comb the foam.
    gold=metal('#d68924')
    for side in (-1,1):
        splash(V((side*1.63,-.51,.21)),side,1.74)
        start=V((side*1.32,.56,.33))
        end=V((side*1.74,-1.29,.11))
        path=path_curve(start,(side*2.21,-.07,.46),end)
        detail(tube(path,.027,gold,7))
    light=joint(h,'wheel')
    detail(lamp('AREA',light+V((0,.83,.17)),'#ff981f',16.6,to=light,size=3.46))
    detail(lamp('AREA',(0,-1.21,.097),'#ffc55b',4.37,to=light,size=2.74))
    body_light((0,0,2.1),4.2,'#ffba26',ev=-1.63)
    return bodies(h)


def the_third_bend(i):
    time,yaw,tilt,rise,roll=[(24,17,9,13,-22),(38,-42,-7,5,27),(48,24,-11,25,14)][i]
    h=hero_at('trochelios','summon',time,yaw,tilt=(tilt,13),
        angles=[('wing.L',-2,-18,-4),('wing.R',7,14,0)])
    p=joint(h,'wheel')
    framing([h],1.071,1.19,rise,roll,39,x=.018,y=-.063,look=p,stop=1.61)
    stone=stonework()
    hill_temples(1.54,stone)
    sea(2.43,-.955)
    # The road bends around the coast in a cascade of blocks.
    wheel=attachment(h,'wheel')
    contact=V(wheel[np.argmin(wheel[:,2])])
    road=[]
    for j in range(-17,19):
        a=j*.138
        q=V((-2.97*sin(a),3.14-3.14*cos(a),-.142+.087*max(0,j-1)))
        road.append(q)
        block(q,(.42,1.92,.282),stone,.012,rot=(0,8 if j>=2 else 0,-a*180/pi))
        block(q+V((0,0,-1.34)),(.417,1.91,2.45),stone,.012,rot=(0,0,-a*180/pi))
        if j>4 and j%3==0:disk(q+V((0,0,.32)),.076,.46,stone)
    # The bronze rim bites a trail of sparks out of the stone.
    for i in range(4):
        stroke(contact,road[3+17]+V((.34,-.21,.16+i*.11)),road[5+17]+V((.21,.04,.3+i*.12)),.017,shine('#ffac28',2.6))
    burst(contact,(-1.081,0,.3),shine('#ffe688',3),.088,.52,12,82)
    detail(glint(contact+V((0,-.11,.03)),.132,shine('#fff9bd',4.8),39))
    detail(lamp('POINT',contact+V((0,-.11,.041)),'#ff7f13',.32,size=.12))
    body_light(p,2.03,'#ff922a',reach=-1,ev=-1.67)
    return bodies(h)


scenes.update({'heliantheon':dawn_team,'trochelios':the_third_bend})


def hallowed_ground(i):
    # Dawn comes down the steps. Its light hardens the first guard's gilded wings.
    yaw,roll=[(27,-19),(-31,12),(36,4),(21,9),(-33,-12),(27,6)][i]
    h=hero_at('strixaspis','summon',[43,39,47,41,46,42][i],yaw,angles=[('head',4,7,-yaw*.58)])
    p=joint(h,'head')
    framing([h],.811,.868,[6,-5,12,6,4,-2][i],roll,32,y=-.19,x=.045,look=p,stop=2.13)
    marble=stonework()
    s=3.71
    long_stair(s,marble)
    # Unbroken lintel above the sanctuary, old bronze inlaid in the stone.
    for side in (-1,1):
        column(side*1.67,2.91,-.086,4.58,.67,marble)
    block((0,2.91,4.935),(4.66,1.06,.61),marble,.021)
    far_sky('#3f475e','#585069',(.511,'#fff4b9'),4.8)
    orig=V((-.86,2.63,3.981))
    rod=V((0,-1.16,.024))
    ray=shine('#ffdb63',2.4,.19)
    if i>=3:
        orig=V((.28 if i!=4 else -1.25,2.97,4.03))
        rod=V((-.18 if i!=4 else 1.26,1.18,.023))
    for shift in (-.43,-.094,.21,.29):
        a=rod+V((shift,-.36,0))
        detail(rays(orig,[(a,a+V((.141,.072,0)))],ray))
        stroke(orig,orig.lerp(a,.46),a,.026,shine('#ffe790',3.4,.86))
    if i>=3:
        for r in (1.231,1.341):
            detail(hoop((0,.218,.037),r,.026,shine('#ffc836',2.44)))
        for j in range(19):
            t=tau*j/19
            v=V((cos(t),sin(t),0))
            q=V((0,.218,.08))+v*1.28
            detail(bead(q,(.029,.029,.123),shine('#fff5b3',3.01),n=7))
    for j in range(4 if i<3 else 1):
        for side in (-1,1):
            path=[V((s*side*(.29+j*.038),k*.49,.035+.131*min(0,k+1))) for k in range(-5,5)]
            detail(tube(path,.012,shine('#ffe586',2.1),5))
    detail(lamp('AREA',orig,'#ffc548',11.76,to=p,size=1.61))
    body_light(p,2.44,'#ffd46c',ev=-1.86)
    return bodies(h)


def shrine_of_the_sun(i):
    # The sea, a gap, two newly raised pillars carrying the same strip of sunlight.
    yaw,pitch,roll=[(11,12,1),(-21,9,-14),(24,21,15)][i]
    h=hero_at('heliantheon','summon',[51,58,61][i],yaw,(0,0,1.33))
    p=joint(h,'wheel')
    framing([h],.853,.903,pitch,roll,41,y=.193,look=p,stop=2.26)
    theater()
    stone=stonework()
    sea(4.16,-.53)
    gold=metal('#d9a02b')
    lit=solid('#ffe499',.48,.21,'#ee9426',1.84)
    for side in (-1,1):
        # The two figures have become the stones of the column.
        v=V((side*1.718,-1.072,-1.41))
        orig=set(bpy.data.objects)
        column(*v,4.16,.715,stone)
        for part in set(bpy.data.objects)-orig:detail(part)
        for j in range(5):
            q=v+V((0,0,.61+j*.75))
            detail(hoop(q,.374,.046,gold))
        for j in range(2):
            q=v+V((0,0,3.94+.33*j))
            detail(hoop(q,.546,.027,lit))
        start=v+V((0,0,4.57))
        end=p+V((side*.31,-.183,.16))
        stroke(start,start+V((side*.021,0,1.071)),end,.066,shine('#ffdb44',2.96))
        burst(start,(side*.31,0,1.2),shine('#ffda54',3.6),.13,.66,8)
    detail(lamp('AREA',(0,-.11,.14),'#ff952e',13.11,to=p,size=2.81))
    body_light((0,0,3.28),4.72,'#ffc541',ev=-1.82)
    return bodies(h)


def first_light(i):
    # One diagonal beam finds two fallen statues in the rubble.
    sign=1 if i==1 else -1
    lion=hero_at('trileon','summon',[36,44,50][i],sign*[42,19,33][i],
        (.32*sign,-.34,.034),angles=[('head',9,3,-16*sign),('jaw',7,0,0)])
    owl=hero_at('strixaspis','summon',[42,39,38][i],-sign*21,
        (-.81*sign,.61,1.84),.74,angles=[('head',7,13,12*sign)])
    p=joint(lion,'head')
    framing([lion,owl],1.087,1.29,[6,11,2][i],[12,-16,-8][i],43,y=.029,look=p,stop=3.24)
    stone=stonework()
    stone2=theater()
    for side in (-1,1):
        group0=set(bpy.data.objects)
        column(side*2.79,1.283,0,1.933,.379,stone)
        group(set(bpy.data.objects)-group0,(side*2.79,1.283,0),(0,-side*39,0),'Fallen columns')
    rng=Random(42)
    for i in range(27):
        slab((rng.uniform(-2.14,2.14),rng.uniform(-.33,2.88),-.39),rng.uniform(.126,.34),
             rng.uniform(.31,.91),i,stone2)
    block((0,0,-.19),(16,14,.38),stone)
    for h,b in [(lion,'chest'),(owl,'perch')]:
        p1=joint(h,b)
        p2=V((p1.x,p1.y,.011))
        end=p1+V((-.61,1.8,4.173))
        detail(rays(end,[(p2+V((-.51,0,0)),p2+V((.46,0,0)))],shine('#ffab19',3.03,.34)))
        burst(p2,(0,.18,2.1),shine('#ffe281',3.63),.16,.79,16)
        detail(lamp('POINT',p2+V((0,-.31,.167)),'#ffbf2c',1.9,size=.211))
    body_light((0,0,1.74),3.87,'#ffd03a',ev=-1.62)
    return bodies(lion,owl)


scenes.update({'field_myth':hallowed_ground,'make_myth':shrine_of_the_sun,'sign_myth':first_light})
