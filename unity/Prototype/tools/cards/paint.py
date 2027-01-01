"""Stands a monster of the game up in Blender in the colours of its faction, under flat light with ink lines.
A part = material x bones x family of colour. A new colour is a smooth ramp along the painting's own light and dark (rules in ../looks.py)."""
import sys,os,tempfile; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE+'/../figures',HERE+'/..']
from world import *
import bpy,numpy as np
from hue import lab,rgb,hx
TMP=tempfile.mkdtemp(); ROOT=HERE+'/../../../../'; SEEN=[]
def _full(p):
    """Some files hold an empty part that stops the importer: read them without it."""
    import json,struct
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); e={i for i,m in enumerate(j['meshes']) if not m['primitives']}
    if not e: return p
    for k in j['nodes']:
        if k.get('mesh') in e: k.pop('mesh'); k.pop('skin',None)
    for i in e: j['meshes'][i]['primitives']=j['meshes'][0]['primitives']
    t=json.dumps(j).encode(); t+=b' '*(-len(t)%4); r=b[20+n:]; q=os.path.join(TMP,p.split('/')[-1]); open(q,'wb').write(b[:8]+struct.pack('<I',20+len(t)+len(r))+struct.pack('<I',len(t))+b'JSON'+t+r); return q
def _nofilter():
    import io_scene_gltf2.io.imp.gltf2_io_binary_meshopt as q
    f0=q.MeshoptDecoder.get_buffer_view
    def f(gltf,i):
        e=gltf.data.buffer_views[i].extensions or {}
        for v in e.values():
            if isinstance(v,dict) and v.get('filter')=='NONE': del v['filter']
        return f0(gltf,i)
    q.MeshoptDecoder.get_buffer_view=staticmethod(f)
def _base(m):
    p=m.node_tree and next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
    if p is None: return None,None,None
    bc=p.inputs['Base Color']; t=None
    if bc.is_linked:
        q=[bc.links[0].from_node]
        while q and t is None:
            x=q.pop(0)
            if x.type=='TEX_IMAGE': t=x
            else: q+=[k.from_node for i in x.inputs for k in i.links]
    return p,bc,t
ARR={}
def arr(im):
    if im.name not in ARR: w,h=im.size; a=np.empty(w*h*4,'f'); im.pixels.foreach_get(a); ARR[im.name]=a.reshape(h,w,4)
    return ARR[im.name]
def fam(k,h,wd,c0=.045,l0=0,l1=1.0):
    """How much a pixel belongs to a family of colour: hue h +- wd degrees, 0..1 with a soft edge."""
    C=np.hypot(k[...,1],k[...,2]); H=np.degrees(np.arctan2(k[...,2],k[...,1])); d=np.abs((H-h+180)%360-180); return np.clip((wd-d)/10+.5,0,1)*np.clip((C-c0)/.02+.5,0,1)*np.clip((k[...,0]-l0)/.04+.5,0,1)*np.clip((l1-k[...,0])/.04+.5,0,1)
def ramp(x,R):
    X=[p for p,_ in R]; K=np.array([lab(hx(h)) for _,h in R]); return np.stack([np.interp(x,X,K[:,i]) for i in range(3)],-1)
def convert(a,rules,uvm=None):
    """rules: [(family or None for everything, ramp or dict(sat=,val=,hue=))]. Later rules win."""
    k=lab(a[...,:3]); y=k.copy()
    for fm,R in rules:
        w=np.ones(k.shape[:2]) if fm is None else fam(k,*fm)
        if isinstance(R,dict):
            z=k.copy(); z[...,0]=np.clip(z[...,0]*R.get('val',1)+R.get('add',0),0,1); c,s=cos(radians(R.get('hue',0))),sin(radians(R.get('hue',0))); u,v=z[...,1]*R.get('sat',1),z[...,2]*R.get('sat',1); z[...,1],z[...,2]=u*c-v*s,u*s+v*c
        else:
            q=w>.5 if fm is not None else np.ones(w.shape,bool)
            if uvm is not None and (q&uvm).sum()>200: q=q&uvm
            if q.sum()<50: continue
            lo,hi=np.percentile(k[q][:,0],(3,97)); z=ramp(np.clip((k[...,0]-lo)/max(hi-lo,.02),0,1),R)
        y=y*(1-w[...,None])+z*w[...,None]
    o=a.copy(); o[...,:3]=rgb(y); return o
