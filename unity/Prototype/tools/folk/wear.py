"""Street people, the clothes: each piece takes the figure F, the pose P and its cloth, and returns the surface so that more can be put on it."""
from body import *
def rows_of(b,ease,P,hs=None):
    """The trunk with room in the clothes: ease = [(height, metres)...]"""
    R=b.rows(P.breath); t=b.tq; xs=[e[0] for e in ease]; ys=[e[1] for e in ease]; return [(h,x+np.interp(h/t,xs,ys),f+np.interp(h/t,xs,ys),k+np.interp(h/t,xs,ys),y) for h,x,f,k,y in R]
def trunk(P,ease=((0,.0),),fold=None): return Stack(rows_of(P.b,ease,P),spine=P.spine,fold=fold)
def shell(F,S,hs,mat,t=1.,n=20,ink=.0034,lifts=None,cap=(1,1)):
    hs=A(hs)*t; a=np.arange(n)*T2/n; return F.loft(S.at(hs[:,None],a[None,:],0. if lifts is None else A(lifts)[:,None]),mat,ink,cap=cap)
# ------------------------------------------------------------ legs
LEG=dict(slim=[(0,.070),(.7,.088),(1.,.094,.090,.100),(1.2,.090,.090,.094),(1.5,.078,.080,.080),(1.85,.060,.064,.060),(2.,.058,.064,.056),(2.2,.056,.055,.064),(2.4,.055,.050,.066),(2.7,.044,.044,.048),(3.,.041)],
         work=[(0,.072),(.7,.092),(1.,.100,.096,.106),(1.2,.098,.098,.102),(1.5,.090,.092,.092),(1.85,.076,.080,.074),(2.,.075,.080,.072),(2.2,.074,.073,.080),(2.4,.074,.070,.082),(2.75,.070,.070,.074),(3.,.072)],
         wide=[(0,.074),(.7,.098),(1.,.108,.102,.112),(1.3,.110,.108,.110),(1.6,.108,.108,.106),(2.,.104,.108,.100),(2.4,.108,.108,.108),(2.75,.112,.114,.112),(3.,.115)])
def legs(P,prof='slim',ease=0.,fold=.006,wide=1.,knee=0.):
    b=P.b; q=b.q*(.6+.4*b.wide)*wide; pr=LEG[prof] if isinstance(prof,str) else prof; pr=[(u,)+tuple(x*q+ease for x in r) for u,*r in pr]; L={}
    def fo(u,a):
        ca=np.cos(a); back=(1-ca)/2; return fold*(-1.5*bell(u,2.,.045)*back+.9*bell(u,1.88,.05)*back+.9*bell(u,2.13,.05)*back+.9*bell(u,2.62,.035)*(.6+.4*np.sin(a+1))-.5*bell(u,2.70,.03)+1.0*bell(u,2.78,.035)*(.6+.4*np.sin(a-1.3))-.7*bell(u,1.13,.05)*(1+ca)/2+.6*bell(u,1.24,.05)*(1+ca)/2)+knee*bell(u,2.,.09)*(1+ca)/2
    for k in SIDES: L[k]=Pipe([P.root+P.Rp@A(k*b.hw*.66,-.002,.075*b.q),P.hip[k],P.knee[k],P.ankle[k]],[0,.05,.075*b.q,0],pr,P.hl[k],k,1.5,(5,15,15),fold=fo)
    return L
def trousers(F,P,mat,L,end=2.93,n=11,ink=.0034,us=None,seat=None):
    b=P.b; us=us or [.3,.9,1.1,1.28,1.55,1.84,1.94,2.04,2.16,2.38,2.60,2.69,2.78]; us=[u for u in us if u<end-.03]+[end-.012,end]; a=np.arange(n)*T2/n; lf=[0]*len(us)
    for k in SIDES: F.loft(L[k].at(A(us)[:,None],a[None,:]),mat,ink)
    S=trunk(P,((-.2,.004),(.2,.004))); hs=A([-.098,-.080,-.045,.0,.06,.13])*b.tq; m=16; aa=np.arange(m)*T2/m; F.loft(S.at(hs[:,None],aa[None,:]),seat or mat,ink); return S
