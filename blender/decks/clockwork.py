"""The workshop of the Clockwork deck: dials, our own numerals, blue steel hands, wheels that mesh, winding keys, lamps for eyes, and the paint. See clockwork.md.

    c = Clock('slug', 'Name, Title', H=1.7, ...)          # H: height, for the light from foot to head
    c.dial('d', at, normal, R)                            # enamel dial with bezel and two hands: bones d_h, d_m
    a = c.gear('a', at, normal, R, 18); c.mesh('b', a, 40, 12)   # b touches a at 40 degrees (clockwise from its top), the teeth interlock
    c.key('key', at, normal, .2)
    c.play('idle', 120, {frame: {bone: (x, y, z)}}, turn=.., hands=..)

Flat things are modelled in the plane x, z with their face towards -y ("board"); board(g, at, normal, up) sets them in place.
Clock angles run clockwise from twelve, as seen by whoever looks at the face.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

WALNUT, WALNUT_HI, WALNUT_LO = '#a35f38', '#d2935c', '#64311f'
BRASS, BRASS_HI, BRASS_LO = '#e0ab48', '#ffe2a0', '#96601f'
COPPER, COPPER_HI, COPPER_LO = '#c8744e', '#f2a981', '#7c3827'
ENAMEL, ENAMEL_LO = '#fbf5e8', '#d8c9bd'
NIGHT, NIGHT_HI, NIGHT_LO = '#22397f', '#4a72c8', '#131b4c'
STEEL, STEEL_HI, STEEL_LO = '#2c59cf', '#86aeff', '#182c78'
INK = '#1c2a62'
WINE = '#6a1f3a'
GOLD_FX = 'fx:#ffcf70'
BLUE_FX = 'fx:#7fb0ff'
A = lambda *q: np.array(q, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
HEIGHT = [1.7]


def about(axis, deg):
    """A turn about any axis as the angles (x, y, z) that forge wants."""
    return tuple(math.degrees(q) for q in Quaternion(Vector(unit(axis)), math.radians(deg)).to_euler('XYZ'))


def frame(normal, up=(0, 0, 1)):
    y = -unit(normal)
    z = np.asarray(up, float) - y * (np.asarray(up, float) @ y)
    z = unit(z if np.linalg.norm(z) > 1e-4 else A(0, 1, 0) - y * y[1])
    return np.array([np.cross(y, z), y, z])


def board(g, at, normal, up=(0, 0, 1)):
    g.v = g.v @ frame(normal, up) + np.asarray(at, float)
    return g


def fresh(g):
    """The painter's own coordinates of the part are those it has now."""
    g.p0 = g.v.copy()
    return g


def join(gs):
    g = gs[0]
    for q in gs[1:]:
        g = g + q
    return g


def disc(profile, seg=48, res=1, sharp=40):
    """A turned part, (radius, height towards the viewer), on the board."""
    return fresh(lathe(profile, seg, res, sharp).rot(x=90))


# ================================================================ paint
def way(x, y, pts, close=False):
    d = np.full(len(x), 9., np.float32)
    p = np.asarray(pts, float)
    for a, b in zip(p[:-1] if not close else p, p[1:] if not close else np.roll(p, -1, 0)):
        e = b - a
        k = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - k * e[0], y - a[1] - k * e[1]))
    return d


def rbox(a, b, w, h, r=.02):
    """Metres inside a rounded box w x h around the middle of a, b."""
    x, y = np.abs(a) - w / 2 + r, np.abs(b) - h / 2 + r
    return -(np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - r)


def light(t, low=.62, tint='#7a3050', hollow=.6, band=.14):
    """Step one and two of every surface: darker towards the feet, richer in the hollows, a warm band on the upper shoulder of the form."""
    k = np.interp(t.wz / HEIGHT[0], [0, .42, .8], [low, .86, 1.])
    t.col = t.col * k[:, None].astype(np.float32)
    t.shade(hollow, t.hollow, tint)
    t.light(band, smoothstep(t.n[:, 2], .35, .95))
    return t


def walnut(t, along='z', scale=1., seed=0, figure=None, lo=WALNUT_LO, mid=WALNUT, hi=WALNUT_HI, lit=True):
    """Polished walnut: long soft veins along one direction of the part, and the arches of a plain-sawn board around `figure` (two coordinates of the board)."""
    h = HEIGHT[0]
    st = {'x': (9, 1, 1), 'y': (1, 9, 1), 'z': (1, 1, 9)}[along]
    v = t.noise(.055 * h * scale, seed + 3, 2, None, st)
    b = t.noise(.16 * h * scale, seed + 8, 1, None, tuple(1 + (q - 1) * .35 for q in st))
    t.paint(t.ramp(v * .7 + b * .55, [(-1, lo), (-.25, mid), (.35, '#b87043'), (1, hi)]))
    if figure is not None:
        a, c, x0, y0 = figure
        r = np.hypot((a - x0) * 1., (c - y0) * .22) + t.noise(.2 * h, seed, 1) * .012 * h
        s = t.stripes(r, .036 * h * scale, .34, soft=.004 * h, taper=np.clip(1.25 - r / (.17 * h * scale), 0, 1))
        t.shade(.5, s, '#5a1f24')
    if lit:
        light(t, tint='#7a2438')
    return t


def brass(t, lo=BRASS_LO, mid=BRASS, hi=BRASS_HI, lit=True, hollow=.75):
    """Satin brass: light on top, a warm brown below, no grain."""
    n = t.n[:, 2] * .7 - t.n[:, 1] * .25
    t.paint(t.ramp(n, [(-.9, lo), (-.1, mid), (.55, mid), (1, hi)]))
    if lit:
        light(t, .7, '#8a3a2a', hollow, .12)
    return t


copper = lambda t, **k: brass(t, COPPER_LO, COPPER, COPPER_HI, **k)


def steel(t, lit=True):
    """Blued steel: deep in the shade, a clear cornflower ridge where it looks up."""
    n = t.n[:, 2] * .8 - t.n[:, 1] * .3
    t.paint(t.ramp(n, [(-.9, STEEL_LO), (0, STEEL), (.7, '#3f74ea'), (1.1, STEEL_HI)]))
    return light(t, .75, '#3a1f7a', .5, .1) if lit else t


