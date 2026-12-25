"""The locker of the Sports deck: colours, painters (leather, seams with stitches, socks, stripes, numbers, the Kick-off), cleats, gloves, legs and
the calm effects. It stands on the shapes and the posing kit of cake.py. See sports.md."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cake
from cake import *

ORANGE, RUST, PEACH, CHALK, INK, DUSK = '#f47b20', '#a8400c', '#ffb163', '#f6efe2', '#1b2440', '#7a2a1c'     # DUSK: the shadow in orange
STEEL = '#3a4668'
cake.CHOC, cake.SUGAR = INK, '#ffefb0'                      # eyes(), mask(): floodlight in ink


def hide(g, fn):
    """Matt: leather, knit, bandage."""
    return g.paint('#ffffff').use('skin').surface('smooth').tile('stone', plain=True).brush(fn)


def cloth_(g, fn):
    """Satin: rubber, jersey, foam."""
    return g.paint('#ffffff').use('skin').surface('smooth').tile('skin', plain=True).brush(fn)


def shell_(g, fn):
    """Shiny: helmet, lamp, whistle."""
    return g.paint('#ffffff').use('bone').surface('smooth').tile('lacquer', plain=True).brush(fn)


# ================================================================ painters

def tone(t, low=RUST, mid=ORANGE, top=PEACH, shadow=DUSK, by=None):
    """The five steps' first two: dark below, light above, hollows richer."""
    v = t.n[:, 2] if by is None else by
    t.paint(t.ramp(v, [(-1, low), (0, mid), (.95, top)])).shade(.5, t.hollow, shadow)
    return t


def seam(t, d, s, on=1., thread=CHALK, w=.012, gap=.034, every=.075, shadow=DUSK):
    """A sewn seam where d (metres across) is 0; s = metres along it. A groove, and a stitch on either side."""
    t.shade(.35, t.soft(w * 2.6 - np.abs(d), .014) * on, shadow)
    g = t.soft(w - np.abs(d), .003) * on
    t.shade(.75, g, shadow).raise_(-.012, g)
    if thread:
        k = t.soft(.0085 - np.abs(np.abs(d) - gap), .003) * t.stripes(s, every, .58, soft=.004) * on
        t.paint(thread, k).raise_(.006, k)
    return t


def laces(t, u, v, n=5, every=.075, wide=.11, thick=.028, on=1., colour=CHALK):
    """Painted laces: bars across u, one each `every` metres along v, over a middle cord."""
    k = np.round(v / every)
    ok = (np.abs(k) <= (n - 1) / 2) * on
    c = t.soft(thick * .42 - np.abs(u), .003) * t.soft(every * (n + .6) / 2 - np.abs(v), .003) * on
    b = t.soft(thick / 2 - np.abs(v - k * every), .003) * t.soft(wide - np.abs(u), .004) * ok
    m = np.maximum(b, c)
    t.shade(.5, np.maximum(t.soft(thick * .95 - np.abs(v - k * every), .01) * t.soft(wide * 1.15 - np.abs(u), .01) * ok, c), INK)
    return t.paint(colour, m).raise_(.014, m)


DIGIT = {
    '0': [[(-.3, -.33), (-.3, .33), (-.14, .5), (.14, .5), (.3, .33), (.3, -.33), (.14, -.5), (-.14, -.5), (-.3, -.33)]],
    '1': [[(-.2, .28), (.05, .5), (.05, -.5)], [(-.2, -.5), (.3, -.5)]],
    '2': [[(-.3, .33), (-.14, .5), (.14, .5), (.3, .33), (.3, .12), (-.3, -.5), (.32, -.5)]],
    '3': [[(-.3, .5), (.3, .5), (.02, .1), (.16, .1), (.3, -.05), (.3, -.33), (.14, -.5), (-.14, -.5), (-.3, -.33)]],
    '4': [[(.14, -.5), (.14, .5), (-.3, -.16), (.34, -.16)]],
    '5': [[(.3, .5), (-.28, .5), (-.28, .08), (.14, .08), (.3, -.08), (.3, -.33), (.14, -.5), (-.14, -.5), (-.3, -.33)]],
    '6': [[(.26, .5), (-.05, .5), (-.3, .2), (-.3, -.33), (-.14, -.5), (.14, -.5), (.3, -.33), (.3, -.1), (.14, .06), (-.3, .06)]],
    '7': [[(-.3, .5), (.32, .5), (-.05, -.5)]],
    '8': [[(-.14, .04), (-.28, .2), (-.28, .36), (-.14, .5), (.14, .5), (.28, .36), (.28, .2), (.14, .04), (-.14, .04), (-.3, -.12), (-.3, -.34), (-.14, -.5), (.14, -.5), (.3, -.34), (.3, -.12), (.14, .04)]],
    '9': [[(-.26, -.5), (.05, -.5), (.3, -.2), (.3, .33), (.14, .5), (-.14, .5), (-.3, .33), (-.3, .1), (-.14, -.06), (.3, -.06)]],
}


def seen(t, view):
    """Coordinates that are right way round for the one who looks: 'front', 'back', 'side' (both), 'top' (for the player behind it)."""
    x, y, z = t.wx, t.wy, t.wz
    return {'front': (x, y, z), 'back': (-x, y, z), 'side': (x, y * np.sign(x), z), 'top': (-x, -y, z)}[view]


def number(t, txt, at, size=.3, view='back', colour=CHALK, line=INK, on=None):
    """The deck's one number: at = its middle in the picture plane as the onlooker sees it (seen()), size = its height."""
    on = seen(t, view) if on is None else on
    for w, c, h in ((.36, line, .004), (.20, colour, .010)):
        for i, ch in enumerate(txt):
            dx = (i - (len(txt) - 1) / 2) * .92
            for p in DIGIT[ch]:
                p = (np.array(p) + (dx, 0)) * size + at
                k = t.line(p, w * size, view, on, res=1)
                t.paint(c, k).raise_(h * .5, k)
    return t


