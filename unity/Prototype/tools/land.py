"""One finished Blender land -> one file for Unity: painted meshes in tiles, light baked per corner, people, path, sky.
   blender -b -P land.py -- NAME scene.blend out_dir [quick]
   Light: everything except the sun is baked with Cycles; the sun only adds its bounce, its own light and shadow stay live in Unity.
   Unity axes: x = Blender x, y = Blender z, z = Blender y."""
import bpy,sys,os,json,gzip,struct,time,collections
import numpy as np
from mathutils import Vector as V,Matrix
from math import *
a=sys.argv[sys.argv.index('--')+1:]; NAME,SRC,OUT=a[:3]; QUICK='quick' in a; T0=time.time()
def log(*x): print('[%5.1f]'%(time.time()-T0),*x,flush=True)
bpy.ops.wm.open_mainfile(filepath=SRC); S=bpy.context.scene
for c in [c for c in bpy.data.collections if 'removable' in c.name]:
    for o in list(c.objects): bpy.data.objects.remove(o)
if 'anim' in bpy.data.texts:      # first frame of whatever moves, without the change of the figures' light
    ns={}
    try: exec(bpy.data.texts['anim'].as_string().replace('charlight(','(lambda *a,**k:None)('),dict(globals()),ns); ns['anim'](1,0)
    except Exception as e: log('anim',e)
def tosrgb(c): return [round(float(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055),4) for x in c[:3]]
def lin(c): return [round(float(x),5) for x in c[:3]]
# ------------------------------------------------------------------ materials: what the painter kit wrote is read back from the nodes
MAT={}
g_=lambda h:[round((lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255),4) for i in (1,3,5)]
CITY=dict(YPA=dict(kind='city',sort=0,col=g_('#f4f8f9'),col2=g_('#3f9aa6'),cell=[6.4,5.2,4.6,3.4],rad=1.5,on=.16),YPB=dict(kind='city',sort=0,col=g_('#eef5f6'),col2=g_('#2f8391'),cell=[4.6,4.6,2.9,2.9],rad=1.45,on=.22),YPC=dict(kind='city',sort=0,col=g_('#f6f9f8'),col2=g_('#55aeb4'),cell=[13,4.4,10.8,2.3],rad=1.14,on=.10),
  YTA=dict(kind='city',sort=1,col=g_('#3fd0b4'),col2=g_('#0c8276'),col3=g_('#aef3e0'),cell=[4,4.2,1,1]),YTB=dict(kind='city',sort=1,col=g_('#3fbcae'),col2=g_('#0d6f72'),col3=g_('#a9ecdd'),cell=[4,5,1,1]),YTC=dict(kind='city',sort=1,col=g_('#b9e04a'),col2=g_('#6f9c12'),col3=g_('#eaffb0'),cell=[4,5,1,1]),YCH=dict(kind='city',sort=2,col=g_('#a9c6cc'),col2=g_('#3b6470'),cell=[4,4,1,1]),
  YS0=dict(kind='city',sort=3,col=g_('#2fc3ad'),col2=g_('#0e3e4a'),col3=g_('#e2fbf3'),seed=0,cell=[4,4,1,1]),YS1=dict(kind='city',sort=3,col=g_('#2fc3ad'),col2=g_('#0e3e4a'),col3=g_('#e2fbf3'),seed=1,cell=[4,4,1,1]),YS2=dict(kind='city',sort=3,col=g_('#2fc3ad'),col2=g_('#0e3e4a'),col3=g_('#e2fbf3'),seed=2,cell=[4,4,1,1]),
  SQ_bay=dict(kind='city',sort=5,tex='f_sq_facade',col=[1,1,1],on=0),SQ_lit=dict(kind='city',sort=5,tex='f_sq_lit',col=[.45,.45,.45],on=.95),SQ_key=dict(kind='city',sort=5,tex='f_sq_key',col=[1,1,1],on=0),SQ_art=dict(kind='city',sort=5,tex='f_sq_art',col=[1,1,1],on=0),SQ_vent=dict(kind='city',sort=5,tex='f_sq_vent',col=[1,1,1],on=0),SQ_meter=dict(kind='city',sort=5,tex='f_sq_meter',col=[.2,.2,.2],on=1.1),SQ_pixel=dict(kind='city',sort=5,tex='f_sq_pixel',col=[.2,.2,.2],on=1.1),
  SQ_shell=dict(kind='city',sort=4,col=g_('#fbf8f1'),cell=[4,4,1,1]),SQ_ink=dict(kind='city',sort=4,col=g_('#12303a'),cell=[4,4,1,1]),SQ_glass=dict(kind='city',sort=4,col=g_('#1d6aa8'),cell=[4,4,1,1]),SQ_ice=dict(kind='glow',col=g_('#52ffe0'),emit=1.5),SQ_lime=dict(kind='glow',col=g_('#dbff32'),emit=1.1),SQ_far1=dict(kind='city',sort=4,col=g_('#86bcd8'),cell=[4,4,1,1]),SQ_far2=dict(kind='city',sort=4,col=g_('#4fb4b2'),cell=[4,4,1,1]),
  YW=dict(kind='city',sort=4,col=g_('#f3f8f9'),cell=[4,4,1,1]),YK=dict(kind='city',sort=4,col=g_('#274650'),cell=[4,4,1,1]),YL=dict(kind='glow',col=g_('#35efbc'),emit=1.35),YY=dict(kind='glow',col=g_('#d4ff3a'),emit=.95),YTUBE=dict(kind='glass',col=g_('#bdf5e8'),a=.3),GLASS=dict(kind='glass',col=g_('#c8f5ec'),a=.3),RINGLIGHT=dict(kind='glow',col=g_('#35efbc'),emit=1.2),TRAFFIC=dict(kind='glow',col=g_('#eafff6'),emit=1.3),FA=dict(kind='city',sort=4,col=g_('#e8f3f2'),cell=[4,4,1,1]),FB=dict(kind='city',sort=4,col=g_('#dcebea'),cell=[4,4,1,1]),FC=dict(kind='city',sort=4,col=g_('#cfe3e3'),cell=[4,4,1,1]),FD=dict(kind='city',sort=4,col=g_('#eef6f5'),cell=[4,4,1,1]),OA=dict(kind='city',sort=4,col=g_('#7f9aa0'),cell=[4,4,1,1]),OB=dict(kind='city',sort=4,col=g_('#93a9ad'),cell=[4,4,1,1]),CROWD=dict(kind='gloss',col=g_('#8fb9bd'),rough=.9,metal=0))