def light(m,tex,glowc=None,sh=((.20,.15,.30),(.60,.52,.68)),spec=None,rim=None,val=1.0,sat=1.0,soft=.03):
    """Flat light over a painting: a deep and a middle shadow with a colour of their own, a hard highlight, a light edge."""
    m['t']=1; n=m.node_tree.nodes; l=m.node_tree.links; out=next(x for x in n if x.type=='OUTPUT_MATERIAL'); em=n.new('ShaderNodeEmission'); _,bc,t=_base(m)
    src=None
    if tex is not None and t is not None:
        x=n.new('ShaderNodeTexImage'); x.image=tex; src=x.outputs[0]
        if t.inputs[0].is_linked: l.new(t.inputs[0].links[0].from_socket,x.inputs[0])
    elif tex is not None: r=n.new('ShaderNodeRGB'); r.outputs[0].default_value=(*tex,1); src=r.outputs[0]
    if glowc: 
        if src: l.new(src,em.inputs[0])
        else: em.inputs[0].default_value=srgb(glowc)
        em.inputs[1].default_value=1.25; l.new(em.outputs[0],out.inputs[0]); return
    df=n.new('ShaderNodeBsdfDiffuse'); s=n.new('ShaderNodeShaderToRGB'); l.new(df.outputs[0],s.inputs[0]); b=n.new('ShaderNodeRGBToBW'); l.new(s.outputs[0],b.inputs[0])
    st=n.new('ShaderNodeValToRGB'); e=st.color_ramp.elements; e[0].position=.06; e[0].color=(*sh[0],1); e[1].position=.06+soft; e[1].color=(*sh[1],1)
    for p,c in ((.36,(*sh[1],1)),(.36+soft,(1,1,1,1))): x=e.new(p); x.color=c
    l.new(b.outputs[0],st.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Value'].default_value=val*1.12; l.new(src,hs.inputs['Color']); l.new(hs.outputs[0],mx.inputs[6]); l.new(st.outputs[0],mx.inputs[7]); col=mx.outputs[2]
    if spec:
        gl=n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=spec[1]; s2=n.new('ShaderNodeShaderToRGB'); l.new(gl.outputs[0],s2.inputs[0]); b2=n.new('ShaderNodeRGBToBW'); l.new(s2.outputs[0],b2.inputs[0]); gt=n.new('ShaderNodeMapRange'); gt.inputs[1].default_value=spec[2]; gt.inputs[2].default_value=spec[2]+.08; l.new(b2.outputs[0],gt.inputs[0]); a=n.new('ShaderNodeMix'); a.data_type='RGBA'; a.blend_type='SCREEN' if len(spec)<4 else 'MIX'; l.new(gt.outputs[0],a.inputs[0]); l.new(col,a.inputs[6]); a.inputs[7].default_value=srgb(spec[0]); col=a.outputs[2]
    if rim:
        fr=n.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.30; g=n.new('ShaderNodeNewGeometry'); dp=n.new('ShaderNodeVectorMath'); dp.operation='DOT_PRODUCT'; dp.inputs[1].default_value=V(rim[1]).normalized(); l.new(g.outputs['Normal'],dp.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(fr.outputs['Facing'],mu.inputs[0]); l.new(dp.outputs['Value'],mu.inputs[1]); gt=n.new('ShaderNodeMapRange'); gt.inputs[1].default_value=rim[2]; gt.inputs[2].default_value=rim[2]+.05; gt.inputs[4].default_value=rim[3] if len(rim)>3 else .8; l.new(mu.outputs[0],gt.inputs[0]); a=n.new('ShaderNodeMix'); a.data_type='RGBA'; a.blend_type='SCREEN'; l.new(gt.outputs[0],a.inputs[0]); l.new(col,a.inputs[6]); a.inputs[7].default_value=srgb(rim[0]); col=a.outputs[2]
    l.new(col,em.inputs[0]); l.new(em.outputs[0],out.inputs[0]); m.use_backface_culling=False
def split(o,regions):
    """regions: [(name, test(bone name))]: give those faces their own copy of the material. Returns nothing; material names get '@name'."""
    me=o.data; nv=len(me.vertices); dom=np.full(nv,-1)
    for v in me.vertices:
        if v.groups: dom[v.index]=max(v.groups,key=lambda g:g.weight).group
    names=[g.name for g in o.vertex_groups]; which=np.full(len(names)+1,-1)
    for i,n in enumerate(names): which[i]=next((k for k,(_,t) in enumerate(regions) if t(n)),-1)
    reg=which[dom]; mi=np.empty(len(me.polygons),'i'); me.polygons.foreach_get('material_index',mi); first=np.array([p.vertices[0] for p in me.polygons]); fr=reg[first]; new=mi.copy()
    for k,(rn,_) in enumerate(regions):
        for i in range(len(o.material_slots)):
            q=(fr==k)&(mi==i); m=o.material_slots[i].material
            if not q.any() or m is None: continue
            c=m.copy(); c.name=m.name.split('.')[0]+'@'+rn; me.materials.append(c); new[q]=len(me.materials)-1
    me.polygons.foreach_set('material_index',new); me.update()
def faces_uv(o,si,size=384):
    """Which pixels of the painting this slot uses, roughly."""
    me=o.data; U=np.empty(len(me.loops)*2,'f'); me.uv_layers.active.data.foreach_get('uv',U); U=U.reshape(-1,2)%1; mi=np.empty(len(me.loops),'i')
    for p in me.polygons: mi[p.loop_start:p.loop_start+p.loop_total]=p.material_index
    u=U[mi==si]; M=np.zeros((size,size),bool); M[(u[:,1]*size).astype(int)%size,(u[:,0]*size).astype(int)%size]=1
    for ax in (0,1): M=M|np.roll(M,1,ax)|np.roll(M,-1,ax)
    return M
def dress(e,look,ink_=True,w=.012,inkc='#120a14'):
    """look: dict(regions=[...], rules={'bone@body':[...], ...}, light={...}). Missing = keep the painting."""
    s=e.scale[0]; L=look.get('light',{})
    for o in e.children_recursive:
        if o.type!='MESH' or 'Icosphere' in o.name: continue
        if look.get('regions') and '_fx' not in o.name: split(o,look['regions'])
        for si,sl in enumerate(o.material_slots):
            m=sl.material
            if m is None or m.get('t'): continue
            k=m.name.split('.')[0] if '@' not in m.name else m.name.rsplit('.',1)[0] if m.name[-4:-3]=='.' else m.name; k0=k.split(':')[0].split('@')[0]; key=k0+('@'+k.split('@')[1] if '@' in k else ''); p,bc,t=_base(m)
            if p is None: continue
            if k0=='fx': light(m,None,look.get('fx','#ffb057')); continue
            R=look['rules'].get(key,look['rules'].get(k0,[])); tex=None
            if t is not None:
                a=arr(t.image)
                if R:
                    M=faces_uv(o,si); r=a.shape[0]//M.shape[0]; M=np.repeat(np.repeat(M,r,0),r,1); M=M if M.shape==a.shape[:2] else None; y=convert(a,R,M); tex=bpy.data.images.new('hue_'+key,a.shape[1],a.shape[0]); tex.pixels.foreach_set(y.ravel()); tex.pack()
                else: tex=t.image
            else: c=np.array([[bc.default_value[:3]]],float); c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055); y=convert(np.concatenate([c,np.ones((1,1,1))],-1),R)[0,0,:3] if R else c[0,0]; tex=tuple(float(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in y)
            if k0.startswith('glow'): light(m,tex,'#ffffff'); continue
            sp=L.get('spec',{}).get(k0); light(m,tex,sh=L.get('sh',((.20,.15,.30),(.60,.52,.68))),spec=sp,rim=L.get('rim'),val=L.get('val',1),sat=L.get('sat',1))
        if ink_: ink(o,w/s,inkc)
def load(slug,H,Wm,look,w=.012,inkc='#120a14',act='idle',frame=12):
    """The monster in its pose, feet on the ground, at most H high and Wm wide."""
    if not SEEN: _nofilter(); SEEN.append(1)
    old=set(bpy.data.objects); oa=set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=_full(f'{ROOT}assets/monsters/{slug}/{slug}_web.glb')); new=[o for o in bpy.data.objects if o not in old]; na=[a for a in bpy.data.actions if a not in oa]
    for o in new:
        a=next((a for a in na if a.name.split('.')[0].endswith(act)),None) if o.animation_data else None
        if a:
            for t in o.animation_data.nla_tracks: t.mute=True
            o.animation_data.action=a
            try: o.animation_data.action_slot=a.slots[0]
            except Exception: pass
    bpy.context.scene.frame_set(frame); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); pts=[]
    for o in new:
        if o.type=='MESH' and 'Icosphere' not in o.name: ev=o.evaluated_get(dg); me=ev.to_mesh(); k=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',k); k=k.reshape(-1,3); M=np.array(ev.matrix_world); pts.append(k@M[:3,:3].T+M[:3,3]); ev.to_mesh_clear()
    P=np.concatenate(pts); lo,hi=np.percentile(P,.4,axis=0),np.percentile(P,99.6,axis=0); s=min(H/(hi[2]-lo[2]),Wm/(hi[0]-lo[0])); e=bpy.data.objects.new('M_'+slug,None); bpy.context.scene.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
        if 'Icosphere' in o.name: o.hide_render=True
    e.scale=(s,)*3; c=(lo+hi)/2; e.location=(-c[0]*s,-c[1]*s,-lo[2]*s); bpy.context.view_layer.update(); dress(e,look,True,w,inkc); return e
