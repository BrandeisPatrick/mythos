"""The fine structure of every material: sixteen seamless tiles, each as relief, tone and roughness.
    /opt/blender-venv/bin/python tools/detail.py            writes assets/surface/detail_512.webp and detail_256.webp
    /opt/blender-venv/bin/python tools/detail.py show=1     also build/det/<name>.png, to look at
One grey picture, 4 x 12 tiles: rows 0-3 relief, 4-7 tone, 8-11 roughness (half grey = as the material is). game/surface.js turns the relief into slopes.
Upright in the tile is upright on the body. Painted, not photographed: broad strokes first, then a few clear lines, noise last and least."""
import os, sys
import numpy as np
from PIL import Image

N = 512
Y, X = np.mgrid[0:N, 0:N].astype(float)
opt = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
NAMES = ['weave', 'brocade', 'leather', 'scales', 'hide', 'hammered', 'brushed', 'bone', 'stone', 'lacquer', 'skin', 'hair', 'bark', 'veins', 'crystal', 'fur']


# ---- the tools: everything wraps round
def rng(seed): return np.random.default_rng(seed)
def norm(a, lo=None, hi=None):
    lo, hi = np.percentile(a, .3) if lo is None else lo, np.percentile(a, 99.7) if hi is None else hi
    return np.clip((a - lo) / (hi - lo + 1e-9), 0, 1)
def step(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)
FX, FY = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)
def noise(seed, freq, wide=.5, ax=1., ay=1.):
    """Soft noise with about `freq` waves in a tile; ax, ay > 1 draws it out along x or y."""
    f = np.hypot(FX * ax, FY * ay)
    band = np.exp(-(np.log(np.maximum(f, 1e-6) / freq) / wide) ** 2) / np.maximum(f, 1) ** .5
    band[0, 0] = 0
    a = np.fft.ifft2(np.fft.fft2(rng(seed).normal(size=(N, N))) * band).real
    return a / a.std()
def blur(a, sx, sy=None):
    sy = sx if sy is None else sy
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi / N) ** 2 * ((FX * sx) ** 2 + (FY * sy) ** 2))).real
def at(a, x, y):
    """The picture a at other places, smooth and wrapped."""
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - x0, y - y0
    g = lambda i, j: a[(y0 + j) % N, (x0 + i) % N]
    return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v
def cells(seed, nx, ny=None, wob=0., wf=4, jitter=.85):
    """Voronoi with nx * ny cells: nearest distance, second, a number for every cell, and the way to its middle (in units of a cell)."""
    ny = ny or nx
    r = rng(seed)
    px, py, idn = (r.random((ny, nx)) - .5) * jitter + .5, (r.random((ny, nx)) - .5) * jitter + .5, r.random((ny, nx))
    x, y = X / N * nx, Y / N * ny
    if wob:
        wob = min(wob, .4 * min(nx, ny) / (2 * np.pi * wf))                       # bent, never folded over itself
        x, y = x + noise(seed + 71, wf) * wob, y + noise(seed + 72, wf) * wob
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    f1, f2, idd, dx, dy = np.full((N, N), 9.), np.full((N, N), 9.), np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N))
    for j in range(-2, 3):
        for i in range(-2, 3):
            cx, cy = (ix + i) % nx, (iy + j) % ny
            vx, vy = ix + i + px[cy, cx] - x, iy + j + py[cy, cx] - y
            d = np.hypot(vx, vy)
            near = d < f1
            f2 = np.where(near, f1, np.minimum(f2, d))
            f1 = np.where(near, d, f1)
            idd, dx, dy = np.where(near, idn[cy, cx], idd), np.where(near, vx, dx), np.where(near, vy, dy)
    return f1, f2, idd, dx, dy
