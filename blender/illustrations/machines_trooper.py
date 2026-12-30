"""Landing Zone Nine. The last line moves out before the orbital guns have cooled."""
from .machines_bench import *


def apron():
    m=alloy()
    sky=far_sky('#889cae','#344153',(.451,'#e9ecf6'),2.91)
    sky.scale.z=1.77
    return m


def arrival(n):
    """Meteorn has just stepped through the four open doors of his drop capsule."""
    t,yaw,roll,rise,lens=[
        (18,1,-13,-4,42),(22,-22,13,-7,41),(26,-37,-11,6,39),(33,-39,-14,16,42),
        (12,16,-19,-8,37),(21,24,8,-10,40),(31,-63,-18,12,45),(34,27,9,12,39),
        (31,49,18,8,39),(25,5,17,5,37),
        (31,-17,-11,19,39),(33,0,14,9,42),(32,-41,-22,18,45),(30,-26,-11,11,43)][n]
    h=hero_at('meteorn','attack',t,yaw)
    if n>=6:turn(h,'head',x=-9,z=7 if yaw<0 else -6)
    portrait(h,'head',roll,rise,lens,height=1.51)
    m=apron()
    steel,plate,dark,strip=m
    deck(0,m,angle=-13)
    hangar((-3.9,7.2,-.31),1.26,m,8)
    ember=shine('#ffc257',6.1)
    root=V((.43,1.32,.15))
    disk(root,.98,.33,dark)
    disk(root+V((0,0,.13)),.87,.15,steel)
    hoop(root+V((0,0,.19)),.81,.036,strip)
    for i,angle in enumerate([.19,1.19,2.15,2.87]):
        # Door leaves have swung at different angles. Steam follows the gaps.
        begin=set(bpy.data.objects)
        a=root+V((cos(angle),sin(angle),0))*.77
        for z,size,paint in [(1.43,(.24,.96,2.85),steel),(2.96,(.24,.69,.23),plate),
                             (1.51,(.277,.62,2.43),dark),(.27,(.301,.91,.21),plate)]:
            block(a+V((0,0,z)),size,paint,.052)
        for j in range(5):block(a+V((-.141,0,.63+j*.41)),(.018,.49,.33),steel,.011)
        for s in [-1,1]:
            detail(block(a+V((-.128,s*.35,1.65)),(.027,.024,2.16),ember))
        group(set(bpy.data.objects)-begin,a,(0,[43,11,23,56][i],angle*180/pi),'Split capsule door')
        vapor(a,((1 if i<2 else -1)*1.43,.51,2.41),.59,seed=23+i)
    rubble((0,.3,.03),.21,1.89,.79,steel,37 if n<10 else 11)
    for x in [-1.13,1.37]:
        burst((x,.71,.16),(.48*x,.1,1.28),ember,.07,1.1,10,19+int(2*x))
        flood((x,.71,.7),.74)
    if t>30:
        p=edge_point(h,'hand.R',(0,-.26,-1))
        burst(p,(0,0,.11),ember,.13,1.24,20)
        flood(p,.65)
    body_light((0,0,1.52),3.1,'#ffab37',key='#fff0cd',ev=-1.31)
    return bodies(h)


