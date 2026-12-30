"""Neon Rooftops. In each district the same man is seen wearing a different face."""
from .studio import *
from .wilds_stage import actor


def flags(p,k,fabric,shaft,n,turn):
    r=Random(n)
    p=V(p)
    a=p+V((0,0,k*1.27))
    beam(p,a,(.033,.033),shaft)
    verts=[]
    for j in range(34):
        t=j/33
        x=sin(t*7.39+n*13.5)
        for s in (-1,1):
            c=a+V((turn*t*.94,.193*x*t,-.135*(1+s)+.095*t*x))*k
            verts.append(c)
    o=mesh(verts,[(j,j+1,j+3,j+2) for j in range(0,66,2)],fabric,False,'Veering banner')
    detail(o)
    detail(tube(verts[::2],k*.004,shine('#ffc5cd',2.1),5))


def city_glass(n,open_edge=False):
    r=Random(836+n)
    steel=metal('#223458')
    neon=shine('#fb4991',2.03)
    window=shine('#b6cefc',2.16)
    ledge=patina('Concrete shelters','#303047','#6c687c',6,.51,.077,(3,2,1),.056)
    floor=patina('Wet stone','#091134','#363957',5,.197,.251,(2,.91,.316),.009)
    tower=solid('#091733',.51)
    far_sky('#502740','#141c47',(.5,'#8d95af'),1.41,depth=124)
    for layer in range(3):
        for j in range(-9,10):
            x=j*(2.34+layer*.31)+r.uniform(-.382,.382)
            y=4.63+5.71*layer+r.uniform(.15,1.92)
            w=r.uniform(1.12,2.16)
            z=r.uniform(1.86,7.64)+.66*layer
            if abs(j)<2:z-=2.43
            p=V((x,y,z))
            mat=[tower,ledge,steel][r.randrange(3)]
            block(p+V((0,0,-7)),(w,w*.91,14),mat,.035)
            block(p+V((0,0,.073)),(w*.73,w*.639,.24),steel)
            if j%3==0:
                sock=p+V((.28,0,r.uniform(.74,1.84)))
                tube([p,sock],.029,steel,5)
                bead(sock,(.056,.056,.078),window)
            verts,faces=[],[]
            for h in range(24):
                start=p+V((-.4*w,-.464*w,-.381*h-.26))
                for u in range(6):
                    if r.random()>.43:continue
                    b=start+V((u*w*.135,0,0))
                    i0=len(verts)
                    verts.extend([b+V((xx*w,0,zz)) for xx,zz in [(0,0),(.088,0),(.088,.17),(0,.17)]])
                    faces.append(tuple(range(i0,i0+4)))
            mesh(verts,faces,window,False,'Occupied windows')
    # Three lines of infrastructure, cables hanging in their own catenaries.
    for j in (-1,1):
        for i in range(5):
            start=V((j*3.31,1.13,i*.13+2.59))
            finish=V((-.61*j,6.56,i*.19+2.33))
            tube(path_curve(start,(start+finish)*.5-V((0,0,.91)),finish),.013,steel,6)
    block((0,-1.3,-.254),(8.81,4.27,.465),ledge,.041)
    for j in range(7):
        for i in range(7):block((1.136*(i-3),.431-.66*j,-.034),(1.13,.652,.064),floor,.004)
    edge_y=.61 if open_edge else 1.026
    block((0,edge_y,-.021),(8.35,.16,.165),steel,.008)
    for side in [-1,1]:
        if not open_edge:
            mid=V((side*1.815,.91,0))
            block(mid,(1.33,.4,.418),ledge,.022)
            detail(block(mid+V((0,-.205,.12)),(1.26,.019,.033),neon))
            detail(lamp('POINT',mid+V((0,-.35,.18)),'#f10e68',.064,size=.231))
            for j in (.26,.63):
                beam(mid+V((j,0,.16)),mid+V((j,0,1.13)),(.048,.045),steel)
            beam(mid+V((-.62,0,1.13)),mid+V((.71,0,1.13)),(.055,.056),steel)
        for i in range(17):
            p=V((r.uniform(.74,1.93)*side,r.uniform(-.46,.847),.009))
            slab(p,r.uniform(.021,.13),r.uniform(.026,.114),i,ledge)
    return steel,ledge,neon


def gust(p,k,side,mat,up=.134):
    for j in range(3):
        v=p+V((-.16*side,.042,.131*j))*k
        a=v+V((2.43*side,.743,up))*k
        b=v+V((.429*side,.066,-.486+up))*k
        stroke(a,b,v,.029 if j==1 else .008,mat)


def splinters(c,k,sign,stone,seed):
    r=Random(seed+37)
    for j in range(34):
        s=k*r.uniform(.016,.079)
        p=c+V((sign*r.uniform(.09,1.124),r.uniform(-.48,.92),r.uniform(.014,.68)))*k
        slab(p,s,r.uniform(.54,1.36)*s,seed+j,stone)


