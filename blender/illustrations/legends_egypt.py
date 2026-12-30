"""House of Two Suns. The king kept his gold. The insects stole the morning."""
from .studio import *


def sandstone():
    return patina('Weathered sandstone','#564337','#c3ad8d',5,.74,.06,(1.081,.83,3.646),.065)


def loose_sand():
    return patina('Windblown sand','#756462','#b5a67f',7,.84,.02,(.419,4.22,.69),.041)


def dune_sea(s):
    far_sky('#aba693','#656275',(.496,'#fff7dc'),3.79)
    sand=loose_sand()
    n=76
    def ridge(x,y):
        k=abs(sin(y*1.46+.3*sin(x*1.68)+.163*cos(x*3.38)))
        return .017*sin(x*5.64+y*8.84)-.016 + max(0,min(1,(y-1.)*.62))*(.731-.764*k)
    pts=[V((x,y,ridge(x,y)))*s for x in np.linspace(-9.,9.,n) for y in np.linspace(-3.7,9.2,n)]
    mesh(pts,[(k,k+n,k+n+1,k+1) for k in range(n*n-n) if k%n!=n-1],sand,True,'Shifting dunes')
    rock=sandstone()
    for j in range(4):
        p=V(((-1)**j*(2.22+j*.86),6.73+.06*j,.51))*s
        r=(1.26+.49*cos(j*4.96))*s
        lathe('Monument',p,[(1.21*r,-.34*r),(.028*r,1.14*r)],rock,n=4,rot=(0,0,21+j*5),smooth=False)
    return rock,sand


def grit(at,s,dir,seed=17):
    # Kicked droplets along a low arc of wind.
    rng=Random(seed)
    mat=shine('#ffcc73',2.04)
    for j in range(31):
        t=rng.uniform(.06,1.)
        q=V(at)+V((t*dir,rng.uniform(-.221,.419),
              rng.uniform(.133,.491)*sin(t*1.93)+rng.uniform(-.147,.147)))*s
        r=s*rng.uniform(.004,.023)
        detail(bead(q,(r*1.33,r,r),mat,n=6))
        if j%7==0:
            end=q+V((.31*dir,.26,-.016))*s
            stroke(at,V(at).lerp(end,.57)+V((0,0,s*.21)),end,.015*s,mat)


def tapering_gate(p,s,mat):
    base=V(p)
    for sign in (-1,1):
        q=base+V((sign*.776,0,0))*s
        lathe('Gatehouse',q,[(.669*s,0),(.52*s,1.476*s),(.592*s,1.564*s)],mat,4,rot=(0,0,45),smooth=False)
        block(q+V((0,0,1.63))*s,(.862*s,.862*s,.15*s),mat,.016*s)
        for k in (-1,1):
            block(q+V((k*.189,-.454,.713))*s,(.063*s,.058*s,1.447*s),mat,.011*s,
                rot=(-3,0,0))
    block(base+V((0,0,1.201))*s,(2.042*s,.641*s,.098*s),mat,.01*s)


def lotus_column(q,s,mat):
    # Plain papyrus capitals with long reed bundles below.
    lathe('Bundled reeds',q,[(.227*s,0),(.243*s,.096*s),(.171*s,.151*s),(.14*s,1.11*s),
        (.151*s,1.27*s),(.252*s,1.43*s),(.252*s,1.463*s),(.21*s,1.471*s)],mat,n=22)
    block(V(q)+V((0,0,1.519))*s,(.43*s,.43*s,.118*s),mat,.015*s)
    for k in range(12):
        a=tau*k/12
        side=V((cos(a),sin(a),0))*s
        tube([V(q)+side*.166+V((0,0,.13*s)),V(q)+side*.14+V((0,0,1.145*s))],s*.012,mat,6)
    for z in (1.026,1.082,1.137):hoop(V(q)+V((0,0,z*s)),.147*s,.014*s,mat,n=28)


