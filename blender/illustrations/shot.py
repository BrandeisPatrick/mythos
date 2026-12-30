"""Pose the game's armatures and frame a physical card, including space for the printed edge."""
import bpy
import math
import numpy as np
from mathutils import Euler, Matrix, Vector
from pathlib import Path
from art import stage, hero, box_of, lamp, rgb, camera, nodes

V=Vector
D=math.radians
output=Path.cwd()/'build'/'Atelier'
output.mkdir(parents=True,exist_ok=True)
WIDE=1.30
HIGH=1.7576


def begin(name,width,samples,sky='#a9c6ef',strength=.48):
    bg=stage(sky=strength)
    bg.inputs['Color'].default_value=rgb(sky)
    sc=bpy.context.scene
    sc.name=name
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.seed=71
    sc.cycles.samples=samples
    sc.cycles.use_denoising=samples>=2
    sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.use_adaptive_sampling=False
    sc.cycles.max_bounces=3
    sc.cycles.diffuse_bounces=1
    sc.cycles.glossy_bounces=2
    sc.cycles.transparent_max_bounces=10
    sc.render.resolution_x=round(width*WIDE)
    sc.render.resolution_y=round(width*HIGH)
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.fps=30
    sc.render.threads_mode='FIXED'
    sc.render.threads=2
    sc.render.filter_size=1.25
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    bpy.context.preferences.filepaths.save_version=0
    sc.frame_set(0)
    return sc


def refresh():
    bpy.context.view_layer.update()


def vertices(h):
    graph=bpy.context.evaluated_depsgraph_get()
    for o in h['body']:
        m=o.evaluated_get(graph)
        co=np.empty(len(m.data.vertices)*3,dtype=np.float32)
        m.data.vertices.foreach_get('co',co)
        yield m,co.reshape((-1,3))@np.array(m.matrix_world.to_3x3()).T + np.array(m.matrix_world.translation)


def points(h):
    return np.vstack([v for _,v in vertices(h)])


def bone(h,joint):
    return h['rig'].pose.bones[joint]


def joint(h,name,along=0):
    b=bone(h,name)
    return h['rig'].matrix_world@b.head.lerp(b.tail,along)


def adjust(h,name,delta):
    """Turn the joint in scene coordinates. The fingers, prop and skin retain their binding."""
    r=h['rig'].matrix_world
    b=bone(h,name)
    pivot=Matrix.Translation(r@b.head)
    b.matrix=r.inverted()@pivot@delta.to_4x4()@pivot.inverted()@r@b.matrix
    refresh()


def turn(h,name,x=0,y=0,z=0):
    adjust(h,name,Euler(tuple(map(D,(x,y,z)))).to_matrix())


def move(h,to):
    h['root'].location+=V(to)
    refresh()
    return h


def floor(h,z=0):
    return move(h,(0,0,z-box_of(h)[0].z))


def pose(slug,clip='idle',frame=0,yaw=0,scale=1,tilt=(0,0),at=(0,0,0),wear=.91):
    h=hero(slug,clip,frame/30,at=at,face=yaw,size=scale,tilt=tilt,wear=wear)
    r=h['rig']
    # Bake the chosen instant into an editable pose before directing head, hands and feet.
    bpy.context.scene.frame_set(0)
    actor=r.evaluated_get(bpy.context.evaluated_depsgraph_get())
    matrices={b.name:b.matrix_basis.copy() for b in actor.pose.bones}
    r.animation_data_clear()
    for b in r.pose.bones:
        b.matrix_basis=matrices[b.name]
    r['Source clip']=clip
    r['Source frame']=frame
    r['Card']=slug
    refresh()
    return h


