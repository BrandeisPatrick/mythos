"""The people of the Sacred: robes, hoods, two wings folded over the face."""
from gear import *
SLV=[.0,.35,.7,1.05,1.45,1.82,1.95,2.05,2.25,2.5]
def legsand(F,P,mat='white',shoe_='white',sole='blue',band_='gold',us=None):
    L=legs(P,'slim',.0,fold=.004); trousers(F,P,mat,L,2.97,n=9,us=us or [1.7,1.84,1.94,2.04,2.16,2.45,2.75]); [(shoe(F,P,k,'soft',shoe_,sole),F.ring(L[k],[2.80,2.81,2.90,2.91],[-.002,.010,.010,-.002],band_,.0012,9)) for k in SIDES]; return L
def head(F,P,mat='white',lining='pale',trim='gold',n=16,big=1.,peak=.046,tip=.045,mat2='pale',tall=1.,gem='blue',num=5,seam='gold',**kw):
    skull(F,P,'void',10); hood(F,P,mat,lining,void='void',trim=trim,n=n,big=big,peak=peak,tip=tip,seam=seam,**kw); wings(F,P,'white',mat2,'gold',n=num,tall=tall,gem=gem)
class Pilgrim:
    """A long robe, a hood, the sun on the back."""
    key='R_0'; name='pilgrim'; body=dict(H=1.74,wide=.98); gait=dict(L=1.10,T=1.10,swing=12,lean=3,elbow=16,bob=.016,out=5,abd=10); loops=dict(walk=1.1,idle=5.2,talk=4.4)
    def spec(s,b,loop,p):
        w=T2*p
        if loop=='walk': return walk(b,p,s.gait)
        q=still(b,p,dict(shift=.024 if loop=='idle' else .016,look=14 if loop=='idle' else 7,stance=.095,nod=4))
        fold=lambda k: dict(to=(k*.075,.225,-.205+.005*cos(2*w)),pole=(k*1.,-.5,-.7),dir=(-k*.78,.25,.45),thumb=(0,.1,1),dirin='chest',hand='flat')
        if loop=='idle':
            for k in SIDES: q['arms'][k]=fold(k)
        else: # opens the arms in welcome
            u=float(ss(.06,.30,p)*(1-ss(.60,.88,p)))
            for k in SIDES: q['arms'][k]=dict(to=(k*lerp(.075,.300,u),lerp(.225,.300,u),lerp(-.205,-.135,u)+.02*sin(2*w)*u),pole=(k*1.,-.5,-.7),dir=tuple(nrm(lerp(A(-k*.78,.25,.45),A(k*.45,.72,.25),u))),thumb=tuple(nrm(lerp(A(0,.1,1),A(k*.8,-.2,.35),u))),dirin='chest',hand=mixhand('flat','open',u))
            y,x,r=q['head']; q['head']=(y,x-7*u,r); y,x,r=q['chest']; q['chest']=(y,x-3*u,r)
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.030),(.06,.026),(.14,.018),(.2,.018),(.33,.022),(.46,.016),(.52,.016),(.57,.018)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; return dict(robe=skirted(Ps,s.top,lambda P:legcaps(P,(.104,.086,.074),foot=.080),sec,1.10 if wk else 0,loop=True,goal=lambda P,S:skirt_goal(P,S,.11,b.hj+.11*b.tq-.085,(.262,.265),7,16,lift=.003,back=.02),hz=1.35,damp=.32,drag=.6 if wk else 0,gust=None if wk else breeze(.3)))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; w=T2*P.p; legsand(F,P); S=s.top(P); shell(F,S,[.08,.13,.19,.26,.33,.40,.46,.53],'white',t,16); g=finer(cloth['robe'],8,22,True); g=folds(g,7,.012,.2); g=clear(g,legcaps(P,(.104,.086,.074),foot=.080),.010); robe(F,g,'white','sky','pale'); rimline(F,g[-2],'gold')
        F.panel(S.at,lambda u,v:((.31+.155*u)*t,.27*v),.003,.006,'sky',.0014,(5,3),.0); sash(F,S,P,t,.135,'blue',a=.42,w=.040,length=.50,sway=sin(w-.8))
        U=arms(P,'wide',-.004,fold=.005); sleeves(F,P,'white',U,2.72,open_='pale',us=SLV,rim='sky'); [F.ring(U[k],[2.47,2.48,2.52,2.53],[-.001,.006,.006,-.001],'gold',.0010,10) for k in SIDES]; W=arms(P,'slim',.0,fold=.002); [F.loft(W[k].at(A([2.3,2.6,2.98])[:,None],(np.arange(8)*T2/8)[None,:]),'pale',.0022) for k in SIDES]; hands(F,P,'blue',.95)
        m=mantle(F,P,S,t,'sky','blue',.345,point=.07); rimline(F,m[-1],'gold'); o,n_=on_cloth(m,3.6,10,.005); sun(F,o,n_,P.Rc[:,2],.056); o,n_=on_cloth(m,3.2,0,.005); sun(F,o,n_,P.Rc[:,2],.032)
        head(F,P)
