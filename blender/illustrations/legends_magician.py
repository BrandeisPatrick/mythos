"""Ink on the page. A nocturnal library on the verge of escaping itself."""
from .studio import *


def boards():
    return patina('Rosewood','#1e1327','#78523c',3,.53,.102,(.364,6.183,5.169),.031)


def vellum():
    return patina('Watermarked vellum','#baa690','#fff4dc',4,.71,.049,(.7,3,1),.013)


def atlas(q,s,leather,paper,tilt=(0,0,0),accent=False):
    prev=set(bpy.data.objects)
    q=V(q)
    block(q,(.743*s,.261*s,1.092*s),paper,.014*s)
    for k in (-1,1):block(q+V((0,k*.139,0))*s,(.783*s,.027*s,1.136*s),leather,.009*s)
    block(q+V((-.37,0,0))*s,(.11*s,.303*s,1.136*s),leather,.031*s)
    ring=metal('#b37a28')
    for j in (-1,1):
        block(q+V((-.437,0,.381*j))*s,(.021*s,.282*s,.038*s),ring,.007*s)
    pieces=set(bpy.data.objects)-prev
    if accent:
        for o in pieces:detail(o)
    group(pieces,q,tilt,'Volume')


def study(s,window=True):
    wood=boards()
    paper=vellum()
    leather=[solid(k) for k in ('#342744','#333247','#44262d','#45473e')]
    dark=solid('#100f24')
    rng=Random(29)
    for x in range(-2,3):
        if window and x==0:continue
        center=V((x*1.13,1.743,1.074))*s
        block(center,(1.13*s,.133*s,4.571*s),dark)
        for row in range(6):
            q=center+V((0,-.251,-1.74+row*.516))*s
            block(q,(1.119*s,.463*s,.046*s),wood,.014*s)
            for j in range(7):
                h=rng.uniform(.319,.451)*s
                pos=q+V(((j-3)*.151*s,-.088*s,h*.557))
                block(pos,(.131*s,.281*s,h),rng.choice(leather),.016*s,rot=(0,rng.uniform(-5,5),0))
                for d in (-1,1):
                    block(pos+V((0,-.141*s,.369*h*d)),(.119*s,.013*s,.017*s),wood)
        block(center+V((.556,-.211,.04))*s,(.056*s,.39*s,4.17*s),wood,.012*s)
    far_sky('#35415c','#0e1834',(.5,'#bfdefc'),3.21)
    if window:
        for j in range(-2,3):
            block((j*.224*s,1.832*s,1.021*s),(.024*s,.072*s,4.31*s),wood)
        for j in range(-2,5):
            block((0,1.832*s,j*.454*s),(1.306*s,.082*s,.018*s),wood)
        for k in range(7):
            z=rng.uniform(.173,.498)*s
            v=V(((k-3)*.481*s,3.041*s,z))
            block(v,(.56*s,.48*s,2.016*s),wood)
            lathe('Roof',v+V((0,0,s)),[(.461*s,0),(.031*s,.53*s)],wood,4,smooth=False)
    return wood,paper


def desk(s,wood):
    for j in range(-4,7):
        block((0,.297*j*s,-.09*s),(6.3*s,.291*s,.176*s),wood,.008*s)


def candle(q,s):
    wax=solid('#bf9f87')
    q=V(q)
    detail(disk(q+V((0,0,.321*s)),.083*s,.64*s,wax,n=13))
    holder=metal('#b3904f')
    detail(lathe('Saucer',q,[(0,0),(.23*s,.011*s),(.25*s,.067*s),(.14*s,.149*s)],holder))
    wick=q+V((0,0,.656*s))
    detail(tube([wick,wick+V((.013,0,.11))*s,wick+V((-.028,0,.243))*s],
        [.027*s,.048*s,.001],shine('#ffca6b',4.3),9))
    detail(lamp('POINT',wick+V((0,0,.123*s)),'#ff8f34',.363*s*s,size=.126*s))


def stray_leaf(p,s,bend,mat,rotation=0):
    start=V(p)
    path=path_curve(start,start+V((.446,.083,bend))*s,start+V((1,.143,.06))*s,16)
    cross=V((0,cos(D(rotation)),sin(D(rotation))))*.364*s
    verts=[v+cross*k for v in path for k in (-1,1)]
    mesh(verts,[(j,j+1,j+3,j+2) for j in range(0,len(verts)-2,2)],mat,True,'Leaf')


