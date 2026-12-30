"""Render the Mythos lobby and its control atlas on the CPU.
blender -b --factory-startup -t 2 -P blender/lobby.py -- Pearl 100 12

Dimensions use a 12-unit portrait height. The gameplay camera crops only the
empty outer wings of the set. The active ace and the type are drawn in game.
"""

import bpy
import math
import random
import sys
from math import cos, sin, pi, radians as rad
from mathutils import Vector
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
name = args[0] if args else "Pearl"
scale = int(args[1]) if len(args) > 1 else 100
samples = int(args[2]) if len(args) > 2 else 12
destination = Path.cwd() / "build" / "Lobby"
destination.mkdir(parents=True, exist_ok=True)
random.seed(57)
rng = random.uniform

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.name = name
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.render.threads_mode = "FIXED"
scene.render.threads = 2
scene.cycles.samples = samples
scene.cycles.use_denoising = samples > 1
scene.cycles.max_bounces = 3
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 1
scene.cycles.transparent_max_bounces = 8
scene.cycles.use_adaptive_sampling = False
scene.render.resolution_x = 2880
scene.render.resolution_y = 1200
scene.render.resolution_percentage = scale
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.film_transparent = True
scene.render.filepath = str(destination / (name + ".png"))
world = bpy.data.worlds.new("Morning sky")
scene.world = world
if bpy.app.version < (5,0,0):
    world.use_nodes = True
sky = world.node_tree.nodes.get("Background")
sky.inputs[0].default_value = (.70, .82, 1, 1)
sky.inputs[1].default_value = .68

def color(hexa):
    def linear(c):
        v = c / 255.0
        return ((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92
    return [linear(int(hexa[i:i+2], 16)) for i in (0,2,4)] + [1]

def paint(title, tint, shine=0, glow=0, paper=False):
    m = bpy.data.materials.new(title)
    if bpy.app.version < (5,0,0):
        m.use_nodes = True
    m.diffuse_color = color(tint)
    tree = m.node_tree
    p = tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = color(tint)
    p.inputs["Roughness"].default_value = .9 - .55 * shine
    p.inputs["Metallic"].default_value = shine
    p.inputs["Specular IOR Level"].default_value = .15 + .34 * shine
    if glow:
        p.inputs["Emission Color"].default_value = color(tint)
        p.inputs["Emission Strength"].default_value = glow
    if paper:
        n = tree.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 220
        n.inputs["Detail"].default_value = 2.5
        n.location = (-575,-88)
        bump = tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .20
        bump.inputs["Distance"].default_value = .0025
        bump.location = (-290,-88)
        tree.links.new(n.outputs["Fac"],bump.inputs["Height"])
        tree.links.new(bump.outputs[0],p.inputs["Normal"])
    return m

paper = paint("Ivory card stock", "fff7e7", paper=True, glow=.117)
cream = paint("Porcelain", "fffdf7")
pearl = paint("Opaline", "f3f6f8")
flax = paint("Warm edges", "eddfc5")
ash = paint("Pale blue", "d0e5ed")
ice = paint("Sea glass", "a6c9d9", .12)
blue = paint("Rain", "6496b6")
deep = paint("Ink", "233957")
gold = paint("Honey", "ebbb69", .14)
amber = paint("Marigold", "db9340", .12)
light = paint("Sunlight", "fff3cd", .15, .11)
water = paint("Horizon", "89c8eb", .02, .045)

def group(title):
    global collection
    collection = bpy.data.collections.new(title)
    scene.collection.children.link(collection)

group("Studio")
def place(title, data, at=(0,0,0)):
    obj = bpy.data.objects.new(title, data)
    collection.objects.link(obj)
    obj.location = at
    return obj

lens = bpy.data.cameras.new("Lobby lens")
eye = place("Composition", lens, (-4.8,0,34))
scene.camera = eye
lens.type = "ORTHO"
lens.ortho_scale = 28.8
lens.clip_end = 510

def lamp(at, target, tint, power, size, title="Soft key", kind="AREA"):
    data = bpy.data.lights.new(title, kind)
    data.energy = power
    data.color = color(tint)[:3]
    if kind == "AREA":
        data.shape = "DISK"
        data.size = size
    elif kind == "SUN":
        data.angle = rad(size)
    ob = place(title,data,at)
    ob.rotation_euler = (Vector(target)-Vector(at)).to_track_quat("-Z","Y").to_euler()

def mesh(title, verts, faces, mat, bevel=0, parent=None):
    geo = bpy.data.meshes.new(title)
    geo.from_pydata(verts, [], faces)
    geo.materials.append(mat)
    geo.update()
    ob = place(title, geo)
    if bevel:
        mod = ob.modifiers.new("Edge","BEVEL")
        mod.width = bevel
        mod.segments = 3 if bevel >= .026 else 2
        mod.harden_normals = True
        ob.modifiers.new("Faces","WEIGHTED_NORMAL")
    if parent:
        ob.parent = parent
    return ob

def slab(title, points, z, d, mat, bevel=0, parent=None):
    points = list(points)
    n = len(points)
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1])) < 0:
        points.reverse()
    v = [(x,y,h) for h in (z-d,z) for x,y in points]
    f = [list(reversed(range(n))),list(range(n,n*2))]
    for i in range(n):
        j = (i+1)%n
        f.append([i,j,j+n,i+n])
    return mesh(title,v,f,mat,bevel,parent)

