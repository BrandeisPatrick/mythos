"""Glass Garden. What becomes of a hothouse left to the plants overnight?"""
from .wilds_stage import *


def leaf(at,direction,width,mat,tip=.1):
    d=V(direction)
    n=V((0,0,1))
    side=n.cross(d).normalized()
    v=[]
    for t in np.linspace(.0,1.,11):
        r=sin(pi*t)**.78*width
        for j in (-1,0,1):
            v.append(V(at)+d*t+n*(tip*sin(t*pi)-.28*r*abs(j))+side*r*j)
    return mesh(v,[(j,j+3,j+4,j+1) for j in range(30) if j%3!=2],mat,True,'Leaf')


def hothouse(k,room,flooring=True):
    r=Random(76+room)
    iron=metal('#2a3844')
    broad=solid('#415346',.72)
    paving=patina('Mossy tiles','#27373f','#7b825b',2.1,.39,.22,(2.17,1.43,.63),.067)
    back=gradient('Rain on glass','#7895ab','#313845',2.16,(.53,'#e9ecde'))
    block((0,4.8*k,.7*k),(12*k,.11*k,6*k),back)
    radius=1.23+room*.064
    z=.81+.24*(room%3)
    ridge=[V((radius*cos(t),0,z+radius*.69*sin(t))) for t in np.linspace(0,pi,29)]
    for j in range(6):
        y=(j*.921-.63)*k
        section=[V((p.x*k,y,p.z*k)) for p in ridge]
        tube(section,.031*k,iron,8)
        for a in section[::28]:
            beam(a,(a.x,y,-.62*k),(.046*k,.041*k),iron)
    for p in ridge[::4]:
        beam((p.x*k,-1.8*k,p.z*k),(p.x*k,4.41*k,p.z*k),(.032*k,.041*k),iron)
    for j in range(-7,8):
        x=(j*.27+.071*room)*k
        beam((x,4.34*k,-k),(x,4.34*k,3.6*k),(.041*k,.071*k),iron)
    for t in np.linspace(-.2,2.4,6):
        beam((-2.4*k,4.36*k,t*k),(2.4*k,4.36*k,t*k),(.037*k,.071*k),iron)
    if flooring:
        for j in range(-4,7):
            for i in range(-3,4):
                block((k*(i+.27)*.516,k*j*.46,-.061*k),(.51*k,.452*k,k*.114),paving,.009*k)
    for side in (-1,1):
        for j in range(4):
            root=V((side*(.62+.178*j),.37+.631*j,-.24))*k
            height=r.uniform(.45,1.34)
            for m in range(7):
                a=tau*m/7
                tip=V((cos(a)*.31,sin(a)*.36,r.uniform(.46,1.1)*height))
                leaf(root,tip*k,.088*k,broad,.24*k)
        for j in range(3):
            root=V((side*r.uniform(.38,.98),r.uniform(.61,1.98),2.39))*k
            vine=[]
            for n in range(19):
                a=.73*n+side
                p=root+V((.069*cos(a),.037*sin(a),-.086*n))*k
                vine.append(p)
                if n%3==0:
                    leaf(p,V((cos(2*a)*.18,sin(2*a)*.159,-.133))*k,.064*k,broad,.087*k)
            tube(vine,[k*(.015-.00061*j) for j in range(len(vine))],broad,7)
    return paving,iron


def sun_return(i):
    pose,t,yaw,rise,roll=[('attack',33,-52,23,-18),('attack',40,38,12,21),('idle',13,-64,4,-7)][i]
    h=actor('girasolde',pose,t,yaw,angles=[('sp3',0,8,4),('head',-6,0,-yaw*.211),('tail',13,-11,19)])
    eye=joint(h,'head')
    framing([h],1.108,1.317,rise,roll,39,y=.018,look=eye,stop=2.27)
    k=3.41
    hothouse(k,1)
    # The last daylight escapes through the cobra's mouth and splits at the lip of the cistern.
    p=farthest(h,'jaw')
    q=V(((-1 if yaw<0 else 1)*.483,-.418,.14))*k
    beam_glow(eye.lerp(p,.647),q,k*.024,'#ff900c',4.71)
    for j in range(3):
        to=q+k*V((.42-j*.23,-.19,.031))
        stroke(q,q+k*V((.09,-.01,.13)),to,.023,shine('#ffdc4f',3))
    detail(lamp('POINT',q,'#ff970f',1.67,size=.21))
    burst(q,(0,0,1.04),shine('#ffd569',3.1),.32,.77,11)
    marble=solid('#a5a8a6',.31)
    disk((0,0,-.148),k*.65,.21,marble)
    hoop((0,0,.057),k*.65,.088,marble)
    body_light((0,0,1.69),3.51,'#ffbc1a',ev=-1.32)
    return bodies(h)


