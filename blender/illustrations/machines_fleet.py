"""The Dawn Yard. Staggered orbits bring the ships home one by one."""
from .machines_bench import *


def space(seed):
    """Keep dark sky all the way to the atmosphere of the planet."""
    sc=bpy.context.scene
    cam=sc.camera
    sky=detail(block(screen(0,0,73),(278,251,.12),
                     gradient('Deep space','#2e3f57','#091426',1.15,(.51,'#19273d'))))
    sky.rotation_euler=cam.rotation_euler
    sky.visible_shadow=False
    rng=Random(seed)
    light=shine('#cadee9',3.43)
    for j in range(95):
        u,v=rng.uniform(-.64,.64),rng.uniform(-.89,.89)
        p=screen(u,v,rng.uniform(41,53))
        o=detail(bead(p,rng.uniform(.012,.064),light,n=5))
        o.visible_shadow=False
        if j%18==0:detail(glint(p,.221,light,angle=j))
    return alloy()


def world(edge,tilt,size=12,distance=19,rings=False):
    """Place the tangent of a real sphere at the desired height in the viewfinder."""
    cam=bpy.context.scene.camera
    rot=cam.matrix_world.to_3x3()@Matrix.Rotation(D(tilt),3,'Z')
    slope=edge*36/(cam.data.lens*1.3)
    p=cam.location+rot@V((0,slope*distance-size*sqrt(1+slope*slope),-distance))
    grey=patina('Planet','#23374c','#597086',1.16,.679,.09,(.96,1.41,3.36),.091)
    nt,N,L=nodes(grey)
    out=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL')
    layer=N('ShaderNodeLayerWeight')
    layer.inputs['Blend'].default_value=.36
    mask=N('ShaderNodeValToRGB')
    a,b=mask.color_ramp.elements
    a.position=.381
    b.position=.86
    c=N('ShaderNodeEmission')
    c.inputs[0].default_value=rgb('#93b3d1')
    c.inputs[1].default_value=2.17
    blend=N('ShaderNodeMixShader')
    L(layer.outputs['Facing'],mask.inputs[0])
    L(mask.outputs[0],blend.inputs[0])
    L(out.inputs[0].links[0].from_socket,blend.inputs[1])
    L(c.outputs[0],blend.inputs[2])
    L(blend.outputs[0],out.inputs[0])
    globe=detail(lathe('Ice giant',p,[(size*sin(pi*i/108),-size*cos(pi*i/108)) for i in range(109)],grey,112))
    globe.visible_shadow=False
    if rings:
        for j,w in enumerate([.041,.236,.06,.11]):
            a=size*(1.17+.061*j)
            ring=detail(hoop(p,a,w,shine('#94a8b9',1.176,.631),n=112))
            ring.rotation_euler=(rot@Matrix.Rotation(D(-38),3,'X')).to_euler()
            ring.visible_shadow=False
    return p


def debris(u,v,distance,size,seed,number=11):
    r=Random(seed)
    mat=patina('Ore','#17202d','#788393',4.31,.67,.18,(1,1,2.66),.034)
    for i in range(number):
        q=screen(u+r.uniform(-.15,.15),v+r.uniform(-.24,.24),distance+r.uniform(-.51,.51))
        k=size*r.uniform(.21,.91)
        slab(q,k,k*r.uniform(.811,2.1),seed+i,mat)


def star_light(focus,s,reach=1):
    body_light(focus,s,'#fcb75d',key='#e2f3ff',reach=reach,ev=-1.27)
    detail(lamp('AREA',V(focus)+V((-reach*.372,-.68,-1.11))*s,
                '#689aff',.97*s*s,to=focus,size=.63*s))


def engines(h,at,scale=.51,trail=2.46):
    # Chart direction from the actual ship bone so the trail banks with the model.
    along=(joint(h,'ship',1)-joint(h,'ship')).normalized()
    center=joint(h,'ship')
    plume=shine('#5bafff',6.54)
    for p in at:
        q=V(p)
        d=(q-center).normalized()
        if abs(d.dot(along))>.48:d=along*(1 if d.dot(along)>0 else -1)
        if d.y<0:d=-d
        for wide,c,long in [(scale,plume,trail),(scale*.39,shine('#e6ffff',12.7),trail*.68)]:
            detail(tube([q,q+d*.34,q+d*long],[wide*.39,wide*.67,.001],c,10)).visible_shadow=False
        flood(q+d*.19,.147,'#1a79ff',.24)


