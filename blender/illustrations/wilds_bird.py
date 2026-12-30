"""The Cloud Eyrie. Life from the weir and the corn loft to the high thermals."""
from .wilds_stage import *


def highland(k,seed):
    stone=patina('Shale','#1e2e42','#838996',2.14,.72,.03,(.79,1.61,3.87),.064)
    snow=solid('#dce1e4',.86)
    sky=far_sky('#536f8b','#193854',(.45,'#fff0df'),3.12)
    sky.scale=(4,1,3)
    r=Random(51+seed)
    for j in range(2):
        for i in range(-5,6):
            pos=V((i*1.167+r.uniform(-.41,.42),3.461+2.36*j,-1.411))*k
            h=(r.uniform(1.17,2.57)+j*.58)*k
            body=slab(pos,.87*k,h,r.randint(1,100),stone,'Peak')
            v=sorted((p.co for p in body.data.vertices),key=lambda v:-v.z)
            for n in range(2):
                tip=v[n]
                slab(tip-V((0,0,.166))*k,.214*k,.186*k,n+16,snow,'Snow')
    mist=shine('#c0d5ea',1.91,.317)
    for i in range(13):
        a=V((r.uniform(-4.6,4.77),r.uniform(2.14,5.46),r.uniform(.013,1.983)))*k
        bead(a,(1.261*k,.318*k,.09*k),mist,n=11).visible_shadow=False
    return stone,snow


def loft(i):
    clip,t,yaw,rise,roll=[('attack',29,26,12,-11),('attack',25,-31,9,18),('summon',19,-38,-1,-24),
        ('attack',28,-6,17,-8),('attack',31,8,21,12),('attack',38,-18,-5,33)][i]
    h=actor('tytonelle',clip,t,yaw,(0,0,.41),angles=[('wing1.L',-17,2,5),('wing1.R',8,-7,-5),
             ('head',5,8,-yaw*.612),('foot.L',13,-6,6)])
    if i>=3:
        turn(h,'wing1.R',x=24,y=11,z=12)
        turn(h,'wing1.L',x=11,y=-14,z=-12)
    eye=joint(h,'head')
    framing([h],1.109,1.259,rise,roll,42,y=.073,look=eye,stop=1.62)
    # One mouse has heard the owl. Its trail through the wheat points back at the falling talons.
    cedar=patina('Barn boards','#24202f','#665444',4,.76,.08,(.24,.79,4.37),.074)
    hemp=solid('#574d3e',.82)
    moon=gradient('Night sky','#7a93b8','#1d2540',2.44,(.521,'#c7d8ea'))
    block((0,4.81,1.86),(19,.036,16),moon)
    for j in range(-7,8):
        block((0,j*.376,-.097),(9.11,.371,.193),cedar,.011)
        if abs(j)>2:
            block((j*.48,2.96,1.72),(.428,.081,5.27),cedar,.007)
    for side in (-1,1):
        beam((0,1.96,3.89),(side*3.71,1.96,.31),(.19,.209),cedar,.014)
        block((side*1.73,.471,1.26),(.243,.26,4.78),cedar,.026)
        tube([(side*1.17,1.08,4.76),(side*1.13,1.06,2.18),(side*1.19,1.06,1.61)],.041,hemp)
        for n in range(4):hoop((side*1.191,1.06,1.61-.03*n),.051,.016,hemp)
    straw=solid('#9a8061')
    r=Random(316)
    for j in range(104):
        d=V((r.uniform(-1.91,1.66),r.uniform(-1.34,.61),.014))
        beam(d,d+V((r.uniform(-.33,.39),r.uniform(-.11,.11),.017)),(.012,.016),straw)
    side=1 if yaw>0 else -1
    pos=V((.519*side,-.766,.095))
    fur=solid('#4a3c39')
    bead(pos,(.143,.071,.089),fur)
    bead(pos+V((.119*side,0,.03)),(.091,.063,.067),fur)
    for n in (-1,1):bead(pos+V((side*.09,n*.04,.092)),(.041,.027,.043),fur)
    tube(path_curve(pos,pos+V((-.43*side,.12,-.087)),pos+V((-.56*side,-.08,-.071))),
         list(np.linspace(.013,.001,23)),fur,6)
    body_light((0,0,1.51),2.74,'#bbddff',key='#9daacc',ev=-2.11)
    detail(lamp('AREA',pos+V((.19,-.61,.14)),'#ffb95c',.576,to=eye,size=.61))
    return bodies(h)


