"""Arachnode, Rail Walker: a siege engine in the shape of a black widow. Eight high legs, a sleek hood over a cluster of red lenses, a plated abdomen,
and folded along its back a twin rail as long as itself. Its gunsight is a web: the lenses spin it out of light round the enemy, draw it tight to one
point, and the shot goes through that point.

The hood is sculpted as a field (`Field`, `nets`), the legs are one leg built eight times in a frame of its own. `Mech` writes the clips itself, one key a
frame: a pose is the place of the body, of eight feet and of the parts of the gun, and `leg()` finds the joints.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector
import forge
from forge import *
from forge import _stitch
from human import cord, frame_along, sweep, ramp as stops

V = lambda *a: Vector(a)
A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
sin, cos, pi = np.sin, np.cos, np.pi
UP, FRONT = A(0, 0, 1), A(0, -1, 0)
K0, K1, K2, K3 = '#090a0e', '#14161c', '#262a34', '#4a5162'               # black lacquer, shaded to lit
M0, M1, M2 = '#2c323d', '#465060', '#6d798c'                              # the frame under it
ST0, ST1, ST2 = '#5c6674', '#9aa5b5', '#e2e8f0'                           # steel
R0, R1, R2, R3 = '#8a0418', '#ff1f3d', '#ff7a80', '#ffe8e4'               # the light
GL = 'glow:#ff2440'
black = lambda t: stops([(0, K0), (.45, K1), (.80, K2), (1, K3)], np.clip(t, 0, 1))
grey = lambda t: stops([(0, M0), (.5, M1), (1, M2)], np.clip(t, 0, 1))
steel = lambda t: stops([(0, ST0), (.5, ST1), (1, ST2)], np.clip(t, 0, 1))


# ---------------------------------------------------------------- sculpting with fields

def smin(a, b, k):
    if not k:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k / 4


def frames(P, up):
    """Tangent, side and up vector at every point of a path."""
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    U = np.broadcast_to(np.asarray(up, float), P.shape)
    U = U - T * (U * T).sum(1, keepdims=True)
    U = U / np.linalg.norm(U, axis=1, keepdims=True)
    return T, np.cross(U, T), U


def limb(pts, r, up=(0, 0, 1), res=4):
    """Distance to a smooth limb through pts with (side, up) radii; `up` tells which way the second radius points."""
    P = spline(np.asarray(pts, float), res)
    r = np.asarray(r, float)
    r = np.full(len(pts), float(r)) if r.ndim == 0 else r
    R = spline(np.stack([r, r], 1) if r.ndim == 1 else r, res)
    T, S, U = frames(P, up)
    a, b = P[:-1], P[1:]
    ab = b - a
    L2 = (ab ** 2).sum(1)

    def d(p):
        t = np.clip(((p[:, None] - a) * ab).sum(2) / L2, 0, 1)
        q = p[:, None] - (a + ab * t[..., None])
        rr = R[:-1] * (1 - t[..., None]) + R[1:] * t[..., None]
        i = np.argmin((q ** 2).sum(2) - 0 * rr[..., 0], 1)
        n = np.arange(len(p))
        q, t, rr = q[n, i], t[n, i][:, None], rr[n, i]
        s = (q * (S[i] * (1 - t) + S[i + 1] * t)).sum(1)
        u = (q * (U[i] * (1 - t) + U[i + 1] * t)).sum(1)
        e = np.sqrt(np.maximum((q ** 2).sum(1) - s * s - u * u, 0))
        ra, rb = rr[:, 0], rr[:, 1]
        rc = np.minimum(ra, rb)
        k0 = np.sqrt((s / ra) ** 2 + (u / rb) ** 2 + (e / rc) ** 2)
        k1 = np.sqrt((s / ra ** 2) ** 2 + (u / rb ** 2) ** 2 + (e / rc ** 2) ** 2)
        return np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -rc)
    c = (P.min(0) + P.max(0)) / 2
    d.box = (c, np.linalg.norm(P - c, axis=1).max() + R.max())
    return d


def egg(c, r, rot=(0, 0, 0)):
    """Distance to an ellipsoid, turned by degrees about its middle."""
    c, r = np.asarray(c, float), np.asarray(r, float)
    M = np.array(Euler([math.radians(a) for a in rot], 'XYZ').to_matrix())

    def d(p):
        q = (p - c) @ M
        k0 = np.sqrt(((q / r) ** 2).sum(1))
        k1 = np.sqrt(((q / r ** 2) ** 2).sum(1))
        return np.where(k1 > 1e-6, k0 * (k0 - 1) / np.maximum(k1, 1e-6), -r.min())
    d.box = (c, r.max())
    return d


class Field:
    """Forms melted together one after the other. k is how softly each one joins. Everything is mirrored unless mirror=False."""

    def __init__(s, mirror=True):
        s.ops, s.mirror = [], mirror

    def add(s, d, k=.03):
        s.ops.append((1, d, k))
        return s

    def cut(s, d, k=.01):
        s.ops.append((-1, d, k))
        return s

    def copy(s):
        f = Field(s.mirror)
        f.ops = list(s.ops)
        return f

    def __call__(s, p):
        p = np.array(p, float)
        if s.mirror:
            p[:, 0] = np.abs(p[:, 0])
        f = np.full(len(p), 9.0)
        for sg, d, k in s.ops:
            c, r = d.box
            far = np.linalg.norm(p - c, axis=1) - r
            i = np.nonzero(far < f + k if sg > 0 else far < k + .02)[0]
            if not len(i):
                continue
            e = d(p[i])
            f[i] = smin(f[i], e, k) if sg > 0 else -smin(-f[i], e, k)
        return f


def nets(F, lo, hi, h, rounds=4):
    """An even skin of quads on F = 0 (surface nets), pulled exactly onto the field. h = size of the quads."""
    lo = np.asarray(lo, float)
    lo[0] = -h * (math.ceil(-lo[0] / h) + .5)                 # one row of cells sits on the middle plane
    n = np.ceil((np.asarray(hi) - lo) / h / 4).astype(int) + 1
    ax = [lo[i] + np.arange(n[i]) * 4 * h for i in range(3)]
    C = F(np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)).reshape(n)
    m_ = n * 4 - 3
    near = [np.minimum((np.arange(q) + 2) // 4, k - 1) for q, k in zip(m_, n)]
    f = C[np.ix_(*near)].astype(np.float32)
    idx = np.nonzero(np.abs(f) < 6.5 * h)
    p = np.stack(idx, 1) * h + lo
    f[idx] = np.concatenate([F(p[i:i + 60000]) for i in range(0, len(p), 60000)])
    s = f < 0
    cn = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    sl = lambda i, q: slice(i, q - 1 + i)
    tot = sum(s[sl(i, m_[0]), sl(j, m_[1]), sl(k, m_[2])].astype(np.int8) for i, j, k in cn)
    cell = np.nonzero((tot > 0) & (tot < 8))
    num = np.full([q - 1 for q in m_], -1, np.int32)
    num[cell] = np.arange(len(cell[0]))
    B0 = np.stack(cell, 1)
    val = np.stack([f[B0[:, 0] + i, B0[:, 1] + j, B0[:, 2] + k] for i, j, k in cn], 1)
    acc, cnt = np.zeros((len(B0), 3)), np.zeros(len(B0))
    for a in range(8):
        for b in range(a + 1, 8):
            if sum(x != y for x, y in zip(cn[a], cn[b])) == 1:
                va, vb = val[:, a], val[:, b]
                w = (va < 0) != (vb < 0)
                t = np.where(w, va / np.where(w, va - vb, 1), 0)
                acc += w[:, None] * (np.array(cn[a]) + (np.array(cn[b]) - cn[a]) * t[:, None])
                cnt += w
    v = lo + (B0 + acc / cnt[:, None]) * h
    quads = []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        q0 = [slice(None)] * 3
        q1 = [slice(None)] * 3
        q0[a], q1[a] = slice(0, -1), slice(1, None)
        s0, s1 = s[tuple(q0)], s[tuple(q1)]
        e = np.stack(np.nonzero(s0 != s1), 1)
        ok = (e[:, b] > 0) & (e[:, c] > 0) & (e[:, b] < m_[b] - 1) & (e[:, c] < m_[c] - 1)
        e = e[ok]
        out = []
        for db, dc in ((1, 1), (0, 1), (0, 0), (1, 0)):
            g = e.copy()
            g[:, b] -= db
            g[:, c] -= dc
            out.append(num[g[:, 0], g[:, 1], g[:, 2]])
        q = np.stack(out, 1)
        flip = ~s0[e[:, 0], e[:, 1], e[:, 2]]
        q[flip] = q[flip][:, ::-1]
        quads.append(q)
    q = np.vstack(quads)
    E = np.unique(np.sort(np.vstack([q[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0)
    deg = np.bincount(E.ravel(), minlength=len(v))[:, None]
    for r in range(rounds + 1):
        if r < rounds:
            mean = np.stack([np.bincount(E[:, 0], v[E[:, 1], c], len(v)) + np.bincount(E[:, 1], v[E[:, 0], c], len(v)) for c in range(3)], 1) / deg
            v += (mean - v) * .55
        for _ in range(2):
            N, d = grad(F, v)
            v -= N * np.clip(d, -h * .5, h * .5)[:, None]
    return Geo(v, q, sharp=180)


def grad(F, v, e=.0015):
    """Outward normals and signed distance of points."""
    t = A((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))
    f = [F(v + q * e) for q in t]
    d, G = sum(f) / 4, sum(a[:, None] * q for a, q in zip(f, t)) / (4 * e)
    l = np.linalg.norm(G, axis=1)
    return G / np.maximum(l, 1e-9)[:, None], d / np.maximum(l, .3)


def keep_faces(g, ok):
    """Only the faces whose points are not all ruled out."""
    f = [q for q in g.f if ok[list(q)].any()]
    ids = np.unique(np.concatenate([np.array(q) for q in f]))
    mp = np.zeros(len(g.v), int)
    mp[ids] = np.arange(len(ids))
    h = Geo(g.v[ids], [tuple(mp[list(q)]) for q in f], g.col[ids], g.mat, g.sharp)
    h.surf = g.surf
    return h


def march(F, p, d, far=2.0):
    """Walk from p along d until F is reached: points and outward normals."""
    p, d = np.array(p, float).reshape(-1, 3), np.array(d, float).reshape(-1, 3)
    d = np.broadcast_to(d / np.linalg.norm(d, axis=1, keepdims=True), p.shape)
    for _ in range(60):
        p = p + d * np.clip(F(p), -.05, .10)[:, None] * .8
    return p, grad(F, p)[0]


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
    card_pose = None  # the card has a pose of its own, made after the export: it defines the clip 'card'

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            kept, s.clips = s.clips, {'idle': s.clips['idle']}
            s.card_pose()
            s._make_actions()
            s.clips = {**kept, **s.clips}
        super().pose(clip, frame)

    def _weights(s, g):
        if g.w[0] == 'lin':
            (a, b), t = g.w[1:]
            return {a: 1 - t, b: t}
        if g.w[0] == 'map':
            return g.w[1]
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


m = Mech('arachnode', 'Arachnode, Rail Walker', deck='Tech', attribute='EARTH', type='Machine', level=5, atk=2100, defense=2300, accent='#ff2a45', range='ranged',
         lore='It crossed the desert in nine nights and left no track but eight small rings in the sand. '
              'On the tenth morning a tower was missing, and the thunder arrived an hour later.')

# ---------------------------------------------------------------- skeleton

B = m.bone
B('root', (0, 0, 0), (0, 0, .3))
B('body', (0, -.10, 1.12), (0, -.50, 1.12), 'root')
B('head', (0, -.62, 1.06), (0, -.95, 1.02), 'body')
B('fang.L', (.085, -.93, 1.00), (.085, -1.00, .78), 'head')
B('palp.L', (.20, -.84, 1.00), (.24, -1.10, .92), 'head')
B('tail', (0, .16, 1.20), (0, .80, 1.38), 'body')
MO = A(0, .34, 1.86)                                                      # the hinge of the gun
TILT = math.radians(15)
RD, RU = A(0, math.cos(TILT), math.sin(TILT)), A(0, -math.sin(TILT), math.cos(TILT))      # the folded rail: along it, and up from it
LA, LB, GAP = 1.20, 1.42, .235                                            # its two halves; the second lies folded on the first
HB = MO + RD * LA + RU * GAP / 2
B('mount', MO, MO + RD * .4, 'tail')
B('flip', HB, HB - RD * .4, 'mount')
for n, p in (('barA', 'mount'), ('barB', 'flip')):
    o = MO + RD * .3 if n == 'barA' else HB - RD * .3 + RU * GAP / 2
    B(n + '.L', o + A(.095, 0, 0), o + A(.095, 0, 0) + RD * .3, p)
L1, L2, L3 = 1.08, 1.16, .74                                              # thigh, shin, foot
CEN = A(0, -.16, 0)
LEGS = []                                                                 # (name, side, hip, foot, way out)
for i, (az, r, hy, hx) in enumerate(((24, 1.88, -.66, .25), (64, 1.70, -.44, .34), (106, 1.72, -.20, .35), (147, 1.92, .02, .27))):
    a = math.radians(az)
    LEGS.append((i, A(hx, hy, 1.09), CEN + A(math.sin(a), -math.cos(a), 0) * r))


def bend3(H, F, lean=.24):
    """Knee and ankle of a leg from its hip H to its foot F: the foot stands nearly upright, the knee is the highest point."""
    d = unit((F - H) * [1, 1, 0])
    An = F + unit(UP - d * lean) * L3
    v = An - H
    D = min(max(np.linalg.norm(v), .12), (L1 + L2) * .998)
    u = v / np.linalg.norm(v)
    x = (L1 ** 2 + D * D - L2 ** 2) / (2 * D)
    pl = UP - u * (UP @ u)
    return H + u * x + unit(pl) * math.sqrt(max(L1 ** 2 - x * x, 1e-6)), H + u * D, d


for i, H, F in LEGS:
    K_, An, d = bend3(H, F)
    B(f'coxa{i}.L', H - d * .16, H, 'body')
    B(f'thigh{i}.L', H, K_, f'coxa{i}.L')
    B(f'shin{i}.L', K_, An, f'thigh{i}.L')
    B(f'foot{i}.L', An, F, f'shin{i}.L')
m.mirror_bones()


# ---------------------------------------------------------------- the workshop

def put(g, bone, mirror=False):
    if g.mat.startswith('glow'):
        g.col[:, :3] *= .85
    elif g.surf is None and g.mat != 'fx':
        g.surface('smooth')
    g.sharp = 180
    return m.add(g, bone, mirror=mirror)


class Frame:
    """A place to build in: local x, y, z on given axes."""

    def __init__(s, o, z, y):
        s.o, s.z = np.asarray(o, float), unit(z)
        y = np.asarray(y, float)
        s.y = unit(y - s.z * (y @ s.z))
        s.x = np.cross(s.y, s.z)

    def __call__(s, g):
        h = g.copy()
        h.v = s.o + h.v @ np.array([s.x, s.y, s.z])
        return h

    def p(s, *a):
        return s.o + np.asarray(a, float) @ np.array([s.x, s.y, s.z])


def shade(g, fn=black, lo_=.12, hi_=.80, k=None):
    """Lacquer: painted light from above, softly."""
    n = g.normals()
    t = lo_ + (hi_ - lo_) * smoothstep(n[:, 2] * .8 - n[:, 1] * .25, -.55, .95)
    g.col[:, :3] = fn(t if k is None else t * k)
    return g


def strip(P, N, w, col=R1, mat=GL, lift=.0025, rise=.30, n=3):
    """An open, slightly domed line that lies on a surface."""
    P = np.asarray(P, float)
    T, S, N = frame_along(P, np.broadcast_to(np.asarray(N, float), P.shape))
    if mat == GL:
        w = np.asarray(w, float) * 1.4                                       # light must carry as far as the figure does
    k = np.linspace(0, 1, len(P))
    w = np.broadcast_to(np.asarray(w, float), len(P)) * np.minimum(1, .25 + 9 * np.minimum(k, 1 - k))
    x = np.linspace(-1, 1, n)
    v = np.stack([P + S * (w * a)[:, None] + N * (lift + w * rise * (1 - a * a))[:, None] for a in x], 1)
    c = len(P)
    g = Geo(v.reshape(-1, 3), [(r * n + q, r * n + q + 1, r * n + q + n + 1, r * n + q + n) for r in range(c - 1) for q in range(n - 1)], mat=mat, sharp=180)
    if (g.normals().reshape(c, n, 3)[:, 1] * N).sum() < 0:
        g.f = [f[::-1] for f in g.f]
    return g.paint(col)


def turned(prof, seg=28, res=1):
    return lathe(prof, seg, res, 180)


def drum(r, w, bone, F, red=True, mirror=False):
    """A joint: a steel drum across the leg with a ring of light and a bolt on each side."""
    ax = Frame(F.o, F.x, F.z)
    g = turned([(0, -w), (r * .50, -w), (r * .56, -w * .90), (r * .80, -w * .88), (r * .96, -w * .74), (r, -w * .55), (r, w * .55), (r * .96, w * .74), (r * .80, w * .88), (r * .56, w * .90), (r * .50, w), (0, w)], 18)
    t = np.hypot(g.v[:, 0], g.v[:, 1]) / r
    g.col[:, :3] = np.where((t > .9)[:, None], black(.55 + 0 * t), grey(.35 + .5 * t))
    put(ax(g.use('gem')), bone, mirror)
    for s in (1, -1):
        h = ring(r * .68, r * .060, 20, 4).move(0, 0, s * w * .885)
        put(ax(h.paint(R1).use(GL)) if red else ax(h.paint(ST1).use('metal')), bone, mirror)
        h = turned([(r * .34, 0), (r * .34, .012), (r * .24, .022), (0, .020)], 9)
        h.v[:, 2] *= s
        h.f = h.f if s > 0 else [q[::-1] for q in h.f]
        put(ax(h.move(0, 0, s * w * .99).paint(ST2).use('metal')), bone, mirror)


def tubeg(P, r, col, mat, sides=10, res=4):
    g = tube(P, r, sides=sides, res=res, sharp=180)
    return g.paint(col).use(mat)


# ---------------------------------------------------------------- one leg, eight times

def shellz(z0, z1, prof, bow, n=16, seg=14, off=0.0):
    """A long shell along z: prof = [(t, half width, height above, height below)...], bow lifts its middle outwards (y)."""
    t = 1 - (1 - np.linspace(0, 1, n)) ** 1.0
    pt = np.array(prof, float)
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    rows = []
    for k in t:
        w, u, d = (np.interp(k, pt[:, 0], pt[:, i]) + off for i in (1, 2, 3))
        y = np.where(sin(a) > 0, u, d) * sin(a)
        rows.append(np.stack([w * np.sign(cos(a)) * np.abs(cos(a)) ** .85, y + bow * sin(pi * k), np.full(seg, z0 + (z1 - z0) * k)], 1))
    return _stitch(rows, True, 180)


def smoothprof(p, n=30):
    q = spline(np.array(p, float), 8)
    return [tuple(x) for x in q]


TH = smoothprof([(0, .050, .050, .050), (.10, .074, .086, .074), (.35, .078, .105, .070), (.70, .062, .084, .054), (.92, .050, .062, .046), (1, .036, .040, .036)])
SHN = smoothprof([(0, .034, .036, .036), (.10, .050, .070, .050), (.30, .054, .078, .050), (.65, .040, .052, .036), (.92, .030, .034, .028), (1, .022, .024, .022)])
for i, H, F in LEGS:
    b = lambda n: f'{n}{i}.L'
    K_, An, d = bend3(H, F)
    out = lambda P, Q: unit(np.cross(np.cross(d, UP), Q - P)) * (1 if np.cross(np.cross(d, UP), Q - P) @ UP > 0 else -1)
    # hip: a turned collar that grows out of the hood
    C = Frame(H - d * .20, d, UP)
    g = turned([(.050, 0), (.115, .015), (.125, .06), (.105, .10), (.085, .13), (.090, .17), (.070, .20), (0, .21)], 18)
    put(shade(C(g), grey, .15, .75).use('bone'), b('coxa'), True)
    put(C(ring(.118, .010, 20, 4).move(0, 0, .055)).paint(ST1).use('metal'), b('coxa'), True)
    # thigh
    T = Frame(H, K_ - H, out(H, K_))
    drum(.092, .092, b('thigh'), T, False, True)
    g = shellz(.03, L1 - .04, [(k, w * .72, u * .62, dn * 1.05) for k, w, u, dn in TH], .035, 8, 10)
    put(shade(T(g), grey, .10, .60).use('bone'), b('thigh'), True)
    g = shellz(.07, L1 - .10, TH, .055, 17, 18)                             # the long shell, open below
    keep = [q for q in g.f if g.v[list(q)][:, 1].mean() > -.004 + .055 * math.sin(pi * np.clip((g.v[list(q)][:, 2].mean() - .07) / (L1 - .17), 0, 1)) - .030]
    g.f = keep
    put(shade(T(g)).use('gem'), b('thigh'), True)
    z = np.linspace(.20, L1 - .22, 14)
    u_ = (z - .07) / (L1 - .17)
    pf = np.array(TH)
    wd, hu = np.interp(u_, pf[:, 0], pf[:, 1]), np.interp(u_, pf[:, 0], pf[:, 2])
    bw = .055 * sin(pi * u_)
    for s in (1, -1):                                                       # a line of light on each flank, a fine steel line above it
        an = .40
        P = np.stack([s * wd * cos(an) ** .85, bw + hu * sin(an), z], 1)
        N = np.stack([np.full(14, s * cos(an)), np.full(14, sin(an)), 0 * z], 1)
        put(T(strip(P, N, .0075)), b('thigh'), True)
        an = .95
        P = np.stack([s * wd * cos(an) ** .85, bw + hu * sin(an), z], 1)[2:-1]
        N = np.stack([np.full(14, s * cos(an)), np.full(14, sin(an)), 0 * z], 1)[2:-1]
        put(T(strip(P, N, .0035, ST0, 'metal', .002)), b('thigh'), True)
    put(T(tubeg([(0, -.095, .10), (0, -.110, .30), (0, -.108, .56)], [.026, .030, .028], M1, 'bone', 8, 2)), b('thigh'), True)      # the piston under it
    put(T(tubeg([(0, -.108, .54), (0, -.085, L1 - .08)], [.014, .014], ST2, 'metal', 7, 1)), b('thigh'), True)
    put(T(ring(.032, .008, 12, 4).move(0, -.108, .55).paint(ST1).use('metal')), b('thigh'), True)
    # knee: the highest point, with a cap that ends in a fin
    S = Frame(K_, An - K_, out(K_, An))
    drum(.108, .098, b('shin'), S, True, True)
    cap = [(0, .050, .040, .030), (.25, .066, .060, .036), (.60, .052, .050, .030), (1, .010, .012, .010)]
    k3 = Frame(K_ + S.y * .070 + S.z * .12, -S.z * .75 + S.y * .42, S.y)
    g = shellz(-.02, .30, smoothprof(cap), .015, 10, 14)
    put(shade(k3(g), black, .2, .95).use('gem'), b('shin'), True)
    # shin
    g = shellz(.02, L2 - .02, [(k, w * .70, u * .60, dn * 1.10) for k, w, u, dn in SHN], .030, 8, 9)
    put(shade(S(g), grey, .10, .60).use('bone'), b('shin'), True)
    g = shellz(.09, L2 - .08, SHN, .045, 17, 16)
    g.f = [q for q in g.f if g.v[list(q)][:, 1].mean() > .045 * math.sin(pi * np.clip((g.v[list(q)][:, 2].mean() - .09) / (L2 - .17), 0, 1)) - .024]
    put(shade(S(g)).use('gem'), b('shin'), True)
    z = np.linspace(.22, L2 - .20, 14)
    u_ = (z - .09) / (L2 - .17)
    pf = np.array(SHN)
    wd, hu, bw = np.interp(u_, pf[:, 0], pf[:, 1]), np.interp(u_, pf[:, 0], pf[:, 2]), .045 * sin(pi * u_)
    for s in (1, -1):
        an = .35
        P = np.stack([s * wd * cos(an) ** .85, bw + hu * sin(an), z], 1)
        put(S(strip(P, np.stack([np.full(14, s * cos(an)), np.full(14, sin(an)), 0 * z], 1), .0060)), b('shin'), True)
    for zc in (.30, .82):                                                   # clamps hold a cable that hangs along the inside
        u1 = (zc - .09) / (L2 - .17)
        w1, h1, d1 = (np.interp(u1, pf[:, 0], pf[:, j]) for j in (1, 2, 3))
        a = np.linspace(0, 2 * pi, 16, endpoint=False)
        P = np.stack([(w1 + .008) * cos(a), .045 * math.sin(pi * u1) + np.where(sin(a) > 0, h1 + .008, d1 + .006) * sin(a), np.full(16, zc)], 1)
        put(S(cord(P, np.stack([cos(a), sin(a), 0 * a], 1), .0105, 1, True, None, ST1, 4)), b('shin'), True)
    put(S(tubeg([(.012, -.02, .06), (.014, -.085, .18), (.010, -.040, .32), (.010, -.088, .56), (.008, -.036, .82), (.006, -.055, .96), (.004, -.02, L2 - .03)], .0105, K2, 'skin', 5, 3)), b('shin'), True)
    # foot: a slim blade that ends in a steel claw, two small claws beside it
    G = Frame(An, F - An, out(K_, An) * .4 + d)
    drum(.052, .050, b('foot'), G, False, True)
    ft = smoothprof([(0, .024, .026, .026), (.12, .036, .052, .036), (.40, .030, .046, .030), (.80, .018, .024, .018), (1, .010, .010, .010)])
    g = shellz(.02, L3 - .10, ft, .012, 13, 12)
    put(shade(G(g)).use('gem'), b('foot'), True)
    z = np.linspace(.12, L3 - .24, 9)
    for s in (1, -1):
        w1 = np.interp((z - .02) / (L3 - .12), np.array(ft)[:, 0], np.array(ft)[:, 1])
        put(G(strip(np.stack([s * w1, .012 * sin(pi * (z - .02) / (L3 - .12)), z], 1), (s, .15, 0), .0045)), b('foot'), True)
    put(G(tubeg([(0, 0, L3 - .22), (0, .004, L3 - .12), (0, 0, L3 - .012)], [.024, .019, .006], ST2, 'metal', 8, 3)), b('foot'), True)
    put(G(ring(.026, .008, 14, 4).move(0, 0, L3 - .215).paint(R1).use(GL)), b('foot'), True)
    for s in (1, -1):
        put(G(tubeg([(s * .014, -.006, L3 - .20), (s * .060, .008, L3 - .13), (s * .075, .010, L3 - .015)], [.013, .012, .004], ST1, 'metal', 6, 3)), b('foot'), True)

# ---------------------------------------------------------------- the hood: one long black shell, flared like a cobra's
HO = Field()
HO.add(egg((0, -.34, 1.165), (.400, .560, .205)), 0)
HO.add(egg((0, -.20, 1.300), (.235, .420, .150)), .10)
HO.add(limb([(0, -.99, 1.225), (.16, -.93, 1.235), (.33, -.72, 1.200), (.43, -.42, 1.170), (.42, -.08, 1.200)], [(.060, .036), (.062, .038), (.060, .040), (.055, .042), (.040, .036)]), .07)          # the brow, running back along the edge
HO.add(limb([(.28, -.34, 1.27), (.36, .02, 1.36), (.40, .34, 1.49), (.40, .58, 1.61)], [(.085, .045), (.066, .032), (.040, .020), (.010, .007)]), .08)               # two swept points behind
HO.add(limb([(0, -.98, 1.232), (0, -.72, 1.345), (0, -.40, 1.430), (0, .02, 1.440), (0, .26, 1.40)], [(.034, .022), (.046, .028), (.052, .032), (.048, .030), (.022, .016)]), .08)                  # the keel
HO.cut(egg((0, -.92, 1.045), (.285, .300, .150)), .05)                    # the hollow the face looks out of
for i, H_, F_ in LEGS:
    d = unit((F_ - H_) * [1, 1, 0])
    HO.cut(limb([H_ - d * .12, H_ + d * .14], .128), .035)                   # and the arches for the legs
HO.cut(egg((0, -.30, .955), (.62, .90, .105)), .04)                        # flat and open below
hood = nets(HO, (-.55, -1.10, 1.00), (.55, .66, 1.68), .0290, 5)
shade(hood, black, .10, .92)
put(hood.use('gem'), 'body')


def over(pts, w, col=R1, mat=GL, lift=.003, d=(0, 0, -1), n=5, F=HO, mirror=True, bone='body', rise=.3):
    """A line on the hood, dropped onto it from above through (x, y)."""
    q = spline(np.array([(x, y, 0) for x, y in pts], float), n)
    D = unit(d)
    P, N = march(F, q * [1, 1, 0] + UP * 1.25 - D * .55, D)
    ok = np.abs(F(P)) < .004                                                # what misses the shell is left out
    P, N = P[ok], N[ok]
    for _ in range(2):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    g = strip(P, N, w, col, mat, lift, rise)
    put(g, bone)
    if mirror:
        put(g.mirrored(), bone)


over([(.075, -.86), (.115, -.55), (.115, -.20), (.150, .10), (.235, .30)], .0085)          # light along the keel, out to the points
over([(.265, -.80), (.330, -.50), (.330, -.20), (.345, .06), (.372, .34)], .0060)
over([(.020, -.965), (.165, -.900), (.300, -.700), (.385, -.42)], .0040, ST1, 'metal')
over([(.118, -.62), (.215, -.66), (.300, -.60)], .0035, M2, 'bone', .001)                    # panel joints
over([(.118, -.30), (.215, -.32), (.330, -.24)], .0035, M2, 'bone', .001)
over([(.135, .02), (.200, .02), (.262, .00)], .0035, M2, 'bone', .001)
for x, y in ((.165, -.63), (.265, -.605), (.165, -.325), (.275, -.27), (.225, -.02)):
    p, n = march(HO, A(x, y + .035, 1.9), A(0, 0, -1))
    g = turned([(.0105, 0), (.0105, .004), (.006, .0065), (0, .0065)], 12).aim(p[0], n[0], (0, 1, 0)).paint(ST1).use('metal')
    put(g, 'body', True)
for k in range(4):                                                        # gills in the flank of the hood
    y = -.44 + .075 * k
    over([(.205, y), (.262, y + .018), (.310, y + .006)], .0105, '#050609', 'bone', .001, rise=.05)
    over([(.215, y + .013), (.262, y + .029), (.302, y + .019)], .0028, R0, GL, .002)
# the chassis under it
CH = Field()
CH.add(egg((0, -.32, 1.055), (.340, .500, .115)), 0).add(egg((0, .10, 1.13), (.16, .20, .13)), .08)
CH.add(limb([(0, -.72, .985), (0, -.30, .955), (0, .06, 1.02)], [(.11, .035), (.15, .040), (.08, .035)]), .05)
ch_ = nets(CH, (-.45, -.95, .88), (.45, .36, 1.30), .042, 4)
put(shade(ch_, grey, .05, .55).use('bone'), 'body')
over([(.05, -.66), (.07, -.35), (.05, -.05)], .008, R1, GL, .003, (0, 0, 1), F=CH)

# ---------------------------------------------------------------- the face: eight lenses, no expression
FA = Field()
FA.add(egg((0, -.70, 1.060), (.215, .230, .125)), 0).add(egg((0, -.80, 1.010), (.150, .130, .085)), .05)
FA.add(limb([(.10, -.86, 1.135), (.185, -.76, 1.120), (.225, -.62, 1.090)], [(.028, .020), (.034, .022), (.026, .018)]), .04)
FA.cut(limb([(0, -.93, .985), (.07, -.90, .975)], [(.030, .030), (.020, .030)]), .03)
fa = nets(FA, (-.30, -1.02, .86), (.30, -.44, 1.24), .0215, 4)
put(shade(fa, black, .15, .75).use('gem'), 'head')
LENS = []


def lens(x, z, r, lid=False, mirror=True):
    """An eye: steel bezel, a dark well, a ring of light, a hot heart under a dome of glass."""
    p, n = march(FA, A(x, -1.35, z), A(0, 1, 0))
    p, n = p[0], unit(n[0] * .55 + unit(A(x * 1.6, -1, (z - 1.05) * 1.2)) * .45)
    LENS.append((p, n, r))
    pl = lambda g: put(g.aim(p - n * r * .30, n, UP), 'head', mirror)
    g = turned([(r * 1.22, -.3 * r), (r * 1.30, .25 * r), (r * 1.22, .52 * r), (r * 1.06, .60 * r), (r * .96, .46 * r)], 22)
    pl(g.grad(ST0, ST2, 'y').use('metal'))
    pl(turned([(r * .98, .48 * r), (r * .80, .28 * r), (r * .62, .26 * r)], 22).paint('#a80a22').use('glow:#c01030'))
    pl(ring(r * .70, r * .060, 24, 4).move(0, 0, r * .36).paint('#14020a').use('bone'))      # a dark ring in the red, like the mark of a sight
    g = turned([(r * .46, .26 * r), (r * .42, .42 * r), (r * .26, .54 * r), (0, .58 * r)], 16)
    t = np.hypot(g.v[:, 0], g.v[:, 1]) / (r * .46)
    g.col[:, :3] = stops([(0, '#ffffff'), (.35, '#ffc9c0'), (.75, R1), (1, R0)], t)
    pl(g.use('glow:#ffffff'))
    if lid:                                                               # an armoured lid cuts across the top of the eye, lower on the inside
        a, q = np.meshgrid(np.linspace(0, pi, 15), np.linspace(0, 1, 6))
        X, Y = 1.42 * r * cos(a), 1.36 * r * sin(a) * (1 - q) + .16 * r * q
        Z = r * (.10 + .86 * np.sqrt(np.clip(1 - (X / (1.5 * r)) ** 2 - (Y / (1.5 * r)) ** 2, .02, 1)))
        t = math.radians(-24)
        v = np.stack([X * math.cos(t) - Y * math.sin(t), -(X * math.sin(t) + Y * math.cos(t) + .10 * r), Z], -1).reshape(-1, 3)
        i_ = np.arange(90).reshape(6, 15)
        g = Geo(v, np.stack([i_[:-1, :-1], i_[1:, :-1], i_[1:, 1:], i_[:-1, 1:]], -1).reshape(-1, 4), sharp=180)
        if (g.normals()[:, 2]).sum() < 0:
            g.f = [q_[::-1] for q_ in g.f]
        pl(shade(g, black, .3, 1.0).use('gem'))
        pl(cord(v[75:90], (0, 0, 1), .045 * r, 1, False, None, ST1, 5))


lens(.072, 1.078, .052, True)
lens(.153, 1.100, .034, True)
lens(.150, 1.030, .027)
lens(.205, 1.075, .021)
for n, s in (('fang.L', 1),):                                               # fangs: curved, hinged on steel drums
    p0 = A(.088, -.900, .985)
    g = tubeg([p0 + (0, .05, .02), p0 + (.004, -.045, .005), p0 + (.006, -.105, -.075), p0 + (-.006, -.100, -.185), p0 + (-.030, -.055, -.275)], [(.040, .044), (.046, .052), (.040, .046), (.024, .030), (.004, .005)], K1, 'gem', 12, 4)
    put(shade(g, black, .2, 1.0), n, True)
    P = spline(np.array([p0 + (.044, -.045, .010), p0 + (.043, -.106, -.070), p0 + (.018, -.101, -.180), p0 + (-.018, -.066, -.255)]), 6)
    put(strip(P, (1, -.15, 0), .0055), n, True)
    put(tubeg([p0 + (-.006, -.100, -.185), p0 + (-.030, -.055, -.275), p0 + (-.036, -.038, -.300)], [(.0255, .0315), (.010, .012), (.002, .002)], ST2, 'metal', 10, 3), n, True)
    put(turned([(0, -.052), (.026, -.050), (.034, -.040), (.034, .040), (.026, .050), (0, .052)], 18).rot(0, 90, 0).move(*(p0 + (0, .010, .012))).paint(ST1).use('metal'), n, True)
q0, q1, q2, q3 = A(.205, -.80, 1.00), A(.270, -.945, 1.045), A(.262, -1.060, .930), A(.215, -1.105, .800)
for a_, b_, r0, r1 in ((q0, q1, .030, .034), (q1, q2, .032, .026), (q2, q3, .026, .008)):      # two short arms beside them, always feeling
    put(shade(tubeg([a_, (a_ * .55 + b_ * .45) + UP * .012, b_], [r0 * .8, r0, r1 * .8], K1, 'gem', 10, 3), black, .2, .9), 'palp.L', True)
for q in (q1, q2):
    put(ball(.030, 10, 6).move(*q).paint(ST1).use('metal'), 'palp.L', True)

# ---------------------------------------------------------------- the abdomen: five plates, each over the next
AC = np.array([(0, .10, 1.17), (0, .34, 1.27), (0, .66, 1.36), (0, 1.02, 1.43), (0, 1.36, 1.43), (0, 1.62, 1.36), (0, 1.76, 1.28)])
AR = np.array([.085, .285, .440, .500, .410, .220, .060])
cq = np.linspace(0, 1, 7)
acs, ars = spline(AC, 10), spline(AR[:, None], 10)[:, 0]
tq = np.linspace(0, 1, len(acs))


def abd(a, t, off=0.0):
    """On the abdomen: a round it (0 = top, + = its left), t from the waist to the end."""
    a, t, off = np.broadcast_arrays(*(np.asarray(q, float) for q in (a, t, off)))
    t = np.clip(t, 0, 1)
    c = np.stack([np.interp(t, tq, acs[:, k]) for k in range(3)], -1)
    e = 1e-3
    dc = np.stack([np.interp(np.minimum(t + e, 1), tq, acs[:, k]) - np.interp(np.maximum(t - e, 0), tq, acs[:, k]) for k in range(3)], -1)
    dc /= np.linalg.norm(dc, axis=-1, keepdims=True)
    u = np.stack([0 * t, -dc[..., 2], dc[..., 1]], -1)
    r = np.interp(t, tq, ars) + off
    return c + np.stack([sin(a), 0 * a, 0 * a], -1) * r[..., None] + u * (cos(a) * r * np.where(cos(a) > 0, .90, .80))[..., None]


def abn(a, t):
    e = 2e-3
    N = np.cross(abd(a + e, t) - abd(a - e, t), abd(a, np.minimum(np.asarray(t) + e, .999)) - abd(a, np.maximum(np.asarray(t) - e, .001)))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    return N * np.sign((N * (abd(a, t, .1) - abd(a, t))).sum(-1, keepdims=True))


a_ = np.linspace(0, 2 * pi, 29)[:-1]
g = _stitch([abd(a_, t, -.022) for t in np.linspace(.0, 1, 18)], True, 180)
tt = np.append(np.repeat(np.linspace(0, 1, 18), 28), [0, 1]); aa = np.append(np.tile(a_, 18), [0, 0])
hid = (cos(aa) > .10) & (tt > .10) & (tt < .93)
g.f = [q for q in g.f if not hid[list(q)].all()]
put(shade(g, grey, .05, .62).use('bone'), 'tail')
PL = [(.075, .355), (.285, .540), (.475, .695), (.645, .835), (.795, .955)]


def pla(u, s, k):
    """Plate k: u -1..1 across, s 0..1 from its front to its rear edge, which stands clear of the next."""
    u, s = np.broadcast_arrays(np.asarray(u, float), np.asarray(s, float))
    t0, t1 = PL[k]
    az = u * 2.00 * (1 - .10 * s ** 3) * (1 - .22 * (1 - s) ** 4)
    t = t0 + (t1 - t0) * s + .030 * (cos(u * pi / 2) - .5) * s
    return az, t, .006 + .034 * s ** 1.4 + .006 * sin(s * pi)


def plate_pt(u, s, k, lift=0.0):
    az, t, o = pla(u, s, k)
    return abd(az, t, o + lift)


for k in range(5):
    nu, nv = 29, 9
    U_, S_ = np.meshgrid(np.linspace(-1, 1, nu), 1 - (1 - np.linspace(0, 1, nv)) ** 1.25)
    P = plate_pt(U_, S_, k)
    N = abn(*pla(U_, S_, k)[:2])
    i_ = np.arange(nu * nv).reshape(nv, nu)
    Fq = np.stack([i_[:-1, :-1], i_[:-1, 1:], i_[1:, 1:], i_[1:, :-1]], -1).reshape(-1, 4)
    for s in (1, -1):                                                       # outside, and a dark inside of its own
        ed = np.minimum(1, .1 + 12 * np.minimum.reduce([1 - np.abs(U_), 1 - S_, S_ + .05]))
        g = Geo((P + N * (s * .009 * ed)[..., None]).reshape(-1, 3), Fq, sharp=180)
        if (g.normals() * N.reshape(-1, 3)).sum() * s < 0:
            g.f = [q[::-1] for q in g.f]
        if s > 0:
            shade(g, black, .10, .90)
            g.use('gem')
        else:
            g.paint(M0).use('bone')
        put(g, 'tail')
    u = np.linspace(-1, 1, 33)
    E = plate_pt(u, 1.0, k)
    put(cord(E, abn(*pla(u, 1.0, k)[:2]), .0095, 1, False, None, ST0, 4), 'tail')          # a steel lip
    u = np.linspace(-.95, .95, 33)
    put(strip(plate_pt(u, .84, k, .009), abn(*pla(u, .84, k)[:2]), .0058), 'tail')            # a seam of light before it
    if k < 4:
        for s_ in (-1, 1):
            s = np.linspace(.10, .74, 10)
            put(strip(plate_pt(s_ * .56, s, k, .009), abn(*pla(np.full(10, s_ * .56), s, k)[:2]), .0036, M2, 'bone', .001), 'tail')
            for sv in (.18, .66):
                az, t, o = pla(np.array([s_ * .62]), np.array([sv]), k)
                put(turned([(.0115, 0), (.0115, .005), (.006, .008), (0, .008)], 12).aim(abd(az, t, o + .009)[0], abn(az, t)[0], (0, 1, 0)).paint(ST1).use('metal'), 'tail')
for k, u0, wv, s0, s1 in ((1, .115, .200, .10, .72), (2, .115, .200, .10, .72)):      # the mark of the widow, parted by the gun
    for s_ in (-1, 1):
        sv = np.linspace(0, 1, 11)
        w = .035 + wv * (sv if k == 2 else 1 - sv) ** 1.25
        rows = np.array([[plate_pt(s_ * (u0 + w[j] * q), s0 + (s1 - s0) * sv[j], k, .0125) for q in np.linspace(0, 1, 7)] for j in range(11)])
        i_ = np.arange(77).reshape(11, 7)
        g = Geo(rows.reshape(-1, 3), np.stack([i_[:-1, :-1], i_[:-1, 1:], i_[1:, 1:], i_[1:, :-1]], -1).reshape(-1, 4), sharp=180)
        if (g.normals() @ UP).sum() < 0:
            g.f = [q[::-1] for q in g.f]
        e = np.minimum(np.tile(np.linspace(0, 1, 7), 11), 1 - np.tile(np.linspace(0, 1, 7), 11))
        put(g.paint(R1).tint(R2, smoothstep(e, .15, .5) * .7).use(GL), 'tail')
for s_ in (-1, 1):                                                        # vents in the flanks
    for k in (2, 3):
        for j in range(4):
            s = .16 + .15 * j
            u = s_ * np.linspace(.66, .84, 8)
            az, t, o = pla(u, np.full(8, s), k)
            put(strip(abd(az, t, o + .010), abn(az, t), .0125, '#040507', 'bone', .001, .05), 'tail')
            put(strip(abd(az, t + .006, o + .012), abn(az, t), .0030, R0, GL, .002), 'tail')
for x, z, r in ((.075, -.02, .062), (0, .075, .050)):                       # spinnerets: nozzles that throw light instead of silk
    o = AC[-1] + A(x, -.05, z)
    d = unit(A(x * 2.2, 1, -.20 + z))
    g = turned([(.55 * r, -.02), (r, .03), (r * 1.05, .10), (r * .98, .13), (r * .84, .13), (r * .74, .06), (0, .05)], 24)
    put(shade(g.aim(o, d, UP), grey, .1, .8).use('bone'), 'tail', x > 0)
    put(ring(r * 1.02, .008, 24, 6).move(0, 0, .118).aim(o, d, UP).paint(ST2).use('metal'), 'tail', x > 0)
    put(turned([(r * .72, .068), (r * .40, .078), (0, .082)], 20).aim(o, d, UP).paint(R1).tint(R3, lambda v, n: 0 * v[:, 0] + .35).use(GL), 'tail', x > 0)
for s_ in (1, -1):                                                        # cables from the hood into the abdomen
    for j, (x0, z0, x1, sag) in enumerate(((.10, 1.30, .13, .06), (.17, 1.22, .20, .02), (.13, 1.10, .17, -.05))):
        P = [(s_ * x0, .02, z0 - .02), (s_ * (x0 + .035), .16, z0 + sag), (s_ * (x1 + .05), .30, z0 + .06 + sag), (s_ * x1, .44, z0 + .12)]
        g = tubeg(P, [.021, .021, .021, .021], (K2, M1, K2)[j], 'skin', 8, 4)
        g.sharp = 180
        g.surface('smooth')
        m.add(g, bones=['body', 'tail'], power=3)

# ---------------------------------------------------------------- the gun
GA = Frame(MO, RD, RU)
put(shade(turned([(.17, 0), (.165, .05), (.115, .09), (.095, .16), (.11, .20), (.10, .25)], 28).aim(abd(0., .27, .02), unit(MO - abd(0., .27, .02)), (0, 1, 0)), grey, .1, .75).use('bone'), 'tail')
put(ring(.150, .012, 30, 6).aim(abd(0., .27, .02) + UP * .055, unit(MO - abd(0., .27, .02)), (0, 1, 0)).paint(R1).use(GL), 'tail')
for s in (1, -1):                                                           # the fork that carries it
    P = [abd(0., .27, .02) + A(s * .07, 0, .13), MO + A(s * .165, -.01, -.13), MO + A(s * .178, 0, 0)]
    put(shade(tubeg(P, [(.050, .034), (.066, .026), (.060, .022)], K1, 'gem', 16, 6), black, .2, .9), 'tail')
drum(.135, .160, 'mount', GA, True)
g = shellz(-.20, .30, smoothprof([(0, .075, .070, .070), (.15, .130, .108, .100), (.7, .148, .116, .108), (1, .120, .090, .084)]), 0, 11, 18)          # the breech
put(shade(GA(g)).use('gem'), 'mount')
for z in (-.08, -.02, .04):
    a = np.linspace(.35, pi - .35, 14)
    put(GA(strip(np.stack([.146 * cos(a), .1155 * sin(a), np.full(14, z)], 1), np.stack([cos(a), sin(a), 0 * a], 1), .012, '#040507', 'bone', .002, .05)), 'mount')
for z in (.32, .37, .42):                                                   # coils
    a = np.linspace(0, 2 * pi, 28, endpoint=False)
    P = np.stack([.160 * np.sign(cos(a)) * np.abs(cos(a)) ** .7, .092 * np.sign(sin(a)) * np.abs(sin(a)) ** .7, np.full(28, z)], 1)
    put(GA(cord(P, np.stack([cos(a), sin(a), 0 * a], 1), .019, 1, True, None, ST1 if z != .37 else R1, 7, 'metal' if z != .37 else GL)), 'mount')
BAR = smoothprof([(0, .044, .066, .066), (.06, .060, .082, .078), (.75, .057, .078, .073), (.94, .050, .066, .062), (1, .034, .044, .044)])


def bar(F, z0, z1, bone, muzzle=False):
    """One rail: a long black shell with a steel running face inside and a line of light outside. Built for its left (+x)."""
    sx = 1 if F.x[0] > 0 else -1                                            # which way local x looks
    g = shellz(z0, z1, BAR, 0, 12, 16)
    g.v[:, 0] += sx * .095
    put(shade(F(g), black, .12, .95).use('gem'), bone, True)
    z = np.linspace(z0 + .05, z1 - .06, 7)
    for dy, w, c, mt in ((0, .0165, ST2, 'metal'), (.034, .0048, R1, GL), (-.034, .0048, R1, GL)):
        put(F(strip(np.stack([np.full(7, sx * (.095 - .0565)), np.full(7, dy), z], 1), (-sx, 0, 0), w, c, mt, .002, .2)), bone, True)
    put(F(strip(np.stack([np.full(7, sx * (.095 + .0580)), np.full(7, .012), z], 1), (sx, .1, 0), .0085)), bone, True)
    put(F(strip(np.stack([np.full(7, sx * .095), np.full(7, .0785), z], 1), (0, 1, 0), .0036, ST0, 'metal', .001)), bone, True)
    if muzzle:
        put(F(tubeg([(sx * .095, 0, z1 - .10), (sx * .090, 0, z1 - .02), (sx * .070, 0, z1 + .095)], [(.057, .070), (.047, .057), (.010, .015)], ST2, 'metal', 12, 4)), bone, True)
        put(F(cord(np.stack([sx * .095 + .061 * cos(a_), .074 * sin(a_), 0 * a_ + z1 - .115], 1), np.stack([cos(a_), sin(a_), 0 * a_], 1), .009, 1, True, None, R1, 5, GL)), bone, True)


bar(GA, .38, LA - .02, 'barA.L')
GB = Frame(HB + RU * GAP / 2, -RD, RU)
bar(GB, .02, LB, 'barB.L', True)
for F, bone, zs in ((GA, 'mount', (.66, .96)), (GB, 'flip', (.18, .56, .94))):      # clamps that keep the rails apart
    for z in zs:
        a = np.linspace(0, 2 * pi, 28, endpoint=False)
        w, h = .190, .100
        P = np.stack([w * np.sign(cos(a)) * np.abs(cos(a)) ** .45, h * np.sign(sin(a)) * np.abs(sin(a)) ** .45, np.full(28, z)], 1)
        put(F(cord(P, np.stack([cos(a), sin(a), 0 * a], 1), .0145, 1, True, None, ST1, 5)), bone)
        for s in (1, -1):
            put(F(ball((.020, .020, .026), 10, 6).move(s * w, 0, z).paint(K2).use('gem')), bone)
J = Frame(HB, A(1, 0, 0), RU)                                               # the hinge between the two halves
put(J(turned([(0, -.205), (.060, -.203), (.075, -.182), (.075, -.140), (.052, -.134), (.052, .134), (.075, .140), (.075, .182), (.060, .203), (0, .205)], 18).paint(ST1).use('metal')), 'mount')
for s in (1, -1):
    put(J(ring(.044, .009, 18, 4).move(0, 0, s * .204).paint(R1).use(GL)), 'mount')
    for F, bone in ((GA, 'mount'), (GB, 'flip')):
        z = LA if F is GA else 0.
        P = [F.p(s * .160, 0, z - .12 if F is GA else .12), F.p(s * .160, .02 if F is GA else -.02, z - .04 if F is GA else .05), HB + A(s * .160, 0, 0)]
        put(shade(tubeg(P, [(.021, .056), (.021, .060), (.021, .064)], K1, 'gem', 10, 3), black, .3, 1), bone)

# ---------------------------------------------------------------- effects: threads of light
FO = (0, -.2, 1.1)                                                        # hidden effects wait inside the hull
FXB = {}


def fxb(name):
    B(name, FO, tuple(np.add(FO, (0, -.3, 0))))
    FXB[name] = []
    return FXB[name]


def lit(g, c0, c1, al=1.0):
    n = g.normals()
    t = np.clip(.5 + .5 * (n @ unit(A(-.35, -.55, .75))), 0, 1)
    g.col[:, :3] = stops([(0, c0), (1, c1)], t)
    g.col[:, 3] = al
    return g


def thread(P, w, c0=R3, c1=R1, a=1.0, N=(0, -1, 0)):
    """A flat thread: white hot in the middle, red at its edges, and a second one across it, so that it shows from every side."""
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    S = np.cross(T, np.asarray(N, float))
    S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-12
    out = []
    n = len(P)
    for D in (S, np.cross(T, S)):
        v = np.stack([P + D * w * q for q in (-1, 0, 1)], 1).reshape(-1, 3)
        c = np.tile(np.array([[*rgb(c1), a * .55], [*rgb(c0), a], [*rgb(c1), a * .55]]), (n, 1))
        out.append(Geo(v, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in (0, 1)], c, 'fx', 180))
    return out


def flatring(R, w, c0, c1, a0=1.0, a1=0.0, seg=48):
    """A ring in the XZ plane: bright outside, fading inwards."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    v, c = [], []
    for r, q, al in ((R - w, c1, a1), (R - w * .35, c0, a0), (R, c1, a0 * .8)):
        v.append(np.stack([r * cos(a), 0 * a, r * sin(a)], 1)); c.append(np.tile([*rgb(q), al], (seg, 1)))
    return Geo(np.vstack(v), [(k * seg + i, k * seg + (i + 1) % seg, (k + 1) * seg + (i + 1) % seg, (k + 1) * seg + i) for k in (0, 1) for i in range(seg)], np.vstack(c), 'fx', 180)


