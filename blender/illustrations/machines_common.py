"""A spell for the front line and a spell for whatever is hiding behind it."""
from .machines_bench import *
from art_signs import card_back


def hall(seed):
    dark=patina('Cut slate','#172036','#586478',3,.48,.23,(1.63,.42,.89),.066)
    edge=patina('Broken marble','#536377','#c4c6ca',4,.59,.1,(1.35,.57,1.82),.057)
    grout=solid('#0c1722',.841,.07)
    far_sky('#45546d','#161932',(.526,'#cfdded'),1.69)
    rand=Random(seed)
    block((0,0,-.36),(32,32,.37),grout)
    for i in range(-5,6):
        for j in range(-4,8):
            x,y=i*1.94+(.48 if j%2 else -.48),j*1.27
            block((x,y,-.122),(1.918,1.25,.24),dark if rand.random()<.86 else edge,.036)
    for side in [-1,1]:
        for i in range(5):
            x=side*(2.61+.76*i)
            y=1.94+1.31*i
            z=rand.uniform(1.52,5.36)
            block((x,y,z*.5),(.743,.93,z),dark,.069,rot=(3,side*5,0))
            for j in range(3):
                block((x,y,j*.21+.23),(.93,.94,.184),edge,.027)
    return dark,edge,grout


def crack(p,q,step,energy,stone,seed):
    rand=Random(seed)
    p,q=V(p),V(q)
    z=V((0,0,1))
    normal=(q-p).cross(z).normalized()
    path=[]
    for i in range(10):
        t=i/9
        path.append(p.lerp(q,t)+normal*step*rand.uniform(-.46,.46))
    tube(path,[step*(1-u*.96)*.34 for u in np.linspace(0,1,10)],stone,6)
    detail(tube([v+z*.021 for v in path],[step*(1-u*.992)*.092 for u in np.linspace(0,1,10)],energy,6))


def storm(n):
    """A golden needle catches a single face-down spell before its turn."""
    angle,tilt,roll,rise,lens=[
        (39,.33,-9,32,44),(-27,-.46,11,34,43),(-32,.15,19,49,39),
        (26,.33,16,23,46),(21,.34,-7,37,46),(33,.41,-1,32,42),
        (-34,-.49,1,37,46)][n]
    stone,ash,gap=hall(13)
    blue=shine('#5c9bff',7.42)
    ink=shine('#ffdd7c',9.44)
    gold=patina('Storm gold','#a94906','#ffe289',4,.27,.71,(.85,.73,2.81),.006)
    card=card_back((0,-.14,.022),3.21,(0,0,angle))
    start=set(bpy.data.objects)
    p=V((0,-.14,.044))
    direction=V((tilt,.11,1)).normalized()
    q=p+direction*3.73
    # The needle eye has a real opening, with a narrow blue discharge threaded through it.
    stick=detail(lathe('Needle',p,[(0,-.12),(.035,.16),(.115,2.91),(.11,3.41),(.07,3.56),(0,3.62)],gold,24))
    stick.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
    eye=detail(loop(q,.215,.354,.073,gold))
    if n>=3:group([eye],q,(-6,tilt*51,0),'Needle eye')
    else:eye.rotation_euler=Euler((-.11,D(tilt*51),0))
    point=detail(disk(p,.128,.076,ink))
    parts=[card,stick,eye,point]
    framing([{'body':parts}],1.05,1.436,rise,roll,lens,look=p+direction*1.64,stop=4.13)
    for s in [-1,1]:
        a=q+V((s*1.41,.52,2.41))
        bolt(a,q,'#519dff',.025,14,.917,2,28+s,14)
        b=direction*1.464+p
        bolt(q,b,'#8386ff',.021,11,.719,1,32+s,14)
        bolt(b,p,'#518bff',.026,17,.673,1,61+s,16)
    for o in set(bpy.data.objects)-start:detail(o)
    burst(p,(.072,.044,.19),ink,.114,1.91,31,48)
    flood(p+V((0,0,.27)),.391,'#ffce46')
    flood(q,.458,'#397cff')
    flood(p+direction*1.45,.316,'#87c2ff')
    detail(glint(p+V((0,-.037,.011)),.421,ink,angle=13))
    for i in range(7):
        a=tau*i/7+.143
        end=p+V((3.6*cos(a),3.6*sin(a),-.03))
        crack(p,end,.092,blue,gap,i+17)
    rubble((0,-.14,.11),.103,1.23,.779,ash,26,16)
    body_light((0,0,1.73),3.54,'#627fff',key='#fff3d3',ev=-1.23)
    return parts


