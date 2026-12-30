"""Shared spell cast. Effects are events on the sets where the cast was found."""
from .studio import *
from .wilds_stage import actor
from .district import city_glass
from .canyon import canyon
from .hours import city


def vignette(i,p,w,angle=-9,roll=0,lens=35):
    a=angle*pi/180
    camera(V(p)+V((w*sin(a),-w*cos(a),w*(.069+.081*i))),p,lens=lens,roll=roll)


def embers(n):
    improved=n>=3
    n%=3
    a=actor('cinderin','attack',[37,44,51][n],[27,-16,-27][n],scale=.43)
    point=V((.36,.31,2.56))
    place(a,point.x,point.y,point.z)
    city_glass(53,True)
    base=solid('#263041',.691)
    coping=metal('#443341')
    r=Random(693)
    for x in range(-2,3):
        block((x*.47,.37,1.21),(.47,.64,2.57),base,.013)
        block((x*.47,.37,2.518),(.469,.71,.087),coping)
        if x!=1:block((x*.47,.29,2.66),(.235,.379,.34),base,.02)
    # A single arrow drawn from the hearth comes back as a volley of falling brands.
    molten=shine('#ffa82f',3.446)
    white=shine('#fff2ad',5.8)
    camera([(-1.31,-4.29,1.08),(.98,-4.63,.46),(-.51,-4.09,1.74)][n],
           (.04,0,1.91),lens=[29,29,30][n],roll=[12,-9,-17][n])
    eye=joint(a,'hand.R')
    for j in range(11):
        if j==0:
            p=V((-.21,-1.1,1.47));s=.318
        else:
            p=V((r.uniform(-1.5,1.42),r.uniform(-.88,.17),r.uniform(.153,1.967)))
            s=r.uniform(.041,.146)
        rock=detail(slab(p,s,s*1.52,j+5,metal('#431d19')))
        for i in range(9 if j==0 else 3):
            phi=tau*r.random()
            q=p+V((cos(phi),sin(phi),.5))*(s*.81)
            b=q+V((.53+.51*r.random(),0,1.48))
            start=q+V((.81,-.12,2.13))*r.uniform(.41,1.061)
            stroke(q,b,start,r.uniform(.06,.21)*s,white if i==0 else molten)
        detail(lamp('POINT',p+V((0,-s,0)),'#ff6029',4.4*s*s,size=s))
    if improved:
        camera([(-.83,-4.941,1.561),(.66,-4.41,.31),(-.31,-4.37,1.641)][n],
               (.04,0,1.853),lens=[32,33,31][n],roll=[19,7,-21][n])
    beam_glow(eye,eye+V((-.37,-.04,.64)),.023,'#fa4521')
    body_light(point,2.06,'#fe6516',ev=-1.419)
    return bodies(a)


def oath(n):
    high=n>=3
    n%=3
    warrior=actor('aurorin','attack',[26,39,27][n],[43,-36,-11][n])
    if high:
        lbl='ar_sword'
        offset=farthest(warrior,lbl)-joint(warrior,lbl)
        direction=V([(-.53,-.31,1),(-.28,-.62,1),(.78,-.36,.93)][n])
        adjust(warrior,lbl,offset.rotation_difference(direction).to_matrix())
    edge=farthest(warrior,'ar_sword')
    grip=joint(warrior,'ar_sword')
    d=(edge-grip).normalized()
    u=d.cross(V((0,-1,0))).normalized()
    v=d.cross(u).normalized()
    frame=framing([warrior],1.066,1.344,[8,-2,14][n],[-19,9,-7][n],36,y=.024,look=grip+d*.34,stop=3.36)
    steel,stone,neon=city_glass(57,False)
    gold=metal('#e1942f',.231)
    shine_gold=shine('#ffbb29',3.014)
    hot=shine('#fff4a1',4.972)
    for j in range(44):
        t=j/43
        b=t*tau*2.14
        h=grip.lerp(edge,t)
        r=.167+.03*t-.023*t*t
        normal=u*cos(b)+v*sin(b)
        place0=h+normal*r
        tangent=d+(-u*sin(b)+v*cos(b))*.69
        ax=normal if j%2 else tangent.cross(normal).normalized()
        points=[place0+tangent*(.036*cos(phi))+ax*.021*sin(phi) for phi in np.linspace(0,tau,19)]
        detail(tube(points,.0084,gold,5))
        if j%5==0:
            stroke(place0,place0+u*.197+v*.067,place0+d*.211,.033,shine_gold)
            detail(lamp('POINT',place0+V((0,-.1,0)),'#ff910d',.056,size=.074))
    beam_glow(edge,edge+d*.17,.043,'#ffaa08')
    burst(grip+d*.33,u*.11,hot,.147,.53,18)
    body_light(grip,2.27,'#ffa432',ev=-1.387)
    return bodies(warrior)