def read(m):
    if m is None: return dict(kind='paint',tex=None,col=[.5,.5,.5],size=1,rough=.8,metal=0,name='none')
    if m.name in MAT: return MAT[m.name]
    r=dict(name=m.name,kind='other'); MAT[m.name]=r
    if m.get('u_kind'): h=m['u_col'].lstrip('#'); r.update(kind=m['u_kind'],col=[round((lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255),4) for i in (0,2,4)],a=m.get('u_a',.5)); return r
    if m.name in('MOON','HALO'): r.update(kind='art' if m.name=='MOON' else 'beam',tex='c_moon' if m.name=='MOON' else 'c_halo',col=[.86,.82,1.0] if m.name=='MOON' else [.55,.48,.85],emit=1.15 if m.name=='MOON' else .55,lit=False,disc=1); return r
    if m.name in CITY: r.update(CITY[m.name]); return r
    if not m.node_tree: r.update(kind='flat',col=lin(m.diffuse_color),rough=.8,metal=0); return r
    n=list(m.node_tree.nodes); ty={x.type for x in n}; by=lambda t:[x for x in n if x.type==t]; pic=[x for x in by('TEX_IMAGE') if x.image]; nm=lambda x:os.path.splitext(os.path.basename(x.image.filepath or x.image.name))[0]
    far=[x for x in by('CAMERA')]
    if far:
        for x in by('MAP_RANGE'):
            if x.inputs[0].is_linked and x.inputs[0].links[0].from_node.type=='CAMERA':
                e=next((q for q in by('MIX_SHADER') if q.inputs[0].is_linked and q.inputs[0].links[0].from_node==x),None); c=e and e.inputs[2].is_linked and e.inputs[2].links[0].from_node
                if c and c.type=='EMISSION': r['far']=[round(x.inputs[1].default_value,1),round(x.inputs[2].default_value,1),round(x.inputs[3].default_value,3),round(x.inputs[4].default_value,3)]+lin(c.inputs[0].default_value)+[c.inputs[1].default_value]
    if 'PRINCIPLED_VOLUME' in ty or 'VOLUME_SCATTER' in ty:
        v=by('PRINCIPLED_VOLUME')[0]; r.update(kind='air',density=v.inputs['Density'].default_value,col=lin(v.inputs['Color'].default_value)); return r
    if m.name.startswith(('ink','of_ink')): r['kind']='ink'; return r
    if 'SHADERTORGB' in ty:
        q=[x for x in by('VALTORGB') if x.color_ramp.interpolation=='CONSTANT' and len(x.color_ramp.elements)==3]
        if q: e=q[0].color_ramp.elements; r.update(kind='cel',steps=[lin(x.color) for x in e],col=lin(e[2].color),cut=[e[1].position,e[2].position]); return r
        r.update(kind='cel',col=[.5,.5,.5],steps=[[.2]*3,[.5]*3,[.8]*3],cut=[.06,.42]); return r
    if 'AMBIENT_OCCLUSION' in ty and pic:
        p=next(x for x in pic if not nm(x).endswith('_rh')); mp=p.inputs[0].links[0].from_node; b=by('BSDF_PRINCIPLED')[0]; mul=next(x for x in by('MIX') if x.inputs[6].is_linked and x.inputs[6].links[0].from_node==p)
        k=mul.inputs[7].default_value; ro=next((x.inputs[1].default_value for x in by('MATH') if x.operation=='MULTIPLY' and x.outputs[0].is_linked and any(l.to_socket.name=='Roughness' for l in x.outputs[0].links)),1)
        bu=by('BUMP'); no=by('TEX_NOISE'); di=0
        if no and no[0].outputs[0].is_linked:
            q=no[0].outputs[0].links[0].to_node
            if q.type=='VALTORGB': di=1-q.color_ramp.elements[0].color[0]
        r.update(kind='paint',tex=nm(p),size=[round(1/max(1e-6,s),4) for s in mp.inputs['Scale'].default_value],col=lin(k),rough=round(ro,3),metal=round(b.inputs['Metallic'].default_value,3),bump=round(bu[0].inputs['Strength'].default_value,3) if bu else 0,dirt=round(di,3),obj=mp.inputs[0].links[0].from_node.type=='TEX_COORD'); return r
    if 'flow' in m.keys() and by('BSDF_PRINCIPLED') and pic and not by('BSDF_TRANSPARENT'):
        b=by('BSDF_PRINCIPLED')[0]; mc=b.inputs['Base Color'].links[0].from_node; r.update(kind='water',tex=nm(pic[0]),base=lin(mc.inputs[6].default_value),shine=lin(mc.inputs[7].default_value),rough=b.inputs['Roughness'].default_value,size=1/max(1e-6,pic[0].inputs[0].links[0].from_node.inputs['Scale'].default_value[0]),speed=[list(x['v']) for x in n if x.name.startswith('flow')]); return r
    if 'BSDF_TRANSPARENT' in ty and pic:
        e=by('EMISSION'); b=by('BSDF_PRINCIPLED'); tn=by('VERTEX_COLOR'); mi=by('MIX'); t=[1,1,1]
        for x in mi:
            for i in (6,7):
                if not x.inputs[i].is_linked and x.blend_type=='MULTIPLY': c=x.inputs[i].default_value; t=[t[j]*c[j] for j in range(3)]
        add=bool(by('ADD_SHADER')) and not tn
        r.update(kind='leaf' if tn else 'beam' if add else 'art',tex=nm(pic[0]),col=lin(t if not add else e[0].inputs[0].default_value),emit=round(e[0].inputs[1].default_value,3) if e else 0,lit=bool(b or tn),flow=[list(x['v']) for x in n if x.name.startswith('flow') and 'v' in x.keys()])
        if add: r['emit']=next((x.inputs[1].default_value for x in by('MATH') if x.operation=='MULTIPLY'),1)
        return r
    if 'EMISSION' in ty and not by('BSDF_PRINCIPLED') and not pic and ('BSDF_TRANSPARENT' not in ty) and not by('EMISSION')[0].inputs[0].is_linked:
        e=by('EMISSION')[0]; r.update(kind='glow',col=lin(e.inputs[0].default_value),emit=round(e.inputs[1].default_value,3)); return r
    b=by('BSDF_PRINCIPLED')
    if b and not b[0].inputs['Base Color'].is_linked: b=b[0]; r.update(kind='gloss',col=lin(b.inputs['Base Color'].default_value),rough=b.inputs['Roughness'].default_value,metal=b.inputs['Metallic'].default_value,alpha=b.inputs['Alpha'].default_value); return r
    return r