def kickoff(t, at, size=.14, view='back', on=None, ball=ORANGE):
    """The sign of the family: a big ball with its seam, one roof over it, on a chalk disc."""
    on = seen(t, view) if on is None else on
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    c = np.stack([np.cos(a), np.sin(a)], 1)
    f = lambda p, s=1., d=(0, 0), g=0.: t.shape(np.asarray(p) * s + d, view, on, at, size, 0, res=1, grow=g)
    t.shade(.4, f(c, 1., g=.014), DUSK).paint(INK, f(c)).paint(CHALK, f(c, .87)).raise_(.006, f(c))
    t.paint(INK, f([(-.66, .06), (0, .50), (.66, .06), (.66, .30), (0, .74), (-.66, .30)]))
    b = f(c, .43, (0, -.22))
    t.paint(INK, b).paint(ball, f(c, .355, (0, -.22)))
    t.paint(INK, f([(-.36, -.17), (0, -.27), (.36, -.17), (.36, -.25), (0, -.35), (-.36, -.25)]) * b)
    return t


def sock(lo, hi, base=CHALK, stripe=ORANGE, at=(.55, .8), under=None):
    """A ribbed sock on a tube: t.z runs along it (0..length); two stripes at these shares of [lo, hi] of the world's height."""
    def fn(t):
        k = (t.wz - lo) / (hi - lo)
        t.paint(base).shade(.45, smoothstep(k, .75, -.1), '#8a6f8a').light(.25, smoothstep(t.n[:, 2], .2, 1), '#ffffff')
        r = .5 + .5 * np.cos(np.arctan2(t.y, t.x) * 14)
        t.shade(.12, r, '#8a6f8a').raise_(-.004, r)
        for a in at:
            s = t.soft(.055 * (hi - lo) + .012 - np.abs(t.wz - lo - a * (hi - lo)), .004)
            t.paint(stripe, s).raise_(.004, s)
        t.shade(.45, t.hollow, INK)
    return fn


def bandage(lo, hi, base=CHALK):
    """A boxer's wrap wound round a limb."""
    def fn(t):
        t.paint(t.ramp((t.wz - lo) / (hi - lo), [(0, '#cbb9a8'), (.6, base), (1, '#ffffff')]))
        k = (t.z / .085 + np.arctan2(t.y, t.x) / (2 * np.pi)) % 1
        t.shade(.5, smoothstep(k, .22, 0), '#8a5a4a').raise_(.010, k).shade(.45, t.hollow, DUSK)
    return fn


def rubber(low='#10162a', mid=INK, top=STEEL):
    def fn(t):
        tone(t, low, mid, top, '#0a0e1c')
    return fn


# ================================================================ shapes

def cleat(s=.17, long=1.7, studs=True):
    """A football boot: ankle at the origin, sole at z = -s."""
    g = boot(s, long)

    def fn(t):
        z = t.wz
        tone(t, '#10162a', INK, STEEL, '#0a0e1c')
        lo = np.min(z)
        sole = t.soft(lo + s * .34 - z, .005)
        t.paint(CHALK, sole).shade(.5, t.stripes(np.arctan2(t.x, -t.y) * s, s * .32, .4) * t.soft(lo + s * .2 - z, .004), INK)
        t.paint(ORANGE, t.soft(s * .20 - np.abs(z - lo - s * 1.22), .005))                      # one broad collar round the ankle
    return cloth_(g, fn)


def prism(o, z0, z1, rnd=.03, rows=3):
    """A slab with rounded edges over any outline [(x, y)...] that sees its own middle; its own coordinates are those it is built in."""
    from forge import _stitch
    o = np.asarray(o, float)
    c = o.mean(0)
    d = np.maximum(np.hypot(*(o - c).T), .05)[:, None]
    f = lambda k, z: np.column_stack([c + (o - c) * (1 - k / d), np.full(len(o), z)])
    h = lambda z: np.column_stack([c + (o - c) * .5, np.full(len(o), z)])
    r = [np.array([[*c, z0]]), h(z0), f(rnd, z0), f(rnd * .3, z0 + rnd * .3), f(0, z0 + rnd)]
    r += [f(0, z) for z in np.linspace(z0 + rnd, z1 - rnd, rows)[1:]]
    r += [f(rnd * .3, z1 - rnd * .3), f(rnd, z1), h(z1), np.array([[*c, z1]])]
    g = _stitch(r, False, 180)
    g.p0 = g.v.copy()
    return g


def quad(m, legs, trunk='hips'):
    """Bones and pins for legs: {name: [hip, knee, ankle]} of the left side; three bones each, name1..3."""
    for k, q in legs.items():
        m.bone(f'{k}1.L', q[0], q[1], trunk)
        m.bone(f'{k}2.L', q[1], q[2], f'{k}1.L')
        m.bone(f'{k}3.L', q[2], np.add(q[2], (0, -.18, -q[2][2] * .6)), f'{k}2.L')


def plant(m, pose, feet, knees=(.25, -1, 0), toes=10):
    """Puts the ankles of quad() legs down: feet = {name: (left xyz, right xyz)}; soles flat."""
    f = lambda a: ((0, 0, 1), (math.sin(math.radians(a)), -math.cos(math.radians(a)), 0))
    for k, (l, r) in feet.items():
        pose = P(m, pose, L=l, R=r, out=knees[k] if isinstance(knees, dict) else knees, chain=(f'{k}1', f'{k}2', f'{k}3'), hold=0, **{f'{k}3_L': f(toes), f'{k}3_R': f(-toes)})
    return pose


def pin(m, names):
    for k in names:
        for s in 'LR':
            m.ik(k + s, (f'{k}1.{s}', f'{k}2.{s}', f'{k}3.{s}'))


def rod(a, b, r, sides=8):
    return tube([a, b], [r, r], sides, 1, 'round')


# ================================================================ effects

CONFETTI = (ORANGE, CHALK, INK, PEACH)


