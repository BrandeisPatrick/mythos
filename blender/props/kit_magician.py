"""What the props of this session share: rig, clips and paint come from the monsters' kit (forge.py, decks/magician.py); here they are packed small (one picture, no
relief, no vertex colours) and drawn as a sheet."""
import json
import os
import subprocess
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', 'decks')]
from magician import *

PACK = """import fs from 'node:fs'; import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dedup, prune, weld, resample, textureCompress, meshopt } from '@gltf-transform/functions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import sharp from 'sharp';
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]); const [f, out, size, drop] = process.argv.slice(1), io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }), d = await io.read(f);
for (const m of d.getRoot().listMaterials()) m.setNormalTexture(null); let n = 0; for (const m of d.getRoot().listMeshes()) for (const p of m.listPrimitives()) { p.setAttribute('COLOR_0', null); p.setAttribute('TANGENT', null); n += p.getIndices().getCount() / 3; }
for (const a of d.getRoot().listAnimations()) if (a.getName() === drop) a.dispose();
await d.transform(dedup(), resample(), weld(), prune(), textureCompress({ encoder: sharp, targetFormat: 'webp', quality: 86, resize: [+size, +size] }), meshopt({ encoder: MeshoptEncoder, level: 'high' })); await io.write(out, d);
console.log(out.split('/').at(-1), n, 'triangles', Math.round(fs.statSync(out).size / 1024), 'KB', d.getRoot().listSkins()[0].listJoints().length, 'bones', d.getRoot().listAnimations().map((a) => a.getName()).join(' '), d.getRoot().listTextures().length, 'pictures');"""


def prop(name, budget):
    m = Book(name, name, level=4, atk=0, defense=0, role='small', range='melee', accent='#c39cff', lore=''); m.budget = budget
    return m


def ship(m, size, steps, small, at=None, zoom=1.0, near=1.0):
    m_idle = 'idle' not in m.clips
    if m_idle:                                                               # the kit and the sheet want one; the game's file does without
        m.move('idle', 2, {0: {}, 2: {}}, None, (), loop=True)
    """Builds, packs to assets/props and draws the sheet. steps: [(clip, frame) x 4]; small: height of the last picture in pixels."""
    w = os.path.join(ROOT, 'build', 'props', m.slug); os.makedirs(w, exist_ok=True); sys.argv = [sys.argv[0], '--out=' + w, f'--texture={2 * size}', '--nocard']
    m.finish(ao=.5, ao_tint='#1a1030', soft=0)
    raw, out = os.path.join(w, m.slug + '.glb'), os.path.join(ROOT, 'assets', 'props', m.slug + '.glb'); os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run(['node', '--input-type=module', '-e', PACK, raw, out, str(size), 'idle' if m_idle else '-'], check=True, cwd=ROOT)
    subprocess.run(['node', '--input-type=module', '-e', PACK, raw, raw, str(size), '-'], check=True, cwd=ROOT, stdout=subprocess.DEVNULL)     # the sheet shows it packed, as the game will
    from PIL import Image
    P = []
    jobs = [(y, i, c, f) for y in (0, 180) for i, (c, f) in enumerate(steps)]
    for k in range(0, len(jobs), 4):
        R = [subprocess.Popen(['node', 'tools/sheet.mjs', m.slug, c, 'dir=/build/props', f'frames={f}', f'yaw={y + 20}', 'pitch=45', f'zoom={near}', 'cols=1', 'cell=480', *([f'at={at}'] if at else []), f'out={w}/s_{y}_{i}.png'], cwd=ROOT, stdout=subprocess.DEVNULL) for y, i, c, f in jobs[k:k + 4]]
        [r.wait() for r in R]
    o = Image.new('RGB', (480 * 4 + 300, 960), '#8e95a8')
    for y, i, c, f in jobs:
        x = Image.open(f'{w}/s_{y}_{i}.png').convert('RGB'); o.paste(x, (480 * i, 480 * (y > 0)))
        if (y, i) == (0, 1 if len({c for c, _ in steps}) > 1 else 2):
            k = small / 480 * zoom; q = x.resize((round(480 * k), round(480 * k)), Image.LANCZOS); o.paste(q, (1920 + (300 - q.width) // 2, (480 - q.height) // 2)); q = Image.open(f'{w}/s_180_{i}.png').convert('RGB').resize(q.size, Image.LANCZOS); o.paste(q, (1920 + (300 - q.width) // 2, 480 + (480 - q.height) // 2))
    o.save(os.path.join(HERE, m.slug + '_sheet.webp'), quality=84, method=6); print('sheet', o.size)
