"""Two universal spells. The spring gives a card, the maw takes a fighter."""
from .wilds_stage import *
from .wilds_garden import leaf


def spring(i):
    yaw,rise,roll=[(18,23,-14),(-17,11,17),(24,18,-8)][i]
    shoot=actor('akenelle','summon',[32,36,39][i],yaw,(.476 if yaw>0 else -.432,.071,.47),
                scale=.643,angles=[('rotor',3,-4,7),('rt0',-3,2,9)])
    eye=joint(shoot,'eyes')
    framing([shoot],.476,.763,rise,roll,52,x=.114 if yaw>0 else -.111,y=.016,look=eye,stop=2.34)
    stone=theater()
    stream=solid('#197795',.19,.53,glow='#3be7e9',power=.313)
    foam=shine('#85fff3',2.12)
    pear=solid('#6cc052',.68)
    flower=solid('#f198aa',.484)
    bank=patina('Dead bank','#2c263e','#684a27',7,.73,.044,(1,2.131,.72),.16)
    block((0,0,-.153),(22,18,.286),bank)
    detail(disk((0,0,.041),1.264,.093,stream,n=61))
    r=Random(378)
    # Half the same bank is dry, half is in flower.
    for j in range(17):
        a=tau*j/17
        q=V((1.417*cos(a),1.33*sin(a),-.123))
        h=r.uniform(.164,.56)
        slab(q,r.uniform(.231,.417),h,81+j,stone)
        if q.x*yaw>0:
            for m in range(5):
                b=tau*m/5
                detail(leaf(q+V((0,0,h*.934)),(.17*cos(b),.19*sin(b),r.uniform(.164,.497)),.079,pear,.139))
                detail(bead(q+V((.081*cos(b),.076*sin(b),h+.274)),(.072,.066,.062),flower,n=7))
        else:
            for m in range(3):
                q0=q+V((0,0,h*.763))
                tube([q0,q0+V((0,0,.21)),q0+V((.16*(m-1),0,.36))],[.019,.016,.005],bank,6)
    for j in range(-6,7):
        x=j*.76
        height=r.uniform(2.31,4.71)
        slab((x,2.26,-.14),.756,height,38+j,stone)
    # One card lifted out of the spring by the same current that quickens the seed.
    side=1 if yaw>0 else -1
    at=V((-.673*side,-.336,.64))
    blue_back(at,.594,(67,11*side,-14*side))
    for j in range(19):
        x=r.uniform(-.346,.368)
        z=r.uniform(3.01,4.36)
        path=path_curve((x,1.634,z),(x+.141,.581,z*.48),(x,.24,.093),16)
        detail(tube(path,[.016+r.uniform(.004,.044) for n in range(16)],foam if j%4==0 else stream,7))
    for j in range(6):
        hoop((0,.2,.096),.196+j*.141,.013,foam)
    for j in range(25):
        a=tau*j/25
        q=V((.267*cos(a),.36+.196*sin(a),.114))
        v=V((.417*cos(a),.36*sin(a),r.uniform(.16,.513)))
        stroke(q,q+v*.746+V((0,0,.171)),q+v,.016,foam)
        detail(bead(q+v+V((0,0,.037)),.014+j*.00067,foam,n=8))
    body_light((0,0,1.14),2.77,'#33ffae',ev=-1.37)
    detail(lamp('POINT',(0,-.171,.336),'#11fdcc',1.42,size=.19))
    return bodies(shoot)


def lure(at,k):
    p=V(at)
    steel=metal('#bda768')
    red=solid('#d63d25',.398,.26)
    pearl=solid('#e2ba56',.473,.23)
    line=solid('#a3916b')
    detail(bead(p,(.237*k,.17*k,.35*k),red))
    for j in (-1,1):
        detail(hoop(p+V((0,0,k*j*.078)),.224*k,.023*k,pearl))
    detail(disk(p+V((0,0,.356*k)),.074*k,.27*k,pearl))
    detail(hoop(p+V((0,0,.539*k)),.079*k,.019*k,steel,(90,0,0)))
    tube([p+V((0,0,.591*k)),p+V((.16,.012,1.491))*k,p+V((.24,.01,3.29))*k],.008*k,line,6)
    hook=[p+V((0,0,-.29))*k]
    hook+=[p+V((.216*(1-cos(a)),-.021,-.718-.243*sin(a)))*k for a in np.linspace(0,pi+.37,31)]
    detail(tube(hook,[.036*k]*(len(hook)-9)+list(np.linspace(.034*k,.001,9)),steel,9))
    detail(mesh([hook[-1],hook[-5],hook[-4]-V((.111,.0,.048))*k],[(0,1,2)],steel,False,'Barb'))


def pit(i):
    clip,t,yaw,lean,rise,roll=[('defend',24,-32,57,4,-13),('attack',21,21,42,-6,18),
                              ('summon',46,46,-51,2,8),('attack',24,-38,-64,12,-9),('attack',25,23,59,16,13),('summon',46,-26,-69,19,16)][i]
    rival=actor('dravenna',clip,t,yaw,tilt=(18,lean),angles=[('hips',8,0,14),('neck',-9,0,-yaw*.38),
                    ('upper.L',-31,7,11),('upper.R',23,-11,14),('thigh.L',17,0,-8),('thigh.R',-22,8,14)])
    p=joint(rival,'chest')
    cam=framing([rival],.64,.817,rise,roll,43,x=.076 if i in (0,1,4) else -.08,y=-.039 if i>=3 else -.119,look=p,stop=2.43)
    # The viewer looks straight out of the snare at the falling rival.
    dist=cam.data.dof.focus_distance
    k=dist*36/(cam.data.lens*1.3)
    upper=screen(-.31 if i in (0,1,4) else .31,.26,dist*.89)
    lure(upper,k*.371)
    gap=shine('#fdd281',3.61)
    halo=shine('#f6731f',1.38)
    center=screen(0,0,dist*2)
    disk(center,4*k,.073,halo,(90,0,0),41)
    disk(center-V((0,.15,0)),.971*k,.021,gap,(90,0,0),37)
    gum=patina('Iron trap','#1b1826','#774534',7,.57,.62,(.961,.42,.33),.064)
    bone=solid('#f6dda3',.489,.41)
    steel=metal('#5e4a32')
    r=Random(74)
    for side in (-1,1):
        line=[]
        for j in range(33):
            x=(j-16)/23
            y=side*((.741 if i>=3 else .79)-.68*x*x)
            p=screen(x,y,dist*.86)
            line.append(p)
            if j%2:continue
            h=r.uniform(.116,.226)+(.089 if j in (8,24) else .0)
            q=screen(x*.85,y-side*h,dist*.87)
            u=p.lerp(q,.53)+V((.041*side,-.079,.021))*k
            detail(tube(path_curve(p,u,q,11),list(np.linspace(k*(.067 if i>=3 else .044),k*.001,11)),bone,9))
            bead(p,(.076*k,.047*k,.083*k),steel,n=9)
        tube(line,.119*k,gum,11)
    for j in range(31):
        a=tau*j/31
        q=screen(.54*sin(a),.561*cos(a),dist*1.36)
        slab(q,k*.024,r.uniform(.023,.043)*k,j,gum)
    body_light(joint(rival,'hips'),3.416,'#ff9e31',key='#e3975b',ev=-1.96)
    return bodies(rival)


scenes={'mend':spring,'pit':pit}
