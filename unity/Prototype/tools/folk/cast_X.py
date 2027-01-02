"""The people of the Resistance: near black and dark purple, dust goggles, mended clothes."""
from gear import *
from gear import _hit
CARGO=[(0,.072),(.7,.094),(1.,.104,.100,.108),(1.3,.104,.104,.106),(1.6,.098,.100,.096),(1.9,.088,.094,.084),(2.05,.086,.088,.090),(2.3,.086,.084,.092),(2.5,.078,.078,.084),(2.62,.062,.064,.068),(3.,.052)]
def wraps(F,S,us,mat,lift=.004,n=10,w=.10):
    """Bands of cloth wound round an arm or a leg."""
    for i,u in enumerate(us): F.loft(S.at(A([u,u+.01,u+w-.01,u+w])[:,None]+.030*np.sin(np.arange(n)*T2/n+i)[None,:],(np.arange(n)*T2/n)[None,:],A([-.004,lift,lift,-.004])[:,None]),mat,.0014,cap=(0,0))
def boots(F,P,L,mat='black',sole='coat',lace='bone',top=2.60,n=10,turn='trim'):
    for k in SIDES: shoe(F,P,k,'boot',mat,sole,lace=lace)
    shaft(F,L,mat,2.97,top,.010,n=n); [F.ring(L[k],[top-.005,top,top+.05,top+.055],[.0,.016,.016,.0],turn,.0014,n) for k in SIDES]
class Lookout:
    """A hood with goggles, a long scarf, cargo trousers."""
    key='X_0'; name='lookout'; body=dict(H=1.75,wide=1.0); gait=dict(L=1.34,T=.98,swing=21,lean=7,elbow=18,abd=11,nod=3,bob=.024); loops=dict(walk=.98,idle=4.6,talk=3.8)
    def spec(s,b,loop,p):
        w=T2*p
        if loop=='walk': return walk(b,p,s.gait)
        q=still(b,p,dict(shift=.032 if loop=='idle' else .018,look=26 if loop=='idle' else 10,stagger=.07,lean=4,nod=2))
        if loop=='idle': # hands in front of the chest, one rubs the other
            r=.012*sin(3*w); q['arms'][1]=dict(to=(.060,.205,-.235+r),pole=(1,-.5,-.6),dir=(-.72,.45,.30),thumb=(.1,.35,.9),dirin='chest',hand='cup'); q['arms'][-1]=dict(to=(-.065,.215,-.255-r),pole=(-1,-.5,-.6),dir=(.72,.45,.20),thumb=(-.1,.35,.9),dirin='chest',hand='cup')
        else: # quietly, close: points down the road with the thumb, then a hand on the chest
            q['arms'][1]=fkarm([(0,(16,12,30,92,40)),(.16,(40,22,20,84,80)),(.34,(52,40,-14,40,60)),(.48,(50,42,-16,34,60)),(.66,(30,14,42,104,40)),(.84,(26,12,44,108,40))],p,[(0,'cup'),(.2,'point'),(.52,'point'),(.7,'flat')]); q['arms'][-1]=fkarm([(0,(6,12,24,30,30)),(.35,(18,18,20,64,70)),(.7,(10,12,26,40,40))],p,[(0,'loose'),(.35,'open')]); y,x,r=q['head']; q['head']=(y-22*float(ss(.2,.34,p)*(1-ss(.5,.64,p))),x+3*sin(2*w),r+4*sin(w)); y,x,r=q['chest']; q['chest']=(y-7*float(ss(.2,.36,p)*(1-ss(.5,.66,p))),x+2,r)
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.026),(.0,.026),(.08,.026),(.17,.022),(.3,.022),(.42,.018),(.50,.022),(.57,.026)),fold=lambda h,a:.005*np.cos(3*a+.6)*bell(h/t,.13,.05))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; G=[[],[]]; C=[bodycaps(P,.145)+legcaps(P,(.11,.08,.06),mid=False) for P in Ps]
        for P in Ps:
            S=s.top(P)
            for i,(a,l,o_) in enumerate(((2.75,.66,(-.06,-.20,0)),(3.25,.52,(.14,-.16,0)))): o=S.at(.50*b.tq,a,.050); G[i].append(tail_goal(P,o,(0,-.8,-.5),l*b.q,[.085,.095,.105,.112,.118,.122,.126],7,P.Rc@X,.9,o_))
        return {'t%d'%i:follow(Ps,G[i],False,C,sec,1.34 if wk else 0,hz=1.1,damp=.22,drag=.9 if wk else .4,way=False,gust=breeze(.9 if not wk else .0,i*1.7)) for i in (0,1)}
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; L=legs(P,CARGO,.0,fold=.008); trousers(F,P,'coat',L,2.66); boots(F,P,L)
        for k in SIDES: pocket(F,L[k].at,1.48,1.45,.13,.58,.002,'coat','trim',.012,.0018); F.panel(L[k].at,lambda u,v:(1.98+.15*u,.85*v),.003,.010,'black',.002,(3,3),.25)
        F.ring(L[1],[1.16,1.17,1.26,1.27],[-.002,.010,.010,-.002],'black',.0016,10); strap(F,L[1].at,[(1.18,1.57),(1.0,1.57)],.03,.006,'black',.001,.01,1)
        S=s.top(P); shell(F,S,[-.05,-.035,.0,.05,.10,.16,.23,.30,.37,.43,.48,.52],'black',t,18); F.ring(S,[-.050*t,-.046*t,-.014*t,-.010*t],[-.004,.005,.005,-.002],'coat',.0016,18); zipper(F,S,t,'trim',-.01,.48,r=.0045); F.panel(S.at,lambda u,v:((.055+.075*u)*t,(.80-.10*u)*v),.002,.012,'coat',.002,(3,5),.10)
        for k in SIDES: F.line(S.at,[(.31*t,k*.20),(.303*t,k*.55),(.30*t,k*.9),(.305*t,k*1.3)],.0035,'trim',0,.005,3)
        belt(F,S,t,.185,.046,'coat',.010,'steel',18,(.046,.038)); pouch(F,S,t,.16,-1.45,(.095,.050,.115),'coat','trim','steel',.012); pouch(F,S,t,.16,1.75,(.075,.045,.095),'coat','trim','steel',.012)
        U=arms(P,'coat',.002); sleeves(F,P,'black',U,2.82); [F.ring(U[k],[2.74,2.745,2.84,2.86],[-.002,.007,.008,-.003],'coat',.0018,10) for k in SIDES]; patch(F,U[1].at,1.95,2.9,.13,.60,'purple','bone',.004); F.ring(U[-1],[1.36,1.37,1.52,1.53],[-.002,.006,.006,-.002],'purple',.0016,10)
        creases(F,L,U,None,t,mat='trim*',legm='coat*'); W=arms(P,'slim',.0,fold=.001); wraps(F,W[1],(2.78,2.86),'bone',.006,8); hands(F,P,'coat'); cowl(F,S,t,'violet',.46,.60,.046,16,.0032,.010,.4,mat2='purple')
        for i in (0,1): tail(F,cloth['t%d'%i],'purple' if i==0 else 'violet',9,3,.008,.0028,.014,end='trim')
        H=skull(F,P,'void',12); hood(F,P,'black','coat',trim='trim',n=16,big=1.02,peak=.022); goggles(F,P,H,z=.008,wide=.80)
