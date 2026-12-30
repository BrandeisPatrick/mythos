"""Floodlit Stadium. One tightly fought game, from the opening tape to the broken clock."""
from .studio import *
from .stadium import pitch, cloth
from .wilds_stage import actor


def net(goal,rim,rope):
    """The empty net. Every shot stops before it gets this far."""
    for side in [-1,1]:
        p=goal+V((1.97*side,0,0))
        beam(p,p+V((0,0,2.89)),(.092,.074),rim,.016)
        beam(p,p+V((0,.76,0)),(.077,.067),rim,.016)
    beam(goal+V((-2,0,2.89)),goal+V((2,0,2.89)),(.089,.074),rim,.016)
    for j in range(25):
        x=1.96*(j-12)/12
        tube(path_curve(goal+V((x,.8,0)),goal+V((x,.83,2.7)),goal+V((x,0,2.89)),14),.009,rope,4)
    for j in range(19):
        t=j/18
        p=V((0,.80+.06*t-.86*t*t,5.4*t-2.51*t*t))
        tube([goal+p+V((-1.98,0,0)),goal+p+V((1.98,0,0))],.008,rope,4)


def bball(p,r):
    ball=detail(bead(p,(r,r,r),shine('#ffce72',2.41),n=32))
    mat=metal('#ca5411')
    for rot in [(0,-11,23),(90,0,24),(0,90,24)]:
        detail(hoop(p,r,.008,mat,rot))
    detail(lamp('POINT',p,'#ffa421',.064,size=.18))
    return ball


def tape(p,yaw):
    """Two halves of the finish ribbon peel away from the same shoulder."""
    a=yaw*pi/180
    d=V((cos(a),sin(a),0))
    back=V((-sin(a),cos(a),0))
    up=V((0,0,1))
    mat=solid('#f76b18',.73)
    seam=shine('#ffecaa',1.51)
    for side in (-1,1):
        vertices=[]
        for j in range(37):
            t=j/36
            loc=p+side*d*(.19+1.41*t)-back*(.18+cos(2*t*pi)*.14-1.79*t)
            loc.z+=side*(.046+.24*sin(1.39*pi*t+.87))
            dy=sin(t*7.8+side*.46)
            dx=cos(t*7.8+side*.46)
            for k in [-1,1]:vertices.append(loc+(up*dx+back*dy)*.057*k)
        detail(mesh(vertices,[(j,j+1,j+3,j+2) for j in range(0,len(vertices)-2,2)],mat,False,'Broken finish ribbon'))
        detail(tube(vertices[::2],.006,seam,5))


def corner():
    canvas=patina('Boxing canvas','#16243a','#6f7984',8,.71)
    block((0,0,-.045),(4,4.3,.158),canvas)
    pad=solid('#354354')
    for side in [-1,1]:
        block((side*1.96,2,.81),(.27,.29,1.57),pad,.057)
        for j in range(4):
            a=V((side*1.9,1.88,.42+j*.303))
            rope=solid('#d2d9df' if j%2 else '#475168')
            tube([a,a-V((0,4.11,0))],.037,rope,8)
            if side==1:tube([a,a-V((3.8,0,0))],.037,rope,8)


def broken_clock(c,k,backwards=False):
    metal_base=metal('#142440')
    glass=shine('#e8f3fb',2.11)
    mark=shine('#ffaf33',1.58)
    disk(c,k,.131,metal_base,(90,0,0))
    hoop(c-V((0,.095,0)),k*.945,k*.034,glass,(90,0,0))
    for i in range(12):
        a=i*tau/12
        d=V((sin(a),0,cos(a)))
        beam(c+d*k*.756-V((0,.081,0)),c+d*k*.88-V((0,.081,0)),(.047,.052),glass)
    for a,sz in [(-.31,.61),(.06,.79)]:
        detail(beam(c-V((0,.119,0)),c+k*V((sin(a),0,cos(a)))*sz-V((0,.119,0)),(.033*k,.061*k),mark))
    if backwards:
        for j in range(4):
            t=.23+j*.213
            a=V((0,-.183,0))
            arc=[c+a+V((sin(phi),0,cos(phi)))*k*t for phi in np.linspace(1.23,-.81,27)]
            detail(tube(arc,np.linspace(.003,.013,27).tolist(),mark,8))


def hoop_at_ball(p,side):
    rim=metal('#f55c21')
    glass=solid('#b1d0ec',.38,.15)
    rope=solid('#eefaff')
    center=p+V((.16*side,.048,-.426))
    back=center+V((.481*side,.092,.426))
    block(back,(.039,1.21,.807),glass,.022)
    for z in (-1,1):
        block(back+V((0,0,.385*z)),(.064,1.24,.051),rope)
    detail(hoop(center,.318,.021,rim))
    for j in range(12):
        angle=tau*j/12
        for s in (-1,1):
            tube([center+V((cos(angle+s*t*.26)*r,sin(angle+s*t*.26)*r,-.109*t)) for t,r in enumerate((.317,.294,.235,.197,.193))],.009,rope,5)
    beam(center+V((.294*side,0,0)),center+V((.48*side,.046,0)),(.046,.057),rim)


