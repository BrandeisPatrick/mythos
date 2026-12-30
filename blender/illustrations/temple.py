"""The sculptor's hillside sanctuary. Gilded seams knit the broken marble back together."""
from .studio import *


def shaft_of_light(center,height,radius,salt=0):
    gold=shine('#ffa213',2.91,.69)
    core=shine('#fffbc1',6)
    cold=shine('#ffde9b',1.23,.155)
    r=Random(salt+251)
    col=V(center)
    for i in range(8):
        q=i*pi/4
        p=col+V((radius*cos(q),.52*radius*sin(q),0))
        tip=p+V((cos(q)*radius*.29,sin(q)*radius*.29,height*r.uniform(.29,1.11)))
        stroke(p,p.lerp(tip,.53)+V((radius*.041,0,0)),tip,r.uniform(.007,.031)*radius,cold)
    for j in range(3):
        path=[]
        for i in range(72):
            a=pi*(.32+j*1.45+i*.017)
            k=radius*(1.06-.52*i/71)
            path.append(col+V((cos(a)*k,sin(a)*k,.07+height*(i/71)**1.61*(.69+.21*j))))
        detail(tube(path,[radius*.021*(1-i/72)**.8+.0009 for i in range(72)],gold,8))
        detail(tube(path,[radius*.007*(1-i/72)**.8+.0003 for i in range(72)],core,8))
    for i in range(36):
        p=col+V((r.uniform(-1,1),r.uniform(-1,.9),0))*r.uniform(.6,1.3)*radius
        p.z+=height*r.uniform(0,1.12)
        detail(bead(p,r.uniform(.003,.025)*radius,core,n=6))


def marble_column(at,r,h,base,light,top=True):
    p=V(at)
    d,h0=r,h
    for s,z in [(1.71,.25),(1.47,.52),(1.27,.79)]:
        block(p+V((0,0,z*d)),(2*s*d,2*s*d,d*.275),base,d*.049)
    lathe('Column',p,[(d*1.2,d*.82),(d*1.1,d*1.22),(d,d*1.27),(.86*d,h0)],base,24)
    for k in range(14):
        a=k*tau/14
        u=V((cos(a),sin(a),0))
        first=p+u*d*.95+V((0,0,d*1.39))
        last=p+u*d*.83+V((0,0,h0-.069))
        tube([first,last],[d*.089,d*.071],light,7)
    for z,s in [(1.12,1.14),(1.31,1.06),(h/d-.21,.963)]:
        hoop(p+V((0,0,z*d)),d*s,d*.08,light,n=24)
    if top:
        for size,add in [(1.04,.04),(1.27,.36),(1.42,.58)]:
            block(p+V((0,0,h+add*d)),(2*size*d,2*size*d,.28*d),light,.029)


def sanctuary(variant=0,broken=True):
    rand=Random(384+variant)
    stone=theater('#353455')
    ivory=patina('Carved marble','#999090','#f4ebde',3,.61,.11,(1,1,2.7),.031)
    basalt=patina('Broken limestone','#1e273c','#756757',2,.67,.17,(1,1,3),.11)
    block((0,8,-.24),(43,41,.36),basalt)
    for x in range(-6,7):
        for y in range(-3,11):
            height=rand.uniform(-.026,.0)
            block((x*1.02,y*1.02,height-.103),(1,1,.211),rand.choice((stone,basalt)),.018,'Tile')
    for side in (-1,1):
        x=side*(3.19+.18*variant)
        for k in range(4):
            y=k*4.1+1.5
            intact=not broken or k%3==0 or side==1
            marble_column((x,y,0),.46,5.3 if intact else rand.uniform(1.44,3.3),ivory,stone,intact)
            if intact:block((x,y,5.87),(1.23,4.29,.49),stone,.02)
        for k in range(11):
            y=rand.uniform(-.94,12.9)
            slab((side*rand.uniform(2.46,8.85),y,-.28),rand.uniform(.14,.81),rand.uniform(.23,1.41),k,basalt)
    # The path climbs to the dais behind the subject.
    for step in range(12):
        block((0,4.8+step*.51,.16*step),(7.1,.526,.35),ivory,.027)
    for j in range(34):
        x=rand.uniform(-35,35)
        slab((x,rand.uniform(20,36),-.49),rand.uniform(2,5),rand.uniform(2.6,12),j,stone)
    for j in range(45):
        p=V((rand.uniform(-9,9),rand.uniform(2,9),0))
        for i in range(6):
            k=rand.uniform(-.26,.26)
            mesh([p,p+V((k*.31,0,.1)),p+V((k,.093,.56+rand.uniform(-.1,.19))),p+V((k*.46,.043,.26))],
                 [(0,1,2),(1,2,3)],stone,False,'Cypress')
    return stone,ivory,basalt


