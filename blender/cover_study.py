"""Compare two treatments of the same posed slate scene in Blender 5.3.

Run from the repository root with the usual Node dependencies installed.
    blender -b --factory-startup --threads 2 --python-exit-code 1 -P blender/cover_study.py -- --width 380
    blender -b --factory-startup --threads 2 --python-exit-code 1 -P blender/cover_study.py -- --subject overtime --width 610 --mode pair

At 100% zoom, read the pair from left to right at card widths 52, 110 and 300.
Check the sword tip against the paving and the glove against the cup. Inspect
the full plates and transparent edges for halos and lost markings.
"""
import argparse
from contextlib import chdir
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic
from unittest.mock import patch

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT / 'build' / 'approved' / 'studies'
TAKES = {'ashkarion': 8, 'overtime': 3}
SAMPLES = {380: 4, 610: 17}
FOCUS = {
    'ashkarion': {'head', 'jaw', 'sword', 'hand.R', 'hand.L'},
    'overtime': {'head', 'cup', 'hand.R'},
}


def gate():
    script = os.environ.get('MYTHOS_GATE')
    if script:
        subprocess.run([script], cwd=ROOT, check=True)


def mark_faces(actors, bones):
    """Use the rig weights in the imported shot. No mesh splits or pose edits."""
    marked = 0
    for obj in actors:
        groups = {g.index for g in obj.vertex_groups if g.name in bones}
        if not groups:
            continue
        mesh = obj.data
        selected = np.fromiter(
            (any(g.group in groups and g.weight >= .55 for g in v.groups) for v in mesh.vertices),
            dtype=bool, count=len(mesh.vertices))
        mask = np.fromiter((any(selected[i] for i in face.vertices) for face in mesh.polygons),
                           dtype=bool, count=len(mesh.polygons))
        marks = mesh.attributes.get('freestyle_face')
        if marks is None:
            marks = mesh.attributes.new('freestyle_face', 'BOOLEAN', 'FACE')
        marks.data.foreach_set('value', mask)
        mesh.update()
        marked += int(mask.sum())
    if not marked:
        raise RuntimeError('No faces matched the requested rig joints')
    print('STUDY focus faces', marked, flush=True)


def pressure(pen, peak, tip):
    pen.thickness = peak
    pen.caps = 'ROUND'
    taper = pen.thickness_modifiers.new('Brush pressure', type='ALONG_STROKE')
    taper.use = True
    taper.blend = 'MIX'
    taper.influence = 1.0
    taper.value_min, taper.value_max = peak * tip, peak
    taper.mapping = 'CURVE'
    taper.curve.initialize()
    points = taper.curve.curves[0].points
    points[0].location = (0, 0)
    points[1].location = (1, 0)
    points.new(.19, .89)
    points.new(.52, 1)
    points.new(.84, .69)
    taper.curve.update()


def brush(actors, key, width):
    from art import rgb
    mark_faces(actors, FOCUS[key])
    sets = bpy.context.view_layer.freestyle_settings.linesets
    body = sets['Main contours']
    focus = sets.new('Face and grip')
    focus.select_by_collection = True
    focus.collection = body.collection
    for lines in (body, focus):
        lines.show_render = lines.select_by_edge_types = lines.select_by_visibility = True
        lines.visibility = 'VISIBLE'
        lines.select_by_face_marks = True
        lines.face_mark_condition = 'ONE'
        lines.select_crease = lines.select_material_boundary = False
        lines.select_border = lines.select_silhouette = lines.select_external_contour = True
    body.face_mark_negation = 'EXCLUSIVE'
    focus.face_mark_negation = 'INCLUSIVE'
    body.linestyle.color = rgb('#1d1c33')[:3]
    body.linestyle.alpha = .78
    body.linestyle.use_length_min = True
    body.linestyle.length_min = width * .007
    pressure(body.linestyle, width * .0032, .38)
    focus.linestyle.color = rgb('#150f23')[:3]
    focus.linestyle.alpha = .94
    pressure(focus.linestyle, width * .0051, .23)


def fabric(actors):
    """Keep the stadium weave on cloth. Preserve the rim, crest and metal."""
    cloth_count = 0
    for mat in {s.material for obj in actors for s in obj.material_slots if s.material}:
        if not mat.name.startswith(('cloth', 'bone', 'skin')):
            continue
        tree = mat.node_tree
        p = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
        color = p.inputs['Base Color']
        normal = p.inputs['Normal']
        weave = color.links[0].from_node
        bump = normal.links[0].from_node
        if (weave.type != 'MIX_RGB' or bump.type != 'BUMP' or
                bump.inputs['Height'].links[0].from_node.type != 'TEX_VORONOI'):
            raise RuntimeError('Check the stadium weave on ' + mat.name)
        if not mat.name.startswith('cloth'):
            tree.links.new(weave.inputs[1].links[0].from_socket, color)
            tree.links.remove(normal.links[0])
            # stadium.cloth disconnected the original surface normal when adding its weave.
            previous = next((n for n in tree.nodes if n.type == 'BUMP' and n != bump
                             and not n.outputs[0].is_linked), None)
            if previous:
                tree.links.new(previous.outputs[0], normal)
            continue
        cloth_count += 1
        weave.inputs[0].default_value = .10
        bump.inputs['Strength'].default_value = .08
        p.inputs['Specular IOR Level'].default_value = .075
        # A broad band follows the folds. Only the original fabric carries the fine bump.
        rim_input = p.outputs[0].links[0].to_socket
        toon = tree.nodes.new('ShaderNodeBsdfToon')
        toon.component = 'DIFFUSE'
        toon.inputs['Size'].default_value = .60
        toon.inputs['Smooth'].default_value = .06
        tree.links.new(color.links[0].from_socket, toon.inputs['Color'])
        mix = tree.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value = .52
        tree.links.new(p.outputs[0], mix.inputs[1])
        tree.links.new(toon.outputs[0], mix.inputs[2])
        tree.links.new(mix.outputs[0], rim_input)
    if not cloth_count:
        raise RuntimeError('No fabric on Overtime')


