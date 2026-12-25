"""The three pictures of Trooper: the place, the power, the signature card. Amber dust, olive armour, one signal light."""
import math
import os
import shutil
import subprocess

from mathutils import Euler, Vector

import art as kit
import ui
from art import *
from art_ways import bend, coin, frame, freeze, on

ui.DECKS.update(ui.NEW)

UNPACK = """import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { dequantize } from '@gltf-transform/functions'; import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }), d = await io.read(process.argv[1]);
for (const e of d.getRoot().listExtensionsUsed()) if (/meshopt/.test(e.extensionName)) e.dispose(); await d.transform(dequantize()); await io.write(process.argv[2], d);"""


def place(deck, **kw):
    """stage(), also where Blender cannot open packed files: the ground is unpacked into build/plain first."""
    a, b = (os.path.join(r, 'assets', 'grounds', deck) for r in (kit.ROOT, os.path.join(kit.ROOT, 'build', 'plain')))
    if not os.path.exists(b + '/ground.glb') or os.path.getmtime(b + '/ground.glb') < os.path.getmtime(a + '/ground.glb'):
        os.makedirs(b, exist_ok=True); shutil.copy(a + '/sky.webp', b)
        subprocess.run(['node', '--input-type=module', '-e', UNPACK, os.path.abspath(a + '/ground.glb'), os.path.abspath(b + '/ground.glb')], check=True, cwd=kit.ROOT)
    kw.setdefault('keep', ('floor', 'land', 'prop', 'sway', 'crowd', 'pulse'))
    old, kit.ROOT = kit.ROOT, os.path.join(kit.ROOT, 'build', 'plain')
    try: return stage(deck, **kw)
    finally: kit.ROOT = old


def pod(at, r, tilt=(0, 0), hot=0.0):
    """A closed drop capsule on its way down, nose cap up, its shield glowing."""
    q = [(.02, -1.0), (.7, -.92), (1.05, -.7), (1.08, -.52), (.98, -.4), (1.0, .2), (.86, .9), (.6, 1.4), (.28, 1.68), (.02, 1.74)]
    m = [solid('#2c2a24', .5, .3, '#ff8a2a', hot), solid('#767c38', .5), solid('#f0b41c', .5)]
    root = link(bpy.data.objects.new('pod', None))
    for (a, b), k in (((0, 5), 0), ((4, 10), 1)):
        P = q[a:b]; n = 40
        V = [(x * math.cos(t), x * math.sin(t), z) for x, z in P for t in (TAU * i / n for i in range(n))]
        F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
        mesh(V, F, m[k], name='pod').parent = root
    ring = tube([(1.02 * math.cos(t), 1.02 * math.sin(t), .12) for t in (TAU * i / 48 for i in range(49))], .055, m[2]); ring.parent = root
    root.location, root.scale, root.rotation_euler = at, (r,) * 3, Euler((math.radians(tilt[0]), math.radians(tilt[1]), 0))
    return root


@art
def field_trooper():
    """Hallowed Ground: one shield bearer holds the pad; in the dust behind, capsules burn down and the dust itself stands up as a walking fortress."""
    place('trooper', sky=.85, dark=.95, at=(-7.5, 3, 0))
    GRADE.update(vignette=.35, bloom=.3)
    hero('pavisard', 'defend', .9, at=(-.62, -.35, 0), face=20, size=1.16, glow=1.0)
    hero('bastigon', 'idle', .4, at=(4.3, 28, -2.2), face=-6, size=4.3, glow=4.0, dark=.22, wear=0)
    camera((.35, -4.6, .75), (.25, 2, 1.75), lens=33, focus=(-.6, -.35, 1.2), f=6, roll=-2)
    frame(.05)
    for a, b, w in (((-5.4, 34, 28), (-2.0, 30, 15.2), 1.3), ((-14.6, 40, 30), (-10.6, 38, 19.4), 1.2)):
        sweep([a, tuple((Vector(a) + Vector(b)) / 2 + Vector((.3, 0, 0))), b], [.4, w * .8, w], '#fff0d0', 1.7, '#ffffff', seed=3)
    pod((-1.8, 30, 14.4), 1.15, (0, 18), 5); pod((-10.4, 38, 18.8), 1.0, (0, 18), 5)
    mist(.013, '#ffd9a0', lo=(-40, 11, -3), hi=(45, 26, 13), glow='#e8a860')
    lamp('SUN', (-7, -4, 7), '#fff0d4', 2.6, to=(0, 0, 0))
    lamp('AREA', (2.6, 2.4, 3.2), '#ffd08a', 5, to=(-.7, 0, 1.2), size=1.4)
    sparks(20, (-2, 0, .4), (3, 6, 3.6), '#ffe0a8', .009, 4, 1, seed=4, near=2.4)


