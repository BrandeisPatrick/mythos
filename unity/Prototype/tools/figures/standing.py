"""Four quarters of an idle breath. Build with sh bl.sh standing.py. Forward is positive Y. Distances in metres."""
import sys,os,time,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import bpy,V,Matrix,ink,fresh,MATS,HERE
from lib import cel,glow
def C_(*a,**k):
    m=cel(*a,**k); m['t']=1; return m
def G_(*a):
    m=glow(*a); m['t']=1; return m
from math import cos,sin,pi,radians
T=2*pi
sides=(-1,1)
def steps(n):return [i/n for i in range(n+1)]
def rot(axis,a):return Matrix.Rotation(a,3,axis)
def add(p,x=0,y=0,z=0):return p+V((x,y,z))

# Combine disconnected pieces by line weight to keep the collection light.
def patch(P,m,w=.003,closed=True,cap=True):
    vs,fs,ids=groups.setdefault(w,([],[],[]))
    b=len(vs); n=len(P[0])
    parts.append((tag,w,b,len(P)*n,len(fs),(len(P)-1)*(n if closed else n-1)+2*cap))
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
def frame(p,q,axis=None):
    d=(q-p).normalized()
    x=axis if axis is not None else (V((1,0,0)) if abs(d.x)<.96 else V((0,1,0)))
    y=d.cross(x).normalized()
    return Matrix((y.cross(d),y,d)).transposed()
def limb(p,q,prof,m,w=.003,n=14):
    L=(p-q).length
    loft(p,[(L*t,r,r) for t,r in prof],m,w,frame(p,q),n)
def pipe(points,r,m,w=.0009,n=7,axis=None):
    P=[]
    for i,p in enumerate(points):
        R=frame(points[max(0,i-1)],points[min(len(points)-1,i+1)],axis)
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
def stream(p,t,dx,length,r,m,drop=.15):
    P=[]
    for u in steps(30):
        wave=t-4*u
        if K=="R":
            # Narrow trailing stoles framing the sun emblem.
            c=add(p,dx*(.24*u+.06*sin(pi*u))+.010*u*sin(wave),
                  -.252*(1-(1-u)**6)-.043*u+.009*u*cos(wave),
                  -length*.93*u+.013*u*sin(wave+.8))
            d=V((1,.18*sin(5*u)+.09*cos(wave),.10*dx)).normalized()
        else:
            c=add(p,dx*(1.36*u+.07*sin(pi*u))+.022*u*sin(wave),
                  -(.19 if r>.06 else .25)*(1-(1-u)**5)-.12*u+.017*u*cos(wave),
                  -drop*u+.065*sin(pi*u)+.025*u*sin(wave+.8))
            d=V((-.27,-.25+.23*sin(wave),1)).normalized()
        width=r*(.64+.49*sin(pi*u))
        P.append([c+d*(v*width)+V((0,-.012*(1-v*v),0)) for v in (-1,-.5,0,.5,1)])
    if K=="R":
        for j in (19,23,26):
            P[j][-1]=P[j][-1].lerp(P[j][2],.67)
        pipe([row[2] for row in P],[.006*(1-u*.8) for u in steps(30)],gold,.0005)
    cloth(P,m)