def night(t, lit=True):
    """Midnight blue enamel, over a ground that shines through where it looks up."""
    n = t.n[:, 2]
    t.paint(t.ramp(n, [(-1, NIGHT_LO), (-.1, NIGHT), (.5, '#2d4c9e'), (1, NIGHT_HI)]))
    return light(t, .66, '#3a1460', .6, .06) if lit else t


def guilloche(t, x, y, on=1., n=24, amp=.2, R=.3, waves=3, relief=.004):
    """Engine-turned rays that swing as they run outwards."""
    r, a = np.hypot(x, y), np.arctan2(x, y)
    w = np.sin(a * n + np.sin(r / R * waves * np.pi) * 1.5)
    k = smoothstep(w, -.35, .35).astype(np.float32) * on * smoothstep(r, .1 * R, .3 * R)
    t.light(amp, k).shade(amp * .8, (on - k) * smoothstep(r, .1 * R, .3 * R), '#5a4a8a')
    t.raise_(relief, k)
    return t


def basket(t, u, v, size=.1, on=1., amp=.16):
    """The other pattern of the engine-turner: small woven squares, for bands."""
    i, j = np.floor(u / size), np.floor(v / size)
    f = np.where((i + j) % 2 > 0, u / size - i, v / size - j)
    k = smoothstep(np.sin(f * np.pi), .25, .8).astype(np.float32) * on
    t.light(amp, k).shade(amp * 1.5, on - k, '#5a3a6a').raise_(.004, k)
    return t


# our own hour marks: a lozenge for every quarter, and one or two strokes for the hours that have passed since. They read the same from every side.
_I = lambda x: [(x, -.5), (x, .5)]
NUMERALS = {n: [_I(0)] if n % 3 == 1 else [_I(-.24), _I(.24)] for n in range(1, 12) if n % 3}
NUMERALS[12] = [_I(-.66), _I(.66)]


def sign(t, x, y, s, colour=INK, on=1.):
    """The sign of the family: the anchor of an escapement riding on a wheel of which one sees a dot. s = its width."""
    x, y = x / s, y / s
    r, a = np.hypot(x, y + .1), np.arctan2(x, y + .1)
    arch = t.soft((.085 - np.abs(r - .4)) * s) * (np.abs(a) < 1.35)
    m = np.maximum.reduce([arch, t.soft((.075 - way(x, y, [(-.385, -.06), (-.24, -.26)])) * s), t.soft((.075 - way(x, y, [(.385, -.06), (.24, -.26)])) * s), t.soft((.075 - way(x, y, [(0, .3), (0, .55)])) * s), t.soft((.12 - np.hypot(x, y + .16)) * s)]) * on
    t.paint(colour, m)
    return t


def enamel(R, hours=range(1, 13), num=.17, place=.70, lit=False, marks=True, cracks=True, centre=True, tint=None, crest=True):
    """The painter of a dial of radius R: white enamel, a minute ring, the numerals, an engine-turned middle, a few hairlines of age."""
    def fn(t):
        x, y = t.x, t.z
        r, a = np.hypot(x, y), np.arctan2(x, y)
        if lit:
            t.paint(t.ramp(r / R, [(0, '#fffdf2'), (.65, '#fff6cf'), (1, '#ffdc86')]))
        else:
            t.paint(t.ramp(r / R, [(0, '#fffaf0'), (.75, ENAMEL), (1, ENAMEL_LO)]))
            t.shade(.16, smoothstep(-t.wz, -.5 * HEIGHT[0], 0), '#7a5a9a')
        if centre:
            c = t.soft(.44 * R - r)
            t.paint('#f6e2b4' if not lit else '#ffe2a0', c * .8)
            guilloche(t, x, y, c, 18, .3, .44 * R, 2.2, .003)
            t.paint(BRASS, t.band(r, .44 * R, .035 * R)).raise_(.004, t.band(r, .44 * R, .04 * R))
        w = max(.022 * R, .0042 * HEIGHT[0])
        if marks:
            for q in (.875, .965):
                t.paint(INK, t.band(r, q * R, w))
            k = np.round(a / (np.pi / 30))
            five = k % 5 == 0
            d = np.abs(a - k * np.pi / 30) * r
            t.paint(INK, t.soft(np.where(five, .026 * R, .010 * R) - d) * t.soft(.0475 * R - np.abs(r - .92 * R)))
        h = np.round(a / (np.pi / 6)).astype(int) % 12
        for n in hours:
            k = np.nonzero(h == n % 12)[0]
            if not len(k):
                continue
            da = a[k] - n * np.pi / 6
            u, v = r[k] * np.sin(da) / (num * R), (r[k] * np.cos(da) - place * R) / (num * R)
            fat = .125 if n % 3 else .15
            m = np.zeros(len(r), np.float32)
            if n in NUMERALS:
                m[k] = smoothstep((fat - np.min([way(u, v, p) for p in NUMERALS[n]], 0)) * num * R, -t.px, t.px)
            if n % 3 == 0:
                m[k] = np.maximum(m[k], smoothstep((1 - np.abs(u) / .46 - np.abs(v) / .80) * .40 * num * R, -t.px, t.px))
            t.paint(INK, m).raise_(.003, m)
        if crest:
            sign(t, x, y + .22 * R, .24 * R, INK)
        if cracks:                                                        # two hairlines from the rim, as old enamel has them
            for q, s in ((2.1, 1), (4.35, -1)):
                p = [(math.sin(q + s * w) * k * R, math.cos(q + s * w) * k * R) for k, w in ((1, 0), (.86, .10), (.76, .06), (.62, .17), (.50, .15))]
                t.shade(.45, t.line(p, .013 * R + .003, 'front', on=(t.x, t.y, t.z), taper=.7, res=2) if False else t.soft(.0065 * R + .001 - way(x, y, p)), '#8a6a7a')
        if tint:
            t.paint(tint[0], tint[1])
    return fn


def bezel_paint(R, metal=None, beads=0):
    """A turned rim: a light crest, a dark throat towards the dial, and an engine-turned rope if beads."""
    def fn(t):
        (metal or brass)(t)
        r, a = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
        if beads:
            k = smoothstep(np.sin(a * beads + (r - R) / R * 14), -.3, .3).astype(np.float32) * t.band(r, R * 1.09, R * .11)
            t.shade(.26, t.band(r, R * 1.09, R * .11) - k, '#7a2a20').light(.12, k)
        t.shade(.6, t.soft(R * 1.0 - r + .006), '#5a1f24')
    return fn


