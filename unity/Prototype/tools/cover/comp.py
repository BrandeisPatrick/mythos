"""Puts a cover together. -- out base.png [far=x.png,mask.png,strength] [fig=x.png] [white=.8] [show]"""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; kv=dict(x.split('=',1) for x in a[2:] if '=' in x)
def load(p): i=bpy.data.images.load(p); w,h=i.size; d=np.empty(w*h*4,np.float32); i.pixels.foreach_get(d); return d.reshape(h,w,4)[::-1]
def save(p,im,fmt='PNG'):
    H,N=im.shape[:2]; i=bpy.data.images.new('o',N,H,alpha=True); i.alpha_mode='STRAIGHT'; i.pixels.foreach_set(np.ascontiguousarray(np.clip(im,0,1)[::-1]).astype(np.float32).ravel()); i.filepath_raw=p; i.file_format=fmt; i.save()
W=load(a[1])[...,:3].copy(); H,N=W.shape[:2]; k=float(kv.get('white',.8)); x=np.linspace(0,1,N)[None,:,None]; y=np.linspace(0,1,H)[:,None,None]
if 'far' in kv:      # somebody huge behind the world, seen through the air
    p,m,s=kv['far'].split(','); F=load(p); M=load(m)[...,3:4]; al=F[...,3:4]*(1-M); haze=np.array((.80,.89,.94),np.float32); s=float(s); col=F[...,:3]*s+(haze*.55+W*.45)*(1-s); f_=np.clip((float(kv.get('hor',.505))-y)/.13,0,1); al=al*f_*f_*(3-2*f_); W=W*(1-al)+col*al
t=np.clip((.50-x+(y-.5)*.10)/.34,0,1); t=t*t*(3-2*t); paper=np.array((.980,.972,.949),np.float32); W=W*(1-t*k)+paper*t*k; one=np.ones((H,N,1),np.float32); save(a[0]+'_back.png',np.concatenate([W,one],-1))
if 'fig' in kv: F=load(kv['fig']); W=W*(1-F[...,3:4])+F[...,:3]*F[...,3:4]
save(a[0]+'.png',np.concatenate([W,one],-1))
def crop(asp): w=asp/2.4/1.04; c=2/3-w/6; return W[int(H*.02):int(H*.98),int((c-w/2)*N):int((c+w/2)*N)]
q=crop(16/9); save(a[0]+'_169.png',np.concatenate([q,np.ones(q.shape[:2]+(1,),np.float32)],-1))
