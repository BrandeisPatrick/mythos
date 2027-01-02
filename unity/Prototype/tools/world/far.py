"""What one sees of a land from far away, for a browser that holds only one land at a time: the big things of its pack, melted into coarse shapes.
   blender -b -P far.py -- out_dir F D X R L P      writes <land>_far.bytes beside the packs"""
import sys,gzip,struct,json,os
import numpy as np
A=sys.argv[sys.argv.index('--')+1:]; out=A[0]
for l in A[1:]:
    raw=gzip.open(out+'/%s.bytes'%l).read(); n=struct.unpack('<I',raw[4:8])[0]; h=json.loads(raw[8:8+n]); D=raw[8+n:]
    def soup(q,k=0):      # corners, paint and shade of every triangle
        nv,vo,ni,io=q[k:k+4]; v=np.frombuffer(D,'u1',nv*16,vo).reshape(-1,16); p=v[:,:8].copy().view('<u2').astype('f8'); t=np.frombuffer(D,'<u2',ni,io).reshape(-1,3); lo,sz=np.array(q[k+4:k+7]),np.array(q[k+7:k+10])
        return (p[:,:3]/65535*sz+lo)[t],np.round(p[:,3]).astype(int)[t[:,0]],v[:,12].astype('f8')[t]
    L=[soup(q,1) for q in h['own'] if q[0]==1 and max(q[8:11])>9]; n_,at=h['place'][:2]; rows=np.frombuffer(D,'<f4',n_*6,at).reshape(-1,6); kit={}
    for r in rows:
        k=h['kit'][int(r[0])]
        if np.linalg.norm(np.subtract(k['hi'],k['lo']))*r[5]<8 or k['name'].startswith(('hw_','st_')): continue
        s=kit.setdefault(int(r[0]),[soup(q) for q in k['l'][2]]); c,d=np.cos(r[4]),np.sin(r[4])      # turned to the left seen from above
        for p,i,a in s: p=p*r[5]; L.append((np.stack([p[...,0]*c-p[...,2]*d+r[1],p[...,1]+r[2],p[...,0]*d+p[...,2]*c+r[3]],-1),i,a))
    P=np.concatenate([x[0] for x in L]); I=np.concatenate([x[1] for x in L]); S=np.concatenate([x[2] for x in L]); t0=len(P)
    lit=np.array([q['kind']=='glow' for q in h['pal']])
    cell={'F':2.2,'R':3.0,'D':1.8}.get(l,2.4); V=P.reshape(-1,3); q=np.floor(V/cell).astype(np.int64); key=(q[:,0]+4096)*(1<<26)+(q[:,1]+4096)*(1<<13)+(q[:,2]+4096); u,inv=np.unique(key,return_inverse=True); cnt=np.bincount(inv)
    rep=np.stack([np.bincount(inv,V[:,k])/cnt for k in range(3)],1); sh=np.bincount(inv,S.reshape(-1))/cnt; T=inv.reshape(-1,3); ok=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])&(~lit[I]|(np.linalg.norm(P.max(1)-P.min(1),axis=1)>cell)); T,I=T[ok],I[ok]
    _,f=np.unique(np.sort(T,1)@np.array([1,len(u),len(u)**2],dtype=object) if len(u)>2e6 else np.sort(T,1).astype(np.int64)@np.array([1,1<<20,1<<40],np.int64),return_index=True); T,I=T[f],I[f]; X=rep[T]; N=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); w=np.linalg.norm(N,axis=1); ok=(w>.15)&~((l in 'XLP')&(N[:,1]/np.maximum(w,1e-9)>.9)&(X[:,:,1].max(1)<1.6)); X,I,N,T=X[ok],I[ok],N[ok]/w[ok][:,None],T[ok]
    # the front side is the one of the old triangle; Unity winds the other way round
    B=bytearray(); own=[]; o=np.argsort(np.floor(X[:,0,0]/96)*1000+np.floor(X[:,0,2]/96)); X,I,N,T=X[o],I[o],N[o],T[o]
    for a in range(0,len(X),21000):
        x,i,nn,t=X[a:a+21000],I[a:a+21000],N[a:a+21000],T[a:a+21000]; lo=x.reshape(-1,3).min(0); sz=np.maximum(x.reshape(-1,3).max(0)-lo,.01); m=len(x)*3; v=np.zeros((m,16),'u1'); pq=np.zeros((m,4),'<u2'); pq[:,:3]=np.round((x.reshape(-1,3)-lo)/sz*65535); pq[:,3]=np.repeat(i,3); v[:,:8]=pq.view('u1').reshape(m,8)
        nq=np.zeros((m,4),'i1'); nq[:,:3]=np.round(np.repeat(nn,3,0)*127); v[:,8:12]=nq.view('u1'); v[:,12]=np.clip(sh[t].reshape(-1),0,255); v[:,15]=255; vo=len(B); B+=v.tobytes(); io=len(B); B+=np.arange(m,dtype='<u2').tobytes(); B+=b'\0'*((-len(B))%4); own.append([1,m,vo,m,io]+[round(float(z),3) for z in (*lo,*sz)])
    J=dict(h); J.update(kit=[],own=own,place=[0,len(B)],glass=[],sign=[],leg=[],men=[],lamps=[]); j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*((-len(j))%4)
    f=out+'/%s_far.bytes'%l; open(f,'wb').write(gzip.compress(b'MYW1'+struct.pack('<I',len(j))+j+bytes(B),9)); print('FAR',l,'triangles',t0,'->',len(X),'pieces',len(own),'%.2f MB'%(os.path.getsize(f)/1e6))
