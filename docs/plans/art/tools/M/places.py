"""The places of the film stills. Each one is a function(E, settings): E is the eye (E.at(u, v, d) = a place on the picture and its depth, 1 = as far as the monster)."""
import math
import numpy as np
from art import *
from art import link
import sky
from sky import Noise, lin, smooth
import film as F
from mathutils import Matrix, Vector
V3 = Vector; TAU = 2 * math.pi


# ------------------------------------------------------------------ shapes and stuffs
def surf(P, mat, close=False, smooth_=True, name='surf', **attrs):
    """A sheet of points (rows, columns, 3), with numbers for every point that the material can read."""
    P = np.asarray(P, np.float32); a, b = P.shape[:2]; I = np.arange(a * b).reshape(a, b); J = np.roll(I, -1, 1) if close else I[:, 1:]; K = I if close else I[:, :-1]
    q = np.stack([K[:-1], J[:-1], J[1:], K[1:]], -1).reshape(-1, 4); me = bpy.data.meshes.new(name); me.vertices.add(a * b); me.vertices.foreach_set('co', P.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(q), smooth_)); me.materials.append(mat); me.update(calc_edges=True)
    for k, v in attrs.items(): x = me.attributes.new(k, 'FLOAT', 'POINT'); x.data.foreach_set('value', np.asarray(v, np.float32).ravel())
    return link(bpy.data.objects.new(name, me))


def stuff(dark, lit, rough=.8, scale=1.0, bump=.6, metal=0.0, edge=.5, crack=0.0, hot=None, hot_power=6.0, foam=None, spec=.5, detail=5, fine=14, stretch=(1, 1, 1), wet=0.0):
    """Stone, wood, iron, water: two tones, grain, worn edges, cracks. hot: colour table from an attribute 'hot' (0 cold, 1 white hot). foam: colour that covers where the attribute 'foam' is high."""
    m = bpy.data.materials.new('stuff'); nt, N, L = F.nodes_(m); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tc, mp = N('ShaderNodeTexCoord'), N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L(tc.outputs['Object'], mp.inputs[0])

    def noise(s, d, r=.6): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = s, d, r; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]

    def rng(src, a, b, c, d): r = N('ShaderNodeMapRange'); [setattr(r.inputs[k], 'default_value', v) for k, v in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, d))]; L(src, r.inputs['Value']); return r.outputs[0]

    def op(o, a, b=None, clamp=False):
        q = N('ShaderNodeMath'); q.operation = o; q.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]

    def mixc(f, a, b):
        q = N('ShaderNodeMix'); q.data_type = 'RGBA'
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            elif isinstance(v, str): q.inputs[i].default_value = rgb(v)
            else: L(v, q.inputs[i])
        return q.outputs[2]
    big, small = noise(1.1 * scale, detail), noise(fine * scale, 4, .65); f = rng(big, .32, .68, 0, 1); geo = N('ShaderNodeNewGeometry'); e = rng(geo.outputs['Pointiness'], .47, .56, 0, 1); f = op('ADD', op('MULTIPLY', f, 1 - edge * .5), op('MULTIPLY', op('SUBTRACT', e, .35), edge), True); col = mixc(f, dark, lit); h = op('ADD', op('MULTIPLY', big, 1.0), op('MULTIPLY', small, .28))
    if crack:
        v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 1.6 * scale; w = N('ShaderNodeVectorMath'); w.operation = 'ADD'; ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 2.5 * scale; ns.inputs['Detail'].default_value = 5; L(mp.outputs[0], ns.inputs['Vector']); L(mp.outputs[0], w.inputs[0]); L(ns.outputs[1], w.inputs[1]); L(w.outputs[0], v.inputs['Vector']); c = rng(v.outputs['Distance'], 0, .05 * crack, 0, 1); col = mixc(c, '#050505' if metal < .5 else dark, col); h = op('ADD', h, op('MULTIPLY', c, .35 * crack))
    r = rng(small, .3, .7, max(rough - .12, .03), min(rough + .15, 1))
    if wet: wt = rng(big, .45, .6, 1, 0); r = op('ADD', op('MULTIPLY', r, op('SUBTRACT', 1.0, op('MULTIPLY', wt, wet))), .02)
    if foam: a = N('ShaderNodeAttribute'); a.attribute_name = 'foam'; q = rng(op('ADD', a.outputs['Fac'], op('MULTIPLY', op('SUBTRACT', big, .5), .8)), .30, .75, 0, 1); col = mixc(q, col, foam); r = op('ADD', r, op('MULTIPLY', q, .7), True)
    L(col, p.inputs['Base Color']); L(r, p.inputs['Roughness']); p.inputs['Metallic'].default_value = metal; p.inputs['Specular IOR Level'].default_value = spec
    if bump: b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = min(bump, 1); b.inputs['Distance'].default_value = .12 / scale * max(bump, 1) * .5; L(h, b.inputs['Height']); L(b.outputs[0], p.inputs['Normal'])
    if hot:
        a, cr = N('ShaderNodeAttribute'), N('ShaderNodeValToRGB'); a.attribute_name = 'hot'; t = op('ADD', a.outputs['Fac'], op('MULTIPLY', op('SUBTRACT', small, .5), .25)); L(t, cr.inputs[0]); el = cr.color_ramp.elements
        for i, (x, c_, k) in enumerate(hot): q = el[i] if i < 2 else el.new(x); q.position = x; q.color = tuple(np.array(rgb(c_)[:3]) * k / hot[-1][2]) + (1,)
        L(cr.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = hot_power; m.cycles.emission_sampling = 'NONE'
    return m


def rock(at, size, mat, seed=1, stretch=(1, 1, 1), rough=.45, n=90, facets=.5, turn=0):
    """A boulder: broad broken planes, small breaks on their edges."""
    N, N2 = Noise(seed), Noise(seed + 7); u, v = np.meshgrid(np.linspace(0, TAU, n * 2, endpoint=False), np.linspace(.001, math.pi - .001, n)); D = np.stack([np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v)], -1); g = np.random.RandomState(seed); A = g.normal(0, 1, (22, 3)); A /= np.linalg.norm(A, axis=1)[:, None]; C = g.uniform(.72, 1.0, 22)
    r = np.min(np.where((D @ A.T) > .05, C / np.maximum(D @ A.T, .05), 9), -1); r = np.minimum(r, 1.35); r = r * facets + (1 - facets); f = lambda s, o, K=N: K.fbm(D[..., 0] * s + D[..., 2] * s * .7 + 5, D[..., 1] * s - D[..., 2] * s * .6 + 9, o)
    r = r + rough * (.35 * f(1.6, 5) + .16 * f(5, 5, N2)); P = D * r[..., None] * np.array(stretch) * size; c, s = math.cos(turn), math.sin(turn); P = P @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); return surf(P + np.array(at), mat, True, name='rock')


def front(E, u, v, d=.45, size=.35, seed=1, color='#07090d', stretch=(1.3, 1, 1)):
    """Something dark and close: a stone at the edge of the picture, out of focus."""
    return rock(E.at(u, v, d), E.tall(d) * size, stuff(color, color, .95, bump=.3), seed, stretch, n=60)


