"""Gridrhino, Iron Linebacker: a colossal upright rhinoceros in football kit.

Order: helpers, skeleton, hide, head and helmet, jersey and pads, arms and gloves, trousers, socks and cleats, loose gear,
effects, animation. The look is a polished figure: smooth volumes, crisp borders between colours, few and large details.
Spine, neck, head and pads are posed in the clips; arms, legs and the ball follow targets (`track`) that `Player` solves,
so feet stay planted and roll over the toes, and the ball can be held, tossed and spiked.
Towel, whistle, tail, belly and ears are a small spring simulation.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from forge import *

V = lambda *a: Vector(a)
A = lambda *a: np.array(a, float)
PAL = {  # dark, middle, light, worn edge
    'orange': ('#b8480a', '#f47b20', '#ff9a42', '#ffc48c'),
    'navy': ('#0e1430', '#1d2850', '#44558c', '#8092c4'),
    'white': ('#8d86a3', '#e6deda', '#fffaf0', '#ffffff'),
    'ivory': ('#9c8a7c', '#e4d5b9', '#fff5dc', '#ffffff'),
    'hide': ('#41345c', '#7d709f', '#b6aacb', '#d9cfea'),
    'steel': ('#3b3f63', '#99a3c6', '#e3eaff', '#ffffff'),
    'black': ('#120d1c', '#2b2338', '#51445f', '#8d7f9c'),
    'horn': ('#4a3a44', '#b89a7c', '#fff0cf', '#ffffff'),
    'leather': ('#4a1c0c', '#96451c', '#c8702f', '#eeb076'),
    'sole': ('#241a2c', '#4a3b55', '#7a6788', '#b7a5c0'),
}
ROUND = [(-1, -.5), (-.94, .3), (-.62, .8), (0, 1), (.62, .8), (.94, .3), (1, -.5)]  # cross-sections for `strap`
R5 = [(-1, -.5), (-.82, .6), (0, 1), (.82, .6), (1, -.5)]
FLAT = [(-1, -.5), (-1, .55), (-.86, 1), (.86, 1), (1, .55), (1, -.5)]
SIDES = (1, -1)


# ---------------------------------------------------------------- helpers: animation

def pchip(f, fr, val):
    """Smooth through the keys without overshoot: holds hold, passing keys do not stop."""
    x, y = np.asarray(fr, float), np.asarray(val, float)
    if len(x) == 1 or f <= x[0]:
        return y[0]
    if f >= x[-1]:
        return y[-1]
    h, d = np.diff(x), np.diff(y, axis=0) / np.diff(x).reshape(-1, *[1] * (y.ndim - 1))
    s = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b, w1, w2 = d[i - 1], d[i], 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        same = a * b > 0
        s[i] = np.where(same, (w1 + w2) / np.where(same, w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b), 1), 0)
    i = min(int(np.searchsorted(x, f, 'right')) - 1, len(x) - 2)
    t = (f - x[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * s[i]
            + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * s[i + 1])


def frame(a, b):
    """Rotation whose first axis is a and second is b made square to a."""
    a, b = Vector(a).normalized(), Vector(b)
    b = b - a * b.dot(a)
    b = b.normalized() if b.length > 1e-5 else a.orthogonal().normalized()
    return Matrix((a, b, a.cross(b))).transposed()


def two_bone(P, E, a, b, pole):
    """-> elbow, end (pulled in if out of reach), how far it was out of reach"""
    d = E - P
    dist = d.length
    r = min(max(dist, abs(a - b) + 1e-3), (a + b) * .999)
    d.normalize()
    q = (pole - d * pole.dot(d)).normalized()
    x = (a * a + r * r - b * b) / (2 * r)
    return P + d * x + q * math.sqrt(max(a * a - x * x, 0)), P + d * r, max(0, dist - a - b)


class Player(Monster):
    """Monster with limbs, ball and loose gear solved from targets.

    tracks[clip] = {
      'foot.L': {frame: (x, y, z, pitch, yaw)}   place of the foot on the ground; pitch > 0 lifts the heel, < 0 the toes
      'hand.L': {frame: (space, wrist, fingers, palm, pole)}   space is a bone name, or 'root' for the world
      'ball':   {frame: (space, middle, long axis, up, {fly: height, spin: turns})}
    }"""
    tracks, hang = {}, []

    def _weights(s, g):
        if g.w[0] != 'fn':
            return super()._weights(g)
        w = np.array(g.w[2](g.v))
        return {n: w[i] / w.sum(0) for i, n in enumerate(g.w[1])}

    def _write(s, act, poses, locs=None):
        bag = act.layers[0].strips[0].channelbag(s.arm.animation_data.action_slot)
        for b, t in poses.items():
            path = f'pose.bones["{b}"].'
            for fc in [c for c in bag.fcurves if c.data_path in (path + 'rotation_quaternion', path + 'location')]:
                if fc.data_path.endswith('quaternion') or (locs and b in locs):
                    bag.fcurves.remove(fc)
            pb, prev = s.arm.pose.bones[b], None
            B = pb.bone.matrix_local.to_quaternion()
            for f, R in sorted(t.items()):
                q = B.inverted() @ R.to_quaternion() @ B
                if prev is not None and prev.dot(q) < 0:
                    q.negate()
                prev = pb.rotation_quaternion = q
                pb.keyframe_insert('rotation_quaternion', frame=f, group=b)
                if locs and b in locs:
                    pb.location = B.inverted() @ locs[b][f]
                    pb.keyframe_insert('location', frame=f, group=b)

    def _delta(s, bone):
        if bone == 'root':
            return Matrix.Identity(4)
        pb = s.arm.pose.bones[bone]
        return pb.matrix @ pb.bone.matrix_local.inverted()

    def _solve(s, act, L, names, follow, at, keys):
        if names[0] == 'body':
            s._limbs(act, L)
            bpy.context.scene.frame_set(0)
            s._loose(act, L)

    def _limbs(s, act, L):
        trk = s.tracks[act.name]
        poses, over = {}, {}
        limbs = [(('leg1' + q, 'leg2' + q, 'foot' + q, 'toe' + q), 1 if q == '.L' else -1) for q in ('.L', '.R')]
        limbs += [(('arm1' + q, 'arm2' + q, 'hand' + q), 1 if q == '.L' else -1) for q in ('.L', '.R')]
        for n, _ in limbs:
            for b in n:
                poses[b] = {}
        world = {}
        for f in range(L + 1):
            bpy.context.scene.frame_set(f)
            for n, side in limbs:
                P0, K0, E0 = [V(*s.bones[b][0]) for b in n[:3]]
                D = s._delta(s.bones[n[0]][2])
                P, Rb = D @ P0, D.to_3x3()
                a, b = (K0 - P0).length, (E0 - K0).length
                u0, v0 = K0 - P0, E0 - K0
                t = trk[n[2]]
                fr = sorted(t)
                if len(n) == 4:
                    x, y, z, pitch, yaw = pchip(f, fr, [t[q] for q in fr])
                    piv = V(0, -.27, 0) if pitch > 0 else V(0, .15, 0)
                    Rz, Rx = Matrix.Rotation(math.radians(yaw), 3, 'Z'), Matrix.Rotation(math.radians(pitch), 3, 'X')
                    E = V(x, y, z) + Rz @ (piv + Rx @ (V(0, 0, E0.z) - piv))
                    Re = Rz @ Rx
                    pole = Rz @ V(side * .12, -1, 0)
                    n0 = u0.cross(V(0, 1, 0))
                    K, E2, o = two_bone(P, E, a, b, pole)
                    nn = -(E2 - P).cross(pole)
                    toe = Matrix.Rotation(-math.radians(max(0, min(pitch, 50)) * (1 - float(smoothstep(z, .02, .2)))), 3, 'X')
                else:
                    ks = []
                    for q in fr:
                        sp, w, fd, pd, pl = t[q]
                        M = s._delta(sp)
                        R = M.to_3x3()
                        ks.append([*(M @ V(*w)), *(R @ V(*fd)), *(R @ V(*pd)), *(Rb @ V(*pl))])
                    k = pchip(f, fr, ks)
                    E, pole = V(*k[:3]), V(*k[9:])
                    f0 = V(*(s.bones[n[2]][1] - s.bones[n[2]][0]))
                    Re = frame(k[3:6], k[6:9]) @ frame(f0, (0, 0, -1)).transposed()
                    n0 = -(E0 - P0).cross(V(0, 1, 0))
                    K, E2, o = two_bone(P, E, a, b, pole)
                    nn = -(E2 - P).cross(pole)
                if o > .01:
                    over[n[2]] = max(over.get(n[2], (0, 0)), (round(o, 2), f))
                u, v = K - P, E2 - K
                R1, R2 = frame(u, nn) @ frame(u0, n0).transposed(), frame(v, nn) @ frame(v0, n0).transposed()
                if len(n) == 3:  # the forearm takes half the twist of the hand
                    q = (R2.transposed() @ Re).to_quaternion()
                    ax = v0.normalized()
                    tw = 2 * math.atan2(V(q.x, q.y, q.z).dot(ax), q.w)
                    tw = (tw + math.pi) % (2 * math.pi) - math.pi
                    R2 = R2 @ Matrix.Rotation(max(-1.3, min(1.3, tw * .55)), 3, ax)
                Rp = Rb
                for name, R in zip(n, (R1, R2, Re, *([Re @ toe] if len(n) == 4 else []))):
                    poses[name][f] = Rp.transposed() @ R
                    Rp = R
                world[n[2], f] = Matrix.Translation(E2) @ Re.to_4x4() @ Matrix.Translation(-E0)
                world[n[1], f] = Matrix.Translation(K) @ R2.to_4x4() @ Matrix.Translation(-K0)
        for k, (o, f) in over.items():
            print(f'reach: {act.name} {k} is {o} m short at frame {f}')
        s._write(act, poses)
        s._ball(act, L, trk['ball'], world)

    def _ball(s, act, L, t, world):
        c0, fr = V(*s.bones['ball'][0]), sorted(t)
        rots, locs = {}, {}
        prev = None
        for f in range(L + 1):
            bpy.context.scene.frame_set(f)

            def place(k):
                sp, c, ax, up = k[:4]
                M = world.get((sp, f)) or s._delta(sp)
                return M @ V(*c), (M.to_3x3() @ frame(ax, up)).to_quaternion()
            i = min(max(int(np.searchsorted(fr, f, 'right')) - 1, 0), len(fr) - 1)
            p, q = place(t[fr[i]])
            if i + 1 < len(fr):
                p2, q2 = place(t[fr[i + 1]])
                opt = t[fr[i]][4] if len(t[fr[i]]) > 4 else {}
                x = (f - fr[i]) / (fr[i + 1] - fr[i])
                e = x if 'fly' in opt else float(smoothstep(x))
                p = p.lerp(p2, e) + V(0, 0, 4 * opt.get('fly', 0) * x * (1 - x))
                if q.dot(q2) < 0:
                    q2.negate()
                q = q.slerp(q2, e)
                q = q @ Quaternion(V(*opt.get('axis', (0, 0, 1))), 2 * math.pi * opt.get('spin', 0) * x)
            R = q.to_matrix() @ frame((1, 0, 0), (0, 0, 1)).transposed()
            rots[f], locs[f] = R, p - c0
        s._write(act, {'ball': rots}, {'ball': locs})

    def _loose(s, act, L):
        """Towel, whistle, tail, ears: points on strings pulled by gravity, springs and the bone they hang from."""
        loop, D = s.clips[act.name]['loop'], {}
        ball = {}
        for f in range(L + 1):
            bpy.context.scene.frame_set(f)
            for c in s.hang:
                D[c['bones'][0], f] = s._delta(s.bones[c['bones'][0]][2])
            for q in '.L', '.R':
                a, b = s.arm.pose.bones['leg1' + q], s.arm.pose.bones['leg2' + q]
                ball[q, f] = (a.head.copy(), b.head.copy())
        for c in s.hang:
            bones = c['bones']
            r = [V(*s.bones[b][0]) for b in bones] + [V(*s.bones[bones[-1]][1])]
            ln = [(r[i + 1] - r[i]).length for i in range(len(bones))]
            stiff, limit, grav, damp = c.get('spring', .02), math.radians(c.get('limit', 80)), c.get('gravity', 1), c.get('damp', .96)
            N, dt = 5, 1 / (FPS * 5)

            def step(x, old, fa, fb):
                Da, Db = D[bones[0], fa], D[bones[0], fb]
                for k in range(N):
                    w = (k + 1) / N
                    q = [(Da @ p).lerp(Db @ p, w) for p in r]
                    new = [q[0]]
                    for i in range(1, len(x)):
                        new.append(x[i] + (x[i] - old[i]) * damp + V(0, 0, -9.8 * grav * dt * dt) + (q[i] - x[i]) * stiff)
                    for _ in range(3):
                        for i in range(1, len(x)):
                            if c.get('thigh'):
                                for g in '.L', '.R':
                                    h = ball[g, fa][0].lerp(ball[g, fb][0], w)
                                    kn = ball[g, fa][1].lerp(ball[g, fb][1], w)
                                    tt = max(0, min(1, (new[i] - h).dot(kn - h) / (kn - h).length_squared))
                                    away = new[i] - h.lerp(kn, tt)
                                    if away.length < c['thigh']:
                                        new[i] = new[i] + away.normalized() * (c['thigh'] - away.length)
                            d, want = new[i] - new[i - 1], q[i] - q[i - 1]
                            ang = d.angle(want, 0)
                            if ang > limit:
                                d = want.normalized().slerp(d.normalized(), limit / ang)
                            new[i] = new[i - 1] + d.normalized() * ln[i - 1]
                    x, old = new, x
                return x, old
            x = [D[bones[0], L] @ p for p in r]  # hanging still in the stance, where every clip ends
            old = list(x)
            for _ in range(80):
                x, old = step(x, old, L, L)
            still = list(x)
            x = [D[bones[0], 0] @ p for p in r]
            old = list(x)
            for _ in range(80):
                x, old = step(x, old, 0, 0)
            path = {0: list(x)}
            old = list(x)
            for lap in range(3 if loop else 1):
                for f in range(1, L + 1):
                    x, old = step(x, old, f - 1, f)
                    path[f] = list(x)
            poses = {b: {} for b in bones}
            for f in range(L + 1):
                w = float(smoothstep(L - f, 0, 10)) * (float(smoothstep(f, 0, 10)) if loop else 1)
                p = [still[i].lerp(path[f][i], w) for i in range(len(r))]
                Rp = D[bones[0], f].to_3x3()
                for i, b in enumerate(bones):
                    d0 = Rp @ (r[i + 1] - r[i])
                    R = d0.rotation_difference(p[i + 1] - p[i]).to_matrix() @ Rp
                    poses[b][f] = Rp.transposed() @ R
                    Rp = R
            s._write(act, poses)


# ---------------------------------------------------------------- helpers: modelling

_tint, _tube = Geo.tint, tube
Geo.tint = lambda s, c, mask: _tint(s, c, np.full(len(s.v), float(mask)) if np.isscalar(mask) else mask)


def tube(path, r, **k):
    """The kit's tube, but a radius list may mix numbers and (side, up) pairs."""
    if np.isscalar(r) or isinstance(r, tuple):
        r = [r] * len(path)
    return _tube(path, [q if isinstance(q, tuple) else (q, q) for q in r], **k)


def cat(gs, mat=None):
    """Join many parts at once."""
    gs = list(gs)
    v, f, n = [], [], 0
    for g in gs:
        f += [tuple(i + n for i in q) for q in g.f]
        n += len(g.v)
    o = Geo(np.vstack([g.v for g in gs]), f, np.vstack([g.col for g in gs]), mat or gs[0].mat, gs[0].sharp)
    o.p0, o.surf = np.vstack([g._p0() for g in gs]), gs[0].surf
    return o


def out(g, c=None, d=None):
    """Turn the faces away from point c (or towards direction d)."""
    n = g.normals()
    s = (n * (g.v - A(*c))).sum() if c is not None else (n @ A(*d)).sum()
    if s < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def shade(g, pal, axis='z', lo=.2, hi=1.0, at=None):
    """Smooth three-tone gradient along an axis; at=(from, to) sets where it starts and ends."""
    dark, mid, light, _ = PAL[pal]
    d = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis
    p = g.v @ A(*d)
    p0, p1 = at or (p.min(), p.max())
    t = lo + (hi - lo) * smoothstep(p, p0, p1)
    g.col[:, :3] = np.where((t < .5)[:, None], mix(dark, mid, t * 2), mix(mid, light, t * 2 - 1))
    return g


def crisp(g, colours, ids):
    """Give each face one of the colours, with a hard border. ids: per face index, or fn(centres) -> index."""
    c = np.array([g.v[list(q)].mean(0) for q in g.f])
    ids = np.asarray(ids(c) if callable(ids) else ids, int)
    new, v, col, p0, f = {}, [], [], [], []
    P = g._p0()
    for q, k in zip(g.f, ids):
        r = []
        for i in q:
            if (i, k) not in new:
                new[i, k] = len(v)
                v.append(g.v[i])
                p0.append(P[i])
                base = g.col[i].copy()
                if colours[k] is not None:
                    base[:3] = rgb(colours[k])
                col.append(base)
            r.append(new[i, k])
        f.append(tuple(r))
    g.v, g.f, g.col, g.p0 = np.array(v), f, np.array(col), np.array(p0)
    return g


def sheet(fn, U, W, wrap=False, sharp=60, mat='cloth'):
    """Surface p = fn(u, w) over two lists of parameters; fn works on whole arrays and returns x, y, z."""
    U, W = np.asarray(U, float), np.asarray(W, float)
    uu, ww = np.meshgrid(U, W, indexing='ij')
    v = np.stack(np.broadcast_arrays(*fn(uu, ww)), -1).reshape(-1, 3)
    n, k = len(U), len(W)
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1)
         for i in range(n if wrap else n - 1) for j in range(k - 1)]
    g = Geo(v, f, mat=mat, sharp=sharp)
    g.uw = [((U[i] + (U[(i + 1) % n] if i + 1 < n else U[0] + (U[-1] - U[0]) * n / max(n - 1, 1))) / 2, (W[j] + W[j + 1]) / 2)
            for i in range(n if wrap else n - 1) for j in range(k - 1)]
    return g


def tree(gs):
    v, f = [], []
    for g in gs if isinstance(gs, (list, tuple)) else [gs]:
        n = len(v)
        v += [tuple(p) for p in g.v]
        f += [tuple(i + n for i in q) for q in g.f]
    return BVHTree.FromPolygons(v, f)


def drop(tr, p, d, back=1.0, far=3.0):
    """First hit going along d, starting `back` metres before p -> point, outward normal (or p, -d when it misses)."""
    d = V(*d).normalized()
    h, n, _, _ = tr.ray_cast(V(*p) - d * back, d, far)
    if h is None:
        h, n, _, _ = tr.find_nearest(V(*p))
        if h is None:
            return A(*p), -A(*d)
    if n.dot(d) > 0:
        n = -n
    return A(*h), A(*n)


def lay(tr, pts, d, lift=.0, res=1, back=1.0):
    """Drape a polyline on a surface -> points, normals. d: ray direction, or 'axis', a, b to shoot at an axis."""
    p = spline(pts, res) if res > 1 else np.asarray(pts, float)
    P, N = [], []
    for q in p:
        if isinstance(d, tuple) and d and isinstance(d[0], str):
            a, b = A(*d[1]), A(*d[2])
            t = (q - a) @ (b - a) / ((b - a) @ (b - a))
            dd = a + (b - a) * t - q
        else:
            dd = d
        h, n = drop(tr, q, dd, back)
        P.append(h + n * lift)
        N.append(n)
    return np.array(P), np.array(N)


def smooth(P, n=2, closed=False):
    P = np.array(P, float)
    for _ in range(n):
        if closed:
            P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        else:
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    return P


