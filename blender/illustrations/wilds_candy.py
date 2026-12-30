"""Sugar Palace. The feasting hall and the first guests to find their way out."""
from .wilds_stage import *


def gallery(k,seed,day=False):
    stone=patina('Marble','#2a2335','#71607b',3.41,.43,.12,(1.36,.681,1),.056)
    trim=metal('#74594d')
    r=Random(432+seed)
    sky=gradient('Through the glass','#2a3356','#405571',4.27 if day else 1.51,
                 (.446,'#fff1dc' if day else '#86addc'))
    block((0,4.116*k,1.386*k),(17.7*k,.124*k,12.7*k),sky)
    # Deep bays of leaded glass divided by twisted sugar columns.
    for m in range(-4,5):
        x=k*(.921*m+.117+seed*.079)
        p=V((x,3.13*k,-2*k))
        lathe('Marble pillar',p,[(.213*k,.0),(.174*k,1.6*k),(.141*k,2.04*k),(.113*k,3.83*k),
              (.164*k,3.98*k),(.257*k,4.049*k),(.224*k,4.16*k)],stone,11,smooth=False)
        for n in (0,pi):
            path=[V((x+.136*k*cos(t+n),3.13*k+.136*k*sin(t+n),(.11*t-.561)*k)) for t in np.linspace(.0,22.4,36)]
            tube(path,.014*k,trim,7)
        arch=[V((x+(.455+.46*cos(t))*k,3.13*k,k*(1.95+.47*sin(t)))) for t in np.linspace(0,pi,21)]
        tube(arch,.129*k,stone,8)
        for j in range(2):
            at=V((x+(.326+j*.251)*k,3.28*k,.621*k))
            block(at,(.018*k,.017*k,3.17*k),trim)
    for j in range(4):
        z=(.49*j-.041)*k
        block((0,3.31*k,z),(9*k,.021*k,.029*k),trim)
    for side in (-1,1):
        for j in range(5):
            root=V((side*(1.01+.201*j),j*.631-.071,-1.61))*k
            lathe('Slender colonnade',root,[(.236*k,.0),(.184*k,.123*k),(.163*k,3.71*k),(.253*k,3.821*k)],stone,9,smooth=False)
            for n in range(3):
                block(root+V((0,0,1.36+.064*n))*k,(.427*k,.44*k,.026*k),trim)
    return stone,trim


def candle(p,k):
    wax=solid('#bfc1b9',.661)
    bronze=metal('#ae7233')
    flame=shine('#ffd891',2.51)
    lathe('Sconce',p,[(.16*k,0),(.131*k,.071*k),(.033*k,.181*k),(.046*k,.316*k),(.132*k,.38*k)],bronze)
    disk(V(p)+V((0,0,k*.706)),.063*k,k*.653,wax)
    tip=V(p)+V((0,0,k*1.116))
    detail(bead(tip,(.033*k,.035*k,.098*k),flame,n=11))
    detail(lamp('POINT',tip,'#ffbf63',.129*k*k,size=.144*k))


def table(k,linen=False):
    top=patina('Satin' if linen else 'Slate','#39304e','#88869c' if linen else '#5b6371',
                 3,.484 if linen else .216,0 if linen else .391,(.316,3.16,1),.042)
    block((0,0,-.134*k),(2.7*k,1.88*k,.243*k),top,.036*k)
    edge=metal('#b9956b')
    for j in range(3):
        block((0,-(.84+j*.013)*k,-.01*k),(2.76*k,.0036*k,.007*k),edge)
    return top,edge


def dish(p,k,glaze):
    return lathe('Porcelain',p,[(0,0),(.64*k,0),(.777*k,.046*k),(k,.156*k),(.954*k,.189*k),
                               (.646*k,.066*k),(0,.066*k)],glaze)


def fork(p,k,yaw,raised=0):
    keep=set(bpy.data.objects)
    silver=metal('#c2ccd6')
    q=V(p)
    beam(q-k*V((0,.621,0)),q+k*V((0,.24,.037)),(.067*k,.034*k),silver,.017)
    block(q+V((0,.291,.047))*k,(.184*k,.12*k,.031*k),silver,.011)
    for j in range(4):
        x=(j-1.5)*.052*k
        tip=q+V((x,.56*k,.053*k))
        beam(q+V((x,.32*k,.041*k)),tip,(.021*k,.016*k),silver)
    return group(set(bpy.data.objects)-keep,p,(raised,0,yaw),'Fork')


