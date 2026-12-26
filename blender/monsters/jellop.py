"""Jellop, Syrup Stalker: a lean panther of raspberry syrup. Glaze runs over its back in two layers, a ruff of piped cream lies on its
shoulders, sugar crystals grow along the spine, and between the ribs hot caramel glows.

The living forms are sculpted as fields: `Field` melts limbs and muscles into one another and cuts sockets and rib slots, `nets` turns a field into an
even skin of quads that lies exactly on it. The glaze is a field too: the body a little thicker, inside a region of drips. `Mech` writes the clips
itself, one key a frame, with the paws solved from where they stand.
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
from human import lock, sweep, ramp as stops

forge.SURFACES['gloss'] = lambda p: (p.noise(3, 1) * 0, p.noise(3, 1) * 0 + 1, .001)  # even colour, no pattern at all
HOTG, EYE = 'glow:#ff8a2a', 'glow:#fff0c0'
WINE0, WINE1, WINE2, WINE3 = '#3d0620', '#6e0d38', '#a01a4e', '#c93068'      # dark raspberry glaze
RASP0, RASP1, RASP2, RASP3 = '#6e0d38', '#b0285a', '#dc3f78', '#ee6593'      # the body
ROSE0, ROSE1, ROSE2 = '#e85b8d', '#ff8fb4', '#ffc4d8'                        # the light glaze on top
CREAM = ('#cf8fa6', '#ffeaee', '#ffffff')
V = lambda *a: Vector(a)
A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
sin, cos, pi = np.sin, np.cos, np.pi
SIDES = (('.L', 1), ('.R', -1))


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


def paintv(g, c, mat, surf='gloss'):
    g.col[:, :3] = c
    g.mat = mat
    if surf:
        g.surface(surf, 1, .5)
    return g


# ---------------------------------------------------------------- frames and bones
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

m = Mech('jellop', 'Jellop, Syrup Stalker', deck='Candy', attribute='WATER', type='Beast', level=3, atk=1400, defense=1700,
         accent='#ff5f9e', range='melee', reach=3.2, lore='It has no bones to break and no footsteps to hear. '
         'The guards of the Sugar Palace look for it on the walls, and forget the floor.')

# ---------------------------------------------------------------- skeleton

B = m.bone
B('root', (0, 0, 0), (0, 0, .25))
B('body', (0, .10, .92), (0, -.12, .92), 'root')
B('hips', (0, .14, .94), (0, .62, .95), 'body')
B('chest', (0, .02, .92), (0, -.50, .94), 'body')
B('neck1', (0, -.50, .97), (0, -.70, 1.04), 'chest')
B('neck2', (0, -.70, 1.04), (0, -.90, 1.09), 'neck1')
HO, HS = A(0, -1.07, 1.12), 1.16                                             # middle of the skull, size of the head
hp = lambda x, f, z: HO + A(x, -f, z) * HS                                   # head coordinates: side, forward, up
B('head', hp(0, -.10, -.01), hp(0, .25, -.01), 'neck2')
B('jaw', hp(0, -.015, -.065), hp(0, .21, -.105), 'head')
B('ear.L', hp(.088, -.055, .078), hp(.125, -.095, .150), 'head')
SH, EL, WR = (.165, -.49, .90), (.215, -.27, .635), (.205, -.42, .215)
B('blade.L', (.105, -.33, 1.06), (.155, -.45, .94), 'chest')
B('arm1.L', SH, EL, 'blade.L')
B('arm2.L', EL, WR, 'arm1.L')
B('paw.L', WR, (.205, -.56, .05), 'arm2.L')
HJ, KN, HK = (.125, .47, .90), (.195, .24, .60), (.180, .62, .335)
B('leg1.L', HJ, KN, 'hips')
B('leg2.L', KN, HK, 'leg1.L')
B('foot.L', HK, (.180, .42, .045), 'leg2.L')
TAIL = [(0, .70, .955), (0, .88, .885), (0, 1.06, .765), (0, 1.26, .685), (0, 1.47, .685), (0, 1.66, .765), (0, 1.80, .90)]
TB = m.chain('tail', TAIL, 'hips')
m.mirror_bones()

# ---------------------------------------------------------------- the body: muscles over a lean frame

RIBS = []                                                                    # five slots between the ribs: (path, depth below the skin)
for i in range(5):
    y, u = -.165 + .078 * i, i / 4
    z1, z0 = .955 - .012 * i, .755 - .075 * (1 - abs(u - .35)) + .055 * u
    t = np.linspace(0, 1, 8)
    RIBS.append(np.stack([0 * t + 1, y + .070 * sin(t * pi * .62) + .012 * t, z1 + (z0 - z1) * t], 1))

T0 = Field()
T0.add(limb([(0, .74, .955), (0, .58, .965), (0, .38, .935), (0, .14, .885), (0, -.10, .860), (0, -.32, .850), (0, -.50, .885), (0, -.62, .935)],
            [(.060, .065), (.120, .125), (.150, .165), (.128, .158), (.168, .200), (.188, .232), (.168, .205), (.110, .130)]), 0)
T0.add(limb([(0, -.44, .955), (0, -.66, 1.030), (0, -.90, 1.090), (0, -1.02, 1.12)], [(.150, .175), (.132, .152), (.118, .130), (.105, .110)]), .06)
T0.add(limb([(0, -.40, 1.02), (0, -.12, 1.005), (0, .16, 1.012), (0, .44, 1.045), (0, .64, 1.02)], [(.050, .030), (.046, .030), (.046, .030), (.055, .030), (.04, .03)]), .06)   # the spine
# shoulder: blade, its two muscles, upper arm, triceps
T0.add(limb([(.072, -.285, 1.092), (.118, -.36, 1.02), (.160, -.47, .905)], [(.036, .070), (.050, .108), (.060, .088)], up=(0, 1, 0)), .055)
T0.add(limb([(.110, -.205, 1.03), (.165, -.255, .88), (.207, -.262, .70)], [(.040, .062), (.062, .092), (.046, .066)], up=(0, 1, 0)), .035)
T0.add(limb([SH, (.200, -.40, .77), EL], [(.070, .088), (.066, .080), (.050, .058)], up=(0, 1, 0)), .035)
T0.add(egg((.115, -.565, .885), (.075, .070, .105), (10, 0, 12)), .04)                                                       # breast
# foreleg
T0.add(limb([EL, (.222, -.300, .53), (.214, -.370, .36), WR, (.205, -.435, .12)], [(.054, .070), (.060, .079), (.046, .056), (.045, .051), (.050, .055)], up=(0, 1, 0)), .025)
T0.add(egg((.244, -.315, .555), (.034, .052, .110), (-12, 0, 0)), .02)                                                        # the muscle outside the forearm
T0.add(egg((.207, -.245, .640), (.030, .032, .044), (20, 0, 0)), .025)                                                        # point of the elbow
# haunch
T0.add(egg((.105, .555, .985), (.075, .130, .085), (-18, 0, -8)), .05)
T0.add(limb([(.110, .50, .945), (.160, .40, .80), (.190, .275, .635)], [(.072, .150), (.083, .135), (.060, .074)], up=(0, 1, 0)), .045)
T0.add(limb([(.090, .655, .925), (.145, .545, .78), (.182, .400, .60)], [(.050, .066), (.058, .080), (.046, .062)], up=(0, 1, 0)), .030)  # hamstring
T0.add(egg((.195, .232, .605), (.047, .042, .055)), .03)                                                                       # knee
T0.add(limb([KN, (.196, .39, .505), (.186, .53, .400), HK], [(.054, .070), (.055, .074), (.038, .046), (.034, .039)], up=(0, 1, 0)), .025)
T0.add(egg((.180, .650, .348), (.022, .026, .032)), .03)                                                                       # heel
T0.add(limb([HK, (.180, .575, .20), (.180, .510, .085)], [(.031, .035), (.031, .034), (.042, .042)], up=(0, 1, 0)), .025)
# paws: a broad cushion, four toes with a clear knuckle each
TOES = {}
for nm, (x0, y0), kk in (('paw', (.205, -.465), 1.18), ('foot', (.180, .455), 1.04)):
    T0.add(limb([(x0, y0 + .040 * kk, .052 * kk), (x0 + .002, y0 - .040 * kk, .056 * kk)], [(.062 * kk, .050 * kk), (.076 * kk, .052 * kk)]), .04)
    TOES[nm] = []
    for i, (dx, dy, ang) in enumerate(((-.062, .016, -10), (-.022, -.004, -3), (.022, -.004, 3), (.062, .016, 10))):
        a = math.radians(ang)
        c = A(x0 + dx * kk, y0 - .072 * kk + dy * kk, .044 * kk)
        d = A(math.sin(a), -math.cos(a), 0)
        T0.add(limb([c - d * .035 * kk + A(0, 0, .022 * kk), c + d * .010 * kk + A(0, 0, .014 * kk), c + d * .040 * kk - A(0, 0, .006 * kk)],
                    [(.0230 * kk, .028 * kk), (.0255 * kk, .033 * kk), (.0215 * kk, .026 * kk)]), .014)
        TOES[nm].append((c, d, kk))
T0.add(limb(TAIL + [(0, 1.835, 1.03)], [.062, .048, .042, .037, .035, .036, .044, .034], res=5), .05)


# ---------------------------------------------------------------- the skull: heavy, broad in the jaw, eyes deep under the brow

sc = lambda r: np.asarray(r, float) * HS
hl = lambda pts, r, up=(0, 0, 1), res=4: limb([hp(*q) for q in pts], sc(r), up, res)
he = lambda c, r, rot=(0, 0, 0): egg(hp(*c), sc(r), rot)
T0.add(he((0, 0, .022), (.120, .132, .097)), .05)
T0.add(he((0, .075, .055), (.082, .078, .042)), .03)
T0.add(hl([(0, .06, -.006), (0, .140, -.014), (0, .196, -.024)], [(.092, .066), (.074, .060), (.060, .052)]), .035)
T0.add(hl([(0, .04, .084), (0, .125, .066), (0, .214, .020)], [(.042, .022), (.036, .020), (.030, .018)]), .028)
T0.add(hl([(0, .02, .104), (0, -.13, .088)], [(.030, .020), (.036, .024)]), .05)
T0.add(hl([(.022, .128, .068), (.064, .114, .088), (.116, .050, .088)], [.016, .021, .016]), .036)                          # brow
T0.add(hl([(.058, .128, -.006), (.100, .070, .000), (.126, -.005, .008)], [.021, .028, .024]), .030)                         # cheekbone
T0.add(he((.090, -.004, -.050), (.050, .076, .078), (8, 0, 0)), .028)                                                       # the muscle of the jaw
T0.add(he((.034, .196, -.048), (.042, .043, .036)), .016)                                                                   # lips
T0.cut(hl([(.040, .166, .030), (.070, .136, .044), (.110, .084, .062)], [(.012, .014), (.017, .020), (.010, .014)]), .020)  # sockets
for pts in ([(.022, .150, .062), (.048, .158, .030), (.056, .168, .004)], [(.030, .176, .034), (.050, .182, .006), (.060, .176, -.012)]):          # the snarl folds the nose
    T0.cut(hl(pts, [.004, .0075, .003]), .012)
MOUTH = he((0, .115, -.118), (.070, .130, .038), (3, 0, 0))
T0.cut(MOUTH, .010)

BODY = T0.copy()                                                             # the skin with its slots; T0 stays whole, the glaze runs over it
RP = []
for r in RIBS:
    p, n = march(T0, r * [.45, 1, 1], (-1, 0, 0))
    RP.append((p, n))
    k = sin(np.linspace(.12, pi - .12, 8)) ** .6
    BODY.cut(limb(p - n * .012, np.stack([.0165 * k, .050 * k], 1), up=n.mean(0)), .016)


def low(p):
    return np.where(p[:, 2] < .004, .004 - p[:, 2], 0)


CUT = -.925                                                                  # body and head are two skins of one field, the head in finer quads
body = nets(BODY, (-.36, -1.03, -.01), (.36, 1.92, 1.24), .0202)
body = keep_faces(body, body.v[:, 1] > CUT)
body.v[:, 2] = np.maximum(body.v[:, 2], .004)

SKIN = [b for b in m.bones if b not in ('root', 'jaw', 'head', 'ear.L', 'ear.R')]


def skin_weights(g, names, power, rounds=5):
    """Distance weights, a leg never pulls at the other side, evened out along the skin."""
    g.skin(names, power)
    W = Monster._weights(m, g)
    M_ = np.stack([W[n] for n in names], 1)
    for j, n in enumerate(names):
        if n[-2:] in ('.L', '.R'):
            M_[:, j] *= smoothstep(g.v[:, 0] * (1 if n[-1] == 'L' else -1), -.01, .05)
    E = np.unique(np.sort(np.array([(q[i], q[(i + 1) % len(q)]) for q in g.f for i in range(len(q))]), 1), axis=0)
    deg = np.bincount(E.ravel(), minlength=len(g.v))[:, None]
    for _ in range(rounds):
        S = np.zeros_like(M_)
        np.add.at(S, E[:, 0], M_[E[:, 1]])
        np.add.at(S, E[:, 1], M_[E[:, 0]])
        M_ = M_ * .4 + S / deg * .6
    return M_


def top4(M_, names):
    cut = np.sort(M_, 1)[:, -4][:, None]
    M_ = np.where((M_ >= cut) & (M_ > .015), M_, 0)
    M_ /= M_.sum(1, keepdims=True)
    return {n: M_[:, j] for j, n in enumerate(names) if M_[:, j].max() > 0}


WB = skin_weights(body, SKIN, 6, 4)
KD = forge.KDTree(len(body.v))
for i, p in enumerate(body.v):
    KD.insert(p, i)
KD.balance()


def like_skin(g, pts=None):
    """The part lies on the body and takes the weights of the skin under it; pts = one point for the whole part."""
    near = [KD.find_n(p, 5) for p in (g.v if pts is None else [pts])]
    ix = np.array([[q[1] for q in n] for n in near])
    k = 1 / (np.array([[q[2] for q in n] for n in near]) ** 2 + 1e-6)
    M_ = (WB[ix] * (k / k.sum(1, keepdims=True))[..., None]).sum(1)
    if pts is not None:
        M_ = np.repeat(M_, len(g.v), 0)
    g.w = ('map', top4(M_, SKIN), 0)
    return m.add(g)


def slot_dist(v):
    d = np.full(len(v), 9.0)
    for p, n in RP:
        q = spline(p, 4)
        a = v * [0, 1, 1]
        a[:, 0] = np.abs(v[:, 0])
        d = np.minimum(d, np.linalg.norm(a[:, None] - q[None], axis=2).min(1))
    return d


def skin_colour(g):
    """Deep where the light does not reach, wine red towards the paws, hot around the ribs."""
    v, n = g.v, g.normals()
    c = stops([(0, RASP0), (.40, RASP1), (.72, RASP2), (1, RASP3)], .30 + .62 * smoothstep(n[:, 2], -.9, .9) + .10 * smoothstep(np.abs(n[:, 0]), .3, 1))
    leg = smoothstep(-v[:, 2], -.62, -.10) * (v[:, 1] < 1)
    c = c * (1 - leg[:, None] * .80) + stops([(0, WINE0), (1, WINE2)], smoothstep(n[:, 2], -.8, .9)) * leg[:, None] * .80
    tail = smoothstep(v[:, 1], .95, 1.62)[:, None]
    c = c * (1 - tail * .85) + stops([(0, WINE0), (1, WINE2)], smoothstep(n[:, 2], -.8, .9)) * tail * .85
    d = slot_dist(v)
    hot = np.exp(-(d / .050) ** 2)[:, None]
    c = c * (1 - hot * .75) + rgb('#ff5a24') * hot * .75
    deep = smoothstep(-T0(v), .010, .034)[:, None]
    c = c * (1 - deep) + rgb('#ff9a34') * deep
    return paintv(g, c, 'bone')


skin_colour(body)
body.w = ('map', top4(WB, SKIN), 0)
for p, n in RP:                                                              # caramel lies at the bottom of the slots
    q = spline(p - n * .040, 2)
    t = np.linspace(0, 1, len(q))
    g = tube(q, np.stack([.021 * sin(np.clip(t, .06, .94) * pi) ** .5, .013 * sin(np.clip(t, .06, .94) * pi) ** .5], 1), sides=8, res=1, up=(0, 1, 0), sharp=180)
    g.col[:, :3] = stops([(0, '#ff6a1e'), (.5, '#ffd27a'), (1, '#ff6a1e')], np.interp(g.v[:, 2], np.sort(q[:, 2]), t))
    g.mat = HOTG
    like_skin(g)
    like_skin(g.mirrored())

# ---------------------------------------------------------------- the head

HEADB = SKIN + ['head']


def head_part(g):
    """Skin of the head: it leaves the weights of the neck behind over a hand's breadth."""
    near = [KD.find_n(p, 5) for p in g.v]
    ix = np.array([[q[1] for q in n] for n in near])
    k = 1 / (np.array([[q[2] for q in n] for n in near]) ** 2 + 1e-6)
    M_ = (WB[ix] * (k / k.sum(1, keepdims=True))[..., None]).sum(1)
    t = smoothstep(-g.v[:, 1], -CUT - .02, -CUT + .085)[:, None]
    g.w = ('map', top4(np.hstack([M_ * (1 - t), t]), HEADB), 0)
    return m.add(g)


