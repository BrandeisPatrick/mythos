"""Rider and dragon. Show the difference between calling a partner and becoming one."""
from .studio import *
from .headland import sea
from .caldera import burnt_city,scoria,scales_in_wind
from .glacier import prism
from .nest import curling_fire


def hallowed(i):
    # Every lost scale in the battlefield is lifting from the ash at once.
    t,yaw,rise,roll=[(22,6,1,-11),(31,14,4,7),(44,-21,-3,14)][i]
    knight=hero_at('ashkarion','summon',t,yaw,xyz=(0,.37,.53),
                   angles=[('wing1.L',12,-13,-12),('wing1.R',-8,17,8)])
    p=joint(knight,'chest')
    framing([knight],1.032,1.16,rise,roll,45,y=.201,look=p,stop=2.1)
    slate,wall,dust=burnt_city(3.17,5)
    scoria(2.41,slate)
    # A narrow shield rises over the city, following the line of the broken parapet.
    hot=shine('#fead37',2.3)
    for arc in (-1,1):
        for j in range(2):
            y=-1.36-j*.57
            z=j*.16
            end=V((arc*3.17,y,z+.53))
            q=V((0,y-.48,z))
            stroke(q,(arc*1.17,y-.71,z-.39),end,.021,hot)
            stroke(q,(arc*1.66,y-1,z+1.01),end,.026,hot)
        def lifted(t):return (arc*(.54+t*.618),-.61-.56*sin(pi*t),t*1.41)
        scales_in_wind(V((0,-.57,0)),2.07,138+arc,12,lifted)
    detail(lamp('AREA',(0,-1.71,.031),'#ff7e13',13,to=p,size=2.04))
    body_light(p,4.21,'#f98111',ev=-1.6)
    return bodies(knight)


def summon(i):
    if i>=3:return horn_call(i-3)
    # A whistle is answered from the slag heap. Keep the tiny caller at the lower left.
    yaw,t,rise,roll=[(-42,48,5,-16),(-28,36,13,7),(-53,29,-6,-9)][i]
    hero=hero_at('dravenna','summon',42,139,(-1.18,-1.64,.075),.64,
        angles=[('head',16,0,7),('neck',7,4,-8),('upper.R',-13,0,21)])
    dragon=hero_at('cindermaw','summon',t,yaw,(.91,1.23,.13),.83,
        angles=[('neck2',27,0,-21),('head',13,-8,-13),('warm.L',-18,-17,9),('wfore.R',-11,-19,-13)])
    snout=joint(dragon,'head',1.29)
    signal=farthest(hero,'hand.R')
    framing([hero,dragon],1.13,1.409,rise,roll,42,x=.017,y=.009,look=snout,stop=2.73)
    slate,_,_=burnt_city(3.52,10,False)
    scoria(2.02,slate)
    for n in range(3):
        r=.26+.215*n
        o=detail(hoop(signal,r,.023-n*.005,shine('#ffc438',4),rot=(51,-13,-49)))
        o.scale=(1,.4,.6)
    detail(glint(signal,.14,shine('#fff9e1',4.1),angle=9))
    detail(lamp('POINT',signal+V((0,-.09,.21)),'#ffbe4a',1.55,size=.22))
    body_light((0,-.21,2.63),4.06,'#ff9c3f',ev=-1.68)
    print('ANSWER',project(signal),project(snout))
    return bodies(hero,dragon)