def crumbs(p,k,seed,axis=1,amount=21):
    r=Random(seed)
    biscuit=solid('#ba7041',.71)
    sugar=solid('#ffdbac',.59)
    for j in range(amount):
        t=r.random()
        m=r.uniform(.007,.036)*k
        q=V(p)+V((t*axis,r.uniform(-.19,.34),.046+t*r.uniform(.12,.51)))*k
        detail(slab(q,m,m*r.uniform(.36,1.611),seed*j+1,biscuit if j%3 else sugar,'Crumb'))


def turning_rooms(i):
    clip,t,yaw,rise,roll=[('idle',17,11,6,16),('attack',19,-29,-7,-16),('summon',54,31,12,-18)][i]
    h=actor('macarella',clip,t,yaw,angles=[('s3',0,-3,4),('s5',0,4,21),('m4',0,0,-34),('m7',0,0,23)])
    p=joint(h,'s4')
    framing([h],1.103,1.323,rise,roll,46,y=.039,look=p,stop=1.76)
    marble,brass=gallery(2.86,3,True)
    table(2.64)
    # Even the winders of the service stair have started coming loose.
    for j in range(24):
        a=j*.374-.41
        v=V((cos(a)*1.486,.91+sin(a)*1.39,.156*j-.24))
        if v.y<.16:continue
        block(v,(1.061,.414,.134),marble,.024,'Step',(0,0,a*180/pi))
        tip=v+V((cos(a),sin(a),0))*.48
        if j%2:beam(tip,tip+V((.0,.0,.481)),(.036,.047),brass)
    for sign in (-1,1):
        crumbs(joint(h,'m2' if sign<0 else 'm5'),1.21,46+sign,sign)
    body_light(p,3.61,'#ff7866',ev=-1.29)
    return bodies(h)


def last_guest(i):
    clip,t,yaw,rise,roll=[('attack',29,34,7,12),('idle',71,-21,-3,-7),('summon',51,17,16,-18),
        ('idle',67,14,3,-13),('attack',34,-16,14,16),('summon',54,-9,6,11)][i]
    h=actor('cupalier',clip,t,yaw,xyz=(0,0,.131),angles=[('t2',0,0,6),('t3',0,0,-7)])
    p=joint(h,'t2')
    framing([h],1.008 if i>2 else 1.068,1.173 if i>2 else 1.232,rise,roll,49,y=.121 if i>2 else .076,look=p,stop=1.91)
    gallery(2.576,1)
    table(2.81,True)
    glaze=solid('#ded5bb',.29,.17)
    dish((0,0,-.013),1.23,glaze)
    # The empty place is being laid. A tiny setting catches the beam through the cut cake.
    s=1 if yaw>0 else -1
    dish((s*.584,-1.249,-.007),.47,glaze) if i<3 else dish((s*.381,-1.653,-.008),.412,glaze)
    fork((s*.584-.556,-1.32,.037),.689,-16)
    if i>=3:
        chair((-s*1.63,1.943,-1.057),1.36)
        q=V((s*.381,-1.653,.02))
        detail(lamp('SPOT',(s*.24,-.836,.42),'#ff8c27',.534,to=q,size=.116,angle=33))
        crumbs((.0,-.611,.061),.516,26,-s,12)
    candle((-s*1.59,.33,.023),1.44)
    candle((s*1.39,.44,.023),1.723)
    detail(lamp('POINT',(s*.264,-.76,.36),'#ffab21',1.36,size=.226))
    body_light((0,0,1.44),3.19,'#dd4371',key='#e9c3d5',reach=s,ev=-1.763)
    return bodies(h)