loc = lambda v: (v - HO) * [1, -1, 1] / HS                                    # back to head coordinates
head = nets(T0, (-.20, -1.42, .92), (.20, -.88, 1.30), .0100)
head = keep_faces(head, head.v[:, 1] < CUT + .012)
skin_colour(head)
x_, f_, z_ = loc(head.v).T
ax_ = np.abs(x_)
eye0 = [hp(.043, .158, .031), hp(.072, .132, .044), hp(.107, .080, .060)]
head.tint(WINE1, smoothstep(f_, .10, .21) * smoothstep(-z_, .03, .07) * .45)             # a darker muzzle
head.tint('#2a0416', smoothstep(-MOUTH(head.v), -.010, .000))
head_part(head)

J = Field()
J.add(hl([(.080, -.012, -.080), (.070, .060, -.110), (.044, .138, -.124), (0, .170, -.122)], [(.024, .036), (.022, .032), (.026, .030), (.030, .028)]), 0)
J.add(he((0, .166, -.132), (.044, .034, .028)), .02)
J.add(he((0, .070, -.122), (.064, .105, .014)), .02)
jaw = nets(J, (-.20, -1.40, .88), (.20, -1.00, 1.10), .0118)
skin_colour(jaw)
n = jaw.normals()
jaw.tint('#2a0416', smoothstep(n[:, 2], .30, .75) * smoothstep(loc(jaw.v)[:, 2], -.118, -.106))
jaw.tint(WINE1, smoothstep(loc(jaw.v)[:, 1], .08, .19) * .5 * (n[:, 2] < .4))
m.add(jaw, 'jaw')
NO = Field()
NO.add(he((0, .229, .008), (.030, .021, .015)), 0).add(he((.018, .226, -.001), (.014, .017, .011)), .01).add(he((0, .232, -.014), (.008, .014, .018)), .012)
NO.cut(he((.0165, .246, -.004), (.0068, .012, .0050), (0, 25, 0)), .004)
nose = nets(NO, (-.06, -1.40, 1.07), (.06, -1.28, 1.17), .0056)
nose = keep_faces(nose, T0(nose.v) > -.004)
paintv(nose, stops([(0, '#1c020e'), (.6, '#4a0a26'), (1, '#8a2048')], smoothstep(nose.normals()[:, 2], -.6, 1.0)), 'gem')
m.add(nose, 'head')


