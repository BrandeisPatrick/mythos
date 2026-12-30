"""The Midnight Circuit. One long lap along the roofs, bridges and tunnels over the city."""
from .machines_bench import *


def city(seed):
    rng=Random(seed)
    far_sky('#657694','#181d34',(.471,'#bbc6da'),1.86)
    ink,slate,gray,lamps=alloy()
    dark=solid('#1b2843',.45,.26)
    for k in range(24):
        x=-17+(k%12)*3.01+rng.uniform(-.77,.77)
        y=rng.uniform(8.4,10.74)+k//12*4.37
        size=rng.uniform(.71,2.71)
        top=rng.uniform(2.86,9.47)*(.51 if abs(x)<3 else 1)
        block((x,y,top-11.7),(size,size,23.4),dark if k%3 else ink,.17)
        for j in range(11):
            z=top-.47-j*.674
            if rng.random()>.35:block((x,y-size*.507,z),(size*.89,.037,.087),lamps)
        if k%2==1:
            block((x,y,top+.17),(size*.47,size*.61,.45),gray)
            tube([(x,y,top+.31),(x,y,top+2.1)],.024,gray,6)
            bead((x,y,top+2.1),.058,lamps,n=7)


def bend(t,x=0,z=0,r=18,b=.21,grade=0):
    # Horizontal circle with a progressively banked verge, flattening under the subject.
    k=t/r
    cen=V((r*(1-cos(k)),r*sin(k),grade*t))
    right=V((cos(k),-sin(k),0))
    tilt=b*sin(min(1,max(0,(t-.3)/7))*pi*.5)
    return cen+right*(x*cos(tilt)-z*sin(tilt))+V((0,0,z*cos(tilt)+x*sin(tilt)))


def ribbon(track,u0,u1,z0,z1,paint,span=(-9,24),n=65,name='Road surface'):
    pts=[]
    for t in np.linspace(*span,n):
        pts.extend([track(t,u0,z0),track(t,u1,z1)])
    return mesh(pts,[(i,i+1,i+3,i+2) for i in range(0,len(pts)-2,2)],paint,True,name)


def lap(seed,r=18,bank=.17,grade=.021,yaw=0,span=2.91,rail=.71,lanes=True):
    city(seed)
    ash,al,tar,white=alloy()
    lime=shine('#c4ff24',4.31)
    rubber=patina('Banked raceway','#0d121f','#323744',7,.29,.12,(2.13,.18,1),.013)
    def track(t,u=0,z=0):
        return Matrix.Rotation(D(yaw),3,'Z')@bend(t,u,z,r,bank,grade)
    ribbon(track,-span,span,0,0,rubber)
    for s in [-1,1]:
        v=span*s
        ribbon(track,v,v,0,rail,ash)
        ribbon(track,v,v+s*.27,rail,rail,tar)
        ribbon(track,v-.024*s,v-.024*s,rail*.573,rail*.857,white)
        detail(ribbon(track,v*.93,v*.97,.011,.011,lime))
        if lanes:
            ribbon(track,v*.71,v*.732,.014,.014,al)
            for j in range(10):
                t=2.1*j-3.9
                ribbon(track,v*.371,v*.409,.013,.013,white,(t,t+1.21),6)
        for i in range(-2,10):
            p=track(i*1.72,v-.061*s,rail*.5)
            block(p,(.127,.19,rail*1.13),tar,.018)
            block(p+V((0,0,rail*.449)),(.121,.183,.089),white)
    return track,(ash,al,tar,white),lime


def lights(h,source,span=3.7,keyside=1):
    flood(V(source)+V((0,.14,0)),.39,'#b5ff2f')
    body_light((0,0,1.33),span,'#daff07',key='#e9f8ff',ev=-1.04,reach=keyside)