def paradox(n):
    high=n>=3
    n%=3
    start=actor('pipraptor','attack',[18,25,20][n],[48,51,60][n],(-.633,.11,.086),.71)
    reflection=actor('pipraptor','attack',[26,25,27][n],-62,(.43,.02,.27),.69)
    # One foot has already cleared the glass. One has not.
    turn(reflection,'head',x=11,y=11,z=9)
    origin=joint(start,'head',.73)
    echo=joint(reflection,'head',.75)
    move(reflection,origin-echo+V((.13,.04,.117)))
    for obj in reflection['body']:
        for slot in obj.material_slots:
            slot.material=solid('#ae3581',.311,.35,glow='#f75ca6',power=.561)
    center=joint(reflection,'hips')+V((.13,.26,.154))
    center.z=.939
    vintage=metal('#9a622d',.261)
    spin=Euler((pi*.5,0,-[.98,1.17,.717][n])).to_matrix()
    glass=shine('#f1478c',1.416)
    opal=solid('#b2437b',.169,.71,glow='#ff608a',power=.787)
    for size in (1.041,1,.921):
        circle=[center+spin@V((.63*cos(t),.965*sin(t),0))*size for t in np.linspace(0,tau,53)]
        detail(tube(circle,.024 if size!=1 else .053,vintage if size!=.921 else glass,8))
    pane=[center+spin@V((.593*cos(t),.91*sin(t),-.018)) for t in np.linspace(0,tau,47)]
    detail(mesh(pane,[tuple(reversed(range(len(pane))))],opal,False,'The open side of the looking glass'))
    r=Random(192)
    for j in range(31):
        pos=center+spin@V((r.uniform(-.51,.51),r.uniform(-.63,.69),r.uniform(.136,.51)))
        detail(mesh([pos,pos+V((-.092,.049,.05)),pos+V((.037,.061,.161))],[(0,1,2)],glass if j%3 else opal,False,'Glass shard'))
    if high:
        turn(start,'tail2',x=21,z=38)
        turn(start,'tail1',x=13,z=19)
        turn(reflection,'tail2',x=32,z=37)
    camera([(-1.39,-3.99,1.61),(.08,-3.87,1.13),(-.66,-3.67,1.81)][n], (0,.09,1.04),lens=35,roll=[-11,16,-17][n])
    if high:framing([start,reflection],.953,1.162,[13,6,18][n],[-15,16,23][n],49,y=.027,look=origin,stop=2.61)
    canyon(1.51,8)
    burst(origin,(0,-.46,.261),shine('#ffbdde',4.72),.032,.33,14)
    detail(lamp('POINT',origin,'#ed66d6',.241,size=.117))
    body_light(origin,1.881,'#e4579f',ev=-1.31)
    return bodies(start,reflection)


def silence(n):
    high=n>=3
    n%=3
    bell=actor('tintamar','idle',[15,38,53][n],[16,-25,28][n],scale=.326)
    place(bell,.158,.678,1.196)
    student=actor('hushby','defend',20,-35,(-.624,-.17,.11),.649)
    rival=actor('lancerin','attack',29,-71,(.426,.131,.067),.58)
    p=farthest(rival,'ar_lance')
    head=joint(student,'head',.41)
    target=head+V((.17,.034,.171))
    move(rival,target-p)
    stone=solid('#566784',.73)
    for obj in rival['body']:
        for slot in obj.material_slots:slot.material=stone
    origin=joint(bell,'bell',.09)
    if high:
        move(rival,(-.17,0,.244))
        move(bell,(-.346,0,.461))
        origin=joint(bell,'bell',.09)
    framing([bell,student,rival],1.138,1.386,[7,12,-4][n],([23,-26,-18] if high else [11,-9,-12])[n],43,y=.062,look=target,stop=4.66)
    city(1.77,False)
    for j in range(4):
        detail(hoop(origin+V((0,.07,-.16-.186*j)),.61+.229*j,.013,shine('#bbebff',2.81),rot=(9,13,0)))
    shine0=shine('#bce6ff',4.91)
    p=target+V((0,-.13,0))
    glint(p,.145,shine0,-13)
    detail(lamp('POINT',p,'#37aaff',.213,size=.164))
    body_light(origin,2.19,'#fff596',ev=-1.232)
    return bodies(bell,student,rival)


