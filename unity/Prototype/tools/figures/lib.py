"""Concept figures: posed CC0 body, simulated cloth, cel light with ink. Blender 5."""
import bpy,bmesh,math,os,sys
import numpy as np
from mathutils import Vector as V,Matrix,Quaternion
from math import sin,cos,pi,radians
HERE=os.path.dirname(os.path.abspath(__file__))
B=np.load(HERE+'/base.npz') if os.path.exists(HERE+'/base.npz') else {} # the posed body: only people need it, monsters do not
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
MATS={}
def cel(name,lit,mid=None,dark=None,spec=None,rim=None,cut=(.06,.42),grad=None,coord='Generated',split=None):
    """Three flat steps of light. grad: [(pos,hex)...] along z replaces lit. split: (lit,mid,dark) for x<0."""
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    out=n.new('ShaderNodeOutputMaterial'); em=n.new('ShaderNodeEmission'); l.new(em.outputs[0],out.inputs[0])
    df=n.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(1,1,1,1); s=n.new('ShaderNodeShaderToRGB'); l.new(df.outputs[0],s.inputs[0])
    bw=n.new('ShaderNodeRGBToBW'); l.new(s.outputs[0],bw.inputs[0])
    def steps(a,b,c):
        r=n.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; e=r.color_ramp.elements
        e[0].position=0; e[0].color=srgb(c); e[1].position=cut[0]; e[1].color=srgb(b); x=e.new(cut[1]); x.color=srgb(a); l.new(bw.outputs[0],r.inputs[0]); return r.outputs[0]
    col=steps(lit,mid or lit,dark or mid or lit)
    if grad:
        g=n.new('ShaderNodeValToRGB'); e=g.color_ramp.elements
        while len(e)>1: e.remove(e[-1])
        e[0].position,e[0].color=grad[0][0],srgb(grad[0][1])
        for p,h in grad[1:]: x=e.new(p); x.color=srgb(h)
        geo=n.new('ShaderNodeNewGeometry') ; sep=n.new('ShaderNodeSeparateXYZ'); mp=n.new('ShaderNodeMapRange')
        l.new(geo.outputs['Position'],sep.inputs[0]); l.new(sep.outputs[grad_axis(coord)],mp.inputs[0]); a,b=coord[1]; mp.inputs[1].default_value=a; mp.inputs[2].default_value=b
        l.new(mp.outputs[0],g.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
        l.new(g.outputs[0],mx.inputs[6]); l.new(col,mx.inputs[7]); col=mx.outputs[2]
    if split:
        c2=steps(*split); geo=n.new('ShaderNodeTexCoord'); sep=n.new('ShaderNodeSeparateXYZ'); l.new(geo.outputs['Object'],sep.inputs[0])
        lt=n.new('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=0; l.new(sep.outputs[0],lt.inputs[0])
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(lt.outputs[0],mx.inputs[0]); l.new(col,mx.inputs[6]); l.new(c2,mx.inputs[7]); col=mx.outputs[2]
    if spec:
        gl=n.new('ShaderNodeBsdfAnisotropic') if 0 else n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.32; s2=n.new('ShaderNodeShaderToRGB'); l.new(gl.outputs[0],s2.inputs[0]); b2=n.new('ShaderNodeRGBToBW'); l.new(s2.outputs[0],b2.inputs[0])
        gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.55; l.new(b2.outputs[0],gt.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(gt.outputs[0],mx.inputs[0]); l.new(col,mx.inputs[6]); mx.inputs[7].default_value=srgb(spec); col=mx.outputs[2]
    if rim:
        fr=n.new('ShaderNodeLayerWeight'); fr.inputs[0].default_value=.35; geo=n.new('ShaderNodeNewGeometry'); dp=n.new('ShaderNodeVectorMath'); dp.operation='DOT_PRODUCT'; dp.inputs[1].default_value=V(rim[1]).normalized(); l.new(geo.outputs['Normal'],dp.inputs[0])
        mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(fr.outputs['Facing'],mu.inputs[0]); l.new(dp.outputs['Value'],mu.inputs[1]); gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=rim[2] if len(rim)>2 else .38; l.new(mu.outputs[0],gt.inputs[0])
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(gt.outputs[0],mx.inputs[0]); l.new(col,mx.inputs[6]); mx.inputs[7].default_value=srgb(rim[0]); col=mx.outputs[2]
    l.new(col,em.inputs[0]); MATS[name]=m; m['lit']=lit; return m
def grad_axis(c): return c[0]
def glow(name,h,k=1.0,alpha=None):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); out=n.new('ShaderNodeOutputMaterial'); em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=srgb(h); em.inputs[1].default_value=k
    if alpha is not None:
        t=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); mx.inputs[0].default_value=alpha; l.new(t.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0]); m.surface_render_method='BLENDED'
    else: l.new(em.outputs[0],out.inputs[0])
    MATS[name]=m; return m
