"""The Lantern Academy stays open long after the roof came down."""
from .studio import *
from .wilds_stage import actor


def stone_arch(p,w,h,stone,sheen):
    for side in (-1,1):
        foot=p+V((.5*w*side,0,0))
        ledge=foot+V((0,0,h*.64))
        tube([foot,ledge],.063*w,stone,10)
        block(foot+V((0,0,.064*w)),(.198*w,.198*w,.23*w),stone,.016)
        block(ledge,(.236*w,.21*w,.12*w),stone,.012)
        arc=path_curve(ledge,ledge+V((-.119*w*side,0,.261*h)),p+V((0,0,h)),17)
        tube(arc,w*.063,stone,11)
        tube([q+V((-.038*w*side,-.051*w,0)) for q in arc],w*.011,sheen,7)
    # Paired cusps. Windows have no emblems.
    for j in (-1,1):
        a=p+V((w*.29*j,0,h*.072))
        b=p+V((w*.271*j,-.044*w,h*.734))
        c=p+V((0,0,h*.91))
        tube([a]+path_curve(a+V((0,0,.49*h)),b,c,11),w*.015,stone,7)


def slip(p,k,axis,leaf,offset=.032):
    """A wind-bent, unmarked attendance slip."""
    u=V(axis).normalized()
    v=u.cross(V((0,-1,0))).normalized()
    verts=[]
    for i in range(14):
        t=i/13-.5
        for j in (-1,1):
            q=p+k*(u*t+v*(.216*j+.05*sin(t*7.3))+V((0,sin(t*5.8)*.13+offset*j,.0)))
            verts.append(q)
    return mesh(verts,[(i,i+1,i+3,i+2) for i in range(0,26,2)],leaf,False,'Attendance slip')


def books(p,k,n,edges,cloth,seed):
    rand=Random(seed)
    for i in range(n):
        edge=V(p)+V((rand.uniform(-.026,.027),rand.uniform(-.023,.038),.064*k))
        yaw=rand.uniform(-17,18)
        block(edge,(.71*k,.43*k,.1*k),edges,.006*k,rot=(0,0,yaw))
        for j in (-1,1):
            block(edge+V((0,0,j*.063*k)),(.737*k,.46*k,.024*k),cloth,.01*k,rot=(0,0,yaw))
        p=edge+V((0,0,.077*k))


def desk(p,k,wood,iron):
    p=V(p)
    block(p+V((0,0,.64))*k,(1.17*k,.71*k,.084*k),wood,.022*k)
    for j in (-1,1):
        for a in (-1,1):
            foot=p+V((.47*j,.27*a,.012))*k
            beam(foot,foot+V((0,0,.603))*k,(.056*k,.056*k),iron)
    block(p+V((0,.27,.51))*k,(1.08*k,.054*k,.26*k),wood,.012*k)