def pool(k,seed,fall=False):
    r=Random(seed)
    slate,snow=highland(k,seed)
    water=patina('Wind on river','#233447','#6c8997',7,.22,.71,(.71,4.3,.67),.049)
    rush=solid('#384639')
    foam=shine('#c3e5f7',2.141)
    block((0,0,-k*.172),(19*k,16*k,k*.34),water)
    for j in range(2):
        side=1-2*j
        for i in range(3):
            a=V((side*r.uniform(.67,1.43),r.uniform(-.41,1.238),-.03))*k
            for n in range(18):
                p=a+V((r.uniform(-.16,.16),r.uniform(-.09,.08),0))*k
                tip=p+V((r.uniform(-.18,.054),-.136,r.uniform(.43,1.09)))*k
                tube([p,p.lerp(tip,.61),tip],[k*.009,k*.013,.001],rush,5)
                if n%5==0:
                    bead(tip,(.012*k,.012*k,.049*k),slate,n=8)
            slab(a,k*.218,k*.114,r.randint(1,91),slate)
    if fall:
        for i in range(-8,9):
            a=V((i*.271,1.39+r.uniform(.0,.22),-.141))*k
            h=r.uniform(.72,1.31)*k
            slab(a,k*.299,h,r.randint(1,478),slate)
            if i in (-6,-5,-4,1,2,3,4):
                for j in range(6):
                    u=a+V((.052*j-.11,-.068,h/k))*k
                    v=u+V((0,-.151,.054))*k
                    w=V((u.x,v.y,.012))
                    tube(path_curve(u,v,w),r.uniform(.009,.034)*k,foam,6)
    return water,foam


def wake(p,k,lean=.24):
    white=shine('#d3f0ff',2.17)
    r=Random(74)
    for i in range(20):
        a=tau*i/20
        d=V((cos(a),sin(a),0))
        q=V(p)
        height=r.uniform(.093,.417)*k
        end=q+d*r.uniform(.18,.47)*k+V((lean*height*.67,0,height))
        arc=path_curve(q,q.lerp(end,.84)+V((.0,.0,.057))*k,end,11)
        detail(tube(arc,list(np.linspace(.026*k,.001,11)),white,7))
        v=end+d*.047*k
        detail(bead(v,(.011*k,.012*k,.021*k),white,n=8))


def sentinel(i):
    t,yaw,rise,roll=[(23,-29,3,-12),(29,31,14,-19),(40,-27,1,16),(24,16,16,18),(25,-15,7,23),(38,-35,17,34)][i]
    h=actor('balaenor','attack',t,yaw,
                angles=[('neck1',15,-7,0),('head',6,4,-yaw*.29),('wing1.L',-21,-7,7),('jaw',7,0,0)])
    p=joint(h,'head')
    framing([h],1.111,1.241,rise,roll,43,y=.057,look=p,stop=2.06)
    water,white=pool(2.61,21)
    foot=joint(h,'foot.R')
    foot.z=.024
    wake(foot,1.38)
    for n in range(5):
        hoop(foot,.31+.128*n,.012,white)
    # A ripple breaks in the shallows, and the sentinel's bill has opened a fraction.
    eye=joint(h,'head')
    fish=V((eye.x,-1.04,.092))
    bead(fish,(.231,.037,.058),metal('#8bafbe'))
    mesh([fish+V((.21,0,0)),fish+V((.32,0,.096)),fish+V((.33,0,-.046))],[(0,1,2)],solid('#536171'),False,'Fry')
    body_light((0,0,1.37),3.61,'#eda159',reach=-1,ev=-1.47)
    return bodies(h)


