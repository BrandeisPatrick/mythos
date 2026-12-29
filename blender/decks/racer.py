"""Racer: one racing team of living cars. Shells, wheels on legs, eyes, jaw, the livery and the driving of all of them.

A car is modelled flat on the road in its own frame (nose towards -Y, metres), then set into its posture: pitched up on its hind wheels.
Every painter works in that flat frame too, so stripes, numbers and panel gaps run true whatever the posture.

    c = Car('quartermane', 'Quartermane, ...', yf=-1.35, yr=1.15, track=(.86, .88), R=(.42, .5), wide=(.3, .42), pitch=9, number='68', level=6, ...)
    body = c.shell(section, y0, y1, ...); c.add(body, paint)
    c.wheels(); c.eye(body, outline); c.drive('attack', 70, {...}, hit=36)
    c.finish(card=dict(...))
"""
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

_card = forge._card


def _clean_card(s, body, fx, *a, **k):
    """The card shows the car alone: stray puffs at the rim of the picture would only look like dirt."""
    keep = getattr(s, 'cardfx', False)                                          # an engine flame may stay
    if fx and not keep:
        fx.hide_render = True
    _card(s, body, fx if keep else None, *a, **k)


forge._card = _clean_card

LIME, LIME0, LIME1 = '#c6e61e', '#3c5a08', '#e8fb72'
WHITE, WHITE0 = '#f3f5ec', '#a8b0a0'
RED, RED0, RED1 = '#d8231f', '#6e0b14', '#f4553a'                      # only small: springs, wheel nuts, tail lamps
BLACK, COAL = '#15161a', '#2b2e35'
STEEL, STEEL0 = '#dfe3e6', '#7b8490'
EMBER, AMBER = '#ff5a1e', '#ffb347'
CYAN, CYAN0 = '#a8f6ff', '#1c8fb0'                                              # the light of the flyers
TEAM = 'NOXARO'
UP = (0, 0, 1)
A = lambda *q: np.array(q, float)