def spikes(n, r0, r1, w, seed=1, flat=False, cols=(R3, R1)):
    o = []
    for i in range(n):
        if flat:
            a = 2 * pi * i / n
            d = A(cos(a), 0, sin(a))
        else:
            z = 1 - 2 * (i + .5) / n
            a = i * 2.39996 + seed
            d = A(math.sqrt(1 - z * z) * cos(a), z, math.sqrt(1 - z * z) * sin(a))
        L = r1 * (1.0 if i % 3 == 0 else .58)
        u = unit(np.cross(d, A(.31, .2, .9)))
        q = np.cross(d, u)
        v, c = [d * r0 * .5], [[1, 1, 1, 1]]
        for t, k, cc, al in ((.22, 1.0, '#ffffff', 1), (.60, .42, cols[0], .95)):
            for h in range(4):
                v.append(d * (r0 + (L - r0) * t) + (u * cos(h * pi / 2) + q * sin(h * pi / 2)) * w * k); c.append([*rgb(cc), al])
        v.append(d * L); c.append([*rgb(cols[1]), .8])
        f = [(0, 1 + (h + 1) % 4, 1 + h) for h in range(4)] + [(1 + h, 1 + (h + 1) % 4, 5 + (h + 1) % 4, 5 + h) for h in range(4)] + [(5 + h, 5 + (h + 1) % 4, 9) for h in range(4)]
        o.append(Geo(np.array(v), f, np.array(c, float), 'fx', 180))
    return o


