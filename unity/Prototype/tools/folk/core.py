"""Street people, the ground work: points, turns, surfaces to put things on, pieces of a figure, cloth that follows.
Metres. Forward is +Y, up is +Z, the right hand side is +X (k = 1 right, -1 left). Only numpy."""
import numpy as np
from math import sin,cos,pi,radians,degrees,sqrt,atan2,acos,exp
T2=2*pi
A=lambda *x:np.array(x[0] if len(x)==1 else x,float)
X,Y,Z=np.eye(3)
def nrm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def rx(a): c,s=cos(a),sin(a); return A([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=cos(a),sin(a); return A([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=cos(a),sin(a); return A([[c,-s,0],[s,c,0],[0,0,1]])
def rot(ax,a):
    x,y,z=nrm(ax); K=A([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)+sin(a)*K+(1-cos(a))*K@K
def rlog(R):
    c=max(-1,min(1,(np.trace(R)-1)/2)); a=acos(c)
    return np.zeros(3) if a<1e-7 else a/(2*sin(a))*A([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
def rexp(w): a=np.linalg.norm(w); return np.eye(3) if a<1e-9 else rot(w,a)
def slerp(R,S,t): return R@rexp(t*rlog(R.T@S))
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def bell(x,m,s): return np.exp(-((np.asarray(x,float)-m)/s)**2)
def deg(*a): return [radians(x) for x in a] if len(a)>1 else radians(a[0])
def spline(xs,Y_,x):
    """Smooth and without overshoot through a table."""
    xs=A(xs); Y_=A(Y_); one=Y_.ndim==1; Y_=Y_[:,None] if one else Y_; x=np.asarray(x,float); q=x.ravel(); h=np.diff(xs)[:,None]; d=np.diff(Y_,axis=0)/h; m=np.zeros_like(Y_)
    w1=2*h[1:]+h[:-1]; w2=h[1:]+2*h[:-1]; s=d[:-1]*d[1:]>0
    with np.errstate(divide='ignore',invalid='ignore'): m[1:-1]=np.where(s,(w1+w2)/(w1/d[:-1]+w2/d[1:]),0)
    m[0]=d[0]; m[-1]=d[-1]; i=np.clip(np.searchsorted(xs,q)-1,0,len(xs)-2); H=h[i]; t=np.clip((q-xs[i]),0,None)[:,None]/H; t=np.clip(t,0,1)
    r=(2*t**3-3*t**2+1)*Y_[i]+(t**3-2*t**2+t)*H*m[i]+(-2*t**3+3*t**2)*Y_[i+1]+(t**3-t**2)*H*m[i+1]; r=r.reshape(x.shape+(Y_.shape[1],)); return r[...,0] if one else r
def loop(keys,p):
    """A closed curve through (phase, value) pairs, phase 0 to 1."""
    k=sorted(keys); xs=[a for a,_ in k]; ys=[b for _,b in k]; xs=[xs[-1]-1]+xs+[xs[0]+1,xs[min(1,len(xs)-1)]+1]; ys=[ys[-1]]+ys+[ys[0],ys[min(1,len(ys)-1)]]
    return float(spline(xs,ys,(p-k[0][0])%1+k[0][0]))
def bend(pts,rad,n):
    """Points along a path with its corners rounded; returns places, and how far along (0..1 per leg) each lies."""
    P=[A(p) for p in pts]; L=[]; U=[]
    for i in range(len(P)-1):
        a,b=P[i],P[i+1]; d=nrm(b-a); l=np.linalg.norm(b-a); r0=min(rad[i],l*.48) if 0<i else 0; r1=min(rad[i+1],l*.48) if i<len(P)-2 else 0
        for t in np.linspace(0,1,n[i],endpoint=False) if i<len(P)-2 else np.linspace(0,1,n[i]):
            s=t*l; q=a+d*s
            if s<r0: e=nrm(P[i-1]-a); w=.5+.5*s/r0; q=(1-w)**2*(a+e*r0)+2*w*(1-w)*a+w*w*(a+d*r0)
            elif s>l-r1: e=nrm(P[i+2]-b); w=.5*(s-(l-r1))/max(r1,1e-9); q=(1-w)**2*(b-d*r1)+2*w*(1-w)*b+w*w*(b+e*r1)
            L.append(q); U.append(i+t)
    return A(L),A(U)
class Pipe:
    """A limb: a path with a section that changes along it. at(u,a,lift): u counts the joints, a = 0 front, 90 degrees outside."""
    def __init__(s,pts,rad,prof,hinge,k=1,start=1.5,n=(5,14,14),roll=None,sharp=2.0,fold=None):
        s.k=k; s.C,s.U=bend(pts,rad,n); m=len(s.C); t=nrm(np.gradient(s.C,axis=0)); i0=int(np.argmin(abs(s.U-start))); H=np.zeros((m,3)); h=nrm(hinge-t[i0]*np.dot(hinge,t[i0])); H[i0]=h
        for rng in (range(i0+1,m),range(i0-1,-1,-1)):
            h=H[i0]; j=i0
            for i in rng:
                v=np.cross(t[j],t[i]); c=float(np.dot(t[j],t[i])); l=np.linalg.norm(v)
                if l>1e-8: h=rot(v,atan2(l,c))@h
                h=nrm(h-t[i]*np.dot(h,t[i])); H[i]=h; j=i
        s.T=t; s.H=H; s.F=np.cross(H,t); s.fold=fold
        if roll is not None:
            u0,u1,want=roll; e=nrm(want-t[-1]*np.dot(want,t[-1])); a=atan2(np.dot(np.cross(s.F[-1],e),t[-1]),np.dot(s.F[-1],e)); a=max(-1.9,min(1.9,a)); w=ss(u0,u1,s.U)*a; c,q=np.cos(w)[:,None],np.sin(w)[:,None]; s.H,s.F=s.H*c+np.cross(t,s.H)*q,s.F*c+np.cross(t,s.F)*q
        q=spline([p[0] for p in prof],[p[1:4] if len(p)>3 else (p[1],p[1],p[1]) if len(p)==2 else (p[1],p[2],p[2]) for p in prof],s.U); s.R=q # outside, front, back
    def at(s,u,a,lift=0.):
        u,a,lift=np.broadcast_arrays(np.asarray(u,float),np.asarray(a,float),np.asarray(lift,float)); f=lambda V:np.stack([np.interp(u,s.U,V[:,i]) for i in range(V.shape[1])],-1); C,H,F,R=f(s.C),f(s.H),f(s.F),f(s.R); ca,sa=np.cos(a),np.sin(a); d=s.fold(u,a) if s.fold else 0
        return C+F*((np.where(ca>0,R[...,1],R[...,2])+lift+d)*ca)[...,None]+H*(s.k*(R[...,0]+lift+d)*sa)[...,None]
    def along(s,u): return nrm(A([np.interp(u,s.U,s.T[:,i]) for i in range(3)]))
    def mid(s,u): return A([np.interp(u,s.U,s.C[:,i]) for i in range(3)])
class Stack:
    """A trunk, a head, a hood: level sections (height, half width, depth in front, depth behind, forward) on a spine or in a fixed frame. at(h,a,lift): a = 0 front, 90 degrees right."""
    def __init__(s,rows,R=None,o=None,spine=None,e=1.,fold=None):
        s.rows=A([tuple(r)+(0,)*(5-len(r)) for r in rows]); s.R=R; s.o=o; s.spine=spine; s.e=e; s.fold=fold
    def sec(s,h): return spline(s.rows[:,0],s.rows[:,1:],h)
    def at(s,h,a,lift=0.):
        h,a,lift=np.broadcast_arrays(np.asarray(h,float),np.asarray(a,float),np.asarray(lift,float)); q=s.sec(h); sa,ca=np.sin(a),np.cos(a); d=lift+(s.fold(h,a) if s.fold else 0)
        if s.e!=1: sa=np.sign(sa)*abs(sa)**s.e; ca=np.sign(ca)*abs(ca)**s.e
        x=(q[...,0]+d)*sa; y=q[...,3]+(np.where(ca>0,q[...,1],q[...,2])+d)*ca
        if s.spine: o,R=s.spine(h); return o+R[...,:,0]*x[...,None]+R[...,:,1]*y[...,None]
        return np.stack([x,y,h],-1)@s.R.T+s.o
def spine(P0,R0,R1,lo=.02,hi=.36,top=.75,base=-.2):
    """The line of the back from the hips (R0) to the chest (R1)."""
    hs=np.linspace(base,top,39); w=ss(lo,hi,hs); Rs=np.stack([slerp(R0,R1,x) for x in w]); z=Rs[:,:,2]; o=np.zeros((len(hs),3)); i0=int(np.argmin(abs(hs)))
    st=.5*(z[1:]+z[:-1])*np.diff(hs)[:,None]; c=np.concatenate([[np.zeros(3)],np.cumsum(st,0)]); z0=A([np.interp(0,hs,c[:,i]) for i in range(3)]); o=c-z0+P0
    def f(h):
        h=np.asarray(h,float); O=np.stack([np.interp(h,hs,o[:,i]) for i in range(3)],-1); R=np.stack([np.interp(h,hs,Rs[:,i,j]) for i in range(3) for j in range(3)],-1).reshape(h.shape+(3,3)); return O,R
    return f
class Fig:
    """All pieces of one frame. The order of the calls is the same in every frame, so are the triangles."""
    def __init__(s,turned=None): s.V={}; s.turned=turned if turned is not None else []; s.first=turned is None; s.i=0; s.n=0; s.count={}
    def add(s,V,F,mat,ink=.003,closed=True):
        V=np.asarray(V,float).reshape(-1,3); F=[tuple(int(i) for i in f) for f in F]
        if closed:
            if s.first:
                v=0.; c=V.mean(0)
                for f in F:
                    for j in range(1,len(f)-1): v+=np.dot(V[f[0]]-c,np.cross(V[f[j]]-c,V[f[j+1]]-c))
                s.turned.append(v<0)
            fl=s.turned[s.i]; s.i+=1
            if fl: F=[f[::-1] for f in F]
        if s.first:
            import sys; fr=sys._getframe(1); n=''
            while fr and not fr.f_code.co_filename.endswith(('wear.py','gear.py')) and '/cast_' not in fr.f_code.co_filename: fr=fr.f_back
            n='%s:%d'%(fr.f_code.co_name,fr.f_lineno) if fr else '-'; n=n if n.startswith('draw') else n.split(':')[0]; s.count[n]=s.count.get(n,0)+len(V)
        g=s.V.setdefault(ink,([],[],[])); b=sum(len(v) for v in g[0]); g[0].append(V); g[1].extend(tuple(b+i for i in f) for f in F); g[2].extend([mat]*len(F) if isinstance(mat,str) else mat); s.n+=sum(len(f)-2 for f in F); return V
    def loft(s,P,mat,ink=.003,loop=True,cap=(1,1),closed=True):
        """Rings (rows x columns x 3); mat may be a function of (row, column)."""
        P=np.asarray(P,float); r,c=P.shape[:2]; F=[];M=[]
        for i in range(r-1):
            for j in range(c if loop else c-1): k=(j+1)%c; F.append((i*c+j,i*c+k,(i+1)*c+k,(i+1)*c+j)); M.append(mat(i,j) if callable(mat) else mat)
        ml=M[-1]
        for e,on in enumerate(cap):
            if on and loop: F.append(tuple(range(c))[::-1] if e==0 else tuple((r-1)*c+j for j in range(c))); M.append(M[0] if e==0 else ml)
        return s.add(P,F,M,ink,closed)
    def tube(s,pts,r,mat,ink=.002,n=6,side=None,flat=1.,cap=(1,1)):
        """A line with thickness. r a number or one for each point; flat squeezes it across 'side'."""
        P=np.asarray(pts,float); m=len(P); r=np.broadcast_to(np.asarray(r,float),(m,)); t=nrm(np.gradient(P,axis=0)); h=A(side) if side is not None else (X if abs(t[0][0])<.9 else Y); O=[]
        for i in range(m): h=nrm(h-t[i]*np.dot(h,t[i])); f=np.cross(h,t[i]); O.append([P[i]+h*(r[i]*cos(a))+f*(r[i]*flat*sin(a)) for a in np.arange(n)*T2/n+(pi/4 if n==4 else 0)])
        return s.loft(O,mat,ink,cap=cap)
    def ball(s,c,r,mat,ink=.002,R=None,n=10,m=5,lo=-pi/2,hi=pi/2):
        r=np.broadcast_to(np.asarray(r,float),(3,)); R=np.eye(3) if R is None else R; c=A(c); t=np.linspace(lo,hi,m+2)[1:-1]; P=[[c+R@(r*A(cos(b)*cos(a),cos(b)*sin(a),sin(b))) for a in np.arange(n)*T2/n] for b in t]; V=np.concatenate([np.asarray(P).reshape(-1,3),[c+R@(r*A(0,0,sin(lo))),c+R@(r*A(0,0,sin(hi)))]]); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]+[((j+1)%n,j,m*n) for j in range(n)]+[((m-1)*n+j,(m-1)*n+(j+1)%n,m*n+1) for j in range(n)]; return s.add(V,F,mat,ink)
    def ring(s,S,u,lifts,mat,ink=.002,n=16,a=None):
        """A band round a limb or a trunk: stations u, lifts from the surface."""
        a=np.arange(n)*T2/n if a is None else a; return s.loft(S.at(A(u)[:,None],a[None,:],A(lifts)[:,None]),mat,ink,cap=(0,0))
    def band(s,S,u0,u1,th,mat,ink=.002,n=16,base=-.004,round=.35):
        d=(u1-u0)*round*.5; return s.ring(S,[u0,u0,u0+d,u1-d,u1,u1],[base,th*.55,th,th,th*.55,base],mat,ink,n)
    def panel(s,at,uv,lift,th,mat,ink=.0015,n=(3,3),corner=.3,base=-.003):
        """A raised piece on a surface: uv(s,t) gives the place for s,t in -1..1, at(u,a,lift) the surface."""
        r,c=n; G=[[(y,x) for x in np.linspace(-1,1,c)] for y in np.linspace(-1,1,r)]; rd=lambda y,x:(y*sqrt(max(0,1-corner*x*x)),x*sqrt(max(0,1-corner*y*y))); q=lambda y,x,l:at(*uv(*rd(y,x)),l)
        edge=[(0,j) for j in range(c)]+[(i,c-1) for i in range(1,r)]+[(r-1,j) for j in range(c-2,-1,-1)]+[(i,0) for i in range(r-2,0,-1)]; e=len(edge); V=[q(y*.84,x*.84,lift+th) for row in G for y,x in row]; V+=[q(*G[i][j],lift+th*.5) for i,j in edge]; V+=[q(*G[i][j],lift+base) for i,j in edge]
        F=[(i*c+j,i*c+j+1,(i+1)*c+j+1,(i+1)*c+j) for i in range(r-1) for j in range(c-1)]; I=[i*c+j for i,j in edge]; o=r*c
        for j in range(e): k=(j+1)%e; F+=[(I[j],o+j,o+k,I[k]),(o+j,o+e+j,o+e+k,o+k)]
        return s.add(V,F,mat,ink)
    def line(s,at,pts,r,mat,ink=0,lift=.001,n=3):
        """A seam or piping on a surface through (u,a) places."""
        q=A(pts); return s.tube(at(q[:,0],q[:,1],lift),r,mat,ink,n,cap=(0,0) if n<4 else (1,1))
    def sheet(s,P,mat,ink=.0025,th=.005,lining=None,loop=False):
        """Cloth with two sides: rows x columns x 3."""
        P=np.asarray(P,float); r,c=P.shape[:2]; du=np.gradient(P,axis=0); dv=(np.roll(P,-1,1)-np.roll(P,1,1)) if loop else np.gradient(P,axis=1); N=nrm(np.cross(dv,du)); O=P+N*th/2; I=P-N*th/2; V=np.concatenate([O.reshape(-1,3),I.reshape(-1,3)]); o=r*c; F=[];M=[]; cc=c if loop else c-1; f=(lambda i,j:mat(i,j)) if callable(mat) else (lambda i,j:mat); g=(lambda i,j:lining(i,j)) if callable(lining) else (lambda i,j:lining or f(i,j))
        for i in range(r-1):
            for j in range(cc): k=(j+1)%c; q=(i*c+j,i*c+k,(i+1)*c+k,(i+1)*c+j); F+=[q[:3],(q[0],q[2],q[3]),(o+q[2],o+q[1],o+q[0]),(o+q[3],o+q[2],o+q[0])]; M+=[f(i,j)]*2+[g(i,j)]*2
        B=[[(i*c+j) for j in range(c)] for i in range(r)]; e=[]
        for row,w in ((B[0],0),(B[-1],1)):
            for j in range(cc): a,b=row[j],row[(j+1)%c]; e.append(((a,b) if w else (b,a),f(0 if not w else r-2,j)))
        if not loop:
            for i in range(r-1): e.append(((B[i][0],B[i+1][0]),f(i,0))); e.append(((B[i+1][-1],B[i][-1]),f(i,c-2)))
        for (a,b),m in e: F.append((a,b,o+b,o+a)); M.append(m)
        return s.add(V,F,M,ink)
    def disc(s,c,nrmal,r,th,mat,ink=.001,n=8,up=None):
        """A button."""
        z=nrm(nrmal); x=nrm(np.cross(z,Z if abs(z[2])<.9 else X) if up is None else np.cross(up,z)); y=np.cross(z,x); c=A(c); R=[[c+z*h+(x*cos(a)+y*sin(a))*q for a in np.arange(n)*T2/n] for h,q in ((-.003,r),(th*.6,r),(th,r*.72))]; return s.loft(R,mat,ink)
    def box(s,c,R,size,mat,ink=.002,r=.12,n=8):
        """A box with soft corners."""
        a,b,h=A(size)/2; q=min(a,b,h)*2*r; c=A(c); rect=lambda a,b,q:[(a-q,b),(a,b-q),(a,-b+q),(a-q,-b),(-a+q,-b),(-a,-b+q),(-a,b-q),(-a+q,b)]; P=[[c+R@A(x,y,z) for x,y in rect(a-d,b-d,q)] for z,d in ((-h,q*.8),(-h+q*.8,0),(h-q*.8,0),(h,q*.8))]; return s.loft(P,mat,ink)
    def bit(s,c,R,size,mat,ink=.0008):
        """A tiny block: eight corners."""
        a,b,h=A(size)/2; c=A(c); return s.loft([[c+R@A(x*g,y*g,z) for x,y in ((a,-b),(a,b),(-a,b),(-a,-b))] for z,g in ((-h,.9),(h,.9))],mat,ink)
    def buckle(s,c,R,w,h,t,mat,ink=.001):
        """A frame of metal: x wide, z high, y out."""
        c=A(c); P=[]
        for sx,sz in ((1,1),(1,-1),(-1,-1),(-1,1)): P.append([c+R@A(sx*(w/2+d),o,sz*(h/2+d)) for d,o in ((-t/2,-t/2),(t/2,-t/2),(t/2,t/2),(-t/2,t/2))])
        V=A(P).reshape(-1,3); return s.add(V,[(i*4+j,i*4+(j+1)%4,((i+1)%4)*4+(j+1)%4,((i+1)%4)*4+j) for i in range(4) for j in range(4)],mat,ink)
def outside(Y_,D,caps,pad):
    """Cloth stays outside the legs, seen from the middle of the body: every point is moved along its own outward way D until no leg is further out."""
    s=np.zeros(Y_.shape[:-1]); pz=Y_[...,2]; d=D[...,:2]
    for a,b,ra,rb in caps:
        e=b-a; l=np.linalg.norm(e); dz=min(-.02,e[2]) if e[2]<=0 else max(.02,e[2]); h=np.clip((pz-a[2])/dz,0,1); c=a+h[...,None]*e; R=ra+(rb-ra)*h+pad; g=pz-c[...,2]; R2=R*R*(1+.6*(1-(e[2]/l)**2))-g*g; o=Y_[...,:2]-c[...,:2]; on=(o*d).sum(-1); q=on*on-(o*o).sum(-1)+R2; m=(R2>0)&(q>0); s=np.where(m,np.maximum(s,-on+np.sqrt(np.maximum(q,0))),s)
    return s
class Cloth:
    """A net of points that wants to hang as designed, lags, is pushed by legs and wind. Points: rows x columns; the first 'pin' rows are held."""
    def __init__(s,rows,cols,loop=False,pin=1,hz=1.5,damp=.32,soft=.0,drag=.0,pad=.014,stiff=6,grow=1.,relax=1.):
        s.r,s.c,s.loop,s.pin,s.hz,s.damp,s.drag,s.pad,s.stiff,s.grow,s.relax=rows,cols,loop,pin,hz,damp,drag,pad,stiff,grow,relax
    def run(s,goals,caps=None,period=1.,wind=None,turns=5,sub=8,gust=None,out=True):
        """goals: frames x rows x cols x 3, where the cloth would hang if nothing moved. caps: for each frame [(a,b,ra,rb)...]. Returns the last round, closed to a loop."""
        G=A(goals); n=len(G); r,c=s.r,s.c; x=G[0].copy(); v=np.zeros_like(x); dt=period/n/sub; k=np.linspace(0,1,r)[:,None,None]; w=(T2*s.hz)**2*(1.15-.75*k**s.grow); d=2*s.damp*T2*s.hz*np.ones_like(k); rest=G[0]; prev=None; keep=[]; free=(np.arange(r)>=s.pin)[:,None,None]
        L=[(np.s_[:-1,:],np.s_[1:,:])]; L+=[(np.s_[:,:-1],np.s_[:,1:])] if not s.loop else []
        m=G[...,:2].mean(2,keepdims=True); DD=np.zeros_like(G); DD[...,:2]=nrm(G[...,:2]-m); way=out
        for turn in range(turns):
            out=[]
            for f in range(n):
                out.append(x.copy())
                for q in range(sub):
                    t=(q+1)/sub; g=G[f]*(1-t)+G[(f+1)%n]*t; a=w*(g-x)-d*v
                    if wind is not None: a=a+s.drag*(np.asarray(wind)-v)
                    if gust: a=a+gust((f+t)/n,k)
                    v=v+a*dt; y=np.where(free,x+v*dt,g)
                    for _ in range(s.stiff):
                        for lo,hi in ((0,r-1,),):
                            for par in (0,1):
                                i=np.arange(par,r-1,2); j=i+1
                                if not len(i): continue
                                e=y[j]-y[i]; l=np.linalg.norm(e,axis=-1,keepdims=True); l0=np.linalg.norm(g[j]-g[i],axis=-1,keepdims=True); m0=free[i].astype(float); m1=free[j].astype(float); e=e/(l+1e-9)*(l-l0)/(m0+m1+1e-9); y[i]+=e*m0; y[j]-=e*m1
                    if caps is not None and way:
                        C0,C1=caps[f],caps[(f+1)%n]; cc=[(lerp(a0,a1,t),lerp(b0,b1,t),ra,rb) for (a0,b0,ra,rb),(a1,b1,_,_) in zip(C0,C1)]; d_=lerp(DD[f],DD[(f+1)%n],t); y=np.where(free,y+d_*outside(y,d_,cc,s.pad)[...,None],y)
                    elif caps is not None:
                        C0,C1=caps[f],caps[(f+1)%n]
                        for (a0,b0,ra,rb),(a1,b1,_,_) in zip(C0,C1):
                            p=lerp(a0,a1,t); e=lerp(b0,b1,t)-p; h=np.clip(((y-p)@e)/(e@e+1e-9),0,1)[...,None]; o=y-(p+h*e); l=np.linalg.norm(o,axis=-1,keepdims=True); R=ra+(rb-ra)*h+s.pad; y=np.where(free&(l<R),y+o/(l+1e-9)*(R-l),y)
                    v=(y-x)/dt; sp=np.linalg.norm(v,axis=-1,keepdims=True); v=v*np.minimum(1,6/(sp+1e-9)); x=y
            keep=out; prev=x
        D=keep[0]-x; return A([keep[f]+D*(f/n) for f in range(n)])
def finer(P,r,c,loop=False):
    """More points in a net, smooth."""
    P=A(P); R,C=P.shape[:2]; u=np.linspace(0,R-1,r); P=np.stack([cat(P[:,:,i],u) for i in range(3)],-1); Q=P.transpose(1,0,2)
    if loop: Q=np.concatenate([Q[-1:],Q,Q[:2]]); u=np.arange(c)*C/c+1
    else: u=np.linspace(0,C-1,c)
    return np.stack([cat(Q[:,:,i],u) for i in range(3)],-1).transpose(1,0,2)
def cat(V,u):
    n=len(V); i=np.clip(np.floor(u).astype(int),0,n-2); t=(u-i)[:,None]; g=lambda j:V[np.clip(j,0,n-1)]; a,b,c,d=g(i-1),V[i],V[i+1],g(i+2); a=np.where((i==0)[:,None],2*b-c,a); d=np.where((i==n-2)[:,None],2*c-b,d); return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
def strap(F,at,pts,w,th,mat,ink=.0015,lift=.004,dense=3):
    """A flat band that lies on a surface through (u,a) places; w a number or one for each place."""
    q=A(pts); m=(len(q)-1)*dense+1; u=np.linspace(0,len(q)-1,m); q=cat(q,u) if len(q)>2 else np.stack([np.interp(u,[0,1],q[:,i]) for i in (0,1)],-1); c=at(q[:,0],q[:,1],lift); n=nrm(at(q[:,0],q[:,1],lift+.02)-c); return band3(F,c,n,np.interp(u,np.linspace(0,len(q)-1,len(np.atleast_1d(w))),np.atleast_1d(w)) if np.ndim(w) else w,th,mat,ink)
def band3(F,c,n,w,th,mat,ink=.0015):
    """A flat band through places c with their outward sides n."""
    c=A(c); n=A(n); t=nrm(np.gradient(c,axis=0)); n=nrm(n-t*(n*t).sum(-1,keepdims=True)); s=np.cross(n,t); w=np.broadcast_to(w,(len(c),))[:,None]/2; h=th/2; P=np.stack([c-s*w-n*h,c+s*w-n*h,c+s*w+n*h*.6,c+s*w*.8+n*h,c-s*w*.8+n*h,c-s*w+n*h*.6],1); return F.loft(P,mat,ink)
