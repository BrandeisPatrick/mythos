"""Moonlit Rooftops. The lantern leaves the inn and starts the search upstream."""
from .wilds_stage import *


def rooftops(k,seed,rows=2):
    sky=far_sky('#293650','#0d1733',(.423,'#8aafd7'),2.17)
    sky.scale=(3,1,2)
    pine=patina('Charred beams','#0d1122','#564f51',4,.76,.08,(.36,1.21,2.17),.037)
    roof=patina('Roof tiles','#1c1d3b','#334060',7,.32,.42,(1.73,.48,1.21),.071)
    wall=solid('#8d918c')
    paper=shine('#eacb88',2.717)
    r=Random(seed)
    for row in range(rows):
        for j in range(-5,6):
            x=j*1.063+.131*row+.177*sin(seed+j)
            y=row*2.18+3.117+r.uniform(-.132,.546)
            z=r.uniform(.377,1.71)+row*.49
            v=V((x,y,z))*k
            block(v+V((0,0,-1.49))*k,(1.03*k,.849*k,2.871*k),wall)
            for n in range(-3,4):
                q=v+V((.143*n,-.443,-.527))*k
                block(q,(.091*k,.028*k,.316*k),paper if r.random()<.176 else pine)
            for side in (-1,1):
                vtx=[]
                for a in range(17):
                    u=(a-8)/8
                    for b in range(4):
                        t=b/3
                        vtx.append(v+V((u*(.58+.083*t),.71*t*side,.36*(1-t)**1.437+.126*u**4))*k)
                mesh(vtx,[(m,m+4,m+5,m+1) for m in range(64) if m%4!=3],roof,False,'Eave')
                tube(vtx[3::4],.041*k,pine,7)
                for n in range(0,17,2):
                    tube(vtx[n*4:n*4+4],.014*k,roof,5)
    return pine,roof


def lantern(at,k,yaw,mat,lit=False):
    center=V(at)
    paper=shine('#ff9e44',2.61) if lit else solid('#9d7965')
    shell=lathe('Paper lantern',center,[(.19*k,-.421*k),(.31*k,-.313*k),(.323*k,.244*k),
                (.211*k,.42*k),(.13*k,.426*k)],paper,15)
    if lit:detail(shell)
    for side in (-1,1):
        disk(center+V((0,0,.397*side))*k,.228*k,.062*k,mat)
        for j in range(3):hoop(center+V((0,0,.093*j*side))*k,.321*k,.011*k,mat,n=18)
    return shell


def checking_out(i):
    clip,t,yaw,rise,roll=[('attack',25,-24,9,-12),('summon',47,32,-2,13),('idle',27,-17,13,16)][i]
    h=actor('chochinra',clip,t,yaw,(0,0,.891),angles=[('cap',9,3,-4),('slv2.L',-34,-8,31),
        ('slv2.R',18,-9,-16),('tong1',5,6,0),('tail0_2',-7,6,14)])
    p=joint(h,'eye')
    framing([h],1.114,1.211,rise,roll,39,y=.044,look=p,stop=1.48)
    pine,roof=rooftops(2.31,18)
    # The hook is empty. A single unlit lantern at the door swings in its wake.
    for j in range(-6,7):
        block((j*.42,.065,-.091),(.413,4.06,.17),pine,.014)
    for side in (-1,1):
        block((side*1.721,.84,1.71),(.24,.24,4.01),pine,.021)
        for j in range(9):
            beam((side*1.71,j*.21,.03),(side*1.71,j*.21,.71),(.049,.049),pine)
        beam((side*1.71,-.84,.74),(side*1.71,1.86,.74),(.076,.076),pine)
    beam((-2.19,.76,3.26),(2.19,.76,3.26),(.26,.21),pine)
    hook=V((-.61 if yaw<0 else .61,.76,2.81))
    iron=metal('#655d5a')
    tube([hook+V((.17*cos(a),0,.161*sin(a))) for a in np.linspace(.18,-4.65,21)]+[hook+V((0,0,.61))],.027,iron,7)
    lantern((1.336 if yaw<0 else -1.336,1.117,2.24),.76,11,iron)
    lamp_at=joint(h,'core')
    body_light(lamp_at,2.346,'#4293ff',ev=-1.68)
    detail(lamp('POINT',lamp_at+V((0,-.31,-.093)),'#ff6325',1.881,size=.31))
    return bodies(h)