def legacy(i):
    # The winter scale is passed from claw to string on the outer mole.
    t,yaw,rise,roll=[(31,-28,12,-11),(46,-42,3,14),(19,-23,20,-6),(24,-49,7,13),(24,-34,-4,-8),(23,-44,19,6),(24,-28,8,-2),(24,-41,14,-12),(23,-36,11,13)][i]
    h=hero_at('rimelda','idle',24,68,(-1.094,-1.031,.078),1,
        angles=[('neck',-14,3,-5),('head',1,-9,13),('upper.L',-23,0,4),('capeL1',12,5,13)])
    d=hero_at('frostvane','idle' if i>=3 else 'summon',t,yaw,((1.26 if i>=3 else .71),.67,.028),.94,
        angles=[('neck1',23,0,-5),('neck2',9,0,-5),('head',16,-7,-13),('jaw',-11,0,0)])
    if i>=3:
        turn(d,'neck2',x=-16)
        turn(d,'head',x=-2,z=-14)
        turn(d,'wfore.L',y=28,x=9)
        turn(h,'upper.L',x=-27,y=-23)
    if i>=6:
        move(h,(-.33,0,0))
        move(d,(.72,-.12,0))
        turn(d,'neck2',x=-7,z=-8)
        turn(d,'head',z=-13)
    brow=joint(d,'head',1.29)
    palm=joint(h,'hand.L')
    if i>=6:
        p=joint(h,'upper.L')
        reach(h,['upper.L','fore.L','hand.L'],p+V((.593,-.121,.117)),wide=(.2,-.2,-1))
        palm=joint(h,'hand.L')
    framing([h,d],1.119,1.363,rise,roll,52,y=.042,look=brow,stop=2.82)
    slate,_,wood=sea(2.34,13)
    for n in range(17):
        p=(.412*(n-8),.37,-.128)
        block(p,(.402,5.31,.27),wood,.012)
    shard=solid('#acddff',.21,.54,glow='#33bfff',power=1.71)
    a=palm.lerp(brow,.46)
    if i>=3:a.y-=.37
    direction=(brow-palm).normalized()
    if i>=6:
        a.y-=.481
        a.z+=.16
        a.x-=.256
        detail(lamp('POINT',a+V((0,-.07,.19)),'#39cbff',.941,size=.11))
    detail(prism(a-direction*.24,direction*.48,.29 if i>=6 else .161,[shard,shine('#baffff',3.06),shard],Random(4)))
    detail(glint(a,.231 if i>=6 else .143,shine('#ffffff',3.46),angle=-4))
    stroke(palm,a+V((.17,-.23,.41)),brow,.034,shine('#87e8ff',2.41))
    detail(lamp('POINT',a+V((0,-.071,.06)),'#91ffff',.99,size=.11))
    body_light((0,0,1.93),2.81,'#ffa665',ev=-1.37)
    print('GIFT',project(palm),project(brow))
    return bodies(h,d)

def bond(i):
    # Drake and rider vanish from opposite sides of a single, new shadow.
    yaw,roll,el=[(-27,13,-6),(9,-13,2),(26,-7,11)][i]
    a=hero_at('ashkarion','summon',41,yaw,(0,-.78,.01),.67,
         angles=[('head',7,-11,6),('wing2.L',-17,31,8),('wing2.R',13,-22,-8)])
    left=hero_at('dravenna','summon',46,39,(-1.29,1.96,1.64),.61,angles=[('head',13,0,13)])
    right=hero_at('cindermaw','idle',22,-59,(1.14,2.14,1.48),.43,
                  angles=[('neck2',16,2,7),('head',11,7,-8)])
    # Leave the vanishing figures as two distinct silhouettes rising in the coals.
    for hero,col in [(left,'#ffcd96'),(right,'#ffc468')]:
        for ob in hero['body']:
            for j in range(len(ob.material_slots)):
                ob.material_slots[j].material=shine(col,.97,.51)
            detail(ob)
    p=joint(a,'chest')
    framing([a,left,right],1.117,1.451,el,roll,47,look=p,stop=1.71)
    rock,wall,dust=burnt_city(2.46,14)
    scoria(1.33,rock)
    for index,hero in enumerate([left,right]):
        sign=1 if index==0 else -1
        mark=joint(hero,'hips')
        for j in range(3):
            ctrl=mark.lerp(p,.63)+V((sign*(.3+.18*j),-.72,.12*j))
            stroke(mark,ctrl,p,.022 if j else .061,shine('#ff8213' if j else '#fff9c5',2.92))
    detail(lamp('POINT',p+V((-.047,-.63,.22)),'#ff9b02',1.74,size=.32))
    body_light(p,2.47,'#ff3913',ev=-1.46)
    return bodies(a)



