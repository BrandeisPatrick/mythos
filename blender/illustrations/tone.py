"""Re-light the same shot on a neutral set, or remove the scenery for a grey cyclorama."""
import math
import bpy
from .sets import solid,mesh,nodes,rgb,lamp
from .shot import V


def sweep(length):
    sections=[(-8,-.001),(1.6,-.001)]
    for i in range(1,35):
        t=math.pi*.5*i/34
        sections.append((1.6+1.75*math.sin(t),1.75*(1-math.cos(t))-.001))
    sections.append((3.35,25))
    pts=[(x*length,y*length,z*length) for y,z in sections for x in (-36,36)]
    surface=solid('#717682',.86)
    mesh(pts,[(i,i+1,i+3,i+2) for i in range(0,len(pts)-2,2)],surface,True,'Cyclorama')
    lamp('AREA',(0,.76*length,4*length),'#ffffff',2.8*length**2,to=(0,3.4*length,1.42*length),size=length*4)
    lamp('AREA',(-1.54*length,-1.92*length,3.17*length),'#ffefda',1.9*length**2,to=(0,0,.43*length),size=length*.71)


def greys(m,version,span):
    if not m or not m.node_tree:return
    nt,N,L=nodes(m)
    out=next((p for p in nt.nodes if p.type=='OUTPUT_MATERIAL'),None)
    if not out or not out.inputs[0].is_linked:return
    for p in list(nt.nodes):
        if p.type not in ('BSDF_PRINCIPLED','EMISSION'):continue
        for key in ('Color','Base Color','Emission Color'):
            if key not in p.inputs:continue
            x=p.inputs[key]
            conv=N('ShaderNodeRGBToBW')
            if x.is_linked:L(x.links[0].from_socket,conv.inputs[0])
            else:conv.inputs[0].default_value=x.default_value[:]
            tone=N('ShaderNodeMixRGB')
            tone.blend_type='MULTIPLY'
            tone.inputs[0].default_value=1.
            tone.inputs[2].default_value=(.85,.909,1,1) if version=='slate' else (1,1,1,1)
            L(conv.outputs[0],tone.inputs[1])
            L(tone.outputs[0],x)
    if version=='silver':return
    haze=N('ShaderNodeMapRange')
    haze.inputs[1].default_value=span*.78
    haze.inputs[2].default_value=span*2.8
    haze.inputs[3].default_value=.024
    haze.inputs[4].default_value=.86
    L(N('ShaderNodeCameraData').outputs['View Distance'],haze.inputs[0])
    veil=N('ShaderNodeEmission')
    veil.inputs[0].default_value=rgb('#627083' if version=='slate' else '#ccd0d2')
    mix=N('ShaderNodeMixShader')
    L(haze.outputs[0],mix.inputs[0])
    L(out.inputs[0].links[0].from_socket,mix.inputs[1])
    L(veil.outputs[0],mix.inputs[2])
    L(mix.outputs[0],out.inputs[0])


def setting(subjects,version):
    if version=='colour':return
    sc=bpy.context.scene
    keep=set(subjects)
    keep_mats={m for o in keep if o.type=='MESH' for m in o.data.materials}
    done=set()
    sky=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND')
    sky.inputs['Color'].default_value=rgb('#d2d7e0')
    sky.inputs['Strength'].default_value=.32
    dist=sc.camera.location.length
    for o in sc.objects:
        if o in keep or o.get('rigging') or o.get('spot colour'):continue
        if o.type=='LIGHT':
            lamp=o.data
            neutral=rgb('#fff9ee' if lamp.type=='POINT' else '#ffffff')[:3]
            lamp.color=tuple(.59*c+.41*b for c,b in zip(lamp.color,neutral)) if version=='slate' else neutral
            lamp.energy*=.74 if lamp.type!='AREA' else .66
            if version=='studio' and lamp.type in ('SPOT','POINT') and o not in keep:o.hide_render=True
        elif o.type in ('MESH','CURVE','FONT','VOLUME'):
            if version=='studio':o.hide_render=True
            else:
                for s in o.material_slots:
                    if s.material in keep_mats:s.material=s.material.copy()
                    if s.material not in done:
                        done.add(s.material)
                        greys(s.material,version,dist)
    if version=='studio':sweep(dist/2.8)