# ------------------------------------------------------------ feet
SHOE=dict(
 sneaker=dict(sole=.030,out=.006,toe=.0,top=.155,w=1.06,tip=.0,heel=0),
 boot=dict(sole=.026,out=.005,toe=.004,top=.13,w=1.06,tip=.0,heel=.008),
 dress=dict(sole=.020,out=.002,toe=-.006,top=.13,w=.94,tip=.018,heel=.011),
 soft=dict(sole=.012,out=.002,toe=.0,top=.15,w=1.0,tip=.012,heel=0))
def footmap(P,k,f):
    R,o,t=P.Rf[k],P.ankle[k],P.toe[k]; ha=P.b.ha; yb=.118*P.b.foot; c,s=cos(t),sin(t)
    def m(V):
        V=A(V).reshape(-1,3).copy(); y=V[:,1]-yb; w=ss(-.012,.03,y); Yr=y*c-V[:,2]*s; Zr=y*s+V[:,2]*c; V[:,1]=yb+y*(1-w)+Yr*w; V[:,2]=V[:,2]*(1-w)+Zr*w; V[:,2]-=ha; return V@R.T+o
    return m
STAT=[(-.014,0,0,.050,.052,.050),(-.010,.118,6,.047,.050,.050),(-.004,.090,20,.046,.054,.060),(.012,.064,40,.047,.056,.092),(.056,.054,72,.050,.040,.060),(.102,.046,86,.054,.030,.044),(.146,.040,90,.051,.024,.040),(.178,.035,93,.038,.017,.034),(.193,.031,95,.018,.008,.022)]
def shoe(F,P,k,kind,mat,sole,mid=None,lace=None,cap_=None,n=10,ink=.003,ut=None):
    """One shoe on a foot that bends at the ball. Returns the surface of its upper: at(station 0..8, angle, lift)."""
    b=P.b; f=b.foot; c=SHOE[kind]; m=footmap(P,k,f); s0=c['sole']; w=c['w']; z0=s0-.004; hl=c['heel']; tp=c['tip']; ST=A([(y+(tp*ss(.12,.19,y)),z or c['top'],be,wd*w,rf+(c['toe'] if y>.14 else 0),rb) for y,z,be,wd,rf,rb in STAT]); raise_=lambda y: .016*ss(.118,.205,y)*(0 if kind=='dress' else 1)+.008*(1-ss(-.066,-.040,y)); up=ut or (lambda u:0)
    def loc(u,a,l=0.):
        u,a,l=np.broadcast_arrays(np.asarray(u,float),np.asarray(a,float),np.asarray(l,float)); q=np.stack([np.interp(u,range(len(ST)),ST[:,i]) for i in range(6)],-1); be=np.radians(q[...,2]); ca=np.cos(a); r=(np.where(ca>0,q[...,4],q[...,5])+l)*ca; z=q[...,1]+r*np.sin(be); y=q[...,0]+r*np.cos(be); return np.stack([k*(q[...,3]+l)*np.sin(a)*f,y*f,np.maximum(z,z0+0*z)+raise_(y)],-1)
    at=lambda u,a,l=0.: m(loc(u,a,l).reshape(-1,3)).reshape(np.broadcast(np.asarray(u),np.asarray(a),np.asarray(l)).shape+(3,))
    an=np.arange(n)*T2/n; F.loft(at(np.arange(9.)[:,None],an[None,:]),(lambda i,j: cap_ if cap_ and i>=6 else mat),ink)
    yy=[(-.064,.016),(-.054,.034),(-.018,.043),(.030,.040),(.082,.049),(.128,.055),(.168+tp*.5,.044),(.194+tp,.018)]; o=c['out']; out=[((x+o)*w,y) for y,x in yy]+[(-(x+o)*w,y) for y,x in yy[::-1]]; L=[]
    arch=lambda y: hl*ss(.000,.022,y)*(1-ss(.070,.105,y))
    for z,g,h in ((0.,.94,1.),(.005,1.,.9),(s0*.55,1.01,.35),(s0+.001,.97,0.)): L.append([(x*g*f,(.06+(y-.06)*(1+(g-1)*.5))*f,z+raise_(y)*(.5 if z<.006 else 1)+arch(y)*h) for x,y in out])
    V=m(L).reshape(4,len(out),3); F.loft(V,(lambda i,j: sole if i<1 or not mid else mid),ink*.8)
    if lace:
        for i in range(3): u=3.35+.62*i; F.tube(at([u+.12,u,u+.12],[-.62,0,.62],.003),.0048,lace,.0008,4,cap=(0,0))
    return at