def school(k,scene,seed):
    rand=Random(236+seed)
    outside=scene in ('umbrella','last bell','yard','field')
    far_sky('#203d54','#0b1225',(.49,'#96abb4'),1.72,depth=102)
    oak=patina('Black oak','#191a35','#524342',6,.52,.04,(.33,4.5,5.23),.028)
    granite=patina('Slate paving','#101f34','#5c657b',4,.18 if outside else .6,.115,(1,1,2),.026)
    chalk=solid('#c9d5d6',.81)
    iron=metal('#283041')
    rain=shine('#d9eeff',2.39)
    sky=shine('#90dcff',2.01)
    shade=solid('#122134',.79)
    for j in range(19):
        for i in range(9):
            p=V((1.29*(i-4)+.53*(j%2),.54*(j-7),-.039))*k
            block(p,(1.289*k,.536*k,.078*k),granite if outside else oak,.002*k)
    for j in range(-4,5):
        p=V((j*1.31,3.5,.01))*k
        stone_arch(p,k*1.31,k*3.09,granite,chalk)
        if j%3==0:
            rays(p+V((.32,-.05,2.02))*k,[(p+k*V((-.4,-3.08,0)),p+k*V((-.7,-3.2,0)))],shine('#9db5e2',1.17,.13))
    if outside:
        for j in range(27):
            x=rand.uniform(-4.1,4.1)
            if abs(x)<.4:continue
            y=rand.uniform(1,3.16)
            pos=V((x,y,.12))*k
            theta=rand.uniform(-17,17)
            block(pos,(.23*k,.071*k,.42*k),granite,.027*k,rot=(theta*.11,theta,0))
            disk(pos+V((.057*sin(theta*.017),0,.19))*k,.116*k,.074*k,granite,(90,theta,0),20)
            for a in range(4):
                b=pos+V((.09*rand.uniform(-1,1),-.07,.13*rand.uniform(-1,1)))*k
                tube([b,b-V((.14,.01,.33))*k],k*.008,iron,5)
                bead(b,(.036*k,.026*k,.026*k),rand.choice((chalk,shade)),n=6)
        for j in range(35):
            x=(j-17)*k*.231
            rise=k*(.72-.23*cos(j*tau/34))
            beam((x,k*2.91,.04),(x,k*2.91,rise),(.019*k,.019*k),iron)
            bead((x,k*2.91,rise),(.028*k,.028*k,.051*k),iron,n=6)
        for j in (0,1):tube([(k*(i-17)*.231,k*2.91,k*(.65-.23*cos(i*tau/34)-.21*j)) for i in range(35)],.023*k,iron,7)
        for j in range(7):
            bead((rand.uniform(-1.6,1.6)*k,rand.uniform(.54,3.1)*k,k*.08),
                 (k*.93,k*.31,k*.093),shine('#97bcde',.73,.137),n=16).visible_shadow=False
    else:
        for col in (-1,1):
            c=V((col*1.25,1.911,0))*k
            block(c+V((0,0,.851))*k,(1.13*k,.153*k,1.71*k),shade)
            for row in range(7):
                b=c+V((0,-.102,.24*row))*k
                block(b,(1.13*k,.18*k,.027*k),oak)
                for n in range(16):
                    x=(n-7.5)*k*.068
                    v=k*rand.uniform(.139,.212)
                    block(b+V((x,-.02*k,v*.5)),(k*.063,k*.136,v),rand.choice((shade,oak,iron,chalk)))
        for j in range(13):
            q=V((rand.uniform(-1.47,1.41),rand.uniform(.41,2.1),rand.uniform(.16,1.9)))*k
            slip(q,k*rand.uniform(.12,.31),(1,.06,rand.uniform(-.74,1.12)),chalk)
    return oak,granite,chalk,iron,rain


def wash(at,k,shade='#64fbff'):
    luminous=shine(shade,3.26)
    p=V(at)
    detail(lamp('POINT',p,shade,.41*k*k,size=.112*k))
    shower(p,(.154*k,.122*k,.184*k),luminous,238,23)
    return luminous


def gust(p,k,which,core):
    for i in range(3):
        stroke(p+V((which*.73,.3,.43+.037*i))*k,p+V((which*.53,.031,-.28+.032*i))*k,p,.0042*k if i else .012*k,core)



def reading(h,k,p):
    oak,stone,paper,iron,light=school(k,'book',9)
    # The reading light has been struggling to stay awake for two hundred years.
    desk((0,.071,-.688*k),k*1.28,oak,iron)
    for j,at in enumerate([(.59,.29),(-.5,.48),(-.59,.24)]):
        books(V((at[0],at[1],.188))*k,k*.69,2+j, paper,iron,j)
    for side in (-1,1):
        pages=block(V((.21*side,-.36,.21))*k,(.42*k,.297*k,.047*k),paper,.01*k,
                    rot=(1,-9*side,0))
    c=joint(h,'flame',.52)
    wash(c,k)
    # One unfinished puff of breath has caught a loose page.
    lip=joint(h,'jaw',.74)
    slip(lip+V((.36,-.18,.02))*k,.229*k,(.43,0,.97),paper)
    straw=shine('#7aeff9',1.83)
    stroke(lip,lip+k*V((.16,-.29,-.054)),lip+k*V((.34,-.14,.04)),.005*k,straw)