NR, WR = 12, (.20, .36, .52, .67, .81, .94)                                 # the web: spokes, and turns of thread that sag between them
ws = lambda i: 1.0 + .06 * math.sin(i * 2.3)                              # no spoke is quite as long as the next
wp = lambda i, r: A(cos(2 * pi * i / NR + .05 * math.sin(i * 1.7)), 0, sin(2 * pi * i / NR + .05 * math.sin(i * 1.7))) * r * ws(i % NR)
e = fxb('fx_rad')
for i in range(NR):
    e += thread([wp(i, r) for r in (.03, .35, .70, 1.06)], .0150)
e = fxb('fx_spi')
for r in WR:
    for i in range(NR):
        a, b = wp(i, r), wp((i + 1) % NR, r + (.012 if i < NR - 1 else 0))
        q = np.linspace(0, 1, 5)
        P = np.array([(a * (1 - x) + b * x) * (1 - .10 * math.sin(pi * x)) for x in q])
        e += thread(P, .0115, R2, R1, .9)
for i in range(NR):
    for r in (WR[1], WR[3], WR[5]):
        e.append(ball(.019, 6, 4).move(*wp(i, r)).paint('#ffffff', 1).use('fx'))
e = fxb('fx_pane')                                                        # the quiet skin between the threads
a = np.linspace(0, 2 * pi, NR * 2, endpoint=False)
v, c = [], []
for r, al, q in ((0, .04, R1), (.55, .06, R0), (.92, .17, R1), (1.0, .0, R1)):
    v.append(np.stack([r * cos(a), 0 * a + .01, r * sin(a)], 1)); c.append(np.tile([*rgb(q), al], (NR * 2, 1)))