def starburst(mid,r,slant):
    """Eight two-faced crystal points, the lowest one locked to the point of impact."""
    center=V(mid)
    glow=shine('#ffa217',6.47)
    facets=[metal('#ffd458',.23),metal('#cc6c06',.41),metal('#ffefb3',.34),
            solid('#da6908',.32,.46,glow='#ff9512',power=.39)]
    axis=V((0,-1,.46)).normalized()
    a0=V((1,0,0))
    b0=axis.cross(a0).normalized()
    start=set(bpy.data.objects)
    for j in range(8):
        a=tau*j/8+D(slant)
        u=cos(a)*a0+sin(a)*b0
        v=u.cross(axis)
        foot=center+u*(r*.271)
        tip=center+u*r
        edges=[foot+v*(r*.254),center+axis*(r*.354),foot-v*(r*.254),center-axis*(r*.312)]
        for i in range(4):
            detail(mesh([edges[i],tip,edges[(i+1)%4]],[(0,1,2)],facets[(i+j//3)%4],
                        False,'Star facet'))
        detail(tube([edges[1],tip],[r*.017,.002],glow,5))
    detail(bead(center+axis*r*.33,r*.161,shine('#ffdc55',8.56),n=8))
    return list(set(bpy.data.objects)-start)


def ruin(n):
    """The leading crystal of a fallen star has just punched through the turret."""
    yaw,rise,roll,lens,sign=[
        (39,27,-19,42,-1),(-43,19,18,43,1),(-32,43,-11,44,1),(26,16,-13,41,-1),
        (36,27,-3,42,-1),(-33,19,-6,42,1),(-22,36,9,44,1)][n]
    h=hero_at('bastigon','defend',29,yaw,scale=.67,angles=[('turret',0,0,sign*17)])
    stone,ash,gap=hall(15)
    p=edge_point(h,'turret',(.21*sign,0,1))
    ray=V((.35*sign,.31,1)).normalized()
    mid=p+ray*(.88 if n<3 else 1.12)
    star=starburst(mid,1.11 if n<3 else 1.33,-sign*16)
    framing([h,{'body':star}],1.114,1.37,rise,roll,lens,y=-.047,look=p,stop=2.56)
    hot=shine('#ffcf37',8.84)
    if n<3:
        for i in range(5):
            v=V(((i-2)*.26,.087*i,0))
            a=mid+v
            stroke(a,a+ray*2+v*.46,mid+ray*(5.21+i*.39)+v,.079+.041*(i%2),hot)
    else:
        toe=mid+V((0,.27,-.11))
        for i in range(11):
            v=V((cos(i*1.78),.35+sin(i*1.19)*.27,.09))
            mat=shine('#ff7915' if i%3 else '#ffe13f',4.36,.88)
            a=toe+v*.41
            feather_paths([a,a+ray*.97+v*.14,a+ray*1.41-v*.15,
                       a+ray*2.03+v*.081,a+ray*(2.56+.19*i)-v*.26],.121+.031*(i%4),mat)
    detail(glint(p+V((0,-.19,.23)),.731,hot,angle=-13))
    burst(p,(.11,-.17,.32),hot,.24,2.1 if n<3 else 1.24,36,31)
    rubble(p,.174,1.26,1.33,stone,27,15)
    for s in [-1,1]:
        vapor(p,(s*.86,.91,1.79),.674,seed=41+s)
        rubble((s*1.24,-.51,.05),.21,.927,.51,ash,11,15+s)
    flood(p+ray*.176,1.73,'#ff951a',.41)
    flood(mid+V((-.31,-.88,.04)),.63,'#ffcd4b')
    body_light((0,0,1.64),4.13,'#658cde',key='#fff4d8',ev=-1.17)
    return bodies(h)+star


scenes={'smite':ruin,'bolt':storm}
