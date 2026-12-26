"""Gorrath, Labyrinth Colossus: a minotaur golem of polished sandstone and dark stone, set in gold.

The slabs are rigid, one bone each. Arms, legs and the maul are not posed joint by joint: each clip says where the
maul and the hooves are (TRACKS) and `Colossus` solves the limbs, so both fists stay closed round the shaft.
Tassets, nose ring and tail are a small hanging simulation.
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

forge.HIDDEN = 1e-7  # small enough that the viewer's ink line, which has a fixed width, collapses with the part
JADE, GLOW = '#5dff9b', 'glow:#5dff9b'
# dark, middle, light, worn edge
PAL = {
    'sand': ('#a5670e', '#e5ac30', '#fbd976', '#fff3c4'),  # honey-gold marble: the main colour of the Myth deck
    'umber': ('#5e3408', '#a8701e', '#d69c3c', '#f2cc80'),  # bronze-brown marble
    'basalt': ('#241406', '#4a2d10', '#74501f', '#b08a50'),  # dark bronze stone
    'bronze': ('#8a4a08', '#dd9312', '#ffcd45', '#fff2a8'),
    'bone': ('#c99a5c', '#f1dba6', '#fff3d6', '#ffffff'),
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
        if name.endswith('_body'):
            for g in parts:  # the arms rest inside the pauldrons: stand them aside while the shading is baked
                if g.w[0] == 'rigid' and g.w[1][0].split('.')[0] in ('arm1', 'arm2', 'hand', 'maul'):
                    g._p0()
                    g.v = g.v + (6 * np.sign(g.v[:, 0].mean()), 0, 0)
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

    def _make_actions(s):
        me = bpy.data.objects[s.slug + '_body'].data
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        co[:, 0] -= 6 * np.sign(co[:, 0]) * (np.abs(co[:, 0]) > 4.4)  # back into place
        me.vertices.foreach_set('co', co.ravel())
        me.update()
        super()._make_actions()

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
        """Tassets and tail: points on strings, pulled by gravity and by the bone they hang from."""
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
            x = [D[b0, L] @ p for p in r]  # hanging still in the stance, where every clip ends
            old = list(x)
            for _ in range(160):
                x, old = step(x, old, D[b0, L], D[b0, L], L, L, .93)
            still = list(x)
            x = [D[b0, 0] @ p for p in r]
            old = list(x)
            for _ in range(160):
                x, old = step(x, old, D[b0, 0], D[b0, 0], 0, 0, .93)
            old = list(x)
            path = {0: list(x)}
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
# ---------------------------------------------------------------- polished stone and gold

class Set(list):
    """A slab with its trim and rune lines: placed and bent together."""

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


def weather(g, pal, seed=0, edge=None):
    """Even gradient from a dark foot to a light top, with light on the bevels (edge, 0 to 1 per point)."""
    dark, mid, light, worn = PAL[pal]
    z = g.v[:, 2]
    t = (z - z.min()) / max(np.ptp(z), 1e-6)
    g.col[:, :3] = np.where((t < .5)[:, None], mix(dark, mid, smoothstep(t, -.25, .5)), mix(mid, light, smoothstep(t, .5, 1)))
    if edge is not None:
        g.tint(worn, edge)
    g.surface('metal' if pal == 'bronze' else 'smooth')
    return g.use('metal' if pal == 'bronze' else 'stone')


def rounded(pts, r=.07, n=3, step=.12):
    """Outline with every corner turned into a curve, counter-clockwise."""
    p = np.asarray(pts, float)
    if np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]) < 0:
        p = p[::-1]
    q = []
    for i in range(len(p)):
        a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        d = min(r, .46 * min(la, lc))
        a, c = b + (a - b) / la * d, b + (c - b) / lc * d
        q += [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in np.linspace(0, 1, n + 1)]
    out = []
    for i in range(len(q)):
        a, b = q[i], q[(i + 1) % len(q)]
        k = max(1, int(math.ceil(np.linalg.norm(b - a) / step)))
        out += [a + (b - a) * j / k for j in range(k)]
    return np.array(out)


def slab(pts, t=.1, bulge=.035, pal='sand', r=.07, bev=.03, panel=0, trim=0, back=False):
    """Polished cushion of stone, outline [(x, z)...], front towards -Y: round corners, a round bevel and a domed face.
    `panel` sinks the middle inside an even border, `trim` lays a gold line of that width round it."""
    o = rounded(pts, r, 3 if r > .085 else 2, .16)
    c, h = (o.min(0) + o.max(0)) / 2, np.ptp(o, axis=0) / 2
    small = h.min()
    inset = lambda d: c + (o - c) * (1 - d / h)
    ly = lambda q, y: np.stack([q[:, 0], np.full(len(q), y), q[:, 1]], 1)
    bev = min(bev, t * .7, small * .5)
    R, e = [], []

    def put_ring(d, y, lit=0.0):
        R.append(ly(inset(d), y))
        e.append(np.full(len(o), lit))
    if back:
        R.append(np.array([[c[0], t / 2, c[1]]]))
        e.append(np.zeros(1))
        put_ring(small * .12, t / 2)
    put_ring(0, t / 2 - (.012 if back else 0))
    for k in (0, 45, 90):
        a = math.radians(k)
        put_ring(bev * (1 - math.cos(a)), -t / 2 + bev - bev * math.sin(a), .5 if k == 45 else .2)
    dome = lambda d: -t / 2 - bulge * (1 - (1 - (d - bev) / (small - bev)) ** 2)
    d0 = bev
    if panel:
        w = min(.045, small * .2)
        put_ring(bev + w, dome(bev + w), .25)
        put_ring(bev + w + panel * .6, dome(bev + w) + panel)
        d0 = bev + w + panel * .6
    for k in (.3, .65) if small > .13 else (.45,):
        d = d0 + (small - d0) * k
        put_ring(d, dome(d) + panel)
    R.append(np.array([[c[0], -t / 2 - bulge + panel, c[1]]]))
    e.append(np.zeros(1))
    g = forge._stitch(R, False, 42)
    if g.normals()[:, 1].mean() > 0:
        g.f = [q[::-1] for q in g.f]
    out = Set([weather(g, pal, 0, np.concatenate(e))])
    if trim:
        ln = inset(bev + min(.045, small * .2) * (.45 if panel else .8))
        carve(out, [np.vstack([ln, ln[:1]])], trim, col=PAL['bronze'][2], groove=False, lift=.005, fine=1, mat='metal')
    return out


def strips(lines, width, place, fine=.09, soft=0.0, arc=False):
    """Flat ribbons along polylines, each in one piece with rounded corners; place(x, z) puts a point on the surface."""
    v, f = [], []
    for ln in lines:
        p = np.asarray(ln, float)
        loop = len(p) > 3 and np.linalg.norm(p[0] - p[-1]) < 1e-6
        if loop:
            p = p[:-1]
        n, q = len(p), []
        for i in range(n):  # every corner becomes a short curve
            b = p[i]
            if not loop and i in (0, n - 1):
                e = p[1] if i == 0 else p[-2]
                q.append(b + (b - e) / np.linalg.norm(b - e) * width * .5)
                continue
            a, c = p[i - 1] - b, p[(i + 1) % n] - b
            la, lc = np.linalg.norm(a), np.linalg.norm(c)
            if a @ c / (la * lc) < -.9:
                q.append(b)
                continue
            d = min(soft or width * .8, .45 * la, .45 * lc)
            a, c = b + a / la * d, b + c / lc * d
            q += [a, (a + 2 * b + c) / 4, c] if arc else [a, c]
        o = []
        for i in range(len(q) - (not loop)):
            a, b = q[i], q[(i + 1) % len(q)]
            k = max(1, int(math.ceil(np.linalg.norm(b - a) / fine)))
            o += [a + (b - a) * h / k for h in range(k)]
        o = np.array(o if loop else o + [q[-1]])
        d = np.roll(o, -1, 0) - o
        if not loop:
            d[-1] = d[-2]
        d /= np.linalg.norm(d, axis=1)[:, None]
        e = np.roll(d, 1, 0)
        if not loop:
            e[0] = d[0]
        t = d + e
        t /= np.linalg.norm(t, axis=1)[:, None]
        w = width / 2 / np.maximum((t * d).sum(1), .6)
        m0, k = len(v), len(o)
        for x, y, h in zip(o, np.stack([-t[:, 1], t[:, 0]], 1), w):
            v += [place(*(x + y * h)), place(*(x - y * h))]
        f += [(m0 + 2 * i, m0 + 2 * i + 1, m0 + (2 * i + 3) % (2 * k), m0 + (2 * i + 2) % (2 * k)) for i in range(k if loop else k - 1)]
    return Geo(v, f, sharp=180)


def carve(target, lines, w=.026, at=(0, 0), k=1.0, col=JADE, fine=.08, groove=True, soft=0.0, lift=.007, plane=None, mat=GLOW):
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
        st.append(out(strips(lines, w * 2.0, on(lift), fine, soft or w * 1.2, True)).paint('#1a0d14').use('stone'))
        lift += .006
    st.append(out(strips(lines, w, on(lift), fine, soft or w * 1.2, True)).paint(col).use(mat))
    return st


def pad(w, d, h, r=.05, e=.03, taper=(1, 1), shear=0.0, n=3):
    """Cushion block centred on the origin: rounded corners seen from above (r), rounded top and bottom edges (e)."""
    r, e = min(r, .49 * w, .49 * d), min(e, .45 * h, .4 * w, .4 * d)
    a = np.linspace(0, np.pi / 2, n + 1)
    o = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        c = np.array((sx * (w / 2 - r), sy * (d / 2 - r)))
        o += [c + r * np.array((math.cos(t + q * math.pi / 2), math.sin(t + q * math.pi / 2))) for t in a]
        far = (d if q % 2 == 1 else w) / 2 - r  # a point in the middle of each long side
        if far > .06:
            o.append(np.array((0, sy * d / 2)) if q in (0, 2) else np.array((sx * w / 2, 0)))
    o = np.array(o)
    half = np.array((w / 2, d / 2))
    st = [(e + (min(w, d) / 2 - e) * .45, -h / 2)] * (n > 2) + [(e * (1 - math.sin(t)), -h / 2 + e * (1 - math.cos(t))) for t in np.radians((0, 30, 60, 90) if n > 2 else (0, 45, 90))]
    rows = st + [(q, -z) for q, z in st[::-1]]
    R = [np.array([[0, 0, -h / 2]])]
    for q, z in rows:
        R.append(np.column_stack([o * (1 - q / half), np.full(len(o), z)]))
    R.append(np.array([[0, 0, h / 2]]))
    g = forge._stitch(R, False, 60)
    k = g.v[:, 2] / h + .5
    g.v[:, 0] *= 1 + (taper[0] - 1) * k
    g.v[:, 1] = g.v[:, 1] * (1 + (taper[1] - 1) * k) + shear * k
    return g


def beam(a, b, w, h, taper=1.0, bevel=.02, face=(0, -1, 0), pal='sand', seg=1):
    """Bar with round edges from a to b, w across, h deep along `face`."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    g = pad(w, h, np.linalg.norm(b - a), bevel * 1.25, bevel, (taper, taper), n=2 if max(w, h) < .3 else 3)
    return weather(g, pal).aim((a + b) / 2, b - a, face)