class Gardener:
    """A short tunic, an apron, a round brimmed hat on the hood, a basket full of flowers."""
    key='R_1'; name='gardener'; coarse=(.0026,11); body=dict(H=1.68,wide=1.06,leg=.98,belly=.014,hips=1.06); gait=dict(L=1.16,T=1.00,swing=17,lean=2,elbow=16,abd=12,list=4.,out=9); loops=dict(walk=1.0,idle=4.8,work=3.8)
    BK=dict(to=(-.215,.185,-.235),pole=(-1,-.7,-.2),dir=(.30,.90,.30),thumb=(.85,-.3,.2),dirin='chest',hand='fist')
    def spec(s,b,loop,p):
        w=T2*p; B=dict(s.BK)
        if loop=='walk': q=walk(b,p,s.gait); B['to']=(-.215,.185,-.235+.008*cos(2*w)); q['arms'][-1]=B; return q
        q=still(b,p,dict(shift=.030 if loop=='idle' else .018,look=18 if loop=='idle' else 0,stance=.125,abd=12,out=14)); q['arms'][-1]=B
        if loop=='idle': q['arms'][1]=dict(to=(.285,.005,-.345+.005*cos(2*w)),pole=(1,-.35,.1),dir=(-.55,.35,-.75),thumb=(-.1,-.9,-.3),dirin='chest',hand='cup')
        else: # takes a flower, holds it out, puts it back
            q['arms'][1]=dict(to=cycle([(0,(-.060,.275,-.135)),(.12,(-.070,.285,-.155)),(.34,(.120,.300,.020)),(.50,(.235,.400,.045)),(.62,(.235,.405,.040)),(.82,(.050,.300,-.03))],p),pole=(1,-.4,-.7),dir=cycle([(0,(-.70,.55,-.35)),(.12,(-.70,.55,-.40)),(.34,(-.40,.60,.55)),(.50,(-.05,.85,.35)),(.62,(-.05,.85,.35)),(.82,(-.45,.70,.2))],p),thumb=(-.45,-.1,.9),dirin='chest',hand='hold'); u=float(ss(.25,.45,p)*(1-ss(.64,.85,p))); q['head']=(18-30*u,16-16*u,0); q['chest']=(8-16*u,7-4*u,0)
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.026),(.05,.022),(.14,.012),(.2,.012),(.33,.014),(.46,.012),(.52,.014),(.57,.018)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; r=(.104,.086,.07); a=np.linspace(-1.05,1.05,8); return dict(tunic=skirted(Ps,s.top,lambda P:legcaps(P,r),sec,1.16 if wk else 0,loop=True,goal=lambda P,S:skirt_goal(P,S,.10,.40*b.q,(.235,.225),5,15,lift=.003),hz=1.9,damp=.38),apron=skirted(Ps,s.top,lambda P:legcaps(P,(.118,.100,.085)),sec,1.16 if wk else 0,goal=lambda P,S:skirt_goal(P,S,.125,.37*b.q,(.245,.250),5,8,lift=.014,angles=a),hz=1.9,damp=.38,way=False))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; w=T2*P.p; r=(.104,.086,.07); L=legs(P,'work',-.006,fold=.006); trousers(F,P,'white',L,2.60,n=10,us=[1.4,1.84,1.95,2.05,2.2]); [shoe(F,P,k,'boot','blue','navy',n=9) for k in SIDES]; shaft(F,L,'blue',2.97,2.44,.008); [F.ring(L[k],[2.43,2.44,2.49,2.50],[.0,.016,.016,.0],'gold',.0012,10) for k in SIDES]
        S=s.top(P); shell(F,S,[.07,.12,.18,.25,.32,.39,.46,.53],'sky',t,16); g=finer(cloth['tunic'],6,20,True); g=folds(g,6,.010,.5); g=clear(g,legcaps(P,r),.010); robe(F,g,'sky','blue','pale'); rimline(F,g[-2],'gold')
        mid=P.root-heading(P)@Y*.12; V=lambda h,a,l=0.: S.at(h,a,np.asarray(l)+.006); F.panel(V,lambda u,v:((.265+.125*u)*t,(.72-.14*u)*v),.002,.008,'sand',.0024,(5,6),.08); h_=finer(cloth['apron'],6,11); h_=folds(h_,3,.006,.4,1.,False); h_=clear(h_,legcaps(P,(.118,.100,.085)),.014,mid=mid); F.sheet(h_,lambda i,j:'white' if i==4 else 'sand',.0028,.007,'sand'); belt(F,S,t,.135,.034,'white',.024,None,18); pocket(F,V,.22*t,0,.040*t,.34,.009,'white',None,.006,.0016)
        for k in SIDES: strap(F,S.at,[(.385*t,k*.52),(.45*t,k*.72),(.495*t,k*1.3),(.47*t,k*2.2),(.38*t,k*2.65),(.25*t,k*2.9),(.15*t,k*2.95)],.030,.006,'white',.0014,.008,1)
        U=arms(P,'coat',.002); sleeves(F,P,'sky',U,2.24); W=arms(P,'slim',.004,fold=.002); [F.ring(U[k],[2.10,2.11,2.25,2.26],[-.002,.013,.013,-.004],'white',.0022,10) for k in SIDES]; [F.loft(W[k].at(A([2.15,2.4,2.7,2.98])[:,None],(np.arange(9)*T2/9)[None,:]),'white',.0024) for k in SIDES]; hands(F,P,'sand',1.06,cuff='blue')
        cowl(F,S,t,'white',.455,.565,.030,14,.0028,.006,.3); head(F,P,'white','pale','sky',n=14,peak=.0,tip=0.,num=4,lean=-.006,seam='sky',big=.95)
        HT=[(.092,.118,.136,.156,-.004),(.100,.128,.146,.166,-.004),(.134,.120,.136,.156,-.006),(.164,.090,.100,.120,-.010),(.178,.048,.052,.066,-.014),(.182,.01,.01,.014,-.014)]; C=headset(P,HT); shell(F,C,[r_[0] for r_ in HT],'sand',hk,16,.0032); F.ring(C,[.094*hk,.096*hk,.120*hk,.122*hk],[-.002,.006,.006,-.002],'blue',.0014,16); brim(F,P,C,.094,np.arange(18)*T2/18,[-.004,.110],'sand',.003,.008,lambda a:-.030-.012*np.cos(a)**2,'white'); o=C.at(.108*hk,1.1,.006); n_=C.at(.108*hk,1.1,.04)-o
        for i in range(5): an=i*T2/5; R_=frame_of(n_,P.Rh[:,2]); F.ball(o+R_@A(.018*cos(an),.018*sin(an),.006),(.014,.014,.009),'rose',.0012,R_,5,2)
        F.ball(o+R_@A(0,0,.010),.010,'gold',.0008,n=6,m=3)
        # the basket on the arm
        m=lerp(P.el[-1],P.wr[-1],.66); R=heading(P)@rz(radians(18))@rx(radians(3*sin(2*w-.6)) if P.loop=='walk' else 0); o=m+R@(A(0,.02,-.235)*q); ring=lambda f,z,nn=12:[o+R@A(.115*f*q*cos(a)*1.25,.115*f*q*sin(a),z*q) for a in np.arange(nn)*T2/nn]
        F.loft([ring(.70,0),ring(.78,.006),ring(.92,.055),ring(1.06,.106),ring(1.06,.122),ring(.96,.122),ring(.90,.085)],lambda i,j:'green' if i>=5 else 'gold' if i in(3,4) else 'sand',.0028); F.tube([o+R@A(0,.115*cos(x)*q,(.115+.155*sin(x))*q) for x in np.linspace(0,pi,8)],.009,'sand',.0018,4)
        for i,(x,y,z,m_) in enumerate(((.085,.01,.150,'rose'),(-.075,.035,.160,'rose'),(.02,-.045,.175,'sky'),(-.03,.055,.150,'gold'),(.045,.050,.168,'rose'),(-.085,-.035,.148,'sky'))): e=o+R@(A(x,y,z)*q); F.ball(e,A(.030,.030,.022)*q,m_,.0016,R,6,2); F.ball(e+R@A(0,0,.016),.010*q,'gold' if m_!='gold' else 'white',.0006,n=5,m=2)
        if P.loop=='work': h=P.hand[1]; g=grip(P,1); ax=h['th']; e=g+ax*.13; F.tube([g-ax*.10,g,e],.0055,'green',.0012,4); R_=frame_of(nrm(ax+h['d']*.5),h['d']); [F.ball(e+R_@A(.026*cos(a),.026*sin(a),.004),A(.019,.019,.010),'rose',.0014,R_@rz(a),6,3) for a in np.arange(5)*T2/5]; F.ball(e+R_@A(0,0,.012),.013,'gold',.0008,n=6,m=3)