def strike(i):
    t,yaw,rise,roll=[(24,-48,12,-11),(21,57,14,-21),(28,-37,18,-38),(24,66,16,7),(22,-71,11,-24),(19,-39,19,-4),(21,54,8,21),(20,-52,7,-16),(21,-43,2,-34)][i]
    h=actor('alcyrix','attack',t,yaw,tilt=(32 if i>=3 else 0,7),angles=[('neck1',17,0,4),('head',11,0,-yaw*.21),
             ('wing1.L',-9,-7,11),('wing1.R',-4,4,-11)])
    if i>=3:
        turn(h,'wing1.R',x=7,y=24,z=11)
        turn(h,'wing1.L',x=6,y=-18,z=-12)
    if i>=6:
        turn(h,'head',x=-21,y=-5,z=-yaw*.39)
        turn(h,'neck1',x=-6,y=-6)
        turn(h,'wing1.R',x=-18,y=13,z=4)
    tip=farthest(h,'jaw')
    move(h,(0,0,.031-tip.z))
    tip=farthest(h,'jaw')
    framing([h],1.072,1.207,rise,roll,43,y=.087,look=joint(h,'head'),stop=2.21)
    water,foam=pool(1.56,69,True)
    wake(tip,.581,.74)
    for j in range(3):
        hoop(tip,.13+j*.091,.005,foam)
    body_light(joint(h,'chest'),1.921,'#46baff',ev=-1.32)
    detail(glint(tip+V((.017,-.053,.046)),.121,shine('#fffcb7',3.51),19))
    return bodies(h)


scenes={'tytonelle':loft,'balaenor':sentinel,'alcyrix':strike}

def mill(at,k,yaw):
    keep=set(bpy.data.objects)
    timber=solid('#27323d',.74)
    rough=patina('Whitewash','#636175','#a89c8d',3,.71,.03,(.76,.82,1.16),.052)
    canvas=solid('#b3aa96')
    root=V(at)
    lathe('Windmill',root,[(.31*k,0),(.211*k,1.43*k),(.29*k,1.57*k)],rough,16,smooth=False)
    lathe('Thatch',root,[(.331*k,1.55*k),(.061*k,1.86*k)],timber,13,smooth=False)
    boss=root+V((0,-.365,1.27))*k
    disk(boss,.136*k,.241*k,timber,(90,0,0))
    for j in range(4):
        a=tau*j/4+.421
        d=V((cos(a),0,sin(a)))
        w=V((sin(a),0,-cos(a)))
        beam(boss,boss+d*k,(.032*k,.031*k),timber)
        for n in range(5):
            start=boss+d*(.29+n*.135)*k
            end=start+d*.126*k
            mesh([start,start+w*.137*k,end+w*.137*k,end],[(0,1,2,3)],canvas,False,'Sailcloth')
            beam(start,start+w*.183*k,(.013*k,.021*k),timber)
    group(set(bpy.data.objects)-keep,boss,(0,yaw*.15,yaw),'Windmill')


def wind(i):
    clip,t,yaw,rise,roll=[('attack',14,32,8,27),('attack',31,-23,19,-17),('summon',24,37,4,13),
        ('summon',38,-19,4,-19),('attack',42,9,-23,9),('summon',41,-26,-24,25),('attack',36,-36,7,-12),
        ('summon',38,2,-22,18),('attack',38,-36,-18,14),('attack',54,-19,-23,-12),('attack',45,-41,-6,-31)][i]
    h=actor('rondivane',clip,t,yaw,(0,0,.89),angles=[('tail1',14,6,-13),('wing1.L',-3,-11,9),
              ('wing1.R',14,6,-17),('head',4,-7,-yaw*.41)])
    if i>=7:
        turn(h,'tail1',x=-24,y=4,z=-13)
        turn(h,'wing1.R',x=-4,y=12,z=4)
        turn(h,'wing1.L',x=13,y=-17,z=-11)
        turn(h,'head',x=14,y=4,z=-yaw*.18)
    p=joint(h,'head')
    framing([h],1.12,1.265,rise,roll,49,y=.034,look=p,stop=1.88)
    slate,snow=highland(2.48,25)
    mill((1.42 if yaw<0 else -1.57,2.36,-.31),1.91,-16)
    mill((2.24,4.28,-.016),1.18,11)
    # A swirl of autumn scatters over the snowbound mill.
    for j in range(17):
        s=1 if j%2 else -1
        slab((s*.27*j,.74+.41*sin(j),-.11),.69,.421,j,snow)
    stem=solid('#8c4e17')
    ochre=solid('#d66917',.54,.021,glow='#ff8c26',power=.23)
    for j in range(10):
        t=j/10
        a=t*tau+.14
        pos=V((1.49*cos(a),.711+1.16*sin(2*a),1.47+1.21*sin(a)))
        corners=[pos,pos+V((.068,.054,.104)),pos+V((.211,.041,.141)),pos+V((.116,.042,.003))]
        detail(mesh(corners,[(0,1,2),(2,3,0)],ochre,False,'Autumn leaf'))
        detail(tube([pos,2*pos-corners[1]],[.013,.003],stem,5))
    for s in (-1,1):
        tip=farthest(h,'wing3.L' if s<0 else 'wing3.R')
        stroke(tip,tip+V((s*.46,1.86,-.081)),(s*.41,4.41,.61),.028,shine('#fff2db',2.38,.66))
    body_light(p,2.86,'#ff9437',ev=-1.47)
    return bodies(h)


