"""The Corner Kitchen. Each new layer changes what happens under the pass lamp."""
from .studio import *
from .nest import curling_fire


def stove(number):
    rng=Random(38+number)
    wall=patina('Old tile','#434455','#626475',4.5,.52,.11)
    light=solid('#f2ffff',.37,.13)
    iron=patina('Black iron','#141323','#3b393f',6,.33,.48,(.88,3.61,1),.018)
    tin=metal('#63707e')
    copper=metal('#a27454')
    dusk=shine('#d1e0ff',2.17)
    wood=patina('Baguette board','#604037','#ae7357',1.8,.51,.04,(.92,14,1.45),.064)
    block((0,7.1,2.4),(23,.21,13),wall)
    off=1.6*(1 if number%2 else -1)
    for x in range(-7,8):
        for row in range(6):
            q=off+x*.73
            window=abs(x)<3 and 0<row<5
            block((q,6.91,.5+.81*row),(.697,.18,.775),dusk if window else light,.024)
    for n in range(9):
        x=(n-4)*1.39
        y=rng.uniform(2.92,4.33)
        h=4+rng.uniform(.11,.91)
        beam((x,y,h),(x,y,7),(.037,.031),iron)
        lamp_shade=lathe('Lamp',(x,y,h),[(.47,0),(.46,.02),(.14,.29),(.08,.32),(.07,.45)],
                         copper,32)
        disk((x,y,h),.43,.023,shine('#ffee99',3))
    beam((-9,5,3.3),(9,5,3.3),(.054,.054),tin)
    for j in range(-7,8):
        x=(j+.21)*.67
        if abs(x-off)<1.31: continue
        y=4.93
        high=rng.uniform(2.21,2.66)
        r=rng.uniform(.22,.4)
        beam((x,y,high),(x,y,3.33),(.042,.057),iron,.009)
        hoop((x,y,3.27),.12,.019,tin,rot=(90,0,0))
        lathe('Pan',(x,y,high),[(0,0),(r,0),(r*1.105,.12),(r*1.05,.14),(.92*r,.033),(0,.02)],
              copper,24,rot=(90,rng.uniform(-36,38),0))
    # A shelf of bowls and the low line of an old range, with large cool gaps between.
    for j in (-1,0,1):
        x=4.31*j
        block((x,4,.07),(4.29,1.08,1.77),iron,.03)
        for u in range(5):
            disk((x+u*.47-.93,3.41,.72),.143,.111,tin,(90,0,0),16)
        for n in range(3):
            d=.74+n*.81
            for k in range(rng.randint(2,5)):
                lathe('Nested bowl',(x+d,4.1,.97+.081*k),[(.23,0),(.37,.27),(.34,.29),(.21,.033)],light,18)
    far_sky('#465670','#17203e',(.52,'#ffe7d1'),1.93)
    block((0,0,-.17),(8.41,6.81,.31),iron,.051)
    return iron,tin,copper,wood,light


def saucer(at,r,material):
    dish=lathe('Plate',at,[(0,0),(.56*r,0),(.61*r,.023),(.71*r,.038),(r,.144),
        (r,.216),(.79*r,.174),(.72*r,.147),(.61*r,.055),(0,.055)],material,46)
    hoop(V(at)+V((0,0,.191)),r*.892,.016,metal('#494c5b'))
    return dish


def kitchen_bell(at,k=1):
    s=V(at)
    lip=metal('#bd9b57')
    base=metal('#404354')
    tube([s,s+V((0,0,.86))*k],.042*k,lip)
    detail(lathe('Bell',s,[(r*k,z*k) for r,z in [(0,.1),(.67,.08),(.69,.16),(.66,.196),
        (.63,.39),(.55,.55),(.36,.7),(.12,.74),(0,.748)]],lip))
    detail(disk(s+V((0,0,.862))*k,.16*k,.051*k,lip))
    disk(s,.69*k,.135*k,base)


def vapor(point,height,seed,side=1):
    r=Random(37+seed)
    shade=shine('#ffeec6',1.38,.19)
    for j in range(4):
        phase=r.random()*tau
        wide=r.uniform(.03,.14)
        rise=r.uniform(.57,1.18)
        ts=np.linspace(0,1,25)
        path=[V(point)+V((wide*sin(9*t+phase)+side*.31*t,.06*cos(t*5+phase),rise*t))*height for t in ts]
        tube(path,[.001+height*.019*sin(pi*t) for t in ts],shade,7).visible_shadow=False