def place_setting(i):
    clip,t,yaw,rise,roll=[('attack',31,-18,18,-16),('summon',67,31,17,9),('attack',24,-43,7,18)][i]
    h=actor('snaptrix',clip,t,yaw,angles=[('stem4',-6,9,-11),('up',-7,4,0),('lo',6,3,0)])
    p=joint(h,'trap')
    framing([h],1.092,1.27,rise,roll,41,y=.067,look=p,stop=2.16)
    k=3.47
    hothouse(k,3,False)
    # Silver service. The goblet has only just begun to fall.
    silk=patina('Linen','#484654','#9197a6',4,.69,0,(.91,.19,.31))
    silver=metal('#c7d1dc')
    brass=metal('#d59543')
    block((0,0,-.521),(8.33,4.95,1.021),silk,.116)
    for j in (-1,1):
        center=V((j*1.34,-1.23,.134))
        disk(center,.751,.13,silver)
        hoop(center+V((0,0,.091)),.742,.04,silver)
        for side in (-1,1):
            x=center.x+side*.88
            block((x,-1.23,.081),(.088,1.184,.042),silver,.018)
            for n in range(-1,2):block((x+n*.049,-.563,.081),(.033,.273,.032),silver,.011)
    q=V((.56 if yaw>0 else -.56,-1.73,.47))
    goblet=detail(lathe('Nectar cup',q,[(0,0),(.29,.04),(.28,.08),(.052,.19),(.041,.46),
        (.327,.63),(.353,.93),(.32,.935),(.291,.67),(0,.55)],brass,32,(19,-66 if yaw>0 else 59,9)))
    nectar=shine('#ffb02c',2.43)
    tip=q+goblet.rotation_euler.to_matrix()@V((0,0,.934))
    spray=tip+V((-.621 if yaw>0 else .621,-.11,.236))
    stroke(tip,spray,2*spray-tip-V((0,0,.531)),.059,nectar)
    for n in range(8):
        a=pi*n/4
        detail(bead(spray+V((.18*cos(a),.07*sin(a*2),.22*sin(a))),.013+n*.004,nectar,n=8))
    body_light((0,0,1.46),3.57,'#ff5344',reach=-1,ev=-1.26)
    detail(lamp('POINT',p+V((0,-.67,.028)),'#ffbe28',.64,size=.2))
    return bodies(h)


def fairy_ring(i):
    clip,t,yaw,rise,roll=[('attack',23,18,11,-12),('summon',49,-24,1,16),('attack',43,29,18,-17)][i]
    h=actor('amanitor',clip,t,yaw,angles=[('head',-7,2,-yaw*.43),('arm1.R',-8,-12,0),('cap',3,8,-7)])
    eye=joint(h,'head')
    framing([h],1.11,1.301,rise,roll,43,y=.058,look=eye,stop=1.71)
    k=2.08
    ground=theater()
    block((0,0,-.165),(22,14,.315),ground)
    bark=patina('Chestnut','#231d36','#6f5a41',2,.8,.03,(4.6,2.4,.21),.18)
    r=Random(71)
    for j in range(17):
        x=1.24*(j-8)+r.uniform(-.5,.5)
        y=r.uniform(2.32,6.33)
        v=V((x,y,-.051))
        tube([v,v+V((.41,0,2.66)),v+V((-.35,.4,6.46))],[.47,.31,.29],bark,9)
        for n in (-1,1):
            tube([v+V((.21,0,1.03)),v+V((.29*n,-.26,.36)),v+V((.86*n,-.76,0))],[.23,.27,.13],bark,8)
    # A trail of green light catches on each cap as the staff moves.
    glow=shine('#c6ff4c',2.3)
    cap=solid('#4b8362',.54,.04,glow='#62e554',power=.29)
    stalk=solid('#e4efe4')
    for j in range(17):
        a=j*tau/17
        p=V((1.19*cos(a),.947*sin(a),.01))
        s=r.uniform(.066,.148)
        if j in (12,13):s*=.47
        lathe('Stem',p,[(.47*s,0),(.26*s,s),(.53*s,s*1.57)],stalk,9)
        detail(lathe('Toadstool',p,[(0,1.31*s),(s,1.43*s),(.79*s,1.91*s),(0,2.28*s)],cap,18))
        detail(hoop(p+V((0,0,s*1.43)),s,.011,glow,n=16))
    tip=farthest(h,'staff')
    a=V((1.19,.056,.367))
    if tip.x<0:a.x*=-1
    stroke(tip,tip+V((1 if tip.x>0 else -1,0,-.42)),a,.025,glow)
    detail(lamp('POINT',tip,'#b0ed31',.49,size=.21))
    body_light((0,0,1.12),2.61,'#8afc51',ev=-1.42)
    return bodies(h)


