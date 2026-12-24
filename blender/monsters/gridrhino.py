"""Gridrhino, Iron Linebacker: a colossal upright rhinoceros in battered football kit.

Order: helpers, skeleton, hide, head and helmet, jersey and pads, arms and gloves, trousers, socks and cleats, loose gear,
effects, animation. Spine, neck, head and pads are posed in the clips; arms, legs and the ball follow targets (TRACKS)
and `Player` solves them, so feet stay planted and roll over the toes and the ball can be held, tossed and spiked.
Towel, whistle, tail, belly and ears are a small spring simulation.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector, noise
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from forge import *

V = lambda *a: Vector(a)
A = lambda *a: np.array(a, float)
PAL = {  # dark, middle, light, worn edge
    'crimson': ('#4d0717', '#a8132b', '#dd2f41', '#ff8f86'),
    'gold': ('#9a5206', '#efa516', '#ffd84f', '#fff3b4'),
    'white': ('#8d86a3', '#e6deda', '#fffaf0', '#ffffff'),
    'ivory': ('#9c8a7c', '#e4d5b9', '#fff5dc', '#ffffff'),
    'hide': ('#362b4d', '#786c98', '#b8adca', '#d9cfea'),
    'steel': ('#3b3f63', '#99a3c6', '#e3eaff', '#ffffff'),
    'black': ('#120d1c', '#2b2338', '#51445f', '#8d7f9c'),
    'horn': ('#4a3a44', '#b89a7c', '#fff0cf', '#ffffff'),
    'leather': ('#4a1c0c', '#96451c', '#c8702f', '#eeb076'),
    'sole': ('#241a2c', '#4a3b55', '#7a6788', '#b7a5c0'),
}
MUD, GRASS = '#4a2f1c', '#5f8c2a'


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
            x = [D[bones[0], 0] @ p for p in r]
            old = list(x)
            for _ in range(80):
                x, old = step(x, old, 0, 0)
            still, path = list(x), {0: list(x)}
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


def shade(g, pal, axis='z', seed=0, mott=.45, scale=5, lo=-.1, hi=1.0):
    """Three-tone gradient plus blotches."""
    dark, mid, light, _ = PAL[pal]
    d = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis
    p = g.v @ A(*d)
    t = lo + (hi - lo) * (p - p.min()) / max(np.ptp(p), 1e-6)
    g.col[:, :3] = np.where((t < .5)[:, None], mix(dark, mid, smoothstep(t, 0, .5)), mix(mid, light, smoothstep(t, .5, 1)))
    if mott:
        g.mottle(dark, scale, mott, seed)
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


def strap(P, N, w=.05, t=.012, closed=False, taper=None, sharp=35, prof=None):
    """Flat band along points P with normals N. prof: optional [(side -1..1, height 0..1)...] cross-section."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    n = len(P)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    N = N - T * (N * T).sum(1)[:, None]
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9
    S = np.cross(T, N)
    w = np.broadcast_to(np.asarray(w, float), (n,)) * (1 if taper is None else np.interp(np.linspace(0, 1, n), *taper))
    prof = prof or [(-1, -.3), (-1, .7), (-.8, 1), (.8, 1), (1, .7), (1, -.3)]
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


