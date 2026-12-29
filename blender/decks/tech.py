"""The shared workshop of the Tech deck: magnetic machines. Smooth parts of black glass and white ceramic that never touch; rings of light hold them. See tech.md.

    M = Magnet('slug', 'Name, Title', level=4, ..., centre=(0, 0, 1))
    M.part('chest', joint, middle)                       # a bone whose turning point lies in the gap, so that a part swings round its ring of light
    M.put(pebble(path, radii), 'chest', art=glass(...))  # one smooth form
    M.link('neck', at, along, R)                         # the ring in the gap, always lit; its light goes out in summon and defeat
    burst(k)                                             # a pose: every part flies k metres (times its weight) away from the one it belongs to

A pebble's painter: t.z metres along it (below 0 and above L the round ends), t.x t.y across; a plate's (wing): t.x from its root, t.y chord, t.z side."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from starship import *
from starship import Ship, rbox, way

BLACK = [(-1, '#06070b'), (-.2, '#0e1219'), (.35, '#171d28'), (.75, '#222c3d'), (1, '#2c394e')]
WHITE = [(-1, '#8f9cb8'), (-.35, '#bcc6d8'), (.2, '#e0e5ec'), (.65, '#f2f4f7'), (1, '#fbfcfd')]
CYAN, CYAN_HI, CYAN_LO, INK = '#4fdcf7', '#c8f7ff', '#0f5f7e', '#15171c'
LIGHT = 'glow:#5fe4ff'


# ================================================================ forms
def pebble(path, radii, sq=2.5, sides=28, res=6, cap='round', up=(0, 0, 1)):
    """One smooth long form through the points; radii: (side, up) pairs or numbers. sq: 2 round, 3 and more a soft box."""
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    sec = np.stack([np.sign(c) * np.abs(c) ** (2 / sq), np.sign(s) * np.abs(s) ** (2 / sq)], 1)
    g = tube(path, radii, res=res, cap=cap, up=up, section=sec, sharp=180)
    p = spline(np.asarray(path, float), res)
    g.L = float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
    return g.use('bone').surface('smooth').paint(WHITE[3][1])


def egg(r, at=(0, 0, 0), seg=28, rings=16, sq=2.):
    """A ball or soft cushion (x, y, z radii) with its own coordinates (metres from its middle)."""
    g = ball(1., seg, rings)
    if sq != 2:
        v = np.sign(g.v) * np.abs(g.v) ** (2 / sq)
        g.v = v
    g.v = g.v * A(*((r,) * 3 if np.isscalar(r) else r))
    g.p0 = g.v.copy()
    g.L = 0
    return g.move(*at).use('bone').surface('smooth').paint(WHITE[3][1])


def bead(r, half, at, d, seg=24, rings=16, sq=2.2, taper=0.):
    """A round bead r thick and 2 * half long, its axis along d. Painter as a pebble's: t.z along it, g.L the middle part, the dishes begin beyond. taper: thinner towards the end."""
    g = ball(1., seg, rings)
    s = 1 - np.abs(g.v[:, 2]) ** sq
    k = np.maximum(s, 0) ** (1 / sq) / np.maximum(np.hypot(g.v[:, 0], g.v[:, 1]), 1e-6)
    g.v = np.stack([g.v[:, 0] * k * r, g.v[:, 1] * k * r, g.v[:, 2] * half], 1)
    if taper:
        g.v[:, :2] *= (1 - taper * (g.v[:, 2:] / half * .5 + .5))
    g.p0 = g.v + A(0, 0, half * .72)
    g.L = half * 1.44
    return g.aim(at, d, (0, -1, 0) if abs(unit(d)[1]) < .9 else (0, 0, 1)).use('bone').surface('smooth').paint(WHITE[3][1])


# ================================================================ paint
def shine(t, k=1.):
    """The studio lamp in the glass: a broad soft window on the shoulder with one crisp lower edge."""
    n = t.n
    w = smoothstep(n[:, 2], .50, .54) * (1 - smoothstep(n[:, 2], .60, .92)) * smoothstep(-n[:, 1] * .5 + np.abs(n[:, 0]), .05, .5)
    t.light(.26 * k, w, '#9fdcff')