# ------------------------------------------------------------------ the path
if 'path5' in S: q=list(S['path5']); P=[V(q[i:i+3]) for i in range(0,len(q),3)]
elif bpy.data.objects.get('p1'): P=[bpy.data.objects['p%d'%i].matrix_world.translation.copy() for i in range(1,9) if bpy.data.objects.get('p%d'%i)]
else: P=[V((0,i*10,1.7)) for i in range(9)]
def cr(a,b,c,e,t): return .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3)
g=lambda j:P[max(0,min(len(P)-1,j))]; fine=[V([cr(*(g(j)[x] for j in (i-1,i,i+1,i+2)),t/24) for x in range(3)]) for i in range(len(P)-1) for t in range(24)]+[P[-1]]
L=[0]; [L.append(L[-1]+(fine[i]-fine[i-1]).length) for i in range(1,len(fine))]; step=2. if 'ride' in S else .5; NP=int(L[-1]/step)+1; W=np.array([[np.interp(k*step,L,[p[x] for p in fine]) for x in range(3)] for k in range(NP)]); log(NAME,'path',round(L[-1],1),'m')
# ------------------------------------------------------------------ collect triangles
def hidden(o):
    while o: 
        if o.hide_render: return True
        o=o.parent
    return False
DROP=('air',); dg=bpy.context.evaluated_depsgraph_get(); G=collections.defaultdict(list); MEN=[]; MOVE={}; seen={}; men_done=set()
for it in dg.object_instances:
    o=it.object; orig=o.original
    if it.is_instance and it.parent:
        ic=it.parent.original.instance_collection
        if ic:
            pid=it.parent.original.name
            if ic.name.startswith(('folk_','run_')):
                if pid not in men_done:
                    men_done.add(pid); M_=it.parent.original.matrix_world; MEN.append(dict(c=ic.name,lib=os.path.basename(ic.library.filepath) if ic.library else '',p=[round(x,3) for x in M_.translation],a=round(M_.to_euler().z,3),s=round(M_.to_scale().x,3),do=str(it.parent.original.get('do',''))))
                continue
    if o.type not in('MESH','CURVE','SURFACE','FONT') or hidden(orig): continue
    if not it.is_instance and not orig.visible_get(): continue
    key=(orig.name if orig.modifiers or o.type!='MESH' or orig.animation_data else None) or orig.data.name; M_=it.matrix_world.copy()
    if key not in seen:
        try: me=o.to_mesh()
        except RuntimeError: continue
        if not me or not len(me.polygons): seen[key]=None; continue
        me.calc_loop_triangles(); nt=len(me.loop_triangles); nv=len(me.vertices); co=np.empty(nv*3,'f'); me.vertices.foreach_get('co',co); tl=np.empty(nt*3,'i'); me.loop_triangles.foreach_get('loops',tl); lv=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',lv); cn=np.empty(len(me.loops)*3,'f'); me.corner_normals.foreach_get('vector',cn); mi=np.empty(nt,'i'); me.loop_triangles.foreach_get('material_index',mi)
        uv=None
        if me.uv_layers.active: uv=np.empty(len(me.loops)*2,'f'); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)[tl]
        tn=None; ca=me.color_attributes.get('tone')
        if ca and ca.domain=='CORNER': tn=np.empty(len(me.loops)*4,'f'); ca.data.foreach_get('color',tn); tn=tn.reshape(-1,4)[tl,:3]
        seen[key]=(co.reshape(-1,3)[lv[tl]],cn.reshape(-1,3)[tl],mi,uv,tn); o.to_mesh_clear()
    if seen[key] is None: continue
    p,nr,mi,uv,tn=seen[key]; A=np.array(M_); p=p@A[:3,:3].T.astype('f')+A[:3,3].astype('f'); N_=np.linalg.inv(A[:3,:3]+np.eye(3)*1e-9); nr=(nr@N_).astype('f'); nr/=np.linalg.norm(nr,axis=1,keepdims=True)+1e-9
    flip=np.linalg.det(A[:3,:3])<0
    mv=''
    if ('rate' in orig.keys() and orig.name.startswith('spin_')) or 'vel' in orig.keys() or 'rail' in orig.keys():
        mv='|'+orig.name
        if mv not in MOVE: Q_=orig.matrix_world.to_quaternion(); MOVE[mv]=dict(p=[round(x,4) for x in orig.matrix_world.translation],q=[round(x,5) for x in (Q_.x,Q_.y,Q_.z,Q_.w)],rate=0 if 'dolly' in str(orig.get('part','')) else round(float(orig.get('rate',0)),5),vel=[round(float(x),3) for x in orig.get('vel',())],span=float(orig.get('span',0)),rail=[float(x) for x in orig.get('rail',())])
    for k in np.unique(mi):
        m=o.material_slots[k].material if k<len(o.material_slots) else None; r=read(m)
        if r['kind'] in('air','ink') or r['name'] in DROP: continue
        q=np.flatnonzero(mi==k); c=(q[:,None]*3+np.array([[0,2,1] if flip else [0,1,2]])).ravel()
        if r['kind']=='city': tn=np.full(p.shape,float(orig.get('seed',.5)),'f')
        G[r['name']+mv].append((p[c],nr[c],uv[c] if uv is not None else np.zeros((len(c),2),'f'),tn[c] if tn is not None else np.ones((len(c),3),'f')))
