"""The silver vane over the strait and the first snowfall of the season."""
from .studio import *
from .glacier import ranges,prism
from .caldera import kiln_materials


def sea(s,seed):
    rng=Random(853+seed)
    sky=far_sky('#6d8998','#21283e',(.413,'#f0eeff'),2.11,depth=99)
    sky.scale=(2,1,3)
    ranges(38,-4,11,8,'#303550','#c0d4e3')
    ranges(27,-5,8.3,12,'#292f42','#c1d7de')
    grey,brick,snow=kiln_materials()
    swell=patina('Swell','#16273c','#446787',3.6,.24,.54,(.61,8,.47),.13)
    block((0,3*s,-1.74*s),(63*s,45*s,2.15*s),swell)
    white=solid('#e7ffff')
    wood=patina('Elm','#302233','#54362b')
    for n in range(7):
        x=s*rng.uniform(-5.8,4.66)
        y=s*rng.uniform(3.6,9.1)
        z=-s*.593
        r=s*rng.uniform(.24,.54)
        block((x,y,z),(2.3*r,.56*r,.41*r),wood,.07*r)
        beam((x,y,z),(x,y,z+2.74*r),(.043*r,.063*r),wood)
        for j in (-1,1):
            vs=[(x,y,z+r*.46),(x+j*r,y,z+r*.37),(x,y,z+r*(1.83 if j==1 else 2.67))]
            mesh(vs,[(0,2,1)],white,False,'Canvas')
        for j in range(7):
            local=V((x,y,z))+r*V((rng.uniform(-1.67,.86),rng.uniform(-.72,.73),-.021))
            bead(local,(s*.23,s*.041,.03),white,n=8)
    for side in [-1,1]:
        for j in range(19):
            x=side*rng.uniform(2.8,7.7)
            height=(abs(x)*.31-.33+rng.uniform(-.91,.46))*s
            slab(V((x,rng.uniform(2.31,8.2),-1.02))*s,rng.uniform(.37,.93)*s,height,j,grey)
    return grey,snow,wood


def cape(s,seed,roof=False):
    slate,snow,oak=sea(s,seed)
    ice=solid('#ebf3ff',.53)
    if roof:
        lathe('Beacon',(0,0,-2.5*s),[(s*.87,0),(.823*s,1.89*s),(.943*s,1.97*s),(.18*s,2.47*s)],
              slate,12,smooth=False)
        lathe('Gilt spire',(0,0,-.78*s),[(s*.31,0),(.26*s,.33*s),(.035*s,.37*s),(.03*s,.95*s)],metal('#ae8251'))
        detail(beam((-1.31*s,0,0),(1.37*s,0,0),(.061*s,.071*s),metal('#b27a2e')))
        detail(mesh([V(p)*s for p in [(1.11,0,-.158),(1.46,0,0),(1.11,0,.158),(1.188,0,0)]],
                    [(0,1,3),(1,2,3)],metal('#a19880'),False,'Pointer'))
        for j in range(4):
            p=s*(-1.317+j*.099)
            for k in [-1,1]:
                detail(beam((p,0,k*.031*s),(p-.125*s,0,k*.179*s),(.051*s,.036*s),metal('#ae7432')))
    else:
        for j in range(-7,8):
            x=j*s*.226
            top=.034*s*sin(j*2)
            block((x,0,top-.61*s),(.22*s,1.91*s,1.22*s),oak,.01*s)
            block((x,.08*s,top-.03*s),(.219*s,1.41*s,.0571*s),ice,.009*s)
        for side in [-1,1]:
            block((side*.99*s,.91*s,.31*s),(.22*s,.21*s,.71*s),oak,.03)
            hoop((side*.99*s,.91*s,.57*s),.207*s,.014*s,slate,rot=(83,13,0))
    for j in range(6):
        pos=V(((j-2.5)*1.93,2.73,-.42))*s
        a=3.9*sin(j*13)
        for k in range(3):
            slab(pos,.23*s,.31*s,k+211,ice)
            pos.x+=sin(a+k*1.31)*s*.32
    shower((0,.19*s,.77*s),(2.13*s,1.66*s,1.25*s),shine('#eaf8ff',2.13),seed=84,n=126,lean=1.14)
    return slate