def last_drop(i):
    clip,t,yaw,rise,roll,lens=[('idle',26,62,14,11,39),('attack',19,-48,31,-13,38),
        ('summon',54,-67,12,-7,46),('summon',47,54,16,23,37),('idle',53,-59,7,-14,39),
        ('attack',23,68,24,6,45)][i]
    h=hero_at('blottle',clip,t,yaw,angles=[('w3',-6,0,9),('w6',-11,3,0),('nib',5,0,6)])
    p=joint(h,'nib')
    framing([h],1.121,1.293,rise,roll,lens,y=.046,look=p,stop=2.081)
    wood,paper=study(3.471)
    desk(3.81,wood)
    # The unfinished flourish leaves the torn page and continues over the desk.
    block((0,-.233,-.006),(4.961,3.873,.041),paper,.009,rot=(0,0,-17))
    purple=solid('#351350',.217,.47)
    tip=farthest(h,'nib')
    q=V((tip.x,tip.y,.035))
    for j in range(2 if i<3 else 1):
        a=q+V((.73*(j+1),.14*j,0))
        stroke(a,a+V((.38,-2.47,.01)),q,.041+.014*j,purple)
    for j in range(5):
        v=(j+1)/6
        detail(bead(q.lerp(tip,v),(.031,.036,.071),purple,n=9))
    for n in range(3):
        atlas((2.471 if i>=3 else 1.619,2.831,.293+n*.491),1.69,wood,paper,(90,0,n*11))
    candle(V((-2.141,1.76,.028)),2.671)
    body_light((0,0,1.841),4.573,'#ab67ff',key='#ffeabe',ev=-1.486)
    return bodies(h)


def fine_overdue(i):
    t,yaw,rise,roll,lens=[(22,26,9,-13,37),(19,-31,4,13,39),(25,-21,-8,18,43),(21,-26,13,17,41),(17,32,-2,19,37),(20,18,6,-16,44)][i]
    h=hero_at('quartowl','attack',t,yaw,(0,0,.284),angles=[('head',6,11,-yaw*.54),
        ('wing.L',-6,-12,-7),('wing.R',9,3,9),('foot.L',-11,0,-12)])
    if i>=3:
        turn(h,'wing.L',x=15,y=-31,z=11)
        turn(h,'wing.R',x=-9,y=29,z=-11)
        turn(h,'head',x=7,z=5)
    p=joint(h,'head')
    framing([h],1.096,1.272,rise,roll,lens,y=.084,look=p,stop=1.391)
    wood,paper=study(1.864)
    desk(1.86,wood)
    # An aged stack of overdue slips, a single seal, and a teller's loose weights.
    for j in range(4):
        block((.256,-.463,.006+j*.016),(.842,.526,.014),paper,.014,rot=(0,0,-14+j*7))
    seal=solid('#b32146',.462)
    detail(disk((.512,-.488,.069),.147,.046,seal,n=17))
    for n in range(4):
        v=V((-.753+n*.14,-.591+n*.077,.054+n*(.094 if i>=3 else .013)))
        detail(disk(v,.114,.046,metal('#b58637'),(0,7*n,0)))
    stray_leaf((-.73,-.54,.611),.612,-.34,paper,-16)
    stray_leaf((.491,.371,.93),.72,.56,paper,23)
    body_light((0,0,1.077),2.117,'#c990ff',key='#ffe1b8',reach=-1,ev=-1.496)
    return bodies(h)


def bookmark(i):
    action,t,yaw,rise,roll,lens=[('summon',43,-37,19,13,39),('attack',22,38,16,-8,37),
        ('idle',21,-30,8,12,44)][i]
    h=hero_at('markadder',action,t,yaw,angles=[('b3',7,-13,8),('head',8,6,9),('jaw',4,0,0)])
    p=joint(h,'head')
    framing([h],1.081,1.286,rise,roll,lens,y=.052,look=p,stop=1.412)
    wood,paper=study(1.923,False)
    desk(1.871,wood)
    # A shelf of neighboring books is beginning to topple.
    for sign in (-1,1):
        for j in range(4):
            atlas((sign*(1.176+j*.311),.821,.777),1.352,wood,paper,(0,sign*(17-j*4),-sign*81))
    candle(V((-.934,.219,.038)),1.716)
    stray_leaf((.71,-.437,.326),.626,-.39,paper,42)
    v=joint(h,'t3')
    detail(lamp('POINT',v+V((0,-.061,.146)),'#fd4439',.064,size=.117))
    body_light((0,0,.994),2.343,'#ff4792',key='#ffe0bf',ev=-1.49)
    return bodies(h)