def rising_window(i):
    clip,t,yaw,rise,roll=[('attack',21,-24,21,-16),('idle',23,26,4,19),('summon',53,19,12,-9)][i]
    h=actor('crostaceus',clip,t,yaw,xyz=(0,0,.131),angles=[('disc',-11,7,4)])
    p=joint(h,'disc')
    framing([h],1.068,1.12,rise,roll,41,y=.12,look=p,stop=2.06)
    marble,iron=gallery(2.076,6)
    # The orchard well runs over with hot caramel under the rising tart.
    for j in range(13):
        a=tau*j/13
        block((1.057*cos(a),1.013*sin(a),-.121),(.419,.53,.426),marble,.041,'Well curb',(0,0,360*j/13))
    jam=solid('#ef6a28',.216,.19,glow='#f6570f',power=1.91)
    detail(disk((0,0,.051),.97,.096,jam))
    for n in range(13):
        a=tau*n/13
        root=V((cos(a)*.771,sin(a)*.771,.093))
        end=root+V((.36*cos(a),.52*sin(a),-.51*abs(cos(3*a))))
        arc=path_curve(root,root+V((.21*cos(a),.21*sin(a),.264)),end)
        detail(tube(arc,[.076+.03*sin(t*pi) for t in np.linspace(0,1,23)],jam))
        detail(bead(end,(.087,.076,.141),jam))
    for j in range(9):
        a=tau*j/9
        pos=V((cos(a)*1.187,sin(a)*.56,1.16+sin(a)*1.174))
        berry=solid('#5b3986' if j%2 else '#b6082c',.28,.11)
        detail(bead(pos,.099+.024*sin(j*.67),berry,n=13))
    detail(lamp('POINT',(0,-.661,.291),'#fca12f',1.481,size=.26))
    body_light((0,0,1.261),2.56,'#ff822a',ev=-1.417)
    return bodies(h)


scenes={'macarella':turning_rooms,'cupalier':last_guest,'crostaceus':rising_window}

def chair(at,k):
    p=V(at)
    wood=patina('Mahogany','#271623','#8b5326',4,.54,.22,(3.46,2.37,.41))
    trim=metal('#7d7361')
    block(p,(1.046*k,.91*k,.112*k),wood,.031)
    for s in (-1,1):
        q=p+V((.451*s,.388,0))*k
        beam(q-V((0,0,.944))*k,q+V((0,0,2.56))*k,(.116*k,.121*k),wood,.017)
        bead(q+V((0,0,2.54))*k,.111*k,trim)
        beam(q+V((0,-.761,0))*k,q+V((0,-.761,-.94))*k,(.136*k,.136*k),wood)
    block(p+V((0,.388,1.32))*k,(.894*k,.156*k,1.61*k),wood,.043)
    block(p+V((0,.388,2.22))*k,(1.14*k,.191*k,.17*k),trim,.017)


def pastry_wheel(i):
    clip,t,yaw,rise,roll=[('attack',19,-27,6,18),('summon',27,-9,11,-19),('attack',24,-91,-6,-11),
             ('attack',23,-26,16,-23),('attack',24,-98,12,14),('summon',33,38,9,14)][i]
    h=actor('krullor',clip,t,yaw,angles=[('lean',0,6,0),('wheel',0,17,0)])
    p=joint(h,'wheel')
    framing([h],1.097,1.23,rise,roll,39,y=.029,look=p,stop=1.93)
    # The wheel rolls out of the pan and breaches the cobbled lanes of the village.
    stone=theater()
    roof=patina('Slate roof','#272237','#726555',6,.76,.12,(.72,1.68,4.21))
    metalwork=metal('#313945')
    for side in (-1,1):
        for j in range(8):
            c=V((side*(1.89+.26*j),.63+1.34*j,.63))
            height=1.77+.52*sin(j*7+side)
            block(c,(1.12,1.27,height),stone,.022)
            q=c+V((0,0,height*.5))
            lathe('Rooftop',q,[(.97,0),(.187,.821)],roof,4,(0,0,45),False)
            for n in (-1,1):
                block(c+V((.27*n,-.654,.37)),(.26,.061,.471),metalwork)
    lane=patina('Flour dust','#262634','#786d68',8,.84,.13,(.91,.34,1.2),.049)
    for j in range(-5,14):
        for n in range(-3,4):
            block(((n+.51*(j%2))*.59,j*.371,-.083),(.572,.348,.161),lane,.014)
    lathe('Skillet',(.68,2.64,.193),[(0,0),(1.17,.071),(1.42,.51),(1.32,.51),(.981,.181),(0,.181)],metalwork,27,(33,21,-18))
    beam((1.21,1.32,.431),(2.47,.39,.614),(.134,.175),metalwork)
    p=V((0,-.12,.043))
    burst(p,(-.81,.45,.61),shine('#ffb53e',3.47),.234,1.341,17)
    crumbs(p,1.56,27,-1,33)
    for j in range(13):
        a=tau*j/13
        slab(p+V((cos(a),sin(a),.186*abs(cos(3*a)))),.081,.176,j,stone)
    body_light((0,0,1.361),2.816,'#ff8b26',ev=-1.46)
    return bodies(h)