def strokes(seed, n, long, wide, angle=90., spread=20., bristle=.5, follow=None):
    """Brush strokes laid over each other: the tone of a painted surface, 0 to 1."""
    r, out = rng(seed), np.full((N, N), .5)
    for _ in range(n):
        l, w, a = long * r.uniform(.6, 1.4), wide * r.uniform(.6, 1.4), np.radians(angle + r.normal() * spread)
        cx, cy, q = r.uniform(0, N), r.uniform(0, N), int(np.ceil(l / 2 + w))
        yy, xx = np.mgrid[-q:q + 1, -q:q + 1].astype(float)
        u, v = xx * np.cos(a) + yy * np.sin(a), -xx * np.sin(a) + yy * np.cos(a)
        v = v + (u / l) ** 2 * w * r.uniform(-1.2, 1.2)
        hair = np.interp(v, np.linspace(-w, w, 24), r.normal(size=24)) * bristle
        m = step(l / 2 - np.abs(u) + hair * w * .8, 0, w * .9) * step(w / 2 - np.abs(v), 0, w * .22) * r.uniform(.35, .9)
        t = r.random() + hair * .12
        yi, xi = (int(cy) + np.arange(-q, q + 1)) % N, (int(cx) + np.arange(-q, q + 1)) % N
        out[np.ix_(yi, xi)] = out[np.ix_(yi, xi)] * (1 - m) + t * m
    return out
def scratches(seed, n, long, angle=0., spread=90., wide=1.1):
    """Fine lines, each strongest in its middle."""
    r, out = rng(seed), np.zeros((N, N))
    for _ in range(n):
        l, a, c = long * r.uniform(.3, 1.6), np.radians(angle + r.uniform(-1, 1) * spread), r.uniform(0, N, 2)
        bend, power, m = r.normal() * .12, r.uniform(.3, 1), int(l * 1.6)
        t = np.linspace(-.5, .5, max(m, 4))
        x, y = c[0] + np.cos(a) * t * l - np.sin(a) * bend * l * t * t, c[1] + np.sin(a) * t * l + np.cos(a) * bend * l * t * t
        np.maximum.at(out, (np.round(y).astype(int) % N, np.round(x).astype(int) % N), power * (1 - (2 * np.abs(t)) ** 2))
    return np.clip(blur(out, wide) * 2.6 * wide, 0, 1)


# ---- the materials: relief 0..1, tone and roughness round .5
def weave():
    k, n = 16, N // 16
    r = rng(1)
    gx, gy = X + noise(3, 5) * 1.6, Y + noise(4, 5) * 1.6
    ix, iy = np.floor(gx / k).astype(int) % n, np.floor(gy / k).astype(int) % n
    u, v = gx / k % 1 - .5, gy / k % 1 - .5
    over = (ix + iy) % 2 == 0
    fat = 1 + .16 * noise(5, 9, ax=1, ay=6)
    warp, weft = np.cos(np.clip(u / .5 / fat, -1, 1) * np.pi / 2) ** .6, np.cos(np.clip(v / .5 / fat, -1, 1) * np.pi / 2) ** .6
    bow_a, bow_b = np.cos(v * np.pi), np.cos(u * np.pi)
    up, across = warp * (.45 + .55 * bow_a), weft * (.45 + .55 * bow_b)
    h = np.where(over, np.maximum(up, across * .42), np.maximum(across, up * .42))
    ta, tb = r.normal(size=n)[ix], r.normal(size=n)[iy]
    fibre = np.where(over, noise(6, 90, .4, 1, 5), noise(7, 90, .4, 5, 1))
    soft = strokes(8, 260, 150, 44, 90, 16)
    t = .5 + (h - .6) * .5 + np.where(over, ta, tb) * .045 + (soft - .5) * .34 + fibre * .03
    return h + fibre * .03, t, .5 + (.6 - h) * .3 + (soft - .5) * .2
