"""One finished Blender land -> one piece of the open world for Unity: every part of a kit once, in three grades, and where it stands.
   blender -b -P out.py -- NAME scene.blend out_dir tex_dir [drop=regex] [quick]
   Meshes called kit_* (or used more than twice) become parts with places; everything else is joined by squares of 48 m. Only the shade of corners is baked, all light is live.
   Unity axes: x = Blender x, y = Blender z, z = Blender y."""
import bpy,sys,os,json,gzip,struct,time,collections,re
import numpy as np
from mathutils import Vector as V,Matrix
from math import *
a=sys.argv[sys.argv.index('--')+1:]; NAME,SRC,OUT,TEX=a[:4]; QUICK='quick' in a; DROP_=next((x[5:] for x in a if x.startswith('drop=')),None); CUT_=[(lambda q:(q[0],[float(v) for v in q[1].split(',')]))(x[4:].split('@')) for x in a if x.startswith('cut=')]; T0=time.time(); os.makedirs(OUT,exist_ok=True); HERE=os.path.dirname(os.path.abspath(__file__))
def log(*x): print('[%5.1f]'%(time.time()-T0),*x,flush=True)
bpy.ops.wm.open_mainfile(filepath=SRC); S=bpy.context.scene
src=open(os.path.join(HERE,'..','land.py')).read(); exec(src[src.index('def tosrgb'):src.index('# ------------------------------------------------------------------ the path')])      # how a painted material is read back
CELL=48.; PAL=[]; PI={}; GRADE=('paint','gloss','glow','flat','cel','other','ink')
def pal(m):
    r=read(m); k=r['name']
    if k not in PI: PI[k]=len(PAL); PAL.append(r)
    return PI[k]
def hidden(o):
    while o:
        if o.hide_render: return True
        o=o.parent
    return False
def tris(me,names):
    me.calc_loop_triangles(); nt=len(me.loop_triangles); nv=len(me.vertices)
    if not nt: return None
    co=np.empty(nv*3,'f'); me.vertices.foreach_get('co',co); tl=np.empty(nt*3,'i'); me.loop_triangles.foreach_get('loops',tl); lv=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',lv); cn=np.empty(len(me.loops)*3,'f'); me.corner_normals.foreach_get('vector',cn); mi=np.empty(nt,'i'); me.loop_triangles.foreach_get('material_index',mi)
    uv=np.zeros((nt*3,2),'f')
    if me.uv_layers.active: u=np.empty(len(me.loops)*2,'f'); me.uv_layers.active.data.foreach_get('uv',u); uv=u.reshape(-1,2)[tl]
    ms=[pal(s) for s in names] or [pal(None)]; mi=np.array(ms)[np.clip(mi,0,len(ms)-1)]
    return [co.reshape(-1,3)[lv[tl]].reshape(-1,3,3),cn.reshape(-1,3)[tl].reshape(-1,3,3),uv.reshape(-1,3,2),mi]
def move(T,M_):
    A=np.array(M_,'f'); p=T[0]@A[:3,:3].T+A[:3,3]; n=T[1]@np.linalg.inv(A[:3,:3]+np.eye(3)*1e-9).astype('f'); n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9; u,m=T[2],T[3]
    if np.linalg.det(A[:3,:3])<0: p=p[:,[0,2,1]]; n=n[:,[0,2,1]]; u=u[:,[0,2,1]]
    return [p.astype('f'),n.astype('f'),u,m]
