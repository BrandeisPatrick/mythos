"""The plan of the open world, used by every other tool here. World: x to the east, z to the north, y up, metres. The sea lies at SEA.
   One continent round a lagoon: the citadel in the middle, Freedom west on decks in the bay, Resistance east, the old town south, the sky islands north."""
import numpy as np
from math import *
SEA=-4.0; HALF=1024.; STEP=4.; N=int(2*HALF/STEP)+1
# where the scene of each land stands: x, y, z, turn in degrees (Unity), and how far its built ground reaches in its own numbers (x0,x1,y0,y1)
AREAS=dict(F=(-720.,0.,0.,90.),D=(0.,-2.8,-420.,0.),X=(860.,0.,0.,-90.),L=(735.,0.,166.,0.),P=(770.,0.,-178.,180.),R=(0.,48.,760.,180.),W=(0.,0.,0.,0.))
def to_world(land,x,y):
    ax,_,az,t=AREAS[land]; c,s=cos(radians(t)),sin(radians(t)); return ax+x*c+y*s,az-x*s+y*c
def noise(x,z,f,seed=0):
    x=np.asarray(x)*f+seed*17.31; z=np.asarray(z)*f+seed*9.77; i=np.floor(x); j=np.floor(z); u=x-i; v=z-j; u=u*u*u*(u*(u*6-15)+10); v=v*v*v*(v*(v*6-15)+10)
    def h(a,b): q=np.sin(a*127.1+b*311.7+seed*74.7)*43758.5453; return q-np.floor(q)
    return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v
def fbm(x,z,f,n=4,seed=0): return sum(noise(x,z,f*2**k,seed+k)*.5**k for k in range(n))/sum(.5**k for k in range(n))
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def wild(x,z,x0,x1,z0,z1,soft):      # a field with a shore that wanders
    return rect(x+(fbm(x,z,.011,3,61)-.5)*soft*1.5,z+(fbm(x,z,.011,3,71)-.5)*soft*1.5,x0,x1,z0,z1,soft)
def rect(x,z,x0,x1,z0,z1,soft): dx=np.maximum(np.maximum(x0-x,x-x1),0); dz=np.maximum(np.maximum(z0-z,z-z1),0); return 1-sm(0,soft,np.hypot(dx,dz))
# ------------------------------------------------------------------ the ring road: a closed line, at the squares it lies on the ground, between them it stands on pillars
RING_=[(-515,-150),(-515,0),(-515,150),(-455,290),(-320,385),(-150,425),(0,430),(150,425),(330,392),(510,320),(625,190),(655,60),(655,-60),(625,-180),(520,-285),(380,-345),(250,-318),(130,-290),(0,-290),(-130,-290),(-250,-322),(-370,-352),(-462,-285)]
def ring(step=3.):
    P=np.array(RING_,float); n=len(P); out=[]
    for i in range(n):
        a,b,c,d=(P[(i+k)%n] for k in (-1,0,1,2))
        for t in np.linspace(0,1,60,endpoint=False): out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    q=np.array(out); q=np.concatenate([q,q[:1]]); L=np.concatenate([[0],np.cumsum(np.hypot(*(q[1:]-q[:-1]).T))]); m=int(L[-1]/step); s=np.arange(m)*L[-1]/m; return np.stack([np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1])],1),L[-1]