e.append(Geo(np.vstack(v), [(k * 24 + i, k * 24 + (i + 1) % 24, (k + 1) * 24 + (i + 1) % 24, (k + 1) * 24 + i) for k in range(3) for i in range(24)], np.vstack(c), 'fx', 180))
for i in range(8):                                                        # sight lines, one from every lens; one metre long, drawn out by their bone
    e = fxb(f'fx_line{i}')
    e += thread([(0, 0, 0), (0, -.5, 0), (0, -1, 0)], .011 if i < 4 else .015, R3, R1, .85, (0, 0, 1))
    e = fxb(f'fx_step{i}')                                                # and a ring under every foot
    e.append(flatring(.30, .13, R2, R1, .95, 0, 28).rot(90))
    e.append(flatring(.40, .025, R3, R1, .9, .1, 28).rot(90))
for i in range(4):                                                        # what runs up the barrel
    e = fxb(f'fx_coil{i}')
    e.append(flatring(.25, .10, '#ffffff', R1, 1, 0, 28))
    e.append(ring(.25, .012, 28, 4).rot(90).paint(R2, 1).use('fx'))
e = fxb('fx_core')
e += thread([(0, 0, 0), (0, -.5, 0), (0, -1, 0)], .030, '#ffffff', R1, 1, (0, 0, 1))
e = fxb('fx_beam')                                                        # the shot: a razor of white in red
for r, c, al in ((.030, '#ffffff', 1), (.065, R2, .75), (.125, R1, .26)):
    g = tube([(0, 0, 0), (0, -.02, 0), (0, -.98, 0), (0, -1, 0)], [r * .3, r, r, r * .3], sides=10, res=1, cap='none', sharp=180)
    e.append(g.paint(c, al).use('fx'))