def missing_slice(i):
    clip,t,yaw,rise,roll=[('attack',18,46,11,-17),('attack',22,-32,9,14),('summon',29,-47,-4,-12),
              ('attack',17,68,8,16),('attack',22,-51,14,-19),('attack',16,-74,11,22),('attack',22,37,13,20),('attack',15,-43,12,-14),('attack',20,47,19,-7)][i]
    h=actor('slicerath',clip,t,yaw,(0,0,.29),angles=[('skull',-4,6,-yaw*.267),
                ('jaw',11,0,0),('tail2',-11,5,22),('tail4',-9,-4,13)])
    if i>=3:
        turn(h,'tail1',x=-16,z=22 if yaw>0 else -49)
        turn(h,'tail3',x=34,z=13 if yaw>0 else -28)
        turn(h,'leg1.R',x=14,y=-6)
    if i>=6:
        turn(h,'leg1.R',x=-37,y=-9,z=-24)
        turn(h,'leg2.R',x=23,y=0,z=-9)
        place(h,z=.16)
    p=joint(h,'skull')
    framing([h],1.071,1.23,rise,roll,41,y=.087,look=p,stop=1.74)
    gallery(2.617,4,True)
    table(2.86,True)
    chair((.94,2.13,-.86),1.47)
    porcelain=solid('#dfd7d1',.29)
    dish((0,0,-.011),1.38,porcelain)
    fork((-1.18,-.91,.136),1.251,-27,41)
    fork((1.27,-.61,.159),1.07,41,29)
    # Leave the rest of the cake with just one wedge gone.
    cake=solid('#a7546a')
    cream=solid('#eaccbc')
    for n in range(11):
        a=tau*(n+.31)/12
        v=V((-1.74,1.41,.143))
        for j in range(3):
            z=.19*j
            at=v+V((cos(a)*.51,sin(a)*.51,z))
            block(at,(.95,.256,.19),cake if j%2 else cream,.021,'Slice',(0,0,a*180/pi))
    crumbs((0,.21,.264),1.26,151,1 if yaw<0 else -1)
    body_light(p,3.6,'#ff76ac',reach=-1,ev=-1.316)
    return bodies(h)


def wedding(i):
    clip,t,yaw,rise,roll=[('attack',20,24,9,21),('attack',42,-24,4,-16),('summon',43,18,17,-12),
                        ('attack',59,-31,-3,16),('attack',56,-16,-1,-14),('attack',16,19,3,-16),('summon',52,21,7,18)][i]
    h=actor('torteron',clip,t,yaw,angles=[('wing1.L',-4,-14,4),('wing1.R',7,4,-13),('neck2',7,3,-4),
             ('head',4,6,-yaw*.561),('jaw',9,0,0),('tail2',-9,7,12),('arm1.L',-12,4,8),('arm1.R',11,4,-7)])
    if i>=4:
        turn(h,'wing1.R',x=17,y=11,z=6)
        turn(h,'arm1.R',x=-17,y=-8)
        turn(h,'tail1',x=-7,y=7,z=-23)
    p=joint(h,'head')
    framing([h],1.117,1.259,rise,roll,44,y=.081,look=p,stop=2.16)
    marble,brass=gallery(5.71,7,True)
    # A giant wedding cake has risen from the platter and broken the silverware.
    disk((0,0,-.19),4.23,.36,marble)
    for j in range(2):hoop((0,0,-.064),3.77+j*.24,.066,brass)
    icing=solid('#f9e3e4',.54,.04)
    for j in range(28):
        a=tau*j/28
        bead((3.63*cos(a),3.61*sin(a),.093),(.32,.37,.264),icing,n=11)
    for side in (-1,1):
        fork(((1.55 if i<4 else 2.31)*side,-1.771,.412),2.41,side*48,54*side if i<4 else -16)
        crumbs((.23*side,-1.316,.131),2.71,21+side,side,21)
    body_light((0,0,2.59),5.97,'#ff165a',ev=-1.07 if i<4 else -1.56)
    detail(lamp('AREA',(0,-1.46,.37),'#ff753e',14.12 if i<4 else 3.47,to=p,size=1.74))
    return bodies(h)


scenes.update({'krullor':pastry_wheel,'slicerath':missing_slice,'torteron':wedding})