def brocade():
    # a pointed net of leaves with a palmette in every field, in satin on a ribbed ground
    p, q = N / 2, N / 2
    def field(ox, oy):
        x, y = ((X - ox) / p + .5) % 1 - .5, ((Y - oy) / q + .5) % 1 - .5
        d = 9. + np.zeros_like(X)
        x = np.abs(x)
        for k, (a, ln, w) in enumerate([(-90, .3, .055), (-58, .27, .05), (-26, .23, .046), (8, .19, .042), (44, .15, .036)]):   # the petals of the palmette
            c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
            yy = y - .06
            u, v = x * c + yy * s, -x * s + yy * c
            v = v + .55 * (u - ln / 2) ** 2 * (1 if k else 0)
            t = np.clip(u / ln, 0, 1)
            d = np.minimum(d, np.hypot(u - t * ln, v) - w * np.sin(np.pi * np.clip(t * .86 + .08, 0, 1)) ** .8)
        d = np.minimum(d, np.hypot(x, y - .105) - .03)
        for yy, w in ((.2, .02), (.255, .014)):
            d = np.minimum(d, np.hypot(x, y - yy) - w)
        d = np.minimum(d, np.abs(np.hypot(x - .1, y - .165) - .06) - .011 + .02 * step(-(x - .1), -.02, .06))   # two curls
        return d
    d = np.minimum(field(p / 2, q / 2), np.minimum(field(0, 0), np.minimum(field(p / 2, 0) * 0 + 9, 9)))
    x, y = X / p * 2 * np.pi, Y / q * 2 * np.pi
    net = np.abs(np.cos(x / 1) * .5 + np.cos(y) * .5) / 2.2
    net = np.abs(np.abs(((X / p) % 1 - .5) * 2) - (.5 + .5 * np.cos(((Y / q) % 1) * 2 * np.pi) * .92)) * .22
    d = np.minimum(d, net - .02 + .008 * np.cos(Y / q * 2 * np.pi * 9))
    m = step(d, .006, -.006)
    line = step(np.abs(d) - .004, .009, 0)
    satin, rib = np.sin(Y * 2 * np.pi / 4 + np.sin(X * np.pi / 8)) * .5 + .5, np.sin(X * 2 * np.pi / 8) * .5 + .5
    soft = strokes(18, 240, 150, 46, 90, 14)
    puff = blur(m, 5) * m
    h = puff * .75 + m * .1 + satin * m * .1 + rib * (1 - m) * .1
    t = .5 + m * .2 - .1 - line * .2 + (satin - .5) * .05 * m + (rib - .5) * .07 * (1 - m) + (soft - .5) * .28 + puff * .06
    return h, t, .62 - m * .3 + (soft - .5) * .15
def leather():
    f1, f2, i, _, _ = cells(21, 38, wob=.22, wf=9)
    e = step(f2 - f1, .02, .42)
    b1, b2, _, _, _ = cells(22, 5, wob=.16, wf=4)
    fold = step(b2 - b1, .0, .055) * .75 + .25 * step(noise(23, 7, .5, 1, 2), -1.2, .2)
    worn = step(noise(24, 4) + noise(25, 11) * .5, .5, 1.9)
    soft = strokes(26, 300, 110, 40, 60, 60)
    h = e * .5 * (1 - worn * .6) + fold * .5 + i * .06
    t = .5 + (e - .75) * .24 + (fold - .85) * .55 + worn * .2 + (soft - .5) * .3 + (i - .5) * .06
    return h, t, .5 + worn * .18 - (e - .7) * .2 + (1 - fold) * .3 + (soft - .5) * .15