class M2(dict):
    def __missing__(s,k): return dict.__getitem__(s,k.split('|')[0])
MAT=M2(MAT)
TRI={k:[np.concatenate([x[i] for x in v]).reshape(-1,3,w) for i,w in ((0,3),(1,3),(2,2),(3,3))] for k,v in G.items()}; log('materials',len(TRI),'triangles',sum(len(v[0]) for v in TRI.values()),'people',len(MEN)); print('KINDS',collections.Counter(MAT[k]['kind'] for k in TRI)); print('OTHER',[(k,len(TRI[k][0])) for k in TRI if MAT[k]['kind']=='other'])
# ------------------------------------------------------------------ finer triangles where the walker is near: light needs corners
WX=W[::4,:3]; LIT=('paint','cel','gloss','leaf','other','flat')
def near(p):
    d=np.full(len(p),1e9,'f')
    for w in WX: d=np.minimum(d,((p-w)**2).sum(1))
    return np.sqrt(d)
K_=(1.6,3.0) if 'ride' in S else (1,1)
def split(T):
    for _ in range(9):
        p=T[0]; n=len(p); e=p[:,[1,2,0]]-p; el=np.sqrt((e*e).sum(2)); mid=(p+p[:,[1,2,0]])/2; cand=el>.7; big=np.zeros_like(cand)
        if cand.any(): d=near(mid[cand]); lim=np.where(d<6*K_[0],.8*K_[1],np.where(d<14*K_[0],1.5*K_[1],np.where(d<40,3.5*K_[1],14))); big[cand]=el[cand]>lim*(2 if QUICK else 1)
        k=big.sum(1)
        if not k.any() or n>BIG: break
        out=[[t[k==0]] for t in T]
        for s in range(3):       # one edge: two triangles
            q=(k==1)&big[:,s]
            if q.any():
                i,j,l=s,(s+1)%3,(s+2)%3
                for t,o in zip(T,out): x=t[q]; m=(x[:,i]+x[:,j])/2; o+= [np.stack((x[:,i],m,x[:,l]),1),np.stack((m,x[:,j],x[:,l]),1)]
            q=(k==2)&~big[:,s]   # edge s stays whole
            if q.any():
                i,j,l=s,(s+1)%3,(s+2)%3
                for t,o in zip(T,out): x=t[q]; m=(x[:,j]+x[:,l])/2; w=(x[:,l]+x[:,i])/2; o+= [np.stack((m,x[:,l],w),1),np.stack((x[:,i],x[:,j],m),1),np.stack((x[:,i],m,w),1)]
        q=k==3
        if q.any():
            for t,o in zip(T,out): x=t[q]; m=(x+x[:,[1,2,0]])/2; o+= [np.stack((x[:,0],m[:,0],m[:,2]),1),np.stack((m[:,0],x[:,1],m[:,1]),1),np.stack((m[:,2],m[:,1],x[:,2]),1),m]
        T=[np.concatenate(o) for o in out]
    T[1]=T[1]/(np.linalg.norm(T[1],axis=2,keepdims=True)+1e-9); return T