def cloak_key(p,s=1):
    hot=shine('#ff2c77',3.08)
    detail(lamp('POINT',p+V((0,-.24,.019)),'#ff2979',.117*s*s,size=.17*s))
    return hot


takes={
'masquerin':[('summon',42,24,-8,-16),('attack',28,-23,7,22),('summon',51,-22,13,15),('summon',54,-17,1,-11),('idle',6,-8,-7,9)],
'galerin':[('attack',20,-24,13,-9),('attack',27,-7,7,16),('summon',48,26,-8,-19),('summon',48,-21,12,11),('attack',18,35,-4,-7),('attack',28,-51,21,-17)],
'cinderin':[('attack',32,33,-6,-16),('attack',35,-38,7,16),('attack',24,57,21,-11),('attack',32,68,-9,1),('attack',29,-72,7,16),('attack',33,51,4,-12),('attack',34,-61,4,4),('attack',33,62,7,-6),('attack',31,-39,13,-14)],
'murarin':[('attack',18,36,6,18),('defend',24,-25,-8,-16),('summon',49,24,19,-9),('attack',30,37,9,15),('defend',18,-24,11,-13),('attack',27,-34,-4,-11)],
'lancerin':[('attack',29,23,7,21),('attack',15,-31,2,-11),('attack',31,-37,-4,-21),('attack',27,-27,-2,24),('attack',29,-31,14,-21),('attack',31,-57,7,-13)],
'aurorin':[('attack',27,24,-7,-9),('attack',32,-29,17,19),('attack',39,24,3,-15),('attack',33,7,-3,21),('attack',26,-46,11,-8),('attack',30,-18,3,11),('attack',41,-48,5,-17),('attack',29,51,3,14),('attack',37,43,11,-9)]
}


def guardian(key,i):
    n=list(takes).index(key)
    clip,t,yaw,rise,roll=takes[key][i]
    sign=1 if yaw>0 else -1
    h=actor(key,clip,t,yaw,(0,0,[.014,.193,.011,.014,.09,.009][n]))
    turn(h,'head',x=(-6,7,0,6,0,7)[n],z=-yaw*.19)
    if i>=3:
        if n==1:
            turn(h,'upper.R',x=17,y=13)
            turn(h,'upper.L',x=-15,y=-9)
            turn(h,'ar_fanL',y=-19,z=6)
            turn(h,'ar_fanR',y=23,z=-9)
            turn(h,'head',x=8,z=-19*sign)
        if n==2:turn(h,'head',z=-sign*22)
        if n==3:turn(h,'head',x=9,z=-sign*16)
        if n==4:turn(h,'head',x=-13,z=23)
        if n==5:
            turn(h,'capea1',x=-13,y=14)
            turn(h,'capeb1',x=-22,y=13)
            turn(h,'capec1',x=-24,y=23)
            turn(h,'head',x=9,z=-sign*12)
            if i>=6:
                turn(h,'ar_sword',x=-11,y=17*sign,z=-13*sign)
                turn(h,'fore.R',x=8,y=14)
    mask=joint(h,'head',.344)
    c=joint(h,'chest',.47)
    framing([h],1.056 if i>=3 else 1.109,1.361,rise,roll,34 if n in (1,4) else 41 if i<3 else 52,y=.012,look=mask,stop=2.34)
    steel,stone,pink=city_glass(n,n in (1,2,4))
    logo=joint(h,'clasp')
    accent=cloak_key(logo)
    if n==0:
        for j in range(6):
            p=joint(h,'mask'+str(j))
            if (p-c).length<3.271:
                stroke(p,p+V((.193*(-1)**j,.33,.24)),c,.009,accent)
                detail(lamp('POINT',p+V((0,-.16,.084)),'#f71a66',.09,size=.21))
    if n==1:
        for side in ('R','L'):
            p=farthest(h,'ar_fan'+side)
            d=1 if p.x>0 else -1
            gust(p,.71,-d,shine('#57ecff',3.11),.23*d)
        for j in range(-1,2):flags((1.34*j,1.34,.086),1.58,solid('#aa205f'),steel,j,-sign)
    if n==2:
        bow=joint(h,'ar_bow')
        arrow=joint(h,'hand.L',.38)
        p=attachment(h,'ar_bow')
        for pick in (np.argmax,np.argmin):
            tip=V(p[pick(p[:,2])])
            detail(tube([tip,arrow],.006,shine('#ffe4c2',2.31),5))
        direction=(bow-arrow).normalized()
        q=bow+direction*.36
        beam_glow(arrow,q,.023,'#fb4481')
        burst(q,direction*.46,shine('#ffca50',3.6),.077,.266,16)
        detail(lamp('POINT',q,'#ff7113',.27,size=.18))
        for j in range(6):
            x=j-2.5
            at=V((.53*x,1.931-.12*j,.611))
            block(at,(.382,.391,1.17),stone,.021)
            detail(disk(at+V((0,0,.57)),.124,.04,shine('#ff7949',2.967)))
    if n==3:
        a=joint(h,'ar_gate.L',.26)
        b=joint(h,'ar_gate.R',.26)
        join=(a+b)*.5
        for j in (range(-3,4) if i<3 else (-2,1)):
            end=join+V((.11*j,-.37,.36+j*.167))
            begin=V((-sign*1.65,-2.167,end.z+.723))
            if i>=3:
                join=V(attachment(h,'ar_gate.L').mean(0))
                end=join+V((-.146*sign*j,-.037,j*.29))
                begin=end+V((2.13*sign,-.38,1.06+j*.15))
            stroke(begin,begin.lerp(end,.63),end,.006 if i>=3 else .017,shine('#ffbf3f',4.74))
            burst(end,(0,-.6,.13),accent,.036,.23,7,127+j)
        splinters(join,.67,-1,stone,18)
    if n==4:
        tip=farthest(h,'ar_lance')
        for j in range(2):
            bolt(tip,tip+V((.55+j*.083,.43,2.83)),'#d388ff',r=.011,power=6.1,seed=19+j)
        burst(tip,(0,0,0),shine('#f7d9ff',2.8),.034,.44)
        detail(lamp('POINT',tip,'#bc41ff',.537,size=.241))
        gust(c,.91,-sign,pink)
    if n==5:
        point=farthest(h,'ar_sword')
        guard=joint(h,'ar_sword')
        for j in range(4 if i<3 else 1):
            start=mask+V((sign*1.93,.78,1.71-.09*j))
            stroke(start,c+V((-sign*2.311,-1.9,1.71-.1*j)),point,.013 if j else .053,pink)
        beam_glow(guard,point,.009,'#ff2b78')
        if point.z<.5:splinters(point,1.03,sign,stone,257)
        burst(point,(0,0,0),shine('#ffbee4',4.1),.037,.37,17)
    body_light(c,2.52,'#ff44d2',key='#ffe7e5',ev=-1.186)
    return bodies(h)


