"""Graveyards: a small sculpture for each deck, into which its fallen cards fly (game/graves.js brings it to life).

  /opt/blender-venv/bin/python blender/grave.py <deck> draft   # shape and colours in a minute: build/graves/<deck>.png
  /opt/blender-venv/bin/python blender/grave.py <deck>         # baked: assets/graves/<deck>.glb, packed by tools/graves.mjs

A deck is build() -> Grave in blender/graves/<deck>.py. All of them share one grammar, so that a player always finds the place:
  the plan   seen from above it is a tombstone lying on the table: a round end away from the owner, a straight edge towards him (arch)
  the mouth  an opening round C that glows in the deck's light (G.pool); the game draws what is inside
  the sign   a small tombstone with a star in it, on the front edge (G.sign)
Axes: x right, y away from the owner, z up, metres. At most 2.5 wide, 2.9 deep, 1.5 high and 7,000 triangles.

Parts are forge shapes with vertex colours and one of the surfaces below. Everything goes into one set of pictures: colour with the
light of an open sky in it, normals, roughness and metal, and a picture of the mouth's own light on its surroundings, which the game
turns up with the number of the fallen.
What moves is a node: G.node(name, at, ...) with how it moves, in Blender's axes:
  turn=(x, y, z, degrees) move=(x, y, z) size=k   its way when the mouth shuts on a card
  spin=(x, y, z, degrees a second)  sway=(x, y, z, degrees, seconds)  bob=(metres, seconds)   what it does all the time
  lift=(x, y, z)  how it makes way for a card that is on its way
  hop=(metres, times)  what it does when a card has landed.  late=0..1 it follows the others
  ring=n: n copies turned round the axis through C.  clear=True: hidden or turned away at rest, it is lit once more as it lies when shut.
"""
import importlib
import json
import math
import os
import subprocess
import sys
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forge  # noqa: E402
from forge import Geo, _stitch, ball, block, extrude, fuse, lathe, leaf, loft, mix, plate, rgb, ring, smoothstep, spline, tube  # noqa: E402,F401

t0 = time.time()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T, C = 2 * math.pi, (0.0, 0.18)  # the middle of the mouth
Y = lambda q: [q[0], q[2], -q[1], *q[3:]]  # to the game's axes

SURFACE = dict(  # rough, metal, how much the colour varies, size of the pattern, relief, light edges, pattern
    stone=(.74, 0, .34, 2.6, .30, .30, None), marble=(.26, 0, .10, 1.7, .02, .16, 'veins'), sand=(.85, 0, .24, 3.2, .30, .22, 'layers'), slate=(.45, 0, .22, 2.2, .14, .34, None),
    metal=(.30, .74, .16, 3.0, .05, .40, None), dull=(.52, .7, .30, 4.0, .14, .45, None), satin=(.42, 0, .10, 2.0, .02, .22, None), gloss=(.16, 0, .06, 1.6, .01, .14, None),
    horn=(.24, 0, .20, 5.0, .06, .12, 'grain'), bone=(.50, 0, .22, 5.0, .12, .16, 'grain'), wood=(.74, 0, .42, 7.0, .42, .20, 'grain'), scale=(.40, 0, .16, 4.0, .34, .10, 'scales'),
    pearl=(.20, 0, .06, 2.0, .01, .10, None), moss=(.95, 0, .50, 9.0, .55, .0, None), soft=(.62, 0, .12, 2.4, .05, .12, None), lava=(.70, 0, .30, 2.4, .40, .20, 'cracks'), paper=(.8, 0, .10, 6., .06, .0, None))


import warnings  # noqa: E402
warnings.simplefilter('ignore')
def nodes(m): m.use_nodes = True; nt = m.node_tree; return nt, nt.nodes.new, nt.links.new


