"""The last exchange of the match. The receiver has started before the whistle."""
from .studio import *


def pitch(mark=0,wet=True,hoop_end=False,match=False):
    r=Random(1700)
    far_sky('#201b39','#040d23',(.44,'#8baacc'),.82)
    roof=metal('#11213d',.53)
    seats=solid('#596479',.64)
    brick=solid('#3b475e',.67)
    glass=shine('#c1d7f0',1.48)
    flood=shine('#eaffff',6.13)
    lime=solid('#f8fadd',.75)
    for j in range(13):
        mat=patina('Short grass','#152f25','#547d58' if j%2 else '#426b4c',5,.24 if wet else .57,.086,(1.2,.72,9),.025)
        block((0,2.0*j-6,-.045),(33,2,.09),mat)
    if match:
        line=patina('Wet running track','#0e1b2b','#0e4741',6,.34,.23,(2,2,1),.02)
        for side in (-1,1):block((mark+side*2.7,2,.0001),(5.32,17,.002),line)
    for x in (mark,mark+5.8):
        block((x,3,.002),(.09,23,.004),lime)
    block((0,4.03,.002),(21,.072,.005),lime)
    hoop((mark-2,4.03,.003),1.51,.029,lime)
    for edge in [-1,1]:
        block((edge*7.5,4,.42),(.18,20,.84),brick)
        for y in (1.1,5.9,10.7):
            centre=V((edge*6.91,y,4.3))
            beam(centre-V((0,0,4.26)),centre,(.17,.134),roof)
            block(centre,(.13,2.36,1.32),roof)
            for i in range(24):
                disk(centre+V((-edge*.116,(i%6-2.5)*.38,(i//6-1.5)*.31)),.117,.08,flood,(0,90,0),n=12)
    # Grandstand, upper walkway, floodlights and a bank of windows.
    block((0,9,.62),(20,.27,1.24),brick)
    for k in range(10):
        y=9.38+k*.58
        z=1.22+k*.32
        block((0,y,z),(22,.61,.32),seats)
        for j in range(37):
            x=(j-18)*.57
            if abs(j%12-6)<1:continue
            block((x,y,z+.28),(.51,.45,.41),brick)
            if r.random()>.9:disk((x,y-.29,z+.34),.028,.028,flood,(90,0,0),n=8)
    for k in (-1,0,1):
        x=k*6.94
        block((x,13.7,4.76),(6.93,2.2,.25),roof)
        for n in range(12):
            block((x+(n-5.5)*.567,13.76,5.5),(.512,.2,1.26),r.choice([seats,brick,glass]))
        block((x,12.2,6.32),(7,5.5,.2),roof)
        for j in range(8):
            beam((x-3.5+j,11,6.16),(x-3.5+j,14,4.76),(.084,.15),brick)
    for x in (-4.1,3.9):
        block((x,8.7,4.67),(2.17,.14,1.16),roof,.04)
        for n in range(24):
            disk((x+.35*(n%6-2.5),8.6,4.67+.28*(n//6-1.5)),.116,.082,flood,(90,0,0),n=12)
        shaft=shine('#ccefff',.91,.075)
        rays((x,8.61,4.67),[((x*.25-2,.85,0),(x*.25-.91,.85,0)),((x*.25-.73,.85,0),(x*.25,.85,0))],shaft)
    if wet:
        rain=shine('#dff9ff',1.24,.72)
        for k in range(173):
            p=V((r.uniform(-3.1,3.2),r.uniform(.32,6.5),r.uniform(.19,5.13)))
            tube([p,p+V((-.031,.012,.163))*r.uniform(.14,1.94)],[.0002,.0031],rain,4).visible_shadow=False
    for j in range(291):
        x=r.uniform(-2.96,2.97)
        p=V((x,r.uniform(-2.71,2.92),.004))
        if abs(x-mark)<.062:continue
        q=p+V((r.uniform(-.041,.016),.022,r.uniform(.017,.083)))
        mesh([p,p+V((.009,0,0)),q],[(0,1,2)],r.choice((mat,seats)),False,'Clipped turf')
    if hoop_end:
        back=V((1.1,1.9,3.07))
        block(back,(1.91,.054,1.17),glass,.025)
        for x in (-.89,.89):
            block(back+V((x,-.036,0)),(.059,.042,1.17),roof)
        for z in (-.55,.55):block(back+V((0,-.043,z)),(1.8,.042,.06),roof)
        hoop(back+V((0,-.35,-.27)),.36,.033,metal('#f06a2e'))
        for j in range(15):
            a=tau*j/15
            for d in (-1,1):
                tube([back+V((rad*cos(a+d*i*.15),-.35+rad*sin(a+d*i*.15),-.27-.157*i))
                      for i,rad in enumerate((.36,.32,.27,.21))],.008,lime,6)
    return roof


def high_five(h,side,dest,bend,toward):
    bones=[base+'.'+side for base in ('upper','fore','hand')]
    reach(h,bones,dest,wide=bend)
    b=bones[-1]
    along=joint(h,b,1)-joint(h,b)
    adjust(h,b,along.rotation_difference(V(toward)).to_matrix())
    return joint(h,b)


def substitution(i):
    match=i>=3
    # Number seven is two strides into the match when the keeper gets his glove up.
    at,step,yaw,cam_position=[
        (1.57,13,32,(-8,-9,36)),(1.67,17,35,(3,-13,49)),(1.44,21,36,(-3,-7,37)),
        (1.79,13,32,(-6,-14,42)),(1.82,21,41,(-5,11,41)),(1.81,13,31,(7,-7,46)),
        (1.84,21,36,(-4,8,44)),(1.77,13,31,(3,-5,45)),(1.83,17,24,(-2,1,41)),(1.77,13,22,(9,-11,52)),(1.76,14,38,(5,-7,57))][i]
    on=hero_at('quickstep','summon',step,yaw,(.266,-.079,0),angles=[('neck',-9,3,-19)],anchor='hips')
    off=hero_at('holdfast','idle',16,-138,(-.578,.51,.007),.901,angles=[('head',-4,-3,36)],anchor='hips')
    if match:
        turn(on,'head',x=10 if i>=6 else 13,y=-5,z=-29 if i>=6 else -11)
        turn(off,'chest',z=14)
        turn(off,'neck',x=-11,z=43 if i>=6 else 23)
        turn(on,'upper.L',x=18,y=-7,z=-11)
        # Send the outgoing foot up into a last step.
        turn(off,'thigh.L',x=8,z=9)
        turn(off,'shin.L',x=23)
        place(off,-.596,.377,.003,anchor='hips')
        cloth(on)
        cloth(off)
    if i>=9:
        turn(on,'foot.L',y=-11,z=-21)
        turn(on,'foot.R',y=9,z=-7)
        place(on,.256,-.104,0,anchor='hips')
    a=joint(on,'upper.R')
    b=joint(off,'upper.R')
    # Ensure the two shoulder sockets can reach the contact without stretching either forearm.
    goal=a.lerp(b,.49)
    goal.z=at
    goal.x-=.001 if match else .052
    goal.y+=.053
    A=high_five(on,'R',goal+V((.035,-.061,-.069)),(.28,-.54,-1),(-.16,.08,1))
    B=high_five(off,'R',goal+V((-.039,.05,-.102)),(-.32,.52,-.79),(.18,-.044,1))
    contact=(A+B)*.5+V((0,-.009,.115))
    rise,roll,lens=cam_position
    cam=framing([on,off],1.109 if i>=6 else 1.176 if match else 1.137,1.43,rise,roll,lens,x=.018 if i>=6 else .008,y=-.021 if i>=6 else .002,look=contact,stop=2.34)
    print('DRAFT',project(contact),project(joint(on,'head')),project(joint(off,'head')),A,B)
    pitch(goal.x,match=match)
    sun=shine('#fff6b6',6.5)
    gold=shine('#ff9014',3.05)
    flash=contact+V((-.02,-.112,.014))
    glint(flash,.155 if match else .105,sun,-19)
    burst(flash,(0,0,.29),gold,.128,.253,11)
    detail(lamp('POINT',flash+V((.0,-.02,.05)),'#ffbf5e',.14,size=.118))
    body_light((-.07,0,1.32),1.82,'#4a9eff',ev=-1.08 if match else -.33)
    if match:relay_glow(on,off,contact,i)
    # The outgoing colours fade while a streak picks up the incoming runner.
    for s in range(0 if match else 3):
        p=joint(on,'hips')+V((-.15,.017,.134*s))
        stroke(p+V((-.72,.726,-.081)),p+V((-.36,.32,-.049)),p,.016 if s==0 else .008,gold)
    for leg in ('L','R'):
        p=joint(on,'foot.'+leg,1)
        if p.z<.39:
            burst(V((p.x,p.y,.034)),(-1,1,.61),gold,.14,.21,11)
    return bodies(on,off)


def cloth(player):
    for m in {s.material for mesh in player['body'] for s in mesh.material_slots if s.material}:
        if not m.name.startswith(('cloth','bone','skin')):continue
        nt,N,L=nodes(m)
        p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        uv=N('ShaderNodeTexCoord')
        f=N('ShaderNodeTexVoronoi')
        f.inputs['Scale'].default_value=123
        f.inputs['Randomness'].default_value=.18
        L(uv.outputs['Object'],f.inputs['Vector'])
        dst=p.inputs['Base Color']
        if dst.is_linked:
            glaze=N('ShaderNodeMixRGB')
            glaze.blend_type='MULTIPLY'
            glaze.inputs[0].default_value=.22
            L(dst.links[0].from_socket,glaze.inputs[1])
            L(f.outputs[0],glaze.inputs[2])
            L(glaze.outputs[0],dst)
        normal=N('ShaderNodeBump')
        normal.inputs['Strength'].default_value=.18
        normal.inputs['Distance'].default_value=.0019
        L(f.outputs[0],normal.inputs['Height'])
        L(normal.outputs[0],p.inputs['Normal'])


def relay_glow(a,b,meet,take):
    detail(lamp('SPOT',(.39,-2.4,1.77),'#ffd98c',2.44,to=meet,size=.22,angle=43,blend=.67))
    detail(lamp('SPOT',(-.34,1.96,3.1),'#46aaff',6.3,to=joint(a,'chest'),size=.23,angle=55,blend=.63))
    detail(lamp('POINT',meet,'#ffae41',.081,size=.15))
    # Wake lines point in opposite directions from the halfway mark.
    for s,h in [(1,a),(-1,b)]:
        hot=shine('#ff7315' if s==1 else '#5ab7ff',3.19)
        p=joint(h,'hips')
        for k in range(0 if take>=6 else 5):
            q=p+V((-.16*s,.066,.038*k-.086))
            d=V((-s*(1.72-k*.16),.1*s,.33*s))
            stroke(q,q+d*.67+V((.17*s,.146,-.29*s)),q+d,.014 if k==2 else .005,hot)
        # A curved streak from the heel carries the eye up to the oncoming player.
        if take>=6:
            # A pair of painted substitution arrows on either side of the touchline.
            side=-1 if h==b else 1
            hot=shine('#ff861c' if s==1 else '#2eb1ff',1.88)
            p=V((meet.x,0,.009))
            points=[p+V((x*s,y*s-.15,0)) for x,y in ((.09,1.35),(.193,1.35),(.193,-.73),(.34,-.73),(.124,-1.33),(-.024,-.73),(.09,-.73))]
            detail(mesh(points,[(0,1,2,6),(2,3,4,5,6)],hot,False,'Touchline'))
            for k in range(3):
                p=joint(h,'thigh.L')+V((-.07*s,.32,.064*k))
                stroke(p,p+V((-.43*s,.46,-.038)),p+V((-.81*s,.714,.096*s)),.008 if k==1 else .003,hot)
        foot=joint(h,'foot.R',1)
        for k in range(4):
            p=foot+V((.034*k,.014,.014*k))
            stroke(p,p+V((-.53*s,.37*s,-.067)),p+V((-.99*s,.85*s,.11+.047*k)),.007,hot)
    r=Random(86)
    paper=solid('#ff780a')
    for k in range(64):
        p=V((r.uniform(-2.23,2.3),r.uniform(.23,4.2),r.uniform(.1,3.1)))
        detail(block(p,(.034,.011,.082),paper,0,'Confetti',(k*31,k*47,k*64)))


scenes={'sign_sports':substitution}