def far(E, v=.7, d=8, amp=.12, color='#2a3a4a', low=None, seed=1, rough=.55, scale=1.6, tilt=0, peak=None, h=700):
    """A range of far hills or roofs as a dark edge against the sky; paler at its foot. peak: (u, height, width) one mountain."""
    y, x = F.grid(E, h); N = Noise(seed); X = x[0]; e = v - amp * (N.fbm(X * scale + 3, X * 0 + 1.5, 7, rough) * .8 + .35) + tilt * (X / E.ar - .5)
    if peak: e = e - peak[1] * np.exp(-np.abs((X / E.ar - peak[0]) / peak[2]) ** 1.25) * (1 + .12 * N.fbm(X * 9, X * 0, 4))
    a = smooth(-.002, .002, y - e[None]); k = np.clip((y - e[None]) / .35, 0, 1)[..., None]; t = (.5 + .5 * N.fbm(x * 9, (y - e[None]) * 14 + 3, 5))[..., None]; c = lin(color) * (.75 + .5 * t) * (1 - k) + lin(low or color) * k; return F.sheet(E, np.concatenate([c, a[..., None]], 2).astype(np.float32), d)


# ------------------------------------------------------------------ painted far pictures that are no sky
def water(w, h, seed=1, sun=(.5, .02), deep='#020a18', mid='#0a3f66', top='#3fb0cf', glow='#e6fff6', power=2.2, reach=.55, ripple=1.0, shafts=.5, **_):
    """Looking up or along under water: the bright broken surface, light that sinks into the dark."""
    A = w / h; y, x = np.mgrid[0:1:h * 1j, 0:A:w * 1j].astype(np.float32); sx, sy = sun[0] * A, sun[1]; dx, dy = x - sx, y - sy; r = np.hypot(dx * .8, dy); N = Noise(seed); t = np.exp(-(r / reach) ** 1.25)[..., None]; c = lin(deep) * (1 - t) + lin(mid) * t; t2 = np.exp(-(r / (reach * .42)) ** 1.4)[..., None]; c = c * (1 - t2) + lin(top) * t2 * 1.3
    c = c + lin(glow) * (power * np.exp(-(r / (reach * .17)) ** 1.3))[..., None]; q = N.fbm(x * 7 + 1.5 * N.fbm(x * 5, y * 9, 3), (y - sy) * 26, 5, .55, True); c = c * (1 + ripple * (q * 1.4 * np.exp(-np.abs(dy) / .16)))[..., None]
    a = np.degrees(np.arctan2(dy, dx)) % 360; s = np.clip(N.fbm(a / 360 * 34, r * .4, 4, .6) * 1.5 + .2, 0, 1) ** 2 * np.exp(-r / (reach * .9)) * smooth(.02, .2, r); return np.maximum(c + (s * shafts)[..., None] * lin(top), 0).astype(np.float32)


PAINT = dict(water=water)


# ------------------------------------------------------------------ places
def abyss(E, shafts=.35, sun=None, color='#9fe6ee', dust=130, snow='#bfeaf2', bubbles=0, **_):
    sun = sun or E.sun
    if shafts: F.rays(E, sun, color, .8, shafts, 4, 22, (15, 165), .8, 2.2)
    F.bits(E, dust, snow, (.7, 1.9), .0006, .45, (0, 1), 1, 1.0, 3)
    if bubbles:
        g = np.random.RandomState(8); m = solid('#0c2c3c', .05); nt, N, L = F.nodes_(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); lw, t, x = N('ShaderNodeLayerWeight'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); lw.inputs[0].default_value = .3; L(lw.outputs['Facing'], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(p.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0]); p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = rgb('#bff4ff'), .5
        for _ in range(bubbles):
            s = E.tall(1) * .004 * math.exp(g.normal(0, .8)); bpy.ops.mesh.primitive_uv_sphere_add(radius=s, location=E.at(g.normal(.5, .22), g.uniform(.2, 1), g.uniform(.5, 1.1)), segments=20, ring_count=12); bpy.context.object.data.materials.append(m); bpy.ops.object.shade_smooth()


def crater(E, r=2.2, rim=.30, seed=3, hot=1.0, dark='#0d0b0d', lit='#3a322f', lake=True, falls=(), low=None, perch=True, power=9.0):
    """Inside a volcano: a round wall of broken rock that glows at its foot, a lake of fire, falls of it (u, width) and a spur of rock to stand on."""
    c = Vector(E.h['mid']); R = r * E.D; z0 = min(E.eye.z - .35 * E.R, E.h['lo'].z - .5 * E.R) if low is None else low * E.R; top = E.at(.5, rim, 1 + r).z; n, k = 640, 300; N, N2 = Noise(seed), Noise(seed + 5)
    a = np.linspace(0, TAU, n, endpoint=False)[None]; t = np.linspace(0, 1, k)[:, None]; H = top - z0; edge = 1 + .16 * N.fbm(np.cos(a) * 2 + 4, np.sin(a) * 2 + 4, 6); z = z0 + t * H * edge; X, Y = np.cos(a) * 3 + 8, np.sin(a) * 3 + 8
    q = N.fbm(X * 1.6 + t * 1.5, Y * 1.6 + t * 1.8, 7, .55) + .55 * N2.fbm(X * 4, Y * 4 + t * .8, 5, .55, True) - .3 * np.abs(N2.fbm(X * 9, Y * 9 + t * 3, 4)); rr = R * (1 - .16 * q - .10 * (1 - t) ** 2 + .22 * t * t); v = N.fbm(X * 3.2 + 1.7 * t, Y * 3.2 + 3.4 * t, 6); h = (1 - smooth(.0, .05, np.abs(v + .06))) * smooth(.62, .05, t) * hot + smooth(.10, .0, t) * .9 * hot
    for u, w in falls:
        p = E.at(u, .5, 1 + r) - c; b = math.atan2(p.y, p.x); da = (a - b + math.pi) % TAU - math.pi + .05 * N.fbm(t * 5, t * 0 + 2, 4); m = np.exp(-(da / w) ** 4) * smooth(.98, .86, t); h = np.maximum(h, m * (.72 + .5 * N2.fbm(da / w * 2.4 + 5, t * 2.2, 5))); rr = rr * (1 - .03 * m)
    m = stuff(dark, lit, .85, .9 / E.R, .9, hot=((0, '#000000', 0), (.3, '#3a0802', .3), (.55, '#d63208', 1.6), (.8, '#ff8a1c', 4), (1, '#ffe9a8', 8)), hot_power=power); surf(np.stack([c.x + np.cos(a) * rr, c.y + np.sin(a) * rr, np.broadcast_to(z, rr.shape)], -1), m, True, name='wall', hot=np.broadcast_to(h, rr.shape))
    if lake:
        g = np.linspace(-1, 1, 420); x, y = np.meshgrid(g, g); D = N.fbm(x * 9 + 30, y * 9, 4); v = np.abs(N2.fbm(x * 12 + D * .8, y * 12, 5)); h = np.clip(1.02 - v * 5.2, .12, 1) * (.7 + .4 * N.fbm(x * 3, y * 3, 3)); surf(np.stack([c.x + x * R * 1.1, c.y + y * R * 1.1, z0 + .05 * E.R * (v * 4 - .4) * (1 - h)], -1), m, name='lake', hot=h)
    if perch: b = E.h; s = max(b['hi'].x - b['lo'].x, b['hi'].y - b['lo'].y) * .42 if perch is True else perch * E.R; mound((b['mid'].x, b['mid'].y + .1 * s, b['lo'].z + .02), s, z0 - .2, m, seed)
    return z0