def court(s,ceiling=False):
    mat=sandstone()
    tile=patina('Polished granite','#281e2e','#747482',4,.29,.36,(1.3,.66,.74),.012)
    for k in range(-4,5):
        for j in range(-3,6):
            block((s*k*.361,s*j*.428,-.078*s),(.356*s,.421*s,.151*s),tile,.006*s)
    for sign in (-1,1):
        for j in range(5):
            p=V((sign*(.841+j*.013),j*.669+.21,0))*s
            lotus_column(p,s,mat)
            if j%2==0:
                block(p+V((0,0,1.662))*s,(.536*s,1.56*s,.204*s),mat,.012*s)
        if ceiling:block((sign*.956*s,.571*s,1.821*s),(1.532*s,5.62*s,.227*s),mat)
    far_sky('#44385a','#293156',(.481,'#faf2d1'),3.97)
    return mat,tile


def morning_roll(i):
    action,t,yaw,rise,roll,lens=[('idle',28,46,33,-18,37),('summon',41,-47,22,21,45),
        ('attack',17,-37,36,-13,42),('attack',15,9,32,-16,44),('idle',20,-18,22,23,43),('summon',54,23,41,-11,42)][i]
    h=hero_at('khepsol',action,t,yaw,(0,0,.18),
        angles=[('case.L',6,-13,6),('case.R',-8,11,3),('head',4,0,4)])
    if i>=3:
        turn(h,'wing.L',x=17,y=-21,z=16)
        turn(h,'wing.R',x=8,y=14,z=-14)
        turn(h,'body',x=-8,y=6)
    p=joint(h,'sun')
    framing([h],1.116,1.274,rise,roll,lens,y=.064,look=p,stop=1.69)
    stone,_=dune_sea(2.087)
    tapering_gate((0,3.14,.246),2.371,stone)
    # The clean sun leaves an unbroken track through the silt.
    brass=metal('#eab74f')
    q=joint(h,'body')
    sign=1 if yaw<0 else -1
    for side in (-1,1):
        path=path_curve((0,.14,.042),(.79*sign,.646,.061),(1.423*sign,2.511,.031))
        path=[v+V((side*.177,0,0)) for v in path]
        tube(path,.041,brass,7)
    grit((.19,-.648,.031),.863,sign)
    detail(lamp('POINT',p+V((.031,-.176,.178)),'#ffb126',.684,size=.31))
    body_light(q,2.531,'#ffc052',key='#fff4d8',ev=-1.576)
    return bodies(h)


def tomb_seal(i):
    action,t,yaw,rise,roll,lens=[('summon',42,-41,9,18,46),('idle',22,43,17,-14,39),
        ('attack',16,-32,24,-11,37),('idle',52,-21,21,10,43),
        ('summon',51,28,27,12,43),('attack',24,33,14,-19,42)][i]
    h=hero_at('selkarth',action,t,yaw,angles=[('tail3',4,7,4),('tail6',-2,8,2),
        ('up.L',-16,7,9),('up.R',17,3,-9),('thumb.L',-3,7,0)])
    if i>=3:
        turn(h,'up.L',x=13,z=-9)
        turn(h,'up.R',x=-17,z=6)
        turn(h,'thumb.L',z=17)
        turn(h,'thumb.R',z=-21)
        turn(h,'tail2',x=-15,y=19)
    p=joint(h,'sting')
    framing([h],1.126,1.272,rise,roll,lens,y=.029,look=joint(h,'head'),stop=2.341)
    stone,slate=court(2.91,True)
    # A hairline of sun spills through a broken central seal.
    brass=metal('#c88722')
    block((0,3.17,1.817),(8,.112,4.37),shine('#ffad26',4.39))
    for side in (-1,1):
        x=side*.987
        block((x,2.511,2.17),(1.891,.4,4.4),stone,.017)
        for j in range(6):
            block((x,2.292,.545*j+.511),(1.264,.046,.037),slate)
    for j in range(11):
        a=(j+.5)*tau/11
        loc=V((.91*cos(a),2.124,1.639+.91*sin(a)))
        if j in (3,8,9):loc=V((1.461-j*.17,-1.327+j*.041,.098))
        chip=block(loc,(.343,.152,.467) if i<3 else (.32,.11,.211),brass,.026,rot=(0,-a*180/pi,3))
        if i<3 or j in (3,8,9):detail(chip)
    end=joint(h,'claw.R',.961)
    grit((end.x,end.y,.037),.826,1)
    detail(lamp('POINT',p+V((.086,-.17,-.131)),'#ffa31a',.472,size=.143))
    detail(lamp('AREA',(0,2.21,1.07),'#ff8d24',3.86,to=(0,0,.416),size=1.19))
    body_light((0,0,1.164),3.091,'#ffbb51',reach=-1,ev=-1.47)
    return bodies(h)