def inkmat(h='#0a0710'):
    if 'ink'+h in MATS: return MATS['ink'+h]
    m=glow('ink'+h,h); m.use_backface_culling=True; m.use_backface_culling_shadow=True; return m
def ink(o,w=.004,h='#0a0710'):
    """Dark line round the form: an inverted hull."""
    o.data.materials.append(inkmat(h)); md=o.modifiers.new('ink','SOLIDIFY'); md.thickness=-w; md.offset=-1; md.use_flip_normals=True; md.use_rim=False; md.material_offset=len(o.data.materials)-1; md.use_quality_normals=True
    o.visible_shadow=True; return o
def mesh(name,v,f,mat=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(int(i) for i in q) for q in f]); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if smooth: me.shade_smooth()
    return o
def grid(name,P,mat=None,closed=False,thick=0,smooth=True):
    """P: rows x cols x 3"""
    P=np.asarray(P,float); r,c=P.shape[:2]; f=[]
    for i in range(r-1):
        for j in range(c if closed else c-1): k=(j+1)%c; f.append((i*c+j,i*c+k,(i+1)*c+k,(i+1)*c+j))
    o=mesh(name,P.reshape(-1,3),f,mat,smooth)
    if thick: m=o.modifiers.new('t','SOLIDIFY'); m.thickness=thick; m.offset=0
    return o
def ring(name,R,w,t,a0=0,a1=360,n=160,mat=None,bev=.15):
    """Flat ring band in the xz plane: radius R, width w, depth t, bevelled profile."""
    b=min(w,t)*bev; prof=[(-w/2+b,-t/2),(w/2-b,-t/2),(w/2,-t/2+b),(w/2,t/2-b),(w/2-b,t/2),(-w/2+b,t/2),(-w/2,t/2-b),(-w/2,-t/2+b)]
    full=abs(a1-a0)>=359.9; k=max(3,int(n*abs(a1-a0)/360)); A=np.radians(np.linspace(a0,a1,k,endpoint=not full))
    P=np.array([[((R+p)*cos(a),q,(R+p)*sin(a)) for p,q in prof] for a in A]); m=len(prof); f=[]
    for i in range(k if full else k-1):
        for j in range(m): i2=(i+1)%k; j2=(j+1)%m; f.append((i*m+j,i2*m+j,i2*m+j2,i*m+j2))
    if not full: f+= [tuple(range(m))[::-1],tuple((k-1)*m+j for j in range(m))]
    o=mesh(name,P.reshape(-1,3),f,mat,False); o.data.shade_smooth() ; 
    try: o.data.set_sharp_from_angle(angle=radians(35))
    except Exception: pass
    return o
def tube(name,pts,rad,mat=None,res=8,flat=1.0,smooth=True):
    """Tapered curve: pts list, rad a number or list."""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.resolution_u=10; cu.bevel_depth=1; cu.bevel_resolution=3; cu.use_fill_caps=True; s=cu.splines.new('NURBS' if len(pts)>3 else 'POLY'); s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=rad[i] if hasattr(rad,'__len__') else rad
    s.use_endpoint_u=True; s.order_u=4; o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); q=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(q)
    if mat: me.materials.clear(); me.materials.append(mat)
    me.shade_smooth(); return q
