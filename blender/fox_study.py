"""Private camera studies for Kohakura, Ninefold Dusk.

    blender -b --factory-startup --threads 2 --python-exit-code 1 -P blender/fox_study.py -- --width 380
    blender -b --factory-startup --threads 2 --python-exit-code 1 -P blender/fox_study.py -- --pose tile --width 610

Compare baseline, tile and ridge from left to right at 100% zoom. Count the
nine cream tips and four paws. Check the bell, lifted edge and lantern light.
"""
import argparse
from contextlib import chdir
from itertools import combinations
from math import atan, atan2, cos, degrees, sin, tau
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import bpy
from mathutils import Vector
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / 'blender'), str(ROOT / 'tools')]
from cover_study import STUDIES, SAMPLES, gate, plates, proofs

POSES = ('baseline', 'tile', 'ridge')
PAWS = ('f4.L', 'f4.R', 'b4.L', 'b4.R')


def direct(low):
    from illustrations import wilds_shadow as stage
    from illustrations.shot import joint, turn
    from illustrations.cast import reach

    # Start at the same instant and with the same joint adjustments as dusk(6).
    fox = stage.actor('kohakura', 'summon', 56, 17,
                      angles=[('neck', -8, 7, -17 * .31), ('head', 12, 0, -17 * .31),
                              ('f1.L', 11, -6, -7), ('ear.R', 11, -7, 6)])
    for i in range(9):
        turn(fox, f't{i}_2', y=(i - 4) * .711, z=(4 - i) * 1.321)
    turn(fox, 'neck', x=6, y=-7, z=6)
    if low:
        turn(fox, 'head', x=4, z=-7)
        # Raise the three outer tips clear of the ear nearest the lens.
        for i in (6, 7, 8):
            turn(fox, f't{i}_2', y=-4 * (i - 5))
    else:
        turn(fox, 'neck', x=-7, z=6)
        turn(fox, 'head', x=-16, z=13)
        turn(fox, 'ear.L', x=-8, z=11)
    # Move the wrist through the elbow. The paw keeps its world orientation.
    delta = Vector((.08, -.32, .16) if low else (.19, -.20, .105))
    reach(fox, ['f1.L', 'f2.L', 'f3.L'], joint(fox, 'f3.L') + delta)
    return fox


def anchors(fox):
    from illustrations.shot import joint, vertices
    from illustrations.studio import attachment

    tips = [joint(fox, f't{i}_4', 1) for i in range(9)]
    feet = [attachment(fox, name, .16) for name in PAWS]
    paws = [Vector(p[p[:, 2].argmin()]) for p in feet]
    # The bell is the only metal on this rig. It travels with the chest.
    bell_points, band = [], []
    for obj, coords in vertices(fox):
        metal = {i for i, m in enumerate(obj.data.materials) if m and m.name.startswith('metal')}
        ids = {i for f in obj.data.polygons if f.material_index in metal for i in f.vertices}
        if ids:
            bell_points.append(coords[list(ids)])
        # The collar uses a fixed 45/55 blend of chest and neck weights.
        chest = obj.vertex_groups['chest'].index
        neck = obj.vertex_groups['neck'].index
        for vertex in obj.data.vertices:
            weights = {g.group: g.weight for g in vertex.groups}
            if abs(weights.get(chest, 0) - .45) < .02 and abs(weights.get(neck, 0) - .55) < .02:
                band.append(coords[vertex.index])
    metal = np.vstack(bell_points)
    bell = Vector((metal.min(axis=0) + metal.max(axis=0)) * .5)
    stud = min((Vector(v) for v in band), key=lambda v: (v - bell).length)
    return tips, paws, feet[0], bell, stud


def hidden_marks(cam, fox, tips, paws, bell):
    """Count earlier intersections with the body along each camera ray."""
    graph = bpy.context.evaluated_depsgraph_get()
    hidden = 0
    for point in [*tips, *paws, bell]:
        ray = point - cam.location
        hit, location, _, _, obj, _ = bpy.context.scene.ray_cast(graph, cam.location, ray.normalized())
        slack = .12 if point is bell else .23
        if hit and obj.original in fox['body'] and (location - cam.location).length < ray.length - slack:
            hidden += 1
    return hidden