def block(x,y,w,h,z,d,mat,b=0,p=None,title="Tile"):
    return slab(title, [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],z,d,mat,b,p)

def radial(r,a):
    return r*cos(rad(a)),r*sin(rad(a))

def disk(x,y,r,z,d,mat,b=0,p=None,n=120):
    return slab("Disc", [(x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n)) for i in range(n)],z,d,mat,b,p)

def arc(r0,r1,a0,a1,z,d,mat,b=0,p=None,title="Arc"):
    n = math.ceil((a1-a0)/1.2)
    closed = a1-a0 == 360
    m = n if closed else n+1
    verts = []
    for i in range(m):
        a = a0+(a1-a0)*i/n
        for r,h in [(r0,z-d),(r1,z-d),(r1,z),(r0,z)]:
            verts.append((*radial(r,a),h))
    faces = []
    for i in range(n):
        j = (i+1)%m
        for k in range(4):
            h = (k+1)%4
            faces.append([4*i+k,4*j+k,4*j+h,4*i+h])
    if not closed:
        faces.extend([[0,1,2,3],[4*n+3,4*n+2,4*n+1,4*n]])
    return mesh(title,verts,faces,mat,b,p)

def ring(r,w,z,d,mat,b=0,p=None):
    return arc(r-w/2,r+w/2,0,360,z,d,mat,b,p)

def gem(x,y,w,h,z,m,bevel=.01,p=None):
    return slab("Kite",[(x-w/2,y),(x,y+h/2),(x+w/2,y),(x,y-h/2)],z,.06,m,bevel,p)