def slip(h,jets,k=.73,turn=0,heat='#c7ff14'):
    out=[]
    for i,name in enumerate(jets):
        p=joint(h,name)
        d=(p-joint(h,'head')).normalized()
        if d.length<.15:d=V((0,1,0))
        d.z*=.31
        d.normalize()
        m=V((turn,0,.08))
        for w,c,power in [(.13,heat,4.97),(.049,'#fffdb2',9.4)]:
            q=p+d*.46*k
            stroke(p,q+d*k,p+d*(2.14*k)+m,w*k,shine(c,power),19)
        flood(p+d*.48*k,.127*k*k,heat,.24)
        out.append(p)
    return out[0]


def rain(line,x,y,scale,seed,lights,slant=1):
    r=Random(seed)
    spray=shine('#ccd8fa',2.44,.77)
    for j in range(13):
        dx=r.uniform(.13,.94)*scale*slant
        t=y+r.uniform(-.13,.27)*scale
        k=r.uniform(.34,1.02)*scale
        p=line(t,x,.021)
        stroke(p,line(t+k*.73,x+dx*.62,k*r.uniform(.32,.89)),line(t+k*1.92,x+dx,.04),
               r.uniform(.005,.022)*scale,spray if j%5 else lights,n=13,w=5)
    shower(line(y+.79*scale,x+slant*.45*scale,.25*scale),(.52*scale,.96*scale,.21*scale),
           spray,seed,41,lean=-.87)


def highrises(n):
    """Torquebull tears through a finish ribbon while the grandstand lights are still changing."""
    clip,t,yaw,rise,roll,lens=[
        ('summon',19,25,18,18,42),('attack',32,-26,16,-23,41),
        ('idle',26,-35,7,-19,38),('attack',38,32,11,27,46),
        ('attack',33,-31,26,-18,44),('summon',20,46,15,19,44),
        ('idle',26,-42,14,-21,41)][n]
    h=hero_at('torquebull',clip,t,yaw,(0,0,.06),scale=.71)
    portrait(h,'hubRL',roll,rise,lens,width=1.135,height=1.41)
    route,m,lime=lap(12,r=-21,bank=.45,yaw=yaw*.72,rail=.56)
    a,b,c,d=m
    # Multiple timing gates grow narrower toward the distant end of the straight.
    for j in range(6):
        for s in [-1,1]:
            t=1.87+j*2.43
            beam(route(t,2.83*s,.2),route(t,2.83*s,3.61),(.18,.21),b,.023)
            beam(route(t,2.83*s,3.61),route(t,2.14*s,4.21),(.18,.21),b,.02)
            beam(route(t,2.14*s,4.21),route(t,0,4.21),(.24,.28),a,.037)
            beam(route(t,1.57*s,4),route(t,.16*s,4),(.11,.14),d,.031)
            if j<3:
                beam(route(t,2.74*s,1.72),route(t,2.74*s,3.31),(.11,.043),d)
    front=V((sin(D(yaw)),-cos(D(yaw)),0))
    tip=V(points(h)[(points(h)@np.array(front)).argmax()])
    for s in [-1,1]:
        # The checkered tape has just parted at the nose of the spear.
        line=[]
        for j in range(21):
            u=j*.05
            p=tip+V(((.18+2.92*u)*s,.045+1.29*u+.31*sin(7.4*u+s)*u,
                     s*.126+.35*sin(10*u+s)*(.29+u)))
            if n>=4:
                p=tip+V((s*(.13+2.86*u),-.05+.82*u+u*.43*sin(7*u+s),
                         -.13-.72*u+.31*sin(12*u+s)*u))
            line.append(p)
        for j in range(20):
            for i in [0,1]:
                low=V((0,0,(i-1)*.096))
                high=low+V((0,0,.096))
                mesh([line[j]+low,line[j+1]+low,line[j+1]+high,line[j]+high],[(0,1,2,3)],
                     d if (i+j)%2 else c,False,'Finish tape')
    rain(route,-.84,.34,1.14,17,lime,-1)
    rain(route,.84,.34,1.14,24,lime)
    lights(h,slip(h,['jet_main'],1.32),4.36)
    return bodies(h)