def ribbon(name,pts,w,mat=None,up=(0,0,1),thick=.004,sub=8,twist=None):
    """A strip of cloth along a smooth path; w number or list; twist degrees a point."""
    P=np.array(pts,float); n=len(P); t=np.linspace(0,n-1,(n-1)*sub+1); Q=[]
    def cr(i,u):
        a,b,c,d=[P[max(0,min(n-1,j))] for j in (i-1,i,i+1,i+2)]; return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3)
    for x in t: i=min(int(x),n-2); Q.append(cr(i,x-i))
    Q=np.array(Q); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; W=np.interp(t,range(n),w) if hasattr(w,'__len__') else np.full(len(t),w); tw=np.radians(np.interp(t,range(n),twist)) if twist else np.zeros(len(t))
    S=np.cross(T,np.array(up,float)); S/=np.linalg.norm(S,axis=1)[:,None]+1e-9; N=np.cross(S,T); D=S*np.cos(tw)[:,None]+N*np.sin(tw)[:,None]
    G=np.stack([Q+D*W[:,None]*u for u in (-1,-.5,0,.5,1)],1); return grid(name,G,mat,thick=thick)
# ------------------------------------------------------------ body
J={'f':dict(hips=(0,0,.93),spine=(0,.01,1.05),chest=(0,.01,1.17),neck=(0,.012,1.375),head=(0,-.005,1.44),top=(0,-.01,1.64),clav=(.02,0,1.335),arm=(.145,.005,1.315),fore=(.246,.012,1.062),hand=(.342,-.035,.862),tip=(.40,-.075,.735),thigh=(.085,0,.875),shin=(.10,-.012,.46),foot=(.135,.035,.075),toe=(.155,-.105,.015)),
   'm':dict(hips=(0,0,.94),spine=(0,.0,1.06),chest=(0,.0,1.2),neck=(0,.012,1.405),head=(0,-.005,1.475),top=(0,-.01,1.684),clav=(.02,0,1.36),arm=(.175,.005,1.34),fore=(.285,.018,1.082),hand=(.37,-.065,.875),tip=(.428,-.115,.745),thigh=(.095,0,.875),shin=(.135,-.012,.455),foot=(.205,.03,.072),toe=(.24,-.095,.012))}
PAR=dict(spine='hips',chest='spine',neck='chest',head='neck',clav='chest',arm='clav',fore='arm',hand='fore',thigh='hips',shin='thigh',foot='shin')
NEXT=dict(hips='spine',spine='chest',chest='neck',neck='head',head='top',clav='arm',arm='fore',fore='hand',hand='tip',thigh='shin',shin='foot',foot='toe')
def stretch(p,legs=1.14,head=.94):
    """Fashion figure: longer legs, slightly smaller head."""
    p=np.array(p,float); z=p[...,2].copy(); p[...,2]=np.where(z<.88,z*legs,z+.88*(legs-1)); 
    return p
