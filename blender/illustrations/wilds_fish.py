"""Drowned Reef. A tilted gate, a pilot's channel, and the final wreck."""
from .wilds_stage import *


def reef(k,seed,shoal=True):
    rng=Random(384+seed)
    stone=patina('Drowned rock','#10182e','#58898c',2.87,.68,.12,(1,.87,2.44),.132)
    kelp=solid('#243949')
    fan=solid('#625355')
    floor_mat=patina('Sea bed','#133145','#9cadb4',1.72,.76,.0,(.4,3.4,.43),.084)
    block((0,0,-.17*k),(27*k,22*k,.309*k),floor_mat)
    far=gradient('Sunlit shelf','#132334','#7bbfd4',2.54,(.64,'#cfeefa'))
    block((0,5.74*k,2.63*k),(36*k,.18*k,17*k),far)
    for j in range(14):
        pos=V(((j-6)*.483,rng.uniform(2.13,4.71),-.087))*k
        height=(.54+abs(pos.x/k)*.9)*k*rng.uniform(.46,1.18)
        slab(pos,k*.53,height,j+seed,stone)
    for side in (-1,1):
        for i in range(7):
            p=V((side*(.67+.38*rng.random()),rng.uniform(.47,2.62),-.065))*k
            h=k*rng.uniform(.316,.86)
            slab(p,k*.173,h,i*3+side,stone)
            if i%2==0:
                for sign in (-1,1):
                    for n in range(4):
                        d=V((sign*(.045+.06*n),rng.uniform(.0,.21),.741-.134*n))*h
                        branch=p+V((0,0,h*.81))
                        path=path_curve(branch,branch+d*.8,branch+d,9)
                        tube(path,list(np.linspace(.031*h,.006*h,9)),fan,6)
                        for t in range(3):
                            q=path[t+3]
                            tube([q,q+V((.08*sign*(-1)**t,.06,.17))*h],[.016*h,.004*h],fan,5)
            else:
                for j in range(4):
                    q=[p+V((.063*sin(t*.54+j),.091*j,.078*t))*k for t in range(14)]
                    tube(q,[.024*k*sin(pi*i/14) for i in range(14)],kelp,6)
    upper=shine('#cceafb',1.91,.111)
    a=V(((-1 if seed%2 else 1)*1.3,1.46,3.09))*k
    rays(a,[(V((q,.31,0))*k,V((q+.131,.39,0))*k) for q in (-1.81,-1.17,-.49,.19,.52,1.33)],upper)
    if shoal:
        for j in range(19):
            a=V((rng.uniform(-1.37,1.47),rng.uniform(1.83,2.24),rng.uniform(1.05,1.93)))*k
            s=k*rng.uniform(.034,.092)
            sign=1 if seed%2 else -1
            bead(a,(s,.17*s,.29*s),kelp,n=8)
            mesh([a+V((x*sign,0,z))*s for x,z in [(.76,0),(1.361,-.34),(1.37,.37)]],[(0,1,2)],kelp,False,'Tail')
    return stone,kelp


def beads(p,k,seed,axis=(.07,0,1),n=17):
    r=Random(82+seed)
    bubble=solid('#809dc2',.093,.86,glow='#58a2ce',power=.35)
    for m in range(n):
        step=r.random()
        q=V(p)+(V(axis)*step+V((r.uniform(-.14,.14),r.uniform(-.11,.11),r.uniform(-.11,.11))))*k
        size=k*r.uniform(.008,.037)
        detail(bead(q,(size,size,.87*size),bubble,n=8)).visible_shadow=False


def swimmer(key,i,takes,k,at=(0,0,0),width=1.112,height=1.31,offset=.071):
    clip,t,yaw,rise,roll=takes[i]
    s=1 if yaw>0 else -1
    h=actor(key,clip,t,yaw,(at[0],at[1],at[2]+k*.166),
        angles=[('tail1',0,7,7*s),('tail2',4,-3,14*s),('tail3',-4,-5,9*s),
                ('pec1.R',9,7,6),('pec1.L',-9,-5,-7)])
    p=joint(h,'head')
    framing([h],width,height,rise,roll,41 if i!=1 else 56,look=p,stop=1.84,y=offset)
    return h,p,s


