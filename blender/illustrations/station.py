"""Cuculore strikes the departure bell before the last train can leave."""
from .sets import *
from .shot import frame,focus,project,joint,turn
from .cast import cuckoo


def cast_bell(beak,side,gold,bright,dark,accent=False):
    # The flared lip meets the tip of the beak. The chain and clapper trail the swinging brass.
    radius=.292
    base=beak+V((side*(radius-.007),0,-.044))
    start=set(bpy.data.objects)
    shape=[(.0,.345),(.129,.345),(.149,.333),(.175,.214),(.199,.104),(.241,.042),
        (.283,.013),(.281,-.012),(.295,-.016),(.296,-.032),(.247,-.032),(.194,.01),(.154,.121),(.135,.27),(.103,.31),(.0,.31)]
    lathe('Bell casting',base,shape[::-1],gold,72)
    for r,z,t in [(.292,-.024,.008),(.266,.028,.008),(.213,.082,.006),(.205,.096,.005),(.151,.311,.008),(.145,.33,.004)]:
        hoop(base+V((0,0,z)),r,t,bright,n=60)
    if accent:
        # A dark rubbed bronze lip behind the flash at the tip of the beak.
        antique=metal('#733703',.42)
        hoop(base+V((0,0,-.008)),.293,.007,antique,n=64)
        hoop(base+V((0,0,.045)),.244,.008,antique,n=64)
    for j in range(20):
        ang=j*pi/10
        x,y=cos(ang),sin(ang)
        o=bead(base+V((.184*x,.184*y,.181)),(.012,.021,.042),bright)
        o.rotation_euler=Euler((0,-.21,ang))
    disk(base+V((0,0,.35)),.062,.026,bright)
    loop(base+V((0,0,.405)),.048,.059,.015,dark)
    hook=base+V((0,0,.445))
    group(set(bpy.data.objects)-start,base,(9,-side*21,0),'Swing on impact')
    for i in range(17):
        link=loop(hook+V((-side*(.155+.032*i),-.068,.086*i-.012)),.042,.064,.013,gold,60*(i%2)+18)
        link['rigging']=True
    axle=base+V((-.121*side,-.057,.364))
    disk(axle,.067,.094,bright,(90,0,0),title='Swivel')
    disk(axle+V((0,-.052,0)),.036,.023,dark,(90,0,0),title='Pin')
    clapper=base+V((-.055*side,-.015,-.107))
    tube([base+V((0,0,.26)),clapper],.014,dark)
    bead(clapper,.055,gold)
    parts=set(bpy.data.objects)-start
    ring=group([o for o in parts if o.parent is None],beak,(0,0,0),'Departure signal')
    ring.scale=(.72,)*3
    # The support chain continues out of shot behind the frame.
    return {o for o in parts if o.parent!=ring or o.type!='MESH' or o.name.startswith('Bead')}


def ribs(dark,copper,glass,blue):
    # Half-round canopy. Every fourth member holds a decorative arch and a fan of ironwork.
    for y in [1.3,3.65,6.0,8.35,10.7,13.05,15.4,17.75]:
        for r in [3.54,3.81]:
            tube([(r*cos(a),y,.03+r*sin(a)) for a in (pi*j/60 for j in range(61))],.073,dark,8)
        for j in range(21):
            a=(j+1)*pi/22
            bead((3.66*cos(a),y,3.66*sin(a)),.083,copper,n=9)
            beam((3.46*cos(a-.05),y,3.46*sin(a-.05)),(3.79*cos(a+.05),y,3.79*sin(a+.05)),(.032,.046),dark)
    for i in range(17):
        a=(i+1)*pi/18
        x,z=3.71*cos(a),3.71*sin(a)
        block((x,7,z),(.058,26,.068),dark)
        strip=[(3.79*cos(an),y,3.79*sin(an)) for y in (-4,21) for an in (a,a+pi/18)]
        glass_panel=mesh(strip,[(0,1,3,2)],blue if i%4==1 else glass,False,'Roof glass')
        glass_panel.visible_shadow= i%4==0
        glass_panel.visible_diffuse=False
        glass_panel.visible_glossy=False