def tooth(p, L, r, up, back=.10, bone='head'):
    p = hp(*p)
    t = np.linspace(0, 1, 6)
    P = p + np.stack([0 * t, back * L * HS * t ** 2, up * L * HS * t], 1)
    g = tube(P, r * HS * np.array([1.0, 1.0, .90, .70, .44, .16]), sides=9, res=1, up=(0, 1, 0), sharp=180)
    q = np.abs(g.v[:, 2] - p[2]) / (L * HS)
    return m.add(paintv(g, stops([(0, '#e79ab4'), (.35, '#ffeef2'), (1, '#ffffff')], q), 'bone'), bone)


for q in (1, -1):
    tooth((.039 * q, .200, -.066), .084, .0140, -1, .22)
    tooth((.0140 * q, .216, -.066), .030, .0085, -1)
    tooth((.054 * q, .138, -.046), .056, .0130, -1, .2)
    tooth((.059 * q, .100, -.044), .054, .0130, -1, .2)
    tooth((.031 * q, .180, -.110), .062, .0120, 1, .15, 'jaw')
    tooth((.011 * q, .190, -.110), .024, .0075, 1, 0, 'jaw')
    tooth((.052 * q, .125, -.112), .036, .0110, 1, .2, 'jaw')
thr = nets(Field().add(he((0, .000, -.088), (.074, .078, .044)), 0), (-.12, -1.20, .92), (.12, -.94, 1.10), .017)      # the dark of the throat
m.add(paintv(thr, np.tile(rgb('#2a0416'), (len(thr.v), 1)), 'skin'), 'head')
tg = nets(Field().add(hl([(0, .02, -.108), (0, .085, -.098), (0, .148, -.102)], [(.034, .012), (.034, .012), (.024, .009)]), 0), (-.06, -1.32, .97), (.06, -1.05, 1.04), .0105)
m.add(paintv(tg, stops([(0, '#5a0c30'), (1, '#e0527e')], smoothstep(tg.normals()[:, 2], -.5, 1)), 'gem'), 'jaw')

# eyes: narrow slits of light, white hot in the middle, in a lid of dark syrup
def almond(q, wide, up, dn, lift, key):
    c = spline(np.array(eye0), 8)
    mid = c.mean(0)
    c = mid + (c - mid) * wide
    t = np.linspace(-1, 1, len(c))
    N_ = unit([.52, -1, .18])
    up_ = np.cross(np.gradient(c, axis=0), N_)
    up_ /= np.linalg.norm(up_, axis=1, keepdims=True)
    up_ *= np.sign(up_[:, 2:])
    rows = np.linspace(-1, 1, 9)
    hh = HS * np.clip(1 - np.abs(t) ** 2.4, 0, 1) ** .75
    P = c[:, None] + up_[:, None] * (np.where(rows > 0, up, dn) * rows)[None, :, None] * hh[:, None, None]
    p, n = march(T0, (P + N_ * .05).reshape(-1, 3), -N_)
    k = len(rows)
    side = np.maximum(np.repeat(np.abs(t), k), np.tile(np.abs(rows), len(c)))
    p += N_ * (lift * (1 - side ** 4) - .002)[:, None]
    g = Geo(p, [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(len(c) - 1) for j in range(k - 1)], sharp=180)
    if (g.normals() @ N_).mean() < 0:
        g.f = [x[::-1] for x in g.f]
    if key == 'lid':
        paintv(g, np.tile(rgb(WINE0), (len(g.v), 1)), 'skin')
    else:
        e = np.hypot(np.repeat(t, k) * .85, np.tile(rows, len(c)))
        g.col[:, :3] = stops([(0, '#ffffff'), (.45, '#fff0b8'), (.8, '#ffb648'), (1, '#ff7a28')], e)
        g.mat = EYE
    m.add(g if q > 0 else g.mirrored(), 'head')


for q in (1, -1):
    almond(q, 1.38, .0170, .0190, .0060, 'lid')
    almond(q, 1.02, .0058, .0088, .0105, 'eye')

for q, sd in SIDES:                                                           # ears: round cups, laid back a little
    t = 1 - (1 - np.linspace(0, 1, 13)) ** 1.8
    o, d, f = hp(.088, -.052, .070), unit([.42, .30, 1]), unit([.55, -1, .20])
    f = unit(f - d * (f @ d))
    P = o + np.outer(t * .128 * HS, d) - np.outer(.020 * HS * sin(t * pi), f)
    w = HS * .052 * np.sqrt(np.maximum(1 - (np.maximum(t - .40, 0) / .603) ** 2.0, 0)) * (.86 + .14 * smoothstep(t, 0, .4))
    g = sweep(P, f, np.maximum(w, .006), .0075 * HS * np.minimum(1, .45 + 3 * (1 - t)), cup=.95, sides=26)
    g.sharp = 180
    skin_colour(g)
    g.tint(WINE1, g.top * smoothstep(np.abs(g.u), .97, .80) * .95)
    m.add(g if sd > 0 else g.mirrored(), 'ear' + q)

# ---------------------------------------------------------------- the glaze: two layers poured over the back, a third over the skull