class Stars:
    """Tall in a deep blue robe with stars, a pointed hood, rolled maps on the back."""
    key='R_2'; name='star watcher'; body=dict(H=1.84,wide=.94,leg=1.01); gait=dict(L=1.20,T=1.14,swing=13,lean=2,elbow=14,bob=.018,out=5); loops=dict(walk=1.14,idle=5.4,work=4.8); coarse=(.0022,10)
    def spec(s,b,loop,p):
        w=T2*p; roll=dict(to=(-.130,.215,-.225+.006*cos(2*w)),pole=(-1,-.7,-.4),dir=(.55,.70,.35),thumb=(-.2,-.25,.95),dirin='chest',hand='hold')
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][-1]=roll; return q
        q=still(b,p,dict(shift=.026 if loop=='idle' else .014,look=14 if loop=='idle' else 4,nod=0,stance=.105,stagger=.05))
        if loop=='idle': q['arms'][-1]=roll; y,x,r=q['head']; q['head']=(y,x-12+5*sin(w),r); return q
        u=float(ss(.10,.30,p)*(1-ss(.62,.84,p))); q['head']=(10*u,20-50*u,0); y,x,r=q['chest']; q['chest']=(y,x+5-9*u,r)
        for k in SIDES: q['arms'][k]=dict(to=(k*.235,.315,-.120-.05*u+.006*sin(2*w)),pole=(k*1.,-.5,-.7),dir=(-k*.20,.95,.20),thumb=(0,-.42,.9),dirin='chest',hand='hold')
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.028),(.06,.022),(.14,.012),(.2,.014),(.33,.018),(.46,.014),(.52,.016),(.57,.018)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; return dict(robe=skirted(Ps,s.top,lambda P:legcaps(P,(.104,.086,.074),foot=.078),sec,1.20 if wk else 0,loop=True,goal=lambda P,S:skirt_goal(P,S,.12,b.hj+.12*b.tq-.14,(.262,.255),7,16,lift=.003),hz=1.3,damp=.32,drag=.7 if wk else 0,gust=None if wk else breeze(.3)))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; w=T2*P.p; legsand(F,P,'white','blue','navy'); S=s.top(P); shell(F,S,[.09,.14,.20,.27,.34,.41,.47,.53],'navy',t,16); g=finer(cloth['robe'],8,22,True); g=folds(g,7,.012,.2); g=clear(g,legcaps(P,(.104,.086,.074),foot=.078),.010); robe(F,g,'navy','sky','blue'); rimline(F,g[-2],'gold'); stars_on(F,g,[(1,2,.022),(3,4,.030),(2,7,.026),(4,9,.032),(1,12,.024),(3,14,.030),(2,18,.026),(4,19,.022),(5,16,.030)])
        F.line(S.at,[(h*t,0) for h in (.15,.24,.34,.44)],.0045,'gold',0,.003,3); belt(F,S,t,.140,.040,'sky',.012,'gold',18,(.040,.044),inner='blue')
        U=arms(P,'wide',-.004,fold=.005); sleeves(F,P,'navy',U,2.70,open_='sky',us=SLV,rim='sky'); [F.ring(U[k],[2.47,2.48,2.52,2.53],[-.001,.006,.006,-.001],'gold',.0010,10) for k in SIDES]; W=arms(P,'slim',.0,fold=.002); [F.loft(W[k].at(A([2.3,2.6,2.98])[:,None],(np.arange(8)*T2/8)[None,:]),'sky',.0022) for k in SIDES]; hands(F,P,'white',.95)
        m=mantle(F,P,S,t,'blue','sky',.360,point=.0); rimline(F,m[-1],'gold'); stars_on(F,m,[(3,2,.020),(3,7,.022),(3,12,.022),(3,17,.020)]); o,n_=on_cloth(m,3.2,0,.005); sun(F,o,n_,P.Rc[:,2],.034)
        # the maps on the back
        O,R=S.spine(.33*t); R=R@rz(0)@ry(radians(-32)); c_=O+S.spine(.33*t)[1]@A(0,-.215*q,0); roll=lambda o,l,r,mt,e:(F.tube([o-R[:,2]*l*.5,o-R[:,2]*l*.49,o+R[:,2]*l*.49,o+R[:,2]*l*.5],[r*.8,r,r,r*.8],mt,.0020,8),[F.tube([o+R[:,2]*l*z,o+R[:,2]*l*(z+.05)],r*1.12,e,.0010,8,cap=(0,0)) for z in (-.43,.38)])
        roll(c_,.60*q,.046*q,'blue','gold'); roll(c_+R@A(.018,-.01,.30)*q,.24*q,.024*q,'white','gold'); roll(c_+R@A(-.022,.01,.28)*q,.24*q,.020*q,'sand','gold'); strap(F,S.at,[(.20*t,2.5),(.19*t,1.9),(.23*t,1.0),(.32*t,.25),(.41*t,-.55),(.48*t,-1.1),(.49*t,-2.0),(.45*t,-2.6)],.030,.007,'sand',.0014,.016,2)
        head(F,P,'navy','sky',peak=.050,tip=.13,mat2='pale',num=5)
        if P.loop!='work': g_=grip(P,-1); ax=P.hand[-1]['th']; F.tube([g_-ax*.14,g_-ax*.135,g_+ax*.135,g_+ax*.14],[.018,.024,.024,.018],'white',.0020,8); [F.tube([g_+ax*(z-.012),g_+ax*(z+.012)],.027,'gold',.0010,8,cap=(0,0)) for z in (-.115,.115)]; F.tube([g_-ax*.15,g_-ax*.138],.011,'gold',.0008,6); F.tube([g_+ax*.138,g_+ax*.15],.011,'gold',.0008,6)
        else:
            a_,b_=grip(P,-1),grip(P,1); ax=nrm(P.hand[-1]['th']+P.hand[1]['th']); sd=nrm(b_-a_); nn=np.cross(ax,sd); l=.30*q
            for e in (a_,b_): F.tube([e-ax*l*.56,e-ax*l*.55,e+ax*l*.55,e+ax*l*.56],[.014,.018,.018,.014],'sand',.0016,7); [F.ball(e+ax*l*.58*z,.016,'gold',.0010,n=6,m=3) for z in (-1,1)]
            G=[[lerp(a_,b_,u)+ax*l*v+nn*(-.022*sin(pi*u)) for u in np.linspace(.03,.97,7)] for v in np.linspace(-.5,.5,4)]; F.sheet(G,'white',.0018,.004,'blue'); f_=lambda u,v,z=-.008: lerp(a_,b_,u)+ax*l*v+nn*(-.022*sin(pi*u)+z)
            zz=1 if np.dot(nn,P.skull-a_)>0 else -1
            for u,v,r_ in ((.25,.25,.014),(.40,-.05,.018),(.58,.22,.014),(.75,-.15,.016),(.52,-.33,.012)): fourstar(F,f_(u,v,.006*zz),nn*zz,ax,r_,'blue',.003)
            F.tube([f_(u,v,.006*zz) for u,v in ((.25,.25),(.40,-.05),(.58,.22),(.75,-.15))],.0022,'blue',0,3)