def rim_light(h,k,rim='#29ccff',reach=-1,ev=-1.19):
    p=joint(h,'body')
    body_light(p,k*1.38,rim,key='#f1faff',reach=reach,ev=ev)
    at=joint(h,'head')
    detail(lamp('AREA',at+V((0,-.216,-.35))*k,'#458ae9',k*k*.14,to=at,size=.671*k))


def debris(p,k,seed,mat):
    r=Random(826+seed)
    for j in range(24):
        a=tau*j/24
        d=V((.83*cos(a),r.uniform(-.23,.31),sin(a)))
        q=V(p)+d*k*r.uniform(.16,.63)
        beam(q,q+k*d*r.uniform(.037,.246),(.023*k,.021*k),mat,title='Splinter')
    beads(p,k*.831,seed,n=21)


def measure(i):
    k=2.18
    h,eye,s=swimmer('gobrilith',i,[('attack',22,-40,-11,21),('attack',27,43,16,-23),
        ('attack',25,-36,24,-32),('attack',23,43,-4,-32),('attack',23,-36,-5,-26),('attack',24,36,6,39)],k,at=(0,0,.64),offset=.034)
    reef(k,3)
    # The fishing line parts around the jaws. Its warning floats still point to the old boundary.
    tip=farthest(h,'jaw')
    top=farthest(h,'gum')
    point=tip.lerp(top,.45)
    cork=solid('#f66021',.7)
    wood=solid('#dcbb8d')
    hemp=patina('Cable','#785d41','#ac9561',8,.63)
    for sign in (-1,1):
        q=point+V((sign*.09,-.086,sign*.09))
        direction=V((-.461*sign,-.04,sign*1.88))
        line=path_curve(q,q+V((-.342*sign,.104,.43*sign)),q+direction)
        tube(line,.019,hemp,7)
        for n in [8,15,21]:
            p=line[n]
            detail(bead(p,(.113,.109,.156),cork,n=12))
            detail(hoop(p,.103,.023,wood,n=17))
        for n in range(4):
            t=point+V((.11*cos(n+.21),-.095,.016*cos(n*.61)))
            tube([q,t],[.008,.002],wood,4)
    beads(tip,k*.621,4,n=21)
    rim_light(h,k,'#6fd9ff',1)
    return bodies(h)


def reef_gate(i):
    k=2.77
    h,p,s=swimmer('malleor',i,[('attack',27,24,8,-17),('attack',32,-36,13,26),
        ('attack',40,15,27,23),('attack',28,-15,-9,17),('attack',25,32,-9,-11),('attack',32,21,-17,-13),('attack',22,-23,6,14),('attack',23,17,-12,-19),('attack',26,-31,-24,13),('attack',26,-17,-19,-16),('attack',27,33,-16,-24),('attack',26,-37,-14,-13)],k,offset=.097)
    stone,iron=reef(k,6)
    # The stone lintel fails under the flat leading edge.
    vert=attachment(h,'head')
    q=V(vert[vert[:,2].argmin()])
    for side in (-1,1):
        root=V((side*1.93,1.06,-.05))
        tall=1.89 if side*s>0 else 2.64
        for j in range(7):
            block(root+V((0,0,j*tall/7)),(.63,.66,tall/7-.014),stone,.032)
        disk(root+V((0,-.343,tall-.381)),.21,.059,iron,(90,0,0))
        a=q+V((side*.146,.085,-.196))
        beam(a,a+V((side*2.44,.073,.71)),(.24,.53),stone,.028,'Lintel')
        for j in range(3):
            x=side*(.78+j*.48)
            beam(a+V((x,0,.26*abs(x))),a+V((x,0,-1.16)),(.086,.114),iron)
    debris(q,.868 if i<6 else .547,7,stone)
    for n in range(12 if i<6 else 5):
        a=tau*n/12
        slab(q+V((.44*cos(a),.049*sin(a*2),.414*sin(a))),.121,.196,n,stone)
    burst(q,(0,0,.21),shine('#b2f6ff',3.12),.19,.55,9)
    rim_light(h,k,'#50e5ff')
    return bodies(h)


