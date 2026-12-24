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
from mathutils.geometry import delaunay_2d_cdt
import forge
from forge import *

forge.HIDDEN = 1e-7  # small enough that the viewer's ink line, which has a fixed width, collapses with the part
JADE, GLOW = '#5dff9b', 'glow:#5dff9b'
# dark, middle, light, worn edge
PAL = {
    'sand': ('#8f5526', '#d99c4c', '#f7cd84', '#fff0c8'),
    'umber': ('#4a1f14', '#8f4c28', '#bd7840', '#e8b070'),
    'basalt': ('#1a1220', '#38283a', '#594658', '#a5836e'),
    'bronze': ('#6b3608', '#c77d12', '#ffc13d', '#fff0a0'),
    'bone': ('#b98a52', '#ecd29a', '#fff0cc', '#ffffff'),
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

    def _make_object(s, name, parts):
        """The exporter keeps vertex colours only if every material of a mesh reads the same ones, alpha included."""
        ob = super()._make_object(name, parts)
        if name.endswith('_fx'):
            for i, mt in enumerate(ob.data.materials):
                if mt.name.split(':')[0] != 'fx':
                    q = mt.copy()
                    q.name = mt.name.split('|')[0] + ('_fx' if ':' in mt.name else ':fx')
                    nt = q.node_tree
                    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
                    nt.links.new(next(n for n in nt.nodes if n.type == 'VERTEX_COLOR').outputs['Alpha'], b.inputs['Alpha'])
                    ob.data.materials[i] = q
        return ob

    def pose(s, clip, frame):
        """The card has a pose of its own. It is made here, after the export, so it is not one of the clips."""
        if clip == 'card' and 'card' not in s.clips:
            keep, s.clips = s.clips, {}
            s.clip('card', 20, s.card_keys)
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)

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
        poses, over = {n: {} for n in names}, {}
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
                over[f] = dist - a - b
            else:
                x, y, z, pitch, yaw = key
                Re = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'X')
                toe = V(E0.x, E0.y - .3, 0)  # pitch rocks on the front of the hoof
                E = V(x, y - .3, z) + Re @ (E0 - toe)
                pole = D.to_3x3() @ V(.35 * side, -1, 0)
                K, E2, dist = _bend(P, E, a, b, pole)
                over[f] = dist - a - b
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
        short = {f: round(x, 2) for f, x in over.items() if x > .01}
        if short:
            print(f'reach: {act.name} {end} is short (metres by frame): {short}')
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

            def step(x, old, Da, Db, fa, fb, drag=.985):
                for k in range(N):
                    w = (k + 1) / N
                    q = [(Da @ p).lerp(Db @ p, w) for p in r]
                    new = [q[0]]
                    for i in range(1, len(x)):
                        vel = (x[i] - old[i]) * drag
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
            for _ in range(160):
                x, old = step(x, old, D[b0, 0], D[b0, 0], 0, 0, .93)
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
             accent=JADE, deck='Myth', range='melee', lore='The maze was built to hold it. Centuries later the walls still move out of its way, '
             'and every path they open leads under its maul.')
# ---------------------------------------------------------------- stone

class Set(list):
    """A slab with its rune lines, cracks and staples: placed and bent together."""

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
    def copy(s): return Set([g.copy() for g in s])

    def add(s, bone, mirror=False, fx=False):
        for g in s:
            m.add(g, bone, mirror=mirror, fx=fx)
        return s


def weather(g, pal, seed=0, edge=None, axis='z', deep=None):
    """Dark foot, light top, strata, blotches, worn bright edges, dark cracks."""
    dark, mid, light, worn = PAL[pal]
    k = 'xyz'.index(axis)
    z = g.v[:, k]
    t = (z - z.min()) / max(np.ptp(z), 1e-6)
    g.col[:, :3] = np.where((t < .5)[:, None], mix(dark, mid, smoothstep(t, -.1, .5)), mix(mid, light, smoothstep(t, .5, 1)))
    if pal != 'bronze':
        g.tint(dark, .28 * smoothstep(np.sin(z * 38 + 2.5 * np.sin(g.v[:, 0] * 5 + seed)), .2, .8))
    g.mottle(dark, 5, .45, seed).mottle(light, 7, .5, seed + 9)
    if edge is not None:
        g.tint(worn, edge * .75)
    if deep is not None:
        g.tint('#1a0d10', deep)
    g.surface(*{'basalt': ('cracked', 1, .8), 'bronze': ('engraved', 1.3, .7), 'bone': ('growth',)}.get(pal, ('rock',)))
    return g.use('metal' if pal == 'bronze' else 'stone')


def inside(p, poly):
    """Even-odd test of points against a closed outline."""
    x, z = p[:, 0][:, None], p[:, 1][:, None]
    a, b = poly, np.roll(poly, -1, 0)
    hit = ((a[:, 1] > z) != (b[:, 1] > z)) & (x < (b[:, 0] - a[:, 0]) * (z - a[:, 1]) / (b[:, 1] - a[:, 1] + 1e-12) + a[:, 0])
    return hit.sum(1) % 2 == 1


def edge_dist(p, poly):
    a, d = poly, np.roll(poly, -1, 0) - poly
    t = np.clip(((p[:, None] - a) * d).sum(2) / ((d * d).sum(1) + 1e-12), 0, 1)
    return np.linalg.norm(p[:, None] - (a + d * t[..., None]), axis=2).min(1)


def chipped(pts, rs, step=.09, jag=.012, corner=.6):
    """Outline with knocked-off corners, extra points, small wobble and a few notches."""
    p = np.asarray(pts, float)
    if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) < 0:
        p = p[::-1]
    q = []
    for i in range(len(p)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        if rs.rand() < corner:
            q += [b + (a - b) / la * min(la * .3, rs.uniform(.02, .07)), b + (c - b) / lc * min(lc * .3, rs.uniform(.02, .07))]
        else:
            q.append(b)
    p, out = np.array(q), []
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        L = np.linalg.norm(b - a)
        n = max(1, int(round(L / step)))
        nrm = np.array([-(b - a)[1], (b - a)[0]]) / max(L, 1e-9)  # points inwards
        for j in range(n):
            w = jag * rs.uniform(-.3, 1) + (jag * 2.2 if rs.rand() < .15 else 0) if j else 0
            out.append(a + (b - a) * ((j + (rs.uniform(-.25, .25) if j else 0)) / n) + nrm * w)
    return np.array(out)


def crack_line(o, c, rs, reach=.7):
    """A jagged line from the rim towards the middle and past it: [(x, z)...]"""
    a = o[rs.randint(len(o))]
    d = c - a
    L = np.linalg.norm(d)
    d, n = d / L, np.array([-d[1], d[0]]) / L
    lean, k = rs.uniform(-.5, .5), max(4, int(L * 1.3 * reach / .055))
    t = np.linspace(-.02, 1.3 * reach, k)
    return np.array([a + d * L * q + n * (lean * L * q + (rs.uniform(-.028, .028) if i else 0)) for i, q in enumerate(t)])


def slab(pts, t=.1, bulge=.035, pal='sand', seed=0, step=.09, jag=.012, rough=.012, bev=.02, dens=.1, cracks=1, lit=0, panel=0,
         strata=2, back=False, staples=0, corner=.6, reach=.7):
    """Hewn slab, outline [(x, z)...], front towards -Y. The face is chiselled in flat facets, split by real grooves
    (`cracks`, the first `lit` of them glowing, `staples` of them held by bronze), `panel` sinks the middle inside a
    raised border, `strata` steps the sides."""
    rs = np.random.RandomState(seed)
    o = chipped(pts, rs, step, jag, corner)
    k, c = len(o), o.mean(0)
    e = np.roll(o, -1, 0) - np.roll(o, 1, 0)
    n = np.stack([-e[:, 1], e[:, 0]], 1) / np.linalg.norm(e, axis=1)[:, None]
    oi = o + n * (bev * rs.uniform(.6, 1.7, k))[:, None]
    far = edge_dist(c[None], o)[0]
    height = lambda p: -t / 2 - bulge * (1 - (1 - np.clip(edge_dist(p, o) / far, 0, 1)) ** 2)
    P, dy, E = [oi], [np.zeros(k)], [(i, (i + 1) % k) for i in range(k)]
    cnt = k
    inner = None
    if panel:
        base = np.asarray(pts, float)
        for f, d in ((1 - .16, 0.0), (1 - .22, panel)):
            q = base.mean(0) + (base - base.mean(0)) * f
            P.append(q)
            dy.append(np.full(len(q), d))
            E += [(cnt + i, cnt + (i + 1) % len(q)) for i in range(len(q))]
            cnt += len(q)
            inner = q
    paths = []
    for i in range(cracks):
        ln = crack_line(oi, c, rs, reach * rs.uniform(.75, 1.15))
        ln = ln[inside(ln, oi) | (np.arange(len(ln)) == 0)]
        if len(ln) < 3:
            continue
        w = np.linspace(.019, .006, len(ln)) * (1.25 if i < lit else 1)
        d = np.gradient(ln, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        s = np.stack([-d[:, 1], d[:, 0]], 1)
        lines = (ln, np.vstack([ln + s * w[:, None], ln[-1:] + d[-1:] * .015, (ln - s * w[:, None])[::-1]]))
        for q, dep in zip(lines, (np.linspace(.035, .012, len(ln)), None)):
            keep = inside(q, oi)
            q, dep = q[keep], np.zeros(keep.sum()) if dep is None else dep[keep]
            P.append(q)
            dy.append(dep)
            E += [(cnt + j, cnt + j + 1) for j in range(len(q) - 1)]
            cnt += len(q)
        paths.append((ln, w))
    lo, hi, have = o.min(0), o.max(0), np.vstack(P)
    pts2 = []
    for _ in range(int(np.prod(hi - lo) / dens ** 2 * 6)):
        q = lo + rs.rand(2) * (hi - lo)
        if np.linalg.norm(have - q, axis=1).min() > dens * .55 and inside(q[None], oi)[0]:
            have = np.vstack([have, q])
            pts2.append(q)
    if pts2:
        P.append(np.array(pts2))
        dy.append(rs.uniform(-1, 1, len(pts2)) * rough)
    P, dy = np.vstack(P), np.concatenate(dy)
    vo, _, fo, ids, _, _ = delaunay_2d_cdt([Vector(q) for q in P], E, [], 1, 1e-5, True)
    v2 = np.array([tuple(q) for q in vo])
    d2 = np.array([max((dy[j] for j in i), key=abs) if i else 0 for i in ids])
    if inner is not None:
        d2 += np.where(inside(v2, inner * .999 + inner.mean(0) * .001), panel, 0) * np.array([not any(k <= j < k + 2 * len(inner) for j in i) for i in ids])
    y = height(v2) + d2
    where = {}
    for q, i in enumerate(ids):
        for j in i:
            where[j] = q
    v = [np.stack([v2[:, 0], y, v2[:, 1]], 1)]
    f = [tuple(q) for q in fo]
    # Sides: worn lip, then stepped strata.
    rim = [where[i] for i in range(k)]
    ys = np.linspace(-t / 2 + bev, t / 2, strata + 2)[:strata + 1]
    nv, prev = len(v2), rim
    e_col, dp = np.zeros(nv), np.clip(d2 / .03, 0, 1)
    e_col[rim] = .8
    lay = []
    for j, yy in enumerate(ys):
        off = 0 if j == 0 else rs.uniform(-.004, .02) * (1 if j % 2 else .2)
        q = o + n * (off + rs.uniform(-.003, .003, k))[:, None]
        v.append(np.stack([q[:, 0], np.full(k, yy) + rs.uniform(-.004, .004, k), q[:, 1]], 1))
        cur = list(range(nv, nv + k))
        f += [(prev[i], cur[i], cur[(i + 1) % k], prev[(i + 1) % k]) for i in range(k)]
        e_col = np.concatenate([e_col, np.full(k, .55 if j == 0 else .0)])
        dp = np.concatenate([dp, np.full(k, .35 if j % 2 else 0)])
        nv, prev = nv + k, cur
    if back:
        q = o + n * bev
        v.append(np.vstack([np.stack([q[:, 0], np.full(k, t / 2 + .004), q[:, 1]], 1), [[c[0], t / 2 + .004, c[1]]]]))
        cur = list(range(nv, nv + k))
        f += [(prev[i], cur[i], cur[(i + 1) % k], prev[(i + 1) % k]) for i in range(k)]
        f += [(cur[i], nv + k, cur[(i + 1) % k]) for i in range(k)]
        e_col, dp = np.concatenate([e_col, np.full(k + 1, .2)]), np.concatenate([dp, np.zeros(k + 1)])
    g = Geo(np.vstack(v), f, sharp=14)
    no = np.array([np.cross(g.v[q[1]] - g.v[q[0]], g.v[q[2]] - g.v[q[0]])[1] for q in g.f[:len(fo)]])
    if no.mean() > 0:
        g.f[:len(fo)] = [q[::-1] for q in g.f[:len(fo)]]
    q = g.f[len(fo)]
    mid, nn = g.v[list(q)].mean(0), np.cross(g.v[q[1]] - g.v[q[0]], g.v[q[2]] - g.v[q[0]])
    if nn[0] * (mid[0] - c[0]) + nn[2] * (mid[2] - c[1]) < 0:
        g.f[len(fo):] = [q[::-1] for q in g.f[len(fo):]]
    weather(g, pal, seed, e_col, deep=dp * .85)
    out = Set([g])
    for i, (ln, w) in enumerate(paths):
        if i < lit:
            carve(out, [ln[1:]], w[1] * 1.15, col='#58f79a', fine=.05, groove=False, taper=.35, lift=.002)
        if i < staples:
            j = len(ln) // 2
            d = ln[min(j + 1, len(ln) - 1)] - ln[j - 1]
            staple(out, ln[j], (-d[1], d[0]), .12 if t > .08 else .08)
    return out


def strips(lines, width, place, fine=.09, taper=1.0):
    """Flat ribbons along polylines; place(x, z) puts a point on the surface."""
    v, f = [], []
    for ln in lines:
        p = np.asarray(ln, float)
        n = max(len(p) - 1, 1)
        for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
            d = b - a
            L = np.linalg.norm(d)
            d = d / L
            s, k = np.array([-d[1], d[0]]) / 2, max(1, int(math.ceil(L / fine)))
            ends = width / 2 if taper == 1 else width * .15
            for j, h in enumerate(np.linspace(-ends, L + ends, k + 1)):
                w = width * (1 + (taper - 1) * (i + max(0, min(1, h / L))) / n)
                for sg in (1, -1):
                    v.append(place(*(a + d * h + s * sg * w)))
                if j:
                    q = len(v)
                    f.append((q - 4, q - 3, q - 1, q - 2))
    return Geo(v, f, sharp=180)


def carve(target, lines, w=.026, at=(0, 0), k=1.0, col=JADE, fine=.08, groove=True, taper=1.0, lift=.007, plane=None, mat=GLOW):
    """Rune lines [[(x, z)...]...] (grid units times k) laid on the front of a slab, or seen along plane=(origin, right, up)."""
    st = target if isinstance(target, Set) else Set([target])
    g = st[0]
    bvh = BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)
    O, R, U = [V(*q).normalized() if i else V(*q) for i, q in enumerate(plane or ((0, 0, 0), (1, 0, 0), (0, 0, 1)))]
    D = U.cross(R).normalized()  # into the surface
    lines = [np.asarray(ln, float) * k + np.asarray(at, float) for ln in lines]

    def on(up):
        def place(x, z):
            p = O + R * x + U * z
            hit = bvh.ray_cast(p - D * 3, D)[0]
            return tuple((hit if hit else p) - D * up)
        return place

    def out(q):
        if len(q.f) and (q.normals() @ np.array(D)).mean() > 0:
            q.f = [x[::-1] for x in q.f]
        return q
    if groove:
        st.append(out(strips(lines, w * 2.0, on(lift), fine, taper)).paint('#1a0d14').use('stone'))
        lift += .006
    st.append(out(strips(lines, w, on(lift), fine, taper)).paint(col).use(mat))
    return st


def staple(st, at, along, L=.12):
    """Bronze clamp across a crack, on the front of a slab."""
    g = st[0]
    bvh = BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)
    d = np.asarray(along, float) / np.linalg.norm(along)
    ends = []
    for q in (-1, 1):
        x, z = np.asarray(at) + d * L / 2 * q
        hit = bvh.ray_cast(V(x, -3, z), V(0, 1, 0))[0]
        ends.append(np.array((x, hit.y if hit else -.05, z)))
    a, b = ends[0] + (0, -.008, 0), ends[1] + (0, -.008, 0)
    st.append(beam(a - (b - a) * .12, b + (b - a) * .12, .032, .026, 1, 0, pal='bronze'))
    for p in ends:
        st.append(stud(.018).aim(p + (0, -.018, 0), (0, -1, 0)))