class Trench:
    """Tall, a heavy long coat with the collar up, a knitted cap, goggles and a cloth over the mouth."""
    key='X_1'; name='trench coat'; body=dict(H=1.88,wide=1.06,leg=1.02); gait=dict(L=1.36,T=1.12,swing=14,lean=6,elbow=14,abd=9,out=9,nod=5,bob=.020); loops=dict(walk=1.12,idle=5.4,sit=5.0); info=dict(seat=.46); coarse=(.0022,10)
    def spec(s,b,loop,p):
        w=T2*p; pk=lambda k,f=0.: dict(to=(k*.225,.075+f,-.455),pole=(k*1.,-.8,-.1),dir=(-k*.25,.45,-.85),thumb=(-k*.3,.9,.4),dirin='chest',hand='cup')
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][-1]=pk(-1,.012*sin(w)); return q
        if loop=='idle': q=still(b,p,dict(shift=.036,look=20,lean=4,nod=4,stagger=.04)); q['arms'][1]=pk(1); q['arms'][-1]=pk(-1); return q
        q=sit(b,p,.46,dict(stance=.17,reach=.42,lean=27,nod=-4,tuck=-4,look=14)); r=.008*sin(2*w)
        for k in SIDES: q['arms'][k]=dict(to=A(k*.045,.52+k*.012,.60+r)*A(b.q,b.q,1),**{'in':'room'},pole=(k*1.,.2,-.5),dir=(-k*.62,.70,-.20),thumb=(0,.35,.9),hand='cup')
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.030),(.06,.030),(.13,.026),(.18,.018),(.26,.022),(.36,.022),(.46,.016),(.52,.018),(.57,.024)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; r=(.104,.086,.070); G=[]
        for P in Ps: g=skirt_goal(P,s.top(P),.10,.66*b.q,(.265,.250),7,13,gap=.14,lift=.004); G.append(sit_cloth(g,P,.44,.20,.08,.17,.07,gap=.14) if lp=='sit' else g)
        return dict(coat=follow(Ps,G,False,[legcaps(P,r) for P in Ps],sec,1.36 if wk else 0,hz=1.35,damp=.30,drag=.9 if wk else 0,way=lp!='sit',gust=None if wk else breeze(.35)))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; r=(.104,.086,.070); L=legs(P,'work',.0,fold=.008); trousers(F,P,'black',L,2.72,us=[1.3,1.6,1.84,1.94,2.04,2.16,2.38,2.58]); boots(F,P,L,top=2.66)
        S=s.top(P); I=trunk(P,((0,.006),)); shell(F,I,[.08,.2,.32,.44,.53],'black',t,12); hs=A([.135,.19,.25,.32,.39,.44,.48,.53]); a=np.linspace(0,T2,18); ga=np.interp(hs,[.135,.25,.42,.53],[.03,.06,.50,.66]); F.sheet(A([S.at(h*t,pi+(a-pi)*(pi-g_)/pi,0.) for h,g_ in zip(hs,ga)])[::-1],'coat',.0032,.009,'purple')
        g=finer(cloth['coat'],7,20); g=folds(g,5,.014,.8,loop=False); g=pushout(g,legcaps(P,r),.012) if P.loop=='sit' else clear(g,legcaps(P,r),.012); F.sheet(g,lambda i,j:'trim' if i==5 and 0 else 'coat',.0032,.009,'purple')
        belt(F,S,t,.135,.056,'black',.018,'steel',18,(.052,.044)); 
        for k in SIDES:
            V=[[S.at(h*t,k*x,.010+.008*sin(pi*u)) for u,x in zip((0,.5,1),np.linspace(a0,a1,3))] for h,a0,a1 in ((.255,.14,.20),(.33,.30,.74),(.40,.46,1.04),(.44,.52,1.16),(.49,.56,1.10))]; F.sheet(V,'trim',.0024,.008); pocket(F,S.at,.165*t,k*1.05,.020*t,.26,.003,'coat','trim',.007,.0016,(2,3)) if 0 else None; buttons_(F,S,t,(.19,.25),k*.34)
        a2=np.linspace(1.75,T2-1.75,9); F.sheet([S.at((h-.030*np.cos((a2-pi)*1.0)**2*(i==0))*t,a2,l) for i,(h,l) in enumerate(((.315,.030),(.38,.026),(.45,.018),(.50,.006)))][::-1],'coat',.0026,.008,'purple')
        U=arms(P,'coat',.008); sleeves(F,P,'coat',U,2.94)
        for k in SIDES: F.ring(U[k],[2.70,2.71,2.92,2.96],[-.002,.010,.012,-.003],'coat',.0022,10); strap(F,U[k].at,[(2.64,.2),(2.64,1.3),(2.64,2.6)],.020,.006,'black',.0012,.010,1); F.panel(U[k].at,lambda u,v:(.62+.26*u,pi/2+.34*v),.004,.008,'trim',.0014,(2,3),.0); o=U[k].at(.42,pi/2,.012); F.disc(o,U[k].at(.42,pi/2,.05)-o,.010,.005,'steel',.0008,6)
        patch(F,S.at,.24*t,2.45,.040*t,.17,'trim','bone',.002); creases(F,L,U,None,t,mat='coat*',legm='trim*'); hands(F,P,'black',1.05); neck(F,P,'void'); collar(F,S,t,'coat',.49,.635,(.004,.046),.55,lining='purple',n=11,drop=.03)
        H=skull(F,P,'void',12); maskcloth(F,P,H,'black',-.128,-.022,.008,12)
        C=headset(P,[(.030,.099,.106,.116,0),(.042,.107,.114,.124,0),(.072,.107,.114,.124,0),(.078,.102,.109,.119,0),(.110,.088,.092,.106,-.002),(.138,.056,.058,.072,-.006),(.150,.016,.016,.02,-.008)],fold=lambda h,a:.0022*np.cos(8*a)); shell(F,C,[.030,.042,.072,.078,.110,.138,.150],lambda i,j:'trim' if i<2 else 'grey',hk,16,.0032); goggles(F,P,H,z=.002,wide=.84,frame='trim',band_='black')