def wheel_paint(R, N, metal=None, inlay=None):
    """A clock wheel: bright worn tips, a dark ring at the root, circular grain on the rim, a coloured hub."""
    def fn(t):
        (metal or brass)(t)
        r, a = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
        M = 2 * R / N
        face = smoothstep(np.abs(t.y), 0, 1e-3) if False else 1.
        t.light(.45, smoothstep(r, R + .1 * M, R + .8 * M) * face)
        t.shade(.5, t.band(r, R - 1.35 * M, .03 * R + .004), '#7a2a20').raise_(-.005, t.band(r, R - 1.35 * M, .03 * R + .004))
        t.light(.25, t.band(r, R - 2.0 * M, .4 * M, .1 * M))
        if inlay:
            t.paint(inlay, t.band(r, R * .17, R * .09)).raise_(.004, t.band(r, R * .17, R * .09))
    return fn


def moon(t, x, y, r, phase, on=1.):
    """The moon of a calendar clock: phase 0 new .. 1 full, with two seas; and nothing around it."""
    d = np.hypot(x, y)
    lit = t.soft(x - r * (1 - 2 * phase) * np.sqrt(np.clip(1 - (y / r) ** 2, 0, 1)), .012)
    m = t.soft(r - d) * on
    t.paint('#3c5aa8', m * .8).paint(t.ramp(d / r, [(0, '#fff3d0'), (1, '#f0c878')]), m * lit)
    t.shade(.22, m * lit * np.maximum(t.soft(r * .26 - np.hypot(x - r * .3, y - r * .25)), t.soft(r * .18 - np.hypot(x - r * .35, y + r * .38))), '#8a5a3a')
    t.paint(BRASS, t.band(d, r * 1.1, r * .13) * on).raise_(.006, t.band(d, r * 1.1, r * .13) * on)
    return t


def star(t, x, y, s, turn=0., colour='#ffe2a0', on=1.):
    c, q = math.cos(turn), math.sin(turn)
    u, v = np.abs(x * c - y * q) / s, np.abs(x * q + y * c) / s
    return t.paint(colour, t.soft((1 - np.sqrt(u) - np.sqrt(v)) * s * .5) * on)


# ================================================================ flat parts
HANDS = {  # half outlines along +z, length 1: the hour is a leaf with a waist, the minute a lance
    'hour': [(.030, -.20), (.075, -.16), (.075, -.10), (.040, -.04), (.062, .0), (.040, .06), (.036, .38), (.085, .46), (.150, .60), (.130, .72), (.060, .82), (.0, 1.0)],
    'minute': [(.022, -.26), (.055, -.22), (.055, -.15), (.026, -.06), (.045, .0), (.028, .06), (.024, .52), (.070, .60), (.085, .68), (.050, .77), (.024, .84), (.0, 1.0)],
    'blade': [(.040, -.14), (.085, -.10), (.060, -.03), (.085, .03), (.050, .09), (.050, .30), (.130, .42), (.175, .56), (.135, .72), (.060, .88), (.0, 1.0)]}


def hand(L, kind='minute', thick=.03, wide=1., hub=.07, ridge=True, eye=True):
    """A clock hand of blue steel, pointing to twelve, its axle in the origin."""
    h = np.array(HANDS[kind]) * L
    h[:, 0] *= wide
    o = np.vstack([h, h[-2::-1] * [-1, 1]])
    g = extrude(o, thick, min(thick * .3, .012))
    if ridge:                                                             # the middle stands proud: light breaks on the ridge
        w = np.interp(g.v[:, 2], *np.array([(z, x) for x, z in h]).T)
        g.v[:, 1] *= 1 + .6 * np.clip(1 - np.abs(g.v[:, 0]) / np.maximum(w, .01), 0, 1)
    g = fresh(g).use('metal').surface('smooth')
    def fn(t):
        steel(t)
        q = np.hypot(t.x, t.z)
        e = np.interp(t.z, *np.array([(z, x) for x, z in h]).T) - np.abs(t.x)
        t.light(.4, t.soft(max(.012 * L, .006) - e) * (np.abs(t.y) > thick * .1), '#bcd4ff')
        c = {'hour': .60, 'minute': .68, 'blade': .56}[kind] * L
        ring = np.hypot(t.x, t.z - c)
        w = float(np.interp(c, *np.array([(z, x) for x, z in h]).T))
        if eye:
            t.paint(BRASS_HI, t.soft(w * .5 - ring)).paint(STEEL_LO, t.soft(w * .24 - ring))
        else:                                                             # a weapon: a brass ridge instead of the hole
            t.paint(BRASS, t.soft(.010 * L * np.clip((L - t.z) / (L * .4), 0, 1) - np.abs(t.x) + .002) * t.soft(t.z - .1 * L))
    return g.brush(fn)


