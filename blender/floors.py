"""What makes a floor a place and not a board: an emblem of the deck in the middle, and the marks of wear and light around it.

Both are drawn with numpy over the finished picture of the stones, as a factor for every point (red, green, blue around 1),
so joints and cracks stay visible through them. ground.py calls paint(); axes: x right, y away from the player, in metres.
Everything stays large, soft and near 1: monsters of any colour have to stand out on it, and nothing may look like a slot for a card.

  /opt/blender-venv/bin/python blender/floors.py <name...>   paints again on the last picture of ground.py and puts it into assets/grounds/<name>/ground.glb
"""
import math
import os
import random
import subprocess
import sys

import numpy as np

T = 2 * math.pi
AA = 0.022
mix = lambda a, b, t: a + (b - a) * t


def ease(x, a=0.0, b=1.0):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def noise(x, y, k, seed=0):
    """Smooth value noise, -1..1, k: how many lumps a metre."""
    tab = np.random.RandomState(seed).rand(4096).astype(np.float32); x, y = x * k + 37.2, y * k + 91.7; i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    h = lambda a, b: tab[((i + a) * 73856093 ^ (j + b) * 19349663) & 4095]; return mix(mix(h(0, 0), h(1, 0), f), mix(h(0, 1), h(1, 1), f), g) * 2 - 1


def fbm(x, y, k, seed=0, n=5): return sum(0.5 ** (i + 1) * noise(*turned(x, y, 0.6 + 1.1 * i), k * 2 ** i, seed + i) for i in range(n))  # every octave turned, or the grid shows


# ---- shapes as distances: negative inside
def disc(x, y, r, u=0.0, v=0.0): return np.hypot(x - u, y - v) - r
def ring(x, y, r, w, u=0.0, v=0.0): return np.abs(np.hypot(x - u, y - v) - r) - w
def turned(x, y, a): c, s = math.cos(a), math.sin(a); return x * c + y * s, y * c - x * s
def lens(x, y, long, wide): R = (long * long + wide * wide) / (2 * wide); return np.maximum(disc(x, y, R, 0, R - wide), disc(x, y, R, 0, wide - R))  # pointed at both ends, along x
def line(x, y, a, b, w, w1=None):
    """A stroke from a to b, w wide at a and w1 at b."""
    ax, ay, bx, by = *a, *b; t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); return np.hypot(x - mix(ax, bx, t), y - mix(ay, by, t)) - mix(w, w if w1 is None else w1, t)
def poly(x, y, P):
    P = np.asarray(P, float); d = np.full(x.shape, 1e9); s = np.ones(x.shape)
    for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
        ex, ey, wx, wy = bx - ax, by - ay, x - ax, y - ay; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c = np.stack([y >= ay, y < by, ex * wy > ey * wx]); s = np.where(c.all(0) | (~c).all(0), -s, s)
    return s * np.sqrt(d)
def star(x, y, n, r, q, turn=T / 4): return poly(x, y, [((r if i % 2 == 0 else q) * math.cos(turn + i * T / n / 2), (r if i % 2 == 0 else q) * math.sin(turn + i * T / n / 2)) for i in range(n * 2)])
def round_(x, y, n, f, turn=T / 4):
    """f(x, y) n times round the middle, its x pointing outwards."""
    return np.minimum.reduce([f(*turned(x, y, turn + i * T / n)) for i in range(n)])


