"""The midnight theatre. One actual rig for each prop and a built stage under every shot."""
from .studio import *
from .wilds_stage import actor


def swag(base,k,side,velvet,tie,r):
    # A fly line runs through the eyelets. The whole drape leans toward the counterweight.
    base=V(base)
    verts=[]
    nx,ny=43,26
    for j in range(ny):
        t=j/(ny-1)
        gather=sin(t*pi)**1.52
        for i in range(nx):
            u=i/(nx-1)
            amp=.073*cos(tau*5*u+t*2.1)+.018*sin(tau*8*u+.5)
            a=side*(.821*u*(1-.54*gather)-.119*gather-.21*t**3)
            b=amp*(1-.367*gather)+.21*u
            z=1.91*t+(.016+.208*t*t)*sin(u*pi/2)+.016*sin(u*21)
            verts.append(base+k*V((a,b,z)))
    faces=[]
    for j in range(ny-1):
        for i in range(nx-1):
            x=j*nx+i
            faces.append((x,x+1,x+1+nx,x+nx))
    mesh(verts,faces,velvet,True,'Bunched velvet')
    tube(verts[:nx],.009*k,tie,5)
    # Where the curtain is gathered, a tassel hanging on gold braid.
    tip=base+k*V((side*.067,-.083,.65))
    near=base+k*V((side*.017,-.112,.78))
    tube(path_curve(near,near+V((.173,-.216,.08))*k,tip),k*.009,tie,8)
    lathe('Silk tassel',tip,[(.068*k,-.117*k),(.021*k,0),(.042*k,.027*k),(.002*k,.047*k)],tie,n=11)


def scene(k,sector):
    r=Random(218+sector)
    velour=patina('Bordeaux velvet','#230d28','#6c1642',6,.73,.08,(6,4,.5),.018)
    cord=metal('#a77447')
    oak=patina('Stage varnish','#130d23','#68554b',5,.32,.14,(4.36,.82,1.75),.029)
    slate=patina('Scenery flat','#1a1935','#3b4162',4,.48,.14)
    iron=metal('#3a2d42')
    light=shine('#edca9a',3.64)
    far_sky('#382849','#120f32',(.47,'#63789e'),.91,depth=k*18)
    for i in range(23):
        block(V((.183*(i-11),.36,-.03))*k,(.181*k,5.4*k,.058*k),oak,.002*k)
        for j in [-1,1]:
            p=V((.183*(i-11),.72*j,0))*k
            disk(p,.0093*k,.004*k,iron,n=7)
    block((0,3*k,1.3*k),(5*k,.18*k,3.1*k),slate)
    for row in range(2):
        for side in [-1,1]:
            at=V((side*(.546+.33*row),1.72-row*.94,0))*k
            swag(at,k*1.3,side,velour,cord,r)
            column=V((side*(.842+row*.362),.52+row*.58,0))*k
            lathe('Balcony pillar',column,[(.12*k,0),(.11*k,.183*k),(.06*k,.221*k),(.076*k,.33*k),(.062*k,1.55*k),(.12*k,1.71*k),(.128*k,1.78*k)],iron,n=12)
        for j in range(2):
            pts=[V((.84*cos(a),1.53-.04*j,.61+.91*sin(a)))*k for a in np.linspace(0,pi,42)]
            tube(pts,.019*k,cord,7)
            for q in pts[::3]:bead(q-V((0,.039*k,0)),(.017*k,)*3,light,n=8)
    rafter=V((0,.37,1.871))*k
    for i in range(3):
        shaft=V((0,i*.58,0))*k
        beam(rafter+shaft+V((-1.74*k,0,0)),rafter+shaft+V((1.74*k,0,0)),(.084*k,.064*k),iron)
        for j in [-1,1]:
            d=V((j*.663,.187+i*.53,1.741))*k
            disk(d,.115*k,.21*k,iron,(0,31*j,0),n=12)
            disk(d+V((-j*.062,0,-.091))*k,.098*k,.012*k,light,(0,31*j,0),n=12)
            if i==0:
                rays(d,[(V((-.082,.07,.002))*k,V((.19,-.072,.002))*k)],shine('#b6b0f4',.89,.14))
                detail(lamp('SPOT',d,'#ffddcc',5.46*k*k,to=V((0,0,.401))*k,size=.13*k,angle=34,blend=.55))
    for j in range(9):
        x=(j-4)*.179
        p=V((x,-.713,.041))*k
        block(p,(.137*k,.132*k,.093*k),iron,.016*k)
        bead(p+V((0,0,.033))*k,(.054*k,.044*k,.031*k),light,n=10)
    shower((0,.61*k,.661*k),(.97*k,.56*k,.99*k),shine('#eeccae',2.27),63,53,.22)
    return velour,oak,iron,cord


