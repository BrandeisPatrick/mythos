"""The four heroes on the light bike, one frame each, in the bike's own coordinates (front = -Y, up = +Z, wheels at y -.86 and +.86).
   blender -b -t 3 -P ride.py -- out_dir [F D X R]     writes out_dir/fig/ride_<land>.bytes"""
import bpy,sys,os
here=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[here,os.path.dirname(here),os.path.join(os.path.dirname(here),'figures')]
ARGS=sys.argv[sys.argv.index('--')+1:]; OUT=ARGS[0]; LANDS=ARGS[1:] or list('FDXR'); sys.argv=sys.argv[:sys.argv.index('--')+1]+[OUT]
import make # only its helpers: no people are named
import figures,lib,colours,core
from gear import *
from gear import _hit
figures.OUT=OUT+'/fig'
B=Body(H=1.78,leg=1.02,wide=1.0)
def crouch(b,hips=46,chest=80,nod=10):
    """The rider looks to +Y here; turned round at the end."""
    feet={k:dict(at=(k*.214,-.205,.376),pitch=-21,toe=0,out=4,pole=(k*.34,1.,.28)) for k in SIDES}; bar=lambda k:A(k*.300,.545,.851); d=lambda k:nrm(A(-k*.16,.93,-.20)); arms={}
    for k in SIDES: th=A(-k,-.16,0); pn=-k*np.cross(d(k),nrm(th)); arms[k]={'to':bar(k)-d(k)*.080*b.q-pn*.034*b.q,'in':'room','pole':(k*.95,.55,-.30),'dir':d(k),'thumb':th,'hand':((74,84,50),(76,86,50),(78,88,50),(80,90,50),(30,48,40)),'fore':.02}
    P=pose(b,dict(p=0,root=(0,-.215,.880),hips=(0,hips,0),chest=(0,chest,0),head=(0,nod,0),feet=feet,arms=arms,breath=0)); P.loop='ride'; P.i=0; P.n=1; P.sec=1; return P
WET=lambda P: lambda h,a: .004*np.cos(3*a+.8)*bell(h/P.b.tq,.13,.04)+.003*np.cos(4*a)*bell(h/P.b.tq,.25,.05)
def top(P,e=.010,hem=0.): return trunk(P,((-.12,e+hem),(-.02,e+hem),(.06,e+hem*.3),(.14,e*1.2),(.2,e*1.1),(.33,e),(.46,e*.8),(.52,e),(.57,e*1.2)),fold=WET(P))
def body(F,P,S,mat,lo=.02,n=20): shell(F,S,[lo,lo+.03,.085,.13,.175,.225,.28,.335,.39,.44,.48,.52],mat,P.b.tq,n)
def knees(F,L,mat,rim=None):
    for k in SIDES: F.panel(L[k].at,lambda s,t:(1.99+.20*s,.95*t),.004,.014,mat,.0022,(4,5),.45); rim and F.ring(L[k],[2.20,2.205,2.25,2.255],[-.002,.006,.006,-.002],rim,.0010,10)
def boots(F,P,L,mat,sole,bands,shaft_=None,lace=None,u0=2.30):
    if shaft_: shaft(F,L,shaft_,2.97,u0,.006,n=12)
    for k in SIDES:
        shoe(F,P,k,'boot',mat,sole,lace=lace,n=12)
        for u,w,m,l in bands: F.ring(L[k],[u-.005,u,u+w,u+w+.005],[-.002,l,l,-.002],m,.0014,12)
