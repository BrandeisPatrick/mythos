"""Carpentry, hand-laid strokes and stage lighting for individual card sets."""
from math import cos,sin,pi
from random import Random
import bpy
from mathutils import Matrix, Vector, Euler
from art import rgb, nodes, shine, solid, mesh, tube, lamp, link
from .shot import V,D,refresh,screen


def metal(color,rough=.32):
    return solid(color,rough,.72)


def patina(title,low,high,scale=6,rough=.62,alloy=0,grain=(1,1,1),relief=.025):
    m=solid(low,rough,alloy)
    m.name=title
    nt,N,L=nodes(m)
    p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    uv=N('ShaderNodeTexCoord')
    warp=N('ShaderNodeVectorMath')
    warp.operation='MULTIPLY'
    warp.inputs[1].default_value=grain
    L(uv.outputs['Object'],warp.inputs[0])
    noise=N('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=scale
    noise.inputs['Detail'].default_value=4
    noise.inputs['Roughness'].default_value=.66
    noise.inputs['Distortion'].default_value=.34
    L(warp.outputs[0],noise.inputs['Vector'])
    ramp=N('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=rgb(low)
    ramp.color_ramp.elements[0].position=.27
    ramp.color_ramp.elements[1].color=rgb(high)
    ramp.color_ramp.elements[1].position=.72
    L(noise.outputs['Fac'],ramp.inputs[0])
    L(ramp.outputs[0],p.inputs['Base Color'])
    if relief:
        bump=N('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.32
        bump.inputs['Distance'].default_value=relief
        L(noise.outputs['Fac'],bump.inputs['Height'])
        L(bump.outputs[0],p.inputs['Normal'])
    return m


def soft_edge(o,amount):
    if amount>0:
        cut=o.modifiers.new('Worn corners','BEVEL')
        cut.width=amount
        cut.segments=3
        cut.harden_normals=True
        o.modifiers.new('Keep the planes','WEIGHTED_NORMAL')
    return o


def block(center,size,mat,bevel=0,title='Block',rot=(0,0,0)):
    a,b,c=(r*.5 for r in size)
    p=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),
       (-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=mesh(p,faces,mat,False,title)
    o.location=center
    o.rotation_euler=Euler(tuple(map(D,rot)))
    return soft_edge(o,bevel)


def beam(a,b,size,mat,bevel=0,title='Crossbar'):
    u,v=V(a),V(b)
    o=block((u+v)*.5,(*size,(v-u).length),mat,bevel,title)
    o.rotation_euler=(v-u).to_track_quat('Z','Y').to_euler()
    return o


def lathe(name,center,rings,mat,n=48,rot=(0,0,0),smooth=True):
    pts,faces,prev=[],[],None
    for r,z in rings:
        if abs(r)<1e-7:
            row=[len(pts)]*n
            pts.append((0,0,z))
        else:
            row=[len(pts)+i for i in range(n)]
            pts.extend((r*cos(i*2*pi/n),r*sin(i*2*pi/n),z) for i in range(n))
        if prev:
            for i in range(n):
                j=(i+1)%n
                face=tuple(dict.fromkeys((prev[i],prev[j],row[j],row[i])))
                if len(face)>=3:
                    faces.append(face)
        prev=row
    o=mesh(pts,faces,mat,smooth,name)
    o.location=center
    o.rotation_euler=Euler(tuple(map(D,rot)))
    return o


def disk(center,r,depth,mat,rot=(0,0,0),n=48,title='Boss'):
    z=depth*.5
    return lathe(title,center,[(0,-z),(r,-z),(r,z),(0,z)],mat,n,rot,False)


def bead(center,radii,mat,title='Bead',n=16):
    rings=[(cos(pi*(i/10-.5)),sin(pi*(i/10-.5))) for i in range(11)]
    o=lathe(title,center,rings,mat,n)
    o.scale=(radii,)*3 if isinstance(radii,(float,int)) else radii
    return o


def hoop(center,r,width,mat,rot=(0,0,0),n=48,title='Ring'):
    rings=[(r+width*cos(j*2*pi/10),width*sin(j*2*pi/10)) for j in range(11)]
    return lathe(title,center,rings,mat,n,rot)


def loop(loc,r1,r2,thickness,mat,rotation=0):
    a=D(rotation)
    return tube([V(loc)+V((r1*cos(t)*cos(a),r1*cos(t)*sin(a),r2*sin(t)))
                 for t in [i*2*pi/30 for i in range(31)]],thickness,mat,9)


def group(items,around,angles,name):
    root=link(bpy.data.objects.new(name,None))
    root.location=around
    for piece in items:
        piece.location-=V(around)
        piece.parent=root
    root.rotation_euler=Euler(tuple(map(D,angles)))
    refresh()
    return root


def gradient(name,base,top,power=1,mid=None,steps=0):
    m=shine(top,power,name=name)
    nt,N,L=nodes(m)
    e=next(n for n in nt.nodes if n.type=='EMISSION')
    tc=N('ShaderNodeTexCoord')
    xyz=N('ShaderNodeSeparateXYZ')
    L(tc.outputs['Generated'],xyz.inputs[0])
    ramp=N('ShaderNodeValToRGB')
    L(xyz.outputs['Z'],ramp.inputs[0])
    a,b=ramp.color_ramp.elements
    a.color,b.color=rgb(base),rgb(top)
    if mid:ramp.color_ramp.elements.new(mid[0]).color=rgb(mid[1])
    L(ramp.outputs[0],e.inputs[0])
    return m


def far_sky(base,top,mid,power=1,depth=65):
    m=gradient('Sky',base,top,power,mid)
    sky=block((0,depth,10),(360,.1,143),m,title='Far sky')
    sky.visible_shadow=False
    return sky


def rays(source,ends,mat):
    pts=[source]
    faces=[]
    for a,b in ends:
        pts.extend([a,b]);faces.append((0,len(pts)-2,len(pts)-1))
    o=mesh(pts,faces,mat,False,'Sunlight in the air')
    o.visible_shadow=False
    return o


def ink(h,shade='#111733',strength=.36):
    """Tint glancing edges. Keep metal highlights narrow and cloth matte."""
    for m in {s.material for o in h['body'] for s in o.material_slots if s.material}:
        nt,N,L=nodes(m)
        p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
        k=m.name.split('.')[0].split(':')[0]
        if not p or k in ('glow','gem','fx'):continue
        if k=='metal':
            p.inputs['Metallic'].default_value=.71
        if k in ('skin','cloth','bone','stone'):
            p.inputs['Specular IOR Level'].default_value=.19
        if k=='skin':
            pebbled(N,L,p,32 if h['rig']['Card']=='kindrake' else 13)
        out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        layer=N('ShaderNodeLayerWeight')
        layer.inputs['Blend'].default_value=.48
        tone=N('ShaderNodeValToRGB')
        a,b=tone.color_ramp.elements
        a.position,b.position=.58,.91
        b.color=(strength,strength,strength,1)
        L(layer.outputs['Facing'],tone.inputs[0])
        wash=N('ShaderNodeEmission')
        wash.inputs[0].default_value=rgb(shade)
        mix=N('ShaderNodeMixShader')
        L(tone.outputs[0],mix.inputs[0])
        L(p.outputs[0],mix.inputs[1])
        L(wash.outputs[0],mix.inputs[2])
        L(mix.outputs[0],out.inputs['Surface'])


def glint(pos,size,mat,angle=0,points=4):
    cam=bpy.context.scene.camera
    X,Y=(cam.matrix_world.col[i].xyz.normalized() for i in (0,1))
    vertices=[V(pos)]
    for i in range(2*points):
        t=D(angle)+pi*i/points
        radius=size*(.126 if i%2 else 1 if i%4 else .62)
        vertices.append(V(pos)+(X*cos(t)+Y*sin(t))*radius)
    o=mesh(vertices,[(0,i+1,1+(i+1)%(2*points)) for i in range(2*points)],mat,False,'Glint')
    o.visible_shadow=False
    return o


def pebbled(N,L,bsdf,scale):
    uv=N('ShaderNodeTexCoord')
    pattern=N('ShaderNodeTexVoronoi')
    pattern.feature='DISTANCE_TO_EDGE'
    pattern.inputs['Scale'].default_value=scale
    pattern.inputs['Randomness'].default_value=.69
    L(uv.outputs['Object'],pattern.inputs['Vector'])
    ramp=N('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(.53,.49,.57,1)
    ramp.color_ramp.elements[0].position=.002
    ramp.color_ramp.elements[1].position=.065
    L(pattern.outputs[0],ramp.inputs[0])
    surface=bsdf.inputs['Base Color']
    if surface.is_linked:
        glaze=N('ShaderNodeMixRGB')
        glaze.blend_type='MULTIPLY'
        glaze.inputs[0].default_value=.42
        L(surface.links[0].from_socket,glaze.inputs[1])
        L(ramp.outputs[0],glaze.inputs[2])
        L(glaze.outputs[0],surface)
    normal=bsdf.inputs['Normal']
    emboss=N('ShaderNodeBump')
    emboss.inputs['Strength'].default_value=.22
    emboss.inputs['Distance'].default_value=.031
    if normal.is_linked:L(normal.links[0].from_socket,emboss.inputs['Normal'])
    L(pattern.outputs[0],emboss.inputs['Height'])
    L(emboss.outputs[0],normal)