def emblem(name, x, y):
    """The deck's sign inside a circle of two metres: how much of the inlay lies on each point."""
    U, C = lambda *a: np.minimum.reduce(a), lambda a, b: np.maximum(a, -b)  # together, and cut out
    if name == 'dragon':  # an eye with a slit, in a ring of scales
        eye = lens(x, y, 1.62, 0.86); d = U(C(eye, disc(x, y, 0.66)), C(disc(x, y, 0.56), lens(y, x, 0.5, 0.13)), round_(x, y, 14, lambda u, v: poly(u, v, [(1.74, -0.33), (2.02, 0), (1.74, 0.33), (1.66, 0)])))
    elif name == 'magician':  # a star of seven points drawn in one line, a moon in it
        p = [(1.86 * math.cos(T / 4 + i * 3 * T / 7), 1.86 * math.sin(T / 4 + i * 3 * T / 7)) for i in range(7)]; d = U(*[line(x, y, p[i], p[(i + 1) % 7], 0.034) for i in range(7)], C(disc(x, y, 0.36), disc(x, y, 0.33, 0.15, 0.08)), round_(x, y, 7, lambda u, v: disc(u, v, 0.09, 1.86)), ring(x, y, 1.86, 0.014))
    elif name == 'shadow':  # a thin moon that holds a blossom
        u, v = x - 0.42, y - 0.22; d = U(C(disc(x, y, 1.86), disc(x, y, 1.62, 0.44, 0.24)), C(round_(u, v, 5, lambda a, b: C(np.maximum(lens(a - 0.52, b, 0.52, 0.3), a - 0.94), disc(a, b, 0.09, 1.0))), disc(u, v, 0.16)), disc(u, v, 0.09))
    elif name == 'myth':  # the sun
        d = U(C(disc(x, y, 0.72), ring(x, y, 0.56, 0.03)), round_(x, y, 8, lambda u, v: poly(u, v, [(0.86, -0.2), (1.94, 0), (0.86, 0.2)])), round_(x, y, 8, lambda u, v: poly(u, v, [(0.86, -0.1), (1.5, 0), (0.86, 0.1)]), T / 4 + T / 16)); d = C(d, disc(x, y, 0.2))
    elif name == 'undead':  # the rose window
        d = U(round_(x, y, 8, lambda u, v: ring(u, v, 0.4, 0.045, 1.38)), round_(x, y, 8, lambda u, v: disc(u, v, 0.09, 1.9), T / 16), round_(x, y, 8, lambda u, v: line(u, v, (0.52, 0), (0.95, 0), 0.05)), ring(x, y, 0.5, 0.05), round_(x, y, 8, lambda u, v: lens(u - 0.26, v, 0.2, 0.075)))
    elif name == 'fish':  # eight waves chase each other round a sea star
        d = U(round_(x, y, 8, lambda u, v: C(disc(u, v, 0.66, 1.26, 0.1), disc(u, v, 0.62, 1.12, 0.32))), star(x, y, 5, 0.56, 0.24))
    elif name == 'garden':  # a flower in two layers
        d = U(round_(x, y, 8, lambda u, v: C(lens(u - 1.12, v, 0.8, 0.27), line(u, v, (0.5, 0), (1.55, 0), 0.02))), round_(x, y, 8, lambda u, v: np.abs(lens(u - 1.2, v, 0.72, 0.2)) - 0.018, T / 4 + T / 16), C(disc(x, y, 0.27), disc(x, y, 0.13)))
    elif name == 'dino':  # the track of a hunter
        toe = lambda a, l, w: (lambda u, v: U(line(u, v, (0.35, 0), (l * 0.72, 0), w, w * 0.62), poly(u, v, [(l * 0.86, -0.11), (l * 1.16, 0), (l * 0.86, 0.11)])))(*turned(x, y + 0.75, a)); d = U(toe(T / 4, 2.1, 0.27), toe(T / 4 + 0.66, 1.75, 0.23), toe(T / 4 - 0.66, 1.75, 0.23), disc(x, y, 0.36, 0, -1.02))
    elif name == 'tech':  # a hexagon with three arms and their nodes
        six = lambda r, w: np.abs(poly(x, y, [(r * math.cos(i * T / 6 + T / 12), r * math.sin(i * T / 6 + T / 12)) for i in range(6)])) - w; d = U(six(1.72, 0.05), C(six(0.6, 0.6), six(0.3, 0.3)), round_(x, y, 3, lambda u, v: U(line(u, v, (0.6, 0), (1.18, 0), 0.05), ring(u, v, 0.14, 0.045, 1.32), line(u, v, (0.95, 0.32), (1.25, 0.62), 0.03), line(u, v, (0.95, -0.32), (1.25, -0.62), 0.03))))
    elif name == 'sports':  # the ball
        d = np.maximum(U(ring(x, y, 1.84, 0.055), np.abs(x) - 0.04, np.abs(y) - 0.04, ring(x, y, 1.72, 0.04, 2.42), ring(x, y, 1.72, 0.04, -2.42)), disc(x, y, 1.89))
    elif name == 'candy':  # a sweet with turning stripes
        r, a = np.hypot(x, y), np.arctan2(y, x); d = C(np.maximum(-np.sin(7 * (a + 0.72 * r)) * np.maximum(r, 0.05) / 7, r - 1.8), disc(x, y, 0.2)); d = U(d, ring(x, y, 1.92, 0.035), disc(x, y, 0.12))
    elif name == 'clockwork':  # a wheel, and two hands on it
        r, a = np.hypot(x, y), np.arctan2(y, x); d = U(C(r - (1.68 + 0.2 * ease(np.cos(a * 16), -0.25, 0.25)), disc(x, y, 1.4)), round_(x, y, 6, lambda u, v: line(u, v, (0.3, 0), (1.45, 0), 0.075, 0.05), T / 12), C(disc(x, y, 0.36), disc(x, y, 0.2))); hand = U(line(x, y, (0, 0), (0.62, 0.62), 0.07, 0.03), line(x, y, (0, 0), (-0.42, 1.12), 0.05, 0.02)); d = U(C(d, hand - 0.06), hand)
    elif name == 'arcade':  # a jewel of blocks
        g = ['.....#.....', '....###....', '...#.#.#...', '..##.#.##..', '.##.###.##.', '#####.#####', '.##.###.##.', '..##.#.##..', '...#.#.#...', '....###....', '.....#.....']; k = 0.335; i, j = np.floor(x / k + 5.5).astype(int), np.floor(y / k + 5.5).astype(int); on = np.array([[c == '#' for c in row] for row in g]); d = np.where((i >= 0) & (i < 11) & (j >= 0) & (j < 11) & on[np.clip(j, 0, 10), np.clip(i, 0, 10)], np.maximum(np.abs(x / k + 5.5 - i - 0.5), np.abs(y / k + 5.5 - j - 0.5)) * k - k * 0.46, 1)
    else: d = U(C(star(x, y, 4, 1.92, 0.36), disc(x, y, 0.2)), C(star(x, y, 4, 1.24, 0.42, T / 8), star(x, y, 4, 2.02, 0.44)))  # arena: the rose of the winds
    return 1 - ease(d, -AA, AA)