def trace(t, a, b, pts, w=.014, on=1.):
    """One line of circuit inlay with a pad at its end: a dark groove, the light in it."""
    d = way(a, b, pts)
    e = np.hypot(a - pts[-1][0], b - pts[-1][1])
    d = np.minimum(d, np.maximum(np.abs(e - w * 1.7) - w * .2, 0))
    m = t.soft(w * 1.25 - d) * on
    t.paint(CYAN_LO, m * .85).raise_(-.004, m)
    t.paint(CYAN, t.soft(w * .5 - d) * on)


def circuit(t, a, b, s=.1, w=.014, on=1., side=1):
    """A small bundle of three inlaid lines with 45 degree turns, s = its measure. It starts at (0, 0) and runs along b."""
    trace(t, a, b, [(0, 0), (0, 3.4 * s)], w, on)
    trace(t, a, b, [(side * .55 * s, 0), (side * .55 * s, 1.0 * s), (side * 1.25 * s, 1.7 * s), (side * 1.25 * s, 2.5 * s)], w, on)
    trace(t, a, b, [(-side * .55 * s, 0), (-side * .55 * s, .6 * s), (-side * 1.15 * s, 1.2 * s), (-side * 1.15 * s, 1.6 * s)], w, on)


def sockets(t, L, ends, r, dark=True):
    """The faces that look into a gap: a black dish with one ring of light."""
    q = np.hypot(t.x, t.y)
    for e in ends:
        d = -t.z if e == 0 else t.z - L
        m = t.soft(d + .018)
        t.paint(INK, m)
        t.paint(CYAN, m * t.soft(r * .10 - np.abs(q - r * .58)))
        t.paint(CYAN_HI, m * t.soft(r * .035 - np.abs(q - r * .58)))


def glass(L=0, ends=(), r=.1, lines=None, extra=None, sheen=1.):
    """Black glass. lines(t) -> draws its circuit; most of the form stays quiet and black."""
    def fn(t):
        t.paint(t.ramp(t.n[:, 2], BLACK))
        t.shade(.4, t.hollow, '#101a3a')
        shine(t, sheen)
        if ends:
            sockets(t, L, ends, r)
        if lines:
            lines(t)
        if extra:
            extra(t)
    return fn


def warn(t, a, b, s=.1, on=1.):
    """The warning mark of the workshop: two upright blocks side by side, one tall, one half as tall, both standing on one thin line."""
    for x, h in ((-.24, 1.), (.24, .5)):
        t.paint(INK, t.soft(rbox(a - x * s, b + s * (1 - h) / 2, s * .32, s * h, s * .07)) * on)
    t.paint(INK, t.soft(rbox(a, b + s * .68, s * 1.05, max(s * .11, .010), s * .04)) * on)


def ceramic(L=0, ends=(), r=.1, extra=None, crackle=None, size=.17):
    """White ceramic. crackle(t) -> 0..1 where the glaze is crazed: few, large, soft lines, only at one end."""
    def fn(t):
        t.paint(t.ramp(t.n[:, 2], WHITE))
        t.shade(.45, t.hollow, '#6a7cc0')
        if crackle:
            _, rim, k = t.cells(size, 5, jitter=.9)
            m = t.soft((.045 - rim) * size, .004) * np.clip(crackle(t), 0, 1)
            t.paint('#8ea4c4', m * .75).raise_(-.003, m)
        if ends:
            for e in ends:
                d = t.z if e == 0 else L - t.z
                t.paint(INK, t.soft(.045 - d)).raise_(-.004, t.soft(.045 - d))
                t.paint(CYAN, t.soft(.009 - np.abs(d - .052)))
            sockets(t, L, ends, r)
        if extra:
            extra(t)
    return fn


def mark(t, x, y, s, on=1., hot=True):
    """The sign of the workshop, the same light on every machine: two arcs that face each other and a dot held between them. s = its width."""
    q, a = np.hypot(x, y) / s, np.abs(np.degrees(np.arctan2(y, np.abs(x))))
    arcs = t.soft((.055 - np.abs(q - .42)) * s) * t.soft((52 - a) * .01 * s)
    dot = t.soft((.13 - q) * s)
    for m, k in ((arcs, 1), (dot, 1)):
        t.paint(CYAN if hot else INK, m * on)
        t.raise_(.003, m * on)
    if hot:
        t.paint(CYAN_HI, t.soft((.02 - np.abs(q - .42)) * s) * t.soft((48 - a) * .01 * s) * on).paint(CYAN_HI, t.soft((.07 - q) * s) * on)


