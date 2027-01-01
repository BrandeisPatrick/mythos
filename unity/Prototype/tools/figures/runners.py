"""Twelve sampled poses per runner. Forward is positive Y. Distances in metres."""
import sys,os,time,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import bpy,V,Matrix,ink,fresh,MATS,HERE
from kit import C_,G_
from math import cos,sin,pi,radians,atan2,acos,hypot
T=2*pi
sides=(-1,1)
def steps(n):return [i/n for i in range(n+1)]
def rot(axis,a):return Matrix.Rotation(a,3,axis)
def add(p,x=0,y=0,z=0):return p+V((x,y,z))

# Combine disconnected pieces by line weight to keep the collection light.
def patch(P,m,w=.003,closed=True,cap=True):
    vs,fs,ids=groups.setdefault(w,([],[],[]))
    b=len(vs); n=len(P[0])
    for row in P:vs.extend(row)
    pick=callable(m)
    for i in range(len(P)-1):
        for j in range(n if closed else n-1):
            a=b+n*i+j;c=b+n*i+(j+1)%n
            fs.append((a,c,c+n,a+n))
            ids.append(m(i,j) if pick else m)
    if cap:
        fs.extend([tuple(range(b+n-1,b-1,-1)),tuple(range(len(vs)-n,len(vs)))])
        ids.extend([m(0,0),m(len(P)-2,0)] if pick else [m,m])
def loft(p,rows,m,w=.003,R=None,n=16):
    P=[]
    for z,r,d,*off in rows:
        y=off[0] if off else 0
        row=[]
        for j in range(n):
            a=j*T/n;q=V((r*sin(a),y-d*cos(a),z))
            row.append(p+(R@q if R is not None else q))
        P.append(row)
    patch(P,m,w)
def oval(p,r,m,w=.002,R=None):
    a,b,c=r
    loft(p,[(c*sin(t),a*cos(t),b*cos(t)) for t in [-1.53,-1.1,-.63,0,.63,1.1,1.53]],m,w,R)
def frame(p,q):
    d=(q-p).normalized()
    x=V((1,0,0)) if abs(d.x)<.96 else V((0,1,0))
    y=d.cross(x).normalized()
    return Matrix((y.cross(d),y,d)).transposed()
def limb(p,q,prof,m,w=.003,n=14):
    L=(p-q).length
    loft(p,[(L*t,r,r) for t,r in prof],m,w,frame(p,q),n)
def pipe(points,r,m,w=.0009,n=7):
    P=[]
    for i,p in enumerate(points):
        R=frame(points[max(0,i-1)],points[min(len(points)-1,i+1)])
        d=r[i] if isinstance(r,list) else r
        P.append([p+R@V((d*cos(j*T/n),d*sin(j*T/n),0)) for j in range(n)])
    patch(P,m,w)
def band(p,q,t,h,r,m,w=.002):
    limb(p,q,[(t-h,r),(t+h,r)],m,w)
def tab(p,R,a,b,c,m,w=.0015):
    patch([[p+R@V((x,y,z)) for x,y in [(-a,-b),(a,-b),(a,b),(-a,b)]] for z in (-c,c)],m,w)