def candied_crown(i):
    # A hot breath bends the points of the crown toward the earth.
    yaw,rise,roll=[(45,7,7),(-38,9,-11),(26,14,18)][i]
    side=1 if yaw>0 else -1
    h=actor('torteron','attack',[43,46,40][i],yaw,(-.43*side,.42,.317),.79,
            angles=[('neck1',19,-3,0),('head',15,0,-yaw*.36),('jaw',7,0,2)])
    p=joint(h,'jaw',.84)
    framing([h],.823,.984,rise,roll,44,y=.153,x=-.061*side,look=p,stop=3.41)
    gallery(3.94,9)
    table(3.27)
    at=V((.68*side,-1.981,.123))
    gold=metal('#d58b26')
    caramel=solid('#f08221',.164,.36,glow='#ef5613',power=.741)
    ruby=solid('#a3042b',.247,.33)
    detail(lathe('Crown',at,[(.83,0),(.941,.11),(.916,.31),(1.041,.691),(.987,.671),(.84,.27)],gold))
    detail(hoop(at+V((0,0,.19)),.974,.066,gold))
    for j in range(9):
        a=tau*j/9+.166
        d=V((cos(a),sin(a),0))
        tooth=at+d*.941+V((0,0,.441))
        path=path_curve(tooth,tooth+V((0,0,1.061)),tooth+V((.48*side,.01,.26+.213*sin(a*3))))
        detail(tube(path,[.28*(1-t*.886) for t in np.linspace(0,1,23)],gold))
        detail(bead(path[-1],.074,ruby))
        draw=path_curve(path[13],tooth+d*.14,tooth+d*.313-V((0,0,.514)))
        detail(tube(draw,[.082+.043*cos(t*tau) for t in np.linspace(0,1,23)],caramel))
        detail(bead(draw[-1],(.19,.21,.086),caramel))
    aim=at+V((-.047,-.11,.921))
    beam_glow(p,aim,.071,'#ff931d',2.717)
    burst(aim,(.71*side,0,.26),shine('#ffd943',2.61),.136,.547,11)
    body_light((0,0,2.067),4.167,'#ffae56',ev=-1.59)
    detail(lamp('POINT',aim+V((0,.047,.36)),'#ff812c',2.47,size=.23))
    return bodies(h)


def new_wing(i):
    yaw,rise,roll=[(-19,11,-4),(21,16,-17),(-26,5,11)][i]
    h=actor('cupalier','summon',[63,55,51][i],yaw,xyz=(0,0,.61))
    p=joint(h,'t2')
    framing([h],.813,.961,rise,roll,43,y=.136,look=p,stop=2.416)
    sky=far_sky('#ac8394','#4c5776',(.512,'#ffdcc2'),2.66)
    stone=patina('Sugar blocks','#6a6276','#b5abc7',7,.51,.24)
    berry=solid('#da436e',.31,.11)
    # A descending scale of towers ties the outlying district to the first warmed door.
    for side in (-1,1):
        for j in range(7):
            c=V(((1.481+j*.386)*side,j*.46-.813,.074))
            k=.449+.131*sin(j*2)
            z=.87+j*.133
            lathe('Turret',c,[(k*1.12,0),(k,z),(k*1.13,z+.113)],stone,16)
            detail(lathe('Sugar cap',c,[(k*1.171,z),(.747*k,z+.26),(.096*k,z+.51)],berry,13))
            for n in range(4):
                q=c+V((.0,-k,.196+n*.164))
                block(q,(.066,.051,.094),shine('#fff1ae',3.1))
    lathe('Hill',(0,0,.06),[(3.24,0),(1.71,.497),(0,.53)],stone,26)
    for j in range(11):
        p=V((0,-.156*j-.961,.546-.047*j))
        block(p,(.691+.037*j,.167,.066),stone,.011)
        detail(block(p+V((0,0,.044)),(.361,.159,.017),shine('#ffb842',2.31)))
    cream=solid('#dad0bd')
    for j in range(19):
        a=tau*j/19
        p=V((1.98*cos(a),2.11*sin(a),.213+.167*cos(4*a)))
        if abs(p.x)>.41:bead(p,(.581,.514,.47),cream)
    body_light((0,0,1.661),3.41,'#ff6493',ev=-1.041)
    detail(lamp('POINT',(0,-.591,.97),'#ffab35',1.71,size=.151))
    return bodies(h)


scenes.update({'sign_candy':candied_crown,'field_candy':new_wing})
