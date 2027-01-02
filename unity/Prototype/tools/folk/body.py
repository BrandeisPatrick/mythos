"""Street people, the body: sizes, the walk, standing, sitting, arms and hands. Every movement is a function of a phase 0..1."""
from core import *
SIDES=(1,-1)
class Body:
    """H height with headgear off; wide across; leg longer or shorter legs; head bigger or smaller; belly; hunch in degrees."""
    def __init__(s,H=1.76,wide=1.,leg=1.,head=1.,belly=0.,hunch=0.,arm=1.,chest=1.,hips=1.,neck=1.):
        q=s.q=H/1.76; s.H=H; s.wide=wide; s.belly=belly; s.hunch=hunch; s.chest=chest; s.hips=hips; s.ha=.085*q; s.hj=.925*q*leg; l=(s.hj-s.ha)*1.006; s.thigh=.505*l; s.shin=.495*l; s.hk=head*(.55+.45*q); s.headh=.275*s.hk; s.tq=(H-s.hj-s.headh)/.56; s.hw=.088*q*(.5+.5*wide*hips); s.sw=.172*q*wide*(.5+.5*chest); s.ua=.283*q*arm; s.fa=.252*q*arm; s.foot=q*(.9+.1*wide); s.neck=neck
    def rows(s,breath=0.,ease=0.):
        """The bare trunk: height over the hip joints, half width, front, back, forward."""
        w=s.wide*s.q; t=s.tq; hp=s.hips; ch=s.chest; b=s.belly; e=ease
        R=[(-.115,.05,.045,.05,0),(-.075,.128*hp,.082,.10*hp,-.008),(-.01,.168*hp,.100,.124*hp,-.012),(.05,.163*hp,.100+b*.5,.114*hp,-.008),(.11,.145*(.5+.5*hp),.097+b*.9,.100,0),(.17,.136,.097+b,.094,.003),(.24,.145*(.5+.5*ch),.104+b*.7,.100,.005),(.32,.163*ch,.115*ch+b*.3+breath*.6,.110,.002),(.39,.171*ch,.112*ch+breath,.115,-.007),(.44,.163*ch,.098+breath*.6,.110,-.014),(.485,.128,.076,.092,-.020),(.52,.086,.060,.074,-.020),(.56,.060*s.neck,.054*s.neck,.060*s.neck,-.014),(.66,.056*s.neck,.054*s.neck,.056*s.neck,-.004)]
        return [(h*t,x*w+e,f*(.35+.65*w)+e,k*(.35+.65*w)+e,y) for h,x,f,k,y in R]
class Pose: pass
HANDS=dict(loose=((22,28,18),(26,32,20),(30,34,22),(34,36,24),(12,18,14)),flat=((4,8,6),(3,7,5),(4,8,6),(8,10,8),(4,8,8)),fist=((78,92,55),(80,95,55),(82,95,55),(84,95,55),(30,42,40)),hold=((58,70,42),(60,74,44),(62,76,46),(66,78,48),(18,34,34)),point=((3,6,4),(74,90,50),(78,92,52),(80,92,52),(28,40,36)),open=((10,14,8),(8,14,8),(14,20,10),(22,24,14),(0,6,6)),cup=((30,34,20),(32,36,20),(34,38,22),(38,40,24),(8,20,16)))
def legik(H,N,a,b,pole):
    d=N-H; l=np.linalg.norm(d); u=d/l; m=min(l,(a+b)*.9995); x=(a*a-b*b+m*m)/(2*m); y=sqrt(max(0,a*a-x*x)); p=nrm(pole-u*np.dot(pole,u)); return H+u*x+p*y, l/(a+b)
