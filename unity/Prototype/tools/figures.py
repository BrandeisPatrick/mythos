"""Flat figures with ink for Unity: blender -b -P figures.py -- out_dir  kind:name:file.blend[:triangles] ...
   kind run = collections run_* are the frames of one figure, folk = collections folk_* are different people, hero = the whole file is one figure.
   A figure is one mesh: place, normal, smooth normal for the ink hull and its width, number of its colour in a palette."""
import bpy,sys,os,json,gzip,struct
import numpy as np
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:]; OUT=a[0]; os.makedirs(OUT,exist_ok=True)
lin=lambda c:[round(float(x),4) for x in c[:3]]
def steps(m):
    """Three flat colours, the hard highlight, and whether it shines by itself."""
    n=m.node_tree.nodes if m.node_tree else []; r=next((x for x in n if x.type=='VALTORGB' and x.color_ramp.interpolation=='CONSTANT' and len(x.color_ramp.elements)==3),None)
    if r:
        e=r.color_ramp.elements; sp=next((x for x in n if x.type=='MIX' and x.data_type=='RGBA' and x.inputs[0].is_linked and x.inputs[0].links[0].from_node.type=='MATH' and x.inputs[0].links[0].from_node.operation=='GREATER_THAN' and not x.inputs[7].is_linked),None); return [lin(e[0].color),lin(e[1].color),lin(e[2].color),lin(sp.inputs[7].default_value) if sp else [-1,0,0]]
    e=next((x for x in n if x.type=='EMISSION'),None); c=lin(e.inputs[0].default_value) if e else lin(m.diffuse_color); k=e.inputs[1].default_value if e else 1; c=[round(x*k,4) for x in c]; return [c,c,c,[-2,0,0]]
SWAY=dict(D=lambda n,p:(.62*np.clip((1.25-p[:,2])/1.25,0,1) if n in('Train','Stole','Sash','Robe','Piping','Setting') else None),
          R=lambda n,p:(.72*np.clip((1.35-p[:,2])/1.0,0,1) if n in('Pleats','Mantle','Sash','Piping') else None),
          X=lambda n,p:(np.clip((1.45-p[:,2])/1.4,0,1) if n=='Sash' else .42*np.clip((p[:,0]-.10)/.65,0,1)*(p[:,2]>.85) if n in('Flight feather','Piping') else None)) # what the wind moves on a rival who stands: by the name of the part and its place
def gather(obs,budget=None,sway=None):
    for o in obs:
        for md in list(o.modifiers):
            if md.name.startswith('ink') and md.type=='SOLIDIFY': o['inkw']=abs(md.thickness)*abs(o.matrix_world.to_scale().x); o.modifiers.remove(md)
            elif budget and md.type in('BEVEL','WEIGHTED_NORMAL'): o.modifiers.remove(md)
    if budget:
        cnt={o.name:sum(len(p.vertices)-2 for p in o.data.polygons)*(2 if any(m.type=='SOLIDIFY' for m in o.modifiers) else 1) for o in obs}; tot=sum(cnt.values()); big=sum(v for v in cnt.values() if v>700); k=min(1,max(.08,(budget-(tot-big))/max(1,big)))
        print('  triangles',tot,'big',big,'ratio',round(k,3))
        if k<1:
            for o in obs:
                if cnt[o.name]>700: md=o.modifiers.new('less','DECIMATE'); md.ratio=max(k,500/cnt[o.name])
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); P=[];N=[];Q=[];C=[];W=[];Z=[]
    for o in obs:
        e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); nt=len(me.loop_triangles)
        if not nt: e.to_mesh_clear(); continue
        co=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); vn=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('normal',vn); vn=vn.reshape(-1,3); tl=np.empty(nt*3,'i'); me.loop_triangles.foreach_get('loops',tl); lv=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',lv); cn=np.empty(len(me.loops)*3,'f'); me.corner_normals.foreach_get('vector',cn); mi=np.empty(nt,'i'); me.loop_triangles.foreach_get('material_index',mi)
        A=np.array(o.matrix_world); I=np.linalg.inv(A[:3,:3]+np.eye(3)*1e-9); f=lambda v:(lambda q:q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-9))(v@I); p=co[lv[tl]]@A[:3,:3].T+A[:3,3]; fl=np.linalg.det(A[:3,:3])<0; idx=np.arange(nt*3).reshape(-1,3); idx=(idx[:,[0,2,1]] if fl else idx).ravel()
        ms=[s.material for s in o.material_slots]; pal=np.array([PAL(m) for m in ms] or [0]); mi=np.minimum(mi,len(pal)-1); P.append(p[idx]); N.append(f(cn.reshape(-1,3)[tl])[idx]); Q.append(f(vn[lv[tl]])[idx]); C.append(np.repeat(pal[mi],3)); W.append(np.full(nt*3,o.get('inkw',0),'f')); z=sway(o.name.split('.')[0],p[idx]) if sway else None; Z.append(np.zeros(nt*3,'f') if z is None else z.astype('f')); e.to_mesh_clear()
    return [np.concatenate(x) for x in (P,N,Q,C,W,Z)]
