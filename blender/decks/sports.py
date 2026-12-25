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