def glow(q,k):
    detail(lamp('POINT',q,'#da45ff',.22*k*k,size=.146*k))
    return shine('#cf36f8',3.32)


def buttons(at,k,m):
    mat=metal('#96764a')
    detail(disk(at,.071*k,.019*k,mat,n=24))
    detail(hoop(at+V((0,0,.011*k)),.058*k,.004*k,m))
    for s in (-1,1):
        for t in (-1,1):
            detail(disk(at+V((.015*s,.012*t,.011))*k,.006*k,.003*k,m,n=8))


def keys_of_the_house(p,k,mat,r):
    for j in range(7):
        p0=p+V((r.uniform(-.24,.4),r.uniform(-.09,.24),.011*j))*k
        d=V((cos(1.32*j),sin(1.32*j),0))
        v=d.cross(V((0,0,1)))
        detail(hoop(p0,.042*k,.009*k,mat))
        detail(tube([p0+d*k*.042,p0+d*k*.191],.008*k,mat,6))
        for t in (.161,.182):
            q=p0+d*k*t
            detail(tube([q,q+v*k*.031],.008*k,mat,5))


def show_time(key,k,take,h,iron,cord,wood):
    r=Random(884)
    if key=='matronyx':
        p=joint(h,'body',.53)
        glow(p+V((0,-.21,0)),k)
        keys_of_the_house(V((0,-.237,.031))*k,k,metal('#d7a258'),r)
        for side in (-1,1):
            start=V((side*.41,-.26,.031))*k
            stroke(start,start+V((0,0,.122))*k,p,.006*k,shine('#982db1',2.87))
    elif key=='gantodile':
        chin=joint(h,'jawL',.61)
        glow(chin+V((0,-.03,.111*k)),k)
        # Every fingertip lands at once. The stageboards kick up in the shape of the paw.
        for d in ('pawfL','pawfR','pawhL','pawhR'):
            p=joint(h,d,.583)
            q=V((p.x,p.y,.014))
            for j in range(7):
                tip=q+k*V((r.uniform(-.116,.094),r.uniform(-.27,.051),r.uniform(.038,.156)))
                beam(q,tip,(.024*k,.007*k),wood)
            burst(q,(0,0,.51),shine('#ffc97b',2.81),.04*k,.14*k,6)
    elif key=='springald':
        edge=joint(h,'lid',.74)
        p=joint(h,'box',.64)
        glow(edge,k*.561)
        for j in range(9):
            f=V((r.uniform(-.546,.546),r.uniform(.15,.68),r.uniform(.073,.82)))*k
            block(f,(.061*k,.019*k,.013*k),wood,.002*k,rot=(j*34,j*61,j*67))
        for j in range(3):stroke(p,p+V((.63,.33,.37))*k,edge+V((0,0,.073*j*k)),.005*k,shine('#d37aef',2.73))
    elif key=='umbrelace':
        mirror=V((0,1.071,.68))*k
        screen=solid('#cfc8b9',.93)
        block(mirror,(1.81*k,.037*k,1.36*k),screen)
        detail(lamp('POINT',(-.65*k,-1.07*k,.29*k),'#ff994d',1.41*k*k,size=.041*k))
        detail(lamp('POINT',(.43*k,.571*k,.42*k),'#aa35f5',.19*k*k,size=.217*k))
        lathe('Magic lantern',V((.47,-.071,.082))*k,[(.071*k,0),(.112*k,.117*k),(.062*k,.166*k)],cord,n=16)
        detail(bead(V((.47,-.071,.34))*k,(.068*k,.068*k,.111*k),shine('#ffc552',3.71)))
    elif key=='kernelith':
        p=joint(h,'dome',.19)
        glow(p,k)
        walnut=patina('Walnut','#5f2c32','#c07a4e',7,.75,.013,(1.41,1,4),.038)
        for j in range(4):
            a=V((r.uniform(-.34,.31),r.uniform(-.29,-.13),.067))*k
            detail(bead(a,(.071*k,.061*k,.063*k),walnut))
            detail(hoop(a,.065*k,.004*k,cord,(34,81,j*33)))
        for j in range(13):
            q=V((r.uniform(-.33,.3),r.uniform(-.27,-.087),.03))*k
            detail(slab(q,.021*k,.041*k,j,walnut))
    elif key=='maestrigon':
        p=joint(h,'fig1',.272)
        glow(p+V((0,-.083,.01)),k*.711)
        for j in range(3):
            q=joint(h,'fig'+str(j))
            detail(lamp('SPOT',q+V((0,-.141*k,.243*k)),'#ef6aff',.21*k*k,to=q,size=.044*k,angle=34))
    elif key=='filandrel':
        needle=farthest(h,'needle')
        p=joint(h,'spool')
        glow(p,k*.61)
        for j in range(4):
            t=j/4
            q=V((-.463+t*.85,.261*t-.23,.021))*k
            buttons(q,k,iron)
        fabric=solid('#9d2751',.81)
        detail(block((0,-k*.13,-.011),(k*1.33,k*.56,k*.038),fabric,.011))
        for j in range(6):
            q=V((-.314+.14*j,-.14,.021))*k
            stroke(q,q+V((.042,.031,.048))*k,q+V((.068,.018,0))*k,.009*k,shine('#b040fc',2.44))
        stroke(needle,p+V((.67,-.11,-.098))*k,joint(h,'n2'),k*.009,shine('#ae2361',2.23))