STOPS=dict(F=(-515.,0.,.02),D=(0.,-290.,-2.78),X=(655.,0.,.02),R=(0.,430.,7.0))       # x, z, height of the road where it lies on the ground
def ground():
    a=np.linspace(-HALF,HALF,N); x,z=np.meshgrid(a,a); r=np.hypot(x,z); th=np.arctan2(z,x); n1=fbm(x,z,.006,4,1)-.5; n2=fbm(x,z,.016,4,5)-.5
    w=lambda c,s: np.clip(np.cos(th-radians(c)),0,1)**s
    ro=640+330*w(0,3)+210*w(90,3)-20*w(180,2)+n1*170; ri=232+62*w(-90,8)+n1*26
    land=sm(-34,34,np.minimum(r-ri,ro-r)+n2*30)
    bay=rect(x+n1*170+n2*70,z+n2*120,-1100,-452,-300,300,150); land*=1-bay                                   # the bay with Freedom's decks
    east=rect(x,z,300,1000,-250,300,120); north=sm(420,620,z); south=sm(-250,-420,z)*(1-east)
    hill=fbm(x,z,.0085,5,9); ridge=1-np.abs(2*fbm(x,z,.0065,5,21)-1); inland=sm(0,150,np.minimum(r-ri,ro-r))
    h=5+10*hill*inland+north*(1-sm(0,1,rect(x,z,-170,170,430,820,90)))*inland*(ridge**3*120)+south*inland*hill**2*58+(1-east)*(1-north)*(1-south)*inland*ridge**3*64
    h=h*(1-east)+east*(.6+hill*5*inland)
    H=-13+land*(h+13)
    def flat(k,to): nonlocal H; H=H*(1-k)+to*k
    flat(rect(x,z,-146,146,-471,-308,55),-2.95); flat(rect(x,z,-136,136,-461,-317,8),-7.5)      # the rim of the old town; below it the canal has room
    flat(wild(x,z,664,1004,-158,158,70),-.03); flat(wild(x,z,222,640,-172,292,70),-.35); flat(wild(x,z,655,850,158,400,60),-.03); flat(wild(x,z,690,850,-310,-158,50),-.03)      # the camp, the dead city, the lane, the old park
    P,L=ring(6.); d=np.full(x.shape,1e9); q=np.zeros(x.shape)                            # along the ring road the hills are cut
    for a,b in P:
        i0,i1=(int((v+HALF)/STEP) for v in (a-90,a+90)); j0,j1=(int((v+HALF)/STEP) for v in (b-90,b+90)); s=np.s_[max(j0,0):j1,max(i0,0):i1]; d[s]=np.minimum(d[s],np.hypot(x[s]-a,z[s]-b))
    k=sm(74,16,d); lim=9+6*noise(x,z,.004,3); H=np.where(H>lim,H*(1-k)+np.minimum(H,lim)*k,H)
    for l,(lx,lz,ly) in STOPS.items():                                                   # where the road lies on the ground
        if l in 'XR': flat(rect(x,z,lx-30,lx+30,lz-30,lz+30,46),ly-.12)
        if l=='D': flat(rect(x,z,lx-150,lx+150,lz-16,lz+12,20),ly-.12)
    return x,z,H
def height(H,x,z):
    u=np.clip((np.asarray(x)+HALF)/STEP,0,N-1.001); v=np.clip((np.asarray(z)+HALF)/STEP,0,N-1.001); i=u.astype(int); j=v.astype(int); a=u-i; b=v-j
    return (H[j,i]*(1-a)+H[j,i+1]*a)*(1-b)+(H[j+1,i]*(1-a)+H[j+1,i+1]*a)*b
def road(H):
    """Ring road with its heights and how high it stands over the ground."""
    P,L=ring(3.); g=np.maximum(height(H,P[:,0],P[:,1]),SEA); n=len(P); s=np.arange(n)*L/n; want=np.maximum(g+6.5,3.5); k=int(66/3)
    for _ in range(3): want=np.convolve(np.concatenate([want[-k:],want,want[:k]]),np.ones(2*k+1)/(2*k+1),'same')[k:-k]
    want=np.maximum(want,g+2.2)
    for _ in range(2): want=np.convolve(np.concatenate([want[-9:],want,want[:9]]),np.ones(19)/19,'same')[9:-9]
    for lx,lz,ly in STOPS.values():
        i=np.argmin(np.hypot(P[:,0]-lx,P[:,1]-lz)); d=np.abs((s-s[i]+L/2)%L-L/2); t=1-sm(42,190,d); want=want*(1-t)+ly*t
    return P,want,L
def lands():
    """How much of each land there is at a place: F D X R."""
    a=np.linspace(-HALF,HALF,N); x,z=np.meshgrid(a,a); q=np.stack([-x*1.15-60,-z*1.25-40+np.abs(x)*-.1,x*1.10-120,z*1.12-60],2); c=np.hypot(x,z)<235; q=q/95; q-=q.max(2,keepdims=True); w=np.exp(q); w/=w.sum(2,keepdims=True); k=sm(330,215,np.hypot(x,z))[...,None]; return w*(1-k)+np.array((0,1,0,0.))*k