def exhaust(h,number,k,trail):
    """Match the jets to the actual animated effect bones."""
    hot=shine('#cfffff',10.21)
    blue=shine('#379bff',5.87)
    for i in range(number):
        name='fx_jet'+str(i)
        p=joint(h,name)
        u=(joint(h,name,1)-p).normalized()
        for radius,mat,span in ((k,blue,trail),(.51*k,hot,.72*trail)):
            detail(tube([p,p+u*k*2.1,p+u*span],[radius*.76,radius,.001],mat,10)).visible_shadow=False
        flood(p+u*k*2.28,k*k*5.2,'#399dff',k*1.23)


def dawn(n):
    """Dawnkeel rolls over the terminator, firing the first shot of the morning."""
    alternate=n%3==1
    clip,t,yaw,rise,roll,lens=[
        ('attack',32,-23,33,-18,41),('attack',29,26,24,17,43),
        ('summon',49,-24,12,26,43),('attack',32,-21,39,-20,42),
        ('attack',29,28,31,19,43)][n]
    h=hero_at('dawnkeel',clip,t,yaw,scale=.87,tilt=(0,11 if alternate else -7))
    portrait(h,'ship',roll,rise,lens,width=1.123,height=1.24,y=.066,stop=2.4)
    space(67)
    world(-.21,-33 if alternate else 37,15,17.68,rings=True)
    front=V((sin(D(yaw)),-cos(D(yaw)),0))
    p=points(h)
    head=V(p[(p@np.array(front)).argmax()])
    shot=(head-joint(h,'ship')).normalized()
    beam_glow(head,head+shot*2.21,.069,'#ffb541',7.14)
    detail(glint(head,.293,shine('#ffd068',9.31),angle=-9))
    exhaust(h,3,.146,3.24)
    # Sun just breaking over the far edge of the planet.
    p=screen(-.27 if alternate else .27,.023,12.39)
    detail(bead(p,.314,shine('#ffdc88',7.17)))
    detail(glint(p,.903,shine('#ffcb54',6.52),angle=17))
    debris(.46,.51,7,.23,29,8)
    star_light(joint(h,'ship'),4.83)
    return bodies(h)


def scout(n):
    """The first scout spins through a crack between two plateaus of ice."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',8,-31,53,-19,47),('attack',22,22,44,17,41),
        ('summon',47,31,39,-14,41)][n]
    h=hero_at('vigilette',clip,t,yaw,scale=1.12)
    portrait(h,'dart',roll,rise,lens,width=1.12,height=1.35)
    space(95)
    world(-.46,22,8,18)
    shale=patina('Ice fissure','#344a61','#d2e1f2',2.47,.48,.28,(1,1,4),.043)
    for s in [-1,1]:
        for i in range(6):
            pos=screen((.68+i*.041)*s,-.66+i*.23,5.36+i*.519)
            slab(pos,.59,.82+i*.071,33+i+s,shale)
        debris(.39*s,.12*s,5.65,.228,33+s)
    p=joint(h,'hoop')
    q=joint(h,'dart')
    bow=shine('#9fcbff',3.56)
    for s in [-1,1]:
        tip=edge_point(h,'hoop',(s,-.41,0))
        stroke(tip,tip+V((.24*s,.71,.031)),tip+V((-.39*s,1.11,.036)),.014,bow)
    rear=edge_point(h,'dart',(-sin(D(yaw)),cos(D(yaw)),0))
    engines(h,[rear],.197,2.17)
    star_light(q,3.54,reach=-1)
    return bodies(h)


def cargo(n):
    """Bombarque is about to release three pocket suns into the dead collector below."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',28,-29,-27,-24,43),('attack',25,33,-19,19,46),
        ('idle',8,21,-31,-24,42),('attack',6,30,36,26,43),
        ('idle',17,-29,46,-22,48),('attack',22,12,53,29,41)][n]
    h=hero_at('bombarque',clip,t,yaw,scale=1)
    portrait(h,'sun1',roll,rise,lens,width=1.126,height=1.31,y=.089)
    a,b,c,d=space(92)
    world(-.076,26,13,17.8)
    p=screen(.12,-.59,6.86)
    for j in range(4):hoop(p,.54+j*.47,.117,c if j%2 else b,(34,0,0))
    for j in range(17):
        x,y=cos(tau*j/17),sin(tau*j/17)
        beam(p+V((.49*x,.49*y,.31*y)),p+V((1.93*x,1.93*y,1.27*y)),(.048,.073),b)
    for i in range(3):
        q=joint(h,'sun'+str(i))
        flood(q+V((0,0,.61)),.209,'#ff8e22')
        burst(q,(.064,0,-1.5),shine('#ffb449',6.21),.11,.36,7,39+i)
    exhaust(h,4,.118,2.13)
    star_light(joint(h,'ship'),3.96)
    return bodies(h)