def elbow(F,U,mat,u=1.99,w=.9): [F.panel(U[k].at,lambda s,t:(u+.19*s,pi+w*t),.004,.012,mat,.0020,(4,4),.45) for k in SIDES]
# ------------------------------------------------------------ Freedom
def F_(F,P):
    b=P.b; t=b.tq; hk=b.hk; L=legs(P,'slim',.004,fold=.007); trousers(F,P,'white',L,2.95,n=13); knees(F,L,'dark','jade'); boots(F,P,L,'white','dark',((2.48,.13,'dark',.010),(2.53,.035,'mint',.013),(2.68,.09,'jade',.011)))
    for k in SIDES: F.line(L[k].at,[(u,1.57) for u in np.linspace(.95,1.8,8)],.007,'jade',0,.002,4); F.line(L[k].at,[(u,1.80) for u in np.linspace(1.0,1.75,7)],.003,'grey',0,.002,3)
    S=top(P); body(F,P,S,'white'); F.ring(S,[.030*t,.034*t,.082*t,.086*t],[-.003,.008,.008,-.003],'dark',.0022,20); F.panel(S.at,lambda u,v:((.058+.022*u)*t,pi+.22*v),.008,.007,'lime',.0014,(2,3),.1)
    for k in SIDES:
        F.panel(S.at,lambda u,v:((.270+.180*u)*t,pi+k*(.66+.10*u*u+(.30+.05*u)*v)),.002,.007,'jade',.0020,(7,4),.12); F.line(S.at,[((.270+.178*u)*t,pi+k*(.66+.10*u*u-(.30+.05*u)*1.06)) for u in np.linspace(-1,1,9)],.005,'lime',0,.007,4); F.line(S.at,[((.43-.045*i)*t,pi+k*(.10+.13*i)) for i in range(3)],.0045,'dark',0,.004,4)
        F.panel(S.at,lambda u,v:((.28+.09*u)*t,k*(1.45+.20*v)),.002,.006,'grey',.0012,(3,3),.2)
    F.line(S.at,[(h*t,pi) for h in np.linspace(.10,.49,9)],.004,'dark',0,.003,3)
    for i,(h,w) in enumerate(((.400,.16),(.345,.145),(.290,.13),(.235,.115))): F.panel(S.at,lambda u,v:((h+.019*u)*t-.010*abs(v),pi+w*v),.003,.011,'dark',.0018,(3,3),.1); F.panel(S.at,lambda u,v:((h+.005*u)*t-.010*abs(v),pi+w*.6*v),.013,.004,'mint' if i<3 else 'lime',0,(2,3),.0)
    for h,m in ((.40,'jade'),(.375,'lime')): strap(F,S.at,[((h+.05)*t,-1.0),(h*t,-.45),((h-.05)*t,0),(h*t,.45),((h+.05)*t,1.0)],.018,.004,m,.0008,.002,1)
    zipper(F,S,t,'dark',.10,.50); collar(F,S,t,'white',.49,.57,gap=.3,lining='dark'); U=arms(P,'coat',-.002,fold=.006); sleeves(F,P,'white',U,2.93,n=13); elbow(F,U,'dark')
    for k in SIDES: F.ring(U[k],[.66,.67,.74,.75],[-.002,.007,.007,-.002],'lime',.0014,13); F.ring(U[k],[.75,.76,1.30,1.31],[-.002,.005,.005,-.002],'petrol',.0018,13); F.ring(U[k],[1.31,1.32,1.48,1.49],[-.002,.007,.007,-.002],'jade',.0016,13); F.ring(U[k],[2.44,2.45,2.72,2.73],[-.002,.009,.009,-.002],'jade',.0018,13); F.ring(U[k],[2.73,2.735,2.78,2.785],[-.002,.007,.007,-.002],'lime',.0010,13)
    creases(F,L,U,S,t,mat='white*',legm='white*'); hands(F,P,'dark',cuff='grey'); neck(F,P,'dark'); H=headset(P,HELM); shell(F,H,[r[0] for r in HELM],'white',hk,24,.0036)
    F.panel(H.at,lambda u,v:((.012+.060*u-.014*(1-v*v)*(u<0)+.010*v*v)*hk,1.42*v),.001,.008,'dark',.002,(4,11),.10); F.panel(H.at,lambda u,v:((.014+.041*u+.008*v*v)*hk,1.30*v),.009,.005,'mint',.0008,(3,11),.16); F.panel(H.at,lambda u,v:((.020+.026*u)*hk,-.62+.07*v+.10*u),.0145,.002,'shine',0,(2,2),.0); F.panel(H.at,lambda u,v:((-.088+.014*u)*hk,.34*v),.001,.006,'dark',.001,(2,4),.3)
    ear(F,P,.004,1.66,H,.042,'dark','jade',.020); crest(F,P,H,'jade',0); o=H.at(.0,pi,0.); n_=P.Rh@A(0,-1,.1); F.disc(o-n_*.004,n_,.036*hk,.016,'mint',.0016,12); F.line(H.at,[((.055+.012*cos(a*1.6))*hk,pi+a) for a in np.linspace(-.75,.75,8)],.006,'dark',0,.003,4)