def mound(top, r, z0, mat, seed=1, n=200):
    """A spur of rock with a flat head, wider at its foot."""
    N = Noise(seed + 20); a = np.linspace(0, TAU, n * 2, endpoint=False)[None]; t = np.concatenate([np.linspace(0, 1, n // 4) * .999, np.full(1, 1.0), np.linspace(1.002, 2, n)])[:, None]; X, Y = np.cos(a) * 1.7 + 6, np.sin(a) * 1.7 + 6; d = np.clip(t - 1, 0, 1); out = 1 + .30 * N.fbm(X, Y, 5) + .10 * N.fbm(X * 3 + d * 3, Y * 3 + d * 4, 5) * (d > 0); rr = r * np.minimum(t, 1) * out * (1 + .55 * d + .10 * np.floor(d * 5 + N.fbm(X * 2, Y * 2, 3) * .8)); z = top[2] - (top[2] - z0) * d ** 1.1 + r * .05 * N.fbm(np.cos(a) * t * 4 + 9, np.sin(a) * t * 4 + 9, 5) * (t < 1.0) - r * .03 * (t >= 1)
    return surf(np.stack([top[0] + np.cos(a) * rr, top[1] + np.sin(a) * rr, np.broadcast_to(z, rr.shape)], -1), mat, True, name='spur', hot=np.zeros(rr.shape))


SEA = dict(dark='#04222c', lit='#0c4a56')


def seamat(E, dark='#031a24', lit='#0d4d5a', foam='#e6f2f4', rough=.10): return stuff(dark, lit, rough, 1.6 / E.R, .35, foam=foam, edge=.25, spec=.6, fine=11)


def sea(E, v=.72, d=1.0, amp=.10, seed=1, far_=9.0, color=None, chop=1.0, foam=.55, rough=.10):
    """Open water up to the horizon; v: where the water stands on the picture at the depth d."""
    z = E.at(.5, v, d).z; n = 620; t = np.linspace(0, 1, n); y0 = E.eye.y - .5 * E.D; Y = y0 + (np.exp(t * 4.2) - 1) / (math.exp(4.2) - 1) * far_ * E.D * 3; W = (Y - E.eye.y + E.D) * E.ar * 36 / E.lens * 1.3 + E.R * 2; s = np.linspace(-1, 1, n); X, Yg = s[None] * W[:, None] * .5 + E.at(.5, .5, 1).x, np.repeat(Y[:, None], n, 1); Z = np.zeros_like(X); dx = np.zeros_like(X); fo = np.zeros_like(X); g = np.random.RandomState(seed); R = E.R
    for i in range(34):
        L = R * 2.6 * .84 ** i; a = g.normal(-1.1, .75); k = TAU / L; A = amp * R * .30 * (.84 ** i) ** 1.0; f = np.clip(1.4 - (Yg - E.eye.y) / (L * 60), 0, 1); q = k * (X * math.cos(a) + Yg * math.sin(a)) + g.uniform(0, TAU); Z += A * np.sin(q) * f; dx -= A * np.cos(q) * math.cos(a) * chop * f; fo += np.sin(q) * A * f
    N = Noise(seed); fo = fo / (amp * R); fm = smooth(.45, .95, fo + .5 * N.fbm(X / R * 2.2, Yg / R * 3, 5)) * foam + foam * .55 * smooth(.25, .5, N.fbm(X / R * 1.3 + 7, Yg / R * 2.4, 6, .6)); m = seamat(E, *(color or ('#031a24', '#0d4d5a')), rough=rough); return surf(np.stack([X + dx, Yg, z + Z], -1), m, name='sea', foam=fm), z


def breaker(E, v=.8, d=1.35, height=.6, seed=2, lean=1.0, width=2.6, color=('#02161d', '#0b5560'), thin='#4fd6c4', curl=(.2, .95), bow=.25, spray=1.0, dz=0.0, grow=None):
    """A wave that breaks. grow: (from, to, least) it rises along its length; height: of the picture; it curls towards us (lean); curl: how far it has broken at its left and right end; thin: the light that comes through its crest."""
    z = E.at(.5, v, d).z; H = height * E.tall(d); c = E.at(.5, .5, d); W = width * E.ar * E.tall(d); n, k = 900, 260; s = np.linspace(-1, 1, n)
    A = np.array([(3.4, -.02), (1.9, .10), (.95, .55), (.35, .92), (.02, 1.0), (-.22, .90), (-.42, .66), (-.70, .36), (-1.15, .12), (-2.0, .0), (-3.4, -.05)]); B = np.array([(3.4, -.02), (2.0, .14), (1.0, .62), (.25, .98), (-.38, 1.06), (-.86, .86), (-.98, .62), (-.70, .74), (-.18, .70), (.10, .34), (-.34, .05)]); B = np.concatenate([B, [(-1.4, .0), (-3.4, -.05)]]); A = np.concatenate([A[:6], [(-.36, .74)], A[6:], [(-3.6, -.05)]])

    def spline(P):
        t = np.linspace(0, len(P) - 1.001, k); i = t.astype(int); u = (t - i)[:, None]; Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); a, b, c_, e = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]; return .5 * (2 * b + (c_ - a) * u + (2 * a - 5 * b + 4 * c_ - e) * u * u + (3 * b - a - 3 * c_ + e) * u ** 3)
    A, B = spline(A), spline(B); N, N2 = Noise(seed), Noise(seed + 3); q = curl[0] + (curl[1] - curl[0]) * (s + 1) / 2 + .16 * N.fbm(s * 2.4 + 5, s * 0, 4); q = np.clip(q, 0, 1.15)[None, :, None]; P = A[:, None] * (1 - q) + B[:, None] * q; t = np.linspace(0, 1, k)[:, None]; hh = (1 + .16 * N.fbm(s * 1.7, s * 0 + 3, 4) - .25 * s ** 2 * (1 if bow else 0))[None] * (1 if not grow else (grow[2] + (1 - grow[2]) * smooth(grow[0], grow[1], s))[None])
    lip = np.exp(-((t - .40) / .055) ** 2); face_ = smooth(.42, .56, t) * smooth(1.0, .75, t); S = s[None] * W / 2; st = N.fbm(S / H * 15 + 1.1 * N.fbm(S / H * 2.4, t * 5, 4), t * 3.4 + .5 * S / H, 6, .55); nz = N2.fbm(S / H * 3.4, t * 9, 6, .55)
    y = P[..., 0] * lean * H + bow * H * s[None] ** 2 * 1.6 + nz * H * .05 + lip * H * .10 * N.fbm(S / H * 8, t * 3 + 9, 5); zz = z + dz * H + P[..., 1] * H * hh + nz * H * .035 * smooth(0, .2, P[..., 1]) + lip * H * .06 * N2.fbm(S / H * 10, t * 2, 5); fo = lip * 1.05 + .34 * smooth(.02, .42, st) * face_ + .4 * smooth(.05, .4, nz) * smooth(.3, .1, t) + .9 * smooth(.80, .93, t) * smooth(-.15, .25, nz + .25) * q[..., 0]
    m = stuff(color[0], color[1], .24, 1.6 / E.R, .35, foam='#edf6f6', edge=.2, spec=.35, fine=12); nt, Nn, L = F.nodes_(m); p = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'); at = Nn('ShaderNodeAttribute'); at.attribute_name = 'thin'; mu = Nn('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 1.0; L(at.outputs['Fac'], mu.inputs[0]); L(mu.outputs[0], p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value = rgb(thin); m.cycles.emission_sampling = 'NONE'
    th = np.exp(-((t - .47) / .10) ** 2) * (.55 + .5 * nz) * (1 - np.clip(fo, 0, 1) * .8); o = surf(np.stack(np.broadcast_arrays(c.x + S, c.y + y, zz), -1), m, name='wave', foam=fo, thin=np.clip(th, 0, 1) * .55)
    if spray:   # drops torn off the crest
        g = np.random.RandomState(seed); M = int(16000 * spray); j = g.randint(0, n, M); i0 = int(.40 * k); base = np.stack([c.x + S[0, j], c.y + y[i0, j], zz[i0, j]], -1); u = g.exponential(.10, (M, 1)) * H; dr = np.array([g.normal(0, .5, M), g.normal(-.2, .7, M) * 1.0, np.abs(g.normal(.5, .55, M))]).T; p0 = base + dr * u * 1.3 + g.normal(0, .02 * H, (M, 3)); k = g.uniform(0, 1, M) < np.clip((np.broadcast_to(hh, (1, n))[0, j] - .25) * 1.3, 0, 1); drops(p0[k], (H * .0009 * np.exp(np.clip(g.normal(0, .55, M), -2, 1.2)))[k], '#f2fbff', way=dr[k])
    return o


def ball():
    """A round body of 42 points, the shape of every drop."""
    t = (1 + 5 ** .5) / 2; V = [np.array(q, float) for q in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]; T, M = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)], {}
    def mid(a, b): k = (min(a, b), max(a, b)); (k in M) or (M.__setitem__(k, len(V)), V.append((V[a] + V[b]) / 2)); return M[k]
    Q = [w for a, b, c in T for ab, bc, ca in [(mid(a, b), mid(b, c), mid(c, a))] for w in ((a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca))]; return np.array([v / np.linalg.norm(v) for v in V], np.float32), np.array(Q)