top = lambda t: (-t.wx, -t.wy, smoothstep(t.n[:, 2], .15, .45))             # reads from behind, for whoever plays it


# ================================================================ the machine
def add_pose(*ps):
    """Poses on top of each other: turns and ways add up, sizes multiply."""
    out = {}
    for p in ps:
        for b, k in p.items():
            k = dict(k) if isinstance(k, dict) else {'rot': tuple(k)}
            o = out.setdefault(b, {})
            for q in ('rot', 'loc'):
                if q in k:
                    o[q] = tuple(x + y for x, y in zip(o.get(q, (0, 0, 0)), k[q]))
            if 'scale' in k:
                o['scale'] = k['scale']
    return out


class Magnet(Monster):
    beam, halo = Ship.beam, Ship.halo

    def __init__(s, slug, name, centre=(0, 0, 1.), attribute='LIGHT', **kw):
        super().__init__(slug, name, deck='Tech', attribute=attribute, type='Machine', accent='#5fe4ff', **kw)
        s.c = A(*centre)
        s.bone('root', (0, 0, 0), (0, 0, .25))
        s.bone('rig', s.c, s.c + A(0, 0, .3), 'root')
        s.par, s.links, s.weight = {}, {}, {}

    def bubble(s, R, at=None, c='#8fe6ff'):
        """The sphere of field lines, all in the light of the deck."""
        k = len(s.parts)
        Ship.bubble(s, R, at, c)
        for g in s.parts[k + 1:]:
            g.col[:, :3] = rgb('#c8f7ff')

    def part(s, name, joint, middle, parent='rig', w=1., mirror=False):
        """joint: the point in the gap it swings round; middle: its own middle; w: how far it flies in a burst."""
        for q in ((1, -1) if mirror else (1,)):
            n, f = (name if not mirror else name + ('.L' if q > 0 else '.R')), A(q, 1, 1)
            p = parent if not parent.endswith('.L') or q > 0 else parent[:-2] + '.R'
            s.bone(n, A(*joint) * f, A(*middle) * f, p)
            s.par[n], s.weight[n] = p, w
        return name + '.L' if mirror else name

    def put(s, g, bone, mirror=False, art=None):
        if art:
            g.brush(art)
        return s.add(g, bone, mirror=mirror)

    def link(s, name, at, d, R, parent='rig', of=None, gap=.10, r=None, mirror=False, veil=.34):
        """The ring of light in a gap, with a soft waist of light between the two parts. of: the part it leads to (it stretches with it)."""
        for q in ((1, -1) if mirror else (1,)):
            f = A(q, 1, 1)
            p = parent if not parent.endswith('.L') or q > 0 else parent[:-2] + '.R'
            b = 'fx_' + name + ('' if not mirror else '.L' if q > 0 else '.R')
            a_, d_ = A(*at) * f, unit(A(*d) * f)
            s.bone(b, a_, a_ + d_ * .2, p)
            s.links[b] = (of if of is None or not of.endswith('.L') or q > 0 else of[:-2] + '.R')
            s.add(ring(R, r or max(R * .085, .013), 28, 6, sharp=180).use(LIGHT).paint('#8cecff').aim(a_, d_), b)
            if veil:
                z = np.linspace(-1, 1, 5)
                g = lathe([(R * (.62 + .22 * k * k), k * gap) for k in z], 20, 1, 180)
                keep = [i for i, c in enumerate(g.f) if len(c) == 4]           # an open sleeve, no lids
                g.f = [g.f[i] for i in keep]
                g.paint(CYAN); g.col[:, 3] = veil * (1 - .5 * np.abs(g.v[:, 2] / gap))
                s.add(g.use('fx').aim(a_, d_), b)

    def eyes(s, at, d, size, tilt=18, parent='head', name='eye', mirror=True):
        """Two flat slanted lights, flush in black glass."""
        s.bone('fx_' + name, A(0, at[1], at[2]), A(0, at[1] - .1, at[2]), parent)
        s.links['fx_' + name] = None
        for q in ((1, -1) if mirror else (1,)):
            g = egg((size, size * .22, size * .36), seg=18, rings=8).rot(0, tilt, 0)
            g.aim(A(*at) * A(q if q > 0 else 1, 1, 1), (0, 0, 1), d) if q > 0 else None
            if q < 0:
                g = egg((size, size * .22, size * .36), seg=18, rings=8).rot(0, tilt, 0).aim(A(*at), (0, 0, 1), d).mirrored()
            s.add(g.use(LIGHT).paint('#e6fcff'), 'fx_' + name)

    # ---- poses
    def burst(s, k, only=None, ring=1.25):
        """Every part k metres (times its weight) further from the one it belongs to; the rings follow halfway and widen."""
        out = {}
        for n, p in s.par.items():
            if only and not n.startswith(tuple(only)):
                continue
            a = s.bones[n][1] - (s.bones[p][1] if p in s.par else s.c)
            d = unit(a) if np.linalg.norm(a) > 1e-3 else A(0, 0, 1)
            out[n] = dict(loc=tuple(d * k * s.weight[n]))
        for b, of in s.links.items():
            if of in out:
                out[b] = dict(loc=tuple(A(*out[of]['loc']) * .5), scale=1 + (ring - 1) * min(1, abs(k) * 3))
        return out

    def drop(s, seed=1, spread=.35):
        """All light out: every part lies on the floor near the place under it, a little turned."""
        rs, out, off = np.random.RandomState(seed), {}, {}
        for n, p in s.par.items():
            v = np.vstack([g.v for g in s.parts if g.w[1] == [n]] or [np.array([s.bones[n][1]])])
            low = v[:, 2].min()
            c = A(s.bones[n][1][0], s.bones[n][1][1], 0)
            want = A(*(unit(c + 1e-3) * spread * s.weight[n])) * A(1, 1, 0) + A(0, 0, .03 - low)
            up = off.get(p, A(0, 0, 0))
            off[n] = want
            out[n] = dict(loc=tuple(want - up))
        for b in s.links:
            out[b] = dict(scale=HID)
        return out

    # ---- clips: the light burns in all of them
    def play(s, name, length, keys, fxk=None, light=None, start=None, **kw):
        K = {f: add_pose(p) for f, p in keys.items()}
        for b in s.links:
            for f, v in ({0: 1., length: 1.} | (light or {})).items():
                K.setdefault(f, {}).setdefault(b, {}).setdefault('scale', v or HID)
            for f in K:                                                    # a keyed ring always knows its size
                if b in K[f]:
                    K[f][b].setdefault('scale', 1.)
        for e, t in (fxk or {}).items():
            for f, v in t.items():
                K.setdefault(f, {})['fx_' + e] = dict(scale=v or HID)
        s.clip(name, length, K, **kw)

    def rest(s):
        return {n: dict(loc=(0, 0, 0), rot=(0, 0, 0)) for n in s.par}

    def rise(s, L=60, seed=1, lift=.0):
        """summon: dark parts on the floor, the light comes on, they float up, too far apart, and snap together. And `defeat`, the same the other way round."""
        d, dark = s.drop(seed), {b: dict(scale=HID) for b in s.links}
        far = s.burst(.20)
        s.play('summon', L, {0: d, int(L * .16): add_pose(d), int(L * .52): add_pose(far, {'rig': dict(loc=(0, 0, .10 + lift))}),
                             int(L * .64): add_pose(s.burst(.24), {'rig': dict(loc=(0, 0, .12 + lift))}),
                             int(L * .74): add_pose(s.burst(-.025, ring=1.), {'rig': dict(loc=(0, 0, -.03))}), int(L * .86): s.burst(.012, ring=1.)},
               light={0: 0, int(L * .16): 0, int(L * .30): .55})
        F = 44
        s.play('defeat', F, {0: {}, 7: s.burst(.10), 15: add_pose(s.burst(.04), dark), 24: d, 27: add_pose(d, {n: dict(loc=(0, 0, .05)) for n in list(s.par)[:3]}), 31: d, F: d}, light={15: 0, F: 0})

    def guard(s, L=58, pull=-.03, extra=None, **kw):
        """defend: the parts close ranks, a calm sphere of field lines round them."""
        c = add_pose(s.burst(pull, ring=1.), extra or {})
        s.play('defend', L, {9: c, 18: c, 42: c}, fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 41: 1., 48: 0}}, guard=(9, 43), **kw)


