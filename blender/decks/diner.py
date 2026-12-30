"""The Kitchen deck, told simply: six parts, and dishes that are nothing but those parts, stacked.
Every part (bread_low, bread_top, meat, cheese, fish, salad, slice_) is built once, by one function, and is the very same object as an ingredient on its own
and as a layer in a dish. Stack puts parts on top of each other, gives each its own bone (and soft edges bones of their own), and moves them with a small
simulation: every layer has weight, rests on the one below, lags behind, gives way and comes back. See kitchen.md."""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kitchen import *
import brush as _B
from forge import _stitch

R = 1.25                                                                          # radius of the bread; everything else is measured by it
circ = lambda n: np.linspace(0, 2 * np.pi, n, endpoint=False)


def keep(g):
    """A part keeps its own coordinates wherever it is put: the same paint in every dish."""
    g.p0 = g.v.copy()
    return g


def turned(prof, seg=96, res=1, wob=.012, seed=1, lump=0.):
    """A round thing shaped by hand, not by a machine: its outline wanders a little."""
    g = lathe(prof, seg, res, 180); q = np.random.RandomState(seed).uniform(0, 6.28, 6); a = np.arctan2(g.v[:, 1], g.v[:, 0])
    k = 1 + wob * (np.sin(2 * a + q[0]) + .7 * np.sin(3 * a + q[1]) + .5 * np.sin(5 * a + q[2]))
    if lump:
        k = k + lump * (np.sin(9 * a + q[3] + g.v[:, 2] * 9) * .6 + np.sin(17 * a + q[4] - g.v[:, 2] * 14) * .5 + np.sin(27 * a + q[5]) * .35)
    g.v[:, :2] *= k[:, None]
    return keep(g)


# ================================================================ paint

def baked(t, v, seed=3):
    """Egg-washed crust: pale gold where it touched its neighbour, deep chestnut on the crown; v runs 0 to 1 from pale to dark."""
    v = v + t.noise(.75, seed, 3) * .13 + t.noise(.16, seed + 5, 2) * .045
    t.paint(t.ramp(v, [(-.05, '#f6d596'), (.12, '#ecb560'), (.34, '#d68c33'), (.62, '#b8641d'), (.9, '#944614'), (1.15, '#793410')]))
    f = t.noise(.055, seed + 3, 3); t.raise_(.0035, f).shade(.10, smoothstep(f, .1, .8), '#6a2c0c').light(.10, smoothstep(-f, .2, .9), '#ffe0a0')      # the fine grain of a baked skin
    p, _ = t.spots(.10, .008, seed + 7, vary=.8, jitter=.95); t.shade(.3, p * smoothstep(t.noise(.5, seed + 8, 1), 0, .5), '#5a240c').raise_(-.004, p)
    t.shade(.5, t.hollow, '#4a1c0a')


def seeds(t, mask):
    """Sesame, thick on the crown and thinning out to the side; every seed a drop with its shadow and a light on its back."""
    for ev, sz, sd, th in ((.205, .047, 3, -.10), (.235, .042, 11, .12)):
        q = np.hypot(t.x, t.y) / R; k = mask * smoothstep(1.02 - q + t.noise(.45, sd, 1) * .16 - th * .3, .10, .26)
        c = np.floor(np.stack([t.x + sd * .03, t.y], 1) / ev).astype(np.int32); best = np.full(len(t.x), 9., np.float32); tone = np.zeros(len(t.x), np.float32); side = np.zeros(len(t.x), np.float32)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                i, j = c[:, 0] + a, c[:, 1] + b; h = [_B._hash(i, j, i * 0, sd + e) for e in range(5)]
                dx, dy = t.x + sd * .03 - (i + .5 + (h[0] - .5) * .7) * ev, t.y - (j + .5 + (h[1] - .5) * .7) * ev; w = h[2] * 6.283
                x, y = dx * np.cos(w) + dy * np.sin(w), -dx * np.sin(w) + dy * np.cos(w); d = np.hypot(x / (.56 + .26 * np.clip(-y / sz, -1, 1)), y) / (.85 + .3 * h[4]) + (h[3] < .22) * 9
                n = d < best; best, tone, side = np.where(n, d, best), np.where(n, h[2], tone), np.where(n, x / sz, side)
        m = t.soft(sz - best, .003) * k; dome = np.clip(1 - (best / sz) ** 2, 0, 1) ** .5
        t.shade(.6, t.soft(sz * 1.45 - best, .014) * k * (1 - m), '#4a1c0a'); t.paint(t.ramp(tone, [(0, '#f3d9a0'), (.6, '#fbeac2'), (1, '#e9c27c')]), m).shade(.25, m * smoothstep(dome, .6, .1), '#a8682c').light(.5, m * smoothstep(dome, .6, .95) * smoothstep(side, .3, -.4), '#ffffff').raise_(.017, m * dome)


def toasted_face(t, mask, seed=5):
    """The cut face: open crumb, buttered and toasted, browner in rings where it lay on the iron."""
    q = np.hypot(t.x, t.y) / R; crumb(t, mask, seed, .72, '#f7e0b2')
    b = smoothstep(t.noise(.42, seed + 2, 3) + .55 * smoothstep(q, .35, .92), .12, .85); t.paint('#dba258', b * .75 * mask).paint('#b3702c', smoothstep(t.noise(.30, seed + 4, 3) + .8 * smoothstep(q, .55, .96), .55, 1.15) * .75 * mask)


def bread_low():
    prof = [(0, .40), (.5, .40), (.95, .40), (1.18, .395), (1.225, .375), (1.262, .32), (1.275, .24), (1.255, .14), (1.19, .055), (1.08, .012), (.9, 0), (.45, 0), (0, 0)]
    g = turned(prof, 96, 2, .010, 2)

    def fn(t):
        q = np.hypot(t.x, t.y) / R; top = smoothstep(t.n[:, 2], .55, .85) * t.soft(t.z - .30, .02); v = np.clip(1.05 - t.z / .40, 0, 1) * .75
        baked(t, v, 4); c, h = t.col.copy(), t.h.copy(); toasted_face(t, top, 5); t.paint('#f7dfae', t.band(t.z, .372, .034, .012) * (1 - top) * .85)
    return dict(name='low', h=.37, soft=.25, geo=[(wet(g, fn), None)])


def bread_top():
    prof = [(0, .98), (.22, .972), (.45, .935), (.70, .855), (.92, .735), (1.10, .58), (1.22, .405), (1.275, .245), (1.27, .12), (1.225, .040), (1.14, .006), (.95, 0), (.5, 0), (0, 0)]
    g = turned(prof, 104, 2, .011, 7)

    def fn(t):
        under = smoothstep(-t.n[:, 2], .6, .88) * t.soft(.09 - t.z, .02); v = smoothstep(t.z, .02, .80) * .95
        baked(t, v, 7); seeds(t, 1 - under); toasted_face(t, under, 9); t.paint('#f8e2b4', t.band(t.z, .030, .050, .016) * (1 - under) * .8)
    return dict(name='top', h=.98, soft=.30, geo=[(wet(g, fn), None)])


