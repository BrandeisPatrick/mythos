"""What a ride between two lands is made of: tunnels for the train and the bike, a train, a gondola.
   blender -b -P rides.py -- p5_dir ways/KIT.blend ways/RIDE.blend out_dir T|V|C|G
T and V hold every piece once; the game lays them one after the other for as long as a ride takes."""
import bpy,sys,os; from mathutils import Matrix
A=sys.argv[sys.argv.index('--')+1:]; HERE=os.path.dirname(os.path.abspath(__file__)); N=A[4]
row=lambda step,l: [(n,step*i,0,0) for i,n in enumerate(l.split())]
PARTS=dict(T=row(30,'sub_tunnel su_pass su_sea su_cave su_cross su_old'),V=row(40,'rt_plain rt_sea rt_hall rt_gallery rt_works rt_crest_D rt_crest_F rt_crest_X rt_crest_R rt_mouth'),C=[('sub_car',0,y,-.764) for y in(0,14,-14)],G=[('lift_gondola',0,0,0)])[N]
bpy.ops.wm.read_factory_settings(use_empty=True); sys.path[:0]=[HERE,A[0]]; from kit5 import *
for f in A[1:3]:
    with bpy.data.libraries.load(f,link=False) as (a,b): b.collections=[c for c in a.collections if c in {p[0] for p in PARTS}|{p[0]+'_far' for p in PARTS}]
for o in bpy.data.objects: o.hide_render=False; o.hide_viewport=False
W=open(HERE+'/ways.py').read(); exec(W[W.index('HEX=dict('):W.index('mt=lambda')])      # the surfaces of the roads
P_.update(way_dark=('f_deck',4,'#4b545e',dict(dirt=.12,rough=.5)),stone_warm=('block',3.2,'#e0c698',dict(dirt=.3)),stone_warm2=('f_wall',1.6,'#c0a276',dict(dirt=.3)),cloth_violet=('cloth',2,'#6c4fa0',dict(dirt=.05)),stone_white=('marble',3,'#f2f2ec',dict(dirt=.08)),timber=('plank',1.8,'#7a5f4a',dict(dirt=.3)),concrete_old=('plaster',5,'#918f9e',dict(dirt=.4)),way_rust=('tech',2,'#6a5a5e',dict(dirt=.4)),way_red=('panel',2,'#d8574f',dict()))
dress()
for m in bpy.data.materials:
    if m.name.startswith('water_blue'): lit_(m,'#4fa4d8',.75)
    if m.name.startswith('glow_gold'): lit_(m,'#ffd27a',2.2)
for p,x,y,z in PARTS: o=bpy.data.objects.new(p,None); o.instance_type='COLLECTION'; o.instance_collection=bpy.data.collections[p]; o.matrix_world=Matrix.Translation((x,y,z)); bpy.context.scene.collection.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=A[3]+'/'+N+'.blend')