scenes={'burn':embers,'equip':oath,'mirror':paradox,'hush':silence}


def sever(i):
    from art_spells import picture
    # A single stroke through the sun on the back of the rival card. Each half has its original UVs.
    h=actor('aurorin','attack',[29,32,38][i],[34,-43,11][i],scale=.74)
    direction=V((.93,.28,1.07))
    v=joint(h,'ar_sword')
    tip=farthest(h,'ar_sword')
    adjust(h,'ar_sword',(tip-v).rotation_difference(-direction).to_matrix())
    mid=v-(direction.normalized()*.767)
    move(h,V((0,0,1.33))-mid)
    center=V((0,-.14,1.26))
    for s in (-1,1):
        # The mesh uses the same paper and texture coordinates as a complete game card.
        middle=center+V((-.116*s,0,.107*s))
        spin=Euler((-.047*s,-.18,.146*s)).to_matrix()
        points=[]
        uvs=[]
        for x,v0,v1 in [(-.5,.238,.5),(.5,.762,.5)]:
            u=x+.5
            for v in [v0,.5+.5*s]:
                points.append(middle+spin@V((1.307*x,0,1.93*(v-.5))))
                uvs.append((u,v))
        card=detail(mesh(points,[(0,2,3,1)],picture('cards/back.webp',.32),False,'Severed paper'))
        uv=card.data.uv_layers.new()
        for ring in card.data.loops:uv.data[ring.index].uv=uvs[ring.vertex_index]
        solidify=card.modifiers.new('Stock','SOLIDIFY')
        solidify.thickness=.017
        detail(tube([points[0],points[2]],.013,shine('#ff6f66',3.41),7))
    steel,stone,rim=city_glass(87,False)
    vignette(i,(0,0,1.397),[3.541,3.867,4.077][i],[-11,4,17][i],[7,-12,4][i],35)
    line=V((.92,.01,.97))
    hot=shine('#ff6359',3.56)
    flare=shine('#ffedcd',5.05)
    stroke(center-line,center+V((0,-.13,0)),center+line,.015,hot)
    burst(center,(0,-.29,.08),flare,.143,.526,21)
    for j in range(11):
        p=center+line*(-.736+j*.133)
        detail(slab(p+V((.047*j,-.173,.06)),.032,.052,j,steel))
    body_light(center,1.867,'#d73952',ev=-1.31)
    return bodies(h)


def crosswind(i):
    from art_spells import leafcard,rip
    h=actor('galerin','attack',[26,28,24][i],[-23,-36,14][i],scale=.61)
    place(h,-.068,1.18,.521)
    steel,stone,neon=city_glass(33)
    wind=shine('#25ffee',2.72)
    grain=shine('#cbfff2',4.37)
    vignette(i,(0,.06,1.16),[3.682,4.26,4.01][i],[-6,6,13][i],[-11,13,-7][i],35)
    for j in range(3):
        q=V(((j-1)*.691,[.189,-.077,.18][j],[.798,1.01,1.337][j]))
        tear=rip(j+9,.47,.29,.087)
        for side in (-1,1):
            location=q+V((.129*side,0,.14*side))
            rot=((j-2)*13,[-19,18,12][j]+side*18,[12,9,-31][j]+side*6)
            o=leafcard(location,rot,[.771,1.035,.744][j],left=tear if side>0 else None,
                       right=tear if side<0 else None,bend_=.23,twist=.241,edge='#079894',power=1.31,curl=.203)
            detail(o)
    for j in range(7):
        t=j/6
        points=[]
        for s in np.linspace(0,1,36):
            a=s*1.92*pi-.82
            points.append(V((1.06*cos(a),.617*sin(a)+.148,.67+.661*s+.463*t+.133*sin(a*3))))
        detail(tube(points,[.001+.011*sin(t*pi)*sin(s*pi) for s in np.linspace(0,1,len(points))],wind if j%3 else grain,6))
    splinter=solid('#17388a',.58)
    r=Random(238)
    for j in range(46):
        a=r.uniform(0,tau)
        p=V((1.067*cos(a),.556*sin(a),r.uniform(.42,1.739)))
        detail(mesh([p,p+V((.03,.01,.028)),p+V((.08,.013,.021))],[(0,1,2)],splinter,False,'Scrap'))
    body_light((0,.019,1.32),2.14,'#2ef5f8',ev=-1.26)
    return bodies(h)


scenes.update({'deny':sever,'gale':crosswind})