def cut_keel(i):
    k=2.19
    h,p,s=swimmer('serrath',i,[('attack',21,-52,22,19),('attack',25,63,15,-17),
        ('attack',30,-27,39,27),('attack',29,-37,29,-42),('attack',22,45,31,46),('attack',30,-36,36,-12)],k,at=(0,0,.33),offset=.018)
    reef(k,8,False)
    # A gash runs across the underside of a curved timber hull, seen along the teeth.
    saw=farthest(h,'snout2')
    timber=patina('Planks','#372d29','#bd9256',3.27,.74,.09,(.43,2.63,2.58),.068)
    band=metal('#344457')
    for j in range(-5,9):
        a=saw+V((-.031*j*j*s,.24*j,.151*j-.16))
        a.x+=s*.211
        if i>=3:
            a=saw+V((s*(.061+.016*j*j),.204*j,.247*j+.061))
        beam(a+V((s*3.611,.13,.42)),a,(.291,.17),timber,.013,'Clinker planking')
        if j%4==0:
            beam(a+V((s*3.611,.13,.51)),a,(.061,.173),band)
    debris(saw,.914,117,timber)
    tip=saw.lerp(p,.182)
    burst(tip,(-s,0,.12),shine('#a0efff',3),.19,.72,11)
    detail(glint(tip,.163,shine('#ffecba',3.06),19))
    rim_light(h,k,'#59e2ff',1)
    return bodies(h)


scenes={'gobrilith':measure,'malleor':reef_gate,'serrath':cut_keel}

def tide(k,level,seed,storm=False):
    # A real wave front leaves a bright waterline across the hulls at the back.
    r=Random(seed)
    sky=far_sky('#384557','#435568',(.422,'#cfdbef'),2.66)
    sky.scale=(3,1,3)
    water=patina('Tide','#0d2644','#6895a6',3.17,.27,.68,(.31,.8,1.46),.063)
    light=shine('#d9f3fe',1.91)
    crests=[]
    n=53
    points=[]
    faces=[]
    for j in range(n):
        edge=[]
        for m in range(n):
            x=(m-26)*.236
            y=.53+j*.188
            z=level/k+(.121 if storm else .04)*(sin(.71*j+.41*m)+.57*sin(.13*j-.46*m)+.16*r.random())
            v=V((x,y,z))*k
            points.append(v)
            edge.append(v)
            if m and j:
                a=n*(j-1)+m-1
                faces.append((a,a+1,a+n+1,a+n))
        if j<12 and j%2==0:crests.append(edge)
    mesh(points,faces,water,True,'Sea')
    for crest in crests:
        for n in range(4):
            a=r.randint(11,29)
            tube(crest[a:a+5],[.001,.008*k,.014*k,.007*k,.001],light,5)
    block((0,6.16*k,-1.8*k),(29*k,.13*k,4*k+level),water)
    return water


def vessel(p,k,yaw=0,storm=False):
    keep=set(bpy.data.objects)
    pos=V(p)
    cloth=solid('#c6ced4')
    timber=patina('Carvel planks','#3c2c24','#7a6250',3,.78,.02,(.2,2.31,2.49))
    iron=metal('#373337')
    keel=[]
    for j in range(-9,10):
        t=j/9
        keel.append(pos+V((t,.0,.32*t*t))*k)
    for side in (-1,1):
        v=[]
        for j,at in enumerate(keel):
            r=(1-((j-9)/9)**2)**.67
            v.extend([at+V((0,k*side*r*w,h*k)) for w,h in [(0,-.29),(.16,-.11),(.23,.17)]])
        mesh(v,[(a,a+1,a+4,a+3) for a in range(54) if a%3!=2],timber,False,'Hull')
        for at in v[2::6]:
            beam(at,at+V((0,0,.086))*k,(.017*k,.017*k),iron)
        tube([at+V((0,0,.075))*k for at in v[2::3]],.013*k,iron,7)
    for m in [0] if not storm else [-.47,.03,.486]:
        height=1.34-abs(m)
        base=pos+V((m,0,0))*k
        beam(base,base+V((0,0,height))*k,(.034*k,.034*k),timber)
        for s in (-1,1):
            tube([base+V((0,0,height-.11))*k,keel[9+9*s]+V((0,0,.15))*k],.005*k,iron,4)
        width=.42 if not storm else .26
        for row in [0,1]:
            verts=[]
            for j in range(8):
                y=(.28+.37*row+.43*j/7)*height
                wind=-.13*sin(pi*j/7)
                verts.extend([base+V((side*width,wind,y))*k for side in (-1,1)])
            mesh(verts,[(j,j+1,j+3,j+2) for j in range(0,14,2)],cloth,True,'Sail')
    return group(set(bpy.data.objects)-keep,pos,(6,13 if storm else -6,yaw),'Vessel')