def poured(base, runs, y0, y1):
    """A region of the back in the coordinates (y, way down from the ridge): everything above the wavy line `base`, and runs that hang from it.
    runs: {side: [(y, way down, radius)...]}. Negative inside."""
    by = np.array(base, float)

    def D(p):
        y = p[:, 1]
        s = np.abs(p[:, 0]) * .9 + np.interp(y, [-.6, -.3, .1, .45, .7, 1.0, 1.3], [1.07, 1.05, 1.03, 1.07, 1.02, .87, .72]) - p[:, 2]
        d = (s - np.interp(y, by[:, 0], by[:, 1])) * .85
        for sd in (1, -1):
            for yy, e, r in runs[sd]:
                t = np.clip((s - .05) / (e - .05), 0, 1)
                w = r * (.80 + .20 * np.cos(t * 5)) * (1 + .42 * smoothstep(t, .70, 1))          # thin in the middle, a full drop at the end
                q = np.hypot(y - yy - .018 * sin(t * 4 + yy * 9), s - (.05 + t * (e - .05))) - w
                q = np.where(p[:, 0] * sd > -.004, q, 9) + 1.6 * np.maximum(.135 - np.abs(p[:, 0]), 0) * smoothstep(s, .24, .32)     # never round the belly
                d = smin(d, q, .050)
        d = -smin(-d, y - y0, .05)
        return -smin(-d, y1 - y, .05)
    return D


def glaze(D, h, bead, lo, hi, size, cols, keep=T0, k=.016):
    """The body, h thicker, inside the region D, with a full round rim."""
    def G(p):
        d = D(p)
        t = keep(p) - h - bead * np.exp(-((d + .019) / .013) ** 2)
        return -smin(-t, -d, k)
    g = nets(G, lo, hi, size)
    g = keep_faces(g, keep(g.v) > .0005)
    n = g.normals()
    rim = np.exp(-((D(g.v) + .006) / .012) ** 2)
    g.col[:, :3] = stops([(0, cols[0]), (.45, cols[1]), (.8, cols[2]), (1, cols[3])], np.clip(.10 + .72 * smoothstep(n[:, 2], -.5, 1) + .30 * rim * (n[:, 2] > -.2), 0, 1))
    return paintv(g, g.col[:, :3], 'gem')


D1 = poured([(-.7, .20), (-.45, .22), (-.30, .16), (-.14, .100), (0, .092), (.14, .105), (.28, .17), (.50, .21), (.66, .16), (.80, .10), (1.0, .06)],
            {1: [(-.445, .55, .033), (-.345, .40, .026), (-.262, .60, .024), (.255, .33, .022), (.345, .50, .031), (.440, .38, .024), (.535, .52, .030), (.625, .33, .022)],
             -1: [(-.470, .37, .024), (-.385, .60, .034), (-.285, .43, .026), (.265, .42, .026), (.365, .34, .022), (.455, .56, .032), (.560, .40, .026), (.640, .42, .021)]}, -.52, .98)
g1 = glaze(D1, .013, .007, (-.33, -.72, .40), (.33, 1.06, 1.20), .0192, (WINE0, WINE1, WINE2, WINE3))
body_ = keep_faces(body, D1(body.v) > -.042)                                    # what the glaze hides is left out
ids = {tuple(np.round(p, 6)): i for i, p in enumerate(body.v)}
ix = [ids[tuple(np.round(p, 6))] for p in body_.v]
body_.w = ('map', {n: w[ix] for n, w in body.w[1].items()}, 0)
m.add(body_)
D2 = poured([(-.7, .075), (-.45, .085), (-.25, .070), (-.05, .058), (.15, .062), (.35, .085), (.55, .080), (.72, .05), (.85, .02)],
            {1: [(-.500, .21, .026), (-.380, .34, .030), (-.250, .17, .023), (.05, .125, .020), (.220, .17, .022), (.345, .30, .028), (.470, .20, .024), (.590, .25, .024)],
             -1: [(-.530, .29, .028), (-.420, .20, .024), (-.300, .29, .027), (-.05, .125, .020), (.170, .15, .021), (.300, .21, .024), (.410, .33, .028), (.560, .27, .025)]}, -.50, .84)
g2 = glaze(D2, .027, .006, (-.33, -.70, .66), (.33, .92, 1.22), .0172, (WINE3, ROSE0, ROSE1, ROSE2), k=.014)
like_skin(keep_faces(g1, D2(g1.v) > -.040))
like_skin(g2)
HM = Field()                                                                  # the mask: over the crown, down the nose, round behind the eyes
HM.add(hl([(0, -.10, .09), (0, -.03, .115), (0, .05, .108), (0, .125, .076), (0, .178, .052)], [.082, .076, .056, .027, .022]), 0)
HM.add(hl([(.020, .06, .110), (.060, .095, .104), (.105, .045, .104), (.130, .000, .080)], [.036, .034, .030, .026]), .03)          # over the brows
HM.add(he((.050, .035, .105), (.060, .060, .040)), .03)
HM.add(hl([(.06, -.03, .10), (.120, -.025, .050), (.142, -.012, .000), (.136, -.004, -.045)], [.040, .032, .020, .025]), .035)
gm = glaze(HM, .0085, .0035, (-.20, -1.36, 1.0), (.20, -.82, 1.30), .0098, (WINE0, WINE1, WINE2, WINE3), k=.010)
head_part(gm)

# ---------------------------------------------------------------- sugar crystals along the spine

def sugar(L, r, pink=.5):
    """A six-sided crystal with soft edges and a slanted tip."""
    a = np.linspace(0, 2 * pi, 6, endpoint=False)
    o = []
    for i in range(6):
        p, q0, q1 = [A(cos(x), sin(x)) for x in (a[i], a[i - 1], a[(i + 1) % 6])]
        o += [p * .86 + q0 * .14, p * .86 + q1 * .14]
    g = tube([(0, 0, 0), (0, 0, L * .30), (0, 0, L * .66), (0, 0, L * .70), (r * .10, 0, L * .93), (r * .16, 0, L)], [r * .80, r, r * .94, r * .90, r * .34, r * .10], section=o, res=1, cap='flat', up=(0, 1, 0), sharp=25)
    c = stops([(0, '#d8406f'), (.35, '#ff9dbd'), (.75, '#ffe6ee'), (1, '#ffffff')], g.v[:, 2] / L)
    return paintv(g, c, 'gem')


for i, y in enumerate(np.linspace(-.47, .70, 13)):
    u = i / 12
    big = 1.18 * (.45 + .75 * sin(pi * min(u * 1.25 + .12, 1)) ** .9) * (1 - .45 * u)
    p, n = march(T0, A(0, y, 1.35), A(0, 0, -1))
    p, n = p[0], n[0]
    for x, k, lean, side in ((0, 1.0, 34, 0), (.030, .62, 44, 34), (-.032, .55, 40, -36)) if i % 2 == 0 else ((.010, .80, 30, 8), (-.030, .52, 46, -38)):
        L = .185 * big * k
        d = A(math.sin(rad_ := math.radians(side)), math.sin(math.radians(lean)), math.cos(math.radians(lean)) * math.cos(rad_))
        g = sugar(L + .03, .026 * (.55 + .5 * big) * (.7 + .3 * k)).aim(p + A(x * (.6 + .5 * big), .018 * (k < 1), .008), d, (1, 0, 0))
        like_skin(g, p)

# ---------------------------------------------------------------- the ruff: piped cream, every lock with its strands

def ruff_ring(y, z, n, L, W, th, back, drop, seed, off=0.0, lift=.0):
    rnd = np.random.default_rng(seed)
    for i in range(n):
        a = 2 * pi * (i + off) / n + rnd.uniform(-.05, .05)                    # 0 = top
        d = A(math.sin(a), .10, math.cos(a))
        p, _ = march(T0, A(0, y, z) + unit(d) * .45, -d)
        p = p[0] - unit(d) * (.020 - .022 * (.5 - .5 * math.cos(a)) ** 2)
        top = .5 + .5 * math.cos(a)
        l = L * (.80 + .20 * top + .22 * math.sin(a) ** 2) * rnd.uniform(.92, 1.08)
        t = np.linspace(0, 1, 11)
        out = unit(d)
        P = p + np.outer(t * l * back, (0, 1, 0)) + np.outer((lift + .33 * l + .035 * (1 - top) ** 2) * sin(t * pi * .55), out) - np.outer(drop * l * t ** 2 * (1 - .8 * top), (0, 0, 1))
        P += np.outer(.10 * l * smoothstep(t, .72, 1), out)                      # the tip lifts like piped cream
        P += np.outer(.05 * l * sin(t * pi * 1.4), np.cross(out, (0, 1, 0))) * (1 if i % 2 else -1)
        N_ = out + A(0, -.35, .15)
        g = lock(P, N_, W * rnd.uniform(.92, 1.1), th, CREAM, strands=4, seed=seed * 97 + i, sheen=.40, taper=.35, root=.42, cup=-.22)
        q = p[None]
        w = smoothstep(g.t, .15, .95) * .50
        k2 = smoothstep(-y, .72, .86)
        g.w = ('map', {'neck1': (1 - w) * (1 - k2) + w * k2, 'neck2': (1 - w) * k2, 'chest': w * (1 - k2) + 1e-6}, 0)
        m.add(g)