def freight(at,materials,width):
    """Tanker hauling three insulated drums. Dim marker lights show which way it is going."""
    a,b,c,d=materials
    p=V(at)
    cargo=set(bpy.data.objects)
    block(p,(.39,3.27,.33),a,.06)
    for i in range(3):
        y=-1.05+.97*i
        disk(p+V((0,y,.08)),.379,.91,b,(90,0,0),n=9)
        for s in [-1,1]:
            hoop(p+V((0,y+s*.32,.08)),.376,.033,c,(90,0,0))
    block(p+V((0,-1.65,0)),(.54,.5,.72),a,.07)
    block(p+V((0,-1.91,.154)),(.32,.025,.056),d,.003)
    for s in [-1,1]:
        disk(p+V((s*.28,1.48,0)),.22,.63,c,(90,0,0))
        disk(p+V((s*.28,1.8,0)),.12,.033,d,(90,0,0))
    group(set(bpy.data.objects)-cargo,p,(-4,13,58),'Convoy vessel').scale=(width,)*3


def convoy(n):
    """The tall white sails behind the convoy. A shot across the bow."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',8,-26,9,-24,41),('summon',26,-41,31,24,44),
        ('attack',27,-25,21,18,33),('summon',29,29,13,-17,43),
        ('summon',29,-37,4,16,44),('attack',12,39,12,-5,39),
        ('summon',29,37,31,-24,41),('attack',9,39,11,-38,44)][n]
    h=hero_at('corvantis',clip,t,yaw,scale=1)
    portrait(h,'gun',roll,rise,lens,width=1.103,height=1.36,y=.077)
    m=space(24)
    world(-.423,-28,9.23,18.74)
    for i in range(4):
        freight(screen(.372-i*.284,-.478+i*.036,7.64+i*1.67),m,.67)
    exhaust(h,3,.107,1.6)
    q=joint(h,'gun')
    ports=[joint(h,'fx_beam'+str(i)) for i in range(2)]
    d=((ports[0]+ports[1])*.5-q).normalized()
    for p in ports:
        beam_glow(p,p+d*1.17,.023,'#72b8ff',4.1)
        detail(glint(p,.158,shine('#d6f9ff',11.9)))
    flood(sum(ports,V((0,0,0)))*.5+d*.19,.18,'#79aeff')
    star_light(joint(h,'ship'),3.85,reach=-1)
    return bodies(h)


def array(at,k,m,spin):
    """Repeat eight dark solar collectors along the satellite's spine."""
    root=set(bpy.data.objects)
    a,b,c,d=m
    p=V(at)
    beam(p+V((0,-2,0)),p+V((0,2,0)),(.113,.113),a)
    for i in range(4):
        for s in [-1,1]:
            q=p+V((s*.731,(i-1.5)*.967,0))
            block(q,(1.32,.91,.054),b,.02)
            for j in range(3):
                block(q+V((.412*(j-1),0,.001)),(.393,.84,.062),a,.014)
    group(set(bpy.data.objects)-root,p,spin,'Solar wing').scale=(k,)*3


