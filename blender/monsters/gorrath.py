"""Gorrath, Labyrinth Colossus: a minotaur golem of sandstone and basalt slabs over a clay core.

The slabs are rigid, one bone each. Arms, legs and the maul are not posed joint by joint: each clip says where the
maul and the hooves are (TRACKS) and `Colossus` solves the limbs, so both fists stay closed round the shaft.
Tassets, chains, nose ring and tail are a small hanging simulation.
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
import forge
from forge import *

JADE, GLOW = '#5dff9b', 'glow:#5dff9b'
# dark, middle, light, worn edge
PAL = {
    'sand': ('#7d431b', '#c98336', '#eeb35c', '#ffe3a6'),
    'umber': ('#4b2413', '#8c4f22', '#b97a38', '#e3b06a'),
    'basalt': ('#1c1420', '#3a2830', '#5a4044', '#a07a68'),
    'bronze': ('#5e3210', '#b06c1f', '#eeb24a', '#ffe49a'),
}
V = lambda *a: Vector(a)


# ---------------------------------------------------------------- animation: limbs from targets

def pchip(f, fr, val):
    """Smooth through the keys without overshoot, so holds hold and passing keys do not stop."""
    x, y = np.asarray(fr, float), np.asarray(val, float)
    if len(x) == 1 or f <= x[0]:
        return y[0]
    if f >= x[-1]:
        return y[-1]
    h, d = np.diff(x), np.diff(y, axis=0) / np.diff(x)[:, None]
    m = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        a, b = d[i - 1], d[i]
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        same = a * b > 0
        m[i] = np.where(same, (w1 + w2) / np.where(same, w1 / np.where(a == 0, 1, a) + w2 / np.where(b == 0, 1, b), 1), 0)
    i = min(int(np.searchsorted(x, f, 'right')) - 1, len(x) - 2)
    t = (f - x[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i]
            + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


def frame(a, b):
    """Rotation whose first axis is a, second is b made square to a."""
    a = Vector(a).normalized()
    b = Vector(b)
    b = (b - a * b.dot(a)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


class Colossus(Monster):
    tracks, hang = {}, []

    def _write(s, act, poses):
        """poses: {bone: {frame: rotation of the bone relative to its parent, on the model's axes}}"""
        bag = act.layers[0].strips[0].channelbag(s.arm.animation_data.action_slot)
        for b, t in poses.items():
            path = f'pose.bones["{b}"].rotation_quaternion'
            for fc in [c for c in bag.fcurves if c.data_path == path]:
                bag.fcurves.remove(fc)
            pb, prev = s.arm.pose.bones[b], None
            B = pb.bone.matrix_local.to_quaternion()
            for f, R in sorted(t.items()):
                q = B.inverted() @ R.to_quaternion() @ B
                if prev is not None and prev.dot(q) < 0:
                    q.negate()
                prev = pb.rotation_quaternion = q
                pb.keyframe_insert('rotation_quaternion', frame=f, group=b)

    def _delta(s, bone):
        pb = s.arm.pose.bones[bone]
        return pb.matrix @ pb.bone.matrix_local.inverted()

    def _solve(s, act, L, names, follow, at, keys):
        trk = s.tracks[act.name]
        if names[0] == 'hang':
            return s._hang(act, L)
        end, side = names[2], 1 if names[2].endswith('.L') else -1
        hand = end.startswith('hand')
        P0, K0, E0 = [V(*s.bones[n][0]) for n in names]
        par = s.bones[names[0]][2]
        u0, v0 = (K0 - P0), (E0 - K0)
        a, b = u0.length, v0.length
        n0 = V(0, 0, -side) if hand else u0.cross(v0)
        poses, over = {n: {} for n in names}, 0
        if end == 'hand.R':
            poses['maul'] = {}
        t = trk['maul'] if hand else trk[end]
        fr = sorted(t)
        for f in range(L + 1):
            bpy.context.scene.frame_set(f)
            D = s._delta(par)
            P = D @ P0
            key = pchip(f, fr, [t[q] for q in fr])
            if hand:
                shaft = V(*key[3:6]).normalized()
                M = frame(shaft, V(*key[6:9]))
                if end == 'hand.R':
                    G, G0 = V(*key[:3]), V(*GRIP) * 1
                    G0.x *= -1
                else:
                    Dm = s._delta('maul')
                    G, G0 = Dm @ V(*at), V(*GRIP)
                    shaft = (Dm.to_3x3() @ V(0, 0, 1)).normalized()
                pole = D.to_3x3() @ V(key[9] * side, key[10], key[11])
                fore = (G - P).normalized()
                for _ in range(8):  # the wrist turns round the shaft to line up with the forearm
                    Re = frame(shaft, fore) @ frame((0, 0, 1), (side, 0, 0)).transposed()
                    E = G - Re @ (G0 - E0)
                    K, E2, dist = _bend(P, E, a, b, pole)
                    fore = (E2 - K).normalized()
                over = max(over, dist - a - b)
            else:
                x, y, z, pitch, yaw = key
                Re = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X')
                toe = V(E0.x, E0.y - .3, 0)  # pitch rocks on the front of the hoof
                E = V(x, y - .3, z) + Re @ (E0 - toe)
                pole = D.to_3x3() @ V(.35 * side, -1, 0)
                K, E2, dist = _bend(P, E, a, b, pole)
                over = max(over, dist - a - b)
            u, v = K - P, E2 - K
            n = u.cross(v)
            R1, R2 = frame(u, n) @ frame(u0, n0).transposed(), frame(v, n) @ frame(v0, n0).transposed()
            if hand:  # the forearm takes part of the twist of the fist
                q = (R2.transposed() @ Re).to_quaternion()
                ax = v0.normalized()
                tw = 2 * math.atan2(V(q.x, q.y, q.z).dot(ax), q.w)
                tw = (tw + math.pi) % (2 * math.pi) - math.pi
                R2 = R2 @ Matrix.Rotation(max(-1.2, min(1.2, tw * .5)), 3, ax)
            Rp = D.to_3x3()
            for name, R in zip(names, (R1, R2, Re)):
                poses[name][f] = Rp.transposed() @ R
                Rp = R
            if end == 'hand.R':
                poses['maul'][f] = Re.transposed() @ M @ frame((0, 0, 1), (0, -1, 0)).transposed()
        if over > .01:
            print(f'reach: {act.name} {end} is {over:.2f} m short')
        s._write(act, poses)

    def _hang(s, act, L):
        """Chains and tassets: points on strings, pulled by gravity and by the bone they hang from."""
        loop = s.clips[act.name]['loop']
        D, legs = {}, {}
        for f in range(L + 1):
            bpy.context.scene.frame_set(f)
            for c in s.hang:
                D[c['bones'][0], f] = s._delta(s.bones[c['bones'][0]][2])
            for q in '.L', '.R':
                pb = s.arm.pose.bones['leg1' + q]
                legs[q, f] = (pb.head.copy(), pb.tail.copy())
        for c in s.hang:
            bones, spring, limit, thigh = c['bones'], c.get('spring', 0), c.get('limit', 180), c.get('thigh', 0)
            r = [V(*s.bones[b][0]) for b in bones] + [V(*s.bones[bones[-1]][1])]
            ln = [(r[i + 1] - r[i]).length for i in range(len(bones))]
            N, dt = 6, 1 / (FPS * 6)

            def step(x, old, Da, Db, fa, fb):
                for k in range(N):
                    w = (k + 1) / N
                    q = [(Da @ p).lerp(Db @ p, w) for p in r]
                    new = [q[0]]
                    for i in range(1, len(x)):
                        vel = (x[i] - old[i]) * .985
                        new.append(x[i] + vel + V(0, 0, -9.8 * dt * dt) + (q[i] - x[i]) * spring)
                    for _ in range(4):
                        for i in range(1, len(x)):
                            d = new[i] - new[i - 1]
                            if thigh:
                                for g in '.L', '.R':
                                    h, kn = legs[g, fa][0].lerp(legs[g, fb][0], w), legs[g, fa][1].lerp(legs[g, fb][1], w)
                                    p = new[i]
                                    tt = max(0, min(1, (p - h).dot(kn - h) / (kn - h).length_squared))
                                    away = p - h.lerp(kn, tt)
                                    if away.length < thigh:
                                        new[i] = p + away.normalized() * (thigh - away.length)
                                d = new[i] - new[i - 1]
                            want = q[i] - q[i - 1]
                            ang = d.angle(want, 0)
                            if ang > math.radians(limit):
                                d = want.normalized().slerp(d.normalized(), math.radians(limit) / ang)
                            new[i] = new[i - 1] + d.normalized() * ln[i - 1]
                    x, old = new, x
                return x, old
            b0 = bones[0]
            x = [D[b0, 0] @ p for p in r]
            old = list(x)
            for _ in range(90):
                x, old = step(x, old, D[b0, 0], D[b0, 0], 0, 0)
            old = list(x)
            still, path = list(x), {0: list(x)}
            for lap in range(3 if loop else 1):
                for f in range(1, L + 1):
                    x, old = step(x, old, D[b0, f - 1], D[b0, f], f - 1, f)
                    path[f] = list(x)
            poses = {b: {} for b in bones}
            for f in range(L + 1):
                w = float(smoothstep(L - f, 0, 12)) * (float(smoothstep(f, 0, 12)) if loop else 1)
                p = [still[i].lerp(path[f][i], w) for i in range(len(r))]
                Rp = D[b0, f].to_3x3()
                for i, b in enumerate(bones):
                    d0 = Rp @ (r[i + 1] - r[i])
                    R = d0.rotation_difference(p[i + 1] - p[i]).to_matrix() @ Rp
                    poses[b][f] = Rp.transposed() @ R
                    Rp = R
            s._write(act, poses)


def _bend(P, E, a, b, pole):
    d = E - P
    dist = d.length
    r = min(max(dist, abs(a - b) + 1e-3), (a + b) * .998)
    d.normalize()
    q = (pole - d * pole.dot(d)).normalized()
    x = (a * a + r * r - b * b) / (2 * r)
    return P + d * x + q * math.sqrt(max(a * a - x * x, 0)), P + d * r, dist


m = Colossus('gorrath', 'Gorrath, Labyrinth Colossus', attribute='EARTH', type='Rock', level=6, atk=2300, defense=2600,
             accent=JADE, lore='The maze was built to hold it. Centuries later the walls still move out of its way, '
             'and every path they open leads under its maul.')


# ---------------------------------------------------------------- stone

class Set(list):
    """A slab with its rune lines: placed and bent together."""

    def _all(s, fn, *a, **k):
        for g in s:
            getattr(g, fn)(*a, **k)
        return s

    def move(s, *a): return s._all('move', *a)
    def rot(s, *a): return s._all('rot', *a)
    def scale(s, *a): return s._all('scale', *a)
    def bend_z(s, r): return s._all('bend_z', r)
    def bend_x(s, r): return s._all('bend_x', r)
    def aim(s, *a): return s._all('aim', *a)

    def add(s, bone, mirror=False, fx=False):
        for g in s:
            m.add(g, bone, mirror=mirror, fx=fx)
        return s


def weather(g, pal, seed=0, edge=None, axis='z'):
    """Dark foot, light top, blotches, worn bright edges."""
    dark, mid, light, worn = PAL[pal]
    k = 'xyz'.index(axis)
    z = g.v[:, k]
    t = (z - z.min()) / max(np.ptp(z), 1e-6)
    g.col[:, :3] = np.where((t < .5)[:, None], mix(dark, mid, smoothstep(t, -.1, .5)), mix(mid, light, smoothstep(t, .5, 1)))
    g.mottle(dark, 5, .45, seed).mottle(light, 7, .5, seed + 9)
    if edge is not None:
        g.tint(worn, edge * .75)
    return g.use('metal' if pal == 'bronze' else 'stone')


def chipped(pts, seed, step=.13, jag=.016):
    """Outline with extra points, small wobble and a few broken-out notches."""
    rs, p, out = np.random.RandomState(seed), np.asarray(pts, float), []
    c = p.mean(0)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n = max(1, int(round(np.linalg.norm(b - a) / step)))
        for j in range(n):
            q = a + (b - a) * ((j + (rs.uniform(-.25, .25) if j else 0)) / n)
            d = c - q
            d /= np.linalg.norm(d)
            cut = jag * rs.uniform(-.6, 1) + (jag * 2.4 if rs.rand() < .22 else 0)
            out.append(q + d * cut)
    return np.array(out)


def slab(pts, t=.1, bulge=.035, pal='sand', seed=0, step=.13, jag=.016, rough=.02, bev=.022, inner=(.66, .3)):
    """Hewn slab, outline [(x, z)...], front towards -Y: real thickness, bevelled worn edge, chiselled face."""
    o = chipped(pts, seed, step, jag)
    c, rs = o.mean(0), np.random.RandomState(seed + 77)
    size = np.linalg.norm(o - c, axis=1).mean()
    q = 1 - bev * 1.5 / size

    def layer(k, y, wob=0.0):
        p = c + (o - c) * k + rs.uniform(-1, 1, o.shape) * wob * size
        return np.stack([p[:, 0], np.full(len(p), y) + rs.uniform(-1, 1, len(p)) * (rough if wob else 0), p[:, 1]], 1)
    rings = [np.array([[c[0], t / 2, c[1]]]), layer(q, t / 2), layer(1, t / 2 - bev), layer(1, -t / 2 + bev),
             layer(q, -t / 2 - bulge * (1 - q * q))]
    rings += [layer(k, -t / 2 - bulge * (1 - k * k), .06) for k in inner]
    rings.append(np.array([[c[0], -t / 2 - bulge, c[1]]]))
    g = forge._stitch(rings, False, 20)
    n = len(o)
    e = np.zeros(len(g.v))
    e[1 + 2 * n:1 + 4 * n] = 1
    e[1 + 2 * n:1 + 3 * n] = .4
    return weather(g, pal, seed, e)


def carve(g, lines, w=.026, at=(0, 0), k=1.0, col=JADE, groove=True):
    """Rune lines [[(x, z)...]...] (grid units times k) laid on the front of a slab. Returns the Set."""
    bvh = BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)
    out = [g]

    def strips(width, lift):
        v, f = [], []
        for ln in lines:
            p = np.asarray(ln, float) * k + np.asarray(at, float)
            for a, b in zip(p[:-1], p[1:]):
                d = b - a
                L = np.linalg.norm(d)
                d /= L
                s, n = np.array([-d[1], d[0]]) * width / 2, max(1, int(math.ceil(L / .14)))
                for i, h in enumerate(np.linspace(-width / 2, L + width / 2, n + 1)):
                    for sg in (1, -1):
                        x, z = a + d * h + s * sg
                        hit = bvh.ray_cast(V(x, -5, z), V(0, 1, 0))[0]
                        v.append((x, (hit.y if hit else -.02) - lift, z))
                    if i:
                        j = len(v)
                        f.append((j - 4, j - 3, j - 1, j - 2))
        s = Geo(v, f, sharp=180)
        if len(f) and s.normals()[:, 1].mean() > 0:
            s.f = [q[::-1] for q in s.f]
        return s
    if groove:
        out.append(strips(w * 2.0, .004).paint('#1a0f16').use('stone'))
    out.append(strips(w, .009).paint(col).use(GLOW))
    return Set(out)


def beam(a, b, w, h, taper=1.0, bevel=.02, face=(0, -1, 0), pal='sand', seed=0):
    """Squared stone from a to b, w across, h deep along `face`."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    g = block((w, h, np.linalg.norm(b - a)), taper, bevel, 1, sharp=25)
    g.v += np.random.RandomState(seed).uniform(-1, 1, g.v.shape) * bevel * .3
    return weather(g, pal, seed).aim((a + b) / 2, b - a, face)


def rock(r, seed=0, pal='basalt', seg=11, rings=7, amt=.12):
    """Faceted boulder."""
    g = ball(r, seg, rings, sharp=14)
    s = float(np.mean(r))
    g.displace(amt * s * 2, 1.5 / s, seed)
    return weather(g, pal, seed)


def band(path, r, pal='bronze', sides=12, sharp=30, seed=0):
    """Metal sleeve round part of a curve."""
    return weather(tube(path, r, sides=sides, res=1, cap='flat', sharp=sharp), pal, seed)


def moss(at, up, r=.12, n=9, seed=0, bone='chest', mirror=False, droop=.4):
    """Cushion of moss with blades hanging out of it."""
    rs = np.random.RandomState(seed)
    up = V(*up).normalized()
    g = ball((r, r, r * .45), 9, 5, sharp=180).displace(r * .7, 1.6 / r, seed)
    g.grad('#263d12', '#8db63a').aim(at, up, (.01, -1, .02))
    sd = up.orthogonal().normalized()
    for i in range(n):
        d = Quaternion(up, 2 * math.pi * (i + rs.uniform(-.3, .3)) / n) @ sd
        b = leaf(r * rs.uniform(.9, 1.6), r * .42, .012, .008, seg=3, curve=-.15)
        b.grad('#35551a', '#b5d64e')
        b.aim(V(*at) + d * r * .5, d + up * .35 + V(0, 0, -droop), up)
        g = g + b
    m.add(g.use('cloth', 180), bone, mirror=mirror)


def shards(at, up, size, n, seed=0, bone='chest', mirror=False, glow=1):
    """Cluster of jade crystals, the first `glow` of them lit."""
    rs, up = np.random.RandomState(seed), V(*up).normalized()
    sd = up.orthogonal().normalized()
    for i in range(n):
        d = Quaternion(up, 2.4 * i + seed) @ sd
        h = size * (1 if i == 0 else rs.uniform(.4, .75))
        c = crystal(h * .2, h, 5, tip=.4, seed=seed + i)
        lit = i < glow
        c.grad('#0f7a4c' if not lit else '#2fdc82', '#8dffc0' if not lit else '#d9ffe6').use('gem' if not lit else GLOW)
        c.aim(V(*at) + d * size * .16 * (i > 0) - up * h * .1, up + d * .55 * (i > 0))
        m.add(c, bone, mirror=mirror)


# Rune patterns, in grid units.
LABYRINTH = [
    [(-1, -4), (-4, -4), (-4, 4), (4, 4), (4, -4), (1, -4), (1, -2)],
    [(-1, -4), (-1, -3), (-3, -3), (-3, 0)], [(-4, 1.5), (-3, 1.5), (-3, 3), (-1, 3)],
    [(1, 3), (3, 3), (3, 1)], [(3, -.5), (3, -3), (2, -3)], [(0, 4), (0, 2), (2, 2), (2, -1), (1, -1)],
    [(-1.5, 2), (-2, 2), (-2, -2), (0, -2)], [(-1, .8), (-1, -.8)], [(-1, .8), (.9, .8), (.9, 0), (0, 0)]]
KEYSTEP = lambda n: [[p for i in range(n) for p in ((4 * i, 0), (4 * i, 3), (4 * i + 3, 3), (4 * i + 3, 1), (4 * i + 2, 1),
                                                   (4 * i + 2, 2), (4 * i + 1, 2), (4 * i + 1, 0))] + [(4 * n, 0), (4 * n, 3)]]
turn = lambda lines: [[(y, x) for x, y in ln] for ln in lines]
shift = lambda lines, dx, dy: [[(x + dx, y + dy) for x, y in ln] for ln in lines]

# ---------------------------------------------------------------- skeleton

SHO, ELB, WRI, GRIP = (.88, 0, 2.2), (1.5, 0, 2.12), (2.28, 0, 2.05), (2.56, -.12, 2.05)
HIP, KNEE, HOCK = (.36, .06, 1.1), (.5, -.22, .72), (.56, .2, .42)
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .05, 1.1), (0, .05, 1.32), 'root')
m.bone('spine', (0, .05, 1.32), (0, .04, 1.62), 'hips')
m.bone('chest', (0, .04, 1.62), (0, .04, 2.3), 'spine')
m.bone('neck', (0, -.12, 2.28), (0, -.46, 2.34), 'chest')
m.bone('head', (0, -.46, 2.34), (0, -1.05, 2.2), 'neck')
m.bone('jaw', (0, -.62, 2.2), (0, -1.0, 2.05), 'head')
m.bone('nosering', (0, -1.14, 2.13), (0, -1.14, 1.93), 'head')
m.bone('ear.L', (.25, -.5, 2.38), (.5, -.44, 2.3), 'head')
m.bone('shoulder.L', (.35, .02, 2.2), (.8, .02, 2.25), 'chest')
m.bone('arm1.L', SHO, ELB, 'shoulder.L')
m.bone('arm2.L', ELB, WRI, 'arm1.L')
m.bone('hand.L', WRI, (2.62, 0, 2.05), 'arm2.L')
chain = m.chain('chain', [(2.3, 0, 1.73), (2.3, 0, 1.57), (2.3, 0, 1.41), (2.3, 0, 1.25)], 'arm2.L', '.L')
m.bone('leg1.L', HIP, KNEE, 'hips')
m.bone('leg2.L', KNEE, HOCK, 'leg1.L')
m.bone('foot.L', HOCK, (.58, .02, .1), 'leg2.L')
m.bone('tasA.L', (.33, -.4, 1.1), (.37, -.46, .66), 'hips')
m.bone('tasB.L', (.52, .0, 1.1), (.6, .0, .7), 'hips')
m.bone('tasC.L', (.26, .4, 1.1), (.3, .46, .68), 'hips')
m.mirror_bones()
m.bone('tasF', (0, -.47, 1.04), (0, -.5, .5), 'hips')
tail = m.chain('tail', [(0, .38, 1.12), (0, .62, 1.0), (0, .74, .78), (0, .78, .54), (0, .78, .3)], 'hips')
m.bone('maul', (-GRIP[0], GRIP[1], GRIP[2]), (-GRIP[0], GRIP[1], GRIP[2] + 1.2), 'hand.R')

# ---------------------------------------------------------------- clay core

clay, wet = '#4a2a1c', '#1f1118'
parts = [tube([(0, .05, .95), (0, .05, 1.25), (0, .03, 1.6), (0, .04, 2.0), (0, .06, 2.34)],
              [(.36, .27), (.35, .27), (.5, .34), (.68, .4), (.46, .32)], sides=16),
         tube([(0, .02, 2.2), (0, -.25, 2.33), (0, -.55, 2.34)], [(.36, .28), (.27, .24), (.2, .2)])]
for q in (1, -1):
    f = lambda p: (p[0] * q, p[1], p[2])
    parts += [tube([f((.5, .02, 2.18)), f(SHO), f(ELB)], [.34, .29, .2]),
              tube([f(ELB), f((1.9, 0, 2.08)), f(WRI)], [.2, .25, .19]),
              tube([f((.3, .06, 1.14)), f(KNEE)], [.27, .19]), tube([f(KNEE), f(HOCK)], [.18, .13]),
              tube([f(HOCK), f((.58, .02, .12))], [.13, .12])]
core = fuse(parts, voxel=.05, smooth=4, tris=4800)
core.v += 0
core.paint(clay).displace(.03, 5).mottle(wet, 6, .8).tint('#7a4a2a', lambda v, n: smoothstep(n[:, 2], .3, 1) * .6)
m.add(core, bones=['hips', 'spine', 'chest', 'neck', 'head'] + [b + q for q in ('.L', '.R') for b in (
    'shoulder', 'arm1', 'arm2', 'hand', 'leg1', 'leg2', 'foot')], power=6)

# ---------------------------------------------------------------- torso slabs

# Keystone: dark basalt with the labyrinth, over sandstone breast slabs.
key = slab([(-.4, .3), (-.14, .36), (.14, .36), (.4, .3), (.33, -.2), (.13, -.37), (-.13, -.37), (-.33, -.2)],
           .15, .05, 'basalt', 3, rough=.01)
MAZE = [(LABYRINTH, .024, (0, 0), .062)]
carve(key, LABYRINTH, .026, (0, .0), .062).bend_z(.95).aim((0, -.47, 1.79), (0, -.08, 1), (0, -1, 0)).add('chest')
s = slab([(-.27, .24), (.2, .3), (.33, .1), (.26, -.2), (0, -.3), (-.27, -.24)], .13, .06, 'sand', 5)
Set([s]).bend_z(.6).aim((.5, -.37, 1.98), (-.05, 0, 1), (.42, -1, .12)).add('chest', True)
s = slab([(-.19, .17), (.2, .14), (.17, -.17), (-.13, -.2)], .11, .03, 'umber', 8)
Set([s]).bend_z(.5).aim((.53, -.27, 1.62), (.25, 0, 1), (.75, -1, -.15)).add('chest', True)
s = slab([(-.22, .24), (.2, .2), (.16, -.2), (-.18, -.24)], .11, .03, 'sand', 9)
Set([s]).bend_z(.5).aim((.7, .1, 1.8), (.3, 0, 1), (1, .15, -.1)).add('chest', True)
# Belly: small slabs, on the spine.
for i, (z, y, w) in enumerate(((1.46, -.35, .25), (1.32, -.36, .23))):
    s = slab([(-w / 2, .075), (w / 2, .07), (w / 2 - .02, -.075), (-w / 2, -.07)], .1, .025, ('sand', 'umber')[i], 12 + i, step=.1)
    Set([s]).aim((w / 2 + .012, y, z), (0, 0, 1), (.2, -1, -.05)).add('spine', True)
    s = slab([(-.13, .08), (.12, .07), (.1, -.08), (-.12, -.075)], .1, .02, ('umber', 'sand')[i], 22 + i, step=.1)
    Set([s]).aim((.37, y + .1, z), (0, 0, 1), (.9, -1, -.05)).add('spine', True)
# Yoke across the neck.
s = slab([(-.3, .2), (.3, .22), (.34, -.12), (0, -.22), (-.3, -.16)], .13, .05, 'sand', 15)
Set([s]).bend_z(.6).aim((.44, -.02, 2.45), (-.1, 1, .1), (.12, -.15, 1)).add('chest', True)
# Back: a spine of keystones over broad side slabs.
for i, (p, fc, w, h, pal) in enumerate((((0, .4, 2.42), (0, 1, .8), .5, .42, 'basalt'), ((0, .5, 2.08), (0, 1, .12), .44, .4, 'basalt'),
                                        ((0, .44, 1.74), (0, 1, -.15), .36, .36, 'basalt'))):
    s = slab([(-w / 2, h * .36), (0, h / 2), (w / 2, h * .36), (w * .4, -h * .4), (0, -h * .56), (-w * .4, -h * .4)],
             .14, .05, pal, 30 + i)
    rune = [[(-2, 2), (-2, -1), (0, -3), (2, -1), (2, 2), (.8, 2), (.8, 0), (-.8, 0), (-.8, 2)]]
    carve(s, rune, .024, (0, .02), .046 if i else .055).aim(p, (0, 0, 1), fc).add('chest')
s = slab([(-.3, .27), (.22, .3), (.34, 0), (.2, -.3), (-.24, -.27)], .13, .06, 'sand', 35)
Set([s]).bend_z(.6).aim((.42, .42, 2.15), (0, 0, 1), (.42, 1, .2)).add('chest', True)
s = slab([(-.2, .2), (.2, .18), (.17, -.18), (-.17, -.2)], .11, .04, 'umber', 37)
Set([s]).bend_z(.5).aim((.38, .36, 1.68), (.15, 0, 1), (.55, 1, -.1)).add('chest', True)
s = slab([(-.17, .13), (.17, .13), (.15, -.13), (-.15, -.13)], .1, .03, 'umber', 38)
Set([s]).aim((.18, .35, 1.42), (0, 0, 1), (.35, 1, 0)).add('spine', True)

# ---------------------------------------------------------------- shoulders and arms

m.add(rock((.39, .4, .36), 4).move(.95, .02, 2.26), 'shoulder.L', mirror=True)
s = slab([(-.38, .12), (-.2, .34), (.16, .36), (.4, .14), (.36, -.24), (.05, -.34), (-.34, -.26)], .15, .07, 'sand', 41, jag=.024)
Set([s]).bend_z(.62).bend_x(.62).aim((1.17, .02, 2.55), (-.62, 0, .8), (.66, -.05, .75)).add('shoulder.L', True)
for sy, sd in ((-1, 43), (1, 44)):
    s = slab([(-.27, .2), (.2, .24), (.29, -.05), (.12, -.27), (-.22, -.22)], .13, .05, 'umber', sd, jag=.02)
    Set([s]).bend_z(.5).aim((1.05, .41 * sy, 2.3), (0, -.25 * sy, 1), (.35, sy, .3)).add('shoulder.L', True)
rim = tube([(1.27, -.36, 2.36), (1.42, -.18, 2.42), (1.46, .02, 2.43), (1.42, .22, 2.42), (1.27, .4, 2.36)],
           [(.03, .06)] * 5, sides=6, res=3, sharp=30)
m.add(weather(rim, 'bronze', 2), 'shoulder.L', mirror=True)
for a in (-52, -26, 0, 26, 52):
    c = math.radians(a)
    m.add(weather(ball(.035, 6, 4, sharp=20), 'bronze').move(.99 + .52 * math.cos(c), .02 + .45 * math.sin(c), 2.42 - .06 * abs(math.sin(c))),
          'shoulder.L', mirror=True)
# Upper arm: along the bone, faces out.
up = np.subtract(ELB, SHO)
for face, off, w, pal, sd in (((0, .15, 1), .22, .4, 'umber', 51), ((0, -1, .1), .22, .36, 'sand', 52), ((0, 1, 0), .22, .36, 'sand', 53),
                              ((0, -.1, -1), .22, .34, 'umber', 54)):
    s = slab([(-w * .5, -.17), (-w * .42, .2), (w * .42, .18), (w * .5, -.16), (0, -.23)], .1, .03, pal, sd)
    n = V(*face).normalized()
    Set([s]).bend_z(.4).aim(np.array((1.27, 0, 2.15)) + np.array(n) * off, up, face).add('arm1.L', True)
# Forearm: a club that widens to the wrist, four slabs, meander runes on the two that show.
up = np.subtract(WRI, ELB)
for face, off, w, pal, sd, rune in (((0, 1, 0), .27, .52, 'basalt', 61, 1), ((0, 0, 1), .27, .5, 'sand', 62, 0),
                                    ((0, 0, -1), .27, .5, 'sand', 63, 0), ((0, -1, 0), .26, .46, 'umber', 64, 0)):
    s = slab([(-w * .33, -.32), (0, -.37), (w * .33, -.32), (w * .47, .0), (w * .5, .3), (0, .33), (-w * .5, .3), (-w * .45, .0)],
             .12, .04, pal, sd, rough=.008 if rune else .02)
    n = V(*face).normalized()
    s = carve(s, shift(turn(KEYSTEP(2)), -1.5, -4), .026, (0, 0), .068) if rune else Set([s])
    s.bend_z(.55).aim(np.array((1.92, 0, 2.082)) + np.array(n) * off, up, face).add('arm2.L', True)
for a in range(4):  # bronze studs where the slabs meet
    c = math.radians(45 + 90 * a)
    for x in (1.72, 2.1):
        r = .28 + (x - 1.72) * .14
        m.add(beam((x - .05, r * math.cos(c), 2.08 + r * math.sin(c)), (x + .05, r * math.cos(c), 2.08 + r * math.sin(c)), .09, .07,
                   bevel=.015, face=(0, math.cos(c), math.sin(c)), pal='bronze'), 'arm2.L', mirror=True)
e = crystal(.15, .34, 6, tip=.6, base=1.1, seed=5)
m.add(weather(e, 'basalt', 5).aim((1.5, .1, 2.12), (-.25, 1, 0)), 'arm2.L', mirror=True)
m.add(rock((.2, .22, .22), 9, 'umber').move(1.5, .02, 2.12), 'arm2.L', mirror=True)
# Broken shackle: a thick bronze cuff with a snapped lug and a length of chain.
cuff = ring(.27, seg=16, section=[(-.03, -.075), (.055, -.085), (.075, -.05), (.05, 0), (.075, .05), (.055, .085), (-.03, .075)], sharp=25)
m.add(weather(cuff, 'bronze', 6).tint('#3f9a78', lambda v, n: .5 * smoothstep(np.sin(v[:, 0] * 23 + v[:, 1] * 17), .3, .9))
      .rot(0, 90, 0).move(2.3, 0, 2.05), 'arm2.L', mirror=True)
m.add(beam((2.3, 0, 1.78), (2.3, 0, 1.69), .12, .1, pal='bronze'), 'arm2.L', mirror=True)
m.add(beam((2.3, -.3, 2.12), (2.3, -.42, 2.16), .13, .07, .7, face=(0, 0, 1), pal='bronze'), 'arm2.L', mirror=True)
for i, b in enumerate(chain):
    lk = ring(.055, .02, 10, 5, sharp=60).scale(.85, 1.75, 1).rot(90, 0, 0).rot(0, 0, 90 * (i % 2) + 20)
    if i == 2:  # the last link was torn open
        lk.f = [q for q in lk.f if lk.v[list(q)][:, 2].mean() > -.06 or lk.v[list(q)][:, 0].mean() > 0]
    m.add(weather(lk, 'bronze', i).move(2.3, 0, 1.66 - .16 * i), b, mirror=True)
# Fist, closed round an upright shaft at GRIP.
gx, gy, gz = GRIP
s = slab([(-.17, -.24), (-.19, .2), (.1, .25), (.19, .2), (.2, -.2), (.08, -.25)], .13, .04, 'sand', 71, step=.16)
Set([s]).aim((gx - .02, gy + .2, gz), (0, 0, 1), (0, 1, 0)).add('hand.L', True)
m.add(beam((gx - .2, gy + .11, gz), (gx + .12, gy + .1, gz), .42, .16, face=(0, 1, 0), pal='umber', seed=3), 'hand.L', mirror=True)
for i in range(3):
    z, w = gz + (i - 1) * .155, .145 - .012 * (i == 0)
    pts = [(gx + .13, gy + .19), (gx + .2, gy - .0), (gx + .1, gy - .17), (gx - .09, gy - .16)]
    for j in range(3):
        a, b = np.array((*pts[j], z)), np.array((*pts[j + 1], z))
        out = np.cross((0, 0, 1), b - a)
        d = (b - a) / np.linalg.norm(b - a) * .025
        m.add(beam(a - d, b + d, w, .13 - .012 * j, .92, .022, -out if np.dot(out, (a + b) / 2 - np.array(GRIP)) < 0 else out,
                   ('sand', 'umber', 'sand')[j], 80 + i * 3 + j), 'hand.L', mirror=True)
th = [(gx - .16, gy + .08, gz + .2), (gx - .1, gy - .12, gz + .27), (gx + .06, gy - .2, gz + .25)]
for j in range(2):
    m.add(beam(th[j], th[j + 1], .13, .13, .9, .022, (0, 0, 1), ('umber', 'sand')[j], 95 + j), 'hand.L', mirror=True)

# ---------------------------------------------------------------- legs

s = slab([(-.2, .2), (.02, .27), (.21, .18), (.2, -.14), (0, -.26), (-.17, -.17)], .13, .06, 'sand', 101)
Set([s]).bend_z(.42).aim((.52, -.17, .97), (-.2, .45, 1), (.6, -1, .3)).add('leg1.L', True)
s = slab([(-.19, .2), (.19, .18), (.15, -.2), (-.13, -.21)], .12, .05, 'umber', 102)
Set([s]).bend_z(.4).aim((.62, .1, .94), (-.15, .5, 1), (1, .5, .1)).add('leg1.L', True)
s = slab([(-.13, .1), (0, .16), (.13, .1), (.11, -.1), (0, -.15), (-.11, -.1)], .13, .06, 'basalt', 103, step=.1)
Set([s]).aim((.51, -.36, .72), (0, -.1, 1), (.15, -1, .1)).add('leg2.L', True)
for q, (p, fc, w) in enumerate((((.66, -.05, .58), (1, -.35, .2), .26), ((.42, -.05, .57), (-1, -.4, .1), .22), ((.55, .13, .66), (.1, 1, .8), .24))):
    s = slab([(-w / 2, .17), (w / 2, .16), (w * .4, -.18), (-w * .4, -.17)], .09, .03, ('sand', 'umber', 'umber')[q], 104 + q, step=.12)
    Set([s]).aim(p, (-.05, -.85, .8), fc).add('leg2.L', True)
hk = crystal(.09, .22, 5, tip=.6, base=1.2, seed=8)
m.add(weather(hk, 'basalt', 7).aim((.565, .24, .43), (.05, 1, .5)), 'foot.L', mirror=True)
s = slab([(-.11, .14), (.11, .14), (.14, -.12), (-.14, -.12)], .1, .03, 'sand', 108, step=.12)
Set([s]).bend_z(.25).aim((.575, -.07, .33), (0, .38, 1), (.05, -1, .4)).add('foot.L', True)
s = slab([(-.11, .13), (.11, .13), (.13, -.11), (-.13, -.11)], .09, .03, 'umber', 109, step=.12)
Set([s]).bend_z(.25).aim((.57, .2, .27), (0, .5, 1), (.05, 1, .1)).add('foot.L', True)
fet = ring(.17, seg=12, section=[(-.03, -.05), (.03, -.045), (.045, 0), (.03, .045), (-.03, .05)], sharp=25).scale(1, 1.05, 1)
m.add(weather(fet, 'bronze', 4).rot(-14, 0, 0).move(.58, .0, .215), 'foot.L', mirror=True)
for q in (-1, 1):  # cloven hoof
    h = block((.185, .42, .2), (.8, .62), .03, 1, (0, .07), 25).subdiv(1, True).displace(.012, 9, q)
    weather(h, 'basalt', 11 + q).tint('#a07a68', lambda v, n: .5 * smoothstep(v[:, 2], -.04, -.1))
    m.add(h.rot(0, 0, -5 * q).move(.58 + .1 * q, -.1, .1), 'foot.L', mirror=True)

# ---------------------------------------------------------------- belt

belt = ring(.45, seg=26, section=[(-.05, -.1), (.02, -.11), (.05, -.08), (.035, 0), (.05, .08), (.02, .11), (-.05, .1)], sharp=25)
m.add(weather(belt, 'bronze', 3).tint('#3f9a78', lambda v, n: .45 * smoothstep(np.sin(v[:, 0] * 19 + v[:, 1] * 13), .4, .9))
      .scale(1.06, .9, 1).move(0, .03, 1.19), 'hips')
for i in range(12):
    a = 2 * math.pi * (i + .5) / 12
    if abs(math.sin(a) + 1) > .06:
        m.add(weather(crystal(.045, .05, 4, tip=.9, base=1), 'bronze').aim((.52 * math.cos(a), .03 + .445 * math.sin(a), 1.19),
              (math.cos(a), math.sin(a), 0)), 'hips')
# The warden's face on the buckle.
bz, by = 1.18, -.47
g = extrude([(-.21, .1), (-.27, .24), (-.14, .19), (0, .25), (.14, .19), (.27, .24), (.21, .1), (.2, -.1), (.1, -.23), (0, -.27), (-.1, -.23), (-.2, -.1)],
            .07, .015)
m.add(weather(g, 'bronze', 5).move(0, by, bz), 'hips')
for q in (1, -1):
    m.add(beam((.02 * q, by - .06, bz + .055), (.18 * q, by - .045, bz + .13), .065, .08, .8, .015, pal='bronze', seed=5), 'hips')
    m.add(leaf(.1, .055, .02, .01, seg=4).grad('#c9ffdd', JADE).use(GLOW).aim((.05 * q, by - .045, bz + .03), (.9 * q, 0, .42)), 'hips')
    m.add(weather(ball((.05, .035, .045), 8, 5), 'bronze').move(.115 * q, by - .045, bz - .035), 'hips')
m.add(weather(crystal(.05, .15, 4, tip=.6, base=1.2), 'bronze').aim((0, by - .03, bz - .05), (0, -.12, 1)), 'hips')
m.add(extrude([(-.11, -.075), (.11, -.075), (.075, -.18), (-.075, -.18)], .02, 0).paint('#160a10').use('stone').move(0, by - .035, bz), 'hips')
for i in range(4):
    x = -.066 + .044 * i
    m.add(beam((x, by - .05, bz - .075), (x, by - .05, bz - .115), .034, .03, .7, .006, pal='sand', seed=i), 'hips')
    m.add(beam((x * .8, by - .05, bz - .185), (x * .8, by - .05, bz - .145), .03, .03, .7, .006, pal='sand', seed=i + 7), 'hips')


def tasset(bone, w, h, face, seed, pal='sand', rune=None, mirror=False):
    a, b = [np.asarray(q) for q in m.bones[bone][:2]]
    s = slab([(-w * .42, 0), (w * .42, 0), (w * .5, -h * .7), (w * .1, -h), (-w * .15, -h * .97), (-w * .5, -h * .72)], .09, .03, pal, seed, rough=.012)
    s = carve(s, rune, .02, (0, -h * .48), .036) if rune else Set([s])
    s.aim(a - (b - a) * .04, a - b, face).add(bone, mirror)
    m.add(beam(a + (a - b) * .06, a + (b - a) * .14, w * .72, .13, pal='bronze', face=face, seed=seed), bone, mirror=mirror)


tasset('tasF', .3, .56, (0, -1, 0), 121, 'basalt', [[(-2, 3), (-2, -2), (0, -4), (2, -2), (2, 3), (-1, 3), (-1, -1), (1, -1), (1, 1.6)]])
tasset('tasA.L', .33, .47, (.45, -1, .1), 122, 'sand', None, True)
tasset('tasB.L', .36, .43, (1, 0, .1), 123, 'umber', None, True)
tasset('tasC.L', .36, .45, (.4, 1, .1), 124, 'sand', None, True)
for i, b in enumerate(tail):
    a, c = [np.asarray(q) for q in m.bones[b][:2]]
    m.add(weather(crystal(.085 - .012 * i, .3, 5, tip=.3, base=.8, seed=i), ('umber', 'sand')[i % 2], i).aim(a - (c - a) * .1, c - a), b)
moss((0, .78, .36), (0, 0, -1), .1, 9, 5, 'tail4', droop=0)

# ---------------------------------------------------------------- head: modelled at the origin, looking to -Y

HK, HO = 1.16, np.array(m.bones['head'][0])
H = lambda p: HO + np.asarray(p, float) * HK


def head(g, bone='head', mirror=False):
    for q in (g if isinstance(g, Set) else [g]):
        m.add(q.scale(HK).move(*HO), bone, mirror=mirror)


sk = fuse([ball((.19, .23, .19)).move(0, -.13, .03), tube([(0, -.2, -.0), (0, -.38, -.05), (0, -.53, -.1)], [(.17, .15), (.13, .12), (.12, .1)]),
           ball((.1, .12, .11)).move(.12, -.14, -.07), ball((.1, .12, .11)).move(-.12, -.14, -.07)], .028, 3, 1100)
head(sk.paint('#3a2018').mottle('#1c0f14', 8, .7).use('stone'))
s = slab([(-.15, .2), (0, .24), (.15, .2), (.2, .06), (.13, -.08), (0, -.15), (-.13, -.08), (-.2, .06)], .08, .04, 'sand', 201, step=.1, jag=.01, rough=.006, bev=.015)
brow = [[(0, -3), (0, 0), (-2.4, 0), (-2.4, 2.4), (0, 2.4), (2.4, 2.4), (2.4, 0), (1.2, 0), (1.2, 1.2), (-1.2, 1.2)]]
head(carve(s, brow, .017, (0, .055), .034).bend_z(.26).aim((0, -.25, .165), (0, .62, .8), (0, -.8, .62)))
s = slab([(-.095, .18), (.095, .18), (.075, -.02), (.09, -.2), (0, -.23), (-.09, -.2), (-.075, -.02)], .07, .03, 'umber', 202, step=.1, jag=.008, rough=.008, bev=.014)
head(Set([s]).bend_z(.14).aim((0, -.455, .03), (0, .92, .4), (0, -.4, .92)))
for q in (1, -1):
    pass
bl = tube([(.015, -.4, .055), (.1, -.385, .1), (.19, -.31, .165), (.255, -.2, .235)], [(.05, .045), (.062, .055), (.06, .05), (.02, .02)], sides=6, res=2, sharp=25)
head(weather(bl, 'sand', 7).tint(PAL['sand'][3], lambda v, n: .6 * smoothstep(n[:, 2], .5, .9)), mirror=True)
head(plate([(-.075, .035), (.085, .045), (.08, -.04), (-.05, -.045)], .03, .0, 1).paint('#0c0610').use('stone').aim((.125, -.325, .045), (0, 0, 1), (.62, -1, 0)), mirror=True)
eye = leaf(.135, .062, .02, .012, tip=.5, seg=6)
head(eye.grad('#f2fff6', JADE).use(GLOW).aim((.075, -.375, .02), (.8, .5, .33), (.62, -1, 0)), mirror=True)
s = slab([(-.1, .07), (.02, .09), (.12, .03), (.1, -.09), (-.06, -.1)], .07, .03, 'sand', 204, step=.09, jag=.008, bev=.014)
head(Set([s]).aim((.165, -.235, -.07), (0, .15, 1), (1, -.55, 0)), mirror=True)
s = slab([(-.08, .07), (.07, .06), (.07, -.07), (-.08, -.05)], .05, .02, 'umber', 205, step=.09, jag=.006, bev=.012)
head(Set([s]).aim((.13, -.41, -.075), (0, .3, 1), (1, -.25, .1)), mirror=True)
sn = block((.27, .17, .19), (.85, .8), .035, 2, (0, .02), 30).subdiv(1, True).displace(.012, 10, 3)
head(weather(sn, 'umber', 6).tint(PAL['sand'][2], lambda v, n: .6 * smoothstep(n[:, 2], .3, .9)).rot(12, 0, 0).move(0, -.57, -.095))
for_n = ring(.034, .016, 10, 6, sharp=40).scale(1.25, 1, 1)
head(weather(for_n, 'umber', 2).aim((.07, -.655, -.075), (.35, -1, .25)), mirror=True)
head(ball((.036, .012, .026), 8, 5).paint('#0a0508').use('stone').rot(0, 0, 20).move(.069, -.655, -.075), mirror=True)
for q in (1, -1):  # teeth of the upper jaw
    for i in range(3):
        a = (.035 + .04 * i, -.63 + .05 * i, -.175)
        head(beam(a, (a[0], a[1], a[2] - .05), .036, .035, .6, .006, pal='sand', seed=i).scale(q, 1, 1))
nr = tube([(-.028, 0, -.005), (-.085, 0, -.05), (-.095, 0, -.12), (-.05, 0, -.185), (.05, 0, -.185), (.095, 0, -.12), (.085, 0, -.05), (.028, 0, -.005)],
          [.012, .017, .021, .025, .025, .021, .017, .012], sides=8, res=3)
m.add(weather(nr, 'bronze', 1).scale(HK).move(*H((0, -.66, -.165))), 'nosering')
# Lower jaw, with an underbite.
jw = slab([(-.13, .2), (.13, .2), (.115, -.1), (.07, -.2), (-.07, -.2), (-.115, -.1)], .09, .03, 'umber', 207, step=.1, jag=.008, bev=.016)
head(Set([jw]).aim((0, -.37, -.225), (0, 1, .1), (0, .1, -1)), 'jaw')
head(plate([(-.09, .14), (.09, .14), (.07, -.15), (-.07, -.15)], .02, .01, 1).paint('#2a0c14').use('stone').aim((0, -.37, -.172), (0, 1, .1), (0, -.1, 1)), 'jaw')
for x, y, h in ((.098, -.5, .125), (.045, -.555, .05), (.11, -.42, .05), (.115, -.35, .045)):
    t = crystal(.022 if h > .1 else .019, h, 5, tip=.6, base=1.1, seed=int(h * 999))
    head(weather(t, 'sand', 3).aim((x, y, -.2), (.35 if h > .1 else 0, -.15, 1)), 'jaw', True)
moss(H((0, -.36, -.285)), (0, .1, -1), .1, 8, 6, 'jaw', droop=0)

# Horns: ridged stone, bronze bands, the left one snapped off.
hp = np.array([(.13, -.09, .12), (.33, -.06, .19), (.58, -.1, .27), (.79, -.24, .42), (.84, -.42, .66), (.72, -.55, .92)])
hr = np.array([.105, .112, .1, .078, .05, 0])


def horn(cut=None):
    p, r = spline(hp, 6), np.maximum(spline(hr[:, None], 6)[:, 0], 0)
    if cut:
        p, r = p[:cut], r[:cut]
    k = np.arange(len(p))
    r = r * (1 + .07 * (k % 2) * (k < 17))
    r[-1] = 0 if not cut else r[-1]
    a = np.linspace(0, 2 * np.pi, 9, endpoint=False)
    g = tube(p, r, res=1, cap='flat', sharp=24, section=np.stack([np.cos(a), np.sin(a)], 1) * (1 + .06 * np.cos(3 * a))[:, None])
    d = np.linalg.norm(g.v[:, None] - p[None], axis=2).argmin(1) / 30
    g.col[:, :3] = mix('#4a2c22', '#ffedc0', smoothstep(d, .12, .95))
    return g.mottle('#7d431b', 6, .4).use('stone'), p, r


for q, cut in ((-1, None), (1, 22)):
    g, p, r = horn(cut)
    if cut:  # jagged break, pale inside
        t = p[-1] - p[-2]
        n = len(g.v) - 2
        ends = np.arange(len(g.v))[(np.linalg.norm(g.v - p[-1], axis=1) < r[-1] * 1.15)]
        rs = np.random.RandomState(4)
        g.v[ends] += np.outer(rs.uniform(-.5, 1.6, len(ends)), t / np.linalg.norm(t)) * .055
        g.col[ends, :3] = rgb('#ffe9b8')
    head(g.scale(q, 1, 1))
    for i0, i1, k in ((3, 6, 1.17), (12, 14, 1.2)):
        b = band(p[i0:i1 + 1], r[i0:i1 + 1] * k, seed=i0, sides=10)
        head(b.scale(q, 1, 1))
ear = Set([leaf(.27, .15, .03, .02, tip=.4, seg=5, curve=.1)])
weather(ear[0], 'umber', 3)
ear.append(leaf(.2, .08, .01, .004, tip=.4, seg=5, curve=.12).paint('#2a1218').use('stone').move(0, -.028, .03))
head(ear.aim((.2, -.05, .05), (1, .18, -.35), (.2, -1, .15)), 'ear.L', True)
moss(H((0, -.02, .23)), (0, -.1, 1), .15, 10, 7, 'head', droop=.7)
moss(H((.1, .08, .2)), (.3, .3, 1), .12, 8, 8, 'head', True, droop=.7)

# ---------------------------------------------------------------- the maul: a temple column, capital first

MX, MY, MZ = -GRIP[0], GRIP[1], GRIP[2]


def maul(g, mirror4=False):
    for i in range(4 if mirror4 else 1):
        for q in (g if isinstance(g, Set) else [g]):
            m.add(q.copy().rot(0, 0, 90 * i).move(MX, MY, MZ), 'maul')


a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
flute = np.stack([np.cos(a), np.sin(a)], 1) * (1 - .17 * (np.arange(16) % 2))[:, None]
sh = tube([(0, 0, -1.0), (0, 0, -.4), (0, 0, .3), (0, 0, .8)], [.07, .074, .08, .09], section=flute, res=3, cap='flat', sharp=22)
maul(weather(sh, 'umber', 3).tint('#ffe3a6', lambda v, n: .35 * smoothstep(np.hypot(v[:, 0], v[:, 1]), .068, .08)))
for z0, z1 in ((-.2, .2), (-.95, -.55)):  # grip wraps
    w = tube([(0, 0, z) for z in np.linspace(z0, z1, 9)], [.088 + .008 * (i % 2) for i in range(9)], sides=10, res=1, cap='flat', sharp=30)
    maul(w.grad('#3a0f12', '#7a2a1c').use('cloth'))
B = lambda pr, sd, seg=16: weather(lathe(pr, seg, sharp=28), 'bronze', sd)
maul(B([(0, -1.2), (.05, -1.17), (.1, -1.08), (.115, -1.03), (.09, -.98), (.0, -.97)], 1))
maul(crystal(.05, .14, 5, tip=.6, seed=2).grad('#8dffc0', '#2fdc82').use(GLOW).rot(180, 0, 0).move(0, 0, -1.17))
maul(B([(0, .24), (.11, .24), (.125, .28), (.11, .32), (0, .32)], 2))
maul(B([(0, .68), (.12, .68), (.155, .73), (.135, .78), (.165, .83), (.12, .87), (0, .87)], 4))
bell = lathe([(0, .82), (.13, .83), (.15, .95), (.2, 1.06), (.28, 1.14), (0, 1.15)], 16, sharp=30)
maul(weather(bell, 'umber', 5))
for i in range(8):  # acanthus leaves
    lf = leaf(.34 if i % 2 else .27, .17, .035, .025, tip=.55, seg=5, curve=.42)
    weather(lf, 'sand', i).tint('#ffe3a6', lambda v, n: .5 * smoothstep(v[:, 2], .2, .3))
    maul(lf.aim((0, -.135, .85), (0, -.08, 1), (0, -1, 0)).rot(0, 0, 45 * i))
# Bronze scrolls on the corners.
th = np.linspace(0, 2 * np.pi * 1.6, 22)
vol = tube(np.stack([.115 * np.exp(-.16 * th) * np.cos(th), 0 * th, .115 * np.exp(-.16 * th) * np.sin(th)], 1), .03 * np.exp(-.07 * th), sides=5, res=1, sharp=40)
vol = vol.scale(1, 2.0, 1)
maul(weather(vol, 'bronze', 3).move(.3, 0, 1.12).rot(0, 0, 45), True)
s = slab([(-.37, -.37), (0, -.33), (.37, -.37), (.33, 0), (.37, .37), (0, .33), (-.37, .37), (-.33, 0)], .13, .01, 'sand', 301, step=.17)
maul(Set([s]).rot(-90, 0, 0).move(0, 0, 1.24))
core_b = block((.56, .56, .4), 1, .04, 1, sharp=25).subdiv(1, True).displace(.02, 5, 2)
maul(weather(core_b, 'basalt', 7).move(0, 0, 1.5))
fc = slab([(-.25, -.16), (.25, -.16), (.25, .16), (-.25, .16)], .07, .01, 'basalt', 303, step=.17, rough=.004)
rune = [[(-6, -3), (-6, 3), (-1, 3), (-1, -1.5), (-4, -1.5), (-4, 1), (-2.6, 1)], [(-6, -3), (6, -3), (6, 3), (1, 3), (1, -1.5), (4, -1.5), (4, 1), (2.6, 1)]]
maul(carve(fc, rune, .024, (0, 0), .036).move(0, -.285, 1.5), True)
for z, w in ((1.32, .68), (1.68, .7)):
    bb = block((w, w, .085), 1, .02, 1, sharp=25)
    maul(weather(bb, 'bronze', 4).move(0, 0, z))
    for i in range(3):
        maul(weather(crystal(.035, .035, 4, tip=.9, base=1), 'bronze').aim(((i - 1) * .25, -w / 2, z), (0, -1, 0)), True)
s = slab([(-.31, -.31), (.31, -.31), (.31, .31), (-.31, .31)], .13, .05, 'sand', 305, step=.16, jag=.03)
maul(Set([s]).rot(-90, 0, 0).move(0, 0, 1.78))

# ---------------------------------------------------------------- moss and crystals

moss((1.08, -.12, 2.78), (.2, -.2, 1), .17, 10, 11, 'shoulder.L', True)
moss((1.3, .22, 2.6), (.8, .2, .7), .13, 8, 12, 'shoulder.L', True)
moss((.5, .3, 2.5), (.1, .5, 1), .16, 9, 13, 'chest', True)
moss((.0, .56, 1.86), (0, 1, .3), .11, 8, 14, 'chest')
moss((.62, -.42, 2.2), (.4, -1, .5), .09, 7, 15, 'chest', True)
moss((1.95, .3, 2.3), (0, .8, .8), .1, 7, 16, 'arm2.L', True)
moss((.6, -.2, 1.14), (.5, -.5, 1), .09, 7, 17, 'leg1.L', True)
shards((.98, .22, 2.76), (.15, .35, 1), .42, 4, 1, 'shoulder.L', True, 1)
shards((.24, .46, 2.55), (.25, .7, 1), .44, 4, 2, 'chest', True, 1)
shards((0, .42, 2.6), (0, .6, 1), .5, 3, 3, 'chest', glow=2)
shards((1.42, .3, 2.3), (1, .7, .35), .24, 3, 4, 'shoulder.L', True, 0)

# ---------------------------------------------------------------- stance and tracks

MAUL0 = (-.55, -1.0, 1.66, -.78, -.1, .55, 0, -1, 0, 1, .55, -.7)
FL, FR = (.6, -.1, 0, 0, 14), (-.6, .2, 0, 0, -18)
m.stance({'hips': dict(loc=(0, .04, -.06), rot=(4, 0, 0)), 'spine': (6, 0, 0), 'chest': (10, 0, 0), 'neck': (0, 0, 0), 'head': (-10, 0, 0)})
for q in '.L', '.R':
    m.ik('foot' + q, ('leg1' + q, 'leg2' + q, 'foot' + q))
m.ik('hand.R', ('arm1.R', 'arm2.R', 'hand.R'), follow='maul', at=(MX, MY, MZ))
m.ik('hand.L', ('arm1.L', 'arm2.L', 'hand.L'), follow='maul', at=(MX, MY, MZ - .75))
m.ik('hang', ('hang', 'hang', 'hang'))
m.hang = [dict(bones=[b], spring=.02, limit=38, thigh=.3) for b in ('tasA.L', 'tasA.R', 'tasB.L', 'tasB.R', 'tasC.L', 'tasC.R', 'tasF')]
m.hang += [dict(bones=['nosering'], limit=60), dict(bones=tail, spring=.004)]
m.hang += [dict(bones=[c[:-2] + q for c in chain]) for q in ('.L', '.R')]

m.tracks = {'idle': {'maul': {0: MAUL0}, 'foot.L': {0: FL}, 'foot.R': {0: FR}},
            'attack': {'maul': {0: MAUL0}, 'foot.L': {0: FL}, 'foot.R': {0: FR}},
            'defend': {'maul': {0: MAUL0}, 'foot.L': {0: FL}, 'foot.R': {0: FR}}}
m.clip('idle', 80, {}, loop=True)
m.clip('attack', 72, {}, hit=30)
m.clip('defend', 62, {}, guard=(13, 46))

if __name__ == '__main__':
    n = {}
    for g in m.parts:
        n[g.w[1][0]] = n.get(g.w[1][0], 0) + sum(len(q) - 2 for q in g.f)
    print('tris by bone', sorted(n.items(), key=lambda kv: -kv[1])[:16])
    m.finish(card=dict(clip='attack', frame=24, yaw=35, pitch=4))