def train(iron,edge,copper,light):
    for i in range(4):
        x=-1.97+i*.5
        block((x,7,-.61),(.047,29,.085),iron)
    for i in range(62):
        block((-1.66,-2+i*.3,-.68),(2.2,.125,.071),edge)
    x=-1.31
    for n in range(3):
        y=4.04+n*3.1
        block((x,y,.077),(1.37,2.97,1.34),iron,.076,'Mail carriage')
        block((x,y,.73),(1.47,3.02,.27),edge,.084,'Bow roof')
        block((x,y,.54),(1.419,3.01,.034),copper)
        block((x,y,-.04),(1.42,3.02,.049),copper)
        for i in range(6):
            block((x+.685,y-1.17+i*.465,.269),(.035,.329,.351),light,.017,'Carriage window')
        for i in [-1,1]:
            disk((x+i*.32,y-1.51,.288),.173,.045,copper,(90,0,0))
            disk((x+i*.32,y-1.537,.288),.144,.052,light,(90,0,0))
            disk((x+.626,y+i*1.016,-.396),.238,.17,edge,(0,90,0))
            hoop((x+.72,y+i*1.016,-.396),.196,.025,copper,(0,90,0))
            disk((x+i*.46,y-1.55,-.11),.068,.072,light,(90,0,0))
        block((x,y-1.53,-.26),(1.53,.14,.089),edge)
        block((x,y-1.506,.552),(1.413,.08,.044),copper)
        if n==0:
            # Final carriage. A lit window, painted sill and a small red tail light.
            block((x,y-1.562,.337),(1.26,.095,.565),iron,.021,'Rear of the coach')
            for z in [.133,.54]:
                block((x,y-1.637,z),(1.19,.047,.025),copper,.007,'Window beading')
            for side in [-1,1]:
                pane=block((x+.281*side,y-1.63,.336),(.472,.063,.381),shine('#ffc165',2.38),.026,'Last window')
                pane['spot colour']=True
                for dx in [-.13,.13]:
                    block((x+.281*side+dx,y-1.671,.336),(.015,.032,.39),edge)
            stop=shine('#ff4612',7)
            for offset in [.44,-.44]:
                disk((x+offset,y-1.644,-.099),.078,.093,stop,(90,0,0))['spot colour']=True