def wheel(R, N, thick=.08, spokes=5, rim=2.1, hub=.24, hole=False, metal=None, inlay=STEEL, phase=0., solid=False, bare=False):
    """A gear on the board: N teeth on the pitch radius R. phase: degrees by which the first tooth stands off twelve."""
    M = 2 * R / N
    ro, ri, r_in = R + .85 * M, R - .95 * M, R - rim * M * 1.25
    sh = [(-.5, ri), (-.33, ri), (-.24, R - .35 * M), (-.115, ro), (.115, ro), (.24, R - .35 * M), (.33, ri)]
    a = np.radians(phase) + np.array([(i + q) * 2 * np.pi / N for i in range(N) for q, _ in sh])
    pr = np.array([p for _ in range(N) for _, p in sh])
    c, h = min(.12 * M + .002, thick * .25), thick / 2
    sec = [(np.full(len(a), r_in), -h + c), (np.full(len(a), r_in + c), -h), (pr - c, -h), (pr, -h + c), (pr, h - c), (pr - c, h), (np.full(len(a), r_in + c), h), (np.full(len(a), r_in), h - c)]
    k, n = len(sec), len(a)
    v = np.stack([np.stack([r * np.sin(a), np.full(n, y), r * np.cos(a)], 1) for r, y in sec], 1).reshape(-1, 3)
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % n) * k + (j + 1) % k, ((i + 1) % n) * k + j) for i in range(n) for j in range(k)]
    g = Geo(v, f, sharp=35)
    if g.normals()[3] @ (g.v[3] * [1, 0, 1]) < 0:
        g.f = [q[::-1] for q in g.f]
    if bare:
        return fresh(g).use('metal').surface('smooth').brush(wheel_paint(R, N, metal, None))
    if solid:
        g = g + disc([(0, h * .4), (r_in * .6, h * .4), (r_in + c * 2, h * .4), (r_in + c * 2, -h * .4), (0, -h * .4)], 40)
    else:
        o, w0, w1, rh = [], .085 * R, .055 * R, hub * R
        for i in range(spokes):
            b = np.radians(phase) + 2 * np.pi * i / spokes
            d, e = A(np.sin(b), np.cos(b)), A(np.cos(b), -np.sin(b))
            o += [d * rh * .98 - e * w0, d * (r_in + 2 * c) - e * w1, d * (r_in + 2 * c) + e * w1, d * rh * .98 + e * w0]
            for q in (.3, .5, .7):
                x = b + 2 * np.pi / spokes * q
                o.append(A(np.sin(x), np.cos(x)) * rh * .92)
        g = g + extrude(o, thick * .62, thick * .1)
    g = g + disc([(0, h * 1.9), (R * .07, h * 1.8), (R * .13, h * 1.3), (R * .15, 0), (R * .13, -h * 1.3), (0, -h * 1.5)], 20)
    g = fresh(g).use('metal').surface('smooth')
    return g.brush(wheel_paint(R, N, metal, inlay))


def sector(R, N, a0, a1, thick=.08, rim=2.4, metal=None):
    """A piece of a toothed rim from a0 to a1 degrees (clockwise from twelve); N teeth would make the full circle."""
    M = 2 * R / N
    ro, ri, r_in = R + .85 * M, R - .95 * M, R - rim * M
    sh = [(-.5, ri), (-.33, ri), (-.115, ro), (.115, ro), (.33, ri)]
    n0, n1 = int(math.ceil(a0 * N / 360)), int(math.floor(a1 * N / 360))
    a = np.array([(i + q) * 2 * np.pi / N for i in range(n0, n1 + 1) for q, _ in sh] + [(n1 + .5) * 2 * np.pi / N])
    pr = np.array([p for _ in range(n0, n1 + 1) for _, p in sh] + [ri])
    c, h = min(.12 * M + .002, thick * .25), thick / 2
    sec = [(np.full(len(a), r_in), -h + c), (np.full(len(a), r_in + c), -h), (pr - c, -h), (pr, -h + c), (pr, h - c), (pr - c, h), (np.full(len(a), r_in + c), h), (np.full(len(a), r_in), h - c)]
    k, n = len(sec), len(a)
    v = np.stack([np.stack([r * np.sin(a), np.full(n, y), r * np.cos(a)], 1) for r, y in sec], 1).reshape(-1, 3)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
    f += [tuple(range(k)), tuple(range((n - 1) * k + k - 1, (n - 1) * k - 1, -1))]
    g = Geo(v, f, sharp=35)
    q = 2 * k + 3
    if g.normals()[q] @ (g.v[q] * [1, 0, 1]) < 0:
        g.f = [p[::-1] for p in g.f]
    return fresh(g).use('metal').surface('smooth').brush(wheel_paint(R, N, metal, None))


def ribbon(outer, inner, profile, closed=False, sharp=35):
    """A flat thing on the board between two lines with the same number of points, in clean strips instead of one big face (so the card's renderer
    keeps it whole). profile: [(way from the outer line 0..1, thickness), ...]. closed: the lines run round, as in a wheel."""
    o, i = np.asarray(outer, float), np.asarray(inner, float)
    us = [(u, -h / 2) for u, h in profile] + [(u, h / 2) for u, h in profile[::-1]]
    rows = [np.stack([(o + (i - o) * u)[:, 0], np.full(len(o), y), (o + (i - o) * u)[:, 1]], 1) for u, y in us]
    n, k = len(o), len(us)
    v = np.stack(rows, 1).reshape(-1, 3)
    f = [(a * k + b, a * k + (b + 1) % k, ((a + 1) % n) * k + (b + 1) % k, ((a + 1) % n) * k + b) for a in range(n if closed else n - 1) for b in range(k)]
    if not closed:
        h = k // 2
        for a, rev in ((0, False), (n - 1, True)):
            for b in range(h - 1):
                q = (a * k + b, a * k + k - 1 - b, a * k + k - 2 - b, a * k + b + 1)
                f.append(q if rev else q[::-1])
    g = Geo(v, f, sharp=sharp)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in f)
    if vol < 0:
        g.f = [q[::-1] for q in f]
    return fresh(g)


def key_geo(s, metal=None, long=1.):
    """A winding key that stands out towards the viewer: stem along -y, two rings as its wings. s = its width."""
    g = fresh(tube([(0, .1 * s, 0), (0, -.45 * s * long, 0), (0, -.62 * s * long, 0)], [.085 * s, .085 * s, .11 * s], 14, 2, 'round'))
    for q in (-1, 1):
        r = ring(.2 * s, .072 * s, 26, 10).rot(x=90).scale(1.15, .8, 1).move(q * .27 * s, -.78 * s * long, 0)
        g = g + r
    return fresh(g).use('metal').surface('smooth').brush(lambda t: (metal or brass)(t))


def horn(pts, w, flat=.6, rings=(.10, .20), metal=None):
    """A long curved horn of blued steel with a keen edge, ending in a point; two brass rings at its root. w: half its width there."""
    n = len(pts)
    r = [(w * q, w * q * flat) for q in np.interp(np.linspace(0, 1, n), [0, .12, .45, .75, 1], [.92, 1, .80, .48, 0])]
    sec = [(1.15, 0), (.55, .72), (0, .95), (-.55, .72), (-1.0, 0), (-.55, -.72), (0, -.95), (.55, -.72)]
    g = tube(pts, r, res=7, section=sec, sharp=35).use('metal').surface('smooth')
    L = float(g.p0[:, 2].max())
    def fn(t):
        (metal or steel)(t)
        t.light(.35, t.soft(np.abs(t.x) - np.interp(t.z / L, [0, .5, 1], [.80, .62, .0]) * w, .01) * t.soft(L * .9 - t.z), '#bcd4ff')
        for q in rings:
            b = t.band(t.z, q * L, .045 * L)
            t.paint(BRASS, b).raise_(.010, b)
    return g.brush(fn)