CUT=[k for k in TRI if MAT[k]['kind'] in LIT and MAT[k]['kind']!='leaf']; BIG=1150000
for _ in range(7):      # as fine as the land can afford
    T2={}; n_=sum(len(TRI[k][0]) for k in TRI if k not in CUT)
    for k in CUT:
        T2[k]=split([x.copy() for x in TRI[k]]); n_+=len(T2[k][0])
        if n_>BIG*1.02: break
    if n_<=BIG*1.02: break
    K_=(K_[0]*.93,K_[1]*1.28); log('too fine',n_,'->',[round(x,2) for x in K_])
TRI.update(T2)
for k in TRI:
    if MAT[k].get('disc'):
        p=TRI[k][0]; q=p.reshape(-1,3); c=(q.min(0)+q.max(0))/2; n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]).sum(0); n/=np.linalg.norm(n)+1e-9; x=np.cross((0,0,1),n); x/=np.linalg.norm(x); y=np.cross(n,x); R=np.linalg.norm(q-c,axis=1).max(); TRI[k][2]=np.stack((((p-c)@x)/R/2+.5,((p-c)@y)/R/2+.5),2).astype('f')
log('after splitting',sum(len(v[0]) for v in TRI.values()))
# ------------------------------------------------------------------ light
order=[k for k in TRI if MAT[k]['kind'] in LIT]; sun=[o for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render]; sun.sort(key=lambda o:-o.data.energy); SUN=sun[0] if sun else None
def bake():
    p=np.concatenate([TRI[k][0] for k in order]); n=np.concatenate([TRI[k][1] for k in order]); fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9; sgn=np.sign((fn[:,None]*n).sum(2).sum(1))[:,None]; fn*=np.where(sgn==0,1,sgn); c=p.mean(1,keepdims=True); q=p+(c-p)*.07+fn[:,None]*.006; nf=len(q)
    me=bpy.data.meshes.new('bake'); me.vertices.add(nf*3); me.vertices.foreach_set('co',q.ravel()); me.loops.add(nf*3); me.loops.foreach_set('vertex_index',np.arange(nf*3)); me.polygons.add(nf); me.polygons.foreach_set('loop_start',np.arange(nf)*3); me.polygons.foreach_set('use_smooth',np.ones(nf,bool)); me.update(); rev=(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*n.mean(1)).sum(1)<0
    me.normals_split_custom_set(n.reshape(-1,3).tolist()) if nf<2500000 else None; ca=me.color_attributes.new('L','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=ca
    m=bpy.data.materials.new('white'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); d=t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); ou=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(d.outputs[0],ou.inputs[0]); me.materials.append(m); o=bpy.data.objects.new('bake',me); S.collection.objects.link(o)
    for v in ('camera','diffuse','glossy','transmission','volume_scatter','shadow'): setattr(o,'visible_'+v,False)
    for x in list(S.objects):      # air and effects do not take part; flat figures become plain
        if x.type=='MESH' and x is not o and any(s.material and read(s.material)['kind'] in('air','beam') for s in x.material_slots): x.hide_render=True
    for mm in bpy.data.materials:
        r=MAT.get(mm.name) or (read(mm) if mm.node_tree else None)
        if r and r['kind'] in('cel','ink') and mm.node_tree and not mm.library:
            if r['kind']=='ink': continue
            t=mm.node_tree; ou=next((x for x in t.nodes if x.type=='OUTPUT_MATERIAL'),None); d=t.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*r['col'],1); t.links.new(d.outputs[0],ou.inputs[0])
    for x in S.objects:
        for md in list(x.modifiers):
            if md.name.startswith('ink'): x.modifiers.remove(md)
    S.render.engine='CYCLES'; cy=S.cycles; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(x,'use',x.type=='METAL') for x in pr.devices]; cy.device='GPU'; cy.max_bounces=4; cy.diffuse_bounces=3; cy.glossy_bounces=1; cy.transparent_max_bounces=8; cy.sample_clamp_indirect=6; cy.use_denoising=False; cy.caustics_reflective=cy.caustics_refractive=False; S.render.bake.target='VERTEX_COLORS'; S.render.bake.use_clear=True
    for x in S.objects: x.select_set(False) if x.visible_get() else None
    o.select_set(True); bpy.context.view_layer.objects.active=o
    def one(pas,spp): cy.samples=spp; bpy.ops.object.bake(type='DIFFUSE',pass_filter=pas,target='VERTEX_COLORS'); r=np.empty(nf*12,'f'); me.color_attributes['L'].data.foreach_get('color',r); return r.reshape(-1,3,4)[:,:,:3].copy()
    for s in sun: s.hide_render=s is SUN
    d=one({'DIRECT'},24 if QUICK else 60); log('direct baked'); 
    for s in sun: s.hide_render=False
    i=one({'INDIRECT'},24 if QUICK else 44); log('bounce baked'); return p,n,d+i