ruff_ring(-.700, 1.03, 18, .330, .112, .036, .90, .42, 3, .5, .060)
ruff_ring(-.785, 1.055, 17, .290, .102, .034, .84, .36, 5, .0, .068)
ruff_ring(-.860, 1.08, 16, .235, .094, .032, .74, .30, 8, .5, .066)
ruff_ring(-.925, 1.10, 14, .165, .080, .028, .66, .22, 9, .0, .056)

# ---------------------------------------------------------------- claws of sugar glass

for nm, rows in TOES.items():
    for c, d, kk in rows:
        t = np.linspace(0, 1, 6)
        P = c + np.outer(.028 * kk + .054 * kk * t, d) + np.outer(.016 * kk + .008 * sin(t * pi) - .046 * kk * t ** 1.9, (0, 0, 1))
        g = tube(P, np.stack([.0095 * kk * (1 - t ** 2.2 * .84), .0135 * kk * (1 - t ** 2.0 * .86)], 1), sides=10, res=1, sharp=180)
        paintv(g, stops([(0, '#ffb24a'), (.4, '#ffe0a8'), (1, '#fff8ea')], np.clip(((g.v - P[0]) @ d) / (.054 * kk), 0, 1)), 'gem')
        m.add(g, nm + '.L', mirror=True)

# ---------------------------------------------------------------- effects

WHITE, ROSE, PINK, CHERRY, DEEP, HOT = '#fff6fa', '#ffb3cd', '#f4608f', '#b3174f', '#6e0d38', '#ff7a35'
FO = (0, 0, .5)  # hidden effects wait here, inside the body
FXB, UPRIGHT = {}, set()  # the bones of upright effects run along +Z


def fxb(name, up=False):
    B(name, FO, tuple(np.add(FO, (0, 0, .3) if up else (0, -.3, 0))))   # no parent: the root is squashed when it melts
    FXB[name] = []
    if up:
        UPRIGHT.add(name)
    return FXB[name]


def lat(prof, seg=24, smooth=1):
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
    return Geo(v, f, sharp=55)


def merged(gs):
    n = np.cumsum([0] + [len(g.v) for g in gs])
    r = Geo(np.vstack([g.v for g in gs]), [tuple(i + k for i in q) for g, k in zip(gs, n) for q in g.f],
            np.vstack([g.col for g in gs]), gs[0].mat, gs[0].sharp)
    r.p0, r.surf = np.vstack([g._p0() for g in gs]), gs[0].surf
    return r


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
    return tube(pts, [r * 1.15, r * .72, r * .50, r * .85, r * .35], sides=7, res=2)


for i in range(2):
    e = fxb(f'fx_pool{i + 1}', True)
    g = pool(.98, 1.3 + 2 * i).grad(DEEP, '#d63a70', 'z', lo=0, hi=.055, a0=1, a1=1)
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
        e.append(solid(ball(.044 + .018 * (j % 3), 11, 7).move(.8 * q * math.cos(a), .8 * q * math.sin(a), .8 * z), CHERRY, ROSE))
e = fxb('fx_wave')  # the running wave: a curling lip of syrup, highest in the middle
xs = np.linspace(-1, 1, 31)
prof = np.array([(1.30, .0), (.92, .14), (.55, .34), (.25, .62), (.02, .86), (-.22, .98), (-.46, .96), (-.60, .82), (-.60, .68), (-.50, .60), (-.42, .66), (-.34, .74), (-.22, .72), (-.12, .54), (-.10, .28), (-.16, .0)])
prof = spline(prof, 2)
hh = np.cos(xs * np.pi / 2) ** .62
V_ = np.array([[(x * 1.05, y * (.35 + .65 * k) * .85 + .42 * x * x, z * k * .82) for y, z in prof] for x, k in zip(xs, hh)])
b = len(prof)
g = Geo(V_.reshape(-1, 3), [(i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j) for i in range(30) for j in range(b - 1)], sharp=180)
if g.normals()[15 * b + 7][2] < 0:
    g.f = [q[::-1] for q in g.f]
t = np.tile(np.linspace(0, 1, b), 31)
lip = np.exp(-((t - .47) / .09) ** 2)
g.col[:, :3] = np.where((t < .47)[:, None], mix(DEEP, PINK, smoothstep(t, .0, .42)), mix(PINK, DEEP, smoothstep(t, .50, .78)))
g.col[:, :3] = g.col[:, :3] * (1 - lip[:, None]) + rgb(WHITE) * lip[:, None]
for c_ in (-.55, .05, .62):  # long light lines along its back
    ln = np.exp(-((g.v[:, 0] - c_ * 1.05) / .045) ** 2) * smoothstep(t, .06, .16) * smoothstep(-t, -.40, -.32)
    g.tint(ROSE, ln * .8)
e.append(g)
for i in range(7):
    x = -.78 + .26 * i
    e.append(solid(ball(.055 + .02 * (i % 2), 9, 6).move(x, -.56 + .4 * x * x, .92 * math.cos(x * 1.4) + .05), CHERRY, ROSE))
e = fxb('fx_trail', True)  # what the wave leaves on the floor
n_ = 26
yy = np.linspace(0, 1, n_)
wd = .62 * np.sin(np.pi * np.clip(yy * .96 + .04, 0, 1)) ** .45 * (1 + .10 * np.sin(yy * 21))
rows = [(-1, .0, CHERRY), (-.97, .02, CHERRY), (-.86, .034, ROSE), (-.70, .03, PINK), (0, .028, '#d63a70'), (.70, .03, PINK), (.86, .034, ROSE), (.97, .02, CHERRY), (1, .0, CHERRY)]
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
        g = tube([p, p + (0, 0, -sg * L * .5), p + (0, .02, -sg * L)], [(.085, .05), (.062, .036), (.014, .010)], sides=8, res=2)
        e.append(g.grad(WHITE, PINK, 'z', a0=1, a1=1) if sg > 0 else g.grad(PINK, WHITE, 'z', a0=1, a1=1))
for name, sd in (('fx_clawL', 1), ('fx_clawR', -1)):  # four long cuts of light on each side
    e = fxb(name)
    for i in range(4):
        x = sd * (.16 + .17 * i)
        P = np.array([(x + sd * .20, .05, .62 - .05 * i), (x + sd * .13, -.10, .30), (x, -.14, 0), (x - sd * .17, -.08, -.32), (x - sd * .38, .06, -.60 + .06 * i)])
        g = tube(P, [(.004, .004), (.030, .012), (.042, .014), (.030, .012), (.004, .004)], sides=6, res=3)
        e.append(g.grad('#ffb24a', WHITE, 'z', lo=-.6, hi=.3, a0=1, a1=1))
e = fxb('fx_hit')
e += star(18, 6, .10, .85, .16, WHITE, PINK) + [ball(.22, 18, 11).paint(WHITE, 1)]
e = fxb('fx_ring')
e.append(spun([(0, .84, PINK, 0), (0, .89, PINK, .95), (0, .95, WHITE, 1), (0, 1.0, PINK, .95), (0, 1.03, PINK, 0)], 48))
e = fxb('fx_coal')  # the caramel flares: heat round the ribs, sparks that fly off
for q in (1, -1):
    for R, al, c0, c1 in ((1.0, .55, '#ffb24a', HOT), (.55, .60, '#fff0b8', '#ffb24a')):
        rr, a_ = np.linspace(0, 1, 7), np.linspace(0, 2 * pi, 16, endpoint=False)
        v = [(q * (.225 + .02 * R - .05 * r * r), .34 * R * r * cos(x), .20 * R * r * sin(x) * (1 + .25 * sin(x))) for r in rr for x in a_]
        c = [(*mix(c0, c1, float(r)), al * float(1 - smoothstep(r, .05, 1))) for r in rr for _ in a_]
        e.append(Geo(v, [(i * 16 + j, i * 16 + (j + 1) % 16, (i + 1) * 16 + (j + 1) % 16, (i + 1) * 16 + j) for i in range(6) for j in range(16)], c, 'fx', 180))
    for i in range(7):
        d = A(q * (.27 + .06 * (i % 3)), -.30 + .10 * i, .05 + .24 * ((i * .618) % 1))
        e.append(ball(.010 + .005 * (i % 2), 6, 4).move(*d).paint('#ffd27a', 1))
