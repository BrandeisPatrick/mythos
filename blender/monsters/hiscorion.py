"""Hiscorion, the Final Stage: a scorpion king of clean toy blocks, the last boss of a game that never existed.

Everything sits on a grid. A Kit collects boxes in grid units for one bone, drops the faces that nobody sees and turns the rest into
blocks with soft edges. The poses move in snappy steps: a value rests, then jumps to the next key in three frames.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

V = Vector
U = .16   # the main block; halves of it make the pixels, doubles and more the armour
K = .13   # the block of the claws
INK = {   # three flat steps of cyan, then the accents. name: (colour, material)
    'L': ('#84e6fd', 'bone'), 'C': ('#35d0f2', 'bone'), 'D': ('#1493cd', 'bone'), 'N': ('#17285a', 'bone'),
    'Y': ('#ffcb1f', 'bone'), 'M': ('#ff2f8e', 'bone'), 'W': ('#f6fcff', 'bone'), 'G': ('#ff3d9a', 'gem'),
    'y': ('#d8a70e', 'glow:#ffd83a'), 'm': ('#c80f5c', 'glow:#ff3f9c'), 'c': ('#2cc4ee', 'glow:#7df0ff'), 'w': ('#fff0c8', 'glow:#ffe9a0'),
}


# ---------------------------------------------------------------- blocks

def plain(lo, hi, vis):
    """A bare box, for lit pixels: they show no shade, so an edge would be wasted."""
    v = np.array([[(lo, hi)[(i >> a) & 1][a] for a in range(3)] for i in range(8)])
    quads = [(0, 4, 6, 2), (1, 3, 7, 5), (0, 1, 5, 4), (2, 6, 7, 3), (0, 2, 3, 1), (4, 5, 7, 6)]
    return v, [q for q, k in zip(quads, vis) if k]


def rounded(lo, hi, vis, b, seg=2, strip=True):
    """One block with a round edge and, inside every face, a narrow flat strip, so that the shading of the edge never runs into the
    face. vis: which of -x +x -y +y -z +z can be seen; what nobody sees is left out."""
    c, h = (lo + hi) / 2, (hi - lo) / 2
    b = min(b, .34 * h.min())
    st = min(b * .7, .3 * h.min())
    v, idx, f = [], {}, []

    def add(key, q):
        if key not in idx:
            idx[key] = len(v)
            v.append(np.asarray(q, float))
        return idx[key]

    def p(a, s, k, sj, sk):
        """Corner of face (axis a, side s): ring 0 = outer, 1 = inner."""
        q = np.empty(3)
        j, l = (a + 1) % 3, (a + 2) % 3
        e = b + k * st
        q[a], q[j], q[l] = s * h[a], sj * (h[j] - e), sk * (h[l] - e)
        return add((a, s, k, sj, sk), q)

    def ball(sg, w):
        """A point on the round corner at the signs sg, in direction w (0 or 1 for each axis)."""
        w = np.array(w, float)
        return add(('b', *sg, *w), np.array(sg) * (h - b + b * w / np.linalg.norm(w)))

    def face(ids, n):
        a, q, r = v[ids[0]], v[ids[1]], v[ids[2]]
        f.append(tuple(ids) if np.dot(np.cross(q - a, r - a), n) > 0 else tuple(ids[::-1]))

    def out(a, sg):
        return p(a, sg[a], 0, sg[(a + 1) % 3], sg[(a + 2) % 3])
    seen = lambda a, s: vis[2 * a + (s > 0)]
    E = np.eye(3)
    ring4 = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for a in range(3):
        j, l = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            if seen(a, s):
                face([p(a, s, int(strip), *q) for q in ring4], E[a] * s)
            for i in range(4 * strip):
                q, r = ring4[i], ring4[(i + 1) % 4]
                side = (j, q[0]) if q[0] == r[0] else (l, q[1])
                if seen(a, s) or seen(*side):
                    face([p(a, s, 0, *q), p(a, s, 0, *r), p(a, s, 1, *r), p(a, s, 1, *q)], E[a] * s)
            for t in (-1, 1):  # the round edge between face (a, s) and face (j, t)
                if not (seen(a, s) or seen(j, t)):
                    continue
                e0, e1 = [0] * 3, [0] * 3
                e0[a] = e1[a] = s
                e0[j] = e1[j] = t
                e0[l], e1[l] = -1, 1
                w = tuple(int(q in (a, j)) for q in range(3))
                rows = [(out(a, e0), out(a, e1))] + ([(ball(e0, w), ball(e1, w))] if seg == 2 else []) + [(out(j, e0), out(j, e1))]
                for (x, y), (z, u) in zip(rows, rows[1:]):
                    face([x, y, u, z], E[a] * s + E[j] * t)
    for sg in [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]:
        if any(seen(a, sg[a]) for a in range(3)):
            n = np.array(sg, float)
            if seg == 1:
                face([out(a, sg) for a in range(3)], n)
            else:
                X, Y, Z = (out(a, sg) for a in range(3))
                xy, yz, zx, o = ball(sg, (1, 1, 0)), ball(sg, (0, 1, 1)), ball(sg, (1, 0, 1)), ball(sg, (1, 1, 1))
                for q in ([X, xy, o, zx], [Y, yz, o, xy], [Z, zx, o, yz]):
                    face(q, n)
    return np.array(v) + c, f


class Kit:
    """Boxes on a grid for one bone. Corners in grid units, on eighths."""
    Q = 8

    def __init__(s, bone, u=U, T=None, mirror=False, b=.024):
        s.bone, s.u, s.T, s.mirror, s.b, s.boxes = bone, u, T, mirror, b, []

    def box(s, x0, x1, y0, y1, z0, z1, c='C', sym=False):
        s.boxes.append((x0, x1, y0, y1, z0, z1, c))
        if sym:
            s.boxes.append((-x1, -x0, y0, y1, z0, z1, c))
        return s

    def row(s, xs, ys, zs, c='C', sym=False, skip=()):
        """Blocks between the grid lines xs, ys, zs. c: a colour, or fn(i, j, k). skip: cells (i, j) or (i, j, k) to leave out."""
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                for k in range(len(zs) - 1):
                    q = c(i, j, k) if callable(c) else c
                    if q and (i, j) not in skip and (i, j, k) not in skip:
                        s.box(xs[i], xs[i + 1], ys[j], ys[j + 1], zs[k], zs[k + 1], q, sym)
        return s

    def art(s, rows, at, p, d, c, plane='xz'):
        """Pixels: rows of text from top to bottom, centred on `at`. Letters in c name the colour. d = thickness."""
        n, w = len(rows), len(rows[0])
        for i, r in enumerate(rows):
            for j, ch in enumerate(r):
                if ch in c:
                    x, t = at[0] + (j - w / 2) * p, (n / 2 - i - 1) * p
                    if plane == 'xz':
                        s.box(x, x + p, at[1] - d, at[1], at[2] + t, at[2] + t + p, c[ch])
                    else:  # lying on top, upright for somebody who looks from behind (from +Y)
                        s.box(-x - p, -x, at[1] - t - p, at[1] - t, at[2], at[2] + d, c[ch])
        return s

    def geo(s):
        q = np.array([b[:6] for b in s.boxes]) * s.Q
        r = np.round(q).astype(int)
        if np.abs(q - r).max() > 1e-6:
            raise ValueError(f'{s.bone}: a box is off the grid')
        lo = r[:, ::2].min(0) - 1
        occ = np.zeros(r[:, 1::2].max(0) - lo + 2, np.int8)
        cut = [tuple(slice(x[2 * a] - lo[a], x[2 * a + 1] - lo[a]) for a in range(3)) for x in r]
        for c in cut:
            occ[c] += 1
        if occ.max() > 1:
            bad = np.argwhere(occ > 1)
            print(f'overlap in {s.bone}: {len(bad)} cells, from {(bad.min(0) + lo) / s.Q} to {(bad.max(0) + 1 + lo) / s.Q}')
        parts = {}
        for bx, x, c in zip(s.boxes, r, cut):
            vis = []
            for a in range(3):
                for side in (0, 1):
                    k = list(c)
                    at = c[a].start - 1 if side == 0 else c[a].stop
                    k[a] = slice(at, at + 1)
                    vis.append(not occ[tuple(k)].all())
            if not any(vis):
                continue
            w = np.array(bx[:6], float) * s.u
            hx, mat = INK[bx[6]]
            lo, hi = w[::2] + .002, w[1::2] - .002
            v, f = plain(lo + .002, hi - .002, vis) if mat.startswith('glow') else rounded(lo, hi, vis, s.b, 2 if (hi - lo).min() > .11 else 1)
            V0, F0, C0 = parts.setdefault(mat, ([], [], []))
            n = sum(len(q) for q in V0)
            V0.append(v)
            F0 += [tuple(i + n for i in q) for q in f]
            C0.append(np.tile([*rgb(hx), 1], (len(v), 1)))
        for mat, (v, f, c) in parts.items():
            g = Geo(np.vstack(v), f, np.vstack(c), mat, 180)
            if not mat.startswith('glow'):
                g.surface('smooth')
            yield g

    def done(s):
        for g in s.geo():
            if s.T is not None:
                M = np.array(s.T)
                g.v = g.v @ M[:3, :3].T + M[:3, 3]
            m.add(g, s.bone, mirror=s.mirror)
        return s


def fxblock(size, tones, b=.03, at=(0, 0, 0), R=None, vis=(True,) * 6):
    """A lit block for the effects. Effects have no shade of their own, so every side gets a flat tone: top, side, edge."""
    h = np.broadcast_to(np.asarray(size, float), 3) / 2
    v, f = rounded(-h, h, vis, b, 1, False)
    top, side, low, edge = (rgb(c) for c in tones)
    vv, ff, cc = [], [], []
    for q in f:
        p = v[list(q)]
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n /= np.linalg.norm(n)
        c = edge if np.abs(n).max() < .95 else top if n[2] > .5 else low if n[2] < -.5 else side if abs(n[1]) > .5 else side * .5 + low * .5
        ff.append(tuple(range(len(vv), len(vv) + len(q))))
        vv += list(p)
        cc += [(*c, 1)] * len(q)
    g = Geo(np.array(vv), ff, cc, 'fx', 5)
    if R is not None:
        g.v = g.v @ np.array(R.to_3x3() if len(R) == 4 else R).T
    return g.move(*at)


SUN = ('#ffe04a', '#ffc21a', '#ff960a', '#fff3b0')
SKY = ('#8cf0ff', '#35d0f2', '#1493cd', '#e6fcff')
ROSE = ('#ff6cb4', '#ff2f8e', '#c81266', '#ffd0e6')
ICE = ('#ffffff', '#ecfdff', '#b4f2ff', '#ffffff')


# ---------------------------------------------------------------- monster and its poses

def rot3(x=0, y=0, z=0):
    return Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_matrix()


def basis(a, b):
    a, b = V(a).normalized(), V(b)
    b = (b - a * b.dot(a)).normalized()
    return Matrix((a, b, a.cross(b))).transposed()


class Pose:
    """The body in one frame. D[bone] moves a point of the rest model to where it is now."""
    def __init__(s):
        s.D, s.scale = {}, {}

    def d(s, b):
        if b not in s.D:
            p = m.bones[b][2]
            s.D[b] = s.d(p).copy() if p else Matrix.Identity(4)
        return s.D[b]

    def h(s, b):
        return V(m.bones[b][0])

    def world(s, b, pos, R=None):
        s.D[b] = Matrix.Translation(V(pos)) @ (R or Matrix.Identity(3)).to_4x4() @ Matrix.Translation(-s.h(b))

    def fk(s, b, x=0, y=0, z=0, loc=(0, 0, 0)):
        """Turn a bone about its own axes in the frame of its parent, after a shift."""
        h = s.h(b)
        s.D[b] = s.d(m.bones[b][2]) @ Matrix.Translation(h + V(loc)) @ rot3(x, y, z).to_4x4() @ Matrix.Translation(-h)

    def pt(s, b, p):
        return s.d(b) @ V(p)

    def leg(s, b1, b2, foot, E):
        """Two stiff parts: the rest point `foot` of b2 lands on E."""
        P0, K0, E0 = s.h(b1), s.h(b2), V(foot)
        u, v = K0 - P0, E0 - K0
        P = s.pt(m.bones[b1][2], P0)
        d = E - P
        D = min(max(d.length, abs(u.length - v.length) + 1e-3), (u.length + v.length) * .999)
        x = (u.length_squared + D * D - v.length_squared) / (2 * D)
        d.normalize()
        n0 = u.cross(v)
        pole = V((0, 0, 1)) - d * d.z
        pole.normalize()
        J = P + d * x + pole * math.sqrt(max(u.length_squared - x * x, 0))
        E2 = P + d * D
        n = (J - P).cross(E2 - J)
        s.world(b1, P, basis(J - P, n) @ basis(u, n0).transposed())
        s.world(b2, J, basis(E2 - J, n) @ basis(v, n0).transposed())


class Blocky(Monster):
    poser = None

    def _make_object(s, name, parts):
        """The picture step rounds every surface, which would bend long straight blocks. A full crease on every edge keeps them as
        they are (no part here has sharp edges, so battle.soften leaves the creases alone); the round edges are modelled."""
        o = super()._make_object(name, parts)
        if name.endswith('_body'):
            if 'sharp_edge' in o.data.attributes:
                raise ValueError('sharp edges in the body')
            a = o.data.attributes.new('crease_edge', 'FLOAT', 'EDGE')
            a.data.foreach_set('value', np.ones(len(o.data.edges), np.float32))
        return o

    def _make_actions(s):
        ad = s.arm.animation_data_create()
        Q0 = {b: s.arm.data.bones[b].matrix_local.to_quaternion() for b in s.bones}
        for name, c in s.clips.items():
            L, data = c['length'], {b: [] for b in s.bones}
            for f in range(L + 1):
                P = Pose()
                s.poser(P, name, f, L)
                for b, (h, _, p) in s.bones.items():
                    M = (P.d(p).inverted() if p else Matrix.Identity(4)) @ P.d(b)
                    lo = Q0[b].inverted() @ (M @ V(h) - V(h))
                    q = Q0[b].inverted() @ M.to_3x3().to_quaternion() @ Q0[b]
                    if data[b] and data[b][-1] and Quaternion(data[b][-1][3:7]).dot(q) < 0:
                        q.negate()
                    sc = P.scale.get(b, HIDDEN if b.startswith('fx') else 1)
                    if b.startswith('fx') and np.max(sc) <= HIDDEN:
                        lo = q = None  # where it waits is filled in below
                    data[b].append(None if q is None else (*lo, *q, *((max(sc, HIDDEN),) * 3 if np.isscalar(sc) else sc)))
            for b, rows in data.items():
                if None in rows:  # out of sight inside the body; next to a frame that shows it, already in place
                    away = (*(Q0[b].inverted() @ (HOME - V(s.bones[b][0]))), 1, 0, 0, 0, *(HIDDEN,) * 3)
                    near = lambda f: next((rows[g] for g in (f + 1, f - 1) if 0 <= g <= L and rows[g]), None)
                    data[b] = [r or (*near(f)[:7], *(HIDDEN,) * 3) if r or near(f) else away for f, r in enumerate(rows)]
            act = bpy.data.actions.new(name)
            ad.action = act
            s.arm.pose.bones[0].keyframe_insert('location', frame=0)
            bag = act.layers[0].strips[0].channelbag(ad.action_slot)
            for fc in list(bag.fcurves):
                bag.fcurves.remove(fc)
            for b, rows in data.items():
                a = np.array(rows)
                for path, k0, n in (('location', 0, 3), ('rotation_quaternion', 3, 4), ('scale', 7, 3)):
                    still = np.ptp(a[:, k0:k0 + n], 0).max() < 1e-7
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
        s.pose('idle', 0)
        for tr in ad.nla_tracks:
            tr.mute = tr.name != 'idle'


m = Blocky('hiscorion', 'Hiscorion, the Final Stage', deck='Arcade', role='ace', attribute='LIGHT', type='Machine', level=8,
           atk=2900, defense=2300, accent='#35d0f2', range='ranged',
           lore='No one remembers who built the last door, only that a king of blocks was waiting behind it. '
                'He has kept the highest score for a thousand years, and he still asks each visitor for a coin.')
B = m.bone
SIDES = (('.L', 1), ('.R', -1))
u3 = lambda x, y, z: (x * U, y * U, z * U)

# ---------------------------------------------------------------- body: a raised front, three stepped plates behind

B('root', (0, 0, 0), (0, 0, .25))
B('chest', u3(0, -2, 5), u3(0, -2, 7), 'root')
B('abd1', u3(0, 1, 5), u3(0, 3, 5), 'chest')
B('abd2', u3(0, 3.5, 5), u3(0, 5.5, 5), 'abd1')
B('abd3', u3(0, 6, 5), u3(0, 8, 5), 'abd2')
B('head', u3(0, -6, 7), u3(0, -6, 9), 'chest')
B('jaw', u3(0, -7, 5.5), u3(0, -9, 5.5), 'head')
B('eyes', u3(0, -9.75, 8), u3(0, -9.75, 9), 'head')
B('crown', u3(0, -7.5, 11), u3(0, -7.5, 12), 'head')

k = Kit('chest')
k.row((-3, -1, 1, 3), (-5, -2, 1), (3, 4), 'D')
k.row((-4, -2, 0, 2, 4), (-6, -4, -2, 0, 1), (4, 6), lambda i, j, l: 'D' if i in (0, 3) else 'C', skip={(0, 0), (3, 0)})
k.row((-3.5, -2, 2, 3.5), (-5, -3, -1, 1), (6, 7), lambda i, j, l: 'C' if i != 1 else None)
k.row((-2, 0, 2), (-5, -4), (6, 7), 'C')
k.box(-2, 2, -4, 1, 6, 6.5, 'N')
HEART = ['.XX.XX.', 'XXXXXXX', 'XXXXXXX', '.XXXXX.', '..XXX..', '...X...']
k.art(HEART, (0, -1.5, 6.5), .5, .5, {'X': 'm'}, 'xy')
k.box(2.5, 3.5, -2.5, -1.5, 7, 7.5, 'Y', True)
k.box(2.5, 3.5, -4.5, -3.5, 7, 7.5, 'L', True).box(2.5, 3.5, -.5, .5, 7, 7.5, 'L', True)
k.done()

for n, y0, y1, w, z in (('abd1', 1, 3.5, 4, 7.5), ('abd2', 3.5, 6, 3.5, 7), ('abd3', 6, 8.5, 2.5, 6.5)):
    k = Kit(n)
    k.box(-w + 1, w - 1, y0 + .25, y1 - .25, 3.25, 4, 'N')
    k.row((-w, -1, 1, w), (y0 + .25, y1 - .25), (4, z - 1.5), 'D')
    k.box(1, w - .5, y0, y1 - .5, z - 1.5, z - .5, 'C', True)
    k.box(-1, 1, y0, y1 - .5, z - 1.5, z - .75, 'N')
    k.box(1, w - 1, y0 + .5, y1 - .5, z - .5, z, 'L', True)
    k.box(-.5, .5, y0 + .5, y1 - 1, z - .75, z - .25, 'y')
    k.box(w - .5, w, y0 + .5, y1 - 1, z - 1.5, z - 1, 'L', True)
    k.done()

# ---------------------------------------------------------------- head

k = Kit('head')
k.box(-2, 2, -6, -5, 6, 9, 'N')
k.row((-3, -1, 1, 3), (-8, -6), (6, 8, 10), 'C')
k.box(2.5, 3, -9.5, -8, 6.5, 9, 'C', True).box(-2.5, 2.5, -9.25, -8, 6.5, 9, 'N')
k.box(-2.5, 2.5, -9.75, -8, 5.75, 6.5, 'D').box(2.5, 3, -9.5, -8, 5.75, 6.5, 'D', True)
k.row((-3, -1, 1, 3), (-10, -8), (9, 10), lambda i, j, l: 'L')
k.box(-1, 1, -10.25, -10, 8.5, 9.75, 'C')
k.box(3, 4, -8.5, -6.5, 6.5, 8.5, 'D', True).box(4, 4.5, -8, -7, 7, 8, 'Y', True)
k.done()
k = Kit('eyes')
k.art(['XX......XX', 'XXXX..XXXX', '.XXW..WXX.'], (0, -9.25, 7.75), .5, .25, {'X': 'y', 'W': 'w'})
k.done()
k = Kit('jaw')
k.box(-1.5, 1.5, -9, -6.5, 4.5, 5.25, 'D').box(1.5, 3, -10, -8, 4.25, 5.75, 'C', True).box(1.5, 2.5, -11, -10, 3.75, 5.25, 'L', True)
k.box(1.5, 2, -11, -10.5, 3.25, 3.75, 'W', True)
k.box(.25, .75, -9.5, -9, 5, 5.75, 'W', True).box(-1.5, 1.5, -9.5, -9, 4.5, 5, 'C')
k.done()
k = Kit('crown')
k.row((-2.5, -1.5, 1.5, 2.5), (-9.5, -8.5, -6.5, -5.5), (10, 11), 'Y', skip={(1, 1)})
k.box(-1.5, 1.5, -8.5, -6.5, 10, 10.5, 'M')
for x in (-2.5, 1.5):
    for y in (-9.5, -6.5):
        k.box(x, x + 1, y, y + 1, 11, 12.5, 'Y').box(x + .25, x + .75, y + .25, y + .75, 12.5, 13, 'M')
k.box(-.5, .5, -9.5, -8.5, 11, 13, 'Y').box(-.25, .25, -9.25, -8.75, 13, 13.5, 'M').box(-.5, .5, -6.5, -5.5, 11, 13, 'Y').box(-.25, .25, -6.25, -5.75, 13, 13.5, 'M')
k.box(-.5, .5, -9.75, -9.5, 10, 11, 'm').box(1.5, 2.5, -8, -7, 11, 11.5, 'Y', True)
k.done()

# ---------------------------------------------------------------- tail: separate blocks that float in an arch

TAIL = [(0, 10.75, 5.75), (0, 12.75, 9.5), (0, 12.75, 13.25), (0, 11, 16.5), (0, 8, 18), (0, 5, 18.5)]
HALF = [1.5, 1.5, 1.25, 1.25, 1, 1]
TIP = (0, 2, 18.5)
for i, p in enumerate(TAIL):
    B(f'tail{i + 1}', u3(*p), u3(p[0], p[1], p[2] + 1), 'root')
B('tip', u3(*TIP), u3(TIP[0], TIP[1], TIP[2] + 1), 'root')
GEM = (0, TIP[1] - 3.25, TIP[2])
B('gem', u3(*GEM), u3(0, GEM[1], GEM[2] + 1), 'tip')
for i, p in enumerate(TAIL):
    a = HALF[i]
    k = Kit(f'tail{i + 1}', T=Matrix.Translation(V(u3(*p))))
    e, c, hi = a - .5, 'DDCCLL'[i], 'CCLLLL'[i]  # each block has one shade, from dark to light up the tail
    k.box(-a, a, -a, a, -a, -.25, c).box(-e, e, -e, e, -.25, .25, 'y').box(-a, a, -a, a, .25, a, c)
    k.box(-e, e, -e, e, a, a + .25, hi).box(-.5, .5, -.5, .5, a + .25, a + .5, 'Y')
    k.done()
k = Kit('tip', T=Matrix.Translation(V(u3(*TIP))))
k.row((-1.5, 0, 1.5), (-.5, 1.5), (-1.5, 0, 1.5), 'C')
k.box(-1, 1, -1, -.5, -1, 1, 'N')
k.box(1.5, 2, -1.5, 1, -1, 1, 'L', True).box(-1, 1, -1.5, 1, 1.5, 2, 'L').box(-1, 1, -1.5, 1, -2, -1.5, 'D')
k.box(1.5, 2, -2.5, -1.5, -.5, .5, 'Y', True).box(-.5, .5, -2.5, -1.5, 1.5, 2, 'Y').box(-.5, .5, -2.5, -1.5, -2, -1.5, 'Y')
k.box(-.5, .5, -.5, .5, 2, 2.5, 'Y')
k.done()
k = Kit('gem', T=Matrix.Translation(V(u3(*GEM))))
k.box(-1, 1, -1, 1, -1, 1, 'G')
for a in range(3):
    for t in (-1, 1):
        for w, d0, d1, c in ((.75, 1, 1.5, 'G'), (.5, 1.5, 2, 'G'), (.25, 2, 2.5, 'w')):
            q = [-w, w] * 3
            q[2 * a:2 * a + 2] = (d0, d1) if t > 0 else (-d1, -d0)
            k.box(*q, c)
k.done()

# ---------------------------------------------------------------- legs: eight, planted

LEGS = []
FOOT = (6, 0, -5)
for i, (y, yaw) in enumerate(((-3.75, -8), (-1.25, 9), (1.75, 27), (4.5, 46))):
    hx = (3.75, 3.75, 3.75, 3.25)[i]
    T = Matrix.Translation(V(u3(hx, y, 5))) @ rot3(0, 0, yaw).to_4x4()
    at = lambda *p: tuple(T @ V(u3(*p)))
    par = 'chest' if i < 2 else 'abd1' if i == 2 else 'abd2'
    a, b = B(f'hip{i + 1}.L', at(0, 0, 0), at(1, 0, 0), par), B(f'shin{i + 1}.L', at(5, 0, 2.5), at(5, 0, 1.5), f'hip{i + 1}.L')
    LEGS.append((a[:-2], b[:-2], np.array(at(*FOOT))))
    k = Kit(a, T=T, mirror=True)
    k.box(.25, 1, -.5, .5, -.5, .5, 'N').box(1, 2.5, -.75, .75, -.5, 1.25, 'D').box(2.5, 4, -.75, .75, .5, 2.25, 'C').box(2.75, 3.75, -.5, .5, 2.25, 2.5, 'L')
    k.done()
    k = Kit(b, T=T, mirror=True)
    k.box(4.25, 6, -1, 1, 1.5, 3.25, 'L').box(4.75, 5.5, -.5, .5, 3.25, 3.5, 'Y')
    k.box(5, 6.25, -.75, .75, -1.5, 1.5, 'C').box(5.25, 6.5, -.5, .5, -4, -1.5, 'D').box(5, 7, -.75, .75, -5, -4, 'N')
    k.done()
m.bones['foot'] = None
del m.bones['foot']

# ---------------------------------------------------------------- claws: arcade cabinets with pincers

SHOULDER = V(u3(4, -5, 5.5))
CAB = Matrix.Translation(V((1.60, -1.42, .42))) @ rot3(-22, 0, 16).to_4x4()
cab = lambda x, y, z: CAB @ (V((x, y, z)) * K)
WRIST = cab(0, 2.5, 3.5)
B('claw.L', cab(0, 0, 4), cab(0, 0, 6), 'root')
B('fingA.L', cab(2, 0, 9), cab(2, 0, 11), 'claw.L')
B('fingB.L', cab(-2, 0, 9), cab(-2, 0, 11), 'claw.L')
ARM = [SHOULDER.lerp(WRIST, t) + V((0, 0, .1 * math.sin(math.pi * t))) for t in (.16, .5, .84)]
for i, p in enumerate(ARM):
    B(f'arm{i + 1}.L', p, p + V((0, 0, .1)), 'root')
    k = Kit(f'arm{i + 1}.L', T=Matrix.Translation(p) @ rot3(0, 0, -45).to_4x4(), mirror=True)
    a = (1, 1, 1)[i]
    k.box(-a, a, -a, a, -a, a, 'DCD'[i]).box(-.5, .5, -.5, .5, a, a + .25, 'YLY'[i]).done()

k = Kit('claw.L', K, CAB, True, .02)
k.box(-3, 3, -2, 2.5, 0, 1, 'N')
k.row((-3, 0, 3), (-2, .5, 2.5), (1, 3), 'D')
k.box(-2, -1, -2.25, -2, 1.5, 2.5, 'Y').box(1, 2, -2.25, -2, 1.5, 2.5, 'Y')
k.box(-3, 3, -3, 2.5, 3, 4, 'L')
k.box(-1.75, -1.25, -2.75, -2.25, 4, 4.75, 'N').box(-2, -1, -3, -2, 4.75, 5.5, 'M')
k.box(.25, .75, -2.75, -2.25, 4, 4.25, 'Y').box(1, 1.5, -2.75, -2.25, 4, 4.25, 'M').box(1.75, 2.25, -2.75, -2.25, 4, 4.25, 'Y')
k.box(2.5, 3, -2, 2.5, 4, 8, 'C', True).box(-2.5, 2.5, -1.25, 0, 4, 8, 'N').row((-2.5, 0, 2.5), (0, 2.5), (4, 6, 8), 'C')
k.box(-2.5, 2.5, -2.5, -1.75, 8, 9, 'y').box(2.5, 3, -2.5, -1.75, 8, 9, 'L', True).row((-3, 0, 3), (-1.75, 2.5), (8, 9), 'L')
k.box(-2.5, 2.5, 2.5, 2.75, 7, 7.5, 'Y').box(-2.5, 2.5, 2.5, 2.75, 6, 6.5, 'M')          # stripes on the back
k.box(-1.5, 1.5, 2.5, 3, 2, 5, 'D').box(-.75, .75, 3, 3.25, 2.75, 4.25, 'y')
k.box(3, 3.25, -1, 1.5, 5, 7, 'M', False).box(-3.25, -3, -1, 1.5, 5, 7, 'M', False)
k.done()
k = Kit('fingA.L', K, CAB, True, .02)
k.box(.5, 3, -1.5, 1.5, 9, 11, 'C').box(1.5, 4, -1.5, 1.5, 11, 13, 'C').box(1, 3.5, -1.25, 1.25, 13, 14.5, 'L').box(0, 2, -1, 1, 14.5, 15.5, 'L').box(-.75, .75, -.5, .5, 15.5, 16.25, 'Y')
k.box(1, 1.5, -.75, .75, 11.25, 12.75, 'N').box(4, 4.25, -.5, .5, 11.5, 12.5, 'y')
k.done()
k = Kit('fingB.L', K, CAB, True, .02)
k.box(-3, -.5, -1.5, 1.5, 9, 11, 'D').box(-3.5, -1.5, -1.25, 1.25, 11, 12.5, 'C').box(-3, -1.25, -1, 1, 12.5, 13.5, 'L').box(-2.25, -1, -.5, .5, 13.5, 14.25, 'Y')
k.box(-1.5, -1, -.75, .75, 11.25, 12.25, 'N')
k.done()

SCREENS = {
    'bolt': ['.....XXX..', '....XXX...', '...XXX....', '..XXXXXX..', '....XXX...', '...XXX....', '..XXX.....', '..XX......'],
    'n3': ['..XXXXX...', '......XX..', '......XX..', '...XXXX...', '......XX..', '......XX..', '......XX..', '..XXXXX...'],
    'n2': ['..XXXXX...', '......XX..', '......XX..', '...XXXX...', '..XX......', '..XX......', '..XX......', '..XXXXXX..'],
    'n1': ['....XX....', '...XXX....', '..XXXX....', '....XX....', '....XX....', '....XX....', '....XX....', '..XXXXXX..'],
    'star': ['..........', '....XX....', '...XXXX...', 'XXXXXXXXXX', '..XXXXXX..', '..XXXXXX..', '.XXX..XXX.', '..........'],
    'shield': ['.XXX..XXX.', '.XXXXXXXX.', '.XXXWWXXX.', '.XXWWWWXX.', '.XXXWWXXX.', '..XXXXXX..', '...XXXX...', '....XX....'],
}
for n, art in SCREENS.items():
    hue = {'bolt': 'y', 'star': 'y', 'shield': 'c'}.get(n, 'm')
    for q, sd in SIDES:  # not mirrored: the numbers must read the right way round
        F = Matrix.Scale(-1, 4, V((1, 0, 0))) if sd < 0 else Matrix.Identity(4)
        T = F @ CAB @ F
        b = B(f'scr_{n}{q}', tuple(T @ (V((0, -1.5, 6)) * K)), tuple(T @ (V((0, -1.5, 7)) * K)), 'claw.L')
        Kit(b, K, T, False, .012).art([r for r in art], (0, -1.25, 6), .5, .25, {'X': hue, 'W': 'w'}).done()
m.mirror_bones()
for n in SCREENS:
    m.bones[f'scr_{n}.R'] = tuple(m.bones[f'scr_{n}.R'][:2]) + ('claw.R',)

# ---------------------------------------------------------------- effects

HOME = V((0, 0, .8))  # effects are modelled here and carried to their place by their bones


def fxbone(name, *parts):
    B(name, HOME, HOME + V((0, 0, .1)), 'root')
    g = parts[0]
    for q in parts[1:]:
        g = g + q
    m.add(g.move(*HOME), name)
    return name


def fxart(rows, p, d, tones):
    out = []
    n, w = len(rows), len(rows[0])
    for i, r in enumerate(rows):
        for j, ch in enumerate(r):
            on = lambda y, x: 0 <= y < n and 0 <= x < w and rows[y][x] == 'X'
            if ch == 'X':
                vis = (not on(i, j - 1), not on(i, j + 1), not on(i - 1, j), not on(i + 1, j), True, True)
                out.append(fxblock((p, p, d), (*tones[:3], tones[0]), .002, vis=vis, at=((j - (w - 1) / 2) * p, (i - (n - 1) / 2) * p, 0)))
    g = out[0]
    for q in out[1:]:
        g = g + q
    return g


for i in range(6):  # a lit cage that snaps round each loaded tail block
    a = HALF[i] * U + .05
    bars = []
    for ax in range(3):
        for s in (-1, 1):
            for t in (-1, 1):
                sz, at = [.05] * 3, [0] * 3
                sz[ax], at[(ax + 1) % 3], at[(ax + 2) % 3] = 2 * a + .05, s * a, t * a
                bars.append(fxblock(sz, SUN, .01, at))
    fxbone(f'fx_cage{i + 1}', *bars)
NB = 13
SEG = .44
for i in range(NB):
    big = i % 2 == 0
    s = .46 if big else .34
    parts = [fxblock((s, .40, s), ICE if big else SUN, .05)]
    for a in range(4):
        t = math.radians(90 * a + (45 if big else 0))
        r = .42 if big else .36
        parts.append(fxblock(.15 if big else .11, (ROSE if a % 2 else SKY), .02, (r * math.cos(t), 0, r * math.sin(t))))
    fxbone(f'fx_beam{i + 1}', *parts)
STAR = ['....X....', '...XXX...', '...XXX...', 'XXXXXXXXX', '.XXXXXXX.', '..XXXXX..', '.XXXXXXX.', '.XXX.XXX.', '.X.....X.']
fxbone('fx_muzzle', *[fxblock(q, SUN, .03) for q in ((1.3, .16, .16), (.16, .16, 1.3))], fxblock((.62, .2, .62), ICE, .05))
fxbone('fx_flash', *[fxblock(q, SUN, .05) for q in ((2.6, .3, .3), (.3, 2.6, .3), (.3, .3, 2.2))], fxblock((1.5, .8, .8), SUN, .08), fxblock((.8, 1.5, .8), SUN, .08), fxblock(1.0, ICE, .09))
NC, NS = 16, 8
for i in range(NC):
    fxbone(f'fx_cube{i + 1}', fxblock((.34, .26, .20, .30)[i % 4], (SKY, SUN, ROSE, SKY)[i % 4], .035))
for i in range(NS):
    fxbone(f'fx_star{i + 1}', fxart(STAR, (.095, .072)[i % 2], .14, SUN if i % 4 < 2 else ROSE if i % 4 == 2 else SKY))
for n, tones, w in (('fx_ground1', SUN, 24), ('fx_ground2', SKY, 16)):
    parts = []
    for i in range(w):  # a square ring of blocks on the floor
        q = 4 * i / w
        s, t = int(q), q - int(q)
        x, y = [(-1 + 2 * t, -1), (1, -1 + 2 * t), (1 - 2 * t, 1), (-1, 1 - 2 * t)][s]
        parts.append(fxblock((.2, .2, .08), tones, .02, (x, y, 0)))
    fxbone(n, *parts)

# The wall: eight wide, five high, bricks of three lengths. Real blocks with real shadows.
W = .40
ROWS = ['AABBBCCC', 'DDDEEFFF', 'GGHHHIJJ', 'KKKLLMMM', 'NNNNNNNN']
HUE = dict(A='C', B='L', C='D', D='L', E='Y', F='C', G='M', H='C', I='Y', J='L', K='C', L='D', M='L', N='C')
WALL = []
for r, row in enumerate(ROWS[:4]):
    for ch in sorted(set(row)):
        x0, x1 = row.index(ch), row.rindex(ch) + 1
        WALL.append((ch, (x0 - 4) * W, (x1 - 4) * W, r))
for x0, x1, h in ((0, 2, 'Y'), (2, 4, 'C'), (4, 6, 'M'), (6, 8, 'C')):
    WALL.append((h, (x0 - 4) * W, (x1 - 4) * W, 4))
WY = -2.45
for i, (ch, x0, x1, r) in enumerate(WALL):
    c = V(((x0 + x1) / 2, WY, (r + .5) * W))
    b = B(f'fx_w{i + 1}', c, c + V((0, 0, .1)), 'root')
    k = Kit(b, W, Matrix.Translation(V((0, WY, 0))), b=.035)
    a0, a1, h = x0 / W, x1 / W, HUE.get(ch, ch) if r < 4 else ch
    k.box(a0, a1, -.5, .5, r, r + 1, h)
    n = {'C': 'L', 'L': 'C', 'D': 'C', 'Y': 'M', 'M': 'Y'}[h]
    k.box(a0 + .25, a1 - .25, -.625, -.5, r + .25, r + .75, n).box(a0 + .25, a1 - .25, .5, .625, r + .25, r + .75, n)
    k.done()
fxbone('fx_row', *[fxblock((W * .99, W * 1.4, W * 1.06), ICE if i % 2 else SUN, .04, ((i - 3.5) * W, 0, 0)) for i in range(8)])

# ---------------------------------------------------------------- motion

def snap(f, keys, d=3):
    """Rest on a value, then jump to the next one in the d frames before its key, a little too far, and settle."""
    fr = sorted(keys)
    val = lambda q: np.asarray(keys[q], float)
    if f <= fr[0]:
        return val(fr[0])
    for a, b in zip(fr, fr[1:]):
        if f <= b:
            g = min(d, b - a)
            t = (f - (b - g)) / g
            if t <= 0:
                return val(a)
            e = float(smoothstep(t))
            return val(a) * (1 - e) + val(b) * e
    return val(fr[-1])


def pop(f, a, b, up=2, down=3, over=1.15):
    """0 before a, a jump past 1, rest at 1, gone at b."""
    if f <= a or f >= b:
        return 0.0
    if f < a + up:
        return over * (f - a) / up
    if f > b - down:
        return (b - f) / down
    return 1.0 + (over - 1) * max(0, 1 - (f - a - up) / 2)


def ready():
    return dict(chest=[0] * 6, abd=[0, 0, 0], abdz=[0, 0, 0], head=[0, 0, 0], headz=0, jaw=0, crown=0, eyes=1.0,
                tail=np.zeros((7, 3)), tailr=np.zeros((7, 3)), tails=np.ones(7), gem=1.0, gemr=0.0,
                claw={q: np.zeros(6) for q, _ in SIDES}, fing={q: [0, 0] for q, _ in SIDES}, step=np.zeros((4, 2)), screen='bolt')


def apply(P, s):
    P.fk('chest', *s['chest'][3:], loc=s['chest'][:3])
    for i in range(3):
        P.fk(f'abd{i + 1}', s['abd'][i], 0, 0, (0, 0, s['abdz'][i]))
    P.fk('head', s['head'][0] - 17, *s['head'][1:], loc=(0, 0, s['headz'] + .03))  # the king looks down on nobody: his face is turned up
    P.fk('jaw', s['jaw'])
    P.fk('crown', loc=(0, 0, s['crown']))
    P.scale['eyes'] = (1, s['eyes'], 1)
    base = P.d('abd3')
    for i in range(7):
        n = f'tail{i + 1}' if i < 6 else 'tip'
        h = P.h(n)
        t = i / 6
        follow = (base @ h).lerp(P.d('chest') @ h, .5)
        P.world(n, h.lerp(follow, 1 - .5 * t) + V(s['tail'][i]), rot3(*s['tailr'][i]))
        P.scale[n] = s['tails'][i]
    P.fk('gem', 0, 0, s['gemr'], (0, -.42 * (s['gem'] - 1), 0))
    P.scale['gem'] = s['gem']
    for q, sd in SIDES:
        c = s['claw'][q]
        P.world('claw' + q, P.h('claw' + q) + V((c[0] * sd, c[1], c[2])), rot3(c[3], c[4] * sd, c[5] * sd))
        P.fk('fingA' + q, 0, s['fing'][q][0] * sd, 0)
        P.fk('fingB' + q, 0, -s['fing'][q][1] * sd, 0)
        F = V((sd, 1, 1))
        S, W0 = P.pt('chest', SHOULDER * F), P.pt('claw' + q, WRIST * F)
        S0, W1 = SHOULDER * F, WRIST * F
        for i, t in enumerate((.16, .5, .84)):
            n = f'arm{i + 1}{q}'
            P.world(n, P.h(n) + (S - S0).lerp(W0 - W1, t))
        for n in SCREENS:
            P.scale[f'scr_{n}{q}'] = 1 if n == s['screen'] else HIDDEN
        for i, (a, b, foot) in enumerate(LEGS):
            lift = s['step'][i][0 if sd > 0 else 1]
            E = V(foot) * F
            P.leg(a + q, b + q, E, E + V((0, 0, lift)))


def idle(P, s, f, L):
    beat = 10
    n = L // beat
    seq = lambda *v: snap(f, {i * beat: v[i % len(v)] for i in range(n + 1)}, 4)
    s['chest'][2] = seq(0, -.05)
    s['headz'], s['crown'] = seq(0, .03), seq(0, .04)
    s['head'][2] = seq(0, 0, 8, 8, 0, 0, -8, -8)
    s['jaw'] = seq(0, 0, 10, 0)
    s['abdz'] = [seq(0, .03), seq(.03, 0), seq(0, .03)]
    for i in range(7):  # the wave climbs the tail one block at a time
        s['tail'][i][0] = .16 * snap(f, {k * beat: (0, 1, 1, 0, 0, -1, -1, 0)[(k - i // 2) % 8] for k in range(n + 1)}, 4)
        s['tail'][i][2] = .06 * snap(f, {k * beat: (k + i) % 2 for k in range(n + 1)}, 4)
    s['gemr'] = 45 * snap(f, {k * beat * 2: k for k in range(n // 2 + 1)}, 4)
    s['claw']['.L'][2], s['claw']['.R'][2] = seq(0, .08), seq(.08, 0)
    s['fing']['.L'][:], s['fing']['.R'][:] = [seq(0, 0, 12, 0, 0, 0, 0, 0)] * 2, [seq(0, 0, 0, 0, 0, 0, 12, 0)] * 2
    for i in range(4):
        for q in (0, 1):
            s['step'][i][q] = .10 * seq(*[1 if (k == (i + 4 * q)) else 0 for k in range(8)])
    s['eyes'] = seq(1, 1, 1, 1, 1, .2, 1, 1)


LOAD, FIRE, HIT = [6, 9, 12, 15, 18, 21], 33, 39
TARGET = V((0, -6.3, 1.45))
rnd = np.random.RandomState(5)
BURST = []
for i in range(NC):
    a = 2 * math.pi * (i + .5) / NC
    BURST.append((V((math.cos(a), math.sin(a), .45 + 1.0 * (i % 3) / 2)), 1.5 + .7 * (i % 2)))


def attack(P, s, f, L):
    k = lambda d, w=3: snap(f, d, w)
    back = 60
    s['chest'][:] = k({0: [0] * 6, 6: [0, .05, -.10, -3, 0, 0], 24: [0, .05, -.10, -3, 0, 0], 28: [0, .16, -.16, -7, 0, 0], 31: [0, .16, -.16, -7, 0, 0],
                       34: [0, -.16, -.02, 5, 0, 0], 37: [0, -.08, -.04, 3, 0, 0], 54: [0, -.08, -.04, 3, 0, 0], back: [0, 0, -.04, 0, 0, 0], 66: [0] * 6})
    s['head'] = k({0: [0] * 3, 6: [6, 0, 0], 28: [10, 0, 0], 31: [10, 0, 0], 34: [-10, 0, 0], 54: [-10, 0, 0], back: [0] * 3})
    s['jaw'] = float(k({0: 0, 28: 0, 34: 24, 54: 24, back: 0}))
    s['crown'] = float(k({0: 0, 31: 0, 34: .16, 38: 0, 41: .08, 44: 0}))
    s['screen'] = 'bolt' if f < 4 or f >= back else 'n3' if f < 12 else 'n2' if f < 18 else 'n1' if f < 28 else 'star'
    # The tail leans back while it loads, then whips over; the blocks draw apart along the way.
    rear = np.array([(0, .02, .0), (0, .12, .05), (0, .25, .06), (0, .38, .04), (0, .48, -.02), (0, .56, -.10), (0, .62, -.16)])
    whip = np.array([(0, -.02, .06), (0, -.15, .16), (0, -.42, .26), (0, -.66, .30), (0, -.72, .16), (0, -.88, .0), (0, -1.05, -.20)])
    for i in range(7):
        d = i * .5  # each block a little later than the one below
        s['tail'][i] = k({0: [0] * 3, 21: [0] * 3, 27: rear[i], 30.5: rear[i], 33 + .3 * i: whip[i] * 1.12, 38: whip[i], 54: whip[i], back + d: [0] * 3})
        a = np.array((22 * i / 6, 0, 0))
        s['tailr'][i] = k({0: [0] * 3, 21: [0] * 3, 27: -a * .5, 30.5: -a * .5, 34: a, 54: a, back + d: [0] * 3})
    cages = [0] * 6
    for i, t in enumerate(LOAD):
        s['tails'][i] = 1 + .22 * max(0, 1 - abs(f - t - 1) / 3)
        # a loaded block keeps its cage until the shot takes it
        cages[i] = pop(f, t, FIRE + 1 + (5 - i) * .5, 2, 2, 1.25)
    s['gem'] = float(k({0: 1, 9: 1.08, 15: 1.2, 21: 1.32, 27: 1.5, 31: 1.6, 34: 1.0, 52: 1.0}))
    s['gemr'] = float(k({0: 0, 9: 45, 15: 90, 21: 135, 27: 180, 31: 270, 60: 270, 66: 360}))
    for q, sd in SIDES:
        s['claw'][q][:] = k({0: [0] * 6, 6: [.05, .10, .04, 0, 0, 0], 24: [.05, .10, .04, 0, 0, 0], 28: [-.06, .24, .16, 0, 0, 0], 31: [-.06, .24, .16, 0, 0, 0],
                             34: [.14, -.14, .06, 6, 10, 0], 54: [.14, -.14, .06, 6, 10, 0], back: [0] * 6})
        s['fing'][q][:] = k({0: [0] * 2, 6: [-10] * 2, 9: [6] * 2, 12: [-10] * 2, 15: [6] * 2, 18: [-10] * 2, 28: [-12] * 2, 31: [-12] * 2, 34: [22] * 2, 54: [22] * 2, back: [0] * 2})
    s['eyes'] = float(k({0: 1, 28: 1, 31: .45, 34: 1.15, 54: 1.15, back: 1}))
    apply(P, s)
    for i, z in enumerate(cages):
        if z > 0:
            P.D[f'fx_cage{i + 1}'] = Matrix.Translation(P.pt(f'tail{i + 1}', P.h(f'tail{i + 1}'))) @ P.d(f'tail{i + 1}').to_quaternion().to_matrix().to_4x4() @ Matrix.Translation(-HOME)
            P.scale[f'fx_cage{i + 1}'] = z
    # Beam: blocks leave the gem one after another and line up as far as the target.
    G = P.pt('gem', GEM_W)
    if FIRE - 1 <= f <= HIT + 20:
        d = TARGET - G
        R = basis(-d, V((1, 0, 0)))  # local -Y along the beam
        R = Matrix((-R.col[1], R.col[0], R.col[2])).transposed()
        if R.determinant() < 0:
            R.col[0] = -R.col[0]
        for i in range(NB):
            t = (i + .8) / NB
            on, off = FIRE + (HIT - FIRE) * i / NB, 50 + 6 * i / NB
            z = pop(f, on, off, 1.5, 3, 1.2)
            if z > 0:
                spin = math.radians(22.5 * ((f // 2 + i) % 4))
                P.world(f'fx_beam{i + 1}', G + d * t, R @ Matrix.Rotation(spin, 3, 'Y'))
                g = 1 + .16 * math.cos(math.pi * (i / 2 - (f - FIRE) / 2))
                P.scale[f'fx_beam{i + 1}'] = z * g
        P.world('fx_muzzle', G + d.normalized() * .2, R @ Matrix.Rotation(math.radians(45 * ((f // 2) % 2)), 3, 'Y'))
        P.scale['fx_muzzle'] = pop(f, FIRE - 1, 53, 2, 3, 1.4) * (1 if f < 38 else .7)
    P.world('fx_flash', TARGET, rot3(0, 0, 45 * ((f // 2) % 2)))
    P.scale['fx_flash'] = pop(f, HIT - 1.5, HIT + 14, 2, 5, 1.25) * (1 - .35 * float(smoothstep(f, HIT + 3, HIT + 10)))
    t = (f - HIT + 1) / 20
    if 0 < t < 1.2:
        e = 1 - (1 - min(t, 1)) ** 2.6
        for i, (d, r) in enumerate(BURST):
            p = TARGET + V((d.x, d.y, 0)) * r * e + V((0, 0, d.z * 1.7 * e - 2.0 * t * t))
            p.z = max(p.z, .15)
            P.world(f'fx_cube{i + 1}', p, rot3(45 * round(3 * e * (1 + i % 2)), 0, 90 * round(3 * e) / 2 + 30 * i))
            P.scale[f'fx_cube{i + 1}'] = min(1, t * 8) * (1 - float(smoothstep(t, .72, 1.1)))
        for i in range(NS):
            a = 2 * math.pi * i / NS + .39
            r = (1.0 + .45 * (i % 2)) * e
            P.world(f'fx_star{i + 1}', TARGET + V((math.cos(a) * r, math.sin(a) * r, .25 + (.95 + .4 * (i % 2)) * e - .5 * t * t)), rot3(0, 0, 225 + 90 * round(3 * (1 - e))))  # they come to rest upright
            P.scale[f'fx_star{i + 1}'] = min(1, t * 6) * (1 - float(smoothstep(t, .85, 1.2)))
        for n, r, t0 in (('fx_ground1', 1.75, 0), ('fx_ground2', 1.25, .15)):
            q = (t - t0) / .8
            if 0 < q < 1:
                P.world(n, V((TARGET.x, TARGET.y, .06)), rot3(0, 0, 45 if n[-1] == '2' else 0))
                k2 = .35 + (r - .35) * (1 - (1 - q) ** 2.2)
                P.scale[n] = k2 * (1 if q < .8 else (1 - q) / .2)


GEM_W = V(u3(*GEM))
FALL = [2 + 1.05 * i for i in range(len(WALL))]
ORDER = {i: n for n, i in enumerate(sorted(range(len(WALL)), key=lambda i: (WALL[i][3], (WALL[i][1] * (1 if WALL[i][3] % 2 else -1)))))}
CLEAR = 26


def defend(P, s, f, L):
    k = lambda d, w=3: snap(f, d, w)
    s['screen'] = 'bolt' if f < 4 or f >= 54 else 'shield'
    s['chest'][:] = k({0: [0] * 6, 6: [0, .22, -.16, -4, 0, 0], CLEAR: [0, .22, -.16, -4, 0, 0], CLEAR + 3: [0, .22, -.08, -4, 0, 0], CLEAR + 6: [0, .22, -.16, -4, 0, 0], 50: [0, .22, -.16, -4, 0, 0], 57: [0] * 6})
    s['head'] = k({0: [0] * 3, 6: [8, 0, 0], 50: [8, 0, 0], 57: [0] * 3})
    s['crown'] = float(k({0: 0, CLEAR: 0, CLEAR + 3: .14, CLEAR + 6: 0}))
    for q, sd in SIDES:
        g = [-.34, .16, .06, 0, 0, -10]
        lift = [0, 0, .12, 0, 0, 0]
        s['claw'][q][:] = np.add(k({0: [0] * 6, 6: g, 50: g, 57: [0] * 6}), np.multiply(lift, k({0: 0, CLEAR: 0, CLEAR + 3: 1, CLEAR + 6: 0})))
        s['fing'][q][:] = k({0: [0] * 2, 6: [-10] * 2, CLEAR: [-10] * 2, CLEAR + 3: [14] * 2, 50: [14] * 2, 57: [0] * 2})
    # The tail stands up like a conductor's stick and beats time for the falling blocks.
    up = np.array([(0, 0, 0), (0, -.12, .06), (0, -.22, .12), (0, -.18, .22), (0, .14, .36), (0, .24, .40), (0, .30, .32)])
    for i in range(7):
        tap = .10 * (1 - abs((f % 6) - 3) / 3) * (4 < f < 24) * i / 6
        s['tail'][i] = k({0: [0] * 3, 7: up[i], 50: up[i], 57 + .4 * i: [0] * 3}) + np.array((0, 0, -tap))
    s['gem'] = float(k({0: 1, 7: 1.25, 50: 1.25, 57: 1}))
    s['gemr'] = float(k({0: 0, 7: 90, CLEAR: 90, CLEAR + 4: 180, 50: 180, 57: 360}))
    s['eyes'] = float(k({0: 1, 6: .7, 50: .7, 57: 1}))
    apply(P, s)
    for i, (ch, x0, x1, r) in enumerate(WALL):
        n = f'fx_w{i + 1}'
        t0 = FALL[ORDER[i]]
        h = P.h(n)
        q = (f - t0) / 5
        if q <= 0:
            continue
        drop = 1.9 * (1 - min(q, 1) ** 1.6)
        hop = .07 * max(0, 1 - abs(f - CLEAR - 2 - abs(h.x)) / 3)
        gone = pop(f, t0, 49 + 1.1 * (4 - r) + .5 * abs(h.x), 2, 3, 1.0)
        P.world(n, h + V((0, 0, drop + hop)))
        P.scale[n] = gone
    P.world('fx_row', V((0, WY, 4.5 * W)))
    z = pop(f, CLEAR - 2, CLEAR + 7, 2, 3, 1.0)
    P.scale['fx_row'] = (z, z, z) if (f // 2) % 2 == 0 or f > CLEAR + 1 else HIDDEN


RISE, LOCK, CROWN = 12, [16, 19, 22, 25, 28, 31, 34], 42


def summon(P, s, f, L):
    """His entrance: he lies folded, the blocks of his tail in a ring on the ground. He stands up, the blocks climb to their places one
    after another, the claws open, the crown comes down, he roars."""
    k = lambda d, w=3: snap(f, d, w)
    s['chest'][:] = k({0: [0, .06, -.44, 0, 0, 0], RISE: [0, .06, -.44, 0, 0, 0], RISE + 4: [0, .04, -.22, -3, 0, 0], RISE + 9: [0, 0, .05, -5, 0, 0], RISE + 13: [0] * 6, CROWN: [0] * 6, CROWN + 2: [0, 0, -.12, 2, 0, 0],
                       CROWN + 6: [0, -.05, .04, -7, 0, 0], L - 5: [0, -.05, .04, -7, 0, 0], L: [0] * 6})
    s['head'] = k({0: [16, 0, 0], RISE: [16, 0, 0], RISE + 9: [4, 0, 0], CROWN: [4, 0, 0], CROWN + 2: [12, 0, 0], CROWN + 6: [-12, 0, 0], L - 5: [-12, 0, 0], L: [0] * 3})
    s['jaw'] = float(k({0: 0, CROWN + 2: 0, CROWN + 6: 28, L - 5: 28, L: 0}))
    s['eyes'] = float(k({0: .12, RISE - 2: .12, RISE + 2: 1, CROWN + 2: .5, CROWN + 6: 1.15, L: 1}))
    s['crown'] = float(np.interp(f, [0, CROWN - 8, CROWN, CROWN + 2, CROWN + 4], [2.1, 2.1, 0, .06, 0])) if f < CROWN + 4 else 0.0
    P.scale['crown'] = float(smoothstep(f, CROWN - 10, CROWN - 7)) if f < CROWN - 6 else 1
    for i, t in enumerate(LOCK):
        h = P.h(f'tail{i + 1}' if i < 6 else 'tip')
        a = math.radians(200 + 23 * i)                                   # the ring behind him, half a step up from the ground
        ground = V((2.05 * math.cos(a) * -1, .55 - 1.75 * math.sin(a), .34)) - h
        q = float(smoothstep(f, t - 6, t))
        arc_ = V((0, .35, .55)) * math.sin(math.pi * q)
        s['tail'][i] = np.array(ground * (1 - q) + arc_ * (1 if 0 < q < 1 else 0))
        s['tailr'][i] = np.array((0, 0, 90)) * (1 - q)
        s['tails'][i] = 1 + .20 * max(0, 1 - abs(f - t - 1) / 3)
    s['gem'] = float(k({0: .8, LOCK[6]: .8, LOCK[6] + 3: 1.35, LOCK[6] + 8: 1}))
    s['gemr'] = float(k({0: 0, LOCK[6]: 0, LOCK[6] + 4: 90, CROWN + 6: 180, L: 360}, 4))
    for q, sd in SIDES:
        s['claw'][q][:] = k({0: [-.42, .10, -.30, 26, 0, -14], RISE + 2: [-.42, .10, -.30, 26, 0, -14], RISE + 9: [-.30, .06, .06, 6, 0, -8], CROWN + 2: [-.30, .06, .0, 6, 0, -8], CROWN + 6: [.14, -.06, .24, -8, 12, 0], L - 5: [.14, -.06, .24, -8, 12, 0], L: [0] * 6})
        s['fing'][q][:] = k({0: [-12] * 2, CROWN + 2: [-12] * 2, CROWN + 6: [24] * 2, L - 5: [24] * 2, L: [0] * 2})
    s['screen'] = '' if f < 6 else 'n3' if f < 18 else 'n2' if f < 30 else 'n1' if f < CROWN else 'star' if f < L - 4 else 'bolt'
    for i in range(4):                                                   # the legs find their places from front to back
        for q in (0, 1):
            t = 3 + 2 * i + q
            s['step'][i][q] = .16 * max(0, 1 - abs(f - RISE - t) / 2.5)
    first = ready()                                                      # the last frames run into the first picture of idle
    idle(P, first, 0, 80)
    w = float(smoothstep(f, L - 5, L))
    s['chest'] = list(np.add(s['chest'], np.multiply(first['chest'], w)))
    s['abdz'] = list(np.multiply(first['abdz'], w))
    s['headz'], s['crown'] = first['headz'] * w, s['crown'] + first['crown'] * w
    for n in ('tail', 'step'):
        s[n] = s[n] + first[n] * w
    for q, _ in SIDES:
        s['claw'][q] = s['claw'][q] + first['claw'][q] * w
    apply(P, s)
    for i, t in enumerate(LOCK[:6]):
        z = pop(f, t - 1, t + 7, 2, 4, 1.25)
        if z > 0:
            n = f'tail{i + 1}'
            P.D[f'fx_cage{i + 1}'] = Matrix.Translation(P.pt(n, P.h(n))) @ Matrix.Translation(-HOME)
            P.scale[f'fx_cage{i + 1}'] = z
    for n, r, t0, turn in (('fx_ground1', 2.3, CROWN, 0), ('fx_ground2', 1.9, CROWN + 3, 45), ('fx_ground2', 1.7, RISE, 45)):
        q = (f - t0) / 12
        if 0 < q < 1:
            P.world(n, V((0, 0, .06)), rot3(0, 0, turn))
            P.scale[n] = (.6 + (r - .6) * (1 - (1 - q) ** 2.2)) * (1 if q < .75 else (1 - q) / .25)
    t = (f - CROWN) / 14
    if 0 < t < 1:                                                        # sparks of the crown
        top = P.pt('crown', P.h('crown'))
        for i in range(8):
            a = 2 * math.pi * i / 8
            e = 1 - (1 - t) ** 2.4
            P.world(f'fx_cube{i + 1}', top + V((math.cos(a) * 1.0 * e, math.sin(a) * 1.0 * e, .15 + .7 * e - .9 * t * t)), rot3(90 * e, 0, 45 * i))
            P.scale[f'fx_cube{i + 1}'] = .6 * min(1, t * 6) * (1 - float(smoothstep(t, .6, 1)))


def poser(P, clip, f, L):
    s = ready()
    dict(idle=idle, attack=attack, defend=defend, summon=summon)[clip](P, s, f, L)
    if clip == 'idle':
        apply(P, s)


m.poser = poser
m.clip('idle', 80, {}, loop=True)
m.clip('attack', 70, {}, hit=HIT)
m.clip('defend', 62, {}, guard=(22, 49))
m.clip('summon', 62, {})

if __name__ == '__main__':
    n = {}
    for g in m.parts:
        q = g.w[1][0].split('.')[0].rstrip('0123456789')
        n[q] = n.get(q, 0) + sum(len(x) - 2 for x in g.f)
    print('tris by bone', sorted(n.items(), key=lambda kv: -kv[1]))
    m.finish(ao=0, card=dict(clip='attack', frame=44, yaw=-30, pitch=16, zoom=1.2, shift=(.045, -.02)))
