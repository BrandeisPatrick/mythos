"""Vault of Ages and Curtain of Dusk. The count and the effect are the picture."""
from .studio import *
from art_spells import leafcard,picture


def vault(q,r):
    q=V(q)
    iron=patina('Tempered steel','#0c1322','#535366',5,.36,.667)
    bronze=metal('#c68635')
    coin=metal('#ffb92c')
    stone=patina('Vault stones','#271c32','#554466',3,.751,.076,(.68,.673,2.173),.11)
    for row in range(-4,5):
        for col in range(-4,5):
            p=q+V((.676*(col+.5*(row%2)),.403,.513*row))*r
            block(p,(.668*r,.336*r,.499*r),stone,r*.019)
    # An open door, seen edge-on. The interior has its own amber light.
    disk(q+V((0,.122*r,0)),r,.09*r,metal('#833815'),(90,0,0),n=64)
    detail(disk(q+V((0,.059*r,0)),r*.805,.034*r,shine('#ffac43',1.851),(90,0,0),n=64))
    for radius,tube_width,mat in [(1.03,.113,iron),(.961,.038,bronze),(.811,.076,bronze)]:
        detail(hoop(q,radius*r,tube_width*r,mat,(90,0,0),n=64))
    for n in range(22):
        a=n*tau/22
        v=V((cos(a),-.172,sin(a)))*r
        detail(bead(q+v,.052*r,bronze,n=9))
        a=n*tau/22+.067
        v=V((cos(a),-.116,sin(a)))*r
        beam(q+v*.714,q+v*.873,(.047*r,.063*r),iron)
    hinge=q+V((-.942,-.17,0))*r
    cover=hinge+V((-.251,-.891,0))*r
    detail(disk(cover,r*.876,.211*r,iron,(90,0,74),n=56))
    detail(hoop(cover+V((.09,-.031,0))*r,.871*r,.043*r,bronze,(90,0,74)))
    detail(disk(cover+V((.097,-.013,0))*r,.154*r,.344*r,bronze,(90,0,74)))
    disk(hinge,.126*r,1.11*r,iron)
    rng=Random(317)
    for j in range(74):
        x=rng.uniform(-.641,.641)
        p=q+V((x,rng.uniform(-.123,.023),-.714+rng.uniform(.043,.249)+.31*x*x))*r
        detail(disk(p,.077*r,.013*r,coin,(rng.uniform(-12,74),rng.uniform(-51,33),0),n=13))
    detail(lamp('AREA',q+V((0,-.461,0))*r,'#ff9e22',r*r*1.493,to=q,size=r*1.291))
    block(q+V((0,-1.171,-1.251))*r,(9*r,7*r,.236*r),iron)


def two_cards(i):
    clip,t,yaw,rise,roll,lens=[('summon',24,27,-2,-17,39),('attack',17,-26,11,14,46),
        ('summon',31,-19,13,-11,39),('attack',21,28,8,-17,42),
        ('summon',26,15,9,-21,37),('attack',21,-23,8,26,41),('summon',24,-33,19,12,43),
        ('summon',24,12,3,-17,39),('summon',21,-16,5,14,47),('attack',17,31,18,-8,41)][i]
    h=hero_at('hrafnor',clip,t,yaw,(0,0,1.49),
        angles=[('wa.L',-12,-17,-17),('wa.R',-2,24,9),('head',3,-6,8 if yaw>0 else -17),
                ('la.R',-9,2,-9),('la.L',-17,9,7)])
    if i>=7:
        turn(h,'wa.R',x=8,y=21,z=7)
        turn(h,'wa.L',x=8,y=-19,z=-7)
        turn(h,'head',x=4,z=18 if yaw>0 else -9)
    elif i>=4:
        turn(h,'wa.R',x=-17,y=-7,z=-6)
        turn(h,'wa.L',x=18,y=-18,z=12)
        turn(h,'head',x=9,z=18 if i==4 else -9)
        turn(h,'la.L',x=11,z=4)
    p=joint(h,'head')
    stock=picture('cards/back.webp',glow=.27,rough=.49)
    cards=[]
    for side in (-1,1):
        foot=joint(h,'lc.R' if side<0 else 'lc.L',.783)
        angle=-side*(21 if i%2==0 else 29)
        height=1.373 if i<4 else 1.623
        center=foot+V((side*.397,-.041,-.547)) if i<4 else foot+V((side*.327,-.046,-.684))
        cards.append(detail(leafcard(center,(3,angle,side*7),h=height,mat=stock,bend_=.043)))
    refresh()
    framing([h,{'body':cards}],1.114,1.343,rise,roll,lens,y=.026,look=p,stop=3.046)
    vault((-.356,2.36,1.917),2.082) if i<4 else vault((.141,1.917,2.016),2.586)
    if i>=7:
        for row in range(3):
            for j in range(9):
                block((j*1.75-6.322,3.061,8.39+1.337*row),(1.739,.536,1.339),metal('#453e36'),.043)
    detail(lamp('POINT',(0,-1.24,1.517),'#ffda87',.494,size=.291))
    body_light((0,0,2.443),4.231,'#ff9a39',key='#c0eaff',ev=-1.274)
    return bodies(h)+cards


