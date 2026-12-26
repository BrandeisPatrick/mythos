"""Signature spells, second half: one picture for the own spell of eight decks, in the finish of spells.py but darker and more dramatic.
  /opt/blender-venv/bin/python blender/signs_b.py [dino shadow candy clockwork arcade racer band western] [spp=48 w=728]
                                                                         -> assets/spells/sign_<deck>.webp
Each picture has one motif that must still read when the card is 90 pixels wide.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spells import *
from spells import rnd

A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)


# ---------------------------------------------------------------- shared pieces

def veil(g, c, a=.5):
    """See-through light."""
    g.mat = 'fx'
    return g.paint(c, alpha=a)


def fade(g, c, axis, a0, a1):
    g.mat = 'fx'
    return g.grad(c, c, axis, a0=a0, a1=a1)


def sparks(n, box, c, r=(.02, .06), kind=None):
    (x0, x1), (y0, y1), (z0, z1) = box
    for _ in range(n):
        p = (rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(z0, z1))
        q = rnd.uniform(*r)
        put(G((star(q * 2.2, 4, .35, .02) if kind == 'star' else ball(q, 8, 6)).move(*p), c))


def links(pts, r=.25, w=.075, c0='#5a3a2c', c1='#f0c8a0', mat='metal'):
    """A chain along a curve: every second link stands on edge. The links are spaced so that they hook into each other."""
    q = spline(pts, 24)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    step = 1.36 * r
    s = np.arange(0, d[-1], step)
    P_ = np.stack([np.interp(s, d, q[:, k]) for k in range(3)], 1)
    T = np.gradient(P_, axis=0)
    for i, (p, t) in enumerate(zip(P_, T)):
        g = ring(r, w, 28, 10).scale(1.18, .74, 1)                        # long along x, flat on the xy plane
        t = unit(t)
        side = unit(np.cross(t, (0, 1, 0)))
        up = np.cross(side, t) if i % 2 else side
        x, z = t, up
        y = np.cross(z, x)
        g.v = g.v @ np.array([x, y, z]) + p
        put(P(g, c0, c1, mat))


def slash(p, q, bow, w, cols=('#ff5a10', '#ffb02a', '#fffbe0'), y=0.0, depth=.30):
    """One blazing claw mark from p to q (x, z), bent by bow, its light in three layers."""
    p, q = np.array(p, float), np.array(q, float)
    n = np.array([-(q - p)[1], (q - p)[0]]) / np.linalg.norm(q - p)
    t = np.linspace(0, 1, 9)
    m_ = np.array([p + (q - p) * k + n * bow * math.sin(math.pi * k) for k in t])
    for i, (k, c) in enumerate(zip((1.0, .66, .32), cols)):
        r = w * k * np.sin(np.pi * np.clip(t * .93 + .05, 0, 1)) ** .8
        r[-1] = 0
        g = tube([(x, y - .16 * i, z) for x, z in m_], [(a, a * depth) for a in r], 16, 6, up=(0, 1, 0), sharp=180)
        put(G(g, c))
    r = w * 1.7 * np.sin(np.pi * np.clip(t * .93 + .05, 0, 1)) ** .8
    r[-1] = 0
    put(veil(tube([(x, y + .22, z) for x, z in m_], [(a, a * .2) for a in r], 16, 6, up=(0, 1, 0), sharp=180), cols[0], .22))


# ================================================================ the eight signs

def dino():
    """Primal Fury: two sets of claw marks blaze over a roaring jaw."""
    sky('#e8602a', '#4a1426', '#0c0610', .62); sun((-.75, .55, -.55), '#ffc890', 3.0)
    ground('#3a1c16'); hills(['#4a2018', '#6a2c1c'], 17, 3.2, 3)
    hide0, hide1 = '#6a3216', '#e09a5c'
    skull = [ball((1.30, 1.02, 1.12), 32, 20).move(1.45, 0, 4.75), tube([(1.6, 0, 4.85), (.2, 0, 5.30), (-1.4, 0, 5.42), (-2.45, 0, 5.18)], [(.98, .98), (.86, .74), (.70, .58), (.50, .46)], 24, 8),
             tube([(1.7, 0, 4.0), (.9, 0, 3.05), (-.5, 0, 2.25), (-1.75, 0, 1.95)], [(.86, .70), (.74, .50), (.60, .38), (.40, .30)], 24, 8),
             tube([(1.7, .1, 4.5), (2.9, .5, 3.6), (4.2, 1.0, 1.4), (4.8, 1.2, -1)], [1.12, 1.35, 1.7, 2.1], 24, 8)]
    skull += [tube([(.9, s * .62, 5.55), (.1, s * .68, 5.95), (-.7, s * .52, 5.92)], [.30, .30, .12], 14, 6) for s in (-1, 1)]
    skull += [ball((.24, .16, .18), 16, 10).move(-2.25, s * .30, 5.52) for s in (-1, 1)]
    for g in skull:
        g.paint(hide1)
    body = forge.fuse(skull, voxel=.075, smooth=8, tris=10 ** 6)
    body.grad(hide0, hide1, 'z', 1.4, 6.0)
    body.tint('#ffd8a0', lambda v, n: .55 * np.clip(-n[:, 2] - .25, 0, 1) * (v[:, 0] < .8))
    body.tint('#3a160e', lambda v, n: np.clip(np.sin(v[:, 0] * 3.4 + v[:, 2] * 1.1) * 3 - 1.6, 0, 1) * np.clip(n[:, 2] * 2, 0, 1) * .75)   # painted bars over the back
    body.mat = 'skin'
    put(body)
    put(P(ball((.86, .42, 1.02), 28, 18).rot(0, 35, 0).move(.62, .06, 3.95), '#7a1420', '#e8402a', 'gem'), G(ball((.46, .30, .60), 24, 14).rot(0, 35, 0).move(.95, -.12, 4.0), '#ff9a2a'))
    put(P(tube([(.9, -.08, 3.45), (.0, -.10, 3.05), (-.8, -.08, 2.88), (-1.35, -.05, 3.02)], [(.36, .16), (.38, .16), (.30, .13), (.10, .07)], 16, 8), '#a82438', '#ff7a78', 'gem'))
    def tooth(p, d, L, r):
        g = lathe([(0, -.1), (r, -.05), (r * .86, L * .4), (r * .42, L * .8), (0, L)], 16, 3, 180)
        put(P(g.aim(p, d), '#e0b888', '#fffbf0', 'bone'))
    for i in range(8):                                                   # upper and lower rows, larger in front
        x = -2.55 + .36 * i
        L = (.62, .84, .58, .74, .52, .62, .44, .36)[i]
        tooth((x, -.42 - .035 * i, 4.86 - .015 * i), (-.10, -.10, -1), L, .135)
        x = -1.92 + .34 * i
        tooth((x, -.32 - .045 * i, 2.18 + .165 * i), (-.18, -.10, 1), (.60, .74, .50, .62, .44, .46, .34, .28)[i], .125)
    put(G(ball((.23, .12, .15), 20, 12).rot(0, 18, 0).move(.55, -.92, 5.36), '#ffd23a'), P(ball((.05, .06, .15), 12, 8).move(.52, -1.05, 5.36), INK))
    put(P(tube([(1.05, -.74, 5.40), (.55, -.98, 5.62), (-.05, -.86, 5.60)], [.12, .17, .07], 14, 6), hide0, hide1, 'skin'))
    for k in range(3):
        o = 1.12 * (k - 1)
        slash((3.75 + o * .50, 6.9 - abs(o) * .25 - o * .45), (-1.75 + o * .92, .75 + abs(o) * .3), .34, .185 if k == 1 else .15, y=-2.3)
        slash((-3.7 + o * .34, 4.55 - abs(o) * .2 + o * .62), (2.35 + o * .80, .75 + abs(o) * .2 + o * .30), -.40, .175 if k == 1 else .14, ('#e8301a', '#ff7a1c', '#ffe7a8'), y=-3.0)
    put(glowdisc(5.2, '#ff7a2a', (-.4, 2.6, 4.4), .60)); lamp((-.6, -3.6, 4.0), '#ff8a34', 330, 1.2); lamp((-4.2, -5.0, 6.8), '#ffd8a8', 420, 1.2)
    sparks(34, ((-3.6, 3.6), (-3.4, 1), (.3, 7.6)), '#ffc060', (.025, .075))
    look((0, -12.6, 3.1), (-.05, 0, 4.0), 36)


def shadow():
    """Moonless Arrival: a sword rises out of the shadow that a face-down card throws."""
    sky('#3a4a9a', '#1a1c4c', '#07081c', .62); sun((.35, .7, -.9), '#c8d4ff', 1.6)
    ground('#1c1e44'); hills(['#1a1c46', '#24285c'], 19, 2.8, 4)
    put(G(ball(2.55, 64, 32).move(1.5, 24, 12.4), '#f0f2ff'), glowdisc(7.0, '#8c9cff', (1.5, 22.5, 12.4), .55))
    for i, (x, z, L) in enumerate(((-6.5, 9.6, 5.0), (-3.0, 7.4, 4.2))):      # bands of cloud across the moon
        put(P(tube([(x - L, 21, z), (x - L * .3, 21, z + .25), (x + L * .4, 21, z), (x + L, 21, z + .1)], [0, .42, .34, 0], 20, 8), '#20245a', '#4a55a8', 'cloth'))
    # the card, its back to us, hangs in the air
    c = card(2.05, '#262860')
    c[2] = P(ring(.46, .055, 48, 10).rot(90).move(0, -.10, 0), GOLD, mat='metal')
    c += [P(plate([(-.30, 0), (0, -.44), (.30, 0), (0, .44)], .05, .06).move(0, -.09, 0), '#c02a3a', '#ff7a6a', 'gem')]
    K = ((-.74, -1.10), (.74, -1.10), (.74, 1.10), (-.74, 1.10))
    c += [P(tube([(a[0], -.07, a[1]), (b[0], -.07, b[1])], .030, 8, 2), GOLD, mat='metal') for a, b in zip(K, K[1:] + K[:1])]
    c += [P(ball(.075, 14, 9).move(x, -.09, z), '#c02a3a', '#ff7a6a', 'gem') for x, z in K]
    put(*group(c, (12, -13, 9), (-1.35, .5, 5.35), 1.0))
    # its shadow on the ground: a dark pool with a rim of cold light
    q = np.array([(-1.45, -1.05), (1.45, -1.05), (1.45, 1.05), (-1.45, 1.05)])
    o = []
    for (x, z), a0 in zip(((1.1, .7), (-1.1, .7), (-1.1, -.7), (1.1, -.7)), (0, 90, 180, 270)):
        o += [(x + .38 * math.cos(math.radians(a)), z + .38 * math.sin(math.radians(a))) for a in np.linspace(a0, a0 + 90, 8)]
    pool = extrude(o, .05, 0).rot(-90).rot(0, 0, 14).scale(1.28).move(.25, -.55, .03)
    pool.mat = 'glow'
    put(crisp(pool.paint('#020208')))
    e = np.array(o + o[:1])
    R_ = tube([(x, z, 0) for x, z in e], .045, 8, 1, 'none').rot(0, 0, 14).scale(1.28).move(.25, -.55, .05)
    put(G(R_, '#8fa4ff'))
    for k, (s, a) in enumerate(((1.16, .35), (1.34, .16))):
        put(veil(tube([(x, z, 0) for x, z in e], .10, 8, 1, 'none').scale(1, 1, .3).rot(0, 0, 14).scale(1.28 * s).move(.25, -.55, .04), '#6a7cff', a))
    # the sword: half of its blade is still inside
    n = 34
    t = np.linspace(0, 1, n)
    zz = -.6 + 4.35 * t
    bow = .22 * (t - .5) ** 2 * 4
    sec = [(1, 0), (.25, .62), (-.85, .62), (-1, .30), (-1, -.30), (-.85, -.62), (.25, -.62)]
    blade = tube([(b, 0, z) for b, z in zip(bow, zz)], [(.255, .085)] * n, res=1, cap='flat', section=sec, up=(0, 1, 0), sharp=30)
    blade.mat = 'metal'
    blade.grad('#5a68c0', '#ffffff', 'z', -.4, 3.6)
    edge = G(tube([(b - .235, -.02, z) for b, z in zip(bow, zz)], .030, 8, 1), '#dfe6ff')
    top = 3.75
    hilt = [P(lathe([(0, -.07), (.56, -.07), (.62, 0), (.56, .07), (0, .07)], 8, 1, 180).rot(0, 0, 22.5).scale(1, .8, 1).move(.21, 0, top), '#8a6420', '#ffdf80', 'metal'), P(lathe([(0, -.16), (.30, -.16), (.30, -.05), (0, -.05)], 28).scale(1, .55, 1).move(.21, 0, top), GOLD, mat='metal')]
    hilt += [P(tube([(.21, 0, top + .06), (.25, 0, top + .9), (.34, 0, top + 1.75)], [(.20, .15), (.185, .14), (.20, .15)], 20, 5), '#151634', '#2c2f68', 'cloth')]
    for i in range(6):
        z = top + .28 + .26 * i
        for s in (1, -1):
            hilt.append(P(tube([(.23 - s * .19 + .02 * i * .3, -.10, z - .11), (.24, -.175, z), (.25 + s * .19, -.10, z + .11)], .036, 8, 4), '#a8242c', '#f0605a', 'cloth'))
    hilt += [P(ball((.23, .18, .13), 24, 14).move(.35, 0, top + 1.80), GOLD, mat='metal')]
    put(*group([blade, edge] + hilt, (0, 15, 0), (.62, -.75, .0), 1.08))
    put(glowdisc(1.9, '#8fa4ff', (.9, -.2, .5), .55)); lamp((1.2, -2.6, 1.0), '#7a90ff', 120, .8); lamp((-3.5, -4, 6.5), '#aab6ff', 190, 1.5); lamp((3.0, 2.0, 5.5), '#c8d4ff', 220, .6)
    put(G(star(.62, 4, .10, .02).rot(0, 20, 0).move(1.10, -1.35, 2.85), '#ffffff'))
    for i in range(7):                                                   # shreds of shadow curl up round the blade
        a = i * TAU / 7
        x, y = .75 + 1.25 * math.cos(a), -.55 + .8 * math.sin(a)
        h = .8 + .5 * (i % 3)
        put(P(tube([(x, y, 0), (x + .18, y, h * .5), (x - .05, y, h * .85), (x + .16, y, h * 1.1)], [.15, .12, .06, 0], 12, 6), '#07081a', '#2c3070', 'skin'))
    sparks(26, ((-9, 9), (18, 20), (6, 19)), '#cfd8ff', (.03, .07))
    look((0, -11.4, 4.3), (0, 0, 3.25), 39)


def candy():
    """Melting Crown: a crown of sugar runs down over dark lacquer."""
    sky('#ff9fc8', '#7a2350', '#1c0814', .60); sun((.6, .7, -.75), '#ffe4ee', 2.8)
    ground('#2a0c1c', mat='gem')
    # a dome of black lacquer on a gold foot
    dome = lathe([(0, 0), (2.55, 0), (2.62, .14), (2.50, .30), (2.36, .5), (2.30, 1.1), (2.02, 1.85), (1.45, 2.45), (.7, 2.78), (0, 2.86)], 72, 4, 180)
    put(P(dome, '#1c0612', '#5a1836', 'gem'), P(ring(2.62, .15, 72, 12).move(0, 0, .16), GOLD, mat='metal'), P(ring(2.42, .06, 72, 10).move(0, 0, .58), GOLD, mat='metal'))
    prof = [(2.86, .0), (2.78, .7), (2.45, 1.45), (1.85, 2.02), (1.1, 2.30), (0, 2.32)]
    surf = lambda z: float(np.interp(z, [.5, 1.1, 1.85, 2.45, 2.78, 2.86], [2.36, 2.30, 2.02, 1.45, .7, 0]))   # radius of the dome at a height
    # the crown: one skin from the points down to the drops that run over the dome
    n = 15 * 12
    a = np.arange(n) * TAU / n
    pt = (.5 + .5 * np.cos(5 * a + math.pi / 2 * 5)) ** 1.35                                       # five points, one to the front
    sag = .32 * np.sin(a + .6) + .14 * np.sin(2 * a)
    k = (a / TAU * 15)
    j = np.round(k).astype(int) % 15
    ln = np.array([1.0, .35, .72, .20, .88, .45, .62, .28, .95, .38, .80, .25, .68, .50, .30])[j]
    b = np.sqrt(np.maximum(1 - ((k - np.round(k)) / .46) ** 2, 0))
    rows, C = [], []
    R0, zb = 1.62, 2.60
    for t in np.linspace(1, 0, 12):                                      # wall, leaning out, its points already bent
        z = zb + t * (.72 + 1.75 * pt + sag * t)
        r = R0 + .42 * t ** 1.5 * (1 + .25 * pt) + .10 * np.sin(5 * a + 1.0) * t * t
        rows.append(np.stack([r * np.cos(a) + .28 * t * t * pt * np.cos(a + .5), r * np.sin(a), z], 1)); C.append(.35 + .65 * t)
    for t in np.linspace(.06, 1, 12):                                    # drops
        d = t * (.28 + 2.05 * ln * b)
        z = np.maximum(zb - d, .62)
        r = np.array([surf(q) for q in z]) + .15 + .13 * b * t ** 2 * (z > .64)
        r = np.where(z > 2.45, np.maximum(r, R0 * (1 - .10 * t)), r)
        rows.append(np.stack([r * np.cos(a), r * np.sin(a), z], 1)); C.append(.35 * (1 - t))
    out = np.array(rows)
    inn = []
    for t in np.linspace(0, 1, 6):
        z = zb + .05 + t * (.72 + 1.75 * pt + sag * t - .10)
        r = R0 - .16 + .42 * t ** 1.5 * (1 + .25 * pt) + .10 * np.sin(5 * a + 1.0) * t * t
        inn.append(np.stack([r * np.cos(a) + .28 * t * t * pt * np.cos(a + .5), r * np.sin(a), z], 1))
    allr = np.vstack([np.array(inn), out])
    m = len(allr)
    f = [(i * n + q, i * n + (q + 1) % n, (i + 1) * n + (q + 1) % n, (i + 1) * n + q) for i in range(m - 1) for q in range(n)]
    g = forge.Geo(allr.reshape(-1, 3), f, sharp=180)
    front = [i for i, x in enumerate(g.f) if x[0] // n > 8]
    q = g.v[np.array([g.f[i] for i in front])]
    if np.sum(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]) * (q.mean(1) * [1, 1, 0])) < 0:
        g.f = [x[::-1] for x in g.f]
    g.mat = 'gem'
    g.col[:, :3] = forge.mix('#ff5a9c', '#ffd8e8', np.clip(np.concatenate([np.repeat(np.linspace(.3, .8, 6), n), np.repeat(C, n)]), 0, 1))
    put(g)
    top = np.vstack([out[0], out[0][:1]])
    put(P(tube(top[::2], .085, 10, 1, 'none'), '#c8861c', '#fff0a8', 'metal'))
    band_ = [((R0 + .13) * math.cos(t), (R0 + .13) * math.sin(t), zb + .20 + .05 * math.sin(t * 3)) for t in np.linspace(0, TAU, 49)]
    put(P(tube(band_, .13, 12, 1, 'none'), '#b87a1a', '#ffe48a', 'metal'))
    for i in range(5):                                                   # a pearl on every point, stones on the band
        t = -math.pi / 2 + i * TAU / 5
        i0 = int(round((t % TAU) / TAU * n)) % n
        p = out[0][i0]
        put(P(ball(.25, 24, 14).move(p[0], p[1], p[2] + .16), '#ffc8dc', '#ffffff', 'gem'))
    for i in range(10):
        t = -math.pi / 2 + i * TAU / 10
        put(P(ball((.20, .20, .24) if i % 2 == 0 else .13, 20, 12).move((R0 + .27) * math.cos(t), (R0 + .27) * math.sin(t), zb + .20 + .05 * math.sin(t * 3)), '#a80a30' if i % 2 == 0 else '#ffd0e0', '#ff5a6a' if i % 2 == 0 else '#ffffff', 'gem'))
    for x, y, r in ((-1.2, -3.0, .62), (.55, -3.25, .85), (2.2, -2.65, .5), (-2.75, -2.1, .42)):    # what has already run down
        put(P(ball((r * 1.35, r * .85, .13), 32, 14).move(x, y, .05), '#ff5a9c', '#ffc4dc', 'gem'))
    for x, y, z, r in ((-1.02, -2.72, .95, .13), (1.55, -2.55, 1.25, .11)):
        put(P(lathe([(0, -.9), (.8, -.7), (1.0, 0), (.6, .8), (0, 2.0)], 20, 4, 180).scale(r).move(x, y, z), '#ff5a9c', '#ffd0e4', 'gem'))
    put(glowdisc(5.0, '#ff7ab4', (0, 3.4, 3.8), .75)); lamp((0, 2.6, 5.4), '#ff9ac8', 420, 1.2); lamp((-3.6, -4.2, 5.0), '#ffd8e8', 170, 1.2)
    sparks(18, ((-3.4, 3.4), (-1, 2), (3.8, 7.4)), '#ffe0ec', (.025, .06))
    look((0, -11.6, 5.3), (0, 0, 2.95), 37)


def clockwork():
    """The Stopped Hour: a chain and a lock hold the hands of a great clock."""
    sky('#e8904a', '#5a2a1c', '#120a0c', .60); sun((.55, .8, -.6), '#ffe0b8', 2.6)
    ground('#2c1812')
    for x, z, r, n, q in ((-3.1, 6.7, 1.5, 14, .1), (3.3, 6.3, 1.7, 16, .3), (-3.3, 1.0, 1.7, 16, .2), (3.2, .9, 1.45, 14, .0)):
        cog(r, n, .42, '#4a2418', '#a85c38', (x, 1.7, z), q)
    C = A(0, 0, 3.85)
    dial = lathe([(0, -.1), (2.62, -.1), (2.62, .05), (0, .10)], 96, 1, 40).rot(90)
    put(P(dial.move(*C), '#f0c484', '#fff6e0', 'bone'))
    put(veil(disc(2.5, 0, 72).rot(90).move(0, -.13, C[2]), '#ffb050', .20))
    for r_, w, c in ((2.86, .30, ('#8a3e20', '#f0a070')), (3.16, .12, ('#6a2c18', '#d88850')), (2.52, .075, ('#b8761c', '#ffe08a')), (1.62, .040, ('#8a4a24', '#c87a48'))):
        put(P(ring(r_, w, 96, 14).rot(90).move(0, -.12, C[2]), *c, 'metal'))
    for i in range(12):
        a = i * TAU / 12
        L = .60 if i % 3 == 0 else .36
        put(P(block((.20 if i % 3 == 0 else .11, .10, L), bevel=.035).rot(0, math.degrees(a), 0).move((2.10) * math.sin(a), -.18, C[2] + 2.10 * math.cos(a)), '#1c100e', '#4a2a1e', 'bone'))
        put(P(ball(.115, 16, 10).move(2.87 * math.sin(a + TAU / 24), -.42, C[2] + 2.87 * math.cos(a + TAU / 24)), '#c8862a', '#fff0a0', 'metal'))
    def hand(L, w, a, y):
        o = [(-w * .35, -.55), (w * .35, -.55), (w * .42, .2), (w * 1.0, L * .62), (w * .35, L * .80), (0, L), (-w * .35, L * .80), (-w * 1.0, L * .62), (-w * .42, .2)]
        put(P(extrude(o, .10, .03, 3).rot(0, a, 0).move(0, y, C[2]), '#0e0a10', '#3a2c34', 'metal'))
    hand(2.35, .25, -24, -.34); hand(1.62, .32, 12, -.46)                 # one minute before the hour that never comes
    put(P(ball((.30, .20, .30), 28, 16).move(0, -.52, C[2]), '#b8761c', '#ffe08a', 'metal'))
    links([(-3.9, -.5, 7.0), (-2.2, -.85, 5.35), (-.55, -1.05, 4.05), (.0, -1.12, 3.35), (1.3, -1.0, 2.35), (3.9, -.6, .4)], .33, .098, '#4a4046', '#e8dcd8')
    links([(3.9, -.6, 6.6), (2.1, -1.0, 5.0), (.55, -1.22, 3.95), (-.1, -1.28, 3.30), (-1.5, -1.05, 2.45), (-3.9, -.6, 1.2)], .33, .098, '#4a4046', '#e8dcd8')
    # the lock
    LK = A(0, -1.72, 2.55)
    put(P(tube([(-.42, 0, .35), (-.44, 0, .95), (0, 0, 1.38), (.44, 0, .95), (.42, 0, .35)], .125, 16, 8).move(*LK), '#5a5058', '#f4ecec', 'metal'))
    body = lathe([(0, -.30), (.70, -.30), (.80, -.20), (.82, 0), (.80, .20), (.70, .30), (0, .30)], 6, 1, 180)
    o = [(.80 * math.cos(t) * (1 + .08 * math.cos(4 * t)), .70 * math.sin(t) * (1 + .08 * math.cos(4 * t))) for t in np.linspace(0, TAU, 40, endpoint=False)]
    put(P(plate(o, .30, .16, 5).move(LK[0], LK[1] - .02, LK[2] - .12), '#8a3a1c', '#ffb27a', 'metal'), P(tube([(x * .86, -.24, z * .86) for x, z in o + o[:1]], .035, 8, 1, 'none').move(LK[0], LK[1] - .02, LK[2] - .12), GOLD, mat='metal'))
    put(G(ball((.13, .06, .13), 16, 10).move(LK[0], LK[1] - .34, LK[2] - .02), '#ffb04a'), G(plate([(-.06, .05), (.06, .05), (.10, -.36), (-.10, -.36)], .05, .01).move(LK[0], LK[1] - .34, LK[2] - .06), '#ffb04a'))
    put(glowdisc(4.8, '#ff9a4a', (0, 1.4, C[2]), .6)); lamp((0, -3.4, 3.2), '#ffb870', 90, 1); lamp((-3.8, -4.0, 7.5), '#ffd8b0', 260, 1.2)
    sparks(16, ((-3.5, 3.5), (-2.4, -1), (.4, 7.4)), '#ffc880', (.02, .05))
    look((0, -13.2, 4.1), (0, 0, 3.8), 36)


HEART = ('.XX...XX.', 'XXXX.XXXX', 'XXXXXXXXX', 'XXXXXXXXX', 'XXXXXXXXX', '.XXXXXXX.', '..XXXXX..', '...XXX...', '....X....')


def arcade():
    """One More Life: a heart of light cells fills up again."""
    sky('#1c7aa8', '#0c2a58', '#04081c', .60); sun((.4, .8, -.8), '#d8f8ff', 1.8)
    put(crisp(P(disc(40, 0), '#06122c', mat='gem')))
    for i in range(-9, 10):                                              # a floor of light lines
        put(G(tube([(i * 1.3, -6, .03), (i * 1.3, 26, .03)], .022, 6, 1), '#1a9ac8'))
    for j in range(16):
        put(G(tube([(-14, -5 + j * 1.5, .03), (14, -5 + j * 1.5, .03)], .022, 6, 1), '#1a9ac8'))
    s = .68
    level = 5                                                            # rows that are full, counted from the tip
    cell = lambda k=.90: block((s * k, s * k, s * k), bevel=.10, seg=3, sharp=180)
    top = 4.10 + 4 * s
    where = lambda r, c: ((c - 4) * s, 0, top - r * s)
    part = {(3, 2), (3, 3), (3, 4), (3, 6)}
    for r, row in enumerate(HEART):
        for c, x in enumerate(row):
            if x != 'X':
                continue
            p = where(r, c)
            if r >= 9 - level or (r, c) in part:
                k = (r - 3) / 5
                put(_lit(cell().move(*p), forge.mix('#7ff0ff', '#12a8e0', k)))
            else:
                put(P(cell(.86).move(*p), '#0c3a5c', '#2a7a9c', 'gem'))
                put(veil(cell(1.02).move(*p), '#35d0f2', .10))
    # the frame of the heart: a line of light round all cells
    cells = {(r, c) for r, row in enumerate(HEART) for c, x in enumerate(row) if x == 'X'}
    for r, c in cells:
        x, _, z = where(r, c)
        h = s / 2
        for dr, dc, a, b in ((-1, 0, (-h, h), (h, h)), (1, 0, (-h, -h), (h, -h)), (0, -1, (-h, -h), (-h, h)), (0, 1, (h, -h), (h, h))):
            if (r + dr, c + dc) not in cells:
                put(G(tube([(x + a[0] * 1.10, -h * .9, z + a[1] * 1.10), (x + b[0] * 1.10, -h * .9, z + b[1] * 1.10)], .040, 8, 1), '#baf6ff'))
    for (c, z, k) in ((5, 7.35, 1.0), (1, 6.95, .8), (7, 8.05, .7)):         # cells of light fall into place
        x = (c - 4) * s
        put(_lit(cell(.92 * k).rot(0, 14 * (c - 4), 0).move(x, -.35, z), rgb('#fff2a8')))
        g = tube([(x, -.25, z + .1), (x, -.25, z + 1.6), (x, -.25, z + 3.2)], [(.30 * k, .10)] * 3, 12, 4, sharp=180)
        put(fade(g, '#ffe27a', 'z', .75, 0.0))
    put(glowdisc(4.6, '#35d0f2', (0, 1.6, 3.4), .75)); lamp((0, -2.6, 2.6), '#4adcff', 260, 1.2); lamp((0, 1.5, .8), '#4adcff', 260, 1)
    g = disc(3.4, .05); put(veil(g, '#35d0f2', .22))
    for i in range(22):
        q = rnd.uniform(.05, .12)
        put(_lit(block((q, q, q), bevel=.01).move(rnd.uniform(-3.5, 3.5), rnd.uniform(-1.5, 1.5), rnd.uniform(.6, 8)), rgb(('#baf6ff', '#ffe27a')[i % 4 == 0])))
    look((0, -12.4, 4.6), (0, 0, 3.95), 40)


def _lit(g, c):
    g.mat = 'glow'
    return g.paint(tuple(np.asarray(c, float)))


def racer():
    """Overtake: a horned car has swept round the wall; its light still hangs in the bend."""
    sky('#5a6a1c', '#1c2418', '#07080e', .55); sun((-.3, .8, -.7), '#e8f0ff', 1.5)
    ground('#14161c', mat='gem')
    # the wall: shields shoulder to shoulder
    for i in range(3):
        x = -1.55 + 1.55 * i
        o = [(-.72, 0), (.72, 0), (.72, 4.5), (.45, 5.3), (0, 5.6), (-.45, 5.3), (-.72, 4.5)]
        put(P(extrude(o, .85, .10, sharp=30).move(x, 4.2 + .10 * abs(i - 1), 0), '#23262f', '#6c7484', 'bone'))
        put(P(extrude([(a * .70, .55 + b * .74) for a, b in o], .12, .04, sharp=30).move(x, 3.74 + .10 * abs(i - 1), 0), '#12141a', '#3a404c', 'bone'))
        put(P(ball((.30, .14, .30), 24, 14).move(x, 3.62 + .10 * abs(i - 1), 3.3), '#4a505c', '#c0c8d4', 'metal'))
    # the trail: in from the left horizon, behind the wall, round its end and out to the car
    path = [(-9.5, 13, .55), (-5.5, 9.2, .62), (-1.0, 7.6, .70), (2.6, 6.6, .78), (4.05, 4.2, .80), (3.35, 1.5, .78), (2.0, .75, .72), (.75, -.15, .66)]
    q = spline(path, 10)
    n = len(q)
    t = np.linspace(0, 1, n)
    for dz, w, c, a in ((0, 1, '#c6e61e', 1), (.34, .60, '#f4ff9a', 1), (-.30, .45, '#ffffff', 1)):
        g = tube([(x, y, z + dz) for x, y, z in q], [(.05 + .03 * k, (.05 + .10 * k) * w) for k in t], 10, 1, sharp=180)
        put(G(g, c))
    v = np.concatenate([[(x, y, z - .52) for x, y, z in q], [(x, y, z + .62) for x, y, z in q]])
    g = forge.Geo(v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], sharp=180)
    g.mat = 'fx'; g.paint('#c6e61e'); g.col[:, 3] = np.concatenate([.62 * t ** .6, .10 + .12 * t])
    put(g)
    put(veil(forge.loft([[(x - .75, y, .03) for x, y, z in q], [(x + .75, y, .03) for x, y, z in q]]), '#c6e61e', .20))
    # the car, low and wide, with horns
    lime = lambda g: P(g, '#7a9a08', '#eaff5a', 'gem')
    car = [lime(block((2.35, 4.4, .52), bevel=.22, seg=4).move(0, 0, .58)), lime(block((2.1, 1.9, .34), taper=(.86, .72), bevel=.14, seg=4).move(0, -1.05, .92)),
           P(block((1.86, 2.1, .62), taper=(.68, .52), bevel=.20, seg=4).move(0, .55, 1.12), '#080a10', '#46566a', 'gem'), lime(block((1.24, 1.1, .12), bevel=.05, seg=3).move(0, .55, 1.46)),
           P(block((1.7, .14, .26), bevel=.06).move(0, -2.18, .46), '#08090e', mat='bone'), P(block((2.36, .46, .10), bevel=.04).move(0, 2.0, 1.34), '#7a9a08', '#eaff5a', 'gem')]
    car += [P(block((.24, 1.75, .03), bevel=.01).move(s_ * .24, -1.05, 1.105), INK) for s_ in (-1, 1)]
    for s_ in (-1, 1):
        for y in (-1.35, 1.35):
            car += [P(lathe([(0, -.22), (.36, -.22), (.52, -.15), (.54, 0), (.52, .15), (.36, .22), (0, .22)], 40, 3).rot(0, 90).move(s_ * 1.08, y, .5), '#0c0c12'), P(ball((.05, .30, .30), 28, 16).move(s_ * 1.31, y, .5), '#e8f0ff', mat='metal'),
                    lime(tube([(s_ * 1.13, y - .68, .50), (s_ * 1.18, y - .42, .94), (s_ * 1.18, y, 1.12), (s_ * 1.18, y + .42, .94), (s_ * 1.13, y + .68, .50)], [(.12, .22)] * 5, 12, 6))]
        car += [G(ball((.36, .12, .095), 28, 14).rot(0, s_ * -14, 0).move(s_ * .72, -2.16, .74), '#fbffe0'), P(tube([(s_ * .85, 1.85, .9), (s_ * .85, 2.0, 1.32)], .06, 10, 2), INK),
                P(tube([(s_ * .72, -1.30, 1.00), (s_ * 1.45, -1.45, 1.35), (s_ * 1.72, -1.75, 1.95), (s_ * 1.42, -2.25, 2.40)], [.20, .17, .11, .02], 18, 8), '#8a94a4', '#ffffff', 'metal'),
                P(ring(.20, .045, 24, 8).rot(0, 62 * s_, 0).move(s_ * .92, -1.33, 1.08), GOLD, mat='metal')]
    ca = math.radians(-34)
    base = A(-.35, -1.35, .02)
    put(*group(car, (0, 0, -34), tuple(base), .84))
    R_ = lambda x, y, z: tuple(base + .84 * A(x * math.cos(ca) - y * math.sin(ca), x * math.sin(ca) + y * math.cos(ca), z))
    for s_ in (-1, 1):
        put(glowdisc(1.0, '#f4ffc0', R_(s_ * .72, -2.65, .74), .75))
        a, b = A(*R_(s_ * .72, -2.4, .70)), A(*R_(s_ * 1.25, -6.6, .10))
        put(fade(tube([tuple(a), tuple((a + b) / 2), tuple(b)], [(.10, .06), (.5, .10), (.95, .12)], 14, 5, sharp=180), '#f4ffc0', tuple(a - b), 0.0, .26))
    put(G(ball(2.2, 56, 28).move(-6.5, 40, 13.5), '#eaf0c8'), glowdisc(7, '#a8c83a', (-6.5, 38, 13.5), .45))
    put(glowdisc(4.2, '#a8c81a', (.4, 9.5, 3.4), .60)); lamp((3.4, 2.6, 2.2), '#c6e61e', 260, .8); lamp((-3.6, -6.6, 5.6), '#f0f8ff', 420, 1.4); lamp((-1, 6.4, 1.5), '#c6e61e', 200, .8)
    for o in bpy.data.objects:                                            # the lamp in the bend must not show in the wet ground
        if o.type == 'LIGHT' and o.location.x > 3:
            o.visible_glossy = False
    for i in range(16):
        y = rnd.uniform(-3, 5); x = rnd.uniform(-3.6, 3.6); z = rnd.uniform(.3, 6.5); L = rnd.uniform(.5, 1.3)
        put(veil(tube([(x, y, z), (x + L * .4, y + L, z + .02)], [.018, .002], 6, 1), '#e8ff9a', .6))
    look((0, -13.0, 5.0), (.1, .4, 2.45), 38)


def band_():
    """Crescendo: rings of sound climb out of a great horn and grow."""
    sky('#c8186c', '#4a0c3c', '#0e0414', .60); sun((.5, .8, -.7), '#ffd8ec', 2.4)
    ground('#1c0618', mat='gem')
    for s_ in (-1, 1):                                                   # beams of a dark stage
        for k in range(2):
            x = s_ * (2.6 + 1.6 * k)
            g = tube([(x + s_ * 1.4, 7, 10.5), (x * .55, 5, 0)], [(.16, .16), (1.15, 1.15)], 20, 6, 'none', sharp=180)
            put(fade(g, '#ff5aa8', 'z', .03, .30))
    # the horn: a tall bell on a coil of tubing
    bell = [(.26, 0), (.29, .5), (.36, 1.0), (.50, 1.5), (.78, 2.0), (1.18, 2.36), (1.72, 2.58), (1.95, 2.62), (2.0, 2.68), (1.92, 2.72), (1.66, 2.66), (1.08, 2.44), (.64, 2.05), (.38, 1.5), (.18, .9), (0, .6)]
    g = lathe(bell, 84, 4, 180)
    g.mat = 'metal'
    g.grad('#8a4a12', '#ffd878', 'z', .1, 2.6)
    put(g.move(0, 0, .95))
    inner = lathe([(1.86, 2.735), (1.60, 2.665), (1.06, 2.47), (.62, 2.08), (.34, 1.5), (.0, 1.2)], 84, 4, 180); put(P(inner.move(0, 0, .97), '#3a0420', '#ff3a92', 'gem'))
    put(P(ring(1.985, .085, 84, 12).move(0, 0, .95 + 2.68), '#c88a20', '#fff2b0', 'metal'))
    for i in range(12):                                                  # engraved leaves on the outside of the bell
        a = i * TAU / 12
        put(P(leaf(.95, .30, .05, .03, .5).rot(-52, 0, 0).move(0, -.60, 1.86).rot(0, 0, math.degrees(a)).move(0, 0, .95), '#a80a50', '#ff5aa8', 'gem'))
    coil = [(1.15 * math.cos(t), 1.15 * math.sin(t) * .9, .42 + .20 * t / TAU * 1.6) for t in np.linspace(-math.pi / 2, -math.pi / 2 + TAU * 1.75, 44)]
    put(P(tube(coil, .165, 16, 2), '#8a4a12', '#ffe08a', 'metal'), P(tube([coil[-1], (.4, .5, 1.1), (0, 0, 1.15)], [.165, .20, .27], 16, 8), '#a8641a', '#ffe08a', 'metal'))
    put(P(lathe([(0, 0), (2.1, 0), (2.15, .12), (1.9, .26), (0, .28)], 64, 2, 180), '#2a0a20', '#8a1a58', 'gem'), P(ring(2.1, .06, 72, 8).move(0, 0, .13), GOLD, mat='metal'))
    # the sound: every ring wider, thicker and brighter than the one below
    for i in range(5):
        z, r = 4.25 + .80 * i, .95 + .56 * i
        w = .060 + .026 * i
        put(G(ring(r, w, 110, 12).move(0, 0, z), ('#ff3a92', '#ff4aa0', '#ff70b6', '#ffa0ce', '#ffe0ef')[i]))
        put(G(ring(r - .17 - .02 * i, w * .38, 110, 8).move(0, 0, z - .04), '#ff2a8a'))
        a = np.linspace(0, TAU, 111)[:-1]                                # a skirt of light hangs from every ring
        top_, low_ = (np.stack([q * np.cos(a), q * np.sin(a), 0 * a + h], 1) for q, h in ((r, z), (r * .80, z - .52)))
        g = forge.Geo(np.vstack([top_, low_]), [(k, (k + 1) % 110, 110 + (k + 1) % 110, 110 + k) for k in range(110)], sharp=180)
        g.mat = 'fx'; g.paint('#ff4aa0'); g.col[:, 3] = np.repeat([.42, 0], 110)
        put(g)
    core = tube([(0, 0, 3.0), (0, 0, 5.0), (0, 0, 8.6)], [.25, .55, 1.3], 28, 8, 'none', sharp=180)
    put(fade(core, '#ffb0d8', 'z', .50, 0.0))
    put(glowdisc(4.6, '#ff2a8a', (0, 2.6, 5.6), .65)); lamp((0, 0, 4.4), '#ff6ab4', 300, .8); lamp((-3.8, -4.4, 4.4), '#ffe0c0', 240, 1.2); lamp((3.6, -3.0, 2.0), '#ff3a92', 120, 1)
    sparks(26, ((-3.2, 3.2), (-1.5, 1.5), (4, 8.2)), '#ffd0e8', (.02, .06))
    look((0, -12.6, 9.4), (0, 0, 3.95), 37)


def western():
    """All or Nothing: a coin turns in the last light, and two shadows wait."""
    sky('#ff9a4a', '#a83a2a', '#1c0c26', .62); sun((-.05, -.95, -.22), '#ffc070', 3.0, .05)
    ground('#6a3a2a'); hills(['#5a2a2c', '#7a3a30'], 24, 2.6, 6)
    put(glowdisc(21, '#ff7a24', (0, 47, 10.0), .9))
    put(G(lathe([(0, -.1), (10.6, -.1), (10.6, 0), (0, 0)], 96, 1, 30).rot(90).move(0, 44, 10.0), '#ffb850'), G(lathe([(0, -.1), (9.4, -.1), (9.4, 0), (0, 0)], 96, 1, 30).rot(90).move(0, 43, 10.0), '#ffe9a0'))      # the sun, a clean disc
    def figure(x, s_):
        """A still figure in a long coat and a wide hat; only a dark shape against the sun."""
        c0, c1 = '#0c060c', '#2a141c'
        gs = [lathe([(0, .0), (.62, .0), (.56, .8), (.40, 1.75), (.46, 2.3), (.40, 2.62), (.16, 2.80), (0, 2.82)], 28, 4, 180).scale(1.05, .72, 1), ball((.21, .22, .27), 20, 14).move(0, -.02, 3.02),
              lathe([(0, 3.14), (.74, 3.22), (.80, 3.19), (.76, 3.13), (.30, 3.10), (0, 3.10)], 32, 3, 180), lathe([(0, 3.62), (.22, 3.60), (.29, 3.45), (.31, 3.14), (0, 3.12)], 28, 3, 180)]
        gs += [tube([(-s_ * .38, 0, 2.48), (-s_ * .72, -.06, 1.9), (-s_ * .62, -.16, 1.30)], [.17, .14, .10], 14, 6), tube([(s_ * .38, 0, 2.48), (s_ * .62, .02, 1.9), (s_ * .60, -.02, 1.25)], [.17, .14, .10], 14, 6)]
        gs += [plate([(0, 0), (s_ * 1.05, -.62), (s_ * 1.22, -1.55), (s_ * .5, -1.75), (0, -1.6)], .06, .04, res=3).move(s_ * .30, .15, 1.85)]
        put(*[P(g.scale(1.42).move(x, 7.4, 0), c0, c1, 'cloth') for g in gs])
        # its shadow comes towards us
        sh = [(x - .55, 6.9), (x + .55, 6.9), (x * .80 + .60, -1.0), (x * .74 + .85, -3.8), (x * .74 - .85, -3.8), (x * .80 - .60, -1.0)]
        g = forge.Geo([(a, b, .025) for a, b in sh], [(0, 1, 2, 5), (5, 2, 3, 4)], sharp=180)
        put(crisp(veil(g, '#14060c', .72)))
    figure(-3.35, -1); figure(3.35, 1)
    # the coin
    C, R = A(0, -.4, 4.15), 1.72
    coin = [P(lathe([(0, -.17), (R * .92, -.17), (R, -.12), (R, .12), (R * .92, .17), (0, .17)], 96, 1, 40).rot(90), '#a8641a', '#ffd870', 'metal'), P(ring(R * .90, .085, 96, 12).rot(90).move(0, -.17, 0), '#c8861c', '#fff2b0', 'metal'),
            P(ring(R * .66, .030, 80, 8).rot(90).move(0, -.18, 0), '#c8861c', '#fff2b0', 'metal')]
    for i in range(60):
        a = i * TAU / 60
        coin.append(P(ball((.035, .13, .055), 8, 6).rot(0, math.degrees(-a) + 90, 0).move(R * 1.0 * math.cos(a), 0, R * 1.0 * math.sin(a)), '#a8641a', '#ffe08a', 'metal'))
    for i in range(24):
        a = i * TAU / 24
        coin.append(P(ball(.055, 12, 8).move(R * .78 * math.cos(a), -.20, R * .78 * math.sin(a)), '#c8861c', '#fff2b0', 'metal'))
    # its face: a sun half sunk behind a horizon, our own sign
    coin.append(P(plate([(R * .40 * math.cos(t), R * .40 * math.sin(t)) for t in np.linspace(0, math.pi, 22)], .10, .10, 4).move(0, -.18, -.02), '#c8861c', '#fff6c8', 'metal'))
    for i in range(7):
        a = math.pi * (i + .5) / 7
        coin.append(P(tube([(R * .45 * math.cos(a), -.20, R * .45 * math.sin(a)), (R * .60 * math.cos(a), -.20, R * .60 * math.sin(a))], [.055, .030], 10, 2), '#c8861c', '#fff2b0', 'metal'))
    for z, w in ((-.10, .60), (-.24, .50), (-.38, .36), (-.51, .20)):
        coin.append(P(tube([(-R * w, -.20, z * R * .9), (0, -.21, z * R * .9 - .02), (R * w, -.20, z * R * .9)], [.02, .050, .02], 10, 5), '#c8861c', '#fff2b0', 'metal'))
    put(*[g.rot(0, 10, 0).rot(0, 0, -26).move(*C) for g in coin])
    for k, (a0, a1, r_, tilt) in enumerate(((200, 338, 2.25, 14), (20, 158, 2.25, 14), (212, 326, 2.62, 14), (32, 146, 2.62, 14))):      # the spin
        t = np.radians(np.linspace(a0, a1, 30))
        s_ = np.sin(np.linspace(0, math.pi, 30))
        g = tube([(r_ * math.cos(x), r_ * .80 * math.sin(x), 0) for x in t], [(.010 + (.075 - .012 * k) * q,) * 2 for q in s_], 10, 1, sharp=180).rot(-10, tilt, 0).move(*C)
        put(G(g, ('#fff0b8', '#ffd070', '#ffb040', '#ff9a30')[k]))
    put(G(star(.95, 4, .09, .02).rot(0, 12, 0).move(C[0] - .85, C[1] - 1.3, C[2] + 1.25), '#ffffff'))
    lamp((-3.4, -4.6, 5.6), '#ffe6b8', 900, 2.2); lamp((2.6, -4.6, 3.4), '#ffb070', 420, 1.6)
    sparks(24, ((-3.4, 3.4), (-2, 4), (.3, 6.5)), '#ffd890', (.02, .055))
    look((0, -12.2, 2.7), (0, 0, 3.55), 38)


PICTURES = dict(dino=dino, shadow=shadow, candy=candy, clockwork=clockwork, arcade=arcade, racer=racer, band=band_, western=western)

if __name__ == '__main__':
    from PIL import Image
    opt = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
    want = [a for a in sys.argv[1:] if '=' not in a]
    folder = opt.get('to', OUT)
    os.makedirs(folder, exist_ok=True)
    for name, fn in PICTURES.items():
        if want and name not in want:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        rnd.seed(4)
        fn()
        B.setup(int(opt.get('spp', 48)))
        w = int(opt.get('w', 728))
        p = os.path.join(opt.get('out', '/tmp'), f'sign_{name}.png')
        t = B.render(p, w, round(w * 8 / 7))
        Image.open(p).convert('RGB').resize((560, 640), Image.LANCZOS).save(os.path.join(folder, f'sign_{name}.webp'), quality=88, method=5)
        print(f'sign_{name} {t:.1f} s', flush=True)