def pupil(h,k,p):
    oak,stone,paper,iron,light=school(k,'lecture',7)
    for j in range(3):
        for slot in (-1,0,1):
            if j==0 and slot==0:continue
            a=V((slot*1.08,j*.74+.35,0))*k
            desk(a,k*.78,oak,iron)
            books(a+V((.04,.09,.546))*k,k*.437,1,paper,oak,j)
    chalkboard=block((.03,3.1,1.21),(2.11,.087,1.32),iron,.02,rot=(4,7,0))
    palm=farthest(h,'arm.L')
    ice=wash(palm+V((0,.01,.07)),.613)
    for j in range(3):
        stroke(palm+V((j*.037,.19,.24)),palm+V((.41,.07,.23)),palm,.006,ice)
    y=-.14
    for j in range(6):
        # A little avalanche from the absent roof. One splinter is stuck in the school desk.
        x=(-1 if j%2==0 else 1)*(.54+.23*j)
        a=V((x,2.21,.56))
        beam(a,a+V((-.28,.23,1.9-j*.19)),(.097,.15),oak,.009)
    slip(V((-.39,-.23,.24)),.45,(-.58,.21,.73),paper)


def librarian(h,k,p):
    oak,stone,paper,iron,light=school(k,'overdue',142)
    book=joint(h,'book',.53)
    # Grip the pen close to its nib. The rest of the quill trails a drop of light.
    x=joint(h,'hand.R',.59)
    yt=joint(h,'hand.L',.51)
    a=x+V((.109,-.1,-.138))
    b=x+V((-.407,-.21,.614)) if h.get('writing') else x+V((-.352,-.129,.61))
    detail(tube([a,x,b],[.012,.021,.008],metal('#be9869'),8))
    verts=[]
    for i in range(17):
        t=i/16
        q=x.lerp(b,.27+.73*t)+V((-.052*sin(t*pi),.041,-.038))
        for s in (-1,1):
            verts.append(q+V((s*.086,0,s*.058))*sin(t*pi)**.66)
    detail(mesh(verts,[(j,j+1,j+3,j+2) for j in range(0,32,2)],solid('#148a97'),False,'Quill'))
    wash(a,.78)
    detail(slip(a+V((.249,-.03,-.082)),.638,(-.72,.13,-.44),solid('#fff2cb')))
    for i in range(4):
        pnt=a+V((-.01-.039*i,.007*i,-.147-.11*i))
        detail(bead(pnt,(.021,.021,.039),shine('#4bf7ed',2.66),n=9))


def arrival(h,k,p):
    oak,stone,paper,iron,light=school(k,'porter',311)
    door=p+V((1.23,1.61,-p.z))
    for d in (-1,1):
        u=door+V((d*.782,0,0))
        block(u+V((0,0,1.61)),(.21,.23,3.32),oak,.048)
    for j in range(6):
        pt=door+V((-.61+.232*j,.22,1.61))
        block(pt,(.223,.163,3.21),oak,.018)
    for j in range(4):
        b=V((-.86,.43*j+.52,0))
        block(b+V((0,0,.133*j)),(1.91,.44,.27*j+.052),stone,.024)
    pos=joint(h,'lid',.37)
    wash(pos+V((-.113,.09,.153)),k*.66)
    # A luggage tag still swinging after the last step.
    grip=joint(h,'hand.L',.43)
    knot=grip+V((.31,-.13,-.36))
    tube([grip,knot],.008,iron,5)
    detail(block(knot+V((.026,0,-.069)),(.124,.023,.194),solid('#ecdfae'),.016,rot=(13,-26,-3)))


def wet(h,k,p):
    oak,stone,paper,iron,light=school(k,'umbrella',314)
    drop=shine('#e7f8ff',2.73,.86)
    rand=Random(106)
    for j in range(381):
        q=V((rand.uniform(-2.01,2.03),rand.uniform(-.53,2.61),rand.uniform(.19,4.36)))
        if q.y<.34 and abs(q.x)<.76:continue
        tube([q,q+V((-.086,.026,.37))*rand.uniform(.19,1.3)],[.001,.006],drop,6).visible_shadow=False
    center=joint(h,'canopy')
    wash(center+V((0,-.362,-.184)),.85)
    for j in range(13):
        q=V((rand.uniform(-1.21,1.21),rand.uniform(-1.31,.77),.008))
        for a in range(2):hoop(q,.061+.081*a,.005,drop)
    glimmer=shine('#81f7ff',3.16)
    q=V((.421,-.31,.013))
    detail(hoop(q,.459,.008,glimmer))
    for i in range(17):
        p=q+V((cos(tau*i/17),sin(tau*i/17),0))*.45
        detail(bead(p,(.011,.013,rand.uniform(.028,.066)),glimmer,n=6))