def cloth(P,m,w=.0025):
    # A closed profile with a thin turned edge on both sides.
    rows=[]
    for i,row in enumerate(P):
        v=P[min(i+1,len(P)-1)][len(row)//2]-P[max(0,i-1)][len(row)//2]
        normal=(row[-1]-row[0]).cross(v).normalized()*.004
        rows.append([p+normal for p in row]+[p-normal for p in row[::-1]])
    patch(rows,m,w)
def store_pose(i):
    col=bpy.data.collections.new('run_%02d'%i)
    bpy.context.scene.collection.children.link(col)
    for w,(vs,fs,ids) in groups.items():
        me=bpy.data.meshes.new('Silhouette')
        me.from_pydata(vs,[],fs)
        materials=dict.fromkeys(ids)
        for j,m in enumerate(materials):me.materials.append(m);materials[m]=j
        me.polygons.foreach_set('material_index',[materials[m] for m in ids])
        me.shade_smooth()
        ob=bpy.data.objects.new('Runner',me);col.objects.link(ob)
        if w:ink(ob,w,outline)
def palette():
    global black,coat,trim,purple,steel,bone,skin,white,grey,dark,jade,mint,lime,gold,blue,sky,ivory
    black=C_('Midnight','#292136','#170f25','#080411')
    coat=C_('Leather','#41344f','#2b203a','#11091d')
    trim=C_('Binding','#796485','#473850','#251831')
    purple=C_('Plum','#74299d','#491569','#240c3b')
    steel=C_('Steel','#e1d5e7','#98849f','#50405f',spec='#faf4ff')
    bone=C_('Laces','#eee4ef','#bfabcd','#7a6480')
    skin=C_('Skin','#efb49f','#cb8791','#854f72')
    white=C_('Porcelain','#fffefe','#e2e1eb','#9598ab')
    grey=C_('Carbon','#50505d','#393a47','#22222d')
    dark=C_('Tyre','#33333b','#1c1c25','#090a12')
    jade=C_('Jade','#00e8ba','#04b69a','#006358')
    mint=G_('Mint','#00ffd0',1.28)
    lime=C_('Acid','#e4ff19','#bef207','#69991d')
    gold=C_('Gold','#ffdc77','#d4963a','#734016',spec='#fff6c7')
    blue=C_('Ocean','#417cdc','#234fa9','#102d75')
    sky=C_('Sky','#a2d9ff','#679ff6','#2959bb')
    ivory=C_('Silk','#fff0d4','#efcfab','#9c7561')
def stream(p,t,dx,length,r,m,drop=.15,amp=.125):
    P=[]
    for u in steps(30):
        wave=t-u*7
        c=add(p,dx*u+.068*u*sin(wave),-length*u,-drop*u+amp*u*sin(wave+.8)+.07*sin(pi*u))
        a=.52+.64*cos(wave)
        d=V((cos(a),dx/length*cos(a),sin(a))).normalized()
        width=r*(.64+.49*sin(pi*u))
        P.append([c+d*(v*width)+V((0,.092*(1-abs(v))*u**12,.01*(1-v*v))) for v in (-1,-.5,0,.5,1)])
    if K=="R":
        for j in (19,23,26):
            P[j][-1]=P[j][-1].lerp(P[j][2],.67)
        pipe([row[2] for row in P],[.006*(1-u*.8) for u in steps(30)],gold,.0005)
    cloth(P,m)

def pose(i):
    t=T*i/12
    X,F,D,Robe=[K==c for c in 'XFDR']
    suit=coat if X else ivory if D else sky if Robe else white
    base=black if X else blue if Robe else dark
    edge=steel if X else lime if F else gold
    root=V((.026*cos(t-.6),0,[.926,.893,.907,.943,.969,.964][i%6]))
    yaw=.272*cos(t+.73)
    H=rot('Z',yaw)
    B=rot('X',radians(-15)+.026*sin(2*t))@rot('Z',-yaw)@rot('Y',.046*sin(t))
    def torso(x,y,z):return root+B@V((x,y,z))
    profile=[(-.067,.119,.092),(.01,.166,.119),(.111,.142,.109),(.2,.137,.103),(.372,.189,.125),(.456,.211,.113),(.507,.155,.095),(.545,.065,.06)]
    loft(root,profile,suit,.0035,B,24)
    loft(root,[(.062,.161,.122),(.115,.152,.115)],base,.002,B)
    tab(torso(.006,-.121,.09),B,.033,.006,.021,edge)
    def back(a,z,lift=.009):
        for (l,r,d),(h,s,e) in zip(profile,profile[1:]):
            if l<=z<=h:
                u=(z-l)/(h-l)
                return torso((r+(s-r)*u+lift)*sin(a),-(d+(e-d)*u+lift)*cos(a),z)
    if D or Robe:
        for k in sides:
            P=[]
            for u in steps(22):
                row=[]
                for v in steps(16):
                    extent=(.798 if D else .323)*(1-.14*v)
                    spread=k*(.013+.145*v+u*(.087+.135*v))
                    p=torso(spread,-.125*cos(1.53*v),.089)
                    wave=t-5*u+k*.83
                    row.append(add(p,.067*u*sin(wave)+(.097 if D else .074)*u*k,-extent*u,-u*(.317 if D else .213)+.061*sin(wave)*u+.033*sin(3*pi*v+u)*u))
                P.append(row)
            cloth(P,lambda a,b:gold if a>=21 or b%17 in (0,15) else suit)
            pipe([q[0] for q in P],.006,gold)
            if Robe:
                pipe([back(k*(.58+.2*v),.118+.26*v) for v in steps(8)],.009,white)
        loft(root,[(.055,.17,.134),(.073,.167,.134),(.126,.156,.12),(.139,.153,.119)],lambda a,b:gold if a!=1 else base,.002,B)
        tab(torso(0,-.134,.097),B@rot('Y',pi/4),.031,.007,.031,gold)
        tab(torso(0,-.144,.097),B@rot('Y',pi/4),.019,.004,.019,purple if D else blue)
    if F:
        for k in sides:
            P=[]
            for v in steps(20):
                z=.101+.389*v
                a=.32+.5*v+.119*sin(T*v)
                P.append([back(k*(a+u*(.69-.23*v)),z) for u in steps(8)])
            cloth(P,jade,.0015)
            pipe([row[0] for row in P],.006,lime)
            pipe([back(k*(.28+.54*u),.36+.093*u,.014) for u in steps(10)],.005,dark)
        pipe([back(0,.117+.375*u,.005) for u in steps(16)],.0025,grey,0)
    if X:
        cloth([[back(.913-1.71*v+u,.121+.379*v,.014) for u in (-.132,0,.132)] for v in steps(18)],black)
        tab(back(-.345,.407,.027),B@rot('Y',-.52),.028,.006,.014,trim)
        for u in steps(6):
            x=.51+.237*u;z=.192+.093*u
            pipe([back(x-.061,z+.003,.015),back(x+.065,z-.003,.015)],.0029,trim)
        for k in sides:
            P=[]
            for u in steps(20):
                row=[]
                for v in steps(15):
                    p=torso(k*(.012+.144*v),-.131*cos(v*1.49),.083)
                    s=u*(.479-.122*v+.04*sin(pi*v*3))
                    row.append(add(p,-.27*u**1.3+k*.151*u*v,-s,-.267*u+.072*sin(2*t-4*u+k)*u+.112*u**6*abs(sin(v*7))))
                P.append(row)
            cloth(P,coat)
            pipe([q[-1] for q in P],.004,trim)
    for k in sides:
        j=(i+(6 if k<0 else 0))%12
        hip=root+H@V((k*.084,0,0))
        pitch=radians([0,0,-7,-16,-51,-79,-88,-75,-51,-27,-8,4][j])
        footR=rot('Z',-.086*k)@rot('X',pitch)
        sole=[(-.086,.073,.142,.054),(-.051,.078,.145,.055),(-.01,.074,.133,.053),(.035,.064,.09,.021),(.108,.061,.064)]
        if j<4:
            low=min((footR@V((r*sin(u*T/16),y-d*cos(u*T/16),z))).z for z,r,d,y in sole[:2] for u in range(16))
            ankle=V((k*.082,.344-.251*j,-low))
            vec=ankle-hip
            side=V((k*.042,1,0)); side=(side-side.project(vec)).normalized()
            knee=hip+vec*.5+side*math.sqrt(max(0,.457**2-vec.length_squared/4))
        else:
            a,b=[(-24,-53),(-26,-91),(-8,-122),(18,-106),(46,-76),(65,-41),(67,-15),(54,5)][j-4]
            def stride(p,a):return add(p,.009*k,.457*sin(radians(a)),-.457*cos(radians(a)))
            knee=stride(hip,a);ankle=stride(knee,b)
        limb(hip,knee,[(-.065,.078),(.087,.099),(.267,.104),(.623,.081),(.794,.069),(.86,.078),(.917,.069),(1,.063)],dark if D else white if Robe else suit)
        oval(knee,(.068,.075,.072),base)
        limb(knee,ankle,[(0,.062),(.16,.073),(.35,.083),(.58,.065),(.689,.069),(.747,.056),(1,.05)],dark if D else white if Robe else suit)
        if X:
            for l in range(4):
                z=.016+l*.018
                pipe([ankle+footR@V((s*.046,.102-l*.007,z+s*.009)) for s in sides],.004,bone)
            band(hip,knee,.51,.044,.096,black)
            tab(hip.lerp(knee,.51)+frame(hip,knee)@V((.035*k,.09,0)),frame(hip,knee),.018,.006,.016,steel)
        if F:
            for p,q,r in [(hip,knee,.106),(knee,ankle,.078)]:
                R=frame(p,q)
                pipe([p.lerp(q,u)+R@V((.77*k,.62,0))*(r*(1-.3*u)+.008*sin(pi*u)) for u in steps(10)],.008,jade)
        loft(ankle,sole,lambda a,b:base if a==0 or X or D else white,.003,footR)
        for u in [-.038,.014,.066,.118]:
            tab(ankle+footR@V((0,u,-.081)),footR,.05,.014,.004,grey,.0006)
        limb(ankle,knee,[(-.023,.062),(.188,.067),(.32,.075),(.39,.074)],base)
        for u in [.143,.319]:band(ankle,knee,u,.032,.077,trim if X else jade if F else gold)
        for u in (-.043,.019,.079,.128):
            tab(ankle+footR@V((0,u,-.085)),footR,.047,.006,.001,trim if X else grey,0)
        if D or Robe:
            band(ankle,knee,.407,.032,.084,gold)
            if D:band(ankle,knee,.552,.121,.081,black)
        if D or Robe:
            R=frame(knee,ankle)
            pipe([knee.lerp(ankle,u)+R@V((.027*k,.074,0)) for u in steps(9)[3:7]],.005,gold)
        if F:oval(ankle+footR@V((0,.156,-.038)),(.056,.044,.029),lime,.001,footR)
        shoulder=torso(k*.187,0,.441)
        a=radians(-12-58*k*cos(t+.766))
        b=a+radians(87+6*k*cos(t+.76))
        elbow=add(shoulder,k*.088,.287*sin(a),-.287*cos(a))
        wrist=add(elbow,-k*(.025+.062*sin(a)),.269*sin(b),-.269*cos(b))
        oval(shoulder,(.083,.087,.088),suit)
        limb(shoulder,elbow,[(-.026,.074),(.33,.076),(.57,.064),(.704,.074),(.83,.066),(1,.056)],suit)
        oval(elbow,(.054,.055,.054),skin if X else white)
        limb(elbow,wrist,[(0,.051),(.18,.061),(.47,.052),(.96,.036)],skin if X else ivory if D else white)
        if F:
            limb(shoulder,elbow,[(.268,.081),(.64,.071),(.994,.059)],C_('Petrol','#136075','#073949','#032133'))
            band(shoulder,elbow,.224,.033,.082,lime)
        if D:
            if k==1:
                limb(shoulder,elbow,[(-.303,.04),(-.2,.079),(.035,.1),(.266,.096)],gold)
                band(shoulder,elbow,.253,.028,.101,ivory)
                band(shoulder,elbow,.34,.045,.092,gold)
            band(elbow,wrist,.76,.067,.055,dark)
            band(elbow,wrist,.65,.014,.057,gold)
        if Robe:
            band(shoulder,elbow,.28,.116,.085,white)
            band(elbow,wrist,.671,.143,.061,white)
        if X:
            band(shoulder,elbow,.731,.054,.079,black)
            band(shoulder,elbow,.919,.043,.074,coat)
        band(shoulder,elbow,.83,.094,.077,trim if X else jade if F else gold)
        band(elbow,wrist,.914,.099,.046,purple if X else jade if F else gold)
        R=frame(elbow,wrist)
        loft(wrist,[(0,.039,.035),(.052,.045,.051),(.099,.034,.041)],base,.002,R,12)
        for l in range(4):
            pipe([wrist+R@V((k*x,(l-1.5)*.021,z)) for x,z in [(.024,.054),(.023,.096),(-.016,.109),(-.027,.076)]],.012,base,.001)
        pipe([wrist+R@V((-k*.03,y,z)) for y,z in [(-.012,.03),(-.05,.056),(-.028,.084)]],.017,base)
    neck=torso(0,0,.53)
    head=add(neck,0,.038,.125)
    limb(torso(0,0,.468),head,[(0,.073),(.85,.068)],base)
    oval(head,(.098,.109,.128),skin)
    if D:
        loft(neck,[(-.092,.1,.104),(.01,.116,.111),(.049,.121,.124)],ivory,.002,B)
        loft(neck,[(.027,.123,.124),(.044,.124,.128)],gold,.002,B)
        oval(add(head,0,-.018,.027),(.111,.116,.122),bone)
        for j in range(9):
            a=(j-4)*.367
            pipe([add(head,x*sin(a),-x*cos(a),z) for x,z in [(.053,.106),(.097,.062),(.119,.002),(.094,-.069+.024*sin(j*5))]],[.027,.038,.027,.001],white,.0016)
        loft(head,[(.036,.117,.135),(.079,.131,.142)],dark,.002)
        loft(head,[(.044,.122,.143),(.058,.124,.145)],gold,.001)
        loft(head,[(.07,.125,.142),(.113,.149,.167,.023),(.151,.129,.132,.02),(.16,.057,.078)],ivory,.003)
        oval(add(head,0,.121,.064),(.122,.094,.015),dark)
        P=[]
        for u in steps(23):
            row=[]
            for v in steps(20):
                p=torso(-.225+.273*v,-.085-.087*sin(pi*v),.494+.034*v)
                row.append(add(p,-u*(.136-.114*v)+.067*u*sin(t-4*u),-.532*u**.85-.07*u*sin(pi*v),-.266*u+.101*u*sin(t-5*u+v)+.048*u*cos(v*pi*4)))
            P.append(row)
        cloth(P,lambda a,b:gold if a==21 or b%21 in (0,19) else purple)
        pipe([q[0] for q in P],.006,gold)
        oval(torso(-.19,-.098,.487),(.038,.029,.036),gold)
        for j in range(2):
            pipe([back(.04+u*.987,.45-.057*j-.118*sin(u*pi),.016) for u in steps(18)],.005,gold)
        for k in sides:
            pipe([back(k*(.587+.144*v),.149+.259*v,.011) for v in steps(14)],.004,gold)
        for j in range(3):tab(back(0,.192+.061*j,.009),B,.009,.006,.009,gold)
    if Robe:
        sway=.010*sin(2*t+.6)
        loft(head,[(-.140,.140,.142,-.030),(-.100,.158,.164,-.040),(-.040,.162,.172,-.046),(.020,.152,.166,-.045),(.070,.129,.147,-.040),(.113,.096,.117,-.036),(.152,.060,.080,-.040),(.186,.029,.043,-.056+sway),(.212,.006,.010,-.082+sway*2)],white,.0035,n=28)
        for z,dz,r in [(-.084,.060,.0100),(-.041,.045,.0075)]:
            pipe([add(head,.150*sin(u*1.15),-.046-.171*cos(u*1.15),z+dz*(1-cos(u*1.35))) for u in [v/8-1 for v in range(17)]],[r*(.25+.75*sin(pi*v/16)) for v in range(17)],white,.0018)
        pipe([add(head,0,-.048-.1725,-.10),add(head,0,-.048-.1735,-.02),add(head,0,-.046-.169,.022),add(head,0,-.040-.150,.070),add(head,0,-.036-.121,.112),add(head,0,-.040-.083,.151),add(head,0,-.056-.045+sway,.186)],.0052,gold,.0006)
        pipe([add(head,.112*sin(a),.098+.010*cos(a),.006+.118*cos(a)) for a in [T*j/20 for j in range(21)]],.011,gold,.0015)
        loft(neck,[(-.072,.163,.157),(.017,.126,.119)],white,.002,B)
        P=[]
        for v in steps(15):
            row=[]
            for u in steps(24):
                a=(u-.5)*3.48
                row.append(torso((.141+.11*v)*sin(a),-(.151+.047*v)*cos(a),.532-.248*v+.091*v*abs(sin(a))))
            P.append(row)
        cloth(P,lambda a,b:gold if a==14 else white)
        p=torso(0,-.195,.407)
        oval(p,(.045,.013,.045),gold,.0015,B)
        for j in range(12):
            a=T*j/12
            pipe([p+B@V((r*sin(a),-.005,r*cos(a))) for r in (.046,.064,.094 if j%3==0 else .081)],[.004,.009,.001],gold,.0008)
        for k in sides:
            pipe([add(head,k*.138,-.048,.014),add(head,k*.114,-.086,-.063),add(head,k*.065,-.141,-.088),add(head,0,-.158,-.09)],.005,gold)
            stream(torso(.187*k,-.081,.468),t+.81*k,k*.373,.86+.092*k,.056,white,.166,.118)
            for j in range(4):
                pipe([add(head,k*x,y,z) for x,y,z in [(.065,.142,-.023),(.122,.095,.001-.011*j),(.149,.024,.053-.018*j),(.16,-.036,.153-.039*j)]],[.019,.027,.021,.001],white,.002)
            pipe([add(head,.056*k,.152,-.041),add(head,.139*k,.09,-.019),add(head,.169*k,.003,.053),add(head,.161*k,-.036,.145)],[.014,.009,.006,.001],gold)
    if X:
        # a soft hood: a teardrop from behind, a point on top that leans back, tucked into the scarf
        sway=.010*sin(2*t+.6)
        loft(head,[(-.150,.146,.146,-.030),(-.105,.160,.166,-.042),(-.045,.163,.174,-.048),(.015,.154,.168,-.046),(.065,.131,.148,-.040),(.108,.098,.118,-.036),(.145,.061,.080,-.040),(.176,.029,.042,-.056+sway),(.196,.006,.010,-.080+sway*2)],black,.004,n=28)
        for z,dz,r in [(-.088,.060,.0105),(-.045,.045,.008)]:      # two slack folds in the nape
            pipe([add(head,(.150)*sin(u*1.15),-.048-.172*cos(u*1.15),z+dz*(1-cos(u*1.35))) for u in [v/8-1 for v in range(17)]],[r*(.25+.75*sin(pi*v/16)) for v in range(17)],black,.0022)
        pipe([add(head,.112*sin(a),.098+.010*cos(a),.006+.116*cos(a)) for a in [T*j/20 for j in range(21)]],.013,black,.002)
        tab(add(head,0,-.222,-.001),Matrix.Identity(3),.026,.006,.019,coat)
        # a fan of black feathers on one shoulder, like a folded wing
        for j in range(13):
            u0=j/12; a=radians(64-142*u0); flap=.07*sin(2*t+j*.45); d=(B@V((cos(a),-.50-.12*sin(3*u0),sin(a)+flap))).normalized(); side=d.cross(V((.12,-1,.1))).normalized(); L=.27+.11*sin(pi*(.15+.75*u0)); q0=torso(.085+.105*sin(pi*(.18+.62*u0)),-.075-.006*(j%2),.478-.135*u0)
            cloth([[q0+d*(L*u)+V((0,-.02*u,-.045*u*u))+side*(v*.030*(.45+.75*sin(pi*min(1,.12+.78*u)))*(1-.97*u**6)) for v in (-1,-.35,.35,1)] for u in steps(8)],[black,coat,black][j%3],.0026)
        for k in sides:oval(add(head,k*.052,.121,-.003),(.052,.025,.042),trim)
        for l in range(3):
            loft(neck,[(-.071+l*.031,.152,.147),(-.022+l*.031,.145,.145)],C_("Velvet","#9539cc","#672192","#35094b"),.002,B@rot('Y',(-1)**l*.18))
        stream(add(neck,-.051,-.111,0),t,- .54,1.045,.077,C_("Flying silk","#9137c4","#672091","#381057"),.238,.138)
        stream(add(neck,-.06,-.116,-.02),t+1.35,-.405,.796,.046,purple,.29,.114)
    if F:
        loft(head,[(-.12,.069,.075),(-.067,.111,.126),(.032,.125,.145),(.086,.107,.128),(.126,.066,.094),(.143,.015,.028)],white,.003,n=24)
        pipe([add(head,0,-.142*cos(a),.141*sin(a)+.005) for a in [u*2.29+.187 for u in steps(17)]],.013,jade)
        pipe([add(head,.108*sin(a),-.145*cos(a),.04+.024*cos(a)) for a in [u*2.22-1.11 for u in steps(16)]],.009,dark)
        oval(add(head,0,.052,.005),(.132,.109,.06),dark)
        oval(add(head,0,.059,.005),(.131,.119,.05),mint)
        for k in sides:
            p=add(head,k*.114,0,0)
            limb(p,add(p,.023*k),[(0,.05),(1,.044)],dark)
            limb(p,add(p,.027*k),[(.9,.039),(1,.034)],jade)
        pony=add(head,0,-.108,-.049)
        oval(pony,(.045,.043,.045),mint)
        for j in range(6):
            P=[add(pony,(-.421+.067*j)*u+.072*u*sin(t-6*u+j*.3),-(.599+.089*cos(j*2.01))*u,-.091*u+.089*sin(4*u)+.125*u*sin(t-6*u+.44*j)) for u in steps(18)]
            pipe(P,[(.025+.021*sin(pi*u))*(1-u**2)+.001 for u in steps(18)],C_("Teal hair","#167d78","#0c4850","#071527") if j%3==1 else dark,.002,9)

def build(key):
    global groups,K,outline
    fresh();MATS.clear();K=key;palette()
    outline={'X':'#090415','F':'#10172a','D':'#241323','R':'#172e59'}[K]
    for i in range(12):
        groups={}
        pose(i)
        store_pose(i)
    sc=bpy.context.scene
    sc.render.engine='BLENDER_EEVEE'
    sc.view_settings.view_transform='Standard'
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    assert len(sc.collection.children)==len(bpy.data.collections)==12
    assert not sc.collection.objects and all(o.type=='MESH' for o in bpy.data.objects)
    for i in range(12):
        col=sc.collection.children['run_%02d'%i]
        heights=[v.co.z for o in col.objects for v in o.data.vertices]
        low,high=min(heights),max(heights)
        assert (abs(low)<.0001 if i%6<4 else low>0), (K,i,low)
        count=sum(len(o.evaluated_get(dg).data.polygons) for o in col.objects)
        assert count<=45000
        print(K,col.name,count,round(low,5),round(high,4))
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/run_'+K+'.blend')
if __name__=='__main__':
    start=time.monotonic()
    for key in os.environ.get('RUNNERS','XFDR'):build(key)
    print('Total seconds',time.monotonic()-start)
