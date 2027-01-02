"""Freedom: clean racing clothes, closed visors."""
from gear import *
from gear import _hit
class Courier:
    """Brisk, slim, a big bag at the hip."""
    key='F_0'; name='courier'; body=dict(H=1.74,wide=.98); gait=dict(L=1.36,T=1.0,bob=.024,swing=23,lean=4,elbow=17,elbow2=8); loops=dict(walk=1.0,idle=4.6,talk=4.0)
    def spec(s,b,loop,p):
        if loop=='walk': return walk(b,p,s.gait)
        q=still(b,p,dict(shift=.030 if loop=='idle' else .016,look=17 if loop=='idle' else 8)); g=.012*sin(T2*p)
        if loop=='idle': q['arms'][1]=dict(to=(.105+g*.3,.165,-.115),pole=(.9,-.5,-.7),dir=(-.62,.10,.76),thumb=(-.1,.97,-.2),dirin='chest',hand='fist') # a thumb behind the strap
        else: # shows the way
            q['arms'][1]=fkarm([(0,(10,14,30,62,30)),(.16,(52,22,6,42,40)),(.34,(78,26,-6,12,45)),(.52,(76,34,-8,10,45)),(.68,(46,20,18,58,35)),(.84,(18,12,34,72,30))],p,[(0,'loose'),(.2,'point'),(.6,'point'),(.78,'open')]); q['arms'][-1]=fkarm([(0,(2,10,24,30,30)),(.3,(8,12,34,48,40)),(.6,(4,14,24,40,50)),(.8,(20,14,26,66,60))],p,[(0,'loose'),(.5,'open')]); y,x,r=q['head']; q['head']=(y-20*float(ss(.1,.3,p)*(1-ss(.6,.8,p))),x+2*sin(2*T2*p),r); y,x,r=q['chest']; q['chest']=(y+7*float(ss(.1,.35,p)*(1-ss(.55,.8,p))),x,r)
        return q
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; w=T2*P.p
        L=legs(P,'slim',.004); trousers(F,P,'petrol',L,2.90)
        for k in SIDES:
            F.line(L[k].at,[(u,1.57) for u in np.linspace(1.1,2.8,9)],.006,'jade',0,.002,3); at=shoe(F,P,k,'sneaker','white','lime','white',lace='dark',cap_='jade'); F.panel(at,lambda u,v:(2.1+1.0*u,pi+.55*v),.001,.005,'jade',.001,(3,3),.2)
            F.panel(L[k].at,lambda s_,t_:(1.97+.13*s_,.75*t_),.003,.012,'dark',.002,(3,3),.5); F.ring(L[k],[2.78,2.80,2.87,2.90],[-.002,.007,.007,-.003],'dark',.002,10)
        S=trunk(P,((-.1,.014),(.06,.014),(.085,.014),(.12,.028),(.2,.026),(.33,.016),(.46,.012),(.52,.014),(.57,.016)),fold=lambda h,a:.004*np.cos(3*a+.8)*bell(h/t,.15,.035)+.003*np.cos(4*a)*bell(h/t,.24,.04))
        shell(F,S,[.02,.022,.045,.075,.115,.16,.22,.28,.34,.40,.445,.485,.52],'white',t)
        F.ring(S,[.018*t,.022*t,.068*t,.072*t],[-.003,.007,.007,-.003],'dark',.002,18)
        for k in SIDES:
            F.panel(S.at,lambda u,v:((.245+.13*u)*t,k*(1.50+(.34-.10*u)*v)),.0015,.005,'jade',.0012,(4,3),.10)
            F.line(S.at,[((.11+.06*i)*t,k*(.62+.06*i)) for i in range(3)],.0035,'petrol',0,.002,3)
        F.panel(S.at,lambda u,v:((.345+.035*u)*t,-.50+.20*v),.001,.005,'white',.0016,(3,3),.15); F.panel(S.at,lambda u,v:((.382+.010*u)*t,-.50+.215*v),.004,.005,'jade',.0010,(2,3),.0)
        # on the back: a broad arrow that shines in headlights
        for h,m,l in ((.405,'jade',.0),(.365,'petrol',.0)): strap(F,S.at,[((h+.045)*t,pi-.95),(h*t,pi-.45),((h-.045)*t,pi),(h*t,pi+.45),((h+.045)*t,pi+.95)],.026,.004,m,.0008,.002,1)
        zipper(F,S,t,'grey',.07,.50,pull='lime'); collar(F,S,t,'jade',.50,.59,gap=.28,lining='white')
        U=arms(P,'coat',.0); sleeves(F,P,'white',U,2.93)
        for k in SIDES: F.ring(U[k],[1.27,1.28,1.41,1.42],[-.002,.005,.005,-.002],'petrol',.0015,10); F.ring(U[k],[1.44,1.445,1.50,1.505],[-.002,.0045,.0045,-.002],'lime',.0008,10)
        creases(F,L,U,S,t,mat='white*',legm='petrol*'); hands(F,P,'dark',cuff='dark'); neck(F,P,'dark')
        H=headset(P,HELM); hk=b.hk; shell(F,H,[r[0] for r in HELM],'white',hk,20,.0034)
        F.panel(H.at,lambda u,v:((.012+.060*u-.014*(1-v*v)*(u<0)+.010*v*v)*hk,1.42*v),.001,.008,'dark',.002,(3,9),.10)
        F.panel(H.at,lambda u,v:((.014+.041*u+.008*v*v)*hk,1.30*v),.009,.005,'mint',.0008,(3,9),.16)
        F.panel(H.at,lambda u,v:((.020+.026*u)*hk,-.62+.07*v+.10*u),.0145,.002,'shine',0,(2,2),.0)
        F.panel(H.at,lambda u,v:((-.088+.014*u)*hk,.34*v),.001,.006,'dark',.001,(2,4),.3)
        ear(F,P,.004,1.66,H,.036,'dark','jade'); crest(F,P,H,'jade',0)
        # the bag at the left hip and its strap
        sw=radians(6*sin(2*w-.9)) if P.loop=='walk' else radians(1.0*sin(w-.5)); R=slerp(P.Rp,rz(atan2(P.Rp[1,0],P.Rp[0,0])),.7)@rz(radians(14))@rx(sw); o=P.root+R@(A(-.245,-.055,.035)*q); W=A(.115,.30,.235)*q; F.box(o,R,W,'white',.003,.28)
        at=lambda u,v,l=0.: o+np.stack([-(W[0]/2+np.asarray(l)+0*np.asarray(u)),np.asarray(v)+0*np.asarray(l),np.asarray(u)+0*np.asarray(l)],-1)@R.T
        F.panel(at,lambda u,v:((.045+.066*u)*q,.143*v*q),.001,.010,'jade',.002,(3,4),.12); F.panel(at,lambda u,v:((-.062+.030*u)*q,.10*v*q),.001,.006,'petrol',.0015,(2,3),.1); F.panel(at,lambda u,v:((-.018+.016*u)*q,.016*v*q),.010,.006,'lime',.001,(2,2),.0)
        for f,(h0,a0) in ((1,(.47,.62)),(-1,(.47,2.45))): strap(F,S.at,[(.495*t,.78 if f>0 else 2.3),(h0*t,a0),(.33*t,.10 if f>0 else 2.95),(.20*t,-.62 if f>0 else 3.85),(.09*t,-1.28 if f>0 else 4.72)],.042,.006,'dark',.0015,.008,2)