scenes={'girasolde':sun_return,'snaptrix':place_setting,'amanitor':fairy_ring}

def honey_well(i):
    clip,t,yaw,rise,roll=[('attack',28,18,22,13),('summon',52,-23,8,-16),('idle',29,-31,1,11)][i]
    trap=actor('nepelikar',clip,t,yaw,angles=[('doorL',0,-3,6),('doorR',0,8,-13),('lid',-8,0,0)])
    lip=joint(trap,'lid')
    p=joint(trap,'acid')
    framing([trap],1.043,1.33,rise,roll,39,y=.054,look=lip,stop=2.17)
    k=2.61
    slate,iron=hothouse(k,5,False)
    # It has taken the place of the bucket. The handle is all that remains in sight.
    marble=patina('Well curb','#655874','#bbaba1',3,.67,.03,(1.13,.84,2.95),.134)
    wall=1.51
    for j in range(12):
        a=tau*(j+.43)/12
        for n in range(2):
            b=a-.27*n
            block((wall*cos(b),wall*sin(b),-.18-.36*n),(.36,.861,.338),marble,.037,'Coping',(0,0,b*180/pi))
    for side in (-1,1):
        block((1.58*side,.44,2.38),(.27,.35,4.91),slate,.035)
    beam((-2.13,.44,3.93),(2.04,.44,3.93),(.24,.241),iron)
    cable=patina('Hemp rope','#49372a','#aa9277',9,.64)
    tube([(-1.39,.44,3.91),(-1.47,.131,1.46),(-1.14,-.067,.61),(-.14,-.92,.32)],.045,cable,8)
    rim=V((.18,-1.02,.366))
    copper=metal('#b16d36')
    detail(lathe('Bucket',rim,[(0,0),(.303,0),(.367,.527),(.324,.53),(.27,.067),(0,.055)],copper,
                 rot=(22,43,-14)))
    detail(hoop(rim+V((.33,-.15,.49)),.327,.046,copper,(89,14,-5)))
    acid=shine('#b7ff41',2.64)
    detail(disk((0,0,.017),1.33,.028,acid))
    for j in range(16):
        a=tau*j/16
        detail(bead((1.23*cos(a),1.3*sin(a),.075+.18*abs(sin(5*a))),(.027,.047,.087),acid,n=8))
    body_light((0,0,1.66),3.12,'#9bfa21',ev=-1.34)
    detail(lamp('POINT',p+V((0,-.41,.23)),'#b1ff27',.58,size=.21))
    return bodies(trap)