scenes={'blottle':last_drop,'quartowl':fine_overdue,'markadder':bookmark}


def binding_chain(a,b,r):
    # Tension between the book and its old iron bolt.
    n=max(5,round((a-b).length/(1.786*r)))
    axial=(a-b).normalized()
    side=axial.cross(V((.12,.91,.13))).normalized()
    iron=metal('#a28f6f')
    for j in range(n):
        cross=side if j%2 else axial.cross(side).normalized()
        q=a.lerp(b,j/n)+V((0,0,-.072*sin(pi*j/n)))
        pts=[q+axial*(1.24*r*cos(t))+cross*(.764*r*sin(t)) for t in np.linspace(0,tau,23)]
        detail(tube(pts,.214*r,iron,n=8))


def forbidden_floor(i):
    action,t,yaw,rise,roll,lens=[('attack',20,29,15,-16,41),('idle',34,-33,19,9,43),
        ('summon',47,39,12,14,38),('attack',51,29,26,-14,42),
        ('idle',24,25,24,13,36),('summon',60,-27,23,-19,41)][i]
    h=hero_at('snaptome',action,t,yaw,(0,0,.246 if i==0 else .01),
        angles=[('up',6,4,-5),('low',-4,0,2),('tong2',-21,0,13),('f1.R',-9,7,2)])
    p=joint(h,'up')
    framing([h],1.121,1.27,rise,roll,lens,y=.048,look=p,stop=2.13)
    study(2.58,False)
    stone=patina('Black flagstones','#161226','#473f54',4,.42,.08)
    for j in range(-3,5):
        for k in range(-4,5):
            block((k*.841,j*.721,-.223),(.833,.708,.441),stone,.013)
    # Another clerk has dropped the key.
    side=1 if yaw<0 else -1
    start=joint(h,'body')+V((.479*side,.026,-.019))
    end=V((1.663*side,-.071,.217))
    binding_chain(start,end,.126)
    brass=metal('#c99732')
    hoop(end,.24,.041,brass,(91,0,34))
    lock=V((side*.683,-1.227,.051)) if i<3 else V((side*.167,-.858,.061))
    detail(hoop(lock,.206,.046,brass))
    tip=lock+V((-.754*side,.046,.012))
    detail(beam(lock.lerp(tip,.24),tip,(.106,.073),brass,.017))
    for k in range(3):
        q=tip+V((.117*k*side,-.014,.016))
        detail(beam(q,q+V((0,-.177,.024)),(.063,.063),brass))
    for k in (-1,1):candle(V((k*1.743,2.467,.037)),1.61)
    detail(lamp('POINT',joint(h,'tong2')+V((0,-.22,.111)),'#ff3764',.231,size=.192))
    body_light((0,0,1.464),2.838,'#986bff',key='#ffdbb6',reach=side,ev=-1.446)
    return bodies(h)


def flying_pages(s):
    rng=Random(61)
    paper=vellum()
    for j in range(13):
        a=-1 if j%2 else 1
        p=V((rng.uniform(.621,1.67)*a,rng.uniform(-.092,1.671),rng.uniform(-.147,1.936)))*s
        stray_leaf(p,s*rng.uniform(.132,.31),rng.uniform(-.864,.732),paper,rng.uniform(-82,84))


def after_the_fire(i):
    action,t,yaw,rise,roll,lens=[('attack',22,41,19,-12,39),('idle',32,-34,12,19,43),
        ('summon',55,24,26,11,37),('summon',47,-29,19,-17,42),
        ('idle',19,-46,25,-16,39),('attack',56,30,16,25,38)][i]
    h=hero_at('arcanthe',action,t,yaw,(0,0,1.971),
        angles=[('head',6,7,-yaw*.31),('neck2',-7,-4,6),('rib2',-14,-9,-18)])
    if i>=3:
        turn(h,'neck2',x=-24,z=7)
        turn(h,'head',x=-11,z=-5)
    p=joint(h,'head')
    framing([h],1.143,1.287,rise,roll,lens,y=.055,look=p,stop=3.271)
    wood,paper=study(3.41)
    # A broken archive high above a dying fire.
    block((0,0,-.28),(19,23,.51),wood)
    for sign in (-1,1):
        a=V((sign*2.317,-.471,.183))
        atlas(a,1.536,wood,paper,(87,-6,23))
        for j in range(5):
            q=a+V((-.821+.41*j,.361,.081))
            r=Random(j+sign*13)
            end=q+V((.386,0,r.uniform(.411,1.049)))
            stroke(q,q+V((.613,.081,.419)),end,r.uniform(.061,.167),shine('#ff9431',3.64))
        detail(lamp('POINT',a+V((0,-.082,.747)),'#ff872e',3.711,size=.741))
    flying_pages(3.23)
    for j in range(8):
        q=V((-2.866+.83*j,3.193,4.852+j*.126))
        beam(q,q+V((0,1.371,2.119)),(.217,.233),wood,.018)
    body_light((0,0,3.318),5.381,'#ffb357',key='#c9e0ff',ev=-1.46)
    return bodies(h)


