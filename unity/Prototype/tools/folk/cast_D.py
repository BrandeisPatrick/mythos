"""The people of Dominance: silk, gold, feathers; masks or darkness under the hat."""
from gear import *
from gear import _hit
def trim(F,S,t,h,lift,mat='gold',w=.010,n=18): F.ring(S,[(h-w)*t,(h-w*.5)*t,(h+w*.5)*t,(h+w)*t],[lift-.004,lift+.005,lift+.005,lift-.004],mat,.0010,n)
def buttons(F,S,t,hs,a,lift,mat='gold',r=.0105):
    for h in hs: o=S.at(h*t,a,lift); F.disc(o,S.at(h*t,a,lift+.03)-o,r,.007,mat,.0008,7)
PUFF=[(0,.060,.068,.070),(.5,.084,.088,.088),(.9,.100,.100,.100),(1.25,.098,.098,.096),(1.48,.066,.066,.064),(1.55,.052,.054,.052),(1.9,.048,.050,.049),(2.05,.047,.047,.050),(2.4,.047,.049,.046),(2.75,.041,.043,.041),(3.,.038)]
PU=[.0,.35,.65,.95,1.25,1.42,1.52,1.84,1.95,2.06,2.18,2.5]
class Townsperson:
    """Hat with a feather, half mask, short cape, full breeches."""
    key='D_0'; name='townsperson'; body=dict(H=1.76,wide=1.0); gait=dict(L=1.28,T=1.06,swing=17,lean=1,elbow=15,twist=6,abd=11,out=10); loops=dict(walk=1.06,idle=4.8,talk=4.2)
    def spec(s,b,loop,p):
        w=T2*p
        if loop=='walk': return walk(b,p,s.gait)
        q=still(b,p,dict(shift=.032 if loop=='idle' else .018,look=18 if loop=='idle' else 9,stagger=.07,out=18))
        if loop=='idle': q['arms'][-1]=dict(to=(-.255,.01,-.345+.005*cos(2*w)),pole=(-1,-.35,.1),dir=(.55,.35,-.75),thumb=(.1,-.9,-.3),dirin='chest',hand='cup')
        else: # a speech with both hands
            q['arms'][1]=fkarm([(0,(18,12,26,50,60)),(.18,(44,30,4,52,100)),(.36,(40,20,26,88,70)),(.55,(58,34,-6,36,95)),(.78,(26,18,30,70,60))],p,[(0,'loose'),(.2,'open'),(.38,'cup'),(.58,'open'),(.85,'loose')]); q['arms'][-1]=fkarm([(0,(8,16,30,60,50)),(.30,(20,20,30,82,70)),(.60,(38,30,6,50,95)),(.85,(14,16,30,62,50))],p,[(0,'loose'),(.5,'open'),(.8,'loose')]); y,x,r=q['head']; q['head']=(y-6*sin(w),x-3+3*sin(2*w+.5),r+3*sin(w+2)); y,x,r=q['chest']; q['chest']=(y-5*sin(w-.4),x,r)
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.062),(.0,.054),(.05,.038),(.10,.018),(.15,.012),(.3,.016),(.46,.008),(.52,.010),(.57,.012)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; G=[cape_goal(P,s.top(P),b.tq,.56,7,9,1.62,4.66,.485,.30,.030,back=.06) for P in Ps]; C=[legcaps(P,(.12,.08,.06))+bodycaps(P,.135) for P in Ps]; return dict(cape=follow(Ps,G,False,C,sec,1.28 if wk else 0,hz=1.3,damp=.26,drag=1.1 if wk else 0,gust=None if wk else breeze(.5),way=False))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk
        L=legs(P,'slim',-.004,fold=.003); trousers(F,P,'white',L,2.97,n=10,us=[1.6,1.84,1.94,2.04,2.16,2.34,2.55,2.75],seat='brown')
        breeches(F,P,[(0,.076),(.6,.106),(1.,.122,.112,.124),(1.4,.130,.126,.128),(1.7,.118,.120,.112),(1.95,.074,.078,.070),(2.2,.068)],[.5,.8,1.05,1.3,1.55,1.75,1.90,1.97],lambda i,j:'gold' if j in(3,) else 'brown','gold')
        for k in SIDES: at=shoe(F,P,k,'dress','dark','umber'); F.panel(at,lambda u,v:(3.55+.55*u,.75*v),.002,.008,'gold',.0012,(2,4),.1)
        S=s.top(P); hs=A([.52,.48,.43,.37,.30,.23,.17,.12,.07,.02,-.02,-.035])*t; G=S.at(hs[:,None],(np.arange(18)*T2/18)[None,:]); G[7:]=clear(G[7:],[(a_,b_,ra*1.28*q,ra*1.34*q) for a_,b_,ra in ((P.hip[k],P.knee[k],.098) for k in SIDES)],.004); F.loft(G,lambda i,j:'gold' if i==10 else 'cream',.0034)
        belt(F,S,t,.135,.042,'dark',.010,'gold',18,(.044,.036)); F.line(S.at,[(h*t,0) for h in (.0,.06,.12)],.004,'gold',0,.002,3); F.line(S.at,[(h*t,0) for h in (.16,.25,.34,.42,.50)],.004,'gold',0,.003,3); buttons(F,S,t,(.20,.26,.32,.38,.44),0,.004)
        for k in SIDES: F.panel(S.at,lambda u,v:((.335+.085*u)*t,k*(.50-.10*u)+.055*v),.001,.004,'purple',.001,(4,2),.1); F.line(S.at,[(.25*t,k*.34),(.34*t,k*.46),(.43*t,k*.62)],.003,'gold',0,.003,3); F.line(S.at,[(.25*t,k*.50),(.34*t,k*.66),(.43*t,k*.82)],.003,'gold',0,.003,3)
        U=arms(P,PUFF,.002,fold=.004); a=np.arange(10)*T2/10
        for k in SIDES: F.loft(U[k].at(A(PU+[2.86])[:,None],a[None,:]),lambda i,j:'brown' if i<6 and j%3==1 else 'cream',.0032); F.ring(U[k],[1.46,1.47,1.56,1.57],[-.004,.006,.006,-.004],'gold',.0012,10); F.ring(U[k],[2.84,2.85,2.97,2.98,2.84],[.000,.006,.020,.014,-.004],'white',.0022,10)
        creases(F,None,U,None,t,mat='cream*'); hands(F,P,'dark'); neck(F,P,'dark'); ruff(F,S,t,'white',.52,.060,20)
        g=finer(cloth['cape'],7,13); g=folds(g,4,.022,.6,1.2,False); F.sheet(g,lambda i,j:'gold' if i==5 else 'umber',.0032,.008,'purple'); g0=g[0]; F.tube(cat(g0,np.linspace(0,12,11)),.010,'gold',.0014,5); ends=[g0[0],g0[-1]]; F.tube([ends[0],S.at(.440*t,.95,.034),S.at(.405*t,.45,.024),S.at(.392*t,0,.020),S.at(.405*t,-.45,.024),S.at(.440*t,-.95,.034),ends[1]],.0055,'gold',.001,4)
        H=skull(F,P,'void',12); halfmask(F,P,H); hair(F,P,H,'hair',-.085,.05,1.15,9,.034,long=.03)
        C=headset(P,[(.052,.100,.110,.118,0),(.062,.106,.116,.126,0),(.100,.096,.106,.116,0),(.128,.080,.088,.100,-.004),(.140,.050,.054,.066,-.006),(.142,.01,.01,.012,-.006)]); shell(F,C,[.052,.062,.100,.128,.140,.142],'brown',hk,14,.0032); F.ring(C,[.060*hk,.062*hk,.084*hk,.086*hk],[-.002,.005,.005,-.002],'purple',.0014,14); aa=np.arange(18)*T2/18; brim(F,P,C,.060,aa,[-.004,.112],'brown',.003,.007,lambda a:-.020*np.cos(a)**2+.030*np.maximum(0,np.sin(a))**2-.016*np.maximum(0,-np.sin(a))**2,'umber')
        rt=C.at(.075*hk,-1.2,.006); R=P.Rh; plume(F,rt,[(R@A(-.07,-.03,.13)*hk,R@A(-.03,-.27,.11)*hk,R@A(-1,.1,.5)),(R@A(-.085,-.02,.09)*hk,R@A(-.08,-.25,.02)*hk,R@A(-1,.1,.5))],'white','hair',.040); F.disc(rt,C.at(.075*hk,-1.2,.03)-rt,.016,.008,'gold',.001,8)