# ================================================================ whole machines (after the owner's word: one thing, completely, no loose parts, no face)
STEEL = [(-1, '#070b14'), (-.4, '#0f1828'), (.1, '#1b2b44'), (.55, '#33507a'), (1, '#5d82ad')]
IVORY = [(-1, '#7d8aa3'), (-.3, '#b4bfd0'), (.3, '#dfe4ea'), (1, '#f6f5ef')]


class Whole(Magnet):
    """A machine whose parts hold together. g.w = ('mix', names, weights) skins a form by hand: weights is an array for each bone."""

    def _weights(s, g):
        if g.w[0] == 'mix':
            return {n: np.asarray(w, float) for n, w in zip(g.w[1], g.w[2])}
        return super()._weights(g)

    def mix(s, g, art=None, **w):
        """w: bone (a dot written as __) -> weight of every point; they are made to add up to one."""
        if art:
            g.brush(art)
        W = np.array([np.broadcast_to(v, len(g.v)) for v in w.values()], float)
        g.w = ('mix', [n.replace('__', '.') for n in w], list(W / np.maximum(W.sum(0), 1e-9)))
        return s.add(g)


def steel(t, ramp=STEEL, lit=1.):
    """Dark steel: painted light from above, a cool band on the shoulder, a thin light edge on the shaded side."""
    n = t.n[:, 2]
    t.paint(t.ramp(n, ramp))
    t.shade(.45, t.hollow, '#0a1c4a')
    t.light(.16 * lit, smoothstep(n, .30, .42) * (1 - smoothstep(n, .5, .74)), '#a9d8ff')
    t.light(.10 * lit, smoothstep(-n, .35, .6) * (1 - smoothstep(-n, .7, .95)), '#5fb4ff')