def ray_ring(R, w, seg=72, marks=12, fade=.0, mat=GOLD_FX):
    """The light of the family: a flat ring with twelve marks, on the board, about the origin."""
    v, f, col = [], [], []
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    for q in a:
        for r, al in ((R - w, fade), (R, .95), (R + w * .25, 0)):
            v.append((r * np.sin(q), 0, r * np.cos(q))); col.append((1, 1, 1, al))
    for i in range(seg):
        for j in range(2):
            f.append((i * 3 + j, ((i + 1) % seg) * 3 + j, ((i + 1) % seg) * 3 + j + 1, i * 3 + j + 1))
    for i in range(marks):
        q, n, l, b = 2 * np.pi * i / marks, len(v), (.30 if i % 3 == 0 else .18) * R, (.030 if i % 3 == 0 else .018) * R
        d, e = A(np.sin(q), 0, np.cos(q)), A(np.cos(q), 0, -np.sin(q))
        for r, x in ((R - w * 1.2, 0), (R - w * 1.2 - l * .5, 1), (R - w * 1.2 - l, 0), (R - w * 1.2 - l * .5, -1)):
            v.append(d * r + e * x * b); col.append((1, 1, 1, .8))
        f.append((n, n + 1, n + 2, n + 3))
    return Geo(v, f, np.array(col, float), mat='fx').use(mat).paint(mat[3:])


def eased(k):
    """{frame: number} -> a smooth function through the keys (monotone between them, so nothing overshoots by itself)."""
    x, y = np.array(sorted(k), float), np.array([k[q] for q in sorted(k)], float)
    if len(x) == 1:
        return lambda f: float(y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0], m[-1] = (d[0], d[-1]) if len(x) > 2 else (0, 0)
    def fn(f):
        f = min(max(f, x[0]), x[-1])
        i = min(int(np.searchsorted(x, f, 'right')) - 1, len(h) - 1)
        s = (f - x[i]) / h[i]
        return float((1 + 2 * s) * (1 - s) ** 2 * y[i] + s * (1 - s) ** 2 * h[i] * m[i] + s * s * (3 - 2 * s) * y[i + 1] + s * s * (s - 1) * h[i] * m[i + 1])
    return fn


def merge(*ks):
    out = {}
    for k in ks:
        for f, p in k.items():
            for b, q in p.items():
                o = out.setdefault(f, {}).get(b)
                if o is not None:
                    q = {**(o if isinstance(o, dict) else dict(rot=o)), **(q if isinstance(q, dict) else dict(rot=q))}
                out[f][b] = q
    return out