takes={
'matronyx':[('attack',18,-19,6,7),('summon',59,29,-7,13),('attack',31,-11,8,-14),('attack',19,16,-4,10),('summon',66,-18,6,-8),('summon',53,11,11,9)],
'gantodile':[('attack',21,27,9,-17),('attack',18,-29,18,12),('summon',43,37,4,13),('attack',21,-7,-4,-12),('attack',14,51,16,13),('attack',18,-52,21,-14)],
'springald':[('attack',24,-23,4,9),('summon',51,9,-4,-14),('attack',17,27,9,23),('attack',22,26,0,-9),('summon',48,32,3,14),('attack',16,-36,11,-17)],
'umbrelace':[('attack',27,17,-13,-7),('summon',48,39,3,-16),('idle',17,-13,6,12)],
'kernelith':[('attack',25,26,-7,11),('summon',38,-21,6,-16),('attack',17,7,-9,-12)],
'maestrigon':[('attack',29,-19,-11,7),('summon',51,13,11,-9),('idle',36,-7,7,-3),('summon',54,28,-4,-8),('attack',24,-11,8,12),('attack',39,17,11,-12)],
'filandrel':[('attack',31,37,12,16),('summon',43,-27,17,-9),('idle',41,22,11,6)]}


def house(key,i):
    n=list(takes).index(key)
    config=takes[key][i]
    clip,t,yaw,rise,roll=config
    k=[2.441,2.16,2.874,2.14,3.03,3.961,1.783][n]
    h=actor(key,clip,t,yaw,(0,0,.079 if n not in (3,6) else .156))
    aim=['body','jawU','torso','head','dome','fig1','needle'][n]
    p=joint(h,aim,.41)
    cam=framing([h],1.113,1.464 if i<3 else 1.71,rise,roll,43 if i<3 else 52,y=.022 if i<3 else .119,look=p,stop=3.11)
    velour,wood,iron,cord=scene(k,n)
    show_time(key,k,i,h,iron,cord,wood)
    body_light(p,k,'#b740fd',key='#ffd6a7',ev=-1.287)
    return bodies(h)