def frame(h,width=1.08,height=1.36,yaw=0,rise=6,roll=0,lens=43,x=0,y=0,depth=0):
    """Fit one actor in card coordinates. Positive y is above the centre."""
    p=points(h)
    center=V((p.min(0)+p.max(0))*.5)
    direction=V((math.sin(D(yaw))*math.cos(D(rise)),-math.cos(D(yaw))*math.cos(D(rise)),math.sin(D(rise))))
    cam=camera(center+direction*10,center,lens=lens,roll=roll)
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.sensor_width=36
    cam.data.lens=lens/WIDE
    cam.data.passepartout_alpha=.95
    axes=np.array(cam.rotation_euler.to_matrix())
    q=(p-np.array(center))@axes
    dist=max(np.ptp(q,axis=0)[0]/width,np.ptp(q,axis=0)[1]/height)*lens/36+max(q[:,2])
    aim=np.zeros(2)
    for _ in range(16):
        plane=(q[:,:2]-aim)*lens/36/(dist-q[:,2:])
        lo,hi=plane.min(0),plane.max(0)
        zoom=max((hi[0]-lo[0])/width,(hi[1]-lo[1])/height)
        aim+=((hi+lo)*.5-np.array([x,y]))*dist*36/lens*.75
        dist=max(max(q[:,2])+.15,dist*(1+(zoom-1)*.62))
    cam.location=center+V(axes@np.array([*aim,dist]))
    if depth:
        cam.data.dof.use_dof=True
        cam.data.dof.focus_distance=dist
        cam.data.dof.aperture_fstop=depth
    refresh()
    return cam


def focus(cam,pt,stop):
    cam.data.dof.use_dof=True
    cam.data.dof.focus_distance=(cam.location-V(pt)).dot(cam.matrix_world.col[2].xyz)
    cam.data.dof.aperture_fstop=stop


def project(pt):
    cam=bpy.context.scene.camera
    q=cam.matrix_world.inverted()@V(pt)
    return V((q.x,q.y))*(-cam.data.lens*WIDE/36/q.z)


def screen(u,v,distance):
    cam=bpy.context.scene.camera
    step=distance*36/(cam.data.lens*WIDE)
    return cam.matrix_world@V((u*step,v*step,-distance))


def render(name,actors=(),save=False):
    sc=bpy.context.scene
    sc.render.filepath=str(output/(name+'.png'))
    if save:
        # The GLB importer packs the actual textures into the blend file.
        bpy.ops.wm.save_as_mainfile(filepath=str(output/(name+'.blend')),compress=True)
    bpy.ops.render.render(write_still=True)
    if actors:
        # Keep bounced light and reflections. Only the camera rays see a cutout.
        visible=set(actors)
        for ob in sc.objects:
            if ob.type in ('MESH','CURVE','FONT','SURFACE','VOLUME') and ob not in visible:
                ob.visible_camera=False
        sc.render.film_transparent=True
        sc.compositing_node_group=None
        sc.cycles.samples=min(6,sc.cycles.samples)
        sc.render.filepath=str(output/(name+'-edge.png'))
        bpy.ops.render.render(write_still=True)
    print('RESULT',name,sc.render.resolution_x,sc.render.resolution_y,flush=True)


def outline(subjects,hue='#160e2a',width=.0027,alpha=.85):
    """Trace selected geometry only. Internal creases of dense props stay quiet."""
    sc=bpy.context.scene
    sc.render.use_freestyle=True
    layer=bpy.context.view_layer
    layer.use_freestyle=True
    style=layer.freestyle_settings
    style.crease_angle=D(79)
    for ls in list(style.linesets):
        style.linesets.remove(ls)
    group=bpy.data.collections.new('Ink')
    for actor in subjects:
        if actor.type=='MESH' and not actor.name.startswith(('Crack','Glint','tube','Twisted')):group.objects.link(actor)
    sc.collection.children.link(group)
    ls=style.linesets.new('Main contours')
    ls.select_by_collection=True
    ls.collection=group
    ls.select_material_boundary=False
    ls.select_border=True
    ls.select_crease=False
    ls.select_external_contour=True
    ls.select_silhouette=True
    pen=ls.linestyle
    pen.color=rgb(hue)[:3]
    pen.thickness=max(.5,sc.render.resolution_x*width/WIDE)
    pen.alpha=alpha
    pen.caps='ROUND'


def sunlight(amount=.23,threshold=2):
    sc=bpy.context.scene
    ng=bpy.data.node_groups.new('Light at the lens','CompositorNodeTree')
    sc.compositing_node_group=ng
    ng.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    layer=ng.nodes.new('CompositorNodeRLayers')
    out=ng.nodes.new('NodeGroupOutput')
    mist=ng.nodes.new('CompositorNodeGlare')
    mist.inputs['Type'].default_value='Fog Glow'
    mist.inputs['Quality'].default_value='High'
    mist.inputs['Threshold'].default_value=threshold
    mist.inputs['Strength'].default_value=amount
    mist.inputs['Size'].default_value=.236
    ng.links.new(layer.outputs[0],mist.inputs[0])
    ng.links.new(mist.outputs[0],out.inputs[0])
    layer.location=(-360,0)
    out.location=(345,0)