def coil(tr, a, b, t0, t1, turns, w=.045, t=.01, seg=14, start=0.0, reach=.5, wobble=.012, seed=0):
    """Tape wound round a limb between fractions t0 and t1 of the axis a-b."""
    a, b, rs = V(*a), V(*b), np.random.RandomState(seed)
    ax = (b - a).normalized()
    s = ax.cross(V(0, 1, 0)).normalized()
    u = ax.cross(s)
    P, N, n = [], [], int(turns * seg)
    for i in range(n + 1):
        q = math.radians(start) + 2 * math.pi * turns * i / n
        d = s * math.cos(q) + u * math.sin(q)
        c = a + (b - a) * (t0 + (t1 - t0) * i / n) + ax * rs.uniform(-wobble, wobble)
        h = tr.ray_cast(c + d * reach, -d, reach)[0]
        P.append(A(*(h if h is not None else c + d * .1)) + A(*d) * (.004 + .003 * (i // seg % 2)))
        N.append(A(*d))
    return strap(P, N, w, t)


def stud(p, n, r=.014, h=.6, sides=7, sink=.2):
    """Domed rivet."""
    a = np.linspace(0, 2 * math.pi, sides, endpoint=False)
    v = [(r * k * math.cos(t), r * k * math.sin(t), z) for k, z in ((1, -r * sink), (.72, r * h * .75)) for t in a] + [(0, 0, r * h)]
    f = [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)] + [(sides + i, sides + (i + 1) % sides, 2 * sides) for i in range(sides)]
    g = Geo(v, f, sharp=50)
    return g.aim(p, n, (0, 0, 1) if abs(n[2]) < .9 else (0, -1, 0))


def shred(p, d, n, L, w, curl=.3):
    """Torn scrap of cloth: a bent triangle from p along d, lifting along n."""
    p, d, n = A(*p), A(*d), A(*n)
    d, n = d / (np.linalg.norm(d) + 1e-9), n / (np.linalg.norm(n) + 1e-9)
    s = np.cross(d, n)
    m1 = p + d * L * .55 + n * L * curl * .3
    return Geo([p - s * w / 2, p + s * w / 2, m1 + s * w * .3, p + d * L + n * L * curl + s * w * .1, m1 - s * w * .3, p + d * L * .4 + n * (L * curl * .2 + .006)],
               [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)], mat='cloth', sharp=30)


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


def near(tr, pts, lift=0.0, res=4):
    """Lay a polyline on the nearest skin -> points, normals."""
    P, N = [], []
    for q in spline(pts, res):
        h, n, _, _ = tr.find_nearest(V(*q))
        P.append(A(*h) + A(*n) * lift)
        N.append(A(*n))
    return np.array(P), np.array(N)


def studs(P, N, r=.014, **k):
    return cat([stud(p, n, r, **k) for p, n in zip(P, N)]).use('metal')


def stitches(P, N, step=.03, long=.018, w=.006, h=.005, cross=0.0, off=0.0):
    """Row of raised thread dashes along a path; cross turns them (degrees), off moves them sideways."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    v, f = [], []
    for s in np.arange(step / 2, d[-1], step):
        p = A(*[np.interp(s, d, P[:, k]) for k in range(3)])
        n = A(*[np.interp(s, d, N[:, k]) for k in range(3)])
        q = A(*[np.interp(min(s + .01, d[-1]), d, P[:, k]) for k in range(3)]) - A(*[np.interp(max(s - .01, 0), d, P[:, k]) for k in range(3)])
        t = q / (np.linalg.norm(q) + 1e-9)
        n = n - t * (n @ t)
        n /= np.linalg.norm(n) + 1e-9
        sd = np.cross(t, n)
        p = p + sd * off
        c, e = math.cos(math.radians(cross)), math.sin(math.radians(cross))
        t, sd = t * c + sd * e, sd * c - t * e
        b = len(v)
        for x, y, z in ((-1, -1, -.6), (1, -1, -.6), (1, 1, -.6), (-1, 1, -.6), (-.75, 0, 1), (.75, 0, 1)):
            v.append(p + t * x * long / 2 + sd * y * w / 2 + n * z * h)
        f += [(b, b + 1, b + 5, b + 4), (b + 2, b + 3, b + 4, b + 5), (b + 1, b + 2, b + 5), (b + 3, b, b + 4)]
    g = Geo(v, f, mat='cloth', sharp=60)
    n0 = np.cross(g.v[1] - g.v[0], g.v[5] - g.v[0])
    if n0 @ A(*[np.interp(step / 2, d, N[:, k]) for k in range(3)]) < 0:
        g.f = [q[::-1] for q in g.f]
    return g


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
    hit = [place(*q) for q in v2]
    pv, nv = np.array([h[0] for h in hit]), np.array([h[1] for h in hit])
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


def ridge_noise(p, scale, seed=0):
    return np.array([noise.noise(Vector(q * A(*scale) if np.ndim(scale) else q * scale) + V(seed * 7.1, seed * 3.7, seed)) for q in p])


def limb_w(names, table):
    """Skin weights along z or any coordinate: table = [(fn(v) -> 0..1), ...] one for each bone."""
    return ('fn', names, lambda v: [np.clip(t(v), 1e-4, 1) for t in table])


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

SIDES = (1, -1)
hide = lambda g, **k: shade(g, 'hide', **k)


def bumps(tr, pts, dirs, r=.016, seed=0, d=None):
    """Horny knobs on the hide."""
    rs, gs = np.random.RandomState(seed), []
    for i, p in enumerate(pts):
        dd = d if d is not None else dirs[i]
        h, n = drop(tr, p, dd)
        q = r * rs.uniform(.6, 1.25)
        gs.append(stud(h, n, q, .5, 6, .3))
    return cat(gs).paint(PAL['hide'][2]).tint(PAL['hide'][1], .45).use('skin').surface('hide', .6)


neck = fuse([tube([(0, .06, 1.98), (0, .0, 2.2), (0, -.17, 2.4), (0, -.28, 2.52)], [(.42, .36), (.34, .33), (.285, .28), (.27, .26)]),
             tube([(0, -.12, 2.02), (0, -.28, 2.16), (0, -.42, 2.26)], [(.3, .2), (.22, .16), (.17, .12)]),  # dewlap
             *[ball((.2, .22, .14)).move(q * .3, .06, 2.16) for q in SIDES]], voxel=.032, tris=3600)
hide(neck, lo=.1, hi=.75)
for k, z in enumerate((2.1, 2.2, 2.3)):
    a = np.linspace(-2.6, 2.6, 24)
    crease(neck, [(.34 * math.sin(t), -.06 - .06 * k - .3 * math.cos(t), z + .035 * math.cos(t * 2 + k) - .1 * math.cos(t)) for t in a],
           .024, .022, .7, '#2a1f42')
neck.surface('cracked', .8)
cull(neck, lambda c: c[:, 2] < 2.06)
NK = ['chest', 'neck', 'head']
m.add(neck, bones=NK, power=4)
NT = tree(neck)
for k, (z, w, hh, y) in enumerate(((2.17, .5, .13, .3), (2.265, .44, .13, .22), (2.36, .38, .13, .13), (2.455, .3, .12, .04))):  # armour folds down the nape
    for s in SIDES:
        q = [(s * x, y + .1, z - .5 * abs(x) ** 1.5 + dz) for x, dz in ((.0, -hh * .5), (w * .5, -hh * .34), (w * .62, 0), (w * .45, hh * .5), (0, hh * .42))]
        g = decal([[(x, z_) for x, _, z_ in q]], lambda x, z_: drop(NT, (x, .3, z_ + .1), (0, -1, -.35), .4), .06, .016 - .002 * k, .03, 60)
        c_ = np.mean([p[2] for p in q])
        hide(g, lo=.15, hi=.95, seed=k).tint(PAL['hide'][0], lambda v, n: smoothstep(np.abs(v[:, 0]), .02, 0) * .5)
        m.add(g.use('skin').surface('cracked', .5), bones=NK, power=4)
    if k < 3:
        m.add(bumps(NT, [(s * (.07 + .07 * i), .5, z + .02 - .02 * i) for s in SIDES for i in range(3)], None, .018, 20 + k, (0, -1, -.5)).move(0, .012, .01), bones=NK, power=4)

belly = fuse([ball((.55, .47, .3), 28, 16).move(0, -.06, 1.42), ball((.44, .36, .22), 24, 14).move(0, -.23, 1.35),
              *[ball((.16, .24, .12)).move(q * .44, -.02, 1.3) for q in SIDES]], voxel=.036, tris=4200)
hide(belly, lo=.15, hi=.95)
belly.tint('#c4b3d2', lambda v, n: smoothstep(-n[:, 1], .5, .95) * .55)
for k, z in enumerate((1.24, 1.31, 1.44)):
    a = np.linspace(-1.5, 1.5, 22)
    crease(belly, [(.56 * math.sin(t), -.08 - .52 * math.cos(t), z + (.04 if k else .02) * math.cos(t) + .02 * math.sin(5 * t + k)) for t in a],
           .02, .02, .8, '#2a1f42')
crease(belly, [(-.03, -.6, 1.375), (0, -.62, 1.36), (.03, -.6, 1.375)], .022, .035, .5, '#1d1430', 1)
belly.surface('cracked', .7)
torso_w = lambda v: smoothstep(v[:, 2], 1.24, 1.46)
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


on_torso(cull(belly, lambda c: (c[:, 2] > np.where(c[:, 1] < 0, 1.6, 1.56)) | (c[:, 2] < 1.15)))

arm = fuse([tube([(.6, .02, 2.07), (.74, .02, 2.04), (.95, .05, 1.96), (1.23, .08, 1.86)], [.17, (.2, .21), (.19, .205), .135], sides=16),
            ball((.17, .13, .13)).move(.98, -.05, 1.98), ball((.17, .12, .14)).move(.95, .15, 1.93),
            tube([(1.18, .07, 1.875), (1.36, .05, 1.83), (1.53, 0, 1.765), (1.74, -.045, 1.695)], [.145, (.175, .19), (.155, .165), (.118, .132)], sides=16),
            ball((.13, .09, .09)).move(1.4, -.06, 1.82)], voxel=.028, tris=4000)
hide(arm, axis=(-.2, 0, 1), lo=.1, hi=.9)
arm.tint(PAL['hide'][2], lambda v, n: smoothstep(-n[:, 2], .3, .9) * .35)
rs = np.random.RandomState(3)
for x0, z0 in ((1.16, 1.88), (1.24, 1.86), (1.31, 1.84)):
    crease(arm, [(x0 + .02 * math.sin(3 * t), .07 + .17 * math.cos(t), z0 + .17 * math.sin(t)) for t in np.linspace(0, 6.28, 16)], .018, .013, .5, '#2a1f42', .55)
arm.surface('cracked', .75)
ARM = tree(arm)
m.add(cull(arm, lambda c: (c[:, 0] < .9) | ((c[:, 0] > 1.17) & (c[:, 0] < 1.29)) | (c[:, 0] > 1.64)), bones=['clav.L', 'arm1.L', 'arm2.L', 'hand.L'], power=7, mirror=True)
m.add(bumps(ARM, [(1.32 + .035 * i + .01 * (j % 2), .06 - .02 * i / 4 + .03 * (j - 1), 2.2) for i in range(6) for j in range(4)], None, .017, 1, (0, 0, -1)), 'arm2.L', mirror=True)
m.add(bumps(ARM, [(.98 + .05 * i + .025 * (j % 2), -.02 + .05 * j, 2.4) for i in range(4) for j in range(4)], None, .019, 2, (0, 0, -1)), 'arm1.L', mirror=True)

tail = tube([(0, .4, 1.28), (0, .6, 1.12), (0, .68, .96), (0, .72, .8), (0, .74, .68)], [.1, .07, .055, .045, .035], sides=9)
for k in range(9):
    z = 1.2 - .058 * k
    tail.v += tail.normals() * (.012 * np.exp(-((tail.v[:, 2] - z) / .014) ** 2))[:, None]
TAIL = [b for b in m.bones if b.startswith('tail')]
m.add(hide(tail, lo=.2, hi=.8).surface('hide'), bones=TAIL, power=5)
tuft = []
for i in range(20):
    a, r = i * 2.4, .05 * ((i % 5) / 4)
    L, c = .2 + .02 * (i % 4), A(r * math.cos(a), .74 + r * math.sin(a), .73 - .012 * (i % 5))
    o = A(math.cos(a), .35 + math.sin(a), 0)
    tuft.append(tube([c, c + o * .05 + (0, 0, -L * .5), c + o * .035 + (0, 0, -L * 1.15)], [.02, .024, 0], sides=5, res=2).grad('#7c6c9c', '#2a1f40'))
m.add(cat(tuft).use('cloth').surface('growth', .6), 'tail4')

# ---------------------------------------------------------------- head

DK = '#241a38'
nose = lambda t: spline([(0, -.5, 2.46), (0, -.78, 2.385), (0, -1.02, 2.315)], 8)
face = fuse([ball((.31, .33, .3), 28, 16).move(0, -.34, 2.54),
             tube([(0, -.46, 2.47), (0, -.78, 2.385), (0, -1.02, 2.32)], [(.25, .21), (.205, .165), (.2, .135)], sides=20),
             ball((.185, .115, .085)).move(0, -1.07, 2.245),  # square upper lip
             *[ball((.09, .16, .12)).move(q * .17, -.58, 2.36) for q in SIDES],  # cheek
             *[ball((.075, .1, .07)).move(q * .13, -1.08, 2.33) for q in SIDES],  # nostril wing
             ball((.14, .16, .1)).move(0, -.92, 2.42), ball((.12, .11, .09)).move(0, -.69, 2.53),  # horn bosses
             *[tube([(q * .07, -.79, 2.535), (q * .17, -.735, 2.56), (q * .27, -.6, 2.6), (q * .31, -.46, 2.6)], [.035, .05, .055, .04]) for q in SIDES]],  # brow
            voxel=.017, smooth=3, tris=9800)
hide(face, lo=.15, hi=.85, mott=.35)
face.tint('#c9b2cf', lambda v, n: smoothstep(v[:, 2], 2.3, 2.2) * smoothstep(-v[:, 1], .75, 1.0) * .75)  # pale lip
face.tint(PAL['hide'][2], lambda v, n: smoothstep(-v[:, 1], .7, .85) * smoothstep(v[:, 2], 2.38, 2.5) * .5)
for q in SIDES:
    face.tint(DK, lambda v, n: np.exp(-(np.linalg.norm((v - A(q * .225, -.665, 2.46)) / A(.075, .09, .065), axis=1) ** 2)) * 1.1)
    face.v += (A(-q * .55, .8, 0) * .03) * np.exp(-(np.linalg.norm((face.v - A(q * .225, -.665, 2.46)) / A(.07, .09, .055), axis=1) ** 2))[:, None]
    n0 = A(q * .118, -1.15, 2.335)
    e = np.linalg.norm((face.v - n0) / A(.05, .09, .034), axis=1)
    face.v += (A(-q * .3, 1, -.1) * .05) * np.exp(-e ** 2 * 1.2)[:, None]
    face.tint('#160c1e', np.exp(-e ** 2 * 1.1) * 1.2)
    for ln, w, dp in (
            ([(q * .19, -1.1, 2.4), (q * .235, -1.0, 2.36), (q * .24, -.88, 2.28), (q * .2, -.78, 2.24)], .016, .014),  # snarl fold
            ([(q * .12, -1.02, 2.45), (q * .19, -.95, 2.42), (q * .23, -.84, 2.36), (q * .24, -.74, 2.3)], .014, .012),
            ([(q * .1, -1.12, 2.41), (q * .15, -1.05, 2.43), (q * .2, -.98, 2.4)], .012, .01),
            ([(q * .19, -.74, 2.41), (q * .24, -.68, 2.39), (q * .275, -.58, 2.4)], .012, .012),  # under the eye
            ([(q * .185, -.78, 2.385), (q * .24, -.7, 2.355), (q * .28, -.58, 2.35)], .012, .01),
            ([(q * .09, -.82, 2.5), (q * .13, -.8, 2.5), (q * .18, -.78, 2.47)], .012, .012),
            ([(q * .1, -.86, 2.47), (q * .15, -.84, 2.465), (q * .2, -.8, 2.43)], .011, .01),
            ([(q * .07, -1.17, 2.3), (q * .1, -1.17, 2.25), (q * .15, -1.13, 2.21)], .012, .008),
            ([(q * .04, -1.175, 2.27), (q * .05, -1.17, 2.2)], .01, .007)):
        crease(face, spline(ln, 4), w, dp, .6, DK, .75)
crease(face, [(0, -1.18, 2.33), (0, -1.185, 2.26), (0, -1.16, 2.17)], .013, .014, .5, DK, .9)
face.surface('cracked', .42, .8)
FACE = tree(face)
m.add(cull(face, lambda c: (c[:, 1] > -.44) & (c[:, 2] > 2.36) | (c[:, 1] > -.36)), 'head')
for q in SIDES:  # inked wrinkles
    for w, ln in ((.011, [(q * .19, -1.12, 2.41), (q * .24, -1.0, 2.365), (q * .245, -.88, 2.285), (q * .2, -.78, 2.235)]),
                  (.01, [(q * .13, -1.03, 2.46), (q * .195, -.95, 2.425), (q * .235, -.84, 2.365), (q * .245, -.76, 2.32)]),
                  (.008, [(q * .1, -1.13, 2.42), (q * .15, -1.05, 2.44), (q * .2, -.98, 2.41)]),
                  (.009, [(q * .185, -.79, 2.385), (q * .24, -.7, 2.35), (q * .28, -.6, 2.35)]),
                  (.008, [(q * .195, -.81, 2.355), (q * .24, -.73, 2.32), (q * .27, -.64, 2.315)]),
                  (.01, [(q * .05, -.84, 2.53), (q * .1, -.83, 2.52), (q * .16, -.81, 2.49)]),
                  (.009, [(q * .07, -.87, 2.5), (q * .12, -.86, 2.49), (q * .185, -.83, 2.455)]),
                  (.008, [(q * .05, -1.19, 2.3), (q * .075, -1.19, 2.25), (q * .13, -1.16, 2.2)]),
                  (.008, [(q * .02, -1.19, 2.42), (q * .07, -1.18, 2.42), (q * .1, -1.15, 2.41)]),
                  (.009, [(q * .24, -.98, 2.3), (q * .255, -.9, 2.24), (q * .24, -.82, 2.2)])):
        P, N = near(FACE, ln, .001, 3)
        m.add(strap(P, N, w, .0035, taper=((0, .4, 1), (.15, 1, .1)), prof=[(-1, 0), (0, 1), (1, 0)]).paint('#1c1230').use('skin').surface('smooth'), 'head')
    # nostrils: dark comma with a fleshy rolled rim
    o = [(q * (.115 + .05 * math.cos(t) * (1.15 if math.cos(t) > 0 else .9)), 2.335 + .03 * math.sin(t) + .022 * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]]
    nz = lambda x, z: drop(FACE, (x, -1.0, z), (-q * .22, 1, -.05))
    m.add(decal([o], nz, .03, .003, 0).paint('#12081a').use('skin').surface('smooth'), 'head')
    h = [nz(*p) for p in o]
    m.add(tube([p + n * .006 for p, n in h] + [h[0][0] + h[0][1] * .006], .0125, sides=6, res=1, cap='none').paint(PAL['hide'][1]).tint('#c9b2cf', .45).use('skin').surface('hide', .4), 'head')
P, N = near(FACE, [(0, -1.2, 2.33), (0, -1.2, 2.26), (0, -1.17, 2.18)], .001, 3)
m.add(strap(P, N, .012, .003, taper=((0, .4, 1), (.2, 1, .6)), prof=[(-1, 0), (0, 1), (1, 0)]).paint('#1c1230').use('skin').surface('smooth'), 'head')
G = lambda q: (lambda x, z: drop(FACE, (x, -.8, z), (-q * .5, .86, 0)))  # onto the side of the face, from the front

HSK = [bumps(FACE, [(q * (.12 + .035 * i), -.62 - .05 * j, 3) for i in range(3) for j in range(4)], None, .012, 4, (0, 0, -1)) for q in SIDES]
HSK += [bumps(FACE, [(q * .6, -.86 - .045 * i, 2.4 - .012 * i + .03 * (i % 2)) for i in range(5)], None, .011, 5, (-q, .1, 0)) for q in SIDES]
m.add(cat(HSK), 'head')

# eyes: glowing, small, under a slanted heavy lid
for q in SIDES:
    f = V(q * .4, -.9, .06).normalized()
    c = A(q * .216, -.678, 2.462)
    k = .06
    at = lambda g: g.rot(0, q * -25, 0).aim(c, (0, 0, 1), f)
    m.add(at(ball((k * 1.05, k * .8, k), 18, 10).paint('#ffd22e').tint('#ff6a10', lambda v, n: smoothstep(np.hypot(v[:, 0], v[:, 2]), k * .35, k * .95))).use('glow:#ffd23d'), 'head')
    m.add(at(ball((.011, .008, .021), 8, 6).move(-q * .006, -k * .79, -.004)).paint('#1a0410').use('gem'), 'head')
    m.add(at(ball((.007, .004, .007), 6, 4).move(-q * .006 + .012, -k * .82, .012)).paint('#fffbe0').use('glow:#fff6c0'), 'head')
    lid = lambda r, e0, e1: sheet(lambda u, w: (r * np.sin(u) * np.cos(w) * 1.12, -r * np.cos(u) * np.cos(w) * .95, r * np.sin(w) * 1.05),
                                  np.radians(np.linspace(-105, 105, 13)), np.radians(np.linspace(e0, e1, 5)), mat='skin')
    for r, e0, e1, cc in ((k * 1.14, 12, 88, 1), (k * 1.25, 27, 88, 2), (k * 1.13, -26, -88, 1), (k * 1.24, -46, -88, 0)):
        g = out(lid(r, e0, e1), (0, 0, 0)).paint(PAL['hide'][cc])
        g.tint(DK, lambda v, n: smoothstep(np.abs(v[:, 2] - math.sin(math.radians(e0)) * r * 1.05), .012, 0) * .8)
        m.add(at(g).surface('hide', .4), 'head')
    # brow: two overlapping plates of hide that press down towards the horn
    for j, (pts, r, cc) in enumerate((([(q * .095, -.835, 2.475), (q * .165, -.8, 2.525), (q * .25, -.7, 2.575), (q * .315, -.57, 2.6)], [(.022, .02), (.045, .032), (.05, .034), (.022, .02)], 1),
                                      ([(q * .1, -.79, 2.52), (q * .17, -.75, 2.565), (q * .25, -.65, 2.605), (q * .3, -.55, 2.62)], [(.02, .018), (.04, .03), (.042, .03), (.02, .018)], 2))):
        g = tube(pts, r, sides=9, res=4)
        g.paint(PAL['hide'][cc]).tint(PAL['hide'][0], lambda v, n: smoothstep(-n[:, 2], .1, .7)).tint(PAL['hide'][3], lambda v, n: smoothstep(n[:, 2], .6, 1) * .4)
        m.add(g.use('skin').surface('cracked', .35), 'head')
        bt_ = tree(g)
        m.add(bumps(bt_, [A(*p) for p in spline(pts, 2)[1:-1]], None, .012, 7 + j, (0, .35, -1)), 'head')
    # eye black: one wide smear and streaks
    pts = [[(q * .15, 2.425), (q * .285, 2.445), (q * .3, 2.42), (q * .29, 2.375), (q * .255, 2.4), (q * .245, 2.34), (q * .222, 2.385), (q * .2, 2.31),
            (q * .185, 2.375), (q * .165, 2.35), (q * .15, 2.39)]]
    m.add(decal(pts, G(q), .022, .005, 0).paint('#0e0a14').use('skin').surface('smooth'), 'head')

# scars on the snout
for ln in ([(.05, -1.0, 3), (.12, -.97, 3), (.19, -.9, 3)], [(-.17, -1.02, 3), (-.12, -.93, 3), (-.15, -.84, 3)]):
    P, N = lay(FACE, ln, (0, 0, -1), .001, 4)
    m.add(strap(P, N, .017, .006, taper=((0, .5, 1), (.2, 1, .2)), prof=[(-1, 0), (0, .8), (1, 0)]).paint('#e2a9bd').use('skin').surface('smooth'), 'head')
    m.add(stitches(P, N, .024, .034, .006, .007, 90).paint(DK), 'head')

# mouth: palate, gums, teeth, gold mouthguard, jaw, tongue, tusks
arch = lambda t, w=.145, y0=-.76, d=.33, z=2.2: A(w * math.sin(t), y0 - d * math.cos(t) ** .8 if math.cos(t) > 0 else y0, z)
T = np.linspace(-1.5, 1.5, 21)
m.add(ball((.15, .3, .05)).move(0, -.8, 2.215).paint('#4a0f22').use('skin').surface('smooth'), 'head')
gum = tube([arch(t, .15, z=2.2) for t in T], (.02, .026), sides=7, res=1)
m.add(gum.paint('#9c3a55').use('skin').surface('smooth'), 'head')
guard = strap([arch(t, .158, d=.345, z=2.172) for t in T], [A(math.sin(t), -math.cos(t), 0) for t in T], .05, .016,
              prof=[(-1, -1), (-1, .6), (-.5, 1), (.5, 1), (1, .6), (1, -1)])
m.add(guard.paint('#ffd23d').tint('#f08a10', lambda v, n: smoothstep(v[:, 2], 2.17, 2.15) * .8).use('gem').surface('smooth'), 'head')
teeth = []
for t in np.linspace(-1.35, 1.35, 11):
    p = arch(t, .15, d=.335, z=2.155)
    teeth.append(block((.026, .02, .05), (.7, .7), .005, 1).rot(180, 0, 0).rot(0, 0, math.degrees(t)).move(*p))
m.add(cat(teeth).paint('#f3e6c4').tint('#c79a55', lambda v, n: smoothstep(v[:, 2], 2.14, 2.17) * .6).use('bone').surface('smooth'), 'head')

jaw = fuse([tube([(0, -.42, 2.24), (0, -.72, 2.1), (0, -.99, 2.075)], [(.2, .13), (.165, .085), (.14, .062)], sides=18),
            *[ball((.09, .12, .1)).move(q * .15, -.55, 2.18) for q in SIDES],
            ball((.11, .07, .06)).move(0, -1.0, 2.06)], voxel=.02, smooth=3, tris=3000)
top = smoothstep(jaw.v[:, 2], 2.1, 2.14) * smoothstep(-jaw.v[:, 1], .6, .68) * smoothstep(np.abs(jaw.v[:, 0]), .13, .1)
jaw.v[:, 2] -= .035 * top
hide(jaw, lo=.1, hi=.7, mott=.3).tint('#c9b2cf', lambda v, n: smoothstep(-v[:, 1], .8, 1.0) * .7)
jaw.tint('#4a0f22', top)
for q in SIDES:
    for y in (-.68, -.78, -.88):
        crease(jaw, [(q * .17, y, 2.15), (q * .15, y - .02, 2.07), (q * .08, y - .03, 2.01)], .014, .01, .5, DK, .6)
m.add(jaw.surface('cracked', .42, .8), 'jaw')
low = lambda t, z: arch(t, .118, -.72, .29, z)
m.add(tube([low(t, 2.125) for t in T], (.018, .02), sides=6, res=1).paint('#9c3a55').use('skin').surface('smooth'), 'jaw')
teeth = [block((.024, .018, .042), (.75, .7), .005, 1).rot(0, 0, math.degrees(t)).move(*low(t, 2.15)) for t in np.linspace(-1.3, 1.3, 9) if abs(abs(t) - .65) > .1]
m.add(cat(teeth).paint('#f3e6c4').tint('#c79a55', lambda v, n: smoothstep(v[:, 2], 2.15, 2.13) * .6).use('bone').surface('smooth'), 'jaw')
for q in SIDES:
    t = low(q * .65, 2.12)
    m.add(tube([t, t + (q * .012, -.02, .05), t + (q * .02, -.018, .115)], [.022, .019, 0], sides=8, res=3).grad('#c79a55', '#fff6da').use('bone').surface('smooth'), 'jaw')
m.add(tube([(0, -.6, 2.12), (0, -.78, 2.13), (0, -.92, 2.125), (0, -.97, 2.115)], [(.07, .025), (.075, .024), (.06, .018), (.03, .01)], sides=10).paint('#c4506e').tint(
    '#7a2440', lambda v, n: smoothstep(np.abs(v[:, 0]), .012, 0) * .7).use('skin').surface('hide', .3), 'jaw')


# ---------------------------------------------------------------- horns

def horn(path, r, rings, seed, scars=()):
    g = tube(path, r, sides=18, res=9, sharp=50)
    d = g.p0[:, 2]
    L, rs = d.max(), np.random.RandomState(seed)
    n = g.normals()
    k = smoothstep(L * .62 - d, 0, L * .4)
    g.v += n * (.007 * k * np.sin(d * rings * 2 * math.pi / L + 1.5 * np.sin(np.arctan2(g.p0[:, 1], g.p0[:, 0]) * 2 + seed)))[:, None]
    shade(g, 'horn', (0, 0, 1), seed, 0, 7, 0, 1)
    g.tint(PAL['horn'][0], smoothstep(ridge_noise(g.p0, (16, 16, 2.2), seed), .05, .4) * .4 * smoothstep(L - d, L * .1, L * .6))
    g.tint('#3a2433', .12 + k * smoothstep(np.sin(d * rings * 2 * math.pi / L + 1.5 * np.sin(np.arctan2(g.p0[:, 1], g.p0[:, 0]) * 2 + seed)), -.2, -.9) * .6)
    for a, h0, h1, w, dp in scars:  # gouges
        t = np.clip((d - h0) / (h1 - h0), 0, 1)
        ang = np.arctan2(g.p0[:, 1], g.p0[:, 0]) - math.radians(a) - (t - .5) * .9
        ang = (ang + math.pi) % (2 * math.pi) - math.pi
        q = np.exp(-(ang / w) ** 2) * smoothstep(d, h0 - .01, h0 + .02) * smoothstep(d, h1 + .01, h1 - .02)
        g.v -= n * (dp * q)[:, None]
        g.tint('#fff7e2', q * .75).tint('#5a3440', np.exp(-((np.abs(ang) - w * 1.3) / (w * .4)) ** 2) * (q > .02) * .8)
    return g.use('bone').surface('growth', .9)


H1 = [(0, -.87, 2.36), (0, -1.02, 2.56), (0, -1.17, 2.78), (0, -1.235, 3.02), (0, -1.2, 3.24)]
H2 = [(0, -.66, 2.5), (0, -.73, 2.66), (0, -.755, 2.82), (0, -.73, 2.97)]
h1 = horn(H1, [(.135, .15), (.108, .118), (.082, .088), (.046, .05), 0], 9, 1,
          [(-110, .28, .5, .3, .02), (-40, .16, .36, .22, .018), (-85, .55, .72, .4, .014), (160, .3, .55, .25, .016), (-140, .1, .2, .25, .016)])
m.add(h1, 'head')
m.add(horn(H2, [(.09, .1), (.066, .072), (.04, .044), 0], 6, 3, [(-70, .12, .26, .3, .014), (-130, .24, .36, .35, .01)]), 'head')
for path, r, n, sz in ((H1, .137, 15, .05), (H2, .092, 11, .036)):  # rough skin collar where the horn grows out
    d0 = A(*path[1]) - A(*path[0])
    P, N = ring_path(tree(tube(path, [r * 1.0, r * .8, r * .5, .02][:len(path)] + [.01] * (len(path) - 4), sides=18)), path[0], A(*path[0]) + d0, .42, n)
    m.add(cat([leaf(sz * 1.25, sz * 1.15, .012, .012, tip=.4, seg=4).paint(PAL['hide'][1]).tint(PAL['hide'][2], lambda v, n: smoothstep(v[:, 2], .3 * sz, sz)).aim(
        p - d0 * .16 + q * .002, d0 / np.linalg.norm(d0) * 1.0 + q * .34, q) for p, q in zip(P, N)]).use('skin').surface('hide', .5), 'head')
Ht = tree(h1)
m.add(coil(Ht, H1[0], H1[1], .88, 1.28, 2.6, .05, .007, 16, 40, seed=4).paint('#f2ebe2').mottle('#b59f93', 14, .7).surface('weave', .6), 'head')

# ears: cupped, notched, with a fringe
ear = sheet(lambda u, w: ((.085 * np.sin(np.pi * np.clip(w, 0, 1) ** .72) + .022 * (1 - w)) * np.sin(u * 1.75) * 1.15,
                          -(.085 * np.sin(np.pi * np.clip(w, 0, 1) ** .72) + .022 * (1 - w)) * (np.cos(u * 1.75) - .1) * -1.0, w * .3),
            np.linspace(-1, 1, 13), np.linspace(0, 1, 10), mat='skin')
e_in, e_out = ear.copy(), ear.copy()
out(e_out, d=(0, 1, 0))
out(e_in, d=(0, -1, 0))
e_in.v += e_in.normals() * .012
hide(e_out, lo=.2, hi=.8)
e_in.grad('#5b2a4a', '#d295ab').tint('#7d3c5c', lambda v, n: smoothstep(np.abs(v[:, 0]), .03, 0) * .6)
fr = [tube([p, A(*p) + A(*d) * (.035 + .012 * (i % 3)), A(*p) + A(*d) * (.075 + .02 * (i % 3)) + (0, -.01, .01)], [.007, .008, 0], sides=4, res=1).grad('#7c6c9c', '#2a1f40') for i, (p, d) in enumerate(
    [((.08 * math.sin(math.pi * w ** .72) * s, .02, w * .3), (s * .5, -.2, .9)) for s in SIDES for w in (.74, .82, .89, .95)] + [((0, .03, .29), (0, 0, 1)), ((.012, .03, .29), (.2, -.1, 1))])]
for g in (e_out.surface('hide', .6), e_in.surface('membrane', .5), cat(fr).use('cloth')):
    m.add(g.rot(0, 0, 12).aim((.205, -.235, 2.815), (.36, -.06, .9), (.35, -.95, .1)), 'ear.L', mirror=True)

# ---------------------------------------------------------------- helmet

HC, HR = A(0, -.34, 2.56), A(.36, .385, .355)
_v = [0, .2, .45, .6, .75, .9, 1]
edge0 = lambda v: np.interp(np.abs(v), _v, [33, 32, 24, -4, -48, -70, -76]) + 17 * np.exp(-(v / .13) ** 2)
edge1 = lambda v: np.interp(np.abs(v), _v, [207, 208, 216, 233, 256, 277, 284])


def shell(s, v, up=0.0):
    a, b = np.radians(edge0(v) + (edge1(v) - edge0(v)) * s), np.radians(v * 84)
    d = np.stack([np.sin(b), -np.cos(b) * np.cos(a), np.cos(b) * np.sin(a)])
    d = np.sign(d) * np.abs(d) ** .9
    rid = .014 * np.exp(-((np.abs(v) - .36) / .07) ** 2) * smoothstep(s, .05, .3)  # two raised ribs along the crown
    x, y, z = d * (1 + up / .36 + rid)
    return HC[0] + HR[0] * x, HC[1] + HR[1] * y, HC[2] + HR[2] * z * np.where(z < 0, 1.72, 1)


sx = lambda x: math.degrees(math.asin(x / HR[0])) / 84
B0, B1, B2_ = sx(.046), sx(.05), sx(.078)
vs = sorted({*np.linspace(-1, 1, 33), *[q * k for q in SIDES for k in (B0, B2_)]})
vs = [v for v in vs if v in (B0, -B0, B2_, -B2_) or min(abs(abs(v) - B0), abs(abs(v) - B2_)) > .02]
hs = np.linspace(0, 1, 33)
hel = sheet(lambda s, v: shell(s, v), hs, vs, mat='metal', sharp=50)
ids = [0 if abs(v) < B0 else 1 if abs(v) < B2_ else 2 for _, v in hel.uw]
shade(hel, 'crimson', lo=.12, hi=1.02, mott=.25)
wh, gd = shade(hel.copy(), 'white', lo=.3, hi=1).col, shade(hel.copy(), 'gold', lo=.3, hi=1).col
base = hel.col.copy()
parts = []
for k, col in ((0, gd), (1, wh), (2, base)):
    g = Geo(hel.v.copy(), [f for f, i in zip(hel.f, ids) if i == k], col.copy(), 'metal', 50)
    used = sorted({i for f in g.f for i in f})
    mp = {i: j for j, i in enumerate(used)}
    g.v, g.col, g.f = g.v[used], g.col[used], [tuple(mp[i] for i in f) for f in g.f]
    g.p0 = g.v.copy()
    parts.append(out(g, HC))
hel = cat(parts)
DENTS = [((.2, -.56, 2.84), .1, .026), ((-.3, -.3, 2.72), .09, .026), ((-.12, .0, 2.78), .11, .024), ((.33, -.2, 2.6), .07, .02)]
nn = (hel.v - HC) / np.linalg.norm(hel.v - HC, axis=1)[:, None]
for c, r, dp in DENTS:
    e = np.exp(-(np.linalg.norm(hel.v - A(*c), axis=1) / r) ** 2)
    hel.v -= nn * (dp * e)[:, None]
    hel.tint('#3a0a1c', e * .45)
m.add(hel.surface('smooth', 1, 1), 'head')
HEL = tree(hel)
inner = out(sheet(lambda s, v: shell(s, v, -.04), np.linspace(0, 1, 13), np.linspace(-1, 1, 15), mat='cloth'), d=(0, 0, -1))
m.add(inner.paint('#241a30').surface('leather'), 'head')
# rubber lip round the whole edge
rim = [shell(0.0, v) for v in np.linspace(-1, 1, 41)] + [shell(1.0, v) for v in np.linspace(1, -1, 41)][1:-1]
P = smooth([A(*[float(x) for x in p]) for p in rim], 1, True)
N = (P - HC) / np.linalg.norm(P - HC, axis=1)[:, None]
m.add(strap(P, N, .032, .013, closed=True, prof=[(-1, -1.2), (-1, .5), (-.5, 1), (.5, 1), (1, .5), (1, -1.2)]).paint(PAL['gold'][1]).tint(
    PAL['gold'][0], lambda v, n: ridge_noise(v, 9) > .1).use('metal'), 'head')
for q in SIDES:  # padding seen inside the face opening
    for i, v in enumerate((.26, .4, .53)):
        p = A(*[float(x) for x in shell(.03, q * v, -.05)])
        m.add(block((.09, .05, .06), .85, .016, 2).aim(p, (0, 0, 1), p - HC).paint('#e4d5b9').mottle('#8f7a70', 14, .6).use('cloth').surface('leather', .8), 'head')
    m.add(ring(.05, .013, 14, 6).aim(A(q * .357, -.345, 2.545), (q, 0, 0)).paint(PAL['gold'][1]).use('metal'), 'head')  # ear vent
    m.add(ball((.043, .043, .01), 10, 4).aim(A(q * .352, -.345, 2.545), (q, 0, 0)).paint('#120d1c').use('skin').surface('smooth'), 'head')
    # torn hole for the ear: rubber grommet and cracked splinters of shell
    c, n = drop(HEL, (q * .205, -.24, 2.9), (-q * .3, 0, -1))
    m.add(ring(.066, .02, 16, 7).aim(c + n * .002, n).paint('#241a30').use('cloth').surface('leather'), 'head')
    rs = np.random.RandomState(8 + q)
    s1 = V(*n).orthogonal().normalized()
    s2 = V(*n).cross(s1)
    spl = []
    for i in range(9):
        a = i * 2 * math.pi / 9 + rs.uniform(-.2, .2)
        d = A(*(s1 * math.cos(a) + s2 * math.sin(a)))
        spl.append(extrude([(-.026, 0), (.026, 0), (.016, .03), (-.004, rs.uniform(.05, .08))], .012, 0).aim(c + d * .078, d * .8 + n * rs.uniform(.25, .7), n))
    m.add(cat(spl).paint(PAL['crimson'][2]).tint(PAL['white'][2], rs.rand(9 * len(spl[0].v)) > .72).use('metal').surface('smooth'), 'head')
    # vents in the crown
    for i, (s, v) in enumerate(((.36, .2), (.52, .2), (.68, .2))):
        p = A(*[float(x) for x in shell(s, q * v, .001)])
        p1 = A(*[float(x) for x in shell(s + .05, q * v, .001)])
        nr = (p - HC) / np.linalg.norm(p - HC)
        m.add(strap([p, (p + p1) / 2, p1], [nr] * 3, .034, .006, prof=[(-1, 0), (-1, 1), (1, 1), (1, 0)]).paint('#120d1c').use('cloth').surface('smooth'), 'head')
        m.add(strap([p - (p1 - p) * .25, (p + p1) / 2, p1 + (p1 - p) * .25], [nr] * 3, .05, .003, prof=[(-1, 0), (-1, 1), (1, 1), (1, 0)]).paint(PAL['gold'][1]).use('metal'), 'head')

# badge on each side: a charging horn with two speed notches
BADGE = [(-.02, -.075), (.05, -.085), (.115, -.05), (.135, .015), (.105, .085), (.07, .125), (.078, .06), (.06, .02), (.02, 0), (-.03, -.005),
         (-.115, .035), (-.075, -.01), (-.15, -.012), (-.085, -.045), (-.13, -.075)]
for q in SIDES:
    spot = lambda x, z: drop(HEL, (q * .8, -.3 - x, 2.68 + z), (-q, 0, -.12))
    g = np.array(BADGE)
    grow = lambda k: g.mean(0) + (g - g.mean(0)) * k
    m.add(decal([grow(1.2)], spot, .04, .004, .006).paint(PAL['white'][2]).use('metal').surface('smooth'), 'head')
    m.add(decal([g * .98], spot, .04, .008, .006).paint(PAL['gold'][1]).tint(PAL['gold'][2], lambda v, n: smoothstep(v[:, 2], 2.62, 2.78)).use('metal').surface('smooth'), 'head')
# chips and scratches
rs = np.random.RandomState(12)
CH = []
for i in range(26):
    s, v = rs.uniform(.03, .95), rs.uniform(-.85, .85)
    c = A(*[float(x) for x in shell(s, v)])
    n = (c - HC) / np.linalg.norm(c - HC)
    a = rs.uniform(0, 360)
    if i < 12:
        k = rs.randint(5, 8)
        o = [(rs.uniform(.008, .022) * math.cos(t), rs.uniform(.008, .022) * math.sin(t)) for t in np.linspace(0, 6.28, k, endpoint=False)]
    else:
        L, w = rs.uniform(.05, .13), rs.uniform(.003, .006)
        o = [(-L / 2, 0), (-L * .1, w), (L / 2, .004), (L * .1, -w)]
    s1 = V(*n).orthogonal().normalized()
    s1.rotate(Quaternion(V(*n), a))
    s1, s2 = A(*s1), A(*V(*n).cross(s1))
    CH.append(decal([o], lambda x, z: drop(HEL, c + s1 * x + s2 * z, -n, .3, 1), .03, .0035, 0).paint('#fff4e0' if i % 3 else '#4d0717'))
m.add(cat(CH).use('metal').surface('smooth'), 'head')
# cracks running from the notch over the second horn
for ln in ([(.03, -.68, 2.9), (.06, -.62, 2.9), (.05, -.56, 2.9), (.1, -.5, 2.9), (.12, -.42, 2.9)], [(-.04, -.68, 2.9), (-.03, -.6, 2.9), (-.08, -.54, 2.9), (-.075, -.47, 2.9)],
           [(.2, -.4, 2.9), (.25, -.44, 2.9), (.24, -.5, 2.9), (.29, -.52, 2.9)], [(-.21, -.12, 2.9), (-.16, -.08, 2.9), (-.18, -.0, 2.9)]):
    P, N = lay(HEL, ln, (0, 0, -1), .001, 2)
    m.add(strap(P, N, .014, .005, taper=((0, 1), (1.3, .2)), prof=[(-1, 0), (0, .8), (1, 0)]).paint('#1a0610').use('cloth').surface('smooth'), 'head')

# ---------------------------------------------------------------- face cage

steel = lambda g, **k: shade(g, 'steel', **{'lo': .2, 'hi': 1, 'mott': .3, **k}).use('metal')
bars = []


def bar(pts, r=.0175, cap='round', res=5):
    g = tube(pts, r, sides=7, res=res - 1, cap=cap)
    bars.append(g)
    return g


mir = lambda pts: [(-x, y, z) for x, y, z in pts]
sym = lambda pts: pts + [(-x, y, z) for x, y, z in pts[::-1] if abs(x) > 1e-6]
bar(sym([(.335, -.47, 2.6), (.3, -.66, 2.615), (.19, -.8, 2.62), (0, -.835, 2.625)]), .019)
bar(sym([(.36, -.4, 2.42), (.345, -.72, 2.36), (.275, -1.04, 2.27), (.15, -1.215, 2.225), (0, -1.255, 2.215)]), .021)
bar(sym([(.352, -.42, 2.33), (.33, -.72, 2.2), (.26, -1.02, 2.09), (.14, -1.19, 2.05), (0, -1.225, 2.045)]), .0195)
bar(sym([(.335, -.42, 2.27), (.3, -.66, 2.08), (.22, -.94, 1.945), (.11, -1.08, 1.915), (0, -1.105, 1.91)]), .0195)
for q in SIDES:
    bar([(q * .305, -.93, 2.31), (q * .29, -.925, 2.14), (q * .235, -.9, 1.97)], .0165)
    bar([(q * .118, -1.235, 2.225), (q * .11, -1.215, 2.05), (q * .09, -1.095, 1.92)], .0165)
    bar([(q * .335, -.6, 2.6), (q * .35, -.64, 2.5), (q * .35, -.66, 2.38)], .0165)
# uprights beside the horn: his right one is whole and bowed, his left one has snapped
bar([(-.2, -.79, 2.62), (-.235, -.95, 2.56), (-.235, -1.1, 2.42), (-.19, -1.185, 2.25)], .018)
bar([(.2, -.79, 2.62), (.235, -.9, 2.6), (.275, -.97, 2.625), (.3, -1.0, 2.67)], .018, 'flat')
bar([(.19, -1.185, 2.25), (.21, -1.19, 2.33), (.25, -1.205, 2.375)], .018, 'flat')
cage = steel(cat(bars), axis='z')
cage.tint(PAL['gold'][0], lambda v, n: (ridge_noise(v, 13, 3) > .28) * .55)  # rust bloom
m.add(cage, 'head')
frac = [lathe([(.0165, 0), (.012, .012), (.017, .02), (.006, .032), (0, .024)], 7, sharp=20).aim(p, d) for p, d in
        (((.3, -1.0, 2.67), (.4, -.5, .9)), ((.25, -1.205, 2.375), (.7, -.3, .7)))]
m.add(cat(frac).paint('#fff3d0').use('metal'), 'head')
welds = [(q * x, y, z) for q in SIDES for x, y, z in ((.3, -.93, 2.308), (.288, -.925, 2.13), (.235, -.9, 1.965), (.12, -1.235, 2.222), (.112, -1.212, 2.05), (.09, -1.095, 1.917), (.348, -.66, 2.375))]
m.add(steel(cat([ball((.027, .027, .024), 8, 5).move(*p) for p in welds])), 'head')
for q in SIDES:  # brackets and screws that hold the cage
    for p, h in ((A(q * .345, -.47, 2.6), .07), (A(q * .362, -.4, 2.4), .09), (A(q * .345, -.4, 2.29), .08)):
        m.add(block((.032, .075, h), .9, .01, 1).move(*p).paint(PAL['black'][1]).use('metal'), 'head')
        m.add(studs([p + (q * .017, 0, .012)], [A(q, 0, 0)], .016), 'head')
        m.parts[-1].paint(PAL['gold'][2])
# mouthguard strap looped to the middle bar
m.add(tube([(.03, -1.115, 2.165), (.045, -1.18, 2.15), (.05, -1.24, 2.19), (.05, -1.285, 2.225), (.05, -1.255, 2.255), (.05, -1.215, 2.235)], .009, sides=6).paint('#ffd23d').use('cloth').surface('smooth'), 'head')

# chin strap: hard cup and two straps a side
JAW = tree(jaw)
for q in SIDES:
    for a, b, c in (((q * .345, -.36, 2.34), (q * .215, -.58, 2.12), (q * .1, -.72, 2.0)), ((q * .33, -.27, 2.28), (q * .19, -.5, 2.07), (q * .09, -.66, 1.985))):
        P = spline([a, b, c], 6)
        N = P - A(0, -.5, 2.25)
        N[:, 1] *= .3
        m.add(strap(P, N, .042, .009).paint(PAL['white'][1]).mottle('#a8957f', 16, .6, 2), 'jaw')
        m.add(stitches(P, N, .03, .018, .005, .004, off=.013) .paint(PAL['crimson'][1]).move(0, 0, 0), 'jaw')
        m.add(studs([P[1] + N[1] / np.linalg.norm(N[1]) * .008], [N[1]], .018).paint(PAL['gold'][2]), 'jaw')
cup = plate([(-.12, -.05), (-.06, -.085), (.06, -.085), (.12, -.05), (.11, .04), (.05, .075), (-.05, .075), (-.11, .04)], .03, .035, 3, 2).bend_z(.17)
m.add(cup.aim((0, -.72, 1.985), (0, -.8, .25), (0, -.2, -1)).paint(PAL['white'][1]).grad(PAL['white'][0], PAL['white'][2], 'y', None, None).use('metal').surface('leather'), 'jaw')

# ---------------------------------------------------------------- jersey

TZ = [1.06, 1.18, 1.3, 1.45, 1.65, 1.85, 2.02, 2.14, 2.24, 2.32]
TX = [.5, .53, .57, .605, .645, .69, .7, .62, .48, .38]
TY = [.41, .45, .5, .555, .55, .53, .485, .43, .37, .34]
TC = [.02, .01, -.03, -.055, -.035, -.01, .02, .03, .03, .02]


def torso(th, z, up=0.0):
    """Point on the trunk, th in degrees: 0 his left, -90 front, 90 back."""
    z = np.asarray(z, float)
    f = lambda t: np.interp(z, TZ, t)
    c, s = np.cos(np.radians(th)), np.sin(np.radians(th))
    e = .86
    return (f(TX) + up) * np.sign(c) * np.abs(c) ** e, f(TC) + (f(TY) + up) * np.sign(s) * np.abs(s) ** e, z


def hem(th):
    """Lower edge of the torn jersey."""
    t = np.radians(np.asarray(th, float))
    z = 1.36 + .035 * np.sin(t * 3 + 1) + .02 * np.sin(t * 7)
    z = z + .05 * np.exp(-((np.degrees(t) + 90) / 35) ** 2)  # rides up over the gut
    for c, w, h in ((-52, 7, .16), (-128, 5, .1), (-20, 6, .12), (160, 8, .15), (100, 5, .1), (60, 6, .09), (-160, 5, .12), (25, 5, .08)):
        z = z + h * np.clip(1 - np.abs((np.degrees(t) - c + 180) % 360 - 180) / w, 0, 1) ** .8
    return z


TH = np.sort(np.concatenate([np.linspace(-180, 180, 97)[:-1], *[[c - w * .45, c + .6] for c, w in ((-52, 7), (-128, 5), (-20, 6), (160, 8), (100, 5), (60, 6), (-160, 5), (25, 5))]]))


def jersey_pt(th, w, up=0.0):
    z0 = hem(th)
    z = z0 + (2.27 - z0) * w
    v = np.radians(th)
    lat = np.abs(np.cos(v))
    f = .016 * np.sin(v * 9 + 5 * np.sin(z * 5) + z * 9) * smoothstep(w, .62, .1)  # hanging folds
    f = f + .013 * np.sin((z * 30 + lat * 9 + 3 * np.sin(v * 2))) * smoothstep(lat, .45, .85) * smoothstep(w, .95, .5)  # stretch folds at the sides
    f = f + .014 * smoothstep(w, .1, 0) * np.sin(v * 21)
    return torso(th, z, .035 + f + up)


jer = sheet(jersey_pt, TH, [0, .02, *np.linspace(.06, 1, 28)], wrap=True, mat='cloth', sharp=80)
out(jer, (0, 0, 1.8))
shade(jer, 'crimson', lo=.05, hi=1.0, mott=.4, scale=4)
jer.tint('#3a0614', lambda v, n: smoothstep(ridge_noise(v, (5, 5, 1.6), 2), .12, .4) * .45)
jer.tint(MUD, lambda v, n: smoothstep(ridge_noise(v, 5, 5), .1, .3) * smoothstep(v[:, 2], 1.62, 1.4) * .6)
jer.tint(GRASS, lambda v, n: smoothstep(ridge_noise(v, 6, 9), .22, .36) * smoothstep(v[:, 2], 1.8, 1.5) * (v[:, 0] < .1) * .55)
JER = tree(jer)
on_torso(cull(jer.surface('weave', 1, .8), lambda c: (np.abs(c[:, 0]) > .56) & (c[:, 2] > 2.06)))
lin = out(sheet(lambda t, w: jersey_pt(t, w, -.02), TH, [0, .02, .1, .2], wrap=True), (0, 0, 1.4))
lin.f = [q[::-1] for q in lin.f]
on_torso(lin.paint('#5a0c1e').use('cloth'))
# frayed threads along the hem
fray = []
rs = np.random.RandomState(5)
for t in np.arange(-180, 180, 4.5):
    p, p2 = A(*[float(x) for x in jersey_pt(t, 0)]), A(*[float(x) for x in jersey_pt(t + 1, 0)])
    n = A(math.cos(math.radians(t)), math.sin(math.radians(t)), 0)
    fray.append(shred(p + (0, 0, .012), (rs.uniform(-.5, .5), rs.uniform(-.3, .3), -1), n, rs.uniform(.04, .1), rs.uniform(.03, .055), rs.uniform(-.2, .4)))
on_torso(cat(fray).paint(PAL['crimson'][1]).mottle(PAL['crimson'][2], 9, .8).use('cloth'))

front = lambda x, z: drop(JER, (x, -.6, z), (0, 1, 0))
rear = lambda x, z: drop(JER, (-x, .6, z), (0, -1, 0))


def eight(cx, cz, w, h, t, grow=0.0):
    """Athletic block 8: outline and two counters."""
    o, c = grow, .3 * w
    oct_ = lambda x0, x1, z0, z1, k: [(x0 + k, z0), (x1 - k, z0), (x1, z0 + k), (x1, z1 - k), (x1 - k, z1), (x0 + k, z1), (x0, z1 - k), (x0, z0 + k)]
    a, b, lo, hi = cx - w / 2 - o, cx + w / 2 + o, cz - h / 2 - o, cz + h / 2 + o
    mid, k, n = cz + .01 * h, c + o * .4, .055 * w
    ol = [(a + k, lo), (b - k, lo), (b, lo + k), (b, mid - n * 1.6), (b - n - o * .2, mid), (b, mid + n * 1.6), (b, hi - k), (b - k, hi),
          (a + k, hi), (a, hi - k), (a, mid + n * 1.6), (a + n + o * .2, mid), (a, mid - n * 1.6), (a, lo + k)]
    r = t + o
    x0, x1 = a + r + o * 0, b - r
    x0, x1 = cx - w / 2 + t + o, cx + w / 2 - t - o
    lowh = oct_(x0, x1, cz - h / 2 + t + o, mid - t * .42 - o, min(.045, (x1 - x0) * .3))
    upph = oct_(x0, x1, mid + t * .42 + o, cz + h / 2 - t - o, min(.045, (x1 - x0) * .3))
    return [ol, lowh, upph]


def number(place, cz, w, h, t, gap, worn=0):
    for i, s in enumerate((-1, 1)):
        cx = s * (w + gap) / 2
        for grow, lift, rim, pal in ((.022, .006, .01, 'gold'), (0, .014, .01, 'white')):
            g = decal(eight(cx, cz, w, h, t, grow), place, .055, lift, rim, 50)
            shade(g, pal, lo=.42, hi=1.0, mott=.25, scale=7, seed=worn)
            if pal == 'white':
                g.tint(MUD, lambda v, n: smoothstep(ridge_noise(v, 7, worn + i), .2, .42) * .45)
            on_torso(g.surface('weave', 1, .5))
        o = eight(cx, cz, w, h, t, -.012)[0]
        q = [place(*p) for p in refine(o + [o[0]], .04)]
        on_torso(stitches([a + b * .014 for a, b in q], [b for a, b in q], .034, .02, .006, .004).paint(PAL['gold'][0]))


number(front, 1.655, .315, .46, .078, .045)
number(rear, 1.67, .37, .55, .09, .05, 4)


def seam(pts, d, w, col, tr=JER, t=.007, res=6, thread=None, **k):
    P, N = lay(tr, pts, d, .002, res)
    P = smooth(P, 1)
    on_torso(strap(P, N, w, t, **k).paint(col))
    if thread:
        for o in (-w * .32, w * .32):
            on_torso(stitches(P + N * t, N, .032, .017, .005, .003, off=o).paint(thread))


ax = ('axis', (0, 0, 1.2), (0, 0, 2.2))
for q in SIDES:  # side stripes from armpit to hem
    for off, w, c in ((0, .1, PAL['white'][1]), (0, .055, PAL['gold'][1])):
        th = lambda z: (-8 + 14 * (2.05 - z)) if q > 0 else 180 + 8 - 14 * (2.05 - z)
        z1 = float(hem(th(1.4)))
        pts = [[float(x) for x in torso(th(z), z, .3)] for z in np.linspace(2.05, z1 + .03, 9)]
        seam(pts, ax, w, c, t=.006 if w > .08 else .011, res=2, thread=PAL['crimson'][0] if w > .08 else None)
# yoke seam, front and back
for d, y in (((0, 1, 0), -1), ((0, -1, 0), 1)):
    seam([(-.62, y, 1.93), (-.35, y, 1.99), (0, y, 2.02), (.35, y, 1.99), (.62, y, 1.93)], d, .022, PAL['crimson'][0], t=.006, res=5)
    P, N = lay(JER, [(-.6, y, 1.905), (-.35, y, 1.965), (0, y, 1.995), (.35, y, 1.965), (.6, y, 1.905)], d, .004, 6)
    on_torso(stitches(P, N, .036, .02, .006, .004).paint(PAL['gold'][1]))
# ribbed collar in two rows
for z, up, w, c, tt in ((2.262, .045, .06, 'gold', .02), (2.305, .035, .045, 'white', .018)):
    a = np.linspace(-180, 180, 49)[:-1]
    P = np.stack(torso(a, np.full(48, z), up), 1) + np.stack([a * 0, -.05 * np.cos(np.radians(a + 90)), -.1 * np.clip(np.cos(np.radians(a + 90)), 0, 1) ** 3], 1)
    N = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a)), np.full(48, .7)], 1)
    g = strap(P, N, w, tt, closed=True, prof=[(-1, -.6), (-.9, .6), (0, 1), (.9, .6), (1, -.6)])
    on_torso(shade(g, c, lo=.3, mott=.2))

# name plate over the back number
NP = [(-.33, 2.075), (.33, 2.075), (.33, 2.185), (-.33, 2.185)]
g = decal([NP], rear, .055, .006, .01)
on_torso(shade(g, 'white', lo=.5, mott=.25, scale=9).surface('weave', 1, .5))
q = [rear(*p) for p in refine(np.array(NP) * A(.965, 1) + (0, 0), .05)]
on_torso(stitches([a + b * .007 for a, b in q + q[:1]], [b for a, b in q + q[:1]], .034, .02, .005, .003, off=.0).paint(PAL['gold'][0]))
LET = {'R': [[(0, 0), (0, 1), (.5, 1), (.62, .85), (.62, .62), (.5, .5), (0, .5)], [(.3, .5), (.64, 0)]], 'H': [[(0, 0), (0, 1)], [(.62, 0), (.62, 1)], [(0, .5), (.62, .5)]],
       'I': [[(.1, 0), (.5, 0)], [(.3, 0), (.3, 1)], [(.1, 1), (.5, 1)]], 'N': [[(0, 0), (0, 1), (.62, 0), (.62, 1)]],
       'O': [[(.12, 0), (.5, 0), (.62, .15), (.62, .85), (.5, 1), (.12, 1), (0, .85), (0, .15), (.12, 0)]]}
for i, ch in enumerate('RHINO'):
    for ln in LET[ch]:
        q = [rear(-.265 + i * .117 + x * .075 / .62, 2.095 + z * .07) for x, z in ln]
        on_torso(strap([a + b * .008 for a, b in q], [b for a, b in q], .02, .006, prof=[(-1, -.3), (-1, 1), (1, 1), (1, -.3)]).paint(PAL['crimson'][1]).use('cloth').surface('smooth'))

# tears: hide showing through, dark rim, curled rags
for cx, cz, L, w, a, pl in ((.42, 1.52, .2, .05, 60, front), (-.4, 1.58, .22, .055, -50, front), (-.36, 1.47, .13, .035, -40, front), (.3, 1.5, .2, .05, 40, rear), (-.42, 1.62, .18, .05, -65, rear)):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    rs = np.random.RandomState(int(cx * 100 + 200))
    up_ = [(x, w * (1 - (2 * x / L) ** 2) * rs.uniform(.6, 1.1)) for x in np.linspace(-L / 2, L / 2, 9)]
    dn = [(x, -w * (1 - (2 * x / L) ** 2) * rs.uniform(.5, 1.0)) for x in np.linspace(L / 2, -L / 2, 9)[1:-1]]
    o = np.array([(cx + x * c - z * s, cz + x * s + z * c) for x, z in up_ + dn])
    on_torso(decal([o.mean(0) + (o - o.mean(0)) * 1.12], pl, .05, .004, 0).paint('#3a0612'))
    on_torso(decal([o], pl, .04, .0075, 0).paint(PAL['hide'][1]).mottle(PAL['hide'][2], 9, .7).use('skin').surface('cracked', .5))
    rag = []
    for i in range(0, len(o), 1):
        p, n = pl(*o[i])
        dr = o.mean(0) - o[i]
        dv = A(dr[0] * (1 if pl is front else -1), 0, dr[1])
        dv /= np.linalg.norm(dv) + 1e-9
        rag.append(shred(p + n * .008 - dv * .02, dv, n, rs.uniform(.05, .085), .045, rs.uniform(.3, .9)))
    on_torso(cat(rag).paint(PAL['crimson'][1]).tint(PAL['crimson'][2], .3).use('cloth'))
# loose jersey laces at the throat
for i, z in enumerate((2.075, 2.03, 1.985)):
    for s in SIDES:
        P, N = lay(JER, [(-s * .06, -1, z - .02), (0, -1, z), (s * .06, -1, z + .02)], (0, 1, 0), .012 + .004 * s, 3)
        on_torso(strap(P, N, .02, .008).paint(PAL['white'][1]))
    on_torso(studs(*zip(*[drop(JER, (s * .075, -1, z), (0, 1, 0)) for s in SIDES]), r=.016).paint(PAL['gold'][1]))

# ---------------------------------------------------------------- shoulder pads

PO, PA = A(.745, .02, 2.1), V(.5, 0, .86).normalized()
PX = V(0, -1, 0)
PZ = PA.cross(PX).normalized()  # az 0 = front, 90 = towards the neck or away
if PZ.x > 0:
    PZ = -PZ  # az 90 = neck side, -90 = outer side
SQ = (1.0, 1.06)


def dome(pol, az, r):
    """Point on the shoulder dome. pol: degrees from its top, az: 0 front, 90 neck, 180 back, -90 outside."""
    p, a = np.radians(pol), np.radians(az)
    ca, sa = np.cos(a), np.sin(a)
    k = r * np.sign(np.sin(p)) * np.abs(np.sin(p)) ** .92
    ca, sa = np.sign(ca) * np.abs(ca) ** .84, np.sign(sa) * np.abs(sa) ** .84
    c = [ca * k * 1.03 * PX[i] + sa * k * np.where(sa < 0, 1.16, .94) * PZ[i] + r * .84 * np.cos(p) * PA[i] for i in range(3)]
    return PO[0] + c[0], PO[1] + c[1], PO[2] + c[2]


dn = lambda pol, az: A(*[float(x) for x in dome(pol, az, 1.0)]) - PO


def on_pad(g, **k):
    return m.add(g, 'clav.L', mirror=True, **k)


def lame(r, p0, p1, a0, a1, pal='ivory', lip=.02, seed=0, nu=19, nw=7, jag=0.0, puff=.02, surf='smooth', bead='gold', rivet=0, mat='metal', flare=.034, vee=5):
    """One curved pad shell between two polar angles, with a beaded lower edge."""
    rs = np.random.RandomState(seed)
    az = np.linspace(a0, a1, nu)
    cut = jag * rs.uniform(0, 1, nu)
    pol = lambda i, w: p0 + (p1 - cut[i] + vee * (1 - abs(2 * i / (nu - 1) - 1) * 2) - p0) * w
    bow = lambda i, w: r + puff * math.sin(math.pi * min(1, w * 1.05)) + flare * w ** 4 - .012 * abs(2 * i / (nu - 1) - 1) ** 3
    W = np.linspace(0, 1, nw)
    pt = lambda i, w, up=0: [float(x) for x in dome(pol(i, w), az[i], bow(i, w) + up)]
    v = [pt(i, w) for i in range(nu) for w in W]
    f = [(i * nw + j, (i + 1) * nw + j, (i + 1) * nw + j + 1, i * nw + j + 1) for i in range(nu - 1) for j in range(nw - 1)]
    g = out(Geo(v, f, mat=mat, sharp=45), PO)
    shade(g, pal, lo=.1, hi=1, mott=.35, seed=seed)
    g.tint(MUD, lambda v, n: smoothstep(ridge_noise(v, 6, seed + 3), .16, .38) * .35)
    on_pad(g.surface(surf))
    inn = out(Geo([pt(i, w, -.022) for i in range(nu) for w in (1, .6)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(nu - 1)], mat='cloth'), PO)
    inn.f = [q[::-1] for q in inn.f]
    on_pad(inn.paint('#2b1c33').surface('leather')) if r < .45 or r > .52 else None
    path = [pt(0, w) for w in np.linspace(.15, 1, 5)] + [pt(i, 1) for i in range(1, nu - 1)] + [pt(nu - 1, w) for w in np.linspace(1, .15, 5)]
    if bead:
        b = strap(path, np.array(path) - PO, lip * 1.7, lip * .62, prof=[(-1, -1), (-1, .2), (-.5, 1), (.5, 1), (1, .2), (1, -1)])
        on_pad(shade(b, bead, lo=.3, hi=1, mott=.3).use('metal' if bead != 'black' else 'cloth'))
    if rivet:
        i = np.linspace(1.2, nu - 2.2, rivet)
        q = [A(*[np.interp(k, range(nu), [pt(j, 1 - .13)[c] for j in range(nu)]) for c in range(3)]) for k in i]
        on_pad(studs(q, [a - PO for a in q], .017).paint(PAL['gold'][2]))
    return g


# outer flaps down the arm, then the big cap, then the epaulette
lame(.43, 80, 112, -165, -15, 'ivory', seed=1, rivet=7, nw=5, nu=17)
lame(.455, 62, 97, -174, -6, 'crimson', seed=2, rivet=8, nw=5, nu=17)
lame(.48, 44, 80, -188, 8, 'ivory', seed=3, rivet=9, nw=6, nu=21)
lame(.505, 24, 61, -198, 18, 'ivory', seed=4, rivet=9, nw=7, nu=21)
lame(.535, -6, 39, -212, 32, 'crimson', seed=5, rivet=8, nu=23, nw=8, puff=.012, vee=7)
# shoulder number on the top plate, so that it reads from above
TOPP = tree(m.parts[[i for i, p in enumerate(m.parts) if p.w[1] == ['clav.L'] and len(p.v) == 23 * 8][-1]])


def on_top(x, z):
    p = PO + A(*PX) * x + A(*PZ) * z
    return drop(TOPP, p, tuple(-PA), 1.5)


for s in SIDES:
    for grow, lift, rim, pal in ((.014, .004, .008, 'gold'), (0, .01, .008, 'white')):
        on_pad(shade(decal(eight(s * .09, -.17, .155, .235, .041, grow), on_top, .05, lift, rim, 50), pal, lo=.45, mott=.25, scale=9).use('metal').surface('smooth'))
# grooves pressed into the big cap
for az0 in (-150, -120, -60, -30):
    pts = [A(*[float(x) for x in dome(p, az0 + (p - 30) * .1, .531)]) for p in np.linspace(43, 55, 4)]
    on_pad(strap(pts, [p - PO for p in pts], .024, .004, taper=((0, .5, 1), (.3, 1, .3)), prof=[(-1, 0), (0, .7), (1, 0)]).paint(PAL['ivory'][0]).use('metal').surface('smooth'))
# scuffs on the caps: crimson paint from other helmets, dark gouges
rs = np.random.RandomState(21)
gs = []
for i in range(16):
    r, p0, p1 = [(.506, 64, 74), (.532, 44, 54), (.551, 4, 30)][i % 3]
    a, p, L = rs.uniform(-170, -10), rs.uniform(p0, p1), rs.uniform(3, 10)
    pts = [A(*[float(x) for x in dome(p + k * rs.uniform(-2, 6), a + k * L * 1.6, r)]) for k in (-1, 0, 1)]
    gs.append(strap(pts, [q - PO for q in pts], rs.uniform(.006, .016), .003, taper=((0, .5, 1), (.2, 1, .1)), prof=[(-1, 0), (0, 1), (1, 0)]).paint(['#8d1a30', '#5b4a50', '#c0392b'][i % 3]))
on_pad(cat(gs).use('metal').surface('smooth'))

# the jersey stretched over the inner half of the pads, torn open to the outside, with shoulder stripes
rs = np.random.RandomState(31)
PV = np.linspace(4, 88, 15)
AZN = 27
edgeA = [30 * min(1, i / 5) + 8 * math.sin(i * 1.3) + rs.uniform(-12, 12) for i in range(15)]
edgeB = [180 - 30 * min(1, i / 5) + 8 * math.sin(i * 1.7) + rs.uniform(-12, 12) for i in range(15)]
sk = lambda i, t: edgeA[i] + (edgeB[i] - edgeA[i]) * t
v, f = [], []
for i, p in enumerate(PV):
    for t in np.linspace(0, 1, AZN):
        az = sk(i, t)
        rr = .582 - .05 * smoothstep(p, 40, 88) + .007 * math.sin(p * .5 + az * .12) + .006 * math.sin(az * .3 + p * .14)
        v.append([float(x) for x in dome(p, az, rr)])
f = [(i * AZN + j, (i + 1) * AZN + j, (i + 1) * AZN + j + 1, i * AZN + j + 1) for i in range(14) for j in range(AZN - 1)]
yoke = out(Geo(v, f, mat='cloth', sharp=80), PO)
shade(yoke, 'crimson', lo=.2, hi=1, mott=.35)
band = np.repeat(np.arange(14), AZN - 1)
yc = PAL['crimson']
yoke = crisp(yoke, [None, PAL['white'][2], PAL['gold'][1]], [2 if b in (9, 10) else 1 if b in (8, 11) else 0 for b in band])
yoke.mottle('#5a1020', 6, .35, 3)
on_pad(yoke.surface('weave', 1, .8))
YK = np.array(v).reshape(15, AZN, 3)
for i, c, off in ((8, 'gold', -.012), (12, 'gold', .012), (3, 'crimson', 0)):  # seams of the shoulder stripes
    P = smooth(YK[i, 1:-1], 1)
    N = P - PO
    N /= np.linalg.norm(N, axis=1)[:, None]
    if not off:
        on_pad(strap(P + N * .002, N, .022, .005, prof=[(-1, 0), (-.6, 1), (.6, 1), (1, 0)]).paint(PAL['crimson'][0]))
        off = .02
    on_pad(stitches(P + N * .002, N, .036, .021, .006, .005, off=off).paint(PAL[c][1 if c == 'gold' else 3]))
rag = []
for i in range(14):
    for e, s in ((0, -1), (AZN - 1, 1)):
        p, q = YK[i, e], YK[i, e - s * 2]
        n = p - PO
        n /= np.linalg.norm(n)
        d = p - q
        d /= np.linalg.norm(d)
        for k in range(2):
            pp = p + (YK[i + 1, e] - p) * (k / 2)
            rag.append(shred(pp - d * .015, d + (0, 0, rs.uniform(-.4, .1)), n, rs.uniform(.05, .13), rs.uniform(.045, .075), rs.uniform(-.1, .5)))
on_pad(cat(rag).paint(PAL['crimson'][1]).tint(PAL['crimson'][2], .35).mottle(PAL['crimson'][0], 8, .6).use('cloth'))

# straps and buckles tying the pads to the chest, front and back
for y, tr_y in ((-1, 1), (1, -1)):
    for x0, z0, x1, z1 in ((.6, 1.98, .36, 1.88), (.64, 1.86, .43, 1.76)):
        P, N = lay(JER, [(x0, y * 1.0, z0), ((x0 + x1) / 2, y * 1.0, (z0 + z1) / 2), (x1, y * 1.0, z1)], (0, tr_y, 0), .008, 4)
        for s in SIDES:
            g = strap(P * A(s, 1, 1), N * A(s, 1, 1), .055, .012).paint(PAL['black'][1])
            on_torso(g.surface('leather', .7))
            on_torso(stitches(P * A(s, 1, 1) + N * A(s, 1, 1) * .012, N * A(s, 1, 1), .03, .016, .005, .003, off=.018).paint(PAL['gold'][1]))
            e, n = P[-2] * A(s, 1, 1), N[-2] * A(s, 1, 1)
            d = (P[-1] - P[0]) * A(s, 1, 1)
            bk = extrude([(-.045, -.04), (.045, -.04), (.045, .04), (-.045, .04)], .018, .004)
            on_torso(bk.aim(e + n * .014, d, n).paint(PAL['gold'][1]).tint(PAL['gold'][2], .4).use('metal'))
            on_torso(extrude([(-.026, -.022), (.026, -.022), (.026, .022), (-.026, .022)], .008, 0).aim(e + n * .024, d, n).paint('#2b1c33').use('metal'))
            on_torso(tube([e + n * .03 - d * .12, e + n * .034, e + n * .03 + d * .15], .006, sides=5, res=1).paint(PAL['gold'][2]).use('metal'))

# neck roll behind the helmet
a = np.linspace(-20, 200, 25)
P = np.stack([.4 * np.cos(np.radians(a)), .03 + .36 * np.sin(np.radians(a)), 2.3 + .05 * np.sin(np.radians(a))], 1)
r = .075 + .01 * np.sin(np.arange(25) * math.pi / 2)
roll = tube(P, r, sides=12, res=2)
shade(roll, 'white', lo=.15, hi=1, mott=.3)
m.add(roll.use('cloth').surface('leather', 1.2), 'chest')
rl = tree(roll)
for i in range(2, 23, 3):
    d = P[i + 1] - P[i - 1]
    q, n = ring_path(rl, P[i] - d, P[i] + d, .5, 14, .2)
    m.add(strap(q, n, .03, .008, closed=True).paint(PAL['crimson'][1]), 'chest')

# ---------------------------------------------------------------- sleeves

ua = lambda t: SH + (EL - SH) * t
AXU = (EL - SH) / np.linalg.norm(EL - SH)
S1 = np.cross(AXU, (0, 1, 0))
S1 /= np.linalg.norm(S1)
S2 = np.cross(AXU, S1)
rs = np.random.RandomState(41)
SN = 32
jagd = np.array([.0 if i % 2 else rs.uniform(.03, .13) for i in range(SN)]) + .04 * np.sin(np.arange(SN) * .39)
WS = [0, .12, .26, .33, .4, .52, .59, .66, .8, .93, 1]


def sleeve(i, w, up=0.0):
    a = 2 * math.pi * i / SN
    s = .02 + (.6 - jagd[i % SN] - .02) * w
    rad = .222 + .025 * w + .01 * math.sin(a * 5 + w * 7) + .008 * math.sin(a * 9 - w * 9) + up
    return ua(s) + (S1 * math.cos(a) * 1.05 + S2 * math.sin(a)) * rad + A(0, .02, .0)


v = [sleeve(i, w) for i in range(SN) for w in WS]
nw = len(WS)
f = [(i * nw + j, ((i + 1) % SN) * nw + j, ((i + 1) % SN) * nw + j + 1, i * nw + j + 1) for i in range(SN) for j in range(nw - 1)]
sl = out(Geo(v, f, mat='cloth', sharp=80), ua(.3))
shade(sl, 'crimson', lo=.15, hi=1, mott=.35)
sl = crisp(sl, [None, PAL['white'][2], PAL['gold'][1]], [[0, 0, 1, 2, 2, 2, 1, 0, 0, 0][j] for i in range(SN) for j in range(nw - 1)])
sl = sl.mottle('#6a2030', 7, .3, 5)
SLB = ['clav.L', 'arm1.L']
slw = ('fn', SLB, lambda v: [np.clip(1 - smoothstep(np.abs(v[:, 0]), .7, .9), 1e-4, 1), np.clip(smoothstep(np.abs(v[:, 0]), .7, .9), 1e-4, 1)])
li = Geo([sleeve(i, w, -.02) for i in range(SN) for w in (.5, 1)], [(2 * i, 2 * ((i + 1) % SN), 2 * ((i + 1) % SN) + 1, 2 * i + 1) for i in range(SN)], mat='cloth').paint('#4d0717')
rag = cat([shred(sleeve(i, .97), AXU + A(0, 0, -.4) + rs.uniform(-.3, .3, 3), sleeve(i, 1) - ua(.6), rs.uniform(.04, .1), .05, rs.uniform(-.1, .4)) for i in range(SN)])
for g in (sl.surface('weave', 1, .8), li, rag.paint(PAL['crimson'][1]).tint(PAL['crimson'][2], .3).use('cloth')):
    for s in SIDES:
        q = g.copy() if s > 0 else g.mirrored()
        q.w = slw if s > 0 else ('fn', ['clav.R', 'arm1.R'], slw[2])
        m.add(q)

# ---------------------------------------------------------------- elbow pads, tape, gloves

AX1, AX2 = (EL - SH) / np.linalg.norm(EL - SH), (WR - EL) / np.linalg.norm(WR - EL)
fa = lambda t: EL + (WR - EL) * t
SD = {1: '.L', -1: '.R'}


def put(g, bone, s=1):
    """Add to his left arm or leg (s=1), or mirrored to the right (s=-1)."""
    g = g.copy()
    return m.add(g if s > 0 else g.mirrored(), bone[:-2] + SD[s])


for s in SIDES:
    P = [EL - AX1 * .12, EL - AX1 * .05, EL + (AX2 - AX1) * .012 + (0, .012, 0), EL + AX2 * .06, EL + AX2 * .13]
    slv = tube(P, [.158, .168, .172, .172, .163], sides=18, res=3, cap='none')
    slv.v += slv.normals() * (.007 * np.sin(slv.p0[:, 2] * 95))[:, None]
    shade(slv, 'black' if s > 0 else 'white', lo=.25, hi=1, mott=.35)
    g = slv if s > 0 else slv.mirrored()
    m.add(g.use('cloth'), bones=['arm1' + SD[s], 'arm2' + SD[s]], power=5)
    # hard cap on the point of the elbow: three hinged shells
    back = A(.12, 1, -.05)
    for k, (off, w, h, bul) in enumerate(((-.1, .2, .13, .05), (.1, .2, .13, .05), (0, .23, .17, .075))):
        cap = plate([(-w / 2, -h * .35), (-w * .3, -h / 2), (w * .3, -h / 2), (w / 2, -h * .35), (w / 2, h * .35), (w * .3, h / 2), (-w * .3, h / 2), (-w / 2, h * .35)], .03, bul, 4, 2).bend_z(.17)
        cap.aim(EL + (AX1 + AX2) / 2 * off + (0, .165 if k < 2 else .178, -.01), (AX1 + AX2) / 2, back)
        shade(cap, ['crimson', 'crimson', 'gold'][k], lo=.3, hi=1, mott=.3)
        put(cap.use('metal').surface('smooth'), 'arm2.L' if off >= 0 else 'arm1.L', s)
    CT = tree(cap)
    rs = np.random.RandomState(50 + s)
    sc = []
    for i in range(9):  # scuffs
        c = EL + (rs.uniform(-.07, .07), 0, rs.uniform(-.06, .06))
        d = rs.uniform(-.045, .045, 3)
        P, N = lay(CT, [c - d, c, c + d], (0, -1, 0), .001, 2, .5)
        sc.append(strap(P, N, .012, .003, taper=((0, .5, 1), (.2, 1, .1)), prof=[(-1, 0), (0, 1), (1, 0)]).paint('#fff3b4' if i % 2 else '#7a3c10'))
    put(cat(sc).use('metal').surface('smooth'), 'arm2.L', s)
    for t, b, w in ((-.105, 'arm1.L', .04), (.125, 'arm2.L', .04)):
        d = AX1 if t < 0 else AX2
        q, n = ring_path(tree(slv.mirrored() if s < 0 else slv), (EL + d * (t - .03)) * (s if False else 1), EL + d * (t + .03), .5, 20, .4)
        put(strap(q, n, w, .012, closed=True).paint(PAL['crimson'][1]), b, s)
        put(stitches(q + n * .012, n, .03, .016, .005, .003).paint(PAL['gold'][2]), b, s)

# forearm: turf tape on his right, a play-card wristband on his left
m.add(coil(ARM, fa(.36), fa(.62), 0, 1, 4.2, .05, .008, 14, seed=2).paint('#f2ebe2').mottle('#b89f92', 12, .7).mottle(MUD, 7, .35, 4).surface('weave', .6).mirrored(), 'arm2.R')
q, n = ring_path(ARM, fa(.5), fa(.6), .5, 22)
m.add(shade(strap(q, n, .17, .02, closed=True, prof=[(-1, -.3), (-1, .8), (-.85, 1), (.85, 1), (1, .8), (1, -.3)]), 'crimson', lo=.3, mott=.3), 'arm2.L')
c, n0 = drop(ARM, fa(.55) + (0, -.05, .5), (0, .1, -1))
card = extrude([(-.075, -.06), (.075, -.06), (.075, .06), (-.075, .06)], .014, .004).bend_x(.2)
m.add(card.copy().aim(c + n0 * .024, (0, -1, 0), n0).paint('#fff5dc').use('cloth').surface('smooth'), 'arm2.L')
play = []
for i, (x, z, L) in enumerate(((-.05, .035, .05), (-.05, .012, .035), (-.05, -.012, .045), (-.05, -.036, .03))):  # a chalked play: routes, an O and an X
    play.append(extrude([(x, z - .004), (x + L, z - .004), (x + L, z + .004), (x, z + .004)], .004, 0))
for a in (45, -45):
    play.append(extrude([(-.018, -.004), (.018, -.004), (.018, .004), (-.018, .004)], .004, 0).rot(0, a, 0).move(.045, 0, .025))
play.append(ring(.014, .004, 10, 4).rot(90, 0, 0).move(.045, 0, -.025))
m.add(cat(play).aim(c + n0 * .036, (0, -1, 0), n0).paint('#8d1230').use('cloth').surface('smooth'), 'arm2.L')
for s in SIDES:
    put(coil(ARM, fa(.74), fa(.98), 0, 1, 3.4, .06, .009, 14, seed=6 + s).paint('#f7f1e6').mottle('#bfa89a', 12, .7).surface('weave', .6), 'arm2.L', s)
    c, n0 = drop(ARM, fa(.86) + (0, -.06, .5), (0, .1, -1))
    put(extrude([(-.02, 0), (.022, .004), (.014, .07), (-.012, .06)], .008, 0).aim(c + n0 * .02, AX2 * .6 + A(.2, -.6, .3), n0).paint('#f7f1e6').use('cloth'), 'arm2.L', s)

# gloves, built in hand space and then turned into place
hs_ = lambda g: (setattr(g, 'v', g.v @ HM.T + WR), g)[1]  # noqa
palm = fuse([block((.2, .27, .115), (.92, .92), .03, 2).move(.125, -.005, 0), tube([(-.05, 0, 0), (.06, 0, 0)], [(.105, .085), (.125, .075)], sides=16),
             ball((.075, .07, .06)).move(.08, -.115, -.025), ball((.08, .06, .04)).move(.12, .06, -.05)], voxel=.022, tris=1500)
shade(palm, 'crimson', lo=.2, hi=.95, mott=.35, scale=9)
palm.tint(PAL['leather'][0], lambda v, n: smoothstep(-n[:, 2], .3, .7) * .8)
PALM = tree(palm)
cuff = strap([(-.045, math.cos(t) * .118, math.sin(t) * .1) for t in np.linspace(0, 2 * math.pi, 21)[:-1]], [(0, math.cos(t), math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]],
             .075, .014, closed=True)
bits = [(palm.use('cloth').surface('leather'), 0), (shade(cuff, 'gold', lo=.4, mott=.2).surface('leather', .8), 0)]
for y, z in ((-.09, .062), (0, .066), (.085, .062)):  # knuckle guards and metacarpal bars
    kn = plate([(-.036, -.04), (.036, -.04), (.04, .02), (0, .046), (-.04, .02)], .024, .026, 2, 2).aim((.2, y, z), (1, 0, .1), (0, 0, 1))
    bits.append((shade(kn, 'gold', 'x', lo=.4, hi=1, mott=.2).use('metal'), 0))
    for x in (.04, .085, .13):
        bits.append((block((.035, .062, .026), .8, .008, 1).move(x, y * .92, z + .004).paint(PAL['white'][1]).tint(PAL['white'][0], .2).use('cloth').surface('leather', .6), 0))
wst = strap([(0, .125, .02), (.0, .09, .075), (.0, 0, .09), (0, -.09, .075), (0, -.125, .02)], [(0, 1, .2), (0, .5, 1), (0, 0, 1), (0, -.5, 1), (0, -1, .2)], .04, .01)
bits.append((wst.paint(PAL['black'][1]).surface('leather', .7), 0))
bits.append((extrude([(-.03, -.028), (.03, -.028), (.03, .028), (-.03, .028)], .016, .004).aim((0, .03, .1), (1, 0, 0), (0, 0, 1)).paint(PAL['gold'][2]).use('metal'), 0))
for g, _ in bits:
    m.add(hs_(g), 'hand.L', mirror=True)


def finger(p0, p1, r, bones, tape, seed):
    p0, p1 = A(*p0), A(*p1)
    up_ = A(0, 0, 1)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    for k, b in enumerate(bones):
        a, e = (p0, p0 + (p1 - p0) * .5) if k == 0 else (p0 + (p1 - p0) * .5, p1)
        if k == 0:
            g = shade(tube([a - d * .035, a, (a + e) / 2, e], [r * .95, r * 1.1, r * 1.03, r * 1.08], sides=10, res=2), 'crimson', lo=.2, hi=.95, mott=.3).use('cloth').surface('leather', .8)
            m.add(hs_(g), b, mirror=True)
            cf = strap([e + (0, math.cos(t) * r * 1.08, math.sin(t) * r * 1.08) for t in np.linspace(0, 6.283, 13)[:-1]], [(0, math.cos(t), math.sin(t)) for t in np.linspace(0, 6.283, 13)[:-1]], .02, .009, closed=True)
            m.add(hs_(cf.paint(PAL['gold'][1])), b, mirror=True)
            for x in (.3, .68):
                pl = plate([(-r * .7, -.022), (r * .7, -.022), (r * .78, .016), (0, .032), (-r * .78, .016)], .018, .016, 2, 1).aim(a + (e - a) * x + up_ * r * 1.02, d, up_)
                m.add(hs_(shade(pl, 'white', lo=.3, mott=.2).use('metal').surface('leather', .6)), b, mirror=True)
        else:
            g = hide(tube([a - d * .03, a, (a + e) / 2, e - d * .012], [r * .95, r * .98, r * 1.0, r * .82], sides=10, res=2), lo=.25, hi=.95, mott=.3)
            m.add(hs_(g.surface('cracked', .45)), b, mirror=True)
            for t in tape:
                c = a + (e - a) * t
                q = [c + d * .006 * math.sin(3 * u) + (0, math.cos(u) * r, math.sin(u) * r) for u in np.linspace(0, 6.283, 13)[:-1]]
                g = strap(q, [(0, math.cos(u), math.sin(u)) for u in np.linspace(0, 6.283, 13)[:-1]], .034, .008, closed=True)
                m.add(hs_(g.paint('#f7f1e6').mottle('#bfa89a', 16, .7, seed)), b, mirror=True)
            nail = plate([(-r * .8, -.03), (r * .8, -.03), (r * .92, .02), (r * .5, .052), (-r * .5, .052), (-r * .92, .02)], .03, .022, 2, 2).bend_z(r * 1.1)
            nail.aim(e - d * .012 + up_ * r * .45, d + up_ * -.3, up_ + d * .5)
            m.add(hs_(shade(nail, 'horn', 'x', lo=.0, hi=1.0, mott=.3, scale=14)).use('bone').surface('growth', .5), b, mirror=True)
            m.add(hs_(strap([e - d * .05 + (0, math.cos(u) * r * .95, r * .35 + math.sin(u) * r * .65) for u in np.linspace(.1, 3.04, 7)], [(0, math.cos(u), math.sin(u)) for u in np.linspace(.1, 3.04, 7)], .016, .009)
                      .paint(PAL['hide'][0]).use('skin')), b, mirror=True)


for i, q in enumerate(FING):
    finger(A(*q), A(*q) + (.27, 0, -.04), .051 - .003 * (i == 2), (f'f{i}a.L', f'f{i}b.L'), [(.3,), (.22, .62), (.45,)][i], i)
finger((.07, -.12, -.03), (.25, -.265, -.055), .05, ('tha.L', 'thb.L'), (.35,), 5)

# ---------------------------------------------------------------- trousers

pel = [ball((.5, .42, .27), 28, 14).move(0, .02, 1.1), ball((.3, .24, .24)).move(0, .24, 1.12),
       tube([(0, .02, .98), (0, .02, 1.24)], [(.44, .4), (.52, .455)], sides=24, cap='flat')]
legs = []
for s in SIDES:
    legs.append(tube([(s * .27, .03, 1.12), (s * .345, .0, .96), (s * .405, -.02, .78), (s * .43, -.03, .65), (s * .435, -.02, .53)],
                     [(.25, .29), (.26, .28), (.225, .235), (.19, .2), (.185, .19)], sides=20))
trs = fuse(pel + legs, voxel=.033, smooth=5, tris=7000)
n = trs.normals()
v = trs.v
fold = .013 * np.sin(v[:, 2] * 55 + 9 * np.abs(v[:, 0]) + 5 * np.sin(v[:, 1] * 6)) * (np.exp(-((v[:, 2] - .99) / .06) ** 2) + np.exp(-((v[:, 2] - .58) / .06) ** 2) + .25)
trs.v = v + n * fold[:, None]
shade(trs, 'gold', lo=.12, hi=1.0, mott=.3)
trs.tint(MUD, lambda v, n: smoothstep(ridge_noise(v, 5, 7), .02, .25) * smoothstep(v[:, 2], .95, .6) * .75)
trs.tint(GRASS, lambda v, n: smoothstep(ridge_noise(v, 6, 4), .2, .34) * (v[:, 0] > 0) * smoothstep(v[:, 2], 1.0, .8) * .6)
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


on_legs(cull(trs.use('cloth').surface('weave', 1, .8), lambda c: c[:, 2] > 1.19))
rs = np.random.RandomState(61)
for s in SIDES:
    lax = lambda z: A(s * np.interp(z, [.5, .66, 1.12], [.44, .43, .31]), np.interp(z, [.5, .66, 1.12], [-.02, -.03, .02]), z)
    for off, w, c, t in ((0, .13, PAL['white'][1], .006), (0, .08, PAL['crimson'][1], .011)):
        pts = [lax(z) + (s * .7, .03, 0) for z in np.linspace(1.17, .54, 14)]
        P, N = lay(TRS, pts, (-s, 0, 0), .002)
        P = smooth(P, 1)
        on_legs(strap(P, N, w, t).paint(c))
        if w > .1:
            for o in (-.052, .052):
                on_legs(stitches(P + N * t, N, .034, .018, .005, .003, off=o).paint(PAL['gold'][0]))
    # thigh guard: white shell, gold ribs, crimson trim
    c, n = drop(TRS, (s * .385, -.8, .885), (0, 1, 0))
    n = n * (1, 1, .2)
    og = [(-.105, -.075), (-.05, -.12), (.05, -.12), (.105, -.075), (.12, .07), (.07, .125), (-.07, .125), (-.12, .07)]
    tp = lambda g: m.add(g.aim(c + n * .012, (s * -.05, .06, 1), n), 'leg1' + SD[s])
    tp(shade(plate(np.array(og) * 1.13, .02, .02, 2, 2).bend_z(.24), 'crimson', lo=.35, mott=.3).use('cloth').surface('leather', .8))
    tp(shade(plate(og, .05, .045, 4, 2).bend_z(.26), 'white', lo=.3, hi=1, mott=.35).tint(MUD, lambda v, n: smoothstep(ridge_noise(v, 9, 3 + s), .1, .35) * .5).use('metal').surface('smooth'))
    for x, h in ((-.055, .07), (0, .09), (.055, .07)):
        tp(shade(plate([(-.017, -h), (.017, -h), (.021, 0), (.017, h), (-.017, h), (-.021, 0)], .02, .012, 2).move(x, -.074 + abs(x) * .35, 0).bend_z(.4), 'gold', lo=.4, mott=.2).use('metal'))
    tp(cat([stud((x, -.05, z), (0, -1, 0), .014) for x, z in ((-.09, -.06), (.09, -.06), (-.095, .06), (.095, .06))]).paint(PAL['gold'][2]).use('metal'))
    # knee pad: quilted shell, cup and strap
    K = lambda x_, z_: drop(TRS, (s * .43 + x_, -.8, z_), (0, 1, 0))
    for (o, lf, pal, bl) in (([(-.13, .56), (-.08, .52), (.08, .52), (.13, .56), (.14, .72), (.09, .77), (-.09, .77), (-.14, .72)], .03, 'white', .03),
                             ([(-.085, .6), (-.05, .57), (.05, .57), (.085, .6), (.09, .69), (.05, .73), (-.05, .73), (-.09, .69)], .062, 'crimson', .035)):
        g = decal([o], K, .035, lf, .04, 50)
        c = np.mean(o, 0)
        e = np.abs((g.v[:, [0, 2]] - (c + (s * .43, 0)))) / (.13, .12)
        g.v[:, 1] -= bl * np.clip(1 - (e ** 2).sum(1), 0, 1)
        shade(g, pal, lo=.3, hi=1, mott=.3).tint(MUD, lambda v, n: smoothstep(ridge_noise(v, 8, 2), .05, .3) * .5)
        m.add(g.use('metal' if pal == 'crimson' else 'cloth').surface('smooth' if pal == 'crimson' else 'leather'), 'leg2' + SD[s])
        KT = tree(g)
    m.add(studs(*zip(*[(lambda h: (h[0] + h[1] * .032, h[1]))(K(x, z)) for x, z in ((-.115, .575), (.115, .575), (-.118, .72), (.118, .72))]), r=.015).paint(PAL['gold'][2]), 'leg2' + SD[s])
    for x in (-.03, .03):
        P, N = lay(KT, [(s * .43 + x, -1, .6), (s * .43 + x * 1.3, -1, .65), (s * .43 + x, -1, .7)], (0, 1, 0), .001, 3)
        m.add(strap(P, N, .014, .006).paint(PAL['gold'][1]).use('metal'), 'leg2' + SD[s])
    # gathered cuff under the knee
    q, n = ring_path(TRS, (s * .435, -.02, .56), (s * .435, -.02, .52), .5, 26, .5)
    g = strap(q, n, .055, .016, closed=True)
    m.add(shade(g, 'crimson', lo=.3, mott=.2), 'leg2' + SD[s])
    m.add(stitches(q + n * .016, n, .036, .03, .006, .004, 90).paint(PAL['gold'][1]), 'leg2' + SD[s])

# seat seams, a crimson yoke line and a badge pocket behind
P, N = lay(TRS, [(0, 1, z) for z in (1.15, 1.02, .92, .86)], (0, -1, 0), .002, 4)
on_legs(strap(P, N, .03, .006).paint(PAL['crimson'][1]))
for o in (-.026, .026):
    on_legs(stitches(P, N, .034, .02, .006, .004, off=o).paint(PAL['gold'][0]))
for s in SIDES:
    P, N = lay(TRS, [(s * .06, 1, 1.0), (s * .2, 1, 1.04), (s * .34, 1, 1.09), (s * .46, 1, 1.13)], (0, -1, 0), .002, 4)
    on_legs(strap(P, N, .02, .006).paint(PAL['crimson'][1]))
    on_legs(stitches(P, N, .034, .02, .006, .004, off=.022).paint(PAL['gold'][0]))
b = np.array(BADGE) * (-1.1, 1.1) + (.27, .93)
bk_ = lambda x, z: drop(TRS, (-x, .8, z), (0, -1, 0))
on_legs(decal([b.mean(0) + (b - b.mean(0)) * 1.2], bk_, .05, .005, .006).paint(PAL['white'][2]))
on_legs(decal([b], bk_, .05, .01, .006).paint(PAL['crimson'][1]))

# belt, loops, buckle, laced fly
a = np.linspace(0, 360, 49)[:-1]
W0 = 1.205


def waist(a, z, up=0):
    h, n = drop(TRS, (math.cos(math.radians(a)) * .9, math.sin(math.radians(a)) * .9, z), (-math.cos(math.radians(a)), -math.sin(math.radians(a)), 0), 0)
    c = A(*[float(x) for x in torso(a, z, .012)])
    return np.where(np.linalg.norm(h[:2]) > np.linalg.norm(c[:2]), h, c) + n * up


P = smooth([waist(t, W0) for t in a], 2, True)
N = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a)), a * 0 + .08], 1)
hp = lambda g: m.add(g, 'hips')
hp(shade(strap(P - (0, 0, .035), N, .13, .014, closed=True), 'crimson', lo=.3, mott=.25))
hp(strap(P, N, .075, .03, closed=True).paint(PAL['black'][1]).mottle(PAL['black'][2], 10, .5).surface('leather'))
for o in (-.028, .028):
    hp(stitches(np.vstack([P, P[:1]]) + np.vstack([N, N[:1]]) * .03, np.vstack([N, N[:1]]), .034, .02, .006, .004, off=o).paint(PAL['gold'][1]))
for t in (-150, -120, -58, -28, 5, 35, 65, 95, 125, 160, 185):
    i = np.argmin(np.abs((a - t + 180) % 360 - 180))
    hp(shade(strap([P[i] + (0, 0, z) + N[i] * u for z, u in ((-.07, .015), (-.045, .034), (.045, .034), (.06, .012))], [N[i]] * 4, .04, .012), 'crimson', lo=.4, mott=.2))
i = np.argmin(np.abs(a - 270))
bp = P[i] + (0, -.07, -.02)
hp(shade(plate([(-.11, -.065), (.11, -.065), (.125, 0), (.11, .065), (-.11, .065), (-.125, 0)], .02, .012, 3).move(*bp), 'gold', lo=.35, hi=1, mott=.2).use('metal').surface('engraved', .7))
hp(strap([bp + (.1 * math.cos(t), -.014, .055 * math.sin(t)) for t in np.linspace(0, 6.283, 21)[:-1]], [(0, -1, 0)] * 20, .012, .01, closed=True).paint(PAL['gold'][2]).use('metal'))
BVB = tree(m.parts[-2])
for g_, lf, cc in ((1.15, .004, PAL['crimson'][0]), (1, .01, PAL['white'][2])):  # the horn badge again
    b = np.array(BADGE) * .62 * (g_ if g_ > 1 else 1) + (.004, -.002)
    hp(decal([b], lambda x, z: drop(BVB, bp + (x, -.3, z), (0, 1, 0), 0), .03, lf, .004).paint(cc).use('metal').surface('smooth'))
hp(studs([bp + (s * .105, -.018, 0) for s in SIDES], [A(0, -1, 0)] * 2, .012).paint(PAL['white'][2]))
fl = lambda x, z: drop(TRS, (x, -.8, z), (0, 1, 0))
for s in SIDES:
    pts = [fl(s * .035, z) for z in np.linspace(1.13, .98, 6)]
    on_legs(strap([p + n * .002 for p, n in pts], [n for _, n in pts], .035, .01).paint(PAL['crimson'][1]))
    on_legs(studs([p + n * .01 for p, n in pts[:5]], [n for _, n in pts[:5]], .01).paint(PAL['gold'][2]))
for i, z in enumerate(np.linspace(1.13, 1.0, 5)):
    for s in SIDES:
        h = [fl(-s * .035, z), fl(0, z - .013), fl(s * .035, z - .026)]
        on_legs(strap([p + n * (.02 + .004 * s) for p, n in h], [n for _, n in h], .013, .008).paint(PAL['white'][2]))
for s in SIDES:  # the bow
    p, n = fl(0, 1.0)
    p = p + n * .025
    on_legs(tube([p, p + (s * .05, -.02, .012), p + (s * .075, -.02, -.012), p + (s * .04, -.01, -.022), p], .0075, sides=5, res=4).paint(PAL['white'][2]).use('cloth').surface('smooth'))
    on_legs(tube([p, p + (s * .02, -.02, -.04), p + (s * .035, -.012, -.1)], .0075, sides=5, res=3).paint(PAL['white'][2]).use('cloth').surface('smooth'))

# ---------------------------------------------------------------- socks and cleats

sock = lambda z: (.135 + .048 * math.sin(math.pi * np.clip((z - .2) / .34, 0, 1) ** .8), .145 + .05 * math.sin(math.pi * np.clip((z - .2) / .34, 0, 1) ** .8))
zs = [.17, .2, .235, .27, .3, .315, .35, .365, .4, .415, .45, .465, .5, .54]
cols = [1, 0, 0, 0, 2, 1, 1, 2, 0, 2, 1, 2, 0]  # crimson, white, gold hoops
for s in SIDES:
    cen = lambda z: (.45 + (.436 - .45) * (z - .2) / .34, .05 - .055 * (z - .2) / .34 + .03 * math.sin(math.pi * np.clip((z - .2) / .34, 0, 1)))
    g = sheet(lambda u, w: (np.vectorize(lambda z: cen(z)[0])(w) + np.vectorize(lambda z: sock(z)[0])(w) * np.cos(u) * (1 + .03 * np.sin(u * 3 + w * 40)),
                            np.vectorize(lambda z: cen(z)[1])(w) + np.vectorize(lambda z: sock(z)[1])(w) * np.sin(u) * (1 + .03 * np.sin(u * 2 + w * 55)), w + .004 * np.sin(u * 4)),
              np.linspace(0, 2 * math.pi, 27)[:-1], zs, wrap=True)
    out(g, (.44, .03, .36))
    g = crisp(g, [PAL['crimson'][1], PAL['white'][1], PAL['gold'][1]], [cols[j] for i in range(26) for j in range(13)])
    g.mottle(MUD, 8, .55, 3 + s).tint('#3a0614', lambda v, n: smoothstep(v[:, 2], .3, .17) * .5)
    put(g.surface('weave', .8), 'leg2.L', s)

FO = [(-.15, .2), (-.175, .06), (-.165, -.08), (-.2, -.2), (-.215, -.31), (-.17, -.39), (-.11, -.385), (-.075, -.43), (0, -.45), (.075, -.43), (.11, -.385), (.17, -.39), (.215, -.31), (.2, -.2), (.165, -.08), (.175, .06), (.15, .2), (.07, .255), (-.07, .255)]
SOLEZ = .075
for s in SIDES:
    FX = .45
    foot = [b[:-2] + '.L' for b in ('foot.L', 'toe.L')]
    fskin = lambda g: (setattr(g, 'w', ('fn', foot if s > 0 else [b[:-2] + '.R' for b in foot],
                                        lambda v: [np.clip(smoothstep(v[:, 1], -.29, -.15), 1e-4, 1), np.clip(1 - smoothstep(v[:, 1], -.29, -.15), 1e-4, 1)])), g)[1]

    def ft(g):
        g = g.copy() if s > 0 else g.mirrored()
        return m.add(fskin(g))
    so = spline(np.vstack([FO, FO[:1]]), 2)[:-1]
    for k, (z0, z1, gr, pal) in enumerate(((SOLEZ - .012, SOLEZ + .02, 1.03, 'black'), (SOLEZ + .02, SOLEZ + .036, 1.0, 'gold'), (SOLEZ + .036, SOLEZ + .07, .985, 'white'))):
        ys = so * gr
        rings = [np.stack([ys[:, 0] * q + FX, ys[:, 1] * q, np.full(len(ys), z)], 1) for q, z in ((.95, z0), (1, z0 + .006), (1, z1 - .004), (.96, z1))]
        nn_ = len(ys)
        v = np.vstack(rings + [rings[0][:nn_ // 2 + 1] * 0 + (FX, 0, z0)])[:4 * nn_]
        f = [(i * nn_ + j, i * nn_ + (j + 1) % nn_, (i + 1) * nn_ + (j + 1) % nn_, (i + 1) * nn_ + j) for i in range(3) for j in range(nn_)]
        for lay_, z_ in ((0, z0), (3, z1)):
            pairs = [(j, nn_ - 2 - j) for j in range((nn_ - 1) // 2)]
            for (a0, b0), (a1, b1) in zip(pairs[:-1], pairs[1:]):
                f.append((lay_ * nn_ + a0, lay_ * nn_ + a1, lay_ * nn_ + b1, lay_ * nn_ + b0))
        g = Geo(v, f, mat='cloth', sharp=35)
        out(g, (FX, -.1, (z0 + z1) / 2))
        ft(shade(g, pal, lo=.35, hi=1, mott=.45, scale=9).tint(MUD, lambda v, n: smoothstep(ridge_noise(v, 9, 3), .0, .25) * .6).surface('leather', .8))
    # upper: boot with a burst toe box
    up_g = fuse([tube([(FX, .16, .15), (FX, .02, .18), (FX, -.14, .165), (FX, -.27, .14)], [(.15, .1), (.165, .125), (.185, .1), (.19, .065)], sides=18),
                 tube([(FX, .06, .16), (FX, .05, .3)], [(.16, .165), (.155, .165)], sides=18), ball((.13, .1, .1)).move(FX, .15, .17)], voxel=.026, tris=2000)
    shade(up_g, 'white', lo=.25, hi=1, mott=.3)
    up_g.tint(PAL['crimson'][1], lambda v, n: smoothstep(v[:, 1], .06, .09))
    up_g.tint(MUD, lambda v, n: smoothstep(ridge_noise(v, 8, 6), -.05, .25) * smoothstep(v[:, 2], .26, .1) * .85)
    UP = tree(up_g)
    ft(up_g.use('cloth').surface('leather', 1.1))
    q, n = ring_path(UP, (FX, .05, .27), (FX, .05, .31), .6, 24, .4)
    ft(shade(strap(q, n, .06, .03, closed=True, prof=[(-1, -.6), (-.8, .7), (0, 1), (.8, .7), (1, -.6)]), 'crimson', lo=.4, mott=.2).surface('leather'))
    # stripes on the flanks, toe strap, laces
    for sd in SIDES:
        for i, y in enumerate((.0, -.055, -.11)):
            P, N = lay(UP, [(FX + sd * .5, y + .04, .25), (FX + sd * .5, y, .19), (FX + sd * .5, y - .05, .12)], (-sd, 0, 0), .001, 4)
            ft(strap(P, N, .028, .007, taper=((0, 1), (.6, 1.1))).paint(PAL['gold'][1] if i != 1 else PAL['crimson'][1]))
    tg = plate([(-.07, -.08), (.07, -.08), (.085, .05), (.05, .085), (-.05, .085), (-.085, .05)], .02, .02, 2, 2).bend_z(.14)
    ft(tg.aim((FX, -.165, .28), (0, .02, 1), (0, -1, .1)).paint(PAL['crimson'][1]).tint(PAL['crimson'][0], .25).use('cloth').surface('leather'))
    for i in range(5):
        y, z = -.335 + .034 * i, .0
        for sd in SIDES:
            pts = [(FX - sd * .07, y - .012, .6), (FX, y, .6), (FX + sd * .07, y + .022, .6)]
            P, N = lay(UP, pts, (0, .25, -1), .012 + .004 * sd + .012 * (i > 2), 3)
            ft(strap(P, N, .018, .009).paint('#fffaf0'))
        ft(studs(*zip(*[drop(UP, (FX + sd * .078, y, .6), (0, .25, -1)) for sd in SIDES]), r=.013).paint(PAL['gold'][2]))
    P, N = lay(UP, [(FX - .5 * math.cos(t), -.265 - .02 * math.sin(t), .12 + .5 * math.sin(t)) for t in np.linspace(.15, 2.99, 13)], ('axis', (FX, -.6, .12), (FX, .2, .12)), .001)
    ft(strap(P, N, .055, .014).paint(PAL['black'][1]).surface('leather', .7))
    ft(stitches(P + N * .014, N, .032, .02, .006, .004).paint(PAL['gold'][1]))
    # three thick toes bursting out of the torn front
    for x, w, L in ((-.125, .072, .11), (0, .085, .15), (.125, .072, .11)):
        t0 = A(FX + x * .9, -.27, .145)
        toe = tube([t0, t0 + (x * .25, -.07, .0), t0 + (x * .4, -L - .02, -.028)], [(w * 1.0, .06), (w * 1.05, .064), (w * .9, .048)], sides=12, res=3)
        ft(hide(toe, lo=.1, hi=.9, mott=.4).surface('cracked', .5))
        nl = plate([(-w * .92, -.035), (w * .92, -.035), (w * 1.0, .02), (w * .75, .062), (0, .074), (-w * .75, .062), (-w * 1.0, .02)], .045, .028, 4, 2).bend_z(w * 1.25)
        ft(shade(nl.aim(t0 + (x * .46, -L - .052, -.018), (0, -.45, .9), (x * .8, -1, -.28)), 'horn', (0, -.6, -.8), lo=.0, hi=1.05, mott=.3, scale=12).use('bone').surface('growth', .6))
        ft(tube([t0 + (x * .4 + w * .85 * math.cos(u), -L - .02 + .03 * math.sin(u), -.03 + .062 * math.sin(u)) for u in np.linspace(0, math.pi, 8)], .013, sides=6, res=1).paint(PAL['hide'][0]).use('skin'))
    torn = []
    for i, u in enumerate(np.linspace(.05, math.pi - .05, 13)):
        p, n = drop(UP, (FX + .4 * math.cos(u), -.29, .1 + .4 * math.sin(u)), (-math.cos(u), 0, -math.sin(u)), 0)
        torn.append(shred(p + n * .004 + (0, .02, 0), (0, -1, 0), n, .06 + .03 * (i % 3), .06, .5))
    ft(cat(torn).paint(PAL['white'][1]).tint(MUD, .3).use('cloth').surface('leather', .6))
    # spikes
    sp = []
    for x, y in ((-.15, -.3), (.15, -.3), (0, -.36), (-.15, -.17), (.15, -.17), (0, -.22), (-.11, .1), (.11, .1), (-.07, .2), (.07, .2)):
        sp.append(lathe([(.036, 0), (.036, .014), (.024, .022), (.011, .066), (0, .07)], 8, sharp=30).rot(180, 0, 0).move(FX + x, y, SOLEZ - .006))
    ft(cat(sp).paint(PAL['steel'][2]).tint(PAL['gold'][1], lambda v, n: smoothstep(v[:, 2], .045, .06)).use('metal'))
    hx = [lathe([(.05, 0), (.05, .02), (.03, .028)], 6, sharp=20).rot(180, 0, 0).move(FX + x, y, SOLEZ + .004) for x, y in ((-.15, -.3), (.15, -.3), (0, -.36), (-.11, .1), (.11, .1))]
    ft(cat(hx).paint(PAL['crimson'][1]).use('metal'))
    for sd in SIDES:  # heel spurs of cleat and an armoured heel cup
        ft(lathe([(.03, 0), (.024, .02), (0, .1)], 7, sharp=30).aim((FX + sd * .1, .225, .12), (sd * .45, 1, .25)).paint(PAL['gold'][2]).use('metal'))

# ---------------------------------------------------------------- loose gear: ball, towel, bottle, whistle

BC, BL, BR = m.bones['ball'][0], .31, .182
KB = BL / .27
prof = [(0, -BL)] + [(BR * (1 - (abs(x) / BL) ** 1.75) ** .82, x) for x in np.linspace(-.985 * BL, .985 * BL, 21)] + [(0, BL)]
bl = lathe(prof, 24, sharp=180)
bl.p0 = bl.v.copy()
a = np.arctan2(bl.v[:, 1], bl.v[:, 0])
bl.paint(PAL['leather'][1]).tint(PAL['leather'][2], lambda v, n: smoothstep(n[:, 0], .1, .9) * .7).tint(PAL['leather'][0], lambda v, n: smoothstep(np.abs(v[:, 2]), .19, .31) * .6)
bl.mottle(PAL['leather'][0], 9, .4)
bl = crisp(bl, [None, PAL['white'][2]], lambda c: ((np.abs(c[:, 2]) > .142 * KB) & (np.abs(c[:, 2]) < .19 * KB)).astype(int))
bone_ = lambda g: m.add(g.rot(0, 90, 0).move(*BC), 'ball')  # local z -> ball axis x, local -x -> up
rad = lambda z: BR * (1 - (min(abs(z), BL * .999) / BL) ** 1.75) ** .82
seams = []
for k in range(4):
    t = math.radians(45 + 90 * k)
    zz = np.linspace(-.255, .255, 15) * KB
    P = [(math.cos(t) * rad(z), math.sin(t) * rad(z), z) for z in zz]
    seams.append(strap(P, [(math.cos(t), math.sin(t), 0)] * 15, .012, .004, prof=[(-1, 0), (0, 1), (1, 0)]).paint('#3a140a'))
lace = [strap([(-rad(z) - .001, 0, z) for z in np.linspace(-.105, .105, 7)], [(-1, 0, 0)] * 7, .05, .006).paint(PAL['leather'][0])]
lace += [strap([(-rad(z) - .005, 0, z) for z in np.linspace(-.1, .1, 7)], [(-1, 0, 0)] * 7, .012, .01).paint('#fffaf0')]
for z in np.linspace(-.085, .085, 7):
    lace.append(strap([(-math.cos(u) * rad(z) - .008, math.sin(u) * rad(z), z) for u in (-.3, -.15, 0, .15, .3)], [(-1, 0, 0)] * 5, .013, .01).paint('#fffaf0'))
st = [stitches([(math.cos(u) * (rad(z) + .001), math.sin(u) * (rad(z) + .001), z) for u in np.linspace(0, 6.283, 25)], [(math.cos(u), math.sin(u), 0) for u in np.linspace(0, 6.283, 25)], .034, .02, .005, .003).paint('#5a2410')
      for z in (-.228, -.154, .154, .228)]
for g in (bl.use('cloth').surface('leather', .7), cat(seams).use('cloth').surface('smooth'), cat(lace).use('cloth').surface('smooth'), cat(st).use('cloth')):
    bone_(g)
bz = np.array([(x - .02, y) for x, y in np.array(BADGE) * .55])  # stamp on the panel under the laces
bone_(decal([bz], lambda x, z: ((lambda t, r: (A(math.cos(t) * r, math.sin(t) * r, x), A(math.cos(t), math.sin(t), 0)))(math.pi / 2 + z / .15, rad(x))), .03, .003, 0).paint(PAL['gold'][1]).use('cloth').surface('smooth'))

# towel tucked under the belt
TW = [b for b in m.bones if b.startswith('towel')]
wv = lambda x, z: .02 * np.sin(x * 34 + z * 5) * smoothstep(z, 1.2, .95) + .012 * np.sin(x * 60 - z * 9)
zt = [1.27, 1.2, 1.13, 1.06, .99, .92, .86, .84, .81, .79, .75, .73, .7, .68, .64, .62]
for up_, fl_ in ((.0, 1), (.018, -1)):
    g = sheet(lambda x, z: (-.43 - .02 * (1.2 - z) + x * (1 - .25 * smoothstep(z, 1.05, 1.22)) * .8, -.405 + .05 * np.abs(x + .02) * 6 - .06 * smoothstep(z, 1.25, 1.05) + wv(x, z) + up_, z + .012 * np.sin(x * 25)),
              np.linspace(-.125, .125, 13), zt)
    out(g, d=(0, -fl_, 0))
    ids = [1 if j in (7, 13) else 2 if j in (9, 10, 11) and False else 1 if j == 10 else 0 for i in range(12) for j in range(len(zt) - 1)]
    g = crisp(shade(g, 'white', lo=.3, hi=1, mott=.35), [None, PAL['crimson'][1]], ids)
    g.tint(MUD, lambda v, n: smoothstep(ridge_noise(v, 9, 8), .12, .35) * .5).tint(GRASS, lambda v, n: smoothstep(ridge_noise(v, 8, 2), .2, .4) * .5)
    m.add(g.surface('weave', 1.2, 1.3), bones=TW, power=5)
fr = [leaf(.05, .014, .006, .002, tip=.4, seg=2).aim((-.445 + x * .8, -.465 + .05 * abs(x + .02) * 6 + float(wv(x, .62)) + .009, .625 + .012 * math.sin(x * 25)), (x * .6, 0, -1)) for x in np.linspace(-.12, .12, 15)]
m.add(cat(fr).paint(PAL['white'][1]).use('cloth'), TW[-1])

# water bottle in a holster on his left hip
bt = lathe([(.0, 0), (.066, .0), (.074, .012), (.074, .06), (.066, .075), (.066, .1), (.074, .115), (.074, .2), (.055, .235), (.04, .245)], 16, sharp=40)
bt = crisp(shade(bt, 'gold', lo=.4, hi=1, mott=.15), [None, PAL['white'][2], PAL['crimson'][1]], lambda c: np.where((c[:, 2] > .125) & (c[:, 2] < .185), 1, np.where(c[:, 2] > .236, 2, 0)))
cap = lathe([(.05, .235), (.052, .275), (.036, .285), (.022, .29), (.02, .315), (.028, .32), (.026, .345), (.0, .35)], 14, sharp=30)
gr = cat([block((.008, .01, .034), 1, 0).move(.052 * math.cos(u), .052 * math.sin(u), .255) for u in np.linspace(0, 6.283, 15)[:-1]])
hol = lathe([(.0, -.012), (.085, -.012), (.09, .0), (.086, .1), (.092, .108), (.08, .11)], 16, sharp=35)
wt = lathe([(.0, .05), (.03, .05), (.034, .058), (.0, .07)], 6)
bot = [bt.use('metal').surface('smooth'), cap.paint(PAL['crimson'][1]).use('metal').surface('smooth'), gr.paint(PAL['crimson'][0]).use('metal').surface('smooth'), hol.paint(PAL['black'][1]).use('cloth').surface('leather', .7)]
bq = np.array(BADGE) * .3
for u in (-90, 40):
    c = lambda x, z, u=u: (A(math.cos(math.radians(u) + x / .075) * .075, math.sin(math.radians(u) + x / .075) * .075, .155 + z), A(math.cos(math.radians(u) + x / .075), math.sin(math.radians(u) + x / .075), 0))
    bot.append(decal([bq], c, .03, .003, 0).paint(PAL['crimson'][1]).use('metal').surface('smooth'))
for z in (.02, .08):
    bot.append(stitches([(.09 * math.cos(u), .09 * math.sin(u), z) for u in np.linspace(0, 6.283, 21)], [(math.cos(u), math.sin(u), 0) for u in np.linspace(0, 6.283, 21)], .028, .016, .005, .003).paint(PAL['gold'][1]))
bot.append(strap([(-.07, 0, .1), (-.085, 0, .16), (-.08, 0, .22)], [(-1, 0, 0)] * 3, .05, .01).paint(PAL['black'][1]).surface('leather', .7))
for g in bot:
    hp(g.rot(-6, 9, 20).move(.62, .13, 1.06))

# whistle on a cord
for s in SIDES:
    P, N = lay(JER, [(s * .33, -1, 2.24), (s * .22, -1, 2.17), (s * .1, -1, 2.09), (0, -1, 2.03)], (0, 1, 0), .012, 5)
    on_torso(tube(P, .0095, sides=6, res=1).paint(PAL['black'][1]).use('cloth').surface('smooth'))
    on_torso(cat([ball(.0135, 6, 4).move(*q) for q in P[1:-1:3]]).paint(PAL['gold'][1]).use('metal'))
wh_b = [ring(.02, .006, 12, 5).rot(0, 90, 0).move(0, -.585, 1.985), tube([(0, -.59, 1.965), (0, -.6, 1.9)], .008, sides=5).paint(PAL['black'][1])]
wb = [ring(.017, .005, 10, 5).rot(0, 90, 0).move(0, -.6, 1.895).paint(PAL['steel'][2]),
      shade(lathe([(0, -.028), (.04, -.028), (.046, -.02), (.046, .02), (.04, .028), (0, .028)], 16, sharp=35).rot(0, 90, 0).move(0, -.6, 1.835), 'gold', lo=.4, mott=.1),
      shade(block((.052, .085, .03), (1, .85), .006, 1).move(0, -.665, 1.862), 'gold', lo=.4, mott=.1),
      block((.036, .022, .02), 1, 0).move(0, -.64, 1.877).paint('#120d1c'), block((.04, .01, .02), 1, 0).move(0, -.708, 1.862).paint('#120d1c'),
      ball(.016, 8, 5).move(0, -.628, 1.862).paint(PAL['leather'][2])]
m.add(cat([g.use('metal') for g in wh_b]), 'whistle1')
m.add(cat([g.use('metal') for g in wb]).surface('smooth'), 'whistle2')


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

# ---------------------------------------------------------------- animation

m.hang = [dict(bones=TW, thigh=.3, spring=.01, limit=75), dict(bones=['whistle1', 'whistle2'], spring=.06, limit=50),
          dict(bones=TAIL, spring=.09, gravity=.3, limit=45), dict(bones=['ear.L'], spring=.25, gravity=0, limit=30), dict(bones=['ear.R'], spring=.25, gravity=0, limit=30),
          dict(bones=['belly'], spring=.2, gravity=0, limit=9, damp=.97)]
m.stance({'hips': dict(loc=(0, .1, -.17), rot=(8, 0, 0)), 'spine': (4, 0, 0), 'chest': (6, 0, 0), 'neck': (-6, 0, 0), 'head': (-6, 0, 0), 'jaw': (9, 0, 0),
          **both('clav', 0, 4, -4)})
m.ik('body', ('body',))
# ball in the crook of his left arm, in the arm's own rest space
TUCK = ('hand.L', tuple(hnd(-.1, .0, -.27)), tuple(HX), (0, 0, 1))
FEET = {'foot.L': (.56, -.14, 0, 0, 16), 'foot.R': (-.56, .14, 0, 0, -20)}
HL = ('chest', (.62, -.64, 1.36), (-.45, -.85, .2), (-.2, .15, .97), (.8, .5, -.3))
HR_ = ('chest', (-1.02, -.55, 1.42), (.25, -.95, .15), (.75, -.2, -.6), (-.9, .5, -.35))
base = lambda L: {'foot.L': {0: FEET['foot.L'], L: FEET['foot.L']}, 'foot.R': {0: FEET['foot.R'], L: FEET['foot.R']}, 'hand.L': {0: HL, L: HL}, 'hand.R': {0: HR_, L: HR_},
                  'ball': {0: TUCK, L: TUCK}}
for n in ('idle', 'attack', 'defend'):
    m.tracks[n] = base(10)
    m.clip(n, 10, {}, loop=n == 'idle', **({'hit': 5} if n == 'attack' else {'guard': (2, 5)} if n == 'defend' else {}))
if __name__ == '__main__':
    declutter()
    m.finish(ao=0 if '--fast' in sys.argv else .55, card=dict(clip='attack', frame=20, yaw=35, pitch=6))