def drops(P, S, color, power=.12, way=None, long=1.6):
    """Water in the air: bright round drops, drawn out along their way (one direction each)."""
    B, tri = ball(); g = np.random.RandomState(len(P)); n = len(P); A = np.asarray(way if way is not None else g.normal(0, 1, (n, 3)), float); A = A / (np.linalg.norm(A, axis=1, keepdims=True) + 1e-9); k = g.uniform(1, 1 + long, n); st = (1 / np.sqrt(k))[:, None, None]; al = (A @ B.T)[..., None]; V = B[None] * st + A[:, None] * al * (k[:, None, None] - st); V = (P[:, None] + V * S[:, None, None]).reshape(-1, 3); T = (tri[None] + np.arange(n)[:, None, None] * len(B)).reshape(-1, 3)
    m = solid(color, .12, 0, color if power else None, power); q = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); q.inputs['Transmission Weight'].default_value, q.inputs['IOR'].default_value = .55, 1.33; m.cycles.emission_sampling = 'NONE'
    me = bpy.data.meshes.new('drops'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel().astype(np.int32)); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3, dtype=np.int32)); me.materials.append(m); me.update(calc_edges=True); me.shade_smooth(); return link(bpy.data.objects.new('drops', me))


def splash(E, u, v, d=1.0, n=1400, r=.22, up=1.0, size=.0028, seed=1, color='#eefaff', away=(0, -1)):
    """Water thrown up from one place on the picture."""
    g = np.random.RandomState(seed); q = np.abs(g.normal(0, 1, n)) ** .8; a = g.normal(0, .62, n) + math.atan2(away[0], -away[1]); X, Y, Z = E.q @ Vector((1, 0, 0)), E.q @ Vector((0, 1, 0)), E.q @ Vector((0, 0, 1)); c = np.array(E.at(u, v, d)); T = E.tall(d); P = c + (np.sin(a) * q * r * T)[:, None] * np.array(X) + (np.cos(a) * q * r * T * up)[:, None] * np.array(Y) + (g.normal(0, .3, n) * r * T)[:, None] * np.array(Z); W = (np.sin(a) * q)[:, None] * np.array(X) + (np.cos(a) * q)[:, None] * np.array(Y); return drops(P, T * size * np.exp(np.clip(g.normal(0, .6, n), -2, 1.2)) * (1.3 - .5 * np.clip(q, 0, 1.6)), color, way=W)