scenes={key:(lambda i,k=key:guardian(k,i)) for key in takes}


def opening(h,keys,mode):
    """Use a subset of a skin for the discarded equipment and the wall of masks."""
    import bmesh
    skin=[]
    for obj in h['body']:
        ids={g.index for g in obj.vertex_groups if g.name.startswith(keys)}
        kill=[v.index for v in obj.data.vertices if any(w.group in ids and w.weight>.49 for w in v.groups)==mode]
        if kill:
            joined=bmesh.new()
            joined.from_mesh(obj.data)
            joined.verts.ensure_lookup_table()
            bmesh.ops.delete(joined,geom=[joined.verts[j] for j in kill],context='VERTS')
            joined.to_mesh(obj.data)
            joined.free()
        if len(obj.data.polygons):skin.append(obj)
    if not skin:raise RuntimeError('No parts attached to '+str(keys))
    h['body']=skin
    refresh()
    return h


def downed(key,slot,p,yaw,lean,k=.91):
    # Plant a dropped prop tip-first by its longest line.
    h=opening(actor(key,'idle',6,yaw,scale=k),slot,False)
    p0=joint(h,slot)
    point=farthest(h,slot)
    along=point-p0
    a=V((lean,.116,-1)).normalized()
    adjust(h,slot,along.rotation_difference(a).to_matrix())
    tip=farthest(h,slot)
    move(h,p-tip)
    return h


def night_watch(i):
    # The tower gutters and the blades have been dug into the ledge in the likeness of headstones.
    h=actor('masquerin','summon',[36,32,41][i],[16,-22,18][i],(.12,.039,.06))
    opening(h,'mask',True)
    place(h,.056,.162,.03)
    weapons=[downed('aurorin','ar_sword',V((-.89,.1,-.32)),16,-.083,.71),
             downed('lancerin','ar_lance',V((.87,.16,-.19)),-42,.21,.73)]
    for part in weapons:
        for obj in part['body']:
            for slot in obj.material_slots:slot.material=metal('#44496c')
    at=joint(h,'chest',.41)
    framing([h]+weapons,1.11,1.37,[3,-7,16][i],[8,-11,-14][i],42,y=.049,look=at,stop=3.48)
    steel,stone,neon=city_glass(3)
    for j,p in enumerate(weapons):
        g=joint(p,['ar_sword','ar_lance'][j])
        v=g.copy()
        v.z=.043
        trace=V((0,0,.14))
        hot=shine('#ff5094',3.57)
        for t in range(3):
            q=at+V((0,-.31,.09*t))
            stroke(v+trace*t,q+V(((1 if j==0 else -1)*.55,.21,-.42)),q,.018 if t==0 else .006,hot)
        burst(v,(0,0,.41),hot,.14,.57,11)
    cloak_key(at,2.31)
    body_light(at,2.51,'#ff54ac',ev=-1.27)
    return bodies(h,*weapons)