def breach(i):
    k=2.76
    h,p,s=swimmer('carcharion',i,[('attack',30,44,18,-12),('attack',28,-53,6,18),
                ('attack',33,56,9,19),('attack',29,-32,44,-34),('attack',31,62,42,27),('attack',30,-48,56,17),('attack',29,54,29,-24),('attack',28,-51,33,23),('attack',31,61,24,-7)],k,at=(0,0,.17),height=1.38,offset=.021)
    tide(k,.74,241,True)
    # Three wakes tell the ship how long he has been circling.
    ship=V((-s*1.871,3.76,1.17))
    vessel(ship,2.67,-12*s,True)
    foam=shine('#c4f4ff',2.08)
    for j in range(3):
        path=[ship+V((2.72*cos(a),3.016*sin(a),-.36+.137*j)) for a in np.linspace(-pi,-.27,26)]
        tube(path,[.031+.021*sin(1.9*n) for n in range(len(path))],foam,7)
    for side in (-1,1):
        root=V((side*.62,.37,.65))
        beads(root,2.21,21+side,(side*.31,.05,.81),33)
        for j in range(5):
            q=root+V((.27*side*j,.01,.087))
            stroke(root,q+V((.25,-.16,1.41-.18*j)),q+V((.36,-.18,.46)),.017*(5-j),foam)
    rim_light(h,k,'#64abed',s,ev=-1.17)
    return bodies(h)


def tall_fin(i):
    k=1.87
    h,p,s=swimmer('finnarel',i,[('summon',51,47,14,12),('attack',29,-48,3,-21),
                  ('walk',16,36,13,19)],k,offset=-.044)
    tip=farthest(h,'dors3')
    tide(k,tip.z*.696,25)
    # The water cuts his fin in two. From above, he seems many times his true size.
    vessel((-s*1.514,4.13,tip.z*.694),.757,-19)
    wave=shine('#d4f7ff',2.32)
    wake=joint(h,'dors2')
    for size in (.43,.67,.94,1.161):
        path=[]
        for j in range(22):
            a=pi*j/21+.26
            path.append(wake+V((size*cos(a),-.06-.161*sin(a),.061*sin(a+.26))))
        stroke(path[0],path[10],path[-1],.011,wave)
    for side in (-1,1):
        at=wake+V((side*.09,-.024,0))
        beads(at,.713,side+18,(.61*side,.021,.54),23)
    bed=patina('Deep water','#182a43','#4b6978',.55,.53)
    block((0,0,-.22),(18,16,.421),bed)
    rim_light(h,k,'#ffa24d',1)
    return bodies(h)


def anchor(p,k,direction):
    q=V(p)
    rod=V(direction).normalized()
    side=V((rod.z,0,-rod.x)).normalized()
    steel=patina('Forged anchor','#203147','#826851',11,.51,.74,(1,.31,1.68),.037)
    top=q+rod*k*.86
    bottom=q-rod*k*.47
    detail(beam(top,bottom,(k*.12,k*.131),steel,k*.023))
    detail(beam(q+rod*k*.58-side*k*.43,q+rod*k*.58+side*k*.43,(k*.094,k*.13),steel,.017))
    detail(hoop(top,.143*k,.042*k,steel,(90,0,0)))
    for s in (-1,1):
        end=bottom+side*s*k*.517+rod*k*.426
        detail(tube(path_curve(bottom,bottom+side*s*k*.471,end),.064*k,steel,9))
        detail(mesh([end+rod*.13*k,end-rod*.141*k+side*.15*k,end-rod*.108*k-side*.14*k],
                    [(0,1,2)],steel,False,'Fluke'))
    for j in range(10):
        c=top+rod*k*(.17+.123*j)
        detail(hoop(c,k*.078,k*.019,steel,(90,0,61 if j%2 else 1),n=16))