def gear(E, u, v, d, r, teeth=18, tilt=(0, 0), depth=.16, mat=None, spokes=5, turn=0.0, hole=.22):
    """A cog wheel standing across the picture; r: in heights of the picture at that depth."""
    r = r * E.tall(d); n = teeth * 12; a = np.linspace(0, TAU, n, endpoint=False) + turn; q = (a * teeth / TAU) % 1; k = smooth(.10, .22, q) * smooth(.74, .62, q); ro = r * (.86 + .14 * k); ri = np.full(n, r * .70); w = r * depth / 2; V, Fc = [], []; bev = .02 * r

    def ring(ra, rb, w):
        i = len(V)
        for rr, z in ((ra, -w), (rb - bev, -w), (rb, -w + bev), (rb, w - bev), (rb - bev, w), (ra, w)): V.extend(np.stack([np.cos(a) * rr, np.sin(a) * rr, np.full(n, z)], -1))
        for j in range(6): Fc.extend([(i + j * n + x, i + j * n + (x + 1) % n, i + (j + 1) % 6 * n + (x + 1) % n, i + (j + 1) % 6 * n + x) for x in range(n)])
    ring(ri, ro, w); ring(np.full(n, r * hole * .45), np.full(n, r * hole), w * 1.5)
    for s in range(spokes):
        b = TAU * s / spokes + turn; e, f = np.array([math.cos(b), math.sin(b), 0]), np.array([-math.sin(b), math.cos(b), 0]); i = len(V)
        for x, h in ((hole * .9, .085), (.45, .055), (.74, .09)): V.extend([e * r * x + f * r * h * sx + np.array([0, 0, w * .6 * sz]) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for j in (0, 4): Fc.extend([(i + j + x, i + j + (x + 1) % 4, i + j + 4 + (x + 1) % 4, i + j + 4 + x) for x in range(4)])
    o = mesh(V, Fc, mat or iron(E), name='gear'); o.data.set_sharp_from_angle(angle=math.radians(35)); o.location = E.at(u, v, d); o.rotation_euler = (E.q @ Matrix.Rotation(math.radians(tilt[0]), 3, 'X') @ Matrix.Rotation(math.radians(tilt[1]), 3, 'Y')).to_euler(); return o


def iron(E, dark='#1d1712', lit='#7a5c34', rough=.38): return stuff(dark, lit, rough, 2.2 / E.R, .35, metal=.85, edge=.8)


def dialpic(n=1400, hour=(5, 57), warm='#ffe2b4', cool='#dfe6ea', seed=2, power=1.6, sun=(.35, .3)):
    """The great glass dial seen from inside: light behind milk glass, dark ribs, the signs the wrong way round."""
    from PIL import Image, ImageDraw
    N = Noise(seed); y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j].astype(np.float32); r = np.hypot(x, y); im = Image.new('L', (n, n), 0); d = ImageDraw.Draw(im); c = n / 2; P = lambda a, q: (c - math.sin(a) * q * c, c - math.cos(a) * q * c)        # mirrored: we stand behind it
    for q, w in ((.985, .035), (.90, .010), (.655, .012), (.62, .006), (.12, .02)): d.ellipse([c - q * c, c - q * c, c + q * c, c + q * c], outline=255, width=int(w * n))
    for k in range(60): a = TAU * k / 60; d.line([P(a, .90), P(a, .96)], fill=255, width=int(n * (.012 if k % 5 == 0 else .004)))
    for k in range(12): a = TAU * (k + .5) / 12; d.line([P(a, .62), P(a, .12)], fill=255, width=int(n * .006))
    rom = ('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'); hh = .085
    for k, s in enumerate(rom):
        a = TAU * k / 12; W = {'I': .030, 'V': .078, 'X': .082}; tot = sum(W[q] for q in s); p = -tot / 2; o = np.array((-math.sin(a), -math.cos(a))); t = np.array((-math.cos(a), math.sin(a))); m = lambda px, py: tuple(c + c * (o * (.777 + py) + t * px))
        for q in s:
            z = W[q]; b, e = p + z * .2, p + z * .8
            for l, wd in {'I': (((p + z / 2, -hh), (p + z / 2, hh)),), 'V': (((b, hh), (p + z / 2, -hh)), ((e, hh), (p + z / 2, -hh))), 'X': (((b, hh), (e, -hh)), ((e, hh), (b, -hh)))}[q] and [(l, (.015, .007)[i % 2] if q != 'I' else .013) for i, l in enumerate({'I': (((p + z / 2, -hh), (p + z / 2, hh)),), 'V': (((b, hh), (p + z / 2, -hh)), ((e, hh), (p + z / 2, -hh))), 'X': (((b, hh), (e, -hh)), ((e, hh), (b, -hh)))}[q])]: d.line([m(*l[0]), m(*l[1])], fill=255, width=int(wd * n))
            p += z
    for a, l, w in ((TAU * (hour[0] + hour[1] / 60) / 12, .50, .030), (TAU * hour[1] / 60, .82, .020)):
        o = np.array((-math.sin(a), -math.cos(a))); t = np.array((o[1], -o[0])); d.polygon([tuple(c + c * (o * p + t * q)) for p, q in ((-.18, w), (-.18, -w), (l * .62, -w * .7), (l * .72, -w * 2.0), (l, 0), (l * .72, w * 2.0), (l * .62, w * .7))], fill=255)
    d.ellipse([c - .05 * n, c - .05 * n, c + .05 * n, c + .05 * n], fill=255); k = np.asarray(im, np.float32) / 255; k = F.blur(k[..., None], 1.2)[..., 0]
    s = np.exp(-np.hypot(x - (sun[0] * 2 - 1), y - (sun[1] * 2 - 1)) ** 1.3 / .55); q = (.30 + .9 * s) * (1 + .22 * N.fbm(x * 2 + 3, y * 2, 6)); g = lin(cool) * (1 - s[..., None]) + lin(warm) * s[..., None]; col = g * q[..., None] * power * (1 - k[..., None] * .985); a = (r < .985).astype(np.float32); return np.concatenate([col, a[..., None]], 2).astype(np.float32)


def tower(E, dial=(.5, .36), d=2.4, size=1.1, hour=(5, 57), wall=('#15171d', '#3f3b3a'), gears=(), beams=(), power=1.6, sun=(.35, .3), shafts=.4, warm='#ffe2b4', cool='#dfe6ea', seed=2, floor=None, dust=60):
    """Inside a clock tower, behind the great dial. gears: (u, v, d, r, teeth, tilt x, tilt y); beams: (u0, v0, d0, u1, v1, d1, thickness)."""
    r = size / 2 * E.tall(d); m = stuff(wall[0], wall[1], .9, .8 / E.R, .9, crack=.35); a = np.linspace(0, TAU, 240, endpoint=False)[None]; rr = np.array([.99, .99, 1.02, 1.12, 1.16, 7])[:, None] * r; z = np.array([-.35, .22, .27, .27, .20, .20])[:, None] * r; c = E.at(dial[0], dial[1], d); Q = E.q.copy()
    W = np.stack([np.cos(a) * rr, np.sin(a) * rr, np.broadcast_to(z, (6, 240))], -1) @ np.array(Q).T + np.array(c); surf(W, m, True, False, 'wall').data.set_sharp_from_angle(angle=math.radians(30)); F.sheet(E, dialpic(hour=hour, sun=sun, power=power, warm=warm, cool=cool, seed=seed), d, span=size / 1.0, mid=dial); o = bpy.context.scene.objects['sheet']
    k = E.ar; ex, me = E.q @ Vector((1, 0, 0)), o.data; c0 = sum((v.co for v in me.vertices), Vector()) / 4
    for v in me.vertices: q = v.co - c0; v.co = c0 + q + ex * q.dot(ex) * (1 / k - 1) + E.q @ Vector((0, 0, -.2 * r))
    I = iron(E)
    for g in gears: gear(E, g[0], g[1], g[2], g[3], int(g[4]), (g[5], g[6]) if len(g) > 6 else (0, 0), mat=I)
    wood = stuff('#120d0a', '#4a3322', .8, 1.0 / E.R, .7, stretch=(1, 1, 1))
    for b in beams: beam_(E.at(*b[:3]), E.at(*b[3:6]), b[6] * E.R, wood)
    if shafts: F.rays(E, (dial[0] - (.5 - sun[0]) * size / E.ar * .6, dial[1] - (.5 - sun[1]) * size * .6), warm, .8, shafts, seed + 3, 16, (20, 160), 1.0, 1.6, .02)
    if dust: F.bits(E, dust, warm, (.5, 1.6), .0012, 1.6, (0, 1), 1, 1, 5)


def beam_(a, b, w, mat, tall=1.3):
    a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2); o = bpy.context.object; o.scale = (w, (b - a).length, w * tall); q = (b - a).to_track_quat('Y', 'Z'); o.rotation_euler = q.to_euler(); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); m = o.modifiers.new('b', 'BEVEL'); m.width, m.segments = w * .06, 2; o.data.materials.append(mat); return o