def meat_():
    """A patty shaped by hand: a coarse, broken rim, the dark bars of the grill, fat shining in the cracks."""
    prof = [(0, .40), (.40, .405), (.80, .40), (1.05, .385), (1.19, .335), (1.262, .255), (1.27, .165), (1.215, .075), (1.10, .018), (.8, 0), (.4, 0), (0, 0)]
    g = turned(prof, 120, 2, .012, 5, .011); a = np.arctan2(g.v[:, 1], g.v[:, 0]); r = np.hypot(g.v[:, 0], g.v[:, 1]); g.v[:, 2] += (.014 * np.sin(g.v[:, 0] * 9 + 1) * np.sin(g.v[:, 1] * 8) + .010 * np.sin(g.v[:, 0] * 19) * np.sin(g.v[:, 1] * 17 + 2)) * (g.v[:, 2] > .2); keep(g)

    def fn(t):
        up = smoothstep(np.abs(t.n[:, 2]), .45, .85); d, rim, k = t.cells(.17, 6, jitter=.95); d2, r2, k2 = t.cells(.068, 9, jitter=.95)
        t.paint(t.pick(k, ['#74381e', '#83432a', '#693019', '#8d4c2c'])); t.paint(t.pick(k2, ['#8a4a2c', '#5e2a16', '#9a5836', '#74381e']), .45); t.shade(.22, up, '#3a140a')
        t.shade(.62, smoothstep(rim, .24, 0), '#240a06').raise_(.030, smoothstep(d, .85, .2)); t.shade(.42, smoothstep(r2, .28, 0), '#2a0c08').raise_(.010, smoothstep(d2, .75, .2))
        t.light(.32, smoothstep(d2, .34, .08) * smoothstep(t.noise(.35, 12, 2), -.2, .5), '#e8a070')                     # fat and juice on the crumbs of the meat
        j = smoothstep(t.noise(.5, 21, 2), .25, .7) * smoothstep(rim, .30, .05) * (1 - up); t.paint('#b8452a', j * .55)       # still juicy at the side
        for q, w in ((t.x * .94 + t.y * .34, .30),):
            e = np.abs((q / w) % 1 - .5) * w; b = t.soft(.056 - e + t.noise(.13, 15, 2) * .018, .016) * up * t.soft(1.17 - np.hypot(t.x, t.y), .05); t.paint('#1c0a07', b * .86).raise_(-.020, b); t.light(.18, t.soft(.080 - e, .012) * (1 - b) * up, '#d98a54')
        t.shade(.45, t.hollow, '#1c0806')
    return dict(name='meat', h=.385, soft=.10, geo=[(wet(g, fn), None)])


def share(v, n, turn, r0, r1):
    """How much each of n soft edges carries: nothing inside r0, all beyond r1, shared between the two nearest."""
    a, r = np.arctan2(v[:, 1], v[:, 0]) - turn, np.hypot(v[:, 0], v[:, 1]); k = smoothstep(r, r0, r1); q = (a / (2 * np.pi) * n) % n; out = []
    for i in range(n):
        d = np.abs((q - i + n / 2) % n - n / 2); out.append(k * np.clip(1 - d, 0, 1) ** 1.0)
    return out


def toasted_cheddar(t):
    """Two short contacts with the hot iron and the bubbles that broke beside them."""
    top = smoothstep(t.n[:, 2], .32, .80)
    rough = t.noise(.14, 27, 2)
    t.shade(.63, smoothstep(t.z + rough * .024, .74, .92), '#8d3707')
    t.light(.44, t.band(t.z + rough * .014, .912, .046, .018) * top, '#ffe68a')

    # The slice has its own turn on the block. The marks follow it as it lifts.
    u, v = .96 * t.x + .28 * t.y, .96 * t.y - .28 * t.x
    for x, y, span, width in ((-.37, -.16, .82, .115), (.28, .18, .66, .094)):
        edge = np.hypot((u - x) / width, (v - y) / span) + .19 * rough
        heat = top * smoothstep(edge, 1.76, .46)
        char = top * smoothstep(edge, 1.12, .53)
        t.paint('#d4680d', .76 * heat).paint('#86340a', .88 * char).raise_(-.011, char)

    for x, y, radius in ((-.82, .31, .155), (-.69, .56, .078), (.72, -.49, .185), (.46, -.72, .084), (.06, .89, .107)):
        d = np.hypot(t.x - x, (t.y - y) * 1.12) / radius + .14 * rough
        crust = top * smoothstep(d, 1.13, .62)
        lip = top * t.band(d, 1.08, .42, .15)
        t.paint('#aa4b09', .87 * crust).light(.62, lip, '#fff2a0')
        t.raise_(.012, lip).raise_(-.016, crust)


def cheese_(turn=45, *, aged=False):
    """One thick slice of cheddar, square, so hot that its corners run down over what lies below."""
    n, tn = 128, math.radians(turn); a = circ(n); e = 1.30 / np.maximum(np.abs(np.cos(a - tn + math.pi / 4)), np.abs(np.sin(a - tn + math.pi / 4))); e = np.minimum(e, 1.66) ; e = (np.roll(e, 1) + np.roll(e, -1) + 2 * e) / 4
    q = np.random.RandomState(3).uniform(0, 6.28, 4); e = e + .022 * np.sin(a * 7 + q[0]) + .016 * np.sin(a * 11 + q[1]); run = .075 * np.maximum(0, np.sin(a * 6 + q[2])) ** 3 + .06 * np.maximum(0, np.sin(a * 9 + q[3])) ** 4; e = e + run
    U = [0, .22, .42, .58, .70, .79, .86, .92, .96, .985, 1.0]; rings, th = [], .105
    def at(u, side):
        s = e * u; over = np.maximum(s - 1.17, 0); r = np.where(s > 1.17, 1.17 + .20 * (1 - np.exp(-over / .16)), s); z = -np.maximum(0, over - .075 * (1 - np.exp(-over / .09)))
        bead = 1 + .55 * math.exp(-((u - .955) / .035) ** 2); w = th * bead * (math.sqrt(max(0, 1 - max(0, (u - .95) / .05) ** 2)) if u > .95 else 1); lean = np.clip(over / .22, 0, 1)
        rr = r + side * w * .5 * lean; zz = z + side * w * .5 * (1 - lean * .85) + th * .5; return np.stack([rr * np.cos(a), rr * np.sin(a), zz], 1)
    for u in U:
        rings.append(np.array([[0, 0, th]]) if u == 0 else at(u, 1))
    for u in U[::-1][1:]:
        rings.append(np.array([[0, 0, 0.]]) if u == 0 else at(u, -1))
    g = keep(_stitch(rings, False, 180)); run_ = np.concatenate([np.full(1, 0.) if u == 0 else np.full(n, u) for u in U] + [np.full(1, 0.) if u == 0 else np.full(n, u) for u in U[::-1][1:]])
    g.p0[:, 2] = run_                                                             # own z: 0 in the middle, 1 at the running edge

    def fn(t):
        t.paint(t.ramp(t.n[:, 2] * .8 + t.noise(.6, 3, 2) * .12, [(-1, '#cf6f08'), (-.2, '#e88a0c'), (.4, '#f49d14'), (1, '#fbb026')])); t.light(.45, smoothstep(t.z, .90, .985), '#ffdf7a').shade(.22, smoothstep(t.z, .80, .92) * smoothstep(t.z, .985, .93), '#c8640a')
        t.light(.16, smoothstep(t.noise(.28, 8, 2, stretch=(1, 1, 3)), .2, .8), '#ffe9a0'); p, _ = t.spots(.33, .020, 6, vary=.9, jitter=.95); t.shade(.35, p * (t.n[:, 2] > .5), '#c8640a').raise_(-.008, p); t.raise_(.010, t.noise(.5, 14, 2)); t.shade(.5, t.hollow, '#8a3a08')
        if aged:
            toasted_cheddar(t)
    A = [tn + i * math.pi / 2 for i in range(4)]
    return dict(name='cheese', h=.10, soft=.0, geo=[(wet(g, fn), ('edge', 4, tn, .95, 1.36))], flaps=[(x, 1.08, .06) for x in A], limp=1.5)