def stone(a, b, w, h, taper=1.0, face=(0, -1, 0), pal='sand', soft=.28, seg=2):
    """Pebble-smooth block from a to b."""
    return beam(a, b, w, h, taper, soft * min(w, h), face, pal, seg)


def petal(L, w, t, pal, curve=0.0, sides=8, res=2):
    """Plump leaf along +Z with a soft point, front to -Y; curve bends the tip to the front."""
    z = np.array((0, .3, .65, 1)) * L
    g = tube(np.stack([0 * z, -curve * z * z / L, z], 1), [(w * .34, t * .7), (w * .5, t), (w * .4, t * .85), (0, 0)], sides=sides, res=res, up=(0, -1, 0), sharp=180)
    return weather(g, pal)


def rock(r, pal='basalt', seg=18, rings=10):
    return weather(ball(r, seg, rings), pal)


def band(path, r, sides=20, sharp=35, seed=0):
    """Gold sleeve round part of a curve."""
    return weather(tube(path, r, sides=sides, res=1, cap='flat', sharp=sharp), 'bronze')


def stud(r, seg=10):
    """Domed gold rivet growing along +Z."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    q = lambda k, z: np.stack([r * k * np.cos(a), r * k * np.sin(a), np.full(seg, z * r)], 1)
    return weather(forge._stitch([q(1, -.4), q(.92, .35), q(.6, .75), np.array([[0, 0, .95 * r]])], False, 60), 'bronze')


def rivets(R, n, z=0, r=.018, a0=0, squash=(1, 1)):
    """Ring of gold studs about Z."""
    out = None
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        q = stud(r, 8).aim((R * math.cos(a) * squash[0], R * math.sin(a) * squash[1], z), (math.cos(a), math.sin(a), 0))
        out = q if out is None else out + q
    return out


def fret(R, n, h, w=.012, col='#46200a', mat='stone', squash=(1, 1), z=0):
    """Meander engraved round a band of radius R about Z, n repeats, h tall."""
    ku, kz = 2 * math.pi * R / (4 * n), h / 3
    lines = [[(x * ku, (y - 1.5) * kz) for x, y in ln] for ln in KEYSTEP(n)]
    lines = [lines[0][:-1]]
    on = lambda x, y: ((R + .003) * math.cos(x / R) * squash[0], (R + .003) * math.sin(x / R) * squash[1], y + z)
    g = strips(lines, w, on, fine=max(.03, R * .2))
    if (g.normals()[:, :2] * g.v[:, :2]).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col).use(mat)


# ---------------------------------------------------------------- cut stones

_bvh = {}


def ground(bones):
    """Ray-cast tree of the parts already fixed to these bones."""
    bones = (bones,) if isinstance(bones, str) else tuple(bones)
    k = (bones, len(m.parts))
    if k not in _bvh:
        v, f = [], []
        for g in m.parts:
            if g.w[0] == 'rigid' and g.w[1][0] in bones or g.w[0] == 'skin':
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


def gem(h, r, sides=14, dark='#0c8a55', light='#c9ffe2', mat='gem', res=2):
    """Polished blade of stone or jade growing along +Z: a full foot, a long smooth taper, a soft point."""
    pr = spline([(r * .72, 0), (r, h * .24), (r * .84, h * .52), (r * .46, h * .79), (0, h)], res)
    pr[-1, 0] = 0
    return lathe(pr, sides, sharp=180).grad(dark, light).use(mat).surface('smooth')


def cabochon(r, rim=.3, h=.55, col=('#0a7a48', '#4bea98')):
    """Round polished jade in a gold setting, facing +Z."""
    a = np.linspace(0, np.pi / 2, 5)
    s = lathe([(r * math.cos(q) if q < 1.57 else 0, r * h * math.sin(q)) for q in a], 18).grad(*col).use('gem')
    b = ring(r * (1 + rim * .5), seg=22, section=[(-rim * r * .6, -r * .3), (rim * r * .7, -r * .3), (rim * r * .6, r * .1), (0, r * .24), (-rim * r * .6, r * .12)], sharp=35)
    return Set([weather(b, 'bronze'), s])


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
m.bone('leg1.L', HIP, KNEE, 'hips')
m.bone('leg2.L', KNEE, HOCK, 'leg1.L')
m.bone('foot.L', HOCK, (.58, .02, .1), 'leg2.L')
m.bone('tasA.L', (.33, -.4, 1.1), (.37, -.46, .66), 'hips')
m.bone('tasB.L', (.52, .0, 1.1), (.6, .0, .7), 'hips')
m.bone('tasC.L', (.26, .4, 1.1), (.3, .46, .68), 'hips')
m.mirror_bones()
m.bone('tasF', (0, -.5, 1.0), (0, -.53, .46), 'hips')
tail = m.chain('tail', [(0, .4, 1.14), (0, .6, 1.06), (0, .73, .9), (0, .79, .7), (0, .8, .5), (0, .8, .28)], 'hips')
MX, MY, MZ = -GRIP[0], GRIP[1], GRIP[2]
m.bone('fx_rune', (0, .1, 1.79), (0, .1, 2.0), 'chest')
m.bone('maul', (MX, MY, MZ), (MX, MY, MZ + 1.2), 'hand.R')

# ---------------------------------------------------------------- the dark core that joins the stones

parts = [tube([(0, .05, .95), (0, .05, 1.25), (0, .03, 1.6), (0, .04, 2.0), (0, .06, 2.34)],
              [(.36, .27), (.35, .27), (.5, .34), (.68, .4), (.46, .32)], sides=20),
         tube([(0, .02, 2.2), (0, -.2, 2.42), (0, -.5, 2.56)], [(.36, .28), (.27, .25), (.2, .2)], sides=16)]
for q in (1, -1):
    f = lambda p: (p[0] * q, p[1], p[2])
    parts += [tube([f((.5, .02, 2.18)), f(SHO), f(ELB)], [.34, .29, .2], sides=16),
              tube([f(ELB), f((1.9, 0, 2.08)), f(WRI)], [.2, .25, .19], sides=16),
              tube([f((.3, .06, 1.14)), f(KNEE)], [.27, .19], sides=16), tube([f(KNEE), f(HOCK)], [.18, .13], sides=16),
              tube([f(HOCK), f((.58, .02, .12))], [.13, .12], sides=16)]
core = fuse(parts, voxel=.04, smooth=8, tris=2200)
core.grad('#221407', '#4e3212').surface('smooth')
m.add(core, bones=['hips', 'spine', 'chest', 'neck', 'head'] + [b + q for q in ('.L', '.R') for b in (
    'shoulder', 'arm1', 'arm2', 'hand', 'leg1', 'leg2', 'foot')], power=6)

HORNS = [[(-2.7, 2.1), (-2.7, .2), (-1.1, -.7), (1.1, -.7), (2.7, .2), (2.7, 2.1)], [(0, -.7), (0, -2.5)], [(-1.2, .9), (1.2, .9)]]
GLINT = []


def put(bone, pts, at, up, face, bend=0, mirror=True, under=None, rune=None, bend2=0, **kw):
    """One slab on a bone. `under` lays a second, slightly wider one below it, as an even dark border."""
    face, up = V(*face).normalized(), V(*up)
    t = kw.get('t', .1)
    s = slab(pts, **kw)
    if rune:
        carve(s, *rune)
    q = np.asarray(pts, float)
    c, h = (q.min(0) + q.max(0)) / 2, np.ptp(q, axis=0) / 2
    low = slab(c + (q - c) * (1 + .028 / h), t * .8, .01, under, kw.get('r', .07) + .02) if under else Set()
    for k, st in enumerate((s, low)):
        if bend:
            st.bend_z(bend)
        if bend2:
            st.bend_x(bend2)
        st.aim(V(*at) - face * t * .5 * k, up, face).add(bone, mirror)
    if rune:
        GLINT.append(s[-1].copy())


# ---------------------------------------------------------------- torso

# The keystone: dark stone with the labyrinth in a sunk panel, framed in gold, between two great breast stones.
put('chest', [(-.43, .32), (-.14, .38), (.14, .38), (.43, .32), (.36, -.2), (.13, -.4), (-.13, -.4), (-.36, -.2)], (0, -.49, 1.79),
    (0, -.08, 1), (0, -1, 0), .95, False, rune=(LABYRINTH, .03, (0, .0), .056), t=.17, bulge=.04, pal='basalt', panel=.018, trim=.024)
put('chest', [(-.24, .22), (.18, .3), (.34, .12), (.28, -.2), (.02, -.29), (-.24, -.22)], (.53, -.38, 1.98), (-.05, 0, 1), (.42, -1, .12),
    .6, under='umber', t=.14, bulge=.07, pal='sand', r=.12, bev=.045)
put('chest', [(-.17, .16), (.2, .14), (.17, -.17), (-.12, -.19)], (.54, -.27, 1.62), (.25, 0, 1), (.75, -1, -.15), .5, t=.12, bulge=.04, pal='umber', r=.08)
put('chest', [(-.21, .24), (.19, .2), (.16, -.2), (-.17, -.24)], (.7, .1, 1.8), (.3, 0, 1), (1, .15, -.1), .5, t=.11, bulge=.04, pal='umber', r=.09)
for i, (z, y, w) in enumerate(((1.465, -.35, .25), (1.315, -.36, .23))):  # belly
    put('spine', [(-w / 2, .066), (w / 2, .066), (w / 2 - .01, -.066), (-w / 2, -.066)], (w / 2 + .014, y, z), (0, 0, 1), (.2, -1, -.05), t=.1, bulge=.03, pal='sand', r=.045)
    put('spine', [(-.12, .066), (.12, .066), (.11, -.066), (-.12, -.066)], (.385, y + .1, z), (0, 0, 1), (.9, -1, -.05), t=.1, bulge=.02, pal='umber', r=.045)
# Yoke over the collar bones.
put('chest', [(-.3, .2), (.3, .22), (.34, -.12), (0, -.2), (-.3, -.16)], (.44, -.02, 2.45), (-.1, 1, .1), (.12, -.15, 1), .6, t=.13, bulge=.05, pal='sand', r=.1)
put('chest', [(-.17, .1), (.17, .11), (.19, -.06), (0, -.12), (-.18, -.09)], (.37, -.3, 2.36), (-.1, .3, 1), (.3, -1, .5), .4, t=.1, bulge=.03, pal='umber', r=.05)
# Back: a spine of runed keystones between broad side stones.
KEYR = [[(-2, 2), (-2, -1), (0, -3), (2, -1), (2, 2), (.8, 2), (.8, 0), (-.8, 0), (-.8, 2)]]
for p, fc, w, h in (((0, .43, 2.4), (0, 1, .8), .52, .36), ((0, .57, 2.08), (0, 1, .1), .48, .37), ((0, .5, 1.72), (0, 1, -.15), .42, .36)):
    put('chest', [(-w / 2, h * .36), (0, h / 2), (w / 2, h * .36), (w * .4, -h * .4), (0, -h * .56), (-w * .4, -h * .4)], p, (0, 0, 1), fc,
        mirror=False, rune=(KEYR, .022, (0, .008), .036), t=.15, bulge=.04, pal='basalt', trim=.02, r=.06)
put('chest', [(-.27, .27), (.22, .3), (.34, 0), (.2, -.3), (-.23, -.27)], (.47, .42, 2.15), (0, 0, 1), (.42, 1, .2), .6,
    under='umber', t=.14, bulge=.07, pal='sand', r=.12, bev=.045)
put('chest', [(-.19, .18), (.2, .17), (.17, -.17), (-.17, -.18)], (.42, .36, 1.68), (.15, 0, 1), (.55, 1, -.1), .5, t=.12, bulge=.05, pal='umber', r=.09)
put('spine', [(-.16, .12), (.17, .12), (.15, -.12), (-.15, -.12)], (.185, .35, 1.42), (0, 0, 1), (.35, 1, 0), t=.1, bulge=.03, pal='sand', r=.05)
p, n = seat('chest', (0, .25, 3), (0, 0, 1))  # between the mane and the crest
put('chest', [(-.25, .13), (.0, .17), (.25, .13), (.23, -.13), (0, -.16), (-.23, -.13)], p + n * .03, (0, -1, .4), n, .5, mirror=False, t=.12, bulge=.045, pal='umber', r=.07)

# ---------------------------------------------------------------- shoulders: a polished dome, a gold key band and a dark skirt

ENAMEL = lambda R, r: weather(ring(R, r, 36, 6), 'basalt')  # a dark inlaid line round a gold band
DOME = ((1.0, .02, 2.36), (.42, -.04, 1), (.1, -1, .1))
prof = [(.5 * math.sin(a), .4 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 7)]
dome = weather(lathe([(max(r, 0) if i else 0, z) for i, (r, z) in enumerate(prof)] + [(.47, -.04), (.3, -.05)], 48, sharp=50), 'sand')
dome = carve(Set([dome]), HORNS, .036, (0, .0), .082, fine=.045, soft=.05, plane=((0, 0, 0), (1, 0, 0), (0, 1, 0)))
m.add(weather(ring(.375, seg=40, section=[(-.024, -.02), (.024, -.032), (.022, .0), (0, .016), (-.024, .012)], sharp=35), 'bronze').move(0, 0, .268).aim(*DOME), 'shoulder.L', mirror=True)
GAP = [(-.05, -.07), (.045, -.07), (.066, -.055), (.066, -.035), (.05, -.022), (.05, .022), (.066, .035), (.066, .055), (.045, .07), (-.05, .07)]
rim = weather(ring(.475, seg=40, section=GAP, sharp=30), 'bronze').move(0, 0, -.04)
skirt = weather(lathe([(.4, -.1), (.485, -.1), (.53, -.14), (.55, -.2), (.535, -.25), (.49, -.27), (.36, -.27)], 48, sharp=50), 'basalt')
for g in dome + [rim, ENAMEL(.52, .017).move(0, 0, -.04), skirt]:
    m.add(g.aim(*DOME), 'shoulder.L', mirror=True)
for a in (-90, 90):  # one boss front and back
    b = cabochon(.05)
    m.add(weather(lathe([(0, .03), (.07, .03), (.085, .0), (.085, -.03), (0, -.03)], 24, sharp=35), 'bronze').rot(90, 0, 0).move(0, -.535, -.04).rot(0, 0, a + 90).aim(*DOME), 'shoulder.L', mirror=True)
    for g in b.rot(90, 0, 0).move(0, -.56, -.04).rot(0, 0, a + 90).aim(*DOME):
        m.add(g, 'shoulder.L', mirror=True)

# ---------------------------------------------------------------- arms

up = np.subtract(ELB, SHO)
for face, off, w in (((0, .15, 1), .225, .36), ((0, -1, .1), .225, .36), ((0, 1, 0), .225, .36), ((0, -.1, -1), .225, .36)):
    n = np.array(V(*face).normalized())
    put('arm1.L', [(-w * .5, -.17), (-w * .45, .18), (w * .45, .18), (w * .5, -.17)], np.array((1.3, 0, 2.15)) + n * off, up, face, .36, t=.11, bulge=.035, pal='umber', r=.06)
# Forearm: a club that widens to the wrist. The outer stone carries the key pattern.
up = np.subtract(WRI, ELB)
FRET = (shift(turn(KEYSTEP(2)), -1.5, -4), .03, (0, -.035), .053)
for face, off, w, pal, rune in (((0, 1, 0), .275, .5, 'basalt', FRET), ((0, 0, 1), .275, .48, 'sand', None), ((0, 0, -1), .275, .48, 'sand', None), ((0, -1, 0), .27, .46, 'sand', None)):
    n = np.array(V(*face).normalized())
    put('arm2.L', [(-w * .36, -.33), (w * .36, -.33), (w * .48, .0), (w * .5, .26), (-w * .5, .26), (-w * .48, .0)], np.array((1.93, 0, 2.082)) + n * off, up, face, .5,
        t=.13, bulge=.045, pal=pal, rune=rune, r=.09, bev=.04, trim=.022 if rune else 0, panel=.012 if rune else 0)
m.add(rock((.225, .235, .235), 'umber', 20, 10).move(1.52, .02, 2.12), 'arm2.L', mirror=True)
m.add(weather(tube([(1.5, .16, 2.12), (1.47, .3, 2.13), (1.4, .48, 2.18)], [.11, .085, 0], sides=16, res=5), 'basalt'), 'arm2.L', mirror=True)
m.add(weather(ring(.115, .026, 20, 6), 'bronze').aim((1.49, .2, 2.12), (-.2, 1, .1)), 'arm2.L', mirror=True)
CUFF = [(-.04, -.1), (.05, -.1), (.08, -.085), (.08, -.06), (.055, -.05), (.055, .05), (.08, .06), (.08, .085), (.05, .1), (-.04, .1)]
for g in (weather(ring(.27, seg=26, section=CUFF, sharp=30), 'bronze'), fret(.329, 8, .075, .015)):
    m.add(g.rot(0, 90, 0).move(2.3, 0, 2.05), 'arm2.L', mirror=True)

# Fist, closed round an upright shaft at GRIP.
gx, gy, gz = GRIP
put('hand.L', [(-.18, -.24), (-.19, .22), (.14, .24), (.18, .0), (.14, -.24)], (gx - .04, gy + .2, gz), (0, 0, 1), (0, 1, 0), t=.14, bulge=.05, pal='sand', r=.1, bev=.045)
m.add(stone((gx - .22, gy + .11, gz), (gx + .1, gy + .1, gz), .42, .16, face=(0, 1, 0), pal='umber'), 'hand.L', mirror=True)
m.add(rock((.1, .21, .22), 'basalt', 18, 8).move(gx - .19, .02, gz), 'hand.L', mirror=True)
for i in range(3):
    z, w = gz + (i - 1) * .16, .148
    pts = [(gx + .12, gy + .19), (gx + .2, gy - .0), (gx + .1, gy - .17), (gx - .09, gy - .16)]
    for j in range(3):
        a, b = np.array((*pts[j], z)), np.array((*pts[j + 1], z))
        out = np.cross((0, 0, 1), b - a)
        out = -out if np.dot(out, (a + b) / 2 - np.array(GRIP)) < 0 else out
        out = out / np.linalg.norm(out)
        d = (b - a) / np.linalg.norm(b - a) * .015
        m.add(stone(a - d, b + d, w, .135 - .01 * j, .94, out, 'sand' if j != 1 else 'umber', .34), 'hand.L', mirror=True)
th = [(gx - .18, gy + .1, gz + .2), (gx - .1, gy - .12, gz + .28), (gx + .06, gy - .2, gz + .26)]
for j in range(2):
    m.add(stone(th[j], th[j + 1], .14, .14, .92, (0, 0, 1), ('umber', 'sand')[j], .34), 'hand.L', mirror=True)
m.add(rock((.075, .075, .075), 'umber', 14, 8).move(*th[1]), 'hand.L', mirror=True)

# ---------------------------------------------------------------- legs

put('leg1.L', [(-.2, .2), (.02, .26), (.21, .18), (.19, -.14), (0, -.24), (-.17, -.16)], (.52, -.17, .97), (-.2, .45, 1), (.6, -1, .3), .42,
    t=.14, bulge=.07, pal='sand', r=.1, bev=.045)
put('leg1.L', [(-.18, .2), (.18, .18), (.15, -.19), (-.13, -.2)], (.62, .1, .94), (-.15, .5, 1), (1, .5, .1), .4, t=.12, bulge=.05, pal='umber', r=.08)
put('leg1.L', [(-.17, .17), (.17, .17), (.13, -.17), (-.13, -.17)], (.46, .22, .92), (-.1, .5, 1), (-.1, 1, -.1), .4, t=.1, bulge=.04, pal='sand', r=.07)
put('leg2.L', [(-.14, .1), (0, .17), (.14, .1), (.12, -.1), (0, -.16), (-.12, -.1)], (.51, -.36, .72), (0, -.1, 1), (.15, -1, .1),
    under='bronze', t=.14, bulge=.05, pal='basalt', r=.06, rune=([[(-1, 1), (0, 2), (1, 1), (1, -1), (0, -2), (-1, -1), (-1, 1)]], .02, (0, 0), .032))
for p, fc, w, pal in (((.66, -.05, .58), (1, -.35, .2), .25, 'umber'), ((.42, -.05, .57), (-1, -.4, .1), .22, 'umber'), ((.55, .13, .66), (.1, 1, .8), .24, 'sand')):
    put('leg2.L', [(-w / 2, .17), (w / 2, .17), (w * .42, -.17), (-w * .42, -.17)], p, (-.05, -.85, .8), fc, t=.1, bulge=.035, pal=pal, r=.055)
put('leg2.L', [(-.13, .15), (0, .18), (.13, .15), (.1, -.15), (0, -.19), (-.1, -.15)], (.535, -.1, .515), (-.05, -.82, .57), (.05, -.57, -.82), t=.1, bulge=.035, pal='sand', r=.06)
m.add(weather(tube([(.565, .17, .43), (.57, .3, .46), (.58, .42, .55)], [.09, .065, 0], sides=14, res=4), 'basalt'), 'foot.L', mirror=True)
put('foot.L', [(-.11, .14), (.11, .14), (.14, -.12), (-.14, -.12)], (.575, -.07, .33), (0, .38, 1), (.05, -1, .4), .25, t=.1, bulge=.035, pal='sand', r=.055)
put('foot.L', [(-.11, .13), (.11, .13), (.13, -.11), (-.13, -.11)], (.57, .2, .27), (0, .5, 1), (.05, 1, .1), .25, t=.09, bulge=.03, pal='umber', r=.05)
FET = [(-.03, -.06), (.035, -.06), (.055, -.045), (.055, -.035), (.036, -.028), (.036, .028), (.055, .035), (.055, .045), (.035, .06), (-.03, .06)]
for g in (weather(ring(.17, seg=30, section=FET, sharp=30), 'bronze'), ENAMEL(.208, .015)):
    m.add(g.rot(-14, 0, 0).move(.58, .0, .215), 'foot.L', mirror=True)
for q in (-1, 1):  # cloven hoof
    h = pad(.19, .43, .2, .085, .05, (.8, .62), .07)
    m.add(weather(h, 'basalt').tint('#a67c3e', lambda v, n: .5 * smoothstep(v[:, 2], .05, .1)).rot(0, 0, -5 * q).move(.58 + .1 * q, -.1, .1), 'foot.L', mirror=True)

# ---------------------------------------------------------------- belt

SQ = (1.06, .9)
belt = ring(.45, seg=40, section=[(-.05, -.12), (.03, -.125), (.06, -.11), (.06, -.085), (.035, -.075), (.035, .075), (.06, .085), (.06, .115), (.045, .13), (-.05, .075)], sharp=30)
for g in (weather(belt, 'bronze').scale(*SQ, 1), fret(.491, 14, .1, .018, squash=SQ)):
    m.add(g.move(0, .03, 1.19), 'hips')
# The warden's face on the buckle: polished gold, bright eyes, open mouth, a mane of flames.
FB = lambda p: np.array((0, -.5, 1.17)) + np.asarray(p, float)
fp = [ball((.135, .07, .165)).move(0, 0, .01), ball((.05, .045, .04)).move(.075, -.045, -.02), ball((.05, .045, .04)).move(-.075, -.045, -.02),
      tube([(0, -.05, .06), (0, -.085, .0), (0, -.1, -.03)], [.022, .026, .034], sides=8), ball((.025, .02, .018)).move(.03, -.075, -.03),
      ball((.025, .02, .018)).move(-.03, -.075, -.03), ball((.07, .05, .045)).move(0, -.03, -.145)]
for q in (1, -1):
    fp.append(tube([(0, -.075, .055), (q * .06, -.08, .075), (q * .125, -.035, .125)], [.026, .028, .012], sides=8))
    fp.append(tube([(0, -.07, -.055), (q * .06, -.065, -.05), (q * .085, -.04, -.09), (q * .055, -.06, -.125), (0, -.07, -.13)], [.016, .018, .015, .016, .016], sides=6))
face = fuse(fp, .0095, 3, 1000)
m.add(weather(face, 'bronze').tint('#7a4210', lambda v, n: .6 * smoothstep(-n[:, 2], .3, .9)).move(*FB((0, 0, 0))), 'hips')
m.add(ball((.05, .02, .026), 14, 8).paint('#1a0a14').use('stone').move(*FB((0, -.062, -.09))), 'hips')
for q in (1, -1):
    m.add(leaf(.075, .036, .012, .01, seg=6).grad('#d9ffe8', JADE).use(GLOW).aim(FB((.028 * q, -.068, .028)), (.9 * q, .35, .42), (.3 * q, -1, 0)), 'hips')
    m.add(weather(tube([(.03 * q, -.075, -.115), (.032 * q, -.092, -.09), (.034 * q, -.095, -.055)], [.013, .011, 0], sides=8, res=3), 'bone').move(*FB((0, 0, 0))), 'hips')
for i in range(9):  # even flames round the face
    a = math.radians(-90 + 360 * (i + .5) / 9)
    b = petal(.17, .12, .03, 'bronze', .2)
    m.add(b.aim(FB((.125 * math.cos(a), .03, .15 * math.sin(a))), (math.cos(a), .1, math.sin(a)), (0, -1, 0)), 'hips')
g = weather(lathe([(0, .02), (.2, .02), (.235, .0), (.235, -.03), (0, -.03)], 32, sharp=35), 'bronze')
m.add(g.aim(FB((0, .06, 0)), (0, -1, 0), (0, 0, 1)), 'hips')

TASR = [[(-2, 3), (-2, -2), (0, -4), (2, -2), (2, 3), (-1, 3), (-1, -1), (1, -1), (1, 1.6)]]


def tasset(bone, w, h, face, pal='sand', rune=None, mirror=False):
    a, b = [np.asarray(q) for q in m.bones[bone][:2]]
    s = slab([(-w * .44, 0), (w * .44, 0), (w * .5, -h * .66), (0, -h), (-w * .5, -h * .66)], .09, .035, pal, .06, back=True, trim=.018 if rune else 0)
    if rune:
        carve(s, rune, .022, (0, -h * .48), .031)
    s.aim(a - (b - a) * .04, a - b, face).add(bone, mirror)
    c0, c1 = a + (a - b) * .08, a + (b - a) * .14
    m.add(beam(c0, c1, w * .86, .13, 1, .03, face, 'bronze', 3), bone, mirror=mirror)


tasset('tasF', .32, .58, (0, -1, 0), 'basalt', TASR)
tasset('tasA.L', .33, .47, (.45, -1, .1), 'sand', None, True)
tasset('tasB.L', .36, .43, (1, 0, .1), 'basalt', [[(x * .9, y * .62) for x, y in TASR[0]]], True)
tasset('tasC.L', .36, .45, (.4, 1, .1), 'sand', None, True)
# Tail: a string of smooth stones on gold, ending in a drop.
for i, b in enumerate(tail):
    a, c = [np.asarray(q) for q in m.bones[b][:2]]
    L, r = np.linalg.norm(c - a), .1 - .011 * i
    m.add(weather(ball((r, r, L * .5), 16, 8), 'sand' if i % 2 == 0 else 'umber').aim((a + c) / 2, a - c), b)
    m.add(weather(ring(r * .72, .024, 14, 6), 'bronze').aim(a, c - a), b)
m.add(weather(lathe([(0, .0), (.06, .02), (.1, .1), (.085, .17), (.03, .27), (0, .33)], 20), 'basalt').rot(180, 0, 0).move(0, .8, .33), 'tail5')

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
skull = fuse(sk, voxel=.0155, smooth=5, tris=3600)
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
weather(skull, 'sand')
skull.tint(PAL['umber'][1], lambda v, n: .85 * smoothstep(-v[:, 1], .56, .62) + .5 * smoothstep(-v[:, 2], .04, .12)).tint('#1a0d18', hole * .95)
head(skull)
# Eyes: lit stones under heavy lids.
e_in, e_out = V(-.8, -.42, -.42).normalized(), V(.8, .35, .42).normalized()
eb = ball((.056, .022, .034), 20, 12).paint('#12c968')
eb.tint('#f6ffd8', lambda v, n: 1 - smoothstep(np.hypot(v[:, 0] / .052, v[:, 2] / .032), .25, .85)).use(GLOW)
R_e = lambda g, off=0: g.aim(EYE - EYE_N * (.03 - off), V(-.42, .1, .9), EYE_N)
head(R_e(eb), mirror=True)
lid = lambda s, r: weather(tube([(-.072, -.006, -.008), (-.038, -.023, .033 * s), (.012, -.025, .041 * s), (.054, -.012, .025 * s), (.076, .004, .0)], [r * .6, r, r, r * .9, r * .5], sides=8, res=3), 'umber')
head(R_e(lid(1, .016), .006), mirror=True)
head(R_e(lid(-1, .012), .004), mirror=True)
# Brow: one smooth tapering horn of stone above each eye, well clear of it.
br = tube([(.022, -.425, .112), (.09, -.36, .15), (.18, -.25, .192), (.255, -.13, .225), (.31, -.03, .25)], [(.03, .03), (.04, .036), (.038, .034), (.026, .024), (0, 0)], sides=10, res=4)
head(weather(br, 'sand').tint(PAL['sand'][3], lambda v, n: .5 * smoothstep(n[:, 2], .3, .9)), mirror=True)
# Forehead stone with its rune.
s = slab([(-.13, .16), (0, .2), (.13, .16), (.17, .05), (.1, -.13), (0, -.18), (-.1, -.13), (-.17, .05)], .08, .03, 'basalt', .04, .02, panel=.008, trim=.015)
brow = [[(0, -3.4), (0, .2)], [(-2.4, 2.4), (-2.9, .2), (2.9, .2), (2.4, 2.4)], [(-1.2, -2.1), (-1.2, -.9)], [(1.2, -2.1), (1.2, -.9)]]
head(carve(s, brow, .019, (0, -.005), .029, fine=.05).bend_z(.3).aim((0, -.2, .235), (0, .88, .5), (0, -.5, .88)))
# Three even lames down the nose.
for i, (y, z, w) in enumerate(((-.595, .094, .15), (-.51, .116, .14), (-.425, .133, .13))):
    s = slab([(-w / 2, .05), (w / 2, .05), (w * .54, -.03), (0, -.075), (-w * .54, -.03)], .035, .02, 'umber', .035, .01)
    head(s.bend_z(.09).aim((0, y, z + .012), (0, .95, .3), (0, -.3, .95)))
# Jade on the crown, where the view from above falls.
for g in cabochon(.062):
    head(g.aim((0, -.0, .262), (0, .05, 1)))
# Snout: flared nostril rims, a dark nose pad, one clean lip line.
nrim = tube([(-.03, .0, -.036), (-.052, -.014, -.008), (-.036, -.018, .024), (.004, -.012, .038), (.046, .0, .028), (.066, .01, .004)], [.006, .012, .015, .015, .011, .004], sides=8, res=3)
head(weather(nrim, 'umber').tint(PAL['umber'][3], .3 * np.ones(len(nrim.v))).aim(NOSE - NOSE_N * .006, (0, .15, 1), NOSE_N), mirror=True)
s = slab([(-.075, .035), (0, .045), (.075, .035), (.085, -.02), (.04, -.055), (-.04, -.055), (-.085, -.02)], .05, .025, 'basalt', .03, .014)
head(s.bend_z(.12).aim((0, -.765, -.015), (0, .1, 1), (0, -1, .12)))
lipc = [(0, -.775, -.075), (.045, -.768, -.098), (.1, -.72, -.108), (.13, -.62, -.112), (.132, -.5, -.118), (.13, -.38, -.112), (.14, -.27, -.09)]
head(weather(tube(lipc, [.014, .02, .021, .018, .016, .014, .008], sides=8, res=3), 'umber'), mirror=True)
# Mouth: gums, an even row of teeth, tongue, tusks.
head(tube([(0, -.72, -.108), (0, -.5, -.11), (0, -.25, -.1)], [(.075, .02), (.105, .02), (.1, .02)], sides=12).paint('#4a121c').use('stone'))
for i in range(6):
    p, r = spline(lipc, 6)[3 + i * 4], .021 - .001 * i
    a, b = np.array((p[0] * .84, p[1] * .985 + .006, -.108)), np.array((p[0] * .84, p[1] * .985 + .006, -.15))
    head(beam(a, b, r * 1.75, r * 1.5, .78, .008, (p[0], p[1] + .45, 0), 'bone', 1), mirror=True)
nr = tube([(-.028, 0, -.0), (-.08, 0, -.045), (-.092, 0, -.11), (-.05, 0, -.175), (.05, 0, -.175), (.092, 0, -.11), (.08, 0, -.045), (.028, 0, -.0)],
          [.012, .017, .021, .026, .026, .021, .017, .012], sides=12, res=4)
m.add(weather(nr, 'bronze').scale(HK).move(*np.array(m.bones['nosering'][0])), 'nosering')
# Lower jaw.
jp = [tube([(0, -.08, -.17), (0, -.32, -.2), (0, -.55, -.2), (0, -.68, -.185)], [(.15, .07), (.118, .06), (.108, .048), (.088, .038)], sides=16),
      ball((.06, .05, .045)).move(0, -.68, -.21)] + [ball((.05, .1, .07)).move(q * .12, -.08, -.14) for q in (1, -1)]
head(weather(fuse(jp, .0155, 5, 1300), 'umber'), 'jaw')
ll = [(0, -.715, -.165), (.05, -.7, -.168), (.085, -.63, -.168), (.1, -.5, -.165), (.11, -.35, -.16), (.13, -.22, -.14)]
head(weather(tube(ll, [.013, .016, .016, .014, .012, .007], sides=8, res=3), 'umber'), 'jaw', True)
head(tube([(0, -.68, -.17), (0, -.5, -.165), (0, -.25, -.155)], [(.06, .015), (.085, .015), (.09, .015)], sides=12).paint('#4a121c').use('stone'), 'jaw')
head(tube([(0, -.25, -.145), (0, -.45, -.14), (0, -.6, -.15), (0, -.66, -.155)], [(.04, .016), (.05, .018), (.042, .015), (.02, .01)], sides=14).grad('#7a2030', '#c9525a', (0, -1, 0)).use('skin').surface('smooth'), 'jaw')
for i in range(5):
    p = spline(ll, 6)[2 + i * 5]
    if i != 2:
        head(beam((p[0] * .88, p[1] * .99, -.17), (p[0] * .88, p[1] * .99, -.13), .032, .028, .78, .008, (p[0], p[1] + .4, 0), 'bone', 1), 'jaw', True)
tk = tube([(.085, -.57, -.17), (.125, -.6, -.145), (.155, -.615, -.09), (.158, -.605, -.035), (.146, -.585, .01)], [.022, .028, .024, .016, 0], sides=10, res=4)
head(tk.grad('#b0703c', '#fff6dc', 'z', -.16, .02).use('bone').surface('smooth'), 'jaw', True)
head(band([(.128, -.602, -.14), (.147, -.612, -.112)], [.034, .032], 14), 'jaw', True)
# Cheek stone and the boss the jaw turns on.
s = slab([(-.11, .07), (.0, .09), (.13, .055), (.12, -.05), (.03, -.1), (-.09, -.085)], .05, .025, 'umber', .05, .016)
head(s.aim((.196, -.12, -.055), (0, .25, 1), (1, -.28, -.05)), mirror=True)
for g in cabochon(.036):
    head(g.aim((.212, .0, -.11), (1, -.05, -.1)), mirror=True)
# Beard: one polished drop in a gold collar.
bd = tube([(0, -.6, -.2), (0, -.605, -.27), (0, -.59, -.35), (0, -.55, -.44)], [.05, .05, .036, 0], sides=16, res=5)
head(weather(bd, 'basalt'), 'jaw')
head(band([(0, -.602, -.245), (0, -.605, -.285)], [.06, .058], 18), 'jaw')

# Horns: a smooth matching pair in two gold bands with the key pattern.
hp = np.array([(.11, -.01, .15), (.25, .03, .21), (.39, .10, .30), (.50, .24, .49), (.50, .40, .75), (.37, .50, 1.04)])
hr = np.array([.115, .124, .11, .085, .054, 0])
p, r = spline(hp, 7), np.maximum(spline(hr[:, None], 7)[:, 0], 0)
r[-1] = 0
g = tube(p, r, sides=14, res=1, cap='flat', sharp=60)
d = np.linalg.norm(g.v[:, None] - p[None], axis=2).argmin(1)
g.col[:, :3] = np.where((d < 18)[:, None], mix('#7a3a1c', '#e8b878', smoothstep(d / 18, 0, 1)), mix('#e8b878', '#fff8e4', smoothstep((d - 18) / 17, 0, .9)))
head(g.use('bone').surface('smooth'), mirror=True)
for i0, w, n in ((4, .06, 8), (16, .046, 7)):
    R = r[i0] * 1.06
    b = ring(R, seg=20, section=[(-.02, -w), (.012, -w), (.026, -w * .84), (.026, -w * .74), (.01, -w * .64), (.01, w * .64), (.026, w * .74), (.026, w * .84), (.012, w), (-.02, w)], sharp=30)
    for g in (weather(b, 'bronze'), fret(R + .0125, n, w * .95, .0115)):
        head(g.aim(p[i0], p[i0 + 1] - p[i0 - 1]), mirror=True)
# Ears.
ear = Set([leaf(.27, .16, .035, .02, tip=.4, seg=9, curve=.12, sharp=60)])
weather(ear[0], 'umber')
ear.append(leaf(.2, .085, .012, .004, tip=.4, seg=8, curve=.14, sharp=60).grad('#2a1224', '#7a3a3a').use('stone').move(0, -.031, .028))
head(ear.aim((.2, .02, .09), (1, .22, -.3), (.2, -1, .1)), 'ear.L', True)
# Mane: rows of even, plump, overlapping stone petals from the crown to the back.
for row in range(5):
    t = row / 4
    c, r = np.array((0, -.36, 2.555)) * (1 - t) + np.array((0, .03, 2.42)) * t, .215 + .14 * t
    n = 5 if row % 2 == 0 else 4
    for i in range(n):
        a = (i - (n - 1) / 2) * .56
        g = petal(.29 + .03 * t, .158 + .072 * t, .036, 'umber' if row % 2 == 0 else 'basalt', -.1, 8)
        o = np.array((math.sin(a), 0, math.cos(a)))
        m.add(g.aim(c + r * o * (1, 0, .95), o * .24 + (0, 1, 0), o - np.array((0, .24, 0))), 'head' if row < 1 else 'neck' if row < 3 else 'chest')
# ---------------------------------------------------------------- the maul: a temple column, capital first

def maul(g, four=False):
    for i in range(4 if four else 1):
        for q in (g if isinstance(g, Set) else [g]):
            m.add(q.copy().rot(0, 0, 90 * i).move(MX, MY, MZ), 'maul')


a = np.linspace(0, 2 * np.pi, 36, endpoint=False)
flute = np.stack([np.cos(a), np.sin(a)], 1) * (1 - .14 * np.abs(np.sin(a * 6)) ** .6)[:, None]
sh = tube([(0, 0, -1.0), (0, 0, -.4), (0, 0, .3), (0, 0, .8)], [.072, .076, .084, .094], section=flute, res=2, cap='flat', sharp=35)
maul(weather(sh, 'sand'))
for z0, z1 in ((-.22, .22), (-.98, -.53)):  # leather grips between gold rings
    maul(tube([(0, 0, z0), (0, 0, (z0 + z1) / 2), (0, 0, z1)], [.092, .086, .092], sides=20, res=2, cap='flat').grad('#4a2608', '#8c5018', (1, .3, 0)).use('cloth').surface('leather', 1))
    for z in (z0, z1):
        maul(weather(ring(.092, .02, 20, 6), 'bronze').move(0, 0, z))
B = lambda pr: weather(lathe(pr, 28, sharp=35), 'bronze')
maul(B([(0, -1.24), (.04, -1.23), (.085, -1.18), (.115, -1.11), (.12, -1.06), (.1, -1.02), (.11, -1.0), (.09, -.97), (0, -.97)]))
maul(gem(.19, .055, 14, '#1fbf74', '#a4ffcf').rot(180, 0, 0).move(0, 0, -1.2))
maul(B([(0, .25), (.105, .25), (.125, .265), (.11, .285), (.11, .375), (.125, .395), (.105, .41), (0, .41)]))
maul(B([(0, .6), (.11, .6), (.14, .62), (.118, .645), (.118, .755), (.155, .775), (.17, .815), (.15, .855), (.12, .87), (0, .87)]))
maul(fret(.1195, 6, .078, .0125, '#7dffb0', GLOW, z=.70))
maul(weather(lathe([(0, .82), (.13, .83), (.15, .95), (.2, 1.06), (.28, 1.14), (0, 1.15)], 32, sharp=40), 'umber'))
for i in range(8):  # acanthus: two even rows of curling leaves
    big = i % 2 == 0
    L = .36 if big else .26
    lf = petal(L, .16 if big else .14, .03, 'sand' if big else 'umber', .42, 8, 3)
    maul(lf.aim((0, -.135 if big else -.15, .85), (0, -.06, 1), (0, -1, 0)).rot(0, 0, 45 * i))
th = np.linspace(0, 2 * np.pi * 1.4, 16)  # gold scrolls on the corners
vol = tube(np.stack([.12 * np.exp(-.13 * th) * np.cos(th), 0 * th, .12 * np.exp(-.13 * th) * np.sin(th)], 1), .032 * np.exp(-.06 * th), sides=6, res=1)
maul(weather(vol.scale(1, 2.0, 1), 'bronze').move(.31, 0, 1.12).rot(0, 0, 45), True)
maul(weather(ball((.034, .075, .034), 14, 8), 'bronze').move(.31, 0, 1.12).rot(0, 0, 45), True)
maul(weather(pad(.76, .76, .13, .1, .045, (.95, .95)), 'sand').move(0, 0, 1.24))
maul(weather(pad(.62, .62, .42, .07, .04), 'basalt').move(0, 0, 1.52))
rune = [[(-6, -3), (-6, 3), (-1, 3), (-1, -1.5), (-4, -1.5), (-4, 1), (-2.6, 1)], [(-6, -3), (6, -3), (6, 3), (1, 3), (1, -1.5), (4, -1.5), (4, 1), (2.6, 1)]]
fc = slab([(-.27, -.155), (.27, -.155), (.27, .155), (-.27, .155)], .08, .015, 'basalt', .04, .02, trim=.02)
maul(carve(fc, rune, .028, (0, 0), .033, fine=.5).move(0, -.305, 1.52), True)
for z, w in ((1.345, .72), (1.71, .74)):  # two plain gold courses, each with one dark inlaid line
    maul(weather(pad(w, w, .11, .1, .032), 'bronze').move(0, 0, z))
    maul(weather(pad(w + .012, w + .012, .034, .105, .012), 'basalt').move(0, 0, z))
for i in range(4):  # gold corner posts
    maul(weather(tube([(.292, -.292, 1.37), (.292, -.292, 1.68)], .058, 10, 2), 'bronze').rot(0, 0, 90 * i))
# The striking face: one polished cushion with a gold ring and a jade sun.
s = slab([(-.33, -.33), (.33, -.33), (.33, .33), (-.33, .33)], .17, .06, 'sand', .1, .06)
maul(s.rot(-90, 0, 0).move(0, 0, 1.82))
maul(weather(ring(.2, seg=40, section=[(-.03, -.03), (.03, -.03), (.024, .012), (0, .022), (-.024, .012)], sharp=35), 'bronze').move(0, 0, 1.945))
for g in cabochon(.075):
    maul(g.move(0, 0, 1.965))

# ---------------------------------------------------------------- the crest: a fan of cut jade in a gold collar

for i in range(-3, 4):
    a, L = math.radians(12 * i), (.74, .65, .53, .4)[abs(i)]
    at = np.array((.175 * i, .43 - .012 * i * i, 2.6 - .014 * i * i))
    d = np.array((math.sin(a), .5, math.cos(a)))
    m.add(gem(L, L * .2, 14, '#0fa85e', '#94ffc6', GLOW, 2).scale(1, .8, 1).aim(at - d * .05, d, (0, -1, 0))
          .tint('#07794a', lambda v, n: .85 * smoothstep(n @ np.array((.55, .35, -.75)), -.55, .95)), 'chest')  # a lit blade with a soft shaded side
    s = weather(lathe([(L * .13, -.03), (L * .24, -.01), (L * .245, .03), (L * .2, .06), (L * .15, .06)], 16, sharp=40), 'bronze')
    m.add(s.aim(at, d, (0, -1, 0)), 'chest')

# ---------------------------------------------------------------- stance and tracks

# Fists and maul: where the right fist is, which way the maul's head points, its front, which way the elbows go.
# Hooves: x, y, height, heel lift, turn.
_u = np.array((-.30, -.19, .93)) / np.linalg.norm((-.30, -.19, .93))
MAUL0 = (-.46, -.93, 1.72, *_u, 0, -1, 0, .55, .5, -1)                   # at rest it stands upright before him, close to the body, like a pillar of his gate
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
grip = lambda p, d, elbow=(1, .55, -.6), face=(0, -1, 0): (*p, *np.array(d) / np.linalg.norm(d), *face, *elbow)
rest = lambda dx=0, dy=0, dz=0, tilt=0: grip((-.46 + dx, -.93 + dy, 1.72 + dz), (-.30 + tilt, -.19, .93), (.55, .5, -1))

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
    62: grip((-.56, -1.06, 1.50), (-.44, -.30, .85)),
    72: MAUL0,
}
m.tracks = {
    'idle': {'maul': {0: MAUL0, 22: rest(.02, .05, .05, -.01), 46: rest(.04, .09, .10, -.02),
                      66: rest(-.01, -.01, -.02, -.01), 84: MAUL0},
             'foot.L': {0: FL}, 'foot.R': {0: FR}},
    'attack': {'maul': swing,
               'foot.L': {0: FL, 17: FL, 23: (.62, -.45, .3, -8, 12), 26: (.63, -.86, .16, -8, 11), 28: (.64, -1.12, 0, 0, 10), 49: (.64, -1.12, 0, 0, 10), 56: (.63, -.6, .16, 12, 12), 62: FL, 72: FL},
               'foot.R': {0: FR, 21: FR, 25: (-.62, .02, .1, 26, -20), 28: (-.64, -.34, 0, 22, -20), 31: (-.64, -.34, 0, 18, -20), 42: (-.64, -.34, 0, 14, -20),
                          49: (-.63, -.02, .12, 8, -20), 54: FR, 72: FR}},
    'defend': {'maul': {0: MAUL0, 4: grip((-.38, -.84, 1.82), (-.40, -.08, .92)), 8: grip((-.36, -1.0, 1.72), (-.48, -.05, .87)),
                        12: grip((-.36, -1.12, 1.60), (-.52, -.04, .85)), 27: grip((-.36, -1.12, 1.58), (-.52, -.04, .85)),
                        30: grip((-.38, -.88, 1.54), (-.55, .10, .83)), 38: grip((-.36, -1.08, 1.61), (-.52, -.04, .85)),
                        48: grip((-.36, -1.10, 1.59), (-.52, -.04, .85)), 56: grip((-.42, -.96, 1.66), (-.38, -.08, .93)), 64: MAUL0},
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
for t in np.linspace(25.2, 29.9, 43):
    k = pchip(t, fr, [swing[q] for q in fr])
    d = np.array(k[3:6]) / np.linalg.norm(k[3:6])
    hp_.append((np.array(k[:3]) + d * 1.1, np.array(k[:3]) + d * 1.95, (t - 25.2) / 4.7))
for part in range(3):
    seg = hp_[part * 14:part * 14 + 15]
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


# The floor lights up: the labyrinth opens under the blow and a key pattern runs on towards the rival.
fx_bone('crack', IMP + (0, 0, -.02))
maze = [[(x * .3, y * .3 + IMP[1]) for x, y in ln] for ln in LABYRINTH]
path = [[(-x * .24 + .36, IMP[1] - 1.3 - y * .24) for x, y in ln] for ln in turn(KEYSTEP(3))]
for w, z, c, al in ((.2, .012, '#1c1206', .75), (.11, .02, '#1fd675', .95), (.045, .028, '#eafff2', 1)):
    g = strips(maze + path, w, lambda x, y: (x, y, z), 1).use('fx')
    fxadd(g.paint(c, al), 'crack')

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
    g = leaf(L, .26, .02, .02, tip=.25, seg=7).use('fx').grad('#ffffff', '#5dff9b', a0=1, a1=.1)
    fxadd(g.aim(IMP + (0, 0, .25), (math.cos(a), .35 * math.sin(a), abs(math.sin(a)) * .9 + .1), (0, -.6, .8)), 'flash')

# Rock spikes, one bone each, bursting up one after another towards the rival.
SPK = [(-.28, -3.95, .75), (.34, -4.3, .95), (-.3, -4.72, 1.1), (.28, -5.12, 1.3), (-.34, -5.5, 1.2), (.3, -5.95, 1.6), (-.25, -6.4, 1.75), (.12, -6.95, 2.3)]


def spike(name, x, y, h, turn_):
    """One tall cut stone, three smaller ones set evenly round it, and a jade one in front."""
    fx_bone(name, (x, y, -.12))
    for i in range(5):
        a = math.radians(90 + turn_ + 90 * (i - 1))
        lit, big = i == 4, i == 0
        L = h * (1 if big else .42 if lit else .6)
        pal = PAL[('sand', 'umber', 'basalt', 'umber', 'sand')[i]]
        g = gem(L * 1.1, L * (.2 if big else .22), 10, pal[0], pal[3], 'stone', 1) if not lit else gem(L * 1.1, L * .24, 10, '#12a862', '#c9ffe2', GLOW, 1)
        off = 0 if big else h * .2
        d = (math.cos(a) * .42 * (not big), -.25 + math.sin(a) * .42 * (not big), 1)
        fxadd(g.surface('smooth').aim((x + math.cos(a) * off, y + math.sin(a) * off, -.1), d), name)


for i, (x, y, h) in enumerate(SPK):
    spike(f'spike{i}', x, y, h, 40 * (-1) ** i)


def puffs(name, at, r, n, seed, col=('#94683c', '#f3d6a4'), spread=1.0, out=None):
    """Dust as thin torn sheets: low curved veils, ragged above, that melt away at both ends and upwards, over a flat ring on the
    ground. out: the way they are blown; without it they stand all round."""
    rs = np.random.RandomState(seed)
    fx_bone(name, at)
    o = np.array((at[0], at[1], 0.0))
    R = r * 1.5 * spread ** .7
    turn0, sweep = (0, 2 * np.pi) if out is None else (math.atan2(out[1], out[0]) - .95, 1.9)
    k = 2 * n + (2 if out is None else 0)
    for i in range(k):
        mid = turn0 + sweep * (i + .5) / k + rs.uniform(-.12, .12)
        wide, rad, h, ph = sweep / k * rs.uniform(1.1, 1.7), R * rs.uniform(.65, 1.1), r * rs.uniform(1.0, 1.9), rs.uniform(0, 6)
        v, c, al = [], [], []
        for t in np.linspace(0, 1, 9):
            a, side = mid + wide * (t - .5), math.sin(math.pi * t) ** .7
            top = h * (.35 + .65 * side) * (1 + .26 * math.sin(18 * t + ph) + .16 * math.sin(33 * t + ph))
            for q, e in ((0, .55), (.3, 1), (.66, .6), (1, 0)):
                rr = rad + .55 * h * q ** 1.6 + .1 * R * math.sin(3 * t + ph)
                v.append(o + (rr * math.cos(a), rr * math.sin(a), .02 + top * q)); c.append(mix(col[0], col[1], q ** .7)); al.append(.62 * e * side)
        g = Geo(np.array(v), [(b * 4 + j, b * 4 + 4 + j, b * 4 + 5 + j, b * 4 + 1 + j) for b in range(8) for j in range(3)], mat='fx')
        g.col[:, :3] = [rgb(x)[:3] if isinstance(x, str) else np.asarray(x).reshape(-1)[:3] for x in c]
        g.col[:, 3] = al
        fxadd(g, name)
    if out is None:
        a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
        g = Geo(np.vstack([np.stack([q * np.cos(a), q * np.sin(a), 0 * a + .02], 1) for q in (R * .5, R * .95, R * 1.35, R * 1.75)]) + o,
                [(j * 28 + q, j * 28 + (q + 1) % 28, (j + 1) * 28 + (q + 1) % 28, (j + 1) * 28 + q) for j in range(3) for q in range(28)], mat='fx').paint(col[1])
        g.col[:, 3] = np.repeat((0, .30, .38, 0), 28)
        fxadd(g, name)


DUST = [(1, 0), (-1, 0), (.75, .7), (-.75, .7), (.8, -.7), (-.8, -.7)]
for i, (x, y) in enumerate(DUST):
    puffs(f'dust{i}', IMP + (x * .5, y * .5, .22), .34, 2, 20 + i, out=(x, y))
puffs('dust6', (0, -5.2, .2), .3, 4, 31, spread=2.2)
puffs('dust7', (0, -6.8, .25), .36, 4, 32, spread=2.0)


def chips(name, at, size, n, seed):
    rs = np.random.RandomState(seed)
    fx_bone(name, at)
    for i in range(n):
        s = size * rs.uniform(.5, 1.2)
        g = weather(ball((s, s * .8, s * .7), 10, 6), ('sand', 'umber', 'basalt')[i % 3])  # smooth pebbles
        fxadd(g.rot(*rs.uniform(0, 90, 3)).move(*(np.array(at) + rs.uniform(-1, 1, 3) * size * 3)), name)


CHIP = [(1.3, .5, 1.5), (-1.4, .4, 1.7), (.7, -1.2, 2.1), (-.6, -1.4, 1.9), (.2, 1.1, 1.4), (1.7, -.6, 1.0)]
for i in range(len(CHIP)):
    chips(f'chip{i}', IMP + (.2 * CHIP[i][0], .2 * CHIP[i][1], .1), .12, 2, 40 + i)

# The guard: three leaves of an old labyrinth wall.
WY = -2.0


def wall(name, x, w, h, ang, tops):
    """A leaf of the old labyrinth: smooth stone, a runed panel in a gold frame, three crowning stones."""
    fx_bone(name, (x, WY + .12 * (ang != 0), -.05))
    P = Set([weather(block((w, .3, h * .8), 1, .04, 2, sharp=60), 'sand').move(0, 0, h * .4)])
    pn = slab([(-w * .36, .24), (w * .36, .24), (w * .36, h * .73), (-w * .36, h * .73)], .1, .0, 'basalt', .05, .025, trim=.028)
    carve(pn, LABYRINTH, .034, (0, (h * .73 + .24) / 2), min(w * .36, h * .245 - .06) / 4.9, fine=1)
    P += [q.move(0, -.15, 0) for q in pn]
    for z, t, d in ((.09, .2, .44), (h * .8, .12, .42)):  # plinth and cornice
        P.append(stone((-w * .53, -.02, z), (w * .53, -.02, z), t, d, 1, (0, -1, 0), 'umber'))
    for q in (-1, 1):  # pillars in gold bands
        P.append(stone((q * w * .45, -.13, .18), (q * w * .45, -.13, h * .76), .12, .16, 1, (0, -1, 0), 'sand', .34))
        for z in (h * .67,):
            P.append(beam((q * w * .45, -.13, z - .04), (q * w * .45, -.13, z + .04), .15, .2, 1, .02, pal='bronze'))
    for i, k in enumerate(tops):
        c = (i - 1) * w * .345
        P.append(stone((c, 0, h * .82), (c, 0, h * k), w * .31, .3, .9, (0, -1, 0), 'umber' if i == 1 else 'sand', .3))
    for g in P:
        fxadd(g.rot(0, 0, ang).move(x, WY + .12 * (ang != 0), -.04), name)


wall('wallC', 0, 1.0, 1.42, 0, (1.0, 1.1, 1.0))
wall('wallL', .905, .74, 1.18, 24, (1.05, 1.02, .97))
wall('wallR', -.905, .74, 1.18, -24, (.97, 1.02, 1.05))
puffs('wdust0', (.8, WY - .3, .15), .20, 3, 50, spread=2.0, out=(.6, -1))
puffs('wdust1', (-.8, WY - .3, .15), .20, 3, 51, spread=2.0, out=(-.6, -1))
puffs('stamp', (-.7, -.1, .1), .17, 3, 52, spread=2)
for i, (x, z) in enumerate(((.35, 1.1), (-.4, 1.2), (.75, .8), (-.8, .9))):
    chips(f'wchip{i}', (x, WY - .3, z), .08, 2, 60 + i)
fx_bone('wflash', (.05, WY - .32, .95), (0, -1, 0))
for i in range(12):
    a = 2 * math.pi * i / 12 + .15
    g = leaf(.95 if i % 2 else .55, .17, .02, .02, tip=.25, seg=7).use('fx').grad('#ffffff', '#5dff9b', a0=1, a1=.1)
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
for i, (f0, f1) in enumerate(((26, 28), (27, 29), (28, 31))):
    show(k, f'swing{i}', (f0, 0), (f0 + 1, 1), (f1, 1), (f1 + 2, 0))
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
low = {'hips': dict(loc=(0, .1, -.24), rot=(6, 0, 0)), 'spine': (5, 0, 0), 'chest': (6, 0, 9), 'neck': (-7, 0, -7), 'head': (-13, 0, -8), **both('shoulder', 0, -8, -16), 'jaw': (0, 0, 0)}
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

# Summon: he kneels over the maul on a glowing labyrinth, the runes wake, he rises, roars, and stamps the maze shut.
m.tracks['summon'] = {
    'maul': {0: grip((-.16, -1.12, .98), (.06, -.86, -.46), (1, .4, .1)), 14: grip((-.16, -1.12, 1.0), (.06, -.86, -.44), (1, .4, .1)),
             21: grip((-.42, -1.02, 1.7), (-.5, -.6, .5), (1, .4, -.2)), 28: grip((-.52, -.78, 2.34), (-.62, .06, .78), (1, .3, -.3)), 38: grip((-.52, -.80, 2.32), (-.64, .04, .76), (1, .3, -.3)),
             45: grip((-.56, -1.0, 1.44), (-.40, -.10, .91)), 52: rest(-.01, 0, .02, -.02), 62: MAUL0},
    'foot.L': {0: (.66, -.30, 0, 0, 16), 28: (.66, -.30, 0, 0, 16), 38: (.66, -.30, 0, 0, 16), 42: (.63, -.24, .20, 6, 14), 45: FL, 62: FL},
    'foot.R': {0: (-.66, .46, .0, 24, -20), 20: (-.66, .46, 0, 20, -20), 26: (-.64, .32, .16, 8, -20), 30: FR, 62: FR}}
bow = {'hips': dict(loc=(0, .06, -.44), rot=(24, 0, 0)), 'spine': (14, 0, 0), 'chest': (16, 0, 4), 'neck': (4, 0, -2), 'head': (12, 0, -4), **both('shoulder', 0, 8, -16), 'jaw': (0, 0, 0), **both('ear', 0, 0, 14)}
roar = {'hips': dict(loc=(0, .04, .03), rot=(-7, 0, 2)), 'spine': (-8, 0, 2), 'chest': (-14, 0, 6), 'neck': (-3, 0, -3), 'head': (12, 0, -6), **both('shoulder', 0, -22, -8), 'jaw': (30, 0, 0), **both('ear', 0, 0, -22)}
k = {0: bow, 10: bow,
     15: {**bow, 'hips': dict(loc=(0, .06, -.42), rot=(23, 0, 0)), 'head': (-26, 0, -4), **both('ear', 0, 0, -10)},
     28: roar, 31: {**roar, 'head': (8, 3, -6)}, 34: {**roar, 'head': (13, -3, -6)}, 38: {**roar, 'jaw': (26, 0, 0)},
     45: {'hips': dict(loc=(0, .02, -.17), rot=(8, 0, 0)), 'spine': (5, 0, 0), 'chest': (7, 0, 0), 'neck': (-2, 0, 0), 'head': (-10, 0, 0), **both('shoulder', 0, 6, -4), 'jaw': (4, 0, 0), **both('ear', 0, 0, 8)},
     53: {'hips': dict(loc=(0, 0, .015), rot=(-1, 0, 0)), 'spine': (-1, 0, 0), 'chest': (-2, 0, 0), 'neck': (0, 0, 0), 'head': (1, 0, 0), **both('shoulder', 0, -2, 1), 'jaw': (0, 0, 0), **both('ear', 0, 0, 0)}}
HERE = -IMP[1]                                                          # effects that belong to the blow come to his own feet
show(k, 'rune', (4, 0), (15, 1), (40, 1), (52, 0))
show(k, 'crack', (0, .30, (0, HERE - .55, 0)), (9, .52, (0, HERE - .55, 0)), (30, .55, (0, HERE - .55, 0)), (44, .50, (0, HERE - .55, 0)), (47, 0, (0, HERE - .55, 0)))
for i in range(4):
    show(k, f'mote{i}', (3 + 3 * i, 0), (10 + 3 * i, 1.2, (0, -.3, -.5)), (22 + 3 * i, 1, (0, -.1, .2), (0, 0, 90)), (30 + 3 * i, 0, (0, 0, .5), (0, 0, 180)))
show(k, 'ring0', (44, 0), (45, (.3, .6, .3), (0, HERE, 0)), (49, (.8, .7, .8), (0, HERE, 0)), (55, (1.25, .2, 1.25), (0, HERE, 0)), (59, (1.35, .01, 1.35), (0, HERE, 0)), (60, 0, (0, HERE, 0)))
for i, (x, y) in enumerate(DUST):
    show(k, f'dust{i}', (44, 0, (0, HERE, 0)), (47, .55, (x * .3, HERE + y * .3, -.05)), (52, .7, (x * .75, HERE + y * .75, .02)), (60, 0, (x * 1.0, HERE + y * 1.0, .15)))
m.clip('summon', 62, k)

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
    print('tris by bone', sorted(n.items(), key=lambda kv: -kv[1])[:16], 'fx', sum(sum(len(f) - 2 for f in g.f) for g in m.parts if g.fx))
    m.finish(ao=.45, card=dict(clip='card', frame=10, yaw=24, pitch=-4, zoom=1.24, shift=(0, .02)))