def column(at, r, h, mat, broken=0.0, seed=1, base=True):
    """A fluted column; broken: how much of it is missing at the top."""
    n = 20 * 10; a = np.linspace(0, TAU, n, endpoint=False)[None]; N = Noise(seed); fl = 1 - .055 * np.abs(np.sin(a * 10)) ** .55 * 1.0; H = h * (1 - broken); t = np.linspace(0, 1, 90)[:, None]; prof = 1 - .14 * t ** 1.4; rr = r * prof * (1.055 * fl); top = H * t; P = [np.stack([np.cos(a) * rr, np.sin(a) * rr, np.broadcast_to(top, rr.shape)], -1)]
    if broken: j = N.fbm(np.cos(a) * 2 + 4, np.sin(a) * 2 + 4, 5) * r * 1.6; P[0][..., 2] += (t ** 6) * j; cap = P[0][-1][None] * np.array([1, 1, 1]); q = np.linspace(1, 0, 14)[:, None, None]; C = cap * np.concatenate([q, q, np.ones_like(q)], 2); C[..., 2] += r * .25 * N.fbm(C[..., 0] / r * 2 + 3, C[..., 1] / r * 2 + 8, 4) * (1 - q[..., 0]); P.append(C)
    for p in P: surf(p + np.array(at), mat, True, name='column').data.set_sharp_from_angle(angle=math.radians(40))

    def lathe(pr, z0): A = np.linspace(0, TAU, 72, endpoint=False)[None]; R_, Z = np.array([q[0] for q in pr])[:, None] * r, np.array([q[1] for q in pr])[:, None] * r + z0; surf(np.stack([np.cos(A) * R_, np.sin(A) * R_, np.broadcast_to(Z, (len(pr), 72))], -1) + np.array(at), mat, True, name='ring').data.set_sharp_from_angle(angle=math.radians(35))
    if base: lathe(((1.5, -.55), (1.5, -.3), (1.44, -.24), (1.28, -.2), (1.34, -.08), (1.24, .04), (1.08, .1)), 0)
    if not broken:
        lathe(((.90, -.1), (.98, 0), (1.02, .05), (1.34, .34), (1.36, .4), (1.0, .42)), H); bpy.ops.mesh.primitive_cube_add(size=1, location=(at[0], at[1], at[2] + H + r * .6)); o = bpy.context.object; o.scale = (r * 2.9, r * 2.9, r * .42); o.data.materials.append(mat)


def marble(E, dark='#8d8494', lit='#efe6e0', rough=.42, crack=.25): return stuff(dark, lit, rough, .8 / E.R, .35, edge=.35, crack=crack, fine=18)


def steps(E, v=.93, d=.75, n=9, rise=.16, depth=.42, width=9, columns=((-2.3, 3.2, 0), (2.3, 3.2, 0), (-2.3, 5.4, .55), (2.3, 5.4, 0), (-2.3, 7.8, 0), (2.3, 7.8, .3)), tone=('#8d8494', '#efe6e0'), r=.42, high=6.5, seed=3, roof=False, rubble=14):
    """A flight of marble steps that leads up from us between columns; lengths in units of the monster's reach."""
    R = E.R; m = marble(E, *tone); c = E.at(.5, v, d); z = c.z; y = c.y; x = E.at(.5, .5, 1).x; g = np.random.RandomState(seed); N = Noise(seed)
    for i in range(n):
        w, dd, hh = width * R, (depth * (n - i) + 10) * R, rise * R; s = np.linspace(-1, 1, 500); e = .05 * R * np.clip(N.fbm(s * 26 + i * 9, s * 0 + i, 5) - .12, 0, 1) * 2.2; b = .02 * R; y0 = y + i * depth * R; z0 = z + i * hh; pr = [(e, -hh - .02 * R), (e, -b * 2 - e), (e + b, 0 - e * .3), (e * 0 + depth * R * .5, 0 * e), (e * 0 + dd, 0 * e)]; P = np.stack([np.stack([x + s * w / 2, y0 + p, z0 + hh + q * np.ones_like(s) if np.isscalar(q) else z0 + hh + q], -1) for p, q in pr]); surf(P, m, name='step').data.set_sharp_from_angle(angle=math.radians(40))
    top = z + n * rise * R; y1 = y + n * depth * R
    for i, (cx, cy, br) in enumerate(columns): column((x + cx * R, y1 + (cy - 2.5) * R, top + r * R * .5), r * R, high * R, m, br, seed + i)
    for i in range(rubble): q = g.uniform(-1, 1); k = g.randint(0, n); s = g.uniform(.04, .13) * R; rock((x + (.55 + .5 * abs(q)) * (1 if q > 0 else -1) * 2.4 * R, y + (k + .5) * depth * R, z + (k + 1) * rise * R + s * .4), s, m, seed + i + 40, (1.2, 1, .8), n=26)


def ferro(E, v=.8, d=1.0, n=900, cell=.16, high=.32, seed=4, span=4.5, pull=(.5, 1.0, 1.0), dark='#020304', lit='#0c1218', reach=1.4, lean=.5):
    """A black sea of iron oil that stands up in thorns under what passes over it. pull: where (u, d) it is drawn, and how strongly."""
    R = E.R; z = E.at(.5, v, d).z; c = E.at(.5, .5, 1); p = E.at(pull[0], v, pull[1]); s = np.linspace(-1, 1, n); X, Y = np.meshgrid(c.x + s * span * R, c.y - 1.0 * E.D + (s + 1) / 2 * span * 2.4 * R); a, b = X / (cell * R), Y / (cell * R * .866); row = np.round(b); best = np.full(X.shape, 9.0)
    for j in (-1, 0, 1): r = row + j; o = (r % 2) * .5; k = np.round(a - o) + o; best = np.minimum(best, np.hypot(a - k, (b - r) * .866))
    N = Noise(seed); D = np.hypot((X - p.x), (Y - p.y)) / R; A = np.exp(-(D / reach) ** 2 * 1.0) * pull[2]; A = A * (1 + .35 * N.fbm(X / R * 1.5, Y / R * 1.5, 3)); q = np.clip(1 - best * 1.72, 0, 1) ** 1.45; Z = z + R * high * A * (q + .25) + R * .03 * N.fbm(X / R * .9, Y / R * .9, 4); lx, ly = (p.x - X) * lean * q * A * .22, (p.y - Y) * lean * q * A * .22
    m = stuff(dark, lit, .07, 1.2 / R, .04, metal=.6, edge=0, spec=.9, fine=5); return surf(np.stack([X + lx, Y + ly, Z], -1), m, name='ferro')


def ground(E, v=.86, d=1.0, amp=.16, seed=3, dark='#0b0d10', lit='#3a3d40', span=9, rough=.9, stones=20, crack=.0, scale=1.0, hot=None, z=None, wet=0.0):
    """Broken ground up to the far edge."""
    R = E.R; z = E.at(.5, v, d).z if z is None else z; c = E.at(.5, .5, 1); n = 520; s = np.linspace(-1, 1, n); t = np.linspace(0, 1, n) ** 1.7; X, Y = np.meshgrid(s, t); W = (.8 + Y * 4) * span * R * .5; X = c.x + X * W; Y = E.eye.y - .3 * E.D + Y * span * 3 * R; N, N2 = Noise(seed), Noise(seed + 2); u, w = X / R * scale, Y / R * scale; D = np.hypot(X - c.x, Y - c.y) / R
    Z = z + R * amp * (N.fbm(u * .7, w * .7, 6) * 1.2 * smooth(.2, 2.0, D) + .22 * N2.fbm(u * 3, w * 3, 6, .55) + .05 * np.abs(N2.fbm(u * 14, w * 14, 4, .6))); m = stuff(dark, lit, rough, 2.6 / R, 1.4, crack=crack, wet=wet); surf(np.stack([X, Y, Z], -1), m, name='ground'); g = np.random.RandomState(seed)
    for i in range(stones * 3): a, r = g.uniform(0, TAU), g.uniform(.5, 3.4) * R; q = R * (g.uniform(.05, .22) if i < stones and r > 1.1 * R else g.uniform(.012, .05)); p = (c.x + math.cos(a) * r, c.y + math.sin(a) * r, z + q * .2); (rock(p, q, m, seed + i, (1.2, 1, .8), n=30) if p[1] > E.eye.y + .25 * E.D else None)
    return z