def buttons_(F,S,t,hs,a,lift=.004,mat='steel',r=.011):
    for h in hs: o=S.at(h*t,a,lift); F.disc(o,S.at(h*t,a,lift+.03)-o,r,.006,mat,.0008,6)
class Cook:
    """Stout, sleeves rolled up, an apron, a knotted head cloth, a pot and a ladle."""
    key='X_2'; name='cook'; body=dict(H=1.69,wide=1.22,belly=.058,leg=.94,chest=1.02,hips=1.05); gait=dict(L=1.06,T=1.06,swing=15,lean=0,elbow=20,abd=15,track=.098,out=13,list=4.6,sway=.030,roll2=2.4); loops=dict(walk=1.06,idle=4.8,work=2.4)
    def spec(s,b,loop,p):
        w=T2*p
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][-1]=dict(fk=(3+6*cos(w-.3),17,6,8),roll=8,hand='fist'); q['arms'][1]['hand']='hold'; return q
        q=still(b,p,dict(stance=.14,abd=15,shift=.030 if loop=='idle' else .014,look=14 if loop=='idle' else 5,nod=0 if loop=='idle' else 15,lean=-2 if loop=='idle' else 5,out=15))
        if loop=='idle': q['arms'][-1]=dict(fk=(3+1.5*sin(w),17,6,8),roll=8,hand='fist'); q['arms'][1]=dict(to=(.150,.225,-.040+.014*sin(w)),pole=(1,-.4,-.9),dir=(-.35,.55,.75),thumb=(-.35,-.45+.14*sin(2*w),.9),dirin='chest',hand='hold')
        else: q['arms'][-1]=dict(to=(-.175,.285,-.315+.004*sin(w)),pole=(-1,-.5,-.5),dir=(.34,.90,-.18),thumb=(.15,.15,1),dirin='chest',hand='cup'); q['arms'][1]=dict(to=(.060+.045*cos(w),.315+.036*sin(w),-.085+.010*sin(2*w)),pole=(1,-.4,-.3),dir=(-.55,.62,-.50),thumb=(-.10*cos(w),-.12*sin(w),1),dirin='chest',hand='hold'); y,x,r=q['chest']; q['chest']=(y+3*cos(w),x+2*sin(w),r)
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.014),(.1,.014),(.2,.012),(.33,.012),(.46,.010),(.52,.012),(.57,.016)),fold=lambda h,a:.004*np.cos(4*a+.5)*bell(h/t,.09,.04))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; a=np.linspace(-1.30,1.30,9); G=[skirt_goal(P,s.top(P),.115,.50*b.q,(.225,.235),6,9,lift=.014,angles=a) for P in Ps]; return dict(apron=follow(Ps,G,False,[legcaps(P,(.108,.090,.075)) for P in Ps],sec,1.06 if wk else 0,hz=1.8,damp=.36,drag=.5 if wk else 0,way=False))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; L=legs(P,'work',.0,fold=.008); trousers(F,P,'black',L,2.72); boots(F,P,L,top=2.68)
        S=s.top(P); shell(F,S,[.05,.085,.13,.18,.24,.30,.36,.42,.475,.52],'grey',t,18); buttons_(F,S,t,(.42,.46),0,.002,'bone',.008)
        V=lambda h,a,l=0.: S.at(h,a,np.asarray(l)+.008); F.panel(V,lambda u,v:((.255+.135*u)*t,(.84-.16*u)*v),.002,.008,'trim',.0026,(5,7),.08); g=finer(cloth['apron'],7,13); g=folds(g,3,.008,.4,1.,False); g=clear(g,legcaps(P,(.108,.090,.075)),.012,mid=P.root-heading(P)@Y*.12); F.sheet(g,lambda i,j:'grey' if i==5 else 'trim',.0030,.008,'coat'); pocket(F,V,.20*t,0,.040*t,.36,.009,'grey',None,.006,.0016)
        belt(F,S,t,.125,.030,'black',.022,None,18); strap(F,S.at,[(.385*t,.66),(.455*t,.80),(.53*t,1.5),(.55*t,pi),(.53*t,-1.5),(.455*t,-.80),(.385*t,-.66)],.028,.006,'black',.0014,.008,2); patch(F,V,.315*t,-.34,.026*t,.15,'purple','bone',.010)
        kb=S.at(.125*t,pi,.030); [F.tube([kb,kb+A(k*.035,-.02,.012),kb+A(k*.050,-.022,-.018),kb+A(k*.012,-.01,-.004)],[.008,.012,.010,.006],'black',.0014,5,flat=.5) for k in SIDES]; [F.tube([kb,kb+A(k*.014,-.012,-.07),kb+A(k*.030+.01*sin(T2*P.p),-.008,-.16)],[.008,.011,.008],'black',.0014,4,flat=.5) for k in SIDES]
        U=arms(P,'coat',.004); sleeves(F,P,'grey',U,2.08); W=arms(P,'slim',.006,fold=.002); a=np.arange(9)*T2/9
        for k in SIDES: F.ring(U[k],[1.92,1.93,2.10,2.11],[-.002,.014,.014,-.006],'grey',.0024,10); F.loft(W[k].at(A([2.02,2.2,2.45,2.7,2.98])[:,None],a[None,:]),'black',.0026); wraps(F,W[k],(2.60,2.70,2.80) if k==1 else (2.76,),'bone' if k==1 else 'purple',.006,8)
        creases(F,L,U,None,t,mat='grey*',legm='trim*'); hands(F,P,'coat',1.12,big=1.04); neck(F,P,'void'); cowl(F,S,t,'black',.475,.575,.026,14,.0026,.005,.8)
        H=skull(F,P,'void',12); maskcloth(F,P,H,'black',-.128,-.022,.008,12); C=headset(P,[(.022,.097,.104,.114,0),(.034,.103,.110,.120,0),(.070,.104,.110,.120,0),(.105,.088,.090,.106,-.004),(.130,.058,.056,.074,-.008),(.140,.016,.016,.02,-.01)],fold=lambda h,a:.003*np.cos(5*a+h*40)); shell(F,C,[.022,.034,.070,.105,.130,.140],'violet',hk,16,.0032); kn=C.at(.030*hk,pi,.008); R=P.Rh; F.ball(kn,A(.020,.014,.016)*hk,'purple',.0018,R,7,3); sw=.02*sin(T2*P.p*2-.5)*(P.loop=='walk'); [F.sheet([[kn+R@(A(k*.01+x*.010,-.006,.0))*hk,kn+R@(A(k*.03+x*.022,-.030-sw,-.055))*hk,kn+R@(A(k*.045+x*.030,-.034-sw*2,-.125))*hk] for x in (-1,0,1)],'purple',.0018,.006) for k in SIDES]; goggles(F,P,H,z=.000,wide=.84)
        # ladle and pot
        g=grip(P,1); ax=P.hand[1]['th']; fw=P.hand[1]['d']; dn=-ax if P.loop=='work' else ax; e=g+dn*.24*q; staff(F,g-dn*.11,e,.0075,'steel',.0014,6); bw=nrm(fw-dn*np.dot(fw,dn)); F.ball(e+bw*.026+dn*.010,(.036,.036,.024),'steel',.0016,A([np.cross(bw,dn),bw,dn]).T,9,3)
        if P.loop=='work': o,R=P.spine(.455*t); o=o+R@(A(-.045,.325,-.43)*q); R=heading(P)
        else: R=heading(P)@rx(radians(5*sin(2*T2*P.p-.6) if P.loop=='walk' else 0)); g2=grip(P,-1,.085,.026); o=g2+R@A(0,0,-.255)*q; F.tube([g2+R@(A(0,.112*cos(x),-.115+.115*sin(x))*q) for x in np.linspace(0,pi,8)],.0055,'steel',.0012,5)
        turned(F,o,R[:,2],[(0,.060*q),(.0,.092*q),(.018*q,.112*q),(.075*q,.118*q),(.130*q,.112*q),(.136*q,.124*q),(.148*q,.124*q),(.148*q,.108*q),(.110*q,.104*q)],lambda i,j:'violet' if i>=7 else 'steel' if i in (4,5,6) else 'black',.0028,14)
        for s_ in SIDES: F.tube([o+R@(A(.110*s_*(1 if P.loop=='work' else 0),.110*s_*(0 if P.loop=='work' else 1),.100)*q),o+R@(A(.126*s_*(1 if P.loop=='work' else 0),.126*s_*(0 if P.loop=='work' else 1),.118)*q)],[.010,.008],'steel',.0012,6)