def attendance(h,k,p):
    oak,stone,paper,iron,light=school(k,'last bell',7)
    at=joint(h,'window',.31)
    core=wash(at+V((0,-.38,.143)),k*.717)
    for i in range(12):
        t=tau*i/12
        a=at+V((cos(t)*.48,-.084,sin(t)*.48))
        b=at+V((cos(t)*2.61,.23,sin(t)*2.61))
        stroke(a,b+V((-.09,.031,.316)),b,.007*k,core)
    for j in range(8):
        u=tau*j/8
        c=V((1.52*cos(u),.51+1.01*sin(u),.41+.33*cos(u+1.98)))
        slip(c,.512,(sin(u),.22,cos(u)),paper)
    detail(lamp('SPOT',(0,-.68,4.87),'#dcfff8',7.14,to=p,size=.76,angle=39))


takes={
'taperling':[('summon',44,-22,7,9),('idle',36,21,13,-14),('attack',12,13,-1,-8)],
'hushby':[('idle',38,-16,7,-6),('summon',35,31,11,-18),('attack',24,11,9,16)],
'foliander':[('summon',53,19,1,-14),('attack',16,-22,17,17),('idle',55,17,3,6),('summon',58,-22,11,-6),('summon',53,-17,13,12),('idle',41,-26,2,-16)],
'catafalco':[('summon',61,-31,6,11),('idle',17,44,-6,-11),('attack',18,-52,14,-12)],
'umbrisse':[('summon',21,19,-8,9),('idle',29,-21,8,-12),('attack',32,-26,22,13),('summon',11,-42,-2,15),('summon',32,-11,8,-8),('defend',6,28,19,6)],
'obsequia':[('summon',43,-19,-8,8),('attack',28,26,1,-11),('attack',38,-23,-4,13),('attack',23,-21,-9,-11),('summon',55,22,-12,11),('defend',10,-43,12,18)]
}


def roll_call(key,i):
    n=list(takes).index(key)
    clip,t,yaw,rise,roll=takes[key][i]
    k=[1.31,1.41,2.36,2.33,2.47,3.51][n]
    h=actor(key,clip,t,yaw,xyz=(0,0,[.27,.311,.17,.018,.21,.19][n]))
    if n==1:
        turn(h,'arm.L',y=-46,z=9)
        turn(h,'arm.R',y=-12,x=7)
        turn(h,'head',x=-11,z=-yaw*.26)
        turn(h,'scarf1',z=-22)
    if n==2:
        turn(h,'fore.R',x=36,y=13,z=11)
        turn(h,'head',x=17,y=-5,z=-22)
        if i>=3:
            turn(h,'fore.R',x=-42,y=13,z=19)
            turn(h,'upper.R',x=-16,y=7,z=29)
            turn(h,'head',x=-4,z=12)
            h['writing']=True
    if n==3:
        turn(h,'lid',x=-9)
        turn(h,'head',x=-11,y=-4,z=-yaw*.19)
        turn(h,'thigh.R',x=-16)
        turn(h,'shin.R',x=-21)
        place(h,0,0,.071)
    if n==4:
        turn(h,'head',x=7,z=11)
        turn(h,'gw2',x=5)
    if n==5:
        turn(h,'neck',x=12,z=-yaw*.67)
        turn(h,'cl1',x=-12,y=23)
        if i>=3:turn(h,'cl2',x=-19,y=-16)
    p=joint(h,'skull' if n==0 else 'head',.27)
    framing([h],1.089,1.336,rise,roll,41 if n<3 else 46,y=.023,look=p,stop=2.12)
    [reading,pupil,librarian,arrival,wet,attendance][n](h,k,p)
    body_light(p-V((0,0,.29*k)),k,'#4ad1f9',key='#ecedff',ev=-1.231)
    return bodies(h)