def pearl_court():
    sky.inputs[1].default_value=.675
    lamp((-5,11,16),(-2,0,0),"fff1dc",1620,12)
    lamp((7,-2,11),(1,0,0),"d6eafb",245,8,"Window")
    group("Ivory folios")
    block(-5,0,32,15,-1.55,.26,paper)
    def folio(x,z,m,flip=1,dx=1):
        return slab("Fold", [(x-9*dx,-9),(x+9*dx,9),(x+9*dx-31*flip,9),(x-9*dx-31*flip,-9)],z,.085,m,.018)
    for x,z,m in [(-4.9,-1.36,pearl),(-5.15,-1.25,cream),(-5.60,-1.19,flax),(-5.69,-1,paper)]:
        folio(x,z,m,dx=.81)
    for x,z,m in [(6,-1.19,pearl),(6.32,-1.07,flax),(6.41,-.97,cream),(7.15,-.87,paper)]:
        folio(x,z,m,-1,.8)
    group("Crescent aperture")
    frame = place("Setting",None,(0,.04,0))
    frame.rotation_euler = (rad(7),rad(6),rad(18))
    ring(5.63,.026,-.54,.024,flax,p=frame)
    ring(5.19,.047,-.53,.032,gold,.012,frame)
    disk(0,0,4.93,-.36,.42,pearl,.074,frame,192)
    # A graduated porcelain glaze on the blue backing.
    glaze = water.node_tree
    sep = glaze.nodes.new("ShaderNodeSeparateXYZ")
    src = glaze.nodes.new("ShaderNodeTexCoord")
    ramp = glaze.nodes.new("ShaderNodeValToRGB")
    src.location = (-720,160)
    sep.location = (-545,160)
    ramp.location = (-360,160)
    ramp.color_ramp.elements[0].color = color("eeedf6")
    ramp.color_ramp.elements[1].color = color("6faed8")
    ramp.color_ramp.elements.new(.44).color = color("cdebf4")
    glaze.links.new(src.outputs["Generated"],sep.inputs[0])
    glaze.links.new(sep.outputs["Y"],ramp.inputs[0])
    glaze.links.new(ramp.outputs[0],glaze.nodes.get("Principled BSDF").inputs[0])
    disk(0,0,4.53,-.30,.07,water,.031,frame,192)
    ring(3.95,.018,-.268,.024,light,p=frame)
    ring(3.46,.010,-.262,.025,pearl,p=frame)
    for i in range(12):
        q = place("Hour mark",None)
        q.rotation_euler.z = rad(i*30)
        q.parent=frame
        gem(3.95,0,.28,.17,-.234,gold if i%3==0 else cream,.005,q)
    for i in range(20):
        x,y=radial(rng(2.51,3.77),rng(0,360))
        k=rng(.027,.132)
        gem(x,y,k,k*1.34,-.198,light if i%2 else cream,.002,frame)
    ring(4.69,.052,-.26,.042,ice,.014,frame)
    for a in range(0,360,30):
        arc(4.79,4.87,a+.6,a+29.4,-.27,.06,cream,.022,frame)
    for a in range(0,360,90):
        arc(4.39,4.66,a+2,a+88,-.13,.21,cream,.054,frame)
        arc(4.31,4.39,a+2,a+88,-.14,.24,gold,.019,frame)
        arc(4.95,5.07,a-38,a+40,-.16,.31,paper,.029,frame)
        arc(5.25,5.36,a+23,a+43,-.12,.29,light,.029,frame)
        arm = place("Jewel mount",None)
        arm.rotation_euler.z = rad(a)
        arm.parent = frame
        gem(4.66,0,.99,.67,-.09,cream,p=arm)
        gem(4.66,0,.68,.44,-.02,gold,p=arm)
        gem(4.66,0,.35,.22,.04,light,p=arm)
        for j in range(4,89,2):
            length = .145 if j%10==0 else .048
            arc(5.1,5.1+length,a+j-.15,a+j+.15,-.41,.10,gold if j%10==0 else ice,p=frame)
    group("Paper orbits")
    for rx,ry,rz,thick in [(52,9,-28,.035),(12,44,-42,.025),(46,18,-48,.115)]:
        pivot = place("Orbital carrier",None,(0,0,.05))
        pivot.rotation_euler = (rad(rx),rad(ry),rad(rz))
        r = 6.71 if thick<.04 else 6.92
        arc(r,r+thick,120,356,.61,.055,gold if thick<.04 else cream,.011,pivot)
        arc(r,r+thick,0,78,.61,.055,gold if thick<.04 else cream,.011,pivot)
        for a in [11,166,187,299]:
            x,y = radial(r,a)
            disk(x,y,.07,.71,.115,cream,.024,pivot,n=24)
    group("Confetti")
    for i in range(61):
        x,y = radial(rng(4.9,8.45),rng(-180,180))
        size=rng(.021,.12)
        if x < -7 or abs(y)>6 or (x>2 and y>4.3):
            continue
        gem(x,y,size,1.73*size,rng(-.22,.96),random.choice([light,cream,ice,gold,flax]),.003)
    for i in range(10):
        x,y = radial(rng(4.72,7.16),rng(-180,180))
        s=rng(.145,.42)
        if x>2 and y>4.4: continue
        kite = slab("Folded facet",[(-s,.05*s),(.91*s,.55*s),(.43*s,-.69*s)],0,s*.32,random.choice([paper,cream,light,ice]),.014)
        kite.location = (x,y,rng(1,2))
        kite.rotation_euler=(rng(-1.1,1.1),rng(-.7,.7),rng(-pi,pi))