# ------------------------------------------------------------ Dominance
def D_(F,P):
    b=P.b; t=b.tq; hk=b.hk; L=legs(P,'slim',.003,fold=.006); trousers(F,P,'coal',L,2.95,n=13); knees(F,L,'dark','gold'); boots(F,P,L,'coal','dark',((2.33,.07,'gold',.014),(2.46,.07,'gold',.014),(2.66,.08,'gold',.012)),'dark',u0=2.30)
    S=top(P,.012,.022); body(F,P,S,'ivory',-.050); F.line(S.at,[(-.045*t,a) for a in np.arange(17)*T2/16],.006,'gold',0,.002,4); F.ring(S,[.058*t,.062*t,.126*t,.130*t],[-.003,.009,.009,-.003],'dark',.0022,20); [F.ring(S,[h*t,(h+.003)*t,(h+.014)*t,(h+.017)*t],[-.002,.014,.014,-.002],'gold',.0012,20) for h in (.050,.122)]
    o=S.at(.094*t,pi,.010); n_=nrm(S.at(.094*t,pi,.04)-o); R=frame_of(n_,P.Rp[:,2]); F.loft([[o+R@A(x*s,y*s,z) for x,y in ((.030,0),(0,.034),(-.030,0),(0,-.034))] for z,s in ((-.004,1),(.008,1),(.010,.66))],'gold',.0014); F.loft([[o+R@A(x,y,z) for x,y in ((.018*s,0),(0,.021*s),(-.018*s,0),(0,-.021*s))] for z,s in ((.006,1),(.016,.55))],'purple',.0008)
    for k in SIDES:
        F.line(S.at,[(h*t,pi+k*(.52+.28*(h-.12))) for h in np.linspace(.14,.47,8)],.0045,'gold',0,.003,4); [F.bit(S.at(h*t,pi+k*.14,.006),S.spine(h*t)[1],(.018,.012,.018),'gold') for h in (.18,.25,.32)]; [F.ball(S.at(h*t,k*.24,.005),.0115,'gold',.0010,n=6,m=3) for h in (.20,.28,.36)]
    # the purple band across the chest and back with gold edges
    bandw=[(.49*t,-.95),(.42*t,-.55),(.32*t,0),(.22*t,.60),(.14*t,1.15)]; [strap(F,S.at,bandw,w,.005,m,.0012 if m=='gold' else .0008,l,2) for w,m,l in ((.044,'gold',.003),(.030,'purple',.007))]
    for i in range(2): pts=[S.at((.465-.02*i)*t,pi-1.05,.012),S.at((.37-.05*i)*t,pi-.62,.016),S.at((.36-.05*i)*t,pi-.25,.014),S.at((.43-.02*i)*t,pi+.06,.010)]; F.tube(cat(A(pts),np.linspace(0,3,10)),.0048,'gold',.0008,4,cap=(0,0))
    U=arms(P,'coat',.0,fold=.006); sleeves(F,P,'ivory',U,2.93,n=13); [F.ring(U[k],[1.34,1.35,1.60,1.61],[-.002,.011,.011,-.002],'gold',.0020,13) for k in SIDES]; [(F.ring(U[k],[2.36,2.37,2.43,2.44],[-.002,.011,.011,-.002],'gold',.0012,13),F.ring(U[k],[2.44,2.45,2.60,2.61],[-.002,.008,.008,-.002],'dark',.0014,13),F.ring(U[k],[2.61,2.62,2.76,2.77],[-.002,.012,.012,-.002],'gold',.0014,13)) for k in SIDES]
    # the big gold shoulder on the left, a knob on the right
    k=-1; rr=lambda u0,u1,l,m: F.loft(U[k].at(A([u0,u0+.02,(u0+u1)/2,u1-.03,u1])[:,None],(np.arange(14)*T2/14)[None,:],A([l*.4,l,l*1.15,l,-.002])[:,None]),m,.0024,cap=(1,0)); rr(.30,.74,.020,'gold'); rr(.72,1.00,.016,'ivory'); rr(.98,1.24,.014,'gold'); F.ball(U[1].at(.42,1.57,.020),.032,'gold',.0020,n=9,m=4); o=S.at(.43*t,-.60,.012); F.disc(o,nrm(S.at(.43*t,-.60,.1)-o),.026,.010,'gold',.0012,10); F.ball(o+nrm(S.at(.43*t,-.60,.1)-o)*.010,.011,'purple',.0008,n=6,m=3)
    elbow(F,U,'white'); creases(F,L,U,S,t,mat='ivory*',legm='coal*',armm='ivory*'); hands(F,P,'dark',cuff='dark'); collar(F,S,t,'ivory',.49,.60,gap=.22,lining='purple',lift=(.006,.026)); nn=S.at(.595*t,np.linspace(.22,T2-.22,15),.026); F.tube(nn,.0060,'gold',.0010,4)
    neck(F,P,'void'); H=skull(F,P,'void',16); F.line(H.at,[(z*hk,0) for z in (-.10,-.05,0,.04)],.005,'gold',0,.004,4); hair(F,P,H,'hair',-.100,.060,1.15,13,.034,.0018,curl=.030)
    C=headset(P,[(.044,.104,.110,.120,0),(.052,.110,.118,.126,0),(.078,.112,.120,.128,0),(.088,.118,.126,.136,0),(.110,.146,.150,.166,-.006),(.136,.140,.142,.162,-.008),(.150,.100,.104,.120,-.010),(.154,.02,.02,.024,-.010)]); shell(F,C,[.044,.052,.078,.088,.110,.136,.150,.154],lambda i,j:'ivory',hk,22,.0034) if 0 else shell(F,C,[.044,.052,.078,.088,.110,.136,.150,.154],'ivory',hk,22,.0034); F.ring(C,[.046*hk,.048*hk,.080*hk,.082*hk],[-.002,.006,.006,-.002],'dark',.0016,22); F.ring(C,[.040*hk,.042*hk,.050*hk,.052*hk],[-.002,.009,.009,-.002],'gold',.0010,22)
    brim(F,P,C,.046,np.linspace(-1.25,1.25,13),[-.004,.078],'dark',.0026,.008,lambda a:-.026-.016*np.abs(np.sin(a))**2,'dark'); a=np.linspace(-1.25,1.25,13); rim_=C.at(.046*hk,a,.080*hk)+P.Rh[:,2]*((-.026-.016*np.abs(np.sin(a))**2)*hk)[:,None]; F.tube(rim_,.0055,'gold',.0008,4)