class Bell:
    """Broad, in a tabard with a sun, carries a bell on a tall crook."""
    key='R_3'; name='bell carrier'; body=dict(H=1.78,wide=1.16,chest=1.05); gait=dict(L=1.20,T=1.14,swing=15,lean=1,elbow=14,abd=12,track=.088,out=9,sway=.024); loops=dict(walk=1.14,idle=5.0,work=2.8); coarse=(.0022,10)
    def spec(s,b,loop,p):
        w=T2*p; s.lift=0
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][1]=dict(to=(.215,.235+.016*sin(w),-.165+.010*cos(2*w)),pole=(1,-.6,-.6),dir=(-.10,.97,-.1),thumb=(0,.05,1),dirin='chest',hand='hold'); return q
        q=still(b,p,dict(shift=.016,stance=.140,abd=12,look=14 if loop=='idle' else 6,out=15))
        if loop=='idle': q['arms'][1]=dict(to=A(.350,.170,1.10)*b.q,**{'in':'room'},pole=(1,-.5,-.5),dir=(-.10,.97,-.1),thumb=(0,.05,1),hand='hold')
        else: s.lift=.03*abs(sin(w)); sh=.045*sin(w); q['arms'][1]=dict(to=A(.245,.285+sh,1.20+s.lift)*b.q,**{'in':'room'},pole=(1,-.5,-.5),dir=(-.15,.97,-.1),thumb=(0,.05,1),hand='hold'); q['arms'][-1]=dict(to=A(.165,.290+sh*.6,.955+s.lift)*b.q,**{'in':'room'},pole=(-1,-.5,-.5),dir=(.55,.80,-.1),thumb=(0,.05,1),hand='hold'); y,x,r=q['chest']; q['chest']=(y-9,x+3+3*sin(w),r)
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.024),(.05,.022),(.14,.016),(.2,.016),(.33,.014),(.46,.010),(.52,.012),(.57,.016)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; r=(.106,.088,.072); return dict(robe=skirted(Ps,s.top,lambda P:legcaps(P,r),sec,1.2 if wk else 0,loop=True,goal=lambda P,S:skirt_goal(P,S,.10,.58*b.q,(.245,.240),6,16,lift=.003),hz=1.6,damp=.34,drag=.6 if wk else 0),tab=follow(Ps,[skirt_goal(P,s.top(P),.115,.52*b.q,(.262,.262),6,5,lift=.016,angles=np.linspace(-.62,.62,5)) for P in Ps],False,[legcaps(P,(.122,.104,.088)) for P in Ps],sec,1.2 if wk else 0,hz=1.6,damp=.34,drag=.6 if wk else 0,way=False),tab2=follow(Ps,[skirt_goal(P,s.top(P),.115,.52*b.q,(.262,.262),6,5,lift=.016,angles=np.linspace(pi-.62,pi+.62,5)) for P in Ps],False,[legcaps(P,(.122,.104,.088)) for P in Ps],sec,1.2 if wk else 0,hz=1.6,damp=.34,drag=.6 if wk else 0,way=False))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; w=T2*P.p; s.spec(b,P.loop,P.p); r=(.106,.088,.072); L=legs(P,'slim',.006,fold=.004); trousers(F,P,'white',L,2.5,n=9,us=[1.7,1.84,1.94,2.04,2.16,2.35]); [shoe(F,P,k,'boot','white','blue') for k in SIDES]; shaft(F,L,'white',2.97,2.34,.008); [F.ring(L[k],[2.33,2.34,2.40,2.41],[.0,.016,.016,.0],'gold',.0012,10) for k in SIDES]
        S=s.top(P); shell(F,S,[.07,.12,.18,.25,.32,.39,.46,.53],'blue',t,16); g=finer(cloth['robe'],7,20,True); g=folds(g,6,.010,.5); g=clear(g,legcaps(P,r),.010); robe(F,g,'blue','navy','sky')
        V=lambda h,a,l=0.: S.at(h,a,np.asarray(l)+.005)
        for a0,nm in ((0.,'tab'),(pi,'tab2')):
            F.panel(V,lambda u,v:((.300+.180*u)*t,a0+(.60+.10*u)*v),.002,.008,'white',.0024,(6,5),.02); [F.line(V,[((.13+.34*u)*t,a0+k*(.50+.12*u)) for u in (0,.33,.66,1)],.005,'gold',0,.011,3) for k in SIDES]; m_=finer(cloth[nm],7,7); m_=clear(m_,legcaps(P,(.122,.104,.088)),.012,mid=P.root-heading(P)@Y*(.10 if a0==0 else -.10)); F.sheet(m_,lambda i,j:'gold' if i==5 else 'white',.0026,.008,'pale')
        o=V(.34*t,0,.010); sun(F,o,V(.34*t,0,.1)-o,P.Rc[:,2],.064,rays=8); o=V(.33*t,pi,.010); sun(F,o,V(.33*t,pi,.1)-o,P.Rc[:,2],.064); belt(F,S,t,.130,.046,'sky',.024,'gold',18,(.044,.040),inner='blue')
        U=arms(P,PUFFR,.0,fold=.005); sleeves(F,P,'blue',U,2.34,us=[.0,.35,.65,.95,1.25,1.5,1.82,1.94,2.05,2.17]); [F.ring(U[k],[2.16,2.17,2.34,2.36],[-.002,.010,.012,-.004],'sky',.0022,10) for k in SIDES]; W=arms(P,'slim',.005,fold=.002); [F.loft(W[k].at(A([2.25,2.5,2.75,2.98])[:,None],(np.arange(9)*T2/9)[None,:]),'white',.0024) for k in SIDES]; [F.ring(W[k],[2.70,2.71,2.92,2.93],[-.002,.007,.007,-.002],'gold',.0014,9) for k in SIDES]; creases(F,None,U,None,t,mat='blue*'); hands(F,P,'white',1.08)
        cowl(F,S,t,'white',.455,.57,.034,14,.0028,.006,.3); head(F,P,'white','pale','gold',big=1.03,tip=.0,num=5)
        g_=grip(P,1); ax=nrm(heading(P)@A(.02,.05+.02*sin(w),1)) if P.loop=='walk' else nrm(A(0,.02,1)) if P.loop=='idle' else nrm(g_-grip(P,-1)) ; low=(g_[2]-s.lift*b.q-.02)/ax[2] if P.loop!='walk' else 1.02*q; e=g_+ax*(1.98*q-1.10*q); fw=nrm(heading(P)@Y-ax*np.dot(heading(P)@Y,ax)); staff(F,g_-ax*low,e,.0135,'sand',.0022,7); F.tube([g_-ax*low,g_-ax*(low-.05)],[.011,.019],'gold',.0014,7)
        hk_=[e+ax*(.0*q)]+[e+ax*(.115*sin(x)*q)+fw*((.095-.095*cos(x))*q) for x in np.linspace(.25,pi*1.08,7)]; F.tube(hk_,[.0135,.014,.014,.014,.0135,.013,.012,.014],'gold',.0020,6); F.tube([e-ax*.05,e+ax*.02],[.021,.021],'gold',.0014,7); tp=hk_[-1]; sw=dict(walk=.16*sin(2*w-.5),idle=.05*sin(w),work=.62*sin(w*2+.3))[P.loop] if P.loop!='work' else .55*sin(w-.5); bell_(F,tp-Z*.010,heading(P),1.35*q,swing=sw,clap=-.55*sw if P.loop!='work' else .30*sin(w+1.2)); o=e-ax*.02; [F.sheet([[o+fw*(-.016)+np.cross(ax,fw)*(k_*.012+x*.012)-ax*(.02+u*l_)-fw*.02*u+np.cross(ax,fw)*.012*sin(w-u*2)*u for x in (-1,1)] for u in np.linspace(0,1,5)],lambda i,j:'gold' if i==3 else 'sky',.0014,.005) for k_,l_ in ((-1,.26),(1,.20))]