def pchip(x, y):
    """Smooth curve through keys that never swings past them."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) == 1:
        return lambda q: np.full(np.shape(q), y[0]) if np.ndim(q) else float(y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])

    def f(q):
        q = np.clip(q, x[0], x[-1])
        i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2)
        t = (q - x[i]) / h[i]
        return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
    return f


def cv(*pts):
    """cv((y, value), ...): a measure of the car along its length."""
    return pchip([p[0] for p in pts], [p[1] for p in pts])


def euler(x=0, y=0, z=0):
    return np.array(Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_matrix())


# ================================================================ signs: our own numerals and letters, drawn as strokes on a 0..1 grid
SIGN = {
    '0': [[(.12, .1), (.88, .1), (.88, .9), (.12, .9), (.12, .1)]], '1': [[(.2, .72), (.55, .92), (.55, .08)]],
    '2': [[(.12, .9), (.88, .9), (.88, .54), (.12, .42), (.12, .1), (.9, .1)]], '3': [[(.12, .9), (.8, .9), (.88, .8), (.88, .2), (.8, .1), (.1, .1)], [(.38, .52), (.88, .52)]],
    '4': [[(.66, .06), (.66, .94), (.1, .34), (.94, .34)]], '5': [[(.88, .9), (.14, .9), (.14, .55), (.88, .55), (.88, .1), (.1, .1)]],
    '6': [[(.84, .9), (.14, .74), (.12, .1), (.88, .1), (.88, .5), (.14, .5)]], '7': [[(.1, .9), (.9, .9), (.4, .06)]],
    '8': [[(.16, .9), (.84, .9), (.84, .52), (.16, .52), (.16, .9)], [(.1, .52), (.1, .1), (.9, .1), (.9, .52)]], '9': [[(.88, .5), (.12, .5), (.12, .9), (.88, .9), (.86, .26), (.2, .1)]],
    'A': [[(.08, .05), (.5, .95), (.92, .05)], [(.26, .34), (.74, .34)]], 'B': [[(.12, .08), (.12, .92), (.8, .92), (.8, .54), (.12, .54)], [(.8, .54), (.9, .5), (.9, .08), (.12, .08)]],
    'C': [[(.9, .9), (.12, .9), (.12, .1), (.9, .1)]], 'D': [[(.12, .08), (.12, .92), (.7, .92), (.9, .7), (.9, .3), (.7, .08), (.12, .08)]],
    'E': [[(.9, .92), (.12, .92), (.12, .08), (.9, .08)], [(.12, .5), (.76, .5)]], 'F': [[(.9, .92), (.12, .92), (.12, .05)], [(.12, .5), (.76, .5)]],
    'G': [[(.9, .9), (.12, .9), (.12, .1), (.9, .1), (.9, .48), (.55, .48)]], 'I': [[(.5, .05), (.5, .95)]], 'K': [[(.12, .05), (.12, .95)], [(.88, .95), (.14, .5), (.9, .05)]],
    'L': [[(.14, .95), (.14, .08), (.9, .08)]], 'M': [[(.08, .05), (.12, .95), (.5, .4), (.88, .95), (.92, .05)]], 'N': [[(.12, .05), (.12, .95), (.88, .05), (.88, .95)]],
    'O': [[(.12, .1), (.88, .1), (.88, .9), (.12, .9), (.12, .1)]], 'P': [[(.12, .05), (.12, .92), (.88, .92), (.88, .46), (.12, .46)]],
    'R': [[(.12, .05), (.12, .92), (.88, .92), (.88, .5), (.12, .5)], [(.45, .5), (.9, .05)]], 'S': [[(.9, .9), (.12, .9), (.12, .52), (.88, .52), (.88, .1), (.1, .1)]],
    'T': [[(.05, .92), (.95, .92)], [(.5, .92), (.5, .05)]], 'U': [[(.12, .95), (.12, .1), (.88, .1), (.88, .95)]], 'V': [[(.06, .95), (.5, .05), (.94, .95)]],
    'X': [[(.08, .05), (.92, .95)], [(.08, .95), (.92, .05)]], 'Y': [[(.06, .95), (.5, .5), (.94, .95)], [(.5, .5), (.5, .05)]], 'Z': [[(.08, .92), (.9, .92), (.1, .08), (.94, .08)]], ' ': [],
}


def _away(u, v, lines):
    """Distance of every point to the nearest of some polylines."""
    d = np.full(len(u), 9., np.float32)
    for p in lines:
        for a, b in zip(p[:-1], p[1:]):
            e = (b[0] - a[0], b[1] - a[1])
            k = np.clip(((u - a[0]) * e[0] + (v - a[1]) * e[1]) / max(e[0] ** 2 + e[1] ** 2, 1e-12), 0, 1)
            d = np.minimum(d, np.hypot(u - a[0] - k * e[0], v - a[1] - k * e[1]))
    return d


class View:
    """A flat drawing sheet laid on the car: u to the right, v up, as the one who looks at it reads it.
    hood: read from the front; deck: read from behind; face, back; side: both flanks, each readable, u runs along the car from y0."""

    def __init__(s, t, u, v, seen):
        s.t, s.u, s.v, s.seen = t, np.asarray(u, np.float32), np.asarray(v, np.float32), np.asarray(seen, np.float32)

    def _some(s, u0, u1, v0, v1):
        return np.nonzero((s.u > u0) & (s.u < u1) & (s.v > v0) & (s.v < v1) & (s.seen > 0))[0]

    def ink(s, lines, width, soft=None):
        """Strokes of that width through [[(u, v), ...], ...]."""
        q = np.array([p for l in lines for p in l])
        k = s._some(q[:, 0].min() - width, q[:, 0].max() + width, q[:, 1].min() - width, q[:, 1].max() + width)
        m = np.zeros(len(s.u), np.float32)
        if len(k):
            m[k] = s.t.soft(width / 2 - _away(s.u[k], s.v[k], lines), soft) * s.seen[k]
        return m

    def disc(s, at, r, soft=None):
        return s.t.soft(r - np.hypot(s.u - at[0], s.v - at[1]), soft) * s.seen

    def ring(s, at, r, w):
        return s.t.soft(w / 2 - np.abs(np.hypot(s.u - at[0], s.v - at[1]) - r)) * s.seen

    def poly(s, pts, grow=0., soft=None):
        q = np.asarray(pts, float)
        k = s._some(q[:, 0].min() - .1, q[:, 0].max() + .1, q[:, 1].min() - .1, q[:, 1].max() + .1)
        m = np.zeros(len(s.u), np.float32)
        if len(k):
            u, v = s.u[k], s.v[k]
            inside = np.zeros(len(k), bool)
            for (x0, y0), (x1, y1) in zip(q, np.roll(q, -1, 0)):
                inside ^= ((y0 > v) != (y1 > v)) & (u < (x1 - x0) * (v - y0) / ((y1 - y0) or 1e-9) + x0)
            d = _away(u, v, [np.vstack([q, q[:1]])])
            m[k] = s.t.soft(np.where(inside, d, -d) + grow, soft) * s.seen[k]
        return m

    def text(s, word, at, h, w=None, bold=.2, slant=.14, gap=.34, grow=0.):
        """A word centred on `at`, letters h high."""
        w = w or h * .66
        wide = [w * (.22 if c == 'I' else .55 if c in '1 ' else 1) for c in word]
        x, lines = at[0] - (sum(wide) + w * gap * (len(word) - 1)) / 2, []
        for c, b in zip(word, wide):
            lines += [[(x + p[0] * b + (p[1] - .5) * h * slant, at[1] + (p[1] - .5) * h) for p in l] for l in SIGN[c]]
            x += b + w * gap
        return s.ink(lines, h * bold + 2 * grow)

    def chequer(s, size, rows=None, v0=0.):
        """1 on every second square; rows: how many, counted from v0 up."""
        a, b = np.floor(s.u / size), np.floor((s.v - v0) / size)
        m = ((a + b) % 2).astype(np.float32)
        return m * s.seen if rows is None else m * s.seen * ((b >= 0) & (b < rows))


def view(t, kind, y0=0.):
    face = lambda n, lo=.12, hi=.4: smoothstep(n, lo, hi)
    if kind == 'hood':
        return View(t, t.x, t.y - y0, face(t.n[:, 2]))
    if kind == 'deck':
        return View(t, -t.x, y0 - t.y, face(t.n[:, 2]))
    if kind == 'face':
        return View(t, t.x, t.z, face(-t.n[:, 1]))
    if kind == 'back':
        return View(t, -t.x, t.z, face(t.n[:, 1]))
    q = np.sign(t.x)
    return View(t, (t.y - y0) * q, t.z, face(t.n[:, 0] * q, .25, .5))


# ================================================================ the livery
def lacquer(t, z0=.2, z1=1.3, deep=LIME0, main=LIME, high=LIME1):
    """Step one: deep and rich below, light above, a soft band of light where the shoulder turns up."""
    v = np.clip((t.z - z0) / (z1 - z0), 0, 1)
    t.paint(t.ramp(v * .55 + np.clip(t.n[:, 2], -.3, 1) * .45, [(-.1, deep), (.20, '#86a80e'), (.46, main), (.85, '#d2ee34'), (1, high)]))
    t.shade(.75, smoothstep(t.hollow, .12, .75), '#2a5a18')
    t.light(.34, smoothstep(np.abs(t.n[:, 2] - .62), .16, .0), '#fbffd0')
    return t


def white(t, m, up=.004):
    t.paint(t.ramp(np.clip(t.n[:, 2] * .6 + .4 - t.hollow * .6, 0, 1), [(0, '#8d9a86'), (.35, '#d5dbc8'), (.8, WHITE), (1, '#ffffff')]), m)
    return t.raise_(up, m) if up else t


def black(t, m, up=0.):
    t.paint(t.ramp(np.clip(t.n[:, 2] * .5 + .5, 0, 1), [(0, '#0c0d10'), (.6, BLACK), (1, COAL)]), m)
    return t.raise_(up, m) if up else t


def carbon(t, m, size=.05):
    """Twill of carbon fibre: small diagonal steps, light and dark, 2 mm of relief."""
    a = np.abs(t.n)
    u = np.where(a[:, 0] > .6, t.y, t.x)
    v = np.where(a[:, 2] > .6, t.y, t.z)
    i, j = np.floor(u / size), np.floor(v / size)
    over = ((i + j) % 4 < 2).astype(np.float32)
    f = np.where(over > 0, np.abs(u / size - i - .5), np.abs(v / size - j - .5))
    t.paint(t.ramp(over * .55 + (.5 - f) * .7, [(0, '#0e1014'), (.5, '#22252c'), (.9, '#4a505c')]), m)
    return t.raise_(.002, (1 - f * 2) * m)


def panel(t, m):
    """A gap between two panels (mask of a thin line): dark, sunk, with a fine light on its lip."""
    t.shade(.92, m, '#10200a')
    return t.raise_(-.008, m)


def vents(t, V, at, n, w, h, step, slant=0.):
    """n louvres in a row, one under the other along v."""
    for i in range(n):
        v = at[1] + (i - (n - 1) / 2) * step
        k = V.ink([[(at[0] - w / 2 + h / 2, v), (at[0] + w / 2 - h / 2, v + slant)]], h)
        t.paint('#0b0c0f', k).raise_(-.012, k)
        e = V.ink([[(at[0] - w / 2 + h / 2, v + h * .72), (at[0] + w / 2 - h / 2, v + slant + h * .72)]], .012)
        t.light(.5, e, '#ffffff')
    return t


def roundel(t, V, at, r, num, turn=False):
    """The family sign: a cream disc with a dark rim, the start number, and a chequered ring segment below it."""
    d = V.disc(at, r)
    t.paint(WHITE, d).light(.5, V.disc((at[0], at[1] + r * .3), r * .7, r * .5) * d, '#ffffff').raise_(.005, d)
    t.paint(BLACK, V.ring(at, r * .955, r * .09))
    b = d * (V.v < at[1] - r * .60) * (V.v > at[1] - r * .86) * V.disc(at, r * .86)
    q = r * .13
    t.paint(BLACK, b * ((np.floor((V.u - at[0]) / q) + np.floor((V.v - at[1] + r * .86) / q)) % 2))
    h = r * (1.02 if len(num) < 2 else .92)
    n = V.text(num, (at[0], at[1] + r * .13), h, h * (.64 if len(num) < 2 else .56), .21, .1, .36)
    return t.paint(BLACK, n).raise_(.003, n)


def chequers(t, V, axis_v, size, rows, m=1.):
    """The chequered band: a cream ribbon with black squares and a thin dark line on both sides."""
    v = V.v - axis_v
    band = t.soft(size * rows / 2 - np.abs(v)) * V.seen * m
    white(t, band, .004)
    sq = ((np.floor(V.u / size) + np.floor((v + size * rows / 2) / size)) % 2) * band
    t.paint(BLACK, sq)
    return t.paint(BLACK, t.soft(.007 - np.abs(np.abs(v) - size * rows / 2 - .012)) * V.seen * m)


def glass(t, m, lo, hi):
    """Dark window: deep blue black, lighter towards the sky, two slanting reflections."""
    v = np.clip((t.z - lo) / (hi - lo), 0, 1)
    t.paint(t.ramp(v, [(0, '#07090f'), (.6, '#141b2a'), (1, '#33445e')]), m)
    s = (t.y * np.sign(t.x + 1e-9) * (np.abs(t.n[:, 0]) > .5) + t.x * (np.abs(t.n[:, 0]) <= .5)) + t.z * .7
    t.light(.22, m * np.maximum(t.stripes(s, 1.1, .16, soft=.02), t.stripes(s - .2, 1.1, .05, soft=.01)), '#a8c6ea')
    return t.raise_(-.006, m)


def flames(t, across, along, tongues, m=1., edge=.02):
    """Licks of painted flame that stream back from the nose. tongues: [(middle, half width, length, sway)] in metres. -> (inside, rim)."""
    d = np.full(len(across), -9., np.float32)
    for c, w, l, sway in tongues:
        k = np.clip(along / l, 0, 1.2)
        mid = c + sway * np.sin(k * 3.0) * k
        half = w * np.where(k < 1, np.maximum(1 - k, 0) ** .62 * (1 + .55 * np.sin(np.clip(k * 1.9, 0, 1) * math.pi) * k), -.5)
        d = np.maximum(d, half - np.abs(across - mid))
    inside = t.soft(d) * m
    return inside, (t.soft(d + edge) * m - inside).clip(0, 1)


# ================================================================ wheels
def tyre_paint(R, W, word, tread, band):
    def fn(t):
        r, a, z = np.hypot(t.x, t.y), np.arctan2(t.y, t.x), t.z
        crown = smoothstep(r, R * .945, R * .965)
        side = 1 - crown
        t.paint(t.ramp((r / R - .6) / .4, [(0, '#0d0e11'), (.5, '#1b1d22'), (1, '#30333a')]))
        n = max(10, round(2 * math.pi * R / .15))
        g = a / (2 * math.pi) * n
        if tread == 'slick':
            for q in (-.28, .28):
                k = t.band(z, q * W, .018) * crown
                t.paint('#08090b', k).raise_(-.008, k)
        else:
            chev = (g + np.abs(z) / W * (1.6 if tread == 'vee' else 0) + (np.floor(z / W * 3 + .5) % 2) * .5 * (tread == 'block')) % 1
            k = np.maximum(smoothstep(np.abs(chev - .5), .30, .36), t.band(np.abs(z), W * (0 if tread == 'vee' else .167), .026)) * crown
            t.paint('#08090b', k).raise_(-.014, k)
            t.light(.10, (1 - k) * crown * smoothstep(np.abs(chev - .5), .30, .1), '#c8ccd8')
            lug = smoothstep(np.abs((g + .8) % 1 - .5), .24, .30) * side * smoothstep(r, R * .84, R * .87)
            t.paint('#0b0c0e', lug).raise_(-.008, lug)
        out = side * (z > 0)
        white(t, t.band(r, R * band, .022) * out, .003)
        rm = R * .79
        V = View(t, 0, r - rm, out)
        h = R * .145
        for q in (0, math.pi):
            V.u = -((a - math.pi / 2 - q + math.pi) % (2 * math.pi) - math.pi) * rm
            k = V.text(word, (0, 0), h, h * .66, .22, 0, .42)
            white(t, k, .004)
        t.light(.16, t.band(r, R * .93, .05, .03) * side, '#9aa4b8')
    return fn


def rim_paint(R, col):
    def fn(t):
        r = np.hypot(t.x, t.z)
        t.paint(t.ramp(r / R, [(0, '#98a092'), (.4, '#dfe4d6'), (1, '#ffffff')]) if col == 'cream' else t.ramp(r / R, [(0, LIME0), (.5, LIME), (1, LIME1)]))
        t.shade(.5, t.hollow, '#5a3a4a')
        t.paint(RED, t.soft(R * .27 - r))
        t.paint(BLACK, t.band(r, R * .27, .014))
        t.paint(STEEL, t.soft(R * .11 - r))
    return fn


def wheel(R, W, side=1, word='GUMMOR', tread='slick', band=.67, rim='cream', spokes=5, seg=36, hot=1.):
    """[(part, painter)] round the origin, axle along x, the outer face towards side * x."""
    r0 = R * .62
    prof = [(r0 - .012, -W * .40), (r0 + .01, -W * .47), (R * .80, -W * .515), (R * .93, -W * .485), (R * .985, -W * .40), (R, -W * .22), (R, W * .22), (R * .985, W * .40), (R * .93, W * .485), (R * .80, W * .515), (r0 + .01, W * .47), (r0 - .012, W * .40), (r0 - .02, W * .1), (r0 - .02, -W * .1)]
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    k = len(prof)
    v = [(r * math.cos(q), r * math.sin(q), z) for q in a for r, z in prof]
    f = [(i * k + j, ((i + 1) % seg) * k + j, ((i + 1) % seg) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(seg) for j in range(k)]
    turn = lambda g: g.rot(y=90 * side)
    ty = turn(Geo(v, f, sharp=70).use('skin').surface('smooth').brush(tyre_paint(R, W, word, tread, band)))
    # the disc behind the spokes: a soft glow, brighter towards its rim
    def disc(t):
        r = np.hypot(t.x, t.y)
        t.paint(t.ramp(r / r0, [(0, '#0a0506'), (.42, '#1c0a0a'), (.55, '#5a1208'), (.80, '#e04a12' if hot > .5 else '#9a2c0c'), (.90, '#ff9a3a' if hot > .5 else '#c84a14'), (.93, '#2a0c06'), (1, '#0a0607')]))
        th = np.arctan2(t.y, t.x)
        t.paint('#3a0e06', t.stripes(th * r0 * .7 + r * .5, r0 * .37, .16) * smoothstep(r, r0 * .56, r0 * .6) * smoothstep(r, r0 * .92, r0 * .88))
    dz = lathe([(0, W * .12), (r0 * .5, W * .12), (r0 * .97, W * .12), (r0 * .97, W * .06), (0, W * .06)], 28)
    dz = turn(dz.paint('#e04a12').use('glow:' + EMBER).brush(disc))
    # the star: spokes that widen towards the rim, cut from one piece, with a lip
    o = []
    for i in range(spokes):
        for da, rr in ((-.5, .30), (-.20, .42), (-.15, .80), (-.27, .985), (.27, .985), (.15, .80), (.20, .42)):
            q = (i + da) * 2 * math.pi / spokes + math.pi / 2
            o.append((rr * r0 * math.cos(q), rr * r0 * math.sin(q)))
    star = extrude(o, W * .10, .010).warp(lambda p: np.column_stack([p[:, 0], p[:, 1] + .10 * W * (1 - (np.hypot(p[:, 0], p[:, 2]) / r0) ** 2) - W * .40, p[:, 2]]))
    nut = lathe([(0, 0), (r0 * .2, 0), (r0 * .17, W * .10), (r0 * .09, W * .15), (0, W * .15)], 16, 1, 60).rot(x=90).move(0, -W * .32, 0)
    lip = ring(r0 * .985, 1, seg, section=[(-.030, W * .30), (-.004, W * .465), (.016, W * .47), (.012, W * .30)], sharp=60).rot(x=90)
    face = lambda g: g.rot(z=90 * side)
    pr = rim_paint(r0, rim)
    return [ty, dz] + [face(g.use('metal').surface('smooth').brush(pr)) for g in (star, nut, lip)]


# ================================================================ flying: lift rings
def light(t, m=1.):
    """The light of the flyers: white in the middle, cyan at the rim (m 0..1 = how near the middle)."""
    return t.paint(t.ramp(m, [(0, CYAN0), (.35, '#4fd8ee'), (.7, CYAN), (1, '#ffffff')]))


def lift_ring(R, H, blades=7, seg=30):
    """(nacelle, its painter, turbine, its painter) about the z axis: a smooth ring with a turbine of light in it."""
    r0 = R * .70
    prof = [(r0, -H * .30), (R * .78, -H * .5), (R * .92, -H * .34), (R, 0), (R * .95, H * .30), (R * .84, H * .5), (R * .74, H * .42), (r0, H * .12)]
    q = spline(np.array(prof + prof[:1]), 2)[:-1]
    g = ring(0, 1, seg, section=q, sharp=180)

    def shell(t):
        r = np.hypot(t.x, t.y)
        lacquer(t, -H * .8, H * .6)
        black(t, t.soft(r0 * 1.10 - r) + t.soft(-H * .20 - t.z, .01))
        a = np.arctan2(t.y, t.x)
        k = t.band(t.z, -H * .20, .022) * t.soft(r - R * .8)
        t.paint(CYAN, k)
        t.paint(BLACK, t.stripes(a * R, 2 * math.pi * R / 3, .16) * t.soft(t.z - H * .02) * t.soft(r - R * .80))

    def fan(t):
        r, a = np.hypot(t.x, t.y) / r0, np.arctan2(t.y, t.x)
        w = np.abs(((a / (2 * math.pi) * blades + r * .55) % 1) - .5) * 2
        light(t, np.clip(1.25 - w * 1.1, 0, 1) * smoothstep(r, .15, .4) * .8 + .1)
        t.paint('#0b2a36', smoothstep(w, .72, .86) * smoothstep(r, .24, .30))
        t.shade(.62, t.soft(-t.n[:, 2] - .15, .1), '#0a4a78')                    # dimmer from below
        t.paint(BLACK, t.soft(.26 - r, .02)); t.paint(LIME, t.soft(.13 - r, .02))
    d = lathe([(0, H * .12), (r0 * .25, H * .10), (r0 * 1.02, 0), (r0 * 1.02, -H * .06), (0, -H * .10)], 22, 1, 180)
    return g, shell, d, fan


def flame(path, w, thick=.05, res=6):
    """One lock of a mane or a fin: a flat blade along a curve, broad at the root, a point at the end. path in the flat frame; w: half widths, thin across x."""
    return tube(path, [(thick * (.35 + .65 * k / max(w)), k) for k in w], 12, res, up=(1, 0, 0), sharp=180)


# ================================================================ effects
def puff(R, seed, c0='#a89a90', c1='#fbf4ea', alpha=.62):
    """Tyre smoke: torn ribbons, warm grey below, cream above."""
    return torn(R * 1.25, seed, c0, c1, alpha)


def sweep(r0, r1, a0, a1, c0, c1, alpha=.8, seg=36):
    """A flat soft arc on the ground plane about the origin, degrees from +X towards +Y; it fades at both ends and on both rims."""
    k = np.linspace(0, 1, seg + 1)
    a = np.radians(a0 + (a1 - a0) * k)
    fade = np.sin(np.pi * np.clip(k, .001, .999)) ** .6
    v, col = [], []
    for w, al, c in ((0, 0, c0), (.35, 1, c0), (.7, 1, c1), (1, 0, c1)):
        r = r0 + (r1 - r0) * (.5 + (w - .5) * (.25 + .75 * fade))
        v.append(np.stack([r * np.cos(a), r * np.sin(a), 0 * a], 1))
        col.append(np.column_stack([np.tile(rgb(c), (seg + 1, 1)), al * alpha * fade]))
    n = seg + 1
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(seg)]
    return Geo(np.vstack(v), f, np.vstack(col), mat='fx', sharp=180)


# ================================================================ second generation: machines with the build of a beast, no cartoon faces
INK, INK1 = '#0d0f13', '#343a45'                                                 # graphite: the body under the armour


def creased(pts, r=.03):
    """A cross-section with crisp, slightly rounded corners: every inner corner becomes two points. Use with shell(..., res=1)."""
    p = [A(*q) for q in pts]
    out = [p[0]]
    for a, b, c in zip(p[:-2], p[1:-1], p[2:]):
        for e in (a, c):
            d = e - b; L = np.linalg.norm(d)
            out.append(b + d / max(L, 1e-9) * min(r, L * .32))
    return [tuple(q) for q in out + [p[-1]]]


def dense(outline, step=.09):
    """More points on straight edges, so that a plate follows a curved body and keeps its corners."""
    o = np.asarray(outline, float); out = []
    for a, b in zip(o, np.roll(o, -1, 0)):
        n = max(1, int(round(np.linalg.norm(b - a) / step)))
        out += [tuple(a + (b - a) * k / n) for k in range(n)]
    return out


def graphite(t, lo=INK, hi=INK1):
    """Dark satin body: nearly black below, a cool shoulder of light above, a thin light edge."""
    n = t.n[:, 2]
    t.paint(t.ramp(n * .5 + .5, [(0, '#08090c'), (.45, lo), (.78, '#23282f'), (1, hi)]))
    t.light(.16, smoothstep(np.abs(n - .55), .18, .0), '#a8b8d0')
    return t.shade(.6, smoothstep(t.hollow, .15, .8), '#050a14')


def shellcoat(t, k=None, deep=LIME0):
    """Armour lacquer with three values: k 0..1 runs from the shaded to the lit end of a plate (default: upwards)."""
    v = np.clip(t.n[:, 2] * .42 + .50, 0, 1) if k is None else np.clip(k * .62 + t.n[:, 2] * .28 + .10, 0, 1)
    t.paint(t.ramp(v, [(0, '#2c4506'), (.28, '#6d8f0c'), (.58, LIME), (.86, '#dcf552'), (1, '#f3ffa0')]))
    t.shade(.6, smoothstep(t.hollow, .15, .8), '#1c4a1a')
    return t


SHIELD = [(0, 1.22), (.62, .78), (1.0, .05), (.80, -.62), (.32, -.95), (-.32, -.95), (-.80, -.62), (-1.0, .05), (-.62, .78)]     # section of a limb: a ridge in front, flat flanks
CHROME = [(0, '#3c434e'), (.35, '#7f8a96'), (.62, '#dfe5ea'), (.75, '#ffffff'), (1, '#b8c4d0')]


def chrome(t):
    t.paint(t.ramp(t.n[:, 2] * .5 + .5, CHROME))
    return t.shade(.5, t.hollow, '#20283a')


# ================================================================ third generation: pure machines, nothing of a beast, no lime
BRASS = [(0, '#3a200c'), (.30, '#8a5a20'), (.58, '#cf9a3c'), (.80, '#f4d27a'), (1, '#fff3c4')]
COPPER = [(0, '#3a140c'), (.32, '#8a3c1e'), (.60, '#cc7040'), (.82, '#f0a878'), (1, '#ffe0c0')]
IRON = [(0, '#0b0c0f'), (.42, '#1b1e24'), (.72, '#363c46'), (1, '#767f8c')]
# The whole flying fleet hangs on two values. Change them here (or try one with RACER_LIGHT=... RACER_HULL=...) and build all eight again.
LIGHT = os.environ.get('RACER_LIGHT', '#c6e61e')                                 # the one light: turbines, canopy, edges, flames
HULL = os.environ.get('RACER_HULL', '#16181b')                                   # the lacquer, in its middle tone


def _shift(col, new, ref):
    """A shade that was mixed for the tone `ref`, moved over to the tone `new`: hue turned, saturation and lightness kept in proportion."""
    if new.lower() == ref:
        return col
    import colorsys
    rd = lambda h: colorsys.rgb_to_hls(*[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    (h, l, q), (hn, ln, qn), (hr, lr, qr) = rd(col), rd(new), rd(ref)
    l = l * ln / lr if l < lr else 1 - (1 - l) * (1 - ln) / (1 - lr)             # white stays white, black stays black
    c = colorsys.hls_to_rgb((h + hn - hr) % 1, l, min(1, q * qn / max(qr, 1e-3)))
    return '#' + ''.join(f'{round(255 * v):02x}' for v in c)


lit = lambda col: _shift(col, LIGHT, '#7fdcff')
hull = lambda col: _shift(col, HULL, '#1a2742')
GUN = [(0, hull('#080b10')), (.42, hull('#151b25')), (.72, hull('#2a3546')), (1, hull('#66768c'))]
NAVY = [(0, hull('#04060c')), (.40, hull('#0a1020')), (.72, hull('#1a2742')), (1, hull('#4a6288'))]
OX = [(0, '#1e0406'), (.40, '#4c0c10'), (.74, '#8a1c1c'), (1, '#d25a48')]


def coat(t, r, m=1., wear=.10):
    """Metal or lacquer from a ramp: dark below, a hard bright shoulder above, slightly uneven."""
    n = t.n[:, 2]
    t.paint(t.ramp(np.clip(n * .5 + .5 - t.hollow * .35 + t.noise(.35, 3, 2) * wear, 0, 1), r), m)
    t.light(.14, m * smoothstep(np.abs(n - .62), .14, .0), '#ffffff')
    return t


def seam(t, m, up=-.006):
    t.paint('#030406', m)
    return t.raise_(up, m)


def dots(t, u, v, step, r, m=1., col='#ffe6ae'):
    """A row of rivets where v = 0, every `step` along u."""
    d = np.hypot(((u / step) % 1 - .5) * step, v)
    k = t.soft(r - d) * m
    t.paint('#050507', t.soft(r * 1.5 - d) * m); t.paint(col, k)
    return t.raise_(.010, k)


def sheet(le, te, th, n=16, res=1):
    """A wing or fin between a leading and a trailing edge (points in the flat frame): thin, sharp in front, th = greatest thickness at each point."""
    q = np.linspace(0, 1, n)
    def run(p):
        p = np.asarray(p, float); k = np.linspace(0, 1, len(p))
        return np.column_stack([pchip(k, p[:, i])(q) for i in range(p.shape[1])])
    a, b, h = run(le), run(te), run(np.asarray(th, float)[:, None])[:, 0]
    mid = (a + b) / 2; tan = np.gradient(mid, axis=0)
    S = [(0, 0), (.10, .55), (.32, 1), (.65, .80), (1, .06), (1, -.06), (.65, -.80), (.32, -1), (.10, -.55)]
    rows = []
    for i in range(n):
        nn = np.cross(b[i] - a[i], tan[i]); nn /= max(np.linalg.norm(nn), 1e-9)
        rows.append(np.array([a[i] + (b[i] - a[i]) * u + nn * h[i] * w / 2 for u, w in S + S[:1]]))
    g = loft(rows, sharp=50)
    if ((g.v - g.v.mean(0)) * g.normals()).sum() < 0:
        g.f = [f[::-1] for f in g.f]
    return g.use('bone').surface('smooth')


# ================================================================ the car
SPOTS = {'FL': (1, 0), 'FR': (-1, 0), 'RL': (1, 1), 'RR': (-1, 1)}


class Car(Monster):
    def __init__(s, slug, name, yf, yr, track, R, wide, pitch=8, rise=0., head=None, number='7', lore='', hip=None, knee=(.16, .16), paw=(0, 0, 0), fly=False, hoof=False, info_h=None, skew=(0, 0, 0), skew2=(0, 0, 0), **info):
        """yf, yr: axles; track, R, wide: (front, rear) half track, wheel radius, tyre width; pitch, rise: the posture on the hind wheels.
        paw: how far the front wheels are lifted in the posture (out, along, up), like fists.
        hip: ((x, y, z), (x, y, z)) where front and rear legs leave the body, in the flat frame."""
        info.setdefault('deck', 'Racer'); info.setdefault('type', 'Machine'); info.setdefault('accent', LIME); info.setdefault('range', 'melee')
        """fly=True: lift rings instead of wheels. track, yf, yr, R then say where the rings sit, height[k] how high; they belong to the body and lean with it."""
        super().__init__(slug, name, lore=lore, **info)
        s.fly, s.hoof, height = fly, hoof, info_h or R
        s.tilt = [(0, 0, 0), (0, 0, 0)]
        s.yf, s.yr, s.track, s.R, s.wide, s.pitch, s.rise, s.number = yf, yr, track, R, wide, pitch, rise, number
        s.Rot = euler(-pitch)
        s.piv = A(0, yr, R[1])
        yh = head if head is not None else yf
        P = s.at
        s.bone('root', (0, 0, 0), (0, 0, .3))
        s.bone('hips', P(0, yr, R[1] + .15), P(0, (yr + yf) / 2, R[1] + .2), 'root')
        s.bone('chest', P(0, (yr + yf) / 2, R[1] + .2), P(0, yh, R[1] + .2), 'hips')
        s.bone('head', P(0, yh, R[1] + .2), P(0, yh - .6, R[1] + .15), 'chest')
        s.hub, s.legs = {}, {}
        for n, (q, k) in SPOTS.items():
            h = A(q * track[k], (yf, yr)[k], height[k]) + (A(q * paw[0], paw[1], paw[2]) if k == 0 else 0)
            if n == 'FR':
                h = h + A(*skew)
            if n == 'RL':
                h = h + A(*skew2)
            if fly:
                h = P(*h)
            hp = A(*(hip[k] if hip else (track[k] - wide[k] / 2 - .16, (yf + .42, yr - .42)[k], R[k] + .16)))
            hp[0] *= q
            a = P(*hp)
            end = h - A(q * (wide[k] / 2 + .05), 0, 0)
            d = end - a
            side = np.cross(d, (1, 0, 0)); side /= np.linalg.norm(side)
            if side[2] < 0:
                side = -side
            kn = (a + end) / 2 + side * knee[k]
            s.legs[n] = (a, kn, end)
            s.hub[n] = h
            s.bone(f'up{n}', a, kn, 'chest' if k == 0 else 'hips')
            s.bone(f'lo{n}', kn, end, f'up{n}')
            s.bone(f'hub{n}', end, end + A(q * .1, 0, 0), f'lo{n}')
            s.bone(f'wheel{n}', h, h + A(q * .1, 0, 0), f'hub{n}')
        s.sockets = []

    # ---- from the flat frame into the posture
    def at(s, *p):
        p = np.asarray(p if len(p) > 1 else p[0], float)
        return (p - s.piv) @ s.Rot.T + s.piv + A(0, 0, s.rise)

    def put(s, g, bone=None, bones=None, paint=None, mirror=False, power=3, mat=None):
        """Takes a part from the flat frame into the posture. paint(t) sees the flat frame: t.x t.y t.z and t.n."""
        g = g.copy()
        if mat:
            g.use(mat)
        if g.surf is None and not g.mat.startswith(('glow', 'fx')):
            g.surface('smooth')
        if len(g.p0) != len(g.v):
            g.p0 = g.v.copy()
        g.v = s.at(g.v) if g.v.ndim == 2 else g.v
        if paint:
            g.p0 = g.p0 if g.art == 'own' else (g.v - s.piv - A(0, 0, s.rise)) @ s.Rot + s.piv
            def fn(t, paint=paint):
                t.n = (t.n @ s.Rot).astype(np.float32)
                paint(t)
            g.brush(fn)
        if g.mat == 'bone' and g.grain is None:
            g.tile('leather', plain=True)                                     # satin: one soft highlight, the paint carries the look
        if bone is None and bones is None:
            bones = ['hips', 'chest', 'head']
        return s.add(g, bone, bones, power, mirror)

    # ---- forms
    @staticmethod
    def shell(sec, y0, y1, ny=44, nose=(.25, 3., .5), tail=(.2, 3., .5), res=5, dense=(), rake=None, sharp=60):
        """A body through cross-sections. sec(y) -> [(x, z), ...] on the left half, from the lower edge up to the middle line (x = 0).
        nose, tail: (depth, squareness, height the end closes to), None = open. rake(y, z) -> push along y."""
        y = np.linspace(0, 1, 400) * (y1 - y0) + y0
        w = 1 + sum(1.6 * np.exp(-((y - c) / r) ** 2) for c, r in dense) if dense else np.ones(400)
        c = np.cumsum(w); c = (c - c[0]) / (c[-1] - c[0])
        a, b = y0 + (nose[0] if nose else 0), y1 - (tail[0] if tail else 0)
        ys = [q for q in np.interp(np.linspace(0, 1, ny), c, y) if a + 1e-6 < q < b - 1e-6]
        S = (.30, .60, .80, .92, .975, 1)
        off = lambda q, d, n: d * (1 - (1 - q ** n) ** (1 / n))
        st = [(y0 + off(q, *nose[:2]), q, nose[2]) for q in S] if nose else [(y0, 1, 0)]
        st += [(q, 1, 0) for q in ys]
        st += [(y1 - off(q, *tail[:2]), q, tail[2]) for q in S[::-1]] if tail else [(y1, 1, 0)]
        rows = []
        for y, q, zm in st:
            p = spline(np.asarray(sec(y), float), res)
            p = np.column_stack([p[:, 0] * q, zm + (p[:, 1] - zm) * q]) if q < 1 else p
            full = np.vstack([p, (p[:-1] * [-1, 1])[::-1]])
            x = np.column_stack([full[:, 0], np.full(len(full), y), full[:, 1]])
            if rake:
                x[:, 1] += rake(x[:, 1], x[:, 2])
            rows.append(x)
        n, m = len(rows[0]), len(rows)
        f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n - 1)]
        for end, i in ((nose, 0), (tail, m - 1)):
            if end:                                                           # a point in the middle closes the last ring
                r = rows[i]
                rows.append((r.mean(0) if np.linalg.norm(r[0] - r[-1]) < 1e-3 else (r[0] + r[-1]) / 2)[None])
                e = sum(len(r) for r in rows) - 1
                f += [(e, i * n + j + 1, i * n + j) if i == 0 else (e, i * n + j, i * n + j + 1) for j in range(n - 1)]
        g = Geo(np.vstack(rows), f, sharp=sharp)
        nn, top = g.normals(), np.argmax(g.v[:, 2])
        if nn[top, 2] < 0:
            g.f = [q[::-1] for q in g.f]
        return g.use('bone').surface('smooth')

    def patch(s, body, outline, frm=(0, -1, 0), lift=.012, dome=.02, rings=4, res=4, sink=.02, sharp=180, steep=1.5):
        """A lens or lid that lies on the body. outline: [(u, v), ...] seen from direction frm: from the front u = x, v = z; from above u = x, v = y; from the left u = y, v = z."""
        d = -np.asarray(frm, float)
        o = np.asarray(outline, float)
        o = spline(np.vstack([o, o[:1]]), res)[:-1] if res > 1 else o
        if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
            o = o[::-1]
        ax = int(np.argmax(np.abs(d)))
        P = (lambda q: A(*[(q[0] if i == [j for j in range(3) if j != ax][0] else q[1]) if i != ax else -d[ax] * 12 for i in range(3)]))
        tree = BVHTree.FromPolygons([tuple(q) for q in body.v], body.f)
        c = o.mean(0)
        rows, last, c0 = [], None, None
        for j in range(rings + 2):
            k = min(j / rings, 1)
            row = []
            for q in (o if j else o[:1]):
                p = P(c + (q - c) * k)
                hit = tree.ray_cast(Vector(p), Vector(d))
                if hit[0] is None:
                    near = tree.find_nearest(Vector(last if last is not None else p)); hit = near
                x, n = np.array(hit[0]), np.array(hit[1])
                n = n if n @ -d > 0 else -n
                n = n * .5 - d * .5; n /= np.linalg.norm(n)
                last = x
                if c0 is None:
                    c0 = float(x @ d)
                over = float(x @ d) - c0 - steep * np.linalg.norm((q - c) * k)
                if over > 0 and j <= rings:
                    x = x - d * over
                row.append(x + n * (lift + dome * (1 - k ** 2) if j <= rings else -sink))
            rows.append(np.array(row))
        g = Geo(np.vstack(rows), [], sharp=sharp)
        m, f = len(o), []
        f += [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)]
        f += [(1 + (j - 1) * m + i, 1 + j * m + i, 1 + j * m + (i + 1) % m, 1 + (j - 1) * m + (i + 1) % m) for j in range(1, rings + 1) for i in range(m)]
        g.f = f
        if (g.normals() @ -d).mean() < 0:
            g.f = [q[::-1] for q in g.f]
        g.p0 = g.v.copy()
        return g.surface('smooth')

    def eye(s, body, outline, frm=(0, -1, 0), pupil=None, lid=None, bone='head', col='#ffd88a', dome=.03, plane=(0, 2), r=None, slide=(0, 0, 0), dial=False, lidpaint=None, lift=.022, lidbody=None):
        """A headlight that looks at you: a lit lens with a dark pupil under a lid of body colour. outline on the left half; both sides are made.
        pupil: (u, v) of its middle; lid: outline of the brow over it."""
        L = s.patch(body, outline, frm, .010, dome)
        o = np.asarray(outline, float)
        s.sockets.append((o, plane, float(L.v[:, 1].max()) + .06))
        c = np.asarray(pupil if pupil is not None else o.mean(0), float)
        r = r or np.ptp(o, axis=0).min() * .30
        a, b = plane

        def lens(t):
            u, v = np.abs(t.p[:, a]), t.p[:, b]
            d = np.hypot(u - c[0], v - c[1])
            t.paint(t.ramp(d / r, [(0, '#fff2c8'), (1.6, '#ffe2a0'), (3, '#ff9e3c'), (4.5, '#b8380e')]))
            t.paint('#ff7a1a', t.band(d, r * 1.12, r * .34))
            t.paint('#160507', t.soft(r - d))
            if dial:                                                            # a pressure gauge: cream face, marks, a red end of the scale; the needle's hub is the pupil
                R_ = np.ptp(o[:, 0]) / 2
                th = np.arctan2(v - c[1], u - c[0])
                t.paint(t.ramp(d / R_, [(0, '#fff6d8'), (.8, '#ffe2a0'), (1, '#c87a2a')]))
                t.paint('#2a1408', t.stripes(th * R_, R_ * math.pi / 8, .16) * t.soft(d - R_ * .68) * t.soft(R_ * .90 - d))
                t.paint(RED, t.soft(d - R_ * .72) * t.soft(R_ * .88 - d) * (th < -.2) * (th > -1.1))
                t.paint('#2a1408', View(t, u, v, np.ones(len(u))).ink([[c, c + A(.62, -.42) * R_]], R_ * .11))
                t.paint('#160507', t.soft(r - d))
            t.paint('#fffbe8', t.soft(r * .34 - np.hypot(u - c[0] + r * .3, v - c[1] - r * .38)))
        s.put(L, bone, paint=lens, mirror=True, mat='glow:' + col)
        if lid is not None:
            q = np.asarray(lid, float)
            g = s.patch(lidbody or body, lid, frm, lift + dome * .8, dome * .6, sink=.02)
            e = g.v[np.argmin(np.abs(g.v[:, b] - q[:, 1].max()) + .3 * np.abs(g.v[:, a] - q[:, 0].mean()))]
            down = A(0, 0, 0); down[b] = -1
            down = down + A(*[0 if k == b else x for k, x in enumerate(slide)])
            for k, sg in (('L', 1), ('R', -1)):
                f = A(sg, 1, 1)
                s.bone(f'lid.{k}', s.at(e * f), s.at((e + down * .1) * f), bone)
            s.lidmax = 1.05 * (q[:, 1].max() - o[:, 1].min()) / max((q[:, 1].max() - q[:, 1].min()) * .8, .02)

            def skin(t):
                lacquer(t)
                t.shade(.6, smoothstep(t.z, q[:, 1].min() + .035, q[:, 1].min()), '#1c3a10')
            s.put(g, 'lid.L', paint=lidpaint or skin, mirror=True, mat='bone')

    def socket(s, t, grow=.022, col='#120608'):
        """Paints the dark hollow round every eye on the body."""
        for o, (a, b), back in s.sockets:
            n = -t.n[:, 1] if b == 2 and a == 0 else t.n[:, 2] if b == 1 else np.abs(t.n[:, 0])
            V = View(t, np.abs(t.p[:, a]), t.p[:, b], smoothstep(n, .05, .2))
            k = V.poly(spline(np.vstack([o, o[:1]]), 5)[:-1], grow) * t.soft(back - t.p[:, 1], .02)
            t.paint(col, k).raise_(-.006, k)

    def slit(s, body, outline, frm=(0, -1, 0), bone='head', plane=(0, 2), lift=.006, col='#ffb03a'):
        """An eye of the second generation: a narrow slit of light in a black socket, no pupil. Put a hard brow over it."""
        L = s.patch(body, dense(outline, .05), frm, lift, .012, rings=2, res=1, sink=.03)
        o = np.asarray(outline, float)
        s.sockets.append((o, plane, float(L.v[:, 1].max()) + .10))
        a, b = plane; lo, hi = o.min(0), o.max(0)

        def light_(t):
            V = View(t, np.abs(t.p[:, a]), t.p[:, b], np.ones(len(t.p)))
            d = _away(V.u, V.v, [np.vstack([o, o[:1]])]) / max((hi[1] - lo[1]) * .30, 1e-3)
            t.paint(t.ramp(d, [(0, '#ff5a12'), (.45, col), (1, '#fff3cc')]))
        s.put(L, bone, paint=light_, mirror=True, mat='glow:' + col)

    def pad(s, body, outline, frm=(0, 0, 1), lift=.05, dome=.03, bones=None, bone=None, paint=None, mirror=True, trim=.022, col='lime', edge=CYAN, rings=3, sink=.03):
        """A raised plate of armour that follows the body below it, with one painted trim line along its rim.
        outline as in patch(): from above (x, y), from the left (y, z), from the front (x, z)."""
        g = s.patch(body, dense(outline), frm, lift, dome, rings=rings, res=1, sink=sink, steep=2.5)
        ax = int(np.argmax(np.abs(frm))); u, v = [k for k in range(3) if k != ax]
        o = np.asarray(outline, float); lo, hi = o[:, 1].min(), o[:, 1].max()

        def fn(t):
            V = View(t, np.abs(t.p[:, u]) if (u == 0 and mirror) else t.p[:, u], t.p[:, v], np.ones(len(t.p)))
            if col == 'lime':
                shellcoat(t)
            elif col == 'white':
                white(t, 1., 0)
            else:
                graphite(t)
            if paint:
                paint(t, V)
            rim = 1 - V.poly(o, -trim * 1.9)
            t.paint(BLACK, rim); t.paint(edge, (V.poly(o, -trim * .55) - V.poly(o, -trim * 1.5)).clip(0, 1))
        return s.put(g, bone, bones, paint=fn, mirror=mirror, mat='bone')

    def segment(s, name, p, r, up=(0, -1, 0), paint=None, section=SHIELD, res=4, mat='bone', posed=True, trim=(.10, .90), col='lime'):
        """One armoured part of a limb along the points p (posed space, as s.legs gives them): r = (half width, half depth) at each point."""
        g = tube(p, r, section=creased(list(section) + [section[0]], .16)[1:-1] if section is SHIELD else section, res=res, cap='round', up=up, sharp=180)
        L = float(np.ptp(g.p0[:, 2])); z0 = float(g.p0[:, 2].min())

        def fn(t):
            k = (t.z - z0) / L
            shellcoat(t, 1 - k) if col == 'lime' else graphite(t)
            if paint:
                paint(t, k)
            e = np.maximum(t.soft(trim[0] - k, .01), t.soft(k - trim[1], .01))
            graphite_ = t.col.copy(); graphite(t); g_ = t.col; t.col = graphite_ * (1 - e[:, None]) + g_ * e[:, None]
            t.paint(CYAN, t.band(k * L, trim[0] * L, .022) + t.band(k * L, trim[1] * L, .022))
        g.use(mat).surface('smooth')
        if mat == 'bone':
            g.tile('leather', plain=True)
        return s.add(g.brush(fn), name)

    def teeth(s, line, n, h, w, down=True, bone='head', lean=0., bend=.0, big=None):
        """A row of rounded tusks along a lip: line [(x, y, z), ...] over both halves, in the flat frame. One mesh."""
        p = spline(line, 8)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        out = None
        for i in range(n):
            k = (i + .5) / n
            q = A(*[np.interp(k * d[-1], d, p[:, j]) for j in range(3)]) + A(0, .045, 0)
            hh = h * (1 if big is None else big(abs(k * 2 - 1)))
            e = A(0, lean * hh, -hh if down else hh)
            g = tube([q - e * .12, q + e * .2, q + e * .65, q + e], [(w * .5, w * .42), (w * .46, w * .38), (w * .24, w * .20), (.004, .004)], 7, 2)
            out = g if out is None else out + g

        def ivory(t):
            z = line[0][2]
            k = np.clip((t.z - z) / (-h if down else h), 0, 1)
            t.paint(t.ramp(k, [(0, '#a8865c'), (.35, '#efdfbe'), (1, '#fffdf4')])).shade(.22, t.hollow, '#8a4a3a')
        out.sharp = 180
        return s.put(out, bone, paint=ivory, mat='bone')

    def wheels(s, word='GUMMOR', tread=('slick', 'slick'), rim='cream', spokes=5, leg=.075, seg=36, legs=True):
        """Four wheels and the legs that carry them."""
        for n, (q, k) in SPOTS.items():
            for g in wheel(s.R[k], s.wide[k], q, word, tread[k], rim=rim, spokes=spokes, seg=seg):
                g.v += s.hub[n]
                s.add(g, f'wheel{n}')
            if not legs:
                continue
            s.leg(n, leg)

    def leg(s, n, leg=.075):
        """One leg: a steel upper arm, a damper with a red spring."""
        a, b, c = s.legs[n]
        r = leg

        def steel(t):
            t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#2a2d34'), (.6, '#8e97a2'), (1, '#eef1f2')])).shade(.5, t.hollow, '#2a1a38')

        def strut(t):                                                       # lower leg: a damper with a red spring
            L = np.linalg.norm(c - b)
            k = t.stripes(t.z + t.around() * .12, .07, .52) * (t.z > L * .16) * (t.z < L * .72)
            t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#17181c'), (1, '#4a4f5a')]))
            t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, RED0), (.6, RED), (1, RED1)]), k).raise_(.012, k)
        s.add(tube([a, (a + b) / 2, b], [(r * .9, r * 1.35), (r * .8, r * 1.1), (r * .75, r * .95)], 14, 3).use('metal').surface('smooth').brush(steel), f'up{n}')
        s.add(tube([b, (b + c) / 2, c], [r * .95, r * 1.0, r * .85], 14, 4).use('skin').surface('smooth').brush(strut), f'lo{n}')
        s.add(ball((r * .8, r * 1.35, r * 1.35), 14, 8).move(*b).use('metal').surface('smooth').brush(steel), f'lo{n}')
        s.add(lathe([(0, -.06), (r * 1.3, -.05), (r * 1.3, .05), (0, .06)], 16).rot(y=90).move(*c).use('metal').surface('smooth').brush(steel), f'hub{n}')

    def finish(s, **kw):
        if '--count' in sys.argv:
            import collections
            n = collections.Counter()
            for g in s.parts:
                n[('fx ' if g.fx else '') + g.w[1][0] + ' ' + g.mat[:6]] += sum(len(f) - 2 for f in g.f)
            print('COUNT', n.most_common(14))
        super().finish(**kw)

    # ---- parts every car has
    def arch(s, y, base, gap=(.10, .09)):
        """The lower edge of a body: lifted to a round arch over each wheel."""
        if s.fly or s.hoof:                                                    # no wheels, no arches: one poured form
            return base
        for y0, R, g in zip((s.yf, s.yr), s.R, gap):
            d, r = abs(y - y0), R + g
            if d < r:
                base = max(base, R + math.sqrt(r * r - d * d) - .02)
        return base

    def tub(s, x, y0, y1, z0, z1, bones=None):
        """The dark floor that closes the body from below."""
        return s.put(block((x * 2, y1 - y0, z1 - z0), bevel=min(.05, (z1 - z0) * .3)).move(0, (y0 + y1) / 2, (z0 + z1) / 2).use('skin'), bones=bones,
                     paint=lambda t: t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#0a0a0c'), (1, '#24262c')])))

    def maw(s, x, y, z0, z1, bone='head', slat=.062, bars=0):
        """The throat behind the teeth: radiator slats with embers behind them; bars: cream grille bars in front, a closed row of teeth."""
        def throat(t):
            k = np.clip(1 - np.hypot(t.x / x, (t.z - (z0 + z1) / 2) / (z1 - z0)), 0, 1)
            t.paint(t.ramp(k, [(0, '#120304'), (.4, '#6a1408'), (1, '#ff6a20')])).paint('#0c0405', t.stripes(t.z, slat, .55, soft=.006))
            if bars:
                k = t.stripes(t.x + x, 2 * x / bars, .42, soft=.006)
                t.paint(t.ramp(np.abs(((t.x + x) / (2 * x / bars)) % 1 - .5) / .21, [(0, '#fff8e8'), (.6, '#d8c49c'), (1, '#6a4a3a')]), k).raise_(.012, k)
        s.put(block((x * 2, .05, z1 - z0), bevel=.01).move(0, y, (z0 + z1) / 2).paint('#ff6a20').use('glow:' + EMBER), bone, paint=throat)

    def pipe(s, path, r, bone='hips', mirror=True, col='chrome', sides=16, res=6):
        """An exhaust: chrome (or black), straw-coloured where it runs hot, with a dark mouth."""
        g = tube(path, r, sides, res, cap='flat', sharp=60)
        n = len(path)
        mouth, r1 = A(*path[-1]), np.max(np.asarray(r, float).ravel()[-1])

        def fn(t):
            t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#5c6470'), (.5, '#b9c2ca'), (1, '#ffffff')] if col == 'chrome' else [(0, '#0c0d10'), (.6, '#23262c'), (1, '#4a4f58')])).shade(.4, t.hollow, '#3a2a48')
            d = np.linalg.norm(np.column_stack([np.abs(t.x), t.y, t.z]) - np.abs(mouth) * [1, 0, 0] - mouth * [0, 1, 1], axis=1)
            t.paint('#b0703a', smoothstep(d, r1 * 5, r1 * 1.4) * .45).paint('#0a0a0c', smoothstep(d, r1 * .86, r1 * .74))
        return s.put(g.use('metal' if col == 'chrome' else 'skin'), bone, paint=fn, mirror=mirror)

    def lamp(s, body, outline, frm=(0, 1, 0), bars=3, bone='hips', col='#ff4a2a', lift=.012, dome=.02, mirror=True):
        """A tail lamp: red glass with dark ribs."""
        L = s.patch(body, outline, frm, lift, dome)
        o = np.asarray(outline, float); lo, hi = o.min(0), o.max(0)

        def fn(t):                                                              # a second pair of eyes: red, with a dark slit
            u, v = (np.abs(t.x) - lo[0]) / (hi[0] - lo[0]), (t.z - lo[1]) / (hi[1] - lo[1])
            d = np.hypot((u - .45) * 1.1, (v - .5) * .8)
            t.paint(t.ramp(d, [(0, '#ffd0a0'), (.22, '#ff5a36'), (.6, '#8a0c0a')])).paint('#1a0406', t.soft(.11 * (hi[0] - lo[0]) - np.abs(np.abs(t.x) - lo[0] - .45 * (hi[0] - lo[0]))))
        return s.put(L, bone, paint=fn, mirror=mirror, mat='glow:' + col)

    def rings(s, arm=.10, blades=7, H=(.20, .24), which=(0, 1), tilt=((0, 0, 0), (0, 0, 0)), arms=True):
        """Lift rings in place of wheels, each on one smooth wing blade. which: 0 front, 1 rear pair; tilt: how a pair is turned (left side, the right one mirrors it)."""
        s.tilt = list(tilt)
        for n, (q, k) in SPOTS.items():
            if k not in which:
                continue
            turn = euler(tilt[k][0], q * tilt[k][1], q * tilt[k][2])
            g, shell, d, fan = lift_ring(s.R[k], H[k], blades)
            c = (s.hub[n] - s.piv - A(0, 0, s.rise)) @ s.Rot + s.piv if s.fly else s.hub[n]
            for part, fn, b in ((g, shell, f'hub{n}'), (d, fan, f'wheel{n}')):
                part.p0 = part.v.copy()
                part.v = part.v @ turn.T + c
                part.v = s.at(part.v) if s.fly else part.v
                part.use('bone' if part is g else 'glow:' + CYAN)
                if part is g:
                    part.surface('smooth').tile('leather', plain=True)
                s.add(part.brush(fn), b)
            if not arms:
                continue
            a, e = s.legs[n][0], s.legs[n][2]

            def blade(t):
                lacquer(t, .2, .9); black(t, t.soft(-.1 - t.n[:, 2], .05)); t.paint(CYAN, t.band(t.z, .5, .0))
            u = s.Rot @ A(0, 0, 1)
            w = e + (s.hub[n] - e) * .15
            mid = (a + w) / 2 + u * .04
            s.add(tube([a, mid, w], [(arm * 1.9, arm * .62), (arm * 1.5, arm * .5), (arm * 1.7, arm * .45)], 12, 4, up=u, sharp=180).use('bone').surface('smooth').tile('leather', plain=True)
                  .brush(lambda t: (t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#0c0d10'), (.55, '#22252b'), (.8, '#8aa610'), (1, LIME)])))), f'hub{n}')

    def plasma(s, tag, p, d, L, w, n=1, bone=None):
        """A soft tongue of light behind an engine, always lit: a glowing cone, white at the root. On its own bone, so that it can grow."""
        d = A(*d); d /= np.linalg.norm(d)
        a, r = s.at(p), s.Rot @ d
        b = s.bone('jet_' + tag, a, a + r * L, bone or 'hips')
        L *= 1.35                                                             # three veils one in the other: a pale core, soft at the rim, clear at the end
        for r1, l1, c0, c1, al in ((1.25, 1., '#4fd8ee', CYAN0, .22), (.92, .80, CYAN, '#4fd8ee', .34), (.55, .58, '#ffffff', CYAN, .75)):
            if getattr(s, 'tint', False):                                       # the fleet's flames follow its light
                c0, c1 = lit(c0), lit(c1)
            g = lathe([(w * r1 * r, L * l1 * z) for r, z in ((.86, 0), (1, .10), (.98, .28), (.80, .55), (.45, .82), (.0, 1.))], 16, 2, 180)
            k = np.clip(g.v[:, 2] / (L * l1), 0, 1)
            g.col[:, :3] = mix(c0, c1, k)
            g.col[:, 3] = al * (1 - smoothstep(k, .25, 1.))
            g.f = [q for q in g.f if min(g.v[q_, 2] for q_ in q) > 1e-6 or max(g.v[q_, 2] for q_ in q) > 1e-6]
            s.add(g.use('fx').aim(a, r), b)
        return b

    # ---- driving
    DEF = dict(x=0, y=0, z=0, yaw=0, p=0, r=0, h=0, sx=0, sy=0, tw=0, bp=0, by=0, hp=0, hy=0, hr=0, jaw=0, lid=0, steer=0, spinF=0, spinR=0, ff=0, rf=0, pv=0,
               FLx=0, FLy=0, FLz=0, FRx=0, FRy=0, FRz=0, RLx=0, RLy=0, RLz=0, RRx=0, RRy=0, RRz=0)

    def drive(s, name, L, keys, extra=None, shake=0, jawmax=1., step=2, spinloop=True, bore=None, **kw):
        """A clip from high-level keys {frame: dict(param=value)}; a parameter is only keyed where it is named, 0 = the posture.
        x y z yaw: the whole car on the road. p: nose up, r: lean to its left, h sx sy: body over the wheels, tw: twist of the shoulders,
        bp by: bend between hips and shoulders (nose up, to its left), hp hy hr: head. jaw, lid: 0..1. steer: front wheels to its left.
        spinF, spinR: extra turns of the wheels. ff, rf: 0..1 how far the front or rear wheels leave the road with the body. FLx...: a wheel on its own.
        pv: the body turns about the rear axle (0) or the front axle (1)."""
        T = {}
        for q, d in s.DEF.items():
            fr = {f: k[q] for f, k in keys.items() if q in k}
            d = 1 if s.fly and q in ('ff', 'rf') else d
            fr.setdefault(0, d); fr.setdefault(L, fr[0] if kw.get('loop') else d)
            x = sorted(fr)
            T[q] = pchip(x, [fr[i] for i in x])
        frames = sorted(set(range(0, L + 1, step)) | {L} | set(keys))
        val = {f: {q: float(T[q](f)) for q in T} for f in frames}
        for e in val.values():                                                  # a bend the body keeps in every clip
            for q, x in getattr(s, 'keep', {}).items():
                e[q] += x
        if s.fly:
            for e in val.values():
                e['ff'] = e['rf'] = 1
        # rolling
        roll = {n: [0.] for n in SPOTS}
        for a, b in zip(frames[:-1], frames[1:]):
            for n, (q, k) in SPOTS.items():
                def ground(f):
                    e = val[f]
                    return euler(z=e['yaw']) @ (s.hub[n] + A(e[n + 'x'], e[n + 'y'], 0)) + A(e['x'], e['y'], 0)
                m = val[b]
                h = euler(z=m['yaw'] + (m['steer'] if k == 0 else 0)) @ A(0, -1, 0)
                roll[n].append(roll[n][-1] + math.degrees((ground(b) - ground(a)) @ h / s.R[k]))
        K = {f: {} for f in frames}
        for n, (q, k) in SPOTS.items():
            if s.fly or s.hoof:                                                           # the turbine turns all the time, faster with spinF, spinR
                ax = Vector((s.Rot if s.fly else np.eye(3)) @ euler(s.tilt[k][0], q * s.tilt[k][1], q * s.tilt[k][2]) @ A(0, 0, 1)); n0 = max(1, round(L / getattr(s, 'pace', 15))); top = round(val[L]['spinF' if k == 0 else 'spinR'])
                for f in frames:
                    a = 2 * math.pi * (n0 * f / L + val[f]['spinF' if k == 0 else 'spinR'] + (0 - (val[L]['spinF' if k == 0 else 'spinR'] - top)) * f / L)
                    K[f][f'wheel{n}'] = dict(rot=tuple(math.degrees(v) for v in Quaternion(ax, q * a).to_euler('XYZ')))
                continue
            sp = 'spinF' if k == 0 else 'spinR'
            tot = [roll[n][i] + val[f][sp] * 360 for i, f in enumerate(frames)]
            miss = round(tot[-1] / 360) * 360 - tot[-1]
            for i, f in enumerate(frames):
                w = smoothstep(f, 0, L)
                K[f][f'wheel{n}'] = dict(rot=(tot[i] + miss * float(w), 0, 0))
        hull, low, pose_ = {}, {}, {}
        if s.fly:                                                              # where the body is lowest, frame by frame
            for g in s.parts:
                b = g.w[1][0]
                b = {'hub': 'hips' if b[3:4] == 'R' else 'chest'}.get(b[:3], b)
                if not g.fx and b in ('hips', 'chest', 'head', 'jaw'):
                    hull.setdefault(b, []).append(g.v[::3])
            if getattr(s, 'skirt', None) is not None:                          # the sweep of blades that turn
                hull.setdefault('hips', []).append(s.skirt)
            hull = {b: np.vstack(v) for b, v in hull.items()}
        for f in frames:
            e = val[f]
            tr = math.sin(f * 2 * math.pi / 6) * shake if shake else 0
            Rr, Pr = euler(z=e['yaw']), A(e['x'], e['y'], e['z'])
            K[f]['root'] = dict(rot=(0, 0, e['yaw']), loc=(e['x'], e['y'], e['z']))
            Rb = euler(-e['p'], e['r'], 0)
            H = s.bones['hips'][0]
            pv = A(0, s.yr + (s.yf - s.yr) * e['pv'], s.R[1])
            loc = pv + Rb @ (H - pv) + A(e['sx'], e['sy'], e['h'] + tr) - H
            K[f]['hips'] = dict(rot=(-e['p'], e['r'], 0), loc=tuple(loc))
            K[f]['chest'] = dict(rot=(-e['bp'], e['tw'], e['by']))
            K[f]['head'] = dict(rot=(-e['hp'], e['hr'], e['hy']))
            if 'jaw' in s.bones:
                K[f]['jaw'] = dict(rot=(e['jaw'] * s.jawdeg * jawmax, 0, 0))
            if 'lid.L' in s.bones:
                for q in 'LR':
                    K[f][f'lid.{q}'] = dict(scale=(1, 1 + e['lid'] * (s.lidmax - 1), 1))
            G = {'root': (Rr, Pr)}                                            # bone -> (turn, where its rest frame's origin goes)
            def go(b, rot, loc=(0, 0, 0)):
                p = s.bones[b][2]
                Rp, Op = G[p]
                h = s.bones[b][0]
                R_ = Rp @ euler(*rot)
                G[b] = (R_, Op + Rp @ (h + np.asarray(loc)) - R_ @ h)
            go('hips', K[f]['hips']['rot'], loc)
            go('chest', K[f]['chest']['rot'])
            go('head', K[f]['head']['rot'])
            if 'jaw' in K[f]:
                go('jaw', K[f]['jaw']['rot'])
            pose_[f] = G
            if s.fly:
                low[f] = min(((R_ @ v.T)[2] + O_[2]).min() for b, v in hull.items() for R_, O_ in (G[b],))
            for n, (q, k) in SPOTS.items():
                a, kn, end = s.legs[n]
                par = 'chest' if k == 0 else 'hips'
                Rp, Op = G[par]
                P0, w = Op + Rp @ a, e['ff' if k == 0 else 'rf']
                off = A(e[n + 'x'], e[n + 'y'], e[n + 'z'])
                St = euler(z=e['steer'] if k == 0 else 0)
                hubR = Rr @ St
                E = Pr + Rr @ (s.hub[n] + off) + hubR @ (end - s.hub[n])
                E2 = Op + Rp @ (end + off)
                E = E * (1 - w) + E2 * w
                l1, l2 = np.linalg.norm(kn - a), np.linalg.norm(end - kn)
                d = E - P0
                D = min(max(np.linalg.norm(d), abs(l1 - l2) + 1e-3), (l1 + l2) * .9995)
                u = d / np.linalg.norm(d)
                pole = (kn - a) - (end - a) * ((kn - a) @ (end - a) / ((end - a) @ (end - a)))
                pole = Rp @ pole; pole -= u * (pole @ u); pole /= np.linalg.norm(pole)
                x = (l1 * l1 + D * D - l2 * l2) / (2 * D)
                K2 = P0 + u * x + pole * math.sqrt(max(l1 * l1 - x * x, 0))
                V3 = lambda z: Vector(z)
                r1 = np.array((V3(Rp @ (kn - a)).rotation_difference(V3(K2 - P0))).to_matrix()) @ Rp
                r2 = np.array((V3(r1 @ (end - kn)).rotation_difference(V3(P0 + u * D - K2))).to_matrix()) @ r1
                qa, qb = Matrix(hubR).to_quaternion(), Matrix(Rp @ St).to_quaternion()
                r3 = np.array(qa.slerp(qb, w).to_matrix())
                deg = lambda M: tuple(math.degrees(v) for v in Matrix(M).to_euler('XYZ'))
                K[f][f'up{n}'] = dict(rot=deg(Rp.T @ r1))
                K[f][f'lo{n}'] = dict(rot=deg(r1.T @ r2))
                K[f][f'hub{n}'] = dict(rot=deg(r2.T @ r3))
        if s.fly:                                                              # a flyer never dips into the ground: it is lifted over it in good time
            need = np.array([max(0., .06 - (getattr(s, 'sink', 0) if name == 'defeat' else 0) - low[f]) for f in frames])
            fr = np.array(frames, float)
            up = np.array([max(n * math.exp(-((f - g) / 5) ** 2) for n, g in zip(need, fr)) for f in fr])
            for f, u in zip(frames, up):
                x, y, z = K[f]['root']['loc']
                K[f]['root']['loc'] = (x, y, z + float(u) * min(1, f / 3 if name != 'summon' else 1, (L - f) / 3 if name != 'defeat' else 1))
        for f, pose in (extra or {}).items():
            for b, e in pose.items():
                i = min(max(f, 0), L); j = min(frames, key=lambda q: abs(q - i)); m, up = val[j], K[j]['root']['loc'][2]
                if e.pop('free', False):                                        # it stays where it is on the road and does not ride along with the car
                    h, R0 = s.bones[b][0], euler(z=m['yaw']); e['loc'] = tuple(R0.T @ (h + np.asarray(e['loc']) - A(m['x'], m['y'], up)) - h)
                    e['rot'] = tuple(math.degrees(v) for v in Matrix(R0.T @ euler(*e.get('rot', (0, 0, 0)))).to_euler('XYZ'))
                on = e.pop('on', None)
                if on:                                                          # its root sits on this bone of the body
                    R1, O1 = pose_[j][on]; h = s.bones[b][0]; e['loc'] = tuple(O1 + R1 @ (h + np.asarray(e.get('loc', (0, 0, 0)), float)) - h)
            K.setdefault(f, {}).update(pose)
        for f in frames if bore else ():                                        # the ring on its hub, with all that is fixed to it: {frame: degrees}
            x = sorted(bore); a = float(pchip(x, [bore[i] for i in x])(f))
            K[f]['hubRL'] = dict(rot=tuple(math.degrees(v) for v in Matrix(euler(*K[f]['hubRL']['rot']) @ euler(y=a)).to_euler('XYZ')))
        s.clip(name, L, K, **kw)

    def crash(s, keys, L=50, land=29, extra=None):
        """How he goes down: struck in the air, on the floor at land, and there he stays. keys start on frame 7, where the game comes in, near the pose of the guard.
        The jets die on the way down, the turbines run out. z may be far too low: he is laid on the floor, whatever his shape; s.sink: how deep a fin or a rim may dig in, or he lies propped up on it. Keep y small: the game throws him, and his shadow stays with the throw."""
        K = extra or {}
        for b in s.jets_all():
            for f, x in ((0, 1), (7, 1.5), (13, .7), (18, 1.1), (23, .3), (land, HIDDEN), (L, HIDDEN)):
                K.setdefault(f, {})[b] = dict(scale=(max(x, HIDDEN),) * 3)
        n0 = max(1, round(L / getattr(s, 'pace', 15)))
        for f in (0, 7, 14, 21, land, 38, L):
            x = f / L; keys.setdefault(f, {}).update({q: n0 * ((1 - (1 - x) ** 2.4) - x) for q in ('spinF', 'spinR')})
        s.drive('defeat', L, keys, K, step=1)

    def jets_all(s):
        return s.jets

    def jaw(s, y, z, deg=26):
        """The hinge of the lower jaw, in the flat frame."""
        s.jawdeg = deg
        s.bone('jaw', s.at(0, y, z), s.at(0, y - .5, z - .02), 'head')

    # ---- effects
    def fx(s, name, p, d=UP, L=.4, parent='root'):
        p = np.asarray(p, float); d = np.asarray(d, float)
        return s.bone('fx_' + name, p, p + d / np.linalg.norm(d) * L, parent)

    def smoke(s, tag, spots, R=.34, seed=0):
        """Puffs of tyre smoke at rest places [(x, y, z), ...]. Show them with show()."""
        out = []
        for i, p in enumerate(spots):
            n = s.fx(f'{tag}{i}', p)
            s.add(puff(R * (.8 + .4 * ((i * 7) % 5) / 4), seed + i, *getattr(s, 'cloud', ())).move(*p), n)
            out.append(n)
        return out

    def effects(s, end, back=4, dust=6, wall=7, R=.34, wallat=None, arc=1.7, high=.5, cols=('#9cc40a', LIME, WHITE, '#ffffff')):
        """The set every car has: smoke from the hind wheels, dust and sparks and two soft arcs at the target (end: its y), a wall of smoke for the guard."""
        s.END = end
        s.f_back = s.smoke('smoke', [(q * (s.track[1] + .10 + .20 * i), s.yr + s.R[1] * .8 + .32 * i, R * .9) for i in range(back) for q in (1, -1)], R)
        s.f_dust = s.smoke('dust', [((i - (dust - 1) / 2) * R * 1.25, end + .22 * abs(i - (dust - 1) / 2) ** 1.2, R * .8) for i in range(dust)], R * .85, 20)
        s.f_sp = s.sparks('spark', (0, end, high), 10)
        s.fx('arc', (0, end + .5, .06)); s.add(sweep(arc * .5, arc, 200, 340, cols[0], cols[1], .8), 'fx_arc')
        s.fx('arc2', (0, end + .5, .08)); s.add(sweep(arc * .88, arc * 1.08, 210, 330, cols[2], cols[3], .7), 'fx_arc2')
        w = wallat or (abs(s.yf) + s.R[0] + .35)
        s.f_wall = s.smoke('wall', [(w * math.cos(a), w * math.sin(a), R) for a in np.radians(np.linspace(205, 335, wall))], R * 1.1, 40)

    def burn(s, K, f0, n=None, life=18, lag=1.4, size=1., far=.9):
        smoke_out(K, s.f_back[:n], f0, lambda i: ((-1) ** i * .25, far, .15), life, lag, size)

    def blow(s, K, f, size=1.):
        """The blow lands: dust, sparks, two arcs."""
        n = len(s.f_dust)
        smoke_out(K, s.f_dust, f, lambda i: ((i - (n - 1) / 2) * .32, -.30, .1), 16, .4, size)
        spark_out(K, s.f_sp, f)
        show(K, 'fx_arc', (f, .5 * size, (0, 0, 0)), (f + 4, 1.05 * size, (0, 0, 0)), (f + 13, 0, (0, -.1, 0)))
        show(K, 'fx_arc2', (f + 1, .5 * size, (0, 0, 0)), (f + 6, 1.12 * size, (0, 0, 0)), (f + 16, 0, (0, -.1, 0)))

    def graze(s, K, f, at, way, far=1.5, spread=.45, life=9, size=2.2, drop=.5, lag=0., seed=3):
        """Metal on metal: the sparks fly off from this place on the road, all in the direction of the blow. at, way: metres of the model; lag: frames from one spark to the next."""
        rnd = np.random.default_rng(seed); w = A(*way); w /= np.linalg.norm(w)
        for i, (b, d) in enumerate(s.f_sp):
            v = w + rnd.uniform(-1, 1, 3) * A(1, 1, .8) * spread; v /= np.linalg.norm(v); h, k, f1 = s.bones[b][0], rnd.uniform(.6, 1.15), f + round(i * lag)
            K.setdefault(f1 - 1, {})[b] = dict(scale=HIDDEN, loc=(0, 0, 0))
            for j in range(life + 1):
                u = j / life; e = v * far * k * (1 - (1 - u) ** 1.8) - A(*UP) * drop * u * u; t = v * 1.8 * (1 - u) ** .8 - A(*UP) * 2 * drop * u / far; q = Vector(d).rotation_difference(Vector(t))
                K.setdefault(f1 + j, {})[b] = dict(scale=max(size * math.sin(math.pi * min(1, .3 + .7 * u)), HIDDEN), loc=tuple(A(*at) - h + e), rot=tuple(math.degrees(x) for x in q.to_euler('XYZ')), free=True)

    def gust(s, K, f0, bones, size=1.6, life=10):
        """The jets flare up."""
        for b in bones:
            for f, x in ((f0, 1), (f0 + 3, size), (f0 + life, size * .8), (f0 + life + 5, 1)):
                K.setdefault(f, {})[b] = dict(scale=(1 + (x - 1) * .3, x, 1 + (x - 1) * .3))

    def screen(s, K, f0, life=26, size=1.):
        """The wall of smoke rolls up in front."""
        smoke_out(K, s.f_wall, f0, lambda i: (.2 * math.cos(i), -.2, .2), life, 1.0, size)

    def sparks(s, tag, p, n=8, size=.26, spread=1., up=.5, seed=1):
        """n short sparks from p. -> [(bone, direction)]"""
        out, rnd = [], np.random.default_rng(seed)
        for i in range(n):
            a = 2 * math.pi * (i + rnd.uniform(-.2, .2)) / n
            d = A(math.cos(a) * spread, math.sin(a) * spread, up * rnd.uniform(.6, 1.5)); d /= np.linalg.norm(d)
            b = s.fx(f'{tag}{i}', p)
            s.add(tube(np.array([-d * size * .6, d * 0, d * size * .4]) + np.asarray(p, float), [.004, .030, .010], 6, 2).paint('#ffc060').use('glow:' + AMBER), b, fx=True)
            out.append((b, d))
        return out


def show(K, bone, *steps):
    """steps: (frame, scale, (x, y, z)[, turn about z]) for an effect; it is hidden outside of them."""
    a = steps[0]
    if a[0] > 0:
        K.setdefault(int(a[0]) - 1, {})[bone] = dict(scale=HIDDEN, loc=tuple(a[2]))
    for st in steps:
        f, sc, loc = st[:3]
        K.setdefault(int(f), {})[bone] = dict(scale=max(sc, HIDDEN), loc=tuple(loc), rot=(0, 0, st[3] if len(st) > 3 else 0))


def smoke_out(K, bones, f0, drift, life=16, lag=1.2, size=1.):
    """Lets puffs roll out one after another: up quickly, away along drift(i), then they shrink."""
    for i, b in enumerate(bones):
        a, d = f0 + i * lag, np.asarray(drift(i), float)
        show(K, b, (a, 0, d * 0), (a + 4, .75 * size, d * .35), (a + life * .5, 1.05 * size, d * .75), (a + life, 0, d + A(0, 0, .25)))


def spark_out(K, sp, f0, far=.9, life=11, drop=.5):
    for i, (b, d) in enumerate(sp):
        show(K, b, (f0, .2, d * 0), (f0 + 3, 1, d * far * .55), (f0 + life * .6, .8, d * far * .9 - A(0, 0, drop * .3)), (f0 + life, 0, d * far - A(0, 0, drop)))


# ================================================================ the fleet: flying racers of navy and gunmetal, one light (first of them: monopard)
ICE, ICE1, DEEP = lit('#7fdcff'), lit('#e6fbff'), lit('#0c5c92')


def pinstripe(t, x0=0., width=.05, skip=(), m=1.):
    """The mark of the deck: one thin lacquer line in the colour of the light, along the back. skip: (y0, y1) stretches without it."""
    k = t.soft(width / 2 - np.abs(t.x - x0)) * smoothstep(t.n[:, 2], .15, .4) * m
    for a, b in skip:
        k = k * (1 - t.soft(np.minimum(t.y - a, b - t.y)))
    t.paint('#020304', (t.soft(width / 2 + .014 - np.abs(t.x - x0)) * smoothstep(t.n[:, 2], .15, .4) * m - k).clip(0, 1) * .7)
    n = np.clip(t.n[:, 2] * .5 + .5, 0, 1)
    t.paint(t.ramp(n, [(0, _shift('#0c5c92', LIGHT, '#7fdcff')), (.6, LIGHT), (1, LIGHT)]), k)


def fan_light(t, r0, blades, a=0, b=1, u=2, core=.27, twist=.60):
    """Turbine blades of light about an axis: dark near the hub, bright at the rim. a, b: the axes of its plane."""
    P = (t.x, t.y, t.z); r, w_ = np.hypot(P[a], P[b]) / r0, np.arctan2(P[b], P[a])
    w = np.abs(((w_ / (2 * math.pi) * blades + r * twist) % 1) - .5) * 2
    t.paint(t.ramp(np.clip(1.0 - w, 0, 1) * smoothstep(r, core * .6, .95), [(0, lit('#04121e')), (.35, DEEP), (.70, ICE), (1, ICE1)]))
    t.paint('#03070d', smoothstep(w, .70, .82) * smoothstep(r, core * .9, core * 1.1)); t.paint('#ffffff', t.band(r, .97, .05))
    t.paint('#0a0e14', t.soft(core - r, .01)); t.paint(ICE, t.band(r, core * .74, .035))


def light_edge(t, V, line, w=.022, inn=.035):
    """A thin line of light just behind a leading edge."""
    d = _away(V.u, V.v, [line])
    t.paint('#02050a', t.soft(inn + w * 1.4 - d)); t.paint(ICE, t.band(d, inn, w)); t.paint(ICE1, t.band(d, inn, w * .35))
    return d


class Flyer(Car):
    """A flying racer. rings sit on the hubs FL FR (yf, track[0], info_h[0]) and RL RR (yr, track[1], info_h[1]); lean: how a pair is turned (left side)."""

    def __init__(s, slug, name, lean=((30, 20, 0), (30, 20, 0)), **k):
        k.setdefault('pitch', 5); k.setdefault('rise', .42); k.setdefault('wide', (.1, .1)); k.setdefault('knee', (.05, .05)); k.setdefault('accent', ICE)
        super().__init__(slug, name, fly=True, **k)
        s.tilt = [tuple(q) for q in lean]
        s.high = k.get('info_h') or s.R
        s.cloud, s.cardfx, s.tint = ('#8d939c', '#eef1f4'), True, True
        s.jets = []

    def fuselage(s, w, top, bot, chine, y0, y1, seams=(), steel=None, line=None, num=None, team=None, marks=(), nose=None, tail=(.05, 4., .86), ny=76, bones=('hips', 'chest', 'head'), sec=None, dorsal=0., paint=None, stripe=(0., .055, ())):
        """The hull: crisp sections over the curves w, top, bot, chine of y; a line of light along the chine from line[0] to line[1]; num, team: (y, z, height)."""
        def cut(y):
            a, z, b, m = w(y), top(y), bot(y), chine(y)
            return creased([(0, b), (a * .42, b + (m - b) * .04), (a * .90, m - (m - b) * .28), (a * 1.06, m), (a * .92, m + (z - m) * .16), (a * .56, z - (z - m) * .16), (a * .20, z), (0, z)], .022)
        g = s.shell(sec or cut, y0, y1, ny, nose=nose, tail=tail, res=1, sharp=40)
        line = line or (y0 + .6, y1 - .15)

        def skin(t):
            coat(t, NAVY); y, z, x = t.y, t.z, np.abs(t.x); m = chine(y); side = view(t, 'side'); fl = smoothstep(np.abs(t.n[:, 0]), .1, .3)
            coat(t, GUN, t.soft(m - z, .004)); coat(t, GUN, smoothstep(t.n[:, 2], .15, .4) * t.soft(w(y) * .50 - x) * t.soft(dorsal - y))
            if steel is not None:
                coat(t, IRON, t.soft(steel - y, .004)); t.paint('#dfeaf2', t.soft(y0 + .28 - y, .01))
            for q in seams:
                seam(t, t.band(y, q, .012))
            if marks:
                seam(t, side.ink([list(q) for q in marks], .012))
            dots(t, y, z - (m - .055), .16, .009, smoothstep(np.abs(t.n[:, 0]), .3, .5) * t.soft(y - line[0]), '#9fb4c8')
            q = np.maximum(fl, 0)
            t.paint('#02050a', t.band(z, m + .020, .046) * q * t.soft(y - line[0] + .05)); t.paint(t.ramp((y - line[0]) / (line[1] - line[0]), [(0, ICE1), (.5, ICE), (1, lit('#38a8e0'))]), t.band(z, m + .020, .022) * q * t.soft(y - line[0]) * t.soft(line[1] - y))
            if num:
                t.paint(ICE1, side.text(s.number, num[:2], num[2], num[2] * .62, .17))
            if team:
                t.paint('#8aa0b8', side.text(TEAM, team[:2], team[2], team[2] * .76, .17))
            pinstripe(t, *stripe)
            if paint:
                paint(t)
        s.put(g, bones=list(bones), paint=skin)
        s.top = top
        return g

    def canopy(s, w, z, y0, y1, bows=(), bones=('hips', 'chest'), base=None):
        """The core of light: a glazed drop on the back of the hull."""
        b_ = base or s.top
        g = s.shell(lambda y: [(w(y) * 1.05, b_(y) - .10), (w(y), b_(y) + (z(y) - b_(y)) * .30), (w(y) * .66, b_(y) + (z(y) - b_(y)) * .80), (0, z(y))], y0, y1, 30, nose=(.05, 2., b_(y0)), tail=(.05, 2., b_(y1)), res=4, sharp=180)

        def fn(t):
            k = (t.z - b_(t.y)) / np.maximum(z(t.y) - b_(t.y), .02); u = t.y - y0
            t.paint(t.ramp(k, [(-.1, '#ffffff'), (.04, ICE1), (.22, ICE), (.55, lit('#1c86c4')), (1, lit('#08223e'))]))
            t.light(.5, t.band(u + t.z * .8, .9 * (y1 - y0) * .55 + .95, .07) + t.band(u + t.z * .8, .9 * (y1 - y0) * .55 + 1.09, .025), '#ffffff')
            for q in bows:
                t.paint('#04070c', t.band(t.y, q, .030))
        s.put(g.use('glow:' + ICE), bones=list(bones), paint=fn)

    def blade(s, le, te, th, bone='hips', plane='top', seams=(), gun=None, num=None, w=.022, inn=.035, n=16, both=True):
        """A wing or fin with a line of light behind its leading edge. Give the left one; both=True makes its mirror image. plane: the sheet it is drawn on (top, side, front)."""
        ax = dict(top=(0, 1), side=(1, 2), front=(0, 2))[plane]

        def fn(t):
            P = (np.abs(t.x) if both else t.x, t.y, t.z); V = View(t, P[ax[0]], P[ax[1]], np.ones(len(t.x)))
            coat(t, NAVY)
            if gun:
                coat(t, GUN, V.poly(gun))
            if seams:
                seam(t, V.ink([list(q) for q in seams], .012))
            if num:
                t.paint(ICE1, view(t, 'side').text(s.number, num[:2], num[2], num[2] * .66, .17))
            q = spline(np.asarray(le, float), 4)
            light_edge(t, V, [(p[ax[0]], p[ax[1]]) for p in q], w, inn)
        for q in ((1, -1) if both else (1,)):
            f = lambda pts: [(p[0] * q, p[1], p[2]) for p in pts]
            b = bone if isinstance(bone, str) else bone[0 if q > 0 else 1]
            s.put(sheet(f(le), f(te), th, n), b, paint=fn)

    def lance(s, pts, r, bone, both=True, lit=(.30, .62), tip=.10, res=6):
        """A long pointed spar: steel at the point, a line of light on its flank."""
        sec = creased([(0, 1), (.8, .25), (1, 0), (.8, -.25), (0, -1), (-.8, -.25), (-1, 0), (-.8, .25), (0, 1)], .1)[1:-1]
        y0, y1 = pts[0][1], pts[-1][1]

        def fn(t):
            k = (t.y - y0) / (y1 - y0)
            coat(t, NAVY); coat(t, GUN, t.soft(k - .50) * t.soft(.74 - k)); [seam(t, t.band(t.y, y0 + (y1 - y0) * x, .012)) for x in (.28, .50, .74)]
            coat(t, IRON, t.soft(.28 - k)); t.paint('#dfeaf2', t.soft(tip - k, .02)); t.paint(ICE, t.band(t.n[:, 2], .0, .30) * t.soft(k - lit[0]) * t.soft(lit[1] - k) * (np.abs(t.n[:, 0]) > .5))
        for q in ((1, -1) if both else (1,)):
            b = bone if isinstance(bone, str) else bone[0 if q > 0 else 1]
            s.put(tube([(p[0] * q, p[1], p[2]) for p in pts], r, section=sec, res=res, up=(0, 0, 1), sharp=40), b, paint=fn, mat='bone')

    def hoop(s, n, H=.30, blades=13, plates=6, core=.27, hubcap=True, inner=.74, whole=False):
        """The ring on hub n: gunmetal with dark plates, a turbine of light inside. whole=True: the ring itself turns too."""
        q, k = SPOTS[n]; R, r0 = s.R[k], s.R[k] * inner
        T = s.tilt[k]; M = euler(T[0], q * T[1], q * T[2]); e = (s.hub[n] - s.piv - A(0, 0, s.rise)) @ s.Rot + s.piv
        prof = [(r0, -H * .40), (R * .84, -H * .56), (R * .97, -H * .30), (R * 1.03, 0), (R * .97, H * .34), (R * .84, H * .56), (r0, H * .40), (r0 * .985, 0)]
        g = ring(0, 1, 48 if R < 1 else 72, section=creased(prof + prof[:1], .02), sharp=40)

        def shell(t):
            r = np.hypot(t.x, t.y); a = np.arctan2(t.y, t.x); u = np.abs(((a / (2 * math.pi) * plates) % 1) - .5)
            coat(t, GUN); coat(t, NAVY, t.soft(u - .16, .004) * t.soft(r - R * .80)); seam(t, t.band(u * r, .16 * r, .012) * t.soft(r - R * .78))
            dots(t, a * R, t.z - H * .22, .14, .009, t.soft(r - R * .9), '#9fb4c8')
            t.paint('#02050a', t.band(t.z, 0, .055) * t.soft(r - R * .9)); t.paint(ICE, t.band(t.z, 0, .024) * t.soft(r - R * .9)); t.paint(ICE, t.soft(r0 * 1.03 - r))
        c_ = r0 * core
        d = lathe([(0, H * .55), (c_ * .6, H * .30), (c_, H * .12), (r0 * 1.01, H * .02), (r0 * 1.01, -H * .02), (c_, -H * .12), (c_ * .6, -H * .30), (0, -H * .55)] if hubcap else [(0, H * .02), (r0 * 1.01, H * .02), (r0 * 1.01, -H * .02), (0, -H * .02)], 30 if R < 1 else 48, 1, 60)
        for part, fn, bn, mt in ((g, shell, f'wheel{n}' if whole else f'hub{n}', 'bone'), (d, lambda t: fan_light(t, r0, blades, core=core), f'wheel{n}', 'glow:' + ICE)):
            part.p0 = part.v.copy(); part.v = s.at(part.v @ M.T + e); part.use(mt)
            if mt == 'bone':
                part.surface('smooth').tile('leather', plain=True)
            s.add(part.brush(fn), bn)
        return e, M

    def gunpipe(s, pts, r, bone='hips', both=True):
        """A dark intake tube with a ring of light at its mouth."""
        y0 = pts[0][1]
        for q in ((1, -1) if both else (1,)):
            s.put(tube([(p[0] * q, p[1], p[2]) for p in pts], r, sides=16, res=5, cap='flat', sharp=60).use('metal'), bone,
                  paint=lambda t: (coat(t, IRON), [seam(t, t.band(t.y, y0 + d, .014)) for d in (.32, .97, 1.62)], t.paint('#020305', t.soft(y0 + .02 - t.y, .006)), t.paint(ICE, t.band(t.y, y0 + .08, .016))))

    def bell(s, tag, at, R, L=.62, bone='hips', flame=1.5, both=False):
        """An engine bell of dark steel, heat colours at its lip, and its flame."""
        f = R / .43; x0, y0, z0 = at
        for q in ((1, -1) if both else (1,)):
            g = lathe([(.30 * f, 0), (.40 * f, L * .08), (.43 * f, L * .35), (.40 * f, L * .74), (.34 * f, L), (.31 * f, L), (.33 * f, L * .65), (.26 * f, L * .20), (0, L * .16)], 32, 2, 50).rot(x=-90).move(x0 * q, y0, z0)

            def fn(t, q=q):
                x, z = t.x - x0 * q, t.z - z0; r, a, k = np.hypot(x, z), np.arctan2(z, x), (t.y - y0) / L
                coat(t, IRON); seam(t, t.stripes(a, 2 * math.pi / 18, .12) * t.soft(k - .36))
                t.paint(t.ramp((k - .40) / .6, [(0, '#2a2f3a'), (.5, '#5a4a68'), (.8, '#7a5a44'), (1, '#b08a64')]), .5 * smoothstep(k, .40, .5)); t.paint(ICE, t.band(k * L, L * .22, .022))
                t.paint(t.ramp(r / (.33 * f), [(0, '#ffffff'), (.6, ICE), (1, DEEP)]), t.soft(.325 * f - r) * t.soft(k - .06))
            s.put(g.use('metal'), bone, paint=fn)
            s.jets.append(s.plasma(tag + ('' if not both else 'LR'[q < 0]), (x0 * q, y0 + L * .87, z0), (0, 1, .02), flame, R * .63, bone=bone))

    def fx_set(s, end, **k):
        k.setdefault('R', .26); k.setdefault('back', 2); k.setdefault('dust', 5); k.setdefault('wall', 6); k.setdefault('arc', 1.7)
        s.effects(end, cols=(lit('#1c86c4'), ICE, ICE1, '#ffffff'), **k)