class Officer:
    """Peaked cap, darkness under it, a long buttoned coat, tall boots."""
    key='D_1'; coarse=(.0022,10); name='officer'; body=dict(H=1.83,wide=1.04,chest=1.04,leg=1.02); gait=dict(L=1.44,T=1.02,swing=20,lean=0,elbow=10,elbow2=6,bob=.018,twist=5,abd=8,out=5); loops=dict(walk=1.02,idle=5.0,talk=3.8)
    def spec(s,b,loop,p):
        w=T2*p; back=dict(to=(-.055,-.215,-.300+.004*cos(2*w)),pole=(-1,-.5,0),dir=(.85,-.15,-.35),thumb=(-.1,-.2,1),dirin='chest',hand='fist')
        if loop=='walk': q=walk(b,p,s.gait); return q
        q=still(b,p,dict(shift=.018,look=22 if loop=='idle' else 6,stance=.135,out=17,stagger=.0,lean=-2)); q['arms'][-1]=back
        if loop=='idle': q['arms'][1]=dict(to=(.055,-.235,-.285+.004*cos(2*w)),pole=(1,-.5,0),dir=(-.85,-.15,-.35),thumb=(.1,-.2,1),dirin='chest',hand='cup')
        else: q['arms'][1]=fkarm([(0,(20,10,24,80,30)),(.15,(62,16,10,48,35)),(.28,(78,10,-4,10,40)),(.40,(70,12,0,26,40)),(.50,(80,10,-4,8,40)),(.66,(66,14,4,30,40)),(.84,(24,10,26,86,30))],p,[(0,'fist'),(.14,'point'),(.7,'point'),(.86,'fist')]); y,x,r=q['head']; q['head']=(y-8*float(ss(.1,.3,p)*(1-ss(.65,.85,p))),x+4*sin(2*w),r)
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.028),(.08,.026),(.17,.014),(.26,.016),(.36,.020),(.46,.012),(.52,.012),(.57,.014)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; return dict(coat=skirted(Ps,s.top,lambda P:legcaps(P,(.100,.080,.064)),sec,1.44 if wk else 0,goal=lambda P,S:skirt_goal(P,S,.10,.56*b.q,(.250,.225),6,13,gap=.05,lift=.004),hz=1.7))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk
        L=legs(P,'slim',.004); trousers(F,P,'umber',L,2.4,n=10,us=[1.5,1.84,1.94,2.04,2.16])
        for k in SIDES: shoe(F,P,k,'boot','dark','umber')
        shaft(F,L,'dark',2.96,2.20,.012,n=11); [F.ring(L[k],[2.19,2.195,2.25,2.255],[.004,.018,.018,.004],'gold',.0012,10) for k in SIDES]
        S=s.top(P); shell(F,S,[.07,.11,.17,.23,.30,.37,.43,.48,.52],'cream',t,18); g=finer(cloth['coat'],7,21); g=folds(g,6,.010,.4,loop=False); g=clear(g,legcaps(P,(.100,.080,.064)),.012); F.sheet(g,lambda i,j:'gold' if i==5 else 'cream',.0032,.008,'purple')
        belt(F,S,t,.118,.054,'dark',.018,'gold',18,(.052,.042),inner='purple')
        for k in SIDES: buttons(F,S,t,(.20,.29,.38),k*.46,.002,r=.012); F.line(S.at,[(.145*t,k*.30),(.24*t,k*.34),(.34*t,k*.36),(.45*t,k*.48),(.50*t,k*.62)],.0032,'gold',0,.003,3); None
        strap(F,S.at,[(.44*t,-.95),(.36*t,-.55),(.27*t,0),(.19*t,.55),(.145*t,.90)],.040,.006,'purple',.0016,.010,2); strap(F,S.at,[(.145*t,2.3),(.25*t,2.9),(.36*t,3.5),(.45*t,4.2),(.47*t,4.8)],.040,.006,'purple',.0016,.006,2)
        o=S.at(.365*t,.74,.004); n_=S.at(.365*t,.74,.05)-o; F.disc(o,n_,.021,.006,'gold',.0012,8); F.disc(o+nrm(n_)*.006,n_,.010,.004,'purple',.0006,6)
        F.line(S.at,[(h*t,pi) for h in (.14,.24,.34,.44)],.0032,'line',0,.001,3)
        U=arms(P,'coat',.002); sleeves(F,P,'cream',U,2.93); epaulettes(F,U,'gold',None,.58)
        for k in SIDES: F.ring(U[k],[2.58,2.59,2.92,2.96],[-.004,.010,.012,-.003],'umber',.0022,11); F.ring(U[k],[2.57,2.575,2.62,2.625],[.002,.014,.014,.002],'gold',.0010,11)
        creases(F,None,U,S,t,mat='cream*'); hands(F,P,'white',1.03); neck(F,P,'void'); collar(F,S,t,'cream',.50,.605,(.002,.014),.16,lining='purple',n=12); R_=[S.at((.60-.010*(1+np.cos(a))/2)*t,a,.018) for a in [np.linspace(.2,T2-.2,10)]][0]; F.tube(R_,.005,'gold',.0010,5)
        H=skull(F,P,'void',12); hair(F,P,H,'hair',-.055,.06,1.35,7,.040,long=.0)
        C=headset(P,[(.040,.097,.106,.114,0),(.050,.103,.113,.121,0),(.078,.104,.116,.122,0),(.094,.118,.134,.130,.0),(.122,.136,.156,.140,.0),(.138,.128,.146,.130,.0),(.146,.060,.07,.06,.0),(.147,.01,.01,.01,0)]); shell(F,C,[.040,.050,.078,.094,.122,.138,.146,.147],'ivory',hk,16,.0032); F.ring(C,[.044*hk,.046*hk,.078*hk,.080*hk],[-.002,.005,.005,-.002],'dark',.0014,16); F.ring(C,[.078*hk,.080*hk,.086*hk,.088*hk],[-.002,.007,.006,-.004],'gold',.0009,16); F.ring(C,[.120*hk,.122*hk,.128*hk,.130*hk],[-.002,.003,.003,-.002],'gold',.0008,16)
        brim(F,P,C,.044,np.linspace(-1.12,1.12,9),[-.004,.072],'dark',.0026,.007,lambda a:-.030-.020*np.abs(np.sin(a))**2); o=C.at(.066*hk,0,.006); F.disc(o,P.Rh@Y,.019*hk,.008,'gold',.0012,8); F.disc(o+P.Rh@Y*.008,P.Rh@Y,.009*hk,.004,'purple',.0006,6)