def battlement(pos,k,stone):
    for n in range(-5,6):
        height=1.31 if n%3 else 2.35
        v=V(pos)+V((.476*n,.031*abs(n),0))*k
        block(v+V((0,0,height*.5*k)),(.46*k,.41*k,height*k),stone,.014*k,'Wall')
        for s in (-1,1):
            block(v+V((s*.145,0,height+.051))*k,(.121*k,.21*k,.121*k),stone)
        if n%3==0:
            for j in range(3):
                block(v+V((0,-.211,height-.31-j*.39))*k,(.068*k,.031*k,.217*k),shine('#acbdd5',1.87))


def shutter(i):
    clip,t,yaw,rise,roll=[('attack',21,17,6,-9),('summon',49,-35,11,18),('attack',39,-12,-7,11),
        ('summon',64,9,19,-8),('attack',52,-22,14,13),('summon',56,-18,12,6)][i]
    h=actor('pavorion',clip,t,yaw,angles=[('train',7,6,-yaw*.47),('neck1',-4,-3,3),
             ('head',7,0,-yaw*.94),('wing1.L',-12,-7,16)])
    eye=joint(h,'head')
    framing([h],1.11,1.277,rise,roll,46,y=.063,look=eye,stop=2.18)
    stone,snow=highland(2.61,13)
    battlement((0,4.27,-1.181),2.47,stone)
    # A kingdom in miniature, going out like candles one tower at a time.
    disk((0,0,-.14),3.71,.257,stone)
    for j in range(21):
        a=tau*j/21
        p=V((cos(a)*1.71,sin(a)*1.37,.003))
        k=.261+.291*abs(cos(7*a))
        lathe('Tower',p,[(.176,0),(.131,.081),(.099,k),(.168,k+.061)],snow,8,smooth=False)
        for m in range(5):
            b=tau*m/5
            v=p+V((cos(b)*.131,sin(b)*.131,k+.086))
            block(v,(.079,.071,.091),snow)
        if j%5==0:
            detail(lamp('POINT',p+V((0,-.181,k)),'#ffc559',.127,size=.127))
    body_light((0,0,1.72),3.61,'#ffcb42',ev=-1.417)
    return bodies(h)


def thermal(i):
    clip,t,yaw,rise,roll=[('attack',43,27,14,-16),('attack',37,-31,11,27),
              ('summon',43,-19,7,18),('attack',47,-6,3,-14),
              ('attack',44,11,11,13),('attack',43,-14,-7,17),('attack',46,21,6,-27),('summon',47,16,13,-23)][i]
    h=actor('kondorath',clip,t,yaw,(0,0,1.56),
            angles=[('head',11,4,-yaw*.52),('wing1.L',-16,-14,4),('wing1.R',13,9,-4),('tail2',4,9,14)])
    if i>=4:
        turn(h,'wing1.R',x=19,y=13,z=12)
        turn(h,'wing1.L',x=24,y=-17,z=-12)
        turn(h,'neck2',x=-7,y=-4,z=-7)
    p=joint(h,'head')
    framing([h],1.104,1.231,rise,roll,46,y=.089,look=p,stop=2.036)
    stone,snow=highland(4.76,73)
    # The summit shears off under the first wingbeat in a century.
    claw=joint(h,'foot.R')
    peak=V((claw.x,claw.y,.541))
    slab(peak-V((0,0,5)),2.271,5.38,72,stone)
    slab(peak,1.16,.436,29,snow)
    r=Random(221)
    for j in range(37):
        a=tau*j/37
        v=peak+V((cos(a)*r.uniform(.51,2.36),sin(a)*r.uniform(.86,2.041),r.uniform(.31,1.826)))
        size=r.uniform(.083,.369)
        slab(v,size,size*.77,j+5,stone if j%3 else snow)
    white=shine('#d6e8ff',2.51,.65)
    for s in (-1,1):
        for n in range(4):
            a=peak+V((s*.32,.031,.841))
            b=a+V((s*(1.37+.146*n),-1.21,.321))
            c=a+V((s*(4.61+.416*n),.31,.236+n*.76))
            stroke(a,b,c,.018+.008*n,white)
    body_light((0,0,3.21),6.23,'#ff9429',reach=-1,ev=-1.19)
    detail(lamp('AREA',peak+V((0,-.71,.412)),'#8bcbff',14.21,to=p,size=2.671))
    return bodies(h)