def sizzle(p,seed,height=.4,hot=False):
    rng=Random(seed)
    brass=solid('#ec820f',.17,.06,glow='#fd930c',power=.687)
    for i in range(4 if hot else 1):
        start=V(p)+V((i*.19,0,0))
        if hot:
            seen=set(bpy.data.objects)
            curling_fire(start,height*1.61,-.172)
            for obj in set(bpy.data.objects)-seen:detail(obj)
        for j in range(9):
            a=rng.uniform(0,tau)
            step=V((cos(a),sin(a),rng.uniform(.13,.94)))
            q=start+step*rng.uniform(.096,.71)*height
            detail(bead(q,(.013,.014,.021),brass,n=7))


def paddle(at,r,tilt):
    p=V(at)
    steel=metal('#a8bed5')
    handle=solid('#271721')
    objs=set(bpy.data.objects)
    block(p,(r*1.11,r*1.29,.036),steel,.045,'Spatula')
    for x in range(-2,3):
        block(p+V((.158*x,-.146,.019))*r,(r*.071,r*.73,.018),handle,.008)
    beam(p+V((0,.44,0))*r,p+V((0,1.94,.26))*r,(.117,.041),steel)
    beam(p+V((0,1.01,.13))*r,p+V((0,2.41,.37))*r,(.24,.21),handle,.047)
    group(set(bpy.data.objects)-objs,p,tilt,'Flipper')


def crumbs(z,count,key,scale=1):
    color=solid('#f3af42',.71)
    fleck=solid('#f6dba7',.71)
    r=Random(key)
    for i in range(count):
        a=r.uniform(0,tau)
        distance=r.uniform(.93,1.69)*scale
        x=distance*cos(a)
        y=distance*sin(a)
        pos=V((x,y,z+r.uniform(.0,.51)**4))
        m=r.uniform(.01,.043)
        o=detail(bead(pos,(m,m*1.46,m*.62),color if i%3 else fleck,n=6))
        o.rotation_euler=(a*.36,a*.71,a)

# The numbers are frame, stage turn, pitch, camera height, roll, lens and starting lift.
shotlist={
 'bun': [(22,19,-8,17,-12,49,.22),(28,-18,13,10,6,38,.07),(19,30,-11,15,7,37,.144)],
 'cheddar':[(19,-31,-8,21,16,41,.045),(26,27,9,16,-13,46,.16),(16,41,18,25,-9,48,.24)],
 'patty':[(15,34,21,19,-21,37,.68),(18,26,8,32,15,44,.46),(12,-18,29,17,15,41,.92)],
 'burger':[(37,35,-7,14,1,43,.072),(43,-27,6,22,15,53,.082),(61,37,2,7,-6,41,.069)],
 'cheeseburger':[(43,-33,-7,4,16,47,.116),(47,27,5,8,-13,35,.089),(63,16,1,17,-9,49,.062)],
 'clubossus':[(86,23,1,4,8,41,.071),(71,-24,3,9,-12,37,.063),(103,31,-4,1,-8,52,.072)]
}