def insignia():
    # Orthographic reliefs. Each tile has its own origin so a designer can pose it in isolation.
    eye.location = (0,0,34)
    lens.ortho_scale = 12
    scene.render.resolution_x = scene.render.resolution_y = 960
    lamp((-4,9,16),(0,0,0),"fff4e2",2340,10)
    lamp((10,-7,9),(0,0,0),"b8ecff",460,6,"Side light")
    navy = paint("Deep indigo","1e3350")
    indigo = paint("Cornflower","44638b")
    ink = paint("Prussian blue","15253e")
    top = paint("Bright edge","8caccd")
    honey = paint("Ocher","d69f48")
    def tile(i,title):
        group(title)
        return place(title,None,((i%3-1)*4,(1-i//3)*4,0))
    def piece(t,poly,z,m,d=.12,b=.022):
        return slab("Cut",poly,z,d,m,b,t)
    def spin(parent,degrees,x=0,y=0):
        ob=place("Pivot",None,(x,y,0))
        ob.rotation_euler.z=rad(degrees)
        ob.parent=parent
        return ob
    def strip(p,x,y,w,h,z,m,b=.02):
        return block(x,y,w,h,z,.098,m,b,p)
    def card(p,x,y,w,h,z,m):
        r=.12
        return piece(p,[(x-w,y-h+r),(x-w+r,y-h),(x+w,y-h),(x+w,y+h-r),(x+w-r,y+h),(x-w,y+h)],z,m)
    def star(t,x,y,r,z,m):
        pts=[(x+r*sin(i*pi/4)*(.34 if i%2 else .82), y+r*cos(i*pi/4)*(.34 if i%2 else 1)) for i in range(8)]
        piece(t,pts,z,m,.07,.01)
    def pointed(p,z):
        block(0,-1.20,.265,.88,z,.24,navy,.06,p)
        gem(0,-1.77,.47,.47,z+.03,honey,.03,p)
        piece(p,[(0,2.09),(-.295,1.48),(-.295,-.82),(.295,-.82),(.295,1.48)],z+.02,ink)
        piece(p,[(0,1.96),(-.219,1.42),(-.219,-.82),(0,-.8)],z+.065,indigo,.055,.008)
        piece(p,[(.204,1.4),(.219,-.85),(.109,-.85),(.16,1.48)],z+.065,ice,.055,.008)
        piece(p,[(-.74,-.61),(-.55,-.96),(.55,-.96),(.74,-.61),(.51,-.68),(0,-.716),(-.51,-.68)],z+.14,honey)
        gem(0,-.817,.57,.65,z+.2,navy,.02,p)
        gem(0,-.817,.28,.31,z+.24,light,.016,p)
    t=tile(0,"Clash")
    pointed(spin(t,-43),0)
    pointed(spin(t,43),.4)
    star(t,0,1.16,.36,.2,honey)
    t=tile(1,"Deck case")
    # A slipped pair of cards separates the case from a wrapped parcel at phone size.
    piece(t,[(-1.34,.74),(1.34,.74),(1.34,-1.13),(.98,-1.46),(-1.33,-1.46)],0,ink)
    for j,(angle,x,y) in enumerate([(15,-.31,.48),(-9,.26,.39)]):
        c=spin(t,angle,x,y)
        card(c,0,0,.95,1.04,.16+j*.21,navy)
        card(c,0,0,.79,.86,.24+j*.21,cream)
        card(c,0,0,.66,.69,.29+j*.21,indigo)
    front=[(-1.38,.36),(-.54,.36),(-.28,.14),(.28,.14),(.54,.36),(1.38,.36),(1.38,-1.14),(1.04,-1.5),(-1.38,-1.5)]
    piece(t,front,.67,navy,.18,.05)
    piece(t,[(-1.36,-.20),(1.36,-.20),(1.36,-1.11),(1.03,-1.46),(-1.36,-1.46)],.72,indigo,.06)
    strip(t,0,-.37,2.74,.32,.79,honey)
    gem(0,-.44,1.57,1.32,.86,navy,.025,t)
    gem(0,-.44,1.08,.90,.94,gold,.022,t)
    gem(0,-.44,.46,.40,1.02,ink,.018,t)
    t=tile(2,"Book of the shore")
    for side in (-1,1):
        def page(poly,z,m,b=.02):
            piece(t,[(x*side,y) for x,y in poly],z,m,.128,b)
        page([(0,.94),(.8,1.14),(1.64,1.12),(1.64,-1.04),(.76,-1.035),(0,-1.37)],0,navy)
        page([(.04,.93),(.77,1.28),(1.43,1.28),(1.43,-.85),(.84,-.865),(.04,-1.14)],.15,indigo)
        page([(.065,.84),(.74,1.11),(1.28,1.12),(1.28,-.68),(.74,-.695),(.065,-.98)],.237,cream)
        for i in range(3):
            if side==1 and i<2:continue
            y=.64-i*.37
            page([(.23,y-.14),(.77,y+.06),(1.14,y+.085),(1.14,y-.07),(.83,y-.08),(.23,y-.28)],.28,indigo,.01)
    piece(t,[(.64,1.3),(1.05,1.3),(1.05,.13),(.845,.32),(.64,.13)],.36,honey)
    t=tile(3,"Target")
    for i,(r,m) in enumerate([(1.46,navy),(1.135,cream),(.94,indigo),(.68,cream),(.46,honey)]):
        disk(-.13,-.15,r,i*.105,.12,m,.036,t)
    dart=spin(t,-46,-.13,-.15)
    strip(dart,0,.9,.19,1.98,.51,ink)
    piece(dart,[(-.35,1.44),(-.36,1.86),(0,2.31),(.36,1.86),(.35,1.44),(0,1.67)],.645,navy)
    t=tile(4,"Painting")
    card(t,0,0,1.59,1.28,0,navy)
    card(t,0,0,1.38,1.06,.08,cream)
    disk(.64,.46,.42,.19,.14,honey,.03,t)
    piece(t,[(-1.25,-.82),(-.29,.16),(.24,-.23),(.77,.17),(1.26,-.32),(1.26,-.82)],.25,indigo)
    piece(t,[(-1.28,-.81),(-1.28,-.38),(-.62,.45),(.64,-.81)],.36,navy)
    t=tile(5,"Collection")
    for j,(a,m) in enumerate([(19,indigo),(-16,honey),(0,navy)]):
        c=spin(t,a,.17 if j==2 else -.23 if j==0 else .22,.1 if j<2 else -.18)
        z=.13*j
        card(c,0,0,.977,1.35,z,m)
        if j==2:
            card(c,0,0,.79,1.15,z+.08,cream)
            card(c,0,0,.693,1.06,z+.16,indigo)
            star(c,0,0,.72,z+.23,light)
    for j in (0,1):
        t=tile(6+j,"Mute" if j else "Sound")
        piece(t,[(-1.53,.59),(-.94,.59),(-.10,1.33),(.03,1.33),(.03,-1.33),(-.10,-1.33),(-.94,-.59),(-1.53,-.59)],.1,navy,.25,.065)
        if j:
            for a in (-45,45):
                strip(spin(t,a,.96),0,0,.28,1.57,.12,honey)
        else:
            arc(.52,.78,-50,50,.08,.2,honey,.04,t)
            arc(1.09,1.4,-49,49,.08,.2,navy,.04,t)
    t=tile(8,"Encounter")
    for a in (-1,1):
        piece(t,[(a*x,y) for x,y in [(0,.69),(1.5,1.47),(1.21,-.31),(.9,-.86),(.29,-1.34),(0,-1.5)]],.1,navy if a<0 else indigo)
        piece(t,[(a*x,y) for x,y in [(.22,-.14),(1.12,.43),(.84,-.13),(.23,-.32)]],.24,light)
    gem(0,.8,.67,1.38,.32,honey,.02,t)

if name == "Pearl":
    pearl_court()
elif name == "Insignia":
    insignia()
else:
    raise ValueError("Unknown lobby plate")

bpy.ops.wm.save_as_mainfile(filepath=str(destination / (name + ".blend")), compress=True)
bpy.ops.render.render(write_still=True)