def spark(n):
    """The engine has blown its test stand on the inside of the first curve."""
    clip,t,yaw,roll,rise,lens=[
        ('idle',19,-44,-13,19,39),('summon',40,29,21,29,46),
        ('attack',21,-27,22,37,36),('attack',11,53,-26,9,42),
        ('idle',15,-58,-24,24,42),('attack',22,63,18,23,44),('summon',32,-37,-16,6,44)][n]
    h=hero_at('kartouche',clip,t,yaw,(0,0,.57),scale=1.34)
    if n>=4:move(h,(0,0,.51))
    portrait(h,'chest',roll,rise,lens,width=.97 if n>=4 else 1.09,y=.121 if n>=4 else .026)
    route,m,lime=lap(23,r=11,bank=-.58,yaw=21,span=2.34,rail=.34,lanes=False)
    a,b,c,d=m
    for s in [-1,1]:
        q=route(.51,s*.98,.33)
        block(q,(.67,1.44,.29),c,.05,rot=(0,0,21))
        p=q+V((s*.51,0,.85))
        beam(q,p,(.24,.44),b,.019)
        disk(p,.24,.71,c,(90,0,21))
        disk(p+V((.14,-.37,0)),.16,.04,a,(90,0,21))
        detail(block(p,(.14,.76,.17),lime,.031,rot=(0,0,21)))
        burst(p,(s,-.08,.67),shine('#ffc231',7.21),.027,.98,10,32+s)
        vapor(p,(s*.81,.71,.28),.39,seed=16+s)
        for i in range(3):
            t=2.5+i*2.16
            beam(route(t,s*2.21,.12),route(t,s*1.86,2.78),(.37,.38),a)
            beam(route(t,s*1.86,2.78),route(t,0,3.61),(.12,.23),b)
            beam(route(t,s*2.08,.71),route(t,s*1.81,2.41),(.12,.12),d)
    p=slip(h,['jet_e'],1.51,turn=.38)
    if n>=4:
        d=(p-joint(h,'head')).normalized()
        end=p+d*2.12
        beam_glow(p,end,.22,'#ff8e31',7.71)
        for j in range(3):
            direction=d+V((0,0,(j-1)*.112))
            stroke(p,p+direction,p+direction*(1.51+j*.35),.067,shine('#ffd055',9.6))
        flood(p+d*.41,.786,'#ff9d22')
    lights(h,p,2.69,-1)
    return bodies(h)


def curb(n):
    """Rimbolo is free, and its first bounce has carved a track along the wet guard rail."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',27,61,11,14,45),('defend',28,-38,20,-17,43),
        ('summon',12,114,6,-14,40),('idle',24,-21,41,35,45),
        ('attack',38,53,9,16,46),('attack',27,43,11,-20,42),('idle',21,-19,33,28,45)][n]
    h=hero_at('rimbolo',clip,t,yaw,(0,0,.011),scale=1.49)
    portrait(h,'hips',roll,rise,lens,height=1.45)
    route,m,lime=lap(41,r=-13,bank=.67,grade=.12,yaw=-24,span=2.06,rail=.91)
    a,b,c,d=m
    p=points(h)
    q=V(p[p[:,2].argmin()])
    for i in range(3):
        stroke(q+V((i*.06,0,0)),route(2.13,.07*i,.061),route(6,.1*i,.43),.027,lime)
    burst(q,(.86,1,.08),shine('#ffea84',7.86),.079,1.16,14)
    rain(route,q.x,q.y,1.16,53,lime,-1)
    rain(route,q.x,q.y,1.36,57,lime)
    for i in range(5):
        t=i*1.06+.32
        p=route(t,1.79,.91)
        q1=route(t,1.81,1.68)
        beam(p,q1,(.11,.37),b)
        beam(p+V((-.13,0,.11)),q1+V((-.13,0,-.087)),(.07,.34),d)
    if n>=4:
        burst(q,(-.67,-.77,.32),shine('#ffcc54',8.5),.22,1.42,23,45)
        vapor(q,(-.88,.21,.58),.41,seed=29)
        flood(q,.63,'#ffaa24')
    lights(h,q,3.19)
    return bodies(h)


def slash(n):
    """Behemotor's first low pass takes the corner off a wall of crash blocks."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',34,-23,25,-18,45),('attack',47,36,18,21,45),
        ('summon',14,24,33,8,46),('idle',26,-46,39,-24,47),
        ('idle',26,-41,44,-13,47),('idle',36,-49,49,-5,43),('attack',25,36,46,9,46)][n]
    h=hero_at('behemotor',clip,t,yaw,(0,0,.033),scale=.736)
    portrait(h,'hubRL',roll,rise,lens)
    route,m,lime=lap(36,r=13,bank=-.64,yaw=9,rail=.44)
    a,b,c,d=m
    p=points(h)
    toe=V(p[p[:,2].argmin()])
    for i in range(10):
        block((toe.x+1.08,toe.y+.4+i*.49,.17),(.64,.46,.34),b if i%2 else c,.045)
        block((toe.x+1.08,toe.y+.4+i*.49,.412),(.61,.455,.14),d if i%2 else a,.029)
    pieces=[(.35,.38,.31),(.56,.14,.78),(.87,.34,1.01),(1.61,.46,1.07)]
    for j,v in enumerate(pieces):
        block(toe+V(v),(.39,.43,.24),a if j%2 else b,.04,rot=(36+j*44,18*j,31*j))
    rubble(toe,.11,1.24,1.03,b,33,21)
    burst(toe,(.64,.32,.34),shine('#ffb52e',9.82),.128,1.47,23)
    flood(toe,.48,'#ffab39')
    lights(h,slip(h,['jet_m'],1.26),3.92,1 if n>=4 else -1)
    if n>=4:bpy.context.scene.view_settings.exposure=-1.65
    return bodies(h)