def interceptor(n):
    """The inner sickle slices through the wire connecting two halves of a solar array."""
    clip,t,yaw,rise,roll,lens=[
        ('idle',63,36,56,4,39),('attack',29,78,9,13,41),
        ('attack',14,-38,59,32,45)][n]
    h=hero_at('velocyne',clip,t,yaw)
    portrait(h,'ship',roll,rise,lens,width=1.12,height=1.38,y=.041)
    m=space(136)
    exhaust(h,2,.136,2.36)
    # Let the ends recoil away from the edge of the blade.
    p=joint(h,'fx_edge.L')
    a=screen(.412,-.64,5.42)
    b=screen(-.497,.678,6.15)
    array(a,.72,m,(-13,-56,29))
    array(b,.88,m,(37,25,79))
    for i,(q,k) in enumerate([(a,-1),(b,1)]):
        trail=path_curve(q,(p+q)*.5+V((.62*k,-.14,.19*k)),p+V((.093*k,.015,.174*k)))
        tube(trail,.023,m[2],8)
        detail(tube(trail[-4:]+[p+V((.04*k,.04,.163*k))],.018,shine('#ff8138',3.2),6))
    burst(p,(.23,.12,0),shine('#ffbc3b',6.31),.036,.41,15,67)
    detail(glint(p,.161,shine('#f9c151',7.9),angle=37))
    flood(p,.24,'#ff9739')
    star_light(joint(h,'ship'),3.77,reach=-1)
    return bodies(h)


def mooring(at,k,m):
    """A glimmering red light on the nearest mast of the Dawn Yard."""
    a,b,c,d=m
    p=V(at)
    base=set(bpy.data.objects)
    for s in [-1,1]:
        q=p+V((s*.29,0,0))
        beam(q,q+V((0,0,-7)),(.127,.127),b,.02)
        for i in range(9):
            z=-i*.771
            beam(p+V((s*.29,0,z)),p+V((-s*.29,0,z-.771)),(.067,.069),a)
    block(p,(.86,.49,.51),a,.073)
    for i in range(3):
        block(p+V((0,-.249,.12-i*.13)),(.57,.036,.046),d)
    disk(p+V((0,0,.76)),.042,1.28,c)
    bead(p+V((0,0,1.41)),.076,d)
    group(set(bpy.data.objects)-base,p,(0,0,18),'Skydock').scale=(k,)*3


def flight_deck(n):
    """One of two lights has reached the bow. The deck crew keep counting."""
    t,yaw,rise,roll,lens=[
        (15,26,21,17,46),(17,-23,22,-31,41),(18,11,19,-8,53),
        (13,26,25,16,49),(14,-37,29,-3,44),(13,35,28,14,41)][n]
    h=hero_at('hangarde','attack',t,yaw)
    for o in h['fx']:
        o.hide_render=False
        detail(o)
    # The two actual fighter craft are part of the game's effect mesh. Frame their
    # launch with the hull, keeping the rest of the battle effects out of the fit.
    m=alloy()
    marks=[]
    for name in ['fx_fa','fx_fb']:
        p=joint(h,name)
        q=block(p,(1.012,1.121,.254),m[0])
        q.hide_render=True
        marks.append(q)
    refresh()
    framing([h,{'body':marks}],1.126,1.363,rise,roll,lens,y=.048,look=joint(h,'ta'),stop=2.2)
    space(80)
    world(-.311,23,12.65,20.67)
    for s in [-1,1]:
        for i in range(3):
            mooring(screen(s*(.48-.08*i),-.283+.118*i,7.73+2.33*i),1.033-.21*i,m)
    for name in ['fx_fa','fx_fb']:
        p=joint(h,name)
        d=(p-joint(h,name,1)).normalized()
        feather_paths([p+d*.25,p+d*.87,p+d*1.6],.041,shine('#93dfff',4.71))
    star_light(joint(h,'ship'),4.37)
    return bodies(h)+h['fx']