def pose(i):
    global parts,tag
    parts=[]; tag='body'
    t=T*i/4
    breath=.005*(1-cos(t))
    def lift(z):return breath*max(0,min(1,(z-.14)/.21))
    X,F,D,Robe=[K==c for c in 'XFDR']
    suit=coat if X else ivory if D else sky if Robe else white
    base=black if X else blue if Robe else dark
    edge=steel if X else lime if F else gold
    # Hip shift, ankle separation (half), stagger, counter-rotation, lean.
    shift,width,step,yaw,tilt,pitch={
        'D':(.026,.147,.041,-6,-2,1),
        'F':(-.089,.151,.092,9,5,-4),
        'R':(.007,.119,-.023,-2,-1,0),
        'X':(.084,.164,-.083,-17,-5,-6)}[K]
    root=V((shift,0,.975))
    H=rot('Z',radians(-yaw*.45))
    B=rot('Z',radians(yaw))@rot('X',radians(pitch))@rot('Y',radians(tilt))
    def torso(x,y,z):return add(root+B@V((x,y,z)),z=lift(z))
    profile=[(-.067,.119,.092),(.01,.166,.119),(.111,.142,.109),(.2,.137,.103),(.372,.189,.125),(.456,.211,.113),(.507,.155,.095),(.545,.065,.06)]
    # Translate each ring in world Z to keep the decorations seated on the chest.
    patch([[torso(r*sin(j*T/24),-d*cos(j*T/24),z) for j in range(24)]
           for z,r,d in profile],suit,.0035)
    loft(root,[(.062,.161,.122),(.115,.152,.115)],base,.002,B)
    tab(torso(.006,-.121,.09),B,.033,.006,.021,edge)
    def back(a,z,lift=.009):
        for (l,r,d),(h,s,e) in zip(profile,profile[1:]):
            if l<=z<=h:
                u=(z-l)/(h-l)
                return torso((r+(s-r)*u+lift)*sin(a),-(d+(e-d)*u+lift)*cos(a),z)
    if D or Robe:
        for k in sides:
            tag='tails'
            P=[]
            for u in steps(22):
                row=[]
                for v in steps(16):
                    wave=t-3*u+k*.83
                    fan=(.118 if D else .079)*v
                    x=k*(.013+.15*v+u*(.032+fan)+.048*v*(1-(1-u)**6))
                    y=-.134*cos(1.49*v)-(.067+.134*v)*(1-(1-u)**7)-.053*u
                    z=.089-u*((.754 if D else .419)-.098*v+.025*sin(3*pi*v))
                    p=torso(x,y,.089)
                    row.append(add(p,.012*u*sin(wave),u*(.021*sin(4*pi*v+.7*u)+.009*cos(wave)),z-.089+.006*u*sin(wave)))
                P.append(row)
            cloth(P,lambda a,b:gold if a>=21 or b%17 in (0,15) else suit)
            pipe([q[0] for q in P],.006,gold)
            tag="body"
            if Robe:
                pipe([back(k*(.58+.2*v),.118+.26*v) for v in steps(8)],.009,white)
        tag="body"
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
            pipe([back(x-.061,z+.003,.015),back(x+.065,z-.003,.015)],.0029,trim,axis=V((0,0,1)))
        for k in sides:
            P=[]
            tag='tails'
            for u in steps(20):
                row=[]
                for v in steps(15):
                    p=torso(k*(.012+.148*v),-.134*cos(v*1.49)-(.030 if k<0 else .0)*v**2,.083)
                    y=-(.097+.105*v)*(1-(1-u)**6)-.093*u+.022*u*sin(pi*v*3)
                    row.append(add(p,-.116*u**1.6+k*(.149*u*v+.037*u)+.016*u*sin(t-3*u),y+.013*u*cos(t-3*u+k),-.492*u+.009*sin(t-4*u+k)*u+.112*u**6*abs(sin(v*7))))
                P.append(row)
            cloth(P,coat)
            pipe([q[-1] for q in P],.004,trim)
    for k in sides:
        tag='leg%d'%k
        hip=root+H@V((k*.096,0,0))
        footR=rot('Z',-k*radians((15 if k*shift>0 else 27) if F or X else 12))
        sole=[(-.086,.073,.142,.054),(-.051,.078,.145,.055),(-.01,.074,.133,.053),(.035,.064,.09,.021),(.108,.061,.064)]
        ankle=V((k*width,k*step,.0895))
        vec=ankle-hip
        side=V((k*.33,1,0)); side=(side-side.project(vec)).normalized()
        bend=.052 if k*shift>0 else (.102 if X or F else .066)
        knee=hip+vec*.5+side*bend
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
        tag="foot%d"%k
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
        tag='arm%d'%k
        shoulder=torso(k*.187,0,.441)
        # Wrist targets in trunk space, elbow pole and palm direction.
        low=(D and k<0) or (X and k>0)
        if low:
            target=(k*.283,.073,-.098)
            pole=(k*.38,-1,0)
            aim=(k*.13,.35,-1)
        elif D:
            target=(.200,.021,.113)
            pole=(1,-.64,0)
            aim=(-.04,.72,-1)
        elif F:
            target=(k*.157,.142-.011*k,.125+.014*k)
            pole=(k,-.47,0)
            aim=(-k*.27,.22,-1)
        elif Robe:
            target=(k*.077,.215+.0315*k,.035-.012*k)
            pole=(k,-.07,0)
            aim=(-k,.03,-.32)
        else:
            target=(-.118,.214,.385)
            pole=(-.45,.32,-1)
            aim=(.49,-.28,1)
        wrist=torso(*target)
        delta=wrist-shoulder
        side=B@V(pole)
        side=(side-side.project(delta)).normalized()
        along=(.30**2-.27**2+delta.length_squared)/(2*delta.length)
        elbow=shoulder+delta.normalized()*along+side*math.sqrt(.30**2-along**2)

        oval(shoulder,(.083,.087,.088),suit)
        limb(shoulder,elbow,[(-.026,.074),(.33,.076),(.57,.064),(.704,.074),(.83,.066),(1,.056)],suit)
        oval(elbow,(.054,.055,.054),skin if X else white)
        tag='fore%d'%k
        limb(elbow,wrist,[(0,.051),(.18,.061),(.47,.052),(.96,.036)],skin if X else ivory if D else white)
        tag="arm%d"%k
        if F:
            limb(shoulder,elbow,[(.268,.081),(.64,.071),(.994,.059)],C_('Petrol','#136075','#073949','#032133'))
            band(shoulder,elbow,.224,.033,.082,lime)
        if D:
            if k==1:
                limb(shoulder,elbow,[(-.303,.04),(-.2,.079),(.035,.1),(.266,.096)],gold)
                band(shoulder,elbow,.253,.028,.101,ivory)
                band(shoulder,elbow,.34,.045,.092,gold)
            tag="fore%d"%k
            band(elbow,wrist,.76,.067,.055,dark)
            band(elbow,wrist,.65,.014,.057,gold)
        if Robe:
            band(shoulder,elbow,.28,.116,.085,white)
            tag="fore%d"%k
            band(elbow,wrist,.671,.143,.061,white)
        if X:
            band(shoulder,elbow,.731,.054,.079,black)
            band(shoulder,elbow,.919,.043,.074,coat)
        tag="arm%d"%k
        band(shoulder,elbow,.83,.094,.077,trim if X else jade if F else gold)
        tag="fore%d"%k
        band(elbow,wrist,.914,.099,.046,purple if X else jade if F else gold)
        tag='hand%d'%k
        # Local +X points out through the back of the glove.
        d=V(aim).normalized()
        out=V((0,1,0)) if Robe or (X and not low) else V((k,.65 if F else 0,0))
        across=d.cross(out).normalized()
        R=B@Matrix((across.cross(d),across,d)).transposed()
        loft(wrist,[(-.014,.031,.033),(.045,.033,.049),(.083,.026,.042)],base,.002,R,12)
        for l in range(4):
            span=(l-1.5)*.021
            L=[.066,.079,.074,.059][l]
            curl=.017 if D and not low else .022 if low else .031
            pipe([wrist+R@V((x,span*(1+(.49 if low else .08)*v),.069+L*v)) for x,v in [(.012,0),(.009,.48),(.001,.79),(-curl,1)]],[.012,.011,.010,.008],base,.001)
        thumb=-k if low or D or F else 1
        if F:
            pipe([wrist+B@V((k*x,y,z)) for x,y,z in [(-.018,-.012,-.04),(-.044,-.031,-.023),(-.06,-.040+.011*k,-.032)]],[.017,.015,.011],base)
            continue
        pipe([wrist+R@V((x,thumb*y,z)) for x,y,z in [(-.009,.029,.021),(-.026,.052,.048),(-.017 if D and not low else -.029,.057,.082)]],[.017,.015,.011],base)
    tag='head'
    neck=torso(0,0,.53)
    # Match the highest running sample at mid-breath.
    head=add(neck,0,.028,dict(D=1.7608-.160,F=1.7594-.15857,R=1.8128-.212,X=1.7968-.196)[K]-neck.z+breath-.005)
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
        tag="cape"
        for u in steps(23):
            row=[]
            for v in steps(20):
                p=torso(-.225+.273*v,-.085-.087*sin(pi*v),.494+.034*v)
                row.append(add(p,-u*(.103-.072*v)+.014*u*sin(t-4*u),
                               -.145*(1-(1-u)**5)-.054*u-.022*u*sin(pi*v*4),
                               -.586*u+.011*u*sin(t-4*u+v)+.039*u*cos(v*pi*4)))
            P.append(row)
        cloth(P,lambda a,b:gold if a==21 or b%21 in (0,19) else purple)
        pipe([q[0] for q in P],.006,gold)
        tag="head"
        oval(torso(-.19,-.098,.487),(.038,.029,.036),gold)
        for j in range(2):
            pipe([back(.04+u*.987,.45-.057*j-.118*sin(u*pi),.016) for u in steps(18)],.005,gold)
        for k in sides:
            pipe([back(k*(.587+.144*v),.149+.259*v,.011) for v in steps(14)],.004,gold)
        for j in range(3):tab(back(0,.192+.061*j,.009),B,.009,.006,.009,gold)
    if Robe:
        sway=.003*sin(t+.6)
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
            tag="stoles"
            stream(torso(.187*k,-.081,.468),t+.81*k,k*.373,.86+.092*k,.056,white)
            tag="head"
            for j in range(4):
                pipe([add(head,k*x,y,z) for x,y,z in [(.065,.142,-.023),(.122,.095,.001-.011*j),(.149,.024,.053-.018*j),(.16,-.036,.153-.039*j)]],[.019,.027,.021,.001],white,.002)
            pipe([add(head,.056*k,.152,-.041),add(head,.139*k,.09,-.019),add(head,.169*k,.003,.053),add(head,.161*k,-.036,.145)],[.014,.009,.006,.001],gold)
    if X:
        # a soft hood: a teardrop from behind, a point on top that leans back, tucked into the scarf
        sway=.003*sin(t+.6)
        loft(head,[(-.150,.146,.146,-.030),(-.105,.160,.166,-.042),(-.045,.163,.174,-.048),(.015,.154,.168,-.046),(.065,.131,.148,-.040),(.108,.098,.118,-.036),(.145,.061,.080,-.040),(.176,.029,.042,-.056+sway),(.196,.006,.010,-.080+sway*2)],black,.004,n=28)
        for z,dz,r in [(-.088,.060,.0105),(-.045,.045,.008)]:      # two slack folds in the nape
            pipe([add(head,(.150)*sin(u*1.15),-.048-.172*cos(u*1.15),z+dz*(1-cos(u*1.35))) for u in [v/8-1 for v in range(17)]],[r*(.25+.75*sin(pi*v/16)) for v in range(17)],black,.0022)
        pipe([add(head,.112*sin(a),.098+.010*cos(a),.006+.116*cos(a)) for a in [T*j/20 for j in range(21)]],.013,black,.002)
        tab(add(head,0,-.222,-.001),Matrix.Identity(3),.026,.006,.019,coat)
        # a fan of black feathers on one shoulder, like a folded wing
        for j in range(13):
            u0=j/12; a=radians(64-142*u0); flap=.014*sin(t+j*.45); d=(B@V((cos(a),-.50-.12*sin(3*u0),sin(a)+flap))).normalized(); side=d.cross(V((.12,-1,.1))).normalized(); L=.27+.11*sin(pi*(.15+.75*u0)); q0=torso(.085+.105*sin(pi*(.18+.62*u0)),-.075-.006*(j%2),.478-.135*u0)
            cloth([[q0+d*(L*u)+V((0,-.02*u,-.045*u*u))+side*(v*.030*(.45+.75*sin(pi*min(1,.12+.78*u)))*(1-.97*u**6)) for v in (-1,-.35,.35,1)] for u in steps(8)],[black,coat,black][j%3],.0026)
        for k in sides:oval(add(head,k*.052,.121,-.003),(.052,.025,.042),trim)
        tag="collar"
        for l in range(3):
            loft(neck,[(-.071+l*.031,.152,.151),(-.022+l*.031,.145,.145)],C_("Velvet","#9539cc","#672192","#35094b"),.002,B@rot('Y',(-1)**l*.18))
        tag="scarf"
        stream(add(neck,-.051,-.134,0),t,-.54,1.045,.077,C_("Flying silk","#9137c4","#672091","#381057"),.238)
        tag="shortScarf"
        stream(add(neck,-.016,-.143,-.027),t+1.35,-.405,.796,.046,purple,.39)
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
        tag="hair"
        pony=add(head,0,-.145,-.039)
        oval(pony,(.045,.043,.045),mint)
        for j in range(6):
            P=[add(pony,(-.317+.048*j)*u+.015*u*sin(t-4*u+j*.3),
                   -.205*(1-(1-u)**5)-.041*u+.038*u*cos(j*2.01),
                   -.588*u+.084*sin(4*u)+.012*u*sin(t-4*u+.44*j)) for u in steps(18)]
            pipe(P,[(.025+.021*sin(pi*u))*(1-u**2)+.001 for u in steps(18)],C_("Teal hair","#167d78","#0c4850","#071527") if j%3==1 else dark,.002,9)