def horn_call(i):
    """A hunting horn and its answer high over the city."""
    import bmesh
    t,yaw,el,roll=[(43,-26,-8,7),(48,-14,-3,-7),(22,-13,-1,9)][i]
    h=hero_at('dravenna','idle',27,119,scale=.61)
    # Leave the lance in camp. The plate for the right hand carries a horn.
    for m in h['body']:
        idx=m.vertex_groups.get('hand.R')
        if not idx:continue
        wrist=h['rig'].data.bones['hand.R'].head_local
        ids=[v.index for v in m.data.vertices if (v.co-wrist).length>.181 and
             any(w.group==idx.index and w.weight>.84 for w in v.groups)]
        if not ids:continue
        geom=bmesh.new()
        geom.from_mesh(m.data)
        geom.verts.ensure_lookup_table()
        bmesh.ops.delete(geom,geom=[geom.verts[n] for n in ids],context='VERTS')
        geom.to_mesh(m.data)
        geom.free()
    turn(h,'head',x=-11,y=13,z=-29)
    turn(h,'capeL1',z=24,x=22)
    turn(h,'capeM1',z=8,x=26)
    place(h,-.62,-1.71,.025,anchor='hips')
    face=joint(h,'head',.49)
    start=face+V((.108,-.137,-.073))
    end=start+V((.801,.056,.651))
    axis=(end-start).normalized()
    grip=start.lerp(end,.36)
    reach(h,['upper.R','fore.R','hand.R'],grip,wide=(1,-.88,-.37))
    brass=metal('#e2a62c')
    open_end=solid('#3c1c07')
    form=lathe('Hunting horn',start,[(.081,0),(.116,.14),(.07,.19),(.072,.46),
          (.11,.63),(.157,.78),(.32,.96),(.32,1.0),(.267,1),(.135,.774)],brass,48)
    form.rotation_euler=axis.to_track_quat('Z','Y').to_euler()
    detail(form)
    for z,r in [(.31,.09),(.43,.091),(.62,.13),(.78,.184),(.98,.341)]:
        band=hoop(start+axis*z,r,.018,metal('#f7d675'))
        band.rotation_euler=form.rotation_euler
        detail(band)
    face_disk=disk(start+axis*.901,.228,.009,open_end)
    face_disk.rotation_euler=form.rotation_euler
    high=hero_at('cindermaw','summon',t,yaw,(.43,2.46,1.96),.63,
        angles=[('neck2',24,-4,-18),('neck4',19,0,-22),('head',19,0,-4),
                ('warm.R',-9,21,-5),('warm.L',-9,-19,6)])
    brow=joint(high,'head',.66)
    framing([h,high],1.076,1.479,el,roll,46,y=.027,look=end,stop=3.4)
    rock,wall,dust=burnt_city(3.3,16,False)
    slab((-.61,-1.41,-2.37),1.97,2.21,1,rock)
    block((-.6,-1.51,-.287),(1.36,1.18,.57),rock,.081,rot=(0,0,38))
    for j in range(3):
        wave=hoop(end+axis*j*.173,.42+.145*j,.012,shine('#ffe684',2.67))
        wave.rotation_euler=form.rotation_euler
        detail(wave)
    detail(glint(end+V((.128,-.11,-.138)),.113,shine('#ffedab',3.13)))
    detail(lamp('POINT',end+V((.012,-.28,0)),'#ffbc24',.83,size=.207))
    detail(lamp('SPOT',brow+V((-.87,-1.97,.76)),'#fff3a2',3,to=brow,size=.15,angle=52))
    body_light((0,-.41,2.38),3.36,'#ff9d13',ev=-1.31)
    return bodies(h,high)

scenes={'field_dragon':hallowed,'sign_dragon':summon,'way_dragon':legacy,'make_dragon':bond}
