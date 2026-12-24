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
    'hide': ('#2e2547', '#6d6194', '#a698c6', '#cfc3e6'),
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
    g = lathe([(r, -r * sink), (r * .95, r * h * .35), (r * .55, r * h * .85), (0, r * h)], sides, sharp=50)
    return g.aim(p, n, (0, 0, 1) if abs(n[2]) < .9 else (0, -1, 0))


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
HM = np.stack([HX, HY, np.cross(HX, HY)], 1)  # hand space: x along the fingers, -y the thumb side, z the back of the hand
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
m.add(neck, bones=['chest', 'neck', 'head'], power=4)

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


on_torso(belly)

arm = fuse([tube([(.6, .02, 2.07), (.74, .02, 2.04), (.95, .05, 1.96), (1.23, .08, 1.86)], [.17, (.2, .21), (.19, .205), .135], sides=16),
            ball((.17, .13, .13)).move(.98, -.05, 1.98), ball((.17, .12, .14)).move(.95, .15, 1.93),
            tube([(1.18, .07, 1.875), (1.36, .05, 1.83), (1.53, 0, 1.765), (1.74, -.045, 1.695)], [.135, (.155, .17), (.135, .145), (.1, .115)], sides=16),
            ball((.13, .09, .09)).move(1.4, -.06, 1.82)], voxel=.028, tris=4200)
hide(arm, axis=(-.2, 0, 1), lo=.1, hi=.9)
arm.tint(PAL['hide'][2], lambda v, n: smoothstep(-n[:, 2], .3, .9) * .35)
rs = np.random.RandomState(3)
for x0, z0 in ((1.16, 1.88), (1.24, 1.86), (1.31, 1.84)):
    crease(arm, [(x0 + .02 * math.sin(3 * t), .07 + .17 * math.cos(t), z0 + .17 * math.sin(t)) for t in np.linspace(0, 6.28, 16)], .018, .013, .5, '#2a1f42', .55)
arm.surface('cracked', .75)
m.add(arm, bones=['clav.L', 'arm1.L', 'arm2.L', 'hand.L'], power=7, mirror=True)
ARM = tree(arm)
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
    tuft.append(leaf(.2 + .02 * (i % 4), .05, .02, .012, tip=.35, curve=.25, seg=4).grad('#1f1630', '#5b4a78').aim(
        (r * math.cos(a), .74 + r * math.sin(a), .72 - .012 * (i % 5)), (.5 * math.cos(a), .3 + .4 * math.sin(a), -1.3), (math.cos(a), math.sin(a), 0)))
m.add(cat(tuft).use('cloth').surface('feather', .6), 'tail4')