def first_bite(i):
    k=1.49
    h,p,s=swimmer('lamnette',i,[('attack',34,43,-2,-17),('attack',45,-17,19,8),
                       ('attack',32,-40,4,22),('attack',30,32,9,-11),('attack',32,-27,8,7),('attack',29,-36,17,21),
                       ('attack',31,-43,18,3),('attack',31,38,17,-3),('attack',32,-37,3,15)],k,
                    at=(0,0,.462),offset=.104 if i>5 else .037 if i>2 else -.056,width=.936 if i>5 else .93 if i>2 else 1.11)
    reef(k,11)
    tooth=farthest(h,'jaw')
    mouth=tooth.lerp(joint(h,'gum'),.12)
    if i>=3:
        point=attachment(h,'jaw')
        mouth=V(point[point[:,1].argmin()])+V((.037*s,-.031,.086))
        if i>5:
            bite=mouth+V((s*.217,-.034,-.261))
            anchor(bite,.571,(s*.231,-.07,.966))
        else:anchor(mouth+V((-.23*s,-.071,-.179)),.78,(s*.388,-.17,.89))
    else:anchor(mouth,.798,(s*.624,.072,.99))
    burst(mouth,(-s,-.41,.34),shine('#ffb622',3.61),.056,.26,9)
    beads(mouth,.815,31,(s*.67,.22,.71),17)
    rim_light(h,k,'#fc9642',s)
    return bodies(h)


scenes.update({'finnarel':tall_fin,'lamnette':first_bite,'carcharion':breach})

def pilot(i):
    k=4.75
    h,p,s=swimmer('rhincora',i,[('walk',21,24,26,21),('attack',30,-21,33,-17),
               ('summon',64,37,31,-29)],k,at=(0,0,1.21),offset=-.029)
    reef(3.84,18,False)
    tide(4.66,1.95,12)
    # A pilot follows the trail of small stars across the bar instead of waiting out the fog.
    hull=joint(h,'tail3')+V((-.41*s,1.64,.184))
    hull.z=2.13
    vessel(hull,1.43,-24*s)
    lamp_at=hull+V((s*.55,-.16,.367))
    detail(lamp('POINT',lamp_at,'#ffbb43',1.45,size=.21))
    detail(glint(lamp_at,.262,shine('#ffdc8a',3.73),17))
    for j in range(9):
        a=j/8
        v=hull.lerp(joint(h,'dors1'),a)
        p=v+V((.45*cos(a*16),-.24,.41*sin(a*8)))
        detail(glint(p,.118 if j%2 else .056,shine('#ddfbff',2.83),17+j))
    beads(joint(h,'tail3'),1.31,76,n=18)
    rim_light(h,k,'#aeccff',1,ev=-1.247)
    return bodies(h)


def vortex(p,k,hand=1,thin=False):
    foam=shine('#adfaff',2.96)
    edge=shine('#3891cb',2.04,.58)
    for j in range(2 if thin else 4):
        path=[]
        for n in range(61):
            t=n/60
            a=hand*(t*1.26*pi+j*pi+.721 if thin else t*1.88*pi+j*tau/4)
            v=V((cos(a),-.27*sin(a*2)-.131,sin(a)))
            path.append(V(p)+v*((.67+t*.81) if thin else (.26+t*.88))*k)
        for curve,scale,mat in [(path,.018,foam),([p+V((0,.11,-.044)) for p in path],.047,edge)]:
            detail(tube(curve,[.001+scale*k*sin(pi*t/60)**.81*(.329 if thin else 1.) for t in range(61)],mat,6)).visible_shadow=False
        beads(path[42],k*.38,41+j,n=11)


def moving_depths(i):
    k=4.88
    h,p,s=swimmer('megalorn',i,[('summon',29,23,6,17),('attack',34,-14,9,-24),
                        ('attack',28,43,12,24),('attack',29,53,8,41),('attack',31,-32,14,-29),('idle',17,-29,18,-35)],k,at=(0,0,1.48),offset=.062)
    # The ribs of a wreck are folding inward. This whirlpool moves.
    reef(4.72,14,True)
    timbers=patina('Waterlogged beams','#203344','#625153',1.83,.61,.06,(1,1.31,.21))
    for side in (-1,1):
        for j in range(6):
            at=V((.24*side,j*1.51-.641,.073))
            v=V((5.68*side,.281,3.77))
            tube(path_curve(at,at+V((v.x,.0,.276)),at+v),.131,timbers,7)
    mouth=joint(h,'maelstrom')
    vortex(mouth+V((0,-.48,-.114)),2.38,s,i>=3)
    detail(lamp('POINT',mouth+V((0,-.743,-.26)),'#39dfff',2.17,size=.44))
    for j in range(8):
        a=tau*j/8+.32
        v=mouth+V((cos(a)*2.53,-.35,sin(a)*2.136))
        beam(v,v+V((.53*sin(a),-.16,-.53*cos(a))),(.132,.173),timbers)
    rim_light(h,k,'#307fff',s,ev=-.93)
    return bodies(h)