PALS=[]; PN={}; INK=['#0a0710']
def PAL(m):
    k=m.name if m else '-'
    if k not in PN: PN[k]=len(PALS); PALS.append(steps(m) if m else [[.3]*3]*3+[[-1,0,0]])
    return PN[k]
def write(name,frames):
    """frames: the same triangles at other places."""
    p0,n0,q0,c0,w0,z0=frames[0]; U=lambda v:v[:,[0,2,1]]; allp=np.concatenate([U(f[0]) for f in frames]); lo=allp.min(0); sz=np.maximum(allp.max(0)-lo,1e-4); F=[]
    for p,n,q,c,w,_ in frames: F.append((np.round((U(p)-lo)/sz*65535).astype('u2'),np.round(U(n)*127).astype('i1'),np.round(U(q)*127).astype('i1')))
    key=np.concatenate([np.concatenate([f[0].astype('i4'),f[1].astype('i4'),f[2].astype('i4')],1) for f in F]+[c0[:,None].astype('i4')],1) if len(F)<2 else np.concatenate([F[0][0].astype('i4'),F[0][1].astype('i4'),F[0][2].astype('i4'),F[len(F)//2][0].astype('i4'),F[len(F)//3][0].astype('i4'),c0[:,None].astype('i4')],1)
    _,fi,ix=np.unique(np.ascontiguousarray(key).view('V%d'%(key.shape[1]*4)).ravel(),return_index=True,return_inverse=True); ix=ix.ravel(); _,fu=np.unique(ix,return_index=True); perm=np.argsort(fu); inv=np.empty_like(perm); inv[perm]=np.arange(len(perm)); fi=fi[perm]; ix=inv[ix].reshape(-1,3)[:,[0,2,1]].ravel()
    nv=len(fi); B=bytearray(); off=[]
    def put(x):
        while len(B)%4: B.append(0)
        off.append(len(B)); B.extend(x.tobytes())
    put(ix.astype('u4')); s=np.zeros((nv,4),'u1'); s[:,0]=c0[fi]; s[:,1]=np.clip(np.round(w0[fi]/.03*255),0,255); s[:,2]=np.clip(np.round(z0[fi]*255),0,255); put(s)
    for p,n,q in F:
        a_=np.zeros((nv,4),'u2'); a_[:,:3]=p[fi]; put(a_); b=np.zeros((nv,4),'i1'); b[:,:3]=n[fi]; put(b); b=np.zeros((nv,4),'i1'); b[:,:3]=q[fi]; put(b)
    H=dict(name=name,frames=len(F),nv=nv,ni=len(ix),lo=[round(float(x),4) for x in lo],sz=[round(float(x),4) for x in sz],off=off,pal=PALS,names=[k.split('.')[0] for k in PN],ink=INK_()); j=json.dumps(H,separators=(',',':')).encode(); j+=b' '*((-len(j))%4); open(OUT+'/%s.bytes'%name,'wb').write(gzip.compress(struct.pack('<4sI',b'MYF1',len(j))+j+bytes(B),9)); print('FIGURE',name,'frames',len(F),'triangles',len(ix)//3,'corners',nv,'kB',os.path.getsize(OUT+'/%s.bytes'%name)//1024,flush=True)
def INK_():
    m=next((m for m in bpy.data.materials if m.name.startswith('ink#')),None); h=(m.name[4:11] if m else '#0a0710').lstrip('##')[:6]; c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return [round(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4,4) for x in c]
for job in a[1:]:
    k,name,f,*r=job.split(':'); bpy.ops.wm.open_mainfile(filepath=f); PALS.clear(); PN.clear(); S=bpy.context.scene
    vis=lambda o:o.type=='MESH' and not o.hide_render and not o.name.startswith(('floor','ground','ped'))
    if k=='hero': write(name,[gather([o for o in S.objects if vis(o)],int(r[0]) if r else None,SWAY.get(name[-1]))]); continue
    cs=sorted([c for c in bpy.data.collections if c.name.startswith(k+'_')],key=lambda c:c.name)
    for c in cs:
        if c.name not in S.collection.children: 
            try: S.collection.children.link(c)
            except RuntimeError: pass
    if k=='run':
        fr=[gather(sorted([o for o in c.all_objects if vis(o)],key=lambda o:o.name)) for c in cs]; print('  corners per frame',{len(f[0]) for f in fr}); write(name,fr)
    else:
        for i,c in enumerate(cs): PALS.clear(); PN.clear(); write('%s_%02d'%(name,i),[gather([o for o in c.all_objects if vis(o)])])