def fish_():
    """A whole fillet, breaded and fried crisp; at the thick end it is broken open, and the white flakes show."""
    n, m_ = 112, 9; a = circ(n); c, s = np.cos(a), np.sin(a); L, B = 1.46, .98; p = 2.5; x = L * np.sign(c) * np.abs(c) ** (2 / p); wide = B * (1 - .30 * (x / L) - .24 * np.clip(x / L, 0, 1) ** 2); y = wide * np.sign(s) * np.abs(s) ** (2 / p) + .07 * np.sin(x * 1.6)
    rings = []; prof = [(0, .56), (.45, .56), (.72, .53), (.88, .465), (.965, .375), (1.0, .27), (.985, .155), (.92, .06), (.78, .012), (.45, 0), (0, 0)]; H = 1 - .22 * np.clip((x / L + .1), 0, 1) ** 2
    cut = -1.18
    for k, z in prof:
        X, Y = x * k, y * k; X = np.maximum(X, cut + .06 * np.sin(Y * 7) + .16 * (z - .28) + .03 * np.sin(z * 22)); rings.append(np.array([[0, 0, z]]) if k == 0 else np.stack([X, Y, z * (1 - .22 * np.clip(X / L + .1, 0, 1) ** 2)], 1))
    g = _stitch(rings, False, 180).subdivide(1) if hasattr(Geo, 'subdivide') else _stitch(rings, False, 180); keep(g)
    broken = lambda v: smoothstep(-v[:, 0], 1.02, 1.10)
    nrm = g.normals(); v = g.v; f = (np.sin(v[:, 0] * 23 + 2 * np.sin(v[:, 1] * 9)) * np.sin(v[:, 1] * 21 + 1.5 * np.sin(v[:, 0] * 11)) + .7 * np.sin(v[:, 0] * 37 + 1) * np.sin(v[:, 1] * 33 + v[:, 2] * 25)) * .017 * smoothstep(np.hypot(v[:, 0] / L, v[:, 1] / B), .18, .70); g.v = v + nrm * (f * (1 - broken(v)))[:, None]

    def fn(t):
        d, rim, k = t.cells(.078, 4, jitter=1.); d2, r2, k2 = t.cells(.034, 8, jitter=1.); b = t.noise(.45, 3, 3)
        t.paint(t.pick(k, ['#d9912f', '#e6a746', '#cc7f24', '#eeb95c', '#d98a28'])); t.paint(t.pick(k2, ['#f3c874', '#c87820', '#e2a03c', '#b8641a']), .45); t.paint('#a85416', smoothstep(b, .15, .8) * .45)
        t.shade(.34, smoothstep(rim, .20, 0), '#8a3c0e').raise_(.024, smoothstep(d, .85, .1) * (.25 + k * 1.1)); t.shade(.3, smoothstep(r2, .28, 0), '#8a4010').raise_(.012, smoothstep(d2, .75, .15)); t.light(.4, smoothstep(d, .30, .05) * smoothstep(k, .4, .8), '#fff0bc')
        o = smoothstep(np.hypot(t.n[:, 0], t.n[:, 1]), .5, .75) * t.soft(-1.00 - t.x + t.noise(.16, 31, 3) * .09, .02)                                                   # the broken end
        w = np.minimum(t.z - .02, .52 - t.z); inn = o * t.soft(w - .035 + .012 * np.sin(t.y * 19), .010); h0 = t.h.copy(); t.paint('#fbf4e8', inn); u = t.y * 1.0 + .20 * np.sin(t.z * 7) + t.noise(.2, 5, 2) * .03; e = np.abs((u / .15) % 1 - .5) * .15
        t.h = t.h * (1 - inn); t.shade(.38, t.soft(.016 - e, .010) * inn, '#c89a86').raise_(.016, inn * smoothstep(e, 0, .06)); t.light(.3, inn * smoothstep(e, .04, .07), '#ffffff'); t.shade(.4, t.hollow, '#6a2c0c')
    # the tail: it says from any side what this is
    V, O, F = [], [], []; nx, ny = 15, 21
    for side in (1, -1):
        for i in range(nx):
            u = i / (nx - 1)
            for j in range(ny):
                w = j / (ny - 1) * 2 - 1; half = float(np.interp(u, [0, .22, .5, .8, 1], [.36, .33, .46, .66, .74])); X = 1.12 + 1.02 * u * (1 - .30 * (1 - abs(w)) ** 1.3 * u) + .03 * math.sin(w * 13) * u; th = float(np.interp(u, [0, .25, .7, 1], [.21, .16, .095, .045])) * (1 - abs(w) ** 4 * .75) * (1 + .16 * math.cos(w * 20) * u)
                V.append((X - .16 * u ** 2, half * w * 1.12 + .07 * math.sin(X * 1.6), .235 + .42 * u ** 1.5 + .62 * u * half * w + side * th + .04 * u * math.sin(w * 4)))      # fried crisp, it has curled up; O.append((X, half * w, .3))
    N = nx * ny; q_ = lambda s_, i, j: (0 if s_ > 0 else N) + i * ny + j
    for i in range(nx - 1):
        for j in range(ny - 1):
            F += [(q_(1, i, j), q_(1, i + 1, j), q_(1, i + 1, j + 1), q_(1, i, j + 1)), (q_(-1, i, j), q_(-1, i, j + 1), q_(-1, i + 1, j + 1), q_(-1, i + 1, j))]
        F += [(q_(1, i, 0), q_(-1, i, 0), q_(-1, i + 1, 0), q_(1, i + 1, 0)), (q_(1, i, ny - 1), q_(1, i + 1, ny - 1), q_(-1, i + 1, ny - 1), q_(-1, i, ny - 1))]
    F += [(q_(1, nx - 1, j), q_(-1, nx - 1, j), q_(-1, nx - 1, j + 1), q_(1, nx - 1, j + 1)) for j in range(ny - 1)]; tl = Geo(np.array(V), F, sharp=180)
    if tl.normals()[q_(1, 6, 10)][2] < 0:
        tl.f = [f_[::-1] for f_ in tl.f]
    keep(tl)

    def fin(t):
        fn(t); u = np.clip((t.x - 1.25) / .85, 0, 1); a = t.y / (.36 + .40 * u); e = np.abs((a * 3.2 + 10) % 1 - .5) * 2; t.shade(.38, smoothstep(e, .30, .0) * smoothstep(u, .1, .4), '#7a340c').raise_(-.020, smoothstep(e, .35, .0) * smoothstep(u, .1, .4)); t.paint('#9a4e16', smoothstep(u, .78, 1.) * .55)
    ends = lambda v: [smoothstep(v[:, 0], .35, 1.5), smoothstep(-v[:, 0], .35, 1.4)]
    return dict(name='fish', h=.50, soft=.08, geo=[(matt(g, fn), ends), (matt(tl, fin), ends)], flaps=[(0., .5, .2), (math.pi, .5, .2)], limp=.35)