e = fxb('fx_flare')
e += spikes(12, .06, 1.1, .034, flat=True) + [ball(.10, 14, 9).paint('#ffffff', 1).use('fx'), ball(.17, 14, 9).paint(R1, .40).use('fx')]
for i in range(3):
    e = fxb(f'fx_shock{i}')
    e.append(flatring(1.0, .16, R3, R1, .95, 0, 48))
e = fxb('fx_star')
e += spikes(30, .12, 1.6, .042) + [ball(.19, 18, 11).paint('#ffffff', 1).use('fx'), ball(.30, 18, 11).paint(R1, .38).use('fx')]
SHR = []
for i in range(9):                                                        # pieces of the torn web
    e = fxb(f'fx_shred{i}')
    SHR.append(f'fx_shred{i}')
    a0 = .5 * (i % 3)
    P = [A(cos(q + a0), 0, sin(q + a0)) * r for q, r in ((0, .30), (.6, .26), (1.2, .34))]
    for q in P:
        e += thread([q * .1, q * .55, q], .013)
    for k in (.45, .95):
        e += thread([P[0] * k, (P[0] + P[1]) / 2 * k * .9, P[1] * k, (P[1] + P[2]) / 2 * k * .9, P[2] * k], .011, R2)
for i in range(2):
    e = fxb(f'fx_floor{i}')
    e.append(flatring(1.0, .20 - .08 * i, R2, R1, .9, 0, 56).rot(90))