def mist(E, L):
    """Fine spray that hangs in the air, without a shape of its own: (u, v, d, width, height, color, alpha, seed)."""
    for c in L: F.smoke(E, (c[0], c[1]), (c[3], c[4]), c[2], c[5], c[5], c[6], int(c[7]), scale=2.6, puff=.25, veil=True)


def clouds(E, L):
    """Heaps of smoke before or behind the monster: (u, v, d, width, height, dark, lit, alpha, seed, [sun u, sun v], stretch)."""
    for c in L: F.smoke(E, (c[0], c[1]), (c[3], c[4]), c[2], c[5], c[6], c[7], int(c[8]), sun=c[9] if len(c) > 9 else (-.5, -1), stretch=c[10] if len(c) > 10 else 0)


def fire(E, path, width, d=1.0, seed=1, power=1.0, table='FIRE', flow=2.6, rough=1.0, tail=.75): F.jet(E, path, width, d, getattr(F, table), seed, power, rough, flow, tail=tail)
def stones(E, L, color='#07090d'): [front(E, q[0], q[1], q[2], q[3], int(q[4]) if len(q) > 4 else 1, color, tuple(q[5]) if len(q) > 5 else (1.3, 1, 1)) for q in L]
def shafts(E, sun, color, d=1.3, power=.5, seed=1, n=9, spread=(0, 360), long=1.2, sharp=2.0, start=.05): F.rays(E, sun, color, d, power, seed, n, spread, long, sharp, start)
def hills(E, L): [far(E, **q) for q in L]
def sparks_(E, **k): F.bits(E, **k)
def spray(E, L): [splash(E, **q) for q in L]
def puffs(E, L): clouds(E, L)


def star(E, u, v, d=1.0, r=.16, tail=(.8, -.8), color='#ffb04a', core='#fffbe8', edge='#ff5a1a', power=5.0, seed=1, long=1.0, points=0, wide=1.0, embers=60):
    """A falling star: a white heart, a burning mantle blown back into a long tail; tail: where it comes from, on the picture."""
    y, x = F.grid(E, 1000); cx, cy = u * E.ar, v; t = np.array(tail, float); t /= np.hypot(*t); X, Y = x - cx, y - cy; al, ac = X * t[0] + Y * t[1], -X * t[1] + Y * t[0]; N = Noise(seed); q = np.clip(al / long, 0, None); wd = r * wide * (.62 + 1.1 * np.sqrt(q)) * (1 - .0 * q); w = N.fbm(al * 2.2 + 3, ac * 6, 4); s = N.fbm(al * 1.5 + w * .3, ac / wd * 1.8 + w * .5, 6, .58) ; e = np.exp(-(np.abs(ac) / wd) ** 1.7) * np.exp(-q * 1.15) * smooth(-r * .55, r * .3, al)
    tl = np.clip(e * (.80 + 2.3 * s), 0, 1.5); rr = np.hypot(ac, np.where(al > 0, al / (1.5 + 1.2 * s), al)); fl = N.fbm(al / r * 1.1, ac / r * 5 + w, 5); ht = smooth(r * .40, r * .22, rr + r * .16 * fl) * (1.6 + 1.6 * smooth(-.2, .5, -al / r + .3 * fl)) + np.exp(-(np.hypot(X, Y) / (r * .62)) ** 2.0) * .5; tab = ((0, '#000000', 0), (.12, edge, .25), (.4, edge, 1.0), (.72, color, 1.6), (1.1, core, 2.6), (2.4, '#ffffff', 5)); a = F.ramp(tl * .85 + ht, tab)
    if points: b = np.arctan2(Y, X); c4 = np.abs(np.cos((b - .62) * points / 2)); a = a + (lin(core) * 5)[None, None] * (smooth(.0, .5, c4 ** 90 * 1.4 - rr / (r * 3.0)) * np.exp(-rr / (r * 1.1)))[..., None]
    F.sheet(E, a.astype(np.float32), d, True, power=power * .4)
    if embers: F.bits(E, embers, color, (d * .8, d * 1.3), .0011, 2.4, tuple(t), 3.5, .25, seed + 2, (u - .35, v - .3, u + .4, v + .45))


def ferns(E, L, color='#05080b', seed=1):
    """Tall tree ferns as dark shapes: (u, v of the crown, d, size of the crown, lean)."""
    for i, (u, v, d, s, lean) in enumerate(L):
        g = np.random.RandomState(seed + i); y, x = F.grid(E, 900); a = np.zeros_like(x); cx, cy = u * E.ar, v
        t = np.clip(y - cy, 0, None); a = np.maximum(a, smooth(.010 * s * 6, .006 * s * 6, np.abs(x - cx - lean * t * t)) * (y > cy)); n = 15
        for k in range(n):
            b = -math.pi / 2 + (k - (n - 1) / 2) * .33 + g.normal(0, .08); l = s * g.uniform(.8, 1.15); q = np.linspace(0, 1, 40); px, py = cx + math.cos(b) * l * q, cy + math.sin(b) * l * q + .62 * l * q ** 2.2
            for j in range(39):
                ax, ay, bx, by = px[j], py[j], px[j + 1], py[j + 1]; w = s * .085 * math.sin(math.pi * min(1, q[j] * .9 + .1)) ** .7; x0, x1, y0, y1 = (int((min(ax, bx) - w * 1.5) * 900), int((max(ax, bx) + w * 1.5) * 900) + 2, int((min(ay, by) - w * 1.5) * 900), int((max(ay, by) + w * 1.5) * 900) + 2); x0, y0 = max(x0, 0), max(y0, 0)
                if x1 <= x0 or y1 <= y0 or x0 >= a.shape[1] or y0 >= a.shape[0]: continue
                xs, ys = x[y0:y1, x0:x1], y[y0:y1, x0:x1]; dx, dy = bx - ax, by - ay; m = math.hypot(dx, dy) + 1e-9; tt = np.clip(((xs - ax) * dx + (ys - ay) * dy) / m / m, 0, 1); r = np.hypot(xs - ax - tt * dx, ys - ay - tt * dy); al_ = (q[j] + tt / 39) * l; comb = .80 + .20 * np.cos(al_ / s * 170 + 1.2 * np.sign((xs - ax) * dy - (ys - ay) * dx)); a[y0:y1, x0:x1] = np.maximum(a[y0:y1, x0:x1], smooth(w * (.35 + .65 * comb), w * (.2 + .5 * comb), r))
        F.sheet(E, np.concatenate([np.broadcast_to(lin(color), a.shape + (3,)), a[..., None]], 2).astype(np.float32), d)