def groove(t, d, w=.013, light=False, on=1.):
    """A panel joint along d = 0: dark and sunken, with a lighter lower lip; light=True lays a line of light in it."""
    m = t.soft(w - np.abs(d)) * on
    t.paint('#050912', m * .9).raise_(-.006, m)
    t.light(.25, t.soft(w * .5 - np.abs(d - w * 1.6)) * on, '#a9d8ff')
    if light:
        t.paint(CYAN, t.soft(w * .5 - np.abs(d)) * on)


def bolts(t, a, b, r=.018, on=1.):
    """One round bolt at a = b = 0 (arrays may repeat)."""
    q = np.hypot(a, b)
    t.paint('#7f9cc0', t.soft(r - q) * on).raise_(.004, t.soft(r - q, .004) * on).paint('#0a1220', t.soft(.004 - np.abs(q - r)) * on)


def box_y(ps, bevel=.045, seg=3, step=.12, x=0.):
    """A straight housing with cut corners along y: ps = [((y, z), (half width, half height)), ...]; it has rows close enough to carry light and shade."""
    path, size = [], []
    for (p, q), (p1, q1) in zip(ps[:-1], ps[1:]):
        n = max(1, int(abs(p1[0] - p[0]) / step))
        for k in range(n):
            t = k / n
            path.append(A(*p) * (1 - t) + A(*p1) * t); size.append(A(*q) * (1 - t) + A(*q1) * t)
    path.append(A(*ps[-1][0])); size.append(A(*ps[-1][1]))
    round_ = [(sx, sz, np.radians(a0 + q)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in np.linspace(0, 90, seg + 1)]
    rows = []
    for (y, z), (w, h) in zip(path, size):
        b = min(bevel, w * .8, h * .8)
        rows.append(np.array([(x + sx * (w - b) + b * np.cos(a), y, z + sz * (h - b) + b * np.sin(a)) for sx, sz, a in round_]))
    s0 = np.sign(path[0][0] - path[1][0])
    lid = lambda r, d: [r.mean(0) + (r - r.mean(0)) * .93 + A(0, d * .5, 0), r.mean(0) + (r - r.mean(0)) * .80 + A(0, d, 0)]
    a, b = lid(rows[0], s0 * .02), lid(rows[-1], -s0 * .02)
    rows = [a[1], a[0], *rows, *b]
    k = len(round_)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k)]
    f += [tuple(range(k))[::-1], tuple((len(rows) - 1) * k + j for j in range(k))]
    return outward(Geo(np.vstack(rows), f, sharp=50))


def outward(g):
    """Turns the faces of a closed form to the outside."""
    v = g.v - g.v.mean(0)
    if sum(np.dot(v[q[0]], np.cross(v[q[j]], v[q[j + 1]])) for q in g.f for j in range(1, len(q) - 1)) < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = g.v.copy()
    return g