def black_feather(i):
    action,t,yaw,rise,roll,lens=[('idle',61,23,-6,-18,42),('attack',21,-19,11,15,39),
        ('summon',47,-32,4,-13,41)][i]
    h=hero_at('akridos',action,t,yaw,(0,0,.526),angles=[('beam',0,8,0),('wing.L',-6,6,6)])
    p=joint(h,'beam')
    framing([h],1.123,1.26,rise,roll,lens,y=.039,look=p,stop=2.148)
    _,slate=court(3.69)
    # A few fine gold hairs of the feather float down. A cat's footprints lead away.
    blues=shine('#59dfff',1.874)
    point=joint(h,'plume')
    for n in range(5):
        v=point+V((-.416-.117*n,-.071,-.138*n))
        stroke(v,v+V((-.16,-.017,.113)),v+V((-.29,-.047,.011)),.017,blues)
    dust=loose_sand()
    for j in range(6):
        q=V((-.851+.514*j,-1.013-j*.094+(-1)**j*.133,.011))
        bead(q,(.091,.094,.014),dust)
        for k in range(3):
            bead(q+V((.116,.079*(k-1),.0)),(.038,.026,.013),dust,n=8)
    disk((0,0,-.038),1.937,.112,slate)
    detail(lamp('POINT',joint(h,'sun')+V((0,-.184,.142)),'#ffbe37',.83,size=.25))
    body_light((0,0,2.156),3.433,'#ffc838',key='#ffedcf',ev=-1.37)
    return bodies(h)


scenes={'khepsol':morning_roll,'selkarth':tomb_seal,'akridos':black_feather}


def reeds(point,s,lean,rng,material):
    top=V((0,0,s))
    p=V(point)
    v=V((lean,rng.uniform(-.091,.091),0))*s
    q=p+top+v
    tube(path_curve(p,p+top*.581,q),np.linspace(s*.014,s*.006,23),material,n=5)
    tube([q,q+(v*.38+top*.17)],[.023*s,.012*s],material,n=7)
    for k in (-1,1):
        curve=path_curve(p+top*.031,p+top*.374,q*.59+p*.41+V((s*k*.191,0,-.21*s)),10)
        tube(curve,[s*(.033*sin(t*pi)+.001) for t in np.linspace(0,1,10)],material,4)


def reaper(i):
    action,t,yaw,rise,roll,lens=[('attack',27,33,-4,-17,38),('attack',35,-27,13,12,39),
        ('summon',47,-23,7,-16,44),('attack',31,13,11,17,41),('attack',38,29,-6,19,47),
        ('summon',46,27,16,-12,46)][i]
    h=hero_at('mantepher',action,t,yaw,
        angles=[('head',2,-11,-yaw*.26),('edge.L',-7,6,-11),('edge.R',11,-6,18)])
    if i>=3:
        turn(h,'edge.L',z=-17)
        turn(h,'edge.R',z=32)
        turn(h,'crook.L',z=-13)
        turn(h,'crook.R',z=15)
    p=joint(h,'head')
    framing([h],1.126,1.348,rise,roll,lens,y=.021,look=p,stop=2.32)
    stone,_=dune_sea(4.316)
    tapering_gate((-1.121,10.381,.612),4.618,stone)
    wet=patina('Riverbank','#22304a','#617584',7,.19,.41,(.344,1.71,.54),.061)
    block((0,0,-.021),(18,18,.12),wet)
    stalk=solid('#a4a565',.51)
    rng=Random(77)
    # A blade passes over the riverbank. Every reed bows in its wake.
    for k in (-1,1):
        for j in range(21):
            q=V((k*rng.uniform(1.46,3.21),rng.uniform(-1.456,4.16),.042))
            reeds(q,rng.uniform(.439,2.946),k*rng.uniform(.119,.851),rng,stalk)
        for j in range(2):
            q=V((k*.597,-1.173,1.846))
            v=V((k*.471,-.817,-.217+j*.631))
            detail(tube([q+v*.44,q+v*1.44],.024,stalk,n=6))
    a=farthest(h,'edge.L')
    b=a+V((1.041,.816,-1.339))
    stroke(a,b+V((.47,.06,.72)),b,.039,shine('#ffbf51',3.41))
    detail(lamp('POINT',a+V((0,-.18,-.14)),'#ffa925',.536,size=.171))
    body_light((0,0,1.949),4.321,'#ffd66f',key='#e9f5ff',reach=-1,ev=-1.4)
    return bodies(h)