@art
def way_trooper():
    """Never Alone: one sinks down before the sign, and the next has already come down out of the sky to stand over them."""
    place('trooper', sky=.45, dark=.75, at=(4, 8, 0))
    GRADE.update(vignette=.4, bloom=.32)
    c = coin('trooper', (.1, .25, 1.72), .86, face=-6, tilt=6, spin=0)
    b = freeze(hero('ordnar', 'defend', .8, at=(-1.55, -.3, -.95), face=44, size=.95, glow=.35))
    bend(b, 'spine', (1, 0, 0), 22); bend(b, 'head', (1, 0, 0), 24)
    hero('meteorn', 'attack', .95, at=(1.5, 1.35, .60), face=-22, size=1.05, glow=1.0)
    camera((-.2, -5.2, 1.0), (.05, 0, 2.05), lens=36, focus=(.1, -.1, 1.9), f=6, roll=-5)
    frame(.03)
    sweep([(3.6, 5, 8.5), (2.9, 3.4, 6), (2.0, 2, 3.6), (1.4, 1.4, 1.4)], [.6, 1.8, 2.6, 1.8], '#ffa030', 5.0, '#fff0c8', seed=2)
    halo((.6, 8, 3.4), 6, '#ffd090', .5, 1.5)
    lamp('SPOT', (3.4, 3.2, 7), '#ffd894', 20, to=(.9, .4, 2.2), size=.3, angle=45)
    lamp('AREA', (2.6, -3.6, 4), '#fff0dc', 2.8, to=(.6, 0, 2.2), size=1.5)
    lamp('AREA', (-4, -1.5, 2.6), '#8ab4d8', 2.4, to=(-1.3, 0, 1.2), size=1.6)
    sparks(24, (-1.5, 0, .4), (2.6, 2.4, 4.4), '#ffd080', .009, 6, 5, (-.4, 0, -1), .15, 5, near=2.4)
    mist(.006, '#e8c89a', hi=(20, 25, 12))


@art
def sign_trooper():
    """Fire from Orbit: a soldier has planted the beacon and stays with it; the pillar comes down on the two strongest behind."""
    place('trooper', sky=.26, dark=.5, at=(0, 6, 0))
    GRADE.update(vignette=.45, bloom=.36)
    h = hero('pavisard', 'defend', .9, at=(-.80, -.1, 0), face=38, size=1.06, glow=1.1)
    hero('gorrath', 'defend', .7, at=(.75, 4.7, 0), face=-14, size=1.0, dark=.35, glow=.2)
    hero('uppercroc', 'defend', .7, at=(2.75, 5.2, 0), face=22, size=1.0, dark=.35, glow=.2)
    camera((-.25, -4.3, .75), (.45, 2, 1.95), lens=33, focus=(-.7, 0, 1.4), f=6, roll=4)
    frame(.03)
    for w, p, col, sd in ((5.4, 1.1, '#ff9a2a', 1), (3.6, 2.0, '#ffb84a', 4), (1.9, 4.5, '#fff0c8', 9)): sweep([(1.8, 8.4, -9), (1.8, 8.4, 4), (1.8, 8.4, 17), (1.8, 8.4, 34)], w, col, p, seed=sd, streak=.35, alpha=.9)
    for r, w in ((2.9, .10), (4.2, .06)): ringwave((1.7, 8.4, .12), r, '#ffc050', w, 5, .1)
    rocks(26, (1.7, 8.0, .4), 3.4, .22, 1.2, seed=5)
    tube([(.62, .2, -.1), (.66, .2, .72)], .05, solid('#3a382e', .5, .4)); orb((.66, .2, .84), .10, '#ff9a30', 10, '#fff0c8'); halo((.66, .15, .84), .8, '#ffa040', 1.6)
    lamp('POINT', (.7, -.1, .9), '#ff9a3c', 2.0, size=.1)
    lamp('SPOT', (1.7, 7.2, 9), '#ffc870', 30, to=(1.7, 5.4, 0), size=.6, angle=60)
    lamp('AREA', (3.0, 3.0, 4.0), '#ffc070', 8, to=(-.8, 0, 1.5), size=1.6)
    lamp('AREA', (-3.4, -3, 2.6), '#b4c8e0', 5, to=(-.8, 0, 1.4), size=1.5)
    sparks(30, (-1, 2, .3), (4.4, 8, 5), '#ffd080', .012, 7, 4, (0, 0, 1), .3, 5, near=3)
    mist(.010, '#d8b488', hi=(20, 25, 12))