def armillary(p,s,iron,brass):
    # A celestial globe made of three offset bearings and a little planet.
    p=V(p)
    for j in range(3):
        hoop(p,(.813+j*.111)*s,.027*s,brass if j==0 else iron,(25+j*34,12+j*23,18))
    bead(p,.216*s,brass)
    beam(p+V((-.37,0,1.071))*s,p+V((.37,0,-1.071))*s,(.044*s,.044*s),iron)
    disk(p+V((.36,0,-1.069))*s,.511*s,.129*s,brass)


def observatory(s):
    brass=metal('#bd7436')
    iron=metal('#25263a')
    wood=boards()
    top=patina('Observatory stone','#21253c','#57557a',4,.36,.31,(1,2,.86),.071)
    disk((0,0,-.113*s),1.714*s,.209*s,top)
    for r in (.961,1.041,1.59):
        hoop((0,0,-.009*s),r*s,.039*s,brass)
    # Narrow ribs support the open dome. The meridian slot looks out over the town.
    for j in range(13):
        t=j*pi/12
        pts=[V((2.143*cos(t)*cos(a),2.143*sin(t)*cos(a),2.554*sin(a)))*s
             for a in np.linspace(-.21,1.496,29)]
        tube(pts,.028*s,iron,8)
    for r in (.31,.674,1.14):
        hoop((0,0,2.554*sin(r)*s),2.143*cos(r)*s,.029*s,brass)
    far_sky('#252347','#141736',(.51,'#535a91'),2.737)
    for k in (-1,1):
        armillary(V((k*1.214,.931,.667))*s,.624*s,iron,brass)
    shower((0,3*s,.953*s),(2.432*s,.176*s,1.613*s),shine('#e0eaff',3.76),seed=46,n=81,lean=.71)
    return wood,iron,brass


def last_chapter(i):
    action,t,yaw,rise,roll,lens=[('summon',43,21,9,-11,39),('attack',24,-19,16,14,41),
        ('idle',18,-27,13,-9,44),('summon',51,-13,13,-16,41),
        ('idle',39,16,19,17,37),('summon',47,-28,17,-18,38)][i]
    h=hero_at('folianix',action,t,yaw,angles=[('b3',-8,7,-7),('head',9,-4,-yaw*.36)])
    if i>=3:
        turn(h,'head',x=7,z=-5)
        turn(h,'b5',x=7,y=-3)
    p=joint(h,'head')
    framing([h],1.143,1.313,rise,roll,lens,y=.037,look=p,stop=2.611)
    observatory(3.441)
    # A coincidence between the map and the stars above it.
    for j in range(5):
        a=tau*j/5+.324
        v=V((2.464*cos(a),1.131,2.643+1.713*sin(a)))
        detail(glint(v,.079+.061*(j%2),shine('#fff1bc',3.284),19+13*j))
    detail(lamp('AREA',(0,-.91,.216),'#ff8c1c',4.867,to=p,size=2.413))
    detail(lamp('AREA',(-1.41,1.773,2.633),'#d058ff',10.162,to=p,size=2.625))
    body_light((0,0,2.176),4.063,'#e096ff',key='#ffe0ae',ev=-1.536)
    return bodies(h)


scenes.update({'snaptome':forbidden_floor,'arcanthe':after_the_fire,'folianix':last_chapter})