class Body:
    def __init__(s,kind='f',legs=1.14,slim=1.0,mats=None):
        s.kind=kind; v=stretch(B[kind],legs).copy(); v[:,0]*=slim
        q=[tuple(int(i) for i in a if i>=0) for a in B['quads']]; s.sets=B['sets']
        s.o=mesh('body',v,q); s.v=v; s.q=q
        s.j={k:stretch(np.array(p),legs)*np.array([slim,1,1]) for k,p in J[kind].items()}
        a=bpy.data.armatures.new('rig'); s.rig=bpy.data.objects.new('rig',a); bpy.context.scene.collection.objects.link(s.rig); bpy.context.view_layer.objects.active=s.rig; bpy.ops.object.mode_set(mode='EDIT')
        for k in NEXT:
            for sd in (('',) if k in('hips','spine','chest','neck','head') else ('.L','.R')):
                f=np.array([-1 if sd=='.R' else 1,1,1]); b=a.edit_bones.new(k+sd); b.head=s.j[k]*f; b.tail=s.j[NEXT[k]]*f
                if k in PAR: p=PAR[k]; b.parent=a.edit_bones.get(p+sd) or a.edit_bones.get(p)
        bpy.ops.object.mode_set(mode='OBJECT'); s.o.select_set(True); s.rig.select_set(True); bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    def pose(s,rots,move=(0,0,0),f0=1,f1=30):
        """rots: bone -> list of (axis, degrees) in world axes of the rest pose. x her left, -y front, z up."""
        ax=dict(x=(1,0,0),y=(0,1,0),z=(0,0,1))
        for pb in s.rig.pose.bones: pb.rotation_mode='QUATERNION'; pb.keyframe_insert('rotation_quaternion',frame=f0)
        h=s.rig.pose.bones['hips']; h.keyframe_insert('location',frame=f0)
        for k,l in rots.items():
            pb=s.rig.pose.bones[k]; q=Quaternion()
            for a,d in l: q=Quaternion(ax[a] if a!='t' else (pb.bone.tail_local-pb.bone.head_local).normalized(),radians(d))@q
            R=pb.bone.matrix_local.to_quaternion(); pb.rotation_quaternion=R.inverted()@q@R
        h.location=h.bone.matrix_local.to_quaternion().inverted()@V(move)
        for pb in s.rig.pose.bones: pb.keyframe_insert('rotation_quaternion',frame=f1)
        h.keyframe_insert('location',frame=f1)
    def shell(s,name,field,off=.008,mat=None,smooth=0,sub=0):
        """A copy of part of the body surface, lifted off; field(x,y,z) in rest metres, positive inside. Follows the rig."""
        fv=np.array([field(*p) for p in s.v])>0; keep=[q for q in s.q if all(fv[i] for i in q)]; ids=sorted({i for q in keep for i in q}); mp={i:n for n,i in enumerate(ids)}
        o=mesh(name,s.v[ids],[tuple(mp[i] for i in q) for q in keep],mat)
        bm=bmesh.new(); bm.from_mesh(o.data)
        for _ in range(smooth): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        bm.normal_update()
        for v in bm.verts: d=off(*v.co) if callable(off) else off; v.co+=v.normal*d
        bm.to_mesh(o.data); bm.free()
        for g in s.o.vertex_groups: o.vertex_groups.new(name=g.name)
        for i,n in mp.items():
            for g in s.o.data.vertices[i].groups: o.vertex_groups[g.group].add([n],g.weight,'REPLACE')
        o.parent=s.rig; m=o.modifiers.new('rig','ARMATURE'); m.object=s.rig
        if sub: q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=sub
        return o
    def attach(s,o,bone):
        """Rigid: hand over an object modelled in the rest pose to one bone."""
        g=o.vertex_groups.new(name=bone); g.add(range(len(o.data.vertices)),1,'REPLACE'); o.parent=s.rig; m=o.modifiers.new('rig','ARMATURE'); m.object=s.rig; return o
    def collide(s,t=.006):
        m=s.o.modifiers.new('hit','COLLISION'); s.o.collision.thickness_outer=t; s.o.collision.cloth_friction=8; return s
def cloth(o,pin,body=None,frames=90,quality=8,mass=.25,stiff=12,bend=.6,wind=None,damp=4,self_=False,shrink=0,press=0):
    """pin: field(i,co)->weight 0..1. If body is set, pinned points ride on the nearest body weights."""
    if body:
        kd=__import__('mathutils').kdtree.KDTree(len(body.v)); [kd.insert(p,i) for i,p in enumerate(body.v)]; kd.balance()
        for g in body.o.vertex_groups: o.vertex_groups.new(name=g.name)
        for v in o.data.vertices:
            w={}
            for co,i,d in kd.find_n(v.co,4):
                for g in body.o.data.vertices[i].groups: w[g.group]=w.get(g.group,0)+g.weight/(d+.01)
            t=sum(w.values()) or 1
            for g,x in w.items(): o.vertex_groups[g].add([v.index],x/t,'REPLACE')
        o.parent=body.rig; m=o.modifiers.new('rig','ARMATURE'); m.object=body.rig
    g=o.vertex_groups.new(name='pin')
    for v in o.data.vertices:
        w=pin(v.index,v.co)
        if w>0: g.add([v.index],w,'REPLACE')
    m=o.modifiers.new('cloth','CLOTH'); c=m.settings; c.quality=quality; c.mass=mass; c.tension_stiffness=c.compression_stiffness=stiff; c.shear_stiffness=stiff*.5; c.bending_stiffness=bend; c.air_damping=1; c.tension_damping=c.compression_damping=c.shear_damping=damp; c.vertex_group_mass='pin'; c.pin_stiffness=1
    if shrink: c.shrink_min=shrink
    k=m.collision_settings; k.use_collision=True; k.distance_min=.006; k.collision_quality=3; k.use_self_collision=self_; k.self_distance_min=.004; m.point_cache.frame_start=1; m.point_cache.frame_end=frames
    return o
