"""Where one can walk: from points on all surfaces to a plan of cells of 0.4 m, with up to four floors above each other.
   blender -b -P plan.py -- dir_of_exports out.bytes [picture.png]      reads <LAND>_plan.npz, <LAND>.bytes (names) and ground.bytes"""
import sys,os,json,gzip,struct,time
import numpy as np
from math import *
A=sys.argv[sys.argv.index('--')+1:]; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import lay; T0=time.time(); D=A[0]; CE=.4; SIDE=5120; TC=64
def head(f): b=gzip.decompress(open(f,'rb').read()); n=struct.unpack('<I',b[4:8])[0]; return json.loads(b[8:8+n]),b[8+n:]
g,raw=head(D+'/ground.bytes'); n=g['n']; H=np.frombuffer(raw[:n*n*2],'<u2').reshape(n,n).astype('f4')/200-20
SKIP=('tree_','bush_','rock_','cliff_','cloud','isle_','hw_','grass','flower','folk'); K=[]; STARTS=[]
def zq(z): return np.clip(np.round((z+60)*20),0,16000).astype('i8')      # steps of 5 cm
TOP=dict(F=14,D=34,X=18,L=16,P=18,R=60,W=999)      # above this nobody walks: roofs and towers are left out
def add(l,x,y,z,st):
    low=z<TOP[l]; x,y,z,st=x[low],y[low],z[low],st[low]
    ax,ay,az,t=lay.AREAS[l]; c,s=cos(radians(t)),sin(radians(t)); u=ax+x*c+y*s; v=az-x*s+y*c; i=((u+lay.HALF)/CE).astype('i8'); j=((v+lay.HALF)/CE).astype('i8'); ok=(i>=0)&(j>=0)&(i<SIDE)&(j<SIDE); return np.unique((((j*SIDE+i)<<16)|(zq(z+ay)<<1)|(st>.5))[ok])