p,n,LI=bake()
def weld_mean(p,n,c,k=3):      # the same corner of neighbours that face the same way shares its light
    key=np.concatenate([np.round(p.reshape(-1,3)*200+.37),np.round(n.reshape(-1,3)*k)],1).astype('i8'); h=key@np.array([73856093,19349663,83492791,2654435761,805306457,402653189],'i8'); _,inv=np.unique(h,return_inverse=True); inv=inv.ravel(); cnt=np.bincount(inv); x=c.reshape(-1,3); return np.stack([np.bincount(inv,x[:,i])/cnt for i in range(3)],1)[inv].reshape(c.shape).astype('f')
for _ in range(2): LI=weld_mean(p,n,LI); m=LI.mean(1,keepdims=True); LI=LI*.62+m*.38
LI=weld_mean(p,n,LI); log('light mean',LI.reshape(-1,3).mean(0).round(3),'p99',np.percentile(LI,99).round(2)); assert QUICK or LI.mean()>.002,'the bake came out black: is another job using the graphics memory?'; pos=0; LT={}
for k in order: nt=len(TRI[k][0]); LT[k]=LI[pos:pos+nt]; pos+=nt
# ------------------------------------------------------------------ write
B=bytearray(); MESH=[]; RNG=4.0
def put(x): 
    while len(B)%4: B.append(0)
    o=len(B); B.extend(x.tobytes()); return o