def wind(direction,strength,turb=0):
    bpy.ops.object.effector_add(type='WIND',location=(0,0,0)); e=bpy.context.object; e.rotation_euler=V(direction).to_track_quat('Z','Y').to_euler(); e.field.strength=strength; e.field.flow=.3; e.field.noise=turb; return e
def run(frames=90):
    sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=frames
    for f in range(1,frames+1): sc.frame_set(f)
def freeze(keep_rig=False):
    """Bake every mesh at the current frame to plain geometry."""
    dg=bpy.context.evaluated_depsgraph_get(); new=[]
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
        if o.get('nofreeze'): continue
        e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg); new.append((o,me,o.matrix_world.copy()))
    for o,me,mw in new:
        o.modifiers.clear(); o.parent=None; o.data=me; o.matrix_world=mw; o.vertex_groups.clear()
    for o in [o for o in bpy.context.scene.objects if o.type in('ARMATURE','EMPTY')]: bpy.data.objects.remove(o)
def polish(o,thick=0,sub=1,w=.004,inkc='#0a0710',sm=0):
    if sm: m=o.modifiers.new('sm','SMOOTH'); m.factor=.5; m.iterations=sm
    if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub
    if thick: m=o.modifiers.new('t','SOLIDIFY'); m.thickness=thick; m.offset=0; m.material_offset=1 if len(o.data.materials)>1 else 0; m.use_rim=True
    if w: ink(o,w,inkc)
    return o
def sun(d,e=3.2,a=1.5,c='#ffffff'):
    L=bpy.data.lights.new('sun','SUN'); L.energy=e; L.angle=radians(a); L.color=srgb(c)[:3]; o=bpy.data.objects.new('sun',L); bpy.context.scene.collection.objects.link(o); o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler(); return o
def camera(loc,at,lens=50,ortho=None,roll=0):
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); bpy.context.scene.collection.objects.link(o); o.location=loc; q=(V(at)-V(loc)).to_track_quat('-Z','Y'); o.rotation_euler=(q@Quaternion((0,0,1),radians(roll))).to_euler(); c.lens=lens; c.clip_end=2000
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    bpy.context.scene.camera=o; return o
TINT=[None,0]
def render(path,w=900,h=1200,bg=None,samples=32,trans=False):
    if TINT[0]: import tint; tint.apply(*TINT)
    sc=bpy.context.scene; r=sc.render; r.engine='BLENDER_EEVEE'; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.film_transparent=trans; sc.eevee.taa_render_samples=samples; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
    try: sc.eevee.use_shadows=True
    except Exception: pass
    if not sc.world: sc.world=bpy.data.worlds.new('w')
    sc.world.use_nodes=True; n=sc.world.node_tree.nodes; l=sc.world.node_tree.links; n.clear(); bk=n.new('ShaderNodeBackground'); bk.inputs[1].default_value=0; c=n.new('ShaderNodeBackground'); c.inputs[0].default_value=srgb(bg if isinstance(bg,str) else '#000000')
    if bg and not isinstance(bg,str):
        tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); rp=n.new('ShaderNodeValToRGB'); l.new(tc.outputs['Window'],sp.inputs[0]); l.new(sp.outputs[1],rp.inputs[0]); l.new(rp.outputs[0],c.inputs[0]); e=rp.color_ramp.elements; e.remove(e[-1]); e[0].position,e[0].color=bg[0][0],srgb(bg[0][1])
        for p,q in bg[1:]: x=e.new(p); x.color=srgb(q)
    lp=n.new('ShaderNodeLightPath'); mx=n.new('ShaderNodeMixShader'); out=n.new('ShaderNodeOutputWorld'); l.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); l.new(bk.outputs[0],mx.inputs[1]); l.new(c.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],out.inputs[0])
    r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA' if trans else 'RGB'; r.filepath=path; bpy.ops.render.render(write_still=True)