from mathutils.bvhtree import BVHTree
def snapshot():
    # Reassemble anatomical groups independently of the ink batching.
    blocks={}
    for label,w,b,n,f,m in parts:
        points,faces=blocks.setdefault(label,([],[]))
        vs,fs,_=groups[w]
        offset=len(points)-b
        points.extend(vs[b:b+n])
        faces.extend(tuple(v+offset for v in face) for face in fs[f:f+m])
    return blocks

def joined(a,b):
    # Sharing a seam, joint, or fastening is intentional.
    if {a,b} in [{'body','head'},{'body','tails'},{'cape','head'},
                 {'head','stoles'},{'head','scarf'},{'head','shortScarf'},
                 {'hair','head'},{'body','collar'},{'collar','head'},
                 {'collar','scarf'},{'collar','shortScarf'}]:return True
    for k in ('-1','1'):
        if {a,b} in [{'arm'+k,'fore'+k},{'fore'+k,'hand'+k},
                     {'leg'+k,'foot'+k},{'body','leg'+k}]:return True
        if a=='arm'+k and b in ('head','body','collar'):return True
    return False

def check(samples):
    gaps={}
    for i,src in enumerate(samples):
        dst=samples[(i+1)%4]
        for f in (0,.25,.5,.75):
            pts={a:[p.lerp(q,f) for p,q in zip(ps,dst[a][0])] for a,(ps,_) in src.items()}
            trees={a:BVHTree.FromPolygons(ps,src[a][1]) for a,ps in pts.items()}
            for a,A in trees.items():
                for b,B in trees.items():
                    if a>=b or joined(a,b):continue
                    hits=A.overlap(B)
                    assert not hits,(K,i+f,a,b,len(hits))
            for a,b in [('foot-1','foot1'),('hand1','leg1'),('hand-1','body'),
                        ('hand1','body'),('hand-1','collar'),('hand1','hand-1'),
                        ('leg-1','tails'),('leg1','tails')]:
                if b not in trees:continue
                d=min(trees[b].find_nearest(p)[3] for p in pts[a])
                gaps[a,b]=min(gaps.get((a,b),10),d)
    print(K,'minimum sampled vertex-to-surface gaps (mm)',{pair:round(d*1000,2) for pair,d in gaps.items()})
    for k in ('-1','1'):
        # The first patch of each arm is the shoulder oval.
        rise=[samples[2]['arm'+k][0][j].z-samples[0]['arm'+k][0][j].z for j in range(112)]
        assert all(abs(d-.010)<1e-6 for d in rise)
    chest=range(4*24,6*24)
    assert all(abs(samples[2]['body'][0][j].z-samples[0]['body'][0][j].z-.010)<1e-6 for j in chest)
    for label in ('leg-1','leg1','foot-1','foot1'):
        assert all(s[label][0]==samples[0][label][0] for s in samples)