e = fxb('fx_drop')                                                        # the thread it comes down on
e += thread([(0, 0, 0), (0, 0, .5), (0, 0, 1)], .018, '#ffffff', R1, 1, (0, -1, 0))
for name, gs in FXB.items():
    n = np.cumsum([0] + [len(g.v) for g in gs])
    g = Geo(np.vstack([g.v for g in gs]), [tuple(i + k for i in q) for g, k in zip(gs, n) for q in g.f], np.vstack([g.col for g in gs]), 'fx', 180)
    m.add(g.move(*FO), name)

# ---------------------------------------------------------------- posture: the whole machine as a handful of numbers
FEET = [f'{i}{q}' for i, _, _ in LEGS for q in ('.L', '.R')]
sgn = lambda k: 1 if k.endswith('.L') else -1


def ready():
    """body = offset and turn of the hull; foot = offset of each foot from where it stands, and how it leans; gun: swing (0 folded .. 1 forward), pitch, flip of the front
    half (0..1), part of the rails (metres)."""
    return dict(at=[0, 0, 0], body=[0, 0, 0, 0, 0, 0], head=[0, 0, 0], tail=[0, 0], fang=0.0, palp=[0, 0], swing=0.0, pitch=0.0, yaw=0.0, flip=0.0, part=0.0,
                foot={k: [0, 0, 0, .24, 1.0] for k in FEET}, fx=[])


def aim_basis(z, y):
    z = Vector(z).normalized()
    y = Vector(y)
    y = (y - z * y.dot(z)).normalized()
    return Matrix((y.cross(z), y, z)).transposed()


REST = {}
for i, H, F in LEGS:
    K_, An, d = bend3(H, F)
    for q, s in (('.L', 1), ('.R', -1)):
        f = A(s, 1, 1)
        REST[f'{i}{q}'] = [x * f for x in (H, K_, An, F, d)]


def leg(P, k, target, lean, up=1.0):
    H0, K0, A0, F0, d0 = REST[k]
    H = np.array(P.d('body') @ Vector(H0))
    F = np.asarray(target, float)
    d = unit((F - H) * [1, 1, 0])
    An = F + unit(UP * up - d * lean) * L3                                 # up 1: it stands on its claw; -1: it holds the claw high
    v = An - H
    dist = np.linalg.norm(v)
    if dist > (L1 + L2) * .998:
        P.short[k] = max(P.short.get(k, 0), dist - L1 - L2)
    D = min(max(dist, .12), (L1 + L2) * .998)
    u = v / dist
    x = (L1 ** 2 + D * D - L2 ** 2) / (2 * D)
    pl = UP + d * .15 - u * ((UP + d * .15) @ u)
    Kn = H + u * x + unit(pl) * math.sqrt(max(L1 ** 2 - x * x, 1e-6))
    E = H + u * D
    side = lambda q: np.cross(q, UP)
    for b, p, a, c, a0, c0 in ((f'thigh{k[0]}', H, H, Kn, H0, K0), (f'shin{k[0]}', Kn, Kn, E, K0, A0), (f'foot{k[0]}', E, E, E + (F - An), A0, F0)):
        R = aim_basis(c - a, side(d)) @ aim_basis(c0 - a0, side(d0)).transposed()
        P.world(b + k[1:], Vector(p), R)
    c = f'coxa{k[0]}{k[1:]}'                                                  # the collar turns with the leg, not up and down
    R = P.d('body').to_3x3()
    di, d0_ = R.transposed() @ Vector(d), Vector(d0)
    P.world(c, P.d('body') @ Vector(m.bones[c][0]), R @ Matrix.Rotation(math.atan2(di.y, di.x) - math.atan2(d0_.y, d0_.x), 3, 'Z'))


SWING = 180 - 2 * math.degrees(TILT) + math.degrees(TILT)                    # from folded back to level and forward


def apply(P, s):
    P.fk('root', loc=s['at'])
    P.fk('body', *s['body'][3:], loc=s['body'][:3])
    P.fk('head', *s['head'])
    P.fk('tail', s['tail'][0], 0, s['tail'][1])
    for q, sd in (('.L', 1), ('.R', -1)):
        P.fk('fang' + q, s['fang'], 0, 0)
        P.fk('palp' + q, s['palp'][0 if sd > 0 else 1], 0, 0)
    P.fk('mount', SWING * s['swing'] + s['pitch'], 0, 0)
    if s['yaw']:
        P.D['mount'] = P.D['mount'] @ Matrix.Translation(Vector(MO)) @ Matrix.Rotation(math.radians(s['yaw']), 4, Vector(RU)) @ Matrix.Translation(-Vector(MO))
    P.fk('flip', 180 * s['flip'], 0, 0)
    for n in ('barA', 'barB'):
        for q, sd in (('.L', 1), ('.R', -1)):
            P.fk(n + q, loc=(sd * s['part'], 0, 0))
    at_ = np.array(s['at'], float)
    for k in FEET:
        x, y, z, lean, up = s['foot'][k]
        leg(P, k, REST[k][3] + (x * sgn(k), y, z) + at_, lean, up)
    rest_ = P.pt('body', (0, -.2, 1.1))
    for b in FXB:
        P.world(b, rest_, Matrix.Identity(3))
    for e in s['fx']:
        b, pos, R, sc = e(P) if callable(e) else e
        P.world(b, V(*pos), R)
        P.scale[b] = sc


def add(s, k, *d):
    s[k] = [a + b for a, b in zip(s[k], d)]


# ---------------------------------------------------------------- motion
def curves(f, **ch):
    """Several channels at once: name={frame: value}."""
    return {k: pchip(f, v) for k, v in ch.items()}


def fx(s, bone, pos, sc, R=None):
    if np.max(sc) > .012:
        s['fx'].append((bone, tuple(pos), R if R is not None else rot3(), sc if np.isscalar(sc) else tuple(max(float(q), 1e-4) for q in sc)))


def towards(d, up=(0, 0, 1)):
    """Turns -Y along d."""
    y = -Vector(d).normalized()
    z = Vector(up)
    z = (z - y * z.dot(y)).normalized()
    return Matrix((y.cross(z), y, z)).transposed()


def between(s, bone, a, b, w=1.0):
    """A line that is one metre long at rest, drawn from a to b."""
    d = np.asarray(b, float) - np.asarray(a, float)
    fx(s, bone, a, (w, np.linalg.norm(d), w), towards(d))


