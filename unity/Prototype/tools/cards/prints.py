"""Card prints from our own 3D: the figure over a place of its faction, its edges reach over the frame.
blender -b -P prints.py -- figures_dir places_dir out_dir slug:place:accent:dark ...      writes cards/ (in the hand), detail/ (read large), over/ (what reaches
over the frame) and boxes.json (where it lies)."""
import bpy,sys,os,json
import numpy as np
F,B,OUT,*J=sys.argv[sys.argv.index('--')+1:]; K=6; W,H=128*K,170*K; IX,IY=14,12
for d in ('cards','over','detail'): os.makedirs(f'{OUT}/{d}',exist_ok=True)
S=bpy.context.scene; S.view_settings.view_transform='Standard'
def load(p):
    im=bpy.data.images.load(p); im.colorspace_settings.name='sRGB'; im.alpha_mode='STRAIGHT'
    if tuple(im.size)!=(W,H): im.scale(W,H)
    a=np.empty(W*H*4,'f'); im.pixels.foreach_get(a); return a.reshape(H,W,4)[::-1].copy()
def save(a,p,size,jpg):
    h,w=a.shape[:2]; a=a if a.shape[2]==4 else np.concatenate([a,np.ones((h,w,1))],2); im=bpy.data.images.new('o',w,h,alpha=not jpg); im.alpha_mode='STRAIGHT'; im.pixels.foreach_set(np.ascontiguousarray(a[::-1]).astype('f').ravel()); im.scale(*size); r=S.render.image_settings; r.file_format='JPEG' if jpg else 'PNG'; r.color_mode='RGB' if jpg else 'RGBA'; r.quality=jpg or 90; q=p+('.jpg' if jpg else '.png'); im.save_render(q,scene=S); os.replace(q,p)
def blur(a,r):
    for ax in (0,1):
        for _ in range(3):
            n=2*r+1; p=np.pad(a,[(r+1,r) if i==ax else (0,0) for i in range(a.ndim)],mode='edge'); c=np.cumsum(p,ax,dtype='f8'); a=((c.take(range(n,c.shape[ax]),ax)-c.take(range(0,c.shape[ax]-n),ax))/n).astype('f')
    return a
def grow(m,r): # round
    out=m.copy(); q=np.pad(m,r)
    for t in np.linspace(0,2*np.pi,24,endpoint=False): dy,dx=round(r*np.sin(t)),round(r*np.cos(t)); out=np.maximum(out,q[r+dy:r+dy+H,r+dx:r+dx+W])
    return out
def whole(m):
    """Keep only the pieces outside the frame that are not cut off by the edge of the picture."""
    s=m[::K,::K]; bad=np.zeros_like(s); bad[0]=s[0]; bad[-1]=s[-1]; bad[:,0]=s[:,0]; bad[:,-1]=s[:,-1]
    while True:
        n=bad.copy(); n[1:]|=bad[:-1]; n[:-1]|=bad[1:]; n[:,1:]|=bad[:,:-1]; n[:,:-1]|=bad[:,1:]; n&=s
        if (n==bad).all(): break
        bad=n
    b=bad.copy(); b[1:]|=bad[:-1]; b[:-1]|=bad[1:]; b[:,1:]|=bad[:,:-1]; b[:,:-1]|=bad[:,1:]
    return ~np.repeat(np.repeat(b,K,0),K,1)
hx=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)])/255
boxes={}
for j in J:
    slug,back,acc,dark=j.split(':'); dark=float(dark); fig=load(f'{F}/{slug}.png'); bg=load(f'{B}/{back}.png')[:,:,:3]; al=fig[:,:,3:4]; yy,xx=np.mgrid[0:H,0:W].astype('f'); ys,xs=np.nonzero(al[:,:,0]>.5); cx,cy=np.median(xs),np.median(ys)
    bg=blur(bg,2); grey=bg.mean(2,keepdims=True); bg=(grey+(bg-grey)*.92)*dark
    # lines of speed that run to the figure
    ang=np.arctan2(yy-cy,xx-cx); rad=np.hypot(yy-cy,xx-cx)/W; rng=np.random.default_rng(len(slug)); ln=np.zeros(4096,'f')
    for _ in range(46): a,w=rng.integers(0,4096),rng.integers(2,10); ln[np.arange(a,a+w)%4096]=rng.uniform(.3,1)
    ray=ln[((ang+np.pi)/(2*np.pi)*4095).astype(int)]*np.clip((rad-.42)*2.6,0,1)*.42; bg=bg*(1-ray[:,:,None])+(hx(acc)*.35+.65)*ray[:,:,None]
    sh=blur(al,26); sh=np.roll(sh,(10,8),(0,1)); bg=bg*(1-.42*sh)
    rim=grow(al[:,:,0],4)[:,:,None]; thin=grow(al[:,:,0],1)[:,:,None]; edge=hx(acc)*.55+.45; pic=bg*(1-rim)+edge*rim; rgb=fig[:,:,:3]; pic=pic*(1-al)+rgb*al; cut=np.concatenate([edge*(1-al)+rgb*al,rim],2)
    u=lambda v:int(round(v*K)); p=pic[u(IY+2.7):u(IY+2.7+140.36),u(IX+2.7):u(IX+2.7+94.6)]; save(p,f'{OUT}/detail/{slug}.bytes',(568,843),88); save(p,f'{OUT}/cards/{slug}.bytes',(288,427),91)
    m=np.ones((H,W),bool); m[u(IY+6):u(IY+140),u(IX+6):u(IX+94)]=False; card=np.zeros((H,W),bool); card[u(IY):u(IY+146),u(IX):u(IX+100)]=True; keep=whole((cut[:,:,3]>.02)&~card); ins=np.ones((H,W),bool); ins[u(IY+2.7):u(IY+143.06),u(IX+2.7):u(IX+97.3)]=False; cut[:,:,3]*=m*(keep|card)*1.; drop=blur((~keep)[:,:,None].astype('f'),3)[:,:,0]; cut[:,:,3]*=np.where(ins&(grow((~keep&~card).astype('f'),K*3)>0),0,1); cut[u(IY+4):u(IY+4)+4,u(IX+4):u(IX+4)+4,3]=np.maximum(cut[u(IY+4):u(IY+4)+4,u(IX+4):u(IX+4)+4,3],.021); ys,xs=np.nonzero(cut[:,:,3]>.02); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; c=cut[y0:y1,x0:x1]; c[:,:,:3]*=(c[:,:,3:4]>0); f=min(1,392/(x1-x0)); save(c,f'{OUT}/over/{slug}.bytes',(max(1,int((x1-x0)*f)),max(1,int((y1-y0)*f))),0); boxes[slug]=[round(float(v),3) for v in (x0/K-IX,y0/K-IY,(x1-x0)/K,(y1-y0)/K)]
    full=pic.copy(); k=np.zeros((H,W,3))+.93; k[u(IY):u(IY+146),u(IX):u(IX+100)]=.06; k[u(IY+2.7):u(IY+2.7+140.36),u(IX+2.7):u(IX+2.7+94.6)]=p; a=cut[:,:,3:4]; k=k*(1-a)+cut[:,:,:3]*a; save(k,f'{OUT}/{slug}_look.png',(384,510),92); print('PRINT',slug,boxes[slug],flush=True)
json.dump(boxes,open(f'{OUT}/boxes.json','w'))