scenes.update({'rondivane':wind,'pavorion':shutter,'kondorath':thermal})

def plume(base,tip,k,outer,shaft,side=1):
    p,q=V(base),V(tip)
    d=(q-p).normalized()
    axis=d.cross(V((0,-1,.021))).normalized()*side
    shaftline=path_curve(p,(p+q)*.5+axis*k*.73,q,25)
    detail(tube(shaftline,list(np.linspace(k*.092,k*.012,25)),shaft,6))
    for s in [-1,1]:
        v=[]
        for m in range(2,25):
            t=m/25
            r=k*(1 if s==1 else .711)*sin(pi*t)**.716
            a=shaftline[m]
            offset=axis*r*s+d*(.36*r)
            v.extend([a,a+offset*(.541 if m in (6,7,16,18) and s==side else 1)])
        detail(mesh(v,[(j,j+1,j+3,j+2) for j in range(0,len(v)-2,2)],outer,False,'Feather'))


def pinned(i):
    t,yaw,rise,roll=[(21,-37,13,9),(16,28,16,-14),(31,11,22,16)][i]
    h=actor('amanitor','defend',t,yaw,angles=[('head',-11,0,-yaw*.29),('arm1.L',3,14,3)])
    p=joint(h,'chest')
    framing([h],.768,.911,rise,roll,48,x=-.022,y=-.096,look=p,stop=2.03)
    slate,snow=highland(2.43,67)
    disk((0,0,-.22),3.061,.421,slate,n=19)
    r=Random(125)
    porcupine=solid('#eae9e6',.54)
    blue=solid('#426fb6',.59)
    steel=metal('#a8d3f9')
    # The quills land first and nail the duellist's hem to the roof.
    for j in range(10):
        a=tau*j/10
        tip=V((1.17*cos(a),.86*sin(a),.017))
        if j in (7,8):tip.x+=.56
        length=1.64+.53*cos(2*a)
        base=tip+V((-.70,.16,.89))*length
        plume(tip,base,.16,porcupine if j%3 else blue,steel,1 if j%2 else -1)
        burst(tip,(0,0,.65),shine('#bfeaff',2.71),.07,.271,4,53+j)
    for j in range(13):
        tip=V((r.uniform(-1.82,1.64),r.uniform(.41,1.23),r.uniform(1.43,3.72)))
        plume(tip,tip+V((-.76,.154,.84)),.101,porcupine,steel,-1 if j%2 else 1)
    body_light((0,0,1.17),2.83,'#81dbff',reach=-1,ev=-1.39)
    return bodies(h)


def ascension(i):
    yaw,rise,roll=[(-23,14,-12),(31,-6,11),(12,9,21)][i]
    h=actor('rondivane','summon',[37,38,41][i],yaw,(0,0,1.37),.861,angles=[('head',-3,7,-yaw*.45)])
    p=joint(h,'head')
    framing([h],.817,.79,rise,roll,46,y=.211,look=p,stop=2.33)
    stone,snow=highland(2.66,66)
    # A natural chimney turns the frozen updraft into a first launch.
    for j in range(8):
        a=tau*j/8
        at=V((.774*cos(a),.67*sin(a),-1))
        slab(at,.59,1.34+.44*abs(sin(3*a)),j+116,stone)
        slab(at+V((0,0,1.18)),.467,.34+.28*abs(sin(3*a)),j+113,snow)
    white=shine('#e4fcff',2.21)
    blue=solid('#88ceff',.36,.16)
    for j in range(3):
        path=[]
        for n in range(34):
            a=n*.113+j*tau/3
            r=.36+n*.034
            path.append(V((r*cos(a),r*sin(a),.27+.06*n)))
        detail(tube(path,[.001+.019*sin(pi*t/33) for t in range(34)],white,7))
        plume(path[23],path[28]+V((0,0,.217)),.092,blue,white,1 if j%2 else -1)
    detail(lamp('AREA',(0,.13,.537),'#3fa2ff',5.12,to=p,size=1.17))
    body_light((0,0,1.71),3.12,'#ffbb69',ev=-1.27)
    return bodies(h)


scenes.update({'sign_bird':pinned,'field_bird':ascension})