# ---- wear and light
def strokes(x, y, m, spots, k):
    """Long shallow marks: (x, y, direction, length, width, bend). k: the factor in their middle."""
    for u, v, a, l, w, bend in spots:
        i = (np.abs(x[0] - u) < l + 0.5).nonzero()[0]; j = (np.abs(y[:, 0] - v) < l + 0.5).nonzero()[0]
        if len(i) < 2 or len(j) < 2: continue
        q = np.s_[j[0]:j[-1] + 1, i[0]:i[-1] + 1]; p, s = turned(x[q] - u, y[q] - v, a); s = s - bend * p * p / l + 0.035 * noise(x[q], y[q], 3, 7); f = ease(1 - np.abs(p) / l, 0, 0.6); h = np.maximum(w * f, 0.012); m[q] *= (mix(1, k, (1 - ease(np.abs(s), 0.2 * h, h)) * f) + 0.14 * f * np.exp(-((s - 1.25 * h) / (0.5 * h)) ** 2))[..., None]  # a groove, and light on its far lip


def claws(rnd, n, r0=3.2, r1=11, three=3, long=(0.7, 1.5)):
    out = []
    for _ in range(n):
        a, r, d, l, b = rnd.uniform(0, T), rnd.uniform(r0, r1), rnd.uniform(0, T), rnd.uniform(*long), rnd.uniform(-0.25, 0.25)
        for i in range(three): k = (i - (three - 1) / 2) * 0.3; out.append((r * math.cos(a) - math.sin(d) * k, r * 0.8 * math.sin(a) + math.cos(d) * k, d + k * 0.12, l * (1 - 0.25 * abs(k)), 0.09, b))
    return out