for i in range(3):  # one falling drop, and the ring it makes
    e = fxb(f'fx_drop{i + 1}', True)
    e.append(solid(lat([(0, 0), (.028, .008), (.040, .034), (.030, .066), (.012, .105), (0, .135)], 14, 2), CHERRY, ROSE))
    e = fxb(f'fx_dring{i + 1}', True)
    e.append(spun([(0, .60, PINK, 0), (0, .74, PINK, .95), (0, .88, WHITE, 1), (0, 1.0, CHERRY, .9), (0, 1.03, CHERRY, 0)], 32).rot(90, 0, 0).move(0, 0, .02))
# the shell of sugar glass: a clear smooth dome, and syrup that runs down over it
DC, DR = A(0, .02, 0), A(1.02, 1.62, 1.55)


def dome_pt(el, az, k=1.0):
    return DC + np.stack([DR[0] * cos(el) * cos(az), DR[1] * cos(el) * sin(az), DR[2] * sin(el) + 0 * az], -1) * k


def dome_grid(el0, el1, na, ne, k, col):
    """Rows from el0(az) up to el1; col(az, t) -> rgb, alpha."""
    az, t = np.meshgrid(np.linspace(0, 2 * pi, na, endpoint=False), np.linspace(0, 1, ne))
    el = el0(az) + (el1 - el0(az)) * t
    v = dome_pt(el, az, k(t)[..., None] if callable(k) else k).reshape(-1, 3)
    c, a = col(az, t, el)
    g = Geo(v, [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(ne - 1) for j in range(na)], mat='fx')
    g.col = np.column_stack([c.reshape(-1, 3), a.ravel()])
    return g


def glass(az, t, el):
    bands = .5 + .5 * sin(az * 7 + 2.5 * sin(el * 3))
    c = mix('#ff5f9e', '#ffd0e0', .25 + .55 * smoothstep(el, 0, 1.2))
    lite = np.maximum(np.exp(-((az - 4.05 - .25 * el) / .13) ** 2), .7 * np.exp(-((az - 4.55 - .25 * el) / .05) ** 2)) * smoothstep(el, .25, .5) * smoothstep(el, 1.25, .95)
    lite = np.maximum(lite, .8 * np.exp(-((az - .85 - .2 * el) / .10) ** 2) * smoothstep(el, .2, .45) * smoothstep(el, 1.2, .9))
    c = c * (1 - lite[..., None]) + rgb(WHITE) * lite[..., None]
    a = .26 + .10 * bands + .34 * np.exp(-(el / .10) ** 2) + .5 * lite
    return c, np.clip(a, 0, .9)


def runs(az):
    edge = 1.02 + .06 * sin(az * 3 + .6) + .04 * sin(az * 5 + 2)
    for a, deep, w in ((.25, .62, .13), (.85, .28, .16), (1.35, .80, .11), (1.80, .40, .14), (2.45, .66, .15), (2.95, .22, .12), (3.45, .50, .12), (3.95, .86, .14), (4.55, .34, .16), (5.05, .70, .11), (5.50, .30, .13), (5.95, .46, .11)):
        d = np.abs((az - a + pi) % (2 * pi) - pi) / w
        edge = edge - deep * np.exp(-d ** 3.2)
    return edge


def syrup(az, t, el):
    c = stops([(0, WINE1), (.10, WINE3), (.22, ROSE1), (.45, ROSE0), (1, WINE3)], t.ravel()).reshape(*t.shape, 3)
    s = np.exp(-((az - 4.2) / .35) ** 2) * smoothstep(t, .2, .5) * smoothstep(t, 1, .7) * .75
    return c * (1 - s[..., None]) + rgb(WHITE) * s[..., None], np.full(t.shape, .94)


e = fxb('fx_dome', True)
e.append(dome_grid(lambda a: 0 * a, pi / 2 - .004, 56, 13, 1.0, glass))
e.append(tube(np.vstack([dome_pt(np.full(49, .02), np.linspace(0, 2 * pi, 49))]), .030, sides=6, res=1, cap='none').grad(CHERRY, ROSE, 'z', a0=1, a1=1))
e = fxb('fx_cap', True)
e.append(dome_grid(runs, pi / 2 - .004, 117, 9, lambda t: 1.004 + .030 * np.minimum(1, t * 6) ** .5, syrup))
for name, gs in FXB.items():
    for g in gs:
        g.mat, g.surf, g.sharp = 'fx', None, 180
    m.add(merged(gs).move(*FO), name)

# ---------------------------------------------------------------- motion

KEYS = [n + q for n in 'ah' for q, _ in SIDES]          # a: fore, h: hind
END = {'a': 'arm', 'h': 'leg'}
HOLD = {'a': ('paw', WR), 'h': ('foot', HK)}
sgn = lambda k: 1 if k.endswith('.L') else -1


def ready():
    """Every channel of the body, in the ready stance: a stalking cat, head below the shoulders, blades high."""
    foot = {k: [HOLD[k[0]][1][0] * sgn(k), HOLD[k[0]][1][1], 0, 0] for k in KEYS}
    foot['a.L'][1] -= .27
    foot['a.R'][1] += .10
    foot['h.L'][1] += .13
    foot['h.R'][1] -= .15
    foot['a.L'][0] -= .03
    foot['a.R'][0] += .03
    return dict(root=(1, 1), at=[0, 0, 0], turn=0.0, body=[0, 0, -.075, 3, 0, 0], hips=[-1, 0, 0], chest=[4, 0, 0], neck=[17, 0, 0], head=[-21, 0, 0], jaw=9.0, ear=[-4, 0],
                tail=[[-3, 0], [-4, 0], [-4, 0], [0, 0], [4, 0], [6, 0]], blade=[0, 0], foot=foot, fx=[])


def apply(P, s):
    """root = (height, width) of the melting body; at = where it stands."""
    P.fk('root', 0, 0, s['turn'], loc=s['at'])
    P.scale['root'] = (s['root'][1], s['root'][0], s['root'][1])
    RT = P.d('root')
    P.fk('body', *s['body'][3:], loc=s['body'][:3])
    P.fk('hips', *s['hips'])
    P.fk('chest', *s['chest'])
    P.fk('neck1', *[q * .55 for q in s['neck']])
    P.fk('neck2', *[q * .45 for q in s['neck']])
    P.fk('head', *s['head'])
    P.fk('jaw', s['jaw'])
    for (q, sd), lift in zip(SIDES, s['blade']):
        P.fk('ear' + q, s['ear'][0], s['ear'][1] * sd, 0)
        reach = s['foot']['a' + q][1] - WR[1]                                  # the blade turns with the leg and stands up over the one that carries
        P.fk('blade' + q, float(np.clip(reach * 34, -16, 16)), 0, 0, loc=(0, float(np.clip(reach * .12, -.04, .04)), .012 + lift + float(np.clip(reach * .07, -.02, .03))))
    for b, a in zip(TB, s['tail']):
        P.fk(b, a[0], 0, a[1])
    for k in KEYS:
        e, h0 = HOLD[k[0]]
        x, y, z, tilt = s['foot'][k]
        R = RT.to_3x3() @ rot3(tilt)
        T = RT @ V(x, y, z + (.05 if tilt else 0) * abs(tilt) / 40 + h0[2])
        b1, b2 = END[k[0]] + '1' + k[1:], END[k[0]] + '2' + k[1:]
        T = P.limb2(b1, b2, m.bones[e + k[1:]][0], T, RT.to_3x3() @ (V(.12 * sgn(k), 1, -1) if k[0] == 'a' else V(.16 * sgn(k), -1, -.6)))   # elbow back, knee forward, both down when the leg is stretched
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


def curves(f, **ch):
    """Several channels at once: name={frame: value}."""
    return {k: pchip(f, v) for k, v in ch.items()}


def lash(s, f, L, amp=8, cyc=1.0, lift=0.0, curl=0.0, env=1.0):
    """The tail swings from its root outwards, each bone a little later; at the ends of a clip it hangs as idle starts."""
    s['tail'] = [list(t) for t in s['tail']]
    for i in range(6):
        k = .5 + .22 * i
        w, w0 = math.sin(2 * pi * (cyc * f / L - .10 * i)), math.sin(-2 * pi * .10 * i)
        s['tail'][i][1] += amp * k * w * env + 8 * k * w0 * (1 - env) + curl
        s['tail'][i][0] += lift * (1.3 - .28 * i) + 1.8 * (math.sin(2 * pi * (cyc * f / L - .13 * i - .2)) - math.sin(2 * pi * (-.13 * i - .2))) * env