def breach(n):
    """The fortress leaves its hill, cutting the old chain across the access road."""
    clip,t,yaw,twist,roll,rise,lens=[
        ('summon',46,23,3,-23,14,39),('attack',34,-38,-4,21,10,40),
        ('summon',41,26,9,-13,-1,41),('idle',33,-45,3,16,21,46),
        ('attack',33,-34,-11,17,6,47),('summon',46,-46,-18,24,11,44)][n]
    h=hero_at('bastigon',clip,t,yaw,scale=.73,angles=[('turret',0,0,twist)])
    portrait(h,'turret',roll,rise,lens,width=1.13,height=1.47)
    m=apron()
    a,b,c,d=m
    deck(0,m,angle=yaw)
    hangar((-1.71 if yaw>0 else 2.47,5.9,-.19),1.84,m,17 if yaw>0 else -26)
    # On either side the posts lean out and a snapped link whips past the tracks.
    for s in [-1,1]:
        x=s*2.46
        block((x,-.48,.62),(.31,.31,1.24),a,.04,rot=(0,14*s,0))
        for j in range(3):
            block((x+s*(.11-.05*j),-.48,1.07-j*.21),(.33,.33,.081),d,.017,rot=(0,14*s,0))
        for j in range(7):
            p=V((x+s*(.126-j*.217),-.54-.195*j,1.06-.321*j+.047*j*j))
            hoop(p,.136,.031,c,rot=(70+53*(j%2),13*j,-26*s),n=21)
        rubble((s*1.67,-.76,0),.19,1.27,1.01,b,18,19+s)
        vapor((x*.57,.5,.04),(x*.61,1.41,1.1),.68)
        burst((s*1.2,-1.69,.72),(s*.4,-.11,.48),shine('#ffbf46',7.41),.069,1.08,13,32+s)
        flood((s*1.24,-1.71,.72),.24)
    body_light((0,0,1.54),4.1,'#ffb637',key='#fff8da',ev=-1.18,reach=-1 if yaw<0 else 1)
    return bodies(h)


def delivery(n):
    """One supply box swings low over the breach. The pad is already buckling."""
    clip,t,yaw,roll,rise,lens=[
        ('attack',14,-31,-15,14,42),('summon',14,41,22,19,36),
        ('attack',8,-28,-23,7,41),('idle',24,42,14,23,43),
        ('summon',17,-26,-13,18,41),('attack',10,41,16,21,39),('idle',14,-27,-18,11,41),
        ('idle',23,21,24,33,48),('summon',13,-15,-22,28,46),('attack',12,39,15,29,39)][n]
    h=hero_at('salvard',clip,t,yaw,(0,0,.549),scale=.76)
    # The cargo is still in the clamps but about to drop.
    if n!=0:turn(h,'box',x=-11,z=7)
    if n>=4:
        # Release the freight case at the last possible instant.
        adjust(h,'box',Matrix.Translation((0,-.04,-.84)))
    if n>=7:
        move(h,(0,0,.46-points(h)[:,2].min()))
        for suffix in ['.L','.R']:turn(h,'duct'+suffix,x=16)
    portrait(h,'box',roll,rise,lens,y=.038 if n>=7 else .11)
    m=apron()
    a,b,c,d=m
    deck(-1.8,m)
    for s in [-1,1]:
        for j in range(4):
            box((s*2.45,1.25+j*1.74,-1.19),(1.84,1.61,1.11),m,(0,0,9*s))
            if (j+s)%3!=1:box((s*2.47,1.24+j*1.79,-.081),(1.84,1.61,1.11),m,(0,0,-11*s))
        block((s*2.31,3.43,1.9),(.32,.51,8.13),a,.034)
        beam((s*2.35,3.4,2.12),(s*.81,3.4,4.55),(.17,.28),b,.03)
        for j in range(2):
            tube(path_curve((s*2.3,3.62,4.87),(s*1.27,2.7,2.43),(-s*2.3,3.62,4.5-j*.91)),.027,c,6)
        block((0,3.42,4.7),(6.1,.39,.51),a)
        burst((s*1.34,.24,.02),(s,.21,.6),shine('#fec456',5.6),.07,.52,8,19+s)
        vapor((s*1.19,.19,1.16),(s*.79,-.221,-1.08),.45,seed=21+s)
    for i in range(-4,5):
        block((i*.45,-.2,-.13),(.423,2.51,.168),a,.054,rot=(i*-2,-i*2,0))
        block((i*.45,-.98,-.025),(.24,.079,.044),d)
    rubble((0,-.42,.022),.14,1.53,.74,a,31)
    flood((0,-.13,.39),.58)
    body_light((0,0,1.39),3.3,'#ffc579',reach=-1,ev=-1.13)
    return bodies(h)