join=lambda L:[np.concatenate([x[i] for x in L]) for i in range(4)] if L else None
# ------------------------------------------------------------------ parts and places
dg=bpy.context.evaluated_depsgraph_get(); KIT={}; PLACE=[]; OWN=[]; MEN=[]; skip=collections.Counter()
for o in list(S.objects):
    if hidden(o) or (DROP_ and re.search(DROP_,o.name)) or any(re.search(c,o.name) and b[0]<o.matrix_world.translation.x<b[1] and b[2]<o.matrix_world.translation.y<b[3] for c,b in CUT_): continue
    if o.instance_type=='COLLECTION' and o.instance_collection:
        c=o.instance_collection
        if c.name.startswith('folk_'): M_=o.matrix_world; MEN.append(dict(c=c.name,p=[round(x,3) for x in M_.translation],a=round(M_.to_euler().z,3))); continue
        key='c_'+c.name
        if key not in KIT:
            L=[]
            for x in c.all_objects:
                if x.type!='MESH' or x.hide_render or not len(x.data.polygons): continue
                e=x.evaluated_get(dg); me=e.to_mesh(); t=tris(me,[s.material for s in x.material_slots]); e.to_mesh_clear()
                if t: L.append(move(t,Matrix.Translation(-c.instance_offset)@x.matrix_world))
            KIT[key]=[re.sub(r'\.\d+$','',c.name),join(L) if L else None]
        if KIT[key][1]: L,q,s=o.matrix_world.decompose(); PLACE.append((key,*L,q.to_euler().z,s.x))
        continue
    if o.type not in('MESH','CURVE','SURFACE','FONT'): continue
    d=o.data
    if o.type=='MESH' and (d.name.startswith('kit_') or d.users>2) and len(d.polygons)>11 and not o.modifiers:
        k=re.sub(r'\.\d+$','',d.name.replace('kit_','',1))
        if d.name not in KIT: KIT[d.name]=[k,tris(d,list(d.materials))]
        if KIT[d.name][1]: L,q,s=o.matrix_world.decompose(); PLACE.append((d.name,*L,q.to_euler().z,s.x)); skip[k]+=1
        continue
    e=o.evaluated_get(dg)
    try: me=e.to_mesh()
    except RuntimeError: continue
    if me and len(me.polygons):
        t=tris(me,[s.material for s in o.material_slots])
        if t: t=move(t,o.matrix_world); q=t[0].reshape(-1,3); OWN.append((o.name,t,float(np.linalg.norm(q.max(0)-q.min(0)))))
    e.to_mesh_clear()
for k,v in list(KIT.items()):      # a far version that came with the kit
    c=bpy.data.collections.get(v[0]+'_far')
    if k.startswith('c_') and c: L=[move(t,Matrix.Translation(-c.instance_offset)@x.matrix_world) for x in c.all_objects if x.type=='MESH' and len(x.data.polygons) for t in [tris(x.data,[s.material for s in x.material_slots])] if t]; KIT[k+'_far']=[v[0]+'_far',join(L)] if L else [v[0]+'_far',None]
KIT={k:v for k,v in KIT.items() if v[1]}; log(NAME,'parts',len(KIT),'places',len(PLACE),'own',len(OWN),'people',len(MEN)); kind=lambda i:PAL[i]['kind']
# ------------------------------------------------------------------ grades of a part
def split(T,lim):
    for _ in range(7):
        p=T[0]; e=p[:,[1,2,0]]-p; el=np.sqrt((e*e).sum(2)); big=el>lim; k=big.sum(1)
        if not k.any() or len(p)>60000: break
        ix=np.arange(len(p)); out=[[t[k==0]] for t in T]
        for s in range(3):
            i,j,l=s,(s+1)%3,(s+2)%3
            for q,mode in (((k==1)&big[:,s],0),((k==2)&~big[:,s],1)):
                if not q.any(): continue
                for c,(t,o) in enumerate(zip(T,out)):
                    x=t[q]
                    if c==3: o+=[x]*(2 if mode==0 else 3); continue
                    if mode==0: m=(x[:,i]+x[:,j])/2; o+=[np.stack((x[:,i],m,x[:,l]),1),np.stack((m,x[:,j],x[:,l]),1)]
                    else: m=(x[:,j]+x[:,l])/2; w=(x[:,l]+x[:,i])/2; o+=[np.stack((m,x[:,l],w),1),np.stack((x[:,i],x[:,j],m),1),np.stack((x[:,i],m,w),1)]
        q=k==3
        if q.any():
            for c,(t,o) in enumerate(zip(T,out)):
                x=t[q]
                if c==3: o+=[x]*4; continue
                m=(x+x[:,[1,2,0]])/2; o+=[np.stack((x[:,0],m[:,0],m[:,2]),1),np.stack((m[:,0],x[:,1],m[:,1]),1),np.stack((m[:,2],m[:,1],x[:,2]),1),m]
        T=[np.concatenate(o) for o in out]
    T[1]=T[1]/(np.linalg.norm(T[1],axis=2,keepdims=True)+1e-9); return T