def flash(p,d,k,rim):
    burst(p,d,shine('#ffefbb',3.67),.091*k,.322*k,11)
    burst(p,d,rim,.03*k,.371*k,8,117)
    detail(lamp('POINT',p+V((0,-.1,0)),'#ffbc5e',.137*k,size=.17*k))


# Position in the game clip, facing, elevation, camera back angle, lens.
frames={
    'holdfast':[('defend',15,-34,3,14,41),('defend',15,32,13,-18,37),('defend',14,-14,-12,-21,33),('defend',14,33,1,21,46),('defend',14,62,7,-19,39),('defend',15,20,-8,24,36),('defend',15,22,16,3,46),('defend',15,36,16,23,40),('defend',15,4,24,-6,44)],
    'quickstep':[('summon',17,37,2,-15,44),('attack',17,-52,-2,18,44),('attack',14,31,14,-13,35),('attack',17,54,5,5,42),('summon',13,-41,3,-14,37),('attack',20,-31,11,-17,42)],
    'hardknock':[('attack',29,18,7,13,34),('attack',20,-18,2,-18,33),('attack',31,46,-11,-21,41),('attack',23,-41,3,-12,36),('attack',20,23,-6,-8,32),('attack',29,-42,-7,19,37)],
    'kickstar':[('attack',35,-41,-9,-21,39),('attack',35,31,-7,15,31),('attack',31,-38,7,-14,41),('attack',39,-52,3,15,32),('attack',40,31,7,16,34),('attack',38,-29,2,-17,43)],
    'skyhook':[('attack',31,-37,-9,-21,38),('attack',34,38,23,11,40),('summon',14,-49,-7,21,37),('attack',34,-51,11,-8,36),('attack',33,-26,23,12,38),('attack',34,45,14,-12,38)],
    'overtime':[('summon',54,21,-14,7,36),('attack',87,-24,-9,-11,43),('defend',27,17,-17,12,37),('attack',92,-23,3,-12,38),('attack',12,-37,-7,-9,38),('summon',57,-19,-7,5,41)]
}