class Scout:
    """Light and quick: a leather cap with ear flaps, goggles, a rucksack with a rolled mat, field glasses."""
    key='X_3'; name='scout'; coarse=(.0025,11); body=dict(H=1.66,wide=.94,leg=1.02,head=1.03); gait=dict(L=1.38,T=.92,swing=19,lean=9,elbow=26,elbow2=12,bob=.026,abd=10); loops=dict(walk=.92,idle=4.2,work=4.0)
    def spec(s,b,loop,p):
        w=T2*p; th=lambda k: dict(to=(k*.125,.155,-.120),pole=(k*1.,-.7,-.5),dir=(-k*.35,.25,.9),thumb=(-k*.9,-.2,-.2),dirin='chest',hand='fist')
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][1]=th(1); return q
        if loop=='idle': q=still(b,p,dict(shift=.038,look=30,stagger=.08,lean=3)); q['arms'][1]=th(1); q['arms'][-1]=th(-1); return q
        u=s.up(p); pan=14*sin(w*1.0+.6)*u; q=still(b,p,dict(shift=.014,look=0,stagger=.10,lean=5)); q['chest']=(pan*.8,5-5*u,0); q['head']=(pan,2-3*u,0); o=s.eye(b,p,u)
        for k in SIDES: q['arms'][k]=dict(to=tuple(o+A(k*.080,-.045,-.062)),pole=(k*.9,-.1,-1),dir=(-k*.30,.55,.72),thumb=(-k*.75,.0,.45),dirin='chest',hand='cup')
        return q
    def up(s,p): return float(ss(.02,.20,p)*(1-ss(.78,.96,p)))
    def eye(s,b,p,u): return lerp(A(0,.235,-.115),A(0,.215,.265),u)
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.022),(.04,.024),(.10,.028),(.17,.022),(.3,.018),(.42,.014),(.50,.016),(.57,.018)),fold=lambda h,a:.005*np.cos(4*a+.6)*bell(h/t,.12,.04))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; L=legs(P,'slim',.003); trousers(F,P,'black',L,2.6,n=10,us=[.3,.9,1.1,1.3,1.6,1.84,1.94,2.04,2.16,2.4]); boots(F,P,L,'coat','black','bone',2.52)
        for k in SIDES: F.panel(L[k].at,lambda u,v:(1.98+.16*u,.90*v),.003,.012,'trim',.002,(3,3),.25); F.ring(L[k],[2.14,2.145,2.20,2.205],[-.002,.006,.006,-.002],'trim',.001,8)
        S=s.top(P); shell(F,S,[.03,.045,.08,.13,.18,.24,.31,.38,.44,.49,.53],lambda i,j:'trim' if i<1 else 'coat',t,18); F.line(S.at,[(h*t,.16) for h in (.06,.16,.28,.40,.48)],.0045,'steel',0,.002,3); F.panel(S.at,lambda u,v:((.345+.045*u)*t,-.52+.20*v),.002,.008,'coat',.0018,(2,3),.1); F.panel(S.at,lambda u,v:((.375+.018*u)*t,-.52+.22*v),.008,.006,'trim',.0014,(2,3),0)
        belt(F,S,t,.135,.040,'black',.010,'steel',18,(.040,.034)); pouch(F,S,t,.11,1.30,(.085,.045,.10),'black','trim','steel',.010); pouch(F,S,t,.11,-1.35,(.070,.045,.13),'black','trim','steel',.010)
        rucksack(F,S,t,q,'black','purple','trim','steel',.32,(.27,.15,.36),roll='grey')
        U=arms(P,'coat',-.004); sleeves(F,P,'coat',U,2.84); [F.ring(U[k],[2.72,2.725,2.86,2.88],[-.002,.006,.007,-.003],'black',.0018,9) for k in SIDES]; F.panel(U[-1].at,lambda u,v:(1.45+.15*u,pi/2+.55*v),.003,.006,'violet',.0014,(3,3),.1); [F.panel(U[k].at,lambda u,v:(2.0+.16*u,pi+.70*v),.003,.006,'black',.0014,(3,3),.2) for k in SIDES]
        creases(F,L,U,None,t,mat='coat*',legm='trim*'); hands(F,P,'black'); cowl(F,S,t,'purple',.475,.615,.030,14,.0028,.006,.2)
        H=skull(F,P,'void',10,grow=.02); maskcloth(F,P,H,'purple',-.126,-.020,.006,12,fold=None)
        C=headset(P,[(.030,.100,.107,.117,0),(.060,.103,.108,.121,0),(.095,.091,.092,.108,-.002),(.124,.064,.064,.080,-.006),(.140,.030,.030,.040,-.008),(.143,.01,.01,.012,-.008)]); shell(F,C,[.030,.060,.095,.124,.140,.143],'coat',hk,16,.0032); F.ring(C,[.028*hk,.030*hk,.048*hk,.050*hk],[-.002,.008,.008,-.002],'trim',.0016,16); crest(F,P,C,'trim',0,8,.022,.006,.001,.9,2.0)
        a=np.linspace(1.02,T2-1.02,13); B=headset(P,[(-.11,.072,.02,.092,-.008),(-.06,.096,.02,.112,-.004),(.0,.102,.03,.118,-.004),(.045,.104,.05,.120,-.002)]); dp=-.085-.030*np.exp(-((np.minimum(a,T2-a)-1.5)/.35)**2); F.sheet([B.at(lerp(.040,dp,w_)*hk,a,.004+.004*sin(pi*w_)) for w_ in (0,.4,.75,1)][::-1],'coat',.0028,.010)
        for k in SIDES: o=B.at(-.02*hk,k*1.52,.008); F.disc(o,B.at(-.02*hk,k*1.52,.05)-o,.030*hk,.010,'trim',.0014,8)
        goggles(F,P,H,z=.004,wide=.84,lift=.008)
        # field glasses
        o,R=P.spine(.455*t)
        if P.loop=='work': u=s.up(P.p); m=o+R@(s.eye(b,P.p,u)*q); Q=slerp(R@rx(radians(-35)),P.Rh,u)
        else: m=S.at(.33*t,0,.050); Q=R@rx(radians(-62))
        for k in SIDES: F.tube([m+Q@(A(k*.034,y,0)*q) for y in (-.050,-.040,.0,.010,.060)],A([.018,.022,.022,.027,.031])*q,'black',.0020,7); F.tube([m+Q@(A(k*.034,y,0)*q) for y in (.058,.064)],.026*q,'glass',.0006,7)
        F.box(m+Q@(A(0,.0,.004)*q),Q,A(.040,.050,.018)*q,'trim',.0012,.2); nk=[S.at(.50*t,k*1.15,.046) for k in SIDES]; [F.tube([m+Q@(A(k*.050,-.01,.01)*q),lerp(m+Q@(A(k*.050,-.01,.01)*q),nk[i],.5)+R@A(k*.02,.03 if P.loop!='work' else .0,-.02),nk[i]],.0045,'trim',.0008,4) for i,k in enumerate(SIDES)]
