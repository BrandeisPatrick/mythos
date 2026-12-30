"""The city that slept through the end of the kingdom. Minutes have weight here."""
from .studio import *


def gear(at,r,theta,material,hub,missing=None):
    p=V(at)
    root=set(bpy.data.objects)
    hoop(p,r*.86,r*.119,material,rot=(90,0,0))
    disk(p,r*.246,r*.21,material,(90,0,0),24)
    disk(p,r*.111,r*.24,hub,(90,0,0),20)
    for j in range(16):
        a=tau*j/16
        if j!=missing:
            block(p+V((cos(a),0,sin(a)))*r,(r*.14,r*.17,r*.25),material,r*.012,'Tooth',(0,90-a*180/pi,0))
        if j%2==0:
            beam(p,p+V((cos(a),0,sin(a)))*r*.85,(r*.072,r*.135),material)
    return group(set(bpy.data.objects)-root,p,(0,theta,0),'Crown wheel')


def city(s,rain=False):
    rng=Random(33)
    stone=theater()
    roof=metal('#33435e')
    glass=shine('#ffd591',2.12)
    for j in range(2):
        for i in range(-7,8):
            height=rng.uniform(.73,2.42)*(1+j*.71)*s
            x=i*s*.73+(j-.36)*.87*s
            y=(3.96+3.36*j+rng.uniform(-.481,.48))*s
            width=rng.uniform(.39,.83)*s
            block((x,y,height*.5-1.6*s),(width*.94,width,height+1.9*s),stone)
            h=height-.65*s
            lathe('Copper roof',(x,y,h),[(width*.941,0),(.34*width,.69*s),(.043*width,.78*s)],roof,4,smooth=False,rot=(0,0,45))
            for k in range(3):
                for v in range(5):
                    pos=(x+(k-1)*width*.24,y-.517*width,h-(v+.5)*.26*s)
                    block(pos,(.13*width,.093*s,.133*s),glass if rng.random()<.153 else roof)
            if i%3==0:
                block((x+.21*s,y,h+.71*s),(.12*s,.12*s,.366*s),stone)
                steam=shine('#dedff1',1.14,.128)
                path=[V((x+.17*s+t*.75*s+.05*s*sin(t*16),y,h+.92*s+t*1.24*s)) for t in np.linspace(0.,1.,21)]
                tube(path,[s*(.04+.05*t) for t in np.linspace(0.,1.,21)],steam,7)
    if rain:
        for j in range(106):
            p=V((rng.uniform(-1.13,1.61),rng.uniform(-.86,2.83),rng.uniform(0,2.73)))*s
            q=p+V((.111,0,.239))*s
            tube([p,q],[.001*s,.002*s],shine('#eeeaff',1.12,.31),4).visible_shadow=False
    return stone,roof


def workshop(s,n,floor=True):
    slate=patina('Old iron','#242237','#797873',4,.29,.63,(.83,1.64,1),.042)
    beam_mat=metal('#2c343c')
    brass=metal('#ba7a41')
    fog=shine('#c4d9ff',2.97)
    dark=solid('#121022')
    block((0,6*s,1.3*s),(26*s,1.9*s,14*s),dark)
    if floor:
        for k in range(-8,9):
            block((k*.187*s,.01*s,-.129*s),(.184*s,8.2*s,.245*s),slate,.012*s)
    for k in range(-6,7):
        x=s*(k*.794-.71)
        beam((x,3*s,-2*s),(x,3*s,6.11*s),(.043*s,.112*s),beam_mat)
        for row in range(6):
            z=s*(.68*row-.44)
            block((x+.396*s,3.32*s,z),(.761*s,.067*s,.649*s),fog)
    for index,(x,y,z,r) in enumerate([(-1.06,1.331,.94,.68),(1.31,1.61,.314,.867),
            (.138,1.92,1.59,.57),(.882,1.127,1.831,.32),(-.79,1.012,.265,.415)]):
        layer=s*V((x*(-1 if n%2 else 1),y,z))
        gear(layer,s*r,index*17+11,slate if index%2 else brass,beam_mat,7 if index==3 else None)
    return beam_mat,slate,brass


def minute(a,b,x):
    # A minute hand has a stem, a little counterweight and a hollow lancet tip.
    u,v=V(a),V(b)
    axis=(v-u).normalized()
    side=V((axis.z,0,-axis.x)).normalized()
    tip=v-axis*.21*x
    gold=metal('#ffab31')
    detail(beam(u,tip,(.058*x,.036*x),gold,.008))
    for k in (-1,1):
        detail(beam(tip-axis*.132*x,tip+side*.079*x*k,(.051*x,.03*x),gold))
        detail(beam(tip+side*.079*x*k,v,(.04*x,.029*x),gold))
    detail(hoop(u,.116*x,.033*x,gold,(90,0,0)))
    detail(glint(v,.09*x,shine('#fffbb4',2.84),23))
    detail(lamp('POINT',v+V((0,-.07,.019))*x,'#ffa624',.34*x*x,size=.08*x))