# ------------------------------------------------------------ Resistance
def X_(F,P):
    b=P.b; t=b.tq; hk=b.hk; q=b.q; L=legs(P,'work',-.004,fold=.008); trousers(F,P,'coat',L,2.60,n=13); knees(F,L,'black'); [(F.ring(L[k],[1.34,1.35,1.47,1.48],[-.002,.008,.008,-.002],'black',.0016,13),F.buckle(L[k].at(1.41,1.57,.014),frame_of(nrm(L[k].at(1.41,1.57,.05)-L[k].at(1.41,1.57,0)),P.knee[k]-P.hip[k])@A([[1,0,0],[0,0,1],[0,1,0]]).T,.022,.022,.006,'steel'),F.ring(L[k],[2.22,2.23,2.28,2.29],[-.002,.007,.007,-.002],'trim',.0010,13)) for k in SIDES]
    boots(F,P,L,'black','coat',((2.44,.07,'trim',.016),(2.66,.07,'trim',.014)),'black','bone',u0=2.36)
    S=top(P,.014,.018); body(F,P,S,'coat',-.045); F.ring(S,[-.050*t,-.046*t,-.020*t,-.016*t],[-.003,.006,.006,-.003],'black',.0014,20); F.ring(S,[.050*t,.054*t,.106*t,.110*t],[-.003,.009,.009,-.003],'black',.0022,20); F.panel(S.at,lambda u,v:((.080+.024*u)*t,pi+.50+.14*v),.009,.006,'steel',.0012,(2,2),.1)
    for k in SIDES: strap(F,S.at,[(.14*t,pi-k*.95),(.26*t,pi-k*.45),(.36*t,pi),(.45*t,pi+k*.55),(.49*t,pi+k*1.1),(.47*t,k*1.0+ (0 if k<0 else 0)),(.36*t,k*.55),(.22*t,k*.75),(.12*t,k*1.05)][:5],.026,.006,'black',.0014,.004,2)
    pocket(F,lambda h,a,l:S.at(h,a,np.asarray(l)+.004),.20*t,pi-.55,.032*t,.20,.002,'coat','black'); F.line(S.at,[(h*t,0) for h in np.linspace(.12,.48,7)],.004,'steel',0,.003,3); creases(F,L,None,S,t,mat='coat*',legm='coat*')
    U=arms(P,'coat',.004,fold=.008); sleeves(F,P,'coat',U,1.84,n=13,us=[0,.3,.6,.9,1.2,1.45,1.62]); [(F.ring(U[k],[1.60,1.61,1.86,1.87],[-.002,.014,.014,-.006],'trim',.0020,13),F.ring(U[k],[1.30,1.31,1.36,1.37],[-.002,.006,.006,-.002],'black',.0010,13)) for k in SIDES]; W=arms(P,'slim',.0,fold=.002); [F.loft(W[k].at(A([1.80,1.94,2.05,2.25,2.5,2.66,2.80])[:,None],(np.arange(11)*T2/11)[None,:]),'skin',.0026) for k in SIDES]; [F.ring(W[k],[2.56,2.57,2.95,2.96],[-.002,.010,.012,-.002],'purple',.0018,12) for k in SIDES]; hands(F,P,'black',cuff='purple')
    cowl(F,S,t,'violet',.450,.565,.036,16,.0030,.010,.3,mat2=None); head_=dict(peak=.034,tip=.10); skull(F,P,'void',12); H=headset(P,[(z,x,f,k_,y) for z,x,f,k_,y in SKULL]); maskcloth(F,P,H,'black',fold='line'); goggles(F,P,H,'glass','trim','black'); hood(F,P,'black','purple',void='void',trim='coat',n=20,peak=.046,tip=.085)
    # the scarf flies behind: two long ends; the black feathers of the right shoulder are laid back by the wind
    o=S.at(.49*t,pi-.35,.040)
    for i,(l,x,z,w) in enumerate(((.88,.13,.10,.070),(.64,.26,-.03,.055))):
        G=[]
        for u in np.linspace(0,1,14): f=radians(28+44*u+16*sin(6*u+i)); e=w*(.55+.60*u); G.append([o+A(x*u+.035*sin(5.2*u+i)*u+s*e*cos(f),-l*u+.02*s*u,.05*sin(pi*min(1,u*1.6))+z*u+.050*sin(7.5*u+1.2*i)*u**.7+s*e*sin(f)) for s in (-1,-.33,.33,1)])
        F.sheet(G,'violet' if i==0 else 'purple',.0028,.007,'purple')
    side=nrm(A(.62,-.05,.78))
    for row,(m_,l0,l1,w) in enumerate(((9,.33,.12,.046),(6,.20,.06,.042))):
        for j in range(m_):
            u=j/(m_-1); r0=lerp(S.at((.45+.02*row)*t,pi-.80-.1*row,.016+.012*row),U[1].at(.95-.3*row,2.0,.010+.012*row),u); l=l0+l1*sin(pi*(.15+.75*u)); d=nrm(A(.16+.16*u,-1,.44-.66*u)); nr=nrm(side-d*np.dot(side,d)); up=nrm(np.cross(nr,d)); feather(F,r0,r0+d*l*.5+up*.030*(1-2*u)+nr*.022,r0+d*l,nr,w,('black','coat','black')[(j+row)%3],.0024,.010,7)