def build(key):
    global groups,K,outline
    fresh();MATS.clear();K=key;palette()
    outline={'X':'#090415','F':'#10172a','D':'#241323','R':'#172e59'}[K]
    samples=[]
    for i in range(4):
        groups={}
        pose(i)
        store_pose(i)
        layout=[(w,fs,[m.name for m in ids]) for w,(_,fs,ids) in groups.items()]
        if not i:baseline=layout,parts
        else:assert (layout,parts)==baseline
        samples.append(snapshot())
    check(samples)
    sc=bpy.context.scene
    sc.render.engine='BLENDER_EEVEE'
    sc.view_settings.view_transform='Standard'
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    assert len(sc.collection.children)==len(bpy.data.collections)==4
    assert not sc.collection.objects and all(o.type=='MESH' for o in bpy.data.objects)
    for i in range(4):
        col=sc.collection.children['run_%02d'%i]
        heights=[v.co.z for o in col.objects for v in o.data.vertices]
        low,high=min(heights),max(heights)
        assert 0<=low<=.005, (K,i,low)
        count=sum(len(o.evaluated_get(dg).data.polygons) for o in col.objects)
        assert count<=45000
        print(K,col.name,count,round(low,5),round(high,4))
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/stand_'+K+'.blend')
if __name__=='__main__':
    start=time.monotonic()
    for key in os.environ.get('RUNNERS','XFDR'):build(key)
    print('Total seconds',time.monotonic()-start)