def hold(i):
    t,yaw,rise,roll=[(24,-37,4,9),(34,31,-4,-19),(57,-33,11,17)][i]
    h=hero_at('pendulux','attack',t,yaw,
        angles=[('fist.L',0,0,8),('pend',-9,-18,13),('arm.R',-15,6,-14)])
    stop=joint(h,'fist.L',.49)
    center=joint(h,'body')
    framing([h],.974,1.29,rise,roll,46,y=-.034,x=.045,look=center,stop=1.61)
    iron,_,brass=workshop(2.14,1)
    # The fist is holding the next hour away from the ratchet.
    start=stop+V((.11,.01,-.71))
    end=stop+V((-.13,.01,1.08))
    minute(start,end,1.16)
    burst(stop,(0,0,.24),shine('#ffcc4b',3.06),.081,.39,8)
    detail(lamp('POINT',stop+V((0,-.12,.022)),'#ff6a11',.27,size=.13))
    body_light(center,2.3,'#ffd179',ev=-1.67)
    return bodies(h)


def steal(i):
    t,yaw,rise,roll=[(27,31,13,13),(43,-41,12,-16),(18,-27,4,21),(37,-35,14,-17),(43,-29,4,-11),(42,-15,12,-21)][i]
    h=hero_at('tickit','attack',t,yaw,xyz=(0,0,.61),angles=[('head',-6,9,8),('wing.L',-15,9,-13),
        ('wing.R',15,-9,12),('tail',-8,-16,9)])
    tip=joint(h,'beak',.92)
    framing([h],1.087,1.235,rise,roll,39,y=.097,look=tip,stop=1.69)
    slate,metallic=city(1.98)
    center=V((0,.2,-1.85))
    # Leave a clock without its minute hand just below the departing thief.
    disk(center,2.46,.32,slate,(90,0,0))
    hoop(center,2.39,.087,metallic,(90,0,0))
    for j in range(24):
        a=tau*j/24
        beam(center+V((cos(a)*2.03,-.175,sin(a)*2.03)),
            center+V((cos(a)*2.31,-.175,sin(a)*2.31)),(.065,.04),metallic)
    if i==1:minute(tip+V((-.53,-.076,.39)),tip+V((.6,-.076,-.5)),.73)
    else:
        point=joint(h,'beak',.78)+V((0,.006,.076))
        minute(point+V((-.219,.01,.22)),point+V((.667,.061,-.67)),.76)
    body_light(joint(h,'body'),2.37,'#ffaf3b',ev=-1.47)
    return bodies(h)


def grain(i):
    action,time,yaw,el,roll=[('defend',33,24,9,-8),('attack',49,-34,15,18),('idle',38,33,-7,-11)][i]
    h=hero_at('clepsamir',action,time,yaw,angles=[('jaw',9,0,0),('neck3',7,14,-17),('tip',8,4,-2)])
    head=joint(h,'head')
    framing([h],1.026,1.32,el,roll,48,y=.094,look=head,stop=1.94)
    workshop(2.41,2)
    # A spent king's circlet is nearly buried. The last grain bounces off a point.
    s=V((-.48,-.99,.12))
    gilt=metal('#cd8e42')
    detail(hoop(s,.31,.044,gilt,rot=(11,14,3)))
    for i in range(8):
        a=tau*i/8
        p=s+V((.31*cos(a),.31*sin(a),-.087*cos(a)))
        detail(lathe('Crown',p,[(.068,0),(.013,.163 if i%2 else .21)],gilt,9))
    rng=Random(35)
    for j in range(64):
        p=s+V((rng.uniform(-.56,.75),rng.uniform(-.14,.45),rng.uniform(-.095,-.03)))
        bead(p,(.024,.017,.01),gilt,n=6)
    detail(glint(s+V((0,0,.29)),.072,shine('#fff991',3),-19))
    body_light((0,0,1.32),2.3,'#f69d40',ev=-1.54)
    return bodies(h)