def homeward(n):
    """Forty years out, a lonely probe holds its one treasure between its claws."""
    clip,t,yaw,rise,roll,lens=[
        ('idle',17,-32,7,17,41),('summon',55,33,15,-19,39),
        ('attack',18,-23,19,-29,44),('summon',51,11,-10,-19,43),
        ('idle',66,-2,12,21,40),('summon',54,-9,-9,19,46)][n]
    h=hero_at('sondelle',clip,t,yaw)
    portrait(h,'star',roll,rise,lens,width=1.111,height=1.334,y=.016)
    space(102)
    world(-.42,-23,4.11,20.33)
    ice=patina('Comet ice','#293954','#8dabbf',3.72,.43,.28,(1,1,3.2),.078)
    # An icy comet feeding a faint, long tail. Its trail points back towards home.
    q=screen(.35,-.476,5.72)
    for i in range(5):
        s=V((.12*i,-.16*i,-.362+i*.085))
        slab(q+s,.42-.062*i,.61+.077*i,372+i,ice)
        stroke(q+s,q+V((-.19,2.5,1.04)),screen(-.19+i*.11,.89,8.5),.072,
               shine('#84c3ea',1.46,.36))
    debris(.25,-.57,6.5,.255,30)
    p=joint(h,'star')
    flood(p,.309,'#ff9e31',.16)
    detail(glint(p,.137,shine('#ffc654',4.33),angle=-13))
    star_light(joint(h,'body'),2.17)
    return bodies(h)


def shell(radius,base,impact,rot):
    """A spherical screen of hexagonal cells glowing where the bolt touches the dome."""
    q=V(base)
    normal=V(impact).normalized()
    p=q+rot@normal*radius
    g=shine('#348cff',2.4,.123)
    dome=detail(lathe('Blue shield',q,[(radius*sin(pi*i/112),-radius*cos(pi*i/112)) for i in range(113)],g,128))
    dome.visible_shadow=False
    cam=bpy.context.scene.camera
    to_eye=cam.location-q
    sine=radius/to_eye.length
    ring=detail(hoop(q+to_eye*sine*sine,radius*sqrt(1-sine*sine),.022,shine('#81d8ff',5.83),n=128))
    ring.rotation_euler=to_eye.to_track_quat('Z','Y').to_euler()
    ring.visible_shadow=False
    axes=normal.to_track_quat('Z','Y').to_matrix()
    edge=shine('#90e0ff',4.2,.78)
    for ring in range(3):
        w=.13+.109*ring
        pts=[q+rot@axes@V((sin(w)*cos(t),sin(w)*sin(t),cos(w)))*(radius+.014)
             for t in np.linspace(0,tau,72)]
        detail(tube(pts,[.016-.004*ring]*len(pts),edge,6)).visible_shadow=False
    letter=shine('#41beff',3.54,.64)
    faint=shine('#4593ff',2.6,.44)
    span=.169
    for i in range(-4,5):
        for j in range(-4,5):
            u,v=1.5*span*i,sqrt(3)*span*(j+.5*(i%2))
            if u*u+v*v>1.09:continue
            pts=[]
            for n in range(7):
                a,b=u+span*cos(tau*n/6),v+span*sin(tau*n/6)
                d=axes@V((a,b,1)).normalized()
                pts.append(q+rot@d*(radius+.012))
            detail(tube(pts,.008 if i*i+j*j<6 else .005,letter if i*i+j*j<6 else faint,6)).visible_shadow=False
    return p