class Radio:
    """Carries the radio: a box with a long whip on the back, ear phones over a knitted cap, a breathing mask."""
    key='X_4'; name='radio carrier'; body=dict(H=1.80,wide=1.10,chest=1.04); gait=dict(L=1.24,T=1.06,swing=17,lean=8,elbow=18,abd=12,sink=.032,out=8,track=.082); loops=dict(walk=1.06,idle=5.0,talk=4.0); coarse=(.0026,12)
    def spec(s,b,loop,p):
        w=T2*p
        if loop=='walk': return walk(b,p,s.gait)
        q=still(b,p,dict(shift=.026 if loop=='idle' else .018,look=16 if loop=='idle' else 6,lean=6,abd=12,stance=.13))
        if loop=='idle': q['arms'][-1]=dict(to=(-.150,.150,.205+.004*sin(2*w)),pole=(-1,.1,-.9),dir=(.05,-.45,.9),thumb=(.25,.9,.3),dirin='chest',hand='cup'); q['head']=(-10+12*sin(w),4,7) # listens, a hand on the phones
        else: q['arms'][1]=dict(to=(.180,.075,.095+.004*sin(2*w)),pole=(1,.3,-.6),dir=(-.22,.40,.88),thumb=(0,-.85,.45),dirin='chest',hand='hold'); q['arms'][-1]=fkarm([(0,(14,14,28,60,50)),(.18,(44,26,10,54,95)),(.34,(34,20,26,80,75)),(.52,(54,32,0,40,95)),(.76,(22,16,30,72,60))],p,[(0,'loose'),(.2,'open'),(.36,'cup'),(.55,'open'),(.85,'loose')]); q['head']=(4+5*sin(w),3+3*sin(2*w+.5),-6+2*sin(w))
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.024),(.04,.026),(.12,.030),(.2,.030),(.33,.030),(.42,.022),(.48,.016),(.57,.018)),fold=lambda h,a:.006*np.cos(h/t*T2/.082)*(h/t<.47))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; w=T2*P.p; L=legs(P,CARGO,.0,fold=.008); trousers(F,P,'coat',L,2.66,n=10); boots(F,P,L)
        for k in SIDES: pocket(F,L[k].at,1.50,1.45,.12,.56,.002,'coat','black',.012,.0018); F.ring(L[k],[2.10,2.105,2.17,2.175],[-.002,.007,.007,-.002],'black',.001,10)
        S=s.top(P); hs=np.arange(.03,.47,.041); shell(F,S,list(hs)+[.475,.52],'black',t,16,.0032); zipper(F,S,t,'steel',.04,.47,r=.005); belt(F,S,t,.085,.040,'coat',.014,'steel',18,(.044,.036)); pouch(F,S,t,.07,1.25,(.10,.055,.12),'coat','trim','steel',.012); pouch(F,S,t,.07,-1.30,(.10,.055,.12),'coat','trim','steel',.012)
        # the radio
        O,R=S.spine(.30*t); R=R@rx(radians(3)); y=-np.linalg.norm(S.at(.30*t,pi,0.)-O)-.085*q; m=O+R@A(0,y,.02*q); F.box(m,R,A(.31,.145,.38)*q,'coat',.0032,.16); F.box(m+R@(A(0,-.004,.165)*q),R,A(.33,.165,.030)*q,'trim',.0020,.2); F.box(m+R@(A(0,-.004,-.165)*q),R,A(.33,.165,.030)*q,'trim',.0020,.2)
        at=lambda u,v,l=0.: m+np.stack([np.asarray(v)+0*np.asarray(u),-(.0725*q+np.asarray(l)+0*np.asarray(u)),np.asarray(u)+0*np.asarray(v)],-1)@R.T
        F.panel(at,lambda u,v:((.085+.045*u)*q,(-.055+.070*v)*q),.0,.006,'black',.0014,(2,2),0); [F.line(at,[((.055+.020*i)*q,-.115*q),((.055+.020*i)*q,.005*q)],.0035,'trim',0,.006,3) for i in range(4)]; [F.disc(at((.095-.05*i)*q,.075*q,0),-R[:,1],.017*q,.012,'steel',.0012,7) for i in (0,1)]; F.panel(at,lambda u,v:((-.045+.022*u)*q,(-.02+.09*v)*q),.0,.004,'glow',0,(2,2),0); F.box(at(-.105*q,.0,.012),R,A(.19,.03,.06)*q,'black',.0016,.2)
        base=m+R@(A(.125,-.02,.18)*q); an=[base]; d=nrm(R@A(.10,-.10,1)); bend_=R@A(0,1,0); n_=7
        for i in range(1,n_): e=(i/(n_-1)); an.append(base+d*.95*q*e+bend_*(-.10*e*e+.07*e*e*sin(w*(2 if P.loop=='walk' else 1)-e*1.2)*(1 if P.loop=='walk' else .35))*q)
        F.tube(an,[.009,.007,.006,.005,.004,.0035,.003],'steel',.0016,5); F.ball(an[-1],.011,'violet',.001,n=6,m=3); F.tube([base-d*.01,base+d*.05],[.020*q,.014*q],'black',.0014,7)
        for k in SIDES: strap(F,S.at,[(.16*t,k*2.2),(.19*t,k*1.55),(.30*t,k*.90),(.42*t,k*.76),(.485*t,k*1.05),(.49*t,k*2.0),(.45*t,k*2.5)],.044,.010,'trim',.0018,.010,2); F.buckle(S.at(.33*t,k*.84,.026),S.spine(.33*t)[1]@rz(-k*.84),.052,.030,.008,'steel')
        U=arms(P,'coat',.0); sleeves(F,P,'grey',U,2.90)
        for k in SIDES: F.ring(U[k],[2.72,2.74,2.80,2.82],[-.002,.006,.006,-.002],'coat',.0012,9); F.panel(U[k].at,lambda u,v:(1.97+.16*u,pi+.70*v),.003,.006,'coat',.0014,(3,3),.2)
        F.ring(U[1],[1.34,1.35,1.50,1.51],[-.002,.006,.006,-.002],'violet',.0016,9); creases(F,L,U,None,t,mat='grey*',legm='coat*'); hands(F,P,'black',1.06); cowl(F,S,t,'coat',.475,.59,.030,14,.0028,.006,.2)
        H=skull(F,P,'void',12); maskcloth(F,P,H,'black',-.126,-.018,.008,12); Rh=P.Rh; at_=inhead(P); f=at_(0,.118,-.066); F.tube([f-Rh@Y*.02,f+Rh@Y*.022,f+Rh@Y*.022,f+Rh@Y*.040,f+Rh@Y*.044],A([.030,.032,.040,.040,.034])*hk,lambda i,j:'trim' if i<1 else 'steel' if i==1 else 'coat',.0018,10); [F.disc(at_(k*.062,.085,-.060),Rh@nrm(A(k*.8,.7,-.1)),.022*hk,.012,'trim',.0014,8) for k in SIDES]
        C=headset(P,[(.020,.099,.106,.116,0),(.032,.107,.113,.123,0),(.062,.107,.113,.123,0),(.068,.102,.108,.118,0),(.105,.088,.090,.106,-.002),(.134,.056,.058,.072,-.006),(.146,.016,.016,.02,-.008)],fold=lambda h,a:.0022*np.cos(8*a)); shell(F,C,[.020,.032,.062,.068,.105,.134,.146],lambda i,j:'violet' if i<2 else 'purple',hk,16,.0032); goggles(F,P,H,z=-.002,wide=.84)
        c_=[];nn=[]
        for x in np.linspace(-1.55,1.55,9): d_=A(sin(x),-.04,cos(x)*1.16-.02); c_.append(P.skull+Rh@(d_*(.126+.016*cos(x))*hk)); nn.append(Rh@nrm(d_))
        band3(F,c_,nn,.026*hk,.010,'coat',.0018); ear(F,P,-.020,1.60,H,.046,'coat','trim',.040,.6)
        if P.loop=='talk': h=P.hand[1]; g=grip(P,1); ax=h['th']; F.tube([g-ax*.085,g-ax*.075,g+ax*.075,g+ax*.085],[.014,.020,.020,.014],'coat',.0018,7); [F.tube([g+ax*z,g+ax*z-h['pn']*.0+h['pn']*.030],[.026,.022],'trim',.0014,8) for z in (-.070,.070)]; e=g-ax*.085
        else: o=S.at(.40*t,.66,.040); R2=S.spine(.4*t)[1]; F.tube([o+R2@A(0,0,z) for z in (-.085,-.075,.075,.085)],[.014,.020,.020,.014],'coat',.0018,7); [F.tube([o+R2@A(0,-.01,z),o+R2@A(0,.022,z)],[.026,.022],'trim',.0014,8) for z in (-.070,.070)]; e=o-R2[:,2]*.085
        z1=m+R@(A(.155,.03,-.10)*q); F.tube([lerp(e,z1,x)+A(0,0,-.16*sin(pi*x))+R@A(.07*sin(pi*x),.02*sin(pi*x),0)+A(.008*cos(x*40),0,.008*sin(x*40)) for x in np.linspace(0,1,13)],.0055,'black',.0010,4)