def breaking_bell(i):
    t,yaw,rise,roll=[(39,18,-13,-17),(52,-18,5,21),(27,-34,7,-5)][i]
    h=hero_at('tintamar','attack',t,yaw,(0,0,1.02),
              angles=[('ham.L',-13,12,-11),('ham.R',13,-15,6),('bell',3,3,7)])
    p=joint(h,'bell')
    framing([h],1.142,1.26,rise,roll,46,y=.077,look=p,stop=1.87)
    stone,roof=city(3.11)
    for x in [-3.94,3.96]:
        block((x,-.33,2.38),(.51,.5,7.46),stone,.04)
    block((0,.34,-.27),(9.4,7,.51),stone)
    # A cannon that will never be fired, and the white order to turn it back.
    for x in (-2.31,2.48):
        wheel=metal('#30253f')
        for n in (-.36,.36):
            disk((x+n,-.42,.52),.49,.11,wheel,(0,79,0),n=16)
        lathe('Cannon',(x,-.73,.675),[(.32,0),(.19,1.72),(.24,1.85),(.14,1.85),(.14,1.46)],wheel,20,(61,0,14))
    paper=solid('#fff8e4')
    strip=[V((-1.48+.18*j,-1.54+.31*sin(j*1.43),.54+.049*j+.24*cos(j*.71))) for j in range(16)]
    mesh([v+V((0,0,k*.24)) for v in strip for k in [-1,1]],[(j,j+1,j+3,j+2) for j in range(0,30,2)],paper,True,'Ceasefire')
    detail(hoop((0,0,.31),2.32,.046,shine('#ffb61a',3.2)))
    detail(lamp('AREA',(0,0,.11),'#ffc328',3.7,to=p,size=3.61))
    body_light(p,4.01,'#ff7213',ev=-1.57)
    return bodies(h)


def vanishing(i):
    clip,t,yaw,rise,roll=[('summon',78,-29,-8,13),('attack',39,28,17,-18),('idle',72,21,-3,6)][i]
    h=hero_at('campanorex',clip,t,yaw,(0,0,2),tilt=(-2,-6),
              angles=[('bell',21,9,-7),('crown',-3,6,-5)])
    p=joint(h,'clock')
    framing([h],1.11,1.406,rise,roll,38,y=.024,look=p,stop=1.84)
    stone,roof=city(3.41)
    # The empty footing of the tower is still there. The buildings fall away below.
    iron=metal('#271a12')
    for n in range(4):
        a=tau*(n+.5)/4
        q=V((cos(a)*2,sin(a)*2,.12))
        block(q+V((0,0,-.73)),(.77,.81,1.53),stone,.063)
        gear(q,.66,n*19,stone,iron)
        k=q+V((.18,-.11,1.76))
        stroke(q,q+V((-.28,.24,.96)),k,.091,shine('#ffdb54',2.2))
        burst(q+V((0,0,.74)),(0,0,1.2),shine('#fb9244',1.89),.13,.92,11,n+54)
    block((0,.5,-.492),(6.14,6.24,.91),stone)
    for side in (-1,1):
        for j in range(6):
            x=(3.73+j*.72)*side
            y=j*.71
            z=1.81+.43*sin(6*j)
            lathe('Dormer',(x,y,-3.87),[(.58,0),(.53,3.82+z),(.07,5.53+z)],roof,4,smooth=False)
    detail(lamp('AREA',(0,-1.41,.39),'#ffc328',29.1,to=p,size=2.63))
    body_light(p,6.8,'#ff8d23',ev=-1.63)
    return bodies(h)


def uphill(i):
    yaw,roll=[(24,-13),(-37,11),(18,19)][i]
    h=hero_at('engrenix','idle',37,yaw,angles=[('wheel',0,47,0)])
    p=joint(h,'body')
    framing([h],.98,1.21,11,roll,35,y=-.103,look=p,stop=1.17)
    stone,roof=city(.96,True)
    wall=patina('Slate street','#202031','#6c7582',4,.21,.43,(.74,4.35,1),.061)
    for j in range(-6,16):
        for n in range(-3,4):
            block(((n+.5*(j%2))*.61,j*.35,-.162),(.603,.336,.304),wall,.016)
    for side in [-1,1]:
        for j in range(7):
            x=side*1.41
            y=.87+j*.73
            block((x,y,.11),(.28,.711,.29),stone)
            if j%2==0:
                beam((x,y,0),(x,y,1.71),(.076,.079),roof)
                block((x,y,1.76),(.16,.18,.31),shine('#fff8d1',2.34))
    gear((-.64,3.17,1.87),1.29,47,metal('#a2855a'),roof,7)
    burst((0,0,.043),(-1.6,0,.31),shine('#fff195',2.81),.05,.22,10)
    detail(lamp('POINT',(0,-.08,.13),'#ffc616',.066,size=.04))
    body_light(p,1.41,'#ffac20',ev=-1.41)
    return bodies(h)