def departure(n):
    accent=n>=4
    if accent:n=3
    h,cam,tip=cuckoo(3)
    turn(h,'head',x=10,z=3)
    turn(h,'neck1',x=6,y=-3,z=5)
    from .shot import points
    p=points(h)
    tip=V(p[(p[:,1]-p[:,0]*.55).argmin()])
    twist,pitch,zoom,offset,height,lens=[
        (7,-9,.888,-.132,-.076,42),(0,-6,.873,-.142,-.043,39),
        (12,3,.888,-.134,-.043,44),(-9,5,.91,-.153,-.043,46)][n]
    cam=frame(h,zoom,1.24,rise=pitch,roll=twist,lens=lens,x=offset,y=height)
    focus(cam,joint(h,'head'),.86)
    bpy.context.scene.view_settings.look='AgX - Very High Contrast'
    ink(h,'#160f2a',.82)
    iron=patina('Blue steel','#112035','#31515d',5,.33,.38)
    bright=metal('#ffd988',.21)
    gold=patina('Aged brass','#965019','#ffd25a',4,.34,.66,(1,1,1),.004)
    black=solid('#091b2c',.4,.17)
    rust=patina('Coach red','#541925','#b03a25',5,.53,.3)
    wood=patina('Oak sleepers','#141529','#822e11',3,.53,.16,(.6,9,11))
    stone=patina('Slate','#35253f','#897976',3,.58,0,(.3,3,5))
    paper=solid('#fff0bf')
    bulb=shine('#ffb136',7.4)
    window=shine('#408ead',.74)
    pane=shine('#216993',.69)
    far_sky('#ff802b','#11378c',(.46,'#fff090'),3.5)
    block((.46,7,-.322),(2.27,25,.572),iron)
    for j in range(90):
        y=j*.243-1.73
        block((.475,y,-.029),(2.16,.235,.055),wood,.007,'Herringbone')
        block((1.55,y,-.035),(.099,.231,.075),stone,.004)
        block((-.617,y,-.035),(.19,.231,.075),stone,.004)
        for x in (-.493,.34):
            disk((x,y,.002),.013,.004,gold,n=10)
    block((-.37,4,.001),(.05,13,.004),bright)
    start=set(bpy.data.objects)
    train(iron,black,gold,bulb)
    back=group(set(bpy.data.objects)-start,(-1.31,2.41,.34),(0,0,-14),'Last train')
    back.location=screen(.36,-.035,7.28)
    print('Carriage',back.location,project(back.location))
    back.scale=(1.04,)*3
    ribs(iron,gold,window,pane)
    for y in (4.81,7.25,9.69):
        block((1.42,y,1.74),(.14,.14,3.91),iron,.012)
        for z in (.08,.14,.7,2.16,2.26):
            block((1.42,y,z),(.185,.18,.046),gold,.01)
        for sign in (-1,1):
            beam((1.42,y,1.98),(.20,y+sign*.07,3.75),(.046,.078),iron)
            beam((1.42,y,1.76),(1.42,y+sign*1.04,2.74),(.055,.092),iron)
        block((1.42,y,2.76),(.09,3.12,.13),iron)
        for j in range(7):
            x=.79+.061*j
            block((x,y,1.5),(.035,.092,2.1),iron)
        block((.988,y,1.893),(.72,.078,.39),black,.014)
        block((.988,y-.044,1.872),(.705,.012,.023),gold)
        for z in (1.72,2.055):
            block((.989,y-.046,z),(.694,.009,.018),bright)
        for j in (0,1):
            disk((.832+j*.3,y-.057,1.88),.074,.03,iron,(90,0,0),n=24)
        tube([(-.121,y,3.73),(-.121,y,2.37)],.009,iron)
        lathe('Enamel shade',(-.121,y,2.37),[(.238,-.072),(.076,.042),(.061,.113),(.0,.118)],iron)
        bead((-.121,y,2.29),.065,bulb)
    bell=cast_bell(tip,1,gold,bright,black,accent)
    print('DRAFT bell',tip,project(tip),cam.location)
    flash=shine('#fff7b7',4.1 if accent else 10)
    glint(tip+V((0,-.033,.04)),.104 if accent else .157,flash,angle=-19)
    for i in range(6):
        angle=(i*.30+1.14) if accent else (i*.31+.41)
        vec=V((cos(angle)*.17,-.012,sin(angle)*.19))
        tube([tip+vec*.44,tip+vec*(1 if i%2 else 1.22)],[.005 if accent else .009,.0006],flash,5)
    lamp('SUN',(-2,4,1.7),'#ffd18a',3.9,to=(0,0,0),size=.54)
    lamp('AREA',(-1.35,1.1,2.3),'#ff9f32',2.5,to=(.1,0,.9),size=.9)
    lamp('AREA',(1.39,-2.55,2.33),'#e6f6ff',.31,to=(0,0,1.1),size=1.43)
    lamp('AREA',(-1.99,-1.66,1.65),'#67beff',.66,to=(0,0,.8),size=1.52)
    lamp('POINT',tip+V((-.07,-.135,.06)),'#ffbc3a',.0038 if accent else .025,size=.12)
    lamp('SPOT',(-.35,-.72,3.3),'#fff6c5',1.31 if accent else 3.12,to=(.26,-.18,0),size=.28,angle=44,blend=.78)
    if accent:
        lamp('SPOT',(.12,-1.81,.82),'#fff5d7',.68,to=(0,.03,.69),size=.21,angle=32,blend=.73)
        lamp('SPOT',(1.04,-.67,2.09),'#baddff',.315,to=joint(h,'head'),size=.23,angle=18,blend=.54)
    lamp('POINT',(-.91,.52,.1),'#ff9135',.50,size=.49)
    lamp('AREA',(.86,3.82,1.64),'#ffa050',.76,to=(.22,.74,.1),size=4)
    lamp('SPOT',(.58,-1.16,1.92),'#58cdff',.15,to=joint(h,'neck2'),size=.082,angle=26,blend=.8)['spot colour']=True
    lamp('SPOT',(-.12,.07,2),'#fff1b0',1.84,to=joint(h,'leg3.L',1),size=.083,angle=38,blend=.73)
    atmosphere(paper,rust,iron,bright,bulb,black)
    return h['body']+list(bell)+[o for o in bpy.data.objects if o.name.startswith('Glint') or o.type=='MESH' and o.data.materials and o.data.materials[0]==flash]