def wear(name, x, y):
    rnd = random.Random(name)
    r = np.hypot(x, y * 1.08); one = np.ones(x.shape + (3,), np.float32); tint = lambda c, a: mix(1.0, np.array(c, np.float32), np.clip(a, 0, 1)[..., None]); patch = lambda k, seed, a, b: ease(fbm(x, y, k, seed), a, b)
    m = one * (1 + 0.16 * np.exp(-(r / 6.5) ** 2) - 0.2 * ease(r, 9, 15.5) + 0.16 * fbm(x, y, 0.16, 5, 3))[..., None]  # polished where the fights are, darker towards the rim
    rim = ease(r, 6.5, 13)
    if name in ('arena', 'dino'): m *= tint((1.42, 1.2, 0.92) if name == 'arena' else (1.36, 1.2, 0.98), 0.8 * patch(0.2, 11, -0.02, 0.4) * (0.35 + 0.65 * rim)); strokes(x, y, m, claws(rnd, 9), 0.66)  # blown sand and old claw marks
    if name == 'dino':  # shells of stone in the rock
        for u, v, k in ((-8.6, 3.4, 1.7), (8.9, -4.0, 2.0), (5.6, 8.2, 1.2), (-6.4, -8.4, 1.3)):
            q, a = np.hypot(x - u, y - v) / k, np.arctan2(y - v, x - u); t = (np.log(np.maximum(q, 0.03)) / 0.3 - a / T) % 1; m *= (1 + (0.26 * np.sin(t * math.pi) ** 0.7 - 0.3 * (np.minimum(t, 1 - t) < 0.07) - 0.12 * (np.sin(a * 34 + q * 9) > 0.55)) * (1 - ease(q, 0.9, 1.0)))[..., None]
    if name == 'dragon':  # soot of old fire, claws
        soot = np.maximum.reduce([np.exp(-1.4 * (np.hypot(x - u, (y - v) * 1.2) / k) ** 2) for u, v, k in ((-7.4, 1.4, 3.4), (5.4, 6.2, 2.8), (8.2, -4.4, 3.4), (-3.6, -7.2, 2.8))]); m *= (1 - 0.44 * ease(soot * (0.75 + 0.9 * fbm(x, y, 0.55, 15)), 0.12, 0.7))[..., None]
        strokes(x, y, m, claws(rnd, 12, long=(0.9, 2.0)), 0.6)
    if name == 'myth':  # the way of the processions, sunlight between columns
        way = 1 - ease(np.abs(x + 0.5 * noise(x, y, 0.3, 3)), 1.6, 3.6); s = x * 0.55 + y * 0.83; m *= tint((1.12, 1.09, 1.03), way); m *= tint((1.16, 1.09, 0.95), 0.8 * ease(np.sin(s * 1.05 + 0.4), 0.0, 0.8) * (1 - ease(np.abs(x - 3 + y * 0.35), 5, 11)))
    if name == 'undead':  # moonlight through the rose window lies on the stones, moss at the edges
        u, v = turned(x + 1.2, y - 0.8, -0.5); u = u / 1.5; q, a = np.hypot(u, v), np.arctan2(v, u) + 0.2; bar = lambda d, w: ease(np.abs(d), w * 0.4, w * 1.6); petal = 4.2 + 0.7 * np.abs(np.cos(a * 4)); glass = (1 - ease(q, 5.6, 6.4)) * np.minimum.reduce([bar(np.sin(a * 4) * np.maximum(q, 0.4) / 4, 0.12), bar(q - 1.5, 0.12), bar(q - petal, 0.13)]); m *= tint((1.24, 1.46, 1.38), 0.62 * glass); m *= tint((0.8, 1.12, 0.8), 0.9 * rim * patch(0.35, 21, 0.0, 0.3))
    if name == 'garden': m *= tint((0.76, 1.2, 0.66), 0.95 * (0.25 + 0.75 * rim) * patch(0.3, 31, 0.02, 0.32)); m *= tint((1.2, 1.16, 0.98), 0.9 * patch(0.42, 35, 0.02, 0.22) * (1 - rim))  # moss, and sun through leaves
    if name == 'fish':  # light that water throws on stone
        u, v = x + 0.9 * noise(x, y, 0.5, 41), y + 0.9 * noise(x, y, 0.5, 42); c = np.maximum(1 - np.abs(noise(u, v, 0.62, 43)) * 5, 0) + 0.7 * np.maximum(1 - np.abs(noise(u, v, 1.05, 44)) * 5, 0); m *= tint((1.2, 1.38, 1.42), 0.62 * ease(c, 0.0, 1.0) * (0.5 + 0.5 * rim)); m *= tint((0.7, 0.8, 0.84), 0.7 * rim * patch(0.25, 46, 0.0, 0.3))
    if name == 'magician':  # night in the stone: soft clouds, orbits, small stars
        m *= tint((1.2, 1.05, 1.42), 0.9 * patch(0.13, 51, -0.2, 0.42)); m *= tint((0.86, 1.0, 1.34), 0.8 * patch(0.16, 55, -0.1, 0.42)); lines = np.minimum.reduce([ring(x, y, q, 0.012) for q in (3.6, 5.9, 8.6)] + [disc(x, y, 0.13, q * math.cos(a), q * math.sin(a)) for q, a in ((3.6, 0.7), (5.9, 2.5), (8.6, -0.5), (5.9, -1.3), (8.6, 3.6))]); m *= tint((1.7, 1.5, 1.15), 0.8 * (1 - ease(lines, -AA, AA)))
        for _ in range(90): u, v, s = rnd.uniform(-12, 12), rnd.uniform(-11, 11), rnd.uniform(0.02, 0.05); i, j = np.abs(x[0] - u).argmin(), np.abs(y[:, 0] - v).argmin(); q = np.s_[max(0, j - 6):j + 7, max(0, i - 6):i + 7]; m[q] *= (1 + 1.2 * np.exp(-((x[q] - u) ** 2 + (y[q] - v) ** 2) / s ** 2))[..., None]
    if name == 'shadow':  # one broad fall of moonlight, damp stones, a few fallen petals
        s = x * 0.8 + y * 0.6; m *= tint((1.18, 1.24, 1.42), 0.9 * (1 - ease(np.abs(s + 0.6 + 0.6 * noise(x, y, 0.25, 61)), 2.0, 5.2))); m *= tint((0.78, 0.8, 0.9), 0.8 * patch(0.24, 63, 0.02, 0.3) * rim)
        for _ in range(70): a, q = rnd.uniform(0, T), 4 + 9 * rnd.random() ** 0.6; u, v, t = q * math.cos(a), q * 0.85 * math.sin(a), rnd.uniform(0, T); i, j = np.abs(x[0] - u).argmin(), np.abs(y[:, 0] - v).argmin(); p = np.s_[max(0, j - 14):j + 15, max(0, i - 14):i + 15]; X, Y = turned(x[p] - u, y[p] - v, t); m[p] *= tint((2.1, 1.35, 1.6), 0.7 * (1 - ease(lens(X, Y, 0.15, 0.07), -AA, AA)))
    if name == 'tech':  # a landing field: worn rings, skid marks
        six = np.abs(poly(x, y, [(math.cos(i * T / 6) * 10, math.sin(i * T / 6) * 10) for i in range(6)]) + 2.6); m *= tint((1.12, 1.2, 1.3), 0.9 * (1 - ease(six, 0.5, 0.62))); m *= tint((0.86, 0.88, 0.92), 0.8 * patch(0.3, 71, 0.05, 0.3)); strokes(x, y, m, claws(rnd, 7, three=2, long=(1.6, 3.4)), 0.74)
    if name == 'sports': strokes(x, y, m, claws(rnd, 22, 1.5, 11, 1, (0.4, 1.1)), 0.8); m *= tint((1.1, 1.06, 1.0), 0.9 * patch(0.25, 81, 0.0, 0.3))  # rubber on wood
    if name == 'candy':  # caramel run in fine threads, sugar dust
        n = fbm(x, y, 0.2, 91, 2); m *= tint((1.75, 1.32, 0.9), 0.5 * (1 - ease(np.abs(n - 0.06), 0.004, 0.014))); m *= tint((1.4, 1.32, 1.28), 0.7 * patch(0.4, 95, 0.12, 0.42))
    if name == 'clockwork':  # oil, and the shadow of the great wheel below
        a = np.arctan2(y, x); gear = np.abs(r - (7.3 + 0.42 * ease(np.cos(a * 22), -0.2, 0.2))) - 0.5; m *= tint((1.24, 1.13, 1.0), 0.7 * (1 - ease(gear, -0.06, 0.06))); m *= tint((0.7, 0.68, 0.68), 0.7 * patch(0.28, 101, 0.06, 0.36))
    if name == 'arcade': k = 0.6; i, j = np.floor(x / k) * k, np.floor(y / k) * k; m *= (1 + 0.34 * np.round(fbm(i, j, 0.17, 111, 3) * 7) / 7)[..., None]; m *= tint((0.9, 1.1, 1.3), 0.7 * (np.round(fbm(i + 40, j, 0.2, 115, 3) * 8) >= 2))  # large blocks of light
    return m