def hew(g, n=8, depth=.2, seed=0, corners=False):
    """Knock flat faces off a part with n random planes; the fresh faces are paler."""
    rs, c = np.random.RandomState(seed), g.v.mean(0)
    p, size = g.v - c, np.ptp(g.v, axis=0) / 2
    cut = np.zeros(len(p))
    for _ in range(n):
        d = (rs.choice([-1, 1], 3) * rs.uniform(.5, 1, 3) if corners else rs.normal(size=3)) / (size if corners else 1)
        d /= np.linalg.norm(d)
        h = p @ d
        over = h - (h.max() - depth * size.min() * rs.uniform(.4, 1.3))
        p -= np.outer(np.maximum(over, 0), d)
        cut = np.maximum(cut, over > 1e-4)
    g.v = p + c
    g.cut = cut
    return g


def beam(a, b, w, h, taper=1.0, bevel=.02, face=(0, -1, 0), pal='sand', seed=0):
    """Plain squared bar from a to b, w across, h deep along `face`."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    g = block((w, h, np.linalg.norm(b - a)), taper, bevel, 1, sharp=25)
    return weather(g, pal, seed).aim((a + b) / 2, b - a, face)


def stone(a, b, w, h, taper=1.0, face=(0, -1, 0), pal='sand', seed=0, chips=9, depth=.28, sub=2):
    """Squared stone from a to b with its corners and edges knocked off."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    g = hew(block((w, h, np.linalg.norm(b - a)), taper, 0, 1, sharp=16).subdiv(sub, True), chips, depth, seed, True)
    return weather(g, pal, seed, g.cut * .55).aim((a + b) / 2, b - a, face)


def rock(r, seed=0, pal='basalt', seg=11, rings=7, n=14, depth=.3):
    """Hewn boulder."""
    g = hew(ball(r, seg, rings, sharp=13), n, depth, seed)
    return weather(g, pal, seed, g.cut * .35 * np.random.RandomState(seed).rand(len(g.v)))


def band(path, r, sides=12, sharp=30, seed=0):
    """Bronze sleeve round part of a curve."""
    return weather(tube(path, r, sides=sides, res=1, cap='flat', sharp=sharp), 'bronze', seed)