def scout(n):
    """A dam spillway is the only open route into the field."""
    clip,t,yaw,roll,rise,lens=[
        ('attack',14,-43,21,22,45),('attack',22,41,-24,26,45),
        ('defend',19,-28,-17,18,37),('summon',17,38,21,31,42)][n]
    h=hero_at('skirrow',clip,t,yaw,(0,0,.74),scale=.69)
    portrait(h,'gun',roll,rise,lens,width=1.12,height=1.39)
    a,b,c,d=apron()
    water=patina('Runoff','#111a24','#475c64',3,.21,.21,(2.61,.41,1.07),.042)
    block((0,1,-.168),(8,31,.334),water)
    start=set(bpy.data.objects)
    for s in [-1,1]:
        block((s*2.77,4.4,.19),(.96,17.3,2.06),a,.08)
        block((s*2.76,4.4,1.24),(1.18,17.3,.26),b,.041)
        beam((s*2.2,-5,1.82),(s*2.2,11,1.82),(.058,.065),c)
        for i in range(12):
            y=i*1.41-3.9
            block((s*2.29,y,.68),(.46,.18,1.53),c,.016)
            block((s*2.2,y,1.59),(.078,.075,.49),c)
            block((s*2.09,y,.79),(.073,.24,.49),d,.023)
        for j in range(3):
            x=s*2.51
            y=2.7+3.1*j
            beam((x,y,1.09),(x*.83,y,3.22),(.41,.61),a,.058)
            beam((x*.83,y,3.22),(0,y,4.15),(.31,.52),a,.04)
            beam((x*.86,y-.21,3.09),(0,y-.21,4.01),(.086,.094),d)
    group(set(bpy.data.objects)-start,(0,0,0),(0,0,yaw*.53),'Spillway')
    exhaust=joint(h,'fan')
    toward=(joint(h,'fan')-edge_point(h,'gun',(0,-1,0))).normalized()
    flame=shine('#ff9e23',9.31)
    for x in [-.084,0,.084]:
        stroke(exhaust+V((x,.1,0)),exhaust+toward*1.46,exhaust+toward*3.9+V((-.37,0,.41)),.053,flame)
    for s in [-1,1]:
        for j in range(6):
            p=V((s*(.35+j*.065),-1.04+j*.164,.08))
            stroke(p,p+V((s*.51,.74,.53)),p+V((s*1.22,2.13,-.07)),.019,d)
    flood(exhaust+toward*.5,.59)
    body_light((0,0,1.56),3.1,'#fbd086',ev=-1.16)
    return bodies(h)


def beacon(n):
    """The outer marker is still sinking into the quake as the cloud breaks overhead."""
    clip,t,yaw,roll,rise,lens=[
        ('summon',39,-34,16,-1,36),('attack',27,12,-24,11,39),
        ('attack',18,-12,7,22,44),('idle',2,21,15,-8,39)][n]
    h=hero_at('vexillor',clip,t,yaw,scale=.73)
    portrait(h,'pod',roll,rise,lens,height=1.34,y=-.081)
    m=apron()
    a,b,c,d=m
    dirt=patina('Scree','#272932','#ab9985',5,.81,.037,(1.32,2.42,4.2),.117)
    block((0,0,-.18),(42,45,.38),dirt)
    for s in [-1,1]:
        # Shell of a ship, buried in the field
        for j in range(6):
            x=s*(2.73+j*.77)
            y=1.24+j*1.14
            z=.7+abs(s*.92+j*.68)
            block((x,y,z*.38),(.31,1.31,z*1.64),a,.03,rot=(31*s,-21*s,-21*s))
            block((x+s*.47,y,z*.49),(.13,1.37,z*1.61),b,.026,rot=(31*s,-21*s,-21*s))
        vapor((s*.88,.1,.11),(s*1.67,.21,.68),.58)
    bricks=[(-1.21,.44,.14),(.64,.61,.22),(1.01,-.75,.12)]
    for i,p in enumerate(bricks):rubble(p,.23,.617,.99,dirt,13,11+i)
    p=sum((joint(h,'claw'+str(i)) for i in range(4)),V())*.25
    axis=(p-joint(h,'pod')).normalized()
    beam_glow(p,p+axis*18,.22,'#ff9616',8.91)
    for i in range(4):
        tip=edge_point(h,'claw'+str(i),axis)
        stroke(tip,tip.lerp(p+axis*2.1,.69),p+axis*2.1,.018,shine('#ffe680',7.6))
    burst(p,(0,0,1),shine('#ffb020',7.6),.71,1.68,18)
    flood(p+axis*.52,1.26)
    flood(p+axis*1.61,.61)
    body_light((0,0,1.44),3.41,'#ffb236',ev=-1.14,reach=-1)
    return bodies(h)