def shaft(F,L,mat,u0,u1,lift,ink=.003,n=10,th=.010,flare=.0):
    """The leg of a boot, with a turned edge."""
    us=[u0,u0+(u1-u0)*.30,u0+(u1-u0)*.65,u1,u1,u1+.02]; lf=[lift+.009,lift,lift*.9,lift+flare,lift+flare-.007,lift-.010]
    for k in SIDES: F.ring(L[k],us,lf,mat,ink,n)
# ------------------------------------------------------------ arms and hands
ARM=dict(slim=[(0,.050,.058,.058),(.55,.062,.066,.066),(1.,.060,.062,.062),(1.35,.050,.053,.050),(1.85,.043,.045,.044),(2.,.043,.043,.045),(2.25,.043,.045,.042),(2.7,.035,.036,.035),(3.,.030)],
         coat=[(0,.056,.064,.066),(.55,.070,.074,.074),(1.,.070,.071,.072),(1.4,.062,.064,.062),(1.85,.055,.057,.056),(2.,.055,.055,.058),(2.3,.055,.057,.054),(2.7,.051,.053,.051),(3.,.050)],
         puff=[(0,.060,.068,.070),(.55,.080,.084,.084),(1.,.084,.085,.086),(1.5,.080,.082,.080),(1.9,.070,.072,.071),(2.05,.069,.070,.072),(2.4,.070,.072,.069),(2.75,.060,.062,.060),(3.,.046)],
         wide=[(0,.056,.064,.066),(.55,.070,.074,.074),(1.,.072,.073,.074),(1.5,.070,.074,.072),(2.,.074,.078,.078),(2.5,.090,.094,.094),(3.,.108,.112,.114)])
def arms(P,prof='slim',ease=0.,fold=.005):
    b=P.b; q=b.q*(.55+.45*b.wide); pr=ARM[prof] if isinstance(prof,str) else prof; pr=[(u,)+tuple(x*q+ease for x in r) for u,*r in pr]; S={}
    def fo(u,a): ca=np.cos(a); fr=(1+ca)/2; return fold*(-1.6*bell(u,2.,.05)*fr+.9*bell(u,1.87,.05)*fr+.9*bell(u,2.13,.05)*fr+.8*bell(u,2.66,.04)*(.6+.4*np.sin(a))-.5*bell(u,2.74,.03)+.8*bell(u,2.82,.035)*(.6-.4*np.sin(a+.8))+.35*bell(u,1.24,.10)*(.5-.5*ca))-.026*b.q*bell(u,.90,.30)*np.clip(-np.sin(a),0,1)
    for k in SIDES:
        t=P.hand[k]['th']; S[k]=Pipe([P.up[k],P.sh[k],P.el[k],P.wr[k]],[0,.060*b.q,.062*b.q,0],pr,P.ha[k],k,1.5,(6,13,13),roll=(2.05,2.95,t),fold=fo)
    return S