def unrolling(p,width,length,t,mat):
    p=V(p)
    rod=metal('#6a4428')
    items=set(bpy.data.objects)
    xy=[]
    for k in range(24):
        a=k/23
        xy+=[p+V((width*side,.36*a*a+.143*sin(a*5.93),-length*a)) for side in (-.5,.5)]
    mesh(xy,[(k,k+1,k+3,k+2) for k in range(0,len(xy)-2,2)],mat,True,'Papyrus')
    for q in (p,(xy[-1]+xy[-2])*.5):
        disk(q,.069,width+.231,rod,rot=(0,90,0))
        disk(q,.12,width,mat,rot=(0,90,0))
    group(set(bpy.data.objects)-items,p,t,'Hanging scroll')


def escape(i):
    action,t,yaw,rise,roll,lens=[('attack',26,34,24,13,44),('summon',48,-47,12,-17,39),
        ('idle',9,-62,28,11,42),('attack',39,-18,34,-11,47),('attack',19,9,39,17,42),
        ('summon',52,-36,42,6,41),('idle',68,16,26,21,47),
        ('attack',33,-21,17,9,41),('summon',51,-9,32,-14,43)][i]
    h=hero_at('papyrath',action,t,yaw,(0,0,1.326),
        angles=[('wa1.R',-9,9,9),('wa1.L',11,-7,-11),('wb1.L',-11,0,6),('head',8,0,-6)])
    if i>=6:
        turn(h,'wa1.R',x=7,y=-18,z=17)
        turn(h,'wa1.L',x=-7,y=14,z=-21)
        turn(h,'wb1.L',x=-17,y=16)
        turn(h,'wb1.R',x=-11,y=-14)
    elif i>=3:
        turn(h,'wa1.R',x=11,y=37,z=-17)
        turn(h,'wa1.L',x=-7,y=-37,z=21)
        turn(h,'wb1.L',x=17,y=-19)
        turn(h,'wb1.R',x=8,y=21)
    p=joint(h,'head')
    framing([h],1.134,1.272,rise,roll,lens,y=.082,look=p,stop=2.16)
    court(4.477,True)
    papyrus=patina('Blank papyrus','#d3b483','#ffedbf',8,.84,.05,(6,.43,.87),.029)
    rope=solid('#5a4135')
    for k in range(7):
        x=1.267*(k-3)
        v=V((x,2.66,5.681+.14*abs(k-3)))
        unrolling(v,.864,3.936+.14*cos(k),(9,7*(k-3),12),papyrus)
        tube([v,v+V((0,-.016,2.12))],.031,rope,n=6)
    # One scroll has fallen from the drying line. The others bow in the draft.
    unrolling(V((-.62,-.66,.94)),.912,2.439,(37,-61,6),papyrus)
    detail(lamp('AREA',(0,2.132,4.006),'#ffa236',7.216,to=p,size=2.769))
    body_light((0,0,3.071),4.551,'#ffb040',key='#d5edff',ev=-1.46)
    return bodies(h)