def foundry(n):
    """The welding tower bridges the gap between two broken sections of the dry dock."""
    t,yaw,roll,rise,lens=[(27,42,14,22,41),(34,-35,-18,16,47),(26,-28,8,3,43)][n]
    h=hero_at('arcwright','attack',t,yaw,scale=.83)
    portrait(h,'crown',roll,rise,lens,height=1.41)
    m=apron()
    a,b,c,d=m
    deck(0,m,angle=4)
    for s in [-1,1]:
        # Suspended unfinished hull curving away behind the welder
        for i in range(6):
            y=1.82+i*1.92
            l=V((s*1.37,y,-.52))
            v=V((s*3.38,y,1.53))
            k=V((s*2.41,y,5.74))
            tube(path_curve(l,v,k),.129,c,8)
        for j in range(5):
            x=2.31+.38*sin(j*.74)
            block((s*x,6.1,.56+j*.71),(.13,8.28,.65),b,.018,rot=(0,-17*s if j>2 else 14*s,0))
        x=s*1.91
        p=V((x,-.46,1.07+.78*(s==1)))
        beam((x+s*.42,-.41,0),p,(.55,.21),a,.046)
        block(p,(.59,.39,.29),b,.043)
        # The electric arc touches the rail at its brightest bead.
        tip=edge_point(h,'crown',(s,-.11,.17))
        begin=set(bpy.data.objects)
        bolt(tip,p,'#ffc748',.032,13,.68,2,29+s,8)
        for o in set(bpy.data.objects)-begin:detail(o)
        burst(p,(s*.35,-.14,-.61),shine('#ff9a29',9.91),.09,1.23,22,31+s)
        flood(p,.76)
        vapor(p,(s*.81,.32,1.31),.42,seed=39+s)
    flood(joint(h,'crown'),.43)
    body_light((0,0,1.4),3.19,'#ffe1a6',ev=-1.17)
    return bodies(h)