def scales():
    # rows that lie over each other like tiles on a roof, tips down
    nx, ny = 14, 20
    r = rng(31)
    gx, gy = X / N * nx + noise(32, 3) * .1, Y / N * ny + noise(33, 3) * .1
    best, tone, rim = np.full((N, N), 0.), np.zeros((N, N)), np.zeros((N, N))
    tones = r.normal(size=(ny, nx))
    row = np.floor(gy).astype(int)
    for k in (0, 1, 2):                                                   # upper rows lie on top of the lower ones
        j = row - k
        off = (j % 2) * .5
        ix = np.floor(gx - off).astype(int)
        u, v = (gx - off) - ix - .5, gy - j                                  # v: 0 at the root, about 2 at the tip
        edge = 1.84 - .98 * np.abs(u * 2) ** 2.2
        inside = v < edge
        d = np.clip((edge - v) / .5, 0, 1)
        hh = .12 + .88 * (1 - (1 - np.clip(d * 1.3, 0, 1)) ** 2.4) * (.62 + .38 * np.cos(u * np.pi)) * (.2 + .8 * step(v, .35, 1.35))
        keel = step(np.abs(u), .08, 0) * .1 * step(v, .7, 1.2)
        best = np.where(inside, hh + keel, best)
        tone = np.where(inside, tones[j % ny, ix % nx], tone)
        rim = np.where(inside, step(edge - v, .3, .06), rim)
        
    soft = strokes(34, 200, 120, 60, 90, 40)
    dark = step(noise(35, 5) + noise(36, 14) * .4, .3, 1.6)
    h = best
    t = .5 + (best - .6) * .55 + tone * .05 + rim * .12 - dark * .1 + (soft - .5) * .22
    return h, t, .5 - (best - .6) * .25 + dark * .1
def hide():
    f1, f2, i, _, _ = cells(41, 11, 8, wob=.2, wf=6)
    big = step(f2 - f1, .0, .3)
    g1, g2, k, _, _ = cells(42, 40, 34, wob=.25, wf=12)
    fine = step(g2 - g1, .02, .4)
    folds = 1 - step(np.abs(noise(43, 5, .4, .6, 1.6)), .0, .22)
    spot = step(noise(44, 6) + noise(45, 17) * .35, .7, 1.3)
    soft = strokes(46, 260, 110, 50, 20, 60)
    h = big * .5 + fine * .22 - folds * .3 + k * .05
    t = .5 + (big - .8) * .42 + (fine - .75) * .16 - folds * .16 - spot * .16 + (soft - .5) * .34 + (i - .5) * .1
    return h, t, .5 + (1 - big) * .2 + spot * .08 + (soft - .5) * .2
def hammered():
    f1, f2, i, dx, dy = cells(51, 13, wob=.05, wf=5, jitter=.95)
    g1, g2, k, _, _ = cells(52, 24, jitter=.95)
    dent = np.clip(f1 / .75, 0, 1) ** 2
    edge = step(f2 - f1, .22, 0)
    s = scratches(53, 90, 120, 25, 70, .9)
    dirt = step(noise(54, 4) + noise(55, 13) * .5 + edge * .5, .5, 1.9)
    soft = strokes(56, 240, 100, 46, 45, 60)
    h = dent * .75 + np.clip(g1 / .8, 0, 1) ** 2 * .2 - s * .08
    t = .5 + (i - .5) * .16 - edge * .1 + s * .2 - dirt * .24 + (soft - .5) * .3 + (k - .5) * .05
    return h, t, .46 + dirt * .4 + (soft - .5) * .3 - s * .2 + (i - .5) * .12
def brushed():
    line = noise(61, 70, .8, 14, .7) * .55 + noise(62, 30, .6, 20, .7) * .45
    s = scratches(63, 130, 170, 0, 9, .8) * .8 + scratches(64, 36, 90, 20, 80, .9)
    smear = strokes(65, 200, 170, 34, 0, 8)
    dirt = step(noise(66, 4, .5, 2, 1), .5, 1.8)
    h = .5 + line * .1 - s * .16
    t = .5 + line * .045 + s * .22 + (smear - .5) * .3 - dirt * .14
    return h, t, .5 + (smear - .5) * .5 + line * .06 - s * .25 + dirt * .22