scenes={key:(lambda i,k=key:roll_call(k,i)) for key in takes}


def arrival_of_two(i):
    on_ground=V((0,0,.1))
    leader=actor('obsequia','attack', [27,35,22][i],[-7,12,19][i],(.06,1.72,.11),.674)
    a=actor('taperling','summon',48,26,(-.543,-.34,.086),.887)
    b=actor('hushby','idle',37,-21,(.547,-.29,.34),.93)
    turn(b,'arm.R',x=16,y=36,z=-14)
    turn(b,'head',x=-16,y=-9)
    at=joint(leader,'window')
    framing([leader,a,b],1.07,1.389,[8,21,4][i],[6,14,-9][i],45,look=joint(a,'skull'),stop=6.3)
    wood,stone,paper,iron,light=school(2.19,'yard',221)
    hue=wash(at,.716)
    for h,side in ((a,-1),(b,1)):
        spot=joint(h,'body')
        floor=V((spot.x,spot.y,.021))
        stone_base=floor+V((0,.176,-.08))
        block(stone_base,(.76,.92,.2),stone,.046)
        block(floor+V((.416*side,.07,.14)),(.32,.843,.13),stone,.027,rot=(13,48*side,6))
        for j in range(4):
            p=floor+V((.27*side,0,.04))*sin(j+.46)
            q=spot+V((side*.133*j-.06,0,.33))
            path=[p,q+V((.41*side,.13,.174)),at+V((.422*side*j,.06,-.833)),at]
            feather_paths(path,.011 if j else .026,hue)
        wash(floor+V((0,0,.13)),.81)
    body_light((0,0,1.1),2.37,'#2ffffa',ev=-1.35)
    return bodies(leader,a,b)


def school_gates(i):
    # The whole academy stands on the outside of its gates for the roll call.
    keeper=actor('obsequia','idle',26,[17,146,-32][i],(-.36,1.86,.23),.51)
    light=actor('taperling','idle',33,-111,(.56,-.143,.09),.56)
    head=joint(keeper,'window')
    camera([(-1.17,-4,.91),(.536,-3.4,.91),(1.22,-3.94,1.57)][i],
           (0,1.21,1.25),lens=[31,27,32][i],roll=[-6,12,4][i])
    wood,stone,paper,iron,moon=school(1.91,'field',1691)
    mid=V((0,1.181,0))
    stone_arch(mid,2.61,3.42,stone,paper)
    for s in (-1,1):
        edge=V((s*1.27,1.211,0))
        posts=[]
        for j in range(6):
            t=j/5
            p=edge+V((-.36*t*s,-1.23*t,0))
            u=1.938-.43*cos(t*pi)
            beam(p,p+V((0,0,u)),(.051,.051),iron)
            bead(p+V((0,0,u)),(.056,.061,.135),iron,n=8)
            posts.append(p+V((0,0,u-.13)))
        tube(posts,.035,iron,7)
        for v in (.131,.886):tube([V((p.x,p.y,v)) for p in posts],.036,iron,6)
        q=mid+V((s*1.29,-.15,1.93))
        lathe('Gas lantern',q,[(.07,0),(.153,.051),(.126,.161),(.16,.32),(.08,.38)],iron,n=8)
        detail(bead(q+V((0,-.084,.18)),(.103,.114,.157),shine('#6df7ff',3.33),n=10))
        wash(q+V((.017,-.153,.177)),.76)
    for j in range(13):
        x=.41*sin(j*.336)
        p=V((x,-1.3+.317*j,.01))
        block(p,(1.14,.3,.034),stone,.016,rot=(0,0,7*cos(j*.635)))
        for s in (-1,1):detail(block(p+V((.47*s,0,.021)),(.142,.024,.014),shine('#65e9f6',3.01)))
    wash(joint(light,'flame'),.74)
    wash(head,1.01)
    body_light((0,.68,1.27),1.934,'#54f5ee',ev=-1.24)
    return bodies(keeper,light)


scenes.update({'sign_undead':arrival_of_two,'field_undead':school_gates})
