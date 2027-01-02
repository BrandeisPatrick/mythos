"""Street people: cloth that hangs and follows, heads of the four lands, things in the hands."""
from wear import *
from wear import _hit
# ------------------------------------------------------------ cloth
def legcaps(P,r=(.092,.070,.050),foot=.045,mid=True,extra=()):
    """Capsules for the legs, with one between them so that cloth spans from leg to leg."""
    q=P.b.q*(.6+.4*P.b.wide); C=[]
    for k in SIDES: C+=[(P.hip[k],P.knee[k],r[0]*q,r[1]*q),(P.knee[k],P.ankle[k],r[1]*q,r[2]*q),*[(c_,c_-Z*.001,r_*foot*q,r_*foot*q) for c_,r_ in ((P.ankle[k]+P.Rf[k]@A(0,-.030,-.045),1.05),(P.ankle[k]+P.Rf[k]@A(0,.05,-.045),1.1),(P.ankle[k]+P.Rf[k]@A(0,.135*P.b.foot,-.05),1.0))]]
    if mid: m=lambda D:(D[1]+D[-1])/2; C+=[(m(P.hip),m(P.knee),r[0]*q,r[1]*q),(m(P.knee),m(P.ankle),r[1]*q,r[2]*q)]
    return C+list(extra)
def bodycaps(P,r=.115): t=P.b.tq; q=P.b.q*(.5+.5*P.b.wide); o=lambda h: P.spine(h*t)[0]; return [(o(.02),o(.20),r*1.06*q,r*.9*q),(o(.20),o(.40),r*.9*q,r*1.02*q)]
def heading(P): y=P.Rp[:,1]; return rz(-atan2(y[0],y[1]))
def skirt_goal(P,S,h,length,hem,rows,cols,gap=0.,lift=.006,power=.8,yaw=.6,back=0.,hemz=None,center=(0,-.004),angles=None):
    """Where a skirt, a coat or a robe hangs: it starts on the trunk at height h and widens to hem = (half width, half depth)."""
    a=angles if angles is not None else np.linspace(gap,T2-gap,cols) if gap else np.arange(cols)*T2/cols; top=S.at(h*P.b.tq,a,lift); R=slerp(np.eye(3),heading(P),yaw); c=A(P.root[0]+center[0],P.root[1]+center[1]); q=P.b.q; z0=top[:,2].mean(); G=[top]
    for i in range(1,rows):
        w=i/(rows-1); e=w**power; x=lerp(.0,hem[0]*q,1)*np.sin(a); y=hem[1]*q*np.cos(a)-back*w*np.maximum(0,-np.cos(a)); H=np.stack([x,y,0*x],-1)@R.T; H[:,0]+=c[0]; H[:,1]+=c[1]; p=top*(1-e)+H*e; p[:,2]=(top[:,2]*(1-w)+z0*w)-(length(a) if callable(length) else length)*w; h2=h*P.b.tq-(length if not callable(length) else length(a).mean())*w
        if h2>-.085*P.b.tq: t_=S.at(h2,a,lift+.004); f=np.linalg.norm(t_[:,:2]-c[:2],axis=1)>np.linalg.norm(p[:,:2]-c[:2],axis=1); p[f,:2]=t_[f,:2]
        G.append(p)
    return A(G)
def follow(Ps,goals,loop,caps=None,sec=1.,L=0.,**kw):
    """Runs the cloth of one loop. L: metres walked in the loop, the wind comes from there."""
    G=A(goals); wind=kw.pop('wind',(0,-L/sec,0)); turns=kw.pop('turns',5 if L else 3); gust=kw.pop('gust',None); way=kw.pop('way',True); c=Cloth(G.shape[1],G.shape[2],loop,**kw); return c.run(G,caps,sec,wind,turns,gust=gust,sub=8 if sec<2 else 12,out=way)
def breeze(amp,ph=0.): return lambda t,k: A(amp*sin(T2*t+ph),amp*.7*cos(T2*t+ph+1),0)[None,None,:]*k
def folds(G,n,amp,ph=0.,power=1.2,loop=True,sharp=.0):
    """Flutes that grow towards the hem."""
    r,c=G.shape[:2]; a=np.arange(c)*T2/c if loop else np.linspace(0,T2,c); w=(np.arange(r)/(r-1))[:,None]; d=amp*w**power*(np.cos(n*a+ph+.5*np.sin(2*a))+sharp*np.cos(2*n*a+2*ph))[None,:]; m=G.mean(1,keepdims=True); o=G-m; o[...,2]=0; return G+nrm(o)*d[...,None]
def clear(G,caps,pad=.010,keep=1,mid=None):
    """The last word on a skirt: nothing of a leg shows through it."""
    G=G.copy(); m=G[...,:2].mean(1,keepdims=True) if mid is None else A(mid)[:2]; D=np.zeros_like(G); D[...,:2]=nrm(G[...,:2]-m); s=outside(G,D,caps,pad); s[:keep]=0; [s.__setitem__(slice(None),np.maximum(s,.72*np.maximum(np.roll(s,1,1),np.roll(s,-1,1)))) for _ in (0,1,2)]; G+=D*s[...,None]; return G