def bone():
    grain = noise(71, 22, .6, 1, 6)
    r1, r2, _, _, _ = cells(72, 44, 18, wob=.2, wf=9)
    where = step(noise(73, 6), .1, 1.2)
    pore = step(r1, .24, .1) * where
    c1, c2, i, _, _ = cells(74, 4, 3, wob=.13, wf=7)
    crack = step(c2 - c1, .018, .002) * step(noise(75, 5), -.6, .5)
    stain = step(noise(76, 4, .5, 1, 1.8) + noise(77, 12) * .4, .1, 1.7)
    soft = strokes(78, 280, 150, 30, 90, 10)
    h = .6 + grain * .06 - pore * .4 - blur(crack, 1) * .5 + (soft - .5) * .15
    t = .55 + grain * .035 - pore * .2 - crack * .3 - stain * .24 + (soft - .5) * .36
    return h, t, .5 + stain * .25 + pore * .3 + grain * .04 + (soft - .5) * .2
def stone():
    f1, f2, i, dx, dy = cells(81, 8, wob=.12, wf=6)
    ang = i * 40
    facet = dx * np.cos(ang) + dy * np.sin(ang)
    g1, g2, k, gx, gy = cells(82, 26, wob=.1, wf=10)
    small = gx * np.cos(k * 40) + gy * np.sin(k * 40)
    c1, c2, _, _, _ = cells(83, 4, wob=.2, wf=8)
    crack = step(c2 - c1, .03, .004) * step(noise(84, 4), -.5, .4)
    grit = noise(85, 90, .5)
    soft = strokes(86, 300, 90, 40, 30, 90)
    moss = step(noise(87, 5) + noise(88, 15) * .5, .4, 1.6)
    h = .55 + facet * .36 + small * .13 - blur(crack, 1.4) * .5 + grit * .02
    t = .5 + facet * .3 + (i - .5) * .16 + small * .12 - crack * .34 + (soft - .5) * .32 + grit * .025 - moss * .12
    return h, t, .5 + grit * .05 + moss * .1 + (soft - .5) * .1
def lacquer():
    soft = strokes(91, 340, 190, 40, 75, 14, .9)
    fine = strokes(92, 700, 110, 9, 75, 10, .9)
    c1, c2, i, _, _ = cells(93, 9, wob=.12, wf=6)
    craze = step(c2 - c1, .02, .003) * step(noise(94, 4), .2, 1.1)
    chip1 = step(noise(95, 22, .4) + noise(96, 5) * .8, 2.35, 2.6)
    s = scratches(97, 50, 100, 40, 70, .8)
    h = .5 + (soft - .5) * .14 + (fine - .5) * .16 - craze * .16 - blur(chip1, .8) * .3
    t = .5 + (soft - .5) * .36 + (fine - .5) * .16 - craze * .16 + chip1 * .2 + s * .1
    return h, t, .5 + (soft - .5) * .3 + (fine - .5) * .3 + chip1 * .4 + craze * .2 + s * .1
def skin():
    p1, p2, _, _, _ = cells(101, 52, wob=.2, wf=14)
    pore = step(p1, .3, .05)
    m1, m2, _, _, _ = cells(102, 24, wob=.3, wf=12)
    net = step(m2 - m1, .0, .22)
    mot = noise(103, 6) * .6 + noise(104, 15) * .4
    soft = strokes(105, 360, 80, 44, 60, 90)
    h = .6 - pore * .2 + net * .22 + mot * .05
    t = .5 - pore * .06 + (net - .8) * .12 + mot * .07 + (soft - .5) * .34
    return h, t, .5 + (net - .8) * -.25 + mot * .06 + (soft - .5) * .25