def fewer(T,n,name):
    """A simpler copy with about n triangles; the smallest loose pieces go first."""
    p=T[0]; nt=len(p)
    if nt<=n: return [x.copy() for x in T]
    key=np.round(p.reshape(-1,3)*400).astype('i8'); _,vi,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel().reshape(-1,3); pos=p.reshape(-1,3)[vi]; lab=np.arange(len(vi))      # loose pieces by joining labels
    for _ in range(60):
        m=lab[inv].min(1); new=lab.copy(); np.minimum.at(new,inv.ravel(),np.repeat(m,3)); new=new[new]
        if (new==lab).all(): break
        lab=new
    g=lab[inv[:,0]]; u,gi=np.unique(g,return_inverse=True); gi=gi.ravel(); lo=np.full((len(u),3),1e9); hi=-lo; np.minimum.at(lo,gi,p.min(1)); np.maximum.at(hi,gi,p.max(1)); size=np.sort(hi-lo,axis=1); w=size[:,2]*size[:,1]; cnt=np.bincount(gi); full=(p.reshape(-1,3).max(0)-p.reshape(-1,3).min(0)).max(); keep=w>(full*.03 if n>600 else full*.085)**2; keep[np.argmax(w)]=True; sel=keep[gi]
    T=[x[sel] for x in T]; p=T[0]; nt=len(p); ok=(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-7); T=[x[ok] for x in T]; p=T[0]; nt=len(p)
    if nt<=n: return T
    _,vi,inv=np.unique(np.round(p.reshape(-1,3)*400).astype('i8'),axis=0,return_index=True,return_inverse=True); f=inv.ravel().reshape(-1,3); good=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]); f=f[good]; mi=T[3][good]; me=bpy.data.meshes.new('few'); me.from_pydata(p.reshape(-1,3)[vi].tolist(),[],f.tolist())
    for _ in range(int(mi.max())+1): me.materials.append(None)
    if len(me.polygons)!=len(mi): bpy.data.meshes.remove(me); return T
    me.polygons.foreach_set('material_index',mi.astype('i4')); me.polygons.foreach_set('use_smooth',np.ones(len(mi),bool)); me.set_sharp_from_angle(angle=radians(38)); o=bpy.data.objects.new('few',me); S.collection.objects.link(o); md=o.modifiers.new('d','DECIMATE'); md.ratio=n/len(mi); md=o.modifiers.new('w','WEIGHTED_NORMAL'); md.keep_sharp=True; bpy.context.view_layer.update(); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m2=e.to_mesh(); m2.calc_loop_triangles(); k=len(m2.loop_triangles)
    co=np.empty(len(m2.vertices)*3,'f'); m2.vertices.foreach_get('co',co); vi=np.empty(k*3,'i'); m2.loop_triangles.foreach_get('vertices',vi); tl=np.empty(k*3,'i'); m2.loop_triangles.foreach_get('loops',tl); cn=np.empty(len(m2.loops)*3,'f'); m2.corner_normals.foreach_get('vector',cn); mi=np.empty(k,'i'); m2.loop_triangles.foreach_get('material_index',mi); r=[co.reshape(-1,3)[vi].reshape(-1,3,3),cn.reshape(-1,3)[tl].reshape(-1,3,3),np.zeros((k,3,2),'f'),mi.astype('i8')]; e.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return r