def turned_on(prof, at, d, seg=56, sharp=40, step=.10):
    """A turned part: prof = [(way along d, radius), ...] from `at`. Painter: t.z along it, t.x t.y across."""
    P = [prof[0]]
    for (y0, r0), (y1, r1) in zip(prof[:-1], prof[1:]):
        n = max(1, int(np.hypot(y1 - y0, r1 - r0) / step))
        P += [(y0 + (y1 - y0) * i / n, r0 + (r1 - r0) * i / n) for i in range(1, n + 1)]
    g = outward(lathe([(max(r, 0), y) for y, r in P], seg, 1, sharp))
    return g.aim(at, d, (0, -1, 0) if abs(unit(d)[1]) < .9 else (0, 0, 1))


def about(axis, deg):
    """A turn round any axis, as the angles a pose wants."""
    return tuple(np.degrees(Quaternion(Vector(unit(axis)), np.radians(deg)).to_euler('XYZ')))


GUNMETAL = [(-1, '#0a0f1a'), (0, '#1a2536'), (.6, '#3b4f6c'), (1, '#8197b4')]
plain_ = lambda g: g.use('metal').surface('smooth').paint('#1b2b44')


def melted(limbs, voxel=.035, smooth=5, tris=14000, soft=.09, sq=2.2):
    """A whole animal in one skin: limbs = {bone: [[(x, y, z, r) or (x, y, z, r_side, r_up), ...], ...]} are round forms, melted where they meet.
    The skin follows every bone as far as it lies near that bone's forms (soft: metres over which one hands over to the next). Paint it by t.wx, t.wy, t.wz. Give it to `Monster.add`."""
    parts, D, names = [], [], []
    for b, paths in limbs.items():
        for p in paths:
            parts.append(pebble([q[:3] for q in p], [(q[3], q[-1]) for q in p], sq, 22, 5))
    g = fuse(parts, voxel, smooth, tris).use('metal').surface('smooth').paint('#1b2b44')
    for b, paths in limbs.items():
        d = np.full(len(g.v), 99.)
        for p in paths:
            c, r = spline([q[:3] for q in p], 8), spline([[(q[3] + q[-1]) / 2] for q in p], 8)[:, 0]
            d = np.minimum(d, (np.linalg.norm(g.v[:, None] - c[None], axis=2) - r[None]).min(1))
        D.append(d); names.append(b)
    D = np.array(D)
    W = np.exp(-(D - D.min(0)) / soft * 2)
    W[W < .03] = 0
    g.w = ('mix', names, list(W / W.sum(0)))
    g.p0 = g.v.copy()
    return g