def escape(i):
    clip,t,yaw,rise,roll=[('summon',32,27,8,-12),('attack',17,-19,13,21),('attack',52,21,18,-17)][i]
    h=actor('akenelle',clip,t,yaw,xyz=(0,0,.193),angles=[('rotor',-6,11,-9),('rt2',-14,8,11),('rt0',8,9,8)])
    eye=joint(h,'eyes')
    framing([h],1.138,1.131,rise,roll,37,y=.128,look=eye,stop=2.28)
    k=1.64
    hothouse(k,2,False)
    oak=patina('Potting bench','#5d4437','#7f7458',5,.76,.01,(.2,1.72,1),.09)
    for j in range(11):
        block((0,.33*j-1.2,-.504),(6.17,.317,.13),oak,.013)
    clay=solid('#a84324',.74)
    earth=patina('Peat','#170f16','#4d3422',18,.83,0,(1,1,1),.064)
    for j in range(-2,3):
        for m in range(2):
            s=.53 if m==0 and j==0 else .482-.126*m
            pos=V((j*.921,.81*m+.17,-.431))
            cup=lathe('Pot',pos,[(.0,0),(.591*s,0),(.879*s,s),(s,s),(s,1.13*s),(.821*s,1.13*s),(.59*s,.17*s),(0,.17*s)],clay)
            disk(pos+V((0,0,s*.947)),s*.85,.134*s,earth)
            if j==0 and m==0:detail(cup)
    r=Random(24)
    for j in range(53):
        a=tau*r.random()
        t=r.random()
        s=r.uniform(.007,.046)
        p=V(((t+.23)*.67*cos(a),(.11+t*.67)*sin(a),t*.746+.09))
        slab(p,s,1.23*s,j,earth)
    body_light((0,0,1.02),2.06,'#ffb24a',reach=-1,ev=-1.33)
    return bodies(h)


def shears(i):
    clip,t,yaw,rise,roll=[('attack',47,-15,11,14),('summon',52,21,23,-14),('idle',82,28,11,-21)][i]
    h=actor('boutonelle',clip,t,yaw,angles=[('st2',5,11,8),('head',4,-3,-yaw*.79),('leaf.L',-4,21,3)])
    eye=joint(h,'eyes')
    framing([h],.996,1.346,rise,roll,43,y=.062,x=.046,look=eye,stop=1.73)
    k=1.96
    hothouse(k,6)
    # The bud has slipped out of the blades, leaving just a petal between them.
    steel=metal('#c8cad5')
    for side in (-1,1):
        for j in range(-3,4):
            x=1.081*j
            beam((x-1.93*side,1.4+.048*side,-.13),(x+1.93*side,1.4+.048*side,4.11),(.12,.081),steel)
    pin=V((-.79,-.52,.68))
    detail(disk(pin,.087,.117,metal('#b86a31'),(90,0,0),24))
    for n in (-1,1):
        p=pin+V((0,.029*n,0))
        blade=[p+V((-.11,.0,.061*n)),p+V((.097,0,-.13*n)),p+V((.664,.0,-.33*n)),p+V((.476,0,-.144*n))]
        detail(mesh(blade,[(0,1,2,3)],steel,False,'Pruning shear'))
        detail(beam(p,p+V((-.61,.0,n*.3)),(.076,.094),steel))
    petal=solid('#b51f39',.61)
    detail(leaf(pin+V((.239,.0,.024)),(.16,-.117,.13),.111,petal,.031))
    detail(leaf(pin+V((.413,.0,-.43)),(.18,-.215,.16),.141,petal,.064))
    body_light((0,0,1.11),2.44,'#ff6692',ev=-1.34)
    return bodies(h)


scenes.update({'nepelikar':honey_well,'akenelle':escape,'boutonelle':shears})

