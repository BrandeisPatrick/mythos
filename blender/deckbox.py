"""Build a folded Mythos deck case with a printed cap, recessed seam and thumb notch.

First run node blender/box-prints.mjs, then
blender --background --factory-startup -t 1 --python-exit-code 1 -P blender/deckbox.py -- 6 [dragon kitchen ...]
"""
import json
from math import cos, sin, pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector

base = Path(__file__).resolve().parents[1]
sheets = base / "build" / "DeckBoxes"
data = json.loads((base / "unity/Mythos/Assets/Mythos/Resources/mythos-data.json").read_text())
args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
decks = [key.lower() for key in data["walk"]]
keys = args[1:] or decks
assert set(keys).issubset(decks)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.name = "Mythos   /   Collector boxes"
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.render.threads_mode = "FIXED"
scene.render.threads = 1
scene.cycles.samples = int(args[0]) if args else 6
scene.cycles.use_denoising = False
scene.cycles.use_adaptive_sampling = False
scene.cycles.max_bounces = 2
scene.cycles.diffuse_bounces = 1
scene.cycles.glossy_bounces = 1
scene.render.film_transparent = True
scene.render.resolution_x = 448
scene.render.resolution_y = 576
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
world = scene.world = bpy.data.worlds.new("Bounce")
if bpy.app.version < (5, 0, 0):
    world.use_nodes = True
sky = world.node_tree.nodes.get("Background")
sky.inputs[0].default_value = (.71, .8, 1, 1)
sky.inputs[1].default_value = .52

def add(name, data, place=(0, 0, 0)):
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = place
    return obj

lens = bpy.data.cameras.new("Product lens")
camera = scene.camera = add("Three-quarter", lens, (16.4, -30, 11.1))
camera.rotation_euler = (-camera.location).to_track_quat('-Z', 'Y').to_euler()
lens.lens = 110
lens.clip_end = 100
for title, pos, size, power, color in [
        ("Key", (-4, -10, 7), 6.6, 590, (1, .96, .87)),
        ("Rim", (6, 2, 9), 3.5, 495, (1, .95, .83)),
        ("Spine", (7, -1, 1), 6.2, 45, (.82, .91, 1))]:
    lamp = bpy.data.lights.new(title, "AREA")
    lamp.shape, lamp.size, lamp.energy, lamp.color = "DISK", size, power, color
    target = add(title, lamp, pos)
    target.rotation_euler = (-target.location).to_track_quat('-Z', 'Y').to_euler()

# One common UV layout on both pieces. The plate continues across the split.
plates = {}
for face in ["front", "side", "lid", "inside"]:
    m = bpy.data.materials.new(face.title()+"  /  printed silk")
    if bpy.app.version < (5, 0, 0):
        m.use_nodes = True
    tree = m.node_tree
    p = tree.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = .53
    p.inputs["Specular IOR Level"].default_value = .23
    if face == "inside":
        p.inputs["Base Color"].default_value = (.007, .011, .023, 1)
    else:
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.location = (-360, 330)
        tex.extension = "EXTEND"
        tree.links.new(tex.outputs["Color"], p.inputs["Base Color"])
        tree.links.new(tex.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = .08
        grain = tree.nodes.new("ShaderNodeTexNoise")
        grain.inputs["Scale"].default_value = 230
        grain.inputs["Detail"].default_value = 1.4
        grain.location = (-640, -180)
        tooth = tree.nodes.new("ShaderNodeBump")
        tooth.location = (-320, -120)
        tooth.inputs["Strength"].default_value = .115
        tooth.inputs["Distance"].default_value = .001
        tree.links.new(grain.outputs["Fac"], tooth.inputs["Height"])
        tree.links.new(tooth.outputs[0], p.inputs["Normal"])
    plates[face] = m

def piece(name, bottom, top, width, depth, radius, closed=False, notch=False):
    # The cap overhangs the body slightly. Cut the half-moon grip into its right fold.
    profile = [(-width, -depth), (width, -depth)]
    if notch:
        profile += [(width, -.56*cos(i*pi/16)) for i in range(17)]
    profile.extend([(width, depth), (-width, depth)])
    n = len(profile)
    lower = [(x, y, bottom + (.33*sin((i-2)*pi/16) if notch and 2<=i<=18 else 0))
             for i, (x, y) in enumerate(profile)]
    upper = [(x, y, top) for x, y in profile]
    walls = [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)]
    mesh = bpy.data.meshes.new(name)
    # Close the two ends with a fan to a point inside the case.
    faces = walls + [((i+1)%n, i, n*2) for i in range(n)] + [
        (i+n, (i+1)%n+n, n*2+1) for i in range(n)]
    mesh.from_pydata(lower+upper+[(0, 0, bottom), (0, 0, top)], [], faces)
    mesh.update()
    obj = add(name, mesh)
    uv = mesh.uv_layers.new(name="Press")
    for m in plates.values():
        mesh.materials.append(m)
    for poly in mesh.polygons:
        face = 3 if closed or n<=poly.index<n*2 else 2 if poly.index>=n*2 else 0 if abs(poly.normal.y)>.8 else 1
        poly.material_index = face
        for k in poly.loop_indices:
            x, y, z = mesh.vertices[mesh.loops[k].vertex_index].co
            u = (x/width+1)/2 if face!=1 else (y/depth+1)/2
            v = (y/depth+1)/2 if face==2 else .5+z/9.
            uv.data[k].uv = (u, v)
    bevel = obj.modifiers.new("Rolled edge", "BEVEL")
    bevel.width, bevel.segments, bevel.limit_method = radius, 4, "ANGLE"
    bevel.angle_limit = .50
    return obj

piece("Inner board", 2.44, 3.35, 3.164, 1.40, .019, closed=True)
piece("Slip case", -4.50, 2.94, 3.2, 1.44, .06)
piece("Lid", 2.976, 4.5, 3.233, 1.478, .057, notch=True)
for key in keys:
    for side, m in plates.items():
        if side == "inside":
            continue
        tex = m.node_tree.nodes.get("Image Texture")
        prev = tex.image
        tex.image = bpy.data.images.load(str(sheets/key/(side+".png")))
        if prev:
            bpy.data.images.remove(prev)
    scene.render.filepath = str(sheets/key/"box.png")
    if key == "dragon":
        bpy.ops.wm.save_as_mainfile(filepath=str(sheets/"DeckBox.blend"))
    bpy.ops.render.render(write_still=True)
    print("Rendered", key, flush=True)