def crossing(n):
    """The five-finned racer launches on the third green."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',41,42,17,16,44),('attack',36,-42,19,-19,43),
        ('summon',27,21,24,19,41),('idle',6,-36,21,11,45),
        ('idle',6,-32,24,14,42),('attack',42,29,21,22,39),
        ('attack',45,-23,26,17,45)][n]
    h=hero_at('quartermane',clip,t,yaw,(0,0,.24),scale=.768)
    portrait(h,'chest',roll,rise,lens,y=-.04 if n>=4 else .016)
    route,m,lime=lap(73,r=75,bank=-.31,yaw=yaw*.73,rail=.43)
    a,b,c,d=m
    # Signal bar suspended over a long empty straight. The lamps closest to the marshal have just lit.
    for i in range(3):
        pos=route(1.61+3.41*i,0,3.47 if n<4 else 2.92)
        if n>=4:pos.x*=.27
        block(pos,(6.72,.39,.37),a,.07)
        for s in [-1,1]:
            p=pos+V((s*3.12,0,0))
            beam(p,p-V((0,0,3.7)),(.24,.28),b,.018)
            beam(p-V((0,0,.24)),p-V((s*1.19,0,1.21)),(.17,.19),c)
        for j in range(3):
            p=pos+V(((j-1)*.76,-.23,-.18))
            block(p,(.74,.38,.97),c,.09)
            disk(p+V((0,-.188,0)),.319,.11,b,(90,0,0))
            bulb=disk(p+V((0,-.239,0)),.257,.043,lime if i==0 else d,(90,0,0))
            if i==0:detail(bulb)
        if i==0:flood(pos+V((0,-.29,-.58)),.47,'#c1ff24')
    for s in [-1,1]:
        ribbon(route,2.24*s,2.47*s,.39,.44,a)
        for j in range(9):
            ribbon(route,2.28*s,2.41*s,.48,.518,d,(j*.94-.39,j*.94+.21),5)
        rain(route,s*.96,.83,1.27,39+s,lime,s)
    lights(h,slip(h,['jet_mL','jet_mR'],1.49),4.36)
    return bodies(h)


def hairpin(n):
    """Driftara rides the very last inch of curb on the upper switchback."""
    clip,t,yaw,rise,roll,lens=[
        ('attack',21,32,43,13,47),('attack',29,-14,56,17,46),
        ('idle',62,37,52,-12,45),('summon',26,-34,33,-19,42),
        ('attack',29,-6,57,5,43),('idle',53,14,47,-19,47),
        ('summon',25,14,42,29,43)][n]
    h=hero_at('driftara',clip,t,yaw,(0,0,.18),scale=.879)
    portrait(h,'chest',roll,rise,lens,width=1.14,height=1.41)
    route,m,lime=lap(8,r=6.1,bank=-.74,grade=.043,yaw=-25,rail=.13,span=2.35,lanes=False)
    a,b,c,d=m
    for i in range(22):
        t=i*.68-2.94
        ribbon(route,1.98,2.33,.021,.126,b if i%2 else d,(t,t+.626),8)
        ribbon(route,-2.16,-1.99,.136,.02,b if i%2 else c,(t,t+.626),8)
    for i in range(12):
        t=i*.93-1.13
        p=route(t,-2.27)
        beam(p,p-V((0,0,2.86)),(.21,.24),c)
        detail(bead(p+V((0,0,.12)),.069,lime))
    start=points(h)
    edge=V(start[start[:,2].argmin()])
    for j in range(3):
        u=-1.62+j*.129
        marks=[edge,route(.64,u,.23),route(2.9,u,.09),route(5.15,u,.12),route(8.12,u,.08)]
        feather_paths(marks,.046/(j+1),lime)
    burst(edge,(.14,.62,.054),shine('#ffc630',7.51),.05,.86,15,27)
    rain(route,-1.57,.06,1.48,83,lime,-1)
    lights(h,slip(h,['jet_mL','jet_mR'],1.01,turn=.56),4.39,-1 if n<4 else 1)
    if n>=4:bpy.context.scene.view_settings.exposure=-1.71
    return bodies(h)


def lastlight(n):
    """Endurion finds an empty service tunnel and lights up its flooded floor."""
    clip,t,yaw,rise,roll,lens=[
        ('summon',16,32,31,13,38),('idle',28,-28,37,-26,41),
        ('attack',30,13,23,14,39),('summon',8,-31,27,-14,46),
        ('idle',46,25,37,8,44),('idle',65,19,31,14,43),('summon',10,-21,39,13,46)][n]
    h=hero_at('endurion',clip,t,yaw,(0,0,.31),scale=.71)
    portrait(h,'hips',roll,rise,lens,width=1.14,height=1.37)
    route,m,lime=lap(28,r=-63,bank=.31,yaw=-13,rail=.21,grade=0)
    a,b,c,d=m
    for i in range(7):
        t=1.61+i*1.89
        center=route(t,0,.39)
        hoop(center,3.04,.23,a,(90,0,-13),n=44)
        hoop(center+V((-.03,-.18,0)),2.91,.037,d,(90,0,-13),n=44)
        for s in [-1,1]:
            p=route(t,s*2.64,1.46)
            tube([p,p+V((s*.22,-.06,-1.21))],.164,b,7)
    # Two working searchlights with narrow beams of spray.
    p=points(h)
    for s in [-1,1]:
        x=V(p[(s*p[:,0]-.037*p[:,1]).argmax()])
        q=x+V((-.13*s,-2.91,-x.z+.061))
        detail(lamp('SPOT',x,'#d5ff53',4.42,to=q,size=.09,angle=17,blend=.38))
        detail(tube([x,q],[.022,.296],shine('#e6ffbc',3.79,.151),14)).visible_shadow=False
        detail(bead(x,.062,shine('#f7ffb0',8.22)))
        rain(route,s*1.62,-1.06,1.39,97+s,lime,s)
    lights(h,slip(h,['jet_mL','jet_mR'],1.36),4.09,-1 if n>=4 else 1)
    if n>=4:bpy.context.scene.view_settings.exposure=-1.62
    return bodies(h)


def flyover(n):
    """The circuit itself is a power rail. An old induction loop in the road lights up."""
    t,yaw,rise,roll,lens=[
        (29,26,9,8,42),(20,-21,19,-23,42),(13,41,31,-14,39),
                      (23,11,32,16,47),(19,-29,26,-6,51),(24,25,26,13,42)][n]
    h=hero_at('endurion','summon',t,yaw,(0,0,.29 if n<3 else .82),scale=.623)
    portrait(h,'hips',roll,rise,lens,width=.936,height=.94,y=.106)
    route,m,lime=lap(78,r=13,bank=-.42,grade=.12 if n>=3 else .26,yaw=13,rail=.34,span=2.56,lanes=n<3)
    a,b,c,d=m
    # The road curves up above the skyline and passes over itself again.
    for radius,w,mat in [(4.61,.23,c),(4.37,.068,b),(4.29,.021,lime),(4.18,.079,d)]:
        path=[]
        for i in range(69):
            theta=i*tau/68
            path.append(V((radius*cos(theta),4.02+theta*.29,3.6+radius*sin(theta))))
        o=tube(path,w,mat,n=8)
        if mat==lime:detail(o)
    for i in range(-2,6):
        t=-.59+i*.73
        h0=.013
        for s in [-1,1]:
            x=2.13*s
            p=route(t,x,h0)
            q=route(t-.96,x*.29,h0)
            m1=lime if i<2 else d
            if n>=3:
                o=mesh([route(t,x,.018),route(t-.72,0,.018),route(t-.93,0,.018),route(t-.21,x,.018)],[(0,1,2,3)],m1,False,'Charger')
            else:o=beam(p,q,(.148,.042),m1)
            if m1==lime:detail(o)
            if i<2:
                flood(q+V((0,0,.16)),.21,'#cbfd22')
    for s in [-1,1]:
        p=joint(h,'hubRL' if s==1 else 'hubRR')
        q=V((p.x,p.y,.031))
        detail(tube([p,q],[.16,.31],shine('#ccff37',3.98,.26),12)).visible_shadow=False
        burst(q,(.18*s,.81,.28),lime,.12,.94,9,79+s)
    lights(h,slip(h,['jet_mL','jet_mR'],1.43),3.72,-1 if n>=3 else 1)
    if n>=3:bpy.context.scene.view_settings.exposure=-1.91
    return bodies(h)


def pass_on_inside(n):
    """Kartouche finds a line beneath a much larger craft on the raised switchback."""
    sign,roll,rise,lens,yaw=[(1,14,16,41,27),(-1,-22,19,39,-33),(1,21,23,44,-31),
                          (1,16,24,47,-22),(-1,-16,28,51,29),(-1,12,31,43,-34)][n]
    h=hero_at('kartouche','attack',14,yaw,(-.51*sign,-.67,.26),scale=1.19)
    f=hero_at('behemotor','summon',14 if n<3 else 31,yaw+11,
              (.45*sign,1.36,1.36 if n<3 else 1.68),scale=.61,
              tilt=(5,13*sign if n<3 else -14*sign))
    framing([h,f],1.117,1.33,rise,roll,lens,y=.027,look=joint(h,'hips'),stop=2.46)
    route,m,lime=lap(73,r=-14,bank=.49,yaw=11,rail=.51,span=2.57)
    a,b,c,d=m
    for j in range(4):
        p=route(2.81*j,-2.54*sign,.61)
        q=route(2.81*j,-2.41*sign,2.76)
        beam(p,q,(.14,.13),a)
        beam(q,q+V((.62*sign,0,0)),(.24,.14),b)
        beam(q+V((0,0,-.11)),q+V((.62*sign,0,-.11)),(.22,.048),d)
    tip=joint(h,'jet_e')
    for i in range(3):
        feather_paths([tip,route(.43,-1.03*sign,.65+i*.079),route(2.06,-1.68*sign,.413+i*.106),
                       route(4.12,-.71*sign,.38+i*.14),route(7.1,.71*sign,.76)],.067/(1+i),lime)
    rain(route,-.39*sign,-1.37,1.28,48,lime,-sign)
    lights(h,tip,3.31,-1)
    return bodies(h,f)


scenes={
    'torquebull':highrises, 'kartouche':spark, 'rimbolo':curb,
    'behemotor':slash, 'quartermane':crossing, 'driftara':hairpin,
    'endurion':lastlight, 'field_racer':flyover, 'sign_racer':pass_on_inside,
}