def pose(b,spec):
    """spec: see walk() and still(). Gives every joint in the room."""
    P=Pose(); g=spec.get; P.b=b; P.p=g('p',0.); P.breath=g('breath',0.); P.root=A(g('root',(0,0,b.hj))); y,x,r=[radians(v) for v in g('hips',(0,0,0))]; P.Rp=rz(y)@rx(-x)@ry(r); y,x,r=[radians(v) for v in g('chest',(0,0,0))]; P.Rc=rz(y)@rx(-x-radians(b.hunch))@ry(r); P.spine=spine(P.root,P.Rp,P.Rc,.02*b.tq,.36*b.tq,.80); y,x,r=[radians(v) for v in g('head',(0,0,0))]; P.Rh=rz(y)@rx(-x)@ry(r)
    o,R=P.spine(.555*b.tq); hc=b.headh; P.neck=o+R@A(0,-.012,0); P.skull=P.neck+R@A(0,.012,.03)+P.Rh@A(0,.022+.018*b.hunch/20,.115)*b.hk; P.hip,P.knee,P.ankle,P.Rf,P.toe,P.hl={}, {}, {}, {}, {}, {}; P.stretch=0
    for k in SIDES:
        f=spec['feet'][k]; P.hip[k]=P.root+P.Rp@A(k*b.hw,-.004,-.005); P.ankle[k]=A(f['at']); P.Rf[k]=rz(radians(-k*f.get('out',6)))@rx(radians(f.get('pitch',0))); P.toe[k]=radians(f.get('toe',0)); fw=P.Rf[k]@Y; fw=nrm(A(fw[0],fw[1],0)) if abs(fw[2])<.95 else rz(radians(-k*f.get('out',6)))@Y; pole=A(f['pole']) if 'pole' in f else fw+A(k*.05,0,.0)
        if 'pole' not in f and g('sit'): pole=fw*.4+Z
        P.knee[k],q=legik(P.hip[k],P.ankle[k],b.thigh,b.shin,pole); P.stretch=max(P.stretch,q); u=nrm(P.knee[k]-P.hip[k]); v=nrm(P.ankle[k]-P.knee[k]); h=np.cross(v,u); h2=np.cross(u,pole); h2=nrm(h2); P.hl[k]=nrm(h+h2*.15)
    P.sh,P.el,P.wr,P.ha,P.hand,P.up={}, {}, {}, {}, {}, {}; lift=g('shrug',0.)+P.breath*.5
    for k in SIDES:
        a=spec['arms'][k]; o,R=P.spine(.455*b.tq); S=o+R@A(k*b.sw,-.016+a.get('fore',0),lift+a.get('up',0)); P.sh[k]=S
        if 'to' in a:
            t=A(a['to']); fr=a.get('in','chest'); W=o+R@(t*b.q) if fr=='chest' else P.root+P.Rp@(t*b.q) if fr=='hips' else t; d=W-S; l=np.linalg.norm(d); mx=(b.ua+b.fa)*.995
            if l>mx: W=S+d/l*mx
            E,_=legik(S,W,b.ua,b.fa,R@A(a.get('pole',(k*.7,-.5,-.6)))); u=nrm(E-S); v=nrm(W-E); pl=R@A(a.get('pole',(k*.7,-.5,-.6))); h=nrm(np.cross(u,v)+nrm(np.cross(pl,u))*.05)
        else:
            f,ab,tw,e=[radians(x) for x in a['fk']]; Q=R@ry(-k*ab)@rx(f)@rz(k*tw); E=S+Q@A(0,0,-b.ua); W=E+Q@rx(e)@A(0,0,-b.fa); h=Q@X; v=nrm(W-E)
        P.el[k]=E; P.wr[k]=W; P.ha[k]=h; P.up[k]=(o+R@A(k*(b.sw-.062*b.q),-.018+a.get('fore',0)*.5,.012+lift+a.get('up',0)*.8))
        d=A(a['dir']) if 'dir' in a else nrm(v*1.0+(R@A(a.get('bend',(0,0,0))))); d=nrm(R@d if a.get('dirin')=='chest' else d); fr=np.cross(h,v); th=A(a['thumb']) if 'thumb' in a else rot(d,radians(k*a.get('roll',20)))@fr; th=R@th if ('thumb' in a and a.get('dirin')=='chest') else th; th=nrm(th-d*np.dot(th,d)); P.hand[k]=dict(d=d,th=th,pn=-k*np.cross(d,th),c=a.get('hand','loose'),at=W)
    return P