def curtain(n,side):
    # Weight each fold toward a different point of the gold hem.
    cloth=patina('Midnight velvet','#061040','#182b7a',7,.937,.017,(3.894,1.169,.421),.013)
    gilt=metal('#ebb24b')
    rng=Random(38)
    def at(u,t):
        x=(u-.5)*7.82*side
        bottom=.197+(1.1+.56*n)*.512*(1+tanh_(x*side*1.407+.522))+.076*cos(37*u)
        y=-.946+.099*sin(72*u)+.096*sin(39*u+.71)+.041*sin(107*u+.05*t)
        return V((x+.21*t*side,y+.131*t*t,bottom+(5.153-bottom)*t))
    cols=164
    rows=26
    pts=[at(u,t) for u in np.linspace(0,1,cols) for t in np.linspace(0,1,rows)]
    cells=[(q,q+rows,q+rows+1,q+1) for q in range(len(pts)-rows) if q%rows!=rows-1]
    o=detail(mesh(pts,cells,cloth,True,'Curtain of dusk'))
    for t,r in [(0,.032),(.017,.011)]:detail(tube([at(u,t) for u in np.linspace(0,1,cols)],r,gilt,6))
    for j in range(64):
        pt=at(rng.random(),rng.uniform(.051,.844))
        detail(bead(pt+V((0,-.019,0)),rng.uniform(.004,.016),shine('#ffc758',2.367),n=5))
    return o


def tanh_(x):
    return float(np.tanh(x))


def turn_down(i):
    action,t,yaw,rise,roll,lens=[('defend',31,48,5,-11,47),('attack',32,-48,7,9,44),
        ('defend',21,-37,13,-8,43),('attack',26,51,4,13,46),
        ('defend',32,48,12,16,49),('attack',37,-42,16,-11,43),('defend',21,-56,14,6,43),
        ('defend',36,-47,5,16,43),('attack',33,54,12,-3,47),('defend',27,-52,6,7,47)][i]
    side=1 if yaw>0 else -1
    h=hero_at('trileon',action,t,yaw,angles=[('head',6,4,-yaw*.31),('jaw',11,0,0)])
    p=joint(h,'head')
    framing([h],1.046 if i<4 else .947,1.193,rise,roll,lens,x=side*(.063 if i<4 else .007),
            y=-.139 if i<4 else -.173,look=p,stop=2.339)
    stone=theater()
    dark=solid('#0f1422')
    for j in range(5):
        block((0,j*.837-1.49,-.113),(7,.823,.217),stone,.026)
    for k in (-1,1):
        block((k*1.976,1.751,1.213),(.337,.532,3.873),stone,.084)
        for j in range(6):
            block((k*1.976,1.546,.46*j),(.381,.173,.047),dark)
    curtain([1,2,0,1,.492,.71,.601,.614,.872,.424][i],side)
    if i>=4:
        for j in range(10):
            x=(j-5)*.438
            block((x,2.27,.681+.27*cos(j*2.121)),(.32,.371,1.973),stone,.023)
        for j in range(20 if i<7 else 0):
            q=V((.157*j-1.366,-1.276,.049))
            detail(bead(q,.013+.017*(j%4),shine('#996bff',1.721)))
    detail(lamp('AREA',(-side*1.163,-1.861,3.081),'#6280ff',2.79,to=(-.236,-.97,.967),size=1.114))
    detail(lamp('POINT',(side*.813,-.911,.491),'#ff8e33',.438 if i<7 else .073,size=.134))
    body_light((0,0,1.411),2.92,'#ffc146',reach=-side,ev=-1.631)
    return bodies(h)


scenes={'draw':two_cards,'dusk':turn_down}