def shift_meal(name,i):
    number=list(shotlist.keys()).index(name)
    t,yaw,tilt,pitch,roll,lens,lift=shotlist[name][i]
    h=hero_at(name,'summon',t,yaw,(0,0,lift),tilt=(tilt,0))
    if name=='bun':
        turn(h,'top2',x=-6 if i==0 else 6,y=9,z=-13)
    if name=='cheddar':turn(h,'cheese2_2',x=13,z=-6)
    if name=='cheeseburger':turn(h,'cheese3_2',x=-11,z=16)
    if name=='clubossus':
        turn(h,'fish6_1',x=11,y=-16)
        turn(h,'top10',x=6,y=3)
    p=points(h)
    top=p[:,2].max()
    mid=V((0,0,top*.5))
    framing([h],1.098 if name!='clubossus' else 1.014,1.35,pitch,roll,lens,
            x=-.021 if i==0 else .009,y=(.05,.061,.12,.081,.107,-.024)[number],look=mid+V((0,-.66,.08)),stop=1.94)
    iron,tin,copper,wood,ceramic=stove(number)
    if number==0:
        # Fresh from the oven. The top half springs up under its own steam.
        paddle((0,0,.068),1.93,(0,-3,9))
        block((0,2,1.26),(6.29,.37,3.83),iron,.12)
        block((0,1.72,.92),(4.91,.4,2.13),solid('#130e1b'),.09)
        for j in range(5):
            sizzle((-1.77+j*.91,1.48,.168),31+j,.46,True)
        vapor((-.44,.57,.63),1.58,11)
        crumbs(.12,67,21)
    if number==1:
        # The wheel and a cut block sit under a heat lamp.
        block((0,0,.033),(3.41,3.29,.061),wood,.071)
        disk((1.21,1.42,.336),1.0,.45,solid('#e6a122'),n=32)
        knife=V((-.76,1.02,.06))
        beam(knife,(-1.97,1.31,1.51),(.41,.083),tin,.019)
        beam((-1.92,1.31,1.49),(-2.6,1.46,2.23),(.24,.16),iron,.052)
        vapor((1,.21,.51),1.2,71)
        crumbs(.091,34,63)
        detail(lamp('SPOT',(.03,.1,4.83),'#ffb320',17,to=(0,0,.5),size=.51,angle=67))
    if number==2:
        # The patty is flipped behind a row of griddle bars.
        for j in range(-7,8):
            block((j*.291,.08,.109),(.113,4.39,.17),iron,.016)
            if j%3==0:sizzle((j*.251,.842,.051),j+99,.97,True)
        paddle((-.19,.21,.38),1.41,(-7,-16,-42))
        sizzle((.02,-1,.29),86,1.12)
        vapor((-.83,.49,.19),1.71,42,-1)
    if number==3:
        saucer((0,0,.008),1.88,ceramic)
        kitchen_bell((1.53,.32,.139),.78)
        for j in range(5):detail(disk((.66+j*.031,-1.21,.14+.05*j),.19,.048,metal('#c8a466')))
        for j in range(3):
            detail(disk((-.95+j*.391,-1.27,.42+j*.49),.128,.021,metal('#dcae48'),(41+j*23,28+j*4,j*61)))
        vapor((.711,-.041,.76),1.97,67)
        crumbs(.14,27,16)
    if number==4:
        saucer((0,0,.006),1.79,ceramic)
        for i in range(9):saucer((0,0,-(i+1)*.084),1.81,ceramic)
        receipts((.22,1.04,1.07),.51)
        # A line of other orders, turning to face the new dish.
        for j in range(-3,4):saucer((j*1.46,2.56,.023),.69,ceramic)
        vapor((-1.06,-.04,.711),1.44,71,-1)
        vapor((1.09,.119,.633),1.16,66)
        crumbs(.23,21,19)
    if number==5:
        saucer((0,0,.008),1.86,ceramic)
        # The pass lamp is pushed aside by the very last layer.
        a=V((.46,.06,top+.012))
        beam(a+V((.21,0,.34)),(2.03,.21,top+2.93),(.048,.051),iron)
        detail(lathe('Crooked lamp',a,[(.712,.16),(.269,.53),(.18,.66),(.045,.91)],copper,36,rot=(0,31,0)))
        detail(disk(a+V((.079,.013,.147)),.67,.031,shine('#ffe26d',2.7),rot=(0,31,0)))
        detail(lamp('POINT',a+V((.14,-.13,.29)),'#ffda88',.91,size=.38))
        for side in [-1,1]:
            hgt=1.61 if side==1 else 1.97
            for j in range(int(hgt*11)):saucer((2.01*side,1.74,.126*j),.717,ceramic)
        crumbs(.18,38,62,1.04)
    body_light(mid,2.91 if number==5 else 2.17,'#ffdd90',key='#fff4db',ev=-1.57)
    detail(lamp('AREA',(1.73,-.85,2.11),'#76cdff',1.43,to=mid,size=1.2))
    return bodies(h)


scenes={name:lambda i,k=name:shift_meal(k,i) for name in shotlist}

def receipts(p,spiral):
    # Punched order chits, no printing on the pictures.
    paper=solid('#fffad1',.73)
    r=Random(872)
    for i in range(6):
        q=V(p)+V(((-1)**i*.98,.33*sin(i*2.2),1.63*i/6))
        step=V((.24*cos(i*4),-.096,.45))
        pts=[]
        for n in range(8):
            t=n/7
            s=q+step*t+V((.03*sin(t*7+i),.063*cos(t*6),.087*sin(spiral*i)))
            pts.extend([s+V((x,.04*sin(i),.013)) for x in (-.108,.108)])
        mesh(pts,[(j,j+1,j+3,j+2) for j in range(0,14,2)],paper,False,'Ticket')