# ------------------------------------------------------------ Sacred
def R_(F,P):
    b=P.b; t=b.tq; hk=b.hk; q=b.q; L=legs(P,'slim',.004,fold=.006); trousers(F,P,'white',L,2.95,n=13); knees(F,L,'blue','gold'); boots(F,P,L,'white','blue',((2.33,.05,'gold',.014),(2.42,.10,'blue',.011),(2.56,.05,'gold',.014),(2.70,.06,'gold',.011)))
    for k in SIDES: F.line(L[k].at,[(u,1.57) for u in (2.58,2.72,2.90)],.005,'gold',0,.012,4)
    S=top(P,.012,.022); body(F,P,S,'sky',-.050); F.line(S.at,[(-.045*t,a) for a in np.arange(17)*T2/16],.005,'gold',0,.002,4); F.ring(S,[.050*t,.054*t,.120*t,.124*t],[-.003,.009,.009,-.003],'blue',.0022,20); [F.ring(S,[h*t,(h+.003)*t,(h+.012)*t,(h+.015)*t],[-.002,.013,.013,-.002],'gold',.0010,20) for h in (.044,.117)]; o=S.at(.086*t,pi,.010); n_=nrm(S.at(.086*t,pi,.04)-o); R=frame_of(n_,P.Rp[:,2]); F.loft([[o+R@A(x*s,y*s,z) for x,y in ((.032,0),(0,.032),(-.032,0),(0,-.032))] for z,s in ((-.004,1),(.008,1),(.010,.62))],'gold',.0014); F.loft([[o+R@A(x,y,z) for x,y in ((.017*s,0),(0,.017*s),(-.017*s,0),(0,-.017*s))] for z,s in ((.006,1),(.015,.55))],'blue',.0008)
    for k in SIDES: F.line(S.at,[(h*t,pi+k*(.42+.5*(h-.12))) for h in np.linspace(.13,.33,5)],.005,'white',0,.003,4); strap(F,S.at,[(.50*t,k*.85),(.43*t,k*.50),(.36*t,k*.10)],.016,.006,'gold',.0010,.003,2)
    o=S.at(.345*t,0,.008); sun(F,o,nrm(S.at(.345*t,0,.1)-o),P.Rc[:,2],.040); U=arms(P,'coat',.0,fold=.005); sleeves(F,P,'white',U,2.93,n=13); [F.loft(U[k].at(A([.05,.30,.55,.74,.74])[:,None],(np.arange(13)*T2/13)[None,:],A([.004,.008,.009,.009,-.002])[:,None]),'sky',.0024) for k in SIDES]; [F.ring(U[k],[1.02,1.03,1.32,1.33],[-.002,.007,.007,-.002],'sky',.0018,13) for k in SIDES]; [(F.ring(U[k],[1.40,1.41,1.62,1.63],[-.002,.014,.014,-.002],'gold',.0020,13),F.ring(U[k],[2.52,2.53,2.74,2.75],[-.002,.012,.012,-.002],'gold',.0016,13)) for k in SIDES]; creases(F,L,U,S,t,mat='sky*',legm='white*',armm='white*'); hands(F,P,'blue',cuff='blue')
    # the white shoulder cape: in front it lies close, behind it lifts in the wind
    a=np.linspace(.9,T2-.9,15); G=[]
    for i in range(7): u=i/6; bk=((1-np.cos(a))/2)**1.5; h=(.53-.25*u)*t-(.075*u*u*np.exp(-((a-pi)/.45)**2))*t; G.append(S.at(h,a,.014+.018*u+.020*u*bk*ss(.2,1,u))+A(0,0,1)*(.018*u**3*bk)[:,None])
    caps=[(P.sh[k],P.el[k],.082*q,.066*q) for k in SIDES]; G=pushout(A(G),caps,.016); F.sheet(G,'white',.0030,.008,'pale'); F.tube(G[-1],.0065,'gold',.0012,5); o=(G[3][7]+G[4][7])/2; n_=nrm(np.cross(G[3][8]-G[3][6],G[5][7]-G[2][7])); n_=n_ if n_[2]>0 else -n_; sun(F,o+n_*.010,n_,A(0,1,.2),.070,'gold','gold',.012,10,.62); F.ball(o+n_*.020,(.030,.030,.030),'gold',.0014,n=9,m=4)
    cowl(F,S,t,'white',.475,.585,.030,14,.0028,.006,.3); head_=None; skull(F,P,'void',12); hood(F,P,'white','pale',void='void',trim='gold',n=20,peak=.046,tip=.085,seam='gold'); wings(F,P,'white','pale','gold',n=6); at=inhead(P)
    for k in SIDES: [feather(F,at(k*.136,.040,-.020+.026*i),at(k*.178,-.040,.030+.040*i),at(k*(.160+.010*i),-.150-.012*i,.050+.062*i),P.Rh@A(k,.2,0),(.030-.003*i)*hk,'white' if i%2==0 else 'pale',.0018,.007,5) for i in range(3)]; F.disc(at(k*.142,.040,-.018),P.Rh@A(k,0,0),.024*hk,.014,'gold',.0012,10)
TURN=np.diag([-1.,-1.,1.])
for l in LANDS:
    lib.fresh(); lib.MATS.clear(); figures.PALS.clear(); figures.PN.clear(); figures.COARSE[:]=[0,1]; lib.inkmat(colours.INK[l]); P=crouch(B); F=core.Fig(); dict(F=F_,D=D_,X=X_,R=R_)[l](F,P)
    for w,(V,fs,ids) in F.V.items(): V[:]=[v@TURN for v in V]
    print('RIDER',l,'triangles',F.n,'| hip',(P.hip[1]@TURN).round(3),'knee',(P.knee[1]@TURN).round(3),'shoulder',(P.sh[1]@TURN).round(3),'elbow',(P.el[1]@TURN).round(3),'wrist',(P.wr[1]@TURN).round(3),'head',(P.skull@TURN).round(3),'reach %.3f'%P.stretch); figures.write('ride_'+l,[figures.gather(make.collect('ride',F,l,colours.INK[l]))]); os.makedirs(OUT+'/blend',exist_ok=True); bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=OUT+'/blend/ride_%s.blend'%l,compress=True)