def lemon_(R_=.56):
    """A slice of lemon."""
    g = turned([(0, .11), (R_ * .5, .11), (R_ * .93, .11), (R_ * .99, .085), (R_, .055), (R_ * .99, .025), (R_ * .93, 0), (R_ * .5, 0), (0, 0)], 56, 1, .008, 3)

    def fn(t):
        q, a = np.hypot(t.x, t.y) / R_, np.arctan2(t.y, t.x); f = smoothstep(np.abs(t.n[:, 2]), .55, .85); t.paint('#f2c21a'); p, _ = t.spots(.05, .006, 3, vary=.6, jitter=.9); t.shade(.25, p * (1 - f), '#b07a08'); t.paint(t.ramp(q, [(0, '#fdf6d8'), (.86, '#fbf3cc'), (.95, '#f4cf3a'), (1, '#edb914')]), f)
        e = np.abs((a / 6.2832 * 9) % 1 - .5) * 2; s_ = t.soft((1 - e) * q * R_ * math.pi / 9 - .016, .008) * t.soft(.84 - q, .012) * t.soft(q - .07, .02) * f; t.paint(t.ramp(q, [(0, '#f8dc58'), (.8, '#f3c93a')]), s_).raise_(-.010, s_); h = np.abs(t.noise(.07, 6, 2, on=(a * 1.3, q * .12, q * 0))); t.light(.45, t.soft(.05 - h, .04) * s_, '#fff6c0'); t.shade(.4, t.hollow, '#8a5a08')
    return dict(name='lemon', h=.10, soft=.1, geo=[(wet(g, fn), None)])


def salad_(leaves=5, seed=4):
    """Crisp leaves: a white rib, veins that fork, a rim in tight waves. Every leaf springs on its own."""
    geo, fl = [], []; rs = np.random.RandomState(seed)
    for i in range(leaves):
        th = 2 * math.pi * i / leaves + .3; L = 1.56 + rs.uniform(-.07, .07); nu, nv = 13, 41; q = rs.uniform(0, 6.28, 5); u = np.linspace(0, 1, nu)[:, None]; w = np.linspace(-1, 1, nv)[None, :]
        r = L * (.04 + .96 * u) * (1 - .10 * w ** 2 * u); ang = w * (.86 - .10 * u) * (1 + .04 * np.sin(u * 5 + q[0])); s = ang * r
        amp = smoothstep(u, .45, 1.) * (.45 + .55 * smoothstep(np.abs(w), .0, .6)); z = amp * (.150 * np.sin(w * 11 + q[1] + 1.2 * np.sin(w * 4 + q[2])) + .060 * np.sin(w * 23 + q[3])) + .035 * i - .13 * smoothstep(u, .74, 1.) - .05 * u * np.exp(-(w / .10) ** 2) + .09
        r = r * (1 + .035 * amp * np.sin(w * 17 + q[4])); P = np.stack([r * np.cos(ang), r * np.sin(ang), np.broadcast_to(z, r.shape)], -1); up = P + (0, 0, .013); dn = P - (0, 0, .013); V = np.vstack([up.reshape(-1, 3), dn.reshape(-1, 3)]); N = nu * nv; F = []
        for a in range(nu - 1):
            for b in range(nv - 1):
                k = a * nv + b; F += [(k, k + nv, k + nv + 1, k + 1), (N + k, N + k + 1, N + k + nv + 1, N + k + nv)]
        edge = [b for b in range(nv)] + [a * nv + nv - 1 for a in range(1, nu)] + [(nu - 1) * nv + b for b in range(nv - 2, -1, -1)] + [a * nv for a in range(nu - 2, 0, -1)]
        F += [(edge[k], edge[(k + 1) % len(edge)], N + edge[(k + 1) % len(edge)], N + edge[k])[::-1] for k in range(len(edge))]; g = Geo(V, F, sharp=180)
        if g.normals()[nv * 5 + 20][2] < 0:
            g.f = [f[::-1] for f in g.f]
        g.p0 = np.concatenate([np.stack([np.broadcast_to(u, r.shape), np.broadcast_to(w, r.shape), s], -1).reshape(-1, 3)] * 2)

        def fn(t, i=i):
            k, w_, s_ = t.x, t.y, t.z; t.paint(t.ramp(k + t.noise(.25, 3 + i, 2) * .05, [(.0, '#eef0c0'), (.30, '#cfe08a'), (.58, '#94c447'), (.82, '#5fa32e'), (1., '#3c8426')]))
            v = np.zeros(len(k), np.float32); rib = t.soft(.055 * (1.12 - k) - np.abs(s_), .012); v = np.maximum(v, rib)
            for off, wd in ((.17, .020), (.085, .010)):                                # side veins run out at a slant and fork
                g_ = (k * 1.55 - np.abs(s_) * .85); g_ = g_ + t.noise(.30, 21 + i, 2) * .05; no = np.floor(g_ / off).astype(np.int32); st = _B._hash(no, no * 0 + (s_ > 0), no * 0 + i, 5); e = np.abs((g_ / off) % 1 - .5) * off; v = np.maximum(v, t.soft(wd * (1.25 - k) * (.6 + .6 * st) - e, .008) * smoothstep(np.abs(s_), .02, .08) * smoothstep(1.02 - k, .0, .35) * ((.45 + .4 * st) if wd > .015 else .30 * (st > .45)))
            t.paint('#dcecA0'.lower(), v * .62).raise_(.014, v); c_, rm, _ = t.cells(.15, 9 + i, on=(k * 1.5, s_, s_ * 0), jitter=.9); t.raise_(.020, smoothstep(c_, .8, .1) * (1 - rib) * smoothstep(k, .2, .5)).shade(.20, smoothstep(rm, .22, 0) * smoothstep(k, .3, .6) * (1 - v), '#1f5a1a')
            t.light(.40, smoothstep(np.maximum(k, np.abs(w_) * smoothstep(k, .3, .6)), .955, 1.), '#dff08c'); t.shade(.35, smoothstep(-t.n[:, 2], .1, .7), '#2a6a24'); t.shade(.5, t.hollow, '#123c14')
        wt = lambda v_, L=L: smoothstep(np.hypot(v_[:, 0], v_[:, 1]), .35, 1.35); w0 = wt(g.v); g.rot(0, 0, math.degrees(th)); geo.append((matt(g, fn), ('one', i, w0))); fl.append((th, .55, .08 + .035 * i))
    return dict(name='salad', h=.24, soft=.55, geo=geo, flaps=fl, limp=1.0)