def solid(T,glass=False): q=np.array([(kind(i) in('glass','veil'))==glass and kind(i) in(GRADE if not glass else ('glass','veil')) for i in T[3]],bool); return [x[q] for x in T]
LOD={}
for k,(nm,T) in KIT.items():
    far=next((KIT[x][1] for x in KIT if KIT[x][0]==nm+'_far'),None)
    if nm.endswith('_far'): continue
    t=solid(T); g=solid(T,True); n=len(t[0]); q=T[0].reshape(-1,3); size=q.max(0)-q.min(0); big=float(size.max())
    if not n: t=g
    a0=split([x.copy() for x in t],.95 if big<14 else 2.2); a1=solid(far) if far else fewer(t,max(90,int(n*.13)),nm); a2=fewer(a1,min(len(a1[0]),170 if big>2.5 else 60),nm); LOD[k]=dict(name=nm,size=big,l=[a0,a1,a2],g=g)
log('grades',{d['name']:[len(x[0]) for x in d['l']] for d in list(LOD.values())[:60]})
# ------------------------------------------------------------------ own pieces by squares
SMALL=collections.defaultdict(list); BIG=collections.defaultdict(list); GL=collections.defaultdict(list); SIGN=collections.defaultdict(list); LEG=collections.defaultdict(list); SIGNS=set()
for nm,t,size in OWN:
    c=t[0].mean((0,1)); cell=(int(floor(c[0]/CELL)),int(floor(c[1]/CELL)))
    for i in np.unique(t[3]):
        s=t[3]==i; x=[y[s] for y in t]; r=PAL[i]; q=r['kind']
        if q in('air','ink','beam'): continue
        if q in('glass','veil'): GL[cell].append(x)
        elif q=='art': SIGN[cell].append(x); SIGNS.add(int(i))
        elif q in('city','leaf','water'): LEG[(i,cell)].append(x)
        else: (BIG if size>5 else SMALL)[cell].append(x)
SMALL={c:join(v) for c,v in SMALL.items()}; BIG={c:split(join(v),14) for c,v in BIG.items()}
# ------------------------------------------------------------------ shade in the corners: everything at once, parts stand apart on their own ground
ORDER=[]; x0=3000.
def far_copy(T,k,ground):
    global x0
    q=[T[0]+np.array((x0,0,0),'f'),T[1],T[2],T[3]]; ORDER.append((k,q)); 
for c,T in SMALL.items(): ORDER.append((('s',c),T))
for c,T in BIG.items(): ORDER.append((('b',c),T))
GROUND=[]
for k,d in LOD.items():
    for j in range(3):
        q=d['l'][j][0].reshape(-1,3); lo,hi=q.min(0),q.max(0)
        if not d['name'].startswith(('up_','roof_','awning','hw_','sub_','cliff','isle','cloud','fall')): GROUND.append((x0+lo[0]-3,x0+hi[0]+3,lo[1]-3,hi[1]+3))
        far_copy(d['l'][j],('k',k,j),True); x0+=hi[0]-lo[0]+14