def home(n):
    """Lights at the rim of a newly raised landing pad feed the fortress from below."""
    yaw,roll,rise,lens=[(27,-11,26,39),(-34,12,37,43),(11,-5,16,43)][n]
    h=hero_at('bastigon','defend',18,yaw,(0,.24,.91),scale=.64)
    anchor=joint(h,'hull')
    framing([h],.96,1.02,rise,roll,lens,y=.196,look=anchor,stop=2.31)
    m=apron()
    a,b,c,d=m
    hangar((-.75,8.13,-1.7),1.92,m,-11)
    deck(-.46,m,angle=yaw)
    ember=shine('#ffc140',5.81)
    dark=patina('Cast armour','#31462d','#73804d',6,.43,.26)
    for z,r,w,material in [(-.09,1.69,.81,c),(.25,1.92,.28,a),(.41,1.87,.11,b),(.52,1.82,.19,c),
                           (.668,2.26,.143,a),(.816,2.18,.177,dark),(.91,2.04,.016,b)]:
        o=disk((0,0,z),r,w,material,n=12)
        if material==dark:detail(o)
    for i in range(12):
        a0=tau*i/12+pi/12
        v=V((cos(a0),sin(a0),0))
        p=v*2.11
        detail(block(p+V((0,0,.38)),(.34,.79,.52),dark,.036,rot=(0,0,180*a0/pi)))
        q=p+v*.17
        detail(block(q+V((0,0,.458)),(.051,.64,.18),ember,.016,rot=(0,0,180*a0/pi)))
        q=p-v*.21
        detail(block(q+V((0,0,.921)),(.19,.84,.051),ember,.021,rot=(0,0,180*a0/pi)))
        if i%2==0:
            flood(q+V((0,0,1.041)),.46)
            vapor(q+V((0,0,.73)),v*.69+V((0,0,1.08)),.36,count=6,seed=i+4)
    for s in [-1,1]:
        for i in range(3):
            x=s*(.52+i*.23)
            detail(block((x,-2.91,-.43),(.113,1.93,.052),ember))
        block((3.6*s,.83,1.22),(.61,.78,3.25),a,.039)
        disk((3.6*s,.74,2.967),.31,.39,d)
        for j in range(3):box((3.38*s,1.47+1.32*j,.08),(1.11,1.24,1.06),m,(0,0,-8*s))
    body_light((0,0,1.64),3.48,'#e9ad53',ev=-1.12,reach=-1)
    return bodies(h)


def orbit(n):
    """Two patrol ships are caught in one strike above the perimeter trench."""
    roll,rise,lens,x=[(-17,11,38,.92),(11,9,44,1.09),(-8,23,42,1.22),
                       (-18,26,47,.64),(9,19,45,-.86),(11,27,38,.88)][n]
    if n>=3:
        h=hero_at('corvantis','idle',12,[-44,34,47][n-3],(-.29,-.47,.32),
                  scale=.64,tilt=(9,-16))
        f=hero_at('vigilette','idle',33,[-34,26,-49][n-3],(x,.72,2.2),
                  scale=.72,tilt=(21,-37))
    else:
        h=hero_at('corvantis','defend',31,43,(-.77,-.44,.49),scale=.638,tilt=(19,-12))
        f=hero_at('vigilette','defend',23,-14,(x,1.32,1.82),scale=.57,tilt=(-19,-28))
    framing([h,f],1.108,1.23,rise,roll,lens,y=-.077,look=joint(h,'ship'),stop=2.31)
    m=apron()
    a,b,c,d=m
    deck(-.46,m,angle=31)
    hangar((-3.69,8.13,-2.7),1.96,m,-13)
    for i,actor in enumerate([h,f]):
        p=joint(actor,'ship')
        v=V((.34,.16,1.0))
        if n>=3:
            p=V(points(actor)[points(actor)[:,1].argmax()])
            v=V((-.19 if n!=4 else .17,.09,1.0))
            beam_glow(p,p+v*12,.178 if i==0 else .129,'#ff6214',17.9)
        else:
            beam_glow(p,p+v*12,.32 if i==0 else .24,'#ff6b14',12.1)
            beam_glow(p,p-v*.77,.14,'#ffaf22',6.31)
        flood(p+v*.28,1.97,'#ff7e21')
        burst(p,(.12,0,.26),shine('#ffb62f',11.23),.14,1.53,28,32+i)
        rubble(p,.17 if n<3 else .078,1.32,1.18,b,23,51+i)
        vapor(p,(1.27,.45,1.34),.58,seed=21+i)
    for s in [-1,1]:
        for j in range(6):
            block((s*2.9,-.21+j*.87,.52),(.7,.81,2.01),a,.12,rot=(0,-11*s,0))
    body_light((0,0,1.23),3.54,'#ff9418',key='#d7e6ff',ev=-1.46)
    return bodies(h,f)


scenes={
    'meteorn':arrival, 'bastigon':breach, 'salvard':delivery,
    'skirrow':scout, 'vexillor':beacon, 'arcwright':foundry,
    'field_trooper':home, 'sign_trooper':orbit,
}