def doors_below(i):
    action,t,yaw,rise,roll,lens=[('summon',56,36,-6,11,42),('idle',45,-29,7,-12,47),
        ('summon',52,-54,17,18,38),('summon',55,17,13,-12,43),('summon',58,-41,-11,-7,43),('attack',45,-31,7,-16,47),
        ('summon',57,36,4,8,45),('idle',48,51,16,-15,43),('summon',56,-49,6,-8,38)][i]
    h=hero_at('khepharon',action,t,yaw,(0,0,1.236))
    p=joint(h,'core')
    framing([h],1.119,1.313,rise,roll,lens,y=.071,look=p,stop=3.871)
    stone,_=dune_sea(5.931)
    if i<6:threshold(6.137,stone)
    else:
        tapering_gate((0,7.383,0),7.13,stone)
        for side in (-1,1):
            for j in range(10):
                x=(2.31+j*.17)*side
                slab((x,.746*cos(1.6*j)-.471,0),.326+.133*sin(2.71*j),.704,j+19,stone)
            for n in range(3):
                q=V((side*(2.45+.954*n),-2.491,.41))
                slab(q,.357,.776,n+61,stone)
        for n in range(6):
            block((0,-2.743-n*.62,-.29-.09*n),(6.449,.612,.577),stone,.047)
        detail(hoop((0,0,.236),2.426,.061,shine('#ffbd14',3.01)))
    # Physical shadows stay on the buried steps. Sand is still streaming off the edges.
    for sign in (-1,1):
        grit((sign*1.61,0,.42),1.969,sign,seed=72+sign)
        x=sign*2.316
        q=V((x,-.09,2.08))
        for j in range(5):
            v=q+V((j*.091,0,.066*j))
            stroke(v,v+V((.916*sign,.237,-.916)),v+V((1.18*sign,.32,-1.889)),.061,shine('#ffb644',1.073,.71))
    detail(lamp('POINT',p+V((0,-.81,0)),'#ffbd25',19.16,size=1.326))
    detail(lamp('AREA',(0,-.213,.419),'#ffa423',21.731,to=p,size=3.164))
    body_light((0,0,4.31),6.712,'#ffc648',key='#e7f5ff',ev=-1.42)
    return bodies(h)


def threshold(s,mat):
    for side in (-1,1):
        for j in range(7):
            q=V((side*(.43+.092*j),.27,.079*(7-j)-.59))*s
            block(q,(.227*s,2.044*s,1.147*s),mat,.008*s)
        for k in range(4):
            q=V((side*.661,1.714+.63*k,0))*s
            lathe('Needle',q,[(.15*s,0),(.076*s,s*1.13),(.001,s*1.28)],mat,4,(0,0,45),False)


def first_stone(i):
    action,t,yaw,rise,roll,lens=[('attack',15,-41,23,-11,38),('summon',39,33,12,17,44),
        ('idle',27,42,16,-21,36)][i]
    h=hero_at('benbenor',action,t,yaw)
    p=joint(h,'cap')
    framing([h],1.087,1.224,rise,roll,lens,y=-.049,look=p,stop=1.376)
    stone,_=dune_sea(1.832)
    # The last marker on the builders' ramp has left a row of six-footed tracks.
    for side in (-1,1):
        for j in range(5):
            x=side*(1.39+j*.08)
            y=j*.86+.87
            block((x,y,.36),(.816,.82,.813),stone,.016)
            if j%2:block((x,y,1.161),(.816,.82,.763),stone,.016)
        for k in range(10):
            y=.747+.256*k
            x=side*.318+.164*sin(4.21*y)
            for n in range(3):
                bead((x+n*.027,y+n*.072,.012),(.051,.071,.013),stone,n=7)
    grit((-.391,-.291,.02),.588,-1)
    grit((.391,-.316,.02),.64,1)
    detail(lamp('POINT',joint(h,'tip')+V((.081,-.134,-.054)),'#ffaa31',.371,size=.12))
    body_light((0,0,.731),1.791,'#ffd870',key='#fff3df',reach=-1,ev=-1.671)
    return bodies(h)


scenes.update({'mantepher':reaper,'papyrath':escape,'khepharon':doors_below,'benbenor':first_stone})