def grip(P,k,z=.078,x=.030): h=P.hand[k]; return h['at']+h['d']*z*P.b.q+h['pn']*x*P.b.q
# ------------------------------------------------------------ the walk
PITCH=[(0,17),(.045,9),(.085,0),(.20,0),(.32,0),(.41,-9),(.50,-28),(.57,-46),(.62,-59),(.68,-64),(.76,-46),(.84,-16),(.91,7),(.96,15)]
def foot(b,p,st):
    """Ankle place in the room of the walker, pitch and toes. The sole sticks to the road: it goes back L metres in one round."""
    L=st['L']; f=b.foot; hb,yb,ha=-.058*f,.118*f,b.ha; on=.62; amp=st.get('roll',1.); ang=lambda p: loop(PITCH,p%1)*amp
    def ground(p):
        y=L*(st.get('front',.255)-p); t=ang(p) if p>=0 else ang(0); c,s=cos(radians(t)),sin(radians(t)); py=hb if t>0 else yb; u,v=-py,ha; return A(y+py+u*c-v*s,u*s+v*c),t
    if p<=on: q,t=ground(p); return q,t,max(0,-t)
    e=.002; a,_=ground(on); a0,_=ground(on-e); d0=(a-a0)/e; z,_=ground(0.); z1,_=ground(e); d1=(z1-z)/e; w=1-on; s=(p-on)/w; q=(2*s**3-3*s**2+1)*a+(s**3-2*s**2+s)*w*d0*A(1,.55)+(-2*s**3+3*s**2)*z+(s**3-s**2)*w*d1*A(.8,1); q=q+A(0,st.get('lift',.026)*sin(pi*s)**2)*b.q; t=ang(p); toe=57*amp*(1-ss(0,.30,s))
    c,sn=cos(radians(t)),sin(radians(t)); low=min(q[1]+u*sn+v*c for u,v in ((hb,-ha),(yb,-ha),(.118*f+.065*f*cos(radians(toe)),-ha+.004+.065*f*sin(radians(toe)))))
    want=.013*ss(0,.12,s)*(1-ss(.90,1.,s))
    if low<want: q=q+A(0,want-low)
    return q,t,toe
def walk(b,p,st):
    """p: phase, right heel touches at 0. st: L metres a round, T seconds, and the character of the walk."""
    g=st.get; w=T2*p; amp=g('L',1.3)/(1.3*b.q); feet={}
    for k in SIDES: q,t,toe=foot(b,(p+(0 if k==1 else .5))%1,st); feet[k]=dict(at=(k*g('track',.072)*b.q,q[0],q[1]),pitch=t,toe=toe,out=g('out',6))
    bob=g('bob',.022)*b.q; yaw=g('yaw',6.5)*amp; lst=g('list',3.6); sway=g('sway',.020)*b.q
    root=(sway*cos(w-.3*T2),g('fwd',0.),b.hj-g('sink',.028)*b.q-bob*cos(2*(w-.055*T2))); hips=(yaw*cos(w-.1),g('tuck',2.),-lst*cos(w-.2*T2)); ch=(-g('twist',7.)*amp*cos(w-.35),g('lean',3.)+1.2*cos(2*w-.6),lst*.35*cos(w-.24*T2)+g('roll2',0)*sin(w)); head=(g('look',0)-1.2*cos(w-.6),g('nod',1.)-1.1*cos(2*w-1.2),-.8*cos(w-.3*T2)); arms={}
    for k in SIDES:
        q=w if k==1 else w+pi; sw=g('swing',21.)*amp; f=g('carry',2.)-sw*cos(q-.30); e=g('elbow',15.)+g('elbow2',9.)*(1-cos(q-.75)); arms[k]=dict(fk=(f,g('abd',9.),g('tw',16.),e),bend=(0,-.10*sin(q-.6),0),roll=g('handroll',24.),hand='loose')
    return dict(p=p,root=root,hips=hips,chest=ch,head=head,feet=feet,arms=arms,breath=.003*sin(w))
def still(b,p,st=None,seat=None):
    """Standing: two breaths and one shift of the weight in a round."""
    st=st or {}; g=st.get; w=T2*p; B=.5-.5*cos(2*w); sh=g('shift',.036)*sin(w)+g('lean0',0.); feet={k:dict(at=(k*g('stance',.118)*b.q,k*g('stagger',.05)*b.q,b.ha),pitch=0,toe=0,out=g('out',13)) for k in SIDES}
    root=(sh*b.q,-.010+.004*cos(w),b.hj-.016*b.q-abs(sh)*.10); arms={k:dict(fk=(g('carry',0)-2+2.2*B+1.5*k*sin(w),g('abd',9)+1.5*B,g('tw',20),g('elbow',15)+3*B),roll=24,hand='loose') for k in SIDES}
    return dict(p=p,root=root,hips=(3.5*sin(w),1,-4.6*sin(w)*g('tilt',1.)),chest=(-4*sin(w+.4),g('lean',1.)-1.8*B,3.4*sin(w)),head=(g('look',17)*sin(w+1.1),g('nod',0)+1.5*cos(2*w-.5),1.5*sin(w)),feet=feet,arms=arms,breath=.007*B,shrug=.004*B)