def order(i):
    # Three portions delivered at once by a cascade of flying plates.
    actors=[]
    for n,(key,x,y,z,theta) in enumerate([
        ('cheddar',-.63,.44,2.55,-23),('patty',.42,.13,1.28,16),('bun',-.38,-.32,.06,-7)]):
        h=hero_at(key,'idle',13,-24+n*28,(x,y,z+.061),.671,tilt=(4,theta*.11))
        actors.append(h)
    rise,roll,lens=[(16,9,44),(7,-11,41),(18,-19,52)][i]
    framing(actors,1.039,1.35,rise,roll,lens,y=.019,look=joint(actors[1],'hips'),stop=2.3)
    stove(2)
    for h in actors:
        q=points(h).min(0)
        center=(q+points(h).max(0))*.5
        saucer((center[0],center[1],q[2]-.057),1.036,solid('#eff3ff'))
    kitchen_bell((.912,-1.023,.061),.86)
    receipts((0,1,.6),1.81)
    body_light((0,0,1.64),2.74,'#ffc369',ev=-1.6)
    return bodies(*actors)


def assemble(i):
    # In the same counter space, every named part is still readable.
    a=hero_at('cheeseburger','summon',[26,31,34][i],23,(0,0,.099))
    framing([a],1.06,1.326,18,-13,46,y=.05,look=joint(a,'meat2'),stop=2.3)
    stove(4)
    saucer((0,0,.014),1.71,solid('#eef6f4'))
    paddle((-1.44,1.12,1.36),.97,(19,-21,73))
    vapor((-.22,.09,.28),2.37,12)
    receipts((.27,1.42,.46),.81)
    crumbs(.107,43,11)
    body_light((0,0,1.6),2.61,'#ff9d26',ev=-1.58)
    return bodies(a)


def return_layers(i):
    if i>=3:return cleave(i-3)
    # A different action from Cook. Three portions move apart above a divided worktop.
    actors=[]
    for n,(key,x,y,tilt) in enumerate([('bun',-.61,.75,7),('patty',.67,.32,31),('cheddar',.04,-.718,16)]):
        a=hero_at(key,'idle',1,29+61*n,(x,y,[1.21,.63,.104][n]),.591,tilt=(tilt,-7*n))
        actors.append(a)
    framing(actors,1.114,1.43,[38,46,20][i],[7,-15,-18][i],47,y=.071)
    _,tin,_,wood,_=stove(5)
    for a in actors:
        q=points(a)
        center=(q.max(0)+q.min(0))*.5
        block((center[0],center[1],.026),(1.23,1.03,.068),wood,.011)
    # Three tines of table light follow the ingredients back to their boards.
    for j,h in enumerate(actors):
        c=joint(h,'hips')
        to=V((-.09,.1,.092))
        stroke(to,c+V((-.39+.43*j,-.72,1.06)),c,.029,shine('#ffdd74',3.11))
    paddle((-.81,-.25,.073),.792,(-21,7,61))
    crumbs(.107,35,43)
    body_light((0,0,1),2.52,'#ffe498',ev=-1.63)
    return bodies(*actors)


def corner(i):
    if i>=3:return corner_shop(i-3)
    # As the lunch bell rings the entire grill comes alight.
    h=hero_at('clubossus','idle',23,13,(0,.95,.014),.63)
    framing([h],.821,1.18,[15,21,6][i],[7,-12,-6][i],42,y=.148,look=joint(h,'fish6'),stop=2.11)
    _,_,_,_,light=stove(5)
    saucer((0,.95,.008),1.21,light)
    for x in range(-6,7):
        p=(x*.261,-.75,.08)
        block(p,(.089,1.02,.18),metal('#332a29'))
        if x%2:sizzle(p,x+88,.79,True)
    kitchen_bell((-.503,-.156,.134),.81)
    for j in range(4):saucer((1.29,.26,j*.132),.49,light)
    receipts((.11,.67,1.37),.48)
    body_light((0,0,1.32),2.09,'#ffaa3e',ev=-1.51)
    return bodies(h)