def event(key,take):
    clip,t,yaw,rise,roll,lens=frames[key][take]
    n=list(frames).index(key)
    on_air=[.26,.049,.035,.014,.87,.014][n]
    h=actor(key,clip,t,yaw,xyz=(0,0,on_air),scale=[1,1,1,1,.89,.837][n])
    cloth(h)
    if key=='quickstep':
        turn(h,'head',x=-12,z=-yaw*.19)
        turn(h,'foot.L',z=-12)
        turn(h,'foot.R',z=13)
    if key=='hardknock':turn(h,'head',x=9,z=-yaw*.21)
    if take>=3:
        if key=='holdfast':
            turn(h,'head',x=(-21 if take>=6 else -6),z=6 if take>=6 else -12)
            turn(h,'hips',y=14 if take>=6 else 19)
            turn(h,'thigh.L',x=-13,y=-26)
            turn(h,'shin.L',x=-23)
            turn(h,'thigh.R',y=17)
            if take>=6:turn(h,'upper.R',y=-18)
            place(h,0,0,.34)
        if key=='quickstep':
            s=1 if yaw>0 else -1
            turn(h,'hips',y=18*s)
            turn(h,'head',x=-3,y=-15*s,z=-24*s)
            turn(h,'upper.L',x=27,y=-21)
            turn(h,'upper.R',x=-19,y=17)
            place(h,0,0,.019)
        if key=='hardknock':
            turn(h,'chest',z=-9)
            turn(h,'head',z=-yaw*.3)
        if key=='skyhook':
            turn(h,'thigh.R',x=-19)
            turn(h,'shin.R',x=-17)
            turn(h,'thigh.L',x=22)
            turn(h,'upper.L',y=-25)
            turn(h,'head',x=-17)
        if key=='overtime':
            turn(h,'head',x=11,z=17)
            for j in range(3):
                turn(h,'cp'+str(j),y=-24,z=-8)
    c=joint(h,'chest',.33)
    helmet=joint(h,'head',.37)
    sign=1 if yaw>0 else -1
    if take>=3 and key=='kickstar':
        front=farthest(h,'foot.R')
        loc=front+V((sign*.171,-.14,.071))
        ball=bball(loc,.217)
        h['body'].append(ball)
    framing([h],1.097,1.349,rise,roll,lens,y=.021,look=helmet,stop=2.35)
    steel=pitch(-.643,wet=n not in (2,4,5),match=n==1)
    hot=shine('#ff851f',2.861)
    rope=solid('#e6f3ff')
    if key=='holdfast':
        net(V((-.39,.6,0)),steel,rope)
        gl=joint(h,'hand.L',.59)
        gr=joint(h,'hand.R',.59)
        ball=.5*(gl+gr)+V((sign*.093,-.139,.023)) if take<3 else .5*(gl+gr)+V((.072,-.09,.081))
        bball(ball,.172)
        flash(ball,(.36,.42,-.26),.947,hot)
        for j in range(3):
            q=ball+V((.004,-.127,.083*(j-1)))
            stroke(q+V((sign*.85,-1.13,-.58)),q+V((sign*.52,-.77,.12)),q,.012,hot)
    if key=='quickstep':
        tape(c+V((0,0,-.119 if take>=3 else 0)),yaw)
        for side in ('L','R'):
            p=farthest(h,'foot.'+side)
            for j in range(2):
                stroke(p,p+V((-sign*.64,.59,-.19)),p+V((-sign*1.46,1.41,.12+.09*j)),.008+.006*j,hot)
        shower(c,(1.14,.81,1.72),shine('#d6f1ff',2.21),319,103,1.24)
    if key=='hardknock':
        corner()
        g=[farthest(h,'hand.'+s) for s in ('L','R')]
        punch=max(g,key=lambda p:p.z if t>24 else -p.y)
        step=V((.643*sign,-.27,.006))
        flash(punch,(0,.3,.81),1.13,hot)
        shower(punch,(.433,.251,.581),shine('#d1f1ff',3.57),83,141,-.34)
        for j in range(3):
            stroke(c+V((sign*.73,.39,-.48)),punch+step*(1.0+.16*j)+V((0,.081,-1.12)),punch,.006 if j else .022,hot)
    if key=='kickstar':
        p=joint(h,'ball') if take<3 else loc
        foot=joint(h,'foot.R',.88)
        contact=(p+foot)*.5
        flash(contact,(.2,.6,.07),1,hot)
        for j in range(4):
            stroke(contact+V((-sign*(.62+j*.081),.84,1.42+.09*j)),foot+V((-sign*.082,.25,-.34)),p,.017 if j==1 else .005,hot)
        shower(foot,(.64,.35,.24),shine('#ccffd9',2.13),229,77,1.01)
    if key=='skyhook':
        p=joint(h,'ball')
        side=-1 if p.x<0 else 1
        hoop_at_ball(p,side)
        flash(p,(side*.4,.1,.25),1.09,hot)
        for d in (-1,0,1):
            stroke(c+V((-side*.72,.8,-.74)),c+V((-.64*side,.63,1.59+d*.16)),p,.009,hot)
    if key=='overtime':
        cup=joint(h,'cup',.84)
        star=joint(h,'star')
        broken_clock(c+V((.46,1.44,.68)),1.33,True)
        flash(star,(0,0,.28),.77,hot)
        r=Random(191)
        for j in range(91):
            pos=V((r.uniform(-1.29,1.3),r.uniform(.176,2.114),r.uniform(.01,3.14)))
            detail(block(pos,(.041,.014,.078),r.choice((metal('#ea9832'),hot)),0,'Gold foil',(j*123,j*7,j*39)))
        detail(lamp('POINT',cup+V((0,-.29,.1)),'#ffa142',.61,size=.23))
    body_light(c,2.09,'#469eff',ev=-1.21)
    return bodies(h)


def borrowed_minute(take):
    h=actor('overtime','attack',[7,86,13][take],[17,32,-19][take],scale=.75)
    cloth(h)
    star=joint(h,'star')
    pad=joint(h,'foot.L')
    camera(([-1.63,2.61,1.19][take],[-4.49,-5.81,-5.47][take],[3.3,2.78,4.6][take]),
            (0,1.11,1.81),lens=[27,30,34][take],roll=[-8,9,5][take])
    pitch(-.46,wet=False)
    broken_clock(V((0,4.1,3.63)),2.26,True)
    field=shine('#ffaf29',3.34)
    for r in [1.98,2.06]:
        detail(hoop((0,0,.023),r,.026,field))
    for j in range(44):
        a=tau*j/44
        d=V((cos(a),sin(a),0))
        k=.34 if j%11==0 else .12
        detail(beam(d*(1.94-k)+V((0,0,.024)),d*1.94+V((0,0,.024)),(.035,.032),field))
    for s in (-1,1):
        stroke(star,star+V((3.4*s,1.24,1.87)),V((1.95*s,0,.05)),.023,field)
    for i in range(3):
        detail(lamp('POINT',(0,0,1.42+i*.6),'#ffda7f',.463,size=.79))
    body_light(star,2.56,'#45aaff',ev=-1.22)
    return bodies(h)


scenes={key:(lambda i,k=key:event(k,i)) for key in frames}
scenes['field_sports']=borrowed_minute