def glass(E, at=(.42, .36, 1.35), size=.72, turn=28, lean=0, color='#ff3f9a', deep='#150a24', silver='#6a5a8c', heart=(.5, .5), power=1.6, frame=('#120e12', '#8a6a4a'), shards=26, seed=3, ripple=1.0):
    """A great round mirror whose surface breaks open. turn: how far it looks to the right."""
    c = Vector(E.at(*at)); r = size / 2 * E.tall(at[2]); Q = E.q @ Matrix.Rotation(math.radians(turn), 3, 'Y') @ Matrix.Rotation(math.radians(lean), 3, 'X'); n = 900; N = Noise(seed); y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j].astype(np.float32); hx, hy = heart[0] * 2 - 1, heart[1] * 2 - 1; d0 = np.hypot(x - hx, y - hy) + 1e-4; x0, y0 = x, y
    # splinters: cells in turned rings about the place of the blow, long ones outside; every one is tipped a little and shows another piece of the light
    g2 = np.random.RandomState(seed); K_ = 13; S_ = [(hx + math.cos(b) * q, hy + math.sin(b) * q) for i, q0 in enumerate((.09, .26, .62, 1.3)) for a_ in range(K_ - (i == 0) * 5) for b, q in [((a_ + (.5 if i % 2 else 0) + g2.uniform(-.4, .4)) * TAU / (K_ - (i == 0) * 5), q0 * g2.uniform(.6, 1.6))]]; f1, f2, cell = np.full(x.shape, 99.), np.full(x.shape, 99.), np.zeros(x.shape, int)
    for k, (us, vs) in enumerate(S_): e0, e1 = us - hx, vs - hy; m_ = math.hypot(e0, e1); e0, e1 = e0 / m_, e1 / m_; q = np.hypot(((x - us) * e0 + (y - vs) * e1) * .42, (y - vs) * e0 - (x - us) * e1); b = q < f1; f2 = np.where(b, f1, np.minimum(f2, q)); cell = np.where(b, k, cell); f1 = np.where(b, q, f1)
    ln = smooth(.0055, .0015, (f2 - f1) * .5); ox, oy, lum = (g2.normal(0, v, len(S_))[cell] for v in (.16, .16, .22)); x, y = x + ox, y + oy
    d = np.hypot(x - hx, y - hy) + .05 * N.fbm(x * 3, y * 3, 5); w = (.5 + .5 * np.sin(d * 34 - 1.0)) ** 3 * np.exp(-d * 1.9) * ripple; g = np.exp(-(d / .42) ** 1.5); f = .5 + .5 * N.fbm(x * 2 + y, y * 2.5 - x, 6); sheen = smooth(.35, .6, N.fbm((x + y * .6) * 1.3, x * 0 + 2, 3) * .5 + .5) * (1 - g); a = lin(deep) * (1 - g[..., None]) * (.5 + f[..., None]) + lin(silver) * (sheen * .55)[..., None] + lin(color) * (g * .9 + w * .7 + .04 * f)[..., None] + (g ** 4 * 1.6)[..., None] * lin('#ffe6f2')
    x, y = x0, y0; a = a * np.clip(1 + lum, .45, 1.7)[..., None]; sh = np.clip(np.roll(np.roll(ln, 2, 0), 2, 1) - ln, 0, 1); near_ = np.exp(-d0 * 1.4)[..., None]; a = a * (1 - .8 * ln[..., None]) + sh[..., None] * lin('#ffe0ee') * (.10 + 1.3 * near_)
    o = mesh([c + Q @ Vector((sx * r, sy * r, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], shine('#ffffff', power), name='glass'); m = o.data.materials[0]; nt, Nn, L = F.nodes_(m); uv = o.data.uv_layers.new(name='uv')
    for i, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = p
    t = Nn('ShaderNodeTexImage'); t.image = F.picture(np.concatenate([a, (np.hypot(x, y) < .99)[..., None]], 2).astype(np.float32)); e = next(q for q in nt.nodes if q.type == 'EMISSION'); out = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); L(t.outputs[0], e.inputs[0]); b, mx, gl, ad = Nn('ShaderNodeBsdfTransparent'), Nn('ShaderNodeMixShader'), Nn('ShaderNodeBsdfGlossy'), Nn('ShaderNodeAddShader'); gl.inputs['Roughness'].default_value = .5; gl.inputs['Color'].default_value = (.05, .05, .06, 1); L(e.outputs[0], ad.inputs[0]); L(gl.outputs[0], ad.inputs[1]); L(t.outputs[1], mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(ad.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'
    A = np.linspace(0, TAU, 360, endpoint=False)[None]; pr = np.array([(.97, .02), (.98, .06), (1.02, .075), (1.05, .05), (1.07, .055), (1.12, .095), (1.17, .085), (1.20, .04), (1.20, -.06), (.97, -.06)]); R_, Z = pr[:, 0][:, None] * r, pr[:, 1][:, None] * r; orn = 1 + .012 * np.where((pr[:, 0] > 1.1) & (pr[:, 1] > .05), 1, 0)[:, None] * np.sign(np.sin(A * 36)); P = np.stack([np.cos(A) * R_ * orn, np.sin(A) * R_ * orn, np.broadcast_to(Z, (len(pr), 360))], -1) @ np.array(Q).T + np.array(c); surf(P, stuff(frame[0], frame[1], .34, 2 / E.R, .3, metal=.9, edge=.7), True, name='frame').data.set_sharp_from_angle(angle=math.radians(40))
    if shards:
        V, Fc = [], []; ax = Q @ Vector((0, 0, 1))
        for i in range(shards): b_ = g2.uniform(0, TAU); q = g2.uniform(.25, 1.0) * r; p = c + Q @ Vector((hx * r + math.cos(b_) * q * .8, -hy * r + math.sin(b_) * q * .8, 0)) + ax * g2.uniform(.1, 1.1) * r; s = r * g2.uniform(.03, .13); e1, e2 = Vector(g2.normal(0, 1, 3)).normalized(), Vector(g2.normal(0, 1, 3)).normalized(); j = len(V); V += [p + e1 * s * 1.9, p + e2 * s * .55, p - e1 * s * .7 - e2 * s * .3]; Fc.append((j, j + 1, j + 2))
        o = mesh(V, Fc, solid('#e8b8d0', .06, .9, color, .5), False, 'shards')
    return c, r


def floor(E, v=.86, d=1.0, dark='#07070a', lit='#1a1a20', rough=.16, crack=.5, seed=2, wet=.7, z=None, metal=0.0):
    """A dark polished floor that mirrors what shines."""
    R = E.R; z = E.at(.5, v, d).z if z is None else z; m = stuff(dark, lit, rough, .6 / R, .25, crack=crack, wet=wet, metal=metal); c = E.at(.5, .5, 1); s = 14 * R; return mesh([(c.x - s, c.y - s, z), (c.x + s, c.y - s, z), (c.x + s, c.y + s, z), (c.x - s, c.y + s, z)], [(0, 1, 2, 3)], m, name='floor')


def pillars(E, L, high=8, tone=('#15151b', '#4a4650'), broken=0):
    """Columns at (u, v of the foot, d, radius)."""
    m = stuff(tone[0], tone[1], .8, .8 / E.R, .5, crack=.3)
    for i, q in enumerate(L): column(tuple(E.at(q[0], q[1], q[2])), q[3] * E.R, high * E.R, m, broken, i + 3)