class Porter:
    """Broad and strong, round cap, waistcoat, a travelling trunk."""
    key='D_2'; name='porter'; body=dict(H=1.75,wide=1.20,chest=1.06,belly=.018,leg=.96,arm=1.02); gait=dict(L=1.14,T=1.10,swing=16,lean=4,elbow=22,abd=13,track=.100,out=11,list=3.4,sway=.026,sink=.034); loops=dict(walk=1.1,idle=5.0,work=3.6)
    def spec(s,b,loop,p):
        w=T2*p; sh=dict(to=(.345,.115,.235),pole=(1,-.1,-.9),dir=(-.35,.25,.9),thumb=(-.35,-.9,.1),dirin='chest',hand='flat')
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][1]=sh; y,x,r=q['chest']; q['chest']=(y*.6,x,r-3); return q
        if loop=='idle': q=still(b,p,dict(abd=13,shift=.022,stance=.135,look=12,out=14)); q['arms'][1]=sh; q['arms'][-1]=dict(to=(-.275,.01,-.33+.005*cos(2*w)),pole=(-1,-.35,.1),dir=(.55,.35,-.75),thumb=(.1,-.9,-.3),dirin='chest',hand='cup'); y,x,r=q['chest']; q['chest']=(y*.5,x,r-3); return q
        # lifts the trunk from the ground and sets it down
        u=float(loop_lift(p)); q=still(b,p,dict(abd=10,shift=.006,stance=.165,look=2,out=20,stagger=0)); r=q['root']; q['root']=(r[0],-.015-.13*u,r[2]-.30*u); q['hips']=(0,1+20*u,0); q['chest']=(0,4+36*u,0); q['head']=(0,10+22*u,0); z=lerp(.86,.415,u); yy=lerp(.315,.36,u)
        for k in SIDES: q['arms'][k]=dict(to=(k*.235,yy*1.,z),**{'in':'room'},pole=(k*.9,-.5,-.3),dir=(0,.55,-.75),thumb=(0,.75,.55),hand='cup')
        s.box=(yy,z); return q
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk
        L=legs(P,'work',.0,fold=.008); trousers(F,P,'umber',L,2.97); 
        for k in SIDES: shoe(F,P,k,'boot','dark','brown'); F.line(L[k].at,[(u,1.57) for u in (1.2,1.5,1.8,2.0,2.3,2.6,2.9)],.005,'gold',0,.002,3)
        S=trunk(P,((-.1,.014),(.1,.016),(.2,.014),(.33,.010),(.46,.006),(.52,.008),(.57,.010))); shell(F,S,[.07,.12,.18,.25,.32,.39,.45,.485,.52],'white',t,18)
        hs=[.045,.050,.09,.15,.22,.29,.36,.42,.455]; a=np.linspace(0,T2,20); V=[]
        V=[S.at((h-(.030*((1+np.cos(a))/2)**2 if i<2 else 0))*t,np.where(h>.25,lerp(a,pi+(a-pi)*(1-min(1,(h-.25)*1.35)),1),a),.016 if i<3 and i else .008 if i else 0.) for i,h in enumerate(hs)]; F.sheet(A(V),'brown',.003,.008,'umber'); buttons(F,S,t,(.08,.13,.18,.23),.0,.018,r=.011); F.line(S.at,[(.06*t,-.50),(.10*t,-.30),(.13*t,0)],.0030,'gold',0,.022,3)
        for k in SIDES: pocket(F,S.at,.125*t,k*.85,.020*t,.17,.014,'umber',None,.005,.0014,(2,3))
        strap(F,S.at,[(.15*t,pi-.55),(.155*t,pi),(.15*t,pi+.55)],.030,.006,'umber',.001,.012,2)
        U=arms(P,'coat',.004); sleeves(F,P,'white',U,2.22); sl=arms(P,'slim',.0,fold=.002)
        for k in SIDES: F.ring(U[k],[2.08,2.09,2.24,2.25],[-.002,.014,.014,-.004],'white',.0024,10); F.ring(sl[k],[2.20,2.4,2.7,3.0],[-.002,-.002,-.002,-.002],'dark',.0026,10); F.ring(U[k],[1.30,1.31,1.40,1.41],[-.002,.005,.005,-.002],'purple',.0012,10)
        creases(F,L,U,None,t,mat='white*',legm='umber*'); hands(F,P,'dark',1.12,big=1.08,cuff='brown'); neck(F,P,'void'); collar(F,S,t,'white',.50,.575,(.004,.014),.30,lining='white',n=11)
        o=S.at(.500*t,0,.020); R=S.spine(.5*t)[1]
        for k in SIDES: F.loft([[o+R@A(k*x,y_,z*s_) for y_,s_ in ((.010,1),(.010,-1),(-.006,-1),(-.006,1))] for x,z in ((.004,.010),(.032,.028),(.054,.026),(.056,.020))],'purple',.0014)
        F.ball(o+R@A(0,.006,0),.014,'purple',.001,n=6,m=3)
        H=skull(F,P,'void',12); hair(F,P,H,'umber',-.05,.06,1.25,9,.032); None
        C=headset(P,[(.062,.092,.100,.108,0),(.070,.099,.107,.115,0),(.118,.095,.103,.111,0),(.128,.088,.094,.102,0),(.129,.01,.01,.01,0)]); shell(F,C,[.062,.070,.118,.128,.129],'purple',hk,16,.003); F.ring(C,[.066*hk,.068*hk,.080*hk,.082*hk],[-.002,.005,.005,-.002],'gold',.0010,16); F.ring(C,[.114*hk,.116*hk,.124*hk,.126*hk],[-.002,.004,.004,-.004],'gold',.0010,16); F.ball(C.at(.129*hk,0,.0),.012,'gold',.001,n=6,m=3); F.line(H.at,[(.05*hk,1.4),(-.03*hk,1.1),(-.10*hk,.6),(-.118*hk,0),(-.10*hk,-.6),(-.03*hk,-1.1),(.05*hk,-1.4)],.005,'dark',0,.012,4)
        if P.loop=='work': y,z=s_box(s,b,P); trunkbox(F,A(0,y+.045,z-.050),np.eye(3),(.44,.27,.30))
        else:
            o,R=P.spine(.455*t); m=o+R@(A(.315,.005,.150+.012)*q); Q=heading(P)@rx(radians(-2))@ry(radians(5)); trunkbox(F,m+Q@A(0,0,.0),Q@rz(pi/2),(.44,.25,.25))