def surface(name):
    """A material whose colour, roughness, metal, normal and own light can be asked for one by one: m['c'] and so on name the nodes."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    kind, _, how = name.partition(':'); m = bpy.data.materials.new(name); nt, N, L = nodes(m); X = lambda o: forge._X(nt, o)
    ca = N('ShaderNodeVertexColor'); ca.layer_name = 'Color'; ca.name = 'vertex'
    if kind == 'glow':
        m['power'] = float(how or 1); return m
    rough, metal, var, size, relief, edge, pat = SURFACE[kind]; p = forge._Pat(nt, 1.0); q = p.noise(size, 4); f = p.noise(size * 5, 3)
    v = (q - .5) * var * 1.6 + (f - .5) * var * .7 + 1.0; h = q * .6 + f * .25; glow = None
    if pat == 'grain': g = p.noise(size * 2.2, 4, (1, 1, .12)); v = v + (g - .5) * var * 2.2; h = g
    if pat == 'layers': g = (p.z * 26 + q * 5).sin(); v = v + g * .07; h = h + g * .12
    if pat == 'veins':
        a = (p.noise(size, 7, (1, 1.6, 1)) - .5).abs(); v = v - a.step(.022, .0) * .22 - a.step(.10, .0) * .08
    if pat == 'scales':
        e, _ = p.cells(9, 'DISTANCE_TO_EDGE', (1, 1, .7)); h = e.step(0, .2); v = v * (.72 + .36 * h)
    if pat == 'cracks':
        e, _ = p.cells(size, 'DISTANCE_TO_EDGE', wobble=.35, wscale=2.2); k = e.step(.050, .010); v = v * (.45 + .75 * e.step(0, .16)); h = e.step(0, .12) + f * .3; glow = k * (q - .30).step(0, .16)
    geo, bev = N('ShaderNodeNewGeometry'), N('ShaderNodeBevel'); bev.samples = 5; bev.inputs['Radius'].default_value = .035
    d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(bev.outputs[0], d.inputs[0]); L(geo.outputs['Normal'], d.inputs[1]); wear = X(d.outputs['Value']).step(.985, .80) * edge
    s = N('ShaderNodeVectorMath'); s.operation = 'SCALE'; L(ca.outputs['Color'], s.inputs[0]); L((v.max(.05)).o, s.inputs['Scale'])
    w = N('ShaderNodeMix'); w.data_type = 'RGBA'; L(wear.o, w.inputs[0]); L(s.outputs[0], w.inputs[6]); w.name = 'colour'
    lift = N('ShaderNodeVectorMath'); lift.operation = 'MULTIPLY_ADD'; L(s.outputs[0], lift.inputs[0]); lift.inputs[1].default_value = (1.5,) * 3; lift.inputs[2].default_value = (.10,) * 3; L(lift.outputs[0], w.inputs[7])
    r = N('ShaderNodeCombineColor'); r.name = 'rough'; L((X(p.noise(size * 1.7, 3).o) * .24 + (rough - .12)).o, r.inputs[1]); r.inputs[2].default_value = metal
    b = N('ShaderNodeBump'); b.name = 'normal'; b.inputs['Strength'].default_value = min(1, relief * 2); b.inputs['Distance'].default_value = .03; L(h.o, b.inputs['Height'])
    bv = N('ShaderNodeBevel'); bv.samples = 6; bv.inputs['Radius'].default_value = .018; L(bv.outputs[0], b.inputs['Normal'])
    if glow: e = N('ShaderNodeVectorMath'); e.operation = 'SCALE'; e.name = 'own'; e.inputs[0].default_value = rgb('#' + how); L((glow * 3.2).o, e.inputs['Scale'])
    return m


# ------------------------------------------------------------------ shapes everybody uses
def arch(k=0.0, n=22, r=1.18, front=-1.4, rc=.26):
    """The common plan, moved in by k metres, anticlockwise from the right front corner."""
    a = np.linspace(0, math.pi, n); R = r - k; c = max(rc - k, .03); y = front + k
    side = [(R, y + c + (C[1] - y - c) * t) for t in (.25, .5, .75)]
    corner = lambda s: [(s * (R - c) + s * c * math.cos(t), y + c - c * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 6)]
    edge = [(-(R - c) + 2 * (R - c) * t, y) for t in np.linspace(0, 1, 6)[1:-1]]
    return np.array(corner(1) + side + [(R * math.cos(t), C[1] + R * math.sin(t)) for t in a] + [(-x, q) for x, q in side[::-1]] + corner(-1)[::-1] + edge)


def slab(rows, hole=None, **kw):
    """A base on the common plan. rows: (moved in by, height) from the ground up; hole: the radius it leaves open round C, 0 for a band without a floor."""
    rings = [np.c_[arch(k, **kw), np.full(len(arch(k, **kw)), z)] for k, z in rows]
    if hole:
        P = rings[-1]; d = P[:, :2] - C; a = np.arctan2(d[:, 1], d[:, 0]); rings.append(np.c_[C[0] + hole * np.cos(a), C[1] + hole * np.sin(a), P[:, 2]])
    return _stitch(rings, hole is None, 40)
STEP = [(0, 0), (0, .07), (.012, .10), (.04, .12)]  # the low step all of them stand on


def turned(prof, seg=36, res=1, at=None, sharp=40, wave=None):
    """A lathe round the mouth. wave(angle, z) scales the radius."""
    pr = spline(prof, res) if res > 1 else np.asarray(prof, float); a = np.linspace(0, T, seg, endpoint=False); x, y = at or C; rings = []
    for r, z in pr: q = r * (wave(a, z) if wave else np.ones(seg)); rings.append(np.array([[x, y, z]]) if r < 1e-5 else np.stack([x + q * np.cos(a), y + q * np.sin(a), np.full(seg, z)], 1))
    g = _stitch(rings, False, sharp)
    return g


def on(r, deg, z=0.0, c=C): a = math.radians(deg); return (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z)
def around(g, deg, c=C): a = math.radians(deg); g = g.copy(); x, y = g.v[:, 0] - c[0], g.v[:, 1] - c[1]; g.v[:, 0], g.v[:, 1] = c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a); return g


# ------------------------------------------------------------------ a graveyard
class Grave:
    def __init__(s, deck, light):
        """light: the colour of the mouth."""
        s.deck, s.light, s.parts, s.nodes, s.mouth, s.lamp = deck, light, [], {}, None, 1.0

    def add(s, geo, kind, node=None):
        geo.mat = kind; s.parts.append((geo, node)); return geo

    def node(s, name, at=(*C, 0), ring=0, parent=None, clear=False, **how):
        for k in ('turn', 'move', 'lift', 'spin', 'sway'):
            if k in how: how[k] = Y(how[k])
        s.nodes[name] = dict(at=at, ring=ring, parent=parent, clear=clear, how=how); return name

    def pool(s, z, r=None, outline=None, node=None, rings=1):
        """What the game paints on: a sheet at height z, a circle of radius r (or (x, y) half axes) round C, or any outline."""
        if outline is None: rx, ry = (r, r) if np.isscalar(r) else r; outline = [(C[0] + rx * math.cos(a), C[1] + ry * math.sin(a)) for a in np.linspace(0, T, 40, endpoint=False)]
        q = np.asarray(outline, float); z = np.broadcast_to(z(q) if callable(z) else np.asarray(z, float), (len(q),)); s.mouth = (np.c_[q, z], node)

    def sign(s, plate_, rim, star, kinds=('satin', 'metal', 'glow:1.6'), at=(0, -1.10, .33), tilt=38, k=1.25, foot=None):
        """The common sign: a tombstone with a star in it, leaning so that it looks at whoever sits there."""
        def shape(w, h, n=9): a = np.linspace(0, math.pi, n); return [(w, -h)] + [(w * math.cos(t), h - w + w * math.sin(t)) for t in a] + [(-w, -h)]
        def put(g): g.scale(k).rot(x=-(90 - tilt)).move(*at); return g
        g = lambda o, t, b, y: extrude(o, t, b).move(y=y)
        a, b = np.array(shape(.235, .27)), np.array(shape(.175, .205)); m = len(a)
        s.add(put(g(a, .10, .0, .02).paint(foot or plate_)), kinds[0])
        v = np.concatenate([np.c_[a[:, 0], np.full(m, -.03), a[:, 1]], np.c_[a[:, 0] * .97, np.full(m, -.065), a[:, 1] * .98], np.c_[b[:, 0] * 1.05, np.full(m, -.065), b[:, 1] * 1.03], np.c_[b[:, 0], np.full(m, -.035), b[:, 1]]])
        s.add(put(Geo(v, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(3) for j in range(m)], sharp=50).paint(rim)), kinds[1])
        c = [(r * math.sin(q * math.pi / 8), .012 + r * math.cos(q * math.pi / 8)) for q in range(16) for r in (.052 if q % 2 else .118,)]; me = np.array(c)  # eight points of one length: from no distance a cross
        s.add(put(Geo(np.r_[np.c_[me[:, 0], np.full(16, -.034), me[:, 1]], [[0, -.062, .012]]], [((i + 1) % 16, i, 16) for i in range(16)], sharp=10).paint(star)), kinds[2])

    # -------------------------------------------------------------- into Blender
    def build(s):
        """One mesh of all that is painted (each face knows its node), one of the further copies, the sheet of the mouth, and the glass."""
        order = [None, *s.nodes]; seen = dict(v=[], f=[], c=[], p=[], m=[], n=[], h=[]); more = dict(v=[], f=[], c=[], p=[], m=[], n=[], h=[]); names = []; s.glass = []
        def put(to, g, v, node):
            k = sum(map(len, to['v'])); to['v'].append(v); to['f'] += [tuple(i + k for i in q) for q in g.f]; to['c'].append(g.col); to['p'].append(g._p0()); to['n'] += [order.index(node)] * len(g.f); to['h'] += [g.sharp] * len(g.f)
            if g.mat not in names: names.append(g.mat)
            to['m'] += [names.index(g.mat)] * len(g.f)
        s.tris = 0
        for k, (g, node) in enumerate(s.parts):  # a part whose faces look inwards would be baked black
            q = g.v - g.v.mean(0); out = sum(float(np.dot(q[f[0]], np.cross(q[f[i]], q[f[i + 1]]))) for f in g.f for i in range(1, len(f) - 1))
            if out < 0 and np.linalg.norm(np.ptp(g.v, axis=0)) > .05: print(f'  part {k} ({g.mat}, {node}) is inside out: {out:.5f}')
        for g, node in s.parts:
            n = s.nodes[node]['ring'] if node else 0; t = sum(len(q) - 2 for q in g.f) * max(n, 1); s.tris += t
            if g.mat.startswith('glass'): s.glass.append((g, node)); continue
            put(seen, g, g.v, node)
            for i in range(1, n): put(more, g, around(g, 360 * i / n).v, node)
        def mesh(name, d):
            me = bpy.data.meshes.new(name)
            if d['v']:
                v = np.vstack(d['v']); me.from_pydata(v.tolist(), [], d['f']); me.update(); col = np.vstack(d['c'])
                a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', col.astype(np.float32).ravel()); a = me.attributes.new('P0', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.vstack(d['p']).astype(np.float32).ravel())
                for q in names: me.materials.append(surface(q))
                me.polygons.foreach_set('material_index', d['m']); me.attributes.new('node', 'INT', 'FACE').data.foreach_set('value', d['n']); me.polygons.foreach_set('use_smooth', [True] * len(d['f'])); soften(me, np.array(d['h']))
            o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
        s.body, s.rest = mesh('body', seen), mesh('rest', more)
        P, node = s.mouth; me = bpy.data.meshes.new('pool'); lo, hi = P[:, :2].min(0), P[:, :2].max(0); mid, half = (lo + hi) / 2, (hi - lo) / 2
        me.from_pydata([*P.tolist(), (*P[:, :2].mean(0), P[:, 2].mean())], [], [(i, (i + 1) % len(P), len(P)) for i in range(len(P))]); uv = me.uv_layers.new(name='UVMap'); q = np.array([me.vertices[l.vertex_index].co[:2] for l in me.loops]); uv.data.foreach_set('uv', ((q - mid) / half * .5 + .5).ravel())
        s.sheet = bpy.data.objects.new('pool', me); bpy.context.scene.collection.objects.link(s.sheet); s.tris += len(P); s.half = half
        m = bpy.data.materials.new('mouth'); me.materials.append(m); nt, N, L = nodes(m)
        lo, hi = (np.vstack([*seen['v'], *(more['v'] or [np.zeros((1, 3))])]).__getattribute__(q)(0) for q in ('min', 'max')); s.size = hi - lo
        print(f'{s.deck}: {s.tris} triangles, x {lo[0]:.2f} to {hi[0]:.2f}, y {lo[1]:.2f} to {hi[1]:.2f}, high {hi[2]:.2f}', flush=True)

    # -------------------------------------------------------------- light and pictures
    def wire(s, what, strength=1.0):
        """Every surface shows one of its sides: 'real', 'colour', 'rough', 'normal', 'clay' or 'glow'."""
        for me in (s.body.data, s.rest.data, s.sheet.data):
            for m in me.materials:
                nt, N, L = nodes(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); g = nt.nodes.get; lit = m.name.startswith('glow'); mouth = m.name == 'mouth'
                for n in [n for n in nt.nodes if n.name.startswith('tmp')]: nt.nodes.remove(n)
                def new(t): n = N(t); n.name = 'tmp'; return n
                def emit(o, k=1.0):
                    e = new('ShaderNodeEmission'); e.inputs[1].default_value = k; L(o, e.inputs[0]) if hasattr(o, 'links') else setattr(e.inputs[0], 'default_value', o); return e.outputs[0]
                def diffuse(o=None, normal=False):
                    d = new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.7, .7, .7, 1)
                    if o is not None: L(o, d.inputs[0])
                    if normal and g('normal'): L(g('normal').outputs[0], d.inputs['Normal'])
                    return d.outputs[0]
                light = (*rgb(s.light), 1); col = None if mouth else (g('colour').outputs[2] if g('colour') else g('vertex').outputs[0]); own = g('own')
                if what == 'colour': o = emit((0, 0, 0, 1) if mouth else col)
                elif what == 'rough': o = emit(g('rough').outputs[0] if g('rough') else (0, .5, 0, 1))
                elif what == 'normal': o = diffuse(None, True)
                elif what in ('clay', 'shut'): o = diffuse() if not mouth else emit((0, 0, 0, 1))
                elif what == 'glow':
                    o = emit(light, 2.0 * s.lamp * strength) if mouth else emit(col, m['power'] * strength) if lit else diffuse(col)
                    if own: a = new('ShaderNodeAddShader'); L(o, a.inputs[0]); L(emit(own.outputs[0]), a.inputs[1]); o = a.outputs[0]
                else:
                    if mouth: o = emit(light, 1.6 * strength)
                    elif lit: o = emit(col, 1.6 * m['power'] * strength)
                    else:
                        p = new('ShaderNodeBsdfPrincipled'); L(col, p.inputs['Base Color']); q = new('ShaderNodeSeparateColor'); L(g('rough').outputs[0], q.inputs[0]); L(q.outputs[1], p.inputs['Roughness']); L(q.outputs[2], p.inputs['Metallic']); L(g('normal').outputs[0], p.inputs['Normal'])
                        if own: L(own.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1
                        o = p.outputs[0]
                L(o, out.inputs[0])

    def sky(s, top, side, low):
        w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; nt, N, L = nodes(w)
        for n in list(nt.nodes): nt.nodes.remove(n)
        c, x, r, b, o = (N('ShaderNode' + q) for q in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'Background', 'OutputWorld')); L(c.outputs['Generated'], x.inputs[0]); e = r.color_ramp.elements; mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; L(x.outputs[2], mr.inputs[0]); L(mr.outputs[0], r.inputs[0])
        e[0].position, e[0].color, e[1].position, e[1].color = .46, (low,) * 3 + (1,), 1, (top,) * 3 + (1,); q = e.new(.56); q.color = (side,) * 3 + (1,); L(r.outputs[0], b.inputs[0]); L(b.outputs[0], o.inputs[0])

    def table(s, col=(.05, .05, .055, 1)):
        me = bpy.data.meshes.new('table'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('table'); me.materials.append(m); nt, N, L = nodes(m); nt.nodes['Principled BSDF'].inputs['Base Color'].default_value = col; nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = .7
        s.floor = bpy.data.objects.new('table', me); bpy.context.scene.collection.objects.link(s.floor)

    def look(s, path, spp=6, w=400):
        """From the table's camera, closer and lower, and from straight above."""
        from mathutils import Vector
        from PIL import Image
        sc = bpy.context.scene; s.wire('real'); s.sky(1.1, .75, .2); li = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); li.data.energy, li.data.angle = 2.6, .06; li.rotation_euler = (-Vector((-5, -4, 9))).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(li)
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(20); r = sc.render; sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = spp, True, 4; sc.view_settings.view_transform = 'Khronos PBR Neutral'; pics = []
        for i, (yaw, pitch, far) in enumerate(((0, 50, 9.4), (28, 26, 9.4), (0, 89, 9.4), (180, 50, 9.4))):
            a, b = math.radians(yaw), math.radians(pitch); d = Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))); at = Vector((0, 0, .45)); cam.location = at + d * far; cam.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); r.resolution_x = r.resolution_y = w; r.filepath = f'/tmp/grave_{s.deck}_{i}.png'; r.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); pics.append(Image.open(r.filepath).convert('RGB'))
        out = Image.new('RGB', (w * 2, w * 2)); [out.paste(p, (i % 2 * w, i // 2 * w)) for i, p in enumerate(pics)]; out.paste(pics[0].resize((130, 130), Image.LANCZOS), (4, 4)); os.makedirs(os.path.dirname(path), exist_ok=True); out.save(path); print(path, flush=True)

    def bake(s, size=1024):
        """-> colour, light 0..1, glow, normal, rough: arrays with the bottom row first."""
        sc, o = bpy.context.scene, s.body; me = o.data; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        me.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.005, area_weight=.4); bpy.ops.object.mode_set(mode='OBJECT')
        sc.cycles.use_denoising = sc.cycles.use_adaptive_sampling = False; sc.cycles.max_bounces = sc.cycles.diffuse_bounces = 2; bk = sc.render.bake; bk.margin, bk.margin_type, bk.use_clear = 8, 'EXTEND', True; got = {}
        def one(what, kind, px, spp, raw=True, **kw):
            s.wire(what); im = bpy.data.images.new(what, px, px, float_buffer=raw); im.colorspace_settings.name = 'Non-Color'; sc.cycles.samples = spp
            for m in me.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.name = 'tmp'; n.image = im; m.node_tree.nodes.active = n
            bpy.ops.object.bake(type=kind, **kw); a = np.empty(px * px * 4, np.float32); im.pixels.foreach_get(a); got[what] = a.reshape(px, px, 4)[..., :3].copy(); print(' ', what, 'baked', round(time.time() - t0), 's', flush=True)
        s.sky(1, .8, .35); one('colour', 'EMIT', size, 3); one('rough', 'EMIT', size // 2, 2); one('normal', 'NORMAL', size // 2, 3)
        one('clay', 'DIFFUSE', size // 2, 28, pass_filter={'DIRECT', 'INDIRECT'})
        # What is hidden or turned away until the mouth shuts gets its light there too: such parts are held up in the open, as they lie then.
        parts = [(i + 1, n) for i, n in enumerate(s.nodes.values()) if n['clear']]
        if parts:
            ids = np.empty(len(me.polygons), np.int32); me.attributes['node'].data.foreach_get('value', ids); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); up = v.reshape(-1, 3).astype(float)
            for k, (i, n) in enumerate(parts):
                q = sorted({j for f in me.polygons if ids[f.index] == i for j in f.vertices}); x, y, z, deg = n['how'].get('turn', (0, 0, 1, 0)); R = np.array(Matrix.Rotation(math.radians(deg), 3, Vector((x, -z, y)))); up[q] = (up[q] - n['at']) @ R.T + n['at'] + (0, 0, 2 + .4 * k)
            me.vertices.foreach_set('co', up.astype(np.float32).ravel()); me.update(); one('shut', 'DIFFUSE', size // 2, 28, pass_filter={'DIRECT', 'INDIRECT'}); me.vertices.foreach_set('co', v); me.update(); got['clay'] = np.maximum(got['clay'], got.pop('shut'))
        s.sky(0, 0, 0); one('glow', 'COMBINED', size // 2, 36)
        return got

    def finish(s, size=1024):
        got = s.bake(size); from_ = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055)
        def calm(a, n=1):  # the grain of a short bake
            for _ in range(n): a = (a * 2 + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 6
            return a
        big = lambda a: a.repeat(size // a.shape[0], 0).repeat(size // a.shape[1], 1)
        L = calm(big(calm(got['clay'], 3)), 2); L = np.clip(L / np.percentile(L.max(-1), 96), 0, 1.1); col = np.clip(got['colour'], 0, 1) * (.10 + .90 * L ** 1.15)
        g = got['glow']; g = np.clip(np.where(g > .9, g, calm(g, 4)), 0, 4); g = g / (1 + g * .35)
        def image(name, a, raw=False):
            h = a.shape[0]; im = bpy.data.images.new('t_' + name, h, h); im.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'; a = np.clip(a, 0, 1); a = a if raw else from_(a); im.pixels.foreach_set(np.concatenate([a, np.ones((h, h, 1))], -1).astype(np.float32).ravel()); im.pack(); return im
        n = got['normal']; ims = dict(colour=image('colour', col), glow=image('glow', g), normal=image('normal', n, True), rough=image('rough', got['rough'], True))
        m = bpy.data.materials.new('grave'); nt, N, L_ = nodes(m); p = nt.nodes['Principled BSDF']
        def tex(k): t = N('ShaderNodeTexImage'); t.image = ims[k]; return t.outputs[0]
        L_(tex('colour'), p.inputs['Base Color']); L_(tex('glow'), p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1; nm = N('ShaderNodeNormalMap'); L_(tex('normal'), nm.inputs['Color']); L_(nm.outputs[0], p.inputs['Normal']); q = N('ShaderNodeSeparateColor'); L_(tex('rough'), q.inputs[0]); L_(q.outputs[1], p.inputs['Roughness']); L_(q.outputs[2], p.inputs['Metallic'])
        s.write(m)

    def write(s, m):
        sc = bpy.context.scene; body = s.body; body.data.materials.clear(); body.data.materials.append(m); body.data.polygons.foreach_set('material_index', [0] * len(body.data.polygons)); keep = []; homes = {}
        for a in ('Color', 'P0'): body.data.attributes.remove(body.data.attributes[a])
        def part(o, node, name):
            """Hangs a mesh on its node; every copy of the ring shares it."""
            if node is None: o.name = name; keep.append(o); return
            n = s.nodes[node]; at = np.array(n['at'], float); o.data.transform(__import__('mathutils').Matrix.Translation(-at)); k = max(n['ring'], 1)
            for i in range(k):
                q = homes.get((node, i))
                if not q:
                    q = homes[node, i] = bpy.data.objects.new(f'{node}_{i}' if n['ring'] else node, None); sc.collection.objects.link(q); keep.append(q); a = T * i / k; d = at - (*C, 0); q.location = (C[0] + d[0] * math.cos(a) - d[1] * math.sin(a), C[1] + d[0] * math.sin(a) + d[1] * math.cos(a), at[2]); q.rotation_euler = (0, 0, a); q['m'] = json.dumps({**n['how'], **({'i': i, 'of': k} if n['ring'] else {})})
                c = o if i == 0 else bpy.data.objects.new(name, o.data)
                if i: sc.collection.objects.link(c)
                c.name = name; c.parent = q; keep.append(c)
        import bmesh
        for i, node in enumerate([None, *s.nodes]):
            me = body.data.copy(); b = bmesh.new(); b.from_mesh(me); l = b.faces.layers.int['node']; bmesh.ops.delete(b, geom=[f for f in b.faces if f[l] != i], context='FACES'); b.to_mesh(me); b.free()
            if len(me.polygons): me.attributes.remove(me.attributes['node']); o = bpy.data.objects.new('part', me); sc.collection.objects.link(o); part(o, node, node + '_mesh' if node else 'body')
        gl = {}
        for g, node in s.glass:
            me = bpy.data.meshes.new('glass'); me.from_pydata(g.v.tolist(), [], g.f); me.polygons.foreach_set('use_smooth', [True] * len(g.f)); k = gl.setdefault(g.mat, bpy.data.materials.new(g.mat)); me.materials.append(k); a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', g.col.astype(np.float32).ravel()); o = bpy.data.objects.new('glass', me); sc.collection.objects.link(o); part(o, node, 'glass')
        part(s.sheet, s.mouth[1], 'pool')
        for k, n in s.nodes.items():
            if n['parent']:
                for (a, i), q in list(homes.items()):
                    if a == k: p = homes[n['parent'], 0]; q.location -= p.location; q.parent = p
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in keep]; raw = os.path.join(ROOT, 'build/graves', s.deck + '.glb'); os.makedirs(os.path.dirname(raw), exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=raw, export_format='GLB', use_selection=True, export_extras=True, export_animations=False, export_yup=True, export_apply=False, export_vertex_color='ACTIVE', export_all_vertex_colors=True)
        subprocess.run(['node', os.path.join(ROOT, 'tools/graves.mjs'), s.deck], check=True)


def soften(me, sharp):
    """Smooth shading, with a hard edge only where two faces meet at more than the part's own angle."""
    import bmesh
    b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table()
    for e in b.edges: e.smooth = len(e.link_faces) != 2 or e.calc_face_angle(0) < math.radians(min(sharp[f.index] for f in e.link_faces))
    b.to_mesh(me); b.free()


if __name__ == '__main__':
    import addon_utils
    deck, draft = sys.argv[1].lower(), 'draft' in sys.argv; bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); addon_utils.enable('io_scene_gltf2')
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode, sc.render.threads = 'FIXED', 4; sys.path.insert(0, os.path.join(ROOT, 'blender/graves'))
    sys.modules['grave'] = sys.modules['__main__']; G = importlib.import_module(deck).build(); G.build(); G.table()
    if draft:
        for m in bpy.data.materials:  # quick: no rounding of edges by light
            for n in m.node_tree.nodes:
                if n.type == 'BEVEL': n.samples = 2
        G.look(os.path.join(ROOT, 'build/graves', deck + '.png'))
    else: G.finish()