def plates(scene, cast, name):
    from illustrations import shot
    gate()
    start = monotonic()
    shot.render(name)
    elapsed = monotonic() - start
    gate()
    start = monotonic()
    # Match shot.render's transparent pass, then restore everything for the next plate.
    keep = set(cast)
    hidden = [obj for obj in scene.objects if obj.type in {'MESH', 'CURVE', 'FONT', 'SURFACE', 'VOLUME'}
              and obj not in keep and obj.visible_camera]
    composite = scene.compositing_node_group
    samples = scene.cycles.samples
    transparent = scene.render.film_transparent
    try:
        for obj in hidden:
            obj.visible_camera = False
        scene.render.film_transparent = True
        scene.compositing_node_group = None
        scene.cycles.samples = min(samples, 6)
        shot.render(name + '-edge')
    finally:
        for obj in hidden:
            obj.visible_camera = True
        scene.render.film_transparent = transparent
        scene.compositing_node_group = composite
        scene.cycles.samples = samples
    print('STUDY', name, 'render seconds', round(elapsed + monotonic() - start, 2), flush=True)


# print-scene includes 15% transparent bleed on either side of the actual frame.
PAIR = """
import sharp from 'sharp';
sharp.concurrency(1);
const [out, ...files] = process.argv.slice(1);
let top = 10;
const layers = [];
for (const card of [52, 110, 300]) {
    const width = Math.round(card * 1.30);
    for (const [i, file] of files.entries()) {
        const input = await sharp(file).resize(width).png().toBuffer();
        layers.push({input, top, left: 205 + i * 410 - Math.round(width / 2)});
    }
    top += Math.ceil(card * 1.7576) + 10;
}
await sharp({create:{width:820, height:top, channels:3, background:'#151e33'}})
    .composite(layers).png().toFile(out);
"""


def proofs(work, subject, names):
    gate()
    env = os.environ.copy()
    env.pop('MYTHOS_GATE', None)
    env['MYTHOS_DRAFT_CUTS'] = str(ROOT / 'blender/illustrations/paint-cuts.json')
    env['MYTHOS_PRINT_DIR'] = str(work)
    subprocess.run(['node', ROOT / 'tools/print-scene.mjs', *names], cwd=work, env=env, check=True)
    if len(names) == 2:
        out = work / (subject + '-pair.png')
        subprocess.run(['node', '--input-type=module', '-e', PAIR, out,
                        *(work / (name + '.png') for name in names)], cwd=ROOT, check=True)
        print('STUDY comparison', out, flush=True)


def main(argv):
    parser = argparse.ArgumentParser(description='Compare slate ink with tapered contours and matte fabric.')
    parser.add_argument('--width', type=int, choices=SAMPLES, default=380)
    parser.add_argument('--subject', choices=(*TAKES, 'both'), default='both')
    parser.add_argument('--mode', choices=('pair', 'baseline', 'treatment'), default='pair')
    args = parser.parse_args(argv)
    work = STUDIES / str(args.width)
    work.mkdir(parents=True, exist_ok=True)
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(ROOT / 'blender'), str(ROOT / 'tools')]
    # Both the print tool and shot.py expect their own build/Atelier under the working directory.
    with chdir(work):
        import art
        from illustrations import caldera, overtime, shot, tone
    shot.output = work / 'build' / 'Atelier'
    shot.output.mkdir(parents=True, exist_ok=True)
    scenes = {'ashkarion': caldera.scenes['ashkarion'], 'overtime': overtime.scenes['overtime']}
    modes = ('baseline', 'treatment') if args.mode == 'pair' else (args.mode,)
    for key in TAKES if args.subject == 'both' else [args.subject]:
        gate()
        pose = TAKES[key]
        subject = f'{key}-{pose}'
        scene = shot.begin(subject + '-slate', args.width, SAMPLES[args.width], '#89bff0', .29)
        # art.ROOT still resolves the approved rigs. Only the unpack cache follows HERE.
        with patch.object(art, 'HERE', str(work / 'build')):
            cast = scenes[key](pose)
        if key == 'overtime':
            # Both takes need the same crop with the trophy and cape breaking the frame.
            scene.camera.data.lens *= 1.10
        tone.setting(cast, 'slate')
        shot.outline(cast)
        shot.sunlight()
        names = []
        for mode in modes:
            if mode == 'treatment':
                brush(cast, key, args.width)
                if key == 'overtime':
                    fabric(cast)
            names.append(subject + '-' + mode)
            plates(scene, cast, names[-1])
        proofs(work, subject, names)


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