def paint(fl, name, half, metal, light=1.5):
    """fl: the picture of the floor, top row first, that reaches half metres to each side. metal: the colour of the ground's inlays (linear)."""
    px = len(fl); g = (np.arange(px) + 0.5) / px * 2 * half - half; x, y = np.meshgrid(g, -g); m = wear(name, x, y); i = np.nonzero(np.abs(g) < 2.7)[0]; q = np.s_[i[0]:i[-1] + 1, i[0]:i[-1] + 1]; X, Y = x[q], y[q]
    r = np.hypot(X, Y); c = np.maximum(emblem(name, X, Y), 1 - ease(np.abs(r - 2.24), 0.03 - AA, 0.03 + AA)) if name != 'sports' else emblem(name, X, Y); hue = np.asarray(metal, np.float32); hue = hue / max(float(hue @ (0.21, 0.72, 0.07)), 1e-3); hue = mix(1.0, np.clip(hue, 0.15, 2.4), 0.6)
    calm = (1 - ease(r, 2.36, 2.46))[..., None]; m[q] = mix(m[q], 1.06, calm * 0.75) * mix(1.0, hue * light, c[..., None] * 0.85)
    return fl * m.astype(np.float32)


if __name__ == '__main__':
    from PIL import Image
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    for name in sys.argv[1:]:
        z, to = np.load(os.path.join(root, 'build/grounds', name + '.npz')), os.path.join(root, 'build/grounds', name + '_floor.webp'); c = z['fl'].astype(np.float32); c = np.clip(c if z['places'] else paint(c, name, float(z['half']), z['metal']), 0, 1)
        Image.fromarray((np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255 + 0.5).astype(np.uint8)).save(to, quality=84, method=5); subprocess.run(['node', os.path.join(root, 'tools/ground.mjs'), os.path.join(root, 'assets/grounds', name, 'ground.glb'), to], check=True)