def corner_shop(i):
    # The whole block gets the boost. The roof figure is a model of the original dish.
    topper=hero_at('burger','idle',43,9,xyz=(0,.11,2.69),scale=.92)
    place(topper,0,0,2.88)
    wall=patina('Baked brick','#432135','#834e35',3,.86)
    grid=metal('#565662')
    shade=solid('#221c2c')
    splash=shine('#ffcb51',1.9)
    spill=shine('#ff8110',2.6)
    stone=theater()
    block((0,0,1.36),(2.87,2.55,2.71),wall,.051)
    # Bay windows light up in sequence.
    for j in range(2):
        for k in [-1,1]:
            for n in range(5):
                c=(n-2)*.531
                for level in [0,1]:
                    p=(c,k*1.301,.63+1.17*level) if j==0 else (k*1.461,c,.63+1.17*level)
                    width=(.447,.113,.791) if j==0 else (.116,.452,.791)
                    detail(block(p,width,splash if n%2 else spill,.024))
    for j in [0,1]:
        for s in (-1,1):
            for n in range(13):
                x=(n-6)*.236
                m=solid('#ff6f39') if n%2==0 else solid('#ffeebc')
                if j==0:p=(x,s*1.526,1.17)
                else:p=(s*1.68,x,1.17)
                detail(block(p,(.237,.56,.066) if j==0 else (.56,.235,.066),m,.018,
                    'Striped awning',(-s*17,0,0) if j==0 else (0,s*17,0)))
    for z in (1.29,2.59,2.727):
        detail(block((0,0,z),(3.11,2.92,.071),metal('#e6b543')))
    saucer((0,0,2.76),1.37,grid)
    for n in range(-14,15):
        for j in range(-4,6):
            block((n*.51,j*.96,-.083),(.5,.947,.147),stone,.008)
        if abs(n)>3:
            height=3.57+.82*sin(n*8.43)
            block((n*1.25,5.61,height*.5),(1.22,2.1,height),shade)
    for j in [-1,1]:
        for k in range(4):
            p=V((j*1.633,1.36-.73*k,.073))
            q=p+V((j*1.321,-.03,0))
            u=q+V((j*.73,-2.29,.013))
            detail(tube([p,q,u],.027,spill,6))
            detail(lamp('POINT',q+V((0,0,.16)),'#f78936',.387,size=.14))
        for n in range(5):
            p=V((.28*j+.19*n*j,-1.37,.051))
            detail(tube([p,p+V((.06*j,-1.51,.041)),p+V((.97*j,-3.26,.039))],.021,splash,8))
    cam=camera([(-4.3,-7.4,2.2),(5.7,-7.81,3.66),(-4.3,-6.4,.78)][i],(0,0,1.79),lens=42,roll=[4,-9,11][i])
    cam.data.sensor_fit='HORIZONTAL'
    for side in [-1,1]:
        for i in range(3):
            block((side*(2.8+i*.92),2.6+i*.48,.84+i*.38),(1.24,1.63,2.0+i*.89),stone)
    body_light((0,0,2.38),3.44,'#ffc421',ev=-1.31)
    detail(lamp('AREA',(0,-2.157,.91),'#ffa323',2.44,to=(0,-2.84,0),size=2.31))
    return bodies(topper)


def cleave(i):
    # Freeze an actual disassembly. The blade points into the gap between the pieces.
    h=hero_at('cheeseburger','apart',[17,22,13][i],-19,tilt=(6,16))
    p=points(h)
    c=V((p.max(0)+p.min(0))*.5)
    framing([h],.943,1.324,[14,-6,21][i],[7,-14,21][i],41,x=.03,y=.062,look=c,stop=2.02)
    _,tin,_,wood,white=stove(2)
    block((0,.34,-.04),(4.33,3.21,.139),wood,.029,'Cutting board')
    a=c+V((0,-.41,.24))
    # A cleaver's single broad face catches the light.
    blade=detail(block(a+V((-.51,0,0)),(1.76,.054,.42),tin,.026,'Blade',(0,16,-8)))
    detail(block(a+V((.631,-.157,-.182)),(.63,.119,.149),solid('#4f1b2c'),.02,'Grip',(0,16,-8)))
    burst(a,(.1,0,.21),shine('#ffde62',3.9),.17,.81,15)
    crumbs(.082,68,72)
    body_light(c,2.71,'#ffd86a',ev=-1.41)
    return bodies(h)+[blade]

scenes.update({'field_kitchen':corner,'way_kitchen':return_layers,'make_kitchen':assemble,'sign_kitchen':order})