PUFFR=[(0,.060,.068,.070),(.5,.080,.084,.084),(.95,.086,.086,.086),(1.4,.082,.084,.082),(1.85,.074,.076,.074),(2.05,.074,.074,.077),(2.3,.066,.068,.066),(3.,.05)]
class Robed:
    """Very tall, a wide shoulder cape, a sun staff, a ring of gold behind the head."""
    key='R_4'; name='robed elder'; body=dict(H=1.90,wide=1.06,leg=1.0,head=1.02); gait=dict(L=.94,T=1.30,swing=8,lean=1,elbow=18,bob=.010,out=6,track=.07,sway=.018,lift=.010,roll=.75); loops=dict(walk=1.3,idle=5.8,sit=5.4); info=dict(seat=.46); coarse=(.0022,10)
    def spec(s,b,loop,p):
        w=T2*p; rest=dict(to=(-.120,.235,-.215+.005*cos(2*w)),pole=(-1,-.6,-.6),dir=(.75,.45,.25),thumb=(-.25,.15,.95),dirin='chest',hand='flat')
        if loop=='walk':
            q=walk(b,p,s.gait); tip,_=cane(b,p,s.gait['L'],1,.33,.25,.84,.05); s.tip=tip; hy=.250+.30*(tip[1]-.10-.0); s.hd=A(.305*b.q,hy*b.q,(1.16)*b.q+tip[2]*.8); q['arms'][1]=dict(to=s.hd-A(0,.078,.0)*b.q,**{'in':'room'},pole=(1,-.6,-.5),dir=(-.12,.97,-.05),thumb=(0,.05,1),hand='hold'); q['arms'][-1]=rest; return q
        if loop=='idle': q=still(b,p,dict(shift=.018,look=12,stance=.105,nod=3)); s.tip=A(.335*b.q,.27*b.q,0); s.hd=A(.315*b.q,.25*b.q,1.16*b.q)
        else: q=sit(b,p,.46,dict(stance=.12,reach=.40,lean=2,nod=4,tuck=-3)); s.tip=A(.33*b.q,.44*b.q,0); s.hd=A(.30*b.q,.38*b.q,.94*b.q)
        q['arms'][1]=dict(to=s.hd-A(0,.078,.0)*b.q,**{'in':'room'},pole=(1,-.6,-.5),dir=(-.12,.97,-.05),thumb=(0,.05,1),hand='hold'); q['arms'][-1]=rest if loop=='idle' else dict(to=A(-.115*b.q,.34*b.q,.655+.003*sin(2*w)),**{'in':'room'},pole=(-1,-.4,-.5),dir=(.25,.95,-.1),thumb=(.9,-.2,.15),hand='flat'); return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.032),(.06,.026),(.14,.020),(.2,.020),(.33,.022),(.46,.016),(.52,.016),(.57,.018)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; r=(.106,.088,.076); ln=b.hj+.12*b.tq-.045; G=[]
        for P in Ps: g=skirt_goal(P,s.top(P),.12,ln,(.290,.280),8,18,lift=.003,back=.03); G.append(sit_cloth(g,P,.47,.45,.12,.22,.09,gap=0) if lp=='sit' else g)
        return dict(robe=follow(Ps,G,True,[legcaps(P,r,foot=.078) for P in Ps],sec,.94 if wk else 0,hz=1.25,damp=.32,drag=.6 if wk else 0,way=lp!='sit',gust=None if wk else breeze(.25)))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; w=T2*P.p; s.spec(b,P.loop,P.p); r=(.106,.088,.076); legsand(F,P,'white','white','gold',us=[2.1,2.3,2.6]); S=s.top(P); shell(F,S,[.09,.14,.20,.27,.34,.41,.47,.53],'white',t,16); g=finer(cloth['robe'],10,26,True); g=folds(g,8,.013,.2) if P.loop!='sit' else g; g=clear(g,legcaps(P,r,foot=.078),.010) if P.loop!='sit' else pushout(g,legcaps(P,(.098,.082,.066),foot=.05),.012); robe(F,g,'white','sky','pale',floor=.012); rimline(F,g[-2],'gold')
        sash(F,S,P,t,.145,'gold',a=-.45,w=.030,length=.34,end='white',sway=sin(w-.8)); [F.sheet([[S.at(h*t,k*(.16+.0*j)+(j-.5)*.24,.006+.012*(h<.2)) for j in (0,1)] for h in (.49,.42,.34,.26,.18)][::-1] ,'sky',.0018,.006) for k in SIDES]
        U=arms(P,'wide',.004,fold=.005); sleeves(F,P,'white',U,2.76,open_='sky',us=SLV,rim='sky'); [F.ring(U[k],[2.47,2.48,2.52,2.53],[-.001,.006,.006,-.001],'gold',.0010,10) for k in SIDES]; W=arms(P,'slim',.0,fold=.002); [F.loft(W[k].at(A([2.3,2.6,2.98])[:,None],(np.arange(8)*T2/8)[None,:]),'sky',.0022) for k in SIDES]; hands(F,P,'white',.96)
        m2=mantle(F,P,S,t,'white','sky',.270,w=.300,d=(.168,.190),n=22,rows=6,point=.10); rimline(F,m2[-1],'gold'); m=mantle(F,P,S,t,'sky','blue',.400,w=.262,d=(.150,.168),n=20,rows=4,pad=.030); rimline(F,m[-1],'gold'); o,n_=on_cloth(m,2.1,0,.005); sun(F,o,n_,P.Rc[:,2],.042); o,n_=on_cloth(m2,4.3,11,.006); sun(F,o,n_,P.Rc[:,2],.062)
        head(F,P,'white','sky','gold',big=1.03,peak=.056,num=6); at=inhead(P); F.tube([at(.205*sin(x),-.185-.02*cos(x),.030+.205*cos(x)) for x in np.linspace(0,T2,21)],.0085*hk,'gold',.0018,6,cap=(0,0)); [F.tube([at(.205*sin(x),-.185-.02*cos(x),.030+.205*cos(x)),at(.262*sin(x),-.19-.025*cos(x),.030+.262*cos(x))],[.010*hk,.001],'gold',.0012,5) for x in (-1.9,-1.27,-.64,0,.64,1.27,1.9)]
        ax=nrm(s.hd-s.tip); e=s.tip+ax*1.96*q; staff(F,s.tip,e,.0140,'white',.0022,7); F.tube([s.tip,s.tip+ax*.06],[.012,.020],'gold',.0014,7); [F.tube([s.tip+ax*z*q,s.tip+ax*(z+.03)*q],.0185,'gold',.0012,7) for z in (.62,1.30,1.80)]; fw=nrm(heading(P)@A(.25,1,0)); fw=nrm(fw-ax*np.dot(fw,ax)); sun(F,e+ax*.085*q-fw*.006,fw,ax,.115*q,'gold','sky',.016,10,.66)