def pushout(G,caps,pad=.010,keep=1):
    G=G.copy(); H=G[keep:]
    for _ in range(2):
        for a,b,ra,rb in caps:
            e=b-a; h=np.clip(((H-a)@e)/(e@e+1e-9),0,1)[...,None]; o=H-(a+h*e); l=np.linalg.norm(o,axis=-1,keepdims=True); R=ra+(rb-ra)*h+pad; H=np.where(l<R,H+o/(l+1e-9)*(R-l),H)
    G[keep:]=H; return G
def robe(F,G,mat,hem=None,lining=None,ink=.0034,turn=.05,edge=1,floor=.006):
    """A closed skirt: the outside, a border of 'edge' rows and the turned hem."""
    G=G.copy(); G[...,2]=np.maximum(G[...,2],floor); m=G[-1].mean(0); i1=G[-1]-nrm((G[-1]-m)*A(1,1,0))*.007; i2=i1-nrm((G[-1]-m)*A(1,1,0))*.012+A(0,0,turn); r=len(G); return F.loft(np.concatenate([G,i1[None],i2[None]]),lambda i,j:(lining or mat) if i>=r-1 else (hem or mat) if i>=r-1-edge else mat,ink,cap=(0,0))
def crease(F,at,pts,w,mat='line',lift=.0012):
    """A fold as it is drawn: a line that swells and runs out."""
    q=A(pts); q=cat(q,np.linspace(0,len(q)-1,4)) if len(q)>2 else A([lerp(q[0],q[1],t) for t in (0,.33,.67,1)]); return F.tube(at(q[:,0],q[:,1],lift),[.0004,w,w*.8,.0003],mat,0,3,cap=(0,0))
def creases(F,L,U,S,t,leg=.0030,arm=.0026,body=.003,mat='line',legm=None,armm=None,hip=False):
    """Folds where cloth is pressed: knees, elbows, waist."""
    for k in SIDES:
        if L:
            for u,a0,a1 in ((1.93,2.1,3.3),(2.06,4.1,3.0))+(((1.17,-.5,.55),) if hip else ()): crease(F,L[k].at,[(u-.05,a0),(u,(a0+a1)/2),(u+.02,a1)],leg,legm or mat)
        if U:
            for u,a0,a1 in ((1.93,-1.1,.2),(2.06,1.0,-.1)): crease(F,U[k].at,[(u-.05,a0),(u,(a0+a1)/2),(u+.02,a1)],arm,armm or mat)
        if S: crease(F,S.at,[(.385*t,k*1.02),(.36*t,k*.80),(.35*t,k*.58)],body,mat); crease(F,S.at,[(.20*t,k*1.25),(.17*t,k*.95),(.165*t,k*.70)],body,mat); crease(F,S.at,[(.19*t,k*2.0),(.165*t,k*2.35),(.17*t,k*2.6)],body,mat)
# ------------------------------------------------------------ scarf, cape, belt
def cowl(F,S,t,mat,h0=.47,h1=.60,lift=.030,n=14,ink=.003,waves=.007,ph=0.,top=.016,mat2=None):
    """Cloth wound round the neck."""
    a=np.arange(n)*T2/n; R=[]
    for i,(w,l) in enumerate(((0,.3),(.12,.85),(.38,1.),(.56,.66),(.72,.92),(.92,.75),(1.,.25))): R.append(S.at((lerp(h0,h1,w)-.018*(1+np.cos(a))*(1-w)+.006*np.sin(2*a+ph+i))*t,a,lift*l+waves*np.sin(3*a+ph+i*1.7)*(0<w<1)+.002))
    return F.loft(R,(lambda i,j:mat2 if mat2 and i>=3 else mat),ink,cap=(0,0))
def tail_goal(P,o,d,length,width,rows=8,side=None,hang=.9,out=(0,0,0)):
    """A band that hangs from o; d: first direction."""
    s=nrm(P.Rc@X if side is None else side); p=A(o).copy(); G=[]; v=nrm(d); st=length/(rows-1); w=np.broadcast_to(width,(rows,))
    for i in range(rows): G.append([p-s*w[i]/2,p+s*w[i]/2]); v=nrm(lerp(v,A(out)+A(0,0,-1),hang*.5)); p=p+v*st
    return A(G)
def tail(F,G,mat,rows=9,cols=3,th=.006,ink=.0026,cup=.01,end=None,lining=None):
    G=finer(G,rows,cols) if G.shape[1]>2 else np.stack([cat(G[:,i],np.linspace(0,len(G)-1,rows)) for i in (0,1)],1); G=np.stack([lerp(G[:,0],G[:,1],t) for t in np.linspace(0,1,cols)],1) if G.shape[1]==2 else G; d=nrm(np.cross(np.gradient(G[:,0]+G[:,-1],axis=0),G[:,-1]-G[:,0])); G=G+d[:,None,:]*(cup*(1-(np.linspace(-1,1,cols))**2)*np.linspace(0,1,rows)[:,None])[...,None]; return F.sheet(G,(lambda i,j: end if end and i>=rows-2 else mat),ink,th,lining)