def crossing(i):
    clip,t,yaw,rise,roll=[('attack',18,31,5,-11),('summon',46,-21,19,18),('idle',29,27,16,12),
        ('idle',3,16,-6,-11),('summon',55,-9,1,16),('idle',52,18,6,14)][i]
    h=actor('sarakappa',clip,t,yaw,angles=[('w3',-5,4,6),('w5',-6 if i>=3 else 11,-4,-8),('dish',-4,1,5),('spear',9,-4,5)])
    p=joint(h,'w4')
    framing([h],1.09,1.261,rise,roll,39,y=.081,look=p,stop=1.629)
    pine,roof=rooftops(1.916,143,1)
    # At the ford, the whole river bows. The water in the dish has almost spilled.
    wet=patina('Riffles','#192a39','#6e859b',4,.173,.53,(.46,4.491,.61),.061)
    stone=solid('#3c4961')
    block((0,0,-.149),(18,14,.27),wet)
    for n in range(7):
        pos=V((-.81+n*.276,.451*n-1.87,-.124))
        slab(pos,.381,.207,276+n,stone)
    for side in (-1,1):
        line=[]
        for j in range(-13,14):
            x=j*.381
            z=.64+(1-(j/13)**2)*1.23
            y=2.31+.47*side
            line.append((x,y,z))
            if j%2==0:beam((x,y,z),(x,y,z+.491),(.073,.083),pine)
        tube(line,.11,pine,8)
        tube([V(v)+V((0,0,.417)) for v in line],.041,pine,7)
    for j in range(13):
        a=tau*j/12
        r=1.34
        v=V((r*cos(a),r*sin(a),.018))
        stroke(v,v+V((.124,.141,.287)),v+V((cos(a)*.29,.18,.142)),.019,shine('#9ee3ff',1.941))
    body_light(p,2.834,'#8ccfff',key='#d7f5ff',reach=-1,ev=-1.271)
    return bodies(h)


def paper_boat(p,k,mat):
    q=V(p)
    v=[q+V(a)*k for a in [(-1,0,.26),(-.51,.0,0),(.51,0,0),(1,0,.26),(-.457,-.31,.36),
                         (.457,-.31,.36),(-.53,.312,.36),(.51,.316,.36),(.0,.02,.89)]]
    return mesh(v,[(0,1,4),(1,2,5,4),(2,3,5),(0,1,6),(1,2,7,6),(2,3,7),(4,5,8),(6,7,8)],mat,False,'Boat')


def letter(i):
    clip,t,yaw,rise,roll=[('attack',21,27,11,-19),('summon',49,-24,16,21),('idle',11,42,3,-8)][i]
    h=actor('origamune',clip,t,yaw,(0,0,.151),angles=[('fan',9,7,-yaw*.34),('neck3',-6,7,-6),
        ('head',9,2,-yaw*.3),('jaw',9,0,-1),('coil3',-5,-7,11)])
    p=joint(h,'head')
    framing([h],1.084,1.281,rise,roll,41,y=.091,look=p,stop=1.93)
    pine,roof=rooftops(2.71,75,1)
    river=patina('Harbour water','#181934','#77889a',4,.26,.37,(1,6.2,.74),.091)
    block((0,0,-.19),(16,15,.367),river)
    for sign in [-1,1]:
        for j in range(5):
            q=V((sign*(2.31+j*.197),.61*j,0))
            disk(q,.144,1.619,pine,n=12)
            tube([q+V((0,0,.61)),q+V((.04,.31,.39)),q+V((.163*sign,.61,.61))],.043,roof,7)
    # A folded letter is on its way back to the harbour.
    paper=solid('#fff3db')
    boat=V((-.55,-.96,.083))
    detail(paper_boat(boat,.376,paper))
    for j in range(4):
        hoop(boat,.39+.163*j,.013,shine('#a9d8fa',1.18,.69))
    shower((0,0,1.83),(2.4,1.1,1.66),shine('#cbe5ff',1.78),n=78,lean=.63)
    body_light((0,0,1.762),3.84,'#fd6265',key='#e5e7ff',ev=-1.78)
    return bodies(h)