def memorial(p,angle,size,granite,stone):
    before=set(bpy.data.objects)
    block((0,0,.69),(1.1,.23,1.36),granite,.049,'Headstone')
    disk((0,0,1.27),.548,.208,granite,(90,0,0))
    disk((0,-.112,1.27),.26,.016,stone,(90,0,0))
    hoop((0,-.135,1.27),.273,.027,granite,(90,0,0))
    for j in range(9):
        u=V((sin(j*tau/9),0,cos(j*tau/9)))
        beam(V((0,-.154,1.27))+u*.072,V((0,-.154,1.27))+u*.207,(.039,.022),granite)
    disk((0,-.152,1.27),.06,.02,granite,(90,0,0))
    for w,z in [(.76,.68),(.59,.56),(.64,.45),(.42,.34)]:
        block((0,-.123,z),(w,.03,.029),stone)
    for w,z in [(1.35,.08),(1.18,.21)]:
        block((0,0,z),(w,.52,.168),granite,.044)
    root=group(set(bpy.data.objects)-before,(0,0,0),(0,angle,7),'Memorial')
    root.location=p
    root.scale=(size,)*3


def garden_of_stone(rock,marble,grave_center):
    for x,y,lean,s in [(-1.79,1.3,-13,1.05),(1.43,1.41,6,1.12),(-.89,3.71,-2,.91),
                        (.1,4.13,4,.81),(-2.6,4,.4,.74),(2.5,4.1,3,.94)]:
        memorial((x,y,.01),lean,s,rock,marble)
    r=Random(178)
    green=solid('#238765',.73)
    stem=solid('#75d453',.77,glow='#50fc73',power=.094)
    pollen=shine('#fff692',1.64)
    # Fresh shoots show what the gold light does to stone and earth.
    for i in range(40):
        t=r.random()*tau
        p=grave_center+V((cos(t),sin(t),.086))*r.uniform(1.14,1.47)
        for d in range(5):
            a=t+d*tau/5
            delta=V((cos(a),sin(a),0))
            lat=V((delta.y,-delta.x,.38))*.042
            tip=p+(delta+V((0,0,r.uniform(.91,2.21))))*r.uniform(.068,.237)
            mid=p.lerp(tip,.53)
            detail(mesh([p,mid-lat,mid+V((0,0,.026)),mid+lat,tip],[(0,1,2),(2,3,0),(1,4,2),(4,3,2)],stem if d%2 else green,False,'New leaf'))
        if i%6==1:
            q=p+V((.016,0,.31))
            detail(tube([p,q],.011,green,5))
            for j in range(5):
                ang=t+j*tau/5
                detail(bead(q+V((cos(ang)*.063,sin(ang)*.063,.027)),(.057,.046,.054),marble,n=8))
            detail(bead(q+V((0,0,.04)),.041,pollen,n=10))
    moon=shine('#ffe890',1.41)
    ring=hoop((.09,5.46,4.54),2.62,.053,moon,(90,0,0),n=111)
    detail(ring)
    detail(hoop((.09,5.52,4.54),2.48,.026,moon,(90,0,0),n=111))