def cape_goal(P,S,t,length,rows=7,cols=7,a0=1.9,a1=4.38,h=.47,flare=.25,lift=.022,drop=.0,back=.05,hs=None):
    """A cape from shoulder to shoulder over the back (angles a0..a1 on the trunk)."""
    a=np.linspace(a0,a1,cols); top=S.at((h if hs is None else np.interp(np.linspace(0,1,cols),np.linspace(0,1,len(hs)),hs))*t,a,lift); m=top.mean(0); q=P.b.q; G=[top]; R=heading(P); rt=R@X; bk=-(R@Y)
    for i in range(1,rows): w=i/(rows-1); x=((top-m)@rt)[:,None]*rt*flare*w*2; G.append(top+x+bk*(back*w**.7+.0)*q*(np.cos(np.linspace(-1.3,1.3,cols))[:,None]*.6+.4)+A(0,0,-1)*(length*q*w-(drop*w*np.abs(np.linspace(-1,1,cols))[:,None])))
    return A(G)
def belt(F,S,t,h,w,mat,th=.008,buckle='gold',n=18,size=(.046,.040),ink=.002,a=0.,inner=None):
    F.ring(S,[(h-w/2)*t,(h-w/2+.003)*t,(h+w/2-.003)*t,(h+w/2)*t],[-.004,th,th,-.004],mat,ink,n)
    if buckle:
        o=S.at(h*t,a,th+.004); O,R=S.spine(h*t); R=R@rz(-a); F.buckle(o,R,size[0],size[1],.009,buckle,.001)
        if inner: F.disc(o,R@Y,size[1]*.36,.006,inner,.0006,6)
