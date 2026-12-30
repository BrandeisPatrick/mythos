"""Look across the playable island from the practice room.
Run blender/island.py once first. Opening that file for reading leaves the map and its save data untouched.
"""
import math
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'blender'))
from illustrations.sets import *
from illustrations.shot import sunlight
from art import camera
from mathutils.noise import fractal

args=sys.argv[sys.argv.index('--')+1:]
size,samples=map(int,args[:2])
bpy.ops.wm.open_mainfile(filepath=str(root/'build/LastShore.blend'))
scene=bpy.context.scene
scene.name='Above the Last Shore'
for ob in list(scene.objects):
    if ob.type in ('LIGHT','CAMERA'):bpy.data.objects.remove(ob,do_unlink=True)
bpy.context.preferences.filepaths.save_version=0
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.seed=76
scene.cycles.samples=samples
scene.cycles.max_bounces=3
scene.cycles.diffuse_bounces=1
scene.cycles.use_denoising=True
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.069
scene.render.threads_mode='FIXED'
scene.render.threads=2
scene.render.resolution_x=size
scene.render.resolution_y=round(size/2.24)
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Very High Contrast'
folder=root/'build/Lobby'
folder.mkdir(parents=True,exist_ok=True)
scene.render.filepath=str(folder/'Horizon.png')
scene.world=bpy.data.worlds.new('Cold light')
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=rgb('#b5d9ff')
bg.inputs['Strength'].default_value=.81
lamp('SUN',(-.78,-.34,.75),'#ffebbc',4.3,to=(0,0,0),size=.64)
lamp('SUN',(.57,1,.17),'#78c6ff',1.64,to=(0,0,0),size=.7)
rng=Random(55)
eye=(-7,-88,18.9)
cam=camera(eye,(.5,0,12.28),31)
cam.data.sensor_fit='HORIZONTAL'
cam.data.clip_end=720
# Extend the native inlet into an open sea. Skim light across its ripples.
sea=bpy.data.objects['14 | Water']
sea.scale=(4,4,1)
water=patina('Current','#13668b','#55cdd4',.37,.28,.26,(1,2.7,2),.44)
sea.data.materials[0]=water
sea.visible_shadow=False
# Perspectival fade on the island, strongest on the far side of the channel.
for m in [bpy.data.materials['The Last Shore'],water]:
    nt,N,L=nodes(m)
    out=next(p for p in nt.nodes if p.type=='OUTPUT_MATERIAL')
    veil=N('ShaderNodeMapRange')
    veil.inputs[1].default_value=53
    veil.inputs[2].default_value=248
    veil.inputs[3].default_value=.071
    veil.inputs[4].default_value=.89
    L(N('ShaderNodeCameraData').outputs['View Distance'],veil.inputs[0])
    tint=N('ShaderNodeEmission')
    tint.inputs['Color'].default_value=rgb('#81c2de')
    tint.inputs['Strength'].default_value=1.3
    comb=N('ShaderNodeMixShader')
    L(veil.outputs[0],comb.inputs[0])
    L(out.inputs[0].links[0].from_socket,comb.inputs[1])
    L(tint.outputs[0],comb.inputs[2])
    L(comb.outputs[0],out.inputs[0])
sky=gradient('Morning','#c3deff','#104d9b',1.11,(.242,'#60c1fd'))
back=block((0,285,38),(764,.2,183),sky,title='Over the southern sea')
back.visible_shadow=False