def sleeves(F,P,mat,S,end=2.94,n=10,ink=.0034,us=None,open_=None,rim=None):
    us=us or [.0,.35,.7,1.05,1.45,1.82,1.94,2.05,2.17,2.42,2.66,2.80]; us=[u for u in us if u<end-.03]+[end-.012,end]; a=np.arange(n)*T2/n
    for k in SIDES:
        F.loft(S[k].at(A(us)[:,None],a[None,:]),(lambda i,j: rim if rim and i>=len(us)-3 else mat) if rim else mat,ink,cap=(1,0 if open_ else 1))
        if open_: F.loft(S[k].at(A([end,end-.02,end-.35])[:,None],a[None,:],A([.0,-.007,-.030])[:,None]),open_,.0016,cap=(0,1))
def cuffs(F,S,mat,u0=2.80,u1=2.96,th=.007,n=12,ink=.002):
    for k in SIDES: F.band(S[k],u0,u1,th,mat,ink,n)
FING=[(.030,.040,.026,.022,.0100),(.0095,.043,.028,.023,.0104),(-.0115,.041,.026,.022,.0100),(-.031,.034,.021,.019,.0088)]
def hands(F,P,mat,fat=1.,ink=.0022,only=SIDES,cuff=None,big=1.,tip=None):
    """Gloves with four fingers and a thumb. cuff: colour of a wide edge."""
    b=P.b; q=b.q*big
    for k in only:
        h=P.hand[k]; d,t,p,w=h['d'],h['th'],h['pn'],h['at']; c=h['c']; C=HANDS[c] if isinstance(c,str) else c; at=lambda z,y,x: w+(d*z+t*y+p*x)*q; R=[]
        for z,ht,hp,y0,x0 in ((-.030,.031,.029,0,0),(.006,.029,.024,0,0),(.036,.039,.0215,.002,.001),(.072,.0450,.0190,.001,.001),(.100,.038,.011,0,-.002)): R.append([at(z,y0+ht*cos(a),x0+hp*fat*(abs(sin(a))**.8)*(1 if sin(a)>0 else -1)) for a in np.arange(8)*T2/8])
        F.loft(R,mat,ink)
        for i,(y,l1,l2,l3,r) in enumerate(FING):
            a=[radians(v) for v in C[i]]; r=r*fat; z=.086; x=-.002; an=a[0]*.5; pts=[(z-.012,x,0.)]; an=0
            for l,g in zip((l1,l2,l3),a): an+=g; z+=l*cos(an); x+=l*sin(an); pts.append((z,x,an))
            V=[]; rr=(r*1.06,r*1.10,r*1.04,r*.72)
            for j,(zz,xx,mid) in enumerate(pts):
                mid=(pts[j][2]+(pts[j+1][2] if j<3 else pts[j][2]))/2; n_=-sin(mid),cos(mid); s_=y*(1.03 if j<3 else .97); V.append([at(zz+n_[0]*rr[j]*sin(g),s_+rr[j]*.98*cos(g),xx+n_[1]*rr[j]*sin(g)) for g in np.arange(5)*T2/5+.3])
            F.loft(V,(lambda u,v: tip if tip and u==2 else mat),ink*.75)
        g=C[4]; s=radians(38-g[0]*.45); op=radians(g[0]); dr=A(cos(s),sin(s)*cos(op*1.1),sin(s)*sin(op*1.1)+.18); pt=A(.022,.030,.010); pts=[pt-dr*.016]
        for l,cu in zip((.040,.032,.028),(0,g[1],g[2])): dr=nrm(dr+A(.25,-.55,.55)*radians(cu)*.9); pt=pt+dr*l; pts.append(pt)
        F.tube([at(*v) for v in pts],A([.0155,.0155,.0135,.0085])*q*fat,mat,ink*.75,5,side=d)
        if cuff: F.loft([at(z,0,0)[None]+np.stack([(t*(r*cos(a))+p*(r*.94*sin(a)))*q for a in np.arange(10)*T2/10]) for z,r in ((-.066,.036),(-.066,.047),(-.054,.049),(-.012,.038),(.002,.027))],cuff,ink)