def shade():
    p=np.concatenate([t[0] for _,t in ORDER]); n=np.concatenate([t[1] for _,t in ORDER]); fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9; sg=np.sign((fn[:,None]*n).sum(2).sum(1))[:,None]; fn*=np.where(sg==0,1,sg); c=p.mean(1,keepdims=True); q=p+(c-p)*.07+fn[:,None]*.008; nf=len(q); log('to shade',nf)
    def mesh(name,q): me=bpy.data.meshes.new(name); m=len(q); me.vertices.add(m*3); me.vertices.foreach_set('co',q.ravel().astype('f')); me.loops.add(m*3); me.loops.foreach_set('vertex_index',np.arange(m*3)); me.polygons.add(m); me.polygons.foreach_set('loop_start',np.arange(m)*3); me.update(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); return o
    for o in S.objects: o.hide_render=True
    w=mesh('walls',p); gq=np.array([[[a_,c_,-.012],[b_,c_,-.012],[b_,d_,-.012]] for a_,b_,c_,d_ in GROUND]+[[[a_,c_,-.012],[b_,d_,-.012],[a_,d_,-.012]] for a_,b_,c_,d_ in GROUND],'f'); mesh('grounds',gq) if len(gq) else None
    for d,(nm,*L,rz,s) in ((LOD[x[0]],x) for x in PLACE if x[0] in LOD):      # the real street throws its shade on the own pieces
        o=NEAR.get(nm) or mesh('n_'+nm,d['l'][1][0]); NEAR[nm]=o; e=bpy.data.objects.new('pl',o.data); e.matrix_world=Matrix.Translation(L)@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(s,4); S.collection.objects.link(e)
    for o in NEAR.values(): o.hide_render=True
    o=mesh('bake',q); me=o.data; rev=(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*n.mean(1)).sum(1)<0; me.polygons.foreach_set('use_smooth',np.ones(nf,bool)); me.normals_split_custom_set(n.reshape(-1,3).tolist()); ca=me.color_attributes.new('L','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=ca; m=bpy.data.materials.new('white'); me.materials.append(m)
    for v in ('camera','diffuse','glossy','transmission','volume_scatter','shadow'): setattr(o,'visible_'+v,False)
    S.world=S.world or bpy.data.worlds.new('w'); S.world.light_settings.distance=3.2; S.render.engine='CYCLES'; cy=S.cycles; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(x,'use',x.type=='METAL') for x in pr.devices]; cy.device='GPU'; cy.samples=24 if QUICK else 64; cy.use_denoising=False; S.render.bake.target='VERTEX_COLORS'; S.render.bake.use_clear=True; bpy.context.view_layer.update()
    for x in S.objects: x.select_set(False) if x.visible_get() else None
    o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO',target='VERTEX_COLORS'); r=np.empty(nf*12,'f'); me.color_attributes['L'].data.foreach_get('color',r); l=r.reshape(-1,3,4)[:,:,0].copy()
    key=np.concatenate([np.round(p.reshape(-1,3)*200+.37),np.round(n.reshape(-1,3)*3)],1).astype('i8'); h=key@np.array([73856093,19349663,83492791,2654435761,805306457,402653189],'i8'); _,inv=np.unique(h,return_inverse=True); inv=inv.ravel(); cnt=np.bincount(inv)
    for _ in range(2): l=(np.bincount(inv,l.ravel())/cnt)[inv].reshape(-1,3); mm=l.mean(1,keepdims=True); l=l*.7+mm*.3
    l=(np.bincount(inv,l.ravel())/cnt)[inv].reshape(-1,3); log('shade mean',round(float(l.mean()),3)); return l
NEAR={}; SH=shade(); pos=0; AO={}
for k,t in ORDER: AO[k]=SH[pos:pos+len(t[0])]; pos+=len(t[0])
# ------------------------------------------------------------------ one sheet for all signs
ATLAS={}; PAGE=4096
if SIGNS:
    ims={}
    for i in SIGNS:
        f=os.path.join(TEX,PAL[i]['tex']+'.png')
        if os.path.exists(f) and PAL[i]['tex'] not in ims: im=bpy.data.images.load(f); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; w,h=im.size; q=np.empty(w*h*4,'f'); im.pixels.foreach_get(q); ims[PAL[i]['tex']]=q.reshape(h,w,4); bpy.data.images.remove(im)
    lim=640
    while True:
        sz={}; 
        for n,q in ims.items(): h,w=q.shape[:2]; k=min(1,lim/max(h,w)); sz[n]=(max(4,int(w*k)),max(4,int(h*k)))
        x=y=row=0; at={}; ok=True
        for n in sorted(sz,key=lambda n:-sz[n][1]):
            w,h=sz[n]
            if x+w+8>PAGE: x=0; y+=row+8; row=0
            if y+h+8>PAGE: ok=False; break
            at[n]=(x+4,y+4); x+=w+8; row=max(row,h)
        if ok: break
        lim=int(lim*.85)
    sheet=np.zeros((PAGE,PAGE,4),'f'); used=max(at[n][1]+sz[n][1] for n in at)+4; PH=int(2**ceil(log2(used)))
    for n,(x,y) in at.items():
        q=ims[n]; w,h=sz[n]; H,W_=q.shape[:2]; cs=np.zeros((H+1,W_+1,4)); cs[1:,1:]=np.cumsum(np.cumsum(q.astype('f8'),0),1); xs=np.linspace(0,W_,w+1).astype(int); ys=np.linspace(0,H,h+1).astype(int); x2=np.maximum(xs[1:],xs[:-1]+1); y2=np.maximum(ys[1:],ys[:-1]+1); s=(cs[y2][:,x2]-cs[ys[:-1]][:,x2]-cs[y2][:,xs[:-1]]+cs[ys[:-1]][:,xs[:-1]])/((y2-ys[:-1])[:,None,None]*(x2-xs[:-1])[None,:,None]); sheet[y:y+h,x:x+w]=s; sheet[y-3:y,x:x+w]=s[:1]; sheet[y+h:y+h+3,x:x+w]=s[-1:]; sheet[y:y+h,x-3:x]=s[:,:1]; sheet[y:y+h,x+w:x+w+3]=s[:,-1:]; ATLAS[n]=(x/PAGE,y/PH,w/PAGE,h/PH)
    im=bpy.data.images.new('sheet',PAGE,PH,alpha=True); im.colorspace_settings.name='Non-Color'; im.alpha_mode='CHANNEL_PACKED'; im.pixels.foreach_set(sheet[:PH].ravel()); im.filepath_raw=OUT+'/signs_%s.png'%NAME; im.file_format='PNG'; im.save(); log('signs',len(ims),'side',lim,'sheet',PAGE,PH)