def net(m, bone, at, w=2.2, h=1.7, cells=(9, 7), colour=CHALK):
    """The ward of the family: a goal springs up. Two posts, a bar, and a net that bellies back."""
    x0, y0, z0 = at
    f = lambda u, v: np.array((x0 + (u - .5) * w, y0 + .34 * math.sin(math.pi * u) * math.sin(math.pi * min(v * .9, 1)), z0 + (v - .5) * h))
    out = []
    for i in range(cells[0] + 1):
        u = i / cells[0]
        out.append(tube([f(u, v) for v in np.linspace(0, 1, 6)], .011, 4, 1, 'none').paint(colour, .55))
    for j in range(1, cells[1]):
        v = j / cells[1]
        out.append(tube([f(u, v) for u in np.linspace(0, 1, 8)], .011, 4, 1, 'none').paint(colour, .55))
    p = [(-.5, -.5), (-.5, .5), (.5, .5), (.5, -.5)]
    for a, b in zip(p[:-1], p[1:]):
        out.append(rod((x0 + a[0] * w, y0, z0 + a[1] * h), (x0 + b[0] * w, y0, z0 + b[1] * h), .05).paint(ORANGE, .95))
    g = join(out)
    m.add(g.use('fx'), bone, fx=True)


def rings(m, bone, at, rs=((.6, .06, ORANGE), (.85, .035, CHALK)), flat=False):
    for r, w, c in rs:
        g = ring(r, w, 44, 8)
        m.add((g if flat else g.rot(90)).move(*at).paint(c, alpha=.8).use('fx'), bone, fx=True)


# ================================================================ balls: painters for ball(r) in its own coordinates

def _unit(t):
    n = np.sqrt(t.x ** 2 + t.y ** 2 + t.z ** 2) + 1e-6
    return t.x / n, t.y / n, t.z / n


def basket(r):
    def fn(t):
        u, v, w = _unit(t)
        tone(t)
        bow = lambda s: np.abs(np.arccos(np.clip(s * u, -1, 1)) - math.radians(48))
        for d in (np.abs(v), np.abs(w), bow(1), bow(-1)):
            t.shade(.3, t.soft(.05 * r - d * r + .012, .02), DUSK).paint(INK, t.soft(.034 * r + .004 - d * r, .004)).raise_(-.010, t.soft(.04 * r - d * r, .01))
        t.shade(.4, t.hollow, DUSK)
    return fn


def soccer(r, patch=INK, base=CHALK):
    f = (1 + 5 ** .5) / 2
    a = np.array([(0, s, q * f) for s in (1, -1) for q in (1, -1)])
    ico = np.vstack([a, a[:, [1, 2, 0]], a[:, [2, 0, 1]]])
    ico /= np.linalg.norm(ico, axis=1, keepdims=True)
    hexa = np.array([ico[i] + ico[j] + ico[k] for i in range(12) for j in range(i) for k in range(j)
                     if min(ico[i] @ ico[j], ico[j] @ ico[k], ico[i] @ ico[k]) > .4])
    hexa /= np.linalg.norm(hexa, axis=1, keepdims=True)

    def fn(t):
        p = np.stack(_unit(t), 1)
        t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (0, base), (1, '#ffffff')]))
        d = np.hstack([np.arccos(np.clip(p @ ico.T, -1, 1)) + .035, np.arccos(np.clip(p @ hexa.T, -1, 1))])
        o = np.sort(d, axis=1)
        five = d[:, :12].min(1) <= o[:, 0] + 1e-6
        e = (o[:, 1] - o[:, 0]) * r * .6
        t.paint(patch, five * 1.).shade(.55, t.soft(.010 - e, .005), INK).raise_(-.008, t.soft(.014 - e, .010)).shade(.4, t.hollow, DUSK)
    return fn


def curve_ball(r, base=CHALK, line=ORANGE, stitched=True):
    """Baseball, or with a plain chalk line the tennis ball."""
    def fn(t):
        u, v, w = _unit(t)
        if base == CHALK:
            t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (0, CHALK), (1, '#ffffff')]))
        else:
            tone(t)
        d = np.abs(w - .92 * (u * u - v * v)) / 1.7 * r
        if stitched:
            s = np.arctan2(v, u) * r * 1.6
            t.paint(line, t.soft(.034 - d, .004) * t.stripes(s, .062, .32, soft=.005)).paint(line, t.soft(.010 - d, .003))
        else:
            t.paint(line, t.soft(.022 - d, .004))
        t.shade(.4, t.hollow, DUSK)
    return fn


def volley(r):
    def fn(t):
        p = np.stack(_unit(t), 1)
        k = np.abs(p).argmax(1)
        c = p[np.arange(len(p)), (k + 1) % 3] / np.abs(p).max(1)
        o = np.abs(c)
        tone(t)
        t.paint(t.ramp(t.n[:, 2], [(-1, '#0c1122'), (.1, INK), (1, STEEL)]), t.soft((c - .34) * r * .7, .004)).paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (0, CHALK), (1, '#ffffff')]), t.soft((-.34 - c) * r * .7, .004))
        q = np.sort(np.abs(p), axis=1)
        e = np.minimum((q[:, 2] - q[:, 1]) * r, np.abs(o - .34) * r * .7)
        t.shade(.6, t.soft(.009 - e, .005), INK).raise_(-.008, t.soft(.012 - e, .010)).shade(.4, t.hollow, DUSK)
    return fn


def bowl(r):
    def fn(t):
        u, v, w = _unit(t)
        tone(t, '#0c1122', INK, STEEL, '#070a14')
        t.paint(ORANGE, t.soft(.05 * r + .006 - np.abs(w - .1) * r, .004)).shade(.4, t.hollow, '#070a14')
    return fn


# ================================================================ second round: armoured beasts. Cool, not creepy (_COOL.md, _DUEL.md)
# A Champ is modelled in its fighting stance. body() melts the big forms, wrap() lays armour on them, limb() plants feet and holds hands,
# play() moves everything by true positions; tails, capes, banners swing behind on springs.