class Mechanic:
    """Broad, in overalls, cap and wrap visor, a spanner."""
    key='F_1'; name='mechanic'; body=dict(H=1.77,wide=1.17,belly=.028,leg=.97,head=1.0); gait=dict(L=1.22,T=1.08,swing=18,lean=3,elbow=20,abd=14,track=.095,out=11,list=4.2,sway=.028,roll2=2); loops=dict(walk=1.08,idle=5.0,work=2.6)
    def spec(s,b,loop,p):
        w=T2*p
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][1]['hand']='hold'; return q
        q=still(b,p,dict(stance=.15,abd=14,shift=.032 if loop=='idle' else .012,look=15 if loop=='idle' else 3,nod=0 if loop=='idle' else 14,lean=1 if loop=='idle' else 9))
        if loop=='idle': q['arms'][-1]=dict(to=(-.265,.02,-.33+.006*cos(2*w)),pole=(-1,-.35,.1),dir=(.55,.25,-.8),thumb=(.1,-.9,-.3),dirin='chest',hand='cup'); q['arms'][1]=dict(fk=(4,16,18,26+2*sin(w)),roll=20,hand='hold')
        else:
            t=.5-.5*cos(w); q['arms'][-1]=dict(to=(-.085,.300,.020+.008*sin(w)),pole=(-1,-.2,-.7),dir=(.75,.65,.05),thumb=(.1,.05,1),dirin='chest',hand='cup'); q['arms'][1]=dict(to=(.215-.055*t,.275+.045*sin(pi*t),.115-.155*t),pole=(1,-.3,-.35),dir=(-.80,.55,.25-.5*t),thumb=(.25+.1*t,-.05,1.),dirin='chest',hand='hold'); y,x,r=q['chest']; q['chest']=(y-5+8*t,x+2*t,r)
        return q
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; w=T2*P.p
        L=legs(P,'work',.002,fold=.008); trousers(F,P,'jade',L,2.84)
        for k in SIDES:
            shoe(F,P,k,'boot','dark','grey',lace='white'); shaft(F,L[k:k] if 0 else {k:L[k],-k:L[-k]},'dark',3.0,2.74,.012,n=10) if k==1 else None
            F.panel(L[k].at,lambda u,v:(1.98+.17*u,.85*v),.003,.010,'petrol',.002,(3,3),.25); pocket(F,L[k].at,1.42,1.45,.115,.52,.002,'jade','petrol',.008,.0018)
            F.line(L[k].at,[(u,1.57) for u in (1.56,1.8,2.0,2.3,2.7)],.003,'petrol',0,.002,3)
        S=trunk(P,((-.1,.012),(.1,.018),(.2,.016),(.33,.012),(.46,.008),(.52,.010),(.57,.012)),fold=lambda h,a:.004*np.cos(3*a+.8)*bell(h/t,.17,.04))
        shell(F,S,[.07,.11,.16,.21,.27,.33,.39,.44,.485,.52],'white',t,18)
        O=lambda h,a,l=0.: S.at(h,a,np.asarray(l)+.004); hs=A([.05,.10,.15,.20,.25]); a=np.arange(18)*T2/18; F.loft(S.at((hs*t)[:,None]+0*a,a[None,:],.0065),'jade',.003)
        F.panel(O,lambda u,v:((.325+.088*u)*t,.74*v*(1-.16*u)),.003,.007,'jade',.0026,(4,5),.06); pocket(F,O,.345*t,0,.032*t,.36,.009,'petrol',None,.005); F.panel(O,lambda u,v:((.345+.036*u)*t,.10+.035*v),.014,.006,'lime',.0008,(2,2),0)
        for k in SIDES:
            strap(F,O,[(.395*t,k*.52),(.45*t,k*.60),(.495*t,k*.98),(.485*t,k*2.0),(.42*t,k*2.45),(.32*t,k*2.72),(.24*t,k*2.85)],.044,.007,'jade',.0018,.006,2); F.buckle(S.at(.405*t,k*.53,.022),S.spine(.4*t)[1]@rz(-k*.5),.046,.030,.008,'grey')
        belt(F,S,t,.055,.052,'dark',.014,'lime',18)
        o,R=P.spine(.02*t); sw=rx(radians(5*sin(2*w-1)))if P.loop=='walk' else np.eye(3)
        F.box(o+R@(A(.205,-.03,-.065)*q*A(b.wide,1,1)),R@sw,A(.075,.135,.135)*q,'dark',.0024,.3); F.tube([o+R@(A(.215,y,-.0)*q*A(b.wide,1,1)) for y in (.0,.0)][:1]+[o+R@(A(.222,.005,.055)*q*A(b.wide,1,1))],[.010,.012],'lime',.0014,5); F.tube([o+R@(A(.21,-.055,.0)*q*A(b.wide,1,1)),o+R@(A(.217,-.058,.06)*q*A(b.wide,1,1))],[.008,.010],'white',.0014,5)
        U=arms(P,'coat',.002); sleeves(F,P,'white',U,2.30)
        for k in SIDES: F.ring(U[k],[2.16,2.17,2.30,2.31],[-.002,.012,.012,-.004],'white',.0024,10); F.ring(U[k],[2.28,2.5,2.9,3.02],[-.004,-.006,-.008,-.004],'dark',.0026,10)
        creases(F,L,U,None,t,mat='white*',legm='jade*'); hands(F,P,'dark',1.08,big=1.05); neck(F,P,'dark'); collar(F,S,t,'white',.50,.565,(.004,.016),.34,lining='white',n=11)
        H=skull(F,P,'dark',12); hk=b.hk; maskcloth(F,P,H,'white',n=12)
        F.panel(H.at,lambda u,v:((.022+.040*u-.010*(1-v*v)*(u<0))*hk,1.35*v),.010,.010,'dark',.002,(3,7),.2); F.panel(H.at,lambda u,v:((.024+.030*u)*hk,1.25*v),.019,.005,'mint',.0008,(3,7),.25); F.panel(H.at,lambda u,v:((.026+.018*u)*hk,-.55+.06*v+.1*u),.0245,.0015,'shine',0,(2,2),0)
        C=headset(P,[(.050,.098,.108,.118,0),(.060,.106,.116,.126,0),(.095,.104,.112,.124,0),(.128,.084,.086,.102,-.004),(.148,.050,.050,.062,-.008),(.155,.012,.012,.014,-.008)]); shell(F,C,[.050,.060,.095,.128,.148,.155],'jade',hk,16,.0032); F.ring(C,[.050*hk,.052*hk,.070*hk,.072*hk],[-.002,.004,.004,-.002],'white',.0016,16)
        brim(F,P,C,.060,np.linspace(-1.02,1.02,9),[-.004,.075],'petrol',.0026,.007,lambda a:-.018-.028*np.abs(np.sin(a))**2); ear(F,P,-.004,1.60,H,.046,'white','lime',.034,.55)
        c=[];n=[]
        for x in np.linspace(-1.45,1.45,9): d=A(sin(x),-.05,cos(x)*1.18+.02); c.append(P.skull+P.Rh@(d*(.135+.012*cos(x))*hk)); n.append(P.Rh@nrm(d))
        band3(F,c,n,.024*hk,.010,'dark',.0018)
        # the spanner in the right hand
        h=P.hand[1]; g=grip(P,1,.076,.030); ax=h['th']; sd=h['d']; staff(F,g-ax*.085,g+ax*.135,.0105,'grey',.0018,6); R=A([sd,np.cross(ax,sd),ax]).T
        for s_,e in ((1,.150),(-1,-.095)):
            m=g+ax*e; ring=[m+R@A(.030*sin(x),0,s_*(.020-.030*cos(x))) for x in np.linspace(.75,T2-.75,8)]; ring=[m+R@A(.028*sin(x),0,s_*(.016-.028*cos(x)*-1)) for x in np.linspace(.75,T2-.75,8)]; F.tube(ring,[.007,.011,.012,.013,.013,.012,.011,.007],'grey',.0018,5,side=R@Y)
        if P.loop=='work':
            h=P.hand[-1]; o=h['at']+h['d']*.085+h['pn']*.060; turned(F,o-h['pn']*.035,h['pn'],[(0,.030),(0,.085),(.012,.095),(.040,.095),(.052,.085),(.052,.060),(.046,.055),(.046,.022),(.062,.020),(.062,.004)],lambda i,j:'dark' if i in(1,2,3) else 'mint' if i==5 else 'white',.002,14)
        elif P.loop!='work':
            o=S.at(.06*t,-1.75,.05); turned(F,o,A(0,0,-1),[(0,.008),(0,.030),(.010,.034),(.030,.034),(.040,.030),(.040,.018),(.036,.016),(.036,.010),(.040,.010),(.040,.002)],lambda i,j:'dark' if i in(1,2,3) else 'mint' if i==5 else 'white',.0016,14)