def pool_at(s, n, p, f, keys):
    z = pchip(f, keys)
    if z > .045:
        s['fx'].append((f'fx_pool{n}', (p[0], p[1], .004 * n), rot3(0, 0, 12 * n + 1.2 * f), (z, z * 1.25, min(1, z * 1.5))))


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
        hgt = size * max(math.sin(pi * min(1, t * .92 + .10)) ** .8 * 1.05, .03)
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


def coal(s, f, keys):
    z = pchip(f, keys)
    if z > .03:
        z *= 1.07 if f % 2 else .95
        s['fx'].append(lambda P: ('fx_coal', P.pt('body', (0, .0, .85)), P.d('body').to_3x3(), (z, z, z)))


def idle(s, f, L):
    """It breathes, puts its weight from one shoulder on the other, lifts a paw and sets it down, and never lets go of you with its eyes."""
    w = lambda n=1, p=0.0: math.sin(2 * pi * (n * f / L + p)) - math.sin(2 * pi * p)
    add(s, 'body', .026 * w(1, .1), .014 * w(1), .013 * w(2, .1), .7 * w(2, .2), 1.8 * w(1, .1), 1.6 * w(1))
    add(s, 'chest', 1.0 * w(2, .3), 0, 2.0 * w(1, .2))
    add(s, 'hips', 0, 0, -2.2 * w(1, .1))
    s['blade'] = [.016 * w(1, .1), -.016 * w(1, .1)]                          # the free shoulder sinks, the other one stands up
    look = lambda g: pchip(g, {0: 0, 8: 0, 20: 14, 36: 14, 50: -20, 66: -20, 80: 0, 90: 0})
    add(s, 'neck', pchip(f, {0: 0, 20: 4, 36: 4, 50: -5, 66: -5, 80: 0, 90: 0}), 0, .5 * look(max(f - 2, 0)))
    add(s, 'head', pchip(f, {0: 0, 20: -3, 36: -3, 50: 5, 66: 5, 80: 0, 90: 0}), .3 * look(f), .6 * look(f))
    s['jaw'] += 5 * w(1, .75) + 10 * spike(f, 48, 56, 68)
    s['ear'] = [-4 - 18 * (spike(f, 26, 28, 32) + spike(f, 56, 58, 62)), 0]
    up = spike(f, 40, 48, 58)
    s['foot']['a.R'][2] += .085 * up
    s['foot']['a.R'][1] -= .05 * up
    s['foot']['a.R'][3] += 26 * spike(f, 40, 46, 55)
    lash(s, f, L, 8)
    drip(s, 1, (.265, -.31), f, 4, .55)
    drip(s, 2, (-.265, -.30), f, 34, .52)
    drip(s, 3, (.215, .44), f, 56, .62)


HIT = 36
TGT = -1.95   # how far the leap carries the beast


def attack(s, f, L):
    """It sinks into its shoulders, leaps on a wave of syrup, strikes with both paws and bites, then springs home."""
    c = curves(f, y={0: 0, 9: .20, 12: .18, 31: TGT, 46: TGT, 49: TGT - .05, 60: .02, 66: 0, L: 0},
               z={0: 0, 9: -.17, 12: -.15, 16: .12, 23: .50, 29: .24, 33: .16, HIT: .02, 41: -.04, 46: -.02, 49: -.15, 54: .30, 59: .04, 62: -.13, 67: .01, L: 0},
               pitch={0: 0, 9: 4, 12: 0, 16: -27, 22: -14, 27: -8, 32: -30, HIT: 9, 41: 7, 48: 8, 52: 10, 57: -8, 62: 3, L: 0},
               hips={0: 0, 9: 13, 13: 10, 17: -7, 23: -9, 29: -20, 33: -16, HIT: -4, 46: 2, 49: 8, 54: -8, 61: 9, L: 0},
               chest={0: 0, 9: 6, 13: 2, 17: -9, 24: -7, 32: -14, HIT: 11, 41: 7, 49: 7, 55: -6, 62: 6, L: 0},
               neck={0: 0, 9: 12, 14: 2, 18: -12, 26: -9, 32: -26, HIT: 13, 41: 8, 49: 8, 56: -6, 62: 5, L: 0},
               head={0: 0, 9: -15, 16: 13, 26: 12, 32: 8, HIT: 14, 41: 6, 49: -8, 56: 4, 62: -5, L: 0},
               jaw={0: 0, 9: 5, 18: 18, 26: 26, 32: 46, 35: 46, 37: 6, 42: 9, 48: 16, 56: 6, L: 0})
    s['at'] = [0, c['y'], 0]
    shake = math.sin((f - 37) * 1.15) * spike(f, 36, 39, 48)                      # it worries what it has caught
    add(s, 'body', 0, 0, c['z'], c['pitch'], 2 * shake, 2 * shake)
    add(s, 'hips', c['hips'], 0, 0)
    add(s, 'chest', c['chest'], 0, 4 * shake)
    add(s, 'neck', c['neck'], 0, 10 * shake)
    add(s, 'head', c['head'], 12 * shake, 6 * shake)
    s['jaw'] += c['jaw']
    s['ear'] = [-4 - 40 * pchip(f, {0: 0, 8: .8, 30: 1, 46: .8, 60: .3, L: 0}), 0]
    s['blade'] = [.03 * spike(f, 2, 9, 14)] * 2
    lash(s, f, L, 8 * (1 - .8 * spike(f, 2, 10, 20)), 1.0, pchip(f, {0: 0, 9: 3, 17: -3, 25: 10, 33: 16, HIT: -6, 46: 2, 54: -12, 62: 6, L: 0}), env=pchip(f, {0: 1, L: 1}))
    ground = pchip(f, {0: 0, 12: 0, 16: 1, 58: 1, 63: 0, L: 0})
    for q in KEYS:
        ft, sd, late = s['foot'][q], sgn(q), 1.0 if q[-1] == 'L' else 0.0
        if q[0] == 'a':
            g = f - 1.2 * late
            r = curves(g, y={0: 0, 11: 0, 17: -.30, 24: -.42, 31: -.44, HIT: -.60, 46: -.52, 50: -.42, 55: -.12, 60: -.05, 64: 0, L: 0},
                       z={0: 0, 11: 0, 16: .55, 23: .92, 28: .84, 32: .86, 34: .44, HIT: .06, 38: 0, 48: 0, 53: .42, 58: .12, 61: 0, L: 0},
                       t={0: 0, 11: 0, 16: 24, 23: -10, 32: -58, HIT: -4, 38: 0, 48: 0, 53: 26, 60: 0, L: 0})
            lead = ft[1] - WR[1]
            ft[1] += r['y'] - lead * ground * .75
            ft[0] += sd * (-.045 + .10 * spike(f, 27, 32, HIT)) * ground
        else:
            g = f - 1.0 * late
            r = curves(g, y={0: 0, 12: -.02, 15: .16, 19: .40, 23: .46, 28: .02, 32: -.08, 46: -.08, 49: -.04, 53: -.30, 58: -.10, 62: 0, L: 0},
                       z={0: 0, 13: 0, 17: .16, 22: .56, 28: .34, 32: 0, 49: 0, 53: .28, 57: .16, 61: 0, L: 0},
                       t={0: 0, 12: 0, 16: 52, 22: 66, 28: 18, 32: 0, 49: 0, 53: -14, 58: 8, 61: 0, L: 0})
            lead = ft[1] - HK[1]
            ft[1] += r['y'] - lead * ground * .5 - (.0 if f > 12 else c['y'] * smoothstep(f, 0, 9) * .0)
        if f < 14 or f > 62:                                                    # while the body gathers itself the paws stay where they are
            ft[1] -= c['y'] * (1 - ground)
        ft[2] += r['z']
        ft[3] += r['t']
    y = c['y']
    fx = s['fx'].append
    pool_at(s, 1, (0, .10), f, {0: 0, 5: 0, 13: 1.0, 22: .75, 31: .03, L: 0})
    pool_at(s, 2, (0, TGT - .35), f, {0: 0, 27: 0, 34: 1.05, 46: .95, 57: .03, L: 0})
    if 13 < f < 34:                                                             # the wave that carries it
        w = pchip(f, {13: .03, 18: .72, 25: .92, 29: .85, 34: .03})
        yw = y - pchip(f, {13: .55, 19: .75, 30: .95, 34: 1.05})
        fx(('fx_wave', (0, yw, 0), rot3(-3 * math.sin(f)), (min(1, w + .1), min(1, w + .1), w)))
        t1 = yw + .3
        t0 = .35 + (t1 - .35) * ramp(f, 24, 33)
        w2 = pchip(f, {13: .03, 18: .8, 27: .9, 33: .3})
        fx(('fx_trail', (0, (t0 + t1) / 2, .012), rot3(), (w2, max(t0 - t1, .05), 1)))
    H = V(0, -3.05, 1.05)
    crown(s, (0, .10, .02), f, 12, 12, .80)
    crown(s, (0, TGT - .85, .02), f, HIT - 1, 14, 1.10) if f >= HIT - 1 else None
    drops(s, 1, (0, y - .3, .35), f, 17, 15, .9)
    drops(s, 2, (0, -3.05, .85), f, HIT, 15, 1.0)
    if 27 < f < HIT + 9:                                                        # jaws of light shut round the target
        op = pchip(f, {27: .10, 32: .64, HIT - 1: .66, HIT + 1: -.10, HIT + 9: -.02})
        z = pchip(f, {27: .05, 32: 1.0, HIT: 1.12, HIT + 4: 1.0, HIT + 9: .04})
        fx(('fx_biteU', H + V(0, 0, op - .30 * z), rot3(12), (z, z, z)))
        fx(('fx_biteL', H - V(0, 0, op - .30 * z), rot3(-12), (z, z, z)))
    if HIT - 3 <= f < HIT + 8:                                                  # eight claws leave their marks
        z = pchip(f, {HIT - 3: .3, HIT - 1: .9, HIT + 1: 1.12, HIT + 4: 1.05, HIT + 8: .9})
        a = pchip(f, {HIT - 3: .10, HIT: 1, HIT + 4: .8, HIT + 8: .03})
        for n_, sd in (('fx_clawL', 1), ('fx_clawR', -1)):
            fx((n_, H + V(0, -.10, pchip(f, {HIT - 3: .55, HIT + 1: 0, HIT + 8: -.12})), rot3(0, 0, 0), (z * (.35 + .65 * a), z, z * max(a, .03))))
    if HIT <= f < HIT + 10:
        z = pchip(f, {HIT: .6, HIT + 1: 1.35, HIT + 4: 1.0, HIT + 10: .04})
        fx(('fx_hit', H, rot3(0, 17 * f, 0), (z, z, z)))
        t = (f - HIT) / 10
        q = (.3 + 1.15 * (1 - (1 - t) ** 2)) * (1 - .95 * float(smoothstep(t, .72, 1)))
        fx(('fx_ring', H + V(0, .12, 0), rot3(-25), (q, 1, q)))
    coal(s, f, {0: 0, 4: 0, 10: .8, 14: .9, 20: .04, L: 0})
    crown(s, (0, -.12, .02), f, 60, 9, .42)