scenes={key:(lambda i,k=key:house(k,i)) for key in takes}


def marionettes(i):
    # The same team. The Leading Man means his own keeper no harm.
    master=actor('maestrigon','idle',27,[11,25,-11][i],(0,2.12,.58),.67)
    boxer=actor('hardknock','attack',23,61,(-.449,-.031,.02),.557)
    keeper=actor('holdfast','defend',29,-48,(.437,0,.072),.571)
    turn(keeper,'hips',y=14)
    turn(keeper,'head',x=-17,y=11)
    glove=max((farthest(boxer,'hand.'+s) for s in ('R','L')),key=lambda p:p.x)
    face=joint(keeper,'head',.27)
    move(keeper,glove-face+V((.17,.051,.032)))
    p=joint(master,'fig1')
    framing([master,boxer,keeper],1.084,1.369,[7,19,1][i],[7,-9,12][i],48,look=glove,stop=6.24)
    velour,wood,steel,cord=scene(2.68,14)
    light=shine('#df69ff',2.89)
    for n,limb in enumerate(('R','L')):
        wrist=joint(master,'hand.'+limb,.61)
        for q,player in enumerate((boxer,keeper)):
            b=wrist+V((-.074+.14*q,-.032,.01))
            for link in ('hand.'+limb,'upper.'+limb):
                target=joint(player,link,.55)
                detail(tube([b,target],.008,light,5))
    burst(glove,(.49,0,.09),shine('#ffcc71',3.72),.071,.266,17)
    detail(lamp('POINT',glove+V((0,-.14,.023)),'#ffb656',.123,size=.11))
    glow(p,.87)
    body_light((0,.36,1.27),2.41,'#fe4bee',ev=-1.44)
    return bodies(master,boxer,keeper)


def theatre(i):
    stage=2.83
    m=actor('maestrigon','summon',53,[-22,6,21][i],(.06,1.535,.04),.49)
    q=joint(m,'fig1',.21)
    camera([(-1.81,-5.34,1.87),(.64,-5.56,.43),(1.46,-5.39,1.97)][i],(0,.76,1.34),lens=33,roll=[11,-9,-3][i])
    velour,wood,steel,cord=scene(stage,19)
    # A tiny theatre within the stage and a lot of violently cut strings hanging above the seats.
    for s in (-1,1):
        swag((1.33*s,-.562,-.05),2.66,s,solid('#76283e'),cord,Random(3))
        for j in range(3):
            knob=V((s*(.631+.27*j),-.423,.081))
            p=knob+V((-.22*s,.05,1.82))
            detail(tube([p+V((.02,.082,1.81)),p],.008,shine('#de5aff',2.31),6))
            detail(tube([knob,knob+V((.172,-.061,.13))],.009,shine('#dc80ff',2.11),6))
    position=V((0,.176,.017))
    detail(hoop(position,1.161,.041,shine('#ea6cff',1.94)))
    glow(q,1.3)
    p=V((-.38,-.91,.01))
    keys_of_the_house(p,.98,metal('#bf8651'),Random(6))
    body_light((0,.29,1.37),2.31,'#ff3ff4',ev=-1.12)
    return bodies(m)


scenes.update({'sign_puppet':marionettes,'field_puppet':theatre})