class Commuter:
    """Tall and thin, a long white coat, a hat over a dark visor, a case."""
    key='F_2'; name='commuter'; body=dict(H=1.87,wide=.96,leg=1.03); gait=dict(L=1.42,T=1.1,swing=20,lean=2,elbow=12,elbow2=7,bob=.022); loops=dict(walk=1.1,idle=5.2,talk=4.4)
    def spec(s,b,loop,p):
        w=T2*p
        if loop=='walk':
            q=walk(b,p,s.gait); q['arms'][-1]=dict(fk=(2+7*cos(w-.3),15,8,5),roll=10,hand='fist'); return q
        q=still(b,p,dict(shift=.034 if loop=='idle' else .020,look=20 if loop=='idle' else 9,stagger=.06)); q['arms'][-1]=dict(fk=(1+1.5*sin(w),14,6,6),roll=8,hand='fist')
        if loop=='idle': q['arms'][1]=fkarm([(0,(18,10,42,86,30)),(.35,(20,11,44,92,30)),(.55,(20,11,44,90,34)),(.8,(17,10,42,84,30))],p,[(0,'loose')]) # looks at the watch
        else: q['arms'][1]=fkarm([(0,(24,20,28,70,70)),(.14,(38,24,14,62,95)),(.28,(30,22,20,74,80)),(.42,(42,26,10,56,100)),(.60,(34,20,40,104,60)),(.78,(30,18,40,98,50))],p,[(0,'open'),(.5,'open'),(.66,'point'),(.85,'loose')]); y,x,r=q['head']; q['head']=(y,x+3*sin(2*w+.5),r+2.5*sin(w+2))
        return q
    def cloth(s,b,lp,Ps,sec):
        G=[];C=[]
        for P in Ps: S=s.top(P); G.append(skirt_goal(P,S,.085,.50*b.q,(.265,.235),6,13,gap=.16,lift=.006)); C.append(legcaps(P,(.096,.076,.056)))
        wk=lp=='walk'; return dict(coat=follow(Ps,G,False,C,sec,1.42 if wk else 0,hz=1.5,damp=.30,drag=.9 if wk else 0,gust=None if wk else breeze(.5)))
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.030),(.08,.030),(.17,.022),(.26,.024),(.36,.018),(.46,.014),(.52,.016),(.57,.020)))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; w=T2*P.p
        L=legs(P,'slim',.006,fold=.006); trousers(F,P,'petrol',L,2.97,us=[1.35,1.6,1.84,1.94,2.04,2.16,2.38,2.60,2.69,2.78])
        for k in SIDES: shoe(F,P,k,'dress','dark','grey'); F.line(L[k].at,[(u,0.) for u in (1.5,1.75,1.95,2.15,2.5,2.9)],.0035,'line',0,.001,3)
        S=s.top(P); I=trunk(P,((0,.008),)); shell(F,I,[.06,.20,.34,.46,.53],'pale',t,12); strap(F,I.at,[(.50*t,0),(.42*t,0),(.30*t,0),(.20*t,0)],[.020,.036,.046,.030],.006,'dark',.0012,.004,2)
        hs=A([.085,.12,.17,.23,.30,.37,.43,.475,.505,.53]); a=np.linspace(.20,T2-.20,19); wd=lambda h: np.interp(h,[.085,.20,.36,.47,.53],[1.,1.,2.2,2.9,3.1]); G=A([S.at(h*t,pi+(a-pi)*(pi-.16*wd(h))/(pi-.20),0.) for h in hs]); F.sheet(G[::-1],'white',.0030,.008,'jade')
        g=finer(cloth['coat'],7,22); g=folds(g,6,.012,1.0,loop=False); g=clear(g,legcaps(P,(.096,.076,.056)),.012); F.sheet(g,lambda i,j:'jade' if i==5 else 'white',.0032,.008,'jade')
        belt(F,S,t,.095,.045,'petrol',.016,'jade',18,(.050,.044))
        for k in SIDES:
            # the long turned collar
            V=[]
            for h,a0,a1 in ((.215,.36,.44),(.30,.46,.78),(.385,.58,1.02),(.425,.66,1.20),(.47,.70,1.22),(.515,.62,1.10)): V.append([S.at(h*t,k*x,.008+.006*sin(pi*u)) for u,x in zip((0,.5,1),np.linspace(a0,a1,3))])
            F.sheet(V,'white',.0022,.007); pocket(F,S.at,.135*t,k*1.02,.016*t,.34,.004,'white',None,.006,.0018,(2,4))
        for i in range(2):
            for k in SIDES: o=S.at((.17+.075*i)*t,k*.36,.004); F.disc(o,S.at((.17+.075*i)*t,k*.36,.03)-o,.011,.005,'jade',.0008,6)
        strap(F,S.at,[(.085*t,pi),(.19*t,pi),(.33*t,pi),(.44*t,pi)],.006,.003,'line',0,.001,1); strap(F,S.at,[(.40*t,pi-1.15),(.375*t,pi-.5),(.37*t,pi),(.375*t,pi+.5),(.40*t,pi+1.15)],.018,.004,'jade',.0008,.003,1)
        U=arms(P,'coat',.004); sleeves(F,P,'white',U,2.93)
        for k in SIDES: F.ring(U[k],[2.74,2.745,2.90,2.94],[-.002,.006,.008,-.003],'white',.0022,10); strap(F,U[k].at,[(2.80,.3),(2.80,1.2),(2.80,2.1)],.020,.005,'jade',.001,.009,1)
        creases(F,None,U,None,t,mat='white*'); crease(F,S.at,[(.37*t,1.35),(.34*t,1.7),(.35*t,2.2)],.003,'white*'); crease(F,S.at,[(.20*t,2.2),(.17*t,2.5),(.175*t,2.9)],.003,'white*'); crease(F,S.at,[(.20*t,-2.2),(.18*t,-2.6),(.185*t,-2.9)],.003,'white*'); hands(F,P,'dark',cuff=None); neck(F,P,'dark')
        collar(F,S,t,'jade',.495,.60,(.004,.030),.62,lining='white',n=11,drop=.035)
        H=skull(F,P,'white',14,grow=.04); F.panel(H.at,lambda u,v:((-.018+.084*u+.022*v*v*(u<0))*hk,1.62*v),.004,.012,'dark',.0022,(3,9),.22); F.panel(H.at,lambda u,v:((.020+.012*u)*hk,1.18*v),.0185,.004,'mint',.0006,(2,9),.0); F.panel(H.at,lambda u,v:((-.030+.022*u)*hk,-.58+.05*v+.1*u),.0185,.0015,'grey',0,(2,2),0)
        C=headset(P,[(.055,.104,.116,.124,0),(.064,.112,.124,.132,0),(.100,.106,.118,.126,0),(.140,.098,.108,.116,0),(.152,.088,.098,.106,0),(.153,.02,.02,.02,0)]); shell(F,C,[.055,.064,.100,.140,.152,.153],'white',hk,16,.0032); F.ring(C,[.060*hk,.062*hk,.090*hk,.092*hk],[-.002,.004,.004,-.002],'jade',.0014,16)
        brim(F,P,C,.064,np.arange(18)*T2/18,[-.004,.066],'white',.0028,.007,lambda a:-.016*np.cos(a)**2+.012*np.sin(a)**2,'jade')
        # the case
        g=grip(P,-1,.085,.026); sw=radians(4*sin(2*w-.6)) if P.loop=='walk' else 0; R=heading(P)@rz(radians(4))@rx(sw); o=g+R@A(-.014,.01,-.175); F.box(o,R,(.085,.40,.27),'petrol',.003,.22); F.tube([g+R@A(0,y,z) for y,z in ((-.062,-.045),(-.055,-.004),(0,.003),(.055,-.004),(.062,-.045))],.010,'dark',.0016,5)
        for s_ in SIDES:
            at=lambda u,v,l=0.: o+np.stack([s_*(.0425+np.asarray(l)+0*np.asarray(u)),np.asarray(v)+0*np.asarray(l),np.asarray(u)+0*np.asarray(l)],-1)@R.T
            F.panel(at,lambda u,v:(.012+.016*u,.185*v),.001,.003,'jade',.001,(2,2),0)
            for y in (-.12,.12): F.panel(at,lambda u,v:(.085+.022*u,y+.018*v),.001,.006,'white',.001,(2,2),0)
