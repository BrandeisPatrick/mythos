"""The far world of the cover: citadel in the sea, sky islands above, the towers of the city behind. -- out.png w h samples [save]"""
import sys,os; sys.path.insert(0,os.environ['SCENES']+'/p5'); from kit5 import *; import time,random
a=sys.argv[sys.argv.index('--')+1:]; out=a[0]; w,h,n=[int(x) for x in a[1:4]]; T0=time.time(); kv=dict(x.split('=',1) for x in a[4:] if '=' in x)
def log(*x): print('[%5.1f]'%(time.time()-T0),*x,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
def take(f,ok,M,skip=()):
    with bpy.data.libraries.load(P5+f) as (x,y): y.objects=[q for q in x.objects if ok(q)]
    obs=[o for o in y.objects if o and o.type in('MESH','EMPTY','CURVE')]; root=link(bpy.data.objects.new('root '+f,None)); k=0
    for o in obs:
        link(o); k+=1
    bpy.context.view_layer.update()
    for o in obs:
        if o.parent is None: m=o.matrix_world.copy(); o.parent=root; o.matrix_parent_inverse=Matrix.Identity(4); o.matrix_basis=m
    root.matrix_world=M; log(f,k); return obs
bad=('Twelve bonds','sg','folk','l5','up','bulb','l.','shop','lamp','st','body','back','roof','wallL','canal','ground','planter','boat','poles','laundry','rope','blade','Reflection','awning','house','crates','market','townfloor','bridge','poster','floor','sea','quay','br','far','p1','PERSON')
c=take('CURTAIN5.blend',lambda q: not q.startswith(bad),Matrix.Translation((0,0,0)))
far=[o for o in c if (o.matrix_world.translation-V((2,420,-1))).length>1]; log('citadel',len(c)-len(far),'others',sorted({o.name.split('.')[0] for o in far})[:40])
for o in far: bpy.data.objects.remove(o)
isl=take('ISLER.blend',lambda q: not q.startswith(('folk','sg','l5','who','sun','p')) ,Matrix.Translation([float(q) for q in kv.get('isl','330,760,120').split(',')])@Matrix.Rotation(radians(205),4,'Z')@Matrix.Scale(1.15,4))
isl2=take('ISLER.blend',lambda q: not q.startswith(('folk','sg','l5','who','sun','p')) ,Matrix.Translation([float(q) for q in kv.get('isl2','-330,1150,170').split(',')])@Matrix.Rotation(radians(60),4,'Z')@Matrix.Scale(1.0,4))
tw=take('CITYF.blend',lambda q: q.startswith(('Hi','blade','cap','core','podium')),Matrix.Translation((-560,980,-2))@Matrix.Rotation(radians(24),4,'Z')@Matrix.Scale(1.25,4)) if 'city' in a else []
# the sea
me=bpy.data.meshes.new('sea'); me.from_pydata([(-5000,-900,0),(5000,-900,0),(5000,7000,0),(-5000,7000,0)],[],[(0,1,2,3)]); m=bpy.data.materials.new('sea'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=srgb('#6fb7cf'); b.inputs['Roughness'].default_value=.16
nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.09; nz.inputs['Detail'].default_value=5; bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.30; bp.inputs['Distance'].default_value=1.2; tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,2.6,1); t.links.new(tc.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],nz.inputs[0]); t.links.new(nz.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal']); me.materials.append(m); link(bpy.data.objects.new('sea',me))
sky('#5aa9dc','#fff3df','#c4dcf2',.85,mid=(.30,'#cfe9f2'))
L=lamp((-360,-120,330),3.7,'#ffe9cf',1.2,'SUN',at=(40,420,60))
setup(w,h,n,bloom=.22,thr=1.2,sat=1.02,vig=0,gain=(1.03,1.02,1.0)); S.eevee.volumetric_end=1
cm=bpy.data.cameras.new('c'); co=link(bpy.data.objects.new('c',cm)); S.camera=co; cm.lens=float(next((x[5:] for x in a if x.startswith('lens=')),30)); cm.clip_end=9000; cm.clip_start=.5
e=V([float(q) for q in next((x[4:] for x in a if x.startswith('eye=')),'-150,-250,22').split(',')]); t_=V([float(q) for q in next((x[3:] for x in a if x.startswith('at=')),'-70,420,118').split(',')]); co.location=e; co.rotation_euler=(t_-e).to_track_quat('-Z','Y').to_euler()
# haze by distance, mixed in afterwards
S.view_layers[0].use_pass_mist=True; S.world.mist_settings.start=420; S.world.mist_settings.depth=1100; S.world.mist_settings.falloff='LINEAR'
g=S.compositing_node_group; rl=[q for q in g.nodes if q.type=='R_LAYERS'][0]; mx=g.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; ml=g.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=.66; g.links.new(rl.outputs['Mist'],ml.inputs[0]); g.links.new(ml.outputs[0],mx.inputs[0]); mx.inputs[7].default_value=srgb('#e6f1f4')
for l in list(g.links):
    if l.from_node==rl and l.from_socket.name=='Image': to=l.to_socket; g.links.remove(l); g.links.new(rl.outputs['Image'],mx.inputs[6]); g.links.new(mx.outputs[2],to)
if 'mask' in a: S.render.film_transparent=True; S.compositing_node_group=None; S.render.image_settings.color_mode='RGBA'
if 'save' in a: bpy.ops.wm.save_as_mainfile(filepath=os.environ['SCENES']+'/cv/WORLD.blend')
log('render'); shoot(out); log('done')