def atmosphere(paper,rust,iron,bright,bulb,black):
    r=Random(31)
    # Lamps, rails, timetable and silhouette of the terminal clock through the far window.
    for side in [-1,1]:
        for k in range(9):
            z=2.24+r.uniform(-.4,.3)
            if side==1:z+=.87
            x=side*r.uniform(1.62,1.94)
            y=1.6+1.45*k
            tube([(x,y,3.8),(x,y,z)],.015,black)
            disk((x,y,z-.114),.093,.20,bulb)
            for t in (0,-.208):
                disk((x,y,z+t),.131,.029,iron)
    for i in range(36):
        a=pi*i/18
        u,v=cos(a),sin(a)
        p=V((0,12,1.78))
        beam(p+V((u,0,v))*.09,p+V((u,0,v))*2.23,(.024,.036),black)
    for radius in (.39,1.59,1.78,2.32):
        hoop((0,11.95,1.78),radius,.056,iron,(90,0,0))
    for a in [-.43,.97]:
        beam((0,11.77,1.78),(sin(a)*1.52,11.77,1.78+cos(a)*1.52),(.145,.076),black)
    # Numberless punched tickets blowing off the platform.
    for j,loc in enumerate([(-.69,-.58,.36),(.57,-.62,.13),(.85,.1,.44),(.66,1.03,.63),(-.26,-1.04,.37),(-.59,.36,1.39)]):
        begin=set(bpy.data.objects)
        block(loc,(.212,.008,.091),paper,.003,'Journey')
        x,y,z=loc
        for a in (-.085,.059):
            block((x+a,y-.0042,z),(.009,.001,.09),rust)
        for a in (-.032,.032):
            block((x,y-.0043,z+a),(.205,.001,.004),rust)
        disk((x+.022,y-.006,z),.019,.004,rust,(90,0,0),n=9)
        for i in range(4):
            block((x-.066+i*.012,y-.007,z),(.004,.001,.033),iron)
        group(set(bpy.data.objects)-begin,loc,(r.uniform(-53,53),r.uniform(-48,48),r.uniform(-38,23)),'Lifted by the train')
    # The last ray through the station hangs in the mist.
    sun=shine('#ffca73',2.2,.095)
    rays((1.3,2.2,3.8), [((-2,1,.14),(-1.38,1,.14)), ((-1.31,1,.14),(-1.13,1,.14)),
                           ((-.85,1,.14),(-.49,1,.14))],sun)
    # Hot moisture just above the tracks.
    mist=shine('#8bddff',.75,.118)
    for i in range(13):
        a=r.uniform(-.31,.18)
        b=r.uniform(.8,1.93)
        c=r.uniform(.1,.58)
        bead((a-1.04,b,c),(.47,.46,.38),mist,n=12).visible_shadow=False
    for j in range(43):
        q=r.uniform(.002,.009)
        bead((r.uniform(-1.4,1.48),r.uniform(-.98,1.9),r.uniform(.06,2.1)),q,bulb,n=6).visible_shadow=False