def weather(i):
    # She was a silver weather vane until she turned and looked at the ships below.
    clip,t,yaw,el,roll,lens=[
        ('defend',19,-37,17,12,41),('idle',38,47,9,-7,43),('attack',20,-36,23,-16,37),
        ('summon',44,-61,27,13,48),('idle',23,-73,18,-9,35),('summon',47,-58,22,7,52),('idle',27,-57,23,18,39),('summon',40,-47,13,-7,40)][i]
    h=hero_at('frostvane',clip,t,yaw,angles=[('head',19,4,-yaw*.32),('neck4',13,0,-yaw*.56),
        ('neck3',-6,7,-yaw*.24),('warm.L',-18,-12,6),('wfore.R',12,13,-11),('jaw',-3,0,0),
        ('tail2',8,-12,-7),('tail3',-16,-24,0)])
    if i>=5:
        b=bone(h,'jaw')
        b.rotation_mode='XYZ'
        b.rotation_euler=Euler((.012,0,0))
        refresh()
        turn(h,'head',x=6,y=5,z=-12)
        turn(h,'wfore.L',x=4,z=-12)
    left=joint(h,'foot.L')
    right=joint(h,'foot.R')
    move(h,(-(left.x+right.x)/2,-(left.y+right.y)/2,.15-min(left.z,right.z)))
    if i>=5:
        for side,sgn in [('L',1),('R',-1)]:
            chain=['thigh.'+side,'shin.'+side,'foot.'+side]
            goal=V((sgn*.49,.08,.41))
            reach(h,chain,goal,wide=(.319*sgn,-1,.06))
    head=joint(h,'head')
    framing([h],1.143,1.241,el,roll,lens,y=.134,look=head,stop=2.41)
    cape(2.34,i,True)
    steel=solid('#d9eeff',.26,.63,glow='#68d7ff',power=.32)
    for side in [] if i>=5 else ['L','R']:
        p=joint(h,'foot.'+side)
        detail(block(p+V((0,0,-.137)),(.5,.5,.087),steel,.011))
        detail(beam(p+V((0,0,-.16)),(p.x,0,0),(.093,.078),steel))
    if i>=5:
        for x in (-.49,.49):
            detail(block((x,0,.021),(.61,.58,.068),steel,.023))
        for j in range(12):
            a=j*tau/12
            beam((.344*cos(a),.344*sin(a),-.27),(2.14*cos(a),2.14*sin(a),-1.35),(.031,.034),steel)
    detail(glint(head+V((0,-.14,.14)),.149,shine('#c5edff',3.21),angle=31))
    body_light(head,3.73,'#8ad5ff',ev=-1.61)
    detail(lamp('AREA',(-4.51,3.17,5.32),'#ffb98e',17.9,to=head,size=1.47))
    return bodies(h)


def solstice(i):
    # One splinter from the ice bow starts the first fall of snow.
    t,yaw,rise,roll,lens=[(28,39,9,-16,41),(30,16,7,14,35),(29,57,-7,-17,44),
        (24,31,16,26,41),(21,-28,7,-12,39)][i]
    h=hero_at('rimelda','attack',t,yaw,angles=[('capeL1',18,6,23),('capeL3',11,7,8),
        ('capeM1',18,-11,24),('capeR1',12,0,16),('head',4,-4,-6),('neck',-2,0,-4)])
    p=joint(h,'head')
    bow=joint(h,'hand.L',.45)
    nock=joint(h,'nock')
    tip=nock+(bow-nock)*1.386
    camera=framing([h],1.039,1.376,rise,roll,lens,x=-.045,y=.007,look=p,stop=1.32)
    frost=solid('#aadcfe',.21,.41,glow='#50bbfe',power=1.83)
    detail(tube([nock,tip],.014,shine('#cff7ff',3.71),12))
    detail(prism(tip-(tip-nock).normalized()*.224,(tip-nock).normalized()*.26,.05,[frost,frost,shine('#d7feff',2.69)],Random(327)))
    cape(1.81,12)
    white=shine('#c9f2ff',3.72)
    detail(glint(tip,.151,white,-14))
    detail(lamp('POINT',tip+V((0,-.095,.086)),'#45deff',.28,size=.14))
    body_light((0,0,1.38),1.86,'#7acdff',ev=-1.45)
    detail(lamp('SPOT',p+V((.74,-.92,.29)),'#fff2da',1.74,to=p,size=.23,angle=27,blend=.6))
    print('ARROW',project(nock),project(tip))
    return bodies(h)


scenes={'frostvane':weather,'rimelda':solstice}