def stud(r, seg=6):
    """Domed rivet head growing along +Z."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    q = lambda k, z: np.stack([r * k * np.cos(a), r * k * np.sin(a), np.full(seg, z * r)], 1)
    return weather(forge._stitch([q(1, -.4), q(.8, .55), np.array([[0, 0, .95 * r]])], False, 30), 'bronze', 1).surface('smooth')


def rivets(R, n, z=0, r=.018, a0=0, squash=(1, 1)):
    """Ring of bronze studs about Z."""
    out = None
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        q = stud(r).aim((R * math.cos(a) * squash[0], R * math.sin(a) * squash[1], z), (math.cos(a), math.sin(a), 0))
        out = q if out is None else out + q
    return out


def fret(R, n, h, w=.012, col='#46200a', mat='stone', squash=(1, 1), z=0):
    """Meander engraved round a band of radius R about Z, n repeats, h tall."""
    ku, kz = 2 * math.pi * R / (4 * n), h / 3
    lines = [[(x * ku, (y - 1.5) * kz) for x, y in ln] for ln in KEYSTEP(n)]
    lines = [lines[0][:-1]]
    on = lambda x, y: (R * math.cos(x / R) * squash[0], R * math.sin(x / R) * squash[1], y + z)
    g = strips(lines, w, on, fine=max(.03, R * .35))
    if (g.normals()[:, :2] * g.v[:, :2]).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col).use(mat)


# ---------------------------------------------------------------- growth: things that sit on the stone

_bvh = {}


def ground(bones):
    """Ray-cast tree of the parts already fixed to these bones."""
    bones = (bones,) if isinstance(bones, str) else tuple(bones)
    k = (bones, len(m.parts))
    if k not in _bvh:
        v, f = [], []
        for g in m.parts:
            if (g.w[0] == 'rigid' and g.w[1][0] in bones or g.w[0] == 'skin') and not getattr(g, 'soft', False):
                n = len(v)
                v += [tuple(p) for p in g.v]
                f += [tuple(i + n for i in q) for q in g.f]
        _bvh[k] = BVHTree.FromPolygons(v, f)
    return _bvh[k]


def seat(bones, at, up):
    """Nearest stone under a point, looking against `up` -> (point, normal)."""
    up = V(*up).normalized()
    p, n, _, d = ground(bones).ray_cast(V(*at) + up * .35, -up)
    if p is None or d > .8:
        return V(*at), up
    return p, n if n.dot(up) > 0 else -n


def grow(g, bone, mirror=False):
    g.soft = True
    q = m.add(g, bone, mirror=mirror)
    for x in m.parts[-2 if mirror else -1:]:
        x.soft = True
    return q


def blade(L, w, seg=3, curve=0.0, tip=.3):
    """Thin strand or small leaf along +Z: a folded strip, seen from both sides."""
    t = np.linspace(0, 1, seg + 1)
    k = w / 2 * np.where(t < tip, .55 + .45 * t / tip, 1 - (np.maximum(t - tip, 0) / (1 - tip)) ** 1.6)
    k[-1] = w * .02
    v, f = [], []
    for q, x in zip(t, k):
        y = -curve * L * q * q
        v += [(-x, y, q * L), (0, y - w * .22, q * L), (x, y, q * L)]
    for i in range(seg):
        for j in (0, 1):
            a = i * 3 + j
            f.append((a, a + 1, a + 4, a + 3))
    return Geo(v, f, sharp=50)


def moss(at, up, r=.12, n=6, seed=0, bone='chest', mirror=False, on=None, lie=.35):
    """Ragged cushion of moss moulded to the stone, with strands hanging over its lower edge."""
    rs, up = np.random.RandomState(seed), V(*up).normalized()
    tree = ground(on or bone)
    side = up.cross(V(0, 0, -1))
    side = side.normalized() if side.length > .15 else V(1, 0, 0)
    low = side.cross(up).normalized()
    low = low if low.z < 0 else -low
    K = 16
    a = np.linspace(0, 2 * np.pi, K, endpoint=False)
    q = r * np.where(np.arange(K) % 2, .86, 1.1) * rs.uniform(.75, 1.2, K)
    v = []
    for k, h in ((1.0, -.1), (.82, .13), (.5, .2), (0, .24)):
        for i in range(K if k else 1):
            p = V(*at) + (side * math.cos(a[i]) + low * math.sin(a[i])) * q[i] * k * (1 + .12 * rs.uniform(-1, 1))
            hit = tree.ray_cast(p + up * r * 1.6, -up, r * 3.6)[0]
            v.append((hit if hit else p - up * r * .4) + up * (h * lie / .35 + (rs.uniform(-.09, .09) if k < 1 else 0)) * r)
    f = [(j * K + i, j * K + (i + 1) % K, (j + 1) * K + (i + 1) % K, (j + 1) * K + i) for j in range(2) for i in range(K)]
    f += [(2 * K + i, 2 * K + (i + 1) % K, 3 * K) for i in range(K)]
    g = Geo(v, f, sharp=180)
    if (g.normals() @ np.array(up)).mean() < 0:
        g.f = [x[::-1] for x in g.f]
    g.grad('#4d7a1f', '#b9d957', tuple(up)).mottle('#2b4a14', 1.1 / r, .8, seed)
    g.tint('#e4f08a', smoothstep(rs.rand(len(g.v)), .8, 1) * .6)
    for i in range(n):
        j = rs.randint(K)
        j = min(range(K), key=lambda z: abs(a[z] - math.pi / 2 - (i / max(n - 1, 1) - .5) * 2.6))
        b = blade(r * rs.uniform(.6, 1.6), r * .24).grad('#a8cc4a', '#3a5c1e')
        g = g + b.aim(V(*v[j]) + up * r * .08, V(0, 0, -1) + low * .25 + up * .12 + side * rs.uniform(-.2, .2), up)
    grow(g.use('cloth', 180), bone, mirror)


def vine(pts, bone, r=.013, leaves=8, seed=0, mirror=False, on=None, axis=None, col=('#4a3018', '#7d6a2c')):
    """Root or vine laid on the stone. pts are pulled in towards `axis` (two points) or straight along -up."""
    rs, tree = np.random.RandomState(seed), ground(on or bone)
    p, a = spline(pts, 3), [V(*q) for q in axis]
    path = []
    for q in p:
        q = V(*q)
        t = (q - a[0]).dot(a[1] - a[0]) / (a[1] - a[0]).length_squared
        c = a[0] + (a[1] - a[0]) * t
        d = (q - c).normalized()
        hit = tree.ray_cast(c + d * 1.0, -d, 1.0)[0]
        path.append((hit if hit else q) + d * r * .7)
    path = np.array(path)
    path[1:-1] = (path[:-2] + 2 * path[1:-1] + path[2:]) / 4
    rad = r * np.linspace(1.25, .45, len(path)) * rs.uniform(.85, 1.2, len(path))
    g = tube(path, rad, sides=5, res=1, sharp=50).grad(*col).mottle('#5c7d2a', 9, .8, seed)
    grow(g.use('cloth'), bone, mirror)
    out = None
    for i in range(leaves):
        j = int((i + .5) / leaves * (len(path) - 2)) + 1
        c = a[0] + (a[1] - a[0]) * ((V(*path[j]) - a[0]).dot(a[1] - a[0]) / (a[1] - a[0]).length_squared)
        d = (V(*path[j]) - c).normalized()
        t = V(*(path[j + 1] - path[j - 1])).normalized()
        b = blade(r * rs.uniform(5, 7.5), r * 3.8, 3, .2, .4)
        b.grad('#2f5a1c', '#9fce4a').aim(path[j], t * .5 + d.cross(t) * (1 if i % 2 else -1) + d * .45, d)
        out = b if out is None else out + b
    if out:
        grow(out.use('cloth', 60), bone, mirror)


def mushrooms(at, up, size, n, seed=0, bone='chest', mirror=False, on=None):
    rs = np.random.RandomState(seed)
    for i in range(n):
        p, nn = seat(on or bone, V(*at) + V(*rs.uniform(-1, 1, 3)) * size * 1.5 * (i > 0), up)
        h = size * (1 if i == 0 else rs.uniform(.5, .8))
        d = (nn + V(0, 0, 1.2) + V(*rs.uniform(-.3, .3, 3))).normalized()
        st = tube([(0, 0, -.1 * h), (h * .1, 0, h * .4), (0, 0, h * .8)], [h * .13, h * .1, h * .09], sides=5, res=1, cap='none').paint('#ead9b0')
        cp = lathe([(0, h * 1.12), (h * .3, h * 1.02), (h * .48, h * .8), (h * .46, h * .7)], 8, sharp=50)
        gl = lathe([(h * .45, h * .705), (0, h * .74)], 8, sharp=180).paint('#9dffc6').use(GLOW)
        grow((st + cp.grad('#b5471f', '#ffb45c', 'z', h * .72, h * 1.1)).use('cloth', 50).aim(p, d), bone, mirror)
        grow(gl.aim(p, d), bone, mirror)


def facets(g, dark):
    """Give every face its own tone, so a glowing crystal still shows its cut from any side."""
    keep = [1, .62, .84, .48, .92, .7]
    v, f, c = [], [], []
    for i, q in enumerate(g.f):
        f.append(tuple(range(len(v), len(v) + len(q))))
        v += [g.v[j] for j in q]
        c += [mix(dark, g.col[j, :3], keep[i % 6]) for j in q]
    out = Geo(np.array(v), f, mat=GLOW)
    out.col[:, :3] = np.array(c)
    return out


def shards(at, up, size, n, seed=0, bone='chest', mirror=False, glow=1, on=None):
    """Cluster of jade crystals, the first `glow` of them lit."""
    rs = np.random.RandomState(seed)
    p, _ = seat(on or bone, at, up)
    up = V(*up).normalized()
    sd = up.orthogonal().normalized()
    for i in range(n):
        d = Quaternion(up, 2.4 * i + seed) @ sd
        h = size * (1 if i == 0 else rs.uniform(.3, .75))
        c = crystal(h * .2, h, 6, tip=.4, seed=seed + i)
        lit = i < glow
        c.grad('#0b6b45' if not lit else '#0fa05c', '#58e39a' if not lit else '#8dffbf').use('gem' if not lit else GLOW)
        if lit:
            c = facets(c, rgb('#0a7a4a'))
        c.aim(p + d * size * (.12 + .03 * i) * (i > 0) - up * h * .12, up + d * rs.uniform(.35, .7) * (i > 0))
        grow(c, bone, mirror)


def rubble(at, up, spread, n, size=.05, seed=0, bone='chest', mirror=False, on=None, pals=('sand', 'umber', 'basalt')):
    """Loose stones wedged where slabs meet."""
    rs = np.random.RandomState(seed)
    for i in range(n):
        q = V(*at) + V(*(rs.uniform(-1, 1, 3) * np.broadcast_to(spread, 3)))
        p, nn = seat(on or bone, q, up)
        s = size * rs.uniform(.5, 1.2)
        g = rock((s, s * .8, s * .7), seed * 31 + i, pals[i % len(pals)], 6, 4, 6, .35)
        grow(g.rot(*rs.uniform(0, 90, 3)).move(*p), bone, mirror)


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
HO, HK, PITCH = np.array((0, -.46, 2.56)), 1.25, 24
HS = (HK * 1.12, HK * .92, HK * 1.02)
_cp, _sp = math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH))
H = lambda p: HO + np.array((p[0] * HS[0], p[1] * HS[1] * _cp - p[2] * HS[2] * _sp, p[1] * HS[1] * _sp + p[2] * HS[2] * _cp))  # head space -> rest pose
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .05, 1.1), (0, .05, 1.32), 'root')
m.bone('spine', (0, .05, 1.32), (0, .04, 1.62), 'hips')
m.bone('chest', (0, .04, 1.62), (0, .04, 2.3), 'spine')
m.bone('neck', (0, -.1, 2.34), HO, 'chest')
m.bone('head', HO, H((0, -.75, 0)), 'neck')
m.bone('jaw', H((0, -.12, -.12)), H((0, -.7, -.17)), 'head')
m.bone('nosering', H((0, -.79, -.05)), H((0, -.79, -.05)) - (0, 0, .24), 'head')
m.bone('ear.L', H((.2, .0, .1)), H((.44, .06, .04)), 'head')
m.bone('shoulder.L', (.35, .02, 2.2), (.8, .02, 2.25), 'chest')
m.bone('arm1.L', SHO, ELB, 'shoulder.L')
m.bone('arm2.L', ELB, WRI, 'arm1.L')
m.bone('hand.L', WRI, (2.62, 0, 2.05), 'arm2.L')
chain = m.chain('chain', [(2.3, 0, 1.7 - .13 * i) for i in range(6)], 'arm2.L', '.L')
m.bone('leg1.L', HIP, KNEE, 'hips')
m.bone('leg2.L', KNEE, HOCK, 'leg1.L')
m.bone('foot.L', HOCK, (.58, .02, .1), 'leg2.L')
m.bone('tasA.L', (.33, -.4, 1.1), (.37, -.46, .66), 'hips')
m.bone('tasB.L', (.52, .0, 1.1), (.6, .0, .7), 'hips')
m.bone('tasC.L', (.26, .4, 1.1), (.3, .46, .68), 'hips')
m.bone('strandA.L', (1.36, -.24, 2.28), (1.36, -.24, 1.9), 'shoulder.L')
m.bone('strandB.L', (1.36, .3, 2.28), (1.36, .3, 1.86), 'shoulder.L')
m.bone('strandC.L', (1.8, .3, 1.86), (1.8, .3, 1.52), 'arm2.L')
m.mirror_bones()
m.bone('tasF', (0, -.5, 1.0), (0, -.53, .46), 'hips')
tail = m.chain('tail', [(0, .4, 1.14), (0, .6, 1.06), (0, .73, .9), (0, .79, .7), (0, .8, .5), (0, .8, .28)], 'hips')
MX, MY, MZ = -GRIP[0], GRIP[1], GRIP[2]
m.bone('fx_rune', (0, .1, 1.79), (0, .1, 2.0), 'chest')
m.bone('maul', (MX, MY, MZ), (MX, MY, MZ + 1.2), 'hand.R')

# ---------------------------------------------------------------- clay core

clay, wet = '#5a3220', '#22131a'
parts = [tube([(0, .05, .95), (0, .05, 1.25), (0, .03, 1.6), (0, .04, 2.0), (0, .06, 2.34)],
              [(.36, .27), (.35, .27), (.5, .34), (.68, .4), (.46, .32)], sides=16),
         tube([(0, .02, 2.2), (0, -.2, 2.42), (0, -.5, 2.56)], [(.36, .28), (.27, .25), (.2, .2)])]
for q in (1, -1):
    f = lambda p: (p[0] * q, p[1], p[2])
    parts += [tube([f((.5, .02, 2.18)), f(SHO), f(ELB)], [.34, .29, .2]),
              tube([f(ELB), f((1.9, 0, 2.08)), f(WRI)], [.2, .25, .19]),
              tube([f((.3, .06, 1.14)), f(KNEE)], [.27, .19]), tube([f(KNEE), f(HOCK)], [.18, .13]),
              tube([f(HOCK), f((.58, .02, .12))], [.13, .12])]
core = fuse(parts, voxel=.045, smooth=3, tris=3200)
core.paint(clay).displace(.035, 6, ridged=True).mottle(wet, 7, .8).tint('#8a5230', lambda v, n: smoothstep(n[:, 2], .3, 1) * .6)
m.add(core, bones=['hips', 'spine', 'chest', 'neck', 'head'] + [b + q for q in ('.L', '.R') for b in (
    'shoulder', 'arm1', 'arm2', 'hand', 'leg1', 'leg2', 'foot')], power=6)


HORNS = [[(0, -2.6), (0, -.6)], [(-.8, -2.6), (-.8, -.6), (-2.4, -.6), (-2.4, 2), (-1.4, 2), (-1.4, .4), (1.4, .4), (1.4, 2), (2.4, 2), (2.4, -.6), (.8, -.6), (.8, -2.6)],
         [(-.4, 1.2), (.4, 1.2), (.4, 2), (-.4, 2), (-.4, 1.2)]]


GLINT = []


def put(bone, pts, at, up, face, bend=0, mirror=True, under=None, rune=None, bend2=0, grow_=1.12, **kw):
    """One slab on a bone, with an older layer showing `under` it."""
    face, up = V(*face).normalized(), V(*up)
    s = slab(pts, **kw)
    if rune:
        carve(s, *rune)
    if bend:
        s.bend_z(bend)
    if bend2:
        s.bend_x(bend2)
    s.aim(at, up, face).add(bone, mirror)
    if rune:
        GLINT.append(s[-1].copy())
    if under:
        q = np.asarray(pts, float)
        q = q.mean(0) + (q - q.mean(0)) * grow_
        s = slab(q, kw.get('t', .1) * .8, .01, under, kw.get('seed', 0) + 500, step=.16, cracks=0, strata=1, dens=.4)
        if bend:
            s.bend_z(bend)
        if bend2:
            s.bend_x(bend2)
        s.aim(V(*at) - face * kw.get('t', .1) * .55, up, face).add(bone, mirror)


# ---------------------------------------------------------------- torso slabs

# Keystone: dark basalt with the labyrinth in a sunk panel, over sandstone breast slabs.
put('chest', [(-.43, .32), (-.14, .38), (.14, .38), (.43, .32), (.36, -.2), (.13, -.4), (-.13, -.4), (-.36, -.2)], (0, -.49, 1.79),
    (0, -.08, 1), (0, -1, 0), .95, False, 'umber', (LABYRINTH, .026, (0, .0), .058), t=.17, bulge=.05, pal='basalt', seed=3,
    rough=.004, panel=.02, cracks=3, reach=.35, strata=3)
for i, (x, z) in enumerate(((-.39, .27), (.39, .27), (-.31, -.2), (.31, -.2))):  # bronze corner bolts
    p, n = seat('chest', (x, -.6, 1.79 + z), (0, -1, 0))
    m.add(weather(lathe([(0, .045), (.03, .038), (.045, .012), (.06, .008), (.06, -.02)], 8, sharp=25), 'bronze', i).aim(p, n), 'chest')
put('chest', [(-.27, .24), (.2, .3), (.33, .1), (.26, -.2), (0, -.3), (-.27, -.24)], (.5, -.37, 1.98), (-.05, 0, 1), (.42, -1, .12),
    .6, under='umber', t=.13, bulge=.06, pal='sand', seed=5, cracks=2, lit=1, staples=1)
put('chest', [(-.19, .17), (.2, .14), (.17, -.17), (-.13, -.2)], (.53, -.27, 1.62), (.25, 0, 1), (.75, -1, -.15), .5,
    under='basalt', t=.11, bulge=.03, pal='umber', seed=8, cracks=2)
put('chest', [(-.22, .24), (.2, .2), (.16, -.2), (-.18, -.24)], (.7, .1, 1.8), (.3, 0, 1), (1, .15, -.1), .5,
    t=.11, bulge=.03, pal='sand', seed=9, cracks=2, staples=1)
for i, (z, y, w) in enumerate(((1.46, -.35, .25), (1.32, -.36, .23))):  # belly
    put('spine', [(-w / 2, .075), (w / 2, .07), (w / 2 - .02, -.075), (-w / 2, -.07)], (w / 2 + .012, y, z), (0, 0, 1), (.2, -1, -.05),
        t=.1, bulge=.03, pal=('sand', 'umber')[i], seed=12 + i, step=.08, lit=i)
    put('spine', [(-.13, .08), (.12, .07), (.1, -.08), (-.12, -.075)], (.37, y + .1, z), (0, 0, 1), (.9, -1, -.05),
        t=.1, bulge=.02, pal=('umber', 'sand')[i], seed=22 + i, step=.08)
# Yoke across the neck, in two layers.
put('chest', [(-.3, .2), (.3, .22), (.34, -.12), (0, -.22), (-.3, -.16)], (.44, -.02, 2.45), (-.1, 1, .1), (.12, -.15, 1), .6,
    under='basalt', t=.13, bulge=.05, pal='sand', seed=15, cracks=2, staples=1)
put('chest', [(-.17, .1), (.17, .12), (.2, -.06), (0, -.13), (-.18, -.09)], (.37, -.3, 2.36), (-.1, .3, 1), (.3, -1, .5), .4,
    t=.1, bulge=.03, pal='umber', seed=16, step=.08)
# Back: a spine of runed keystones over broad side slabs.
KEYR = [[(-2, 2), (-2, -1), (0, -3), (2, -1), (2, 2), (.8, 2), (.8, 0), (-.8, 0), (-.8, 2)], [(0, 2), (0, 1.2)], [(0, -1), (0, -1.8)]]
for i, (p, fc, w, h) in enumerate((((0, .42, 2.42), (0, 1, .8), .52, .36), ((0, .57, 2.1), (0, 1, .1), .48, .38), ((0, .5, 1.75), (0, 1, -.15), .4, .36))):
    put('chest', [(-w / 2, h * .36), (0, h / 2), (w / 2, h * .36), (w * .4, -h * .4), (0, -h * .56), (-w * .4, -h * .4)], p, (0, 0, 1), fc,
        mirror=False, rune=(KEYR, .022, (0, .02), .05), t=.15, bulge=.04, pal='basalt', seed=30 + i, rough=.004, cracks=2, reach=.3, strata=3)
put('chest', [(-.3, .27), (.22, .3), (.34, 0), (.2, -.3), (-.24, -.27)], (.45, .42, 2.15), (0, 0, 1), (.42, 1, .2), .6,
    under='umber', t=.13, bulge=.06, pal='sand', seed=35, cracks=3, lit=1, staples=2, strata=3)
put('chest', [(-.2, .2), (.2, .18), (.17, -.18), (-.17, -.2)], (.4, .36, 1.68), (.15, 0, 1), (.55, 1, -.1), .5,
    t=.11, bulge=.04, pal='umber', seed=37, cracks=2, panel=.014)
put('spine', [(-.17, .13), (.17, .13), (.15, -.13), (-.15, -.13)], (.18, .35, 1.42), (0, 0, 1), (.35, 1, 0),
    t=.1, bulge=.03, pal='basalt', seed=38, step=.08)
p, n = seat('chest', (0, .27, 3), (0, 0, 1))  # between the mane and the crystals, for the view from above
put('chest', [(-.27, .13), (.02, .17), (.27, .12), (.24, -.13), (-.02, -.17), (-.25, -.12)], p + n * .03, (0, -1, .4), n, .5,
    mirror=False, t=.12, bulge=.045, pal='umber', seed=39, step=.1, cracks=2, strata=2)
rubble((.2, -.3, 1.55), (0, -1, 0), (.2, .02, .05), 7, .045, 1, 'chest', True)
rubble((.42, .4, 1.92), (0, 1, 0), (.22, .02, .04), 6, .05, 2, 'chest', True)
rubble((.2, .3, 2.5), (0, .3, 1), (.2, .1, .02), 6, .055, 3, 'chest', True)

# ---------------------------------------------------------------- shoulders

m.add(rock((.4, .41, .37), 4, seg=16, rings=11, n=22, depth=.25).move(.95, .02, 2.26), 'shoulder.L', mirror=True)
put('shoulder.L', [(-.4, .12), (-.2, .35), (.17, .37), (.42, .14), (.38, -.25), (.05, -.35), (-.36, -.27)], (1.17, .02, 2.55), (-.62, 0, .8),
    (.66, -.05, .75), .62, True, 'umber', bend2=.62, t=.17, bulge=.06, pal='sand', seed=41, cracks=3, lit=1, staples=2, strata=4, step=.08, dens=.09)
put('shoulder.L', [(-.2, .13), (.14, .17), (.24, .0), (.12, -.16), (-.18, -.14)], (1.06, -.05, 2.72), (-.5, .3, .6), (.45, -.15, 1), .5,
    True, bend2=.6, t=.12, bulge=.04, pal='umber', seed=42, cracks=1, strata=3)
for sy, sd in ((-1, 43), (1, 44)):
    put('shoulder.L', [(-.27, .2), (.2, .24), (.29, -.05), (.12, -.27), (-.22, -.22)], (1.05, .42 * sy, 2.3), (0, -.25 * sy, 1), (.35, sy, .3), .5,
        True, 'basalt', t=.13, bulge=.05, pal='sand' if sy < 0 else 'umber', seed=sd, cracks=2, lit=sy < 0, staples=1, strata=3, panel=.016,
        rough=.005, reach=.45, rune=(HORNS, .017, (.02, -.01), .062, '#4a2010', .08, False, 1, .003, None, 'stone'))
# Bronze rim of the shoulder stone, with bosses.
rp = np.array([(1.24, -.42, 2.33), (1.42, -.2, 2.4), (1.475, .02, 2.42), (1.42, .24, 2.4), (1.24, .46, 2.33)])
rim = tube(rp, [(.03, .07)] * 5, sides=8, res=4, sharp=30)
m.add(weather(rim, 'bronze', 2).tint('#3f9a78', lambda v, n: .45 * smoothstep(np.sin(v[:, 1] * 31), .5, .9)), 'shoulder.L', mirror=True)
for i, p in enumerate(spline(rp, 3)):
    o = V(p[0] - .95, p[1] - .02, .02).normalized()
    m.add(weather(crystal(.036, .05, 6, tip=.7, base=1.1, seed=i) if i % 2 else stud(.03, 8), 'bronze', i)
          .aim(np.array(p) + np.array(o) * .022, o), 'shoulder.L', mirror=True)

# ---------------------------------------------------------------- arms

up = np.subtract(ELB, SHO)
for face, off, w, pal, sd in (((0, .15, 1), .22, .4, 'basalt', 51), ((0, -1, .1), .22, .37, 'sand', 52), ((0, 1, 0), .22, .37, 'umber', 53),
                              ((0, -.1, -1), .22, .34, 'umber', 54)):
    n = np.array(V(*face).normalized())
    put('arm1.L', [(-w * .5, -.17), (-w * .42, .2), (w * .42, .18), (w * .5, -.16), (0, -.23)], np.array((1.27, 0, 2.15)) + n * off, up, face, .4,
        t=.11, bulge=.03, pal=pal, seed=sd, cracks=2, staples=sd % 2)
# Forearm: a club that widens to the wrist. Two slabs carry the meander, two are sunk panels.
up = np.subtract(WRI, ELB)
FRET = (shift(turn(KEYSTEP(2)), -1.5, -4), .026, (0, 0), .068)
for face, off, w, pal, sd, rune in (((0, 1, 0), .27, .52, 'basalt', 61, FRET), ((0, 0, 1), .27, .5, 'sand', 62, None),
                                    ((0, 0, -1), .27, .5, 'sand', 63, None), ((0, -1, 0), .26, .46, 'umber', 64, None)):
    n = np.array(V(*face).normalized())
    put('arm2.L', [(-w * .33, -.32), (0, -.37), (w * .33, -.32), (w * .47, .0), (w * .5, .3), (0, .33), (-w * .5, .3), (-w * .45, .0)],
        np.array((1.92, 0, 2.082)) + n * off, up, face, .55, t=.13, bulge=.04, pal=pal, seed=sd, rune=rune, rough=.003 if rune else .014,
        cracks=2 if rune else 3, lit=0 if rune else 1, reach=.25 if rune else .7, staples=0 if rune else 2, strata=3, panel=.016 if rune else 0,
        under=None if rune else 'basalt', grow_=1.06)
for a in range(4):  # bronze bars where the slabs meet
    c = math.radians(45 + 90 * a)
    for x in (1.7, 1.92, 2.13):
        r = .285 + (x - 1.72) * .14
        q = np.array((0, r * math.cos(c), r * math.sin(c)))
        o = (0, math.cos(c), math.sin(c))
        m.add(beam(np.array((x - .05, 0, 2.08)) + q, np.array((x + .05, 0, 2.08)) + q, .11, .06, bevel=0, face=o, pal='bronze', seed=a), 'arm2.L', mirror=True)
        m.add(stud(.022).aim((x, q[1] * 1.1, 2.08 + q[2] * 1.1), o), 'arm2.L', mirror=True)
m.add(rock((.2, .22, .22), 9, 'umber', 12, 8, 14).move(1.5, .02, 2.12), 'arm2.L', mirror=True)
for i, (d, h) in enumerate((((-.25, 1, 0), .36), ((-.1, .8, .5), .22), ((-.1, .8, -.5), .2), ((-.6, .8, .1), .2))):  # elbow spurs
    m.add(weather(crystal(h * .42, h, 6, tip=.6, base=1.1, seed=5 + i), ('basalt', 'umber')[i % 2], 5 + i).aim(np.array((1.5, .06, 2.12)) + np.array(d) * .06, d), 'arm2.L', mirror=True)
# Broken shackle: a thick engraved bronze cuff with a snapped lug, and a length of chain.
cuff = ring(.27, seg=24, section=[(-.03, -.085), (.05, -.1), (.08, -.09), (.08, -.06), (.055, -.055), (.055, .055), (.08, .06), (.08, .09), (.05, .1), (-.03, .085)], sharp=25)
weather(cuff, 'bronze', 6).tint('#3f9a78', lambda v, n: .5 * smoothstep(np.sin(v[:, 0] * 23 + v[:, 1] * 17), .3, .9))
for g in (cuff, fret(.329, 11, .075, .011), rivets(.352, 11, .075, .015), rivets(.352, 11, -.075, .015)):
    m.add(g.rot(0, 90, 0).move(2.3, 0, 2.05), 'arm2.L', mirror=True)
m.add(beam((2.3, 0, 1.76), (2.3, 0, 1.655), .13, .1, .8, .015, pal='bronze'), 'arm2.L', mirror=True)
for y in (-.05, .05):  # snapped hasp
    m.add(hew(beam((2.3 + y, -.32, 2.12), (2.3 + y, -.46 - y, 2.17), .05, .09, .8, .01, (0, 0, 1), 'bronze'), 5, .5, 3), 'arm2.L', mirror=True)
for i, b in enumerate(chain):
    a = np.array(m.bones[b][0])
    if i < 4:
        lk = ring(.05, .019, 11, 5, sharp=60).scale(.8, 1.75, 1).rot(90, 0, 0)
    else:  # half of the other cuff still hangs on the end
        t = np.radians(np.linspace(-150, 95, 13))
        lk = tube(np.stack([.13 * np.cos(t), 0 * t, .13 * np.sin(t)], 1), [(.02, .045)] * 13, sides=6, res=1, cap='flat', sharp=30, up=(0, 1, 0)).move(0, 0, -.1)
    m.add(weather(lk, 'bronze', i).rot(0, 0, 90 * (i % 2) + 20).move(*(a - (0, 0, .065))), b, mirror=True)

# Fist, closed round an upright shaft at GRIP.
gx, gy, gz = GRIP
put('hand.L', [(-.17, -.24), (-.19, .2), (.1, .25), (.17, .2), (.18, -.2), (.08, -.25)], (gx - .04, gy + .2, gz), (0, 0, 1), (0, 1, 0),
    t=.13, bulge=.04, pal='sand', seed=71, cracks=2, lit=1, strata=3, panel=.012, rune=([[(-1.5, -2), (-1.5, 2), (1.5, 2), (1.5, -2), (0, -2), (0, .6)]], .018, (-.02, 0), .045))
m.add(stone((gx - .22, gy + .11, gz), (gx + .1, gy + .1, gz), .42, .16, face=(0, 1, 0), pal='umber', seed=3), 'hand.L', mirror=True)
for i in range(7):  # ring of small stones for a wrist
    a = 2 * math.pi * i / 7
    m.add(rock((.07, .085, .085), 60 + i, ('umber', 'basalt')[i % 2], 7, 5, 7).move(gx - .19, .02 + .13 * math.cos(a), gz + .16 * math.sin(a)), 'hand.L', mirror=True)
for i in range(3):
    z, w = gz + (i - 1) * .16, .145 - .012 * (i == 0)
    pts = [(gx + .12, gy + .19), (gx + .2, gy - .0), (gx + .1, gy - .17), (gx - .09, gy - .16)]
    for j in range(3):
        a, b = np.array((*pts[j], z)), np.array((*pts[j + 1], z))
        out = np.cross((0, 0, 1), b - a)
        out = -out if np.dot(out, (a + b) / 2 - np.array(GRIP)) < 0 else out
        out = out / np.linalg.norm(out)
        d = (b - a) / np.linalg.norm(b - a) * .02
        m.add(stone(a - d, b + d, w, .13 - .012 * j, .9, out, ('sand', 'umber', 'sand')[j], 80 + i * 3 + j, 8, .3, 1), 'hand.L', mirror=True)
        # Knuckle stone with a bronze pin through it.
        m.add(rock((.06, .06, w * .52), 90 + i * 3 + j, 'basalt', 8, 5, 8, .3).move(*(a + out * .02)), 'hand.L', mirror=True)
        if j == 2:  # nail
            nl = plate([(-.05, -.035), (.05, -.035), (.045, .04), (0, .062), (-.045, .04)], .02, .018, 2, sharp=40)
            m.add(nl.grad('#2a1a1c', '#9a7a62').use('bone').aim(b + out * .055 - d, b - a, out), 'hand.L', mirror=True)
th = [(gx - .18, gy + .1, gz + .2), (gx - .1, gy - .12, gz + .28), (gx + .06, gy - .2, gz + .26)]
for j in range(2):
    m.add(stone(th[j], th[j + 1], .13, .13, .9, (0, 0, 1), ('umber', 'sand')[j], 95 + j, 8, .3), 'hand.L', mirror=True)
    m.add(rock((.068, .068, .068), 100 + j, 'basalt', 8, 5, 8).move(*th[j]), 'hand.L', mirror=True)
nl = plate([(-.045, -.035), (.045, -.035), (.04, .04), (0, .062), (-.04, .04)], .02, .018, 2, sharp=40)
m.add(nl.grad('#2a1a1c', '#9a7a62').use('bone').aim(np.array(th[2]) + (-.015, .0, .06), np.subtract(th[2], th[1]), (0, 0, 1)), 'hand.L', mirror=True)

# ---------------------------------------------------------------- legs

put('leg1.L', [(-.2, .2), (.02, .27), (.21, .18), (.2, -.14), (0, -.26), (-.17, -.17)], (.52, -.17, .97), (-.2, .45, 1), (.6, -1, .3), .42,
    under='basalt', t=.13, bulge=.06, pal='sand', seed=101, cracks=2, lit=1, staples=1, strata=3)
put('leg1.L', [(-.19, .2), (.19, .18), (.15, -.2), (-.13, -.21)], (.62, .1, .94), (-.15, .5, 1), (1, .5, .1), .4,
    t=.12, bulge=.05, pal='umber', seed=102, cracks=2, strata=2)
put('leg1.L', [(-.17, .17), (.17, .17), (.13, -.17), (-.13, -.17)], (.46, .22, .92), (-.1, .5, 1), (-.1, 1, -.1), .4,
    t=.1, bulge=.04, pal='basalt', seed=99, cracks=1)
put('leg2.L', [(-.14, .1), (0, .17), (.14, .1), (.12, -.1), (0, -.16), (-.12, -.1)], (.51, -.36, .72), (0, -.1, 1), (.15, -1, .1),
    under='sand', t=.13, bulge=.06, pal='basalt', seed=103, step=.07, panel=.012, cracks=1, reach=.3, rune=([[(-1, 1), (0, 2), (1, 1), (1, -1), (0, -2), (-1, -1), (-1, 1)]], .016, (0, 0), .035))
for q, (p, fc, w) in enumerate((((.66, -.05, .58), (1, -.35, .2), .26), ((.42, -.05, .57), (-1, -.4, .1), .22), ((.55, .13, .66), (.1, 1, .8), .24))):
    put('leg2.L', [(-w / 2, .17), (w / 2, .16), (w * .4, -.18), (-w * .4, -.17)], p, (-.05, -.85, .8), fc,
        t=.09, bulge=.03, pal=('sand', 'umber', 'umber')[q], seed=104 + q, step=.08)
put('leg2.L', [(-.13, .15), (0, .18), (.13, .15), (.1, -.15), (0, -.19), (-.1, -.15)], (.535, -.1, .515), (-.05, -.82, .57), (.05, -.57, -.82),
    t=.09, bulge=.035, pal='sand', seed=113, step=.1, cracks=1)
for i, (d, h) in enumerate((((.05, 1, .5), .24), ((.3, 1, .1), .15), ((-.25, 1, .1), .14))):
    m.add(weather(crystal(h * .4, h, 6, tip=.6, base=1.2, seed=8 + i), 'basalt', 7 + i).aim((.565, .22, .43 - .05 * (i > 0)), d), 'foot.L', mirror=True)
put('foot.L', [(-.11, .14), (.11, .14), (.14, -.12), (-.14, -.12)], (.575, -.07, .33), (0, .38, 1), (.05, -1, .4), .25,
    t=.1, bulge=.03, pal='sand', seed=108, step=.08, lit=1)
put('foot.L', [(-.11, .13), (.11, .13), (.13, -.11), (-.13, -.11)], (.57, .2, .27), (0, .5, 1), (.05, 1, .1), .25,
    t=.09, bulge=.03, pal='umber', seed=109, step=.08)
fet = ring(.17, seg=18, section=[(-.03, -.055), (.035, -.055), (.05, -.04), (.036, -.03), (.036, .03), (.05, .04), (.035, .055), (-.03, .055)], sharp=25)
weather(fet, 'bronze', 4).tint('#3f9a78', lambda v, n: .5 * smoothstep(np.sin(v[:, 0] * 33 + v[:, 1] * 27), .3, .9))
for g in (fet, fret(.21, 8, .045, .009), rivets(.222, 10, .04, .011)):
    m.add(g.rot(-14, 0, 0).move(.58, .0, .215), 'foot.L', mirror=True)
for q in (-1, 1):  # cloven hoof: ledges round it, grooves down the front
    h = block((.19, .43, .2), (.8, .62), .03, 1, (0, .07), 18).subdiv(2, True)
    n = h.normals()
    h.v += n * (.008 * np.sin(h.v[:, 2] * 95))[:, None] * (abs(n[:, 2]) < .7)[:, None]
    hew(h, 7, .12, 11 + q)
    weather(h, 'basalt', 11 + q, h.cut * .5).tint('#a5836e', lambda v, n: .6 * smoothstep(v[:, 2], -.04, -.1))
    s = Set([h])
    carve(s, [[(x, .07), (x * 1.15, -.085)] for x in (-.055, -.015, .03, .06)], .008, col='#0d080c', groove=False, taper=.5, lift=.002, mat='stone')
    s.rot(0, 0, -5 * q).move(.58 + .1 * q, -.1, .1).add('foot.L', True)

# ---------------------------------------------------------------- belt

SQ = (1.06, .9)
belt = ring(.45, seg=32, section=[(-.05, -.12), (.03, -.125), (.06, -.11), (.06, -.085), (.035, -.075), (.035, .075), (.06, .085), (.06, .115), (.045, .13), (-.05, .075)], sharp=25)
weather(belt, 'bronze', 3).tint('#3f9a78', lambda v, n: .45 * smoothstep(np.sin(v[:, 0] * 19 + v[:, 1] * 13), .4, .9))
for g in (belt.scale(*SQ, 1), fret(.489, 18, .1, .013, squash=SQ), rivets(.512, 20, .097, .015, squash=SQ), rivets(.512, 20, -.097, .015, squash=SQ)):
    m.add(g.move(0, .03, 1.19), 'hips')
# The warden's face on the buckle: cast bronze, sunk eyes, open mouth, a mane of flames.
FB = lambda p: np.array((0, -.5, 1.17)) + np.asarray(p, float)
fp = [ball((.135, .07, .165)).move(0, 0, .01), ball((.05, .045, .04)).move(.075, -.045, -.02), ball((.05, .045, .04)).move(-.075, -.045, -.02),
      tube([(0, -.05, .06), (0, -.085, .0), (0, -.1, -.03)], [.022, .026, .034], sides=8), ball((.025, .02, .018)).move(.03, -.075, -.03),
      ball((.025, .02, .018)).move(-.03, -.075, -.03), ball((.07, .05, .045)).move(0, -.03, -.145)]
for q in (1, -1):
    fp.append(tube([(0, -.075, .055), (q * .06, -.08, .075), (q * .125, -.035, .125)], [.026, .028, .012], sides=8))
    fp.append(tube([(0, -.07, -.055), (q * .06, -.065, -.05), (q * .085, -.04, -.09), (q * .055, -.06, -.125), (0, -.07, -.13)], [.016, .018, .015, .016, .016], sides=6))
face = fuse(fp, .0105, 2, 1700, sharp=30)
weather(face, 'bronze', 5).tint('#5e3210', lambda v, n: .8 * smoothstep(-n[:, 2], .3, .8)).tint('#fff0a0', lambda v, n: .5 * smoothstep(n[:, 2] - n[:, 1], 1.1, 1.4))
m.add(face.move(*FB((0, 0, 0))), 'hips')
m.add(ball((.05, .02, .026), 10, 6).paint('#12060c').use('stone').move(*FB((0, -.062, -.09))), 'hips')
for q in (1, -1):
    m.add(leaf(.075, .036, .012, .01, seg=5).grad('#d9ffe8', JADE).use(GLOW).aim(FB((.028 * q, -.068, .028)), (.9 * q, .35, .42), (.3 * q, -1, 0)), 'hips')
for i in range(5):
    x = -.036 + .018 * i
    m.add(crystal(.009, .026, 4, tip=.7, base=1).paint('#ffe9b8').use('bone').aim(FB((x, -.078, -.064 - .004 * abs(i - 2))), (0, 0, -1)), 'hips')
    m.add(crystal(.009, .024, 4, tip=.7, base=1).paint('#ffe9b8').use('bone').aim(FB((x, -.078, -.12 + .004 * abs(i - 2))), (0, 0, 1)), 'hips')
for i in range(15):  # flames round the face
    a = math.radians(-90 + 360 * (i + .5) / 15)
    L = .13 + .05 * (i % 2)
    b = weather(leaf(L, .075, .02, .014, tip=.35, seg=5, curve=.25), 'bronze', i)
    m.add(b.aim(FB((.125 * math.cos(a), .03 + .008 * (i % 2), .15 * math.sin(a))), (math.cos(a), .1, math.sin(a)), (0, -1, 0)), 'hips')
g = weather(lathe([(0, .02), (.2, .02), (.235, .0), (.235, -.03), (0, -.03)], 24, sharp=30), 'bronze', 2)
m.add(g.aim(FB((0, .06, 0)), (0, -1, 0), (0, 0, 1)), 'hips')
for q in (1, -1):  # chains slung under the belt
    pts = [(q * (.16 + .09 * i), -.5 + .055 * i * i * .32, 1.05 - .09 * math.sin(math.pi * (i + .3) / 5.2)) for i in range(6)]
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        d = np.subtract(b, a)
        lk = ring(.028, .0105, 7, 4, sharp=60).scale(.8, 1.9, 1).rot(90, 0, 0).rot(0, 0, 90 * (i % 2) + 20)
        m.add(weather(lk, 'bronze', i).aim(np.add(a, b) / 2, d), 'hips')

TASR = [[(-2, 3), (-2, -2), (0, -4), (2, -2), (2, 3), (-1, 3), (-1, -1), (1, -1), (1, 1.6)]]


def tasset(bone, w, h, face, seed, pal='sand', rune=None, mirror=False):
    a, b = [np.asarray(q) for q in m.bones[bone][:2]]
    s = slab([(-w * .42, 0), (w * .42, 0), (w * .5, -h * .7), (w * .1, -h), (-w * .15, -h * .97), (-w * .5, -h * .72)], .09, .03, pal, seed, step=.075,
             rough=.004 if rune else .01, back=True, panel=.014, cracks=2, reach=.3 if rune else .7, lit=0 if rune else 1, strata=2, staples=0 if rune else 1)
    if rune:
        carve(s, rune, .019, (0, -h * .48), .033)
    s.aim(a - (b - a) * .04, a - b, face).add(bone, mirror)
    f = V(*face).normalized()
    c0, c1 = a + (a - b) * .07, a + (b - a) * .16
    m.add(beam(c0, c1, w * .78, .13, 1, .015, face, 'bronze', seed), bone, mirror=mirror)
    sd = np.array(V(*(a - b)).cross(f).normalized())
    for i in range(3):
        m.add(stud(.02).aim((c0 + c1) / 2 + sd * w * .28 * (i - 1) + np.array(f) * .064, f), bone, mirror=mirror)


tasset('tasF', .32, .58, (0, -1, 0), 121, 'basalt', TASR)
tasset('tasA.L', .33, .47, (.45, -1, .1), 122, 'sand', None, True)
tasset('tasB.L', .36, .43, (1, 0, .1), 123, 'basalt', [[(x * .9, y * .62) for x, y in TASR[0]]], True)
tasset('tasC.L', .36, .45, (.4, 1, .1), 124, 'sand', None, True)
# Tail: stone vertebrae on bronze joints, ending in a mossy club.
for i, b in enumerate(tail):
    a, c = [np.asarray(q) for q in m.bones[b][:2]]
    L = np.linalg.norm(c - a)
    r = .085 - .01 * i
    m.add(stone(a + (c - a) * .12, c - (c - a) * .1, r * 2, r * 1.9, .8, (0, 1, .3), ('sand', 'umber')[i % 2], 130 + i, 9, .3, 1), b)
    m.add(weather(ring(r * .7, .018, 10, 5), 'bronze', i).aim(a, c - a), b)
    for q in (-1, 0, 1):
        m.add(weather(crystal(.03, .11 - .01 * i, 5, tip=.7, base=1.1, seed=i), 'basalt', i).aim(a + (c - a) * .5 + (q * r * .8, r * .7, .02), (q * .7, 1, .5)), b)
m.add(rock((.1, .1, .13), 140, 'basalt', 9, 6, 9).move(0, .8, .27), 'tail5')

# ---------------------------------------------------------------- head: built looking to -Y, then pitched and placed

def head(g, bone='head', mirror=False):
    for q in (g if isinstance(g, Set) else [g]):
        m.add(q.scale(*HS).rot(PITCH, 0, 0).move(*HO), bone, mirror=mirror)


# Skull: one carved stone with cheekbones, a heavy muzzle and deep sockets.
sk = [ball((.195, .19, .19)).move(0, -.03, .03), ball((.14, .13, .12)).move(0, .0, .16),
      tube([(0, -.08, .01), (0, -.28, .0), (0, -.46, -.01), (0, -.68, -.02)], [(.185, .165), (.152, .15), (.124, .122), (.138, .098)], sides=16),
      tube([(0, -.72, -.085), (0, -.6, -.1), (0, -.4, -.1)], [(.1, .035), (.125, .035), (.11, .03)], sides=12)]
for q in (1, -1):
    sk += [ball((.075, .11, .05)).move(q * .125, -.2, .115), ball((.06, .14, .065)).move(q * .15, -.2, -.05), ball((.08, .13, .1)).move(q * .12, -.02, -.1),
           ball((.05, .07, .05)).move(q * .1, -.69, .0), tube([(q * .06, -.3, .11), (q * .05, -.5, .095), (q * .07, -.66, .07)], [.035, .026, .03], sides=8)]
skull = fuse(sk, voxel=.0165, smooth=3, tris=5600, sharp=17)
EYE_N = V(.62, -.78, .36).normalized()
bv = BVHTree.FromPolygons([tuple(p) for p in skull.v], skull.f)
EYE = bv.ray_cast(V(.128, -.3, .06) + EYE_N * .3, -EYE_N)[0]
NOSE_N = V(.85, -.62, .16).normalized()
NOSE = bv.ray_cast(V(.098, -.72, .004) + NOSE_N * .3, -NOSE_N)[0]
hole = np.zeros(len(skull.v))
for q in (1, -1):
    for c, n, r, dep, sq in ((EYE, EYE_N, .09, .058, (1, 1, 1.35)), (NOSE, NOSE_N, .045, .05, (.9, 1, 1.3))):
        d = np.linalg.norm((skull.v - np.array((q * c.x, c.y, c.z))) * sq, axis=1) / r
        w = np.clip(1 - d ** 2, 0, 1)
        skull.v -= np.outer(w * dep, (q * n.x, n.y, n.z))
        hole = np.maximum(hole, smoothstep(w, .1, .5))
weather(skull, 'sand', 200)
skull.tint(PAL['umber'][1], lambda v, n: .75 * smoothstep(-v[:, 1], .5, .66) + .5 * smoothstep(-v[:, 2], .02, .12))
skull.tint(PAL['sand'][3], lambda v, n: .45 * smoothstep(n[:, 2], .55, .95)).tint('#150a10', hole * .95)
skull = Set([skull])
# Wrinkles over the snout, creases by the mouth, and cracks with light in them.
top = ((0, 0, 0), (1, 0, 0), (0, -1, 0))
carve(skull, [[(-.07, .62 + i * .035), (-.03, .605 + i * .035), (.03, .605 + i * .035), (.07, .62 + i * .035)] for i in range(3)], .008, col='#4a2412',
      groove=False, lift=.002, fine=.03, plane=top, mat='stone')
for q in (1, -1):
    sidep = ((0, 0, 0), (0, q, 0), (0, 0, 1))
    carve(skull, [[(q * -.63, .04), (q * -.57, .055), (q * -.52, .05)], [(q * -.61, .005), (q * -.54, .02), (q * -.48, .01)], [(q * -.6, -.035), (q * -.52, -.02), (q * -.45, -.035)]],
          .009, col='#4a2412', groove=False, lift=.002, fine=.03, taper=.4, plane=sidep, mat='stone')
    carve(skull, [[(q * -.26, .0), (q * -.31, -.03), (q * -.29, -.06), (q * -.35, -.085)], [(q * -.31, -.03), (q * -.37, -.02), (q * -.4, -.04)]],
          .012, fine=.03, taper=.4, lift=.003, plane=sidep)
head(skull)
# Eyes: lit stones under heavy lids.
e_in, e_out = V(-.8, -.42, -.42).normalized(), V(.8, .35, .42).normalized()
eb = ball((.056, .022, .034), 16, 10).paint('#12c968')
eb.tint('#f6ffd8', lambda v, n: 1 - smoothstep(np.hypot(v[:, 0] / .052, v[:, 2] / .032), .25, .85)).use(GLOW)
R_e = lambda g, off=0: g.aim(EYE - EYE_N * (.03 - off), V(-.42, .1, .9), EYE_N)
head(R_e(eb), mirror=True)
lid = lambda s, r, sd: weather(tube([(-.072, -.006, -.008), (-.038, -.023, .033 * s), (.012, -.025, .041 * s), (.054, -.012, .025 * s), (.076, .004, .0)], [r * .6, r, r, r * .9, r * .5], sides=7, res=3, sharp=30), 'umber', sd)
head(R_e(lid(1, .015, 1), .006), mirror=True)
head(R_e(lid(-1, .011, 2), .004), mirror=True)
# Brow: a wedge of stone above each eye, well clear of it.
for q, sd in ((1, 211), (-1, 212)):
    a, b = V(.03 * q, -.405, .118), V(.225 * q, -.19, .2)
    g = stone(a, b, .075, .07, (1.1, .9), (0, -.6, 1), 'sand', sd, 14, .35)
    head(g.tint(PAL['sand'][3], lambda v, n: .5 * smoothstep(n[:, 2], .6, .95)))
    head(stone(V(.12 * q, -.27, .165), V(.25 * q, -.12, .215), .05, .06, .7, (0, -.3, 1), 'umber', sd + 5, 10, .35))
# Forehead slab with its rune, in a bronze-pinned frame.
s = slab([(-.13, .16), (0, .2), (.13, .16), (.17, .05), (.1, -.13), (0, -.18), (-.1, -.13), (-.17, .05)], .07, .03, 'sand', 201, step=.05,
         jag=.006, rough=.002, bev=.012, dens=.06, panel=.01, cracks=2, reach=.25, strata=3, corner=.4)
brow = [[(0, -3.4), (0, -.2)], [(-1, 2.4), (-1, 1.2), (-2.3, 1.2)], [(1, 2.4), (1, 1.2), (2.3, 1.2)], [(-2.6, 2.6), (-3.2, .2), (3.2, .2), (2.6, 2.6)],
        [(-1.1, -2.4), (-1.1, -1)], [(1.1, -2.4), (1.1, -1)]]
head(carve(s, brow, .017, (0, .0), .031, fine=.05).bend_z(.3).aim((0, -.2, .235), (0, .88, .5), (0, -.5, .88)))
for x, z in ((-.12, .1), (.12, .1), (0, -.135)):
    head(stud(.016).aim((x, -.285 + z * .7 - .035, .285 + z * .55 - .035 * (z < 0)), (0, -.5, .88)))
# Overlapping lames down the nose.
for i, (y, z, w) in enumerate(((-.60, .092, .15), (-.515, .115, .135), (-.43, .132, .12))):
    s = slab([(-w / 2, .05), (w / 2, .05), (w * .56, -.03), (w * .2, -.062), (0, -.075), (-w * .2, -.062), (-w * .56, -.03)], .03, .02, ('umber', 'sand', 'umber')[i],
             220 + i, step=.04, jag=.004, rough=.002, bev=.008, dens=.05, cracks=1, strata=1, corner=.3)
    head(s.bend_z(.09).aim((0, y, z + .012), (0, .95, .3), (0, -.3, .95)))
    for q in (1, -1):
        head(stud(.011).aim((q * w * .36, y + .025, z + .006), (.3 * q, -.3, .95)))
# Snout: flared nostril rims, a cleft lip.
nrim = tube([(-.03, .0, -.036), (-.052, -.014, -.008), (-.036, -.018, .024), (.004, -.012, .038), (.046, .0, .028), (.066, .01, .004)], [.004, .011, .014, .014, .01, .003], sides=7, res=3, sharp=30)
head(weather(nrim, 'umber', 2).tint(PAL['umber'][3], .35 * np.ones(len(nrim.v))).aim(NOSE - NOSE_N * .006, (0, .15, 1), NOSE_N), mirror=True)
# Dark nose pad between them, split down the middle.
s = slab([(-.075, .035), (0, .045), (.075, .035), (.085, -.02), (.04, -.055), (-.04, -.055), (-.085, -.02)], .05, .02, 'basalt', 231, step=.035, jag=.003, rough=.002, bev=.012, dens=.04, cracks=0, strata=1)
carve(s, [[(0, .03), (0, -.05)]], .007, col='#0d080c', groove=False, lift=.002, fine=.02, mat='stone')
head(s.bend_z(.12).aim((0, -.765, -.015), (0, .1, 1), (0, -1, .12)))
lipc = [(0, -.775, -.075), (.045, -.768, -.098), (.1, -.72, -.108), (.13, -.62, -.112), (.132, -.5, -.118), (.13, -.38, -.112), (.14, -.27, -.09)]
lip = tube(lipc, [.014, .02, .021, .018, .016, .014, .008], sides=7, res=3, sharp=25)
head(weather(lip.displace(.006, 24), 'umber', 3).tint('#2a1016', lambda v, n: .7 * smoothstep(-n[:, 2], .3, .8)), mirror=True)
# Mouth: gums, teeth, tongue, tusks.
head(tube([(0, -.72, -.108), (0, -.5, -.11), (0, -.25, -.1)], [(.075, .02), (.105, .02), (.1, .02)], sides=10).paint('#4a121c').use('stone'))
for i in range(6):
    p, r = spline(lipc, 6)[3 + i * 4], .021 - .001 * i
    head(stone((p[0] * .84, p[1] * .985 + .006, -.108), (p[0] * .84, p[1] * .985 + .006, -.152 + .003 * i), r * 1.75, r * 1.5, .72, (p[0], p[1] + .45, 0), 'bone', i, 6, .3, 1), mirror=True)
nr = tube([(-.028, 0, -.0), (-.08, 0, -.045), (-.092, 0, -.11), (-.05, 0, -.175), (.05, 0, -.175), (.092, 0, -.11), (.08, 0, -.045), (.028, 0, -.0)],
          [.011, .016, .02, .024, .024, .02, .016, .011], sides=8, res=3)
np0 = np.array(m.bones['nosering'][0])
m.add(weather(nr, 'bronze', 1).surface('smooth').scale(HK).move(*np0), 'nosering')
for x in (-.045, 0, .045):
    m.add(weather(ring(.026, .005, 9, 4), 'bronze', 3).rot(0, 90, 0).move(x, 0, -.175 - .004 * (x == 0)).scale(HK).move(*np0), 'nosering')
# Lower jaw.
jp = [tube([(0, -.08, -.17), (0, -.32, -.2), (0, -.55, -.2), (0, -.68, -.185)], [(.15, .07), (.118, .06), (.108, .048), (.088, .038)], sides=14),
      ball((.06, .05, .045)).move(0, -.68, -.21)] + [ball((.05, .1, .07)).move(q * .12, -.08, -.14) for q in (1, -1)]
jw = fuse(jp, .017, 3, 1300, sharp=17)
weather(jw, 'umber', 230).tint(PAL['umber'][3], lambda v, n: .4 * smoothstep(-n[:, 1], .5, .9))
jw = carve(Set([jw]), [[(-.03, .69), (-.035, .6), (-.015, .5)], [(.03, .69), (.04, .6), (.02, .5)]], .009, col='#2a100c', groove=False, lift=.002, fine=.03, taper=.4,
           plane=((0, 0, 0), (-1, 0, 0), (0, -1, 0)), mat='stone')
head(jw, 'jaw')
ll = [(0, -.715, -.165), (.05, -.7, -.168), (.085, -.63, -.168), (.1, -.5, -.165), (.11, -.35, -.16), (.13, -.22, -.14)]
head(weather(tube(ll, [.013, .016, .016, .014, .012, .007], sides=7, res=3, sharp=25).displace(.005, 24), 'umber', 4), 'jaw', True)
head(tube([(0, -.68, -.17), (0, -.5, -.165), (0, -.25, -.155)], [(.06, .015), (.085, .015), (.09, .015)], sides=10).paint('#4a121c').use('stone'), 'jaw')
head(tube([(0, -.25, -.145), (0, -.45, -.14), (0, -.6, -.15), (0, -.66, -.155)], [(.04, .016), (.05, .018), (.042, .015), (.02, .01)], sides=10).grad('#6e1f2a', '#b5483f', (0, -1, 0)).use('skin'), 'jaw')
for i in range(5):
    p = spline(ll, 6)[2 + i * 5]
    if i == 2:
        continue
    head(stone((p[0] * .88, p[1] * .99, -.17), (p[0] * .88, p[1] * .99, -.128), .032, .028, .72, (p[0], p[1] + .4, 0), 'bone', i + 20, 6, .3, 1), 'jaw', True)
tk = tube([(.085, -.57, -.17), (.125, -.6, -.145), (.155, -.615, -.09), (.158, -.605, -.035), (.146, -.585, .01)], [.02, .026, .023, .015, 0], sides=9, res=5, sharp=24)
head(tk.grad('#8f5a34', '#fff2cc', 'z', -.16, .02).use('bone').surface('growth', .6, .5), 'jaw', True)
head(band([(.128, -.602, -.14), (.147, -.612, -.112)], [.031, .029], 9), 'jaw', True)
# Cheek plate and the boss the jaw turns on.
put_ = [(-.11, .06), (.0, .085), (.13, .05), (.115, -.05), (.03, -.1), (-.08, -.085)]
s = slab(put_, .05, .02, 'umber', 204, step=.05, jag=.005, rough=.003, bev=.01, dens=.06, cracks=1, lit=0, strata=2, panel=.009)
carve(s, [[(-1.4, 1), (-1.4, -1), (1.4, -1), (1.4, 1), (0, 1), (0, 0)]], .01, (.01, -.002), .03, fine=.04)
head(s.aim((.196, -.12, -.055), (0, .25, 1), (1, -.28, -.05)), mirror=True)
boss = lathe([(0, .035), (.018, .032), (.026, .014), (.04, .02), (.05, .012), (.052, -.02)], 14, sharp=28)
head(weather(boss, 'bronze', 3).aim((.195, .0, -.125), (1, -.05, -.1)), mirror=True)
# Beard: shards and moss under the jaw.
for i in range(9):
    a = (i - 4) / 4
    L = .16 - .05 * abs(a) + .02 * (i % 2)
    c = weather(crystal(.026, L, 5, tip=.6, base=1.1, seed=i), ('basalt', 'umber')[i % 2], i)
    head(c.aim((.085 * a, -.6 + .16 * abs(a) + .05 * (i % 2), -.225), (.35 * a, -.15 + .1 * (i % 2), -1)), 'jaw')

# Horns: growth rings, engraved bronze bands with rivets; the left one is snapped off.
hp = np.array([(.11, -.01, .15), (.27, .02, .2), (.48, .0, .23), (.68, -.1, .33), (.77, -.3, .57), (.68, -.5, .86)])
hr = np.array([.11, .12, .106, .082, .052, 0])


def horn(cut=None):
    p, r = spline(hp, 10), np.maximum(spline(hr[:, None], 10)[:, 0], 0)
    if cut:
        p, r = p[:cut], r[:cut]
    k = np.arange(len(p))
    r = r * (1 + .085 * np.where(k < 34, (k % 3 == 1) * 1.0 - (k % 3 == 0) * .4, 0))
    r[-1] = 0 if not cut else r[-1]
    a = np.linspace(0, 2 * np.pi, 11, endpoint=False)
    g = tube(p, r, res=1, cap='flat', sharp=24, section=np.stack([np.cos(a), np.sin(a)], 1) * (1 + .05 * np.cos(4 * a))[:, None])
    d = np.linalg.norm(g.v[:, None] - p[None], axis=2).argmin(1)
    g.col[:, :3] = mix('#8a3f17', '#ffe6ac', smoothstep(d / 50, .05, .8))
    g.tint('#4a200f', .6 * ((d % 3 == 0) & (d < 34)))
    return g.mottle('#8f5526', 6, .4).use('bone'), p, r


for q, cut in ((-1, None), (1, 37)):
    g, p, r = horn(cut)
    if cut:  # jagged break, pale inside
        t = (p[-1] - p[-2]) / np.linalg.norm(p[-1] - p[-2])
        ends = np.arange(len(g.v))[np.linalg.norm(g.v - p[-1], axis=1) < r[-1] * 1.12]
        g.v[ends] += np.outer(np.random.RandomState(4).uniform(-.6, 1.6, len(ends)), t) * .05
        g.col[ends, :3] = rgb('#ffe9b8')
        for i in range(5):
            sd = V(*t).orthogonal().normalized()
            sd = Quaternion(V(*t), 1.3 * i) @ sd
            head(crystal(.017, .07 + .02 * (i % 3), 4, tip=.6, base=1.2, seed=i).grad('#c98a4a', '#fff0c8').use('bone').aim(p[-1] + np.array(sd) * r[-1] * .55 - t * .02, V(*t) + sd * .2).scale(q, 1, 1))
    head(g.surface('growth', 1, .6).scale(q, 1, 1))
    for i0, w, n in ((6, .055, 9), (23, .04, 8)):
        R = r[i0] * 1.14
        t = p[i0 + 1] - p[i0 - 1]
        b = ring(R, seg=18, section=[(-.02, -w), (.012, -w), (.022, -w * .8), (.008, -w * .66), (.008, w * .66), (.022, w * .8), (.012, w), (-.02, w)], sharp=25)
        for g in (weather(b, 'bronze', i0), fret(R + .0105, n, w * .95, .008), rivets(R + .018, n, w * .82, .009), rivets(R + .018, n, -w * .82, .009)):
            head(g.aim(p[i0], t).scale(q, 1, 1))
# Ears, with a bronze ring in the left one.
ear = Set([leaf(.27, .15, .03, .02, tip=.4, seg=7, curve=.12)])
weather(ear[0], 'umber', 3)
ear.append(leaf(.21, .085, .012, .004, tip=.4, seg=6, curve=.14).grad('#1f0c12', '#5a2a22').use('stone').move(0, -.03, .025))
carve(ear, [[(0, .06), (.0, .19)]], .008, col='#9a5a34', groove=False, lift=.002, fine=.04, mat='stone')
head(ear.aim((.2, .02, .09), (1, .22, -.3), (.2, -1, .1)), 'ear.L', True)
head(weather(ring(.035, .008, 12, 6), 'bronze').rot(90, 0, 0).move(.36, .04, .015), 'ear.L')
# Mane: stone shards swept back from the poll down the neck.
rs = np.random.RandomState(12)
for row in range(6):
    t = row / 5
    c, r = np.array((0, -.42, 2.62)) * (1 - t) + np.array((0, .1, 2.45)) * t, .2 + .16 * t
    for i in range(7 + row % 2):
        a = (i - (6 + row % 2) / 2) / 3 * 1.3
        L = rs.uniform(.2, .32) * (1.1 - .3 * abs(a))
        g = weather(crystal(L * .2, L, 5, tip=.65, base=1.1, seed=row * 9 + i), ('basalt', 'umber', 'sand')[(row + i) % 3], i)
        m.add(g.aim(c + (r * math.sin(a), 0, r * math.cos(a) * .9), (math.sin(a) * .75, 1, math.cos(a) * .6)), 'head' if row < 1 else 'neck' if row < 4 else 'chest')
moss(H((0, .0, .3)), (0, -.1, 1), .13, 7, 7, 'head')
moss(H((.13, .1, .24)), (.4, .2, 1), .11, 6, 8, 'head', True)
for i in range(6):  # moss fringe from the jaw line
    b = blade(.15 + .04 * (i % 3), .045, 4).grad('#a8cc4a', '#3a5c1e').use('cloth')
    head(b.aim((.17 - .008 * i, -.02 - .05 * i, -.15), (.1, -.1, -1), (1, -.3, 0)), 'jaw' if i > 2 else 'head', True)

# ---------------------------------------------------------------- the maul: a temple column, capital first

def maul(g, four=False):
    for i in range(4 if four else 1):
        for q in (g if isinstance(g, Set) else [g]):
            m.add(q.copy().rot(0, 0, 90 * i).move(MX, MY, MZ), 'maul')


a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
flute = np.stack([np.cos(a), np.sin(a)], 1) * (1 - .15 * (np.arange(24) % 2))[:, None]
sh = tube([(0, 0, -1.0), (0, 0, -.4), (0, 0, .3), (0, 0, .8)], [.07, .074, .08, .09], section=flute, res=5, cap='flat', sharp=22)
maul(weather(sh, 'umber', 3).tint('#ffe3a6', lambda v, n: .4 * smoothstep(np.hypot(v[:, 0], v[:, 1]), .068, .08)))
for z0, z1 in ((-.23, .23), (-.99, -.52)):  # leather wound round the grips, stitched down one side
    n = int((z1 - z0) * 130)
    t = np.linspace(0, 1, n)
    w = tube(np.stack([.077 * np.cos(t * n * .66), .077 * np.sin(t * n * .66), z0 + (z1 - z0) * t], 1), [(.017, .012)] * n, sides=5, res=1, sharp=40, up=(0, 0, 1))
    maul(w.grad('#4a1512', '#93402a', (1, .3, 0)).use('cloth').surface('leather', .8))
    for i in range(int((z1 - z0) / .05)):
        for q in (1, -1):
            maul(beam((-.02 * q, -.096, z0 + .025 + .05 * i), (.02 * q, -.096, z0 + .055 + .05 * i), .009, .012, 1, 0, pal='bone'))
B = lambda pr, sd, seg=20: weather(lathe(pr, seg, sharp=28), 'bronze', sd)
maul(B([(0, -1.24), (.04, -1.22), (.085, -1.16), (.11, -1.1), (.115, -1.06), (.095, -1.02), (.105, -1.0), (.09, -.97), (0, -.97)], 1))
maul(rivets(.115, 8, -1.08, .016))
maul(crystal(.045, .15, 6, tip=.6, seed=2).grad('#8dffc0', '#12a862').use(GLOW).rot(180, 0, 0).move(0, 0, -1.2))
for i in range(4):
    maul(weather(leaf(.12, .05, .015, .01, seg=4, curve=.2), 'bronze', i).rot(180, 0, 0).aim((0, -.07, -1.14), (0, -.05, 1), (0, -1, 0)).rot(0, 0, 90 * i))
maul(B([(0, .24), (.1, .24), (.118, .255), (.104, .27), (.104, .37), (.118, .385), (.1, .4), (0, .4)], 2))
maul(fret(.1055, 7, .062, .008, z=.32))
maul(B([(0, .6), (.105, .6), (.135, .62), (.112, .64), (.112, .76), (.15, .775), (.125, .8), (.165, .83), (.12, .87), (0, .87)], 4))
maul(fret(.1135, 7, .075, .009, '#7dffb0', GLOW, z=.70))
maul(rivets(.16, 12, .83, .013))
bell = lathe([(0, .82), (.13, .83), (.15, .95), (.2, 1.06), (.28, 1.14), (0, 1.15)], 16, sharp=30)
maul(weather(bell, 'umber', 5))
for i in range(8):  # acanthus: a curling leaf with side lobes
    big = i % 2 == 0
    L = .34 if big else .25
    lf = leaf(L, .1, .03, .022, tip=.5, seg=6, curve=.45)
    for j, (h, s) in enumerate(((.2, 1), (.42, .95), (.64, .75))):
        for q in (1, -1):
            lf = lf + leaf(L * .36 * s, .055 * s, .018, .012, tip=.45, seg=3, curve=.3).rot(0, 48 * q, 0).move(.012 * q, -.45 * L * h * h, L * h)
    weather(lf, 'sand' if big else 'umber', i).tint('#fff0c8', lambda v, n: .55 * smoothstep(v[:, 2], L * .55, L))
    maul(lf.use('stone', 35).aim((0, -.135 if big else -.15, .85), (0, -.06, 1), (0, -1, 0)).rot(0, 0, 45 * i))
th = np.linspace(0, 2 * np.pi * 1.8, 24)  # bronze scrolls on the corners
vol = tube(np.stack([.12 * np.exp(-.15 * th) * np.cos(th), 0 * th, .12 * np.exp(-.15 * th) * np.sin(th)], 1), .03 * np.exp(-.08 * th), sides=5, res=1, sharp=40)
maul(weather(vol.scale(1, 2.2, 1), 'bronze', 3).move(.31, 0, 1.12).rot(0, 0, 45), True)
maul(weather(ball((.028, .07, .028), 8, 5), 'bronze').move(.31, 0, 1.12).rot(0, 0, 45), True)
s = slab([(-.38, -.38), (0, -.33), (.38, -.38), (.33, 0), (.38, .38), (0, .33), (-.38, .38), (-.33, 0)], .13, .01, 'sand', 301, step=.1, cracks=2, back=True, strata=3)
maul(s.rot(-90, 0, 0).move(0, 0, 1.24))
for k in range(4):  # egg-and-dart under the bronze course
    for i in range(6):
        maul(weather(ball((.03, .022, .04), 5, 4, sharp=40), 'sand', i).move((i - 2.5) * .1, -.33, 1.36).rot(0, 0, 90 * k))
cb = hew(block((.6, .6, .42), 1, 0, 1, sharp=20).subdiv(2, True), 10, .2, 2, True)
maul(weather(cb, 'basalt', 7, cb.cut * .4).move(0, 0, 1.52))
rune = [[(-6, -3), (-6, 3), (-1, 3), (-1, -1.5), (-4, -1.5), (-4, 1), (-2.6, 1)], [(-6, -3), (6, -3), (6, 3), (1, 3), (1, -1.5), (4, -1.5), (4, 1), (2.6, 1)]]
for i in range(4):
    fc = slab([(-.27, -.16), (.27, -.16), (.27, .16), (-.27, .16)], .08, .01, 'basalt', 303 + i, step=.08, rough=.003, panel=.012, cracks=2, reach=.35, strata=2)
    maul(carve(fc, rune, .024, (0, 0), .036, fine=.5).move(0, -.305, 1.52).rot(0, 0, 90 * i))
for z, w in ((1.33, .7), (1.71, .72)):
    maul(weather(block((w, w, .09), 1, .02, 1, sharp=25).subdiv(1, True), 'bronze', 4).move(0, 0, z))
    ln = [[(x * .05 - .3, (y - 1.5) * .017) for x, y in KEYSTEP(3)[0][:-1]]]
    maul(strips(ln, .009, lambda x, y: (x, -w / 2 - .002, y), .5).paint('#46200a').use('stone').move(0, 0, z), True)
    for i in (-1, 1):
        maul(weather(crystal(.035, .035, 6, tip=.9, base=1), 'bronze').aim((i * w * .46, -w / 2, z), (0, -1, 0)), True)
for i in range(4):  # bronze corner straps, and battered stone between them
    maul(beam((.3, -.3, 1.36), (.3, -.3, 1.7), .1, .1, 1, .02, (1, -1, 0), 'bronze', i).rot(0, 0, 90 * i))
    for z in (1.42, 1.53, 1.64):
        maul(stud(.02).aim((.335, -.335, z), (1, -1, 0)).rot(0, 0, 90 * i))
s = slab([(-.33, -.33), (.33, -.33), (.33, .33), (-.33, .33)], .16, .06, 'sand', 305, step=.08, jag=.02, dens=.09, cracks=5, lit=3, staples=2, strata=4)
maul(s.rot(-90, 0, 0).move(0, 0, 1.82))

# ---------------------------------------------------------------- moss, vines, mushrooms, crystals

moss((1.0, -.16, 2.8), (.1, -.2, 1), .19, 7, 11, 'shoulder.L', True)
moss((1.3, .24, 2.62), (.8, .2, .7), .14, 7, 12, 'shoulder.L', True)
moss((1.38, -.2, 2.52), (.9, -.4, .5), .1, 6, 21, 'shoulder.L', True)
moss((.5, .3, 2.5), (.1, .5, 1), .17, 7, 13, 'chest', True)
moss((.2, .56, 1.95), (0, 1, .3), .12, 6, 14, 'chest')
moss((-.35, .5, 2.28), (-.3, 1, .4), .13, 7, 18, 'chest')
moss((.66, -.42, 2.16), (.4, -1, .3), .1, 7, 15, 'chest', True)
moss((-.3, -.5, 1.66), (-.2, -1, 0), .09, 6, 19, 'chest')
moss((1.95, .3, 2.34), (0, .8, .8), .11, 6, 16, 'arm2.L', True)
moss((1.7, -.2, 2.36), (0, -.5, 1), .09, 5, 20, 'arm2.L', True)
moss((.6, -.24, 1.12), (.5, -.8, .8), .1, 6, 17, 'leg1.L', True)
moss((.46, .1, 1.24), (.6, .6, .6), .1, 6, 22, 'hips', True)
for q in range(7):  # fetlock moss over the hooves
    a = math.radians(-160 + 140 * q / 6 if q < 7 else 0)
    b = blade(.13, .06).grad('#a8cc4a', '#3a5c1e').use('cloth')
    grow(b.aim((.58 + .17 * math.cos(a), .0 + .18 * math.sin(a), .19), (math.cos(a) * .8, math.sin(a) * .8, -1), (math.cos(a), math.sin(a), .5)), 'foot.L', True)
for i in range(9):  # tail tuft
    a = 2 * math.pi * i / 9
    b = blade(.2 + .05 * (i % 2), .07, 4).grad('#8db63a', '#35551a').use('cloth')
    grow(b.aim((.06 * math.cos(a), .8 + .06 * math.sin(a), .28), (math.cos(a) * .5, math.sin(a) * .5, -1), (math.cos(a), math.sin(a), .4)), 'tail5')
for b in ('strandA.L', 'strandB.L', 'strandC.L'):  # long moss that swings
    p, e = m.bones[b][:2]
    for i in range(5):
        x = (i - 2) * .04
        L = np.linalg.norm(e - p) * (1 - .13 * abs(i - 2.4))
        g = blade(L, .055, 4).grad('#a8cc4a', '#35551a').use('cloth')
        ax = (0, x, 0) if 'C' not in b else (x, 0, 0)
        grow(g.aim(p + np.array(ax), (.12 * (i - 2) * ('C' in b), .12 * (i - 2) * ('C' not in b), -1), (1, 0, 0) if 'C' not in b else (0, 1, 0)), b, True)
arm = ((1.5, 0, 2.12), (2.28, 0, 2.05))
wind = lambda x0, x1, a0, turns, r=.5, n=14: [(x, r * math.sin(t), 2.09 + r * math.cos(t)) for x, t in zip(np.linspace(x0, x1, n), np.linspace(a0, a0 + turns * 2 * math.pi, n))]
vine(wind(1.56, 2.2, .3, 1.4), 'arm2.L', .016, 9, 1, True, axis=arm)
vine(wind(1.12, 1.44, 1.2, 1.2, .45, 10), 'arm1.L', .014, 6, 3, True, axis=((1.0, 0, 2.18), (1.5, 0, 2.12)))
vine([(.7, .2, 2.75), (1.05, .45, 2.7), (1.35, .3, 2.6), (1.5, 0, 2.5), (1.4, -.35, 2.45), (1.2, -.5, 2.3)], 'shoulder.L', .016, 8, 4, True, axis=((.95, .02, 1.9), (.95, .02, 2.55)))
vine([(-.55, -.5, 2.15), (-.35, -.6, 1.95), (-.42, -.6, 1.7), (-.3, -.6, 1.5)], 'chest', .013, 6, 5, axis=((0, .1, 1.3), (0, .1, 2.4)))
vine([(.6, .6, 2.4), (.35, .7, 2.2), (.3, .7, 1.9), (.45, .6, 1.6)], 'chest', .016, 8, 6, axis=((0, .1, 1.3), (0, .1, 2.4)))
vine([(-.2, .7, 2.5), (-.5, .7, 2.2), (-.55, .6, 1.8), (-.3, .6, 1.6)], 'chest', .014, 5, 7, axis=((0, .1, 1.3), (0, .1, 2.4)))
vine([(.3, -.3, 1.1), (.6, -.45, 1.02), (.8, -.1, .95), (.7, .2, .88)], 'leg1.L', .013, 5, 8, True, axis=((.4, .05, 1.15), (.5, -.05, .75)))
mushrooms((1.22, -.3, 2.66), (.5, -.5, 1), .1, 4, 1, 'shoulder.L', True)
mushrooms((.72, .42, 2.5), (.2, .6, 1), .11, 4, 2, 'chest', True)
mushrooms((2.05, .2, 2.4), (0, .4, 1), .08, 3, 3, 'arm2.L', True)
mushrooms((-.2, .62, 1.72), (0, 1, .4), .08, 3, 4, 'chest')
shards((.98, .22, 2.76), (.15, .35, 1), .42, 6, 1, 'shoulder.L', True, 1)
shards((.24, .46, 2.5), (.25, .7, 1), .44, 6, 2, 'chest', True, 1)
shards((0, .42, 2.5), (0, .6, 1), .52, 5, 3, 'chest', glow=2)
shards((1.42, .3, 2.3), (1, .7, .35), .24, 4, 4, 'shoulder.L', True, 0)
shards((.6, .5, 1.95), (.6, 1, .3), .16, 4, 5, 'chest', True, 1)
shards((1.75, .2, 2.38), (-.2, .4, 1), .16, 4, 6, 'arm2.L', True, 1)
shards((.68, .0, .8), (1, .1, .4), .13, 3, 7, 'leg1.L', True, 1)
rubble((1.0, -.1, 2.68), (.1, -.1, 1), (.22, .25, .02), 8, .06, 4, 'shoulder.L', True)
rubble((1.55, .0, 2.3), (0, .3, 1), (.05, .2, .02), 5, .05, 5, 'arm2.L', True)
rubble((0, .3, 2.55), (0, .3, 1), (.3, .1, .02), 7, .055, 6, 'chest')

# ---------------------------------------------------------------- stance and tracks

# Fists and maul: where the right fist is, which way the maul's head points, its front, which way the elbows go.
# Hooves: x, y, height, heel lift, turn.
MAUL0 = (-.76, -.9, 1.23, -.92, -.1, .38, 0, -1, 0, 1, .55, -.6)
FL, FR = (.62, -.16, 0, 0, 14), (-.62, .22, 0, 0, -20)
m.stance({'hips': dict(loc=(0, .04, -.06), rot=(4, 0, 0)), 'spine': (4, 0, 0), 'chest': (5, 0, -9), 'neck': (0, 0, 7), 'head': (-11, 0, 11),
          **both('shoulder', 0, -3, -6)})
for q in '.L', '.R':
    m.ik('foot' + q, ('leg1' + q, 'leg2' + q, 'foot' + q))
m.ik('hand.R', ('arm1.R', 'arm2.R', 'hand.R'), follow='maul', at=(MX, MY, MZ))
m.ik('hand.L', ('arm1.L', 'arm2.L', 'hand.L'), follow='maul', at=(MX, MY, MZ - .75))
m.ik('hang', ('hang', 'hang', 'hang'))
m.hang = [dict(bones=[b], spring=.02, limit=38, thigh=.3) for b in ('tasA.L', 'tasA.R', 'tasB.L', 'tasB.R', 'tasC.L', 'tasC.R', 'tasF')]
m.hang += [dict(bones=['nosering'], limit=60), dict(bones=tail, spring=.004)]
m.hang += [dict(bones=[c[:-2] + q for c in chain]) for q in ('.L', '.R')]
m.hang += [dict(bones=[b + q]) for b in ('strandA', 'strandB', 'strandC') for q in ('.L', '.R')]
grip = lambda p, d, elbow=(1, .55, -.6), face=(0, -1, 0): (*p, *np.array(d) / np.linalg.norm(d), *face, *elbow)

HIT = 30
swing = {
    0: MAUL0,
    9: grip((-.98, -.66, 1.02), (-.95, .0, .12)),
    16: grip((-.5, -.8, 2.3), (-.72, .2, .72), (1, .3, -.2)),
    22: grip((.12, -.16, 3.28), (-.1, .72, .52), (1, -.1, .1)),
    25: grip((.12, -.12, 3.3), (-.06, .86, .36), (1, -.1, .1)),
    27: grip((.06, -1.0, 3.1), (.0, -.1, 1), (1, .0, .1)),
    28: grip((.0, -1.75, 2.45), (.0, -.75, .66), (1, .2, .1)),
    29: grip((.0, -2.0, 1.55), (.0, -.99, .05), (1, .3, .0)),
    30: grip((.0, -2.02, .93), (.0, -.93, -.34), (1, .4, .1)),
    32: grip((.0, -2.0, .98), (.0, -.93, -.35), (1, .4, .1)),
    42: grip((.0, -2.0, .95), (.0, -.93, -.35), (1, .4, .1)),
    52: grip((-.25, -1.35, 1.3), (-.35, -.9, .02), (1, .5, -.2)),
    62: grip((-.7, -.98, 1.28), (-.86, -.35, .3)),
    72: MAUL0,
}
m.tracks = {
    'idle': {'maul': {0: MAUL0, 22: grip((-.76, -.89, 1.265), (-.92, -.12, .42)), 46: grip((-.75, -.89, 1.29), (-.93, -.14, .4)),
                      66: grip((-.77, -.91, 1.215), (-.92, -.09, .36)), 84: MAUL0},
             'foot.L': {0: FL}, 'foot.R': {0: FR}},
    'attack': {'maul': swing,
               'foot.L': {0: FL, 17: FL, 23: (.62, -.45, .3, -8, 12), 26: (.63, -.86, .16, -8, 11), 28: (.64, -1.12, 0, 0, 10), 49: (.64, -1.12, 0, 0, 10), 56: (.63, -.6, .16, 12, 12), 62: FL, 72: FL},
               'foot.R': {0: FR, 21: FR, 25: (-.62, .02, .1, 26, -20), 28: (-.64, -.34, 0, 22, -20), 31: (-.64, -.34, 0, 18, -20), 42: (-.64, -.34, 0, 14, -20),
                          49: (-.63, -.02, .12, 8, -20), 54: FR, 72: FR}},
    'defend': {'maul': {0: MAUL0, 6: grip((-.66, -.98, 1.5), (-.95, -.05, .3)),
                        12: grip((-.42, -1.12, 1.62), (-1, -.04, .1), (.8, .25, -1)), 27: grip((-.42, -1.12, 1.6), (-1, -.04, .1), (.8, .25, -1)),
                        30: grip((-.42, -.88, 1.56), (-1, .06, .16), (.9, .4, -1)), 38: grip((-.42, -1.08, 1.63), (-1, -.04, .1), (.8, .25, -1)),
                        48: grip((-.42, -1.1, 1.61), (-1, -.04, .1), (.8, .25, -1)), 56: grip((-.7, -.98, 1.45), (-.94, -.08, .3)), 64: MAUL0},
               'foot.L': {0: FL},
               'foot.R': {0: FR, 5: (-.66, .1, .34, -6, -22), 9: (-.7, .2, 0, 0, -24), 50: (-.7, .2, 0, 0, -24), 55: (-.65, .22, .1, 6, -22), 59: FR, 64: FR}}}


# ---------------------------------------------------------------- effects

def fx_bone(name, at, up=(0, 0, 1), parent='root'):
    return m.bone('fx_' + name, at, np.asarray(at, float) + np.asarray(up) * .3, parent)


def show(keys, bone, *rows):
    """rows: (frame, scale, loc, rot); scale 0 is hidden, a tuple is (across, up, deep)."""
    for f, sc, *r in rows:
        loc, rot = (list(r) + [(0, 0, 0)] * 2)[:2]
        keys.setdefault(f, {})['fx_' + bone] = dict(scale=forge.HIDDEN if np.isscalar(sc) and sc == 0 else sc, loc=loc, rot=rot)


def fxadd(g, bone, col=None, alpha=None):
    if col:
        g.paint(col, alpha)
    for q in (g if isinstance(g, Set) else [g]):
        m.add(q, 'fx_' + bone, fx=True)


IMP = np.array((0, -3.42, 0))

# Runes on the chest blaze: a paler copy of the lines that lies just inside the stone until it is scaled up.
g = GLINT[0].move(0, -.012, 0)
fxadd(g, 'rune', '#f2fff6')
halo = lathe([(0, 0), (.22, 0), (.42, 0), (.62, 0)], 20)
halo = Geo(halo.v, halo.f, mat='fx').paint('#6dffa8')
halo.col[:, 3] = .42 * (1 - np.clip(np.hypot(halo.v[:, 0], halo.v[:, 1]) / .6, 0, 1)) ** 1.5
fxadd(halo.rot(90, 0, 0).move(0, -.66, 1.79), 'rune')

# The path of the maul's head as a ribbon of light, in three lengths that light up one after another.
fr = sorted(swing)
hp_ = []
for t in np.linspace(25.2, 29.9, 25):
    k = pchip(t, fr, [swing[q] for q in fr])
    d = np.array(k[3:6]) / np.linalg.norm(k[3:6])
    hp_.append((np.array(k[:3]) + d * 1.1, np.array(k[:3]) + d * 1.95, (t - 25.2) / 4.7))
for part in range(3):
    seg = hp_[part * 8:part * 8 + 9]
    n = len(seg)
    fx_bone(f'swing{part}', seg[-1][1] if part < 2 else IMP + (0, .1, .3))
    fade = np.array([q[2] for q in seg]) ** 1.6
    for x0, x1 in ((-.34, -.42), (.34, .42)):
        v = [p for a, b, _ in seg for p in (a + (x0, 0, 0), a * .4 + b * .6 + (x0, 0, 0), b + (x1, 0, 0))]
        g = Geo(v, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in (0, 1)], mat='fx').paint('#7dffb0')
        g.col[:, 3] = np.repeat(fade, 3) * np.tile((0, .45, .9), n)
        fxadd(g, f'swing{part}')
    v = [b + np.array((x, 0, 0)) for a, b, _ in seg for x in (-.42, -.2, .2, .42)]
    g = Geo(v, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n - 1) for j in range(3)], mat='fx').paint('#e6fff0')
    g.col[:, 3] = np.repeat(fade, 4) * np.tile((.9, .35, .35, .9), n)
    fxadd(g, f'swing{part}')


def zigzag(a, ang, L, rs, n=7, wob=.35):
    p, out = np.array(a, float), []
    for i in range(n + 1):
        out.append(tuple(p))
        t = ang + rs.uniform(-wob, wob) * 2
        p = p + np.array((math.cos(t), math.sin(t))) * L / n
    return out


# Broken ground, lit from below. Lines are drawn in (x, y) on the floor.
fx_bone('crack', IMP + (0, 0, -.02))
rs = np.random.RandomState(3)
lines = [zigzag(IMP[:2], a, L, rs, 6) for a, L in ((.2, 1.1), (.9, .8), (1.9, .9), (2.7, 1.2), (3.5, 1.3), (5.9, 1.4))]
lines += [zigzag(IMP[:2], -math.pi / 2, 3.9, rs, 12, .3), zigzag(IMP[:2] + (.1, -.8), -1.0, 1.4, rs, 6), zigzag(IMP[:2] + (-.1, -1.7), -2.2, 1.5, rs, 6),
          zigzag(IMP[:2] + (0, -2.6), -.8, 1.0, rs, 5)]
for w, z, c, al in ((.26, .012, '#1a0d14', .8), (.13, .02, '#1fd675', .95), (.055, .028, '#eafff2', 1)):
    g = strips(lines, w, lambda x, y: (x, y, z), .3, .25).use('fx')
    g.paint(c, al)
    fxadd(g, 'crack')

# Shock rings: low walls of light and dust, opened outwards.
for i, (R, h, c0, c1, lean) in enumerate(((1.5, .55, '#5dff9b', '#eafff2', .3), (2.1, .3, '#fff0c8', '#7dffb0', .12), (1.1, .9, '#d9a964', '#f7dca0', .5))):
    b = fx_bone(f'ring{i}', IMP + (0, 0, .02))
    n = 40
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    hh = h * (1 + .35 * np.sin(a * 9 + i) * np.sin(a * 5))
    v = np.vstack([np.stack([(R + lean * k * k) * np.cos(a), (R + lean * k * k) * np.sin(a), hh * k], 1) for k in (0, .35, 1)]) + IMP
    g = Geo(v, [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in (0, 1) for k in range(n)], mat='fx')
    g.grad(c1, c0, 'z')
    g.col[:, 3] = np.repeat((.95, .5, 0), n)
    fxadd(g, f'ring{i}')
# Flash: a star of light where the maul lands.
fx_bone('flash', IMP + (0, 0, .25))
for i in range(13):
    a = 2 * math.pi * i / 13 + .2
    L = (1.5 if i % 2 else .9)
    g = leaf(L, .26, .02, .02, tip=.25, seg=5).use('fx').grad('#ffffff', '#5dff9b', a0=1, a1=.1)
    fxadd(g.aim(IMP + (0, 0, .25), (math.cos(a), .35 * math.sin(a), abs(math.sin(a)) * .9 + .1), (0, -.6, .8)), 'flash')

# Rock spikes, one bone each, bursting up one after another towards the rival.
SPK = [(-.28, -3.95, .75), (.34, -4.3, .95), (-.3, -4.72, 1.1), (.28, -5.12, 1.3), (-.34, -5.5, 1.2), (.3, -5.95, 1.6), (-.25, -6.4, 1.75), (.12, -6.95, 2.3)]


def spike(name, x, y, h, seed, n=7):
    rs = np.random.RandomState(seed)
    fx_bone(name, (x, y, -.12))
    for i in range(n):
        a = 2.4 * i + seed
        big = i == 0
        L = h * (1 if big else rs.uniform(.35, .7))
        r = L * (.17 if big else .2)
        g = crystal(r, L * 1.1, 6 if i < 3 else 5, tip=.55, base=1.15, seed=seed * 9 + i)
        lit = i == n - 1
        if lit:
            g.grad('#12a862', '#a8ffcd').use(GLOW)
        else:
            pal = PAL[('sand', 'umber', 'basalt')[i % 3]]
            g.grad(pal[0], pal[3], lo=0, hi=L).tint(pal[0], lambda v, nn: .4 * (np.sin(v[:, 2] * 22 + i) > .2)).use('stone')
        d = (math.cos(a) * .5 * (not big), -.28 + math.sin(a) * .5 * (not big), 1)
        fxadd(g.aim((x + math.cos(a) * h * .16 * (not big), y + math.sin(a) * h * .16 * (not big), -.1), d), name)
    for i in range(6):
        a = 2 * math.pi * i / 6 + seed
        s = h * rs.uniform(.06, .12)
        fxadd(rock((s, s, s * .7), seed * 7 + i, ('umber', 'sand', 'basalt')[i % 3], 6, 4, 5).move(x + math.cos(a) * h * .36, y + math.sin(a) * h * .36, .02), name)


for i, (x, y, h) in enumerate(SPK):
    spike(f'spike{i}', x, y, h, i + 1)


def puffs(name, at, r, n, seed, col=('#94683c', '#f3d6a4'), spread=1.0):
    rs = np.random.RandomState(seed)
    fx_bone(name, at)
    for i in range(n):
        s = r * rs.uniform(.55, 1.1)
        g = ball((s, s, s * .85), 8, 5).displace(s * .5, 1.4 / s, seed + i).use('fx').grad(*col).tint('#fff8e6', lambda v, n: .7 * smoothstep(n[:, 2] - .5 * n[:, 0], .75, 1.1))
        g.col[:, 3] = .86
        fxadd(g.move(*(np.array(at) + rs.uniform(-1, 1, 3) * (r * spread, r * spread, r * .35))), name)


DUST = [(1, 0), (-1, 0), (.75, .7), (-.75, .7), (.8, -.7), (-.8, -.7)]
for i, (x, y) in enumerate(DUST):
    puffs(f'dust{i}', IMP + (x * .7, y * .7, .22), .32, 4, 20 + i)
puffs('dust6', (0, -5.2, .2), .3, 5, 31, spread=2.2)
puffs('dust7', (0, -6.8, .25), .36, 5, 32, spread=2.0)


def chips(name, at, size, n, seed):
    rs = np.random.RandomState(seed)
    fx_bone(name, at)
    for i in range(n):
        s = size * rs.uniform(.5, 1.2)
        fxadd(rock((s, s * .8, s * .65), seed * 5 + i, ('sand', 'umber', 'basalt')[i % 3], 6, 4, 7, .4).move(*(np.array(at) + rs.uniform(-1, 1, 3) * size * 3)), name)


CHIP = [(1.3, .5, 1.5), (-1.4, .4, 1.7), (.7, -1.2, 2.1), (-.6, -1.4, 1.9), (.2, 1.1, 1.4), (1.7, -.6, 1.0)]
for i in range(len(CHIP)):
    chips(f'chip{i}', IMP + (.2 * CHIP[i][0], .2 * CHIP[i][1], .1), .1, 5, 40 + i)

# The guard: three leaves of an old labyrinth wall.
WY = -2.0


def wall(name, x, w, h, ang, seed, top):
    fx_bone(name, (x, WY + .12 * (ang != 0), -.05))
    pts = [(-w / 2, 0), (w / 2, 0)] + [(q * w / 2, z * h) for q, z in top]
    s = slab([(x, min(z, h * .84)) for x, z in pts], .3, .02, 'sand', seed, step=.13, jag=.02, rough=.006, bev=.03, dens=.2, cracks=5, lit=1, reach=.5, strata=4, back=True, panel=0, staples=2)
    P = Set(s)
    pn = slab([(-w * .4, .24), (w * .4, .24), (w * .4, h * .74), (-w * .4, h * .74)], .08, .0, 'basalt', seed + 1, step=.13, jag=.008, rough=.002, dens=.3, cracks=2, reach=.2, strata=1)
    carve(pn, LABYRINTH, .032, (0, h * .49), min(w * .4, h * .25) / 4.7, fine=1)
    P += [q.move(0, -.17, 0) for q in pn]
    for z, t in ((.1, .2), (h * .8, .1)):  # courses above and below the panel
        P.append(stone((-w * .53, -.03, z), (w * .53, -.03, z), t, .4, 1, (0, -1, 0), 'umber', seed + 3, 12, .3, 1))
    for q in (-1, 1):
        P.append(stone((q * w * .45, -.12, .2), (q * w * .45, -.12, h * .77), .11, .18, .95, (0, -1, 0), 'sand', seed + 5 + q, 10, .3, 1))
        for z in (.34, h * .66):
            P.append(beam((q * w * .45, -.225, z - .05), (q * w * .45, -.225, z + .05), .15, .03, 1, 0, pal='bronze'))
            P.append(stud(.028).aim((q * w * .45, -.24, z), (0, -1, 0)))
    rs = np.random.RandomState(seed)
    n = int(round(w / .2))
    for i in range(n):  # what is left of the top course
        x0, hh = (i + .5) / n * w * .98 - w * .49, h * np.interp((i + .5) / n * 2 - 1, [q for q, _ in top[::-1]], [z for _, z in top[::-1]]) + rs.uniform(-.03, .07)
        P.append(stone((x0, rs.uniform(-.03, .03), h * .8), (x0 + rs.uniform(-.015, .015), 0, hh), w / n * .93, .29, rs.uniform(.75, .95), (0, -1, 0), ('sand', 'umber', 'sand', 'basalt')[(i + seed) % 4], seed + i * 3, 9, .5, 1))
    for i in range(9):  # moss hanging from the broken top, rubble at the foot
        b = blade(rs.uniform(.16, .42), .06, 4).grad('#a8cc4a', '#3a5c1e').use('cloth')
        P.append(b.aim((rs.uniform(-.45, .45) * w, -.24, h * .84), (rs.uniform(-.1, .1), -.1, -1)))
        r = rs.uniform(.05, .11)
        P.append(rock((r, r, r * .8), seed + i, ('umber', 'sand', 'basalt')[i % 3], 6, 4, 6).move(rs.uniform(-.55, .55) * w, -.24 - r * .5, r * .5))
    for i in range(4):
        r = rs.uniform(.1, .16)
        g = ball((r, r * .8, r * .4), 8, 5).displace(r * .5, 9, i).grad('#4d7a1f', '#c3e060').use('cloth')
        P.append(g.move((i - 1.5) * w * .26, -.06, h * .88))
    for g in P:
        fxadd(g.rot(0, 0, ang).move(x, WY + .12 * (ang != 0), -.04), name)


wall('wallC', 0, 1.2, 1.42, 0, 401, [(1, .86), (.7, .92), (.55, 1.04), (.2, 1.0), (.05, .9), (-.3, .94), (-.5, 1.08), (-.8, 1.05), (-1, .9)])
wall('wallL', 1.08, .86, 1.16, 24, 402, [(1, .84), (.6, .88), (.45, 1.02), (0, 1.06), (-.3, .94), (-.7, 1.05), (-1, 1.0)])
wall('wallR', -1.08, .86, 1.22, -24, 403, [(1, 1.0), (.6, 1.04), (.3, .92), (-.1, .96), (-.5, 1.06), (-.8, .9), (-1, .82)])
puffs('wdust0', (.8, WY - .3, .15), .26, 4, 50, spread=2.4)
puffs('wdust1', (-.8, WY - .3, .15), .26, 4, 51, spread=2.4)
puffs('stamp', (-.7, -.1, .1), .17, 5, 52, spread=2)
for i, (x, z) in enumerate(((.35, 1.1), (-.4, 1.2), (.75, .8), (-.8, .9))):
    chips(f'wchip{i}', (x, WY - .3, z), .06, 5, 60 + i)
fx_bone('wflash', (.05, WY - .32, .95), (0, -1, 0))
for i in range(12):
    a = 2 * math.pi * i / 12 + .15
    g = leaf(.95 if i % 2 else .55, .17, .02, .02, tip=.25, seg=5).use('fx').grad('#ffffff', '#5dff9b', a0=1, a1=.1)
    fxadd(g.aim((.05, WY - .34, .95), (math.cos(a), -.18, math.sin(a)), (0, -1, 0)), 'wflash')
for i, (R, w) in enumerate(((.55, .09), (.85, .05))):
    fx_bone(f'wring{i}', (.05, WY - .36 - .05 * i, .95), (0, -1, 0))
    a = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    v = np.vstack([np.stack([q * np.cos(a), q * np.sin(a), 0 * a], 1) for q in (R - w * 3, R - w, R, R + w * .3)])
    g = Geo(v, [(j * 36 + q, j * 36 + (q + 1) % 36, (j + 1) * 36 + (q + 1) % 36, (j + 1) * 36 + q) for j in range(3) for q in range(36)], mat='fx').paint('#5dff9b')
    g.col[72:108, :3] = rgb('#f2fff6')
    g.col[:, 3] = np.repeat((0, .35, 1, 0), 36)
    fxadd(g.rot(90, 0, 0).move(.05, WY - .36 - .05 * i, .95), f'wring{i}')
MOTE = [(.98, .3, 3.0), (-.9, .2, 2.95), (.1, .5, 2.9), (.5, -.75, 1.7)]
for i, p in enumerate(MOTE):
    fx_bone(f'mote{i}', p)
    for j, d in enumerate(((0, 0, 0), (.12, .05, .1), (-.09, -.06, .17))):
        fxadd(crystal(.028, .11 - .02 * j, 4, tip=.5, base=.1, seed=j).grad('#2fe08a', '#d9ffe8').use('fx').move(*(np.array(p) + d)), f'mote{i}')

# ---------------------------------------------------------------- clips

# Idle: a slow heavy breath, weight from hoof to hoof, light running through the runes as the chest fills.
k = {
    20: {'hips': dict(loc=(.03, 0, .015), rot=(0, -1, 0)), 'spine': (-1.5, 0, 0), 'chest': (-3.5, 0, 0), **both('shoulder', 0, -4, 3), 'head': (2, 0, -4)},
    44: {'hips': dict(loc=(.05, -.01, .02), rot=(-.5, -2, 1)), 'spine': (-2, 1, 0), 'chest': (-5, 1, 1), **both('shoulder', 0, -7, 4), 'neck': (2, 0, 0), 'head': (4, 3, -8), 'jaw': (0, 0, 0)},
    52: {'jaw': (9, 0, 0), 'chest': (-3, 1, 1), 'head': (0, 2, -7)},
    66: {'hips': dict(loc=(-.03, .01, -.025), rot=(1, 1, 0)), 'spine': (1.5, 0, 0), 'chest': (2.5, 0, 0), **both('shoulder', 0, 3, -2), 'head': (-1, -1, 2), 'jaw': (2, 0, 0)},
}
for f, a in ((30, 0), (33, 22), (36, -6), (39, 12), (43, 0)):
    k.setdefault(f, {}).update({'ear.L': (0, a * .5, a), 'ear.R': (0, -a * .3, -a * .6)})
show(k, 'rune', (12, 0), (26, .6), (40, 1), (52, 1), (66, .5), (74, 0))
for i in range(4):
    f = 6 + 13 * i
    show(k, f'mote{i}', (f, 0), (f + 8, 1, (0, 0, .12)), (f + 20, .8, (.05, .02, .42), (0, 0, 90)), (f + 30, 0, (.02, .05, .7), (0, 0, 180)))
m.clip('idle', 84, k, loop=True)

# Attack: sink, heave the maul over with an arched back, hop in and break the ground.
k = {
    9: {'hips': dict(loc=(-.1, .1, -.17), rot=(6, 0, -12)), 'spine': (6, 0, -6), 'chest': (6, 0, -10), 'head': (-10, 0, 20), **both('shoulder', 0, 5, -5), 'jaw': (0, 0, 0)},
    16: {'hips': dict(loc=(-.02, .12, .02), rot=(-6, 0, -4)), 'spine': (-6, 0, -2), 'chest': (-10, 0, 2), 'head': (2, 0, 4), **both('shoulder', 0, -18, 0)},
    22: {'hips': dict(loc=(0, .1, .1), rot=(-14, 0, 2)), 'spine': (-12, 0, 2), 'chest': (-18, 0, 8), 'neck': (-4, 0, -4), 'head': (14, 0, -8), **both('shoulder', 0, -34, -14), 'jaw': (26, 0, 0)},
    25: {'hips': dict(loc=(0, -.1, .14), rot=(-13, 0, 2)), 'spine': (-12, 0, 2), 'chest': (-20, 0, 9), 'neck': (-4, 0, -4), 'head': (16, 0, -9), **both('shoulder', 0, -34, -16), 'jaw': (30, 0, 0)},
    30: {'hips': dict(loc=(0, -.78, -.3), rot=(20, 0, 0)), 'spine': (14, 0, 0), 'chest': (20, 0, 9), 'neck': (-6, 0, -5), 'head': (-24, 0, -9), **both('shoulder', 0, 4, -26), 'jaw': (22, 0, 0)},
    31: {'hips': dict(loc=(0, -.8, -.36), rot=(23, 0, 0)), 'spine': (15, 0, 0), 'chest': (22, 0, 9), 'neck': (-2, 0, -5), 'head': (-20, 0, -9), **both('shoulder', 0, 8, -26), 'jaw': (14, 0, 0)},
    34: {'hips': dict(loc=(0, -.78, -.28), rot=(19, 0, 0)), 'spine': (13, 0, 0), 'chest': (18, 0, 9), 'neck': (-8, 0, -5), 'head': (-28, 0, -9), **both('shoulder', 0, 2, -26), 'jaw': (24, 0, 0)},
    42: {'hips': dict(loc=(0, -.76, -.3), rot=(20, 0, 0)), 'spine': (13, 0, 0), 'chest': (18, 0, 9), 'neck': (-7, 0, -5), 'head': (-26, 0, -9), **both('shoulder', 0, 2, -26), 'jaw': (12, 0, 0)},
    52: {'hips': dict(loc=(-.04, -.38, -.16), rot=(9, 0, -4)), 'spine': (5, 0, -2), 'chest': (7, 0, 2), 'neck': (-2, 0, -2), 'head': (-10, 0, 2), **both('shoulder', 0, 3, -10), 'jaw': (3, 0, 0)},
    62: {'hips': dict(loc=(0, .02, -.08), rot=(2, 0, 1)), 'spine': (2, 0, 0), 'chest': (3, 0, 0), 'neck': (0, 0, 0), 'head': (-3, 0, 0), **both('shoulder', 0, 3, 0), 'jaw': (0, 0, 0)},
}
for f, a in ((9, -10), (22, 26), (30, -20), (33, 8), (42, 4), (56, 0)):
    k.setdefault(f, {}).update(both('ear', 0, 0, a))
show(k, 'rune', (10, 0), (20, 1), (32, 1), (44, 1), (54, 0))
for i, (f0, f1) in enumerate(((26, 30), (27, 31), (28, 31))):
    show(k, f'swing{i}', (f0, 0), (f0 + 1, 1), (f1, 1), (f1 + 3, 0))
show(k, 'flash', (29, 0), (30, .9), (31, 1.25), (33, .7), (35, 0))
show(k, 'crack', (29, 0), (31, .5), (36, 1), (54, 1), (62, 0))
show(k, 'ring0', (29, 0), (30, (.25, .8, .25)), (33, (.85, 1, .85)), (38, (1.35, .45, 1.35)), (42, (1.5, .01, 1.5)), (43, 0))
show(k, 'ring1', (31, 0), (32, (.3, .8, .3)), (36, (.9, 1, .9)), (42, (1.4, .4, 1.4)), (46, (1.55, .01, 1.55)), (47, 0))
show(k, 'ring2', (30, 0), (31, (.3, .6, .3)), (35, (.9, 1, .9)), (41, (1.3, .5, 1.3)), (46, (1.45, .01, 1.45)), (47, 0))
for i in range(len(SPK)):
    f = HIT + 1 + i
    show(k, f'spike{i}', (f - 1, 0), (f, (.7, .3, .7)), (f + 2, (1.05, 1.18, 1.05)), (f + 4, 1), (50 + i, 1), (56 + i, (.9, .06, .9)), (57 + i, 0))
for i, (x, y) in enumerate(DUST):
    show(k, f'dust{i}', (29, 0), (32, .9, (x * .35, y * .35, .05)), (38, 1.25, (x * .9, y * .9, .2)), (48, .8, (x * 1.25, y * 1.25, .4)), (56, 0, (x * 1.35, y * 1.35, .5)))
show(k, 'dust6', (33, 0), (37, 1), (44, 1.2, (0, 0, .15)), (54, 0, (0, 0, .4)))
show(k, 'dust7', (37, 0), (41, 1), (48, 1.25, (0, 0, .15)), (58, 0, (0, 0, .4)))
for i, (x, y, h) in enumerate(CHIP):
    T = 13 + 2 * (i % 3)
    show(k, f'chip{i}', (29, 0), (30, .6), *[(30 + T * q // 4, 1, (x * q / 4, y * q / 4, h * 4 * (q / 4) * (1 - q / 4)), (110 * q, 70 * q * (-1) ** i, 0)) for q in (1, 2, 3, 4)],
         (34 + T, 1, (x * 1.1, y * 1.1, 0), (460, 280 * (-1) ** i, 0)), (42 + T, 0, (x * 1.1, y * 1.1, -.05), (460, 280 * (-1) ** i, 0)))
m.clip('attack', 72, k, hit=HIT)

# Defend: stamp, the wall answers, brace the maul as a bar behind it, ride out the blow.
low = {'hips': dict(loc=(0, .1, -.24), rot=(6, 0, 0)), 'spine': (5, 0, 0), 'chest': (6, 0, 9), 'neck': (0, 0, -7), 'head': (-9, 0, -8), **both('shoulder', 0, -8, -16), 'jaw': (0, 0, 0)}
k = {
    5: {'hips': dict(loc=(.09, .04, .05), rot=(-4, 4, 0)), 'spine': (-4, 0, 0), 'chest': (-5, 0, 4), 'head': (4, 0, -5), **both('shoulder', 0, -10, 0)},
    9: {**low, 'hips': dict(loc=(0, .06, -.27), rot=(9, 0, 0)), 'head': (0, 0, -11), 'jaw': (14, 0, 0)},
    13: {**low},
    27: {**low, 'hips': dict(loc=(0, .08, -.25), rot=(7, 0, 0))},
    29: {**low, 'hips': dict(loc=(0, .24, -.3), rot=(-3, 0, 3)), 'spine': (-4, 0, 2), 'chest': (-4, 0, 11), 'head': (10, 4, -11), 'jaw': (10, 0, 0)},
    32: {**low, 'hips': dict(loc=(0, .27, -.3), rot=(0, 0, 2)), 'spine': (0, 0, 1), 'chest': (0, 0, 10), 'head': (2, 2, -11), 'jaw': (6, 0, 0)},
    39: {**low, 'hips': dict(loc=(0, .08, -.23), rot=(7, 0, 0)), 'chest': (8, 0, 9), 'head': (-9, 0, -11), 'jaw': (12, 0, 0)},
    48: {**low},
    56: {'hips': dict(loc=(0, .04, -.08), rot=(2, 0, 0)), 'spine': (1, 0, 0), 'chest': (1, 0, 2), 'neck': (0, 0, -1), 'head': (-2, 0, -2), **both('shoulder', 0, -2, -3)},
}
for f, a in ((9, -20), (14, -26), (29, -34), (33, -20), (48, -24), (58, 0)):
    k.setdefault(f, {}).update(both('ear', 0, 0, a))
show(k, 'rune', (6, 0), (12, 1), (48, 1), (56, 0))
show(k, 'stamp', (8, 0), (10, .8), (14, (1.5, 1, 1.5), (0, 0, .05)), (22, 0, (0, 0, .15)))
for i, (b, x) in enumerate((('wallC', 0), ('wallL', .04), ('wallR', -.04))):
    f = 9 + i
    j = 1 if i == 0 else .6
    show(k, b, (f, 0), (f + 1, (.92, .05, .92)), (f + 4, (1, 1.07, 1)), (f + 6, 1), (27, 1), (29, 1, (x, .16 * j, 0), (-8 * j, 0, 3 * (i == 1) - 3 * (i == 2))),
         (31, 1, (x, .05 * j, 0), (2, 0, 0)), (34, 1, (x, .08 * j, 0), (-2 * j, 0, 0)), (48 + i, 1, (x, .08 * j, 0), (-2 * j, 0, 0)), (55 + i, (.94, .05, .94)), (56 + i, 0))
for i in (0, 1):
    s = 1 - 2 * i
    show(k, f'wdust{i}', (9, 0), (13, 1), (18, 1.25, (.2 * s, -.1, .1)), (27, 0, (.3 * s, -.15, .3)))
    show(k, f'wring{i}', (27 + i, 0), (28 + i, .3), (32 + 2 * i, 1.3), (37 + 2 * i, (1.75, .01, 1.75)), (38 + 2 * i, 0))
show(k, 'wflash', (27, 0), (28, 1), (30, 1.2), (34, 0))
for i, (x, y, h) in enumerate(((.5, -.9, .5), (-.6, -1.0, .6), (1.0, -.6, .35), (-1.1, -.6, .4))):
    z0 = (1.1, 1.2, .8, .9)[i]
    fall = [(q / 4, h * 4 * (q / 4) * (1 - q / 4) - (z0 - .06) * (q / 4) ** 2) for q in (1, 2, 3, 4)]
    show(k, f'wchip{i}', (27, 0), (28, .8), *[(28 + 4 * (n + 1), 1, (x * t, y * t, z), (100 * (n + 1), 60 * (n + 1), 0)) for n, (t, z) in enumerate(fall)],
         (48, 1, (x, y, fall[-1][1]), (400, 240, 0)), (54, 0, (x, y, fall[-1][1]), (400, 240, 0)))
m.clip('defend', 64, k, guard=(14, 48))

# The picture on the card: planted wide, maul drawn back over the shoulder, roaring at the viewer, the ground breaking.
m.tracks['card'] = {'maul': {0: MAUL0, 10: grip((-.74, -.92, 1.72), (-.62, -.02, .78), (1, .4, -.5)), 20: MAUL0},
                    'foot.L': {0: FL, 10: (.78, -.5, 0, 0, 16), 20: FL}, 'foot.R': {0: FR, 10: (-.74, .3, 0, 0, -24), 20: FR}}
k = {10: {'hips': dict(loc=(0, -.12, -.14), rot=(8, 0, 2)), 'spine': (4, 0, 2), 'chest': (2, 0, 8), 'neck': (0, 0, 2), 'head': (-16, 0, 4),
          **both('shoulder', 0, -6, -6), 'jaw': (27, 0, 0), **both('ear', 0, 0, -16)}}
show(k, 'rune', (9, 0), (10, .9))
show(k, 'crack', (9, 0), (10, .8, (.3, 2.6, 0)))
for i, (x, y, q) in enumerate(((-1.7, .5, .8), (1.2, .55, .7), (-1.75, .0, .55), (1.45, .1, .5), (.95, 1.1, .8), (-1.35, 1.0, .85))):
    if i < len(SPK):
        show(k, f'spike{i}', (9, 0), (10, q, (x - SPK[i][0], y - SPK[i][1], 0)))
m.card_keys = k

if __name__ == '__main__':
    n = {}
    for g in m.parts:
        q = g.w[1][0][:7].rstrip('0123456789') if g.fx else g.w[1][0].split('.')[0]
        n[q] = n.get(q, 0) + sum(len(f) - 2 for f in g.f)
    print('tris by bone', sorted(n.items(), key=lambda kv: -kv[1])[:40])
    m.finish(ao=.45, card=dict(clip='card', frame=10, yaw=24, pitch=-4, zoom=1.36))