scenes={'chochinra':checking_out,'sarakappa':crossing,'origamune':letter}

def shrine_floor(k):
    timber=patina('Wet hinoki','#242139','#776f75',4,.296,.16,(.24,2.67,.412),.038)
    metalwork=metal('#6d5b39')
    for n in range(-5,10):
        block((0,.161*n*k,-.053*k),(4.21*k,.157*k,.096*k),timber,.006*k)
    for j in (-1,1):
        pos=V((1.131*j,.271,-.047))*k
        disk(pos,.069*k,3.16*k,timber,n=11)
        for n in range(3):disk(pos+V((0,0,.061+n*.074))*k,.081*k,.016*k,metalwork,n=13)
    return timber,metalwork


def moon_blade(i):
    t,yaw,rise,roll=[(26,-17,11,-17),(31,29,6,18),(37,-38,-3,12),(50,18,12,-17),(33,-13,17,15),(27,43,18,-19),(25,-18,13,7)][i]
    h=actor('shizuren','attack',t,yaw,angles=[('head',6,0,-yaw*.36),('lock2',17,7,14),
            ('slv.L',-6,21,-7),('lock3',13,6,3)])
    p=joint(h,'head')
    hand=joint(h,'hand.R')
    tip=farthest(h,'hand.R')
    framing([h],1.106,1.271,rise,roll,46,y=.051,look=p,stop=2.17)
    pine,roof=rooftops(2.163,66)
    timber,brass=shrine_floor(2.71)
    # Light escapes only along the cut the sword left in the sliding paper screens.
    sheet=solid('#9d97a4',.83)
    for j in range(-8,9):
        x=j*.441
        if -1.18<x<.87:continue
        split=1.436+.144*x
        beam((x,1.83,-.12),(x,1.83,3.61),(.047,.066),pine)
        for sign in (-1,1):
            block((x+.19,1.87,split+.94*sign),(.41,.033,1.807),sheet,.017,'Paper screen',(0,-8,0))
            for n in range(4):
                block((x+.16,1.77,split+(.17+n*.414)*sign),(.5,.07,.017),pine)
    light=shine('#f7e9ac',3.161)
    detail(tube([hand.lerp(tip,.21),tip],[.016,.007],light,6))
    detail(glint(tip,.093,light,14))
    lantern((1.276,1.76,1.74),.476,14,brass,i==0)
    lantern((-1.34,1.76,1.651),.561,-11,brass,i!=0)
    r=Random(27)
    for j in range(24):
        q=V((r.uniform(-1.87,1.61),r.uniform(.51,1.74),r.uniform(.06,2.21)))
        mesh([q,q+V((.017,.06,.086)),q+V((.094,-.04,-.17))],[(0,1,2)],sheet,False,'Torn paper')
    body_light((0,0,1.23),2.79,'#5695ff',key='#ffe6d8',ev=-1.761)
    detail(lamp('POINT',p+V((.27,-.413,.184)),'#ffc578',.31,size=.163))
    return bodies(h)