def flesh(t, r=1.14, seed=1, mask=1.):
    """The cut face of a ripe tomato: wet walls, chambers of clear jelly full of seeds."""
    x, y = t.x, t.y; q, a = np.hypot(x, y), np.arctan2(y, x); k = q / r; t.paint(t.ramp(k + t.noise(.2, 5, 2) * .03, [(0, '#f28a66'), (.18, '#ee6a4a'), (.5, '#e2402a'), (.84, '#d92f1e'), (.94, '#ea5a40'), (1, '#b81410')]), mask)
    n = 6; s = np.abs((a / 6.2832 * n + .10 * np.sin(k * 5 + seed) + .05 * np.sin(a * 2 + seed)) % 1 - .5) * 2; ch = t.soft((1 - s) * q * np.pi / n - r * (.055 + .02 * np.sin(a * 3 + seed)), .014) * t.soft(r * (.80 + .03 * np.sin(a * 5 + seed)) - q, .016) * t.soft(q - r * .27, .016) * mask
    t.paint(t.ramp(k, [(.25, '#e8602c'), (.5, '#d63c1c'), (.8, '#b81e12')]), ch).raise_(-.022, ch); c, _, h = t.cells(r * .125, seed + 2, jitter=.75, on=(x, y, x * 0)); d = c * r * .125; sd = t.soft(r * .030 - d, .006) * ch * (h > .18); t.light(.30, t.soft(r * .046 - d, .012) * ch * (h > .18), '#f09a50').paint('#f3d592', sd).raise_(.020, sd * np.clip(1 - (d / (r * .03)) ** 2, 0, 1) ** .5)
    f_ = np.abs(t.noise(.10, 12, 2, on=(a * 1.6, q * .25, q * 0))); t.light(.22, t.soft(.05 - f_, .04) * (1 - ch) * mask * smoothstep(k, .25, .4), '#ffb090')


def slice_(z0=0., name='tomato', seed=1):
    """A slice as thick as a finger, cut out of the ripe tomato."""
    prof = [(0, .23), (.4, .232), (.8, .23), (1.10, .226), (1.155, .205), (1.180, .16), (1.186, .11), (1.176, .06), (1.150, .020), (1.10, .004), (.8, 0), (.4, 0), (0, 0)]
    g = turned(prof, 96, 1, .014, 9)

    def fn(t):
        f = smoothstep(np.abs(t.n[:, 2]), .6, .85); t.paint(t.ramp(t.n[:, 2], [(-1, '#9c0e0c'), (0, '#c91a12'), (1, '#dc2c1c')])); t.light(.25, t.band(t.z, .15, .05, .03), '#ff9478'); flesh(t, 1.16, seed, f); t.shade(.45, t.hollow, '#5a0608')
    return dict(name=name, h=.215, soft=.18, geo=[(wet(g, fn), None)])


def cap_(top=True):
    """What is left of the tomato above and below its slices: one end with the green star, one without."""
    H = .62; prof = [(0, 0), (.4, 0), (.8, 0), (1.12, .003), (1.165, .03), (1.185, .10), (1.165, .24), (1.08, .385), (.92, .505), (.68, .585), (.40, .615), (.20, .600 if top else .62), (.09, .560 if top else .62), (0, .545 if top else .62)]
    g = turned(prof, 96, 2, .014, 9); a = np.arctan2(g.v[:, 1], g.v[:, 0]); r = np.hypot(g.v[:, 0], g.v[:, 1]); g.v[:, 2] -= .030 * np.cos(a * 5) * smoothstep(g.v[:, 2], .25, .6) * smoothstep(r, .08, .5); keep(g)

    def fn(t):
        f = smoothstep(-t.n[:, 2], .6, .85) * t.soft(.05 - t.z, .02); a = np.arctan2(t.y, t.x); r_ = np.hypot(t.x, t.y); t.paint(t.ramp(t.z / H + t.noise(.6, 3, 2) * .10, [(0, '#cf1f14'), (.5, '#d9281a'), (1, '#c21a10')])); m_, _ = t.spots(.085, .006, 5, vary=.7, jitter=.95); t.light(.30, m_ * (1 - f), '#ffb070'); t.shade(.18, smoothstep(t.noise(.5, 9, 3), .1, .8), '#7a0a08').light(.16, smoothstep(np.cos(a * 5), .2, .9) * smoothstep(t.z, .3, .6), '#ff8a50')
        if top:
            t.paint('#d98a3a', smoothstep(r_, .42, .10) * .45 * (1 - f)); s_ = np.abs(t.noise(.10, 7, 2, on=(a * 1.5, r_ * .3, r_ * 0))); t.light(.18, t.soft(.04 - s_, .03) * smoothstep(r_, .8, .3), '#f6c070')
        flesh(t, 1.16, 1, f); t.shade(.4, t.hollow, '#5a0608')
    geo = [(wet(g, fn), None)]
    if top:
        ls = []
        for i in range(5):
            b = 2 * math.pi * i / 5 + .2; L = .74 + .10 * math.sin(i * 2.3); d, e = np.array((math.cos(b), math.sin(b), 0)), np.array((-math.sin(b), math.cos(b), 0)); z = lambda r_: float(np.interp(r_, [0, .2, .4, .68, .8, .95], [.56, .60, .625, .60, .575, .54])); V, O, F = [], [], []; nn = 9
            for k in range(nn):
                x = k / (nn - 1); r_ = .03 + L * x; w = .185 * (1 - x) ** .8 * (.55 + 1.2 * min(x * 3, 1) * .6) + .004; lift = .030 + .10 * x ** 3; c_ = d * r_ + e * .07 * math.sin(x * 3 + i)
                for sx, h in ((-1, .0), (0, .030), (1, .0), (0, -.012)):
                    V.append(c_ + e * w * sx + (0, 0, z(r_) + lift + h)); O.append((x, sx, h))
            F = [(k * 4 + j, (k + 1) * 4 + j, (k + 1) * 4 + (j + 1) % 4, k * 4 + (j + 1) % 4) for k in range(nn - 1) for j in range(4)]; l_ = Geo(np.array(V), F, sharp=180); l_.p0 = np.array(O)
            if l_.normals()[4 * 3 + 1][2] < 0:
                l_.f = [f[::-1] for f in l_.f]
            ls.append(l_)
        st = tube([(0, 0, .52), (.01, 0, .72), (.07, .03, .92)], [.075, .055, .070], 10, 4, sharp=180); st.p0 = st.v * (0, 0, 0) + (0.2, 0, 0); ls.append(st)
        geo.append((satin(join(ls), lambda t: (t.paint(t.ramp(t.x, [(0, '#6f9a34'), (.5, '#4c8428'), (1, '#2f661e')])), t.light(.35, t.soft(.10 - np.abs(t.y), .05), '#bcd676'), t.shade(.5, t.hollow, '#123c14'))), None))
    return dict(name='crown' if top else 'foot', h=H, soft=.22, geo=geo, flip=not top)