mats=sorted({k.split('|')[0] for k in TRI}); movers=list(MOVE); cell=36.0
for k in TRI:
    mi=mats.index(k.split('|')[0]); mv=movers.index('|'+k.split('|')[1]) if '|' in k else -1; r=MAT[k]; p,n,uv,tn=TRI[k]
    if mv>=0:
        from mathutils import Quaternion
        d=MOVE[movers[mv]]; R3=np.array(Quaternion((d['q'][3],*d['q'][:3])).to_matrix(),'f'); p=(p-np.array(d['p'],'f'))@R3; n=n@R3
    c=LT.get(k); nt=len(p); hasuv=r['kind'] in('art','leaf','beam','other','water','veil','city')
    col=np.sqrt(np.clip((c if c is not None else np.ones_like(tn))*1.0,0,RNG)/RNG); al=tn.mean(2,keepdims=True) if r['kind']=='leaf' else np.ones((nt,3,1),'f')
    size=cell; ci=np.zeros(nt,int)
    while nt>1500 and mv<0:      # pieces that can be left out when nobody looks at them, but never many tiny ones
        _,ci=np.unique(np.floor(p.mean(1)[:,:2]/size).astype(int),axis=0,return_inverse=True); ci=ci.ravel()
        if ci.max()<max(1,nt/1500): break
        size*=1.5
    for cc in range(ci.max()+1):
        sel=np.flatnonzero(ci==cc)
        for s0 in range(0,len(sel),20000):
            s=sel[s0:s0+20000]; q=p[s].reshape(-1,3)[:,[0,2,1]]; no=n[s].reshape(-1,3)[:,[0,2,1]]; u=uv[s].reshape(-1,2); cl=np.concatenate([col[s].reshape(-1,3),np.clip(al[s].reshape(-1,1),0,1)],1); lo=q.min(0); sz=np.maximum(q.max(0)-lo,1e-4)
            qp=np.round((q-lo)/sz*65535).astype('u2'); qn=np.round(np.clip(no,-1,1)*127).astype('i1'); qc=np.round(np.clip(cl,0,1)*255).astype('u1'); rec=np.zeros(len(q),dtype=[('p','u2',4),('n','i1',4),('c','u1',4)]+([('u','f4',2)] if hasuv else [])); rec['p'][:,:3]=qp; rec['n'][:,:3]=qn; rec['c']=qc
            if hasuv: rec['u']=u
            un,ix=np.unique(rec.view('V%d'%rec.dtype.itemsize).ravel(),return_inverse=True); ix=ix.ravel().reshape(-1,3)[:,[0,2,1]]; first=np.zeros(len(un),'i8'); ordr=np.argsort(ix.ravel(),kind='stable')
            # order the vertices as they are used: packs better and draws faster
            _,fu=np.unique(ix.ravel(),return_index=True); perm=np.argsort(fu); inv=np.empty_like(perm); inv[perm]=np.arange(len(perm)); un=un[perm]; ix=inv[ix].astype('u2')
            if len(un)>65535: raise SystemExit('too many corners')
            MESH.append([mi,len(un),put(un),ix.size,put(ix.ravel()),int(hasuv),*[round(float(x),4) for x in lo],*[round(float(x),4) for x in sz],mv])
# ------------------------------------------------------------------ path: ground, free width, light along it
bk=bpy.data.objects.get('bake'); bpy.data.objects.remove(bk) if bk else None
for x in S.objects:
    if x.instance_type=='COLLECTION': x.hide_viewport=True
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); PATH=[]; z0=None
pp=np.concatenate([TRI[k][0].reshape(-1,3) for k in order]); pl=LI.reshape(-1,3); up=np.concatenate([TRI[k][1].reshape(-1,3) for k in order])[:,2]>.6; fp,fl=pp[up],pl[up]
for i in range(NP):
    c=V(W[i]); t=V(W[min(NP-1,i+1)]-W[max(0,i-1)]); t.z=0; t.normalize(); s=V((t.y,-t.x,0))   # to the right
    def ground(q,z):
        h=S.ray_cast(dg,V((q.x,q.y,z+.9)),V((0,0,-1)),distance=4); return h[1].z if h[0] else None
    zc=ground(c,c.z-1.7) ; zc=zc if zc is not None and zc<c.z-.6 else (c.z-1.7); ext=[]; prof=[]
    for sg in (-1,1):
        free=0; z=zc; d=s*sg
        for k in range(1,25):
            q=c+d*(k*.25); g_=ground(V((q.x,q.y,0)),z)
            if g_ is None or abs(g_-z)>.24: break
            if any(S.ray_cast(dg,V((c.x,c.y,zc))+d*((k-1)*.25)+V((0,0,h)),d,distance=.25+.30)[0] for h in (.45,1.1,1.6)): break
            z=g_; free=k*.25
        ext.append(free)
    hs=[]
    for k in range(-4,5): q=c+s*(k/4*(ext[0] if k<0 else ext[1])); z=ground(q,zc); hs.append(round(z if z is not None and abs(z-zc)<1.2 else zc,3))
    d2=((fp-np.array((c.x,c.y,zc)))**2).sum(1); ne=np.argpartition(d2,40)[:40]; li=fl[ne].mean(0); PATH.append([round(c.x,3),round(c.y,3),round(zc,3),round(s.x,4),round(s.y,4),round(ext[0],2),round(ext[1],2),*hs,*[round(float(x),3) for x in li]])