def loop_lift(p): return ss(.12,.36,p)*(1-ss(.56,.86,p))
def s_box(s,b,P): u=float(loop_lift(P.p)); return lerp(.315,.36,u),lerp(.86,.415,u)
class Lady:
    """A wide dress, hair put up high, a half mask and a fan before the mouth."""
    key='D_3'; name='lady'; body=dict(H=1.68,wide=.86,chest=.98,hips=1.05,leg=1.03,neck=.92); gait=dict(L=.84,front=.235,T=1.06,swing=10,lean=0,elbow=22,elbow2=3,bob=.010,twist=3,track=.05,out=5,yaw=5,list=2.4,roll=.8); loops=dict(walk=1.06,idle=4.6,talk=4.0)
    def spec(s,b,loop,p):
        w=T2*p; fl=sin(3*w)
        f=dict(to=(.085,.200,-.050),pole=(1,-.4,-.9),dir=(-.50,.20,.84),thumb=(-.55,-.15,.6),dirin='chest',hand='hold',bend=(0,0,0))
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][1]=dict(f,to=(.10,.195,-.120+.006*cos(2*w))); q['arms'][-1]=dict(to=(-.300,.055+.02*sin(w),-.375),pole=(-1,-.5,0),dir=(-.45,.25,-.85),thumb=(.5,.8,0),dirin='chest',hand='cup'); return q
        q=still(b,p,dict(shift=.020,look=16 if loop=='idle' else 8,stance=.075,out=8)); q['arms'][-1]=dict(to=(-.285,.06,-.375+.004*cos(2*w)),pole=(-1,-.5,0),dir=(-.45,.25,-.85),thumb=(.5,.8,0),dirin='chest',hand='cup')
        if loop=='idle': q['arms'][1]=dict(f,dir=(-.50,.20+.10*fl,.84),thumb=(-.55,-.15-.18*fl,.6))
        else:
            q['arms'][1]=dict(to=cycle([(0,(.085,.20,-.045)),(.25,(.15,.25,-.10)),(.45,(.24,.27,-.10)),(.62,(.15,.25,-.09)),(.80,(.08,.20,-.04))],p),pole=(1,-.4,-.9),dir=(-.45,.25,.80),thumb=(-.55,-.15-.12*fl,.6),dirin='chest',hand='hold'); q['arms'][-1]=fkarm([(0,(20,22,10,40,40)),(.3,(34,26,8,62,90)),(.55,(42,34,-4,44,100)),(.8,(24,24,10,48,60))],p,[(0,'loose'),(.3,'open'),(.75,'loose')]); y,x,r=q['head']; q['head']=(y+4*sin(w),x+3*sin(2*w+1),r+4*sin(w+.6))
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.020),(.06,.012),(.14,.002),(.2,.0),(.33,.008),(.42,.006),(.48,.006),(.57,.006)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; ln=b.hj+.145*b.tq-.030; return dict(skirt=skirted(Ps,s.top,lambda P:legcaps(P,(.10,.08,.06)),sec,.84 if wk else 0,loop=True,goal=lambda P,S:skirt_goal(P,S,.145,ln,(.445,.470),7,18,lift=.002,power=.62,yaw=.35,hemz=0),hz=1.05,damp=.28,drag=.5 if wk else 0,gust=None if wk else breeze(.25)))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk
        for k in SIDES: shoe(F,P,k,'dress','gold','umber')
        S=s.top(P); g=finer(cloth['skirt'],8,30,True); g=folds(g,10,.014,.0,1.3,True,.25); n=30; fr=lambda j: min(j,n-1-j)
        g[...,2]=np.maximum(g[...,2],.012); robe(F,g,lambda *_:0,'gold') if 0 else F.loft(np.concatenate([g,(g[-1]-nrm((g[-1]-g[-1].mean(0))*A(1,1,0))*.02)[None]]),lambda i,j:'umber' if i==7 else 'gold' if i==6 or (fr(j)==2 and i>0) else 'white' if fr(j)<2 else ('ivory' if i!=4 else 'ivory'),.0036,cap=(0,0))
        # a gathered over-skirt at the hips
        a=np.arange(24)*T2/24; R=[]
        for h,l,w_ in ((.150,.006,0),(.118,.030,.004),(.075,.060,.008),(.030,.070,.014),(.004,.052,.012),(.020,.030,.0)): R.append(S.at((h-.030*np.abs(np.sin(a*3))*(w_>0))*t,a,l+w_*np.cos(6*a)))
        F.loft(R,lambda i,j:'gold' if i==3 else 'cream',.0030,cap=(0,0))
        shell(F,S,[.13,.16,.20,.25,.30,.35,.40,.44,.48,.52,.545],lambda i,j:'white' if i>=6 else 'ivory',t,18); trim(F,S,t,.405,.002,w=.008); F.line(S.at,[(.14*t,0),(.20*t,0),(.28*t,0),(.36*t,0),(.40*t,0)],.0034,'gold',0,.002,3)
        for k in SIDES: F.line(S.at,[(.14*t,k*.20),(.24*t,k*.42),(.34*t,k*.56),(.40*t,k*.62)],.0032,'gold',0,.002,3)
        for h in (.17,.225,.28,.335): o=S.at(h*t,0,.006); F.panel(S.at,lambda u,v:((h+.010*u*(1-.4*abs(v)))*t,.16*v),.003,.006,'purple',.0012,(2,3),.0)
        U=arms(P,[(0,.050,.058,.060),(.4,.082,.086,.086),(.8,.104,.104,.104),(1.15,.100,.100,.098),(1.38,.060,.060,.058),(1.45,.044,.046,.044),(1.9,.039,.041,.040),(2.05,.038,.038,.041),(2.4,.039,.041,.038),(2.75,.032,.034,.032),(3.,.030)],.002,fold=.004); a=np.arange(12)*T2/12
        for k in SIDES: F.loft(U[k].at(A([0,.25,.5,.8,1.1,1.32,1.42])[:,None],a[None,:],A([0,0,0,.004,0,0,-.002])[:,None]),'ivory',.0030); F.ring(U[k],[1.36,1.37,1.46,1.47],[-.004,.007,.007,-.004],'gold',.0012,10); F.ring(U[k],[1.44,1.7,1.84,1.95,2.06,2.2,2.5,2.8,3.0],[-.002,0,0,0,0,0,0,0,0],'white',.0026,10)
        hands(F,P,'white',.90,big=.92); neck(F,P,'white',ink=.002); ruff(F,S,t,'white',.535,.040,18,.007); F.disc(S.at(.50*t,0,.004),S.at(.50*t,0,.04)-S.at(.50*t,0,0),.016,.008,'purple',.0012,8)
        H=skull(F,P,'void',12); halfmask(F,P,H,'purple','gold')
        HR=[(.030,.100,.040,.118,-.012),(.055,.104,.092,.124,-.010),(.090,.100,.100,.124,-.012),(.130,.092,.088,.112,-.018),(.170,.086,.078,.098,-.026),(.205,.070,.060,.078,-.034),(.228,.036,.030,.040,-.038),(.234,.01,.01,.01,-.038)]; C=headset(P,HR,fold=lambda h,a:.0065*np.cos(6*a+h*22)); shell(F,C,[r[0] for r in HR],'hair',hk,24,.0032); F.ball(P.skull+P.Rh@(A(0,-.118,.150)*hk),A(.060,.050,.056)*hk,'hair',.0028,P.Rh,10,4); F.tube([P.skull+P.Rh@(A(.050*cos(x),-.130-.030*sin(x)*0,.150+.046*sin(x))*hk) for x in np.linspace(0,T2,9)],.012*hk,'hair',.0014,5); skb=[(-.10,.060,.01,.086,-.010),(-.06,.088,.02,.104,-.008),(.0,.101,.03,.116,-.006),(.045,.103,.05,.121,-.008)]; B=headset(P,skb); a=np.linspace(1.05,T2-1.05,13); F.sheet([B.at(z*hk,a,.003) for z in (-.10,-.06,.0,.045)],'hair',.0028,.012)
        for k in SIDES: F.tube([B.at(.03*hk,k*1.15,.006),B.at(-.03*hk,k*1.10,.014),B.at(-.08*hk,k*1.18,.020),B.at(-.135*hk,k*1.12,.012),B.at(-.17*hk,k*1.2,.026)],A([.012,.014,.016,.012,.003])*hk,'hair',.0014,5)
        ring_=C.at(.095*hk,np.arange(16)*T2/16,.004); F.ring(C,[.088*hk,.090*hk,.102*hk,.104*hk],[-.002,.005,.005,-.002],'gold',.0010,16); rt=C.at(.13*hk,-1.0,.0); R_=P.Rh; plume(F,rt,[(R_@A(-.05,.0,.10)*hk,R_@A(-.02,-.10,.20)*hk,R_@A(-1,.3,.2)),(R_@A(-.07,-.02,.07)*hk,R_@A(-.10,-.12,.13)*hk,R_@A(-1,.3,.2))],'purple','white',.026); F.disc(rt,C.at(.13*hk,-1.0,.03)-rt,.015,.007,'gold',.001,7)
        h=P.hand[1]; g=grip(P,1,.080,.030); fan(F,g+h['d']*.0,nrm(h['d']*.75+h['th']*.65+P.Rc@A(-.25,0,.35)),P.Rc@A(0,1,.1),.215*q,'ivory','gold',spread=1.0)