def house_of_two_suns(i):
    # Two shafts through the roof meet at the feet of a little builder.
    yaw,rise,roll=[(32,17,-16),(-33,11,8),(28,24,17)][i]
    h=hero_at('benbenor','summon',[38,46,53][i],yaw)
    p=joint(h,'cap')
    framing([h],.71,.854,rise,roll,36,y=-.147,look=p,stop=1.74)
    stone,_=court(2.371,True)
    tapering_gate((0,4.614,-.16),2.316,stone)
    q=V((0,.22,.031))
    # The rectangular floor inlay is split into sliding sections.
    for j in range(3):
        r=1.136-.104*j
        pts=[q+V((x,y,0)) for x,y in [(-r,-r),(-r,r),(r,r),(r,-r),(-r,-r)]]
        detail(tube(pts,.024,shine('#ffbe1e',2.36 if j!=1 else .93),6))
    for sign in (-1,1):
        v=V((sign*1.127,.985,3.31))
        target=V((sign*.773,-.19,.023))
        detail(rays(v,[(target+V((-.19,0,0)),target+V((.19,0,0)))],shine('#ffd362',3.7,.341)))
        for j in (-1,1):
            a=target+V((j*.077,0,0))
            stroke(v,v.lerp(a,.35),a,.016,shine('#ffdd61',2.7))
        detail(lamp('POINT',target+V((0,.018,.13)),'#ff9514',.473,size=.213))
        burst(target,(sign*.17,0,.744),shine('#fae98c',3.81),.063,.31,11)
    body_light((0,0,.743),1.946,'#ffca28',ev=-1.516)
    return bodies(h)


def unseal(i):
    # The old holdfasts have been exchanged for two small fallen guardians.
    h=hero_at('khepharon','summon',[49,55,52][i],[27,-38,-49][i],(0,0,1.441))
    beetle=hero_at('khepsol','defend',26,-33,(-1.847,-1.819,.116),.637,tilt=(11,21))
    scorpion=hero_at('selkarth','defend',39,28,(1.847,-1.819,.117),.596,tilt=(-16,-14))
    p=joint(h,'core')
    framing([h,beetle,scorpion],1.136,1.259,[13,18,21][i],[11,-14,3][i],42,y=.062,look=p,stop=4.617)
    stone,_=dune_sea(5.54)
    for side in (-1,1):
        columnbase=V((side*4.16,3.41,-.417))
        lotus_column(columnbase,5.413,stone)
        block((side*1.881,-1.79,-.69),(2.71,2.771,1.279),stone,.041,'Sunken lock')
    # Two sockets of black stone. Chips of the last broken seal spin away.
    for side in (-1,1):
        q=V((side*1.847,-1.819,.017))
        disk(q,1.216,.217,metal('#352533'))
        detail(hoop(q+V((0,0,.106)),1.116,.053,shine('#ffb832',3.91)))
        detail(hoop(q+V((0,0,.116)),.965,.052,metal('#d48c33')))
        stroke(q,p.lerp(q,.54)+V((side*1.336,0,.661)),p,.114,shine('#ffcb43',3.91))
        burst(q,(.71*side,0,1.76),shine('#ffaf22',3.31),.441,.86,11)
    detail(lamp('POINT',p+V((0,-.431,.016)),'#ffb731',8.43,size=1.23))
    detail(lamp('AREA',(0,-1.21,.351),'#ffb722',11.43,to=p,size=4.81))
    body_light((0,0,3.868),6.281,'#ffaf37',ev=-1.68)
    return bodies(h,beetle,scorpion)


def final_measure(i):
    # As the scales balance, both sides of the court are struck at once.
    weights=hero_at('akridos','idle',[0,73,31][i],[7,-16,27][i],(0,.62,1.126),1.17)
    p=joint(weights,'beam')
    mantis=hero_at('mantepher','defend',41,39,(-1.31,-1.064,.019),.414)
    claw=hero_at('selkarth','defend',32,-38,(1.39,-1.059,.018),.53)
    framing([weights,mantis,claw],1.11,1.312,[3,9,13][i],[1,-13,14][i],43,y=.013,look=p,stop=3.41)
    court(4.41)
    for h,side in [(claw,1),(mantis,-1)]:
        dest=joint(h,'body')
        start=joint(weights,'sun' if side==1 else 'plume')
        beam_glow(start,dest,.153,'#ffaf21',3.173)
        burst(dest,(side*.57,0,.53),shine('#ffbe2c',4.31),.137,.738,11)
        detail(lamp('POINT',dest+V((0,-.471,.052)),'#ffbf24',1.123,size=.251))
        detail(hoop((dest.x,dest.y,.04),.876,.041,shine('#ffce65',2.32)))
    body_light((0,0,2.13),4.41,'#ffc927',key='#daf6ff',ev=-1.61)
    return bodies(weights,mantis,claw)


scenes.update({'field_egypt':house_of_two_suns,'make_egypt':unseal,'sign_egypt':final_measure})
