"""What the two things from the sea share (deed_pit.py, relic_fish.py): a small rig from the forge without the rules for monsters, the light file for the game, and the sheet.
    /opt/blender-venv/bin/python blender/props/<name>.py           -> assets/props/<name>.glb and blender/props/<name>_sheet.webp      (try: only the sheet, in build/props)
Blender: x right, y away from the owner, z up; in the file z looks to the owner and y is up."""
import json
import math
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'decks')]
import forge  # noqa: E402
from forge import Geo, Monster, ball, lathe, mix, ring, smoothstep, spline, tube  # noqa: E402,F401

A = lambda *p: np.array(p, float)

PACK = """import fs from 'node:fs'; import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, resample, weld, textureCompress, meshopt } from '@gltf-transform/functions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import sharp from 'sharp';
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]); const [from, to, size] = process.argv.slice(1), n = +size;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }), doc = await io.read(from);
for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) for (const k of p.listSemantics()) if (/^(COLOR_|_)/.test(k)) p.setAttribute(k, null);
await doc.transform(dedup(), resample(), weld(), prune({ keepLeaves: true }), textureCompress({ encoder: sharp, targetFormat: 'webp', slots: /^(?!normal).*/, quality: 86, resize: [n, n] }),
  textureCompress({ encoder: sharp, targetFormat: 'webp', slots: /^normal/, quality: 78, resize: [n / 2, n / 2] }), meshopt({ encoder: MeshoptEncoder, level: 'high' }));
fs.writeFileSync(to, await io.writeBinary(doc)); const t = doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives()).reduce((s, p) => s + p.getIndices().getCount() / 3, 0);
console.log(to.split('/').pop(), Math.round(fs.statSync(to).size / 1000), 'kB,', t, 'triangles, joints', doc.getRoot().listSkins().map((s) => s.listJoints().length).join(), doc.getRoot().listAnimations().map((a) => a.getName() + ' ' + Math.max(...a.listSamplers().map((s) => s.getInput().getMax([])[0])).toFixed(2)).join(', '));"""


class Prop(Monster):
    def __init__(s, slug, name, fps=30, **info):
        forge.FPS = fps
        super().__init__(slug, name, **info)

    def _report(s, body, fx):
        first = next(iter(s.clips))
        s.clips.setdefault('idle', s.clips[first])
        out = super()._report(body, fx)
        out['_warn'] = [w for w in out['_warn'] if 'clip' not in w and 'needs' not in w and 'below' not in w]
        return out

    def done(s, size, shots, small, at, zoom, ao_dist=.3, box=None):
        """shots: [(clip, second)] the steps for the sheet; small: pixels of the real size; at, zoom: where the camera of the sheet looks; box: half the size of what moves, when nothing of it is seen at the beginning."""
        from PIL import Image, ImageDraw
        work = os.path.join(ROOT, 'build', 'props', s.slug)
        s.finish(ao=.45, ao_tint='#0a1a3a', ao_dist=ao_dist, soft=1, out=work, texture=size)
        base = os.path.join(work, s.slug)
        import bpy
        o = next(o for o in bpy.data.objects if o.name.startswith(s.slug + '_body'))
        for clip, c in s.clips.items():         # how much room it takes in each clip
            B = []
            for f in range(0, c['length'] + 1, 3):
                s.pose(clip, max(f, .001) if f else 1)
                e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
                co = np.empty(len(e.data.vertices) * 3)
                e.data.vertices.foreach_get('co', co)
                B += [co.reshape(-1, 3).min(0), co.reshape(-1, 3).max(0)]
            print('ROOM', clip, np.min(B, 0).round(2), np.max(B, 0).round(2))
        if box:
            j = json.load(open(base + '.json'))
            j['min'], j['max'] = [-box, -box, 0], [box, box, 2 * box]
            json.dump(j, open(base + '.json', 'w'))
        target = base + '_web.glb' if 'try' in sys.argv else os.path.join(ROOT, 'assets', 'props', s.slug + '.glb')
        subprocess.run(['node', '--input-type=module', '-e', PACK, base + '.glb', target, str(size)], check=True, cwd=ROOT)
        if target != base + '_web.glb':
            open(base + '_web.glb', 'wb').write(open(target, 'rb').read())
        n, C = len(shots), 420
        sheet, jobs = Image.new('RGB', (C * n, C * 2 + 300), '#8d93a6'), []
        for row, yaw in enumerate((0, 180)):
            for i, (clip, sec) in enumerate(shots):
                f = f'{base}_{row}{i}.png'
                jobs.append((f, row, i, ['node', 'tools/sheet.mjs', s.slug, clip, 'dir=/build/props', 'web=1', f'frames={sec * 30}', f'yaw={yaw}', 'pitch=45', 'cols=1', f'cell={C}', f'zoom={zoom}', 'at=' + ','.join(map(str, at)), f'out={f}']))
        for k in range(0, len(jobs), 3):
            for p in [subprocess.Popen(j[3], cwd=ROOT, stdout=subprocess.DEVNULL) for j in jobs[k:k + 3]]:
                if p.wait():
                    raise SystemExit('the sheet failed')
        d = ImageDraw.Draw(sheet)
        for f, row, i, _ in jobs:
            im = Image.open(f).convert('RGB')
            sheet.paste(im, (i * C, row * C))
            d.rectangle((i * C, row * C, i * C + 200, row * C + 24), fill='#333a4e')
            d.text((i * C + 8, row * C + 7), f'{shots[i][0]} {shots[i][1]:.2f} s   ' + ('front' if row == 0 else 'behind'), fill='white')
            if row == 0:
                k = round(C * small[1])
                sheet.paste(im.resize((k, k), Image.LANCZOS), (i * C + (C - k) // 2, C * 2 + (300 - k) // 2))
        out = os.path.join(HERE if 'try' not in sys.argv else work, s.slug + '_sheet.webp')
        sheet.save(out, quality=84)
        print(out)


def key(fr, *rows):
    """[(frame, value)] -> value at a frame, smooth and never past its points."""
    from shark import pchip
    return float(pchip([r[0] for r in rows], [r[1] for r in rows], fr))
