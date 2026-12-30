"""Hold a single instant, then direct it for the printed picture."""
import math
import numpy as np
from mathutils import Matrix, Vector
from .shot import V, D, pose, move, floor, adjust, joint, turn, bone, points, frame, project,vertices


def reach(h,chain,want,rotate=None,wide=None):
    shoulder,elbow,wrist=chain
    old=world_angle(h,wrist)
    a,b,c=(joint(h,n) for n in (shoulder,elbow,wrist))
    u,v=(a-b).length,(b-c).length
    axis=(want-a).normalized()
    dist=min(u+v-.001,max(abs(u-v)+.001,(want-a).length))
    along=(dist**2+u*u-v*v)/(2*dist)
    drive=V(wide) if wide else b-a
    lever=drive-drive.dot(axis)*axis
    bend=a+axis*along+lever.normalized()*math.sqrt(max(0,u*u-along*along))
    adjust(h,shoulder,(b-a).rotation_difference(bend-a).to_matrix())
    adjust(h,elbow,(joint(h,wrist)-bend).rotation_difference(a+axis*dist-bend).to_matrix())
    keep=rotate@old if rotate else old
    adjust(h,wrist,keep@world_angle(h,wrist).inverted())


def world_angle(h,name):
    return (h['rig'].matrix_world@bone(h,name).matrix).to_quaternion().to_matrix()


def shaft(h):
    for ob,xyz in vertices(h):
        g=ob.vertex_groups['hand.R'].index
        take=[v.index for v in ob.data.vertices if any(q.group==g and q.weight>.92 for q in v.groups)]
        if len(take)>100:
            return xyz[take]
    raise ValueError('No polearm')


def ice_lance(i):
    # Redirect both hands and let one wing take the wind.
    alternate=i>=8
    separate=i>=7
    arrest=i>=6
    if arrest:i=5
    t,face,dx,fan,roll,pitch,lens=[
        (36,-19,-.58,26,-12,7,39),
        (37,-36,-.72,31,-6,13,37),
        (36,-8,-.64,32,2,14,46),
        (37,-38,-.530,28,-10,14,41),
        (35,11,-.83,33,5,10,39),
        (37,-45,-.604,35,-11,6,46)][i]
    if separate:dx=-.5 if alternate else -.657
    h=pose('glacendra','attack',t,face)
    floor(h)
    for side,k in [('L',1),('R',-1)]:
        turn(h,'warm.'+side,x=18 if k==1 else -16,y=-k*fan,z=25 if k==1 else 13)
        turn(h,'wfore.'+side,x=-10 if k==1 else 6,y=-k*(6 if k==1 else 4),z=22 if k==1 else -6)
    # Flare the membranes to show both the frost veins and the braking gesture.
    turn(h,'warm.L',x=-47,y=-3,z=-7)
    turn(h,'wfore.L',x=-16,y=-10,z=-8)
    turn(h,'warm.R',x=18,y=-12,z=11)
    turn(h,'spine',x=11,y=-7,z=-3)
    turn(h,'neck',x=-7,z=-4)
    turn(h,'head',x=-5,y=1,z=7)
    # The near shoulder and forefeet absorb the impact.
    for side,k in [('L',1),('R',-1)]:
        keys=[part+'.'+side for part in ['fthigh','fshin','ffoot']]
        goal=joint(h,keys[-1])+V((.148*k-.04,-.14 if k<0 else .14,0))
        reach(h,keys,goal,wide=(.47*k,.29,-.45))
    if arrest:
        # Plant one hind leg beyond the other as the blade bites.
        for side,k in [('L',1),('R',-1)]:
            chain=[part+'.'+side for part in ['hthigh','hshin','hfoot']]
            target=joint(h,chain[-1])+V((.155*k,.123*k,-.034))
            if separate:target+=V((-.27 if alternate else -.31,.14 if alternate else -.25,.009))*k
            reach(h,chain,target,wide=(.1*k,-1,.03))
        reach(h,['upper.R','fore.R','hand.R'],joint(h,'hand.R'),wide=(-.81,-.18,.28))
    if separate:
        reach(h,['upper.R','fore.R','hand.R'],joint(h,'hand.R')+V((-.19,-.21,-.13)),wide=(-1,-.57,.08))
        turn(h,'warm.R',x=14,y=-11,z=-9) if alternate else turn(h,'warm.R',x=4,y=13,z=7)
        turn(h,'head',y=5,z=7)
    hand=joint(h,'hand.R')
    p=shaft(h)
    tip=V(p[np.linalg.norm(p-np.array(hand),axis=1).argmax()])
    blade=tip-hand
    down=-hand.z
    side=math.sqrt(max(0,blade.length_squared-down*down))
    target=V((dx*side,-math.sqrt(1-dx*dx)*side,down))
    delta=blade.rotation_difference(target)
    new=hand+delta@(joint(h,'hand.L')-hand)
    adjust(h,'hand.R',delta.to_matrix())
    reach(h,['upper.L','fore.L','hand.L'],new,delta.to_matrix(),wide=(.96,-.5,-.3) if arrest else None)
    cam=frame(h,1.098,1.204,rise=pitch,roll=roll,lens=lens,y=.053)
    contact=hand+target
    return h,cam,contact


def cuckoo(i):
    clip,f,angle,rise,roll,lens=[
        ('idle',96,-41,-3,-10,47),
        ('attack',33,-26,1,6,51),
        ('idle',93,-51,-7,-6,34),
        ('idle',99,44,-12,6,40),
        ('attack',32,23,-7,-14,46),
        ('idle',98,-36,9,-13,32)][i]
    h=pose('cuculore',clip,f,angle)
    side=1 if angle>0 else -1
    turn(h,'leg1.R',x=-25)
    turn(h,'leg2.R',x=-19)
    turn(h,'body',x=-6,y=side*8)
    turn(h,'neck1',x=-10,y=side*4)
    turn(h,'neck3',z=-side*5)
    turn(h,'head',x=-2,z=-side*9)
    turn(h,'bob',x=24)
    turn(h,'cone.R',x=35)
    floor(h)
    beak=joint(h,'beak')
    p=points(h)
    tip=V(p[np.argmin(p[:,1]-side*p[:,0]*.55)])
    cam=frame(h,1.01,1.25,rise=rise,roll=roll,lens=lens,x=-side*.063,y=.012)
    return h,cam,tip


def first_fire(i):
    clip,f,angle,tilt,pitch,roll,lens=[
        ('idle',4,31,-9,8,7,41),
        ('summon',49,-26,26,16,-8,47),
        ('idle',33,-35,-11,10,-7,37),
        ('attack',39,23,-6,2,5,34),
        ('idle',7,38,-11,-2,4,49),
        ('summon',52,36,12,19,9,46)][i]
    h=pose('kindrake',clip,f,angle)
    side=1 if angle>0 else -1
    turn(h,'body',x=-16)
    turn(h,'head',x=tilt+18,y=-side*12,z=-side*9)
    turn(h,'cap',x=-9,y=side*14)
    turn(h,'fleg.L',x=34 if side>0 else -32)
    turn(h,'fleg.R',x=34 if side<0 else -32)
    turn(h,'wing.L',y=-33)
    turn(h,'wing.R',y=33)
    floor(h)
    cam=frame(h,1.055,1.09,rise=pitch,roll=roll,lens=lens,x=-side*.024,y=.089)
    mouth=joint(h,'head',1)
    return h,cam,mouth

poses={'glacendra':ice_lance,'cuculore':cuckoo,'kindrake':first_fire}