# ------------------------------------------------------------ tops
def collar(F,S,t,mat,h0=.505,h1=.60,lift=(.004,.020),gap=.5,tip=.0,n=13,ink=.0026,lining=None,drop=.02,rows=3):
    """A collar that stands up: open in front by 'gap' (radians), lower there by 'drop'."""
    a=np.linspace(gap,T2-gap,n); P=[]
    for i in range(rows): w=i/(rows-1); fr=(1+np.cos(a))/2; P.append(S.at((h0+(h1-h0)*w-drop*fr*w+tip*fr**6*w)*t-.012*fr*(1-w),a,lerp(lift[0],lift[1],w**1.3)))
    return F.sheet(P[::-1],mat,ink,.008,lining)
def zipper(F,S,t,mat,h0,h1,lift=.003,a=0.,r=.003,pull=None):
    F.line(S.at,[(h*t,a) for h in np.linspace(h0,h1,7)],r,mat,0,lift,3)
    if pull: o=S.at(h1*t-.02,a,lift+.004); F.box(o,A([[1,0,0],[0,0,1],[0,-1,0]]).T,(.010,.022,.006),pull,.0008)
def pocket(F,at,u,a,hu,ha,lift,mat,flap=None,th=.005,ink=.0015,n=(3,3)):
    F.panel(at,lambda s,t:(u+hu*s,a+ha*t),lift,th,mat,ink,n,.15)
    if flap: F.panel(at,lambda s,t:(u+hu*(.72+.42*s),a+ha*1.1*t),lift+th*.8,th*.8,flap,ink,(2,3),.0)
# ------------------------------------------------------------ heads
def headset(P,rows,e=1.,fold=None,off=(0,0,0)): hk=P.b.hk; return Stack([(z*hk,x*hk,f*hk,k*hk,y*hk) for z,x,f,k,y in rows],R=P.Rh,o=P.skull+P.Rh@(A(off)*hk),e=e,fold=fold)
HELM=[(-.128,.050,.050,.066,-.006),(-.120,.072,.084,.090,-.006),(-.094,.096,.112,.112,-.004),(-.050,.112,.130,.130,-.002),(.000,.120,.136,.142,-.002),(.045,.119,.131,.143,-.002),(.085,.106,.112,.128,-.002),(.115,.082,.082,.100,-.004),(.135,.052,.048,.064,-.006),(.1445,.014,.012,.016,-.008)]
def neck(F,P,mat,n=10,ink=.002):
    S=trunk(P,((0,.0),)); t=P.b.tq; a=np.arange(n)*T2/n; top=[P.skull+P.Rh@(A(.052*sin(x),-.008+.056*cos(x),-.085)*P.b.hk) for x in a]; F.loft([S.at(h*t,a,0.) for h in (.47,.54)]+[top],mat,ink)
def ear(F,P,z,a,S,r,mat,mat2=None,th=.016,r2=.6):
    for k in SIDES:
        c=S.at(z*P.b.hk,k*a,0.); n=nrm(S.at(z*P.b.hk,k*a,.02)-c); F.disc(c,n,r*P.b.hk,th,mat,.0016,10)
        if mat2: F.disc(c+n*th,n,r*r2*P.b.hk,.005,mat2,.0006,8)
def _hit(S,d):
    """How far the shell lies from the middle of the head in the middle plane."""
    lo,hi=0,.4
    for _ in range(18):
        m=(lo+hi)/2; z=d[2]*m; y=d[1]*m; zz=min(max(z,S.rows[0,0]),S.rows[-1,0]); q=S.sec(zz); o=(z==zz) and (abs(y-q[3])<=(q[1] if y>q[3] else q[2])); lo,hi=(m,hi) if o else (lo,m)
    return (lo+hi)/2
def crest(F,P,S,mat,z0,pts=10,w=.030,th=.008,ink=.0012,a0=.9,back=2.2):
    """A stripe from the forehead over the crown to the nape."""
    c=[];n=[]
    for x in np.linspace(-a0,back,pts): e=pi/2+x; d=A(0,cos(e),sin(e)); c.append(S.o+S.R@(d*_hit(S,d))); n.append(S.R@d)
    return band3(F,c,n,w*P.b.hk,th,mat,ink)