def strap(P, N, w=.05, t=.012, closed=False, taper=None, sharp=60, prof=None):
    """Flat band along points P with normals N. prof: optional [(side -1..1, height 0..1)...] cross-section."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    n = len(P)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    N = N - T * (N * T).sum(1)[:, None]
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    S = np.cross(T, N)
    w = np.broadcast_to(np.asarray(w, float), (n,)) * (1 if taper is None else np.interp(np.linspace(0, 1, n), *taper))
    prof = prof or FLAT
    k = len(prof)
    dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    v, p0 = [], []
    for i in range(n):
        for a, h in prof:
            v.append(P[i] + S[i] * a * w[i] / 2 + N[i] * h * t)
            p0.append((a * w[i] / 2, h * t, dist[i]))
    f = [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j)
         for i in range(n if closed else n - 1) for j in range(k - 1)]
    if not closed:
        f += [tuple(range(k)), tuple(range((n - 1) * k, n * k))[::-1]]
    g = Geo(v, f, mat='cloth', sharp=sharp)
    g.p0 = np.array(p0)
    m0 = (n // 2) * k + k // 2
    q = [x for x in g.f if m0 in x][0]
    nn = np.cross(g.v[q[1]] - g.v[q[0]], g.v[q[2]] - g.v[q[0]])
    if nn @ N[n // 2] < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def ring_path(tr, a, b, at, n=24, reach=.6, start=0.0, sweep=360, slant=(0, 0)):
    """Points around a limb with axis a-b at fraction `at`, on the surface -> P, N."""
    a, b = V(*a), V(*b)
    ax = (b - a).normalized()
    s = ax.cross(V(0, 1, 0)).normalized() if abs(ax.y) < .9 else ax.cross(V(1, 0, 0)).normalized()
    u = ax.cross(s)
    P, N = [], []
    for i in range(n):
        q = math.radians(start + sweep * i / (n if sweep == 360 else n - 1))
        d = s * math.cos(q) + u * math.sin(q)
        c = a + (b - a) * at + ax * (slant[0] * math.cos(q) + slant[1] * math.sin(q))
        h, nn, _, _ = tr.ray_cast(c + d * reach, -d, reach)
        h = h if h is not None else c + d * .1
        P.append(A(*h))
        N.append(A(*d))
    return np.array(P), np.array(N)


def stud(p, n, r=.022, h=.55, sides=12):
    """Round-headed rivet."""
    a = np.linspace(0, 2 * math.pi, sides, endpoint=False)
    v = [(r * k * math.cos(t), r * k * math.sin(t), r * h * z) for k, z in ((1, -.4), (.93, .45), (.6, .85)) for t in a] + [(0, 0, r * h)]
    f = [(k * sides + i, k * sides + (i + 1) % sides, (k + 1) * sides + (i + 1) % sides, (k + 1) * sides + i) for k in (0, 1) for i in range(sides)]
    f += [(2 * sides + i, 2 * sides + (i + 1) % sides, 3 * sides) for i in range(sides)]
    return Geo(v, f, sharp=80).aim(p, n, (0, 0, 1) if abs(n[2]) < .9 else (0, -1, 0))


def cull(g, drop_):
    """Remove faces that something else always covers. drop_(centres) -> True where hidden."""
    k = ~np.asarray(drop_(np.array([g.v[list(q)].mean(0) for q in g.f])), bool)
    f = [q for q, z in zip(g.f, k) if z]
    used = sorted({i for q in f for i in q})
    mp = {i: j for j, i in enumerate(used)}
    p0 = g._p0()[used]
    g.v, g.col, g.f = g.v[used], g.col[used], [tuple(mp[i] for i in q) for q in f]
    g.p0 = p0
    return g


def studs(P, N, r=.022, **k):
    return cat([stud(p, n, r, **k) for p, n in zip(P, N)]).use('metal')


def inside(p, poly):
    x, z = p[:, 0][:, None], p[:, 1][:, None]
    a, b = poly, np.roll(poly, -1, 0)
    hit = ((a[:, 1] > z) != (b[:, 1] > z)) & (x < (b[:, 0] - a[:, 0]) * (z - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-12) + a[:, 0])
    return hit.sum(1) % 2 == 1


def refine(loop, step):
    p, o = np.asarray(loop, float), []
    for a, b in zip(p, np.roll(p, -1, 0)):
        n = max(1, int(round(np.linalg.norm(b - a) / step)))
        o += [a + (b - a) * i / n for i in range(n)]
    return np.array(o)


def patch(place, at):
    """Smooth curved patch through place(x, z) at the points `at`: the hits themselves sit on the flat faces and folds of the
    cloth. -> fn(points) giving places, normals, and how far the real surface rises above and drops below the patch."""
    at = np.asarray(at, float)
    c = at.mean(0)
    k = np.abs(at - c).max() + 1e-9
    cub = len(at) > 24

    def base(p):
        x, z = ((np.asarray(p, float) - c) / k).T
        o, I = x * 0, x * 0 + 1
        return (np.stack([I, x, z, x * x, x * z, z * z] + ([x ** 3, x * x * z, x * z * z, z ** 3] if cub else []), 1),
                np.stack([o, I, o, 2 * x, z, o] + ([3 * x * x, 2 * x * z, z * z, o] if cub else []), 1),
                np.stack([o, o, I, o, x, 2 * z] + ([o, x * x, 2 * x * z, 3 * z * z] if cub else []), 1))
    hit = [place(*q) for q in at]
    pv, nv = np.array([h[0] for h in hit]), np.array([h[1] for h in hit])
    co = np.linalg.lstsq(base(at)[0], pv, rcond=None)[0]

    def fn(p):
        b, bx, bz = base(p)
        n = np.cross(bx @ co, bz @ co)
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        return b @ co, n * sg
    sg = 1
    q, n = fn(at)
    sg = np.sign((n * nv).sum(1).mean())
    gap = ((pv - q) * n * sg).sum(1)
    if np.abs(gap).max() > .03:
        return lambda p: (pv, nv, 0, 0)
    return lambda p: (*fn(p), max(gap.max(), 0), min(gap.min(), 0))


def decal(loops, place, step=.05, lift=.008, rim=.014, sharp=40):
    """Flat shape with holes (even-odd loops of (x, z)) moulded onto a surface. place(x, z) -> point, normal."""
    loops = [refine(q, step) for q in loops]
    P, E, n = [], [], 0
    for q in loops:
        P += list(q)
        E += [(n + i, n + (i + 1) % len(q)) for i in range(len(q))]
        n += len(q)
    P = np.array(P)
    lo, hi = P.min(0), P.max(0)
    ins = lambda q: np.sum([inside(q, l) for l in loops], 0) % 2 == 1
    gx, gz = np.meshgrid(np.arange(lo[0] + step / 2, hi[0], step), np.arange(lo[1] + step / 2, hi[1], step))
    g = np.stack([gx.ravel(), gz.ravel()], 1)
    if len(g):
        g = g[ins(g)]
        g = g[[np.linalg.norm(P - q, axis=1).min() > step * .45 for q in g]] if len(g) else g
    al = np.vstack([P, g]) if len(g) else P
    vo, _, fo, *_ = delaunay_2d_cdt([Vector(q) for q in al], E, [], 1, 1e-6, False)
    v2 = np.array([tuple(q) for q in vo])
    cen = np.array([v2[list(q)].mean(0) for q in fo])
    fo = [tuple(q) for q, k in zip(fo, ins(cen)) if k]
    pv, nv, hi, lo = patch(place, v2)(v2)
    lift, rim = lift + hi, rim + (hi - lo if rim else 0)
    v = pv + nv * lift
    q = fo[0]
    if np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]) @ nv[q[0]] < 0:
        fo = [q[::-1] for q in fo]
    f = list(fo)
    if rim:  # sides, so that the shape stands off the cloth
        cnt = {}
        for q in fo:
            for a, b in zip(q, q[1:] + q[:1]):
                cnt[a, b] = 1
        m0, lowv, low = len(v), [], {}
        for a, b in list(cnt):
            if (b, a) not in cnt:
                for i in (a, b):
                    if i not in low:
                        low[i] = m0 + len(lowv)
                        lowv.append(v[i] - nv[i] * rim)
                f.append((b, a, low[a], low[b]))
        v = np.vstack([v, lowv])
    return Geo(v, f, mat='cloth', sharp=sharp)


def crease(g, line, width=.02, depth=.012, ridge=.5, tint=None, amount=.7):
    """Press a fold into the skin along a 3D polyline, with a soft ridge on both sides."""
    p = np.asarray(line, float)
    a, d = p[:-1], np.diff(p, axis=0)
    t = np.clip(((g.v[:, None] - a) * d).sum(2) / ((d * d).sum(1) + 1e-12), 0, 1)
    e = np.linalg.norm(g.v[:, None] - (a + d * t[..., None]), axis=2).min(1) / width
    n = g.normals()
    g.v += n * (depth * (-np.exp(-e * e * 2) + ridge * np.exp(-((e - 1.5) ** 2) * 2.5)))[:, None]
    if tint:
        g.tint(tint, np.exp(-e * e * 1.6) * amount)
    return g


# ---------------------------------------------------------------- skeleton

m = Player('gridrhino', 'Gridrhino, Iron Linebacker', deck='Sports', attribute='EARTH', type='Beast-Warrior', level=7,
           atk=2800, defense=2200, accent='#ffd23d', range='melee',
           lore='He has never read a playbook. He has tackled one, along with two sets of goalposts, a scoreboard and a '
                'passing thunderstorm. The whistle round his neck used to belong to the referee.')
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, .3, 0), (0, .3, .25), 'root')  # carries the limb solver, moves nothing
m.bone('hips', (0, .02, 1.14), (0, .02, 1.34), 'root')
m.bone('spine', (0, .02, 1.34), (0, .01, 1.66), 'hips')
m.bone('chest', (0, .01, 1.66), (0, .02, 2.14), 'spine')
m.bone('belly', (0, -.12, 1.4), (0, -.5, 1.36), 'spine')
m.bone('neck', (0, 0, 2.14), (0, -.2, 2.4), 'chest')
m.bone('head', (0, -.2, 2.4), (0, -.5, 2.58), 'neck')
m.bone('jaw', (0, -.44, 2.26), (0, -.95, 2.1), 'head')
m.bone('ear.L', (.2, -.24, 2.84), (.33, -.24, 3.1), 'head')
m.bone('clav.L', (.2, .02, 2.1), (.62, .02, 2.14), 'chest')
SH, EL, WR, HT = A(.7, .02, 2.05), A(1.23, .08, 1.86), A(1.72, -.04, 1.7), A(1.97, -.06, 1.63)
m.chain('arm', [SH, EL, WR], 'clav.L', '.L')
m.bone('hand.L', WR, HT, 'arm2.L')
HX = (HT - WR) / np.linalg.norm(HT - WR)
HY = A(0, 1, 0) - HX * HX[1]
HY /= np.linalg.norm(HY)
HS = 1.16
HM = np.stack([HX, HY, np.cross(HX, HY)], 1) * HS  # hand space: x along the fingers, -y the thumb side, z the back of the hand
hnd = lambda *p: WR + HM @ A(*p)
FING = [(.235, -.1, .0), (.25, -.005, .008), (.235, .09, .0)]
for i, q in enumerate(FING):
    b = A(*q)
    m.bone(f'f{i}a.L', hnd(*b), hnd(*(b + (.13, 0, -.012))), 'hand.L')
    m.bone(f'f{i}b.L', hnd(*(b + (.13, 0, -.012))), hnd(*(b + (.27, 0, -.04))), f'f{i}a.L')
m.bone('tha.L', hnd(.07, -.12, -.03), hnd(.15, -.21, -.045), 'hand.L')
m.bone('thb.L', hnd(.15, -.21, -.045), hnd(.25, -.265, -.055), 'tha.L')
HIP, KN, AN = A(.31, .02, 1.12), A(.43, -.03, .66), A(.45, .05, .2)
m.chain('leg', [HIP, KN, AN], 'hips', '.L')
m.bone('foot.L', AN, (.45, -.22, .1), 'leg2.L')
m.bone('toe.L', (.45, -.22, .1), (.45, -.46, .08), 'foot.L')
m.chain('tail', [(0, .46, 1.24), (0, .6, 1.12), (0, .68, .96), (0, .72, .8), (0, .74, .62)], 'hips')
m.chain('towel', [(-.42, -.32, 1.2), (-.44, -.36, 1.02), (-.45, -.37, .84), (-.45, -.37, .66)], 'hips')
m.chain('whistle', [(.0, -.56, 2.0), (.0, -.6, 1.88), (.0, -.6, 1.78)], 'chest')
m.bone('ball', (1.55, -.1, 1.5), (1.55, -.1, 1.7), 'root')
m.mirror_bones()

# ---------------------------------------------------------------- hide: neck, belly, arms, tail

hide = lambda g, **k: shade(g, 'hide', **{'lo': .25, 'hi': .95, **k})
FOLD = '#3a2c56'

neck = fuse([tube([(0, .05, 1.98), (0, -.07, 2.12), (0, -.25, 2.27), (0, -.32, 2.45)], [(.42, .33), (.34, .27), (.27, .22), (.24, .19)], sides=28),
             tube([(0, -.12, 2.02), (0, -.28, 2.16), (0, -.42, 2.26)], [(.3, .2), (.22, .16), (.17, .12)], sides=20),
             *[ball((.2, .2, .13)).move(q * .3, .06, 2.13) for q in SIDES]], voxel=.028, smooth=14, tris=2200)
hide(neck, lo=.2, hi=.8)
neck.surface('smooth')
NT = tree(neck)
NK = ['chest', 'neck', 'head']
m.add(cull(neck, lambda c: c[:, 2] < 2.06), bones=NK, power=4)
for k, (z, w, h) in enumerate(((2.09, .5, .13), (2.165, .44, .12))):  # two folds of armour down the nape
    o = spline([(-w * .62, .0), (-w * .5, -h * .42), (0, -h * .62), (w * .5, -h * .42), (w * .62, 0), (w * .45, h * .42), (0, h * .55), (-w * .45, h * .42), (-w * .62, 0)], 4)[:-1]
    g = decal([[(x, z + q - .32 * x * x) for x, q in o]], lambda x, q: drop(NT, (x, .3, q + .1), (0, -1, -.35), .4), .045, .012 + .008 * k, .035, 70)
    c = np.array([0, z])
    e = np.linalg.norm((g.v[:, [0, 2]] - c) / (w * .62, h * .62), axis=1)
    g.v += g.normals() * (.028 * np.clip(1 - e ** 2, 0, 1))[:, None]
    m.add(hide(g, lo=.3, hi=.95).use('skin').surface('smooth'), bones=NK, power=4)

belly = fuse([ball((.55, .47, .3), 40, 24).move(0, -.06, 1.42), ball((.45, .37, .22), 36, 22).move(0, -.23, 1.35),
              *[ball((.16, .24, .12)).move(q * .44, -.02, 1.3) for q in SIDES]], voxel=.03, smooth=12, tris=3000)
hide(belly, lo=.35, hi=.9)
belly.tint('#d3c4dc', lambda v, n: smoothstep(-n[:, 1], .45, .7) * .75)
a = np.linspace(-1.4, 1.4, 26)
crease(belly, [(.5 * math.sin(t), -.1 - .5 * math.cos(t), 1.3 + .035 * math.cos(t)) for t in a], .024, .016, .6, FOLD, .5)
crease(belly, [(-.02, -.62, 1.385), (0, -.63, 1.375), (.02, -.62, 1.385)], .024, .04, .5, FOLD, .9)
belly.surface('smooth')
bw = lambda v: smoothstep(-v[:, 1], .2, .5) * smoothstep(np.abs(v[:, 0]), .5, .2) * smoothstep(v[:, 2], 1.62, 1.42) * smoothstep(v[:, 2], 1.16, 1.3)
TORSO = ['hips', 'spine', 'chest', 'belly', 'clav.L', 'clav.R']


def torso_skin(v):
    """Weights for everything wrapped round the trunk."""
    z = v[:, 2]
    c = smoothstep(z, 1.44, 1.86)
    h = 1 - smoothstep(z, 1.18, 1.42)
    b = bw(v)
    cl = [smoothstep(q * v[:, 0], .34, .7) * smoothstep(z, 1.9, 2.2) * .8 for q in SIDES]
    s = np.clip(1 - c - h, 0, 1)
    r = [h * (1 - b), s * (1 - b), c * (1 - cl[0] - cl[1]), b * (1 - c), c * cl[0], c * cl[1]]
    return [np.clip(q, 1e-5, 1) for q in r]


def on_torso(g):
    g.w = ('fn', TORSO, torso_skin)
    return m.add(g)


on_torso(cull(belly, lambda c: (c[:, 2] > 1.56) | (c[:, 2] < 1.15)))

# big round muscles: deltoid and biceps under the sleeve, a heavy forearm
arm = fuse([tube([(.6, .02, 2.07), (.74, .02, 2.04), (.95, .05, 1.96), (1.23, .08, 1.86)], [.17, (.2, .21), (.19, .205), .145], sides=28),
            ball((.17, .13, .13), 24, 16).move(.98, -.05, 1.98),
            tube([(1.18, .07, 1.875), (1.34, .05, 1.83), (1.53, 0, 1.765), (1.74, -.045, 1.695)], [.15, (.185, .195), (.158, .168), (.118, .132)], sides=28),
            ball((.15, .1, .11), 24, 16).move(1.39, -.07, 1.83), ball((.15, .1, .1), 24, 16).move(1.36, .15, 1.8)], voxel=.026, smooth=14, tris=3000)
hide(arm, axis=(-.2, 0, 1), lo=.25, hi=.95)
arm.surface('smooth')
ARM = tree(arm)
m.add(cull(arm, lambda c: (c[:, 0] < .92) | ((c[:, 0] > 1.18) & (c[:, 0] < 1.28)) | (c[:, 0] > 1.66)), bones=['clav.L', 'arm1.L', 'arm2.L', 'hand.L'], power=7, mirror=True)

TAIL = [b for b in m.bones if b.startswith('tail')]
tail = tube([(0, .4, 1.28), (0, .6, 1.12), (0, .68, .96), (0, .72, .8), (0, .74, .7)], [.115, .082, .062, .05, .042], sides=16, res=4)
m.add(hide(tail, lo=.35, hi=.9).surface('smooth'), bones=TAIL, power=5)
q = [A(0, .74 + .062 * math.sin(t) * .8, .7) + A(.062 * math.cos(t) * .8, 0, 0) for t in np.linspace(0, 2 * math.pi, 17)[:-1]]
m.add(shade(strap(q, [(math.cos(t), math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 17)[:-1]], .05, .022, closed=True, prof=ROUND), 'navy', lo=.4).use('metal'), 'tail4')
tuft = []
for i in range(6):
    a, k = i * math.pi * 2 / 5, (0 if i == 5 else 1)
    o = A(math.cos(a), math.sin(a), 0) * k
    tuft.append(tube([A(0, .74, .7) + o * .012, A(0, .745, .6) + o * .055, A(0, .75, .5) + o * .05, A(0, .75, .38 - .03 * (1 - k)) + o * .02], [.028, .044, .03, 0], sides=8, res=3))
m.add(shade(cat(tuft), 'hide', lo=.75, hi=0).use('cloth').surface('smooth'), 'tail4')

# ---------------------------------------------------------------- head

face = fuse([ball((.31, .33, .3), 40, 24).move(0, -.34, 2.54),
             tube([(0, -.46, 2.47), (0, -.78, 2.385), (0, -1.02, 2.32)], [(.25, .21), (.21, .165), (.205, .135)], sides=36, res=7),
             ball((.19, .12, .09), 32, 18).move(0, -1.07, 2.25),  # square upper lip
             *[ball((.1, .17, .13), 24, 16).move(q * .17, -.58, 2.36) for q in SIDES],  # cheek
             *[ball((.08, .1, .075), 24, 16).move(q * .13, -1.08, 2.335) for q in SIDES],  # nostril wing
             ball((.15, .17, .1), 24, 16).move(0, -.92, 2.42), ball((.13, .12, .09), 24, 16).move(0, -.69, 2.53),  # horn bosses
             *[tube([(q * .07, -.79, 2.535), (q * .17, -.735, 2.56), (q * .27, -.6, 2.6), (q * .31, -.46, 2.6)], [.035, .05, .055, .04], sides=16) for q in SIDES]],
            voxel=.0145, smooth=16, tris=8000)
hide(face, lo=.3, hi=.92)
face.tint('#d6c3da', lambda v, n: smoothstep(v[:, 2], 2.3, 2.21) * smoothstep(-v[:, 1], .78, .98) * .8)  # pale lip
for q in SIDES:
    e = np.linalg.norm((face.v - A(q * .225, -.665, 2.46)) / A(.075, .09, .065), axis=1)
    face.tint(FOLD, np.exp(-e ** 2) * 1.0)
    face.v += (A(-q * .55, .8, 0) * .034) * np.exp(-(e * 1.1) ** 2)[:, None]
    e = np.linalg.norm((face.v - A(q * .118, -1.15, 2.335)) / A(.05, .09, .034), axis=1)
    face.v += (A(-q * .3, 1, -.1) * .05) * np.exp(-e ** 2 * 1.2)[:, None]
    for ln, w, dp in (([(q * .19, -1.1, 2.41), (q * .235, -1.0, 2.37), (q * .245, -.88, 2.29), (q * .2, -.76, 2.23)], .02, .018),  # snarl folds
                      ([(q * .13, -1.02, 2.46), (q * .195, -.94, 2.43), (q * .235, -.84, 2.37), (q * .245, -.74, 2.31)], .018, .015),):
        crease(face, spline(ln, 6), w, dp, .5, FOLD, .8)
crease(face, spline([(0, -1.18, 2.34), (0, -1.185, 2.26), (0, -1.16, 2.17)], 4), .016, .014, .5, FOLD, .7)
face.surface('smooth')
FACE = tree(face)
m.add(cull(face, lambda c: (c[:, 1] > -.44) & (c[:, 2] > 2.36) | (c[:, 1] > -.36)), 'head')
CHEEK = lambda q: (lambda x, z: drop(FACE, (x, -.8, z), (-q * .5, .86, 0)))  # onto the side of the face, from the front

for q in SIDES:
    # nostril: dark comma with a rolled rim
    c, n = drop(FACE, (q * .235, -1.6, 2.36), (-q * .25, 1, -.06))
    n = V(q * .42, -1, .16).normalized()
    at = lambda g: g.rot(0, q * -28, 0).aim(c + A(*n) * .004, (0, 0, 1), n)
    m.add(at(ball((.054, .012, .032), 18, 6)).paint('#1c0f26').use('skin').surface('smooth'), 'head')
    rr = ring(.055, .017, 22, 8).rot(90, 0, 0)
    rr.v[:, 2] *= .68
    m.add(at(rr).paint(PAL['hide'][1]).tint('#d6c3da', .5).use('skin').surface('smooth'), 'head')
    # brow: two smooth plates that press down towards the horn
    for pts, r, lo in (([(q * .095, -.84, 2.475), (q * .165, -.805, 2.525), (q * .25, -.705, 2.575), (q * .32, -.565, 2.6)], [(.02, .018), (.05, .034), (.054, .036), (.02, .018)], .3),
                       ([(q * .1, -.79, 2.525), (q * .17, -.75, 2.57), (q * .25, -.645, 2.61), (q * .305, -.54, 2.625)], [(.018, .016), (.044, .03), (.046, .03), (.018, .016)], .5)):
        m.add(hide(tube(pts, r, sides=12, res=4), lo=lo, hi=1).use('skin').surface('smooth'), 'head')
    # eye: glowing, under a slanted heavy lid
    f = V(q * .4, -.9, .06).normalized()
    c, k = A(q * .218, -.685, 2.458), .072
    at = lambda g: g.rot(0, q * -25, 0).aim(c, (0, 0, 1), f)
    m.add(at(ball((k * 1.05, k * .8, k), 24, 14).paint('#ffe04a').tint('#ff7a12', lambda v, n: smoothstep(np.hypot(v[:, 0], v[:, 2]), k * .45, k * .98))).use('glow:#ffd23d'), 'head')
    m.add(at(ball((.0145, .008, .026), 14, 10).move(-q * .006, -k * .79, -.004)).paint('#1a0410').use('gem').surface('smooth'), 'head')
    m.add(at(ball((.009, .004, .009), 10, 6).move(-q * .006 + .014, -k * .83, .014)).paint('#fffbe0').use('glow:#fff6c0'), 'head')
    for r, e0, e1, lo in ((k * 1.16, 20, 90, .4), (k * 1.13, -36, -90, .45)):
        g = out(sheet(lambda u, w: (r * np.sin(u) * np.cos(w) * 1.12, -r * np.cos(u) * np.cos(w) * .95, r * np.sin(w) * 1.05),
                      np.radians(np.linspace(-110, 110, 17)), np.radians(np.linspace(e0, e1, 6)), mat='skin', sharp=180), (0, 0, 0))
        rimv = [(r * 1.0 * math.sin(u) * math.cos(math.radians(e0)) * 1.12, -r * math.cos(u) * math.cos(math.radians(e0)) * .95, r * math.sin(math.radians(e0)) * 1.05) for u in np.radians(np.linspace(-110, 110, 19))]
        m.add(at(hide(g, lo=lo, hi=lo + .3)).surface('smooth'), 'head')
        m.add(at(tube(rimv, .011, sides=8, res=1)).paint(PAL['hide'][0]).use('skin').surface('smooth'), 'head')
    # eye black: one clean swept bar
    o = spline([(q * .165, 2.4), (q * .215, 2.38), (q * .27, 2.385), (q * .285, 2.36), (q * .25, 2.325), (q * .2, 2.325), (q * .165, 2.355), (q * .165, 2.4)], 5)[:-1]
    m.add(decal([o], CHEEK(q), .02, .009, .006).paint('#171022').use('skin').surface('smooth'), 'head')

# mouth: palate, gums, teeth, orange mouthguard, jaw, tongue, tusks
arch = lambda t, w=.145, y0=-.76, d=.33, z=2.2: A(w * math.sin(t), y0 - d * math.cos(t) ** .8 if math.cos(t) > 0 else y0, z)
T = np.linspace(-1.5, 1.5, 25)
mouth = lambda g, c, b: m.add(g.paint(c).use('skin').surface('smooth'), b)
mouth(ball((.15, .3, .05), 20, 10).move(0, -.8, 2.215), '#5a1229', 'head')
mouth(tube([arch(t, .152, z=2.2) for t in T], (.021, .027), sides=10, res=1), '#b04a66', 'head')
guard = strap([arch(t, .16, d=.347, z=2.17) for t in T], [A(math.sin(t), -math.cos(t), 0) for t in T], .052, .018, prof=[(-1, -1), (-.95, .5), (-.6, 1), (.6, 1), (.95, .5), (1, -1)])
m.add(shade(guard, 'orange', lo=.4, hi=1).use('gem').surface('smooth'), 'head')
tooth = lambda s: block(s, (.74, .74), .007, 2, sharp=180)
teeth = [tooth((.034, .024, .052)).rot(180, 0, 0).rot(0, 0, math.degrees(t)).move(*arch(t, .15, d=.335, z=2.152)) for t in np.linspace(-1.3, 1.3, 9)]
m.add(cat(teeth).paint('#fff3d6').use('bone').surface('smooth'), 'head')
jaw = fuse([tube([(0, -.42, 2.24), (0, -.72, 2.1), (0, -.99, 2.075)], [(.2, .13), (.168, .088), (.145, .064)], sides=32, res=7),
            *[ball((.1, .13, .11), 24, 16).move(q * .15, -.55, 2.18) for q in SIDES],
            ball((.115, .075, .062), 24, 16).move(0, -1.0, 2.06)], voxel=.0165, smooth=10, tris=2100)
top = smoothstep(jaw.v[:, 2], 2.1, 2.14) * smoothstep(-jaw.v[:, 1], .6, .68) * smoothstep(np.abs(jaw.v[:, 0]), .13, .1)
jaw.v[:, 2] -= .035 * top
hide(jaw, lo=.3, hi=.8).tint('#d6c3da', lambda v, n: smoothstep(-v[:, 1], .82, .98) * .8)
jaw.tint('#5a1229', top)
m.add(jaw.surface('smooth'), 'jaw')
low = lambda t, z: arch(t, .118, -.72, .29, z)
mouth(tube([low(t, 2.125) for t in T], (.019, .021), sides=10, res=1), '#b04a66', 'jaw')
teeth = [tooth((.032, .022, .044)).rot(0, 0, math.degrees(t)).move(*low(t, 2.15)) for t in (-1.25, -.98, -.36, -.12, .12, .36, .98, 1.25)]
m.add(cat(teeth).paint('#fff3d6').use('bone').surface('smooth'), 'jaw')
for q in SIDES:
    t = low(q * .67, 2.12)
    m.add(tube([t, t + (q * .012, -.02, .055), t + (q * .02, -.016, .13)], [.027, .023, 0], sides=14, res=6).grad('#e8c98a', '#fffaf0').use('bone').surface('smooth'), 'jaw')
tg = tube([(0, -.6, 2.12), (0, -.78, 2.13), (0, -.92, 2.125), (0, -.97, 2.115)], [(.07, .025), (.075, .024), (.06, .018), (.03, .01)], sides=18, res=6)
mouth(tg, '#d6607e', 'jaw')

# ---------------------------------------------------------------- horns: one polished sweep, dark bands at the root


def horn(path, r, res=10):
    g = tube(path, r, sides=24, res=res, sharp=180)
    d = g.p0[:, 2]
    L = d.max()
    t = d / L
    g.col[:, :3] = np.where((t < .45)[:, None], mix('#8d6f63', '#e2bf93', smoothstep(t, 0, .45)), mix('#e2bf93', '#fff8e8', smoothstep(t, .45, .95)))
    return g.use('bone').surface('smooth')


H1 = [(0, -.87, 2.36), (0, -1.03, 2.57), (0, -1.19, 2.82), (0, -1.26, 3.1), (0, -1.21, 3.42)]
H2 = [(0, -.66, 2.5), (0, -.73, 2.66), (0, -.755, 2.82), (0, -.73, 2.98)]
m.add(horn(H1, [(.142, .156), (.118, .128), (.09, .097), (.052, .056), 0]), 'head')
m.add(horn(H2, [(.092, .102), (.068, .074), (.041, .045), 0], 8), 'head')


def hoop(path, r, at, w, t, bone, pal='navy', lo=.35, prof=ROUND, n=24):
    """Clean ring round a horn at arc length `at`."""
    g = tube(path, r, sides=n, res=16, cap='none')
    d = g.p0[:, 2].reshape(-1, n)[:, 0]
    i = int(np.argmin(np.abs(d - at)))
    P = g.v.reshape(-1, n, 3)[i]
    m.add(shade(strap(P, P - P.mean(0), w, t, closed=True, prof=prof), pal, lo=lo).use('metal' if pal in ('navy', 'steel') else 'skin').surface('smooth'), bone)


R1, R2 = [(.142, .156), (.118, .128), (.09, .097), (.052, .056), (.01, .01)], [(.092, .102), (.068, .074), (.041, .045), (.01, .01)]
hoop(H1, R1, .1, .075, .035, 'head', 'hide', .55)
hoop(H1, R1, .19, .05, .024, 'head')
hoop(H1, R1, .3, .032, .018, 'head')
hoop(H2, R2, .09, .06, .028, 'head', 'hide', .55)
hoop(H2, R2, .165, .034, .018, 'head')

# ears: smooth cups, light inside, with a dark tip
prof = lambda w: .088 * np.sin(np.pi * np.clip(w, 0, 1) ** .72) + .024 * (1 - w)
ear = sheet(lambda u, w: (prof(w) * np.sin(u * 1.75) * 1.15, prof(w) * (np.cos(u * 1.75) - .1), w * .32), np.linspace(-1, 1, 17), np.linspace(0, 1, 13), mat='skin', sharp=180)
e_in, e_out = ear.copy(), ear.copy()
out(e_out, d=(0, 1, 0))
out(e_in, d=(0, -1, 0))
e_in.v += e_in.normals() * .014
hide(e_out, lo=.35, hi=.85).tint(FOLD, lambda v, n: smoothstep(v[:, 2], .22, .3))
e_in.grad('#7a3a5e', '#e2a5b8')
edge = [(float(prof(w)) * math.sin(s * 1.75) * 1.15, float(prof(w)) * (math.cos(1.75) - .1), w * .32) for s, ws in ((-1, np.linspace(0, 1, 13)), (1, np.linspace(1, 0, 13)[1:])) for w in ws]
rm_ = tube(edge, .0135, sides=8, res=1)
for g in (e_out.surface('smooth'), e_in.surface('smooth'), hide(rm_, lo=.6, hi=.35).surface('smooth')):
    m.add(g.rot(0, 0, 12).aim((.215, -.25, 2.82), (.66, .46, .58), (.6, -.75, -.1)), 'ear.L', mirror=True)

# ---------------------------------------------------------------- helmet

HC, HR = A(0, -.34, 2.56), A(.36, .385, .355)
_v = [0, .2, .45, .6, .75, .9, 1]
edge0 = lambda v: np.interp(np.abs(v), _v, [33, 32, 24, -4, -48, -70, -76]) + 17 * np.exp(-(v / .13) ** 2)
edge1 = lambda v: np.interp(np.abs(v), _v, [207, 208, 216, 233, 256, 277, 284])
vx = lambda x: math.degrees(math.asin(x / HR[0])) / 84
B0, B1 = vx(.05), vx(.088)


def shell(s, v, up=0.0):
    """Point on the helmet: s from brow to nape, v from his right ear to his left."""
    a, b = np.radians(edge0(v) + (edge1(v) - edge0(v)) * s), np.radians(v * 84)
    d = np.stack([np.sin(b), -np.cos(b) * np.cos(a), np.cos(b) * np.sin(a)])
    d = np.sign(d) * np.abs(d) ** .92
    up = up + .012 * smoothstep(np.abs(v), B1 + .035, B1)  # the stripe stands proud
    x, y, z = d * (1 + up / .36)
    return HC[0] + HR[0] * x, HC[1] + HR[1] * y, HC[2] + HR[2] * z * np.where(z < 0, 1.72, 1)


spt = lambda s, v, up=0.0: A(*[float(x) for x in shell(s, v, up)])
vs = [v for v in np.linspace(-1, 1, 35) if min(abs(abs(v) - B0), abs(abs(v) - B1), abs(abs(v) - B1 - .035)) > .018]
vs = sorted([*vs, *[q * k for q in SIDES for k in (B0, B1, B1 + .035)]])
hel = sheet(shell, np.linspace(0, 1, 33), vs, mat='bone', sharp=180)
ids = [0 if abs(v) < B0 else 1 if abs(v) < B1 else 2 for _, v in hel.uw]
cols = [shade(hel.copy(), p, lo=lo, hi=1.0).col for p, lo in (('navy', .45), ('white', .5), ('orange', .42))]
bits = []
for k, col in enumerate(cols):  # one shell, three crisp colours
    g = Geo(hel.v.copy(), hel.f, col.copy(), 'bone', 180)
    cull(g, lambda c, k=k: np.array(ids) != k)
    bits.append(out(g, HC))
HEL = tree(cat(bits))
for g in bits:
    m.add(g.surface('smooth'), 'head')
m.add(out(sheet(lambda s, v: shell(s, v, -.03), np.linspace(0, 1, 17), np.linspace(-1, 1, 17), mat='cloth', sharp=180), d=(0, 0, -1)).paint('#2b2038').surface('smooth'), 'head')
rim = [spt(0, v) for v in np.linspace(-1, 1, 47)] + [spt(1, v) for v in np.linspace(1, -1, 47)][1:-1]
P = smooth(rim, 2, True)
m.add(shade(strap(P, P - HC, .042, .02, closed=True, prof=ROUND), 'navy', lo=.35).use('metal').surface('smooth'), 'head')

BADGE = [[(.1 * math.cos(math.radians(a)) + s * w * math.cos(math.radians(a)), .1 * math.sin(math.radians(a)) + s * w * math.sin(math.radians(a)))
          for s, rev in ((1, 1), (-1, -1)) for a, w in [(-125 + 180 * t, .036 * (1 - t) ** .75) for t in np.linspace(0, 1, 15)][::rev]],  # a charging horn
         [(-.185, -.045), (-.095, -.045), (-.105, -.018), (-.17, -.018)], [(-.165, .0), (-.112, .0), (-.116, .025), (-.152, .025)]]  # two speed bars


def badge(place, k, add, base='white', top='navy', lift=.004, step=.03, flip=1):
    for ln in BADGE:
        o = np.array(ln) * k * (flip, 1)
        c = o.mean(0)
        r = refine(o, step)
        n = np.roll(r, -1, 0) - np.roll(r, 1, 0)
        n = np.stack([n[:, 1], -n[:, 0]], 1) / (np.linalg.norm(n, axis=1)[:, None] + 1e-9)
        if inside((r + n * .002), o).mean() > .5:
            n = -n
        if base:
            add(decal([r + n * .013 * max(k, .7)], place, step, lift, .008).paint(PAL[base][2]).use('metal').surface('smooth'))
        add(decal([o], place, step, lift + .006, .008).paint(PAL[top][1]).use('metal').surface('smooth'))


for q in SIDES:
    for v in (.27, .42, .56):  # three neat pads inside the brow
        p = spt(.035, q * v, -.055)
        m.add(block((.085, .05, .06), .85, .02, 2, sharp=180).aim(p, (0, 0, 1), p - HC).paint(PAL['ivory'][1]).use('cloth').surface('smooth'), 'head')
    m.add(shade(ball((.06, .06, .022), 24, 10), 'navy', 'x', lo=.45).aim(A(q * .352, -.345, 2.53), (q, 0, 0)).use('metal').surface('smooth'), 'head')  # a button closes the ear hole
    c, n = drop(HEL, (q * .205, -.24, 2.9), (-q * .3, 0, -1))  # collar the ear grows out of
    m.add(shade(ring(.066, .024, 20, 7), 'navy', 'x', lo=.45).aim(c + n * .004, n).use('metal').surface('smooth'), 'head')
    m.add(ball((.06, .06, .03), 20, 8).aim(c + n * .004, n).paint(PAL['hide'][0]).use('skin').surface('smooth'), 'head')

# ---------------------------------------------------------------- face cage: the horn comes through a window between two uprights

bars = []
bar = lambda pts, r=.0185: bars.append(tube(pts, r, sides=8, res=4))
sym = lambda pts: pts + [(-x, y, z) for x, y, z in pts[::-1] if abs(x) > 1e-6]
bar(sym([(.335, -.47, 2.6), (.3, -.66, 2.615), (.19, -.8, 2.62), (0, -.835, 2.625)]), .021)
bar(sym([(.36, -.4, 2.42), (.345, -.72, 2.36), (.275, -1.04, 2.27), (.15, -1.215, 2.225), (0, -1.255, 2.215)]), .022)
bar(sym([(.352, -.42, 2.33), (.33, -.72, 2.2), (.26, -1.02, 2.09), (.14, -1.19, 2.05), (0, -1.225, 2.045)]), .02)
bar(sym([(.335, -.42, 2.27), (.3, -.66, 2.08), (.22, -.94, 1.945), (.11, -1.08, 1.915), (0, -1.105, 1.91)]), .02)
for q in SIDES:
    bar([(q * .305, -.93, 2.31), (q * .29, -.925, 2.14), (q * .235, -.9, 1.97)])
    bar([(q * .118, -1.235, 2.225), (q * .11, -1.215, 2.05), (q * .09, -1.095, 1.92)])
    bar([(q * .335, -.6, 2.6), (q * .352, -.64, 2.5), (q * .352, -.66, 2.38)])
    bar([(q * .2, -.79, 2.62), (q * .24, -.95, 2.56), (q * .24, -1.1, 2.42), (q * .19, -1.185, 2.25)], .0195)
m.add(shade(cat(bars), 'steel', lo=.35, hi=1).use('metal').surface('smooth'), 'head')
for q in SIDES:  # brackets
    for p, h in ((A(q * .345, -.47, 2.6), .075), (A(q * .362, -.4, 2.4), .1), (A(q * .345, -.4, 2.29), .085)):
        m.add(block((.036, .085, h), .9, .015, 2, sharp=180).move(*p).paint(PAL['black'][1]).use('metal').surface('smooth'), 'head')
        m.add(stud(p + (q * .019, 0, 0), (q, 0, 0), .024).paint(PAL['navy'][2]).use('metal'), 'head')
    P = spline([(q * .345, -.36, 2.32), (q * .215, -.58, 2.1), (q * .1, -.7, 1.99)], 8)  # chin strap
    N = P - A(0, -.5, 2.25)
    N[:, 1] *= .3
    m.add(shade(strap(P, N, .055, .014), 'white', lo=.35).surface('smooth'), 'jaw')
    m.add(shade(strap(P[3:7], N[3:7], .075, .022, prof=ROUND), 'navy', lo=.4).use('metal').surface('smooth'), 'jaw')
cup = plate([(-.12, -.05), (-.06, -.085), (.06, -.085), (.12, -.05), (.11, .04), (.05, .075), (-.05, .075), (-.11, .04)], .035, .035, 5, 5, sharp=180).bend_z(.17)
m.add(shade(cup.aim((0, -.72, 1.98), (0, -.8, .25), (0, -.2, -1)), 'orange', 'y', lo=.9, hi=.4).use('bone').surface('smooth'), 'jaw')

# ---------------------------------------------------------------- jersey

TZ = [1.06, 1.18, 1.3, 1.45, 1.65, 1.85, 2.02, 2.14, 2.24, 2.32]
TX = [.5, .53, .57, .605, .645, .69, .7, .62, .48, .38]
TY = [.41, .45, .5, .555, .55, .53, .485, .43, .37, .34]
TC = [.02, .01, -.03, -.055, -.035, -.01, .02, .03, .03, .02]
_zz = np.linspace(TZ[0], TZ[-1], 240)
_tab = {id(t): np.convolve(np.pad(np.interp(_zz, TZ, t), 14, 'edge'), np.hanning(31)[1:-1] / np.hanning(31).sum(), 'valid') for t in (TX, TY, TC)}


def torso(th, z, up=0.0):
    """Point on the trunk, th in degrees: 0 his left, -90 front, 90 back."""
    z = np.asarray(z, float)
    f = lambda t: np.interp(z, _zz, _tab[id(t)])
    c, s = np.cos(np.radians(th)), np.sin(np.radians(th))
    e = .88
    return (f(TX) + up) * np.sign(c) * np.abs(c) ** e, f(TC) + (f(TY) + up) * np.sign(s) * np.abs(s) ** e, z


hem = lambda th: 1.365 + .045 * np.exp(-((np.asarray(th, float) + 90) / 45) ** 2)  # rides up over the gut


def jersey_pt(th, w, up=0.0):
    z0 = hem(th)
    z = z0 + (2.27 - z0) * w
    v = np.radians(th)
    lat = np.abs(np.cos(v))
    f = .007 * np.sin(v * 8 + 1) * smoothstep(w, .45, .06) + .009 * np.sin(z * 24 + lat * 7) * smoothstep(lat, .6, .92) * smoothstep(w, .8, .5)
    return torso(th, z, .035 + f + up)


TH = np.linspace(-180, 180, 81)[:-1]
WJ = [0, .035, .042, .072, .1, *np.linspace(.16, 1, 15)]
jer = sheet(jersey_pt, TH, WJ, wrap=True, mat='cloth', sharp=180)
out(jer, (0, 0, 1.8))
shade(jer, 'orange', lo=.3, hi=.95)
JER = tree(jer)
jer = crisp(jer, [None, PAL['navy'][1], PAL['white'][2]], [1 if w < .035 else 2 if .042 < w < .072 else 0 for _, w in jer.uw])
on_torso(cull(jer.surface('weave', 1.4, .8), lambda c: (np.abs(c[:, 0]) > .56) & (c[:, 2] > 2.06)))
lin = sheet(lambda t, w: jersey_pt(t, w, -.022), TH[::2], [0, .06, .2], wrap=True)
on_torso(lin.paint('#7a2f08').use('cloth').surface('smooth'))
P = np.stack(jersey_pt(TH, TH * 0, -.008), 1)
on_torso(strap(P, np.stack([np.cos(np.radians(TH)), np.sin(np.radians(TH)), TH * 0], 1), .034, .016, closed=True, prof=ROUND).paint(PAL['navy'][1]).surface('smooth'))

front = lambda x, z: drop(JER, (x, -.6, z), (0, 1, 0))
rear = lambda x, z: drop(JER, (-x, .6, z), (0, -1, 0))


def eight(place, cx, cz, w, h, t, grow, lift, deep):
    """Athletic 8: two rounded loops of one smooth band that share the bar in the middle."""
    gx, gz = np.meshgrid(np.linspace(cx - w / 2, cx + w / 2, 7), np.linspace(cz - h / 2, cz + h / 2, 9))
    fit = patch(place, np.stack([gx.ravel(), gz.ravel()], 1))
    o, x = [], (w - t) / 2
    for k, (z0, z1) in enumerate(((cz - h / 2 + t / 2, cz), (cz, cz + h / 2 - t / 2))):
        r, l = min(.29 * w, (z1 - z0) * .42), []
        for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            m0 = ((z0 + z1) / 2) + sz * ((z1 - z0) / 2 - r)
            l += [(cx + sx * (x - r) + r * math.cos(math.radians(a)), m0 + r * math.sin(math.radians(a))) for a in np.linspace(a0, a0 + 90, 5)]
        l = refine(l, .06)
        P, N, hi, lo = fit(l)
        e = lift + hi + .002 * k
        d = -(deep - lo) / e
        o.append(strap(P, N, t + 2 * grow, e, closed=True, prof=[(-1, d), (-1, .8), (1, .8), (1, d)] if grow else [(-1, d), (-1, .55), (-.8, 1), (.8, 1), (1, .55), (1, d)]))
    return cat(o)


def number(place, cz, w, h, t, gap):
    for s in SIDES:
        for grow, lift, pal in ((.024, .008, 'navy'), (0, .020, 'white')):
            on_torso(shade(eight(place, s * (w + gap) / 2, cz, w, h, t, grow, lift, .012), pal, lo=.5, hi=1.0).surface('smooth'))


number(front, 1.66, .305, .46, .078, .075)
number(rear, 1.67, .355, .55, .092, .078)


def seam(pts, d, w, col, tr=JER, t=.007, res=6, prof=FLAT):
    P, N = lay(tr, pts, d, .002, res)
    on_torso(strap(smooth(P, 2), smooth(N, 2), w, t, prof=prof).paint(col).surface('smooth'))


ax = ('axis', (0, 0, 1.2), (0, 0, 2.2))
for q in SIDES:  # side stripes from armpit to hem
    for w, c, t in ((.15, PAL['white'][2], .007), (.09, PAL['navy'][1], .014)):
        th = lambda z: (-8 + 14 * (2.05 - z)) if q > 0 else 188 - 14 * (2.05 - z)
        pts = [[float(x) for x in torso(th(z), z, .3)] for z in np.linspace(2.05, 1.425, 14)]
        seam(pts, ax, w, c, t=t, res=2)
for d, y in (((0, 1, 0), -1), ((0, -1, 0), 1)):  # dark piping of the yoke
    seam([(-.62, y, 1.95), (-.35, y, 2.0), (0, y, 2.02), (.35, y, 2.0), (.62, y, 1.95)], d, .032, PAL['navy'][1], t=.014, res=8, prof=ROUND)
for z, up, w, c, tt in ((2.262, .045, .07, 'navy', .03), (2.312, .035, .055, 'white', .026)):  # collar
    a = np.linspace(-180, 180, 65)[:-1]
    P = np.stack(torso(a, np.full(64, z), up), 1) + np.stack([a * 0, -.05 * np.cos(np.radians(a + 90)), -.1 * np.clip(np.cos(np.radians(a + 90)), 0, 1) ** 3], 1)
    N = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a)), np.full(64, .7)], 1)
    on_torso(shade(strap(P, N, w, tt, closed=True, prof=ROUND), c, lo=.4).surface('smooth'))

# name plate over the back number
NAME = patch(rear, [(x, z) for x in np.linspace(-.35, .35, 15) for z in (2.07, 2.13, 2.19)])
P, N, hi, lo = NAME([(x, 2.13) for x in np.linspace(-.36, .36, 23)])
on_torso(strap(P, N, .128, .008 + hi, taper=((0, .025, .06, .94, .975, 1), (.62, .90, 1, 1, .90, .62)),
               prof=[(-1, -2), (-1, .5), (-.93, 1), (.93, 1), (1, .5), (1, -2)]).paint(PAL['white'][2]).surface('smooth'))
LET = {'R': [[(0, 0), (0, 1), (.45, 1), (.62, .85), (.62, .65), (.45, .5), (0, .5)], [(.3, .5), (.64, 0)]], 'H': [[(0, 0), (0, 1)], [(.62, 0), (.62, 1)], [(0, .5), (.62, .5)]],
       'I': [[(.3, 0), (.3, 1)]], 'N': [[(0, 0), (0, 1)], [(.0, 1), (.62, 0)], [(.62, 0), (.62, 1)]],
       'O': [[(.14, 0), (.48, 0), (.62, .18), (.62, .82), (.48, 1), (.14, 1), (0, .82), (0, .18), (.14, 0)]]}
for i, ch in enumerate('RHINO'):
    x0 = -.29 + i * .125
    for ln in LET[ch]:
        ring_ = ln[0] == ln[-1]
        l = np.array(ln[:-1] if ring_ else ln, float)
        if len(l) > 2:                                      # round bends
            l = smooth(refine(l, .16) if ring_ else np.vstack([refine(l, .16)[:-int(round(np.linalg.norm(l[0] - l[-1]) / .16)) or None], l[-1:]]), 1, ring_)
        P, N, hi, _ = NAME(np.stack([x0 + l[:, 0] * .085 / .62, 2.094 + l[:, 1] * .075], 1))
        P = P + N * (.010 + hi)
        g = strap(P, N, .022, .009, closed=True, prof=ROUND) if ring_ else tube(P, .0105, sides=6, res=1 if len(P) > 2 else 3)
        on_torso(g.paint(PAL['orange'][1]).use('cloth').surface('smooth'))

# ---------------------------------------------------------------- shoulder pads: a round cap over three flared shells

PO, PA = A(.745, .02, 2.1), V(.5, 0, .86).normalized()
PX = V(0, -1, 0)
PZ = PA.cross(PX).normalized()
PZ = -PZ if PZ.x > 0 else PZ  # az 0 front, 90 neck side, 180 back, -90 outside


def dome(pol, az, r):
    p, a = np.radians(pol), np.radians(az)
    ca, sa = np.cos(a), np.sin(a)
    k = r * np.sign(np.sin(p)) * np.abs(np.sin(p)) ** .92
    ca, sa = np.sign(ca) * np.abs(ca) ** .86, np.sign(sa) * np.abs(sa) ** .86
    c = [ca * k * 1.03 * PX[i] + sa * k * np.where(sa < 0, 1.16, .94) * PZ[i] + r * .84 * np.cos(p) * PA[i] for i in range(3)]
    return PO[0] + c[0], PO[1] + c[1], PO[2] + c[2]


dpt = lambda pol, az, r: A(*[float(x) for x in dome(pol, az, r)])
on_pad = lambda g: m.add(g, 'clav.L', mirror=True)


def lame(r, p0, p1, a0, a1, pal, rivet=0, nu=31, nw=7, flare=.036, vee=5, lining=False, bead='navy', lip=.036):
    """One glossy shell between two polar angles, flared at the lower edge, with a round trim."""
    closed = a1 - a0 >= 360
    az = np.linspace(a0, a1, nu, endpoint=not closed)
    low_ = lambda a: p1 + vee * -np.sin(np.radians(a))
    pt = lambda a, w, up=0.0: dpt(p0 + (low_(a) - p0) * w, a, r + .014 * math.sin(math.pi * w) + flare * w ** 4 + up)
    W = np.linspace(0, 1, nw)
    n = nu if closed else nu - 1
    f = [(i * nw + j, (i + 1) % nu * nw + j, (i + 1) % nu * nw + j + 1, i * nw + j + 1) for i in range(n) for j in range(nw - 1)]
    g = out(Geo([pt(a, w) for a in az for w in W], f, mat='bone', sharp=180), PO)
    on_pad(shade(g, pal, lo=.38, hi=1.0).surface('smooth'))
    if lining:
        q = Geo([pt(a, w, -.025) for a in az[::2] for w in (1, .5)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(az[::2]) - 1)], mat='cloth', sharp=180)
        on_pad(q.paint('#4a2210').surface('smooth'))
    if closed:
        path = np.array([pt(a, 1) for a in az])
    else:
        path = smooth(np.array([pt(a0, w) for w in np.linspace(.1, .9, 5)] + [pt(a, 1) for a in az[1:-1]] + [pt(a1, w) for w in np.linspace(.9, .1, 5)]), 1)
    on_pad(shade(strap(path, path - PO, lip, lip * .5, closed=closed, prof=ROUND), bead, lo=.4).use('metal').surface('smooth'))
    if rivet:
        P = [pt(a, .84) for a in np.linspace(a0 + 16, a1 - 16, rivet)]
        on_pad(studs(P, [p - PO for p in P], .021).paint(PAL['navy'][2]))
    return g


# cloth arch between neck and pad, with the shoulder stripes
YP = [18, 28, 38, 46, 52, 56, 66, 70, 76, 84, 92]
yk = sheet(lambda p, a: dome(p, a, .487 - .03 * smoothstep(p, 46, 92)), YP, np.linspace(-12, 192, 35), sharp=180)
out(yk, PO)
shade(yk, 'orange', lo=.4, hi=1)
yk = crisp(yk, [None, PAL['white'][2], PAL['navy'][1]], [1 if 52 < p < 56 or 66 < p < 70 else 2 if 56 < p < 66 else 0 for p, _ in yk.uw])
on_pad(yk.surface('weave', 1.4, .6))
lame(.425, 82, 112, -164, -16, 'orange', lining=True)
lame(.452, 63, 99, -174, -6, 'white', rivet=5, lining=True)
lame(.482, 40, 82, -186, 6, 'orange')
lame(.515, .5, 47, -180, 180, 'orange', nu=48, nw=10, vee=9, flare=.04, lip=.044)
CAP = tree(m.parts[-4])
# white ring let into the cap, and the shoulder number, which reads from above
a = np.linspace(-180, 180, 49)[:-1]
on_cap = lambda x, z, l=0: drop(CAP, PO + A(*PX) * x + A(*PZ) * z, tuple(-PA), 1.5)
h = [drop(CAP, dpt(38 - 7 * math.sin(math.radians(t)), t, .56), PO - dpt(38 - 7 * math.sin(math.radians(t)), t, .56), .3) for t in a]
on_pad(shade(strap(smooth([p + n * .002 for p, n in h], 1, True), [n for _, n in h], .04, .01, closed=True), 'white', lo=.5).use('metal').surface('smooth'))
for s in SIDES:
    for grow, lift, pal in ((.017, .008, 'navy'), (0, .019, 'white')):
        on_pad(shade(eight(on_cap, s * .112, -.045, .172, .29, .046, grow, lift, .012), pal, lo=.6, hi=1).use('bone').surface('smooth'))
# three horns along the outer shell, matching the one on his nose
for t, L, r in ((-90, .27, .062), (-42, .22, .052), (-138, .22, .052)):
    p = dpt(66, t, .5)
    n = (p - PO) / np.linalg.norm(p - PO)
    u = A(0, 0, 1)
    pts = [p - n * .03, p + n * L * .45 + u * L * .06, p + n * L * .8 + u * L * .3, p + n * L * .95 + u * L * .62]
    on_pad(tube(pts, [r, r * .86, r * .5, 0], sides=12, res=4, sharp=180).grad('#e2bf93', '#fff8e8', tuple(n + u * .5)).use('bone').surface('smooth'))
    s1 = V(*n).orthogonal().normalized()
    s2 = V(*n).cross(s1)
    q = [p + n * .012 + A(*(s1 * math.cos(b) + s2 * math.sin(b))) * r * 1.05 for b in np.linspace(0, 2 * math.pi, 19)[:-1]]
    on_pad(shade(strap(q, np.array(q) - p, .042, .02, closed=True, prof=R5), 'navy', lo=.4).use('metal').surface('smooth'))

# neck roll behind the helmet
a = np.linspace(-20, 200, 25)
P = np.stack([.4 * np.cos(np.radians(a)), .03 + .36 * np.sin(np.radians(a)), 2.3 + .05 * np.sin(np.radians(a))], 1)
roll = tube(P, .08, sides=16, res=2, sharp=180)
m.add(shade(roll, 'white', lo=.4, hi=1).use('cloth').surface('smooth'), 'chest')
RT = tree(roll)
for i in range(3, 23, 3):
    d = P[i + 1] - P[i - 1]
    q, n = ring_path(RT, P[i] - d, P[i] + d, .5, 18, .2)
    m.add(shade(strap(q, n, .042, .016, closed=True, prof=R5), 'navy', lo=.4).use('metal').surface('smooth'), 'chest')

# ---------------------------------------------------------------- sleeves

ua = lambda t: SH + (EL - SH) * t
AX1, AX2 = (EL - SH) / np.linalg.norm(EL - SH), (WR - EL) / np.linalg.norm(WR - EL)
S1 = np.cross(AX1, (0, 1, 0))
S1 /= np.linalg.norm(S1)
S2 = np.cross(AX1, S1)
slv_pt = lambda a, s, up=0.0: ua(s) + (S1 * math.cos(a) * 1.05 + S2 * math.sin(a)) * (.226 + .03 * s + .005 * math.sin(a * 6 + s * 9) + up) + A(0, .02, 0)
SA, WS = np.linspace(0, 2 * math.pi, 33)[:-1], [.02, .1, .18, .26, .3, .36, .4, .47, .51, .56, .6]
g = Geo([slv_pt(a, s) for a in SA for s in WS], [(i * 11 + j, (i + 1) % 32 * 11 + j, (i + 1) % 32 * 11 + j + 1, i * 11 + j + 1) for i in range(32) for j in range(10)], mat='cloth', sharp=180)
sl = shade(out(g, ua(.3)), 'orange', lo=.35, hi=1)
sl = crisp(sl, [None, PAL['white'][2], PAL['navy'][1]], [[0, 0, 0, 1, 2, 2, 1, 0, 0, 0][j] for i in range(32) for j in range(10)]).surface('weave', 1.4, .6)
li = Geo([slv_pt(a, s, -.022) for a in SA[::2] for s in (.4, .6)], [(2 * i, 2 * ((i + 1) % 16), 2 * ((i + 1) % 16) + 1, 2 * i + 1) for i in range(16)], mat='cloth', sharp=180).paint('#7a2f08').surface('smooth')
q = np.array([slv_pt(a, .6, -.008) for a in SA])
cuff = shade(strap(q, q - ua(.6), .045, .02, closed=True, prof=ROUND), 'navy', lo=.4).surface('smooth')
slw = lambda v: [np.clip(1 - smoothstep(np.abs(v[:, 0]), .7, .9), 1e-4, 1), np.clip(smoothstep(np.abs(v[:, 0]), .7, .9), 1e-4, 1)]
for g in (sl, li, cuff):
    for s in SIDES:
        q = g.copy() if s > 0 else g.mirrored()
        q.w = ('fn', ['clav.L', 'arm1.L'] if s > 0 else ['clav.R', 'arm1.R'], slw)
        m.add(q)

# ---------------------------------------------------------------- elbow pads, wraps, gloves

fa = lambda t: EL + (WR - EL) * t
SD = {1: '.L', -1: '.R'}


def put(g, bone, s=1):
    """Add to his left arm or leg (s=1), or mirrored to the right (s=-1)."""
    g = g.copy()
    return m.add(g if s > 0 else g.mirrored(), bone[:-2] + SD[s])


def oct_plate(w, h, c, thick, bulge, res=4, rings=5):
    """Plate with cut corners, rounded."""
    o = [(-w / 2, -h / 2 + c), (-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c)]
    return plate(o, thick, bulge, rings, res, sharp=180)


P = [EL - AX1 * .13, EL - AX1 * .06, EL + (AX2 - AX1) * .012 + (0, .012, 0), EL + AX2 * .07, EL + AX2 * .14]
for s in SIDES:
    g = shade(tube(P, [.165, .18, .184, .186, .186], sides=24, res=3, cap='none', sharp=180), 'black', lo=.4, hi=1).surface('smooth')
    m.add((g if s > 0 else g.mirrored()).use('cloth'), bones=['arm1' + SD[s], 'arm2' + SD[s]], power=5)
ET = tree(g)
back = A(.12, 1, -.05)
AE = (AX1 + AX2) / 2
for off, w, h, bul, pal, b in ((-.095, .24, .13, .05, 'white', 'arm1.L'), (.095, .24, .13, .05, 'white', 'arm2.L'), (0, .27, .16, .075, 'orange', 'arm2.L')):
    g = oct_plate(w, h, .045, .035, bul, 3, 4).bend_z(.19).aim(EL + AE * off + (0, .19 if off else .205, -.01), AE, back)
    m.add(shade(g, pal, lo=.4, hi=1).use('metal').surface('smooth'), b, mirror=True)
for e, d, b in ((P[0], AX1, 'arm1.L'), (P[-1], AX2, 'arm2.L')):
    q, n = ring_path(ET, e - d * .02, e + d * .02, .5, 32, .4)
    m.add(shade(strap(q, n, .042, .018, closed=True, prof=ROUND), 'navy', lo=.4).surface('smooth'), b, mirror=True)


def wrap(t, w, thick, pal, s, lo=.45, prof=R5):
    q, n = ring_path(ARM, fa(t - .05), fa(t + .05), .5, 24, .5)
    put(shade(strap(q, n, w, thick, closed=True, prof=prof), pal, lo=lo, hi=1).surface('smooth'), 'arm2.L', s)


WIDE = [(-1, -.4), (-.97, .5), (-.85, 1), (.85, 1), (.97, .5), (1, -.4)]
for t in (.46, .56, .66):  # clean wraps on his right forearm
    wrap(t, .062, .02, 'white', -1)
wrap(.55, .15, .02, 'orange', 1, prof=WIDE)  # play card on his left
wrap(.42, .034, .026, 'navy', 1)
wrap(.68, .034, .026, 'navy', 1)
c, n0 = drop(ARM, fa(.55) + (0, -.05, .5), (0, .1, -1))
card = lambda g, col, up=0: m.add(g.bend_z(.24).aim(c + n0 * (.03 + up), (0, -1, 0), n0).paint(col).use('cloth').surface('smooth'), 'arm2.L')
card(oct_plate(.17, .13, .02, .014, .006, 3, 2), PAL['white'][2])
card(cat([strap([(x - .024, -.016, -.024), (x + .024, -.016, .024)], [(0, -1, 0)] * 2, .016, .006), strap([(x - .024, -.016, .024), (x + .024, -.016, -.024)], [(0, -1, 0)] * 2, .016, .006)]) if (x := -.04) else None, PAL['orange'][1])
card(ring(.022, .008, 20, 6).rot(90, 0, 0).move(.042, -.014, 0).use('cloth'), PAL['orange'][1])
for s in SIDES:
    wrap(.82, .06, .022, 'white', s)
    wrap(.92, .06, .022, 'white', s)

# gloves, built in hand space and then turned into place
hs = lambda g: (setattr(g, 'v', g.v @ HM.T + WR), g)[1]
palm = fuse([block((.2, .27, .115), (.92, .92), .035, 3).move(.125, -.005, 0), tube([(-.05, 0, 0), (.06, 0, 0)], [(.105, .085), (.125, .075)], sides=24),
             ball((.075, .07, .06), 20, 12).move(.08, -.115, -.025), ball((.08, .06, .04), 20, 12).move(.12, .06, -.05)], voxel=.018, smooth=9, tris=1000)
shade(palm, 'orange', lo=.35, hi=.95)
a = np.linspace(0, 2 * math.pi, 29)[:-1]
bits = [palm.use('cloth').surface('smooth'),
        shade(strap([(-.045, math.cos(t) * .12, math.sin(t) * .102) for t in a], [(0, math.cos(t), math.sin(t)) for t in a], .085, .02, closed=True, prof=WIDE), 'navy', lo=.45).use('metal').surface('smooth'),
        shade(oct_plate(.2, .13, .04, .03, .03).aim((.1, 0, .068), (1, 0, .04), (0, 0, 1)), 'white', 'x', lo=.45, hi=1).use('metal').surface('smooth')]
for y, z in ((-.09, .066), (0, .072), (.085, .066)):
    bits.append(shade(oct_plate(.082, .085, .026, .026, .032, 3, 3).aim((.205, y, z), (1, 0, .1), (0, 0, 1)), 'navy', 'x', lo=.45, hi=1).use('metal').surface('smooth'))
for g in bits:
    m.add(hs(g), 'hand.L', mirror=True)


def finger(p0, p1, r, bones, tape=False):
    p0, p1, u_ = A(*p0), A(*p1), A(0, 0, 1)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    mid = (p0 + p1) / 2
    loop = lambda c, k: ([c + (0, math.cos(t) * r * k, math.sin(t) * r * k) for t in np.linspace(0, 2 * math.pi, 17)[:-1]], [(0, math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]])
    add = lambda g, b: m.add(hs(g), b, mirror=True)
    add(shade(tube([p0 - d * .035, p0, (p0 + mid) / 2, mid], [r * .95, r * 1.14, r * 1.08, r * 1.1], sides=12, res=2, sharp=180), 'orange', lo=.35, hi=.95).use('cloth').surface('smooth'), bones[0])
    add(shade(strap(*loop(mid - d * .008, 1.08), .036, .016, closed=True, prof=R5), 'navy', lo=.4).use('metal').surface('smooth'), bones[0])
    add(hide(tube([mid - d * .006, mid + d * .012, (mid + p1) / 2, p1 - d * .012], [r * .9, r * 1.0, r * 1.05, r * .88], sides=12, res=2, sharp=180), lo=.4, hi=1).surface('smooth'), bones[1])
    if tape:
        add(shade(strap(*loop(mid + (p1 - mid) * .4, 1.03), .056, .013, closed=True, prof=WIDE), 'white', lo=.5).surface('smooth'), bones[1])
    nail = plate([(-r * .8, -.03), (r * .8, -.03), (r * .94, .02), (r * .5, .055), (-r * .5, .055), (-r * .94, .02)], .03, .024, 3, 2, sharp=180).bend_z(r * 1.1)
    nail.aim(p1 - d * .01 + u_ * r * .5, d - u_ * .3, u_ + d * .5)
    add(nail.grad('#c99f78', '#fff8e8', 'x').use('bone').surface('smooth'), bones[1])


for i, q in enumerate(FING):
    finger(q, A(*q) + (.27, 0, -.04), .052 - .003 * (i == 2), (f'f{i}a.L', f'f{i}b.L'), i == 1)
finger((.07, -.12, -.03), (.25, -.265, -.055), .052, ('tha.L', 'thb.L'))

# ---------------------------------------------------------------- trousers

pel = [ball((.5, .42, .27), 40, 20).move(0, .02, 1.1), ball((.3, .24, .24), 28, 18).move(0, .24, 1.12),
       tube([(0, .02, .98), (0, .02, 1.24)], [(.44, .4), (.52, .455)], sides=40, cap='flat')]
legs = [tube([(s * .27, .03, 1.12), (s * .345, .0, .96), (s * .405, -.02, .78), (s * .43, -.03, .65), (s * .435, -.02, .53)],
             [(.25, .29), (.262, .285), (.23, .24), (.195, .205), (.188, .195)], sides=32) for s in SIDES]
trs = fuse(pel + legs, voxel=.028, smooth=12, tris=4200)
v, n = trs.v, trs.normals()
trs.v = v + n * (.008 * np.sin(v[:, 2] * 46 + 7 * np.abs(v[:, 0])) * (np.exp(-((v[:, 2] - .99) / .07) ** 2) * smoothstep(np.abs(v[:, 0]), .1, .25)))[:, None]
shade(trs, 'orange', lo=.45, hi=1.0)
TRS = tree(trs)
LEGB = ['hips', 'leg1.L', 'leg1.R', 'leg2.L', 'leg2.R']


def leg_skin(v):
    h = 1 - smoothstep(np.abs(v[:, 0]), .04, .27) * smoothstep(v[:, 2], 1.16, .86)
    h = np.minimum(h, 1 - smoothstep(v[:, 2], .76, .7))
    k = smoothstep(v[:, 2], .74, .57)
    r = smoothstep(v[:, 0], -.07, .07)
    return [np.clip(q, 1e-5, 1) for q in (h, (1 - h) * (1 - k) * r, (1 - h) * (1 - k) * (1 - r), k * r, k * (1 - r))]


def on_legs(g):
    g.w = ('fn', LEGB, leg_skin)
    return m.add(g)


on_legs(cull(trs.use('cloth').surface('weave', 1.4, .6), lambda c: c[:, 2] > 1.19))
hp = lambda g: m.add(g, 'hips')
for s in SIDES:
    lax = lambda z: A(s * np.interp(z, [.5, .66, 1.12], [.44, .43, .31]), np.interp(z, [.5, .66, 1.12], [-.02, -.03, .02]), z)
    for w, c, t in ((.15, PAL['white'][2], .006), (.09, PAL['navy'][1], .013)):
        P, N = lay(TRS, [lax(z) + (s * .7, .03, 0) for z in np.linspace(1.17, .56, 18)], (-s, 0, 0), .002)
        on_legs(strap(smooth(P, 3), smooth(N, 3), w, t).paint(c).surface('smooth'))
    # thigh guard: white shell on an orange back, three dark ribs
    c, n = drop(TRS, (s * .385, -.8, .885), (0, 1, 0))
    n = n * (1, 1, .2)
    tp = lambda g: m.add(g.aim(c + n * .012, (s * -.05, .06, 1), n).surface('smooth'), 'leg1' + SD[s])
    tp(shade(oct_plate(.29, .3, .075, .025, .02, 3, 3).bend_z(.25), 'orange', lo=.4).use('bone'))
    tp(shade(oct_plate(.24, .25, .065, .055, .05, 3, 5).bend_z(.26), 'white', lo=.4).use('metal'))
    for x, h in ((-.06, .13), (0, .17), (.06, .13)):
        tp(shade(oct_plate(.036, h, .014, .025, .014, 2, 2).move(x, -.082 + abs(x) * .3, 0).bend_z(.4), 'navy', lo=.45).use('metal'))
    # knee pad: white shell, orange cup, dark bar
    c, n = drop(TRS, (s * .43, -.8, .645), (0, 1, 0))
    n = n * (1, 1, .3)
    kp = lambda g: m.add(g.aim(c + n * .02, (0, 0, 1), n).surface('smooth'), 'leg2' + SD[s])
    kp(shade(oct_plate(.29, .27, .08, .05, .03, 4, 4).bend_z(.22), 'white', lo=.35).use('metal'))
    kp(shade(oct_plate(.2, .19, .055, .05, .055, 3, 5).move(0, -.045, 0).bend_z(.24), 'orange', lo=.35).use('bone'))
    kp(shade(oct_plate(.05, .13, .018, .03, .016, 3, 3).move(0, -.108, 0), 'navy', lo=.45).use('metal'))
    q, n = ring_path(TRS, (s * .435, -.02, .56), (s * .435, -.02, .52), .5, 32, .5)  # cuff under the knee
    m.add(shade(strap(q, n, .06, .024, closed=True, prof=ROUND), 'orange', lo=.4).surface('smooth'), 'leg2' + SD[s])

# belt
a = np.linspace(0, 360, 49)[:-1]


def waist(t, z):
    d = A(math.cos(math.radians(t)), math.sin(math.radians(t)), 0)
    h, _ = drop(TRS, d * .9 + (0, 0, z), -d, 0)
    c = A(*[float(x) for x in torso(t, z, .012)])
    return h if np.linalg.norm(h[:2]) > np.linalg.norm(c[:2]) else c


P = smooth([waist(t, 1.205) for t in a], 4, True)
N = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a)), a * 0 + .08], 1)
hp(shade(strap(P - (0, 0, .035), N, .14, .016, closed=True, prof=WIDE), 'orange', lo=.4).surface('smooth'))
hp(shade(strap(P, N, .08, .034, closed=True, prof=WIDE), 'black', lo=.45).surface('smooth'))
for t in (-140, -40, 20, 70, 110, 160):
    i = np.argmin(np.abs((a - t + 180) % 360 - 180))
    hp(shade(strap([P[i] + (0, 0, z) + N[i] * u for z, u in ((-.085, .012), (-.05, .038), (0, .04), (.05, .038), (.07, .012))], [N[i]] * 5, .05, .014), 'white', lo=.5).surface('smooth'))
i = np.argmin(np.abs(a - 270))
bp = P[i] + (0, -.075, -.03)
hp(shade(oct_plate(.3, .17, .05, .03, .02, 4, 4).move(*bp), 'navy', lo=.45, hi=1).use('metal').surface('smooth'))
BVB = tree(m.parts[-1])
bo = np.array(oct_plate(.25, .12, .035, .01, .01, 4, 1).v[1:33])[:, [0, 2]]
hp(strap([bp + (x, -.03, z) for x, z in bo], [(0, -1, 0)] * 32, .018, .012, closed=True, prof=ROUND).paint(PAL['navy'][2]).use('metal').surface('smooth'))
badge(lambda x, z: drop(BVB, bp + (x + .015, -.3, z), (0, 1, 0), 0), .48, hp, base=None, top='orange', lift=.004, step=.02)

# ---------------------------------------------------------------- socks and cleats

bulge = lambda z: np.sin(np.pi * np.clip((z - .2) / .34, 0, 1) ** .8)
zs = [.17, .2, .235, .27, .305, .34, .375, .41, .445, .48, .515, .54]
cols = [0, 0, 0, 1, 1, 2, 2, 1, 1, 0, 0]  # orange, white, dark hoops
u0 = np.linspace(0, 2 * math.pi, 33)[:-1]
g = sheet(lambda u, w: (.45 - .014 * (w - .2) / .34 + (.138 + .05 * bulge(w)) * np.cos(u), .05 - .055 * (w - .2) / .34 + .03 * np.sin(np.pi * np.clip((w - .2) / .34, 0, 1)) + (.148 + .052 * bulge(w)) * np.sin(u), w),
          u0, zs, wrap=True, sharp=180)
out(g, (.44, .03, .36))
m.add(crisp(g, [PAL['orange'][1], PAL['white'][2], PAL['navy'][1]], [cols[j] for i in range(32) for j in range(11)]).surface('weave', 1.2, .4), 'leg2.L', mirror=True)

FO = [(-.15, .2), (-.175, .06), (-.165, -.08), (-.2, -.2), (-.215, -.31), (-.17, -.39), (-.11, -.385), (-.075, -.43), (0, -.45), (.075, -.43), (.11, -.385), (.17, -.39), (.215, -.31), (.2, -.2), (.165, -.08), (.175, .06), (.15, .2), (.07, .255), (-.07, .255)]
SOLEZ, FX = .075, .45
fsk = lambda v: [np.clip(smoothstep(v[:, 1], -.29, -.15), 1e-4, 1), np.clip(1 - smoothstep(v[:, 1], -.29, -.15), 1e-4, 1)]


def ft(g):
    for s in SIDES:
        q = g.copy() if s > 0 else g.mirrored()
        q.w = ('fn', ['foot' + SD[s], 'toe' + SD[s]], fsk)
        m.add(q)


so = spline(np.vstack([FO, FO[:1]]), 3)[:-1]
for z0, z1, gr, pal in ((SOLEZ - .012, SOLEZ + .022, 1.04, 'black'), (SOLEZ + .02, SOLEZ + .042, 1.02, 'navy'), (SOLEZ + .038, SOLEZ + .078, .99, 'white')):
    ys, K = so * gr, len(so)
    rings = [np.stack([ys[:, 0] * q + FX, ys[:, 1] * q, np.full(K, z)], 1) for q, z in ((.96, z0), (1, z0 + .006), (1, z1 - .006), (.95, z1))]
    f = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(3) for j in range(K)]
    pairs = [(j, K - 6 - j) for j in range(-2, K // 2 - 3)]
    for l_ in (0, 3):
        for (a0, b0), (a1, b1) in zip(pairs[:-1], pairs[1:]):
            f.append(tuple(l_ * K + k % K for k in (a0, a1, b1, b0)))
    ft(shade(out(Geo(np.vstack(rings), f, mat='cloth', sharp=60), (FX, -.1, (z0 + z1) / 2)), pal, lo=.5, hi=1).surface('smooth'))
upg = fuse([tube([(FX, .16, .15), (FX, .02, .18), (FX, -.14, .165), (FX, -.27, .145)], [(.15, .1), (.165, .125), (.185, .105), (.195, .075)], sides=28),
            tube([(FX, .06, .16), (FX, .05, .3)], [(.16, .165), (.155, .165)], sides=28), ball((.13, .1, .1), 24, 16).move(FX, .15, .17)], voxel=.021, smooth=9, tris=1200)
shade(upg, 'white', lo=.45, hi=1)
UP = tree(upg)
ft(upg.use('cloth').surface('smooth'))
q, n = ring_path(UP, (FX, .05, .27), (FX, .05, .31), .6, 26, .4)
ft(shade(strap(q, n, .07, .036, closed=True, prof=ROUND), 'orange', lo=.45).surface('smooth'))
P, N = lay(UP, [(FX + .5 * math.cos(t), .06 + .5 * math.sin(t), .165) for t in np.linspace(-.25, math.pi + .25, 25)], ('axis', (FX, .06, 0), (FX, .06, 1)), .001)
ft(shade(strap(smooth(P, 2), smooth(N, 2), .11, .012, prof=WIDE), 'orange', lo=.45).surface('smooth'))  # heel counter
for sd in SIDES:
    for y, c in ((-.05, 'navy'), (-.115, 'orange')):
        P, N = lay(UP, [(FX + sd * .5, y + .04, .25), (FX + sd * .5, y, .19), (FX + sd * .5, y - .05, .12)], (-sd, 0, 0), .001, 6)
        ft(strap(P, N, .038, .009).paint(PAL[c][1]).surface('smooth'))
for i in range(4):  # laces
    y = -.31 + .045 * i
    P, N = lay(UP, [(FX - .085, y, .6), (FX - .045, y, .6), (FX, y, .6), (FX + .045, y, .6), (FX + .085, y, .6)], (0, .25, -1), .004, 3)
    ft(strap(P, N, .028, .017, prof=R5).paint(PAL['navy'][1]).surface('smooth'))
P, N = lay(UP, [(FX - .5 * math.cos(t), -.275 - .015 * math.sin(t), .12 + .5 * math.sin(t)) for t in np.linspace(.1, 3.04, 23)], ('axis', (FX, -.6, .12), (FX, .2, .12)), .001)
ft(shade(strap(smooth(P, 1), N, .06, .024, prof=ROUND), 'orange', lo=.45).surface('smooth'))  # rolled edge the toes come out of
for x, w, L in ((-.125, .073, .11), (0, .086, .15), (.125, .073, .11)):  # three thick toes
    t0 = A(FX + x * .9, -.27, .145)
    ft(hide(tube([t0, t0 + (x * .25, -.07, .0), t0 + (x * .4, -L - .02, -.028)], [(w * 1.0, .064), (w * 1.06, .068), (w * .92, .05)], sides=14, res=2, sharp=180), lo=.4, hi=1).surface('smooth'))
    nl = plate([(-w * .92, -.035), (w * .92, -.035), (w * 1.02, .02), (w * .75, .066), (0, .08), (-w * .75, .066), (-w * 1.02, .02)], .045, .032, 3, 3, sharp=180).bend_z(w * 1.25)
    ft(nl.aim(t0 + (x * .46, -L - .052, -.018), (0, -.45, .9), (x * .8, -1, -.28)).grad('#fff8e8', '#c99f78', (0, .35, 1)).use('bone').surface('smooth'))
sp = [lathe([(.042, 0), (.042, .012), (.03, .02), (.0135, .064), (.0, .07)], 10, sharp=180).rot(180, 0, 0).move(FX + x, y, SOLEZ - .006)
      for x, y in ((-.15, -.3), (.15, -.3), (0, -.36), (-.13, -.16), (.13, -.16), (-.1, .13), (.1, .13))]
ft(cat(sp).paint(PAL['steel'][2]).tint(PAL['navy'][1], lambda v, n: smoothstep(v[:, 2], .04, .055)).use('metal').surface('smooth'))

# ---------------------------------------------------------------- loose gear: ball, towel, bottle, whistle

BC, BL, BR = m.bones['ball'][0], .31, .182
zc = [0, .05, .1, .15, .163, .19, .218, .235, .255, .275, .29, .3, .306]
prof = [(0, -BL)] + [(BR * (1 - (abs(x) / BL) ** 1.75) ** .82, x) for x in [-z for z in zc[:0:-1]] + zc] + [(0, BL)]
bl = lathe(prof, 28, sharp=180)
bl.p0 = bl.v.copy()
bl.paint(PAL['leather'][1]).tint('#d9803a', lambda v, n: smoothstep(-v[:, 0], -.02, .17)).tint(PAL['leather'][0], lambda v, n: smoothstep(np.abs(v[:, 2]), .22, .31) * .5)
bl = crisp(bl, [None, PAL['white'][2]], lambda c: ((np.abs(c[:, 2]) > .163) & (np.abs(c[:, 2]) < .218)).astype(int))
bone_ = lambda g: m.add(g.rot(0, 90, 0).move(*BC), 'ball')  # local z -> ball axis x, local -x -> up
rad = lambda z: BR * (1 - (min(abs(z), BL * .999) / BL) ** 1.75) ** .82
bone_(bl.use('cloth').surface('smooth'))
seams = []
for k in range(4):
    t, zz = math.radians(45 + 90 * k), np.linspace(-.295, .295, 25)
    seams.append(strap([(math.cos(t) * rad(z), math.sin(t) * rad(z), z) for z in zz], [(math.cos(t), math.sin(t), 0)] * 25, .016, .004, prof=[(-1, 0), (0, 1), (1, 0)]).paint('#5a210f'))
bone_(cat(seams).surface('smooth'))
lace = [strap([(-rad(z) - .002, 0, z) for z in np.linspace(-.125, .125, 9)], [(-1, 0, 0)] * 9, .024, .014, prof=ROUND)]
for z in np.linspace(-.1, .1, 6):
    lace.append(strap([(-math.cos(u) * rad(z) - .008, math.sin(u) * rad(z), z) for u in np.linspace(-.3, .3, 7)], [(-1, 0, 0)] * 7, .02, .015, prof=ROUND))
bone_(cat(lace).paint(PAL['white'][2]).surface('smooth'))

# towel tucked under the belt
TW = [b for b in m.bones if b.startswith('towel')]
zt = [1.27, 1.21, 1.15, 1.09, 1.03, .97, .91, .86, .825, .79, .755, .72, .685, .65, .62]
tpt = lambda x, z, up_: (-.43 - .02 * (1.2 - z) + x * (1 - .25 * smoothstep(z, 1.05, 1.22)) * .85,
                         -.42 + .3 * np.abs(x + .02) ** 1.3 - .06 * smoothstep(z, 1.25, 1.05) + .017 * np.sin(x * 38) * smoothstep(z, 1.22, .9) + up_, z)
for up_, sg in ((.0, 1), (.022, -1)):
    g = out(sheet(lambda x, z: tpt(x, z, up_), np.linspace(-.125, .125, 17), zt, sharp=180), d=(0, -sg, 0))
    g = crisp(shade(g, 'white', lo=.5, hi=1), [None, PAL['orange'][1], PAL['navy'][1]], [[0, 0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0, 1][j] for i in range(16) for j in range(14)])
    m.add(g.surface('smooth'), bones=TW, power=5)
edge = [A(*[float(k) for k in tpt(x, z, .011)]) for x, z in [(-.125, z) for z in zt] + [(x, zt[-1]) for x in np.linspace(-.125, .125, 21)[1:]] + [(.125, z) for z in zt[-2::-1]]]
m.add(tube(edge, .0135, sides=8, res=1).paint(PAL['white'][1]).use('cloth').surface('smooth'), bones=TW, power=5)

# water bottle in a holster on his left hip
bt = lathe([(.0, 0), (.066, .0), (.074, .012), (.076, .06), (.076, .125), (.076, .126), (.076, .185), (.076, .186), (.074, .2), (.058, .235), (.042, .248)], 20, sharp=180)
bt = crisp(shade(bt, 'navy', lo=.5, hi=1), [None, PAL['white'][2]], lambda c: ((c[:, 2] > .126) & (c[:, 2] < .185)).astype(int))
cap = lathe([(.05, .235), (.055, .245), (.055, .275), (.045, .287), (.026, .292), (.024, .315), (.031, .322), (.029, .345), (.018, .355), (.0, .357)], 16, sharp=180)
hol = lathe([(.0, -.014), (.08, -.012), (.09, .0), (.088, .09), (.096, .096), (.096, .112), (.086, .116), (.08, .11)], 20, sharp=180)
for g in (bt.use('bone'), cap.paint(PAL['orange'][1]).use('bone'), shade(hol, 'black', lo=.45).use('cloth')):
    hp(g.surface('smooth').rot(-6, 9, 20).move(.63, .13, 1.06))

# whistle on a cord
for s in SIDES:
    P, N = lay(JER, [(s * .33, -1, 2.24), (s * .22, -1, 2.17), (s * .1, -1, 2.09), (0, -1, 2.03)], (0, 1, 0), .012, 7)
    on_torso(tube(P, .0135, sides=8, res=1).paint(PAL['white'][2]).use('cloth').surface('smooth'))
m.add(tube([(0, -.58, 2.02), (0, -.595, 1.96), (0, -.6, 1.88)], .0115, sides=10).paint(PAL['white'][2]).use('cloth').surface('smooth'), 'whistle1')
wb = [lathe([(0, -.032), (.042, -.032), (.05, -.022), (.05, .022), (.042, .032), (0, .032)], 28, sharp=60).rot(0, 90, 0).move(0, -.6, 1.835),
      block((.06, .1, .036), (1, .85), .008, 2).move(0, -.675, 1.866), ring(.02, .007, 18, 8).rot(0, 90, 0).move(0, -.6, 1.89)]
m.add(shade(cat(wb), 'navy', lo=.5).use('metal').surface('smooth'), 'whistle2')
m.add(block((.04, .026, .02), 1, .004, 1).move(0, -.65, 1.879).paint('#1c1428').use('metal').surface('smooth'), 'whistle2')
# ---------------------------------------------------------------- leave out what can never be seen

def declutter(rays=26):
    """Drop faces that parts moving with them enclose on every side: undersides of rivets, hide under tape and so on."""
    k = np.arange(rays) + .5
    ph, th = np.arccos(1 - 2 * k / rays), np.pi * (1 + 5 ** .5) * k
    dirs = [Vector(q) for q in np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)]
    groups, gone = {}, 0
    for g in m.parts:
        if not g.fx:
            groups.setdefault(g.w[1][0] if g.w[0] == 'rigid' else (g.w[0], tuple(g.w[1])), []).append(g)
    for gs in groups.values():
        tr = tree(gs)
        for g in gs:
            nr, kill = g.normals(), []
            for q in g.f:
                p = g.v[list(q)]
                c = p.mean(0)
                n = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                l = np.linalg.norm(n)
                if l < 1e-12:
                    kill.append(True)
                    continue
                n = Vector(n / l)
                hid = True
                for a in (c, *(c + (p - c) * .75)):
                    o = Vector(a) + n * .0015
                    for d in dirs:
                        if d.dot(n) > .08 and tr.ray_cast(o, d, 4)[0] is None:
                            hid = False
                            break
                    if not hid:
                        break
                kill.append(hid)
            if any(kill):
                gone += sum(len(q) - 2 for q, z in zip(g.f, kill) if z)
                cull(g, lambda c: kill)
    m.parts[:] = [g for g in m.parts if len(g.f)]
    print(f'  {gone} hidden triangles left out')
# ---------------------------------------------------------------- effects

DEF, JOLT, WY = 65, 27, -1.95  # length of the defend clip, the blow in it, and where the wall stands
GOLD, AMBER, RED, CREAM, WHITE = '#ffd23d', '#ff9a1f', '#1d2850', '#fff3c0', '#ffffff'


def flat(v, f, col, al):
    """Unlit see-through geometry: one colour and one alpha for all points, or one for each."""
    v = np.asarray(v, float)
    c = np.ones((len(v), 4))
    c[:, :3] = [rgb(q)[:3] for q in col] if isinstance(col, (list, tuple)) else rgb(col)[:3]
    c[:, 3] = al
    return Geo(v, f, c, 'fx', 180)


def halo(rs, cols, als, seg=40, h=None):
    """Flat ring round the z axis, made of bands: radius, colour and alpha at each edge; h lifts the edges."""
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    n = len(rs)
    v = [(r * math.cos(t), r * math.sin(t), h[j] if h else 0) for t in a for j, r in enumerate(rs)]
    f = [(i * n + j, (i + 1) % seg * n + j, (i + 1) % seg * n + j + 1, i * n + j + 1) for i in range(seg) for j in range(n - 1)]
    return flat(v, f, list(cols) * seg, list(als) * seg)


def burst(n, R, r, c0, c1, al=1.0, seed=0, vary=.3, off=0.0):
    """Star in the XY plane: long and short rays in turn."""
    v, col = [(0, 0, off)], [c0]
    for i in range(2 * n):
        t = math.pi * i / n
        q = r if i % 2 else R * (1 if i % 4 == 0 else 1 - vary)
        v.append((q * math.cos(t), q * math.sin(t), off))
        col.append(c1 if i % 2 == 0 else c0)
    return flat(v, [(0, i + 1, (i + 1) % (2 * n) + 1) for i in range(2 * n)], col, al)


def dart(a, b, w, col, al=1.0, tail=0.0, n=(0, 0, 1)):
    """Long flat needle from a (faded) to b."""
    a, b = A(*a), A(*b)
    s = np.cross(b - a, n)
    s = s / np.linalg.norm(s) * w / 2
    k = a + (b - a) * .72
    return flat([a, k + s, b, k - s], [(0, 1, 2, 3)], col, [tail, al, al, al])


def torn(n, R, h, a0=0.0, a1=360.0, seed=0, c0='#b98a58', c1='#f7e6c4', al=.62, lean=.5, fill=.8, seg=9):
    """Dust as thin torn sheets: n low curved veils on a circle, ragged above, melting away at both ends and upwards."""
    rs = np.random.RandomState(seed)
    out = []
    for i in range(n):
        wide = math.radians((a1 - a0) / n) * fill * rs.uniform(.85, 1.25)
        mid = math.radians(a0 + (a1 - a0) * (i + .5) / n) + rs.uniform(-.1, .1)
        r, hh, ph = R * rs.uniform(.80, 1.12), h * rs.uniform(.65, 1.15), rs.uniform(0, 6)
        v, col, al_ = [], [], []
        for k in range(seg):
            t = k / (seg - 1)
            a = mid + wide * (t - .5)
            side = math.sin(math.pi * t) ** .7
            top = hh * (.35 + .65 * side) * (1 + .28 * math.sin(k * 2.3 + ph) + .16 * math.sin(k * 4.1 + ph))
            for q, e, c in ((0, .55, c0), (.30, 1, c0), (.66, .62, c1), (1, 0, c1)):
                rr = r + lean * hh * q ** 1.6 + .10 * R * math.sin(3 * t + ph)
                v.append((rr * math.cos(a), rr * math.sin(a), top * q))
                col.append(c)
                al_.append(al * e * side)
        out.append(flat(v, [(k * 4 + j, k * 4 + 4 + j, k * 4 + 5 + j, k * 4 + 1 + j) for k in range(seg - 1) for j in range(3)], col, al_))
    return out


def clod(k):
    """Lump of turf: soil below, a cap of grass with three blades on top."""
    s = 1 + .3 * math.sin(k * 2.4)
    lump = lambda r, z, c0, c1: ball(r, 10, 5).warp(lambda v: v * np.stack([1 + .16 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 3 + k)] * 2 + [np.ones(len(v))], 1)).move(0, 0, z).grad(c0, c1)
    gs = [lump((.1 * s, .085 * s, .065 * s), 0, '#5a3018', '#a8683a'), lump((.107 * s, .092 * s, .042 * s), .042 * s, '#2f8a2c', '#96dc4c')]
    gs += [tube([(x * s, y * s, .05 * s), (x * 1.5 * s, y * 1.5 * s, .1 * s), (x * 2.2 * s, y * 2.2 * s, .118 * s)], [.026 * s, .018 * s, 0], sides=5, res=1).paint('#a6e85c') for x, y in ((.035, .025), (-.04, .018), (.006, -.04))]
    return cat(gs).use('cloth').surface('smooth')


def ribbon(pts, w, col, al, place, closed=False, lift=0.0):
    """Flat mitred line in a drawing plane; place(u, v, lift) -> point."""
    p = np.asarray(pts, float)
    d = (np.roll(p, -1, 0) - p) if closed else np.diff(p, axis=0)
    d = d / np.linalg.norm(d, axis=1)[:, None]
    v = []
    for i in range(len(p)):
        a = d[i - 1] if closed or i else d[0]
        b = d[i] if closed or i < len(p) - 1 else d[-1]
        n = np.array([-(a + b)[1], (a + b)[0]])
        n /= np.linalg.norm(n)
        q = w / 2 / max(.5, n @ np.array([-a[1], a[0]]))
        v += [place(*(p[i] + n * q), lift), place(*(p[i] - n * q), lift)]
    k = len(p)
    return flat(v, [(2 * i, 2 * i + 1, 2 * ((i + 1) % k) + 1, 2 * ((i + 1) % k)) for i in range(k if closed else k - 1)], col, al)


DIG = {'0': [([(.14, 0), (.46, 0), (.6, .16), (.6, .84), (.46, 1), (.14, 1), (0, .84), (0, .16)], True)],
       '1': [([(.05, .8), (.3, 1), (.3, 0)], False), ([(.04, 0), (.56, 0)], False)],
       '2': [([(0, .8), (.14, 1), (.46, 1), (.6, .86), (.6, .66), (0, .1), (0, 0), (.62, 0)], False)],
       '3': [([(0, .84), (.14, 1), (.46, 1), (.6, .86), (.6, .64), (.46, .52), (.22, .52)], False), ([(.46, .52), (.6, .4), (.6, .15), (.46, 0), (.14, 0), (0, .16)], False)]}


def figures(txt, cu, v0, h, place, col=WHITE, edge=RED, wide=(.3, .17), haze=1):
    """Two-figure yard number, centred on cu, with a coloured edge."""
    gs, wd = [], .92 * h
    for w, c, l, al in ((wide[0] * h, edge, .0, haze), (wide[1] * h, col, .012, 1)):
        for i, ch in enumerate(txt):
            for ln, cl in DIG[ch]:
                gs.append(ribbon([(cu + (i * .86 - .73 + x) * h * .85, v0 + z * h) for x, z in ln], w, c, al, place, cl, l))
    return gs


def fx(name, head, geos, along=(0, 0, 1), parent='root'):
    head = A(*head)
    b = m.bone('fx_' + name, head, head + A(*along) / np.linalg.norm(along) * .3, parent)
    for g in geos if isinstance(geos, list) else [geos]:
        m.add(g, b, fx=True)
    return b


def pop(*frames):
    """[(frame, scale, place, turn)] -> keys; hidden before the first and after the last."""
    t = {}
    for f, sc, *r in frames:
        t[f] = dict(scale=sc, loc=r[0] if r else (0, 0, 0), rot=r[1] if len(r) > 1 else (0, 0, 0))
    a, b = min(t), max(t)
    return {a - 1: {**t[a], 'scale': .001}, **t, b + 1: {**t[b], 'scale': .001}}


def fling(f0, f1, p, v, spin=(300, 200, 0), size=1.0, g=9.8):
    """Thrown lump: place at the start, speed in m/s; bounces away into nothing when it lands."""
    fr = []
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / 30
        z = p[2] + v[2] * t - g / 2 * t * t
        fr.append((f, size * min(1, (f1 - f) / 4 + .35), (p[0] + v[0] * t, p[1] + v[1] * t, max(z, .04)), tuple((q * t + 180) % 360 - 180 for q in spin)))
        if z < .04 and t > .1:
            break
    return pop(*fr)


# --- clods and dust are solid: lit and inked like the body. They are modelled small, so that they take little of the texture,
# in a yard of their own behind him, so that nothing shades them; between uses they hide, shrunk to a point, in his pelvis.
SMALL, NEST = 2.5, {}


def lump(name, g):
    i = len(NEST)
    c = A(-1.5 + i % 4, 3 + i // 4, 0)
    b = m.bone('fx_' + name, c, c + (0, 0, .1), 'root')
    g.v = g.v / SMALL
    m.add(g.move(*c), b)
    NEST[b] = c
    return b


CL = [lump(f'clod{i}', clod(i)) for i in range(12)]
DUSTY, PALE = '#b98a58', '#f7e6c4'
fx('dust', (0, 0, 0), torn(7, .62, .34, seed=3) + torn(5, .42, .26, seed=5, al=.45) + [halo((.30, .56, .80, 1.02), (DUSTY, DUSTY, PALE, PALE), (0, .34, .42, 0), 36).move(0, 0, .02)])
fx('dust2', (0, 0, 0), torn(6, .60, .42, seed=8, c0='#cda676', c1='#fff6e2', al=.5, lean=.8))
for q in SIDES:                                                           # kicked up behind a foot
    fx('puff' + SD[q], (0, 0, 0), torn(3, .16, .30, 20, 160, 11 + q, lean=1.1) + torn(2, .30, .20, 40, 140, 14 + q, al=.45, lean=.9) + [halo((.06, .20, .32, .42), (DUSTY, DUSTY, PALE, PALE), (0, .30, .36, 0), 24).move(0, .06, .02)])
fx('ground', (0, 0, .03), [halo((.7, .8, .97, 1.0), (GOLD, GOLD, CREAM, WHITE), (0, .9, 1, 0)), halo((.5, .52, .6, .62), (RED, RED, AMBER, AMBER), (0, .95, .95, 0))])

# --- attack
sp = []
for i in range(16):
    t = math.pi * (-.12 + 1.24 * i / 15)
    x, z, k = 1.2 * math.cos(t), 1.05 + 1.0 * math.sin(t), (i * 7) % 5
    sp.append(dart((x, 1.7 - .22 * k, z), (x * .92, -.35 - .13 * k, z * .97 + .03), .05 + .012 * (i % 3), [CREAM, GOLD, GOLD, GOLD] if i % 3 else [WHITE] * 4, .95, 0, (math.cos(t), 0, math.sin(t))))
fx('speed', (0, -.4, 1.05), sp, (0, 1, 0))
fx('track', (0, .7, .02), [flat([(x - .1, .7, 0), (x + .1, .7, 0), (x + .13, -1.2, 0), (x, -1.75, 0), (x - .13, -1.2, 0)], [(0, 1, 2, 3, 4)], '#5a3a20', [0, 0, .75, .75, .75]) for x in (-.45, .46)], (0, -1, 0))
fx('shock', (0, 0, 0), [halo((.74, .82, .97, 1.0), (AMBER, GOLD, CREAM, WHITE), (0, .9, 1, 0)).rot(90, 0, 0)], (0, -1, 0))
fx('shock2', (0, 0, 0), [halo((.84, .87, .97, 1.0), (RED, RED, AMBER, GOLD), (0, .95, .95, 0)).rot(90, 0, 0)], (0, -1, 0))
rays = [dart((.5 * math.cos(t), -.1, .5 * math.sin(t)), ((1.35 + .35 * (i % 2)) * math.cos(t), -.75, (1.35 + .35 * (i % 2)) * math.sin(t)), .15, WHITE if i % 2 else GOLD, 1, 0, (0, 1, 0)) for i, t in enumerate(np.linspace(0, 2 * math.pi, 13)[:-1] + .2)]
fx('rays', (0, 0, 0), rays, (0, -1, 0))
for i in (1, 2):
    fx(f'roar{i}', (0, -1.15, 2.42), halo((.84, .88, .97, 1.0), (AMBER, GOLD, CREAM, WHITE), (0, .9, 1, 0), 40).aim((0, -1.15, 2.42), (0, -1, .35), (0, 0, 1)), (0, -1, .35))
for q in SIDES:  # snort
    d = A(q * .35, -1, -.42)
    veil = []
    for k, (turn_, len_, wide_) in enumerate(((0, .52, .15), (70, .42, .12), (130, .34, .10))):     # breath: three thin veils that open like a feather
        v, al_ = [], []
        for t in np.linspace(0, 1, 7):
            y = wide_ * t ** .8 * (1 + .25 * math.sin(5 * t + k))
            c_ = .06 * math.sin(4 * t + k) * t
            for x_, e in ((-1, 0), (-.35, 1), (.35, 1), (1, 0)):
                v.append((x_ * y, c_ + .05 * t * abs(x_), len_ * t))
                al_.append(e * .75 * min(1, 6 * t) * (1 - t) ** .8)
        veil.append(flat(v, [(a * 4 + j_, a * 4 + 4 + j_, a * 4 + 5 + j_, a * 4 + 1 + j_) for a in range(6) for j_ in range(3)], '#e6ecff', al_).rot(0, 0, turn_))
    fx('steam' + SD[q], (q * .13, -1.2, 2.33), [g.aim(A(q * .13, -1.2, 2.33), d / np.linalg.norm(d), (1, 0, 0)) for g in veil], d, 'head')

# --- defend: a field stood on end
wall = lambda x, z, up=0.0: (x, WY + .13 * x * x - up, z)
turf = lambda u, v, up=0.0: (-u, WY - .12 + .13 * u * u - v, .03 + up)
WX, XS = 2.05, np.linspace(-2.05, 2.05, 21)


def pane(z0, z1, c0, c1, a0, a1):
    v = [wall(x, z, -.01) for x in XS for z in (z0, z1)]
    return flat(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(20)], [c0, c1] * 21, [a0, a1] * 21)


line = lambda x0, z0, x1, z1, w, c, al=1.0, up=.0, n=2: ribbon([(x0 + (x1 - x0) * k / (n - 1), z0 + (z1 - z0) * k / (n - 1)) for k in range(n)], w, c, al, wall, lift=up)
GLOWY, ROW = '#ffe27a', (0, .60, 1.28)                                    # yard lines of light on a pane as thin as breath, no higher than his shoulder
WTOP = 1.74


def lit(x0, z0, x1, z1, w, n=2, al=1.0):
    """A thin white line in a soft golden glow."""
    return [line(x0, z0, x1, z1, w * 3.6, GOLD, .22 * al, .004, n), line(x0, z0, x1, z1, w, '#fff8dc', al, .010, n)]


r1 = [pane(0, .20, GOLD, GOLD, .85, .34), pane(.20, .60, GOLD, GOLD, .20, .08)] + lit(-WX, .03, WX, .03, .055, 15) + lit(-WX, .20, WX, .20, .022, 15, .9)
for x in np.linspace(-1.8, 1.8, 7):
    r1 += lit(x, .20, x, .60, .022)
r1 += [line(x - .05, z, x + .05, z, .022, '#fff8dc', .8, .01) for x in np.linspace(-1.5, 1.5, 6) for z in (.33, .47)]
r2 = [pane(.60, 1.28, GOLD, GOLD, .08, .08)] + lit(-WX, .60, WX, .60, .022, 15)
for t, x in (('10', -1.25), ('20', 0), ('30', 1.25)):
    r2 += figures(t, x, .73, .42, lambda u, v, up=0: wall(u, v, .012 + up), '#fffbe8', GLOWY, (.17, .085), .38)
r2 += [flat([wall(x - .06 * q, .88, .02), wall(x + .06 * q, .94, .02), wall(x - .06 * q, 1.0, .02)], [(0, 1, 2)], '#fff8dc', .9) for x, q in ((-.63, 1), (.63, -1), (-1.88, -1), (1.88, 1))]
r3 = [pane(1.28, WTOP, GOLD, GOLD, .08, .16)] + lit(-WX, 1.28, WX, 1.28, .022, 15) + lit(-WX, WTOP, WX, WTOP, .034, 15)
for x in np.linspace(-1.68, 1.68, 7):
    r3.append(ribbon([(x - .15, 1.42), (x, 1.55), (x + .15, 1.42)], .032, GLOWY, .85, wall, lift=.012))
for i, (r, z) in enumerate(zip((r1, r2, r3), ROW)):
    fx(f'row{i + 1}', (0, WY, z), r)
posts = []
for q in SIDES:
    x, y, _ = wall(q * (WX + .07), 0)
    c = tube([(x, y, 0), (x, y, WTOP + .10)], .036, sides=10, res=6, cap='flat')
    g = flat(c.v, c.f, WHITE, 1)
    g.col[:, :3] = np.where((np.floor(c.v[:, 2] / .245).astype(int) % 2 == 0)[:, None], rgb(RED)[:3], rgb(GOLD)[:3])
    b_ = ball(.065, 12, 8).move(x, y, WTOP + .13)
    posts += [g, flat(b_.v, b_.f, CREAM, 1)]
fx('posts', (0, WY, 0), posts)
fl = [ribbon([(u, 0) for u in np.linspace(-2.2, 2.2, 15)], .06, WHITE, 1, turf), ribbon([(u, 1.05) for u in np.linspace(-2.3, 2.3, 15)], .03, GOLD, .9, turf)]
fl.insert(0, flat([turf(u, v, -.01) for u in np.linspace(-2.25, 2.25, 15) for v in (0, 1.05)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(14)], [GOLD, GOLD] * 15, [.42, .06] * 15))
for t, u in (('30', 1.3), ('20', 0), ('10', -1.3)):
    fl += figures(t, -u, .28, .44, turf, '#fffbe8', GLOWY, (.17, .085), .38)
fl += [ribbon([(u, .06 + k), (u, .26 + k)], .03, WHITE, 1, turf, lift=.004) for u in (-2.0, -.65, .65, 2.0) for k in (0, .72)]
fx('field', (0, WY - .12, .03), fl, (0, -1, 0))
fx('star', (0, 0, 0), [burst(10, 1.55, .62, AMBER, '#ff5a1c', .95, off=-.02), burst(10, 1.2, .5, GOLD, GOLD, 1).rot(0, 0, 9), burst(8, .72, .32, WHITE, CREAM, 1, off=.02),
                       burst(8, 1.3, .5, AMBER, '#ff5a1c', .95, off=-.02).rot(90, 0, 11), burst(8, 1.0, .42, GOLD, GOLD, 1).rot(90, 0, 0), burst(6, .6, .28, WHITE, CREAM, 1, off=.02).rot(90, 0, 0)])
fx('ripple', (0, 0, 0), [halo((.78, .84, .97, 1.0), (GOLD, CREAM, WHITE, WHITE), (0, .9, 1, 0), 40).rot(90, 0, 0), halo((.44, .46, .56, .58), (RED, RED, AMBER, AMBER), (0, 1, 1, 0), 32).rot(90, 0, 0)], (0, -1, 0))
for i in (1, 2):
    fx(f'beat{i}', (-.05, -.82, 1.78), [halo((.72, .78, .96, 1.0), (AMBER, GOLD, CREAM, WHITE), (0, .9, 1, 0), 36).aim((-.05, -.82, 1.78), (0, -1, .55), (0, 0, 1)), *([burst(8, .5, .2, WHITE, GOLD, 1).aim((-.05, -.82, 1.78), (0, -1, .55), (0, 0, 1))] if i == 1 else [])], (0, -1, .55), 'chest')

IDLE_FX = {}
for q in SIDES:  # two snorts
    IDLE_FX['fx_steam' + SD[q]] = {**pop((46, .35), (49, .9), (54, 1.15, (q * .05, -.2, -.02)), (58, .5, (q * .09, -.34, .05))), **pop((78, .35), (81, .8), (85, 1.0, (q * .05, -.18, -.02)), (88, .4, (q * .08, -.3, .04)))}
IDLE_FX['fx_clod0'] = fling(60, 78, (-.56, .45, .05), (-.3, 1.5, 2.2), (260, 90, 0), .75)
IDLE_FX['fx_clod3'] = fling(61, 78, (-.62, .45, .05), (-.7, 1.1, 1.8), (-240, 60, 0), .6)
IDLE_FX['fx_clod1'] = fling(72, 88, (-.56, .45, .05), (.1, 1.6, 2.1), (240, -90, 0), .7)
IDLE_FX['fx_puffR'] = {**pop((60, .25, (-.56, .4, 0)), (64, .7, (-.58, .62, 0)), (68, .45, (-.6, .8, .06))), **pop((72, .25, (-.56, .4, 0)), (76, .65, (-.58, .62, 0)), (80, .4, (-.6, .8, .06)))}

TIP = (0, -3.62, 1.12)  # where the horn lands at the hit
up = lambda p, *d: tuple(np.add(p, d))
ATT_FX = {'fx_steam' + SD[q]: {**pop((11, .4), (14, 1.1), (18, 1.35, (q * .06, -.2, -.04)), (21, .5, (q * .1, -.32, .02))), **pop((23, .5), (25, 1.2), (28, .5, (q * .1, -.2, 0)))} for q in SIDES}
for i, (x, v) in enumerate(((-.3, 3.4), (.35, 3.0), (-.8, 2.6), (.1, 4.0))):  # scraped back by the pawing foot
    ATT_FX[CL[i]] = fling(16 + i % 2, 30, (-.5, .55, .06), (x, 2.0 + .3 * i, v), (320, 120 * x, 0), .85)
    ATT_FX[CL[i + 4]] = fling(23 + i % 2, 40, (-.5, .6, .06), (-x, 2.4 + .3 * i, v * 1.05), (-330, 140 * x, 0), 1.0)
for i in range(8):  # torn out by the charge
    t = 2 * math.pi * i / 8 + .25
    c = CL[i] if i < 4 else CL[i + 4]
    ATT_FX[c] = {**ATT_FX.get(c, {}), **fling(31 + i % 2, 52, (.25 * math.cos(t), -3.0 + .25 * math.sin(t), .12), (2.1 * math.cos(t), 1.5 * math.sin(t) - .6, 4.4 + .8 * (i % 3)), (300, 260 * math.cos(t), 0), 1.35)}
for i in range(4):  # knocked up by the spiked ball
    t = 2 * math.pi * i / 4 + .5
    ATT_FX[CL[i + 4]].update(fling(57, 74, (-.5, -1.3, .1), (1.5 * math.cos(t), 1.4 * math.sin(t), 3.2 + .4 * (i % 2)), (280, 200 * math.cos(t), 0), .85))
ATT_FX.update({
    'fx_puffR': {**pop((16, .3, (-.5, .5, 0)), (20, 1.0, (-.52, .85, 0)), (22, .7, (-.52, 1.0, .06))), **pop((24, .3, (-.5, .55, 0)), (28, 1.35, (-.52, .95, 0)), (33, 1.0, (-.52, 1.2, .08)), (36, .5, (-.52, 1.3, .16)))},
    'fx_puffL': pop((27, .3, (.5, -.2, 0)), (31, 1.25, (.52, .05, 0)), (36, .9, (.54, .3, .1)), (39, .4, (.54, .4, .16))),
    'fx_track': pop((26, (1, .05, 1)), (30, (1, .7, 1)), (32, (1, 1, 1)), (44, (1, 1, 1)), (49, (.05, 1, 1))),
    'fx_speed': pop((26, (.9, .1, .9), (0, .5, 0)), (28, (1, .8, 1), (0, .1, 0)), (30, (1, 1.15, 1), (0, -.7, 0)), (33, (1.05, 1, 1.05), (0, -1.2, 0)), (37, (1.12, .15, 1.12), (0, -1.3, 0))),
    'fx_star': {**pop((30, .25, TIP), (31, .95, TIP), (32, 1.2, TIP, (0, 0, 6)), (35, 1.12, TIP, (0, 0, 12)), (38, .7, TIP, (0, 0, 18)), (39, .3, TIP, (0, 0, 20))), **pop((56, .15, (-.5, -1.3, .1)), (57, .5, (-.5, -1.3, .14)), (59, .56, (-.5, -1.3, .14), (0, 0, 14)), (62, .2, (-.5, -1.3, .14), (0, 0, 24)))},
    'fx_shock': pop((31, .4, TIP), (33, 1.25, up(TIP, 0, -.05, 0)), (36, 1.75, up(TIP, 0, -.1, 0)), (39, 1.95, up(TIP, 0, -.12, 0)), (40, (2.0, 2, .1), up(TIP, 0, -.12, 0))),
    'fx_shock2': pop((32, .3, up(TIP, 0, -.3, 0)), (35, 1.0, up(TIP, 0, -.5, 0)), (39, 1.35, up(TIP, 0, -.7, 0)), (41, (1.4, 1, .1), up(TIP, 0, -.7, 0))),
    'fx_rays': pop((31, .5, TIP), (32, 1.15, up(TIP, 0, -.1, 0)), (35, 1.45, up(TIP, 0, -.45, 0)), (37, (1.6, .2, 1.6), up(TIP, 0, -.8, 0))),
    'fx_ground': {**pop((31, .5, (0, -3.0, 0)), (34, 1.7, (0, -3.0, 0)), (39, 2.35, (0, -3.0, 0)), (41, 2.5, (0, -3.0, -.02))), **pop((57, .25, (-.5, -1.3, 0)), (60, .85, (-.5, -1.3, 0)), (64, 1.15, (-.5, -1.3, 0)))},
    'fx_dust': {**pop((32, .5, (0, -3.0, 0)), (36, 1.75, (0, -3.0, 0), (0, 0, 12)), (41, 2.1, (0, -3.0, .05), (0, 0, 20)), (45, 1.75, (0, -3.0, .06), (0, 0, 34)), (49, .85, (0, -3.0, .1), (0, 0, 62)), (52, .15, (0, -3.0, .16), (0, 0, 90))),
                **pop((57, .3, (-.5, -1.3, 0)), (61, .8, (-.5, -1.3, 0), (0, 0, 14)), (65, .6, (-.5, -1.3, .03), (0, 0, 32)), (69, .12, (-.5, -1.3, .08), (0, 0, 60)))},
    'fx_dust2': pop((33, .4, (0, -3.0, .05)), (37, 1.15, (0, -3.0, .16), (0, 0, -14)), (41, 1.45, (0, -3.0, .28), (0, 0, -24)), (45, 1.05, (0, -3.0, .3), (0, 0, -42)), (49, .3, (0, -3.0, .24), (0, 0, -74)), (50, .12, (0, -3.0, .2), (0, 0, -82))),
    'fx_roar1': pop((61, .3), (64, .75, (0, -.35, .12)), (67, 1.1, (0, -.7, .24)), (68, (1.15, 1, .1), (0, -.75, .26))),
    'fx_roar2': pop((64, .3), (67, .75, (0, -.35, .12)), (70, 1.1, (0, -.7, .24)), (71, (1.15, 1, .1), (0, -.75, .26))),
})

SHV = [(JOLT, 0), (30, .24), (40, .24), (43, .34), (45, -.1), (48, -1.0), (50, -1.35)]  # how far the wall is pushed
DEF_FX = {}
for i, f in enumerate((9, 11, 13)):  # row on row, then a bend under the blow, then he shoves it away
    DEF_FX[f'fx_row{i + 1}'] = pop((f, (1, .05, 1)), (f + 2, (1, 1.12, 1)), (f + 4, 1), *[(q, (1, 1, 1) if q not in (30, 45) else (1.05, .95 if q == 30 else 1.04, 1), (0, d, 0)) for q, d in SHV[:-2]],
                                   (47 + i % 2, (1.12, .8, 1), (0, -.7, -.0)), (50, (1.2, .04, 1), (0, -1.35, -ROW[i] * .98)))
DEF_FX.update({
    'fx_posts': pop((8, (1, .05, 1)), (12, (1, 1.08, 1)), (14, 1), *[(q, 1, (0, d, 0)) for q, d in SHV[:-2]], (47, (1.12, .8, 1), (0, -.7, 0)), (50, (1.2, .04, 1), (0, -1.35, 0))),
    'fx_field': pop((9, (.6, .06, 1)), (13, (1, 1.05, 1)), (15, 1), *[(q, 1, (0, d, 0)) for q, d in SHV[:-2]], (48, (1.12, 1, 1), (0, -.9, 0)), (50, (1.18, .05, 1), (0, -1.35, 0))),
    'fx_ripple': {**pop((JOLT, .3, (0, WY - .1, 1.2)), (29, .95, (0, WY + .1, 1.2)), (32, 1.45, (0, WY + .1, 1.2)), (34, (1.6, 1, .1), (0, WY + .1, 1.2))), **pop((45, .4, (0, WY - .3, 1.25)), (47, 1.1, (0, WY - 1.0, 1.25)), (50, 1.5, (0, WY - 1.6, 1.25)))},
    'fx_star': pop((JOLT - 1, .15, (0, WY - .15, 1.2)), (JOLT, .42, (0, WY - .15, 1.2)), (29, .50, (0, WY - .05, 1.2), (0, 0, 8)), (31, .34, (0, WY + .02, 1.2), (0, 0, 16)), (33, .10, (0, WY + .02, 1.2), (0, 0, 20))),
    'fx_ground': {**pop((11, .3, (-.8, .0, 0)), (14, .8, (-.8, .0, 0)), (17, .95, (-.8, .0, 0))), **pop((28, .7, (0, WY + .1, 0)), (31, 1.7, (0, WY + .2, 0)), (35, 2.2, (0, WY + .2, 0)))},
    'fx_dust': pop((12, .3, (-.8, 0, 0)), (15, .75, (-.8, 0, 0), (0, 0, 14)), (19, .6, (-.8, 0, .03), (0, 0, 32)), (23, .12, (-.8, 0, .08), (0, 0, 60))),
    'fx_puffL': pop((28, .4, (.78, .0, 0)), (32, 1.25, (.8, .2, 0)), (37, 1.0, (.82, .42, .06)), (40, .4, (.82, .5, .14))),
    'fx_puffR': pop((28, .4, (-.8, .45, 0)), (32, 1.25, (-.82, .65, 0)), (37, 1.0, (-.84, .87, .06)), (40, .4, (-.84, .95, .14))),
    'fx_beat1': {**pop((53, .3), (55, .7, (0, -.15, .06)), (57, .85, (0, -.3, .12))), **pop((59, .3), (61, .75, (0, -.15, .06)), (63, .9, (0, -.3, .12)))},
    'fx_beat2': {**pop((54, .3), (56, .75, (0, -.25, .1)), (58, 1.1, (0, -.5, .2))), **pop((60, .3), (62, .8, (0, -.25, .1)), (64, 1.2, (0, -.5, .2)))},
})
for q in SIDES:
    DEF_FX['fx_steam' + SD[q]] = pop((44, .4), (46, 1.2), (50, 1.4, (q * .06, -.2, -.02)), (53, .5, (q * .1, -.3, .03)))


def solid(t, hips):
    """Real scale and place for the clods and dust, and the pelvis as their hiding place all through the clip."""
    out_, hf = {b: v for b, v in t.items() if b not in NEST}, sorted(hips)
    home = lambda f: A(0, .12, .98) + pchip(f, hf, [hips[q][3:] for q in hf])
    for b, c in NEST.items():
        fr = {f: dict(v, scale=tuple(np.multiply(v['scale'], SMALL)) if np.ndim(v['scale']) else v['scale'] * SMALL, loc=tuple(v['loc'] - c)) for f, v in t.get(b, {}).items() if np.max(v['scale']) > .01}
        seen = set(fr)
        for f in range(hf[-1] + 1):
            last = [q for q in t.get(b, {}) if q <= f]
            if (f in hips or f + 1 in seen or f - 1 in seen) and not (last and max(last) in seen):
                fr[f] = dict(scale=.001, loc=tuple(home(f) - c), rot=(0, 0, 0))
        out_[b] = fr
    return out_
# ---------------------------------------------------------------- animation

m.hang = [dict(bones=TW, thigh=.3, spring=.01, limit=75), dict(bones=['whistle1', 'whistle2'], spring=.06, limit=50),
          dict(bones=TAIL, spring=.09, gravity=.3, limit=45), dict(bones=['ear.L'], spring=.25, gravity=0, limit=30), dict(bones=['ear.R'], spring=.25, gravity=0, limit=30),
          dict(bones=['belly'], spring=.2, gravity=0, limit=9, damp=.97)]
m.stance({'hips': dict(loc=(0, .1, -.12), rot=(8, 0, 0)), 'spine': (4, 0, 0), 'chest': (6, 0, 0), 'neck': (-6, 0, 0), 'head': (-6, 0, 0), 'jaw': (9, 0, 0),
          **both('clav', 0, 4, -4)})
m.ik('body', ('body',))


def keys(*tables):
    """{bone: {frame: value}} tables -> {frame: {bone: value}}; three numbers are a rotation, six are a rotation and a place."""
    K = {}
    for t in tables:
        for b, fr in t.items():
            for f, v in fr.items():
                K.setdefault(f, {})[b] = dict(rot=v[:3], loc=v[3:]) if isinstance(v, tuple) and len(v) == 6 else v
    return K


def hold(side, times):
    """Fingers of one hand: {frame: 0 flat .. 1 fist}."""
    s, t = SD[side], {}
    for i in range(3):
        t[f'f{i}a{s}'] = {f: (0, side * 72 * a, side * (6 - 6 * i) * (1 - a)) for f, a in times.items()}
        t[f'f{i}b{s}'] = {f: (0, side * 88 * a, 0) for f, a in times.items()}
    t['tha' + s] = {f: (side * 0 - 25 * a, side * 30 * a, side * 28 * a) for f, a in times.items()}
    t['thb' + s] = {f: (0, side * 20 * a, side * 45 * a) for f, a in times.items()}
    return t


# ball in the crook of his left arm, in the hand's own rest space
TUCK = ('hand.L', tuple(hnd(-.1, .0, -.27)), tuple(HX), (0, 0, 1))
GRIP = ('hand.R', tuple(hnd(.13, .0, -.24) * (-1, 1, 1)), (0, 1, 0), (0, 0, 1))
FEET = {'foot.L': (.56, -.14, 0, 0, 16), 'foot.R': (-.56, .14, 0, 0, -20)}
HL = ('chest', (.62, -.64, 1.36), (-.45, -.85, .2), (-.2, .15, .97), (.8, .5, -.3))
HR_ = ('chest', (-1.02, -.55, 1.42), (.25, -.95, .15), (.75, -.2, -.6), (-.9, .5, -.35))
ENDS = {'foot.L': FEET['foot.L'], 'foot.R': FEET['foot.R'], 'hand.L': HL, 'hand.R': HR_, 'ball': TUCK}


def track(clip, L, **t):
    """Targets of a clip; every one starts and ends in the stance."""
    m.tracks[clip] = {k: {0: e, L: e, **t.get(k.replace('.', '_'), {})} for k, e in ENDS.items()}


CURL = {**{k: v[0] for k, v in hold(1, {0: .28}).items()}, **{k: v[0] for k, v in hold(-1, {0: .45}).items()}}
m._stance.update({k: {'rot': v} for k, v in CURL.items()})
fist = lambda side, t: {k: {f: tuple(np.subtract(q, CURL[k])) for f, q in v.items()} for k, v in hold(side, t).items()}

# ------------ idle: heavy breath, shoulders roll, he pops the ball up and catches it, then paws the turf

IDLE = 90
breath = lambda a, b: {f: a if (f // 22) % 2 else b for f in range(0, IDLE + 1, 22) if f < 88}
toss = lambda x, y, z: ('chest', (x, y, z), HL[2], HL[3], HL[4])
track('idle', IDLE,
      foot_R={50: FEET['foot.R'], 54: (-.55, .0, .13, 22, -14), 58: (-.54, -.12, .0, 6, -14), 63: (-.57, .36, .0, 28, -18), 67: (-.55, .02, .12, 24, -14), 70: (-.54, -.1, .0, 6, -14), 75: (-.57, .36, .0, 28, -18),
              80: (-.56, .24, .09, 12, -20), 84: FEET['foot.R']},
      hand_L={7: HL, 12: toss(.62, -.76, 1.26), 16: toss(.56, -.9, 1.62), 24: toss(.58, -.88, 1.4), 40: toss(.57, -.9, 1.5), 45: toss(.62, -.76, 1.22), 54: HL},
      hand_R={22: ('chest', (-1.04, -.52, 1.47), *HR_[2:]), 44: HR_, 60: ('chest', (-1.08, -.42, 1.5), *HR_[2:]), 78: HR_},
      ball={15: (*TUCK, dict(fly=1.1, spin=2, axis=(1, 0, 0))), 42: TUCK})
HIPS = {0: (0, 0, 0, 0, 0, 0), 22: (-1.5, 0, 0, 0, .01, .018), 45: (0, 0, 0, 0, 0, -.008), 56: (4, 2, -3, .05, -.02, -.03), 63: (6, 2, 3, .06, -.03, -.045), 69: (4, 2, -3, .05, -.02, -.03), 75: (6, 2, 3, .06, -.03, -.045),
               90: (0, 0, 0, 0, 0, 0)}
m.clip('idle', IDLE, keys(
    {'hips': HIPS,
     'spine': {0: (0, 0, 0), 22: (-2.5, 0, 0), 45: (1, 0, 0), 66: (-1, 0, 0), 90: (0, 0, 0)},
     'chest': {0: (0, 0, 0), 20: (-5, 0, 3), 45: (2, 0, 0), 63: (-1, 0, -3), 78: (2, 0, 0), 90: (0, 0, 0)},
     'neck': {0: (0, 0, 0), 22: (4, 0, 0), 45: (-1, 0, 0), 58: (5, 0, 4), 76: (6, 0, -4), 90: (0, 0, 0)},
     'head': {0: (0, 0, 0), 11: (4, 0, 9), 19: (-8, 0, 12), 28: (-12, 0, 13), 38: (-2, 0, 13), 44: (7, 0, 10), 52: (0, 0, 0), 58: (8, 3, 0), 64: (12, 0, 0), 70: (8, -3, 0), 76: (12, 0, 0), 90: (0, 0, 0)},
     'jaw': {0: (0, 0, 0), 14: (-5, 0, 0), 26: (4, 0, 0), 34: (8, 0, 0), 46: (0, 0, 0), 60: (-6, 0, 0), 70: (5, 0, 0), 90: (0, 0, 0)},
     'clav.L': {0: (0, 0, 0), 12: (0, 3, -3), 20: (0, -9, 0), 34: (0, -5, 4), 45: (0, 4, -3), 58: (0, -9, 5), 72: (0, 4, -4), 90: (0, 0, 0)},
     'clav.R': {0: (0, 0, 0), 14: (0, 8, -5), 28: (0, 10, 2), 42: (0, -3, 5), 62: (0, 10, -6), 76: (0, -4, 4), 90: (0, 0, 0)}},
    fist(-1, {0: .45, 24: .62, 45: .45, 62: .9, 80: .45, 90: .45}), fist(1, {0: .28, 13: .28, 17: .02, 38: .02, 43: .34, 90: .28}), solid(IDLE_FX, HIPS)), loop=True)

# ------------ attack: three-point stance, paws the turf, charges horn first, tosses, trots back, spikes the ball, roars

ATT, HIT = 75, 31
gnd = lambda x, y, z=.2: ('root', (x, y, z), (.25, -.95, -.3), (0, .3, -1), (-1, .1, -.5))
TIGHT = ('chest', (.5, -.62, 1.44), (-.7, -.7, .1), (-.2, .15, .97), (.8, .5, -.3))
track('attack', ATT,
      foot_L={4: FEET['foot.L'], 7: (.54, -.24, .07, 8, 8), 10: (.52, -.32, 0, 0, 6), 25: (.52, -.32, 0, 0, 6), 27: (.5, -.34, .02, 48, 4), 29: (.46, -1.05, .26, 24, 0), 31: (.46, -1.78, 0, -8, 4), 33: (.46, -1.8, 0, 0, 4), 38: (.46, -1.8, 0, 0, 4),
              43: (.48, -1.3, .2, 14, 6), 47: (.52, -.55, 0, 0, 10), 53: (.56, -.14, .0, 0, 16)},
      foot_R={2: FEET['foot.R'], 6: (-.52, .34, .1, 18, -8), 10: (-.5, .46, 0, 32, -6), 13: (-.5, .3, .16, 36, -6), 15: (-.5, .02, .02, 12, -6), 18: (-.5, .62, .0, 46, -6), 20: (-.5, .34, .18, 38, -6), 22: (-.5, .02, .02, 12, -6),
              25: (-.5, .6, .0, 46, -6), 26: (-.48, .4, .16, 52, -4), 28: (-.44, -.52, .16, 24, 0), 30: (-.44, -.62, 0, 24, -4), 32: (-.46, -.62, 0, 52, -8), 37: (-.46, -.7, 0, 50, -8), 41: (-.48, -.7, .0, 26, -10),
              45: (-.52, -.35, .18, 12, -14), 49: (-.6, .12, 0, 0, -18)},
      hand_L={8: TIGHT, 38: TIGHT, 43: ('chest', (.42, -.78, 1.7), (-.8, -.5, .3), (-.3, .3, .9), (.9, .2, -.4)), 47: ('chest', (.3, -.82, 1.86), (-.8, -.5, .3), (-.4, .3, .9), (.9, .2, -.4)),
              53: ('chest', (1.05, -.55, 1.7), (.4, -.9, .1), (0, 0, -1), (.8, .5, -.3)), 57: ('chest', (.95, .1, 1.5), (.7, -.6, .2), (-.3, -.2, -1), (.9, .4, -.2)),
              62: ('chest', (1.3, -.42, 2.2), (.35, -.5, .8), (-.5, -.8, -.1), (.8, .5, -.5)), 66: ('chest', (.85, -.75, 1.6), (-.1, -.95, .2), (-.1, .1, .98), (.8, .5, -.3)), 69: ('chest', (.64, -.64, 1.3), *HL[2:])},
      hand_R={6: ('root', (-.8, -.7, .5), (.1, -1, -.4), (.2, -.1, -1), (-1, .1, -.5)), 10: gnd(-.52, -.92), 24: gnd(-.52, -.92), 27: ('chest', (-1.0, .1, 1.5), (-.2, -.4, -.9), (.9, 0, -.2), (-.6, .8, .1)),
              31: ('chest', (-1.05, .3, 1.75), (-.3, .2, -.9), (.9, 0, -.2), (-.6, .8, .3)), 36: ('chest', (-1.15, -.1, 1.6), (-.2, -.4, -.9), (.9, 0, -.2), (-.6, .8, .1)),
              43: ('chest', (-.34, -.9, 1.76), (.5, -.5, .6), (.6, .75, .1), (-.9, .2, -.5)), 47: ('chest', (-.36, -.86, 1.86), (.2, -.7, .7), (.3, .6, -.7), (-.9, .2, -.5)),
              52: ('chest', (-.98, .22, 2.86), (.1, -.35, .93), (.1, -.93, -.3), (-.9, .5, -.1)), 54: ('chest', (-.9, -.35, 2.8), (.1, -.9, .3), (.1, -.3, -.95), (-.9, .4, -.1)),
              56: ('chest', (-.52, -.88, 1.55), (.1, -.7, -.7), (.05, .5, -.85), (-.9, .4, -.1)), 58: ('chest', (-.55, -.7, 1.3), (.1, -.5, -.8), (.05, .6, -.7), (-.9, .4, -.1)),
              62: ('chest', (-1.3, -.42, 2.2), (-.35, -.5, .8), (.5, -.8, -.1), (-.8, .5, -.5)), 67: ('chest', (-1.12, -.5, 1.7), (.0, -.9, .3), (.7, -.3, -.6), (-.9, .5, -.35))},
      ball={42: TUCK, 46: GRIP, 55: (*GRIP, dict(fly=0)), 57: ('root', (-.5, -1.3, .19), (1, 0, 0), (0, 0, 1), dict(fly=1.35, spin=2, axis=(1, 0, 0))), 69: TUCK})
HIPS = {0: (0, 0, 0, 0, 0, 0), 5: (12, 0, 0, 0, .08, -.02), 10: (38, 0, 0, 0, .12, -.2), 15: (37, 0, 2, .02, .1, -.2), 18: (40, 0, -3, -.03, .06, -.23), 22: (37, 0, 2, .02, .12, -.2), 25: (34, 0, -2, 0, .3, -.27),
              28: (32, 0, 0, 0, -.5, -.08), 31: (27, 0, 0, 0, -1.42, -.12), 34: (29, 0, 0, 0, -1.56, -.14), 37: (2, 0, 0, 0, -1.4, -.04), 41: (-2, 0, 0, 0, -1.16, -.0), 45: (2, 0, 0, 0, -.6, .02), 49: (4, 0, 0, 0, -.12, -.05),
              52: (-6, 0, -6, 0, .06, .02), 56: (24, 0, 8, 0, -.16, -.14), 58: (22, 0, 8, 0, -.14, -.15), 62: (-6, 0, 0, 0, -.02, .0), 66: (-4, 0, 0, 0, 0, .02), 70: (3, 0, 0, 0, .01, -.04), 75: (0, 0, 0, 0, 0, 0)}
m.clip('attack', ATT, keys(
    {'hips': HIPS,
     'spine': {0: (0, 0, 0), 10: (10, 0, 0), 25: (8, 0, 0), 31: (3, 0, 0), 34: (5, 0, 0), 37: (-8, 0, 0), 42: (0, 0, 0), 49: (0, 0, 0), 52: (-8, 0, -10), 56: (14, 0, 12), 58: (12, 0, 10), 62: (-10, 0, 0), 67: (-8, 0, 0), 75: (0, 0, 0)},
     'chest': {0: (0, 0, 0), 10: (6, 0, 0), 18: (6, 0, -4), 25: (4, 0, 4), 31: (0, 0, 0), 34: (2, 0, 0), 37: (-14, 0, 0), 42: (2, 0, 0), 49: (0, 0, 0), 52: (-14, 0, -16), 56: (16, 0, 16), 58: (14, 0, 14), 62: (-14, 0, 0), 67: (-11, 0, 0), 75: (0, 0, 0)},
     'neck': {0: (0, 0, 0), 10: (-18, 0, 0), 22: (-18, 0, 0), 25: (-12, 0, 0), 31: (12, 0, 0), 34: (13, 0, 0), 37: (-14, 0, 0), 42: (4, 0, 0), 52: (6, 0, 6), 56: (-6, 0, -6), 62: (-12, 0, 0), 67: (-10, 0, 0), 75: (0, 0, 0)},
     'head': {0: (0, 0, 0), 10: (-20, 0, 0), 15: (-16, 4, 0), 18: (-20, -4, 0), 22: (-16, 4, 0), 25: (-4, 0, 0), 28: (10, 0, 0), 31: (18, 0, 0), 34: (20, 0, 0), 37: (-24, 0, 0), 42: (4, 0, 0), 52: (8, 0, 8), 56: (4, 0, -8), 58: (4, 0, -8),
              62: (-14, 0, 0), 64: (-13, 4, 0), 66: (-15, -4, 0), 68: (-12, 0, 0), 75: (0, 0, 0)},
     'jaw': {0: (0, 0, 0), 10: (-7, 0, 0), 26: (-7, 0, 0), 31: (14, 0, 0), 38: (12, 0, 0), 44: (0, 0, 0), 54: (-6, 0, 0), 57: (8, 0, 0), 61: (22, 0, 0), 67: (20, 0, 0), 72: (0, 0, 0)},
     'clav.L': {0: (0, 0, 0), 10: (0, -4, -12), 25: (0, -4, -10), 31: (0, -10, -10), 37: (0, -6, 6), 45: (0, 0, -10), 52: (0, 0, 4), 57: (0, 4, 14), 62: (0, -14, 6), 67: (0, -12, 6), 75: (0, 0, 0)},
     'clav.R': {0: (0, 0, 0), 10: (0, -4, 10), 25: (0, -4, 10), 31: (0, 10, -10), 37: (0, 6, -6), 45: (0, 0, 10), 52: (0, 22, -10), 56: (0, 2, 16), 62: (0, 14, -6), 67: (0, 12, -6), 75: (0, 0, 0)}},
    fist(-1, {0: .45, 7: .1, 10: .16, 24: .16, 27: 1, 38: 1, 43: .2, 46: .38, 54: .38, 56: .0, 60: .2, 64: .55, 75: .45}), fist(1, {0: .28, 40: .28, 46: .2, 52: .5, 58: .2, 63: .55, 67: .05, 75: .28}), solid(ATT_FX, HIPS)), hit=HIT)

# ------------ defend: flips the ball up, stamps, braces both palms on a rising wall of yard lines, skids under the blow,
# shoves the wall away, catches the ball without looking and beats his chest

CROSS = lambda q: ('chest', (q * -.05, -.9, 1.7 + .05 * q), (q * -.7, -.2, .69), (q * .3, .95, .1), (q * .95, -.1, -.45))
PUSH = lambda q, y, z=1.7: ('root', (q * .6, y, z), (q * .12, -.12, .98), (q * -.1, -1, -.1), (q * .95, -.1, -.55))
thump = lambda x, y, z: ('chest', (x, y, z), (.85, .1, .35), (.1, .97, -.1), (-.9, -.2, -.3))
track('defend', DEF,
      foot_L={3: FEET['foot.L'], 6: (.68, -.3, .14, 10, 16), 9: (.78, -.42, 0, 0, 20), JOLT: (.78, -.42, 0, 0, 20), 33: (.78, -.19, 0, -5, 20), 36: (.78, -.19, 0, 0, 20), 47: (.78, -.19, 0, 0, 20), 50: (.66, -.17, .1, 8, 18), 53: FEET['foot.L']},
      foot_R={5: FEET['foot.R'], 9: (-.72, .06, .34, -10, -20), 12: (-.8, .04, 0, 0, -24), JOLT: (-.8, .04, 0, 0, -24), 33: (-.8, .28, 0, -5, -24), 36: (-.8, .28, 0, 0, -24), 53: (-.8, .28, 0, 0, -24), 56: (-.66, .2, .1, 8, -22), 59: FEET['foot.R']},
      hand_L={3: ('chest', (.62, -.72, 1.2), *HL[2:]), 6: ('chest', (.62, -.86, 1.6), *HL[2:]), 10: CROSS(1), 14: PUSH(1, WY + .36), JOLT: PUSH(1, WY + .36), 30: PUSH(1, WY + .74), 35: PUSH(1, WY + .6), 39: PUSH(1, WY + .6), 42: PUSH(1, WY + .7, 1.66), 45: PUSH(1, WY + .26, 1.86),
              50: ('chest', (.6, -.74, 1.42), *HL[2:]), 53: ('chest', (.62, -.62, 1.26), *HL[2:]), 58: HL},
      hand_R={4: ('chest', (-1.0, -.45, 1.75), (.2, -.7, .7), (.6, -.6, 0), (-.9, .3, -.3)), 10: CROSS(-1), 14: PUSH(-1, WY + .36), JOLT: PUSH(-1, WY + .36), 30: PUSH(-1, WY + .74), 35: PUSH(-1, WY + .6), 39: PUSH(-1, WY + .6), 42: PUSH(-1, WY + .7, 1.66),
              45: PUSH(-1, WY + .26, 1.86), 50: thump(-.8, -.85, 1.98), 53: thump(-.33, -.72, 1.9), 56: thump(-.78, -.85, 1.98), 59: thump(-.33, -.72, 1.9), 61: thump(-.6, -.8, 1.8)},
      ball={3: TUCK, 6: (*TUCK, dict(fly=1.9, spin=3, axis=(1, 0, 0))), 50: TUCK})
HIPS = {0: (0, 0, 0, 0, 0, 0), 3: (4, 0, 0, 0, .02, -.06), 6: (-2, 0, 0, .03, .03, .02), 12: (4, 0, 0, 0, -.14, -.17), 16: (2, 0, 0, 0, -.12, -.13), 25: (3, 0, 0, 0, -.14, -.15), JOLT: (3, 0, 0, 0, -.14, -.15), 30: (-3, 0, 0, 0, .1, -.17),
              35: (4, 0, 0, 0, .04, -.18), 39: (3, 0, 0, 0, .04, -.16), 42: (2, 0, 0, 0, .2, -.18), 45: (15, 0, 0, 0, -.2, -.08), 48: (8, 0, 0, 0, -.02, -.02), 50: (-3, 0, 0, 0, .02, .0), 53: (-1, 0, 2, 0, .02, -.02), 56: (-5, 0, -2, 0, .02, .01),
              59: (-1, 0, 2, 0, .02, -.02), 65: (0, 0, 0, 0, 0, 0)}
m.clip('defend', DEF, keys(
    {'hips': HIPS,
     'spine': {0: (0, 0, 0), 6: (-4, 0, 0), 12: (3, 0, 0), JOLT: (3, 0, 0), 30: (-4, 0, 0), 35: (4, 0, 0), 42: (-3, 0, 0), 45: (6, 0, 0), 50: (-6, 0, 0), 60: (-5, 0, 0), 65: (0, 0, 0)},
     'chest': {0: (0, 0, 0), 6: (-6, 0, 0), 12: (4, 0, 0), JOLT: (3, 0, 0), 30: (-7, 0, 0), 35: (4, 0, 0), 42: (-3, 0, 0), 45: (6, 0, 0), 50: (-9, 0, -4), 53: (-3, 0, 5), 56: (-10, 0, -4), 59: (-3, 0, 5), 65: (0, 0, 0)},
     'neck': {0: (0, 0, 0), 6: (-4, 0, 0), 12: (2, 0, 0), JOLT: (2, 0, 0), 30: (10, 0, 0), 42: (2, 0, 0), 50: (-6, 0, 0), 60: (-5, 0, 0), 65: (0, 0, 0)},
     'head': {0: (0, 0, 0), 6: (-10, 0, 0), 12: (3, 0, 0), 24: (2, 0, 0), JOLT: (2, 0, 0), 30: (20, 0, 0), 35: (4, 0, 0), 42: (8, 0, 0), 45: (-6, 0, 0), 50: (-10, 0, 0), 53: (-4, 0, 0), 56: (-12, 0, 0), 59: (-4, 0, 0), 65: (0, 0, 0)},
     'jaw': {0: (0, 0, 0), 5: (6, 0, 0), 11: (-8, 0, 0), 41: (-8, 0, 0), 45: (16, 0, 0), 60: (14, 0, 0), 65: (0, 0, 0)},
     'clav.L': {0: (0, 0, 0), 6: (0, -6, 0), 12: (0, -4, -14), 30: (0, -8, -20), 45: (0, -4, -20), 52: (0, 0, 0)},
     'clav.R': {0: (0, 0, 0), 6: (0, 10, 0), 12: (0, 4, 14), 30: (0, 8, 20), 45: (0, 4, 20), 50: (0, 8, 2), 53: (0, 2, 12), 56: (0, 8, 2), 59: (0, 2, 12), 65: (0, 0, 0)}},
    fist(-1, {0: .45, 6: .2, 10: .9, 13: .05, 45: .0, 50: 1, 59: 1, 65: .45}), fist(1, {0: .28, 3: .28, 6: .0, 10: .9, 13: .05, 45: .0, 50: .28}), solid(DEF_FX, HIPS)), guard=(13, 45))

# ------------ summon: he waits in the three-point stance, breath steaming, rises, stamps the ground, spreads his arms and roars

SUM = 63
SUM_FX = {'fx_steam' + SD[q]: {**pop((5, .4), (9, 1.2), (13, 1.35, (q * .06, -.2, -.04)), (16, .5, (q * .1, -.32, .02))), **pop((37, .5), (40, 1.2), (44, .5, (q * .1, -.2, 0)))} for q in SIDES}
SUM_FX.update({
    'fx_ground': pop((27, .4, (.6, -.25, 0)), (30, 1.4, (.6, -.25, 0)), (35, 2.0, (.6, -.25, 0)), (36, 2.05, (.6, -.25, -.02))),
    'fx_dust': pop((27, .3, (.6, -.25, 0)), (31, 1.05, (.6, -.25, 0), (0, 0, 14)), (36, .95, (.6, -.25, .03), (0, 0, 32)), (42, .12, (.6, -.25, .08), (0, 0, 60))),
    'fx_puffR': pop((17, .3, (-.5, -.8, 0)), (21, 1.0, (-.55, -.65, 0)), (27, .4, (-.6, -.5, .1))),
    'fx_roar1': pop((37, .3), (40, .75, (0, -.35, .12)), (43, 1.1, (0, -.7, .24)), (44, (1.15, 1, .1), (0, -.75, .26))),
    'fx_roar2': pop((40, .3), (43, .75, (0, -.35, .12)), (46, 1.1, (0, -.7, .24)), (47, (1.15, 1, .1), (0, -.75, .26)))})
for i, (x, v) in enumerate(((.9, 3.0), (-.6, 3.4), (.2, 3.8), (1.4, 2.6))):
    SUM_FX[CL[i]] = fling(27 + i % 2, 46, (.6 + .1 * x, -.3, .08), (x, -1.0 + .4 * i, v), (300, 160 * x, 0), .9)
SPREAD = lambda q: ('chest', (q * 1.3, -.42, 2.2), (q * .35, -.5, .8), (q * -.5, -.8, -.1), (q * .8, .5, -.5))
track('summon', SUM,
      foot_L={0: (.6, -.40, 0, 0, 10), 17: (.6, -.40, 0, 0, 10), 22: (.62, -.46, .34, 8, 12), 27: (.62, -.26, 0, 0, 16), 46: (.62, -.26, 0, 0, 16), 51: (.59, -.20, .07, 8, 16), 55: FEET['foot.L']},
      foot_R={0: (-.56, .42, 0, 22, -14), 13: (-.56, .42, 0, 22, -14), 18: (-.56, .36, 0, 4, -18), 46: (-.56, .36, 0, 4, -18), 50: (-.56, .26, .06, 10, -20), 54: FEET['foot.R']},
      hand_L={0: TIGHT, 16: TIGHT, 26: ('chest', (.75, -.78, 1.5), *HL[2:]), 35: SPREAD(1), 45: SPREAD(1), 53: ('chest', (.85, -.75, 1.6), *HL[2:])},
      hand_R={0: gnd(-.52, -.92), 12: gnd(-.52, -.92), 20: ('chest', (-1.0, -.6, 1.3), (.1, -.9, -.4), (.6, -.2, -.8), (-.9, .5, -.3)), 26: ('chest', (-1.08, -.55, 1.55), *HR_[2:]), 35: SPREAD(-1), 45: SPREAD(-1),
              54: ('chest', (-1.12, -.5, 1.65), *HR_[2:])})
HIPS = {0: (38, 0, 0, 0, .12, -.2), 6: (37, 0, 0, 0, .12, -.215), 12: (39, 0, 0, 0, .10, -.23), 20: (12, 0, 5, -.10, .06, .0), 24: (4, 0, 5, -.10, .05, .03), 27: (9, 0, 0, .02, .02, -.13), 33: (-6, 0, 0, 0, .06, .0), 38: (-8, 0, 0, 0, .06, .0),
        45: (-7, 0, 0, 0, .06, 0), 55: (1, 0, 0, 0, .01, -.01), SUM: (0, 0, 0, 0, 0, 0)}
m.clip('summon', SUM, keys(
    {'hips': HIPS,
     'spine': {0: (9, 0, 0), 12: (10, 0, 0), 22: (0, 0, 0), 27: (8, 0, 0), 35: (-10, 0, 0), 45: (-8, 0, 0), SUM: (0, 0, 0)},
     'chest': {0: (6, 0, 0), 12: (7, 0, 0), 22: (-2, 0, -4), 27: (8, 0, 4), 35: (-15, 0, 0), 45: (-12, 0, 0), SUM: (0, 0, 0)},
     'neck': {0: (-8, 0, 0), 9: (-18, 0, 0), 20: (-4, 0, 0), 27: (4, 0, 0), 35: (-12, 0, 0), 45: (-10, 0, 0), SUM: (0, 0, 0)},
     'head': {0: (8, 0, 0), 9: (-18, 0, 0), 14: (-18, 3, 0), 22: (-4, 0, 0), 27: (12, 0, 0), 34: (-14, 0, 0), 37: (-13, 4, 0), 40: (-15, -4, 0), 43: (-13, 3, 0), 47: (-10, 0, 0), 55: (2, 0, 0), SUM: (0, 0, 0)},
     'jaw': {0: (-8, 0, 0), 27: (-8, 0, 0), 34: (22, 0, 0), 45: (20, 0, 0), 52: (0, 0, 0), SUM: (0, 0, 0)},
     'clav.L': {0: (0, -4, -12), 14: (0, -4, -10), 26: (0, 2, 0), 35: (0, -14, 6), 45: (0, -12, 6), SUM: (0, 0, 0)},
     'clav.R': {0: (0, -4, 10), 14: (0, -4, 10), 26: (0, -2, 0), 35: (0, 14, -6), 45: (0, 12, -6), SUM: (0, 0, 0)}},
    fist(-1, {0: .16, 13: .16, 20: .8, 27: .9, 35: .55, 45: .55, SUM: .45}), fist(1, {0: .28, 27: .28, 35: .5, 45: .4, SUM: .28}), solid(SUM_FX, HIPS)))

if __name__ == '__main__':
    declutter()
    m.finish(card=dict(clip='attack', frame=24, yaw=43, pitch=4, zoom=1.42, shift=(-.065, 0)))