def block_(*, aged=False):
    """The piece of cheddar the slice was cut from: pale, dense, a little crumbly at its edges."""
    W, H = 1.00, .82; n = 100; a = circ(n); p = 7.; c, s = np.cos(a), np.sin(a); o = np.stack([W * np.sign(c) * np.abs(c) ** (2 / p), W * .98 * np.sign(s) * np.abs(s) ** (2 / p)], 1); rings = []
    for k, z in ((0, 0), (.5, 0), (.94, 0), (.985, .02), (1, .07), (1.0, .22), (.995, .40), (1.0, .58), (.99, .72), (.965, .79), (.91, H), (.5, H), (0, H)):
        rings.append(np.array([[0, 0, z]]) if k == 0 else np.column_stack([o * k, np.full(n, z)]))
    g = keep(_stitch(rings, False, 180)); v = g.v; g.v[:, :2] *= (1 + .012 * np.sin(v[:, 2:3] * 13 + v[:, :1] * 3) + .008 * np.sin(v[:, 2:3] * 29 + v[:, 1:2] * 5)); keep(g)

    def fn(t):
        t.paint(t.ramp(t.z / H + t.noise(.5, 3, 3) * .25, [(-.1, '#dd8d22'), (.5, '#f0ab38'), (1.1, '#f6bd52')])); 
        f = t.noise(.06, 9, 3); t.raise_(.006, f).light(.14, smoothstep(f, .1, .8), '#ffe2a0')
        h, q = t.spots(.47, .105, 14, vary=.75, jitter=.8); h = h * (np.abs(t.n[:, 2]) < .5); t.shade(.66, h, '#9a4c08').shade(.35, h * smoothstep(t.noise(.2, 3, 1) + (t.z % .47) * 1.2, .2, .7), '#5a2404').raise_(-.05, h); t.shade(.5, t.hollow, '#8a3a08')
        if aged:
            side = smoothstep(np.abs(t.n[:, 2]), .86, .32)
            rind = side * smoothstep(t.z + .025 * f, .47, .67)
            t.paint('#943b09', .79 * rind).light(.33, side * t.band(t.z + .018 * f, .47, .065, .019), '#ffe29a')
    return dict(name='block', h=H - .015, soft=.06, geo=[(matt(g, fn), None)])


# ================================================================ the stack

def curve_(*rows):
    """(frame, value) -> a smooth curve that never swings past its points."""
    F, V = np.array([r[0] for r in rows], float), np.array([r[1] for r in rows], float); h = np.diff(F); s = np.diff(V, axis=0) / h.reshape((-1,) + (1,) * (V.ndim - 1)); D = np.zeros_like(V)
    if len(F) > 2:
        a, b = s[:-1], s[1:]; D[1:-1] = np.where(a * b > 0, 2 * a * b / np.where(np.abs(a + b) < 1e-9, 1, a + b), 0)

    def at(f):
        f = min(max(f, F[0]), F[-1]); i = min(max(int(np.searchsorted(F, f, 'right')) - 1, 0), len(F) - 2); u = (f - F[i]) / h[i]
        return (1 + 2 * u) * (1 - u) ** 2 * V[i] + u * (1 - u) ** 2 * h[i] * D[i] + u * u * (3 - 2 * u) * V[i + 1] + u * u * (u - 1) * h[i] * D[i + 1]
    return at


ZERO = (0, 0, 0, 0, 0, 0)


