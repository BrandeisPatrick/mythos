"""IDEA, stills only. Halo: wheels and wings, no body and no face. Black feathers as large overlapping blades, thin rings of rose-white fire, dusk heather.
  /opt/blender-venv/bin/python blender/decks/new/halo.py small|medium|ace [draft=1 out=folder]
small: a burning ring that flies on two scythes; medium: six wings folded round a light; ace: four burning wheels in a storm of wings."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
from art import lamp, mesh, nodes, rgb, shine, solid, stage, tube  # noqa: E402

V3, TAU = Vector, 2 * math.pi
HEATHER, BLACK, ROSE = '#9c8aa5', '#0d0a12', '#ff86ac'
MAT = {}


# ------------------------------------------------------------------ surfaces
def feather_mat(kind):
    """Black nacre: barbs run slanting from the shaft, the cutting edge is honed bright. uv: x along (0 root), y across (0 front edge, 1 back)."""
    if kind in MAT: return MAT[kind]
    deep, mid, edge = {'blade': ('#060507', '#1e1a22', '#c9bdcc'), 'cover': ('#1a151e', '#85748f', '#cbbdd2')}[kind]
    m = MAT[kind] = solid(BLACK, .32, .35); nt, N, L = nodes(m); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')

    def op(o, a, b=0., c=None):
        n = N('ShaderNodeMath'); n.operation = o
        for i, v in enumerate((a, b) if c is None else (a, b, c)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]

    def mix(f, a, b):
        n = N('ShaderNodeMix'); n.data_type = 'RGBA'; L(f, n.inputs[0])
        for i, v in ((6, a), (7, b)):
            if isinstance(v, str): n.inputs[i].default_value = rgb(v)
            else: L(v, n.inputs[i])
        return n.outputs[2]

    def ramp(v, a, b):
        n = N('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; L(v, n.inputs['Value']); n.inputs['From Min'].default_value, n.inputs['From Max'].default_value = a, b; return n.outputs[0]
    uv, sp = N('ShaderNodeUVMap'), N('ShaderNodeSeparateXYZ'); uv.uv_map = 'uv'; L(uv.outputs[0], sp.inputs[0]); u, v = sp.outputs[0], sp.outputs[1]
    side = op('ABSOLUTE', op('SUBTRACT', v, .36)); slant = op('SUBTRACT', op('MULTIPLY', u, 1.), op('MULTIPLY', side, .22))
    barb = op('SINE', op('MULTIPLY', slant, 420.)); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 5, 5; g = N('ShaderNodeTexCoord'); L(g.outputs['Object'], no.inputs['Vector'])
    c = mix(op('MULTIPLY', ramp(u, .15, 1.), op('MULTIPLY_ADD', no.outputs[0], .9, .25)), deep, mid)
    c = mix(op('MULTIPLY', ramp(barb, -.2, 1.), .22), c, HEATHER)
    hone = op('MAXIMUM', ramp(v, .075, .02), op('MULTIPLY', ramp(v, .93, .99), .7)); c = mix(op('MULTIPLY', hone, .9), c, edge)
    c = mix(op('MULTIPLY', ramp(side, .022, .010), .75), c, HEATHER); L(c, p.inputs['Base Color'])
    L(op('MULTIPLY_ADD', no.outputs[0], .28, .20), p.inputs['Roughness'])
    b = N('ShaderNodeBump'); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .35, .006; L(barb, b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    p.inputs['Coat Weight'].default_value, p.inputs['Coat Roughness'].default_value = .5, .18
    return m


def iron():
    if 'iron' not in MAT:
        m = MAT['iron'] = solid('#17121c', .3, .85); nt, N, L = nodes(m); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); no, b, t = N('ShaderNodeTexNoise'), N('ShaderNodeBump'), N('ShaderNodeTexCoord')
        no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 14, 6; L(t.outputs['Object'], no.inputs['Vector']); L(no.outputs[0], b.inputs['Height']); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = .3, .02; L(b.outputs[0], p.inputs['Normal'])
    return MAT['iron']


def fire_mat(seed):
    """Flames that are dragged round the ring. uv: x the angle in turns, y from the ring outwards."""
    m = shine(ROSE, 3, .5, 'fire'); nt, N, L = nodes(m); e = next(n for n in nt.nodes if n.type == 'EMISSION'); x = next(n for n in nt.nodes if n.type == 'MIX_SHADER')
    uv, mp, no, sp, r, a = (N('ShaderNode' + q) for q in ('UVMap', 'Mapping', 'TexNoise', 'SeparateXYZ', 'ValToRGB', 'Math')); uv.uv_map = 'uv'
    L(uv.outputs[0], sp.inputs[0]); L(uv.outputs[0], mp.inputs[0]); mp.inputs['Scale'].default_value = (14, 2.2, 1); mp.inputs['Location'].default_value = (seed * 3.3, seed, 0); mp.inputs['Rotation'].default_value = (0, 0, .0)
    sh = N('ShaderNodeCombineXYZ'); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; L(sp.outputs[1], k.inputs[0]); k.inputs[1].default_value = -.13; L(sp.outputs[0], k.inputs[2]); L(k.outputs[0], sh.inputs[0]); L(sp.outputs[1], sh.inputs[1]); L(sh.outputs[0], mp.inputs[0])
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 1, 3; L(mp.outputs[0], no.inputs['Vector'])
    a.operation = 'SUBTRACT'; L(no.outputs[0], a.inputs[0]); h = N('ShaderNodeMath'); h.operation = 'MULTIPLY'; L(sp.outputs[1], h.inputs[0]); h.inputs[1].default_value = .52; L(h.outputs[0], a.inputs[1])
    q = N('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; q.inputs['From Min'].default_value, q.inputs['From Max'].default_value = .20, .42; L(a.outputs[0], q.inputs['Value']); L(q.outputs[0], x.inputs[0])
    c = r.color_ramp; c.elements[0].position, c.elements[0].color, c.elements[1].position, c.elements[1].color = .0, rgb('#fff0ee'), .75, rgb('#e0457c'); w = c.elements.new(.28); w.color = rgb('#ff9db8'); L(sp.outputs[1], r.inputs[0]); L(r.outputs[0], e.inputs[0])
    return m


# ------------------------------------------------------------------ parts
def grid(P, UV, n, m, mat, name='part'):
    F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
    o = mesh(P, F, mat, True, name); lay = o.data.uv_layers.new(name='uv'); lay.data.foreach_set('uv', np.array([UV[l.vertex_index] for l in o.data.loops], float).ravel()); return o


def feather(root, ang, long, wide, bow, warp, layer, mat, n=30):
    """One blade in the plane of the wing: root, angle in degrees (0 = outwards, -90 = back), bow = degrees it bends on its way."""
    P, UV = [], []; p = np.array(root, float); a = math.radians(ang); ac = np.array((0, .12, .36, .55, .78, 1.)); hi = np.array((.0, .55, 1., .72, .42, .0))
    for i in range(n):
        t = i / (n - 1); d = np.array((math.cos(a), math.sin(a))); s = np.array((-d[1], d[0]))
        w = wide * (min(1, .35 + t / .22 * .65)) * (1 - max(0, (t - .52) / .48) ** 1.7) + .002
        for v, h in zip(ac, hi): q = p + s * w * (.36 - v); P.append(warp(q[0], q[1], layer + h * wide * .10 - .03 * long * t * t))
        UV += [(t, v) for v in ac]; p = p + d * long / (n - 1); a += math.radians(bow) / (n - 1)
    o = grid(P, UV, n, len(ac), mat, 'feather'); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .012; return o


ARM = np.array(((0, 0), (.16, .17), (.36, .25), (.56, .24), (.74, .15)))


def spline(P, t):
    P = np.asarray(P, float); u = min(max(t, 0), .9999) * (len(P) - 1); i = int(u); f = u - i; Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); a, b, c, d = Q[i:i + 4]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)


def wing(warp, k=1.0, blades=9, inner=6, top=22, root=-105, bow=-26, long=1.0, wide=.17, fan=1.0, seed=1):
    """A whole wing in its own plane (x out to the tip, y up to the front edge), k high; warp(x, y, height) puts it into the room."""
    g = np.random.RandomState(seed); W = lambda x, y, z: warp(x * k, y * k, z * k)
    n = blades + inner
    for i in range(n):                                   # the great blades: the outermost is the front one
        s = i / (n - 1); p = spline(ARM, .10 + .90 * s); a = root + (top - root) * s ** 1.15 * fan; l = long * (.62 + .50 * s ** 1.4) * (1 - .10 * max(0, s - .85) / .15)
        feather(p, a + g.uniform(-1.5, 1.5), l, wide * (1.05 - .15 * s), bow * (.5 + .6 * s), W, .012 * i, feather_mat('blade'))
    for r, (m, q, z) in enumerate(((8, .40, .055), (7, .20, .095))):     # two rows of covers, heather
        for i in range(m):
            s = i / (m - 1); p = spline(ARM, .04 + .94 * s); a = root + 8 + (top - root - 4) * s ** 1.15 * fan
            feather(p, a, q * long * (.62 + .45 * s), wide * (.80 - .18 * r), bow * .5, W, z + .010 * i + .03, feather_mat('cover'), 20)
    A = [spline(ARM, t) for t in np.linspace(0, 1, 26)]                    # the front edge: one curved iron spine, ending in a spur
    tube([W(x, y + .012, .10) for x, y in A] + [W(.86, .115, .10), W(.97, .10, .08)], [k * r_ for r_ in np.r_[np.linspace(.050, .034, 26), .022, .002]], iron(), 14)


def plane(at, turn=(0, 0, 0), side=1, curl=0.0, cup=0.0):
    """Where a wing stands: root point, Euler angles in degrees of its plane (it faces -y), side -1 mirrors it. curl: bends round an upright axis."""
    R = Euler([math.radians(a) for a in turn]).to_matrix(); at = V3(at)

    def f(x, y, z):
        if curl: r = 1 / curl; a = x / r; X, Y = (r - z) * math.sin(a), -(r - (r - z) * math.cos(a)) if True else 0
        else: X, Y = x, -z
        return at + R @ V3((side * X, Y - cup * y * y, y))
    return f


def wheel(at, r, turn=(0, 0, 0), teeth=0, bite=.3, w=.09, flames=.36, seed=1, spin=1, lead=0.0):
    """A thin black rim with a ring of rose-white fire inside its groove; teeth: scythes on the rim, all sweeping one way."""
    M = Matrix.Translation(at) @ Euler([math.radians(a) for a in turn]).to_matrix().to_4x4(); n = 160; at = V3(at)
    S = [(r - w * .5, -w * .35), (r - w * .2, -w * .55), (r + w * .5, -w * .40), (r + w * .95, 0), (r + w * .5, w * .40), (r - w * .2, w * .55), (r - w * .5, w * .35)]
    P = [M @ V3((q * math.cos(TAU * i / n), y, q * math.sin(TAU * i / n))) for i in range(n + 1) for q, y in S + S[:1]]
    o = grid(P, [(0, 0)] * len(P), n + 1, len(S) + 1, iron(), 'rim')
    ring = [M @ V3((r * 1. * math.cos(TAU * i / n) * (1 - w * .62 / r), 0, r * math.sin(TAU * i / n) * (1 - w * .62 / r))) for i in range(n + 1)]
    tube(ring, w * .20, shine('#ffe9ea', 7), 10); tube(ring, w * .34, shine(ROSE, 3.0, .35), 10)
    for y, s_ in ((-.02, seed), (.03, seed + 5)):                                       # the fire itself, dragged round inside the rim
        m = 14; P, UV = [], []
        for i in range(n + 1):
            for j in range(m): v = j / (m - 1); q = r - w * .6 - flames * r * v; a = TAU * i / n * spin; P.append(M @ V3((q * math.cos(a), y * r - .10 * r * v * v, q * math.sin(a)))); UV.append((i / n, v))
        grid(P, UV, n + 1, m, fire_mat(s_), 'fire')
    for i in range(teeth):
        a0 = TAU * i / teeth + lead; P, UV = [], []; c = 22; prof = (0, .3, .7, 1.); hi = (0, .5, .5, 0)
        for j in range(c):
            t = j / (c - 1); a = a0 + spin * t * TAU / teeth * 1.15
            lo, up = r + w * .4 + bite * r * t ** 1.6 * .82, r + w * .6 + bite * r * math.sin(min(1, t * 1.02) * math.pi / 2) ** .9
            for v, h in zip(prof, hi): q = up + (min(lo, up) - up) * v; P.append(M @ V3((q * math.cos(a), -h * w * .5 * (1 - t), q * math.sin(a))))
            UV += [(t, v) for v in prof]
        o = grid(P, UV, c, 4, feather_mat('cover'), 'tooth'); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness, md.offset = .02 * r, 0
    lamp('POINT', at, '#ff9ab8', .5 * r * r, size=r * .5)


def light(at, r, power=7):
    """The light itself: a small white ball, the bloom does the rest."""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=at, segments=48, ring_count=24); bpy.context.object.data.materials.append(shine('#fff0f0', power)); bpy.ops.object.shade_smooth()
    lamp('POINT', at, '#ff9ab8', 1.6, size=r)


# ------------------------------------------------------------------ the three
def small():
    """A burning ring thrown like a knife: two scythe wings sweep off its rim."""
    wheel((0, 0, 0), .74, (12, 0, -14), w=.10, flames=.46, teeth=13, bite=.17, seed=2)
    for q in (1, -1): wing(plane((q * .64, .10, .26), (0, -q * 24, -q * 18), q, .12), 1.75, 6, 3, top=20, root=-78, bow=-44, long=1.25, wide=.26, seed=2 + q)
    return (0, 0, .1)


def medium():
    """Six wings folded round a light: two rise like a pair of blades, two close in front of it, two hang down as its point."""
    light((0, -.05, .05), .22); wheel((0, 0, .05), .62, (8, 0, 10), w=.07, flames=.5, seed=4)
    for q in (1, -1):
        wing(plane((q * .80, .42 + .14 * q, .32), (-4, q * 66, q * 10), -q), 1.75, 6, 3, top=16, root=-60, bow=-16, long=1.1, wide=.25, seed=3 + q)
        wing(plane((q * .66, .36 + .12 * q, -.16), (4, q * 112, -q * 10), q), 1.35, 6, 3, top=12, root=-54, bow=-14, long=1.1, wide=.25, seed=6 + q)
        wing(plane((q * .62, .16, .22), (0, q * 34, -q * 30), q, .32), 1.25, 6, 3, top=6, root=-66, bow=-34, long=1.1, wide=.25, seed=9 + q)
    return (0, 0, .2)


def ace():
    """Four burning wheels turning through each other; the wings whirl round them like a storm, one much larger than the rest."""
    light((0, 0, 0), .24, 8)
    for k, (q, t) in enumerate(((1.75, (12, 0, 14)), (1.40, (66, 26, 0)), (1.06, (20, -30, 64)), (.70, (-24, 20, -28)))): wheel((0, 0, 0), q, t, w=.11 - .01 * k, flames=.18 + .05 * k, teeth=(22, 17, 0, 0)[k], bite=.10, seed=3 + k, spin=1 if k % 2 else -1)
    for k, (a, size, y, x) in enumerate(((66, 3.0, .50, 10), (14, 2.3, -.25, -8), (-42, 1.9, .40, 12), (-98, 1.75, -.2, -6), (-154, 2.0, .40, 10), (146, 2.5, -.25, -6))):
        b = math.radians(a); wing(plane((1.68 * math.cos(b), y, 1.68 * math.sin(b)), (x, -a + 40, 0), 1, .06), size, 6, 3, top=16, root=-80, bow=-40, long=1.15, wide=.26, seed=k)
    return (0, 0, 0)


# ------------------------------------------------------------------ light, camera, picture
def develop(path, w):
    """Linear picture with alpha -> lens glow that is also seen on an empty ground, a soft film curve, cut to its size."""
    from PIL import Image
    im = bpy.data.images.load(path); im.alpha_mode = 'PREMUL'; W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = np.maximum(a.reshape(H, W, 4)[::-1], 0); c, al = a[..., :3], np.clip(a[..., 3:], 0, 1)

    def blur(x, s):
        n = int(s * 3); k = np.exp(-np.arange(-n, n + 1) ** 2 / (2 * s * s)); k /= k.sum()
        for ax in (0, 1): x = np.apply_along_axis(lambda v: np.convolve(np.pad(v, n), k, 'valid'), ax, x)
        return x
    lum = c.max(2, keepdims=True); hot = np.minimum(c * np.clip((lum - 1.3) / (lum + 1e-6), 0, 1), 7); u = W / 900
    glow = (.30 * blur(hot, 4 * u) + .22 * blur(hot, 14 * u) + .16 * blur(hot, 40 * u)) * np.array((1, .62, .74))
    c = c + glow; al = 1 - (1 - al) * (1 - np.clip(glow.max(2, keepdims=True) * 1.1, 0, .85)); c = c / np.maximum(al, 1e-4)
    c = (c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14); c = np.clip(c, 0, 1) ** (1 / 2.2); L = c.mean(2, keepdims=True)
    d = L - blur(L * (al > .5), 1.4 * u); c = np.clip(c * (1 + .35 * np.clip(d / (L + .1), -.4, .5)), 0, 1)
    al[al < .012] = 0; out = Image.fromarray((np.concatenate([c, al], 2) * 255 + .5).astype(np.uint8), 'RGBA'); box = Image.fromarray(((al[..., 0] > .05) * 255).astype(np.uint8)).getbbox(); m = int(.012 * W)
    out = out.crop((max(box[0] - m, 0), max(box[1] - m, 0), min(box[2] + m, W), min(box[3] + m, H))); out.thumbnail((w, w), Image.LANCZOS); return out


def main():
    name = next(a for a in sys.argv[1:] if '=' not in a); opt = dict(a.split('=') for a in sys.argv[1:] if '=' in a); d = int(opt.get('draft', 0)); np.random.seed(1)
    bg = stage(None); bg.inputs['Color'].default_value, bg.inputs['Strength'].default_value = rgb('#6c6470'), .30
    mid, reach, yaw, low = {'small': ((0, 0, .1), 6.4, 24, -10), 'medium': ((0, 0, .15), 6.6, -16, -6), 'ace': ((0, 0, .1), 11.2, 20, -12)}[name]; {'small': small, 'medium': medium, 'ace': ace}[name]()
    mid = V3(mid); q, e = math.radians(yaw), math.radians(low); k = reach * 2.6; eye = mid + V3((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e))) * k
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); bpy.context.scene.collection.objects.link(o); o.location = eye; o.rotation_euler = (mid - eye).to_track_quat('-Z', 'Y').to_euler(); c.sensor_width, c.lens = 36, 36 * k / (reach * 1.12); bpy.context.scene.camera = o
    R = o.rotation_euler.to_matrix(); at = lambda x, y, z: mid + R @ V3((x, y, z)) * reach     # the lamps stand round the camera's view
    lamp('AREA', at(-.8, .9, 1.0), '#fff4f6', 1.5 * reach, to=mid, size=reach * .5); lamp('AREA', at(.9, .7, -1.0), '#d2c2dc', 6 * reach, to=mid, size=reach * .5); lamp('AREA', at(-1.0, .3, -.9), '#ffc0d4', 4 * reach, to=mid, size=reach * .4); lamp('AREA', at(.5, -1.0, .7), '#a090b0', 0.5 * reach, to=mid, size=reach * .6)
    from battle import setup
    setup(24 if d else 110); sc = bpy.context.scene; r = sc.render; r.film_transparent = True; sc.cycles.transparent_max_bounces, sc.cycles.max_bounces = 32, 5; sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0
    r.image_settings.file_format, r.image_settings.color_depth, r.image_settings.color_mode = 'OPEN_EXR', '16', 'RGBA'; r.resolution_x = r.resolution_y = 560 if d else 1700; tmp = f'/tmp/halo_{name}_{os.getpid()}.exr'; r.filepath = tmp; bpy.ops.render.render(write_still=True)
    im = develop(tmp, 450 if d else 900); os.remove(tmp); out = opt.get('out', HERE); os.makedirs(out, exist_ok=True); im.save(os.path.join(out, f'halo_{name}.webp'), quality=90, method=6); print(name, im.size)


if __name__ == '__main__':
    main()