def choose_camera(fox, tips, paws, bell, low):
    from illustrations.shot import joint, project, refresh
    from illustrations.studio import framing

    head = joint(fox, 'head', .45)
    muzzle = joint(fox, 'jaw', 1)
    ears = [joint(fox, 'ear.' + side, 1) for side in ('L', 'R')]
    candidates = []
    for angle in ((-12, -7, -18) if low else (49, 44, 54)):
        rise = -14 if low else 41
        for step in range(3 if low else 1):
            cam = framing([fox], 1.082, 1.365, rise, 4 if low else 19, 36 if low else 46,
                          x=-.026 if low else .046, y=.071, look=head, stop=4.0, yaw=angle)
            # Approach the wet roof without putting the camera below the eaves.
            if not low or abs(cam.location.z - .85) < .08 or step == 2:
                break
            distance = (cam.location - head).length
            rise -= degrees(atan2(cam.location.z - .85, distance))
            bpy.data.objects.remove(cam, do_unlink=True)
        tails = [project(p) for p in tips]
        toes = [project(p) for p in paws]
        face = [project(p) for p in (head, muzzle, bell, *ears)]
        tip_gap = min((a - b).length for a, b in combinations(tails, 2))
        foot_gap = min((a - b).length for a, b in combinations(toes, 2))
        ear_gap = min((a - b).length for a in tails for b in face)
        clearance = min(min(.446 - abs(p.x), .659 - abs(p.y)) for p in toes + face)
        hidden = hidden_marks(cam, fox, tips, paws, bell)
        score = (min(.113, tip_gap) + min(.097, foot_gap) + min(.11, ear_gap) - .15 * hidden
                 + 3 * min(.012, clearance) - .18 * abs(abs(face[0].x) - .235))
        if low and cam.location.z < .40:
            score -= 5
        candidates.append((score, cam, angle, tip_gap, foot_gap, clearance, hidden))
    _, best, angle, tips_gap, paws_gap, margin, hidden = max(candidates, key=lambda c: c[0])
    bpy.context.scene.camera = best
    for _, cam, *_ in candidates:
        if cam != best:
            bpy.data.objects.remove(cam, do_unlink=True)
    refresh()
    print(f'FOX yaw {angle}, camera height {best.location.z:.2f}, projected tip gap {tips_gap:.3f}, '
          f'paw gap {paws_gap:.3f}, face and foot margin {margin:.3f}, hidden landmarks {hidden}', flush=True)
    return best


def wet_roof(paws, lifted, low):
    from illustrations import wilds_shadow as stage

    pine, _ = stage.rooftops(3.67 if low else 2.42, 110, rows=2)
    slate = stage.patina('Wet blue slate', '#1b2338', '#405572', 5, .28, .27, (.74, 4.1, 1.2), .008)
    base = float(np.median([p.z for p in paws[1:]]))
    # Fit the top plane to the lowest point of the actual tilted sole.
    slope = max(.12, min(.52, (paws[0].z - base) / .53))
    contact = Vector(lifted[np.argmin(lifted[:, 2] + slope * lifted[:, 1])])
    hinge = contact.y + (contact.z - base) / slope
    dx, dy, thickness = .563, .88, .072
    x, y = contact.x, hinge - dy / 2
    bottom = -2 if low else -1
    top = 4 if low else 3
    for i in range(-7, 8):
        for j in range(bottom, top + 1):
            if i == 0 and j == 0:
                continue
            stage.block((x + i * dx, y + j * dy, base - thickness / 2),
                        (dx - .012, dy - .017, thickness), slate, .011, 'Slate')
    n = Vector((0, slope, 1)).normalized()
    mid = Vector((x, y, base + dy * slope / 2)) - n * thickness / 2
    stage.block(mid, (dx - .018, (dy - .018) / n.z, thickness), slate, .012,
                'Tile under the lifted paw', (-degrees(atan(slope)), 0, 0))
    edge = y + (bottom - .5) * dy
    stage.block((x, y + (bottom + top) * dy / 2, base - .149),
                (15 * dx, dy * (top - bottom + 1), .149), pine, .008, 'Roof bed')
    stage.beam((x - 4.31, edge, base - .12), (x + 4.31, edge, base - .12), (.13, .22), pine, .02)
    if not low:
        # The neighbouring roof sits a storey below the exposed diagonal eave.
        for i in range(-9, 10):
            stage.block((.61 * i, edge - 2, base - 2.2), (.598, 6, .12), slate, .018,
                        'Lower eave', (18, 0, 0))
    print(f'FOX paw lift {contact.z - base:.3f}, tile slope {degrees(atan(slope)):.1f}', flush=True)
    return base