def second_dawn(i):
    version=i
    # The wing shelters the first repaired hoof. The other is still pulling free of its grave.
    clip,t,yaw,tilt,pitch,roll,lens=[
        ('defend',13,28,-6,7,8,44),('summon',28,-37,4,-8,-11,38),
        ('summon',39,19,0,1,12,43),('defend',17,-48,-9,-5,-8,38),
        ('attack',22,-22,7,6,-4,45),('summon',30,-24,13,8,-8,43),
        ('defend',14,-35,8,4,-13,41),('summon',36,-26,17,10,-6,48),
        ('summon',30,-31,13,8,-8,43),('summon',29,-43,5,2,-6,44),('defend',8,-27,4,6,-8,38),('summon',30,-31,9,6,-9,44),('summon',29,-33,9,1,-9,39),
        ('attack',17,-47,7,-1,-5,37),('attack',21,-44,17,13,7,48),
        ('summon',27,-56,-2,-8,-3,42),('summon',33,-47,7,8,-7,38),
        ('summon',27,-53,4,-6,-10,44),('summon',29,-60,12,-9,-13,37),('attack',20,-39,6,-6,-7,45),
        ('summon',27,-56,2,-6,-3,43),('summon',29,-49,3,-3,-6,47),
        ('summon',31,-53,0,-9,-7,39),('summon',29,-49,3,-3,-8,46),('summon',29,-47,3,-3,-7,47)][min(i,24)]
    h=hero_at('aurippos',clip,t,yaw,(0,0,.37),tilt=(tilt,0),angles=[
        ('head',9,6,-4),('wing1.L',-18,12,16),('wing2.R',21,-13,9),('mane1',9,16,-23)])
    if version>=5:
        turn(h,'head',z=19,x=9)
        turn(h,'neck2',x=13,z=7)
        turn(h,'arm.L',x=17)
        turn(h,'fore.R',x=-24)
        turn(h,'wing1.R',x=-9,y=-34,z=13)
    if version>=8:
        turn(h,'head',x=-19,z=-28)
        turn(h,'neck2',x=-14,z=-16)
        turn(h,'wing1.L',x=-11,z=-8)
        turn(h,'wing1.R',x=11,z=-6)
        turn(h,'arm.R',x=-23)
        turn(h,'fore.R',x=19)
    if version>=11:
        turn(h,'wing1.R',x=-25,y=-18)
        turn(h,'wing2.R',x=-23,y=-9)
        turn(h,'head',x=-5,z=8)
    if version>=13:
        turn(h,'arm.R',x=-28)
        turn(h,'fore.R',x=13)
        turn(h,'arm.L',x=34)
        turn(h,'fore.L',x=-16)
        turn(h,'head',x=-6,z=18)
        turn(h,'neck1',x=-15,z=4)
        turn(h,'wing1.R',x=14,y=33)
        turn(h,'wing2.R',x=12,y=-8)
        turn(h,'wing1.L',x=2,y=-28)
        turn(h,'wing2.L',x=17,y=-14)
        place(h,0,0,.184)
    if 17<=version<20:
        turn(h,'neck2',x=6,z=10)
        turn(h,'wing1.L',x=-24,y=-21,z=16)
        turn(h,'wing2.L',x=-22,y=-16,z=4)
        turn(h,'wing3.L',x=-21,y=4,z=12)
        turn(h,'wing1.R',x=28,y=-37,z=-4)
        turn(h,'wing2.R',x=7,y=4,z=9)
    if version>=20:
        turn(h,'neck2',x=17,z=8)
        turn(h,'head',x=4,z=11)
        turn(h,'wing1.L',x=15,y=7,z=4)
        turn(h,'wing2.L',x=19,y=-6,z=3)
        turn(h,'wing1.R',x=9,y=-9,z=11)
        turn(h,'wing2.R',x=23,y=3,z=8)
    if version==23:
        turn(h,'head',x=12,z=10)
        turn(h,'neck1',z=6)
        turn(h,'wing2.R',x=9,y=-6)
    if version>=24:
        turn(h,'head',x=2,z=6)
        turn(h,'wing2.L',x=4,y=6)
    if version>=25:
        angle=[19,36,51][version-25]
        turn(h,'wing1.R',x=-9,y=angle,z=13)
        turn(h,'wing2.R',x=-12,y=7,z=12)
        turn(h,'wing3.R',x=-2,y=7,z=-12)
    head=joint(h,'head')
    cam=framing([h],1.161 if version>=24 else 1.088 if version>=20 else 1.116,1.193,pitch,roll,lens,x=.027 if version>=20 else -.021 if version>=8 else 0,y=.046 if version==23 else .063 if version>=24 else .097 if version>=8 else .071,look=head,stop=1.86)
    print('DRAFT',project(head),project(joint(h,'block')))
    grey,marble,grave=sanctuary(i)
    rand=Random(369)
    foot=V((joint(h,'block').x,joint(h,'block').y,.18))
    foot.x=max(-.58,min(.58,foot.x))
    if version>=8:foot.y-=.116
    # An open stone lid, with its bronze memorial relief broken in two.
    for side in (-1,1):
        block(foot+V((side*.94,-.19,.03)),(.65,2.06,.154),grey,.024,'Lid',(0,12*side,-21))
    light=shine('#fff3a0',6)
    grave_center=foot+V((0,-.18,.061))
    if version>=25:
        pedestal=joint(h,'block')
        block((pedestal.x,pedestal.y,.35),(1.24,1.16,.25),grave,.032,'Plinth')
        block((pedestal.x,pedestal.y,.495),(1.41,1.26,.083),marble,.019,'Plinth lip')
    if version>=5:garden_of_stone(grave,marble,grave_center)
    if 17<=version<20:
        for obj in bpy.context.scene.objects:
            if obj.type=='MESH' and obj.get('spot colour') and obj.location.y>4:
                obj.hide_render=True
        moment=V((head.x-1.51,6.1,head.z+1.47))
        detail(disk(moment,2.1,.041,shine('#ffde74',2.17),(90,0,0),n=100))
        detail(hoop(moment,2.24,.034,shine('#fff9c4',2.22),(90,0,0),n=105))
        bpy.context.scene.view_settings.exposure=-1.74
    if 8<=version<13:
        for z in range(17):
            a=z*tau/17
            point=grave_center+V((cos(a)*.65,.66*sin(a),.061))
            detail(bead(point,.074,light,n=9))
            top=point+V((.07*cos(a),.07*sin(a),rand.uniform(.33,1.65)))
            stroke(point,point.lerp(top,.42)+V((.029,.041,.093)),top,rand.uniform(.009,.022),light)
        detail(lamp('POINT',grave_center+V((0,-.31,.073)),'#ffc14d',2.31,size=.26))
    for i in range(52):
        a=rand.random()*tau
        p=grave_center+V((cos(a),sin(a),.04))*rand.uniform(.69,1.29)
        s=rand.uniform(.086,.314)
        slab(p-V((0,0,.29)),s,rand.uniform(.26,.49),i,grave)
    fragments=[]
    for k in range(29):
        a=rand.random()*tau
        size=rand.uniform(.03,.166)
        z=rand.uniform(.25,1.27)
        place2=grave_center+V((cos(a)*(1.08-.25*z),sin(a)*.71,z))
        tile=slab(place2,size,size*.77,k,marble if k%2 else grey)
        tile['spot colour']=True
        fragments.append(tile)
        if k%3==1:
            stroke(place2-V((0,0,.27)),place2-V((.04,0,.11)),place2,.007,light)
    for j in range(4):
        detail(hoop(grave_center+V((0,0,j*.052)),.84-.054*j,.015 if j%2 else .008,light,n=72))
    if version>=13:
        shaft_of_light(grave_center,1.37,.77)
        for n in range(32):
            a=n*2.4
            p=grave_center+V((cos(a)*.88,sin(a)*.91,rand.uniform(.22,1.34)))
            s=rand.uniform(.057,.291)
            slab(p,s,s,n,grave)
        for n in range(9):
            p=grave_center+V((rand.uniform(-.82,.71),.314,.017))
            q=p+V((1.81,.434,6))
            detail(rays(q,[(p,p+V((.35,0,0)))],shine('#fff4a6',1.74,.119)))
    else:
        shaft_of_light(grave_center,1.73,.94)
    detail(lamp('POINT',grave_center+V((0,-.56,.44)),'#ff961b',.89 if version>=5 else 4.37,size=.54))
    detail(lamp('SPOT',grave_center+V((-.13,-.79,.34)),'#fff6b0',5.2 if version>=5 else 12,to=head,size=.44,angle=39,blend=.62))
    body_light(head,2.5,'#ffbf48',ev=-1.41 if version>=5 else -.63)
    if version>=13:
        detail(lamp('SPOT',(-1.21,-3.86,2.43),'#ffd385',4.25,to=grave_center,size=.53,angle=69,blend=.81))
        detail(lamp('AREA',(1.4,1.17,5.42),'#ffd2a2',11,to=head,size=2.91))
    elif version>=11:
        detail(lamp('SPOT',(-.71,-2.76,1.85),'#ffcb8b',4.55,to=grave_center,size=.30,angle=68,blend=.72))
        detail(lamp('AREA',(-2.3,4.12,4.5),'#ffe190',5.77,to=head,size=2))
        for n in range(9):
            p=grave_center+V((rand.uniform(-.88,.84),rand.uniform(-.76,.31),rand.uniform(.2,1.4)))
            detail(glint(p,rand.uniform(.041,.137),light,angle=14))
    if version>=5:detail(lamp('AREA',(2.63,-3.63,3.62),'#83c0ff',4.75,to=head,size=2.38))
    if version==23:
        # The light escapes as the stone parts. Match the direction of the rising horse.
        ray=shine('#ffc740',2.46,.55)
        for j in range(26):
            q=grave_center+V((rand.uniform(-.81,.56),rand.uniform(-.763,.271),.31))
            dest=q+V((-.31,0,1))*rand.uniform(.22,1.16)
            stroke(q,q.lerp(dest,.52)+V((.066,.21,0)),dest,.014,ray)
        detail(lamp('POINT',grave_center+V((-.243,-.363,.67)),'#ffae4b',1.61,size=.36))
    if version>=17:bpy.context.scene.view_settings.exposure=-1.91
    return bodies(h) if version>=11 else bodies(h)+covered_area(fragments)


scenes={'revive':second_dawn}
