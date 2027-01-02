"""The four heroes in one light, cut out. -- out.png w h samples "K:x,y,z,turn,scale;..." eye=x,y,z at=x,y,z lens= roll="""
import sys,os; sys.path[:0]=[os.environ['SCENES']+'/p5']; from kit5 import *; from mathutils import Quaternion; import importlib.util,time
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; w,h,n=[int(x) for x in a[1:4]]; kv=dict(x.split('=',1) for x in a[5:] if '=' in x); CX=os.environ['SCENES']+'/cx/'
SRC=dict(D=('hero4D/ruler4.blend','hero4D'),F=('hero4F/racer5.blend','hero4F'),X=('../cv/CROW4.blend',None),R=('hero4R/sac4.blend','hero4D'))
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def skin(d): s=importlib.util.spec_from_file_location('skin_'+d,CX+d+'/skin5.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
for part in a[4].split(';'):
    K,v=part.split(':'); x,y,z,r,sc=[float(q) for q in v.split(',')]
    with bpy.data.libraries.load(CX+SRC[K][0]) as (p,q): q.objects=list(p.objects)
    T=[o for o in q.objects if o]; [link(o) for o in T]; SRC[K][1] and skin(SRC[K][1]).paintfigure([o for o in T if o.type=='MESH'],K); bpy.context.view_layer.update()
    root=link(bpy.data.objects.new('root '+K,None))
    for o in T:
        if o.parent is None: m=o.matrix_world.copy(); o.parent=root; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_basis=m
    root.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(radians(r),4,'Z')@Matrix.Scale(sc,4)
def sun(d,e,c,g=2,sh=True): L=bpy.data.lights.new('s','SUN'); L.use_shadow=sh; L.energy=e; L.angle=radians(g); L.color=srgb(c)[:3]; o=link(bpy.data.objects.new('s',L)); o.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler()
sun((.55,.66,-.55),3.2,'#fff6e8'); sun((-.65,.45,-.45),.35,'#eaf3ff',sh=False)
c=bpy.data.cameras.new('c'); o=link(bpy.data.objects.new('c',c)); f=lambda k,d: V([float(q) for q in kv.get(k,d).split(',')]); e,t=f('eye','-.2,-4.2,1.15'),f('at','.2,0,1.05'); o.location=e; o.rotation_euler=((t-e).to_track_quat('-Z','Y')@Quaternion((0,0,1),radians(float(kv.get('roll',0))))).to_euler(); c.lens=float(kv.get('lens',40)); c.clip_start=.02; c.shift_x=float(kv.get('shift',0)); c.shift_y=float(kv.get('up',0)); S.camera=o
r=S.render; r.engine='BLENDER_EEVEE'; r.resolution_x,r.resolution_y,r.resolution_percentage=w,h,100; r.film_transparent=True; S.eevee.taa_render_samples=n; S.view_settings.view_transform='Standard'; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; t0=time.time(); shoot(out); print('SHOT',round(time.time()-t0,1))