def sit(b,p,seat=.46,st=None):
    st=st or {}; g=st.get; w=T2*p; B=.5-.5*cos(2*w); feet={k:dict(at=(k*g('stance',.11)*b.q,g('reach',.40)*b.q+(k*g('stagger',.03)),b.ha),pitch=0,toe=0,out=g('out',10)) for k in SIDES}
    arms={k:dict(to=(k*.10,.30,-.30+.004*B),pole=(k*.9,-.5,-.5),roll=70,hand='loose') for k in SIDES}
    return dict(p=p,sit=1,root=(.006*sin(w),0,seat+.105*b.q),hips=(0,g('tuck',-9),0),chest=(2*sin(w),g('lean',7)-1.8*B,1.5*sin(w)),head=(g('look',10)*sin(w+.8),g('nod',3)+1.5*cos(2*w),1.5*sin(w)),feet=feet,arms=arms,breath=.007*B,shrug=.004*B)
def level(b,fn,n,top=.993):
    """Lower the hips until no leg is pulled straight; same amount in the whole loop."""
    d=0
    for _ in range(40):
        m=0
        for i in range(n):
            s=fn(i/n); r=s['root']; s['root']=(r[0],r[1],r[2]-d); m=max(m,pose(b,s).stretch)
        if m<=top: break
        d+=.004
    return d
# ------------------------------------------------------------ gestures
def _hand(c): return c if not isinstance(c,str) else HANDS[c]
def mixhand(a,b,t): a,b=_hand(a),_hand(b); return tuple(tuple(lerp(x,y,t) for x,y in zip(u,v)) for u,v in zip(a,b))
def cycle(keys,p):
    """Smooth way through (phase, tuple) pairs and back to the start."""
    n=len(keys[0][1]); return tuple(loop([(k[0],k[1][i]) for k in keys],p) for i in range(n))
def handat(keys,p):
    k=sorted(keys,key=lambda x:x[0]); i=max([j for j,x in enumerate(k) if x[0]<=p] or [len(k)-1]); a,b=k[i],k[(i+1)%len(k)]; d=(b[0]-a[0])%1 or 1; t=float(ss(0,1,((p-a[0])%1)/d)); return mixhand(a[1],b[1],t)
def fkarm(keys,p,hands=None,**kw):
    """keys: (phase,(forward, away, inward turn, elbow, roll))"""
    f,a,t,e,r=cycle(keys,p); return dict(fk=(f,a,t,e),roll=r,hand=handat(hands,p) if hands else 'loose',**kw)
def toarm(keys,p,hands=None,**kw): return dict(to=cycle(keys,p),hand=handat(hands,p) if isinstance(hands,list) else (hands or 'loose'),**kw)
def cane(b,p,L,k=1,x=.27,reach=.25,top=.80,lift=.05):
    """A stick that goes with the other leg: its tip stands still on the road. Returns tip and grip."""
    q=(p+(.5 if k==1 else 0))%1; on=.62
    if q<=on: y=L*(reach-q)+.10; z=0.
    else: s=(q-on)/(1-on); y0=L*(reach-on)+.10; y1=L*reach+.10; d=-L*(1-on); y=(2*s**3-3*s**2+1)*y0+(s**3-2*s**2+s)*d+(-2*s**3+3*s**2)*y1+(s**3-s**2)*d; z=lift*sin(pi*s)
    tip=A(k*x*b.q,y,z); hand=A(k*(x-.03)*b.q,.16*b.q+.42*(y-.10),0); hand[2]=sqrt(max(.01,(top*b.q)**2-(hand[1]-y)**2)) if z<=0 else sqrt(max(.01,(top*b.q)**2-(hand[1]-y)**2))+z*.8; return tip,hand