def strand(m, name, a, b, on_a, on_b, r=.06, c=CYAN, core='#effcff', waist=.45, bow=(0, 0, 0), wind=2, alpha=.26):
    """Light that hangs between two bones and stretches with both: a bright thread, a soft sleeve, thin threads wound round it. Made of light only, so nothing stays when it goes out."""
    a, b, bow = A(*a), A(*b), A(*bow)
    for i, (p, q) in enumerate(((a, on_a), (b, on_b))):
        m.bone(f'fx_{name}{i}', p, p + A(0, 0, .2), q); m.links[f'fx_{name}{i}'] = None
    d = unit(b - a); e = unit(np.cross(d, (1, 0, 0) if abs(d[0]) < .8 else (0, 1, 0))); f = np.cross(d, e)
    ks = np.linspace(0, 1, 13)
    def one(off, w, col, al, seg):
        g = tube([a * (1 - k) + b * k + bow * np.sin(np.pi * k) + off(k) for k in ks], [w * (waist + (1 - waist) * abs(2 * k - 1) ** 1.5) for k in ks], sides=seg, res=3, sharp=180)
        k = smoothstep(np.clip((g.v - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1), .1, .9)
        g.paint(col); g.col[:, 3] = al
        m.mix(g.use('fx'), **{f'fx_{name}0': 1 - k, f'fx_{name}1': k}).fx = True
    one(lambda k: 0 * a, r * .45, core, 1., 8)
    one(lambda k: 0 * a, r * 1.6, c, alpha, 14)
    for i in range(wind):
        u = 2 * np.pi * i / wind
        one(lambda k: (e * np.cos(k * 11 + u) + f * np.sin(k * 11 + u)) * r * 1.25 * (waist + (1 - waist) * abs(2 * k - 1)), r * .15, '#9fefff', 1., 6)


# ================================================================ the winners of the draft round: black glass and dark steel round one light
BLACKGLASS = [(-1, '#04060b'), (-.3, '#0a0f18'), (.25, '#131c2a'), (.7, '#24344b'), (1, '#4a6684')]
COPPER = '#8a4f26'


def dark(t, ramp=BLACKGLASS):
    steel(t, ramp, .9)


def edge_(t, d, ramp=IVORY):
    """Ivory where d > 0, with a line of light before it."""
    t.paint(t.ramp(t.n[:, 2] * .55 + .35, ramp), t.soft(d)); t.paint('#050912', t.soft(.020 - np.abs(d + .012))); t.paint(CYAN, t.soft(.010 - np.abs(d + .016)))


def coils(t, z, zs, on=1.):
    """Copper windings at the places zs along z."""
    for q in zs:
        t.paint('#0a0a10', t.soft(.044 - np.abs(z - q)) * on); t.paint(COPPER, t.soft(.034 - np.abs(z - q)) * on); t.light(.55, t.soft(.014 - np.abs(z - q)) * on * smoothstep(t.n[:, 2], -.2, .6), '#ffc890')


class Winner(Whole):
    """Built in the measures of its draft, k times as large in the game: k scales every point, every bone and every way in the clips; the painters keep the draft's metres."""

    def __init__(s, slug, name, k=1., type_='Magnetic Engine', **kw):
        s.k = k
        super().__init__(slug, name, **kw)
        s.info['type'] = type_

    def bone(s, name, head, tail, parent=None):
        return super().bone(name, A(*head) * s.k, A(*tail) * s.k, parent)

    def add(s, geo, *a, **kw):
        g = geo.copy(); g._p0(); g.v = np.asarray(g.v, float) * s.k
        return super().add(g, *a, **kw)

    def clip(s, name, length, keys, ik=None, **kw):
        w = lambda v: tuple(q * s.k for q in v)
        K = {f: {b: ({**p, 'loc': w(p['loc'])} if isinstance(p, dict) and 'loc' in p else p) for b, p in pose.items()} for f, pose in keys.items()}
        super().clip(name, length, K, ik={n: {f: (v if np.isscalar(v) else w(v)) for f, v in t.items()} for n, t in (ik or {}).items()}, **kw)

    def tight(s, name, geo, parent, at):
        """A line of light set into steel: it burns or it is out, but it never swells away from the metal."""
        s.bone('fx_' + name, at, A(*at) + A(0, 0, .3), parent); s.links['fx_' + name] = None
        s.pinned = getattr(s, 'pinned', []) + ['fx_' + name]
        return s.add(geo.use(LIGHT).paint('#9ff0ff'), 'fx_' + name)

    def play(s, name, length, keys, light=None, **kw):
        pin = getattr(s, 'pinned', [])
        off = [f for f, v in (light or {}).items() if not v]
        for b in pin:                                                        # it goes out within two frames
            for f in sorted({0, length, *(light or {})}):
                on = (light or {}).get(f, 1.)
                keys = {**keys, f: {**keys.get(f, {}), b: dict(scale=1. if on else HID)}}
            for f in off:
                if f - 2 > 0 and (f - 2) not in (light or {}) and max([q for q in (light or {}) if q < f] or [0], key=lambda q: q) not in off:
                    keys = {**keys, f - 2: {**keys.get(f - 2, {}), b: dict(scale=1.)}}
        hold = {b: s.links.pop(b) for b in pin if b in s.links}
        super().play(name, length, keys, light=light, **kw)
        s.links.update(hold)

    def put(s, g, bone, mirror=False, art=None):
        if art and s.k != 1:                                                 # a painter that asks where in the world it is gets the draft's metres
            old = art

            def art(t):
                w = t.wx, t.wy, t.wz
                t.wx, t.wy, t.wz = (q / s.k for q in w)
                try:
                    old(t)
                finally:
                    t.wx, t.wy, t.wz = w
        return super().put(g, bone, mirror, art)

    def sun(s, name, c, r, parent='rig', glow=((1.35, .34), (1.9, .13))):
        """One ball of light in two soft shells; it goes out with the light of the machine."""
        b = 'fx_' + name; s.bone(b, c, A(*c) + A(0, 0, .3), parent); s.links[b] = None
        Monster.add(s, s._k(egg(r, c, 26, 15).use(LIGHT).paint('#f2fdff')), b)
        for q, a in glow:
            g = egg(r * q, c, 22, 12).use('fx').paint(CYAN); g.col[:, 3] = a; Monster.add(s, s._k(g), b)

    def _k(s, g):
        g._p0(); g.v = np.asarray(g.v, float) * s.k
        return g

    def spark(s, name, a, b, on_a, on_b, r=.02, seed=1, rough=.16, n=8, forks=1, c=CYAN):
        """Lightning between two bones; it stretches with both and goes out with the light."""
        g_ = np.random.RandomState(seed); a, b = A(*a), A(*b); L = np.linalg.norm(b - a)
        for i, (p, q) in enumerate(((a, on_a), (b, on_b))):
            s.bone(f'fx_{name}{i}', p, p + A(0, 0, .2), q); s.links[f'fx_{name}{i}'] = None
        lines = [[a + (b - a) * k / n + (g_.normal(0, rough * L / n * 2, 3) if 0 < k < n else 0) for k in range(n + 1)]]
        for _ in range(forks):
            i = g_.randint(2, n - 1); d = (b - a) / L + g_.normal(0, .8, 3); e = lines[0][i]; q = L * g_.uniform(.18, .32)
            lines.append([e + d * q * k / 4 + (g_.normal(0, .12 * q, 3) if 0 < k < 4 else 0) for k in range(5)])
        for j, P in enumerate(lines):
            for w, col, al, m in ((1., '#f2fdff', 1., 5), (2.6, c, .28, 7)):
                g = tube(P, [r * w * (.6 if j else 1)] * len(P), sides=m, res=1).use('fx').paint(col); g.col[:, 3] = al
                k = np.clip((g.v - a) @ (b - a) / (L * L), 0, 1); s.mix(g, **{f'fx_{name}0': 1 - k, f'fx_{name}1': k}).fx = True


def shell(c, r0, r1, az, el, n=8):
    """A piece of a thick ball: az, el = (from, to) in degrees. Painter: t.x azimuth, t.y elevation (0..1), t.z 1 outside, 0 inside. g.d0: the way out of its middle."""
    a0, a1, e0, e1 = np.radians([*az, *el]); v, own = [], []
    for k, r in ((1, r1), (0, r0)):
        for i in range(n + 1):
            for j in range(n + 1):
                a, e = a0 + (a1 - a0) * i / n, e0 + (e1 - e0) * j / n
                v.append(A(np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)) * r + A(*c)); own.append((i / n, j / n, k))
    N = n + 1; I = lambda k, i, j: k * N * N + i * N + j
    f = [(I(1 - k, i, j), I(1 - k, i + 1, j), I(1 - k, i + 1, j + 1), I(1 - k, i, j + 1))[::1 if k else -1] for k in (0, 1) for i in range(n) for j in range(n)]
    for i in range(n):
        f += [(I(0, i, 0), I(0, i + 1, 0), I(1, i + 1, 0), I(1, i, 0)), (I(0, i + 1, n), I(0, i, n), I(1, i, n), I(1, i + 1, n)), (I(0, 0, i + 1), I(0, 0, i), I(1, 0, i), I(1, 0, i + 1)), (I(0, n, i), I(0, n, i + 1), I(1, n, i + 1), I(1, n, i))]
    g = outward(Geo(np.array(v), f, sharp=40)); g.p0 = np.array(own, float); e, a = (e0 + e1) / 2, (a0 + a1) / 2
    g.d0 = A(np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e))
    return g


def undo(rot, k=1., then=(0, 0, 0)):
    """The turn that takes a stance (angles) back by the share k; `then` is turned on top of it."""
    q = Euler([np.radians(a) for a in rot]).to_quaternion().inverted()
    q = Euler([np.radians(a) for a in then]).to_quaternion() @ Quaternion().slerp(q, k)
    return tuple(np.degrees(q.to_euler('XYZ')))


def towards(d, e, roll=0.):
    """The turn that brings direction d to direction e, as the angles a pose wants."""
    q = Vector(unit(d)).rotation_difference(Vector(unit(e)))
    if roll:
        q = Quaternion(Vector(unit(e)), np.radians(roll)) @ q
    return tuple(np.degrees(q.to_euler('XYZ')))