def judgement(i):
    clip,t,yaw,rise,roll=[('attack',22,-42,6,15),('attack',32,42,-4,-11),('summon',64,-31,21,-12)][i]
    h=actor('verdantis',clip,t,yaw,angles=[('head',6,7,-yaw*.36),('neck2',6,0,-yaw*.175),
             ('cape1.L',-11,7,9),('cape1.R',-13,-9,-7),('tail2',-3,7,16)])
    eye=joint(h,'head')
    framing([h],1.072,1.342,rise,roll,41,y=.073,look=eye,stop=2.7)
    ground=theater()
    # The forest regains the courtyard. A king's crown lies in the way of the raised hoof.
    block((0,.3,-.239),(60,24,.421),ground)
    pearl=patina('Limestone','#536571','#b9a89c',2.6,.82,.08,(.84,.78,3.5),.134)
    dark=metal('#384444')
    stem=solid('#253d29')
    r=Random(191)
    for side in [-1,1]:
        for j in range(6):
            p=V((side*(3.4+j*.57),j*1.47-1,-.06))
            z=r.uniform(3.37,8.2)
            lathe('Pillar',p,[(1.13,0),(.81,.37),(.87,.61),(.68,.72),(.57,z),(.8,z+.34)],
                  pearl,12,(4,side*3.71,22),False)
            line=[p+V((.821*cos(.171*n),.84*sin(.171*n),.071*n)) for n in range(61)]
            tube(line,.115,stem,7)
            for n in range(0,len(line),8):
                a=n*1.68
                leaf(line[n],(.517*cos(a),.726*sin(a),.36),.196,stem,.2)
    for j in range(-5,6):
        block((j*.611,7.34,1.92),(.254,.23,5.7),dark)
        lathe('Fence post',(j*.611,7.34,4.75),[(.266,0),(.013,.568)],dark,6,smooth=False)
    for j in range(27):
        p=V((r.uniform(-2.5,2.5),r.uniform(-1.86,1.86),-.03))
        slab(p,r.uniform(.071,.176),r.uniform(.079,.19),j,pearl)
    pos=V((.55 if yaw>0 else -.38,-1.83,.131))
    gilt=metal('#ec9e19')
    detail(hoop(pos,.512,.073,gilt))
    for j in range(9):
        a=tau*j/9
        tip=pos+V((.512*cos(a),.512*sin(a),.012))
        detail(lathe('Abandoned crown',tip,[(.177,0),(.14,.12),(.03,.39 if j%2 else .29)],gilt,7))
    detail(lamp('POINT',pos+V((.04,-.41,.631)),'#f5a421',.741,size=.33))
    body_light((0,0,2.94),5.44,'#fdc33d',reach=-1,ev=-1.22)
    return bodies(h)


def woodcutters(k):
    r=Random(470)
    stone=theater()
    block((0,0,-.15*k),(16*k,19*k,.291*k),stone)
    bark=patina('Old cedar','#2e2631','#8b7b6c',4,.83,.01,(1.36,1.12,.12),.086)
    rings=solid('#d7c3a2',.82)
    for j in range(21):
        pos=V((.53*(j-10),r.uniform(1.6,4.16),-.091))*k
        trunk=V((r.uniform(-.5,.61),0,3.154))*k
        tube([pos,pos+trunk*.17,pos+trunk],[k*.174,k*.126,k*.076],bark,11)
        for l in range(3):
            branch=pos+trunk*r.uniform(.316,.716)
            end=branch+V((r.uniform(-.47,.61),-.113,.342))*k
            tube([branch,end],[.061*k,.016*k],bark,7)
    for j in range(15):
        p=V((r.uniform(-2,2),r.uniform(.86,1.76),-.039))*k
        h=r.uniform(.21,.48)*k
        s=r.uniform(.126,.228)*k
        lathe('Stump',p,[(s*1.43,0),(s,h*.46),(s,h)],bark,13,smooth=False)
        disk(p+V((0,0,h)),s,.011,rings,n=13)
        for n in range(3):hoop(p+V((0,0,h+.01)),s*(.23+.19*n),.017,bark,n=21)
    return bark,rings