def second_face(i):
    key=['galerin','aurorin','cinderin'][i]
    h=actor('masquerin','attack',31,-34,(-.52,.59,.083))
    opening(h,'mask',True)
    place(h,-.52,.24,.083)
    r=actor(key,'summon',[54,43,47][i],[19,28,36][i],(.476,.12,.098))
    a=joint(h,'clasp')
    b=joint(r,'clasp')
    center=a.lerp(b,.46)
    framing([h,r],1.114,1.37,[7,-6,11][i],[16,-11,12][i],43,y=.031,look=center,stop=4.01)
    steel,stone,pink=city_glass(42,True)
    # A reflected step joins the two forms through the leading edge of the old cape.
    for k in range(6):
        t=k/5
        shift=V((.18*sin(t*pi),.241,.69-t*1.41))
        stroke(a+shift,center-V((.05,.91-.12*k,-.81*t)),b+shift,.011 if k!=3 else .042,pink)
    eye=V((center.x,center.y-.41,.81))
    burst(eye,(0,0,.27),shine('#fff3d1',3.41),.083,.48,21)
    cloak_key(eye,2.39)
    body_light(center,2.68,'#ff319e',ev=-1.28)
    return bodies(h,r)


def gallery(i):
    # Its own six concrete masks, completely separated from the idle drift above the actor.
    spare=opening(actor('masquerin','idle',[18,44,70][i],0),'mask',False)
    h=opening(actor('masquerin','idle',24,[-31,11,-16][i],scale=.73),'mask',True)
    place(h,.07,.212,.072)
    for j in range(6):
        name='mask'+str(j)
        q=joint(spare,name)
        t=pi*(j+.053)/5.1
        p=V((1.14*cos(t),-.13+.184*sin(t),1.14+.98*sin(t)))
        adjust(spare,name,Matrix.Rotation((-.35 if i!=1 else -.13)*cos(t),3,'Y'))
        joint_v=V(attachment(spare,name).mean(0))
        rig=spare['rig']
        b=bone(spare,name)
        b.matrix=rig.matrix_world.inverted()@Matrix.Translation(p-joint_v)@rig.matrix_world@b.matrix
        refresh()
    at=joint(h,'clasp')
    framing([h,spare],1.113,1.33,[7,-6,22][i],[12,-11,3][i],42,y=.029,look=at,stop=3.34)
    steel,stone,neon=city_glass(49)
    for j in range(6):
        p=V(attachment(spare,'mask'+str(j)).mean(0))
        a=p+V((0,.2,-.063))
        stroke(a,at+V((.38*p.x,.12,.32)),at,.008 if j!=i else .031,neon)
        if j==i:detail(lamp('POINT',p+V((.09,-.32,.09)),'#ffcd71',.28,size=.146))
    body_light(at,2.37,'#ff5ac4',ev=-1.14)
    return bodies(h,spare)


def moonglass(i):
    h=actor('masquerin','idle',17,159,scale=.59)
    opening(h,'mask',True)
    place(h,.339,-.34,.191)
    steel,stone,pink=city_glass(19,True)
    for s in (-1,1):flags((2.34*s,.71,-.1),1.47,solid('#9b104b'),steel,12+s,-1)
    roof=V((0,-.23,.09))
    # An oversized reflecting sign carries the silhouette of the chosen mask across the district.
    floating=opening(actor('masquerin','idle',32,21,scale=4.7),'mask1',False)
    place(floating,0,3.26,.73)
    beacon=V(attachment(floating,'mask1').mean(0))
    camera([(-.711,-3.563,1.07),(1.7,-3.67,2.11),(-1.48,-3.65,2.28)][i],
           (.21,1.126,1.44),lens=[35,34,33][i],roll=[-9,12,6][i])
    for j in range(6):
        p=V((-.116-.029*j,-.39,-.023))
        a=V((p.x,0,.034))
        b=V((-.41+.18*j,2.31,.213))
        stroke(a,b,beacon+V((.063*j,-.16,0)),.026 if j==3 else .009,pink)
    cloak_key(beacon,3.1)
    body_light(roof+V((.1,1.067,1.44)),3.57,'#f82e93',ev=-1.32)
    return bodies(h,floating)


scenes.update({'sign_hero':night_watch,'make_hero':second_face,'way_hero':gallery,'field_hero':moonglass})