def last_bell(i):
    clip,t,yaw,rise,roll=[('summon',39,24,8,16),('attack',22,-31,4,-16),
              ('attack',33,14,17,-21),('summon',46,-18,-6,14)][i]
    h=actor('kurohane',clip,t,yaw,(0,0,.23),
            angles=[('head',7,-13,-yaw*.5),('wg2_1.L',9,5,0),('wg2_1.R',4,-6,0)])
    p=joint(h,'head')
    top=farthest(h,'hand.R')
    framing([h],1.107,1.225,rise,roll,43,y=.02,look=p,stop=2.267)
    pine,roof=rooftops(3.13,14)
    shrine_floor(3.27)
    bronze=patina('Bronze','#302422','#967a56',3,.43,.72,(1.117,1.131,2.047),.112)
    # No walls, only the last bell, its rope, and a few live embers in the tower.
    pos=top+V((-.76 if top.x<0 else .76,.61,.18))
    pos.z=max(pos.z,1.473)
    lathe('Bell',pos,[(.96,0),(.917,.127),(.761,.164),(.66,.511),(.614,1.216),(.514,1.427),(.228,1.561),(0,1.621)],
          bronze,28,rot=(0,16,0))
    for j in range(2):
        tube([pos+V((0,.01,1.49)),pos+V((.237*j,0,2.886)),pos+V((.561*j,0,4.628))],.047,pine)
    for j in range(5):
        pos_=V((.581*j-1.441,1.63,.006))
        beam(pos_,pos_+V((.111*j,.171,1.33+.24*cos(j*1.33))),(.23,.25),pine,.041)
    shower((0,.313,1.32),(2.61,1.31,1.67),shine('#ff9a32',3.41),seed=63,n=30,lean=.443)
    body_light((0,0,1.67),3.46,'#ff9844',key='#ceddff',ev=-1.53)
    detail(lamp('AREA',(.86,-.56,.116),'#ff6b22',1.611,to=p,size=1.51))
    return bodies(h)


def dusk(i):
    clip,t,yaw,rise,roll=[('summon',49,-29,7,-13),('attack',22,22,14,14),('idle',19,-12,11,14),
                         ('attack',38,-37,21,-17),('idle',46,18,12,-15),('attack',26,-17,19,11),('summon',56,17,23,-8)][i]
    fox=actor('kohakura',clip,t,yaw,angles=[('neck',-8,7,-yaw*.31),('head',12,0,-yaw*.31),
             ('f1.L',11,-6,-7),('ear.R',11,-7,6)])
    if i>=4:
        for n in range(9):
            turn(fox,'t%d_2'%n,y=(n-4)*.711,z=(4-n)*1.321)
        turn(fox,'neck',x=6,y=-7,z=6)
    p=joint(fox,'head')
    framing([fox],1.073,1.317,rise,roll,49,y=.031,look=p,stop=2.317)
    pine,roof=rooftops(4.013,110)
    # One paw lifts a roof tile. A last line of sunlight clings to the ridge.
    for n in range(-8,9):
        x=n*.446
        for j in range(-4,6):
            y=.78*j
            block((x,y,-.193-.074*abs(j)),(.432,.84,.197),roof,.047,'Roof tile',(6 if j<0 else -6,0,0))
        tube([(x,y,-.061-.13*abs(y)) for y in (-3.31,-.77,0,.77,3.2)],.085,roof,9)
    beam((-4,.28,-.01),(4,.28,-.01),(.271,.163),pine,.04)
    paw=joint(fox,'f4.L')
    for j in range(4):
        q=paw+V((.296*j-.507,-.217,.041*j))
        block(q,(.38,.59,.09),roof,.014,'Loose tile',(21,14*j,17*j))
    night=shine('#80caff',1.56,.184)
    for j in (1,4,7):
        tip=joint(fox,'t%d_4'%j,.91)
        detail(lamp('POINT',tip+V((0,-.016,.151)),'#80bafd',.291,size=.211))
    r=Random(4961)
    petal=solid('#c74032',.66,.04)
    for n in range(14):
        q=V((r.uniform(-3.06,3.2),r.uniform(-.26,2.24),r.uniform(.04,1.53)))
        detail(mesh([q,q+V((.11,0,.05)),q+V((.28,.03,.29)),q+V((.044,.07,.217))],[(0,1,2,3)],petal,False,'Leaf'))
    body_light((0,0,2.56),5.17,'#ffac57',key='#d5dfff',reach=-1,ev=-1.416)
    detail(lamp('AREA',(-3.13,-1.83,.13),'#ff7f32',6.349,to=p,size=1.627))
    return bodies(fox)