class Fan:
    """Short, a jacket far too big, a striped scarf and a flag for the race."""
    key='F_3'; name='race fan'; body=dict(H=1.61,wide=1.10,leg=.95,head=1.08); gait=dict(L=1.16,T=.92,bob=.026,swing=18,abd=15,elbow=24,lean=3,out=9); loops=dict(walk=.92,idle=4.2,talk=1.9)
    def spec(s,b,loop,p):
        w=T2*p; hold=lambda a,**kw: dict(a,hand='hold',**kw)
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][1]=dict(to=(.27,.16+.02*sin(w),.02+.012*cos(2*w)),pole=(1,-.6,-.6),dir=(-.25,.95,.1),thumb=(.10,-.08+.05*sin(w),1),dirin='chest',hand='hold'); return q
        if loop=='idle': q=still(b,p,dict(abd=15,shift=.036,look=24)); q['arms'][1]=dict(to=(.28,.17,.0+.012*sin(w)),pole=(1,-.6,-.6),dir=(-.25,.95,.1),thumb=(.12+.06*sin(w),.02,1),dirin='chest',hand='hold'); return q
        u=.5-.5*cos(2*w); q=still(b,p,dict(abd=15,shift=.02,look=10,stance=.15)); r=q['root']; q['root']=(r[0],r[1],r[2]-.055+.045*u) # cheers: up twice in a round
        q['arms'][1]=dict(to=(.27+.03*sin(w),.16,.48+.13*u),pole=(1,.3,-.5),dir=(-.35,.55,.75),thumb=(.10+.28*sin(w),.05,1),dirin='chest',hand='hold'); q['arms'][-1]=dict(to=(-.27,.17,.34+.20*(.5-.5*cos(2*w-.7))),pole=(-1,.2,-.7),dir=(.1,.2,1),thumb=(.9,-.2,0),dirin='chest',hand='fist'); q['chest']=(5*sin(w),-4-3*u,4*sin(w)); q['head']=(8*sin(w),-10+4*u,5*sin(w+.5)); return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.026),(.0,.026),(.03,.030),(.07,.062),(.14,.066),(.24,.054),(.35,.036),(.45,.024),(.52,.022),(.57,.026)),fold=lambda h,a:.006*np.cos(4*a+.8)*bell(h/t,.09,.04)+.005*np.cos(3*a+2)*bell(h/t,.20,.05))
    def cloth(s,b,lp,Ps,sec):
        G=[[],[]]; C=[]
        for P in Ps:
            S=s.top(P); t=b.tq
            for i,(a,l,ou) in enumerate(((2.55,.52,(-.10,-.20,0)),(3.0,.40,(.16,-.16,0)))): o=S.at(.50*t,a,.055); G[i].append(tail_goal(P,o,(0,-.8,-.5),l*b.q,[.075,.080,.085,.088,.090,.092,.094],7,P.Rc@X,.9,ou))
            C.append([(P.spine(.10*t)[0],P.spine(.42*t)[0],.165*b.q,.165*b.q)])
        wk=lp=='walk'; out={}
        for i in (0,1): out['tail%d'%i]=follow(Ps,G[i],False,C,sec,1.16 if wk else 0,hz=1.15,damp=.25,drag=.85 if wk else .4,way=False,gust=breeze(.7 if not wk else 0,i*2.))
        return out
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; w=T2*P.p
        L=legs(P,'slim',.004); trousers(F,P,'dark',L,2.92,us=[1.5,1.84,1.94,2.04,2.16,2.34,2.52,2.72,2.80],n=10,seat='white')
        W=legs(P,'wide',-.004,fold=.004)
        for k in SIDES:
            a=np.arange(14)*T2/14; us=[.5,.85,1.1,1.35,1.6,1.82,1.90,1.905,1.86]; lf=[0,0,0,0,.002,.008,.012,.004,-.012]; F.loft(W[k].at(A(us)[:,None],a[None,:],A(lf)[:,None]),lambda i,j:'lime' if i==5 else 'white',.0032); shoe(F,P,k,'sneaker','jade','white','lime',lace='white',cap_='white')
            F.line(W[k].at,[(u,1.57) for u in (1.15,1.4,1.65,1.88)],.008,'jade',0,.004,3); F.ring(L[k],[2.50,2.505,2.60,2.605],[-.001,.004,.004,-.001],'lime',.0008,10)
        S=s.top(P); shell(F,S,[-.02,.0,.03,.06,.10,.16,.23,.30,.37,.43,.48,.52],'jade',t,20); F.ring(S,[-.018*t,-.012*t,.030*t,.036*t],[-.004,.006,.006,-.010],'white',.0024,18); F.ring(S,[.004*t,.006*t,.014*t,.016*t],[.002,.0085,.0085,.002],'lime',.0006,18)
        zipper(F,S,t,'white',.04,.50,r=.004)
        for k in SIDES: strap(F,S.at,[(.10*t,k*.62),(.17*t,k*.86)],.016,.006,'white',.0012,.003,2)
        # a big wheel sign on the back
        o=S.at(.27*t,pi,.0); n=nrm(S.at(.27*t,pi,.05)-o); R=frame_of(n,P.Rc[:,2]); F.loft([[S.at(.27*t+r*cos(a),pi-r*sin(a)*5.2,l) for a in np.arange(16)*T2/16] for r,l in ((.088,.000),(.088,.007),(.062,.007),(.062,.000))],'white',.0014,cap=(0,0)); strap(F,S.at,[(.225*t,pi+.28),(.27*t,pi+.02),(.325*t,pi-.28)],.018,.006,'lime',.0008,.005,2)
        U=arms(P,'puff',.004,fold=.008); sleeves(F,P,'white',U,2.86)
        for k in SIDES: F.ring(U[k],[2.80,2.81,2.95,2.97],[-.010,.002,.004,-.003],'jade',.0022,10); strap(F,U[k].at,[(.7,1.57),(1.2,1.57),(1.8,1.57),(2.1,1.57),(2.75,1.57)],.030,.005,'jade',.0012,.002,2); 
        creases(F,None,U,S,t,arm=.0034,body=.0036,mat='jade*',armm='white*'); hands(F,P,'dark',1.05)
        cowl(F,S,t,'white',.475,.60,.046,16,.0032,.009,.5,mat2='jade')
        for i in (0,1): F.sheet((lambda G:np.stack([lerp(G[:,0],G[:,1],u) for u in (0,.5,1)],1))(np.stack([cat(cloth['tail%d'%i][:,j],np.linspace(0,6,10)) for j in (0,1)],1)),lambda r,c:'jade' if (r//2)%2 else 'white',.0028,.010)
        H=headset(P,HELM); shell(F,H,[r_[0] for r_ in HELM],'white',hk,18,.0034)
        F.panel(H.at,lambda u,v:((.012+.060*u-.016*(1-v*v)*(u<0)+.010*v*v)*hk,1.42*v),.001,.008,'dark',.002,(3,9),.10); F.panel(H.at,lambda u,v:((.014+.041*u+.008*v*v)*hk,1.30*v),.009,.005,'mint',.0008,(3,9),.16); F.panel(H.at,lambda u,v:((.020+.026*u)*hk,-.62+.07*v+.10*u),.0145,.002,'shine',0,(2,2),.0)
        for k in SIDES: strap(F,H.at,[(.088*hk,k*.25),(.085*hk,k*.9),(.060*hk,k*1.7),(.02*hk,k*2.5)],.022,.006,'lime',.001,.002,2)
        ear(F,P,.004,1.66,H,.034,'jade','dark'); fin=[]
        for x,h in ((-.35,.004),(.1,.030),(.6,.062),(1.05,.085),(1.35,.082),(1.5,.02)): e=pi/2+x; d=A(0,cos(e),sin(e)); r=_hit(H,d); fin.append([H.o+H.R@(d*(r-.006)+A(s_*.014,0,0)) for s_ in (1,-1)]+[H.o+H.R@(d*(r+h*hk)+A(s_*.005,0,0)) for s_ in (-1,1)])
        F.loft(fin,'jade',.0026)
        # the flag
        h=P.hand[1]; g=grip(P,1); ax=h['th']; staff(F,g-ax*.20,g+ax*.62,.0085,'grey',.0016,6); F.ball(g+ax*.63,.016,'lime',.0012,n=6,m=3); bk=-(heading(P)@Y); bk=nrm(bk-ax*np.dot(bk,ax)); sd=np.cross(ax,bk); rows=[]
        for v in np.linspace(0,1,4): rows.append([g+ax*(.59-.26*v*(1-.35*u)-.10*u)+bk*(.40*u)+sd*(.045*u*sin(T2*(P.p*(2 if P.loop!='idle' else 1)-u*.9)+v)) for u in np.linspace(0,1,8)])
        F.sheet(rows,lambda i,j:'dark' if (i+j)%2 and j<6 else 'white' if j<6 else 'lime',.0024,.006)
class Clerk:
    """A neat waistcoat and a narrow skirt, a round helmet, a glass board to write on."""
    key='F_4'; name='clerk'; body=dict(H=1.69,wide=.90,hips=1.14,chest=.96,leg=1.02,head=1.02); gait=dict(L=1.16,T=.98,swing=18,track=.045,yaw=8,list=4.6,out=4,elbow=14,bob=.018); loops=dict(walk=.98,idle=4.8,work=3.2)
    def spec(s,b,loop,p):
        w=T2*p; board=dict(to=(-.075,.215,-.115),pole=(-1,-.5,-.6),dir=(.80,.50,.25),thumb=(-.2,-.10,1),dirin='chest',hand='cup')
        if loop=='walk': q=walk(b,p,s.gait); a=dict(board); a['to']=(-.075,.200,-.125+.006*cos(2*w)); q['arms'][-1]=a; return q
        q=still(b,p,dict(stance=.085,stagger=.05,out=9,shift=.032 if loop=='idle' else .018,look=16 if loop=='idle' else 4,nod=0 if loop=='idle' else 13))
        q['arms'][-1]=dict(board)
        if loop=='idle': q['arms'][1]=fkarm([(0,(0,8,22,24,24)),(.5,(3,9,24,30,24))],p)
        else:
            tap=.018*abs(sin(3*w)); x=.05+.055*sin(w); q['arms'][-1]=dict(board,to=(-.085,.255,-.130),thumb=(-.1,.72,.72),dir=(.92,.28,-.25)); q['arms'][1]=dict(to=(.135+x*.4,.235,-.010+tap),pole=(1,-.4,-.5),dir=(-.62,.62,-.42),thumb=(-.45,-.1,.9),dirin='chest',hand='point')
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.008),(.08,.008),(.2,.007),(.33,.012),(.46,.008),(.52,.010),(.57,.012)))
    def cloth(s,b,lp,Ps,sec):
        G=[];C=[]
        for P in Ps: S=s.top(P); G.append(skirt_goal(P,S,.10,.50*b.q,(.172,.150),6,16,lift=.004,power=.45)); C.append(legcaps(P,(.094,.072,.056)))
        wk=lp=='walk'; return dict(skirt=follow(Ps,G,True,C,sec,1.16 if wk else 0,hz=2.4,damp=.45,drag=.6 if wk else 0))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; w=T2*P.p
        L=legs(P,'slim',-.004,fold=.002); trousers(F,P,'dark',L,2.98,n=10,us=[1.3,1.6,1.84,1.94,2.04,2.16,2.34,2.55,2.75])
        for k in SIDES: shoe(F,P,k,'dress','white','jade'); shaft(F,{k:L[k],-k:L[-k]},'white',2.98,2.70,.010,n=10) if k==1 else None; F.line(L[k].at,[(2.72,0),(2.8,0),(2.95,0)],.0035,'jade',0,.012,3)
        S=s.top(P); g=finer(cloth['skirt'],7,22,True); g=folds(g,2,.006,.6); g=clear(g,legcaps(P,(.094,.072,.056)),.010); robe(F,g,'petrol','jade','dark',turn=.03)
        shell(F,S,[.07,.09,.13,.18,.24,.30,.35,.40,.44,.48,.52],'white',t,18)
        V=lambda h,a,l=0.: S.at(h,a,np.asarray(l)+.005); a=np.linspace(.0,T2,19)[:-1]; hs=[.052,.056,.10,.16,.24,.31,.36]; F.loft([S.at((h-(.030*(1+cos(x))**2/4 if i<2 else 0)+(0 if i<6 else .10*ss(.5,1.5,abs(pi-abs(x-pi)))-.02))*t,x,.0075) for i,h in enumerate(hs) for x in a] and [[S.at((h-(.030*(1+cos(x))**2/4 if i<2 else 0)+(0 if i<6 else .07*(1-cos(x))/2-.035*(1+cos(x))/2))*t,x,(.016 if i<3 else .0085) if i else .004) for x in a] for i,h in enumerate(hs)],'jade',.0026,cap=(0,0))
        for h in (.10,.16,.22,.28): o=V(h*t,0,.004); F.disc(o,V(h*t,0,.03)-o,.008,.004,'lime',.0006,6)
        for k in SIDES: F.line(V,[(.30*t,k*.55),(.26*t,k*.85),(.17*t,k*.75),(.10*t,k*.80)],.0026,'petrol',0,.003,3)
        strap(F,S.at,[(.10*t,pi-.5),(.105*t,pi),(.10*t,pi+.5)],.026,.005,'petrol',.001,.009,2)
        U=arms(P,'slim',.008); sleeves(F,P,'white',U,2.94)
        for k in SIDES: F.ring(U[k],[2.74,2.745,2.93,2.96],[-.002,.006,.007,-.003],'jade',.002,10)
        creases(F,None,U,None,t,mat='white*'); hands(F,P,'dark',.92,big=.94); neck(F,P,'dark'); collar(F,S,t,'white',.50,.575,(.002,.012),.30,lining='white',n=11)
        o=S.at(.505*t,0,.022); R=S.spine(.5*t)[1]
        for k in SIDES: F.loft([[o+R@A(k*x,y_,z*s_) for y_,s_ in ((.010,1),(.010,-1),(-.006,-1),(-.006,1))] for x,z in ((.004,.010),(.030,.026),(.050,.024),(.052,.018))],'lime',.0014)
        F.ball(o+R@A(0,.006,0),.013,'lime',.001,n=6,m=3)
        HB=[(-.118,.098,.060,.118,-.004),(-.108,.112,.072,.130,-.004),(-.060,.124,.110,.140,-.002),(-.005,.128,.136,.146,-.002),(.045,.124,.134,.143,-.002),(.085,.108,.116,.126,-.002),(.115,.082,.086,.098,-.004),(.136,.048,.050,.060,-.006),(.1445,.012,.012,.014,-.006)]; H=headset(P,HB); shell(F,H,[r[0] for r in HB],'white',hk,20,.0034)
        F.panel(H.at,lambda u,v:((-.008+.058*u+.016*v*v*(1 if u<0 else .2))*hk,1.05*v),.001,.008,'dark',.002,(3,9),.22); F.panel(H.at,lambda u,v:((-.004+.042*u+.010*v*v)*hk,.96*v),.009,.005,'mint',.0008,(3,9),.26); F.panel(H.at,lambda u,v:((.000+.026*u)*hk,-.48+.06*v+.10*u),.0145,.002,'shine',0,(2,2),.0)
        strap(F,H.at,[(.072*hk,x) for x in np.linspace(-pi,pi,9)],.018,.005,'jade',.001,.002,2); F.disc(H.at(.050*hk,1.35,.0),P.Rh@X,.024*hk,.014,'lime',.0014,8)
        h=P.hand[-1]; g=h['at']+h['d']*.10*q+h['pn']*.040*q; up=h['th']; n=h['pn']; sx=np.cross(up,n); R=A([sx,n,up]).T; o=g+R@A(0,.004,.045); F.box(o,R,(.172,.014,.235),'white',.002,.25,8)
        for s_,m in ((1,'mint'),(-1,'petrol')):
            at=lambda u,v,l=0.: o+np.stack([np.asarray(v)+0*np.asarray(l),s_*(.007+np.asarray(l)+0*np.asarray(u)),np.asarray(u)+0*np.asarray(l)],-1)@R.T; F.panel(at,lambda u,v:(.101*u,.071*v),.0005,.0015,m,0,(2,2),0)