def last_light(cam, paw, floor):
    from illustrations import wilds_shadow as stage
    from illustrations.shot import project

    # Leave the lantern across from the muzzle, with its ember low in the paper.
    scale = .74
    pos = Vector((paw.x, paw.y + .67, floor + scale * .428))
    axis = cam.matrix_world.col[2].xyz
    across = Vector((-axis.y, axis.x, 0)).normalized()
    pos += across * ((-.305 - project(pos).x) / (project(pos + across).x - project(pos).x))
    brass = stage.metal('#75553a')
    shell = stage.detail(stage.lantern(pos, scale, 0, brass))
    mat = shell.data.materials[0]
    tree, new, link = stage.nodes(mat)
    shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = stage.rgb('#693629')
    cut = new('ShaderNodeSeparateXYZ')
    link(new('ShaderNodeTexCoord').outputs['Generated'], cut.inputs[0])
    flame = new('ShaderNodeValToRGB')
    a, b = flame.color_ramp.elements
    a.color, b.color = stage.rgb('#ff9b3b'), stage.rgb('#000000')
    a.position, b.position = .08, .56
    link(cut.outputs['Z'], flame.inputs[0])
    link(flame.outputs[0], shader.inputs['Emission Color'])
    shader.inputs['Emission Strength'].default_value = 4.35
    stage.detail(stage.lamp('POINT', pos + Vector((0, -.26, -.14)), '#ff8c43', .065, size=.12))
    wick = pos + Vector((0, 0, .43 * scale))
    stage.tube([wick, wick + Vector((.018, 0, .12)), wick + Vector((.11, .018, .25)),
                wick + Vector((.25, .035, .32))], [.009, .016, .012, .001],
               stage.shine('#bbc9dd', .75, .24), 6).visible_shadow = False
    # A thin film of water catches the actual lantern in the camera reflection.
    mirror = pos.copy()
    mirror.z = 2 * floor - pos.z
    center = cam.location.lerp(mirror, (cam.location.z - floor) / (cam.location.z - mirror.z))
    center.z = floor + .003
    vertices = []
    for i in range(48):
        t = tau * i / 48
        r = 1 + .09 * sin(5 * t) + .055 * sin(9 * t)
        vertices.append(center + Vector((.54 * r * cos(t), .72 * r * sin(t), 0)))
    stage.mesh(vertices, [tuple(range(len(vertices)))], stage.solid('#243346', .092, .61),
               False, 'Still water')
    print('FOX reflected lantern', project(center), flush=True)


def stage_fox(low):
    from illustrations import wilds_shadow as stage
    from illustrations.shot import joint

    fox = direct(low)
    tips, paws, lifted, bell, stud = anchors(fox)
    cam = choose_camera(fox, tips, paws, bell, low)
    base = wet_roof(paws, lifted, low)
    if low:
        last_light(cam, paws[0], base)
    # Keep the existing brass bell and show the small ring that carries it.
    direction = (stud - bell).normalized()
    radius = max(.033, ((stud - bell).length - .072) / 2)
    center = stud - direction * radius
    ring = stage.hoop(center, radius, .010, stage.metal('#bb8b45'), n=16)
    view = cam.location - center
    normal = view - direction * view.dot(direction)
    ring.rotation_euler = normal.to_track_quat('Z', 'Y').to_euler()
    stage.detail(ring)
    head = joint(fox, 'head')
    key = Vector((-3.7, -3.3, 3.45) if low else (4.7, -1.8, 2.56))
    stage.detail(stage.lamp('AREA', head + key, '#d0e6ff' if low else '#ffe0b8',
                            12.7 if low else 11.6, to=head, size=1.18 if low else .85))
    bpy.context.scene.view_settings.exposure = -.53
    return stage.bodies(fox) + [ring]


def main(argv):
    parser = argparse.ArgumentParser(description='Kohakura at the last light of the Night Parade.')
    parser.add_argument('--width', type=int, choices=SAMPLES, default=380)
    parser.add_argument('--pose', choices=(*POSES, 'all'), default='all')
    args = parser.parse_args(argv)
    work = STUDIES / 'fox' / str(args.width)
    work.mkdir(parents=True, exist_ok=True)
    with chdir(work):
        import art
        from illustrations import wilds_shadow, shot, tone
    shot.output = work / 'build' / 'Atelier'
    shot.output.mkdir(parents=True, exist_ok=True)
    names = []
    for pose in POSES if args.pose == 'all' else (args.pose,):
        gate()
        name = 'kohakura-6-' + pose
        scene = shot.begin(name, args.width, SAMPLES[args.width], '#89bff0', .29)
        with patch.object(art, 'HERE', str(work / 'build')):
            actors = wilds_shadow.dusk(6) if pose == 'baseline' else stage_fox(pose == 'tile')
        tone.setting(actors, 'slate')
        shot.outline(actors)
        shot.sunlight()
        plates(scene, actors, name)
        names.append(name)
    proofs(work, 'kohakura-6', names)
    if len(names) == 3:
        gate()
        subprocess.run(['node', '--input-type=module', '-e', SHEET, work / 'kohakura-6-comparison.png',
                        *(work / (name + '.png') for name in names)], cwd=ROOT, check=True)


SHEET = """
import sharp from 'sharp';
sharp.concurrency(1);
const [out, ...files] = process.argv.slice(1);
const layers = [];
let top = 10;
for (const card of [52, 110, 300]) {
    const width = Math.round(card * 1.30);
    for (const [i, file] of files.entries()) {
        const input = await sharp(file).resize(width).png().toBuffer();
        layers.push({input, top, left: 205 + i * 410 - Math.round(width / 2)});
    }
    top += Math.ceil(card * 1.7576) + 10;
}
await sharp({create:{width:1230, height:top, channels:3, background:'#151e33'}})
    .composite(layers).png().toFile(out);
"""


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