from human import Act, sweep as strip, pchip, quat, crescent, disc_ring                                  # noqa: E402
from mathutils.kdtree import KDTree                                                                       # noqa: E402

V3 = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
GOLD3 = ('#8a4210', '#e79a22', '#ffdf86')
ORANGE3 = ('#a23a08', '#f47b20', '#ffb869')
INK3 = ('#0d1226', '#202b4e', '#4b5c88')
CHALK3 = ('#b79f92', '#f1e6d4', '#fffaf0')
LAMP = '#ffe9a0'


def forged(cols, trim=None, w=.030, inset=0., band=.72, shadow=None, pat=None, light='#fff4dc'):
    """Painter of a plate for wrap(): dark below, light above, one bright band, one trim line along the edge, a thin groove inside it."""
    def fn(t, u, v, e):
        up = t.n[:, 2]
        t.paint(t.ramp(up * .75 + (.5 - v) * .5, [(-.9, cols[0]), (.05, cols[1]), (.95, cols[2])]))
        if pat:
            pat(t, u, v, e)
        t.light(.20, np.exp(-((v - (1 - band)) / .10) ** 2) * (np.abs(u) < .9), light)
        t.shade(.5, t.hollow, shadow or cols[0])
        if trim:
            k = t.soft(w - e, .003)
            t.shade(.45, t.soft(w * 1.75 - e, .008) * (1 - k), cols[0])
            t.paint(t.ramp(up, [(-.8, trim[0]), (.1, trim[1]), (.9, trim[2])]), k).raise_(.010, t.soft(w - e, .010))
        if inset:
            g = t.soft(.007 - np.abs(e - inset), .003)
            t.shade(.6, g, cols[0]).raise_(-.007, g)
    return fn


def fang_row(P, N, size, w=.42, sides=7, col='#fff2d8', bend=.18):
    """One row of teeth as one part: points P, directions N, sizes; each slightly curved, thick at its root."""
    out = []
    for p, n, s in zip(P, N, size):
        n = unit(n)
        b = np.array([0, 1, 0]) * s * bend
        out.append(tube([p - n * s * .25, p + n * s * .35, p + n * s * .75 + b * .5, p + n * s + b], [s * w * .5, s * w * .42, s * w * .22, s * .02], sides, 2))
    return join(out).paint(col).use('bone').surface('smooth').tile('bone', plain=True)