scenes={'pendulux':hold,'tickit':steal,'clepsamir':grain,'tintamar':breaking_bell,'campanorex':vanishing,'engrenix':uphill}

def stillness(i):
    if i>=3:return jam(i-3)
    # The gear is jammed between the teeth of an escapement, stopping the station.
    clock=hero_at('engrenix','defend',[29,43,18][i],[-26,14,27][i],(0,-.23,1.041),1.03)
    x=joint(clock,'wheel')
    framing([clock],.719,.936,[14,-8,7][i],[-23,14,11][i],42,y=.046,look=x,stop=1.39)
    iron,slate,brass=workshop(1.13,2)
    u=points(clock)
    p=V((u.max(0)+u.min(0))*.5)
    steel=metal('#3e5771')
    for side in (-1,1):
        pos=p+V((side*1.29,.14,side*.52))
        g=gear(pos,.99,42 if side<0 else -19,steel,brass)
        for ob in g.children:detail(ob)
        tip=pos.lerp(p,.62)
        burst(tip,(-side*.47,0,.261),shine('#ffbb4e',4.16),.18,.48,10,62+side)
        detail(glint(tip,.153,shine('#ffffdb',4.13),18))
    for j in range(-5,6):
        xx=j*.35
        block((xx,1.08,2.33),(.052,.12,1.78),iron,.013)
        block((xx-.13,1.18,1.24),(.23,.19,.71),slate,.011,'Barrier')
    body_light(p,1.58,'#ff8c27',ev=-1.47)
    return bodies(clock)


def hours_of_light(i):
    # The town comes alive as one mechanism when the tower reconnects.
    h=hero_at('campanorex','summon',[65,73,85][i],[-18,31,-33][i])
    framing([h],1.01,1.087,[31,27,11][i],[8,-12,-11][i],41,y=.16)
    city(2.76)
    bronze=metal('#bb8a39')
    for j in range(7):
        a=tau*j/7
        p=V((3.21*cos(a),3.21*sin(a),-.106))
        wheel=gear(p,1.616,7*j,bronze,solid('#4f708d'))
        wheel.rotation_euler=Euler((pi*.5,0,D(j*12)))
        for ob in wheel.children:detail(ob)
        detail(hoop(p,1.39,.041,shine('#fee287',3.31)))
    disk((0,0,-.36),5.6,.24,solid('#376971'))
    body_light((0,0,3.31),5.51,'#ffb337',ev=-1.54)
    detail(lamp('AREA',(0,-.44,.41),'#ffd047',14,to=(0,0,4),size=3.1))
    return bodies(h)


scenes.update({'field_clockwork':hours_of_light,'sign_clockwork':stillness})

def jam(i):
    # A stolen minute wedges under a dial hand. The gear is deliberately small here.
    h=hero_at('engrenix','defend',26,[-9,31,-23][i],scale=.638)
    framing([h],.468,.596,[7,-5,15][i],[-16,9,-8][i],47,x=-.12,y=.138)
    q=V((points(h).max(0)+points(h).min(0))*.5)
    pin=q+V((.38,.381,-.651))
    metalwork=metal('#10172c')
    brass=metal('#9d7d3b')
    theater()
    face=solid('#eee0c1',.71,.062,glow='#fdfaf6',power=.68)
    detail(disk(pin,1.447,.181,face,(90,0,0),n=72))
    for r in (1.183,1.34,1.41):
        detail(hoop(pin+V((0,-.093,0)),r,.026,brass,(90,0,0)))
    for j in range(60):
        a=tau*j/60
        a1=1.049 if j%5==0 else 1.139
        detail(beam(pin+V((cos(a)*a1,-.111,sin(a)*a1)),pin+V((cos(a)*1.241,-.111,sin(a)*1.241)),
            (.043 if j%5==0 else .014,.037),metalwork))
    p=pin+V((0,-.331,0))
    end=p+V((.04,0,1.361))
    tip=p+V((.692,0,.079))
    for to in [end,tip]:
        detail(beam(p,to,(.091,.039),metalwork,.011))
    detail(disk(p,.121,.156,brass,rot=(90,0,0)))
    k=p.lerp(end,.476)+V((0,-.116,.05))
    detail(glint(k,.144,shine('#fff3ce',4.3),21))
    burst(k,(-.6,0,1),shine('#ffdb47',3.76),.18,.44,9)
    for side in [-1,1]:
        gear(pin+V((side*1.36,.28,1.23)),.976,12*side,metalwork,brass)
    body_light(q,1.43,'#f2a52b',ev=-1.76)
    return bodies(h)