class Sailor:
    """Of the ships in the sky: a short wide-sleeved jacket, wide trousers, a sash, a long scarf, a coil of rope."""
    key='R_5'; name='sky sailor'; body=dict(H=1.74,wide=1.04,chest=1.03); gait=dict(L=1.30,T=1.02,swing=20,lean=2,elbow=16,abd=14,track=.085,sway=.028,list=4.6,out=11,bob=.026,roll2=2.); loops=dict(walk=1.02,idle=4.6,talk=4.0); coarse=(.0022,10)
    def spec(s,b,loop,p):
        w=T2*p
        if loop=='walk': return walk(b,p,s.gait)
        q=still(b,p,dict(shift=.036 if loop=='idle' else .022,look=22 if loop=='idle' else 9,stance=.150,abd=14,out=16,stagger=.06)); q['arms'][-1]=dict(to=(-.275,.005,-.335+.005*cos(2*w)),pole=(-1,-.35,.1),dir=(.55,.35,-.75),thumb=(.1,-.9,-.3),dirin='chest',hand='cup')
        if loop=='idle': q['arms'][1]=dict(to=(.085,.165,-.075+.005*cos(2*w)),pole=(1,-.6,-.6),dir=(-.62,.15,.76),thumb=(-.1,.97,-.2),dirin='chest',hand='fist')
        else: q['arms'][1]=fkarm([(0,(20,14,24,62,60)),(.16,(70,34,0,48,90)),(.34,(118,26,-10,24,60)),(.50,(126,40,-10,18,60)),(.68,(62,46,-6,40,95)),(.84,(28,20,22,66,70))],p,[(0,'loose'),(.16,'open'),(.34,'point'),(.52,'point'),(.68,'open')]); u=float(ss(.18,.36,p)*(1-ss(.52,.70,p))); y,x,r=q['head']; q['head']=(y-16*u,x-16*u,r); y,x,r=q['chest']; q['chest']=(y+8*u,x-5*u,r-3*u)
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.014),(.08,.016),(.15,.022),(.2,.026),(.33,.020),(.46,.012),(.52,.014),(.57,.018)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; G=[[],[]]; C=[bodycaps(P,.150)+legcaps(P,(.13,.11,.08),mid=False) for P in Ps]
        for P in Ps:
            S=s.top(P)
            for i,(a,l,o_) in enumerate(((2.85,.80,(-.10,-.26,0)),(3.35,.64,(.18,-.20,0)))): o=S.at(.50*b.tq,a,.046); G[i].append(tail_goal(P,o,(0,-.8,-.5),l*b.q,[.07,.085,.095,.105,.112,.118,.122],7,P.Rc@X,.8,o_))
        return {'t%d'%i:follow(Ps,G[i],False,C,sec,1.3 if wk else 0,hz=1.0,damp=.20,drag=1.1 if wk else .5,way=False,gust=breeze(1.3 if not wk else 0.,i*1.7)) for i in (0,1)}
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; w=T2*P.p; PR=[(0,.074),(.7,.100),(1.,.114,.106,.118),(1.4,.120,.116,.120),(1.8,.118,.120,.114),(2.1,.112,.112,.116),(2.35,.090,.090,.094),(2.5,.062,.064,.068),(3.,.05)]; L=legs(P,PR,.0,fold=.010); trousers(F,P,'white',L,2.52,us=[.3,.85,1.1,1.35,1.65,1.88,2.0,2.14,2.28,2.40]); [shoe(F,P,k,'boot','blue','navy') for k in SIDES]; shaft(F,L,'blue',2.97,2.50,.010); [F.ring(L[k],[2.49,2.50,2.56,2.57],[.0,.016,.016,.0],'gold',.0012,10) for k in SIDES]; [F.line(L[k].at,[(u,1.57) for u in (1.15,1.5,1.8,2.1,2.3)],.006,'sky',0,.003,3) for k in SIDES]
        S=s.top(P); shell(F,S,[.125,.14,.18,.24,.31,.38,.45,.53],'sky',t,16); F.ring(S,[.128*t,.132*t,.160*t,.164*t],[-.002,.006,.006,-.002],'blue',.0016,16); sash(F,S,P,t,.095,'gold',a=-1.1,w=.045,length=.34,end='white',sway=sin(w-.8)*1.4,n=16); [F.line(S.at,[(.165*t,k*.10),(.28*t,k*.16),(.40*t,k*.34),(.48*t,k*.60)],.005,'white',0,.003,3) for k in SIDES]; [F.tube([S.at(h*t,-.20,.010),S.at(h*t,0,.018),S.at(h*t,.20,.010)],.0060,'gold',.0010,4) for h in (.20,.26,.32)]
        U=arms(P,'wide',.004,fold=.006); sleeves(F,P,'sky',U,2.66,open_='white',us=SLV[:-1]+[2.44],rim='white'); [F.ring(U[k],[2.42,2.43,2.47,2.48],[-.001,.006,.006,-.001],'gold',.0010,10) for k in SIDES]; W=arms(P,'slim',.002,fold=.002); [F.loft(W[k].at(A([2.3,2.6,2.98])[:,None],(np.arange(8)*T2/8)[None,:]),'white',.0022) for k in SIDES]; hands(F,P,'blue',1.02); creases(F,L,None,None,t,legm='white*')
        cowl(F,S,t,'white',.465,.585,.036,14,.0030,.008,.3); [tail(F,cloth['t%d'%i],'white' if i==0 else 'pale',9,3,.008,.0026,.014,end='blue') for i in (0,1)]
        # rope over the shoulder
        for i in range(3): pts=[S.at(h*t,a,.020+.012*i) for h,a in ((.475+.006*i,-.95),(.40,-.50-.05*i),(.28-.01*i,.20),(.185-.012*i,.95),(.165-.012*i,1.75),(.20-.01*i,2.45),(.31,3.15+.05*i),(.43,3.9),(.485+.006*i,4.7))]; n_=len(pts); pts=A(pts); u=np.linspace(0,n_-1,14); F.tube(cat(pts,u),.0115,'sand',.0016,5,cap=(0,0))
        o=S.at(.40*t,-.50,.034); R=S.spine(.4*t)[1]@rz(.5); F.tube([o+R@A(.034*cos(x)*1.1,.012,.022*sin(x)) for x in np.linspace(0,T2,8)],.012,'sand',.0014,5,cap=(0,0))
        skull(F,P,'void',10); hood(F,P,'blue','sky',void='void',trim='gold',n=16,big=.96,peak=.0,seam='gold'); wings(F,P,'white','pale','gold',n=5,gem='sky')
        at=inhead(P)
        for k in SIDES: [feather(F,at(k*.128,.02,.010+.022*i),at(k*.172,-.045,.060+.040*i),at(k*(.165+.012*i),-.150-.012*i,.090+.062*i),P.Rh@A(k,.2,0),(.026-.003*i)*hk,'white' if i%2==0 else 'pale',.0016,.007,4) for i in range(3)]; F.disc(at(k*.140,.022,.010),P.Rh@A(k,0,0),.024*hk,.012,'gold',.0012,8)
CAST=[Pilgrim,Gardener,Stars,Bell,Robed,Sailor]