# ------------------------------------------------------------------ write
B=bytearray(); H=dict(name=NAME,kit=[],own=[],glass=[],sign=[],leg=[])
def put(x):
    while len(B)%4: B.append(0)
    o=len(B); B.extend(x.tobytes()); return o
MULT=np.array([0x9E3779B97F4A7C15,0xC2B2AE3D27D4EB4F,0x165667B19E3779F9,0x27D4EB2F165667C5,0xD6E8FEB86659FD93,0xA0761D6478BD642F],'u8')
def pack(T,ao=None,uv=False,extra=None):
    """Corners: place 3 x u16 + number of the material, normal, shade; signs also carry the place on the sheet and their glow."""
    out=[]
    for s0 in range(0,len(T[0]),20000):
        s=slice(s0,s0+20000); p=T[0][s].reshape(-1,3)[:,[0,2,1]]; n=T[1][s].reshape(-1,3)[:,[0,2,1]]; lo=p.min(0); sz=np.maximum(p.max(0)-lo,1e-4); rec=np.zeros(len(p),dtype=[('p','u2',4),('n','i1',4),('c','u1',4)]+([('u','f4',2)] if uv else [])); rec['p'][:,:3]=np.round((p-lo)/sz*65535); rec['p'][:,3]=np.repeat(T[3][s],3); rec['n'][:,:3]=np.round(np.clip(n,-1,1)*127); c=np.ones((len(p),4)); c[:,0]=ao[s].ravel() if ao is not None else 1
        if extra is not None: c[:,1]=np.repeat(extra[s],3)
        rec['c']=np.round(np.clip(c,0,1)*255)
        if uv: rec['u']=T[2][s].reshape(-1,2)
        h=rec.view('u4').reshape(len(rec),-1).astype('u8')@MULT[:rec.dtype.itemsize//4]; _,f1,ix=np.unique(h,return_index=True,return_inverse=True); un=rec[f1]; ix=ix.ravel().reshape(-1,3)[:,[0,2,1]]; _,fu=np.unique(ix.ravel(),return_index=True); pm=np.argsort(fu); inv=np.empty_like(pm); inv[pm]=np.arange(len(pm)); un=un[pm]; ix=inv[ix].astype('u2'); out.append([len(un),put(un),ix.size,put(ix.ravel()),*[round(float(x),4) for x in lo],*[round(float(x),4) for x in sz]])
    return out
names=list(LOD); SAMPLE={}
def sample(T,d=.18):
    """Points on the surfaces, for the floor plan: place and whether one can stand on it."""
    p=T[0]; fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); ar=np.linalg.norm(fn,axis=1)/2; up=np.abs(fn[:,2])/(ar*2+1e-9)>.72; out=[]; n=np.minimum(np.ceil(np.sqrt(ar*2)/d*1.25).astype(int),400); n=np.maximum(n,1)
    for k in np.unique(n):
        q=p[n==k]; u=up[n==k]; i,j=np.meshgrid(np.arange(k+1),np.arange(k+1)); s=i+j<=k; w=np.stack([i[s]/k,j[s]/k],1).astype('f'); w=np.concatenate([w,1-w.sum(1,keepdims=True)],1); pts=np.einsum('wk,tkc->twc',w,q); out.append(np.concatenate([pts.reshape(-1,3),np.repeat(u,len(w))[:,None]],1).astype('f'))
    o=np.concatenate(out); key=np.round(o[:,:3]/np.array((d,d,.06))).astype('i8').astype('u8'); h=key[:,0]*MULT[0]+key[:,1]*MULT[1]+key[:,2]*MULT[2]+o[:,3].astype('u8')*MULT[3]; _,i=np.unique(h,return_index=True); return o[i]