class Musician:
    """Thin, in a tailcoat and a tall hat, with a case; takes the violin out to play."""
    key='D_4'; name='musician'; body=dict(H=1.80,wide=.90,leg=1.03,head=.98); gait=dict(L=1.34,T=1.06,swing=19,lean=1,elbow=12,bob=.022); loops=dict(walk=1.06,idle=5.2,work=3.2)
    V0=A(-.045,.105,.060); VD=nrm(A(-.36,.93,.02))
    def spec(s,b,loop,p):
        w=T2*p
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][-1]=dict(fk=(1+6*cos(w-.3),11,8,5),roll=8,hand='fist'); return q
        if loop=='idle': q=still(b,p,dict(shift=.032,look=20,stagger=.06)); q['arms'][-1]=dict(fk=(1+1.5*sin(w),10,8,6),roll=8,hand='fist'); q['arms'][1]=dict(to=(.055,.150,-.120+.005*cos(2*w)),pole=(1,-.4,-.7),dir=(-.80,.20,.45),thumb=(.45,-.1,.85),dirin='chest',hand='cup'); return q
        q=still(b,p,dict(shift=.030,look=0,stagger=.09,out=16)); q['head']=(24+4*sin(w),9+2*sin(2*w),-13+3*sin(w+.5)); q['chest']=(-5*sin(w),1+2*sin(w+1),4*sin(w)); t=.5-.5*cos(2*w); v=s.V0+s.VD*.40; c=s.bow(b,t)[0]
        q['arms'][-1]=dict(to=tuple(v+A(-.012,-.010,-.045)),pole=(-.3,-.2,-1),dir=(.10,.35,.93),thumb=(.75,.3,-.3),dirin='chest',hand='cup'); q['arms'][1]=dict(to=tuple(c),pole=(1,-.2,-.5),dir=tuple(nrm(A(-.80,.25,-.35))),thumb=(-.35,.30,.85),dirin='chest',hand='cup'); return q
    def bow(s,b,t):
        side=nrm(A(.93,.36,-.10)); m=s.V0+s.VD*.215+A(0,0,.045); return m+side*(.10+.34*t)-A(0,.03,-.01),m,side
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.016),(.1,.012),(.2,.010),(.33,.012),(.46,.010),(.52,.010),(.57,.014)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; G=[[],[]]; C=[legcaps(P,(.092,.072,.056)) for P in Ps]
        for P in Ps:
            S=s.top(P)
            for i,k in enumerate(SIDES): a=A([pi-k*1.20,pi-k*.60,pi-k*.02]); top=S.at(.145*b.tq,a,.010); R=heading(P); G[i].append(A([top+R@A(0,-1,0)*(.035*w_)+A(0,0,-.60*b.q*w_*1.)-R@A(0,.030*min(1,w_*4),0)+np.outer([.35,.1,0],R@A(k*-.05,0,0))*w_ for w_ in np.linspace(0,1,6)]))
        return {'tail%d'%i:follow(Ps,G[i],False,C,sec,1.34 if wk else 0,hz=1.3,damp=.28,drag=.9 if wk else 0,way=False,gust=None if wk else breeze(.3,i)) for i in (0,1)}
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk
        L=legs(P,'slim',.002); trousers(F,P,'umber',L,2.97)
        for k in SIDES: at=shoe(F,P,k,'dress','dark','umber'); F.line(L[k].at,[(u,1.57) for u in (1.2,1.5,1.8,2.0,2.3,2.6,2.92)],.0045,'gold',0,.002,3)
        S=s.top(P); I=trunk(P,((0,.022),(.12,.018),(.2,.008),(.3,.006))); shell(F,I,[.075,.10,.15,.20,.25,.32,.39,.46,.53],lambda i,j:'brown' if i<4 else 'white',t,16); 
        V=lambda h,x,l=0.: I.at(h,x,np.asarray(l)+.004); F.panel(V,lambda u,v:((.20+.10*u-.03*(1-abs(v))*(u<0))*t,.62*v*(1-.25*(u>0))),.0,.005,'brown',.0018,(3,5),.0); buttons(F,V,t,[],0,0) if 0 else None
        for h in (.13,.18,.23): o=V(h*t,0,.006); F.disc(o,V(h*t,0,.03)-o,.008,.005,'gold',.0006,6)
        hs=A([.135,.18,.24,.30,.36,.41,.45,.48,.505,.53]); a=np.linspace(0,T2,17); ga=np.interp(hs,[.135,.2,.3,.42,.53],[.62,.52,.40,.40,.46]); F.sheet(A([S.at(h*t,pi+(a-pi)*(pi-g_)/pi,0.) for h,g_ in zip(hs,ga)])[::-1],'ivory',.0030,.008,'purple')
        for k in SIDES: V_=[[S.at(h*t,k*x,.008+.005*sin(pi*u)) for u,x in zip((0,.5,1),np.linspace(a0,a1,3))] for h,a0,a1 in ((.235,.46,.50),(.32,.42,.74),(.40,.44,.98),(.435,.48,1.14),(.475,.50,1.14),(.52,.50,1.0))]; F.sheet(V_,'umber',.0022,.007); buttons(F,S,t,(.18,.245),k*.74,.006)
        for i in (0,1): g=finer(cloth['tail%d'%i],7,5); g=pushout(g,legcaps(P,(.118,.082,.060)),.006); F.sheet(g if i==0 else g[:,::-1],lambda r,c_:'gold' if r==5 else 'ivory',.0030,.008,'purple')
        buttons(F,S,t,(.15,),pi-.22,.012); buttons(F,S,t,(.15,),pi+.22,.012); F.line(S.at,[(h*t,pi) for h in (.15,.25,.35,.45)],.003,'line',0,.002,3)
        U=arms(P,'slim',.012); sleeves(F,P,'ivory',U,2.90)
        for k in SIDES: F.ring(U[k],[2.66,2.665,2.88,2.90],[-.002,.006,.007,-.003],'umber',.002,10); F.ring(U[k],[2.88,2.89,2.99,3.0],[-.006,.000,.004,-.006],'white',.0018,10)
        creases(F,None,U,None,t,mat='ivory*'); hands(F,P,'white',.96); neck(F,P,'void'); collar(F,S,t,'white',.505,.60,(.0,.010),.34,lining='white',n=11); o=I.at(.475*t,0,.012)
        for i,(x,z,w_) in enumerate(((0,.0,.026),(.0,-.040,.032),(.0,-.085,.022))): F.ball(o+S.spine(.47*t)[1]@A(x,.006-.004*i,z),(w_,.014,.030),'purple',.0016,n=7,m=3)
        H=skull(F,P,'void',12); hair(F,P,H,'brown',-.11,.05,1.15,11,.030,long=.03,curl=.02)
        HT=[(.052,.098,.108,.116,0),(.060,.102,.112,.120,0),(.110,.098,.107,.115,0),(.200,.100,.109,.117,-.004),(.262,.110,.120,.128,-.010),(.268,.104,.114,.122,-.010),(.269,.01,.01,.01,-.010)]; C=headset(P,HT); shell(F,C,[r[0] for r in HT],'umber',hk,16,.0034); F.ring(C,[.058*hk,.060*hk,.096*hk,.098*hk],[-.002,.006,.006,-.002],'purple',.0014,16); o=C.at(.078*hk,.9,.006); F.disc(o,C.at(.078*hk,.9,.03)-o,.014,.006,'gold',.001,7)
        brim(F,P,C,.056,np.arange(16)*T2/16,[-.004,.060],'umber',.0028,.007,lambda a:-.018*np.cos(a)**2+.026*np.sin(a)**2,'umber')
        def case(o,ax,nr,l=1.,mat='brown',edge='gold'):
            pr=[(-.335,.060),(-.325,.095),(-.24,.122),(-.15,.108),(-.07,.088),(.0,.098),(.06,.085),(.14,.056),(.27,.046),(.32,.040),(.328,.026)]; F.tube([o+ax*z*l for z,_ in pr],[r*l for _,r in pr],mat,.003,10,side=np.cross(ax,nr),flat=.48)
            for z in (-.20,.02,.22): F.box(o+ax*z*l+np.cross(ax,nr)*0+nr*.0+A(0,0,0),A([np.cross(ax,nr),nr,ax]).T,(.012,.118 if z<.1 else .05,.020),edge,.001,.2) if 0 else None
            return o
        if P.loop!='work':
            g=grip(P,-1,.085,.026); R=heading(P)@rx(radians(5*sin(2*T2*P.p-.6) if P.loop=='walk' else 0)); ax=R@nrm(A(0,1,.06)); nr=R@X*-1; o=g+R@A(-.004,-.015,-.125); case(o,ax,nr); F.tube([g+R@A(0,y,z) for y,z in ((-.060,-.030),(-.052,-.004),(0,.003),(.052,-.004),(.060,-.030))],.009,'dark',.0014,5)
            for y in (-.22,-.02): F.box(o+R@A(-.046,y,.045),R,(.014,.026,.034),'gold',.001,.2)
        else:
            o,R=P.spine(.455*t); W=lambda v:o+R@(A(v)*q); ax=R@s.VD; n_=nrm(R@A(.20,.06,.97)); sd=np.cross(ax,n_); B=W(s.V0); pr=[(0,.040),(.010,.072),(.060,.088),(.110,.078),(.150,.052),(.185,.052),(.225,.070),(.275,.072),(.318,.050),(.328,.022)]; F.tube([B+ax*z*q for z,_ in pr],[r*q for _,r in pr],'brown',.0026,10,side=sd,flat=.30); F.tube([B+ax*z*q+n_*h for z,h in ((.20,.026),(.34,.028),(.50,.020))],[.011,.012,.010],'dark',.0014,5,side=sd,flat=.6); F.tube([B+ax*z*q+n_*h for z,h in ((.50,.018),(.535,.012),(.555,-.010),(.545,-.022))],[.010,.011,.012,.009],'brown',.0014,6); F.tube([B+ax*.03*q+n_*.030,B+ax*.16*q+n_*.050,B+ax*.50*q+n_*.030],.0022,'white',0,3); F.box(B+ax*.165*q+n_*.034,A([sd,ax,n_]).T,(.046,.007,.036),'cream',.0008,.2)
            T_=.5-.5*cos(2*T2*P.p); h_,m_,sde=s.bow(b,T_); bw=nrm(R@sde); gp=W(m_)+bw*(.105+.34*T_)*q; tp=gp-bw*.66; F.tube([gp+bw*.03,gp-bw*.0+n_*.014,gp-bw*.33+n_*.026,tp+n_*.016,tp-bw*.006],[.006,.0055,.0045,.004,.003],'umber',.0012,5); F.tube([gp+n_*.0,tp+n_*.002],.0026,'white',0,3); F.box(gp-bw*.02+n_*.006,A([bw,np.cross(n_,bw),n_]).T,(.05,.010,.018),'dark',.0008,.2)
            case(A(-.46,.02,.064),nrm(A(.25,1,0)),Z); F.box(A(-.49,-.10,.10),np.eye(3),(.030,.026,.012),'gold',.001,.2)