class Stack(Monster):
    """parts: [part or (part, dict(at=(x, y), turn=, tilt=(rx, ry), up=))...] from below."""

    def __init__(s, slug, name, parts, pivot=.0, **info):
        info.setdefault('deck', 'Kitchen'); super().__init__(slug, name, **info); s.L = []; s.bone('root', (0, 0, 0), (0, 0, .3)); s.bone('hips', (0, 0, pivot), (0, 0, pivot + .3), 'root'); z = 0.; s.pivot = pivot
        for i, p in enumerate(parts):
            p, o = p if isinstance(p, tuple) else (p, {}); x, y = o.get('at', (0, 0)); z += o.get('up', 0); b = f'{p["name"]}{i + 1}'; s.bone(b, (x, y, z), (x, y, z + .25), 'hips'); fl = []
            tn = math.radians(o.get('turn', 0)); rx, ry = o.get('tilt', (0, 0)); put = lambda g: (g.rot(180, 0, 0).move(0, 0, p['h']) if p.get('flip') else g).rot(rx, ry, o.get('turn', 0)).move(x, y, z)
            for j, (a, r, h) in enumerate(p.get('flaps', ())):
                a = a + tn; d = np.array((math.cos(a), math.sin(a), 0)); c = np.array((x, y, z)) + d * r + (0, 0, h); n = f'{b}_{j + 1}'; s.bone(n, c, c + d * .3, b); fl.append((n, d))
            for g, w in p['geo']:
                v0 = g.v.copy(); g = put(g); s.add(g, b); names = [n for n, _ in fl]
                if w is not None:
                    k = share(v0, *w[1:]) if isinstance(w, tuple) and w[0] == 'edge' else None
                    d_ = dict(zip(names, k)) if k is not None else {names[w[1]]: w[2]} if isinstance(w, tuple) else dict(zip(names, w(v0)))
                    d_[b] = np.clip(1 - sum(d_.values()), 0, 1); s.parts[-1].w = ('own', d_, 0)
            s.L.append(dict(bone=b, h=p['h'], soft=p['soft'], flaps=fl, limp=p.get('limp', 1.), z=z, at=(x, y), name=p['name'])); z += p['h'] * o.get('sink', 1.)
        s.top = z

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'own' else super()._weights(g)

    # ---- the simulation
    def act(s, clip, L, drive=None, drop=None, press=None, free=None, bend=None, cycles=1, close=9, step=2, sharp_=(), loop=False, more=None, fx=(), give=1., stay=False, **ev):
        """drive(f): the whole thing, (x, y, z, rx, ry, rz) in metres and degrees. drop: {layer: (height, frame it is let go)}. press(f): weight on the lid.
        free(i, f): a place (as drive) a layer is led to by a soft hand, or None. bend(i, j, f): degrees an edge is asked to bend. stay: it may end anywhere."""
        n, SUB = len(s.L), 8; dt = 1 / 30 / SUB; drive = drive or (lambda f: ZERO); drop = drop or {}; press = press or (lambda f: 0.); D = lambda f: np.asarray(drive(f), float)
        p, v, r, w = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros((n, 3)), np.zeros((n, 3)); q, qv = np.zeros(n), np.zeros(n); fl = [np.zeros((len(l['flaps']), 2)) for l in s.L]; keys = {}; T = L * cycles; G = 30.
        for i, (h, _) in drop.items():
            p[i, 2] = h
        calm = min(1., 3.6 / n); want = set(range(0, L + 1, step)) | {L} | set(sharp_)
        for k in range(T * SUB + 1):
            f = k / SUB; ff = f % L if loop else f
            if k % SUB == 0 and f >= T - L and int(f - (T - L)) in want:
                g = int(f - (T - L)); e = 1. if loop or stay else 1 - float(smoothstep(g, L - close, L)); B = D(ff); pose = {'hips': dict(loc=tuple(B[:3]), rot=tuple(B[3:]))}
                for i, l in enumerate(s.L):
                    above = p[i + 1, 2] - p[i, 2] if i + 1 < n and not (free and free(i, ff) is not None) else 0.; sq = float(np.clip(1 + min(above, 0) / l['h'] * give, .70, 1)) * (1 + float(np.clip(q[i], -.4, .3))); sq = 1 + (sq - 1) * e; o = sq ** -.32
                    pose[l['bone']] = dict(loc=tuple(p[i] * e), rot=tuple(np.degrees(r[i]) * e), scale=(o, sq, o))
                    for j, (b, d) in enumerate(l['flaps']):
                        a = float(np.clip(fl[i][j, 0], -1.5, 1.5)) * e; pose[b] = (math.degrees(a * d[1]), math.degrees(-a * d[0]), 0)
                keys[g] = merge(pose, more(g) if more else {})
            if k == T * SUB:
                break
            hh = .5; acc = (D(ff + hh) - 2 * D(ff) + D(ff - hh)) / (hh / 30) ** 2 if not loop else (D((ff + hh) % L) - 2 * D(ff) + D((ff - hh) % L)) / (hh / 30) ** 2; A = np.clip(acc[:3], -150, 150); F = np.zeros((n, 3))
            for i in range(n):
                held = i in drop and f < drop[i][1]; to = free(i, ff) if free else None
                if held:
                    v[i] = 0; continue
                if to is not None:
                    to = np.asarray(to, float); F[i] += 210 * (to[:3] - p[i]) - 21 * v[i]; w[i] += dt * (170 * (np.radians(to[3:]) - r[i]) - 17 * w[i]) + dt * np.array((-F[i, 1], F[i, 0], 0)) * .10
                else:
                    down = i > 0 and not (i - 1 in drop and f < drop[i - 1][1]); b_, bv = (p[i - 1], v[i - 1]) if i else (np.zeros(3), np.zeros(3)); gap = p[i, 2] - b_[2]; on = gap <= .01; kl, cl = (520, 40) if i == 0 else (150, 13.5); lat = kl * (b_[:2] - p[i, :2]) + cl * (bv[:2] - v[i, :2])
                    if i == 0 or on or gap < .25:
                        F[i, :2] += lat
                    F[i, :2] -= A[:2] * (.10 if i == 0 else .42 * calm); F[i, 2] -= A[2] * (.10 if i == 0 else .40)
                    if gap > 0:
                        F[i, 2] -= G + (0 if i in drop and f < drop[i][1] + 22 else 520 * max(0., gap - .16) + 9 * max(0., v[i, 2] - bv[2]))      # it may lift, it does not lose touch
                    else:
                        c = max(0., 2600 * -gap + 88 * (bv[2] - v[i, 2])); F[i, 2] += c
                        if i:
                            F[i - 1, 2] -= c * .45
                    kt = 190 if i else 420; w[i] += dt * (kt * ((r[i - 1] if i else 0) - r[i]) - 15 * (w[i] - (w[i - 1] if i else 0)) + np.array((F[i, 1], -F[i, 0], 0)) * -.16 * calm - (70 + 14 * i) * r[i])
                    if i == n - 1:
                        F[i, 2] -= press(ff)
            for i in range(n):
                if i in drop and f < drop[i][1]:
                    continue
                v[i] += dt * F[i]; p[i] += dt * v[i]; r[i] += dt * w[i]
                if i and not (free and free(i, ff) is not None):
                    lo_ = r[i - 1] - .13; hi_ = r[i - 1] + .13; w[i] = np.where((r[i] < lo_) | (r[i] > hi_), w[i] * .5, w[i]); r[i] = np.clip(r[i], lo_, hi_)      # no layer tips further than the one below lets it
                az = np.clip(F[i, 2] + A[2], -260, 260)
                qv[i] += dt * (-420 * q[i] - 17 * qv[i] - az * s.L[i]['soft'] * 1.1); q[i] += dt * qv[i]
                for j, (b, d) in enumerate(s.L[i]['flaps']):
                    lm = s.L[i]['limp']; ask = math.radians(bend(i, j, ff)) if bend else 0.; out = (F[i, 0] + A[0]) * d[0] + (F[i, 1] + A[1]) * d[1]; x, xv = fl[i][j]; xv += dt * (-150 * (x - ask) - 8.5 * xv - az * .85 * lm + 0 * out); x += dt * xv
                    if i and x < ask - .09 and abs(p[i, 2] - p[i - 1, 2]) < .3 and not (free and free(i, ff) is not None):
                        x, xv = ask - .09, max(xv, 0.)                             # an edge cannot sink into what it lies on
                    fl[i][j] = (x, xv)
        if stay:
            s.clip(clip, L, {f: k for f, k in keys.items()}, fx=list(fx), loop=loop, ik={}, **ev)
        else:
            s.clip(clip, L, keys, fx=list(fx), loop=loop, **ev)

    def lead(s, clip, fn, spare=()):
        """After act: takes layers out of the simulation's soft hand where a move has to be exact. fn(i, f) -> None or dict(loc=, rot=, flaps=(degrees up, stretch) or a list of
        them, w=how much of it counts, 1 or a share). spare(f): more bones for that frame, for instance steam that follows the body."""
        mixed = lambda a, b, w: tuple(np.asarray(a, float) * (1 - w) + np.asarray(b, float) * w)
        for g, pose in s.clips[clip]['keys'].items():
            for i, l in enumerate(s.L):
                k = fn(i, g)
                if not k:
                    continue
                w = k.get('w', 1.); q = pose[l['bone']] = dict(pose.get(l['bone'], {}))
                for part in ('loc', 'rot'):
                    if part in k:
                        q[part] = mixed(q.get(part, (0, 0, 0)), k[part], w)
                if 'flaps' in k:
                    fl = k['flaps']; fl = fl if isinstance(fl, list) else [fl] * len(l['flaps'])
                    for (b, d), (up, far) in zip(l['flaps'], fl):
                        q = pose[b] = dict(pose.get(b, {})); q['rot'] = mixed(q.get('rot', (0, 0, 0)), (up * d[1], -up * d[0], 0), w); q['scale'] = (1, 1 + (far - 1) * w, 1)
            if spare:
                pose.update(spare(g))

    def steams(s, at, h=1.5, r=.13):
        for i, p in enumerate(at):
            s.bone(f'fx_st{i + 1}', p, np.array(p, float) + (0, 0, .4), 'root'); steam(s, f'fx_st{i + 1}', p, h * (1 + .15 * (i % 2)), r, 5 + i)

    def puffs(s, *t):
        return [dict(bone=f'fx_st{i + 1}', start=f, peak=f + 20, hold=f + 24, end=f + 42) for i, f in t]

    def done(s, **card):
        want = {'idle', 'attack', 'defend', 'summon', 'defeat'} | ({'apart'} if s.info.get('role') == 'fusion' else set()); assert want <= set(s.clips), f'{s.slug}: missing {want - set(s.clips)}'
        import battle
        battle.soften = lambda *a, **k: None
        s.finish(card=dict(clip='idle', frame=0, **card), ao=.62, ao_tint='#3a1408', ao_dist=.55)