BLOW = 33


def defend(s, f, L):
    """It presses itself to the ground and pulls the syrup up over its back; the shell sets hard, the caramel glares through it."""
    k = pchip(f, {0: 0, 3: -.10, 11: 1, 50: 1, 56: -.12, 61: 0, L: 0})
    kk = max(k, 0)
    hit = spike(f, BLOW - 1, BLOW + 1, BLOW + 11)
    j = jolt(f, BLOW, 4.5, 5)
    push = .10 * pchip(f, {0: 0, BLOW: 0, BLOW + 4: 1, 50: 1, 60: 0, L: 0})
    growl = math.sin(f * 1.9) * kk * smoothstep(f, 14, 20) * smoothstep(f, 52, 46)
    s['at'] = [0, push, 0]
    add(s, 'body', 0, .10 * kk, -.24 * k - .02 * hit, 3 * kk, .5 * growl, 0)
    add(s, 'hips', 7 * kk, 0, 0)
    add(s, 'chest', 5 * kk - 3 * hit, 0, 0)
    add(s, 'neck', 9 * kk - 6 * hit, 0, 1.2 * growl)
    add(s, 'head', -13 * kk + 7 * hit, 0, 0)
    s['jaw'] += 20 * hit + 13 * kk + 1.5 * growl
    s['ear'] = [-4 - 44 * kk, 8 * kk]
    s['blade'] = [.030 * kk] * 2
    lash(s, f, L, 8 * (1 - .7 * kk), 1.0, 3 * kk, 17 * kk)
    for q in KEYS:
        s['foot'][q][0] += .05 * sgn(q) * kk
        s['foot'][q][1] += (-.05 if q[0] == 'a' else -.04) * kk
    pool_at(s, 1, (0, push), f, {0: 0, 3: .05, 12: 1.22, 49: 1.20, 58: .03, L: 0})
    drops(s, 1, (0, 0, .5), f, 4, 13, .9)
    crown(s, (0, 0, .02), f, 5, 11, 1.35)
    fx = s['fx'].append
    if 7 < f < 56:
        up = pchip(f, {7: .04, 14: .86, 18: 1.05, 21: 1, 49: 1, 56: .03}) * (1 - .05 * hit)
        w = pchip(f, {7: .75, 14: 1.06, 18: .98, 21: 1, 49: 1, 56: 1.06}) * (1 + .04 * hit)
        fx(('fx_dome', (0, push, 0), rot3(1.5 * j), (w, w, up)))
        cw = pchip(f, {7: .03, 12: .45, 19: 1, 48: 1, 56: .9})                 # the syrup runs down over it
        fx(('fx_cap', (0, push, (1 - cw) * 1.0 * up), rot3(1.5 * j), (w * (.35 + .65 * cw), w * (.35 + .65 * cw), up * max(cw, .03))))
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
    """A pool draws together. Shoulders and spine break through first, one paw takes the edge, then it stands, shakes off the syrup and roars."""
    c = curves(f, z={0: -1.02, 6: -1.0, 14: -.46, 22: -.22, 27: .05, 32: -.02, 38: .03, 46: .02, 55: -.01, L: 0},
               k={0: 1, 20: 1, 31: 0, L: 0}, roar={0: 0, 34: 0, 40: 1, 48: 1, 57: 0, L: 0})
    k, roar = c['k'], c['roar']
    shake = math.sin((f - 22) * 1.25) * spike(f, 22, 28, 36)
    add(s, 'body', 0, .05 * roar - .02 * k, c['z'] - .05 * k, 4 * k - 8 * roar, 5 * shake, 2 * shake)
    add(s, 'hips', 6 * k - 3 * roar, 0, -3 * shake)
    add(s, 'chest', 4 * k - 6 * roar, 3 * shake, 4 * shake)
    add(s, 'neck', 15 * k - 18 * roar, 4 * shake, 10 * shake)
    add(s, 'head', -14 * k + 6 * roar, 12 * shake, 9 * math.sin((f - 22) * 1.25 - .7) * spike(f, 22, 28, 36))
    s['jaw'] += 34 * roar + 3 * math.sin(f * 2.2) * roar
    s['ear'] = [-4 - 26 * k - 30 * roar, 0]
    s['blade'] = [.03 * k] * 2
    lash(s, f, L, 8, 1.0, 6 * k - 12 * roar, env=1)
    for q, t0, t1 in (('a.L', 8, 18), ('a.R', 13, 23), ('h.L', 14, 25), ('h.R', 17, 28)):
        t = ramp(f, t0, t1)
        ft = s['foot'][q]
        ft[2] += -.95 * (1 - t) + .26 * math.sin(pi * t)
        ft[1] += .10 * (1 - t)
        ft[3] += -18 * math.sin(pi * t) if q[0] == 'a' else 22 * math.sin(pi * t)
    pool_at(s, 1, (0, 0), f, {0: 1.30, 6: 1.40, 14: 1.32, 28: 1.0, 40: .55, 52: .03, L: 0})
    crown(s, (0, -.02, .02), f, 9, 16, .95)
    drops(s, 1, (0, 0, .55), f, 14, 16, 1.0)
    drops(s, 2, (0, -.2, .85), f, 26, 15, .85)
    coal(s, f, {0: 0, 30: 0, 38: .95, 45: .75, 54: 0, L: 0})
    for i, (x, y, t0, z0) in enumerate(((.265, -.31, 33, .55), (-.265, -.30, 36, .52), (.215, .44, 35, .62))):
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
    m.finish(ao=.35 if '--draft' not in sys.argv else 0, ao_tint='#5a0c30', ao_dist=.22, soft=1, card=dict(clip='summon', frame=42, yaw=30, pitch=1, zoom=1.47, shift=(-.10, .035)))