class Keeper:
    """Old and big in a mended cloak with a deep hood, a lamp in the hand."""
    key='X_5'; name='lamp keeper'; body=dict(H=1.80,wide=1.16,hunch=10,leg=.97); gait=dict(L=1.00,T=1.24,swing=9,lean=4,elbow=22,abd=11,bob=.014,track=.086,out=12,sway=.026,list=3.4,nod=3); loops=dict(walk=1.24,idle=5.6,talk=4.6); coarse=(.0022,10)
    def spec(s,b,loop,p):
        w=T2*p; lamp=dict(to=(.215,.265,-.135+.008*sin(2*w)),pole=(1,-.5,-.7),dir=(-.10,.95,.20),thumb=(-.9,.0,.3),dirin='chest',hand='fist')
        if loop=='walk': q=walk(b,p,s.gait); q['arms'][1]=dict(lamp,to=(.215,.265+.014*sin(w),-.135+.010*cos(2*w))); return q
        q=still(b,p,dict(shift=.026 if loop=='idle' else .016,look=18 if loop=='idle' else 8,stance=.125,lean=3)); q['arms'][1]=lamp
        if loop=='idle': q['arms'][-1]=dict(to=(-.085,.190,-.215+.005*cos(2*w)),pole=(-1,-.5,-.6),dir=(.80,.25,.25),thumb=(-.1,.1,1),dirin='chest',hand='flat')
        else: q['arms'][1]=dict(lamp,to=cycle([(0,(.215,.265,-.135)),(.25,(.27,.33,.06)),(.45,(.28,.33,.09)),(.7,(.22,.27,-.10))],p)); q['arms'][-1]=fkarm([(0,(18,12,34,84,60)),(.28,(46,24,10,58,95)),(.50,(40,30,6,62,100)),(.75,(24,14,32,88,60))],p,[(0,'cup'),(.25,'open'),(.6,'open'),(.85,'cup')]); y,x,r=q['head']; q['head']=(y-12*float(ss(.1,.3,p)*(1-ss(.5,.7,p))),x+3*sin(2*w),r+3*sin(w))
        return q
    def top(s,P): t=P.b.tq; return trunk(P,((-.1,.030),(.1,.028),(.2,.026),(.33,.022),(.46,.018),(.52,.020),(.57,.022)))
    def cloth(s,b,lp,Ps,sec):
        wk=lp=='walk'; G=[];H=[]
        for P in Ps: S=s.top(P); G.append(cape_goal(P,S,b.tq,1.06,8,13,.90,T2-.90,.50,.34,.046,back=.10)); H.append(skirt_goal(P,S,.10,.60*b.q,(.225,.225),6,14,lift=.004))
        C=[legcaps(P,(.13,.11,.09))+bodycaps(P,.150)+[(P.root,(P.ankle[1]+P.ankle[-1])/2+A(0,-.02,.1),.185*b.q,.275*b.q)] for P in Ps]; return dict(cape=follow(Ps,G,False,C,sec,1. if wk else 0,hz=1.1,damp=.3,drag=.7 if wk else 0,way=False,gust=None if wk else breeze(.35)),robe=follow(Ps,H,True,[legcaps(P,(.104,.086,.070)) for P in Ps],sec,1. if wk else 0,hz=1.7,damp=.36,drag=.6 if wk else 0))
    def draw(s,F,P,c,cloth):
        b=P.b; t=b.tq; q=b.q; hk=b.hk; w=T2*P.p; L=legs(P,'work',.0,fold=.006); trousers(F,P,'black',L,2.72,us=[1.7,1.84,1.94,2.04,2.16,2.38,2.58]); boots(F,P,L,top=2.66)
        S=s.top(P); shell(F,S,[.07,.12,.18,.25,.32,.40,.47,.52],'grey',t,16); g=finer(cloth['robe'],6,18,True); g=clear(g,legcaps(P,(.104,.086,.070)),.012); robe(F,g,'grey','trim','black'); belt(F,S,t,.135,.060,'purple',.012,None,16); kn=S.at(.135*t,.5,.026); [F.tube([kn,kn+A(x,.01,-.10),kn+A(x*1.6+.008*sin(w),.02,-.24)],[.012,.017,.014],'purple',.0016,5,flat=.5) for x in (-.02,.03)]; F.ball(kn,.022,'purple',.0016,n=7,m=3); F.line(S.at,[(h*t,0) for h in (.17,.26,.36,.46)],.0035,'line',0,.002,3); pouch(F,S,t,.10,-.95,(.11,.055,.12),'coat','trim','steel',.016)
        g=finer(cloth['cape'],9,19); g=folds(g,5,.030,.3,1.,False); F.sheet(g,lambda i,j:'trim' if i==7 else 'black','.0' and .0034,.010,'purple')
        # mended places on the back of the cloak
        for (i,j,m_) in ((4,7,'purple'),(5,10,'coat')): q0=g[i:i+2,j:j+3]; n_=nrm(np.cross(q0[0,2]-q0[0,0],q0[1,0]-q0[0,0])); n_=n_ if np.dot(n_,g[i,j]-P.root)>0 else -n_; n2=-n_; c_=q0.reshape(-1,3).mean(0); pts=[c_+(x-c_)*.80 for x in (q0[0,0],q0[0,1],q0[0,2],q0[1,2],q0[1,1],q0[1,0])]; nn=nrm(c_-P.spine(.2*t)[0]); nn=n_ if np.dot(n_,nn)>0 else n2; F.loft([[x-nn*.004 for x in pts],[x+nn*.012 for x in pts],[c_+(x-c_)*.9+nn*.014 for x in pts]],m_,.0012)
        cowl(F,S,t,'coat',.455,.60,.062,16,.0032,.010,.3); o=S.at(.455*t,0,.060); F.disc(o,S.at(.455*t,0,.1)-o,.026,.010,'steel',.0014,8); F.disc(o+nrm(S.at(.455*t,0,.1)-o)*.010,S.at(.455*t,0,.1)-o,.014,.005,'violet',.0008,6)
        U=arms(P,'wide',.0,fold=.005); sleeves(F,P,'grey',U,2.72,open_='void'); [F.ring(U[k],[2.60,2.605,2.71,2.72],[.0,.006,.007,-.004],'trim',.0020,10) for k in SIDES]; W=arms(P,'slim',.004,fold=.002); [F.loft(W[k].at(A([2.3,2.6,2.98])[:,None],(np.arange(9)*T2/9)[None,:]),'black',.0024) for k in SIDES]; wraps(F,W[-1],(2.72,2.82),'bone',.006,8); hands(F,P,'coat',1.08)
        H=skull(F,P,'void',12); hood(F,P,'black','purple',trim='trim',n=16,big=1.10,peak=.030,tip=.060,lean=.040); goggles(F,P,H,z=.004,wide=.80)
        g_=grip(P,1,.080,.028); R=heading(P)@rx(radians(7*sin(2*w-.7) if P.loop=='walk' else 3*sin(w)))@ry(radians(3*sin(w))); lantern(F,g_,R,1.25*q,'steel','glow')
CAST=[Lookout,Trench,Cook,Scout,Radio,Keeper]