for l in lay.AREAS:
    f=D+'/%s_plan.npz'%l
    if not os.path.exists(f): print('NO PLAN',l); continue
    N=np.load(f); h,_=head(D+'/%s.bytes'%l); names=[k['name'] for k in h['kit']]; L=[]
    for k in N.files:
        if k!='place' and k[0]!='k' and len(N[k]): q=N[k]; L.append(add(l,q[:,0],q[:,1],q[:,2],q[:,3]))
    P=N['place']
    for ki in np.unique(P[:,0]).astype(int):
        if l=='W' and names[ki].startswith(SKIP): continue
        if names[ki].startswith(('isle','cloud')): continue
        q=N['k%d'%ki]; Q=P[P[:,0]==ki]; M=max(1,int(4e6//max(1,len(q))))
        for a in range(0,len(Q),M):
            w=Q[a:a+M]; c,s=np.cos(w[:,4])[:,None],np.sin(w[:,4])[:,None]; k=w[:,5][:,None]; x=w[:,1][:,None]+k*(c*q[:,0]-s*q[:,1]); y=w[:,3][:,None]+k*(s*q[:,0]+c*q[:,1]); z=w[:,2][:,None]+k*q[:,2]; L.append(add(l,x.ravel(),y.ravel(),z.ravel(),np.tile(q[:,3],len(w))))
    K.append(np.unique(np.concatenate(L))); print('[%4.1f]'%(time.time()-T0),l,len(K[-1]),flush=True)
K=np.unique(np.concatenate(K)); cell=K>>16; tid=(cell//SIDE//TC)*(SIDE//TC)+(cell%SIDE)//TC
cnt=np.bincount(tid,minlength=(SIDE//TC)**2); tiles=np.nonzero(cnt>40)[0]; print('tiles',len(tiles))
# the ground of these tiles
ti=np.repeat(tiles%(SIDE//TC)*TC,TC*TC)+np.tile(np.arange(TC),TC*len(tiles)); tj=np.repeat(tiles//(SIDE//TC)*TC,TC*TC)+np.tile(np.repeat(np.arange(TC),TC),len(tiles)); x=(ti+.5)*CE-lay.HALF; z=(tj+.5)*CE-lay.HALF; gh=lay.height(H,x,z); sl=np.hypot(lay.height(H,x+1,z)-lay.height(H,x-1,z),lay.height(H,x,z+1)-lay.height(H,x,z-1))/2
K=np.unique(np.concatenate([K,((tj*SIDE+ti)<<16)|(zq(gh)<<1)|((gh>lay.SEA-.25)&(sl<1.05))])); ok=np.isin((K>>16)//SIDE//TC*(SIDE//TC)+((K>>16)%SIDE)//TC,tiles); K=K[ok]; print('[%4.1f]'%(time.time()-T0),'points',len(K),flush=True)
pos=np.unique(K>>1); st=K[(K&1)==1]>>1; c=st>>15; h=st&0x7fff      # key: cell, height
new=np.ones(len(st),bool); new[1:]=(c[1:]!=c[:-1])|(h[1:]-h[:-1]>6); last=np.ones(len(st),bool); last[:-1]=new[1:]; c=c[last]; h=h[last]
def any_(c,a,b): k=c<<15; return np.searchsorted(pos,k+b,'right')>np.searchsorted(pos,k+a,'left')
bad=any_(c,h+8,h+33)
for d in (1,-1,SIDE,-SIDE): bad|=any_(c+d,h+10,h+32)
c=c[~bad]; h=h[~bad]; print('[%4.1f]'%(time.time()-T0),'floors',len(c),flush=True)
key=(c<<15)|h; m=len(key); seen=np.zeros(m,bool)
def near(c,h,d,up,dn):
    """Number of the floor beside that is within a step, or -1."""
    q=((c+d)<<15)+h; i=np.searchsorted(key,q-dn,'left'); ok=i<m; r=np.full(len(c),-1); j=np.minimum(i,m-1); g_=ok&(key[j]<=q+up); r[g_]=j[g_]; j2=np.minimum(j+1,m-1); g2=g_&(key[j2]<=q+up)&(np.abs(key[j2]-q)<np.abs(key[j]-q)); r[g2]=j2[g2]; return r
S_=[(x,y,z) for x,z,y in lay.STOPS.values()]
for l,(px,py,pz) in (('D',(-7,-6,0)),('D',(7,-6,0)),('D',(7,60,0)),('D',(-7,60,0)),('D',(-6,92,0)),('D',(40,-20,0)),('D',(-40,-20,0)),('F',(0,150,0)),('F',(122,3,0)),('F',(-122,3,0)),('F',(-52,40,0)),('F',(52,-40,0)),('X',(20,-30,0)),('P',(0,-20,0)),('F',(0,20,0)),('F',(0,120,0)),('F',(5,30,0)),('X',(0,6,0)),('X',(0,60,0)),('L',(0,-3,0)),('L',(0,60,0)),('P',(0,0,0)),('P',(0,40,0)),('R',(0,0,0)),('R',(3,25,1)),('R',(0,60,2.5)),('R',(0,125,7.5)),('R',(0,12,0)),('D',(0,92,0))): u,v=lay.to_world(l,px,py); S_.append((u,pz+lay.AREAS[l][1],v))
fr=[]
for x,y,z in S_:
    for dx in np.arange(-3,3.1,.8):
        for dz in np.arange(-3,3.1,.8):
            cc=int((z+dz+lay.HALF)/CE)*SIDE+int((x+dx+lay.HALF)/CE); i=np.searchsorted(key,(cc<<15)+int(zq(np.array(y)))-16); 
            while i<m and key[i]<=(cc<<15)+int(zq(np.array(y)))+16: fr.append(i); i+=1
print('seeds',len(set(fr)))
xs=((c%SIDE)+.5)*CE-lay.HALF; zs=((c//SIDE)+.5)*CE-lay.HALF; g0=zq(lay.height(H,xs,zs)); rim=((c%TC==0)|(c%TC==TC-1)|(c//SIDE%TC==0)|(c//SIDE%TC==TC-1))&(np.abs(h-g0)<6); ts=set(tiles.tolist()); 
out=np.zeros(len(c),bool); idx=np.nonzero(rim)[0]; ci=c[idx]%SIDE; cj=c[idx]//SIDE; W_=SIDE//TC
for d in (1,-1): out[idx]|=~np.isin(cj//TC*W_+(ci+d)//TC,tiles)|~np.isin((cj+d)//TC*W_+ci//TC,tiles)
fr=np.unique(np.concatenate([np.array(fr,int),np.nonzero(out)[0]])); seen[fr]=True; it=0
while len(fr):
    nx=[]
    for d in (1,-1,SIDE,-SIDE): r=near(c[fr],h[fr],d,8,10); r=r[r>=0]; r=r[~seen[r]]; seen[r]=True; nx.append(r)
    fr=np.unique(np.concatenate(nx)); it+=1
c=c[seen]; h=h[seen]; print('[%4.1f]'%(time.time()-T0),'reached',len(c),'in',it,'steps',flush=True)
# walls, for the eye behind the walker
t=(c//SIDE//TC)*W_+(c%SIDE)//TC; order=np.lexsort((h,c)); c=c[order]; h=h[order]; t=t[order]; first=np.ones(len(c),bool); first[1:]=c[1:]!=c[:-1]; run=np.arange(len(c))-np.maximum.accumulate(np.where(first,np.arange(len(c)),0)); tl,ix=np.unique(t,return_inverse=True); B=bytearray(); J=[]; total=0
for q,tt in enumerate(tl):
    s=ix==q if False else None
o=np.argsort(t,kind='stable'); c=c[o]; h=h[o]; t=t[o]; run=run[o]; b0=np.searchsorted(t,tl); b1=np.searchsorted(t,tl,'right')
for q,tt in enumerate(tl):
    s=slice(b0[q],b1[q]); k=run[s]<4; cc=c[s][k]; L=int(run[s][k].max())+1; F=np.zeros((L,TC,TC),'<u2'); i=cc%SIDE%TC; j=cc//SIDE%TC; F[run[s][k],j,i]=np.round((h[s][k]/20-60+20)*200).astype('<u2')
    base=np.where(F[0]>0,F[0]/200.-20,np.nan); W0=base.copy()
    for _ in range(7):
        p=np.pad(W0,1,constant_values=np.nan); st_=np.stack([p[1:-1,1:-1],p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]]); f=np.isnan(W0); 
        with np.errstate(all='ignore'):
            import warnings; warnings.simplefilter('ignore'); v=np.nanmean(st_,0)
        W0[f]=v[f]
    jj,ii=np.meshgrid(np.arange(TC),np.arange(TC),indexing='ij'); ce=((jj+tt//W_*TC)*SIDE+ii+tt%W_*TC).ravel(); w=np.nan_to_num(W0,nan=-50.).ravel(); hh=zq(w); wall=(any_(ce,hh+32,hh+38)&any_(ce,hh+40,hh+46)).reshape(TC,TC)
    off=len(B); B.extend(F.tobytes()); B.extend(np.packbits(wall.ravel(),bitorder='little').tobytes()); J.append([int(tt%W_),int(tt//W_),L,off]); total+=L
j=json.dumps(dict(cell=CE,tile=TC,side=SIDE,half=lay.HALF,tiles=J)).encode(); j+=b' '*((-len(j))%4); open(A[1],'wb').write(gzip.compress(struct.pack('<4sI',b'MYP1',len(j))+j+bytes(B),6)); print('[%4.1f]'%(time.time()-T0),'PLAN tiles',len(J),'floors',total,os.path.getsize(A[1])//1000,'kB')
if len(A)>2:
    import bpy
    Im=np.zeros((SIDE//2,SIDE//2,4),'f'); Im[...,3]=1; Im[...,:3]=.25; gx=np.clip((np.arange(SIDE//2)+.5)*CE*2/lay.STEP,0,n-1).astype(int); lnd=H[gx][:,gx]>lay.SEA; Im[lnd,:3]=(.33,.36,.33)
    Im[c//SIDE//2,c%SIDE//2,:3]=np.stack([.35+.6*(run==0),.9-.3*run,.9-.25*np.minimum(run,2)],1)
    im=bpy.data.images.new('m',SIDE//2,SIDE//2); im.pixels.foreach_set(Im.ravel()); im.filepath_raw=A[2]; im.file_format='PNG'; im.save()