def aegis(n):
    """Shields Up. A single continuous shell protects the interceptor."""
    yaw,rise,roll,lens,sign=[
        (-49,16,-13,51,1),(36,10,12,44,-1),(-38,32,19,47,1),
        (-44,12,-15,46,1),(-52,24,-4,43,1)][n]
    h=hero_at('velocyne','attack',9,-yaw,scale=.84,tilt=(24,-16*sign))
    cam=framing([h],.799,.742,rise,roll,lens,y=-.091,look=joint(h,'ship'),stop=4.1)
    space(52)
    world(-.663,-33,5.74,19)
    depth=(joint(h,'ship')-cam.location).length
    q=screen(0,-.087,depth)
    rot=cam.matrix_world.to_3x3()
    radius=depth*36/lens*.486
    hit=shell(radius,q,(.414*sign,.82,.413),rot)
    aim=V((.731*sign,.93,.12))
    beam_glow(hit,hit+rot@aim*4.74,.112,'#ff741a',7.85)
    burst(hit,rot@aim,shine('#ffb755',7.08),.072,.492,18,229)
    detail(glint(hit,.443,shine('#fff4b3',8.45),angle=23))
    rand=Random(41)
    for i in range(6):
        start=hit+rot@V((rand.uniform(-.11,.11),.01,0))
        bend=rot@V((rand.uniform(-.47,.47),.318,.11))
        stroke(start,hit+rot@aim*.63+bend,hit+rot@aim*1.35,.036,shine('#ff7217',4.42))
    flood(hit,.963,'#ff9038')
    exhaust(h,2,.084,.79)
    star_light(joint(h,'ship'),3.86,reach=-sign)
    return bodies(h)


def wayfinding(n):
    """Nebula Roads: a scout crosses the braided light of the orbital highway."""
    yaw,roll,rise,lens,x=[
        (153,-22,34,43,.103),(-147,19,36,47,-.088),
        (28,23,51,39,-.031)][n]
    h=hero_at('vigilette','attack',8,yaw,tilt=(0,12))
    cam=framing([h],.744,.647,rise,roll,lens,x=x,y=-.107,look=joint(h,'dart'),stop=6.3)
    space(196)
    world(-.31,47,7.51,19)
    debris(.446,.49,9,.362,36)
    debris(-.47,.07,7.46,.256,72)
    depth=(joint(h,'dart')-cam.location).length
    def track(t,offset):
        # A broad physical road pitched away from the camera toward its parent star.
        u=.192*sin(2.32*pi*(t-.13))
        v=-.918+1.482*t
        d=depth*(.94+1.02*t+1.87*t*t)
        return screen(u+offset*(.009+.482*(1-t)**1.88),v,d)
    blue=shine('#178ce1',1.64,.766)
    white=shine('#aeffff',6.11)
    ice=shine('#61caff',4.73,.77)
    yellow=shine('#ffca4e',5.89)
    for o,width,m in [(0,1,blue),(-.07,.73,shine('#47b7f8',1.46,.46))]:
        pts=[track(t,o+offset*width) for t in np.linspace(0,1,134) for offset in [-1,1]]
        faces=[(i,i+1,i+3,i+2) for i in range(0,len(pts)-2,2)]
        detail(mesh(pts,faces,m,False,'Lane of light')).visible_shadow=False
    for s in [-1,1]:
        for offset,width,m in [(1,.029,yellow),(.92,.021,white),(.64,.014,ice),(.61,.006,white),(.18,.024,ice)]:
            pts=[track(t,s*offset) for t in np.linspace(0,1,134)]
            detail(tube(pts,width,m,6)).visible_shadow=False
    for i in range(22):
        t=1-.939**i
        detail(tube([track(t,0),track(t+.026*(1-t),0)],.049*(1-t)**.51,white,6)).visible_shadow=False
    p=track(1,0)
    detail(bead(p,.802,shine('#fff0a3',12.77))).visible_shadow=False
    for j in range(3):detail(glint(p,(3.23,2.81,2.27)[j],yellow if j else white,angle=j*31-5))
    burst(p,(0,0,0),yellow,.63,2.41,38,42)
    exhaust(h,1,.106,1.31)
    flood(joint(h,'ship')+V((0,0,-.47)),.523,'#328bff')
    star_light(joint(h,'ship'),3.34)
    return bodies(h)


scenes={
    'dawnkeel':dawn, 'vigilette':scout, 'bombarque':cargo,
    'corvantis':convoy, 'velocyne':interceptor, 'hangarde':flight_deck,
    'sondelle':homeward, 'sign_starship':aegis, 'field_starship':wayfinding,
}