scenes.update({'rhincora':pilot,'megalorn':moving_depths})

def ejected(i):
    # A current runs up the wreck's funnel. A startled intruder takes the route home.
    yaw,tilt,rise,roll=[(-32,-41,-9,16),(25,31,10,-17),(-19,47,7,11),(-26,-14,8,22),(37,-44,13,-12),(-23,36,14,21)][i]
    h=actor('skvaldur','summon',[37,46,51,59,50,61][i],yaw,(0,.04,1.18),.841,tilt=(4,tilt),
            angles=[('tail1',18,-5,7),('head',-11,6,-yaw*.44),('aa.L',-16,21,0)])
    p=joint(h,'chest')
    framing([h],.731,.834 if i>2 else 1.034,rise,roll,46,look=p,stop=2.06,y=.129)
    reef(1.89,33)
    brass=metal('#996945')
    collar=V((.0,-.03,.831))
    lathe('Scupper',(0,0,-.161),[(.83,0),(.73,.126),(.53,.84),(.61,.97),(.43,1.09),(.272,.84),(.18,.26)],brass,24)
    hoop(collar,.51,.081,brass)
    foam=shine('#ceffff',3.21)
    current=solid('#0783ba',.14,.4,glow='#1596c9',power=.72)
    for j in range(3 if i>=3 else 4):
        a=tau*j/4
        path=[]
        for n in range(33):
            t=n/32
            q=collar.lerp(p+V((.716*tilt/37,.361,-.048 if i>=3 else .791)),t)
            angle=a+t*3.6
            d=V((cos(angle),sin(angle),-.079))
            path.append(q+d*(.261+.68*sin(pi*t*.657)))
        detail(tube(path,[(.097 if i>2 else .146)*(1-t)**.591 for t in np.linspace(0,1,33)],current,10))
        detail(tube([v+V((0,-.041,.043)) for v in path],[.028*(1-t) for t in np.linspace(0,1,33)],foam,7))
        beads(path[14],1.51,j+15,axis=(.1*tilt/47,.0,.89),n=12)
    body_light(p,2.82,'#55bafd',reach=-1,ev=-1.35)
    return bodies(h)


def teeth_of_stone(i):
    # A cut in the stone reef closes around the little white shark and wakes the shoal.
    yaw,rise,roll=[(-32,16,11),(32,23,-18),(-16,28,24)][i]
    h=actor('carcharion','summon',[43,33,47][i],yaw,(0,0,1.21),.701,
            angles=[('tail2',3,11,23),('jaw',12,0,0)])
    p=joint(h,'head')
    framing([h],.714,.782,rise,roll,46,look=p,stop=2.14,y=.096)
    stone,kelp=reef(2.37,5,True)
    spine=solid('#63819e',.42,.39)
    glow=shine('#83efff',2.94)
    for side in [-1,1]:
        for j in range(6):
            a=V((side*(1.513+.06*j),j*.671-1.1,.02))
            height=1.89+.241*j
            point=a+V((-.48*side,-.083,height))
            mid=a+V((.371*side,.083,height*.74))
            path=path_curve(a,mid,point,14)
            tube(path,[.441*(1-t)**.63 for t in np.linspace(0.,1.,14)],spine,9)
            stroke(a,mid+V((0,-.381,0)),point,.039,glow)
            beads(a,1.24,36+j,n=12)
    for j in range(5):
        a=V((j*.317-.682,3.06,.074))
        end=V((j*.29-.563,-1.84,.119))
        stroke(a,(0,.14,.461),end,.061,shine('#32bde9',3.13,.54))
    detail(lamp('AREA',(0,.0,.119),'#33ddff',4.19,to=p,size=1.64))
    rim_light(h,2.61,'#3fb5f3',1,ev=-1.36)
    return bodies(h)


scenes.update({'sign_fish':ejected,'field_fish':teeth_of_stone})