def wood_rose(i):
    shot,t,yaw,rise,roll=[('attack',25,-41,3,-12),('summon',60,35,-4,18),('attack',45,-26,15,24),
        ('attack',17,-23,14,19),('summon',71,23,9,-21),('attack',58,-38,12,11),('summon',54,-19,1,-17),
        ('summon',70,19,11,-18),('summon',71,-23,12,19),('summon',60,-16,7,12),('idle',32,31,4,-16)][i]
    h=actor('sylvagrand',shot,t,yaw,xyz=(0,0,.731),
             angles=[('wing.L',-13,-6,11),('wing.R',-4,9,-6),('neck3',4,0,-yaw*.17),
                    ('head',6,-4,-yaw*.21),('jaw',12,0,0),('tail2',13,-5,9),('tail3',4,9,9)])
    if i>=3:
        # Raise the near petals while the far side is still on the previous stroke.
        turn(h,'wing.L',x=11,y=-24,z=-21)
        turn(h,'wing.R',x=11,y=12,z=20)
        turn(h,'neck2',x=16 if i>=7 else 19 if i in (3,6) else -17)
        turn(h,'neck3',x=3 if i>=7 else 7 if i in (3,6) else -11)
        turn(h,'head',x=-6 if i>=7 else 6 if i in (3,6) else -8,z=yaw*.46)
        if i>=7:
            turn(h,'tail1',x=-6,y=-7,z=24)
            turn(h,'tail3',x=-23,y=-17,z=19)
            turn(h,'wing.R',y=17,z=11)
        place(h,z=.729)
    eye=joint(h,'head')
    framing([h],1.117,1.297,rise,roll,48 if i>=3 else 39,y=.063,look=eye,stop=2.48)
    bark,rings=woodcutters(5.72)
    # One nail-bright axe in the last stump, overtaken by the wild rose.
    p=V((.11,-.61,-.32))
    lathe('Last stump',p,[(2.71,0),(2.32,.94),(2.32,1.04)],bark,17,smooth=False)
    disk(p+V((0,0,1.041)),2.31,.031,rings,n=17)
    for n in range(7):hoop(p+V((0,0,1.067)),.47+n*.26,.022,bark,n=26)
    edge=V((.86 if yaw<0 else -1.18,-2.041,.883))
    shaft=V((-1 if yaw<0 else 1,-.24,.39))
    steel=metal('#8c9a99')
    wood=solid('#875334',.65)
    detail(beam(edge-shaft*.31,edge+shaft*1.45,(.147,.148),wood,.037))
    blade=detail(lathe('Axe head',edge,[(.59,-.24),(.28,.171),(.217,.47)],steel,6,(0,17,0),False))
    blade.scale.y=.23
    if i>=3:blade.scale.z=1.52
    vine=[edge.lerp(edge+1.43*shaft,t/32)+V((0,.14*sin(t*.44),.14*cos(t*.44))) for t in range(33)]
    detail(tube(vine,.059,solid('#4c8722'),7))
    r=Random(32)
    scarlet=solid('#bd0b38',.47,.06)
    for j in range(16):
        a=tau*j/16
        root=V((cos(a)*3.21,sin(a)*1.78,.971+1.614*(sin(a)+1)))
        detail(leaf(root,(r.uniform(-.77,.62),r.uniform(-.59,.34),r.uniform(.11,.42)),r.uniform(.09,.16),scarlet,.12))
    if i>=3:
        mist=gradient('Fog','#273248','#364755',2.89,(.59,'#c9e2e6'))
        block((0,11.138,3.41),(34,.17,29),mist)
    body_light((0,0,3.14),6.67,'#ff4a70',ev=-1.08)
    detail(lamp('AREA',(-3.61,-.24,1.376),'#ff9451',12.3,to=eye,size=1.97))
    return bodies(h)


scenes.update({'verdantis':judgement,'sylvagrand':wood_rose})

def canopy(i):
    # Two rows of leaves lift the potting floor and shelter an entire new planting.
    yaw,rise,roll=[(-18,23,16),(23,14,-8),(-28,7,-15)][i]
    h=actor('akenelle','defend',22,yaw,(0,-.37,.34),.82,angles=[('rotor',-17,-8,6)])
    eye=joint(h,'eyes')
    framing([h],.594,.671,rise,roll,38,y=-.113,look=eye,stop=2.53)
    stone,iron=hothouse(2.41,0)
    leaf_green=solid('#4f942a',.61,.021,glow='#6eaa22',power=.094)
    yellow=shine('#ffe761',2.71)
    for side in [-1,1]:
        for j in range(5):
            a=V((side*1.71,j*.674+.13,.021))
            length=2.08+j*.34
            d=V((-side*(1.01+.16*j),.692,length))
            detail(leaf(a,d,.57,leaf_green,.65))
            tip=a+d
            line=[a+d*(n/24)+V((0,-.044,.65*sin(pi*n/24))) for n in range(25)]
            detail(tube(line,.018,yellow,5))
            for n in range(1,4):
                p=V((side*.47*n,.161*j-.81,.056))
                q=p+V((.131*side,-.048,.57))
                detail(leaf(p,q-p,.11,leaf_green,.08))
            block(a+V((0,-.13,-.026)),(.48,.76,.27),stone,.013,'Paving lifted',(9,26*side,13))
    for j in range(8):
        a=tau*j/8
        p=V((cos(a)*.83,sin(a)*.91-.28,.024))
        detail(leaf(p,(-.384*cos(a),-.373*sin(a),.258),.26,leaf_green,.137))
    detail(lamp('AREA',(0,-.1,.191),'#a7ff39',3.61,to=eye,size=1.18))
    body_light((0,0,.86),3.11,'#dfff51',ev=-1.38)
    return bodies(h)