# Receding headlands. Each has its own edge towards the rising sun.
for j,(y,height,col,lit) in enumerate([(210,31,'#94bddd','#d1ddf1'),(177,22,'#72a2ce','#99c3d2'),
                                       (129,13,'#5d8fbc','#83bbcb'),(98,8,'#4d7fb3','#6ca1b2')]):
    base=shine(col,1.32)
    edge=shine(lit,1.52)
    # Backlit continuous ridges allow open sky behind the portraits.
    edge_line=[]
    alt=[]
    snow=shine('#e2eff4',1.39)
    for k in range(337):
        x=-216+k*1.38
        z=fractal(V((x*.037,39+j,7)),.87,2.1,5)
        bias=.33+.61*abs(sin(x*.036+j*.51))
        rise=max(.03,bias*(.72+.32*z))*height
        if j==0 and abs(x+31)<19:rise+=17*(1-abs(x+31)/19)
        edge_line.append(V((x,y,rise)))
        alt.append(V((x+.43*rise,y-.51*rise,-2)))
    for k in range(336):
        a,b=edge_line[k:k+2]
        low,high=alt[k:k+2]
        f=mesh([a,b,high,low],[(0,1,2,3)],edge if b.z-a.z>1.57 and a.z>height*.82 else base,False,'Reserves')
        f.visible_shadow=False
        if a.z>height*.81:
            g=mesh([a,b,b.lerp(high,.11),a.lerp(low,.069+(k%5)*.044)],[(0,1,2,3)],snow,False,'Snow')
            g.location.y=-.07
            g.visible_shadow=False

# Sculpt the windward faces of the cloud banks, with a soft blue underside.
def cloud(x,y,z,w,h,seed,base,light):
    pts=[]
    faces=[]
    for j in range(14):
        b=pi*(j+.016)/13.032-pi/2
        for i in range(28):
            a=i*2*pi/28
            p=V((cos(a)*cos(b),sin(a)*cos(b),sin(b)))
            d=fractal(p*1.9+V((0,0,seed)),.72,2,4)
            p*=1+.165*d
            q=V((x+w*p.x,y+w*p.y*.65,z+h*p.z*(.7 if p.z<0 else 1)))
            pts.append(q)
            k=len(pts)-1
            if j:
                n=k+1 if i!=27 else k-27
                faces.append((k-28,n-28,n,k))
    ob=mesh(pts,faces,base,True,'Cumulus')
    ob.visible_shadow=False
    ob.data.materials.append(light)
    for f in ob.data.polygons:
        if f.normal.dot(V((-.71,-.17,.68)))>.83:f.material_index=1
pale=solid('#d7e4ff',.98,glow='#9ac9ff',power=.53)
lit=solid('#fffaf3',.97,glow='#feeed4',power=.4)
for row in range(11):
    x=rng.uniform(-138,158)
    y=rng.uniform(102,181)
    z=rng.uniform(14.3,28)
    width=rng.uniform(15,52)
    rise=rng.uniform(5,23)
    for segment in range(18):
        q=rng.uniform(-1,1)
        a=width*(1-abs(q))**.53*rng.uniform(.14,.56)+.72
        b=rise*(1-abs(q))**.68*rng.uniform(.23,.85)+.94
        cloud(x+width*q,y+rng.uniform(-11,11),z+.32*b,a,b,rng.random()*7,pale,lit)
# Whitecaps glancing across the sea at an angle to the shoreline.
foam=shine('#abe8ff',1.42)
for _ in range(480):
    x=rng.uniform(-87,84)
    y=rng.uniform(-51,60)
    width=rng.uniform(.22,2.66)
    if x*x+y*y>39*39:
        p=V((x,y,.058))
        mesh([p,p+V((width,-.084,0)),p+V((width*.38,.24,0))],[(0,1,2)],foam,False,'Whitecap')
# A small flock identifies the open stretch of water as a place to cross.
feather=solid('#396289',.67)
for i in range(13):
    at=V((rng.uniform(-29,-13),rng.uniform(-13,37),rng.uniform(13,17)))
    for k in (-1,1):
        wing=V((rng.uniform(.32,.67)*k,.035,rng.uniform(.07,.28)))
        mesh([at,at+wing*.51+V((0,0,.125)),at+wing,at+wing*.5+V((-.01,-.039,.048))],
             [(0,1,3),(1,2,3)],feather,False,'Swallow')
sunlight(.18,2.15)
if 'save' in args:bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Horizon.blend'),compress=True)
bpy.ops.render.render(write_still=True)
print('RESULT Horizon',size,scene.render.resolution_y,flush=True)
