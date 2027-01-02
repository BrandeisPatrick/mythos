"""What a ride between two lands is made of: a stretch of tunnel, a train, a gondola.  blender -b -P rides.py -- ways/KIT.blend out_dir"""
import bpy,sys; from mathutils import Matrix
A=sys.argv[sys.argv.index('--')+1:]
def scene(name,parts):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(A[0],link=False) as (a,b): b.collections=[c for c in a.collections if c in {p[0] for p in parts}|{p[0]+'_far' for p in parts}]
    K={c.name:c for c in bpy.data.collections}
    for o in bpy.data.objects: o.hide_render=False; o.hide_viewport=False
    for p,x,y,z in parts: o=bpy.data.objects.new(p,None); o.instance_type='COLLECTION'; o.instance_collection=K[p]; o.matrix_world=Matrix.Translation((x,y,z)); bpy.context.scene.collection.objects.link(o)
    bpy.ops.wm.save_as_mainfile(filepath=A[1]+'/'+name+'.blend')
scene('T',[('sub_tunnel',0,y,-.024) for y in range(-60,181,12)])
scene('C',[('sub_car',0,0,-.764),('sub_car',0,14,-.764),('sub_car',0,-14,-.764)])
scene('G',[('lift_gondola',0,0,0)])