for k in names:
    d=LOD[k]; q=np.concatenate([d['l'][0][0].reshape(-1,3),d['g'][0].reshape(-1,3)]) if len(d['g'][0]) else d['l'][0][0].reshape(-1,3); lo,hi=q.min(0),q.max(0); H['kit'].append(dict(name=d['name'],lo=[round(float(x),3) for x in lo[[0,2,1]]],hi=[round(float(x),3) for x in hi[[0,2,1]]],l=[pack(d['l'][j],AO[('k',k,j)]) for j in range(3)],g=pack(d['g']) if len(d['g'][0]) else [])); SAMPLE['k%d'%names.index(k)]=sample(d['l'][0])
for tag,D in (('b',BIG),('s',SMALL)):
    for c,T in D.items(): H['own']+=[[int(tag=='b'),*m] for m in pack(T,AO[(tag,c)])]; SAMPLE['%s_%d_%d'%(tag,*c)]=sample(T,.22)
for c,v in GL.items(): H['glass']+=pack(join(v))
for c,v in SIGN.items():
    T=join(v); r=[ATLAS.get(PAL[i]['tex'],(0,0,0,0)) for i in T[3]]; r=np.array(r,'f'); T[2]=r[:,None,:2]+np.clip(T[2],0,1)*r[:,None,2:]; e=np.array([min(1,max(0,PAL[i].get('emit',0))/4) for i in T[3]]); H['sign']+=pack(T,None,True,e)
for (i,c),v in LEG.items(): H['leg']+=[[int(i),*m] for m in pack(join(v),None,True)]
place=np.array([(names.index(x[0]),x[1],x[3],x[2],x[4],x[5]) for x in PLACE if x[0] in LOD],'f4').reshape(-1,6); H['place']=[len(place),put(place)]; H['pal']=PAL; H['men']=MEN; H['lamps']=LAMPS=[]
for o in S.objects:
    if o.type=='LIGHT' and o.data.type!='SUN' and o.name not in('walls',): q=o.matrix_world.translation; LAMPS.append([*[round(x,2) for x in q],*lin(o.data.color),round(o.data.energy,1),o.data.type])
j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*((-len(j))%4); raw=struct.pack('<4sI',b'MYW1',len(j))+j+bytes(B); open(OUT+'/%s.bytes'%NAME,'wb').write(gzip.compress(raw,6)); np.savez(OUT+'/%s_plan.npz'%NAME,place=place,**SAMPLE)
tx=sorted({r['tex'] for r in PAL if r.get('tex') and r['kind'] in GRADE}); json.dump(dict(tex=tx,leg=sorted({PAL[i].get('tex') for i,_ in LEG if PAL[i].get('tex')}),kinds={r['name']:r['kind'] for r in PAL}),open(OUT+'/%s.json'%NAME,'w'))
t0=sum(len(LOD[x[0]]['l'][0][0]) for x in PLACE if x[0] in LOD); log('DONE raw %.1f MB gz %.1f MB'%(len(raw)/1e6,os.path.getsize(OUT+'/%s.bytes'%NAME)/1e6),'palette',len(PAL),'textures',len(tx),'triangles if all near',t0,'own',sum(len(t[0]) for t in list(SMALL.values())+list(BIG.values()))); print('TEX',tx)