class Champ(Monster):
    def __init__(s, slug, name, **info):
        super().__init__(slug, name, deck='Sports', **info)
        s.limbs, s.soft, s.base, s.fx_ = {}, [], {}, []

    # ---- skeleton
    def limb(s, name, pts, parent, pole, foot=True):
        """Three bones and a pin: pts = [root, joint, wrist or hock, tip] of the left side."""
        q = [V3(*p) for p in pts]
        for i in range(3):
            s.bone(f'{name}{i + 1}.L', q[i], q[i + 1], parent if i == 0 else f'{name}{i}.L')
            f = V3(-1, 1, 1)
            s.bone(f'{name}{i + 1}.R', q[i] * f, q[i + 1] * f, (forge_flip(parent) if i == 0 else f'{name}{i}.R'))
        for k in 'LR':
            s.limbs[name + k] = (tuple(f'{name}{i}.{k}' for i in (1, 2, 3)), parent if k == 'L' else forge_flip(parent), V3(*pole) * (1 if k == 'L' else V3(-1, 1, 1)), foot)

    # ---- skin
    def melt(s, parts, voxel=.03, smooth=8, tris=9000):
        g = fuse(parts, voxel=voxel, smooth=smooth, tris=tris)
        s.tree = BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)
        return g

    def body(s, g, names, limb=.8, power=5):
        """Weights by the nearest bones; no left limb pulls at the right side."""
        d = []
        for n in names:
            p, q, _ = s.bones[n]
            e = q - p
            k = np.clip(((g.v - p) @ e) / (e @ e), 0, 1)
            d.append(np.linalg.norm(g.v - (p + k[:, None] * e), axis=1) + 1e-3)
        d = np.array(d)
        w = (d.min(0) / d) ** power
        x = g.v[:, 0]
        for i, n in enumerate(names):
            if n[-2:] in ('.L', '.R'):
                w[i] *= smoothstep(x if n.endswith('.L') else -x, -.02, .10) * limb
        w = np.where(w.max(0) < .03, (d.min(0) / d) ** power, w)
        E = np.array([(a, b) for f in g.f for a, b in zip(f, f[1:] + f[:1])])
        deg_ = np.bincount(E.ravel(), minlength=len(g.v))

        def cut(w):
            c = np.sort(w, 0)[-4]
            w = np.where((w < c) | (w < .02), 0, w)
            return w / w.sum(0)
        w = cut(w)
        for _ in range(5):
            m = np.stack([np.bincount(E[:, 0], r[E[:, 1]], len(g.v)) + np.bincount(E[:, 1], r[E[:, 0]], len(g.v)) for r in w])
            w = .5 * w + .5 * m / np.maximum(deg_, 1)
        w = cut(w)
        assert np.isfinite(w).all(), 'a part of the skin has no bone'
        g.w = ('map', {n: w[i] for i, n in enumerate(names) if w[i].max() > 0}, 0)
        s.kd = KDTree(len(g.v))
        for i, v in enumerate(g.v):
            s.kd.insert(v, i)
        s.kd.balance()
        s.W, s.WN = w.T, names
        return s.add(g)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)

    def ride(s, g, at=None, **kw):
        """A part that moves exactly with the skin below it; at: a hard part that moves as one, with the skin at that place."""
        w = np.zeros((len(g.v), len(s.WN)))
        for i, v in enumerate(g.v if at is None else [at]):
            for _, k, d in s.kd.find_n(v, 6):
                w[i] += s.W[k] / (d * d + 1e-5)
        if at is not None:
            w[:] = w[0]
        c = np.sort(w, 1)[:, -4:-3] if w.shape[1] > 3 else 0
        w = np.where(w < c, 0, w)
        w /= w.sum(1, keepdims=True)
        g.w = ('map', {n: w[:, i] for i, n in enumerate(s.WN) if w[:, i].max() > 0}, 0)
        return s.add(g, **kw)

    # ---- armour
    def wrap(s, p, q, front, half, paint, lift=.03, bulge=.03, thick=.035, tip=(0, 0), flare=(0, 0), n=(14, 18), mat='metal', tile_='brushed', bone=None, mirror=False, reach=1.2, turn=0, least=0.):
        """A plate laid round the axis p -> q: `front` is where its middle looks, half its half angle in degrees (a number or fn(v)), tip how far its
        first and last edge run out to a point (metres), flare how far these edges stand off. paint(t, u -1..1, v 0..1, e metres to the edge)."""
        p, q = V3(*p), V3(*q)
        ax = unit(q - p)
        L = np.linalg.norm(q - p)
        f = unit(V3(*front) - ax * (V3(*front) @ ax))
        g_ = np.cross(ax, f)
        U, V_ = np.linspace(-1, 1, n[1]), np.linspace(0, 1, n[0])
        H = [math.radians(half(v) if callable(half) else half) for v in V_]
        R, C, D = np.zeros((n[0], n[1])), np.zeros((n[0], n[1], 3)), np.zeros((n[0], n[1], 3))
        for i, v in enumerate(V_):
            for j, u in enumerate(U):
                k = v * L + (1 - abs(u) ** 1.25) * (tip[1] * v ** 2 - tip[0] * (1 - v) ** 2)
                a = H[i] * u + math.radians(turn)
                C[i, j], D[i, j] = p + ax * k, math.cos(a) * f + math.sin(a) * g_
                h = s.tree.ray_cast(Vector(C[i, j]), Vector(D[i, j]))
                R[i, j] = np.linalg.norm(V3(*h[0]) - C[i, j]) if h[0] is not None else np.nan
        md = np.nanmedian(R)
        R = np.clip(np.where(np.isnan(R), md, R), least, md * 1.0 + reach * md)
        for r in range(6):
            Q = np.pad(R, 1, 'edge')
            A_ = (Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 4
            R = np.maximum(R, A_) if r < 3 else .5 * R + .5 * A_
        uu, vv = np.meshgrid(U, V_)
        off = lift + bulge * (1 - uu ** 2) * np.sin(np.pi * np.clip(vv, 0, 1)) + flare[0] * (1 - vv) ** 3 + flare[1] * vv ** 3
        X = C + D * (R + off)[..., None]
        fc = [(i * n[1] + j, i * n[1] + j + 1, (i + 1) * n[1] + j + 1, (i + 1) * n[1] + j) for i in range(n[0] - 1) for j in range(n[1] - 1)]
        g = Geo(X.reshape(-1, 3), fc, sharp=180)
        if (g.normals() * D.reshape(-1, 3)).sum(1).mean() < 0:
            g.f = [z[::-1] for z in g.f]
        nrm = g.normals()
        wid = np.array(H) * (R + off).mean(1)
        g.p0 = np.stack([uu.ravel(), 0 * uu.ravel(), vv.ravel()], 1)
        inner = Geo(g.v - nrm * thick, [z[::-1] for z in g.f], sharp=180)
        inner.p0 = g.p0 + V3(0, .2, 0)
        rim = [i for i in range(n[1])] + [i * n[1] + n[1] - 1 for i in range(1, n[0])] + [(n[0] - 1) * n[1] + j for j in range(n[1] - 2, -1, -1)] + [i * n[1] for i in range(n[0] - 2, 0, -1)]
        N_ = len(g.v)
        out = g + inner
        fl = nrm.reshape(n[0], n[1], 3)
        k = [(a, b, b + N_, a + N_) for a, b in zip(rim, rim[1:] + rim[:1])]
        a, b, c_, d_ = k[0]
        fn_ = np.cross(out.v[b] - out.v[a], out.v[d_] - out.v[a])
        if fn_ @ (out.v[a] - X.reshape(-1, 3).mean(0)) < 0:
            k = [z[::-1] for z in k]
        out.f += k
        out.sharp = 55

        def fn(t):
            u, v = np.clip(t.x, -1, 1), np.clip(t.z, 0, 1)
            w = np.interp(v, V_, wid)
            e = np.minimum(np.minimum((1 - np.abs(u)) * w, v * L), (1 - v) * L)
            paint(t, u, v, np.where(t.y > .1, 9, e))
            t.shade(.55, t.y > .1, INK)
        out = out.paint('#ffffff').use(mat).surface('smooth').tile(tile_, plain=True).brush(fn)
        if bone:
            s.add(out, bone, mirror=mirror)
        else:
            s.ride(out)
            if mirror:
                s.ride(out.mirrored())
        return X

    def horn(s, path, r, bone, paint=None, sides=12, res=5, mat='bone', mirror=True, section=None, tile_='bone'):
        g = tube(path, r, sides, res, sharp=60 if section is None else 30, section=section)
        P_ = spline(np.asarray(path, float), 8)
        Lg = np.linalg.norm(np.diff(P_, axis=0), axis=1).sum()

        def ivory(t):
            k = np.clip(t.z / Lg, 0, 1)
            t.paint(t.ramp(k, [(0, '#8a5a3c'), (.25, '#dcbf98'), (.7, CHALK), (1, '#ffffff')])).shade(.4, t.hollow, DUSK)
            a = np.exp(-(((k * 9) % 1 - .5) / .16) ** 2) * (k < .55)
            t.shade(.22, a, DUSK).raise_(-.006, a)
        return s.add(g.paint('#ffffff').use(mat).surface('smooth').tile(tile_, plain=True).brush(paint or ivory), bone, mirror=mirror)

    def slit(s, bone, at, look, size, slant=22, glow=LAMP, h=.30, mirror=True, lift=.004, up=(0, 0, 1)):
        """The eye: a straight-lidded slit of light, longer than high, falling towards the nose; dark round it."""
        o = np.array([(-1, -.10), (-.2, .30), (.95, .62), (1.02, .40), (.45, -.18), (-.35, -.36)]) * (1, h / .42)
        g = plate(o * size, size * .16, size * .10, rings=2, res=2).rot(0, 0, 0)
        g = g.rot(0, -(slant - 14), 0).aim(V3(*at) + unit(look) * lift, up, look)
        s.add(g.paint(glow).use('glow:' + glow), bone, mirror=mirror)

    # ---- moves
    def ready(s, pose=None, limbs=None):
        """pose: bone angles of the stance; limbs: {'legL': (x, y, z)} offsets, or dict(g=, c=, r=)."""
        s.stance(pose or {})
        s.base = {k: (v if isinstance(v, dict) else dict(g=v)) for k, v in (limbs or {}).items()}

    def play(s, name, L, keys, limbs=None, fx=None, loop=False, soft=None, **events):
        """keys: {frame: {bone: (x, y, z) or dict(rot, loc, scale)}}. limbs: {'legL': {frame: dict(g, w, c, r)}}: feet stand (w 1) g metres from
        their stance, or are carried by the body (w 0) c metres from their place there; hands are carried; r turns foot or hand. fx: like keys."""
        K = {f: dict(p) for f, p in keys.items()}
        for f, p in (fx or {}).items():
            if 0 <= f < L:
                K.setdefault(f, {}).update(p)
        fr, F, ident = np.arange(L + 1), {}, Quaternion()
        for l, (_, _, _, foot) in s.limbs.items():
            F[l] = {}
            b = s.base.get(l, {})
            for w, dflt in (('g', (0, 0, 0)), ('c', (0, 0, 0)), ('w', (1. if foot else 0.,)), ('r', (0, 0, 0))):
                t = {f: (v[w] if np.ndim(v[w]) else (v[w],)) for f, v in (limbs or {}).get(l, {}).items() if w in v}
                t.setdefault(0, t.get(L, dflt) if loop else dflt)
                t.setdefault(L, dflt)
                x = sorted(t)
                F[l][w] = np.stack([pchip(x, [float(t[q][i]) for q in x], fr) for i in range(len(dflt))], 1) + (np.array(b.get(w, 0)) if w != 'w' else 0)

        def live(act, f):
            for l, (bn, par, pole, foot) in s.limbs.items():
                rest = s.bones[bn[2]][0]
                w = min(max(F[l]['w'][f, 0], 0), 1)
                D = act.d(par)
                Q0 = D.to_quaternion()
                T = Vector(rest + F[l]['g'][f])
                C_ = D @ Vector(rest + F[l]['c'][f] + (0 if foot else F[l]['g'][f]))
                Q = ident.slerp(Q0, 1 - w) @ quat(tuple(F[l]['r'][f]))
                act.reach(*bn, C_.lerp(T, w), Q0 @ Vector(pole), Q)
        act = Act(s, L, K, live, [dict(c) for c in (soft if soft is not None else s.soft)], loop)
        s.clip(name, L, act.done(), loop=loop, **events)

    def finish(s, card=None, **kw):
        if '--trial' in sys.argv and card:                                    # a stamp-sized card, to find the framing
            card = dict(card, size=300)
        super().finish(card=card, **kw)


def forge_flip(n):
    return n[:-2] + '.R' if n.endswith('.L') else n[:-2] + '.L' if n.endswith('.R') else n


def show(bone, *k):
    """Keys of an effect: show('fx_x', (frame, scale), (frame, scale, loc) ...); hidden before the first and after the last."""
    out = {}
    a, z = k[0][0], k[-1][0]
    out[max(a - 1, 0)] = {bone: dict(scale=HIDDEN, loc=k[0][2] if len(k[0]) > 2 else (0, 0, 0))}
    for q in k:
        out[q[0]] = {bone: dict(scale=q[1], loc=q[2] if len(q) > 2 else (0, 0, 0))}
    out[z + 1] = {bone: dict(scale=HIDDEN, loc=k[-1][2] if len(k[-1]) > 2 else (0, 0, 0))}
    return out


def merge(*ds):
    out = {}
    for d in ds:
        for f, p in d.items():
            out.setdefault(f, {}).update(p)
    return out


def shock(m, bone, at, R=1., cols=('#fff0cf', ORANGE), al=.65, w=.34, flat=True):
    """A soft ring, flat on the floor or upright before the figure."""
    m.bone(bone, at, V3(*at) + (0, 0, .4), 'root')
    g = disc_ring(R, w * R, 56, cols[0], cols[1], 0, 0)
    g.col[:, 3] = np.repeat([0, al, 0], len(g.v) // 3)
    m.add((g if flat else g.rot(90, 0, 0)).move(*at), bone, fx=True)


def cut(m, bone, at, R=1., a=(20, 165), w=.2, tilt=0, cols=('#fff4dc', PEACH, ORANGE), al=.8, yaw=0):
    """One soft moon-shaped trail behind a blow, upright before the figure."""
    m.bone(bone, at, V3(*at) + (0, 0, .4), 'root')
    m.add(crescent(R, a[0], a[1], w * R, cols, 36, al).rot(90, 0, 0).rot(0, tilt, 0).rot(0, 0, yaw).move(*at), bone, fx=True)


from mathutils import Matrix, Quaternion, Vector                                                          # noqa: E402
from mathutils.bvhtree import BVHTree                                                                     # noqa: E402


# ---------------------------------------------------------------- finished surfaces
def gild(g, extra=None, cols=GOLD3):
    def fn(t):
        t.paint(t.ramp(t.n[:, 2], [(-.9, cols[0]), (0, cols[1]), (.9, cols[2])]))
        if extra:
            extra(t)
        t.shade(.5, t.hollow, '#5a1c10')
    return g.paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(fn)


def lacquer(g, cols=ORANGE3, extra=None, shadow='#5a1420'):
    def fn(t):
        t.paint(t.ramp(t.n[:, 2], [(-.9, cols[0]), (0, cols[1]), (.95, cols[2])]))
        if extra:
            extra(t)
        t.shade(.5, t.hollow, shadow)
    return g.paint('#ffffff').use('bone').surface('smooth').tile('lacquer', plain=True).brush(fn)


def leather(g, cols=ORANGE3, extra=None, shadow='#4a1420'):
    lacquer(g, cols, extra, shadow)
    return g.use('skin').tile('leather', plain=True)


def own(g):
    """Paint follows the shape as it is now (after rot, warp)."""
    g.p0 = g.v.copy()
    return g


def claw_set(root, ways, size, w=.5, drop=(0, 0, -.35), cols=('#33426e', '#dcbf98', '#fffaf0')):
    """The claws of one hand or foot as one part: ways = [(direction, offset)...], each thick at the root and bent to a point."""
    out = []
    for d, o in ways:
        p, d = V3(*root) + V3(*o), unit(d)
        out.append(tube([p - d * size * .1, p + d * size * .40 + V3(0, 0, size * .16), p + d * size * .80 + V3(0, 0, size * .08), p + d * size + V3(*drop) * size * .55], [size * w * .42, size * w * .40, size * w * .20, size * .02], 9, 4))
    g = join(out).paint('#ffffff').use('bone').surface('smooth').tile('bone', plain=True)
    return g.brush(lambda t: t.paint(t.ramp(t.z / size, [(0, cols[0]), (.35, cols[1]), (1, cols[2])])).shade(.4, t.hollow, INK))


def hide2(cols=('#0d1226', '#1d2747', '#33426e', '#5a6d9c'), belly=None, seams=None, extra=None, z0=.8, slope=.4, grain=.09):
    """The dark leather body under the armour: painted light from below to above, soft clouds, a sewn seam, a belly of straps."""
    def fn(t):
        x, y, z = t.wx, t.wy, t.wz
        up = t.n[:, 2]
        t.paint(t.ramp(up * .7 + (z - z0) * slope, [(-.9, cols[0]), (0, cols[1]), (.6, cols[2]), (1.1, cols[3])]))
        n = t.noise(grain, 4, 2)
        t.shade(.20, smoothstep(n, .1, .9), cols[0]).light(.06, smoothstep(-n, .2, .9), '#a9bce8').raise_(.005, n)
        if belly:
            k = (y / belly) % 1
            on = smoothstep(-up, .25, .6) * (z > .12)
            t.paint(t.ramp(k, [(0, '#8a3208'), (.3, '#e06a18'), (1, '#ffb869')]), on).raise_(.012, on * k).shade(.5, on * smoothstep(k, .16, 0), '#3a1020')
        if seams:
            seam(t, seams(x, y, z), z + y, thread=PEACH, shadow=cols[0], on=(up > -.3) * 1.)
        if extra:
            extra(t)
        t.shade(.55, t.hollow, '#0a0a20')
    return fn


# ================================================================ beasts on four legs
def beast4(m, spine, fore, hind, neck, tail, legs=(.15, .12, .085, .10), legs2=None, tris=6500, voxel=.028, extra=(), paint=None, tile_='hide', smooth=6, paw=.12, n_tail=5):
    """spine: [(y, z, half width, half height)...] from the breast to the rump; fore, hind: four points of the left leg (shoulder, elbow, wrist, toe);
    neck, tail: [(y, z, radius)...], the neck ends in the head. Makes bones body chest pelvis neck head tail1.. fore1.. hind1.., melts and paints the body."""
    ys = [q[0] for q in spine]
    mid = spine[len(spine) // 2]
    m.bone('root', (0, 0, 0), (0, 0, .25))
    m.bone('body', (0, mid[0], mid[1]), (0, mid[0] - .2, mid[1]), 'root')
    a, b = spine[1], spine[-2]
    m.bone('chest', (0, mid[0] - .02, mid[1]), (0, a[0], a[1]), 'body')
    m.bone('pelvis', (0, mid[0] + .02, mid[1]), (0, b[0], b[1]), 'body')
    N = [V3(0, y, z) for y, z, _ in neck]
    m.bone('neck', N[0], N[-1], 'chest')
    m.bone('head', N[-1], N[-1] + (0, -.4, 0), 'neck')
    T = spline([V3(0, y, z) for y, z, _ in tail], 8)
    k = np.linspace(0, len(T) - 1, n_tail + 1).round().astype(int)
    m.tail = m.chain('tail', [T[i] for i in k], 'pelvis')
    m.tailC = T
    m.limb('fore', fore, 'chest', (.15, 1, 0))
    m.limb('hind', hind, 'pelvis', (.15, -1, 0))
    P_ = [tube([V3(0, y, z) for y, z, _, _ in spine], [(w, h) for _, _, w, h in spine], 22, 6), tube(N, [r for _, _, r in neck], 18, 6), tube([V3(0, y, z) for y, z, _ in tail], [r for _, _, r in tail], 16, 6)]
    for pts, L, hd in ((fore, legs, False), (hind, legs2 or legs, True)):
        for q in (1, -1):
            f = V3(q, 1, 1)
            p = [V3(*c) * f for c in pts]
            in_ = V3(-q * L[0] * .55, .0, L[0] * .25)
            P_.append(tube([p[0] + in_, p[0], p[0] * .45 + p[1] * .55, p[1]], [(L[0] * .9, L[0] * 1.15), (L[0], L[0] * 1.35), (L[0] * .92, L[0] * 1.15), (L[1], L[1] * 1.05)], 16, 6, up=(0, -1, 0)))
            P_.append(tube([p[1] + (p[0] - p[1]) * .08, p[1] * .5 + p[2] * .5, p[2]], [L[1] * 1.05, L[1], L[2]], 14, 5))
            P_.append(tube([p[2] + (p[1] - p[2]) * .08, p[2] * .5 + p[3] * .5 * V3(1, 1, 1) + V3(0, .02, 0), V3(p[3][0], p[3][1], paw * .55)], [L[2], L[2] * .95, L[3]], 14, 4))
            P_.append(ball((paw * 1.05, paw * 1.35, paw * .62), 14, 9).move(p[3][0], p[3][1], paw * .58))
    g = m.melt(P_ + list(extra), voxel=voxel, smooth=smooth, tris=tris)
    g.v[:, 2] = np.where(g.v[:, 2] < .02, .02 * np.exp(np.minimum(g.v[:, 2] - .02, 0) / .02), g.v[:, 2])
    names = ['chest', 'pelvis', 'neck', 'head', *m.tail] + [f'{a}{i}.{k}' for a in ('fore', 'hind') for i in (1, 2, 3) for k in 'LR']
    m.body(g.paint('#ffffff').use('skin').surface('smooth').tile(tile_, plain=True).brush(paint), names)
    m.soft.append(dict(bones=m.tail, w=.40, z=.30, gain=1.0, amp=6, axis=(0, 0, 1), cycles=1, lag=.5, most=38))
    return g


FEET4 = ('foreL', 'foreR', 'hindL', 'hindR')


def bound(off, on, to, back=None, lift=.14, lean=25):
    """Feet of a leap on four legs: off at `off`, down at `on`, `to` metres further on; back = (off, on): the leap home."""
    F = {}
    for i, l in enumerate(FEET4):
        h = l[:4] == 'hind'
        a, b = off + (3 if h else 0) + i % 2, on + (3 if h else 0) + i % 2
        F[l] = {a: dict(g=(0, 0, 0), w=1, r=(0, 0, 0)), (a + b) // 2: dict(w=0, c=(0, lift if h else -lift, lift), r=(lean if h else -lean * .5, 0, 0)), b - 1: dict(g=(0, -to, 0)), b: dict(w=1, g=(0, -to, 0), c=(0, 0, 0), r=(0, 0, 0))}
        if back:
            a, b = back[0] + (0 if h else 2), back[1] + (2 if h else 0)
            F[l].update({a: dict(w=1, g=(0, -to, 0)), (a + b) // 2: dict(w=.15, c=(0, 0, lift * .5), g=(0, -to * .5, 0)), b - 1: dict(g=(0, 0, 0)), b: dict(w=1, g=(0, 0, 0), c=(0, 0, 0))})
    return F


def idle4(m, L=84, look=8, breath=.018, jaw=0, extra=None):
    q = L // 4
    K = {q: {'body': dict(loc=(0, 0, -breath)), 'neck': (2, 0, 0), 'head': (-2, 0, look * .6), 'jaw': (jaw, 0, 0)}, 2 * q: {'body': dict(loc=(breath, 0, 0)), 'chest': (0, 1.2, 0), 'neck': (0, 0, 0), 'head': (0, 0, look), 'jaw': (0, 0, 0)},
         3 * q: {'body': dict(loc=(0, 0, -breath)), 'neck': (2, 0, 0), 'head': (-2, 0, -look * .4), 'jaw': (jaw, 0, 0)}}
    if 'jaw' not in m.bones:
        for p in K.values():
            p.pop('jaw')
    m.play('idle', L, merge(K, extra or {}), loop=True)


def brace4(m, L=60, low=.14, head=16, fx=None, extra=None, wide=.05, guard=(7, 38)):
    K = {7: {'body': dict(loc=(0, .06, -low), rot=(3, 0, 0)), 'neck': (head * .5, 0, 0), 'head': (head * .5, 0, 0)}, 14: {'body': dict(loc=(0, .10, -low * 1.1), rot=(3, 0, 0)), 'neck': (head * .55, 0, 0), 'head': (head * .55, 0, 0)},
         guard[1]: {'body': dict(loc=(0, .06, -low), rot=(3, 0, 0)), 'neck': (head * .5, 0, 0), 'head': (head * .5, 0, 0)}, guard[1] + 9: {'body': dict(loc=(0, -.03, .02), rot=(-2, 0, 0)), 'neck': (-4, 0, 0), 'head': (-6, 0, 0)}}
    F = {l: {6: dict(g=(wide * (1 if l[-1] == 'L' else -1), 0, 0)), guard[1]: dict(g=(wide * (1 if l[-1] == 'L' else -1), 0, 0))} for l in FEET4}
    m.play('defend', L, merge(K, extra or {}), F, fx, guard=guard)


def rise4(m, L=60, low=.26, up=14, fx=None, extra=None, jaw=26, rear=0):
    """summon: pressed to the floor, then up with a roar at the sky."""
    j = 'jaw' in m.bones
    J = lambda a: {'jaw': (a, 0, 0)} if j else {}
    K = {0: {'body': dict(loc=(0, .12, -low), rot=(5, 0, 0)), 'neck': (22, 0, 0), 'head': (18, 0, 0)}, 13: {'body': dict(loc=(0, .14, -low * 1.05), rot=(5, 0, 0)), 'neck': (23, 0, 0), 'head': (18, 0, 0), **J(0)},
         24: {'body': dict(loc=(0, -.04, .05 + rear * .006), rot=(-up * .4 - rear, 0, 0)), 'neck': (-up, 0, 0), 'head': (-up * 1.2, 0, 0), **J(jaw)}, 38: {'body': dict(loc=(0, -.03, .03 + rear * .004), rot=(-up * .3 - rear * .8, 0, 0)), 'neck': (-up * .8, 0, 0), 'head': (-up, 0, 0), **J(jaw * .8)},
         49: {'body': dict(loc=(0, 0, -.04)), 'neck': (2, 0, 0), 'head': (0, 0, 0), **J(0)}}
    m.play('summon', L, merge(K, extra or {}), None, fx)