def hair():
    bend = noise(111, 3, .4, 1, 2.5) * 9
    a = noise(112, 60, .8, 1, 26)
    b = noise(113, 18, .5, 1, 16)
    a, b = at(a, X + bend, Y), at(b, X + bend, Y)
    lock = norm(b) ** .8
    soft = strokes(114, 260, 200, 22, 90, 5)
    h = lock * .7 + norm(a) * .3
    t = .5 + (lock - .5) * .42 + (norm(a) - .5) * .3 + (soft - .5) * .22
    return h, t, .5 - (lock - .5) * .2 + (norm(a) - .5) * .2
def bark():
    wx, wy = noise(121, 4, .5, 1, 1.4) * .2, noise(122, 5) * .1
    bend = noise(123, 3) * 12
    r1 = np.abs(at(noise(124, 11, .45, 1, 5), X + bend, Y))
    ridge = step(r1, .04, .7)
    r2 = np.abs(at(noise(125, 26, .45, 1, 4), X + bend, Y))
    fine = step(r2, .03, .8)
    c1, c2, i, _, _ = cells(126, 9, 5, wob=.1, wf=6)
    split = step(c2 - c1, .05, .01) * step(noise(127, 5), .0, .8)
    soft = strokes(128, 320, 130, 30, 90, 10)
    moss = step(noise(129, 4) + noise(130, 16) * .5, .5, 1.7)
    h = ridge * .62 + fine * .24 - split * .2
    t = .42 + (ridge - .5) * .46 + (fine - .5) * .16 - split * .16 + (soft - .5) * .3 + moss * .08
    return h, t, .55 + (1 - ridge) * .2 + (soft - .5) * .15
def veins():
    a1, a2, i, _, _ = cells(131, 4, 3, wob=.16, wf=5)
    b1, b2, k, _, _ = cells(132, 12, 9, wob=.18, wf=8)
    c1, c2, q, _, _ = cells(133, 34, 28, wob=.18, wf=14)
    va, vb, vc = step(a2 - a1, .07, .005), step(b2 - b1, .09, .01), step(c2 - c1, .16, .02)
    puff = step(b2 - b1, 0, .5)
    soft = strokes(134, 300, 120, 44, 80, 40)
    h = puff * .3 + va * .5 + vb * .25 + vc * .07
    t = .5 + va * .2 + vb * .12 + vc * .03 + (puff - .6) * -.14 + (soft - .5) * .34 + (k - .5) * .07
    return h, t, .5 - (puff - .5) * .2 + (soft - .5) * .2
def crystal():
    f1, f2, i, dx, dy = cells(141, 6, wob=.0, jitter=.95)
    plane = dx * np.cos(i * 50) + dy * np.sin(i * 50)
    g1, g2, k, gx, gy = cells(142, 15, jitter=.95)
    p2 = gx * np.cos(k * 50) + gy * np.sin(k * 50)
    edge = step(f2 - f1, .05, .0)
    veil = step(np.abs(noise(143, 4) + noise(144, 10) * .3), .35, .0)
    star = step(noise(145, 80, .3), 3.2, 3.8)
    soft = strokes(146, 200, 130, 40, 60, 40)
    h = .5 + plane * .5 + p2 * .1
    t = .45 + plane * .5 + (i - .5) * .28 + p2 * .16 + edge * .2 + veil * .16 + star * .3 + (soft - .5) * .16
    return h, t, .45 + veil * .2 + edge * .2 + (k - .5) * .2