class Elder:
    """Bent, round and slow, a quilted coat, a stick with a light."""
    key='F_5'; name='elder'; body=dict(H=1.66,wide=1.10,belly=.022,hunch=20,leg=.94,head=1.06); gait=dict(L=.80,T=1.34,bob=.010,swing=9,lean=3,track=.085,out=14,roll=.62,lift=.008,elbow=34,elbow2=4,abd=12,sink=.02,nod=5,list=2.6,sway=.026); loops=dict(walk=1.34,idle=5.6,sit=5.2); info=dict(seat=.46)
    def spec(s,b,loop,p):
        w=T2*p
        if loop=='walk':
            q=walk(b,p,s.gait); s.tip,h=cane(b,p,s.gait['L'],1,.28,.24,.84,.045); q['arms'][1]=dict(to=h-A(0,.075,-.02)*b.q,**{'in':'room'},pole=(.8,-.8,-.3),dir=(-.10,.88,-.45),thumb=(0,.45,.9),hand='fist',roll=0); return q
        if loop=='idle':
            q=still(b,p,dict(stance=.11,shift=.022,look=16,nod=5,abd=12)); s.tip=A(.05,.34*b.q,0.)
            for k in SIDES: q['arms'][k]=dict(to=A(.055+k*.035,.27-k*.008,.835+.012*(k==1))*b.q,**{'in':'room'},pole=(k*1.,-.5,-.5),dir=(-k*.35,.75,-.62),thumb=(-k*.75,.1,.45),hand='cup')
            return q
        q=sit(b,p,.46,dict(stance=.13,reach=.36,lean=4,nod=2)); s.tip=A(.02,.52*b.q,0.)
        for k in SIDES: q['arms'][k]=dict(to=A(.025+k*.035,.415-k*.008,.765+.012*(k==1)+.004*sin(2*w))*A(b.q,b.q,1),**{'in':'room'},pole=(k*1.,-.4,-.5),dir=(-k*.35,.75,-.62),thumb=(-k*.75,.1,.45),hand='cup')
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.030),(.0,.032),(.17,.030),(.33,.024),(.46,.016),(.52,.016),(.57,.020)),fold=lambda h,a:.0045*np.cos((h/t+.02)*T2/.085))
    def cloth(s,b,lp,Ps,sec):
        G=[];C=[]
        for P in Ps:
            S=s.top(P); g=skirt_goal(P,S,.02,.24*b.q,(.245,.225),5,14,gap=.10,lift=.0)
            if lp=='sit': g=sit_cloth(g,P,.20,.0,.07,.13,.06)
            G.append(g); C.append(legcaps(P,(.105,.085,.07)))
        wk=lp=='walk'; return dict(coat=follow(Ps,G,False,C,sec,.8 if wk else 0,hz=2.0,damp=.4,drag=.7 if wk else 0,way=lp!='sit'))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; w=T2*P.p; s.spec(b,P.loop,P.p); tip=s.tip
        L=legs(P,'work',.0,fold=.010); trousers(F,P,'petrol',L,2.97,n=12)
        for k in SIDES: shoe(F,P,k,'soft','white','grey'); 
        S=s.top(P); hs=np.arange(.02,.50,.0425); shell(F,S,list(hs)+[.50,.525],'pale',t,18,.0032)
        g=finer(cloth['coat'],6,19); g=pushout(g,legcaps(P,(.105,.085,.07)),.010) if P.loop=='sit' else clear(g,legcaps(P,(.105,.085,.07)),.010); F.sheet(g,lambda i,j:'jade' if i==4 else 'pale',.003,.014,'jade')
        strap(F,S.at,[(h*t,0.) for h in (.02,.12,.24,.36,.48)],.040,.006,'white',.0014,.003,2)
        for h in (.08,.18,.28,.38): o=S.at(h*t,0,.010); F.disc(o,S.at(h*t,0,.03)-o,.012,.005,'jade',.0008,7)
        for k in SIDES: pocket(F,S.at,.10*t,k*1.0,.045*t,.36,.004,'pale','jade',.008,.002)
        U=arms(P,'coat',.008,fold=.008); sleeves(F,P,'pale',U,2.90)
        for k in SIDES: F.ring(U[k],[2.78,2.785,2.93,2.95],[-.002,.008,.009,-.004],'jade',.0024,10); [F.line(U[k].at,[(u,x) for x in np.linspace(0,T2,8)],.0026,'pale*',0,.000,3) for u in (1.25,1.6)]
        creases(F,L,U,None,t,mat='pale*',legm='petrol*'); hands(F,P,'dark',1.05)
        cowl(F,S,t,'white',.475,.585,.042,14,.003,.006,.0,mat2='white')
        HE=[(-.118,.050,.056,.080,-.006),(-.100,.094,.108,.120,-.006),(-.055,.120,.136,.140,-.004),(-.005,.128,.146,.150,-.004),(.045,.126,.142,.150,-.004),(.090,.108,.120,.132,-.004),(.122,.076,.084,.096,-.006),(.140,.040,.044,.052,-.008),(.146,.010,.010,.012,-.008)]; H=headset(P,HE); shell(F,H,[r[0] for r in HE],lambda i,j:'jade' if i<2 else 'white',hk,18,.0034)
        F.panel(H.at,lambda u,v:((-.004+.074*u+.006*v*v)*hk,1.22*v),.001,.009,'white',.002,(3,9),.30); F.panel(H.at,lambda u,v:((-.004+.060*u)*hk,1.10*v),.010,.006,'dark',.0008,(3,9),.34); F.panel(H.at,lambda u,v:((.014+.010*u)*hk,.90*v),.0165,.003,'mint',0,(2,7),.3); F.panel(H.at,lambda u,v:((.030+.014*u)*hk,-.60+.10*v),.0165,.002,'grey',0,(2,2),0)
        ear(F,P,.0,1.72,H,.030,'jade','white')
        g=grip(P,1,.060,.028); ax=nrm(g-tip); top=tip+ax*(np.linalg.norm(g-tip)+.012); staff(F,tip,top,.0115,'white',.002,7,[.010,.011,.013]); F.tube([tip+ax*.004,tip+ax*.045],[.017,.014],'dark',.0014,7); F.tube([tip+ax*.10,tip+ax*.16],[.0145,.0145],'mint',.0008,7); F.ball(top+ax*.004,(.030,.030,.024),'jade',.0018,n=8,m=3)
CAST=[Courier,Mechanic,Commuter,Fan,Clerk,Elder]