# ------------------------------------------------------------ heads
HOOD=[(.030,0,.082,.104,.112),(.088,0,.092,.118,.126),(.110,0,.097,.124,.132),(.115,.001,.109,.137,.142),(.090,.002,.121,.149,.152),(.035,.002,.139,.162,.166),(-.035,0,.148,.160,.172),(-.095,-.004,.136,.140,.168),(-.140,-.012,.104,.104,.150),(-.166,-.022,.058,.060,.118)]
def hood(F,P,mat,lining,void='void',trim=None,n=18,big=1.,peak=.014,tip=0.,lean=.030,ink=.0034,sway=0.,rows=HOOD,seam=None):
    """A hood over the head. Inside it is dark. peak: a fold on top, tip: a point that hangs back."""
    at=inhead(P); a=np.arange(n)*T2/n; R=[]
    for i,(y,cz,wx,ru,rd) in enumerate(rows):
        g=1 if i<3 else big; fr=max(0,1-abs(y-.10)/.09) if i>0 else 0; back=ss(-.02,-.166,y); ca,sa=np.cos(a),np.sin(a); z=cz+np.where(ca>0,ru,rd)*g*ca+peak*np.maximum(0,ca)**7*(1-back*.4)+tip*.75*exp(-((y+.060)/.055)**2)*np.maximum(0,ca)**3; x=wx*g*sa*(1-.10*np.maximum(0,-ca)**2); yy=y+lean*ca*fr-(tip*.55*exp(-((y+.085)/.060)**2)*np.maximum(0,ca)**2)+.014*fr*np.minimum(0,ca); x=x+sway*back*.05; R.append(np.stack([x,yy,z],-1))
    V=(A(R)*P.b.hk)@P.Rh.T+P.skull
    if seam: c=np.concatenate([V[3:,0],[lerp(V[-1,0],V[-1,n//2],.55),V[-1,n//2],V[-2,n//2]]]); nn=nrm(c-(P.skull-P.Rh@Y*.02)); band3(F,c,nn,.020*P.b.hk,.010,seam,.0012)
    return F.loft(V,lambda i,j: (void if i==0 else lining) if i<2 else (trim or mat) if i==2 or (trim and i==3) else mat,ink)
def inhead(P):
    hk=P.b.hk; return lambda x,y,z: (np.stack(np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float),np.asarray(z,float)),-1)*hk)@P.Rh.T+P.skull
SKULL=[(-.118,.040,.050,.040,.012),(-.095,.062,.078,.066,.006),(-.055,.080,.092,.092,0),(0,.090,.098,.108,0),(.050,.092,.096,.108,0),(.090,.080,.078,.092,0),(.118,.052,.048,.060,0),(.131,.014,.012,.016,0)]
def skull(F,P,mat='void',n=14,ink=.0026,grow=0.):
    H=headset(P,[(z*(1+grow*.5),x+grow*.1,f+grow*.1,k+grow*.1,y) for z,x,f,k,y in SKULL]); shell(F,H,[r[0] for r in SKULL],mat,P.b.hk,n,ink); return H
def goggles(F,P,H,lens='glass',frame='trim',band_='trim',z=.014,wide=.86,high=.034,lift=.006,shine=True,strapz=None,bandS=None):
    """Dust goggles in one piece: a soft frame, a wide lens with one hard gleam, a band round the head."""
    hk=P.b.hk; F.panel(H.at,lambda u,v:((z+(high+.011)*u-.012*(1-v*v)**2*(u<0)*(1 if abs(v)<.35 else 0))*hk,(wide+.14)*v),lift,.014,frame,.0022,(3,7),.34)
    F.panel(H.at,lambda u,v:((z+.001+high*u-.006*max(0,1-abs(v)*3)*(u<0))*hk,wide*v),lift+.012,.007,lens,.0010,(3,7),.36)
    if shine: F.panel(H.at,lambda u,v:((z+.004+high*.55*u)*hk,-.50+.055*v+.10*u),lift+.0195,.0015,'bone' if lens=='glass' else 'white',0,(2,2),0)
    B=bandS or H; zz=z if strapz is None else strapz; a=np.linspace(wide*.95,T2-wide*.95,10); c=B.at(zz*hk,a,.006); n_=nrm(B.at(zz*hk,a,.03)-c); band3(F,c,n_,.030*hk,.007,band_,.0016)
def maskcloth(F,P,H,mat,z0=-.125,z1=-.012,lift=.012,n=14,ink=.0024,fold='line'):
    """Cloth drawn over mouth and nose."""
    hk=P.b.hk; a=np.arange(n)*T2/n; R=[]
    for w,l in ((0,-.002),(.12,.9),(.45,1.25),(.75,1.1),(.94,.85),(1.,-.1)): z=lerp(z0,z1,w); R.append(H.at((z+.016*np.maximum(0,np.cos(a))**3*w-.012*w*(1-np.cos(a))/2)*hk,a,lift*l+.010*np.maximum(0,np.cos(a))**6*(.2<w<.9)))
    F.loft(R,mat,ink,cap=(0,0))
def halfmask(F,P,H,mat='gold',rim='ivory',slit='void',beak=.0,z=.022):
    """A mask over the upper half of the face; the slits are dark, no eyes."""
    hk=P.b.hk; lo=lambda v:-.040-.020*(abs(v)>.38)*ss(.38,.75,abs(v))+.012*ss(.75,1,abs(v)); hi=lambda v:.046+.014*abs(v)**2
    f=lambda u,v:((z+(lo(v)*(1-u)/2+hi(v)*(1+u)/2)+(-.018-beak)*max(0,1-abs(v)*3.2)*(1-u)/2)*hk,1.18*v); F.panel(lambda a,b,l: H.at(a,b,np.asarray(l)+.016*np.exp(-(np.asarray(b)/.20)**2)),f,.004,.007,mat,.0022,(4,11),.16)
    for k in SIDES: F.panel(lambda a,b,l: H.at(a,b,np.asarray(l)+.016*np.exp(-(np.asarray(b)/.20)**2)),lambda u,v:((z+.004+.012*u*(1-.45*abs(v))+.012*v)*hk,k*(.48+.25*v)),.010,.0035,slit,0,(2,4),.5)
    F.line(lambda a,b,l: H.at(a,b,np.asarray(l)+.016*np.exp(-(np.asarray(b)/.20)**2)),[((z+hi(v)-.004)*hk,1.10*v) for v in np.linspace(-1,1,9)],.0035,rim,0,.012,3)
def feather(F,root,mid,tip,nr,w,mat,ink=.0016,th=.006,n=5):
    """One feather: a leaf with a ridge."""
    a,b,c=A(root),A(mid),A(tip); R=[]
    for t in np.linspace(0,1,n): p=(1-t)**2*a+2*t*(1-t)*b+t*t*c; d=nrm(2*(1-t)*(b-a)+2*t*(c-b)); s=nrm(np.cross(nr,d)); e=w*(.34+.66*sin(pi*min(1,.12+.72*t))**.8)*(1-.93*t**5); m=nrm(np.cross(d,s)); R.append([p-s*e,p+m*th*(1-.5*t),p+s*e,p-m*th*.5])
    return F.loft(R,mat,ink)
def wings(F,P,mat='white',mat2='pale',gold='gold',S=None,n=5,tall=1.,gem='blue'):
    """Two wings folded over the whole face: they start at the chin and close in front of it."""
    at=inhead(P); q=P.b.hk; E=lambda x,z,l: (x,sqrt(max(.0004,1-(x/.108)**2-(z/.165)**2))*.112+.012+l,z)
    for k in SIDES:
        for i in range(n):
            t=i/(n-1); z0=-.112+.078*t; x1=.050+.030*sin(pi*(.25+.6*t)); z1=-.050+.100*t; x2=(.090-.020*t) ; z2=(-.012+.150*t*tall); l=.008*(1-t)+.003
            r=at(*E(k*.010,z0,l+.004)); m=at(*E(k*x1,z1-.012,l+.008)); e=at(k*x2,.066-.012*t+l,z2); nr=nrm((r+m+e)/3-P.skull+P.Rh@A(0,.05,0)); feather(F,r,m,e,nr,(.0215+.004*t)*q,mat if i%2==0 else mat2)
        # the short ones on top close the middle
        for i in range(2): z=-.020+.052*i; feather(F,at(*E(k*.006,z-.048,.016)),at(*E(k*.024,z+.004,.018)),at(*E(k*.040,z+.056,.008)),P.Rh@Y,.017*q,mat,.0012)
    F.tube([at(0,.137,-.108),at(0,.147,-.055),at(0,.146,0.),at(0,.133,.052)],[.0035*q,.0055*q,.0065*q,.002*q],gold,.0010,5); F.disc(at(0,.146,.030),P.Rh@nrm(A(0,1,.25)),.012*q,.006,gem,.0008,4)
def brim(F,P,H,z,a,lift,mat,ink=.003,th=.006,droop=None,lining=None,rings=3):
    """The brim of a hat, all round or only in front: angles a, lift grows along lift = [(near),(far)], droop(a) in metres."""
    hk=P.b.hk; G=[]
    for i in range(rings): w=i/(rings-1); p=H.at(z*hk,a,lerp(lift[0],lift[1],w)*hk); d=(droop(a) if callable(droop) else (droop or 0))*w**1.4*hk; p=p+P.Rh[:,2]*np.broadcast_to(d,a.shape)[:,None]; G.append(p)
    return F.sheet(G,mat,ink,th,lining,loop=abs(a[-1]-a[0])>5.5 and abs(a[-1]-a[0])<T2-1e-6)
def hair(F,P,H,mat,z0=-.06,z1=.06,a0=1.25,n=9,w=.030,ink=.0018,long=.0,curl=.012):
    """Locks at the sides and the back."""
    hk=P.b.hk
    for i in range(n): a=lerp(a0,T2-a0,i/(n-1)); z=z0-long-.012*sin(i*2.3); F.tube([H.at(z1*hk,a,-.004),H.at((z1*.4+z*.6)*hk,a+.03*sin(i),.014*hk),H.at(z*hk,a+.06*sin(i*1.7),.010*hk+curl*hk*sin(i*1.3)*.5)],[w*.8*hk,w*hk,.004*hk],mat,ink,5,side=P.Rh@Z if abs(cos(a))>.5 else P.Rh@Y,flat=.6)
# ------------------------------------------------------------ things
def staff(F,a,b,r,mat,ink=.002,n=7,rs=None): a,b=A(a),A(b); return F.tube([a,lerp(a,b,.5),b],rs or r,mat,ink,n)
def turned(F,o,ax,prof,mat,ink=.0018,n=10,up=None):
    """A turned piece: prof = [(way along, radius)...]; mat may be a function of (row, column)."""
    z=nrm(ax); x=nrm(np.cross(z,A(up) if up is not None else (Z if abs(z[2])<.9 else Y))); y=np.cross(z,x); o=A(o); return F.loft([[o+z*h+(x*cos(a)+y*sin(a))*r for a in np.arange(n)*T2/n] for h,r in prof],mat,ink)
def frame_of(ax,up): z=nrm(ax); x=nrm(np.cross(up,z)); return A([x,np.cross(z,x),z]).T
# ------------------------------------------------------------ for Dominance and others
def plate(F,o,ex,ey,pts,th,mat,ink=.0018,bevel=.86):
    """A flat piece cut out along pts = [(x,y)...] in the plane ex, ey."""
    o,ex,ey=A(o),nrm(ex),nrm(ey); n=nrm(np.cross(ex,ey)); q=A(pts); m=q.mean(0); f=lambda s,h: o+((m+(q-m)*s)[:,:1]*ex)+((m+(q-m)*s)[:,1:]*ey)+n*h; return F.loft([f(bevel,-th/2),f(1.,-th*.12),f(1.,th*.12),f(bevel,th/2)],mat,ink)
def ruff(F,S,t,mat,h=.525,r=.055,n=22,wave=.010,ink=.0022,th=.006):
    """A pleated collar."""
    a=np.arange(n)*T2/n; z=wave*np.where(np.arange(n)%2==0,1,-1); R=[S.at(h*t,a,l)+A(0,0,1)*(z*w+up)[:,None] for l,w,up in ((-.006,0,0),(r*.5,.8,.004),(r,1.,.010),(r,1.,.002),(r*.5,.8,-.008),(-.006,0,-.012))]; return F.loft(R,mat,ink,cap=(0,0))
def breeches(F,P,prof,us,mat,band_=None,fold=.004,n=13,ink=.0032,lifts=None):
    W=legs(P,prof,-.002,fold=fold); a=np.arange(n)*T2/n; lf=[0]*len(us) if lifts is None else lifts
    for k in SIDES:
        F.loft(W[k].at(A(us)[:,None],a[None,:],A(lf)[:,None]),mat,ink)
        if band_: u=us[-1]; F.ring(W[k],[u-.05,u-.045,u+.045,u+.05],[-.006,.010,.010,-.006],band_,.0016,10)
    return W
def fan(F,o,up,out,r,mat,rim,stick='gold',spread=1.05,n=13,r0=.035,ink=.0018,fold=.007):
    """An open folding fan: o the pivot, up the middle blade, out the way its front looks."""
    u=nrm(up); w=nrm(A(out)-u*np.dot(out,u)); s=np.cross(u,w); o=A(o); G=[]
    for q in (r0,r*.55,r*.84,r): G.append([o+(u*cos(x)+s*sin(x))*q+w*(fold*(1 if j%2 else -1)*q/r) for j,x in enumerate(np.linspace(-spread,spread,n))])
    F.sheet(G,lambda i,j: rim if i==2 else mat,ink,.003)
    for x in (-spread,0,spread): F.tube([o-(u*cos(x)+s*sin(x))*.012,o+(u*cos(x)+s*sin(x))*r*.9-w*.008],[.004,.0025],stick,.0008,4)
    F.disc(o+w*.004,w,.008,.004,stick,.0006,6)
def plume(F,root,ways,mat,mat2=None,w=.030,ink=.0016):
    """Feathers from one root: ways = [(middle offset, tip offset, side normal)...]"""
    for i,(m,t,n) in enumerate(ways): feather(F,root,A(root)+A(m),A(root)+A(t),A(n),w*(1-.12*i),mat2 if mat2 and i%2 else mat,ink,.008,6)
def trunkbox(F,o,R,size,mat='brown',edge='umber',metal='gold',ink=.003):
    """A travelling trunk with straps, corners and a lock. size: wide, deep, high."""
    a,b,h=size; F.box(o,R,size,mat,ink,.06); F.box(o+R@A(0,0,h*.18),R,(a*1.015,b*1.02,.010),metal,.001,.1)
    for s in (-.30,.30): F.box(o+R@A(s*a,0,0),R,(.030,b*1.04,h*1.04),edge,.002,.10)
    for sx in SIDES:
        for sy in SIDES:
            for sz in SIDES: F.box(o+R@(A(sx*a,sy*b,sz*h)/2*.955),R,A(.036,.036,.036),metal,.0014,.2)
    F.box(o+R@A(0,b/2+.004,h*.16),R,(.034,.014,.046),metal,.0012,.2); F.tube([o+R@A(x,b/2+y,-h*.10+z) for x,y,z in ((-.045,.0,0),(-.040,.022,-.008),(0,.026,-.012),(.040,.022,-.008),(.045,.0,0))],.006,edge,.001,5)
def epaulettes(F,U,mat='gold',mat2=None,u0=.62,ink=.0016):
    for k in SIDES:
        F.panel(U[k].at,lambda u,v:(u0+.34*u,pi/2+.80*v),.006,.010,mat,ink,(3,5),.25); a=np.linspace(pi/2-1.0,pi/2+1.0,9)
        F.loft([U[k].at(x,a,l) for x,l in ((u0+.26,.004),(u0+.33,.024),(u0+.44,.028),(u0+.58,.022),(u0+.57,.006))],mat2 or mat,ink,loop=False)
def skirted(Ps,S_of,caps,sec,L,**kw):
    """Short for a closed or open skirt: goals, capsules, run."""
    g=dict(hz=1.6,damp=.34,drag=.8 if L else 0); loop_=kw.pop('loop',False); goal=kw.pop('goal'); g.update(kw); return follow(Ps,[goal(P,S_of(P)) for P in Ps],loop_,[caps(P) for P in Ps],sec,L,**g)
def upright(P,k,lean=(0,0)):
    """The line of a pole in the hand of side k: nearly upright whatever the arm does."""
    R=heading(P); return nrm(R@A(lean[0],lean[1],1))
# ------------------------------------------------------------ for the Resistance and others
def sit_cloth(g,P,front=.44,down=.12,side=.10,sidedown=.20,back=.07,seat=.475,low=.06,gap=.10):
    """Cloth of a seated person: in front it goes along the thighs and over the knees, at the sides and behind it falls on the bench. g: rows of the standing goal, the first row stays."""
    r,c=g.shape[:2]; a=np.linspace(gap,T2-gap,c) if gap else np.arange(c)*T2/c; q=P.b.q; f=np.clip(np.cos(a),0,1)**.7; bk=np.clip(-np.cos(a),0,1); R=(front*f+side*(1-f)*(1-bk)+back*bk)*q; D=(down*f+sidedown*(1-f))*q; kx=(P.knee[1][0]-P.knee[-1][0])/2; kz=(P.knee[1][2]+P.knee[-1][2])/2+.088*q; top=g[0].copy()
    for i in range(1,r):
        s=i/(r-1)*(R+D); h=R*(1-np.exp(-1.25*(s/R)**1.6)) ; h=np.minimum(h,R); d=np.maximum(0,s-R*.96); p=top.copy(); u=h/R; p[:,0]+=np.sin(a)*(h*(1-f)+.045*q*f*u)+np.sign(np.sin(a))*f*np.minimum(1,np.abs(np.sin(a))*3)*kx*.35*u; p[:,1]+=np.where(np.cos(a)>0,h*f,-h*bk); z=top[:,2]*(1-u*f)+kz*u*f-.03*u*(1-f); p[:,2]=z-d; lim=np.where(p[:,1]>P.knee[1][1]-.02,low,seat); p[:,2]=np.maximum(p[:,2],lim); g[i]=p
    return g
def sit_coat(g,length,back=.05,drop=.10,side=.05):
    """A coat on a seated person: in front over the thighs, behind on the bench. g: rows of the standing goal, the first row stays."""
    c=g.shape[1]; r=len(g); a=np.linspace(.10,T2-.10,c); f=(1+np.cos(a))/2
    for i in range(1,r): w=i/(r-1); g[i]=g[0]+Y*(f*length*w)[:,None]-Y*((1-f)*back*w)[:,None]+X*(np.sin(a)*side*w)[:,None]-Z*((1-f)**2*drop*w)[:,None]
    return g
def rucksack(F,S,t,q,mat,flap,strapm,metal,h=.30,size=(.27,.15,.34),roll=None,lift=.0,straps=True):
    """A bag on the back with flap, side pockets and shoulder straps; roll: a rolled mat under it."""
    O,R=S.spine(h*t); back=S.at(h*t,pi,0.); y=-np.linalg.norm(back-O)-size[1]*q/2-.006-lift; R=R@rx(radians(3)); c=O+R@A(0,y,.01*q); a,b,z=A(size)*q
    L=[]
    for w,f,g in ((-.5,.86,.80),(-.44,1.,.96),(-.05,1.04,1.10),(.30,1.,1.02),(.46,.90,.86),(.52,.62,.60)): L.append([c+R@A(a/2*f*np.sign(cos(x))*abs(cos(x))**.55,b/2*g*np.sign(sin(x))*abs(sin(x))**.55,z*w) for x in (np.arange(12)+.5)*T2/12])
    F.loft(L,mat,.0030)
    at=lambda u,v,l=0.: c+np.stack([np.asarray(v)+0*np.asarray(u),-(b/2*1.05+np.asarray(l)+0*np.asarray(u)),np.asarray(u)+0*np.asarray(v)],-1)@R.T
    F.panel(at,lambda u,v:(z*(.27+.24*u),a*.46*v),-.004,.016,flap,.0022,(3,4),.12); F.panel(at,lambda u,v:(z*(-.26+.17*u),a*.36*v),.000,.022,mat,.0020,(3,3),.15); F.panel(at,lambda u,v:(z*(-.13+.05*u),a*.37*v),.020,.007,flap,.0014,(2,3),.0)
    for k in SIDES: F.bit(c+R@A(k*a*.25,-b*.56-.014,z*.02),R,(.022,.008,.17*q),strapm,.001); F.bit(c+R@A(k*a*.25,-b*.56-.020,-z*.02),R,(.030,.008,.022),metal,.0008); F.box(c+R@A(k*a*.56,0,-z*.20),R,(.05*q,b*.62,z*.40),mat,.0018,.25)
    if roll: ax=R[:,0]; o=c+R@A(0,-.01,-z*.5-.050*q); F.tube([o-ax*a*.68,o-ax*a*.67,o+ax*a*.67,o+ax*a*.68],[.030*q,.052*q,.052*q,.030*q],roll,.0026,8); [F.tube([o+ax*a*(x-.03),o+ax*a*(x+.03)],.056*q,strapm,.0012,8,cap=(0,0)) for x in (-.34,.34)]
    if straps:
        for k in SIDES: strap(F,S.at,[(.13*t,k*2.35),(.18*t,k*1.55),(.30*t,k*.86),(.42*t,k*.74),(.485*t,k*1.05),(.49*t,k*2.0),(.44*t,k*2.55)],.040,.009,strapm,.0018,.010,2)
    return c,R
def lantern(F,o,R,q,metal,light,ink=.0016):
    """A lamp that hangs from o."""
    o=A(o); d=-R[:,2]; r=.050*q; F.tube([o+R@A(r*cos(x)*.86,0,-.050*q+r*1.05*sin(x)-(.028*q if i in (0,6) else 0)) for i,x in enumerate((0,0,.7,1.57,2.44,pi,pi))],.0042,metal,.0010,4); b=o+d*.058*q; turned(F,b,d,[(0,.012*q),(.012*q,.040*q),(.022*q,.046*q),(.028*q,.040*q)],metal,ink,8); turned(F,b+d*.028*q,d,[(0,.034*q),(.040*q,.040*q),(.082*q,.034*q)],light,.0008,8); turned(F,b+d*.110*q,d,[(0,.040*q),(.006*q,.048*q),(.022*q,.048*q),(.026*q,.036*q)],metal,ink,8)
    for x in np.arange(4)*T2/4+.4: e=R@A(cos(x),sin(x),0); F.tube([b+d*.022*q+e*.040*q,b+d*.07*q+e*.046*q,b+d*.114*q+e*.042*q],.0040,metal,.0008,4)
def patch(F,at,u,a,hu,ha,mat,stitch=None,lift=.001):
    F.panel(at,lambda s,t:(u+hu*s*(1+.12*t),a+ha*t*(1-.1*s)),lift,.0035,mat,.0010,(2,3),.05)
    if stitch:
        for s_ in (-1,1): F.line(at,[(u+hu*1.05*s_,a+ha*x) for x in (-.9,0,.9)],.0018,stitch,0,lift+.003,3)
def pouch(F,S,t,h,a,size,mat,flap,metal=None,lift=.0):
    """A pouch on a belt."""
    c=S.at(h*t,a,size[1]/2+lift); n=nrm(S.at(h*t,a,.2)-S.at(h*t,a,0)); up=nrm(S.spine(h*t)[1][:,2]-n*np.dot(n,S.spine(h*t)[1][:,2])); R=A([np.cross(n,up),n,up]).T; F.box(c,R,size,mat,.0018,.2); F.box(c+R@A(0,.004,size[2]*.30),R,(size[0]*1.06,size[1]*1.06,size[2]*.42),flap,.0014,.2) if 1 else None
    if metal: F.bit(c+R@A(0,size[1]*.56,size[2]*.12),R,(.014,.010,.014),metal,.0008)
# ------------------------------------------------------------ for the Sacred
def sun(F,o,n,up,r,mat='gold',gem='blue',th=.008,rays=8,lean=.52):
    """A sun as a badge."""
    R=frame_of(n,up); m=rays*2; ring=lambda s,l:[A(o)+R@A(sin(a)*r*s*(1 if i%2==0 else lean),cos(a)*r*s*(1 if i%2==0 else lean),l) for i,a in enumerate(np.arange(m)*T2/m)]; F.loft([ring(1.,-.004),ring(1.,th*.6),ring(.80,th)],mat,.0012); n=nrm(n)
    if gem: F.disc(A(o)+n*th*.9,n,r*.34,th*.7,gem,.0008,8)
def on_cloth(G,i,j,lift=0.):
    """Place and outward way on a closed cloth at row i (may lie between two), column j."""
    c=G.shape[1]; a,b=G[int(i)],G[int(i)+1]; w=i-int(i); p=lerp(a[j%c],b[j%c],w); n=nrm(np.cross(b[(j+1)%c]-b[(j-1)%c],b[j%c]-a[j%c])); n=n if np.dot(n,(p-G.mean((0,1)))*A(1,1,.2))>0 else -n; return p+n*lift,n
def mantle(F,P,S,t,mat,rim,low=.335,w=.272,d=(.150,.170),n=20,rows=6,inkw=.0032,lining=None,rimrow=1,flow=0.,pad=.014,point=0.):
    """A short cape that closes round the shoulders and lies over the arms."""
    a=np.arange(n)*T2/n; q=P.b.q; G=[S.at(.535*t,a,.012)]; wd=P.b.wide
    for i in range(1,rows+1):
        u=i/rows; h=lerp(.515,low,u**1.15); e=sin(min(1,u*1.25)*pi/2)**1.05; o,R=S.spine(h*t); x=lerp(.095,w*wd,e)*q*(1+.06*u); y=lerp(.080,d[0]*(.4+.6*wd),e)*q; z=lerp(.092,d[1]*(.4+.6*wd),e)*q; G.append(o+np.stack([x*np.sin(a),np.where(np.cos(a)>0,y,z)*np.cos(a)-.012,0*a-point*q*u*np.exp(-((a-pi)/.5)**2)],-1)@R.T)
    caps=[(P.sh[k],P.el[k],.086*q*(.5+.5*wd),.070*q*(.5+.5*wd)) for k in SIDES]; G=pushout(A(G),caps,pad,1); i1=G[-1]-nrm((G[-1]-G[-1].mean(0))*A(1,1,0))*.007; i2=G[-2]-nrm((G[-2]-G[-2].mean(0))*A(1,1,0))*.014; r=len(G); F.loft(np.concatenate([G,i1[None],i2[None]]),lambda i,j:(lining or mat) if i>=r-1 else rim if i>=r-1-rimrow else mat,inkw,cap=(0,0)); return G
def rimline(F,ring,mat='gold',r=.0055,ink=.0010,n=4,drop=(0,0,0)):
    """Piping along the edge of a closed cloth."""
    c=np.concatenate([ring,ring[:1]])+A(drop); return F.tube(c,r,mat,ink,n,cap=(0,0))
def sash(F,S,P,t,h,mat,a=.55,w=.055,length=.42,end='gold',sway=0.,n=18,th=.010):
    """A wide band round the waist with two hanging ends."""
    F.ring(S,[(h-w)*t,(h-w*.9)*t,(h)*t,(h+w*.9)*t,(h+w)*t],[-.004,th,th*1.5,th,-.004],mat,.0022,n); o=S.at(h*t,a,th+.012); R=heading(P); F.ball(o,(.026,.018,.024),mat,.0018,R,8,3); q=P.b.q
    for i,(x,l) in enumerate(((-.018,length),(.030,length*.82))): G=[[o+R@A(x*(1+1.6*u)+s*(.020+.016*u)+sway*u*u*.05*(1+.3*i),.006+.018*sin(pi*u),-l*q*u) for s in (-1,0,1)] for u in np.linspace(.03,1,6)]; F.sheet(G,lambda r,c: end if r==4 else mat,.0020,.007)
def fourstar(F,o,n,up,r,mat='gold',th=.005):
    R=frame_of(n,up); pts=[(sin(a)*r*(1 if i%2==0 else .30),cos(a)*r*(1 if i%2==0 else .30)) for i,a in enumerate(np.arange(8)*T2/8)]; F.loft([[A(o)+R@A(x,y,-.003) for x,y in pts],[A(o)+R@A(x*.9,y*.9,th) for x,y in pts]],mat,.0008)
def stars_on(F,G,spots,mat='gold',lift=.004):
    """Stars on a cloth: spots = (row, column, size)."""
    r,c=G.shape[:2]; mid=G.mean((0,1))
    for i,j,s in spots: p=(G[i,j]+G[i+1,j]+G[i,(j+1)%c]+G[i+1,(j+1)%c])/4; e=G[i+1,j]+G[i+1,(j+1)%c]-G[i,j]-G[i,(j+1)%c]; w=G[i,(j+1)%c]-G[i,j]; n=nrm(np.cross(w,e)); n=n if np.dot(n,(p-mid)*A(1,1,0))>0 else -n; fourstar(F,p+n*lift,n,-e,s,mat)
def bell_(F,o,R,q,mat='gold',swing=0.,clap=0.,ink=.002):
    """A bell that hangs from o; swing in radians forward and back."""
    Q=R@rx(swing); d=-Q[:,2]; o=A(o); F.tube([o+Q@A(.016*q*cos(x),0,.016*q*sin(x)-.010*q) for x in np.linspace(0,T2,7)],.0045,mat,.0010,4,cap=(0,0)); turned(F,o+d*.022*q,d,[(0,.012*q),(.006*q,.034*q),(.026*q,.050*q),(.070*q,.058*q),(.108*q,.076*q),(.122*q,.088*q),(.132*q,.088*q),(.130*q,.074*q),(.090*q,.050*q)],lambda i,j:'void' if i>=7 else mat,ink,12); e=rx(clap); c=o+d*.050*q; F.tube([c,c+Q@e@A(0,0,-.085*q)],.005,'navy',.0008,4); F.ball(c+Q@e@A(0,0,-.098*q),.018*q,'navy',.0010,n=7,m=3)