def fur():
    r, h, t = rng(151), np.zeros((N, N)), np.full((N, N), .5)
    # tufts from top to bottom, each lying over the one before: the lower tufts come first
    n = 2600
    ys = np.sort(r.uniform(0, N, n))[::-1]
    for wrap in (0,):
        for y0 in ys:
            x0, l, w, lean, tone = r.uniform(0, N), r.uniform(38, 74), r.uniform(5, 10), r.normal() * .22, r.normal() * .13
            q = int(l + 4)
            yy, xx = np.mgrid[0:q, -q // 2:q // 2 + 1].astype(float)
            s = yy / l
            c = xx - lean * yy - np.sin(s * 3) * lean * 8
            wide = w * np.clip(np.sin(np.pi * np.clip(s * .8 + .16, 0, 1)), 0, 1) * step(s, 1.0, .82)
            m = step(wide - np.abs(c), 0, 1.6)
            body = (1 - (np.abs(c) / np.maximum(wide, .5)) ** 2).clip(0, 1)
            fine = np.sin(c * 2.1 + r.uniform(0, 6)) * .5 + .5
            hh = .25 + .5 * s * body + .16 * fine * body
            tt = .34 + .34 * s + tone + .1 * (body - .5) + .07 * (fine - .5)
            yi, xi = (int(y0) + np.arange(q)) % N, (int(x0) + np.arange(-q // 2, q // 2 + 1)) % N
            g = np.ix_(yi, xi)
            h[g], t[g] = h[g] * (1 - m) + hh * m, t[g] * (1 - m) + tt * m
    soft = strokes(152, 200, 110, 60, 90, 30)
    return h, t + (soft - .5) * .22, .55 - (h - .4) * .2


if __name__ == '__main__':
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    keep, only = os.path.join(root, 'build', 'det'), opt.get('only', '').split(',') if opt.get('only') else NAMES
    os.makedirs(keep, exist_ok=True)
    for name in only:
        h, t, r = globals()[name]()
        h = norm(blur(h, .55))                                                      # a trace softer: slopes without steps
        t = np.clip(t - t.mean() + .5, .02, .98)
        r = np.clip(r - r.mean() + .5, .02, .98)
        np.save(os.path.join(keep, name + '.npy'), np.stack([h, t, r]).astype(np.float32))
        if opt.get('show'):
            gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0)
            lit = np.clip(.62 - gx * 2.4 - gy * 2.4, 0, 1.4)[..., None] * np.array([.75, .5, .32]) * (2 * t[..., None]) ** 1.1
            spec = np.clip(.55 - gx * 3 - gy * 3, 0, 1)[..., None] ** 6 * (1 - r[..., None])
            pic = np.concatenate([np.clip(lit + spec, 0, 1) ** .8, np.repeat(h[..., None], 3, 2), np.repeat(t[..., None], 3, 2), np.repeat(r[..., None], 3, 2)], 1)
            Image.fromarray((np.clip(pic, 0, 1) * 255).astype(np.uint8)).save(os.path.join(keep, name + '.png'))
        print(name, flush=True)
    if all(os.path.exists(os.path.join(keep, n + '.npy')) for n in NAMES):
        out = os.path.join(root, 'assets', 'surface')
        os.makedirs(out, exist_ok=True)
        l = [np.load(os.path.join(keep, n + '.npy')) for n in NAMES]
        sheet = np.concatenate([np.concatenate([np.concatenate([l[r * 4 + c][k] for c in range(4)], 1) for r in range(4)], 0) for k in range(3)], 0)
        im = Image.fromarray((sheet * 255 + .5).astype(np.uint8))
        for size, q in ((512, int(opt.get('q', 78))), (256, 84)):
            a = im
            if size != N:                                                          # each tile by itself, so that nothing leaks over its border
                a = Image.new('L', (4 * size, 12 * size))
                for i in range(48):
                    x, y = i % 4, i // 4
                    big = Image.fromarray(np.tile(np.asarray(im)[y * N:y * N + N, x * N:x * N + N], (2, 2))).resize((size * 2, size * 2), Image.LANCZOS)
                    big = Image.fromarray(np.roll(np.asarray(big), (-size // 2, -size // 2), (0, 1))[:size, :size]); big = Image.fromarray(np.roll(np.asarray(big), (size // 2, size // 2), (0, 1)))
                    a.paste(big, (x * size, y * size))
            f = os.path.join(out, f'detail_{size}.webp')
            a.convert('RGB').save(f, quality=q, method=6)
            print(f, os.path.getsize(f) // 1000, 'kB')