EYES = [np.asarray(p) + np.asarray(n) * r * .5 for p, n, r in LENS]
EYES += [p * A(-1, 1, 1) for p in EYES]
TIP = np.array(GB.p(0, 0, LB + .10))
TG = A(0, -6.25, 1.30)
out_ = {k: REST[k][4] for k in FEET}


def step(s, f, k, t0, d=(0, 0), T=7, hgt=.26, ring=True):
    """A foot lifts at t0, reaches out by d (outwards, forwards) and is set down hard: a ring of light runs out from the claw."""
    t = (f - t0) / T
    q = float(smoothstep(t, .15, .9))
    s['foot'][k][2] += hgt * math.sin(pi * min(max(t, 0), 1)) ** .8
    s['foot'][k][0] += d[0] * abs(out_[k][0]) * q
    s['foot'][k][1] += d[0] * out_[k][1] * q + d[1] * q
    if ring and t >= 1:
        u = (f - t0 - T) / 11
        if u < 1:
            p = REST[k][3] + (s['foot'][k][0] * sgn(k), s['foot'][k][1], 0)
            z = (.35 + 1.35 * (1 - (1 - u) ** 2)) * (1 - .97 * float(smoothstep(u, .6, 1)))
            fx(s, f'fx_step{FEET.index(k)}', p + A(0, 0, .015), (z, z, 1))


def idle(s, f, L):
    """It breathes on eight legs, looks from one thing to the next without haste, and one claw feels the ground."""
    w = lambda n=1, p=0.0: math.sin(2 * pi * (n * f / L + p)) - math.sin(2 * pi * p)
    add(s, 'body', .022 * w(1, .1), .020 * w(1, .3), .024 * w(2, .1), .9 * w(2, .3), .8 * w(1, .1), 1.6 * w(1))
    look = pchip(f, {0: 0, 12: 0, 17: 13, 34: 13, 39: -15, 62: -15, 68: 5, 82: 5, 88: 0, L: 0})      # quick, then still
    nod = pchip(f, {0: 0, 12: 0, 17: -3, 34: -3, 39: 5, 62: 5, 68: 0, L: 0})
    s['head'] = [nod, 0, look]
    s['tail'] = [2.0 * w(1, .15), 1.5 * w(1, .4)]
    s['fang'] = 5 * w(2, .75) + 13 * (spike(f, 40, 44, 50) + spike(f, 52, 55, 62))
    s['palp'] = [9 * w(2, .1), 9 * w(2, .6)]
    s['pitch'] = 1.2 * w(1, .6)
    up = pchip(f, {0: 0, 22: 0, 28: 1, 34: .8, 37: .15, 40: .75, 43: .15, 47: 0, L: 0})                 # it taps twice
    s['foot']['0.R'][2] += .30 * up
    s['foot']['0.R'][1] -= .16 * up
    s['foot']['0.R'][3] -= .22 * up
    step(s, f, '3.L', 66, T=9, hgt=.10, ring=False)


HIT = 45
ORDER = ['0.L', '0.R', '3.R', '3.L', '1.R', '1.L', '2.L', '2.R']


def attack(s, f, L):
    """Eight legs are set, the rail swings over the head and unfolds. The lenses spin a web of light round the enemy and draw it tight; the shot goes through its middle."""
    for i, k in enumerate(ORDER):
        step(s, f, k, 1 + 1.7 * i, (.13, 0))
        q = float(smoothstep(f, 68 + 1.2 * i, 76 + 1.0 * i))                    # and back again
        s['foot'][k][2] += .16 * math.sin(pi * q)
        s['foot'][k][0] -= .13 * abs(out_[k][0]) * q
        s['foot'][k][1] -= .13 * out_[k][1] * q
    kick = jolt(f, HIT, 7, 60)
    c = curves(f, z={0: 0, 8: .05, 20: -.20, 30: -.30, HIT - 3: -.33, HIT: -.30, HIT + 3: -.40, HIT + 9: -.33, 62: -.22, 78: .03, L: 0},
               y={0: 0, 14: .04, 30: .02, HIT - 4: -.06, HIT: -.06, HIT + 2: .34, HIT + 6: .30, 60: .10, 72: 0, L: 0},
               pitch={0: 0, 12: 4, 22: -3, 32: 2, HIT - 1: 3, HIT + 2: -11, HIT + 7: -5, 60: 0, L: 0},
               swing={0: 0, 6: -.03, 10: .04, 21: 1.02, 24: 1, 61: 1, 63: 1.01, 76: -.01, 79: 0, L: 0}, flip={0: 0, 17: 0, 27: 1.02, 30: 1, 54: 1, 56: 1.01, 68: 0, L: 0},
               part={0: 0, 29: 0, 34: .040, HIT: .046, HIT + 2: .090, HIT + 8: .05, 55: 0, L: 0}, tail={0: 0, 12: -4, 24: 5, HIT: 4, HIT + 2: 13, HIT + 9: 5, 66: 0, L: 0},
               fang={0: 0, 14: 0, 24: 26, HIT: 30, HIT + 3: -8, 60: 8, 74: 0, L: 0}, head={0: 0, 14: 0, 24: -9, HIT: -7, HIT + 3: 6, 60: 0, L: 0})
    add(s, 'body', 0, c['y'], c['z'], c['pitch'], .7 * math.sin(f * 2.4) * spike(f, 32, 43, HIT + 1), 0)
    s['head'] = [c['head'], 0, 0]
    s['tail'] = [c['tail'], 0]
    s['fang'] = c['fang']
    s['palp'] = [-20 * float(smoothstep(f, 14, 24)) * (1 - float(smoothstep(f, 56, 70)))] * 2
    s['swing'], s['flip'], s['part'] = c['swing'], c['flip'], c['part']
    on = float(smoothstep(f, 14, 24)) * (1 - float(smoothstep(f, 58, 70)))       # it points at the enemy, whatever the hull does
    M_ = MO + A(0, c['y'], c['z'])
    s['pitch'] = on * (math.degrees(math.atan2(M_[2] - TG[2], M_[1] - TG[1])) - (c['pitch'] + c['tail']) * (1 - .55 * float(smoothstep(f, HIT, HIT + 2)) * (1 - float(smoothstep(f, HIT + 8, 58)))))
    # the web that is a sight
    grow = pchip(f, {0: 0, 16: .02, 24: .85, 30: 1.25, 34: 1.22, 43: .20, HIT: .16, L: .16})
    turn = pchip(f, {0: -150, 16: -150, 30: 0, 34: 6, 43: 170, L: 200})
    spun = pchip(f, {0: 0, 18: .04, 31: 1, L: 1})
    if 15 < f <= HIT:
        fx(s, 'fx_rad', TG, (grow, 1, grow), rot3(0, turn, 0))
        fx(s, 'fx_spi', TG + (0, .02, 0), (grow * spun, 1, grow * spun), rot3(0, turn - 70 * (1 - spun), 0))
        fx(s, 'fx_pane', TG + (0, .04, 0), (grow * spun, 1, grow * spun), rot3(0, turn, 0))
    if 15 < f < HIT:
        for i, p in enumerate(EYES):                                         # each lens draws at the edge of its own turn of thread
            a = math.radians(turn * 1.6 + 45 * i + 14 * f * (1 - float(smoothstep(f, 28, 34))))
            r = grow * spun * (.98 if i % 2 else .66) * (1 - float(smoothstep(f, 35, 43)))
            q = TG + A(math.cos(a) * r, 0, math.sin(a) * r)
            w = min(1.0, (f - 15) / 3) * (.75 + .25 * math.sin(f * 2.1 + i))
            s['fx'].append(lambda P, p=p, q=q, i=i, w=w: (f'fx_line{i}', tuple(P.pt('head', p)), towards(q - np.array(P.pt('head', p))), (w, float(np.linalg.norm(q - np.array(P.pt('head', p)))), w)))
    # power runs up the barrel
    for i in range(4):
        t = (f - 31 - 3.2 * i) / 7.5
        if 0 <= t <= 1 and f < HIT + 1:
            z = .55 + .65 * t
            s['fx'].append(lambda P, t=t, z=z, i=i: (f'fx_coil{i}', tuple(np.array(P.pt('mount', MO + RD * .3)) * (1 - t) + np.array(P.pt('flip', TIP)) * t),
                                                     towards(np.array(P.pt('flip', TIP)) - np.array(P.pt('mount', MO))), (z, 1, z)))
    core = pchip(f, {0: 0, 31: 0, 42: 1.0, HIT: 1.7, HIT + 4: .6, HIT + 9: 0, L: 0})
    if core > .03:
        s['fx'].append(lambda P: ('fx_core', tuple(P.pt('mount', MO + RD * .35)), towards(np.array(P.pt('flip', TIP)) - np.array(P.pt('mount', MO))), (core, LA + LB - .35, core)))
    fl = pchip(f, {0: 0, 36: 0, HIT - 1: .30, HIT: 1.25, HIT + 3: .95, HIT + 9: 0, L: 0})
    if fl > .03:
        s['fx'].append(lambda P: ('fx_flare', tuple(P.pt('flip', TIP)), rot3(0, 13 * f, 0), (fl, fl, fl)))
    if HIT <= f < HIT + 10:                                                 # the shot
        w = pchip(f, {HIT: 1.5, HIT + 1: 2.1, HIT + 4: 1.1, HIT + 7: .5, HIT + 10: .03})
        s['fx'].append(lambda P: ('fx_beam', tuple(P.pt('flip', TIP)), towards(TG - np.array(P.pt('flip', TIP))), (w, float(np.linalg.norm(TG - np.array(P.pt('flip', TIP)))) + .9, w)))
    for i in range(3):                                                    # rings it leaves in the air
        t = (f - HIT - 1.2 * i) / 13
        if 0 <= t < 1:
            r = (.16 + (.62 - .10 * i) * (1 - (1 - t) ** 2.2)) * (1 - .97 * float(smoothstep(t, .70, 1)))
            s['fx'].append(lambda P, i=i, r=r: (f'fx_shock{i}', tuple(np.array(P.pt('flip', TIP)) * (1 - (.12 + .27 * i)) + TG * (.12 + .27 * i)), towards(TG - np.array(P.pt('flip', TIP))), (r, 1, r)))
    if HIT <= f < HIT + 12:
        z = pchip(f, {HIT: .5, HIT + 2: 1.45, HIT + 6: 1.1, HIT + 12: .02})
        fx(s, 'fx_star', TG, z, rot3(0, 15 * (f - HIT), 0))
    for i in range(2):
        t = (f - HIT - 2 - 4 * i) / 14
        if 0 <= t < 1:
            r = (.3 + 1.9 * (1 - (1 - t) ** 2)) * (1 - .97 * float(smoothstep(t, .72, 1)))
            fx(s, f'fx_floor{i}', TG * (1, 1, 0) + (0, 0, .03 + .01 * i), (r, r, 1))
    for i, b in enumerate(SHR):                                            # the web is torn to pieces
        t = (f - HIT) / 20
        if 0 <= t < 1:
            a = 2 * pi * i / 9 + .3
            q = 1 - (1 - t) ** 2.4
            r = 1.9 * q * (.7 + .3 * ((i * .618) % 1))
            z = (1.15 - .25 * (i % 3)) * (1 - .97 * float(smoothstep(t, .6, 1)))
            fx(s, b, TG + A(math.cos(a) * r, -.6 * q * (i % 2), math.sin(a) * r * .8 - .9 * t * t), z, rot3(150 * t + 40 * i, 200 * t, 90 * t))