for m in MEN:
    d2=((fp-np.array(m['p']))**2).sum(1); m['l']=[round(float(x),3) for x in fl[np.argpartition(d2,40)[:40]].mean(0)]
# ------------------------------------------------------------------ sky, sun, lamps
w=S.world; SKY={}
if w and w.node_tree:
    n_=w.node_tree.nodes; en=next((x for x in n_ if x.type=='TEX_ENVIRONMENT'),None); bg=[x for x in n_ if x.type=='BACKGROUND']; ra=next((x for x in n_ if x.type=='VALTORGB'),None)
    if os.path.exists(os.path.dirname(SRC)+'/tex/f_city_sky.png') and NAME=='city': SKY=dict(img='f_city_sky',k=1.0,turn=0)
    elif en: mp=next((x for x in n_ if x.type=='MAPPING'),None); SKY=dict(img=os.path.splitext(os.path.basename(en.image.filepath or en.image.name))[0],k=bg[-1].inputs[1].default_value,turn=mp.inputs['Rotation'].default_value[2] if mp else 0)
    elif ra: SKY=dict(stops=[[round(e.position,3),*lin(e.color)] for e in ra.color_ramp.elements])
    else: SKY=dict(stops=[[0,*lin(bg[0].inputs[0].default_value)]])
LAMPS=[]
for o in S.objects:
    if o.type=='LIGHT' and o.data.type!='SUN' and not hidden(o): q=o.matrix_world.translation; LAMPS.append([*[round(x,2) for x in q],*lin(o.data.color),round(o.data.energy,1),o.data.type])
d=(SUN.matrix_world.to_3x3()@V((0,0,-1))).normalized() if SUN else V((0,0,-1)); airs=[r for r in MAT.values() if r['kind']=='air']; far=collections.Counter(tuple(r['far']) for r in MAT.values() if 'far' in r).most_common(1)
RIDE=[round(float(x),4) for x in S['ride']] if 'ride' in S else None; RAIL=[round(float(x),2) for x in S['rail']] if 'rail' in S else None
H=dict(name=NAME,ride=RIDE,rail=RAIL,range=RNG,mats=[MAT[k] for k in mats],mesh=MESH,move=[MOVE[m] for m in movers],path=PATH,step=step,people=MEN,sky=SKY,lamps=LAMPS,duel=[round(float(x),3) for x in S['duel']] if 'duel' in S else None,sun=dict(d=[round(x,4) for x in d],col=lin(SUN.data.color) if SUN else [0,0,0],k=round(SUN.data.energy,3) if SUN else 0),far=far[0][0] if far else None,air=[airs[0]['density'],*airs[0]['col']] if airs else None)
j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*((-len(j))%4); raw=struct.pack('<4sI',b'MYL1',len(j))+j+bytes(B); os.makedirs(OUT,exist_ok=True); open(OUT+'/%s.bytes'%NAME,'wb').write(gzip.compress(raw,9 if not QUICK else 3)); TEXS=sorted({r['tex'] for r in H['mats'] if r.get('tex')}|({SKY['img']} if SKY.get('img') else set()))
log('DONE',NAME,'raw %.1f MB gz %.1f MB'%(len(raw)/1e6,os.path.getsize(OUT+'/%s.bytes'%NAME)/1e6),'meshes',len(MESH),'corners',sum(m[1] for m in MESH)); print('TEX',' '.join(TEXS)); print('FAR',H['far'],'AIR',H['air'],'SUN',H['sun'],'SKY',SKY); print('WIDTH',[tuple(q[5:7]) for q in PATH[::12]])