# ================================================================ the monster
class Clock(Monster):
    def __init__(s, slug, name, H, **info):
        super().__init__(slug, name, deck='Clockwork', **info)
        HEIGHT[0] = H
        s.H, s.wheels, s.dials, s.axes, s.rests = H, {}, {}, {}, []
        s.bone('root', (0, 0, 0), (0, 0, .3 * H / 1.7))

    # ---- clock parts
    def dial(s, n, at, normal, R, parent='body', time=(10, 2), up=(0, 0, 1), painter=None, metal=None, rim=.12, deep=.06, beads=0, lit=False, hands=(.50, .80), thick=None, seg=56, back=True, glass=False, wide=1.25, hub=0., kinds=('hour', 'minute'), **k):
        """Dial, bezel, and two hands on the bones <n>_h and <n>_m. time: where they stand at rest, in hours for both."""
        at, nn = np.asarray(at, float), unit(normal)
        g = disc([(0, .035 * R), (R * .5, .028 * R), (R * .85, .010 * R), (R * 1.02, 0)], seg, 1, 180)
        s.add(board(g, at, nn, up).use('glow:#ffe0a0' if lit else 'bone').surface('smooth').brush(painter or enamel(R, lit=lit, **k)), parent)
        d = deep * R / .4
        b = [(R * .98, -.01), (R * .985, d * .55), (R * (1 + rim * .35), d), (R * (1 + rim * .75), d * .9), (R * (1 + rim), d * .35), (R * (1 + rim), -d * 1.2)]
        b = _hoop([(r, z) for r, z in b] + [(R * .98, -d * 1.2)], seg)
        s.add(board(b, at, nn, up).use('metal').surface('smooth').brush(bezel_paint(R, metal, beads)), parent)
        th = thick or max(.045 * R, .016)
        for q, (kind, l, h, lift) in enumerate(((kinds[0], hands[0], time[0], .075), (kinds[1], hands[1], time[1], .075 + th / R * 1.25))):
            bn = f'{n}_{"hm"[q]}'
            p = at + nn * lift * R
            s.bone(bn, p, p + nn * .15, parent)
            s.axes[bn] = -nn
            g = hand(l * R - hub, kind, th, wide).move(0, 0, hub)
            if hub:                                                       # the axle is something thick (a snout): the hand rides on a collar
                g = g + hoop([(hub * .92, th * .6), (hub * 1.18, th * .6), (hub * 1.18, -th * .6), (hub * .92, -th * .6)], 32)
            elif q:
                g = g + disc([(0, .085 * R), (.05 * R, .075 * R), (.075 * R, .03 * R), (.075 * R, -.02 * R)], 16)
            s.add(board(g.rot(y=h * 30), p, nn, up), bn)
        s.dials[n] = R
        return at, nn

    def gear(s, n, at, normal, R, N, parent='body', up=(0, 0, 1), phase=0., thick=None, spokes=6, **k):
        at, nn = np.asarray(at, float), unit(normal)
        s.bone(n, at, at + nn * .15, parent)
        s.axes[n] = -nn
        s.add(board(wheel(R, N, thick or .22 * R, spokes, phase=phase, **k), at, nn, up), n)
        g = math.gcd(N, spokes) if not (k.get('solid') or k.get('bare')) else N
        s.wheels[n] = dict(at=at, n=nn, R=R, N=N, up=np.asarray(up, float), phase=phase, sym=N // g, dir=1, parent=parent)
        return n

    def geardial(s, n, at, normal, R, N, parent='body', up=(0, 0, 1), time=(10, 2), thick=None, metal=None, **k):
        """A dial that stands still inside a toothed ring that turns: bones n, n_h, n_m."""
        at, nn, h = np.asarray(at, float), unit(normal), thick or .2 * R
        s.gear(n, at, nn, R, N, parent, up, thick=h, solid=True, metal=metal)
        s.dial(n, at + nn * h * .5, nn, (R - 1.9 * 2 * R / N) * .90, parent, time, up, rim=.10, deep=.05, **k)
        return n

    def mesh(s, n, a, angle, N, spokes=None, parent=None, lift=0., **k):
        """A second wheel whose teeth lie between those of a. angle: where it sits, clockwise from the top of a."""
        w = s.wheels[a]
        R = w['R'] * N / w['N']
        f = frame(w['n'], w['up'])
        q = math.radians(angle)
        at = w['at'] + (f[0] * math.sin(q) + f[2] * math.cos(q)) * (w['R'] + R) * 1.02 + w['n'] * lift
        pa, pb = 360 / w['N'], 360 / N
        off = ((angle - w['phase']) / pa) % 1                             # how far the contact point lies into a tooth step of a
        phase = angle + 180 + (off - .5) * pb                             # the flanks run against each other
        s.gear(n, at, w['n'], R, N, parent or w['parent'], w['up'], phase % 360, spokes=spokes or max(3, N // 3), **k)
        s.wheels[n]['dir'] = -w['dir']
        return n

    def key(s, n, at, normal, w, parent='body', up=(0, 0, 1), metal=None, long=1.):
        at, nn = np.asarray(at, float), unit(normal)
        s.bone(n, at, at + nn * .15, parent)
        s.axes[n] = -nn
        s.add(board(key_geo(w, metal, long), at, nn, up), n)
        return n

    def eye(s, at, normal, r, parent='head', mirror=True, bezel=True, colour='#ffb43c', lid=.0, up=(0, 0, 1), pupil=0.):
        """A lamp behind glass, in a brass ring; its pupil is a clock hand that points to twelve. lid 0..1: how far the brow hides it."""
        nn = unit(normal)
        def fn(t):
            x, y = t.x / r, t.z / r
            q = np.hypot(x, y)
            t.paint(t.ramp(q, [(0, '#ffe9a8'), (.45, '#ffc650'), (.8, '#f07a1c'), (1, '#8a2a14')]))
            px, py = x * math.cos(pupil) - y * math.sin(pupil), y * math.cos(pupil) + x * math.sin(pupil)
            w = np.interp(py, [-.75, -.2, 0, .3, .8], [.0, .13, .17, .13, .0])
            t.paint('#1a1030', t.soft((w - np.abs(px)) * r) * (np.abs(py) < .8))
        g = disc([(0, r * .55), (r * .5, r * .46), (r * .85, r * .22), (r, 0), (r * .9, -r * .25)], 24, 1, 180)
        s.add(board(g, at, nn, up).use('glow:#ffb040').surface('smooth').brush(fn), parent, mirror=mirror)
        if bezel:
            b = _hoop([(r * .96, r * .02), (r * 1.02, r * .3), (r * 1.2, r * .36), (r * 1.34, r * .1), (r * 1.34, -r * .5), (r * .96, -r * .5)], 28)
            s.add(board(b, at, nn, up).use('metal').surface('smooth').brush(lambda t: brass(t)), parent, mirror=mirror)

    def slit(s, at, normal, r, parent='head', mirror=True, bezel=True, slant=22., up=(0, 0, 1), long=1.5, **_):
        """A narrow slit of amber light, set deep in a dark socket, its outer end drawn up. r: half its height with the socket."""
        nn, a = unit(normal), math.radians(slant)
        def almond(w, h, d, deep):
            o = [(-w, -.10 * h), (-.55 * w, .42 * h), (.10 * w, .62 * h), (.62 * w, .42 * h), (w * 1.12, .25 * h), (.50 * w, -.42 * h), (-.15 * w, -.62 * h), (-.68 * w, -.45 * h)]
            o = [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in o]
            return fresh(plate(o, deep, d, 3, 4))
        if bezel:
            s.add(board(almond(r * long * 1.32, r * 1.5, r * .10, r * .7), np.asarray(at, float), nn, up).use('bone').surface('smooth').brush(lambda t: t.paint('#160a24')), parent, mirror=mirror)
        def fn(t):
            q = np.hypot(t.x / (r * long), t.z / r * 1.5)
            t.paint(t.ramp(q, [(0, '#fff2b8'), (.45, '#ffc848'), (1.1, '#f07818')]))
        s.add(board(almond(r * long, r * .86, r * .10, r * .3), np.asarray(at, float) + nn * r * .34, nn, up).use('glow:#ffb040').surface('smooth').brush(fn), parent, mirror=mirror)

    def gem(s, at, normal, h, parent='body', w=.62, up=(0, 0, 1), mirror=False, setting=True):
        """The lozenge of the dial as a cut stone of amber light in a brass setting. h: its height."""
        nn, W = unit(normal), w * h
        def fn(t):
            x, z = t.x / (W / 2), t.z / (h / 2)
            k = np.where(z > 0, np.where(x > 0, .75, 1.), np.where(x > 0, .25, .5))
            t.paint(t.ramp(k, [(.2, '#d8560e'), (.5, '#ff9a2a'), (.75, '#ffc044'), (1, '#ffe48a')]))
            t.light(.7, t.soft((.34 - np.abs(x) - np.abs(z)) * W * .5), '#fffbe0')
        o = [(0, h / 2), (W / 2, 0), (0, -h / 2), (-W / 2, 0)]
        if setting:
            k = 1.36
            g = fresh(extrude([(x * k, z * k) for x, z in o], h * .16, h * .03))
            s.add(board(g, at, nn, up).use('metal').surface('smooth').brush(brass), parent, mirror=mirror)
        v = [(x, 0, z) for x, z in o] + [(x * .42, -h * .16, z * .42) for x, z in o] + [(0, h * .1, 0)]
        f = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4, 5, 6, 7)] + [((i + 1) % 4, i, 8) for i in range(4)]
        g = Geo(v, f, sharp=10)
        if g.normals()[4][1] > 0:
            g.f = [q[::-1] for q in g.f]
        s.add(board(fresh(g), np.asarray(at, float) + nn * h * .085, nn, up).use('glow:#ffb040').surface('smooth').brush(fn), parent, mirror=mirror)

    def armour(s, at, normal, w, h, parent, up=(0, 0, 1), mirror=True, bulge=.30, main=None, teeth=True, lozenge=True, curve=0., thick=None):
        """The deck's second layer: a domed plate of enamel with a brass rim, its lower edge cut like the teeth of a wheel. curve: bends its sides back (radius as a share of w)."""
        o = [(-.50, .22), (-.36, .43), (0, .52), (.36, .43), (.50, .22), (.47, -.12)]
        o += [(.38, -.30), (.28, -.44), (.17, -.35), (.09, -.36), (0, -.62), (-.09, -.36), (-.17, -.35), (-.28, -.44), (-.38, -.30)] if teeth else [(.34, -.36), (0, -.60), (-.34, -.36)]
        o = np.array(o + [(-.47, -.12)]) * [w, h]
        ring_ = np.vstack([o, o[:1]])
        g = fresh(plate(np.concatenate([np.linspace(p, q, 3)[:-1] for p, q in zip(ring_[:-1], ring_[1:])]), thick or .05 * w, bulge * w, 5, 1))
        def fn(t):
            (main or night)(t)
            d = way(t.x, t.z, ring_)
            b = t.soft(.062 * w - d)
            t.paint(t.ramp(t.n[:, 2], [(-1, BRASS_LO), (0, BRASS), (1, BRASS_HI)]), b).raise_(.012 * w ** .5, b)
            t.shade(.5, t.band(d, .085 * w, .03 * w), '#1a0a30')
            if lozenge:
                q = np.abs(t.x) / (.10 * w) + np.abs(t.z - .04 * h) / (.17 * h)
                t.paint(BRASS, t.soft((1.35 - q) * .06 * w)).paint(NIGHT_LO, t.soft((1 - q) * .06 * w))
        if curve:
            g.bend_z(curve * w)
        s.add(board(g, at, normal, up).use('bone').surface('smooth').brush(fn), parent, mirror=mirror)

    def fangs(s, pts, sizes, parent, down=1., back=.25, mirror=False, thick=.30):
        """One row of slightly curved teeth in three sizes along a hard edge. sizes: the length of each tooth."""
        P, out = spline(pts, 12), []
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for i, l in enumerate(sizes):
            q = (i + .5) / len(sizes) * d[-1]
            p = np.array([np.interp(q, d, P[:, k]) for k in range(3)])
            out.append(tube([p + A(0, 0, down * l * .2), p + A(0, -.05 * l, -down * l * .45), p + A(0, back * l, -down * l)], [thick * l, thick * .72 * l, .002], 8, 3))
        s.add(join(out).use('bone').surface('smooth').brush(lambda t: t.paint('#efe2c4')), parent, mirror=mirror)

    def leg(s, name, hip, knee, ankle, r, parent='body', paint=None, power=5, sides=16, toe=(0, -.2, 0), res=5, pin=True):
        """Two bones and a foot, `<name>1 <name>2 <name>3`, left and right, with the foot planted. r: radii at hip, thigh, knee, shin, ankle."""
        hip, knee, ankle = (np.asarray(q, float) for q in (hip, knee, ankle))
        s.bone(name + '1.L', hip, knee, parent)
        s.bone(name + '2.L', knee, ankle, name + '1.L')
        s.bone(name + '3.L', ankle, ankle + np.asarray(toe, float), name + '2.L')
        pts = [hip, hip * .45 + knee * .55, knee, knee * .5 + ankle * .5, ankle]
        r = [(q, q) if np.isscalar(q) else q for q in r]
        g = tube(pts, r, sides, res).use('bone').surface('smooth').brush(paint or (lambda t: walnut(t)))
        s.add(g, bones=[name + '1.L', name + '2.L'], power=power, mirror=True)
        if pin:
            for q in '.L', '.R':
                s.rests.append((name + q, (name + '1' + q, name + '2' + q, name + '3' + q)))

    def ready(s):
        s.mirror_bones()
        s.stance({})
        for n, b in s.rests:
            s.ik(n, b)

    # ---- light
    def fx_ring(s, n, at, normal, R, w=.1, up=(0, 0, 1), mat=GOLD_FX, marks=12):
        s.bone(n, at, np.asarray(at, float) + unit(normal) * .2, 'root')
        s.axes[n] = -unit(normal)
        s.add(board(ray_ring(R, w, marks=marks, mat=mat), at, normal, up), n)

    def fx_sparks(s, n, at, R=.6, k=7, size=.09, normal=(0, -1, 0), seed=0, mat=GOLD_FX):
        """A burst of small lozenges and two cog wheels of light, in the plane across the blow."""
        s.bone(n, at, np.asarray(at, float) + unit(normal) * .2, 'root')
        s.axes[n] = -unit(normal)
        v, f, col = [], [], []
        rs = np.random.RandomState(seed)
        for i in range(k):
            q = 2 * np.pi * (i + rs.uniform(-.2, .2)) / k
            d, e, r, z = A(np.sin(q), rs.uniform(-.25, .1), np.cos(q)), A(np.cos(q), 0, -np.sin(q)), R * rs.uniform(.65, 1.), size * rs.uniform(.7, 1.3)
            m = len(v)
            v += [d * (r + z * 2.2), d * r + e * z * .55, d * (r - z * 3), d * r - e * z * .55]
            col += [(1, 1, 1, .9), (1, 1, 1, .9), (1, 1, 1, 0), (1, 1, 1, .9)]
            f.append((m, m + 1, m + 2, m + 3))
        s.add(board(Geo(v, f, np.array(col, float), mat='fx').use(mat).paint(mat[3:]), at, normal), n)

    def fx_arc(s, n, at, normal, r0, r1, a0, a1, up=(0, 0, 1), parent='root', mat=GOLD_FX):
        s.bone(n, at, np.asarray(at, float) + unit(normal) * .2, parent)
        s.axes[n] = -unit(normal)
        s.add(board(arc(r0, r1, a0, a1, 28).use(mat).paint(mat[3:]), at, normal, up), n)

    # ---- movement
    def teeth(s, chain, k):
        """{bone: degrees} when a train of wheels moves on by k teeth."""
        return {n: s.wheels[n]['dir'] * k * 360 / s.wheels[n]['N'] for n in chain}

    def loop_teeth(s, chain):
        """The smallest number of teeth after which every wheel of the train looks as before."""
        return int(np.lcm.reduce([s.wheels[n]['sym'] for n in chain]))

    def turning(s, bone, angle, frames, extra=None):
        """Keys for a bone that turns about its own axis: angle(frame) in degrees. extra(frame) -> other entries (loc, scale)."""
        return {int(f): {bone: dict(rot=about(s.axes[bone], angle(f)), **(extra(f) if extra else {}))} for f in frames}

    def ticks(s, bone, L, n, step, start=0., back=6.):
        """A hand that jumps n times by `step` degrees within L frames, with the small recoil of a real escapement."""
        k = {}
        for i in range(n):
            f = L * i / n
            k[f] = start + step * i
            k[f + 3] = start + step * (i + 1) + back
            k[f + 6] = start + step * (i + 1) - back * .3
            k[f + 9] = start + step * (i + 1)
        k[L] = start + step * n
        fn = eased(k)
        fr = sorted({int(round(q)) for q in k} | {int(round(q + 1)) for q in k if q < L})
        return s.turning(bone, fn, fr)

    def run(s, bone, keys, every=3):
        """A bone that turns through {frame: degrees}, however many times round."""
        fn = eased(keys)
        a, b = int(min(keys)), int(max(keys))
        fr, f = [a], a
        while f < b:                                                      # never more than 100 degrees between two keys
            st = every
            while st > 1 and abs(fn(min(f + st, b)) - fn(f)) > 100:
                st -= 1
            f = min(f + st, b)
            fr.append(f)
        return s.turning(bone, fn, fr)

    def train(s, chain, keys, every=3):
        """The wheels of a train move on by {frame: teeth}."""
        return merge(*[s.run(n, {f: s.wheels[n]['dir'] * k * 360 / s.wheels[n]['N'] for f, k in keys.items()}, every) for n in chain])

    def show(s, bone, *rows, turn=None):
        """An effect: rows of (frame, scale, offset). It is gone before the first and after the last."""
        k = {}
        for i, (f, sc, *o) in enumerate(rows):
            k[f] = {bone: dict(scale=sc if not np.isscalar(sc) or sc > 0 else HIDDEN, loc=tuple(o[0]) if o else (0, 0, 0))}
        f0, f1 = rows[0][0], rows[-1][0]
        k.setdefault(max(f0 - 1, 0), {bone: dict(scale=HIDDEN, loc=k[f0][bone]['loc'])})
        k.setdefault(f1 + 1, {bone: dict(scale=HIDDEN, loc=k[f1][bone]['loc'])})
        return k

    base, feet = {}, {}      # the stance: added to every clip. base {bone: (x, y, z) or dict(rot=, loc=)}, feet {ik name: (x, y, z)}

    def _where(s, bone):
        """How the stance alone moves things that hang on a bone: (rotation, shift), p -> R p + shift."""
        R, T = np.eye(3), np.zeros(3)
        chain = []
        while bone:
            chain.append(bone)
            bone = s.bones[bone][2]
        for b in reversed(chain):
            q = s.base.get(b)
            if q is not None:
                q = q if isinstance(q, dict) else dict(rot=q)
                r = np.array(Euler([math.radians(x) for x in q.get('rot', (0, 0, 0))], 'XYZ').to_matrix())
                h = s.bones[b][0]
                R, T = R @ r, R @ (h - r @ h + np.asarray(q.get('loc', (0, 0, 0)), float)) + T
        return R, T

    def play(s, name, L, *keys, **k):
        ks = {f: dict(p) for f, p in merge(*keys).items() if 0 <= f <= L}
        base, feet = dict(s.base), {n: np.asarray(o, float) for n, o in s.feet.items()}
        for n, (b1, b2, b3) in s.rests if s.base else ():                 # the kit pins a foot where the leaning body carries it: bring it back to the floor, flat
            R, T = s._where(b2)
            h = s.bones[b3][0]
            feet[n] = feet.get(n, np.zeros(3)) + h - (R @ h + T)
            base[b3] = tuple(math.degrees(x) for x in Matrix(R.T.tolist()).to_euler('XYZ'))
        full = lambda q: dict(q) if isinstance(q, dict) else dict(rot=q)
        for b, q in base.items():
            q = full(q)
            for f in (0, L):
                ks.setdefault(f, {}).setdefault(b, (0, 0, 0))
            for p in ks.values():
                if b in p:
                    o = full(p[b])
                    for c in ('rot', 'loc'):
                        o[c] = tuple(np.add(o.get(c, (0, 0, 0)), q.get(c, (0, 0, 0))))
                    p[b] = o
        ik = {n: dict(v) for n, v in (k.pop('ik', None) or {}).items()}
        for n, o in feet.items():
            q = {0: (0, 0, 0), L: (0, 0, 0), **(ik.get(n) or {})}
            ik[n] = {f: tuple(float(x) for x in np.add(v, o)) for f, v in q.items()}
        s.clip(name, L, ks, ik=ik, **k)

    def lift(s, dz, keep=()):
        """Raises everything but the bones in keep (and what hangs on them) by dz: longer legs. Before the legs are made."""
        for n, (h, t, p) in list(s.bones.items()):
            if n not in keep and n != 'root' and not n.startswith('fx'):
                s.bones[n] = (h + A(0, 0, dz), t + A(0, 0, dz), p)
        for g in s.parts:
            if g.w[1][0] in keep or g.w[1][0].startswith('fx'):
                continue
            g.v[:, 2] += dz
            if g.art:
                def fn(t, old=g.art):
                    t.wz = t.wz - dz
                    old(t)
                g.art = fn


def _hoop(section, seg=48):
    """A turned ring on the board from a closed outline of (radius, height towards the viewer)."""
    o = np.asarray(section, float)
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    v, k = [], len(o)
    for a in np.linspace(0, 2 * np.pi, seg, endpoint=False):
        v += [(r * math.sin(a), -z, r * math.cos(a)) for r, z in o]
    f = [(i * k + j, ((i + 1) % seg) * k + j, ((i + 1) % seg) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(seg) for j in range(k)]
    g = Geo(v, f, sharp=50)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in f)
    if vol < 0:
        g.f = [q[::-1] for q in f]
    return fresh(g)


hoop = _hoop