BLOW = 31


def defend(s, f, L):
    """It draws back, crosses its forelegs before its face and spins a net of light between them."""
    k = pchip(f, {0: 0, 4: -.08, 13: 1, 49: 1, 60: -.03, L: 0})
    kk = max(k, 0)
    hit = spike(f, BLOW - 1, BLOW + 1, BLOW + 12)
    j = jolt(f, BLOW, 5, 6)
    s['body'] = [0, .16 * k + .12 * hit, -.24 * k - .05 * hit, -9 * k - 3 * hit, 1.2 * j, 0]
    s['head'] = [8 * kk - 5 * hit, 0, 0]
    s['tail'] = [9 * k + 5 * hit, 0]
    s['fang'] = 24 * kk + 8 * math.sin(f * 1.6) * kk
    s['palp'] = [-26 * kk, -26 * kk]
    s['pitch'] = 4 * kk
    for q, late in (('.L', 0), ('.R', 2.5)):                                  # the forelegs go up and cross, claws high
        u = pchip(f - late, {0: 0, 3: 0, 12: 1, 47: 1, 57: 0, L: 0})
        ft = s['foot']['0' + q]
        x0 = REST['0' + q][3][0] * sgn('0' + q)
        ft[0] += (-.42 - x0) * u
        ft[1] += (.42 + (.10 if q == '.L' else 0) + .10 * hit) * u
        ft[2] += (2.02 + .03 * j) * u + .25 * math.sin(pi * min(u, 1)) * (1 if f < 20 else 0)
        ft[3] += (-.24 + .30) * u
        ft[4] += -1.95 * u
    for i, kf in enumerate(('1.L', '1.R')):
        step(s, f, kf, 3 + 2 * i, (.05, -.16), hgt=.18)
        q = float(smoothstep(f, 52 + 2 * i, 60 + 2 * i))
        s['foot'][kf][2] += .12 * math.sin(pi * q)
        s['foot'][kf][0] -= .05 * abs(out_[kf][0]) * q
        s['foot'][kf][1] -= (.05 * out_[kf][1] - .16) * q
    C = A(0, -1.95 + .16 * hit, 1.36)
    R_ = pchip(f, {0: 0, 9: .02, 16: 1.12, 19: 1.32, 22: 1.28, BLOW - 1: 1.28, BLOW + 1: 1.14, BLOW + 5: 1.36, BLOW + 10: 1.28, 48: 1.28, 56: .02, L: 0})
    sp = pchip(f, {0: 0, 12: .04, 23: 1, L: 1})
    T_ = lambda a: rot3(-10) @ rot3(0, a, 0)
    if R_ > .03:
        a = pchip(f, {0: -120, 9: -120, 23: 0, 48: 14, 56: 90, L: 90})
        fx(s, 'fx_rad', C, (R_, 1, R_), T_(a))
        fx(s, 'fx_spi', C + (0, .03, 0), (R_ * sp, 1, R_ * sp), T_(a - 150 * (1 - sp)))
        fx(s, 'fx_pane', C + (0, .05, 0), (R_ * sp, 1, R_ * sp), T_(a))
        if f < 24:                                                         # the lenses help to spin it
            for i, p in enumerate(EYES):
                g_ = math.radians(16 * f + 45 * i)
                q = C + A(math.cos(g_), 0, math.sin(g_)) * R_ * (.35 + .6 * sp)
                w = .8 * min(1, (24 - f) / 4)
                s['fx'].append(lambda P, p=p, q=q, i=i, w=w: (f'fx_line{i}', tuple(P.pt('head', p)), towards(q - np.array(P.pt('head', p))), (w, float(np.linalg.norm(q - np.array(P.pt('head', p)))), w)))
    H = C + (0, -.08, .10)
    if BLOW <= f < BLOW + 10:
        z = pchip(f, {BLOW: .3, BLOW + 1: .85, BLOW + 4: .7, BLOW + 10: .02})
        fx(s, 'fx_star', H, z, rot3(0, 19 * f, 0))
    for i in range(3):                                                    # the blow runs outwards along the net
        t = (f - BLOW - 2.5 * i) / 11
        if 0 <= t < 1:
            r = (.15 + 1.15 * t ** .7) * (1 - .97 * float(smoothstep(t, .75, 1)))
            fx(s, f'fx_shock{i}', H, (r, 1, r), rot3(-10))


def summon(s, f, L):
    """It comes down head first on one thread, turns in the air, lands on eight claws; the web of its card lights up under it, and the gun salutes."""
    LAND = 25
    c = curves(f, z={0: 2.35, 4: 1.75, 9: 1.15, 13: 1.02, 17: .98, LAND: 0, L: 0}, rx={0: 62, 12: 58, 17: 50, LAND: -4, 31: 3, 40: 0, L: 0},
               bz={0: 0, 18: 0, LAND - 1: .05, LAND + 3: -.36, LAND + 10: .06, 44: -.02, 52: 0, L: 0}, by={0: -.15, 17: -.15, LAND: 0, L: 0},
               rz={0: -70, 13: -8, 18: 0, L: 0}, fold={0: 1, 12: 1, 15: .92, LAND - 1: 0, L: 0},
               swing={0: 0, 36: 0, 45: .46, 50: .44, 60: 0, L: 0}, head={0: -30, 14: -22, LAND: 8, 32: -6, 44: -8, 54: 0, L: 0}, fang={0: 30, 20: 22, LAND: -6, 32: 16, 38: 0, 44: 18, 50: 0, L: 0})
    s['at'] = [0, 0, c['z']]
    add(s, 'body', 0, c['by'], c['bz'] + .10 * (c['rx'] / 60), c['rx'], 0, c['rz'])
    s['head'] = [c['head'], 0, 0]
    s['tail'] = [-10 * c['fold'] + 12 * spike(f, LAND, LAND + 3, LAND + 14), 0]
    s['fang'] = c['fang']
    s['palp'] = [18 * c['fold'], 18 * c['fold']]
    s['swing'] = c['swing']
    o = c['fold']
    for n, k in enumerate(FEET):                                           # the legs are gathered round the thread like a closed hand
        ft = s['foot'][k]
        F0 = REST[k][3]
        late = 1.2 * (n // 2)
        u = pchip(f - late * .6, {0: 1, 12: 1, 15: .92, LAND - 2: .04, LAND: 0, L: 0}) if f < LAND + 4 else 0.0
        yaw = math.radians(c['rz'])
        P_ = A(F0[0] * .46, -.10 + F0[1] * .40, .78 + .16 * (n // 2 % 2))
        P_ = A(P_[0] * math.cos(yaw) - P_[1] * math.sin(yaw), P_[0] * math.sin(yaw) + P_[1] * math.cos(yaw), P_[2])
        d = P_ - F0
        ft[0] += d[0] * sgn(k) * u
        ft[1] += d[1] * u
        ft[2] += d[2] * u
        ft[3] += .10 * u
        t = f - LAND - 1 - .5 * (n % 4)
        if 0 <= t < 12:
            z = (.35 + 1.5 * (1 - (1 - t / 12) ** 2)) * (1 - .97 * float(smoothstep(t / 12, .6, 1)))
            fx(s, f'fx_step{n}', F0 + A(0, 0, .015), (z, z, 1))
    if f < 24:
        w = 1.0 if f < 19 else (24 - f) / 5
        end = AC[-1] + A(0, .02, .02)
        s['fx'].append(lambda P: ('fx_drop', tuple(P.pt('tail', end)), rot3(), (w, 1, 6.5 - 2.5 * float(smoothstep(f, 18, 24)))))
    g = pchip(f, {0: 0, LAND: .05, LAND + 8: 1.95, LAND + 11: 1.85, 46: 1.85, 58: .02, L: 0})
    if g > .04:
        sp = pchip(f, {0: 0, LAND + 1: .05, LAND + 12: 1, L: 1})
        a = pchip(f, {0: -90, LAND: -90, LAND + 12: 0, 46: 8, 58: 60, L: 60})
        flat = lambda a: rot3(90) @ rot3(0, a, 0)
        fx(s, 'fx_rad', CEN + (0, 0, .03), (g, 1, g), flat(a))
        fx(s, 'fx_spi', CEN + (0, 0, .035), (g * sp, 1, g * sp), flat(a - 90 * (1 - sp)))
    for i in range(2):
        t = (f - LAND - 1 - 4 * i) / 14
        if 0 <= t < 1:
            r = (.4 + 2.0 * (1 - (1 - t) ** 2)) * (1 - .97 * float(smoothstep(t, .72, 1)))
            fx(s, f'fx_floor{i}', CEN + (0, 0, .02 + .01 * i), (r, r, 1))


def card(s, f, L):
    """It rears over the one who holds the card: forelegs high, the long gun out over its head, its web behind it."""
    s['body'] = [0, .10, -.06, -13, 0, 0]
    s['head'] = [16, 0, 9]
    s['tail'] = [10, 0]
    s['fang'] = 24
    s['palp'] = [-24, -14]
    s['swing'], s['flip'], s['part'], s['pitch'] = 1, 1, .05, -1
    s['yaw'] = 4
    for q, x, y, z in (('0.L', .34, .05, 2.25), ('0.R', .42, .05, 2.05)):
        s['foot'][q] = [x, y, z, .55, -1.0]
    for i, b in enumerate(('fx_rad', 'fx_spi', 'fx_pane')):
        fx(s, b, (-1.02 - .015 * i, 1.80 + .03 * i, 1.50), (2.2, 1, 2.2), rot3(0, 0, 28) @ rot3(0, 7, 0))
    s['fx'].append(lambda P: ('fx_flare', tuple(P.pt('flip', TIP)), rot3(0, 12, 0), (.42, .42, .42)))
    for i, t in enumerate((.52, .84)):
        s['fx'].append(lambda P, t=t, i=i: (f'fx_coil{i}', tuple(np.array(P.pt('mount', MO + RD * .3)) * (1 - t) + np.array(P.pt('flip', TIP)) * t),
                                            towards(np.array(P.pt('flip', TIP)) - np.array(P.pt('mount', MO))), (.72 + .2 * t, 1, .72 + .2 * t)))


def poser(P, clip, f, L):
    s = ready()
    dict(idle=idle, attack=attack, defend=defend, summon=summon, card=card)[clip](s, f, L)
    apply(P, s)


m.poser = poser
m.clip('idle', 96, {}, loop=True)
m.clip('attack', 86, {}, hit=HIT)
m.clip('defend', 66, {}, guard=(14, 49))
m.clip('summon', 64, {})
m.card_pose = lambda: m.clip('card', 4, {})

if __name__ == '__main__':
    m.finish(ao=.35 if '--draft' not in sys.argv else 0, ao_tint='#1a0a12', ao_dist=.25, soft=1, card=dict(clip='card', frame=2, yaw=24, pitch=-8, zoom=1.3))