# ================================================================ moves every dish shares

def dish_moves(m, D=2.3, order=None):
    """Summon: bread, then every filling by its own weight, then the lid. Attack: the stack presses itself together and slams forward. Guard: the bread closes
    tight. Fall: the layers slide apart. apart: taken to pieces, each layer comes down on its own place."""
    n = len(m.L); m.steams([(-.75, -.45, m.top * .75), (.80, .25, m.top * .7), (-.15, .85, m.top * .8)])
    br = lambda f: 5 * math.sin(2 * math.pi * f / 96) + 2 * math.sin(4 * math.pi * f / 96 + 1); sway = lambda f: (.0, 0, 0, 1.5 * math.sin(2 * math.pi * f / 96), 2.0 * math.sin(2 * math.pi * f / 96 + 1.3), 2.2 * math.sin(2 * math.pi * f / 96 + .6))
    m.act('idle', 96, sway, press=lambda f: 26 + 5.5 * br(f), cycles=4, loop=True, step=4, fx=m.puffs((0, 2), (1, 48)))
    gap = 7 if n < 6 else 5; t0 = [i * gap for i in range(n)]; t0[-1] += 3; high = {i: (3.4 + .2 * i, t0[i]) for i in range(n)}; last = t0[-1] + 15; L = last + 34
    m.act('summon', L, drop=high, fx=m.puffs((0, last - 2), (1, last), (2, last + 3)))
    go = curve_((0, ZERO), (7, (0, .22, 0, -4, 0, 0)), (13, (0, .30, 0, -7, 0, 0)), (21, (0, -D * .55, 1.55, 10, 0, 0)), (24, (0, -D * .82, 1.35, 20, 0, 0)), (29, (0, -D, .0, 7, 0, 0)), (34, (0, -D, 0, 1, 0, 0)), (42, (0, -D * .96, 0, 0, 0, 0)), (51, (0, -D * .45, .55, -7, 0, 0)), (59, ZERO), (70, ZERO))
    m.act('attack', 70, go, press=lambda f: float(np.interp(f, [0, 6, 12, 15, 26, 29, 33, 37], [0, 130, 170, 0, 0, 90, 60, 0])), hit=29, sharp_=range(20, 36), fx=m.puffs((2, 28)))
    m.act('defend', 58, curve_((0, ZERO), (5, (0, .10, .10, -3, 0, 0)), (10, (0, .05, 0, 2, 0, 0)), (44, (0, .05, 0, 2, 0, 0)), (52, ZERO), (58, ZERO)), press=lambda f: float(np.interp(f, [0, 5, 9, 12, 16, 24, 26, 30, 43, 47], [0, -20, 230, 150, 175, 170, 235, 170, 170, 0])), guard=(9, 44), sharp_=range(5, 16))
    side = lambda i: (1 if i % 2 else -1); u_ = lambda f, a, b=15: float(smoothstep(f, a, a + b)); th = 25 if n < 5 else 31; sn = math.sin(math.radians(th)); at_y = [0., -1.14]        # the fallen stack: every layer leans on the one before, like books
    for i in range(1, n - 1):
        at_y.append(at_y[-1] - (m.L[i]['h'] + .03) / sn)

    def fall(i, f):
        if f < 12 or not i:
            return None
        a = 12 + (n - 1 - i) * 1.2; k = u_(f, a, 17); hop = .25 * math.sin(math.pi * min(max((f - a) / 17, 0), 1)); return (side(i) * .10 * k, at_y[i] * k, (R * sn + .02 - m.L[i]['z']) * k ** 1.5 + hop, th * k, side(i) * 3 * k, side(i) * 14 * k)
    m.act('defeat', 60, curve_((0, ZERO), (7, (0, .12, 0, -6, 4, 0)), (12, (0, -.05, 0, 4, -3, 0)), (18, ZERO), (60, ZERO)), free=fall, stay=True, sharp_=range(10, 36))
    ring_ = max(2.6, (n - 1) * 2.6 / (2 * math.pi)); spot = [(0, 0)] + [(ring_ * math.cos(a), ring_ * math.sin(a)) for a in [math.radians(180 + 360 * k / (n - 1)) if n > 2 else -math.pi / 2 for k in range(n - 1)]]

    def apart(i, f):
        a = 6 + (n - 1 - i) * 5; k = u_(f, a, 15); x, y = spot[i]; up = math.sin(math.pi * min(max((f - a) / 15, 0), 1)) * (.9 + .25 * i)
        return None if f < a - 1 else (x * k, y * k, -m.L[i]['z'] * k + up, side(i) * 14 * math.sin(math.pi * k), 0, side(i) * 40 * k)
    m.act('apart', 6 + n * 5 + 22, free=apart, stay=True, fx=m.puffs((0, 4), (1, 7)))
