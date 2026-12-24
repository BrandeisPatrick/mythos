"""Jellop, Syrup Stalker: a lean panther of dark pink jelly with a coal burning inside and syrup running off its shoulders.

The body is one fused skin. `skinrays` finds places on it, so that the syrup mantle, the windows onto the core and the eyes
follow the form exactly. `Mech` writes the clips itself, one key a frame, with the paws solved from where they stand (from
ignis07). The root bone may be squashed: that is how the beast melts into a pool and rises again.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
import forge
from forge import *

forge.SURFACES['gloss'] = lambda p: (p.noise(3, 1) * 0, p.noise(3, 1) * 0 + 1, .001)  # even colour, no pattern at all
CORE, EYE = 'glow:#ff4a34', 'glow:#ffffff'

# dark, middle, light, material, surface
PAL = {
    'P': ('#e0508f', '#ff8dbd', '#ffbcd9', 'bone', ('gloss', 1, .5)),    # pink jelly
    'M': ('#5e0a30', '#a3154e', '#e0427a', 'gem', ('gloss', 1, .5)),    # dark cherry syrup
    'S': ('#f4a9c9', '#ffe9f2', '#ffffff', 'bone', ('gloss', 1, .5)),    # sugar crystal
    'C': ('#6b2f0c', '#c06c1c', '#f7bc5a', 'gem', ('gloss', 1, .5)),    # caramel
    'D': ('#2a0418', '#4a0826', '#7a1440', 'skin', ('gloss', 1, .5)),   # inside of the mouth, nose
    'W': ('#ffd9e6', '#fff6fa', '#ffffff', 'bone', ('gloss', 1, .5)),   # teeth
    'T': ('#ff3a28', '#ff6a3c', '#ffe2a8', CORE, None),
}
V = lambda *a: Vector(a)


def paint(g, key, axis=2, k=1.0, lo=None, hi=None):
    """Smooth dark-to-light gradient of a palette colour along an axis."""
    d, c, l, mat, surf = PAL[key]
    p = g.v[:, axis]
    lo, hi = p.min() if lo is None else lo, p.max() if hi is None else hi
    t = np.clip((p - lo) / (hi - lo), 0, 1) if abs(hi - lo) > 1e-5 else np.full(len(p), .6)
    g.col[:, :3] = np.where((t < .5)[:, None], mix(d, c, smoothstep(t, -.35, .5)), mix(c, l, smoothstep(t, .5, 1.15)))
    if not mat.startswith('glow'):
        g.col[:, :3] *= k
    g.mat = mat
    g.surf = None if surf is None else (surf[0], float(surf[1]), float(surf[2]))
    return g


def lat(prof, seg=24, key='N', smooth=1):
    """Revolve [(radius, z)...] about Z, listed from the bottom up the outside and in over the top. Open ends stay open."""
    p = np.asarray(spline(prof, smooth) if smooth > 1 else prof, float)
    a, v, f, start = np.linspace(0, 2 * np.pi, seg, endpoint=False), [], [], []
    for r, z in p:
        start.append(len(v))
        v += [(0, 0, z)] if r < 1e-5 else [(r * math.cos(t), r * math.sin(t), z) for t in a]
    for (r0, _), (r1, _), i, k in zip(p[:-1], p[1:], start[:-1], start[1:]):
        for j in range(seg):
            j2 = (j + 1) % seg
            if r0 >= 1e-5 and r1 >= 1e-5:
                f.append((i + j, i + j2, k + j2, k + j))
            elif r0 >= 1e-5:
                f.append((i + j, i + j2, k))
            elif r1 >= 1e-5:
                f.append((i, k + j2, k + j))
    return paint(Geo(v, f, sharp=55), key)


# ---------------------------------------------------------------- frames and bones

def frame4(X, Y, Z, o):
    T = np.eye(4)
    T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = X, Y, Z, o
    return T


def at(o, z=(0, 0, 1), face=(0, -1, 0)):
    """Local +Z along z, local front (-Y) towards face."""
    z = np.asarray(z, float) / np.linalg.norm(z)
    y = -np.asarray(face, float)
    y = y - z * y.dot(z)
    y /= np.linalg.norm(y)
    return frame4(np.cross(y, z), y, z, o)


def limb(lo, hi, face=(0, -1, 0)):
    return at(lo, np.subtract(hi, lo), face)


def flat(o):
    if isinstance(o, Geo):
        yield o
    elif o is not None:
        for q in o:
            yield from flat(q)


def moved(o, T):
    r = []
    for g in flat(o):
        h = g.copy()
        h.v = h.v @ T[:3, :3].T + T[:3, 3]
        r.append(h)
    return r


BIN = {}


def put(bone, o, T=None, mirror=False):
    """Collect parts for a bone; parts with one material and surface become one mesh."""
    for g in flat(o):
        if T is not None:
            g = moved(g, T)[0]
        BIN.setdefault((bone, g.mat, g.surf, g.sharp), []).append(g)
        if mirror:
            BIN.setdefault((forge._flip(bone), g.mat, g.surf, g.sharp), []).append(g.mirrored())


def merged(gs):
    n = np.cumsum([0] + [len(g.v) for g in gs])
    r = Geo(np.vstack([g.v for g in gs]), [tuple(i + k for i in q) for g, k in zip(gs, n) for q in g.f],
            np.vstack([g.col for g in gs]), gs[0].mat, gs[0].sharp)
    r.p0, r.surf = np.vstack([g._p0() for g in gs]), gs[0].surf
    return r


DIRS = np.array([d / np.linalg.norm(d) for d in np.random.RandomState(1).normal(size=(24, 3))])


def flush():
    """Join the parts of each bone, leaving out faces that the bone's own parts hide from every side."""
    bones, cut = {}, 0
    for key, gs in BIN.items():
        bones.setdefault(key[0], []).append(merged(gs))
    for bone, gs in bones.items():
        n = np.cumsum([0] + [len(g.v) for g in gs])
        co = np.vstack([g.v for g in gs])
        tree = BVHTree.FromPolygons([tuple(p) for p in co], [tuple(i + k for i in q) for g, k in zip(gs, n) for q in g.f])
        for g in gs:
            keep = []
            for q in g.f:
                p = g.v[list(q)]
                c = p.mean(0)
                nn = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                L = np.linalg.norm(nn)
                nn = nn / L if L > 1e-12 else np.zeros(3)
                ring_ = p if len(q) <= 6 else p[::len(q) // 6]
                pts = [c] + [c * .15 + x * .85 for x in ring_] + ([c * .55 + x * .45 for x in ring_] if L > .004 else [])
                dd = np.where((DIRS @ nn)[:, None] > 0, DIRS, -DIRS)
                if any(tree.ray_cast(Vector(x + nn * .0015), Vector(d))[0] is None for x in pts for d in dd):
                    keep.append(q)
                else:
                    cut += len(q) - 2
            if not keep:
                continue
            used = np.unique(np.concatenate([np.array(q) for q in keep]))
            idx = np.zeros(len(g.v), int)
            idx[used] = np.arange(len(used))
            h = Geo(g.v[used], [tuple(idx[i] for i in q) for q in keep], g.col[used], g.mat, g.sharp)
            h.p0, h.surf = g._p0()[used], g.surf
            m.add(h, bone)
    print(f'  {cut} hidden triangles left out')


# ---------------------------------------------------------------- the clips: a pose for every frame

def pchip(f, keys):
    """Smooth through {frame: value} without overshoot, so holds hold."""
    fr = sorted(keys)
    x, y = np.asarray(fr, float), np.asarray([keys[q] for q in fr], float)
    if len(x) == 1 or f <= x[0]:
        return y[0]
    if f >= x[-1]:
        return y[-1]
    h = np.diff(x)
    d = np.diff(y, axis=0) / (h if y.ndim == 1 else h[:, None])
    k = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b, w1, w2 = d[i - 1], d[i], 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        k[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b)), 0)
    i = min(int(np.searchsorted(x, f, 'right')) - 1, len(x) - 2)
    t = (f - x[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * k[i]
            + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * k[i + 1])


def ramp(f, a, b, lo=0.0, hi=1.0):
    return float(lo + (hi - lo) * smoothstep(f, a, b))


def spike(f, a, p, b):
    """0 before a, 1 at p, 0 after b."""
    return ramp(f, a, p) * (1 - ramp(f, p, b))


def jolt(f, t0, decay=4.0, period=6.0):
    return 0.0 if f < t0 else math.exp(-(f - t0) / decay) * math.cos(2 * math.pi * (f - t0) / period)


def rot3(x=0, y=0, z=0):
    return Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_matrix()


def basis(a, b):
    a = Vector(a).normalized()
    b = Vector(b)
    b = (b - a * b.dot(a)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def bend(P, E, a, b, pole):
    """Middle and end of a two-part limb from P towards E."""
    d = E - P
    dist = d.length
    r = min(max(dist, abs(a - b) + 1e-3), (a + b) * .999)
    d.normalize()
    q = (pole - d * pole.dot(d)).normalized()
    x = (a * a + r * r - b * b) / (2 * r)
    return P + d * x + q * math.sqrt(max(a * a - x * x, 0)), P + d * r, dist - a - b


class Pose:
    """The body in one frame. D[bone] moves a point of the rest model to where it is now."""
    short = {}

    def __init__(s, mech):
        s.m, s.D, s.scale = mech, {}, {}

    def h(s, b):
        return V(*s.m.bones[b][0])

    def d(s, b):
        if b is None:
            return Matrix.Identity(4)
        if b not in s.D:
            p = s.m.bones[b][2]
            s.D[b] = s.d(p).copy() if p else Matrix.Identity(4)
        return s.D[b]

    def par(s, b):
        return s.d(s.m.bones[b][2])

    def world(s, b, pos, R):
        s.D[b] = Matrix.Translation(pos) @ R.to_4x4() @ Matrix.Translation(-s.h(b))

    def fk(s, b, x=0, y=0, z=0, loc=(0, 0, 0)):
        h = s.h(b)
        s.D[b] = s.par(b) @ Matrix.Translation(h + V(*loc)) @ rot3(x, y, z).to_4x4() @ Matrix.Translation(-h)

    def hinge(s, b, axis, deg, loc=(0, 0, 0)):
        h = s.h(b)
        s.D[b] = s.par(b) @ Matrix.Translation(h + V(*loc)) @ Matrix.Rotation(math.radians(deg), 4, V(*axis)) @ Matrix.Translation(-h)

    def pt(s, b, p):
        return s.d(b) @ V(*p)

    def limb2(s, b1, b2, end0, E, pole):
        """Aim two bones so that the rest point end0 of the second lands on E."""
        P0, K0, E0 = s.h(b1), s.h(b2), V(*end0)
        u0, v0 = K0 - P0, E0 - K0
        P = s.par(b1) @ P0
        K, E2, over = bend(P, E, u0.length, v0.length, pole)
        if over > .01:
            s.short[b2] = max(s.short.get(b2, 0), over)
        n0 = u0.cross(v0)
        n = (K - P).cross(E2 - K)
        s.world(b1, P, basis(K - P, n) @ basis(u0, n0).transposed())
        s.world(b2, K, basis(E2 - K, n) @ basis(v0, n0).transposed())
        return E2

    def piston(s, a, b):
        """A cylinder and its rod keep pointing at each other."""
        A0, B0 = s.h(a), s.h(b)
        A, B = s.par(a) @ A0, s.par(b) @ B0
        for n, p, d0, d in ((a, A, B0 - A0, B - A), (b, B, A0 - B0, A - B)):
            R = s.par(n).to_3x3()
            s.world(n, p, (R @ d0).rotation_difference(d).to_matrix() @ R)


class Mech(Monster):
    poser = None  # fn(pose, clip name, frame, length)

    def _weights(s, g):
        if g.w[0] == 'lin':
            (a, b), t = g.w[1:]
            return {a: 1 - t, b: t}
        if g.w[0] == 'like':  # lies on the body: takes the weights of the skin under it, so that it never sinks in
            b, near = g.w[2], []
            W = super()._weights(b)
            if not hasattr(s, 'kd'):
                s.kd = forge.KDTree(len(b.v))
                for i, p in enumerate(b.v):
                    s.kd.insert(p, i)
                s.kd.balance()
            near = [s.kd.find_n(p, 4) for p in g.v]
            idx = np.array([[q[1] for q in n] for n in near])
            k = 1 / (np.array([[q[2] for q in n] for n in near]) ** 2 + 1e-7)
            k /= k.sum(1, keepdims=True)
            return {n: (w[idx] * k).sum(1) for n, w in W.items()}
        return super()._weights(g)

    def _make_actions(s):
        ad = s.arm.animation_data_create()
        B = {b: s.arm.data.bones[b].matrix_local.to_quaternion() for b in s.bones}
        heads = {b: V(*q[0]) for b, q in s.bones.items()}
        for name, c in s.clips.items():
            L, data = c['length'], {b: [] for b in s.bones}
            for f in range(L + 1):
                P = Pose(s)
                s.poser(P, name, f, L)
                for b, (_, _, p) in s.bones.items():
                    M = s.par_inv(P, p) @ P.d(b)
                    lo = B[b].inverted() @ (M @ heads[b] - heads[b])
                    q = B[b].inverted() @ M.to_3x3().to_quaternion() @ B[b]
                    if data[b] and Quaternion(data[b][-1][3:7]).dot(q) < 0:
                        q.negate()
                    sc = P.scale.get(b, HIDDEN if b.startswith('fx') else 1)
                    data[b].append((*lo, *q, *((sc,) * 3 if np.isscalar(sc) else sc)))
            act = bpy.data.actions.new(name)
            ad.action = act
            s.arm.pose.bones[0].keyframe_insert('location', frame=0)
            bag = act.layers[0].strips[0].channelbag(ad.action_slot)
            for fc in list(bag.fcurves):
                bag.fcurves.remove(fc)
            for b, rows in data.items():
                a = np.array(rows)
                for path, k0, n in (('location', 0, 3), ('rotation_quaternion', 3, 4), ('scale', 7, 3)):
                    still = np.ptp(a[:, k0:k0 + n], 0).max() < 1e-6
                    fr = np.array([0, L]) if still else np.arange(L + 1)
                    for i in range(n):
                        fc = bag.fcurves.new(f'pose.bones["{b}"].{path}', index=i, group_name=b)
                        fc.keyframe_points.add(len(fr))
                        fc.keyframe_points.foreach_set('co', np.column_stack([fr, a[fr, k0 + i]]).ravel())
                        fc.keyframe_points.foreach_set('interpolation', np.ones(len(fr), np.int32))
                        fc.update()
            tr = ad.nla_tracks.new()
            tr.name = name
            tr.strips.new(name, 0, act)
            tr.mute = True
            c['action'] = act
            ad.action = None
        for b, over in Pose.short.items():
            print(f'reach: {b} is {over:.2f} m short')
        s.pose('idle', 0)
        for tr in ad.nla_tracks:
            tr.mute = tr.name != 'idle'

    @staticmethod
    def par_inv(P, p):
        return P.d(p).inverted() if p else Matrix.Identity(4)


m = Mech('jellop', 'Jellop, Syrup Stalker', deck='Candy', attribute='WATER', type='Beast', level=3, atk=1400, defense=1700,
         accent='#ff5f9e', range='melee', reach=3.2, lore='It has no bones to break and no footsteps to hear. '
         'The guards of the Sugar Palace look for it on the walls, and forget the floor.')

# ---------------------------------------------------------------- skeleton

B = m.bone
SIDES = (('.L', 1), ('.R', -1))
B('root', (0, 0, 0), (0, 0, .25))
B('body', (0, .10, .95), (0, -.12, .95), 'root')
B('hips', (0, .16, .95), (0, .62, .97), 'body')
B('chest', (0, .02, .95), (0, -.56, 1.01), 'body')
B('neck1', (0, -.56, 1.03), (0, -.76, 1.10), 'chest')
B('neck2', (0, -.76, 1.10), (0, -.98, 1.17), 'neck1')
B('head', (0, -1.00, 1.19), (0, -1.40, 1.19), 'neck2')
B('jaw', (0, -1.10, 1.115), (0, -1.40, 1.06), 'head')
B('ear.L', (.105, -1.03, 1.33), (.16, -.93, 1.46), 'head')
ARM = [(.205, -.46, 1.00), (.245, -.29, .64), (.225, -.46, .21)]
B('arm1.L', ARM[0], ARM[1], 'chest')
B('arm2.L', ARM[1], ARM[2], 'arm1.L')
B('paw.L', ARM[2], (.225, -.62, .05), 'arm2.L')
LEG = [(.150, .52, .96), (.215, .28, .62), (.205, .68, .34)]
B('leg1.L', LEG[0], LEG[1], 'hips')
B('leg2.L', LEG[1], LEG[2], 'leg1.L')
B('foot.L', LEG[2], (.205, .50, .05), 'leg2.L')
TAIL = [(0, .68, .98), (0, .90, .95), (0, 1.13, .87), (0, 1.37, .80), (0, 1.62, .80), (0, 1.85, .90), (0, 2.04, 1.07)]
TB = m.chain('tail', TAIL, 'hips')
m.mirror_bones()
SKIN = [b for b in m.bones if b not in ('root', 'jaw')]

# ---------------------------------------------------------------- the body: one fused skin

tb = lambda pts, r, **k: tube(pts, r, sides=k.pop('sides', 24), res=k.pop('res', 8), **k)
parts = [tb([(0, .80, .97), (0, .56, .985), (0, .26, .945), (0, -.08, .93), (0, -.40, .975), (0, -.62, 1.03), (0, -.74, 1.06)],
            [(.07, .08), (.175, .195), (.150, .185), (.190, .250), (.225, .285), (.180, .215), (.12, .14)]),
         tb([(0, -.52, 1.05), (0, -.76, 1.11), (0, -1.02, 1.19)], [(.180, .20), (.150, .170), (.130, .140)]),
         tb([(0, -.98, 1.20), (0, -1.10, 1.225), (0, -1.21, 1.215), (0, -1.31, 1.180), (0, -1.375, 1.165)], [(.14, .13), (.178, .142), (.152, .118), (.118, .078), (.082, .056)]),
         tb([(0, -1.06, 1.345), (0, -1.20, 1.315), (0, -1.365, 1.215)], [.04, .054, .040]),
         tb(TAIL, [.085, .070, .058, .050, .046, .050, .062])]
parts.append(tb([(0, 1.92, .955), (0, 2.03, 1.06), (0, 2.10, 1.18), (0, 2.125, 1.30)], [.050, .082, .062, .010]))
for q in (1, -1):
    X = lambda p, q=q: (p[0] * q, p[1], p[2])
    parts += [tb([X((.10, -.42, 1.16)), X((.20, -.46, 1.05)), X((.255, -.37, .84)), X((.250, -.29, .64)), X((.235, -.37, .44)), X((.225, -.46, .21)), X((.225, -.49, .11))],
                 [(.11, .15), (.162, .215), (.128, .168), (.086, .102), (.080, .094), (.063, .068), (.070, .070)]),
              tb([X((.225, -.44, .085)), X((.228, -.60, .070))], [(.098, .072), (.100, .066)]),
              tb([X((.08, .50, 1.05)), X((.165, .50, .93)), X((.215, .38, .76)), X((.215, .29, .61)), X((.210, .48, .47)), X((.205, .68, .34)), X((.205, .61, .19)), X((.205, .54, .09))],
                 [(.10, .13), (.150, .215), (.125, .170), (.088, .100), (.066, .080), (.052, .058), (.050, .054), (.066, .062)]),
              tb([X((.205, .56, .080)), X((.208, .42, .066))], [(.086, .068), (.090, .060)]),
              ball((.085, .090, .078), 20, 14).move(.095 * q, -1.12, 1.155), ball((.056, .058, .048), 18, 12).move(.050 * q, -1.345, 1.160),                                    # cheek
              tb([X((.030, -1.300, 1.262)), X((.092, -1.235, 1.312)), X((.160, -1.11, 1.338))], [.022, .040, .026]),   # brow
              tb([X((.115, -1.04, 1.30)), X((.150, -1.00, 1.385)), X((.172, -.955, 1.435))], [(.070, .046), (.066, .036), (.040, .024)], up=(0, 1, 0))]
    for i, dx in enumerate((-.062, -.021, .021, .062)):  # toes
        dy = -.018 * (1 - (abs(dx) / .062) ** 2)
        parts += [ball((.031, .050, .036), 16, 10).move(.228 * q + dx, -.675 + dy, .046), ball((.028, .045, .033), 16, 10).move(.208 * q + dx * .9, .345 + dy, .042)]
body = fuse(parts, voxel=.0165, smooth=7, tris=36000)
tree = BVHTree.FromPolygons([tuple(p) for p in body.v], body.f)
HEART = np.array([0, -.36, .97])


def skinrays(o, d):
    """Where rays from o along d meet the skin: points and outward normals."""
    o, d = np.broadcast_arrays(np.asarray(o, float), np.asarray(d, float))
    P, N = np.zeros_like(o), np.zeros_like(o)
    for i in np.ndindex(o.shape[:-1]):
        h = tree.ray_cast(Vector(o[i]), Vector(d[i]).normalized())
        if h[0] is None:
            h = tree.find_nearest(Vector(o[i] + d[i] * .4))
        P[i], N[i] = h[0], h[1]
    return P, N


def smooth_grid(N, n=2):
    """Even out the normals of a grid, so that what lies on the skin does not show its triangles."""
    for _ in range(n):
        Q = np.pad(N, ((1, 1), (1, 1), (0, 0)), 'edge')
        N = Q[1:-1, 1:-1] * 2 + Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]
        N /= np.linalg.norm(N, axis=-1, keepdims=True)
    return N


def sheet(P, N, h, face):
    """A grid of points raised by h over the skin, its faces turned to `face` side."""
    a, b = P.shape[:2]
    v = (P + smooth_grid(N) * h[..., None]).reshape(-1, 3)
    f = [(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(a - 1) for j in range(b - 1)]
    g = Geo(v, f, sharp=180)
    i, j = a // 2, b // 2
    p = v.reshape(a, b, 3)
    if np.dot(np.cross(p[i, j + 1] - p[i, j], p[i + 1, j] - p[i, j]), N[i, j]) < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def jelly(g):
    """Colour of the clear body: light where it is thin, deep where it is thick, hot round the coal."""
    v, n = g.v, g.normals()
    paint(g, 'P', 2, 1, .15, 1.30)
    up = smoothstep(n[:, 2], -.75, .75)
    c = g.col[:, :3]
    c[:] = c * up[:, None] + rgb('#c22a6e') * (1 - up[:, None])
    tip = np.maximum(smoothstep(v[:, 1], 1.0, 2.05), smoothstep(-v[:, 2], -.42, -.06) * .75)        # tail and paws thin out
    c[:] = c * (1 - tip[:, None] * .75) + rgb('#ffc9e0') * tip[:, None] * .75
    drop = smoothstep(v[:, 1], 1.80, 2.02)[:, None]
    c[:] = c * (1 - drop) + mix('#a3154e', '#e0427a', smoothstep(v[:, 2], .95, 1.30)) * drop
    r = np.linalg.norm((v - HEART) * (1, .80, 1), axis=1)
    hot = np.exp(-(r / .33) ** 4)
    c[:] = c * (1 - hot[:, None] * .85) + rgb('#e02448') * hot[:, None] * .85
    return g


SK = m.add(jelly(body), bones=SKIN, power=6)


def on_skin(g):
    g.w = ('like', SKIN, SK)
    m.add(g)



# the syrup mantle: poured over the back, it runs down in lobes that end in drops
DRIPS = [(-.555, 30, .058), (-.425, 64, .062), (-.275, 42, .056), (-.110, 12, .058), (.060, 44, .058), (.215, 46, .058), (.375, 26, .056), (.520, 50, .060)]
ys = np.linspace(-.665, .70, 124)
end = np.sqrt(np.clip(1 - np.abs((ys - .0175) / .6826) ** 5, 0, 1))
lobes = np.array([np.exp(-np.abs((ys - y0) / w) ** 2.2) * a for y0, a, w in DRIPS])
vs = np.concatenate([-1 + (1 - np.cos(np.linspace(0, np.pi / 2, 12))) * .5, np.linspace(-.5, .5, 17)[1:-1], (1 - (1 - np.cos(np.linspace(0, np.pi / 2, 12))) * .5)[::-1]])
E_ = np.stack([(44 + (lobes * k[:, None]).sum(0)) * end + .5 for k in (np.array([1, .85, 1.1, 1, .8, 1, 1.1, .9]), np.array([.9, 1, .85, 1.1, 1.1, .85, 1, 1]))], 1)
ang = np.radians(np.where(vs[None] < 0, E_[:, :1], E_[:, 1:]) * vs[None])
Yg = np.repeat(ys[:, None], len(vs), 1)
org = np.stack([np.zeros_like(Yg), Yg, np.interp(Yg, [-.7, -.4, 0, .3, .7], [1.02, .99, .95, .96, .97])], -1)
P, N = skinrays(org, np.stack([np.sin(ang), np.zeros_like(ang), np.cos(ang)], -1))
s_ = np.abs(vs)[None]
bead = np.exp(-((s_ - .90) / .09) ** 2) * np.clip(lobes.max(0) / 40, 0, 1)[:, None]
h = (.022 * (1 - s_ ** 10) ** .5 + .016 * bead * (1 - s_ ** 24)) * np.sqrt(np.clip(end, 0, 1))[:, None] - .010 * (s_ > .995) - .010 * (end[:, None] < .05)
mantle = paint(sheet(P, N, h, 1), 'M', 2, 1, .66, 1.30)
on_skin(mantle)


def window(o, d, up, ru, rv, h=.013, n=40, rings=13):
    """A round place where the skin is clear and the coal shows: white hot in the middle, dark at the rim."""
    d, up = np.asarray(d, float) / np.linalg.norm(d), np.asarray(up, float)
    sd = np.cross(d, up)
    r, a = np.meshgrid(np.linspace(0, 1, rings), np.linspace(0, 2 * np.pi, n + 1), indexing='ij')
    O = np.asarray(o, float) + sd * (np.cos(a) * r * rv)[..., None] + up * (np.sin(a) * r * ru)[..., None]
    P, N = skinrays(O, d)
    g = sheet(P, N, np.full(r.shape, h) - .017 * (r > .99), 1)
    t = r.ravel()
    flame = t + .10 * np.sin(a.ravel() * 5 + 1) * t * (1 - t) * 2 + .06 * np.sin(a.ravel() * 9) * t * (1 - t) * 2
    c = np.where((flame < .34)[:, None], mix('#fff3c4', '#ffb04a', smoothstep(flame, 0, .34)), np.where((flame < .62)[:, None], mix('#ffb04a', '#ff3a2c', smoothstep(flame, .34, .62)), mix('#ff3a2c', '#b0163e', smoothstep(flame, .62, 1))))
    g.col[:, :3] = c
    g.mat = CORE
    return g


for q in (1, -1):
    on_skin(window((.8 * q, -.115, .90), (-q, 0, 0), (0, 0, 1), .125, .150))
on_skin(window((0, -1.02, .675), (0, 1, .32), (0, -.305, .952), .105, .115))

# ---------------------------------------------------------------- head

# a mask of syrup poured over the skull: down the nose, round the eyes, dripping at the cheeks
ys = np.linspace(-1.392, -1.050, 60)
ml = np.array([np.exp(-np.abs((ys - y0) / w) ** 2.2) * a for y0, a, w in ((-1.352, 10, .040), (-1.225, 62, .056), (-1.115, 70, .046))])
end = np.sqrt(np.clip(1 - np.abs((ys + 1.221) / .171) ** 6, 0, 1))
E_ = ((20 + ml.sum(0)) * end + .5)[:, None]
ang = np.radians(E_ * vs[None])
Yg = np.repeat(ys[:, None], len(vs), 1)
org = np.stack([np.zeros_like(Yg), Yg, np.interp(Yg, [-1.40, -1.25, -1.1, -.95], [1.165, 1.195, 1.205, 1.18])], -1)
P, N = skinrays(org, np.stack([np.sin(ang), np.zeros_like(ang), np.cos(ang)], -1))
h = (.013 * (1 - s_ ** 10) ** .5 + .008 * np.exp(-((s_ - .90) / .09) ** 2) * np.clip(ml.max(0) / 60, 0, 1)[:, None] * (1 - s_ ** 24)) * np.sqrt(np.clip(end, 0, 1))[:, None] - .008 * (s_ > .995) - .008 * (end[:, None] < .05)
on_skin(paint(sheet(P, N, h, 1), 'M', 2, 1, 1.02, 1.42))
for q in (1, -1):  # narrow eyes in dark sockets, higher outside
    d = np.array([-.62 * q, 1, -.10])
    d /= np.linalg.norm(d)
    ex = np.cross(d, (0, 0, 1)) * (-q)
    ex /= np.linalg.norm(ex)
    ez = np.cross(ex, d) * 1
    ez = ez if ez[2] > 0 else -ez
    c0 = np.array([.098 * q, -1.225, 1.262])
    for w, hh, k, mat, lift in ((.080, .040, 'D', None, .019), (.064, .0215, 'W', EYE, .025)):
        t, u = np.meshgrid(np.linspace(-1, 1, 19), np.linspace(-1, 1, 9), indexing='ij')
        z = np.where(u > 0, .55, 1.0) * u * hh * np.clip(1 - np.abs(t) ** 2.2, 0, 1) ** .8 + .36 * t * w * .9
        O = c0 - d * .5 + ex * (t * w)[..., None] + ez * z[..., None]
        P, N = skinrays(O, d)
        g = paint(sheet(P, N, lift * (1 - .8 * (np.abs(u) > .99)) * np.ones_like(t), 1), k)
        if mat:
            g.mat, g.surf = mat, None
            g.paint('#ffffff')
        m.add(g, 'head')
put('head', paint(ball((.036, .026, .021), 24, 14).move(0, -1.418, 1.190), 'D'))
put('head', paint(tb([(0, -1.08, 1.098), (0, -1.22, 1.103), (0, -1.345, 1.112)], [(.10, .030), (.094, .024), (.062, .016)]), 'D'))
jaw = tb([(0, -1.02, 1.105), (0, -1.12, 1.080), (0, -1.24, 1.070), (0, -1.335, 1.078), (0, -1.372, 1.088)], [(.100, .055), (.115, .050), (.100, .042), (.072, .034), (.040, .022)])
paint(jaw, 'P', 2, .95, .98, 1.18)
m.add(jaw, 'jaw')
put('jaw', paint(tb([(0, -1.09, 1.114), (0, -1.22, 1.106), (0, -1.330, 1.108)], [(.084, .018), (.076, .014), (.046, .010)]), 'D'))
fang = lambda p, L, r, up: paint(tb([p, np.add(p, (0, .004, up * L * .5)), np.add(p, (0, .016, up * L))], [r, r * .78, r * .30], sides=12, res=4), 'W')
for q in (1, -1):
    put('head', [fang((.062 * q, -1.345, 1.125), .098, .0185, -1), fang((.024 * q, -1.375, 1.125), .034, .012, -1)] + [fang((x * q, y, 1.110), .042, .0145, -1) for x, y in ((.078, -1.275), (.084, -1.215))])
    put('jaw', [fang((.048 * q, -1.350, 1.095), .072, .0160, 1)] + [fang((x * q, y, 1.090), .036, .013, 1) for x, y in ((.070, -1.27), (.076, -1.21))])

# ---------------------------------------------------------------- collar of rock sugar, claws of caramel

NC = np.array([0, -.690, 1.085])
AXN = np.array([0, -.94, .34])
AXN /= np.linalg.norm(AXN)
UPN = np.cross((1, 0, 0), AXN)
UPN = UPN if UPN[2] > 0 else -UPN


def sugar(L, r):
    """A rounded six-sided crystal."""
    a = np.linspace(0, 2 * np.pi, 6, endpoint=False)
    o = []
    for i in range(6):  # each edge of the prism is a small round
        p, q0, q1 = [np.array([math.cos(x), math.sin(x)]) for x in (a[i], a[i - 1], a[(i + 1) % 6])]
        o += [p * .86 + q0 * .14, p * .97 + (q0 + q1) * .0, p * .86 + q1 * .14]
    g = tube([(0, 0, 0), (0, 0, L * .30), (0, 0, L * .68), (0, 0, L * .90), (0, 0, L)], [r * .72, r, r * .96, r * .52, r * .20], section=o, res=2, cap='round', up=(0, 1, 0), sharp=36)
    return paint(g, 'S')


for row, (cnt, off, rad, tilt, L0) in enumerate(((13, .045, .92, 48, .150), (12, -.030, .94, 66, .105))):
    for i in range(cnt):
        a = 2 * math.pi * (i + .5 * (row == 1)) / cnt + math.pi / 2
        d = np.cos(a) * np.array([1.0, 0, 0]) + np.sin(a) * UPN
        o = NC - AXN * off
        P, N = skinrays(o, d)
        big = .72 + .62 * float(smoothstep(math.sin(a), -.7, 1.0))
        t = math.radians(tilt)
        put('neck1', sugar(L0 * big, (.050 if row == 0 else .038) * (.80 + .28 * big)), at(tuple(P - d * .030), d * math.sin(t) - AXN * math.cos(t), tuple(AXN)))
rg = []
for a in np.linspace(0, 2 * np.pi, 44, endpoint=False):
    d = np.cos(a) * np.array([1.0, 0, 0]) + np.sin(a) * UPN
    rg.append(skinrays(NC + AXN * .035, d)[0] + d * .004)
rg = np.array(rg)
g = tube(np.vstack([rg, rg[:2]]), .024, sides=14, res=2, cap='none', sharp=180)
put('neck1', paint(g, 'C'))
for q, sd in SIDES:
    for bone, x0, y0, z0, k in (('paw' + q, .228, -.708, .044, 1.0), ('foot' + q, .208, .315, .040, .85)):
        for dx in (-.062, -.021, .021, .062):
            dy = -.018 * (1 - (abs(dx) / .062) ** 2)
            p = np.array([x0 * sd + dx * (1 if k == 1 else .9), y0 + dy, z0])
            put(bone, paint(tb([p + (0, .025, .012), p + (0, -.022 * k, .012), p + (0, -.056 * k, -.006), p + (0, -.074 * k, -.028)], [.0175, .0165, .0115, .0055], sides=12, res=3), 'C', 1, 1, y0 + .03, y0 - .09))
flush()
NBODY = sum(len(q) - 2 for g in m.parts for q in g.f)


# ---------------------------------------------------------------- effects

WHITE, ROSE, PINK, CHERRY, DEEP, HOT = '#fff6fa', '#ffc3dd', '#ff7fb4', '#c2185b', '#7a0f3e', '#ff7a45'
FO = (0, 0, .5)  # hidden effects wait here, inside the body
FXB, UPRIGHT = {}, set()  # the bones of upright effects run along +Z


def fxb(name, up=False):
    B(name, FO, tuple(np.add(FO, (0, 0, .3) if up else (0, -.3, 0))))   # no parent: the root is squashed when it melts
    FXB[name] = []
    if up:
        UPRIGHT.add(name)
    return FXB[name]


def spun(rows, seg=16, star=0.0, turn=0.0):
    """Open shell of revolution along -Y. rows: (distance, radius, colour, alpha); star makes every other point stand out."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False) + turn
    k = 1 + star * np.where(np.arange(seg) % 2, 1, -1)
    v = [(r * kk * math.cos(t), -y, r * kk * math.sin(t)) for y, r, _, _ in rows for t, kk in zip(a, k)]
    c = [(*rgb(col), al) for _, _, col, al in rows for _ in a]
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(rows) - 1) for j in range(seg)]
    return Geo(v, f, c, 'fx', 180)


def needle(p, d, w, c0, c1, a0=1.0, a1=.0, at_=.3):
    """Two crossed slim diamonds from p along the vector d."""
    p, d = np.asarray(p, float), np.asarray(d, float)
    n = np.cross(d, (.3, .2, .9))
    n = n / np.linalg.norm(n) * w / 2
    b = np.cross(d, n)
    b = b / np.linalg.norm(b) * w / 2
    v, c = [], []
    for q in (n, b):
        v += [p, p + d * at_ + q, p + d, p + d * at_ - q]
        c += [(*rgb(c0), a0 * .6), (*rgb(c0), a0), (*rgb(c1), a1), (*rgb(c0), a0)]
    return Geo(v, [(0, 1, 2, 3), (4, 5, 6, 7)], c, 'fx', 180)


def puff(p, r, top='#fff4e2', low='#b7a2cc', al=.95, seg=8, rings=5, half=False):
    if half:  # the part above the ground
        g = lat([(r * math.cos(a), r * math.sin(a)) for a in np.radians([-14, 14, 40, 66])] + [(0, r)], seg).move(*p)
    else:
        g = ball(r, seg, rings).move(*p)
    g.grad(low, top, 'z', a0=al, a1=al)
    g.mat, g.surf = 'fx', None
    return g


def star(n, seed, r0, r1, w, c0, c1, lift=0.0, front=None):
    """Needles in even directions; front = narrowest angle to -Y kept free of them."""
    rs, o = np.random.RandomState(seed), []
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996 + seed
        d = np.array([math.sqrt(1 - z * z) * math.cos(a), z, math.sqrt(1 - z * z) * math.sin(a) + lift])
        L = r1 * (.65 + .35 * rs.rand() + (.25 if i % 3 == 0 else 0))
        o.append(needle(d * r0, d * L, w * (.8 + .4 * rs.rand()), c0, c1, .95, .0))
    return o


def hoop(r, w, col, a=.95, seg=28, y=0.0, n=0):
    """Flat ring around the axis, bright in the middle of its width."""
    return spun([(y, r - w / 2, col, 0), (y, r, col, a), (y, r + w / 2, col, 0)], n or seg, turn=math.pi / 6 if n == 6 else 0)


BL = 5.05  # beam length in the model
def solid(g, low, top, lo=None, hi=None, al=1.0):
    """A thick, glossy looking piece of syrup: dark below, light on top."""
    g.grad(low, top, 'z', lo=lo, hi=hi, a0=al, a1=al)
    v, n = g.v, g.normals()
    g.col[:, :3] = g.col[:, :3] * (1 - (s_ := smoothstep(n[:, 2] * .8 - n[:, 0] * .35 - n[:, 1] * .35, .80, .93))[:, None] * .85) + rgb(WHITE) * s_[:, None] * .85
    return g


def pool(R, seed, h=.055):
    """A pool with a rounded rim and soft lobes."""
    a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    w = R * (1 + .10 * np.sin(3 * a + seed) + .07 * np.sin(5 * a + 2 * seed) + .04 * np.sin(8 * a + seed))
    rings = [np.stack([w * k * np.cos(a), w * k * np.sin(a), np.full(72, z)], 1) for k, z in ((1.0, .0), (1.0, h * .5), (.97, h * .9), (.90, h), (.70, h * .86), (.40, h * .82))] + [np.array([[0, 0, h * .82]])]
    return forge._stitch(rings, False, 180)


def tongue(p, d, L, r, bend=.35):
    """A thrown string of syrup with a drop at its end."""
    p, d = np.asarray(p, float), np.asarray(d, float) / np.linalg.norm(d)
    dn = np.array([0, 0, -1.0])
    pts = [p + d * L * t + dn * bend * L * t * t for t in (0, .3, .6, .85, 1.0)]
    return tube(pts, [r * 1.15, r * .72, r * .50, r * .85, r * .35], sides=10, res=3)


for i in range(2):
    e = fxb(f'fx_pool{i + 1}', True)
    g = pool(.98, 1.3 + 2 * i).grad(DEEP, '#e0427a', 'z', lo=0, hi=.055, a0=1, a1=1)
    r = np.hypot(g.v[:, 0], g.v[:, 1])
    g.tint(ROSE, smoothstep(r, .74, .86) * smoothstep(-r, -.98, -.90) * .7)
    e.append(g)
e = fxb('fx_crown', True)  # the splash: a crown of tongues
for i in range(14):
    a = 2 * math.pi * i / 14
    L = .62 + .24 * (i % 3) / 2
    d = (math.cos(a) * .62, math.sin(a) * .62, 1.0)
    e.append(solid(tongue((.52 * math.cos(a), .52 * math.sin(a), -.03), d, L, .085), CHERRY, ROSE, 0, .8))
for i in range(2):
    e = fxb(f'fx_drops{i + 1}', True)
    for j in range(11):
        a = j * 2.39996 + i
        z = .35 + .65 * ((j * .618 + .3 * i) % 1)
        q = math.sqrt(1 - z * z) + .25
        e.append(solid(ball(.052 + .022 * (j % 3), 14, 9).move(.8 * q * math.cos(a), .8 * q * math.sin(a), .8 * z), CHERRY, ROSE))
e = fxb('fx_wave')  # the running wave: a curling lip of syrup, highest in the middle
xs = np.linspace(-1, 1, 41)
prof = np.array([(1.30, .0), (.92, .14), (.55, .34), (.25, .62), (.02, .86), (-.22, .98), (-.46, .96), (-.60, .82), (-.60, .68), (-.50, .60), (-.42, .66), (-.34, .74), (-.22, .72), (-.12, .54), (-.10, .28), (-.16, .0)])
prof = spline(prof, 4)
hh = np.cos(xs * np.pi / 2) ** .62
V_ = np.array([[(x * 1.05, y * (.35 + .65 * k) * .85 + .42 * x * x, z * k * .82) for y, z in prof] for x, k in zip(xs, hh)])
b = len(prof)
g = Geo(V_.reshape(-1, 3), [(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(40) for j in range(b - 1)], sharp=180)
if g.normals()[20 * b + 14][2] < 0:
    g.f = [q[::-1] for q in g.f]
t = np.tile(np.linspace(0, 1, b), 41)
lip = np.exp(-((t - .47) / .09) ** 2)
g.col[:, :3] = np.where((t < .47)[:, None], mix(DEEP, PINK, smoothstep(t, .0, .42)), mix(PINK, DEEP, smoothstep(t, .50, .78)))
g.col[:, :3] = g.col[:, :3] * (1 - lip[:, None]) + rgb(WHITE) * lip[:, None]
for c_ in (-.55, .05, .62):  # long light lines along its back
    ln = np.exp(-((g.v[:, 0] - c_ * 1.05) / .045) ** 2) * smoothstep(t, .06, .16) * smoothstep(-t, -.40, -.32)
    g.tint(ROSE, ln * .8)
e.append(g)
for i in range(7):
    x = -.78 + .26 * i
    e.append(solid(ball(.055 + .02 * (i % 2), 14, 9).move(x, -.56 + .4 * x * x, .92 * math.cos(x * 1.4) + .05), CHERRY, ROSE))
e = fxb('fx_trail', True)  # what the wave leaves on the floor
n_ = 26
yy = np.linspace(0, 1, n_)
wd = .62 * np.sin(np.pi * np.clip(yy * .96 + .04, 0, 1)) ** .45 * (1 + .10 * np.sin(yy * 21))
rows = [(-1, .0, CHERRY), (-.97, .02, CHERRY), (-.86, .034, ROSE), (-.70, .03, PINK), (0, .028, '#e0427a'), (.70, .03, PINK), (.86, .034, ROSE), (.97, .02, CHERRY), (1, .0, CHERRY)]
e.append(Geo([(k * w, y - .5, z) for y, w in zip(yy, wd) for k, z, _ in rows], [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9) for i in range(n_ - 1) for j in range(8)], [(*rgb(c), 1) for _ in yy for _, _, c in rows], 'fx', 180))
for name, sg in (('fx_biteU', 1), ('fx_biteL', -1)):  # a bite of light: two rows of rounded fangs
    e = fxb(name)
    a = np.radians(np.linspace(18, 162, 31))
    R, wv = .80, .15 * np.sin(np.linspace(0, np.pi, 31)) ** .6 + .01
    rows = ((-1, PINK, 0), (-.7, PINK, .95), (0, WHITE, 1), (.7, PINK, .95), (1, PINK, 0))
    e.append(Geo([((R + k * w) * math.cos(x), -.30 * math.sin(x), sg * (R + k * w) * math.sin(x) * .85) for x, w in zip(a, wv) for k, _, _ in rows],
                 [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(30) for j in range(4)], [(*rgb(c), al) for _ in a for _, c, al in rows], 'fx', 180))
    for i in range(7):
        x = math.radians(90 + 19 * (i - 3))
        L = (.52, .34, .40, .26)[abs(i - 3)] if i != 3 else .30
        L = {0: .26, 1: .30, 2: .56, 3: .30}[3 - abs(i - 3)]
        p = np.array([R * math.cos(x), -.30 * math.sin(x), sg * R * math.sin(x) * .85])
        g = tube([p, p + (0, 0, -sg * L * .5), p + (0, .02, -sg * L)], [(.085, .05), (.062, .036), (.014, .010)], sides=12, res=4)
        e.append(g.grad(WHITE, PINK, 'z', a0=1, a1=1) if sg > 0 else g.grad(PINK, WHITE, 'z', a0=1, a1=1))
e = fxb('fx_hit')
e += star(18, 6, .10, .85, .16, WHITE, PINK) + [ball(.22, 18, 11).paint(WHITE, 1)]
e = fxb('fx_ring')
e.append(spun([(0, .84, PINK, 0), (0, .89, PINK, .95), (0, .95, WHITE, 1), (0, 1.0, PINK, .95), (0, 1.03, PINK, 0)], 48))
e = fxb('fx_coal')  # the core flares
e += star(14, 9, .05, .60, .11, '#fff3c4', HOT) + [ball(.10, 16, 10).paint('#fff3c4', 1)]
for i in range(3):  # one falling drop, and the ring it makes
    e = fxb(f'fx_drop{i + 1}', True)
    e.append(solid(lat([(0, 0), (.028, .008), (.040, .034), (.030, .066), (.012, .105), (0, .135)], 14, 'M', 2), CHERRY, ROSE))
    e = fxb(f'fx_dring{i + 1}', True)
    e.append(spun([(0, .60, PINK, 0), (0, .74, PINK, .95), (0, .88, WHITE, 1), (0, 1.0, CHERRY, .9), (0, 1.03, CHERRY, 0)], 32).rot(90, 0, 0).move(0, 0, .02))
# the shell of hard candy: a cut dome, clear panes with bright rounded edges
DC, DR = np.array([0, -.02, 0]), (1.08, 1.62, 1.62)


def dome_pt(el, az, k=1.0):
    c = math.cos(math.radians(el))
    return DC + np.array([DR[0] * c * math.cos(az), DR[1] * c * math.sin(az), DR[2] * math.sin(math.radians(el))]) * k


ND = 9
ringD = [[dome_pt(el, 2 * math.pi * (i + of) / ND) for i in range(ND)] for el, of in ((0, 0), (33, .5), (63, 0))]
top = dome_pt(90, 0)
tri = []
for i in range(ND):
    A, C, D = ringD
    j = (i + 1) % ND
    tri += [(A[i], A[j], C[i]), (C[i], A[j], C[j]), (C[i], C[j], D[j]), (C[i], D[j], D[i]), (D[i], D[j], top)]
e = fxb('fx_dome', True)
e2 = fxb('fx_edges', True)
for i, q in enumerate(tri):  # each cut face: clear in the middle, thicker towards its edges, some catch the light
    q = [np.asarray(p) for p in q]
    c = np.mean(q, 0)
    mid_, inn = [c + (p - c) * .86 for p in q], [c + (p - c) * .45 for p in q]
    shine = (i * 7) % 11 in (0, 4)
    col, al = (WHITE, .55) if shine else (mix(PINK, ROSE, ((i * 5) % 7) / 7), .34 + .05 * (i % 3))
    g = Geo(q + mid_ + inn, [(k + j, k + (j + 1) % 3, k + 3 + (j + 1) % 3, k + 3 + j) for k in (0, 3) for j in range(3)] + [(6, 7, 8)], mat='fx')
    g.col = np.array([(*rgb('#ff5f9e'), .80)] * 3 + [(*rgb(col), al + .12)] * 3 + [(*rgb(col), al)] * 3)
    e.append(g)
seen = set()
for q in tri:
    for k in range(3):
        a, b = np.asarray(q[k]), np.asarray(q[(k + 1) % 3])
        key = tuple(sorted((tuple(np.round(a, 3)), tuple(np.round(b, 3)))))
        if key not in seen:
            seen.add(key)
            e2.append(tube([a, b], [.014, .014], sides=6, res=1).grad(ROSE, WHITE, 'z', a0=1, a1=1))
for name, gs in FXB.items():
    for g in gs:
        g.mat, g.surf, g.sharp = 'fx', None, 180
    m.add(merged(gs).move(*FO), name)

# ---------------------------------------------------------------- motion

KEYS = [n + q for n in 'ah' for q, _ in SIDES]          # a: fore, h: hind
END = {'a': 'arm', 'h': 'leg'}
HOLD = {'a': ('paw', ARM[2]), 'h': ('foot', LEG[2])}
sgn = lambda k: 1 if k.endswith('.L') else -1


def ready():
    """Every channel of the body, in the ready stance: low and drawn out, shoulders high, head down."""
    foot = {k: [HOLD[k[0]][1][0] * sgn(k), HOLD[k[0]][1][1], 0, 0] for k in KEYS}
    foot['a.L'][1] -= .24
    foot['a.R'][1] += .12
    foot['h.L'][1] += .16
    foot['h.R'][1] -= .14
    return dict(root=(1, 1), at=[0, 0], turn=0.0, body=[0, 0, -.08, 3, 0, 0], hips=[2, 0, 0], chest=[3, 0, 0], neck=[13, 0, 0], head=[-22, 0, 0], jaw=5.0, ear=[-6, 0],
                tail=[[-4, 0]] * 6, foot=foot, fx=[])


def apply(P, s):
    """root = (height, width) of the melting body; at = where it stands."""
    P.fk('root', 0, 0, s['turn'], loc=(*s['at'], 0))
    P.scale['root'] = (s['root'][1], s['root'][0], s['root'][1])
    RT = P.d('root')
    P.fk('body', *s['body'][3:], loc=s['body'][:3])
    P.fk('hips', *s['hips'])
    P.fk('chest', *s['chest'])
    P.fk('neck1', *[q * .55 for q in s['neck']])
    P.fk('neck2', *[q * .45 for q in s['neck']])
    P.fk('head', *s['head'])
    P.fk('jaw', s['jaw'])
    for q, sd in SIDES:
        P.fk('ear' + q, s['ear'][0], s['ear'][1] * sd, 0)
    for b, a in zip(TB, s['tail']):
        P.fk(b, a[0], 0, a[1])
    for k in KEYS:
        e, h0 = HOLD[k[0]]
        x, y, z, tilt = s['foot'][k]
        R = RT.to_3x3() @ rot3(tilt)
        T = RT @ V(x, y, z + (.05 if tilt else 0) * abs(tilt) / 40 + h0[2])
        b1, b2 = END[k[0]] + '1' + k[1:], END[k[0]] + '2' + k[1:]
        P.limb2(b1, b2, m.bones[e + k[1:]][0], T, RT.to_3x3() @ (V(.18 * sgn(k), 1, 0) if k[0] == 'a' else V(.18 * sgn(k), -1, .1)))
        P.world(e + k[1:], T, R)
    rest_ = P.pt('body', (0, 0, .95))
    for b in FXB:  # effects that are off travel with the body, so that not even a speck shows
        P.world(b, rest_, Matrix.Identity(3))
    for e in s['fx']:
        b, pos, R, sc = e(P) if callable(e) else e
        P.world(b, V(*pos), R)
        P.scale[b] = sc if np.isscalar(sc) or b not in UPRIGHT else (sc[0], sc[2], sc[1])  # sc is width, depth, height


def add(s, k, *d):
    s[k] = [a + b for a, b in zip(s[k], d)]


def lash(s, f, L, amp=9, cyc=1.0, lift=(0, 0), env=1.0, phase=0.0):
    """The tail swings from its root outwards; at the ends of a clip it hangs as idle starts."""
    for i in range(6):
        w = math.sin(2 * math.pi * (cyc * f / L - .12 * i + phase)) + 0.0
        w0 = math.sin(-2 * math.pi * .12 * i)
        s['tail'] = [list(t) for t in s['tail']]
        s['tail'][i][1] += amp * w * env + 9 * w0 * (1 - env)
        s['tail'][i][0] += lift[0] + lift[1] * i


def pool_at(s, n, p, f, keys, squash=1.0):
    z = pchip(f, keys)
    if z > .02:
        s['fx'].append((f'fx_pool{n}', (p[0], p[1], .004 * n), rot3(0, 0, 12 * n + 1.5 * f), (z, z * 1.25, squash * min(1, z * 1.5))))


def drops(s, n, p, f, t0, T=16, size=1.0):
    """Thrown drops: they spread, rise and fall."""
    t = (f - t0) / T
    if 0 <= t < 1:
        q = size * (.25 + 1.0 * (1 - (1 - t) ** 1.6))
        k = 1 - .95 * float(smoothstep(t, .75, 1))
        s['fx'].append((f'fx_drops{n}', V(*p) + V(0, 0, max(.75 * size * t - 1.7 * size * t * t, -.35 * size)), rot3(0, 0, 60 * n), (q * k, q * k, q * k)))


def crown(s, p, f, t0, T=15, size=1.0):
    t = (f - t0) / T
    if 0 <= t < 1:
        w = size * (.40 + .75 * (1 - (1 - t) ** 2))
        hgt = size * max(math.sin(math.pi * min(1, t * .92 + .10)) ** .8 * 1.05, .03)
        s['fx'].append(('fx_crown', p, rot3(0, 0, 20), (w, w, hgt)))


def drip(s, n, p, f, t0, z0):
    """One drop lets go, falls and makes a ring."""
    t = f - t0
    if t < 0:
        return
    fall = math.sqrt(z0 / .010)
    if t < 7:
        q = t / 7
        s['fx'].append((f'fx_drop{n}', (p[0], p[1], z0 - .10 * q), rot3(), (q, q, .6 + .5 * q)))
    elif t < 7 + fall:
        u = t - 7
        s['fx'].append((f'fx_drop{n}', (p[0], p[1], max(z0 - .10 - .010 * u * u, .0)), rot3(), (.9, .9, 1.25)))
    elif t < 7 + fall + 9:
        u = (t - 7 - fall) / 9
        q = .05 + .17 * (1 - (1 - u) ** 2)
        s['fx'].append((f'fx_dring{n}', (p[0], p[1], 0), rot3(), (q * (1 - .9 * float(smoothstep(u, .7, 1))),) * 2 + (1,)))


HEART_ = (0, -.36, .97)


def coal(s, f, keys):
    z = pchip(f, keys)
    if z > .03:
        z *= 1.07 if f % 2 else .95
        for_ = lambda P: ('fx_coal', P.pt('chest', (0, -.70, .84)), P.d('chest').to_3x3() @ rot3(0, 9 * f, 0), (z, z, z))
        s['fx'].append(for_)


def idle(s, f, L):
    w = lambda n=1, p=0.0: math.sin(2 * math.pi * (n * f / L + p)) - math.sin(2 * math.pi * p)
    add(s, 'body', .018 * w(1, .1), .012 * w(1), .016 * w(2, .1), .7 * w(2, .2), 1.4 * w(1, .1), 1.2 * w(1))
    add(s, 'chest', .9 * w(2, .3), 0, 1.5 * w(1, .2))
    look = lambda g: pchip(g, {0: 0, 8: 0, 20: 17, 36: 17, 50: -22, 66: -22, 80: 0, 90: 0})
    add(s, 'neck', pchip(f, {0: 0, 20: 3, 36: 3, 50: -4, 66: -4, 80: 0, 90: 0}), 0, .5 * look(max(f - 2, 0)))
    add(s, 'head', pchip(f, {0: 0, 20: -2, 36: -2, 50: 4, 66: 4, 80: 0, 90: 0}), .25 * look(f), .6 * look(f))
    s['jaw'] += 5 * w(1, .75)
    s['ear'] = [-6 - 16 * (spike(f, 26, 28, 32) + spike(f, 56, 58, 62)), 0]
    lash(s, f, L, 9)
    for i in range(6):
        s['tail'][i][0] += 2.5 * w(1, .1 - .1 * i)
    drip(s, 1, (.300, -.40), f, 4, .74)
    drip(s, 2, (-.300, -.36), f, 34, .72)
    drip(s, 3, (.245, .46), f, 56, .78)


HIT = 36
TGT = -1.95   # how far the wave carries the beast


def attack(s, f, L):
    k = pchip(f, {0: 0, 9: 1, 14: .4, 18: 0, L: 0})                               # gathers itself
    flat_ = pchip(f, {0: 0, 9: 0, 17: 1, 28: 1, 33: 0, L: 0})                     # melted
    leap = pchip(f, {0: 0, 28: 0, 33: .85, HIT: 1, 41: .75, 48: 0, L: 0})         # stands up over the target
    snap = pchip(f, {0: 0, 28: 0, 32: 1, HIT - 1: 1, HIT + 1: 0, L: 0})
    y = pchip(f, {0: 0, 9: .16, 16: .05, 29: TGT * 1.02, 33: TGT, 47: TGT, 50: TGT + .06, 60: -.10, 63: .02, 68: 0, L: 0})
    jump = math.sin(math.pi * float(np.clip((f - 50) / 11, 0, 1)))                # springs home
    s['at'] = [0, y]
    wob = jolt(f, 33, 4, 6) * .06 + jolt(f, 62, 3.5, 6) * .05
    s['root'] = (max(1 - .90 * flat_ + .10 * leap + wob, .08), 1 + .16 * flat_ - .05 * leap - wob * .6)
    s['body'] = [0, .10 * k - .28 * leap, -.08 - .16 * k + .44 * leap + .30 * jump - .06 * jolt(f, 62, 3, 6), 3 - 1 * k - 40 * leap - 10 * math.sin(2 * math.pi * float(np.clip((f - 50) / 11, 0, 1))), 0, 0]
    s['hips'] = [2 + 4 * k - 12 * leap, 0, 0]
    s['chest'] = [3 + 5 * k - 6 * leap + 16 * spike(f, HIT - 1, HIT + 1, HIT + 9), 0, 0]
    s['neck'] = [13 + 8 * k + 16 * leap - 18 * snap + 22 * spike(f, HIT - 1, HIT + 1, HIT + 9) - 6 * jump, 0, 0]
    s['head'] = [-22 - 4 * k + 40 * leap - 20 * snap + 4 * jump, 0, 0]
    s['jaw'] = 5 + 8 * k + 56 * snap + 10 * pchip(f, {0: 0, 38: 0, 43: 1, 48: 0, L: 0}) - 5 * spike(f, HIT, HIT + 1, HIT + 5)
    s['ear'] = [-6 - 30 * k - 34 * leap - 20 * jump, 0]
    lash(s, f, L, 9 + 10 * leap, 1.0, (9 * k + 10 * leap - 12 * jump, -1.0 * k - 2 * leap), env=pchip(f, {0: 1, L: 1}))
    for q in KEYS:
        ft = s['foot'][q]
        if q[0] == 'a':
            sw = pchip(f, {0: 0, 29: 0, 33: 1, HIT: .75, HIT + 2: -.2, 41: .05, 47: 0, L: 0})
            ft[0] += (.10 * leap) * sgn(q)
            ft[1] += -.62 * leap + (-ft[1] - .46) * .5 * leap
            ft[2] += .98 * leap + .20 * sw
            ft[3] -= 48 * leap - 22 * sw
        ft[2] += (.40 if q[0] == 'a' else .32) * jump
        ft[3] += (-20 if q[0] == 'a' else 40) * jump
    fx = s['fx'].append
    pool_at(s, 1, (0, .10), f, {0: 0, 8: 0, 16: 1.10, 23: .85, 32: .03, L: 0})
    pool_at(s, 2, (0, TGT - .15), f, {0: 0, 25: 0, 33: 1.05, 46: .95, 57: .03, L: 0})
    if 14 < f < 34:  # the wave runs ahead of the melted body
        w = pchip(f, {14: .03, 19: .78, 26: 1.12, 29: 1.0, 33: .03})
        yw = y - pchip(f, {14: .75, 19: 1.30, 30: 1.40, 34: 1.55})
        fx(('fx_wave', (0, yw, 0), rot3(-4 * math.sin(f)), (min(1, w + .1), min(1, w + .1), w)))
        t1 = y + .2
        t0 = .35 + (t1 - .35) * ramp(f, 26, 33)
        w2 = pchip(f, {14: .03, 19: .9, 27: 1, 33: .3})
        fx(('fx_trail', (0, (t0 + t1) / 2, .012), rot3(), (w2, max(t0 - t1, .05), 1)))
    H = V(0, -3.05, 1.12)
    crown(s, (0, TGT - .35, .02), f, 29, 15, 1.10)
    drops(s, 1, (0, TGT - .5, .35), f, 30, 17, 1.15)
    drops(s, 2, (0, -3.05, .95), f, HIT, 15, 1.0)
    if 30 < f < HIT + 9:  # jaws of light shut round the target
        op = pchip(f, {30: .10, 33: .62, HIT - 1: .66, HIT + 1: -.10, HIT + 9: -.02})
        z = pchip(f, {30: .05, 33: 1.05, HIT: 1.12, HIT + 4: 1.0, HIT + 9: .04})
        fx(('fx_biteU', H + V(0, 0, op - .30 * z), rot3(12), (z, z, z)))
        fx(('fx_biteL', H - V(0, 0, op - .30 * z), rot3(-12), (z, z, z)))
    if HIT <= f < HIT + 10:
        z = pchip(f, {HIT: .6, HIT + 1: 1.45, HIT + 4: 1.05, HIT + 10: .04})
        fx(('fx_hit', H, rot3(0, 17 * f, 0), (z, z, z)))
        t = (f - HIT) / 10
        q = (.3 + 1.15 * (1 - (1 - t) ** 2)) * (1 - .95 * float(smoothstep(t, .72, 1)))
        fx(('fx_ring', H + V(0, .12, 0), rot3(-25), (q, 1, q)))
    crown(s, (0, -.12, .02), f, 61, 9, .42)


BLOW = 33


def defend(s, f, L):
    k = pchip(f, {0: 0, 3: -.08, 11: 1, 51: 1, 61: 0, L: 0})
    kk = max(k, 0)
    hit = spike(f, BLOW - 1, BLOW + 1, BLOW + 11)
    j = jolt(f, BLOW, 4.5, 5)
    push = .10 * pchip(f, {0: 0, BLOW: 0, BLOW + 4: 1, 52: 1, 62: 0, L: 0})
    s['at'] = [0, push]
    s['body'] = [0, .06 * kk, -.08 - .26 * k - .02 * hit, 3 - 2 * kk, 0, 0]
    s['hips'] = [2 + 8 * kk, 0, 0]
    s['chest'] = [3 + 6 * kk, 0, 0]
    s['neck'] = [13 + 6 * kk - 4 * hit, 0, 0]
    s['head'] = [-22 - 6 * kk + 4 * hit, 0, 0]
    s['jaw'] = 5 + 16 * hit + 6 * kk
    s['ear'] = [-6 - 38 * kk, 8 * kk]
    lash(s, f, L, 9 * (1 - .6 * kk), 1.0, (-7 * kk, 2.5 * kk))
    for i in range(6):
        s['tail'][i][1] += (24 + 5 * i) * kk                                    # wraps round the haunch
    for q in KEYS:
        s['foot'][q][0] += .05 * sgn(q) * kk
        s['foot'][q][1] += (.04 if q[0] == 'a' else -.10) * kk
    pool_at(s, 1, (0, push), f, {0: 0, 3: .05, 12: 1.22, 49: 1.20, 58: .03, L: 0})
    drops(s, 1, (0, 0, .5), f, 4, 13, .9)
    crown(s, (0, 0, .02), f, 5, 11, 1.35)
    fx = s['fx'].append
    if 8 < f < 56:
        up = pchip(f, {8: .04, 14: .80, 18: 1.05, 21: 1, 49: 1, 56: .03}) * (1 - .05 * hit)
        w = pchip(f, {8: .75, 14: 1.06, 18: .98, 21: 1, 49: 1, 56: 1.06}) * (1 + .04 * hit)
        fx(('fx_dome', (0, push, 0), rot3(1.5 * j), (w, w, up)))
        fx(('fx_edges', (0, push, 0), rot3(1.5 * j), (w, w, up)))
    coal(s, f, {0: 0, 14: 0, 20: .95, 28: .75, BLOW: 1.5, BLOW + 6: .95, 47: .85, 53: 0, L: 0})
    c = V(0, -1.62 + push, .80)
    if BLOW - 1 <= f < BLOW + 9:
        z = pchip(f, {BLOW - 1: .4, BLOW: 1.35, BLOW + 2: 1.1, BLOW + 9: .04})
        fx(('fx_hit', c, rot3(0, 23 * f, 0), (z, z, z)))
        t = max(f - BLOW, 0) / 9
        q = (.25 + 1.0 * t ** .7) * (1 - .95 * float(smoothstep(t, .70, 1)))
        fx(('fx_ring', c + V(0, .02, .03), rot3(-24), (q, 1, q)))
    drops(s, 2, (0, -1.5 + push, .75), f, BLOW, 13, .75)


def summon(s, f, L):
    """A pool draws together, a shape heaves itself out of it, the coal catches, and it bares its teeth."""
    up = pchip(f, {0: 0, 9: .02, 24: .92, 29: 1.12, 34: .95, 39: 1.02, 44: 1, L: 1})
    k = pchip(f, {0: 1, 16: 1, 34: 0, L: 0})
    roar = pchip(f, {0: 0, 33: 0, 39: 1, 46: 1, 56: 0, L: 0})
    s['root'] = (max(up, .07), 1 + .45 * (1 - min(up, 1)) - .30 * max(up - 1, 0))
    s['body'] = [0, .05 * k + .06 * roar, -.08 - .16 * k + .05 * roar, 3 - 7 * roar, 0, 0]
    s['chest'] = [3 + 4 * k - 5 * roar, 0, 3 * math.sin(f * .9) * spike(f, 24, 29, 36)]
    s['neck'] = [13 + 16 * k - 22 * roar, 0, 9 * math.sin(f * 1.0) * spike(f, 24, 29, 36)]
    s['head'] = [-22 - 2 * k + 14 * roar, 0, -8 * math.sin(f * 1.0 - .6) * spike(f, 24, 29, 36)]
    s['jaw'] = 5 + 30 * roar
    s['ear'] = [-6 - 30 * k - 24 * roar, 0]
    lash(s, f, L, 9, 1.0, (8 * roar, -.5 * roar))
    pool_at(s, 1, (0, 0), f, {0: 1.30, 6: 1.36, 14: 1.20, 26: .85, 40: .55, 52: .03, L: 0})
    crown(s, (0, -.02, .02), f, 13, 16, .95)
    drops(s, 1, (0, 0, .55), f, 17, 16, 1.0)
    drops(s, 2, (0, -.2, .85), f, 27, 15, .85)
    coal(s, f, {0: 0, 30: 0, 38: .75, 45: .55, 54: 0, L: 0})
    for i, (x, y, t0, z0) in enumerate(((.30, -.40, 34, .74), (-.30, -.36, 38, .72), (.24, .46, 36, .78))):
        if f < 60:
            drip(s, i + 1, (x, y), f, t0, z0)


def poser(P, clip, f, L):
    s = ready()
    dict(idle=idle, attack=attack, defend=defend, summon=summon)[clip](s, f, L)
    apply(P, s)


m.poser = poser
m.clip('idle', 90, {}, loop=True)
m.clip('attack', 72, {}, hit=HIT)
m.clip('defend', 65, {}, guard=(13, 50))
m.clip('summon', 60, {})

if __name__ == '__main__':
    print('body triangles', NBODY, 'effects', {n: sum(len(q) - 2 for g in gs for q in g.f) for n, gs in FXB.items()})
    m.finish(ao=.12 if '--draft' not in sys.argv else 0, card=dict(clip='summon', frame=48, yaw=30, pitch=2, zoom=1.50, shift=(-.10, -.03)))