class Guard:
    """Tall and heavy, a polished breastplate, striped sleeves, a helmet with a plume, a halberd."""
    key='D_5'; coarse=(.0023,10); name='guard'; body=dict(H=1.90,wide=1.20,chest=1.06,head=.97); gait=dict(L=1.34,T=1.16,swing=17,lean=0,elbow=12,abd=13,track=.088,bob=.020,out=8,twist=5); loops=dict(walk=1.16,idle=5.4,work=3.0)
    def spec(s,b,loop,p):
        w=T2*p; h=lambda z,x=.345,y=.16: dict(to=A(x*b.q,y*b.q,z*b.q),**{'in':'room'},pole=(1,-.5,-.5),dir=(-.10,.97,-.1),thumb=(0,.05,1),hand='hold')
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][1]=dict(to=(.19,.235+.018*sin(w),-.20+.010*cos(2*w)),pole=(1,-.6,-.6),dir=(-.10,.97,-.1),thumb=(0,.05,1),dirin='chest',hand='hold'); return q
        q=still(b,p,dict(shift=.012,stance=.145,out=18,stagger=0,abd=13,look=24 if loop=='idle' else 8,lean=-1)); s.up=0.
        if loop=='idle': q['arms'][1]=h(1.19)
        else: s.up=.16*float(ss(.08,.30,p)*(1-ss(.40,.50,p)))+.09*float(ss(.56,.68,p)*(1-ss(.74,.82,p))); q['arms'][1]=h(1.19+s.up); y,x,r=q['chest']; q['chest']=(y,x-14*s.up,r); q['arms'][-1]=dict(fk=(4,15,20,16+40*s.up),roll=24,hand='fist')
        return q
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; s.spec(b,P.loop,P.p); w=T2*P.p
        L=legs(P,'slim',.004); trousers(F,P,'dark',L,2.3,n=10,us=[1.7,1.84,1.94,2.04,2.16],seat='ivory'); breeches(F,P,[(0,.078),(.6,.110),(1.,.126,.116,.126),(1.4,.134,.130,.130),(1.68,.122,.124,.116),(1.84,.078,.082,.074),(2.2,.070)],[.5,.85,1.15,1.45,1.68,1.80,1.86],lambda i,j:'purple' if j%4==1 else 'ivory','gold',n=12)
        for k in SIDES: shoe(F,P,k,'boot','dark','umber')
        shaft(F,L,'dark',2.96,2.05,.012,n=11,flare=.014); [F.ring(L[k],[2.03,2.04,2.10,2.11],[.010,.030,.030,.010],'gold',.0012,10) for k in SIDES]
        pr=lambda h,a: .016*np.exp(-(np.where(a>pi,a-T2,a)/.20)**2)*bell(h/t,.30,.13); S=trunk(P,((-.1,.030),(.04,.030),(.10,.022),(.17,.016),(.3,.022),(.42,.016),(.48,.012),(.57,.014)),fold=pr)
        shell(F,S,[.38,.43,.475,.52],'ivory',t,16); shell(F,S,[.145,.16,.215,.28,.345,.41,.435,.445],'steel',t,18,.0036,[.0,.012,.010,.010,.010,.010,.010,.0]); F.ring(S,[.425*t,.428*t,.448*t,.450*t],[.004,.018,.016,.002],'gold',.0012,20); F.ring(S,[.150*t,.153*t,.175*t,.178*t],[.006,.020,.018,.006],'gold',.0012,20)
        for i,(h0,h1,l0,l1) in enumerate(((.145,.085,.014,.030),(.100,.030,.026,.044),(.045,-.030,.040,.060))): F.ring(S,[h0*t,h1*t,h1*t,(h1+.02)*t],[l0,l1,l1-.008,l1-.014],'steel' if i!=1 else 'steel',.0028,18)
        F.ring(S,[-.030*t,-.028*t,-.016*t,-.014*t],[.056,.066,.064,.052],'gold',.0010,18)
        o=S.at(.31*t,0,.014); n_=nrm(S.at(.31*t,0,.05)-o); R=frame_of(n_,P.Rc[:,2]); F.loft([[o+R@(A(x*r_,y_*r_,l)) for x,y_ in [(sin(a)*(.050 if i%2==0 else .026),cos(a)*(.050 if i%2==0 else .026)) for i,a in enumerate(np.arange(16)*T2/16)]] for r_,l in ((1.,-.006),(1.,.006),(.72,.010))],'gold',.0012); F.disc(o+n_*.010,n_,.017,.006,'purple',.001,8)
        for k in SIDES: strap(F,S.at,[(.425*t,k*.62),(.47*t,k*.95),(.485*t,k*1.7),(.47*t,k*2.3),(.425*t,k*2.6)],.040,.008,'gold',.0014,.010,2)
        U=arms(P,PUFF,.004,fold=.004); a=np.arange(10)*T2/10
        for k in SIDES: F.loft(U[k].at(A(PU+[2.5])[:,None],a[None,:]),lambda i,j:'purple' if i<6 and j%3==1 else 'ivory',.0032); F.ring(U[k],[1.45,1.46,1.56,1.57],[-.004,.008,.008,-.004],'gold',.0012,10); F.ring(U[k],[2.22,2.225,2.5,2.9,2.93],[.0,.010,.006,.010,.002],'steel',.0028,10); F.ring(U[k],[2.20,2.205,2.26,2.265],[.004,.015,.014,.004],'gold',.0010,12)
        hands(F,P,'dark',1.1,big=1.05); neck(F,P,'void'); collar(F,S,t,'ivory',.50,.60,(.002,.014),.20,lining='purple',n=12); H=skull(F,P,'void',12)
        HM=[(.030,.108,.116,.126,0),(.040,.114,.122,.132,0),(.080,.108,.118,.126,0),(.120,.084,.094,.100,0),(.145,.050,.058,.062,0),(.158,.014,.016,.018,0)]; C=headset(P,HM); shell(F,C,[r[0] for r in HM],'steel',hk,18,.0034); brim(F,P,C,.036,np.arange(20)*T2/20,[-.004,.082],'steel',.003,.007,lambda a:.072*np.abs(np.cos(a))**2.4-.030*np.sin(a)**2,'steel'); F.ring(C,[.034*hk,.036*hk,.054*hk,.056*hk],[-.002,.006,.006,-.002],'gold',.0012,18)
        for k in SIDES: F.panel(H.at,lambda u,v:((-.045+.070*u)*hk,k*(1.45+.30*v*(1-.25*(u<0)))),.008,.008,'steel',.0022,(3,3),.3); F.line(H.at,[(-.10*hk,k*1.15),(-.122*hk,k*.5),(-.126*hk,0)],.005,'dark',0,.010,4)
        fin=[]
        for x,h in ((-.75,.004),(-.3,.030),(.1,.046),(.5,.046),(.9,.030),(1.25,.004)): e=pi/2+x; d=A(0,cos(e),sin(e)); r=_hit(C,d); fin.append([C.o+C.R@(d*(r-.006)+A(s_*.012,0,0)) for s_ in (1,-1)]+[C.o+C.R@(d*(r+h*hk)+A(s_*.005,0,0)) for s_ in (-1,1)])
        F.loft(fin,'gold',.0020); rt=C.o+C.R@(A(0,-.100,.110)*hk); R=P.Rh; fl=.02*sin(w*(1 if P.loop!='walk' else 2)); plume(F,rt,[(R@A(0,-.06,.16)*hk,R@A(fl,-.26,.12)*hk,X),(R@A(.03,-.08,.11)*hk,R@A(.03+fl,-.26,.02)*hk,X),(R@A(-.03,-.05,.19)*hk,R@A(-.03+fl,-.20,.22)*hk,X)],'purple','white',.042)
        # the halberd
        g=grip(P,1); ax=nrm(A(.0,.02,1)) if P.loop!='walk' else nrm(heading(P)@A(.06,.03+.02*sin(w),1)); base=g-ax*((g[2]-s.up)/ax[2]) if P.loop!='walk' else g-ax*1.06*q; tp=base+ax*2.02*q; staff(F,base+ax*.02,tp,.0145,'brown',.0024,7); F.tube([base,base+ax*.06],[.008,.018],'steel',.0014,7); F.tube([tp-ax*.30,tp],[.019,.019],'steel',.0018,7); e=heading(P)@nrm(A(.35,1,0)); e=nrm(e-ax*np.dot(e,ax)); m=tp-ax*.16
        plate(F,m+e*.016,e,ax,[(0,.050),(.050,.050),(.105,.110),(.150,.120),(.168,.040),(.168,-.050),(.140,-.135),(.095,-.110),(.050,-.050),(0,-.050)],.014,lambda i,j:'steel',.0022,.88); plate(F,m-e*.016,-e,ax,[(0,.040),(.045,.030),(.135,-.035),(.050,-.020),(0,-.040)],.014,'steel',.0020,.85); plate(F,tp-ax*.01,e,ax,[(.016,0),(.030,.050),(.012,.150),(0,.300),(-.012,.150),(-.030,.050),(-.016,0)],.016,'steel',.0020,.7); F.tube([tp-ax*.02,tp+ax*.02],[.024,.022],'gold',.0014,7)
        z=tp-ax*.33; [F.tube([z,z+e*(.022*cos(a_))+np.cross(ax,e)*(.022*sin(a_))-ax*.05,z+e*(.020*cos(a_)+.01*sin(w))+np.cross(ax,e)*(.020*sin(a_))-ax*.13],[.006,.010,.004],'purple',.0012,4) for a_ in (0,1.57,3.14,4.71)]; F.tube([z+ax*.015,z-ax*.02],[.021,.021],'gold',.0012,7)
CAST=[Townsperson,Officer,Porter,Lady,Musician,Guard]