def hours_tower(i):
    # At the first tick of midnight every leaf rises from its book.
    action,t,yaw,rise,roll=[('summon',37,23,21,7),('idle',58,-41,13,-7),('attack',17,-38,24,-17)][i]
    h=hero_at('quartowl',action,t,yaw,(0,0,.338))
    p=joint(h,'head')
    framing([h],.779,.897,rise,roll,37,y=.093,look=p,stop=2.316)
    _,_,brass=observatory(1.93)
    paper=vellum()
    center=V((0,0,.043))
    for r in (1.07,1.227):
        detail(hoop(center,r,.037,brass))
    light=shine('#eaadff',3.768)
    for j in range(24):
        t=tau*j/24
        axis=V((sin(t),cos(t),0))
        a=center+axis*.981
        b=center+axis*(.721 if j%2==0 else .876)
        detail(beam(a,b,(.034,.021),light if j%2==0 else brass,.014))
    for ang in [-.561,.23]:
        detail(beam(center,center+V((sin(ang),-cos(ang),.016))*.861,(.061,.026),brass))
    for j in range(14):
        t=tau*j/14+.27
        v=V((1.216*cos(t)-.118,1.157*sin(t),.251+(.5+.5*sin(t))*.437))
        stray_leaf(v,.373,.461*sin(j*2.76),paper,17*j+13)
        stroke(v+V((0,0,-.16)),v+V((-.31,-.14,.383)),v+V((.07,-.21,.539)),.009,light)
    detail(lamp('AREA',(0,-.52,.074),'#b76fff',1.568,to=p,size=1.736))
    body_light((0,0,1.074),2.326,'#a47bff',key='#ffde9f',ev=-1.51)
    return bodies(h)


def last_word(i):
    # Two quills finish the same page. The mapmaker's atlas rises from it.
    hero=hero_at('folianix','summon',[49,53,47][i],[3,-17,21][i],(0,0,.866))
    left=hero_at('blottle','idle',31,66,(-1.392,-1.764,.033),.419)
    right=hero_at('blottle','idle',54,-67,(1.396,-1.761,.033),.428)
    p=joint(hero,'head')
    framing([hero,left,right],1.109,1.264,[17,11,19][i],[-11,12,4][i],42,y=.043,look=p,stop=3.87)
    observatory(3.52)
    light=shine('#cb84ff',2.631)
    for h,sign in [(left,-1),(right,1)]:
        tip=farthest(h,'nib')
        end=joint(hero,'atlas')
        point=V((sign*.386,-.821,1.117))
        stroke(tip,point,end,.067,light)
        burst(point,(0,0,.531),shine('#ffe7a8',3.291),.19,.41,9,seed=11+sign)
        detail(lamp('POINT',point,'#b953ff',2.746,size=.344))
    body_light((0,0,2.366),4.692,'#ab62f7',key='#ffdfab',ev=-1.57)
    return bodies(hero,left,right)


def inkfall(i):
    # The same falling chain of stars finds two separate puddles.
    left=hero_at('blottle','summon',[53,47,57][i],[52,47,67][i],(-1.283,-.527,.041),.631)
    right=hero_at('blottle','idle',[21,32,14][i],[-69,-47,-57][i],(1.476,1.113,.041),.516)
    p=joint(left,'nib')
    framing([left,right],1.136,1.126,[22,29,16][i],[14,-9,6][i],36,y=-.187,look=p,stop=3.726)
    observatory(3.22)
    paper=vellum()
    block((0,.361,.014),(4.881,3.946,.047),paper,rot=(0,0,-4))
    light=shine('#fff5cc',4.15)
    trail=shine('#f8aa58',3.04)
    apex=V((.281,.166,3.931))
    for h,k in [(left,-1),(right,1)]:
        dest=joint(h,'w5')
        prev=apex
        for j in range(1,5):
            t=j*.223
            q=apex.lerp(dest,t)+V((k*.34*sin(2.73*j),.221*sin(3.716*j),.037))
            detail(tube([q,prev],.016,trail,6))
            detail(glint(q,.164 if j%2 else .264,light,12*j+7))
            prev=q
        beam_glow(prev,dest,.037,'#ffb636')
        burst(dest,(.21*k,0,.7),trail,.113,.604,9,seed=78+k)
        detail(lamp('POINT',dest+V((0,-.13,.25)),'#ffa635',.872,size=.261))
    detail(glint(apex,.383,light,21))
    body_light((0,0,1.646),3.211,'#bf77ff',key='#ffe6c3',ev=-1.474)
    return bodies(left,right)


scenes.update({'field_magician':hours_tower,'make_magician':last_word,'sign_magician':inkfall})