def flowering(i):
    # A single small blossom unfolds. The same petals are now big enough to fly.
    yaw,rise,roll=[(28,12,-8),(-38,-6,13),(11,19,18)][i]
    rose=actor('boutonelle','summon',52,yaw*.44,(.34,-1.446,.14),.896,angles=[('head',-19,8,-7)])
    dragon=actor('sylvagrand','summon',[48,62,53][i],yaw,(-.46,1.38,1.74),.713,
                 angles=[('wing.L',-14,-9,12),('wing.R',-6,11,-7),('head',12,4,-yaw*.23),('jaw',9,0,0)])
    p=joint(rose,'head')
    q=joint(dragon,'chest')
    framing([rose,dragon],1.034,1.41,rise,roll,46,y=.019,look=q,stop=2.74)
    hothouse(4.26,4)
    blush=solid('#e6214e',.41,.02,glow='#fc1839',power=.71)
    shade=shine('#ff474e',3.06)
    for j in range(11):
        t=j/11
        a=t*tau*1.16+.37
        v=V((1.76*cos(a),.89*sin(a),.21*a))
        c=p.lerp(q,t)+v
        detail(leaf(c,(-.78*sin(a)*t,.52*cos(a),.77),.091+.23*t,blush,.106))
    for sign in (-1,1):
        stroke(p,p.lerp(q,.5)+V((sign*2.717,.561,.71)),q,.033,shade)
    burst(p+V((0,.34,0)),(0,.33,.6),shine('#ffd383',4.03),.36,1.08,11)
    body_light((0,0,3.41),5.72,'#ff3e4e',ev=-1.19)
    detail(lamp('AREA',p+V((.2,0,.79)),'#ffb344',6.54,to=q,size=.81))
    return bodies(rose,dragon)


def return_from_soil(i):
    # The dead stump splits. The strongest plant takes shelter inside its own armoured leaves.
    yaw,rise,roll=[(-18,16,13),(32,19,-18),(-38,31,-13)][i]
    h=actor('snaptrix','defend',[21,38,33][i],yaw,xyz=(0,0,.886),
             angles=[('trap',11,7,-yaw*.18),('up',-8,2,0),('lo',-4,0,0)])
    p=joint(h,'trap')
    framing([h],1.046,1.101,rise,roll,48,y=.126,look=p,stop=2.31)
    bark,rings=woodcutters(3.23)
    r=Random(337)
    sap=shine('#fa293b',3.51)
    leaves=solid('#e9132b',.67,.017,glow='#fa1e1f',power=.217)
    for j in range(18):
        a=tau*j/18
        root=V((1.71*cos(a),1.71*sin(a),.016))
        sprout=V((.53*cos(a),.53*sin(a),.916))
        size=r.uniform(.67,1.26)
        slab(root,.439,size,j,bark)
        if j%2==0:
            detail(leaf(root,(.31*cos(a),.421*sin(a),1.367),.28,leaves,.253))
            stroke(root+V((cos(a),sin(a),0)),root*.86+V((0,0,1.33)),sprout,.031,sap)
    lathe('Regrowth',(0,0,0),[(1.91,0),(1.817,.591),(1.53,.891)],bark,18)
    detail(disk((0,0,.878),1.55,.029,sap))
    for k in range(16):
        a=tau*k/16
        v=V((cos(a),sin(a),0))
        slab(v*r.uniform(1.47,1.996)+V((0,0,r.uniform(1.1,1.83))),.116,.18,26+k,bark)
    body_light((0,0,2.36),4.42,'#ff7976',ev=-1.29)
    detail(lamp('POINT',(0,-.519,1.031),'#ff1735',3.26,size=.53))
    return bodies(h)


scenes.update({'field_garden':canopy,'make_garden':flowering,'sign_garden':return_from_soil})