scenes.update({'shizuren':moon_blade,'kurohane':last_bell,'kohakura':dusk})

def red_awake(i):
    # A face-down card touches a puddle, and its painted compass catches fire.
    yaw,rise,roll=[(-23,29,-7),(11,21,16),(-17,38,-14)][i]
    h=actor('chochinra','idle',[18,32,7][i],yaw,(0,0,.761),
            angles=[('tong2',7,0,17),('cap',9,8,3),('slv1.R',-18,13,0),('slv1.L',-6,-8,0)])
    p=joint(h,'eye')
    framing([h],1.018,.973,rise,roll,42,y=.19,look=p,stop=1.86)
    pine,roof=rooftops(2.11,17)
    water=patina('After the rain','#192038','#526587',5,.19,.61,(.46,2.13,1.08),.051)
    block((0,0,-.054),(9,9,.102),water)
    at=V((-.146,-.42,.116))
    blue_back(at,1.276,(0,0,-13))
    gold=shine('#ffd636',3.71)
    core=joint(h,'core')
    for s in (-1,1):
        stroke(at,at+V((s*.74,.08,.31)),core,.047,gold)
        for j in range(4):
            q=V((s*(1.74+.33*sin(3*j)),.04+.713*j,-.1))
            tube([q,q+V((-.64,.3,3.26))],.111,pine,9)
    burst(at+V((0,0,.041)),(0,0,.66),gold,.26,.71,14)
    body_light(core,2.941,'#735eff',ev=-1.68)
    detail(lamp('POINT',at+V((0,0,.39)),'#ff7906',1.03,size=.246))
    return bodies(h)


def followed(i):
    yaw,rise,roll=[(-47,6,2),(41,8,11),(-23,-4,13)][i]
    fox=actor('kohakura','idle',26,yaw,(.44 if yaw>0 else -.44,.73,.231),.86,
              angles=[('neck',17,0,-yaw*.27),('head',7,7,-yaw*.26)])
    small=actor('chochinra','idle',15,-yaw*.51,(-.86 if yaw>0 else .86,-1.716,.51),.71,
               angles=[('slv2.R',17,11,-21),('slv2.L',-16,7,16)])
    p=joint(fox,'head')
    framing([fox,small],1.01,1.21,rise,roll,43,y=.061,look=p,stop=2.53)
    pine,roof=rooftops(4.31,55)
    # The lantern's light reveals a second set of footprints behind it.
    moon=shine('#deeaff',3.177)
    disk((.61,5.61,3.1),3.411,.33,moon,(90,0,0),n=88,title='Moon')
    for n in range(-10,11):
        x=n*.413
        for j in range(-4,6):
            y=.78*j
            block((x,y,-.076-.144*abs(j)),(.407,.874,.263),roof,.044,'Tile',(11 if j<0 else -11,0,0))
        tube([(x,y,.121-.18*abs(y)) for y in (-3.31,-.77,0,.77,3.2)],.089,roof,8)
    q=joint(small,'core')
    burn=shine('#ff9a36',2.25)
    for j in range(4):
        center=V((q.x*.66+.44*(j%2),-.36-j*.51,.124-j*.043))
        detail(bead(center,(.134,.16,.046),burn,n=10))
        for side in range(-1,2):
            detail(bead(center+V((side*.097,-.18,.036)),.041,burn,n=7))
    body_light((0,0,2.17),4.631,'#817bff',key='#ccd5ff',ev=-1.414)
    detail(lamp('POINT',q+V((0,-.234,.08)),'#ff7313',3.314,size=.343))
    return bodies(fox,small)


scenes.update({'sign_shadow':red_awake,'field_shadow':followed})
