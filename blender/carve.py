"""The calm finish of a battleground: a floor of large, softly rounded stones whose lines are carved and not coloured.

Blender only lights a flat sheet (soft shadows, lamps, light thrown back by the land: ground.py). Everything on it is a map of heights drawn here with numpy:
stones with round edges, the twenty places, the medallion, the grain of the material. That relief is then lit from the side of the sun, with shade in every joint,
short shadows of the edges and a soft gloss as the player's camera sees it. So it is free of noise, sharp, and painted again in seconds.

  /opt/blender-venv/bin/python blender/carve.py <name...>   paints again with the light of the last ground.py run and puts it into assets/grounds/<name>/ground.glb

A theme asks for it with G.floor(finish=dict(...)), see LOOK for the keys. Rules: one family of three tones, 5 to 10 % between light and dark in the middle, no accent on the floor.
Axes: x right, y away from the player, in metres; pictures have their top row first.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from floors import disc, ease, fbm, line, mix, noise, poly, turned  # noqa: E402

T = 2 * math.pi
PLACES = [(x, y, big) for ys, big in (((3.1, -3.1), True), ((6.7, -6.7), False)) for y in ys for x in (-6, -3, 0, 3, 6)]
CAMERA = (0, -25.8, 21.4)  # the player's seat
LOOK = dict(
    tones=('#3a302c', '#5a4a43', '#75625a'),  # dark, middle, light: neighbours
    stones='plates',      # plates: natural slabs with round corners; blocks: a bond of long blocks; grid, diamond, hex, rings; planks (lying) and staves (away from the player); none
    size=4.2, joint=0.05, round=0.32, step=0.05,  # metres: size of a stone, half width of a joint, width of its rounded edge, how high it stands above the joint
    grain='basalt',       # basalt, marble, sand, asphalt, wood, metal, glass, icing, grass or woven
    field=(10.75, 8.95, 2.3),  # the one calm slab under all places: half width, half depth, radius of its corners
    hush=0.0,             # how much of the shadows that fall on the middle is taken away (0 to 1)
    ink=(0.014, 0.5),     # inlays of the theme: how deep they are carved, how much lighter they are
    star=8,               # points of the star in the medallion; sign=[...] puts something else there, marks=[...] adds carved lines and inlaid fields, see drawn()
    gloss=0.35, relief=2.0, shade=0.9, pool=0.16, rim=0.3, seed=3)  # strength of gloss, relief and shade in the joints; how much lighter the middle and darker the rim is


def lin(h):
    s = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4).astype(np.float32)


def slab(x, y, w, h, r): qx, qy = np.abs(x) - w + r, np.abs(y) - h + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r  # distance to a rounded rectangle of half sizes w, h
def dome(e, w): return np.sqrt(np.maximum(1 - (1 - np.clip(e / w, 0, 1)) ** 2, 0))  # a round edge: 0 at the border, 1 from w inwards
def groove(d, w): return np.exp(-(d / w) ** 2 * 1.4)  # a soft furrow along d = 0


def blur(a, s):
    """Gauss, by three running means; s in pixels."""
    k = max(1, int(round(s))); n = 2 * k + 1
    for ax in (0, 1):
        for _ in range(3): p = np.pad(a, [(k + 1, k) if i == ax else (0, 0) for i in (0, 1)], mode='edge'); c = np.cumsum(p, ax, dtype=np.float64); a = ((np.take(c, range(n, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - n), ax)) / n).astype(np.float32)
    return a


def resize(a, px):
    """Bilinear, for soft pictures."""
    n = len(a); t = np.clip((np.arange(px) + 0.5) * n / px - 0.5, 0, n - 1.001); i = t.astype(int); f = (t - i).astype(np.float32); s = (slice(None),) + (None,) * (a.ndim - 1); a = a[i] * (1 - f[s]) + a[i + 1] * f[s]; s = (None, slice(None)) + (None,) * (a.ndim - 2); return a[:, i] * (1 - f[s]) + a[:, i + 1] * f[s]


def plates(x, y, size, seed):
    """Natural slabs: (distance to the nearest edge with round corners, a number 0..1 for every slab)."""
    r = np.random.RandomState(seed); n = int(20 / size) + 1; P = np.array([((i + 0.5 * (j % 2) + r.uniform(-0.27, 0.27)) * size, (j * 0.88 + r.uniform(-0.27, 0.27)) * size) for i in range(-n, n + 1) for j in range(-n, n + 1)], np.float32); own = r.rand(len(P)).astype(np.float32)
    x, y = x + 0.10 * size * noise(x, y, 0.8 / size, seed), y + 0.10 * size * noise(x, y, 0.8 / size, seed + 1); near, best = np.full(x.shape, 1e9, np.float32), np.zeros(x.shape, int)
    for i, (u, v) in enumerate(P): d = (x - u) ** 2 + (y - v) ** 2; m = d < near; near[m] = d[m]; best[m] = i
    s, k = np.zeros(x.shape, np.float32), 0.045 * size; bx, by = P[best, 0], P[best, 1]
    for i, (u, v) in enumerate(P):
        ex, ey = u - bx, v - by; l = np.hypot(ex, ey); ok = (best != i) & (l < 2.6 * size); l = np.maximum(l, 1e-6); d = ((bx + u) / 2 - x) * ex / l + ((by + v) / 2 - y) * ey / l; s += np.where(ok, np.exp(-np.minimum(d, 9) / k), 0)
    return -k * np.log(np.maximum(s, 1e-30)), own[best]


def blocks(x, y, size, seed):
    """A bond of long blocks."""
    w, h = size * 1.55, size * 0.86; j = np.floor(y / h).astype(int); u = x / w + 0.5 * (j % 2); i = np.floor(u).astype(int); own = np.random.RandomState(seed).rand(4096).astype(np.float32)[(i * 73 ^ j * 179) & 4095]
    return -slab((u - i - 0.5) * w, (y / h - j - 0.5) * h, w / 2, h / 2, 0.07 * size), own


def laid(kind, x, y, size, seed):
    """(distance to the nearest joint, a number 0..1 for every piece) of a regular floor."""
    own = lambda i, j: np.random.RandomState(seed).rand(4096).astype(np.float32)[(i.astype(int) * 73 ^ j.astype(int) * 179) & 4095]
    if kind == 'blocks': return blocks(x, y, size, seed)
    if kind in ('planks', 'staves'):
        u, v = (x, y) if kind == 'planks' else (y, -x); j = np.floor(v / size + 0.5); long = size * 7 if kind == 'planks' else 60; k = u / long + 0.37 * j % 1; i = np.floor(k + (0 if kind == 'planks' else 0.5)); return np.minimum((0.5 - np.abs(v / size + 0.5 - j - 0.5)) * size, (0.5 - np.abs(k - i - 0.5)) * long if kind == 'planks' else 9), own(i, j)
    if kind in ('grid', 'diamond'):
        u, v = (x, y) if kind == 'grid' else turned(x, y, T / 8); i, j = np.floor(u / size + 0.5), np.floor(v / size + 0.5); return -slab(u - i * size, v - j * size, size / 2, size / 2, 0.06 * size), own(i, j)
    if kind == 'hex':
        w, h = size, size * math.sqrt(3) / 2; best = None
        for o in (0, 1): j = 2 * np.floor((y / h - o) / 2 + 0.5) + o; i = np.floor(x / w - 0.5 * o + 0.5); u, v = x - (i + 0.5 * o) * w, y - j * h; d = np.maximum(np.abs(u), np.abs(u) * 0.5 + np.abs(v) * math.sqrt(3) / 2); m = own(i + 40 * o, j); best = (d, m) if best is None else (np.minimum(d, best[0]), np.where(d < best[0], m, best[1]))
        return size / 2 - best[0], best[1]
    r, a = np.hypot(x, y), np.arctan2(y, x) / T % 1; j = np.floor(r / size); n = np.maximum(np.round(T * (j + 0.5) / 1.5), 5); k = a * n + 0.5 * (j % 2) + 0.21 * j; i = np.floor(k); return np.minimum((0.5 - np.abs(r / size - j - 0.5)) * size, (0.5 - np.abs(k - i - 0.5)) * T * r / n), own(i % n, j)  # rings


def timber(x, y, o, seed):
    """Wood along the boards: every board has its own cut."""
    u, v = (x, y) if o['stones'] != 'staves' else (y, -x); w = o['size']; j = np.floor(v / w + 0.5); off = np.random.RandomState(seed).rand(997).astype(np.float32)[j.astype(int) % 997] * 50; u = u + off; v = v + 0.35 * off
    bend = noise(u * 0.16, v * 0.9, 1.0, seed + 5) + 0.35 * noise(u * 0.5, v * 1.6, 1.0, seed + 6); ring = noise(bend * 3.0, v * 1.3 + off, 1.6, seed + 7); line_ = noise(u * 0.35, v * 9 + bend * 5, 1.0, seed + 8); pore = noise(u * 1.1, v * 26, 1.0, seed + 9)
    return 0.0018 * line_ + 0.0012 * pore, 0.42 * ring + 0.3 * line_ + 0.16 * pore


def grain(kind, x, y, seed, o=LOOK):
    """The material: (its relief in metres, its tone around 0)."""
    if kind == 'wood': return timber(x, y, o, seed)
    if kind == 'metal':  # brushed along x, with a soft cloud of wear
        b = noise(x * 0.35, y * 30, 1.0, seed) * 0.6 + noise(x * 0.6, y * 17, 1.0, seed + 1) * 0.5; c = fbm(x, y, 0.3, seed + 2, 4); return 0.0007 * b, 0.13 * b + 0.75 * c
    if kind == 'glass':  # polished and deep: slow clouds under a clear face
        q = fbm(x + 2 * fbm(x, y, 0.16, seed + 4, 3), y, 0.17, seed + 2, 4); return 0.0 * q, 0.9 * q + 0.35 * np.exp(-(noise(*turned(x + 2.5 * q, y, 0.6), 0.32, seed + 5) / 0.09) ** 2) - 0.1
    if kind == 'icing':  # poured sugar: soft swells, fine crystals
        w = fbm(x, y, 0.5, seed + 2, 3); f = noise(*turned(x, y, 0.4), 15, seed); return 0.03 * w + 0.0007 * f, 0.4 * w + 0.35 * np.maximum(f - 0.45, 0)
    if kind == 'grass':  # a mown lawn, tone on tone in broad squares
        i, j = np.floor(x / 3.2 + 0.5), np.floor(y / 3.2 + 0.5); f = noise(x * 1.6 + 0.4 * noise(x, y, 2, seed), y, 9, seed) * 0.5 + noise(*turned(x * 1.0, y, 0.25), 17, seed + 1) * 0.5; return 0.007 * f, 0.3 * ((i + j) % 2 - 0.5) + 0.36 * f + 0.4 * fbm(x, y, 0.25, seed + 3, 3)
    if kind == 'woven':  # straw in rounds, over and under
        r, a = np.hypot(x, y), np.arctan2(y, x); j = np.floor(r / 0.62); n = np.maximum(np.round(T * (j + 0.5) * 0.62 / 1.7), 6); p = np.sin(a * n + math.pi * (j % 2)); e = np.sqrt(np.maximum(1 - (2 * (r / 0.62 - j) - 1) ** 2, 0)); f = noise(a * 30, r * 1.0, 1.0, seed) * 0.5 + noise(a * 14, r * 14, 1.0, seed + 1) * 0.5; return 0.013 * e * (0.75 + 0.25 * p) + 0.002 * f, 0.13 * (e - 0.7) + 0.09 * p * e + 0.3 * f + 0.4 * fbm(x, y, 0.25, seed + 2, 3)
    fine, mid = noise(*turned(x, y, 0.5), 13, seed), 0.6 * noise(*turned(x, y, 1.1), 6.5, seed + 1) + 0.5 * noise(*turned(x, y, 1.9), 3.2, seed + 11); cloud = fbm(x, y, 0.22, seed + 2, 4)
    if kind == 'marble':  # polished: broad clouds and a few soft veins
        u, v = x + 1.6 * fbm(x, y, 0.3, seed + 5, 4), y + 1.6 * fbm(x, y, 0.3, seed + 6, 4); q = noise(*turned(u, v, 0.7), 0.3, seed + 7); w = noise(*turned(u, v, 2.0), 0.7, seed + 8); vein = np.exp(-(q / 0.035) ** 2) + 0.5 * np.exp(-(w / 0.03) ** 2)
        return 0.0004 * mid + 0.0002 * fine, 0.7 * cloud + 1.0 * vein * (0.5 + 0.5 * noise(x, y, 0.5, seed + 9)) + 0.09 * mid + 0.09 * fine
    if kind == 'sand':  # layers laid down by water, worn smooth
        u, v = turned(x + 0.9 * noise(x, y, 0.16, seed + 5), y + 1.5 * fbm(x, y, 0.14, seed + 6, 3), 0.22); s = noise(u * 0.12, v, 1.5, seed + 7) * 0.6 + noise(u * 0.16, v, 4.2, seed + 8) * 0.4
        return 0.008 * s + 0.0026 * mid + 0.0018 * fine, 0.35 * cloud + 0.6 * s + 0.16 * mid + 0.16 * fine
    if kind == 'asphalt': return 0.0028 * fine + 0.0016 * mid, 0.6 * cloud + 0.2 * fine + 0.1 * mid
    pore = np.maximum(noise(*turned(x, y, 0.2), 9, seed + 4) - 0.62, 0) / 0.38  # basalt: honed, with a fine even grain and a few shallow pores
    return 0.0034 * mid + 0.0022 * fine - 0.007 * pore + 0.006 * fbm(x, y, 1.3, seed + 5, 3), 0.6 * cloud + 0.3 * mid + 0.24 * fine - 0.25 * pore


def drawn(q, x, y):
    """The distance to a drawing: dict(P=points, w=half width) is a line, closed with ring=True; without w the outline is filled. dict(r=, w=, at=(x, y)) is a circle, without w a disc.
    dict(any=[...], cut=[...]): several together, and what is taken away from them."""
    if 'any' in q:
        d = np.minimum.reduce([drawn(k, x, y) for k in q['any']])
        for k in q.get('cut', ()): d = np.maximum(d, -drawn(k, x, y))
        return d
    if 'r' in q: d = np.hypot(x - q.get('at', (0, 0))[0], y - q.get('at', (0, 0))[1]) - q['r']; return np.abs(d) - q['w'] if 'w' in q else d
    P = [tuple(p) for p in q['P']]
    if 'w' not in q: return poly(x, y, P)
    return np.minimum.reduce([line(x, y, a, b, q['w']) for a, b in zip(P, P[1:] + P[:1] if q.get('ring') else P[1:])])


def reach(q):
    """How far a drawing goes: (left, right, near, far)."""
    if 'any' in q: b = np.array([reach(k) for k in q['any']]); return b[:, 0].min(), b[:, 1].max(), b[:, 2].min(), b[:, 3].max()
    w = q.get('w', 0) + 0.15
    if 'r' in q: (u, v), r = q.get('at', (0, 0)), q['r'] + w; return u - r, u + r, v - r, v + r
    P = np.asarray(q['P'], float); return P[:, 0].min() - w, P[:, 0].max() + w, P[:, 1].min() - w, P[:, 1].max() + w


def relief(o, x, y, half, shape):
    """Heights of the floor, the tone of every stone, and how calm each point has to be (1 in the field)."""
    px = len(x); edge = None; q = np.s_[:, :]
    f = slab(x, y, *o['field']); calm = ease(-f, -0.05, 0.25); h = np.zeros(x.shape, np.float32); tone = np.zeros(x.shape, np.float32)
    if o['stones'] != 'none':
        e, own = plates(x, y, o['size'], o['seed']) if o['stones'] == 'plates' else laid(o['stones'], x, y, o['size'], o['seed']); out = np.minimum(e, f) - o['joint']  # the field cuts the stones around it
        h += o['step'] * (dome(out, o['round']) - 1) * (1 - calm) + 0.012 * (own - 0.5) * (1 - calm); tone += 0.55 * (own - 0.5) * (1 - calm)
    h += np.where(f < 0, 0.02 + o['step'] * (dome(-f - o['joint'], o['round']) - 1), 0); h -= 0.012 * groove(f + 0.62, 0.05)  # the field, with one carved line along its rim
    if shape is not None:  # the rim of the platform is worn round
        s = 256; g = (np.arange(s) + 0.5) / s * 2 * half - half; X, Y = np.meshgrid(g, -g); edge = -resize(poly(X, Y, np.asarray(shape)).astype(np.float32), px); h += 0.16 * (dome(edge, 0.55) - 1); h -= 0.016 * groove(edge - 0.95, 0.06) * (1 - calm)
    win = lambda u, v, a, b: np.s_[max(0, np.searchsorted(-y[:, 0], -(v + b))):np.searchsorted(-y[:, 0], -(v - b)), np.searchsorted(x[0], u - a):np.searchsorted(x[0], u + a)]
    for u, v, big in PLACES:
        q = win(u, v, 1.9, 2.0); X, Y = x[q] - u, y[q] - v; d = slab(X, Y, 1.35, 1.46, 0.24)
        h[q] += -0.05 * ease(-d, -0.005, 0.1) + 0.024 * np.exp(-((d - 0.04) / 0.05) ** 2); tone[q] -= 0.55 * ease(-d, 0.02, 0.1)  # a shallow bowl with a round lip, a shade darker
        if big:
            c = slab(X, Y, 1.17, 1.28, 0.1); tip = np.abs(X) / 1.17 + np.abs(Y) / 1.28; h[q] -= 0.013 * groove(c, 0.03) * ease(tip, 1.62, 1.72)  # the four corners
        else: h[q] -= 0.009 * groove(slab(X, Y, 1.03, 1.34, 0.12), 0.026)
    q = win(0, 0, 1.9, 1.9); X, Y = x[q], y[q]; r = np.hypot(X, Y); n = o['star'] or 0; h[q] += -0.04 * ease(1.46 - r, -0.005, 0.085) + 0.014 * np.exp(-((r - 1.505) / 0.045) ** 2) - 0.012 * groove(r - 1.2, 0.03); tone[q] -= 0.3 * ease(1.46 - r, 0.02, 0.1)
    if o.get('sign'): d = drawn(o['sign'], X, Y); h[q] += 0.03 * dome(-d, 0.09); tone[q] += 0.3 * ease(-d, -0.01, 0.03); n = 0
    ray = lambda a, b, w: np.minimum.reduce([poly(*turned(X, Y, T / 4 + a + i * T / n), [(0.42, 0), (0.62, -w), (b, 0), (0.62, w)]) for i in range(n)])
    if n: d = np.minimum.reduce([ray(0, 1.08, 0.12), ray(T / n / 2, 0.8, 0.07), r - 0.24]); h[q] += 0.03 * dome(-d, 0.1); tone[q] += 0.3 * ease(-d, -0.01, 0.03)
    for sg in (-1, 1):  # the line between the two sides
        a = x * sg; on = ease(a, 1.72, 1.85) * ease(-a, -9.12, -8.98); h -= 0.011 * on * (groove(y - 0.24, 0.028) + groove(y + 0.24, 0.028))
        for i in range(6): q = win(sg * (2.6 + i * 1.2), 0, 0.3, 0.3); d = (np.abs(x[q] - sg * (2.6 + i * 1.2)) + np.abs(y[q])) - 0.13; h[q] -= 0.014 * ease(-d, -0.01, 0.07)
        q = win(sg * 9.75, 0, 1, 1); r = np.hypot(x[q] - sg * 9.75, y[q]); h[q] += -0.034 * ease(0.56 - r, -0.005, 0.08) + 0.013 * np.exp(-((r - 0.61) / 0.04) ** 2); tone[q] -= 0.3 * ease(0.56 - r, 0.02, 0.1)
    for k in o.get('marks', ()):  # up: how high it stands (negative: carved), tone: lighter or darker, soft: width of its edge
        a, b, c, d = reach(k); q = np.s_[np.searchsorted(-y[:, 0], -d):np.searchsorted(-y[:, 0], -c), np.searchsorted(x[0], a):np.searchsorted(x[0], b)]
        if h[q].size: e = ease(-drawn(k, x[q], y[q]), -0.012, k.get('soft', 0.05)); h[q] += k.get('up', -0.012) * e; tone[q] += k.get('tone', 0.0) * e
    return h, tone, calm, edge


def shape_mask(edge): return True if edge is None else edge > 0.12


def paint(light, tone, look, half, shape, sun, px=2048, calm_light=0.85, ink=None):
    """light: what falls on a flat sheet, linear, 1 in the middle; tone: how bright the middle shall be; sun: where it stands. -> the finished floor, linear."""
    o = {**LOOK, **look}; g = ((np.arange(px) + 0.5) / px * 2 * half - half).astype(np.float32); x, y = np.meshgrid(g, -g); m = px / 2 / half  # m: pixels per metre
    h, own, calm, edge = relief(o, x, y, half, shape); gh, gt = grain(o['grain'], x, y, o['seed'], o); own = blur(own, 1); L = resize(light.astype(np.float32), px); grey = (L @ np.array([0.21, 0.72, 0.07], np.float32))[..., None]; L = mix(L, grey, calm_light); q = (o['hush'] * calm)[..., None] * (1 - ease(grey, 0.75, 1.0)); L = L * mix(1.0, 0.95 / np.maximum(grey, 0.05), q); grey = mix(grey, 0.95, q); direct = 0.66 * ease(grey[..., 0], 0.45, 1.0)
    if ink is not None and ink.size > 1: e = blur(ink.astype(np.float32), 1); e = np.where(shape_mask(edge), e, 0); h = h - o['ink'][0] * e; own = own + o['ink'][1] * e  # the theme's own inlays, carved tone on tone
    k = h + gh * (1 - 0.35 * calm); dx, dy = np.gradient(k, axis=1) * m * o['relief'], -np.gradient(k, axis=0) * m * o['relief']; N = np.stack([-dx, -dy, np.ones_like(dx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    az = math.atan2(sun[1], sun[0]); el = math.radians(38); S = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)], np.float32)  # low, so that every carving shows
    lit = np.clip(N @ S, 0, None) / S[2]; cast = np.zeros_like(h)  # short shadows of the edges
    for t in np.linspace(0.02, 0.22, 9): cast = np.maximum(cast, np.roll(h, (int(round(S[1] * t / S[2] * m * 0.62)), -int(round(S[0] * t / S[2] * m * 0.62))), (0, 1)) - h - t * 0.42)
    lit = lit * (1 - 0.6 * ease(blur(cast, 1), 0.0, 0.02)); dark = sum(w * np.clip((blur(h, s * m) - h) / (s * 0.42), 0, 1) for s, w in ((0.05, 0.5), (0.14, 0.6), (0.4, 0.5)))
    V = np.stack([CAMERA[0] - x, CAMERA[1] - y, np.full_like(x, CAMERA[2])], -1); V /= np.linalg.norm(V, axis=-1, keepdims=True); H = V + S; H /= np.linalg.norm(H, axis=-1, keepdims=True); ndh = np.clip((N * H).sum(-1), 0, 1); shine = o['gloss'] * (0.5 * ndh ** 40 + 0.22 * ndh ** 9) * (0.3 + direct)
    t = np.clip(0.5 + 0.42 * own + gt * (0.42 - 0.14 * calm), 0, 1)[..., None]; a, b, c = (lin(q) for q in o['tones']); col = np.where(t < 0.5, mix(a, b, t * 2), mix(b, c, t * 2 - 1)); lum = float(b @ np.array([0.21, 0.72, 0.07], np.float32)); r = np.hypot(x / 1.12, y)
    face = (1 - direct + direct * lit) * np.exp(-o['shade'] * dark) * (1 + o['pool'] * np.exp(-(r / 6.5) ** 2)) * (1 - o['rim'] * ease(r, 9.5, 15)); out = col / lum * tone * L * face[..., None] + tone * shine[..., None] * mix(1.0, b / lum, 0.35)
    return np.maximum(out, 0).astype(np.float32)


def screen(c, k=1.5):
    """What the game shows of it: the tone curve of three.js."""
    A = np.array([[0.59719, 0.35458, 0.04823], [0.076, 0.90834, 0.01566], [0.0284, 0.13383, 0.83777]]); B = np.array([[1.60475, -0.53108, -0.07367], [-0.10208, 1.10813, -0.00605], [-0.00327, -0.07276, 1.07602]]); c = c * k / 0.6 @ A.T
    c = (c * (c + 0.0245786) - 0.000090537) / (c * (0.983729 * c + 0.4329510) + 0.238081); c = np.clip(c @ B.T, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def save(root, name, **kw): os.makedirs(os.path.join(root, 'build/grounds'), exist_ok=True); np.savez(os.path.join(root, 'build/grounds', name + '_light.npz'), **kw)


if __name__ == '__main__':
    from PIL import Image
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    for name in sys.argv[1:]:
        z = np.load(os.path.join(root, 'build/grounds', name + '_light.npz')); look = json.loads(str(z['look'])); to = os.path.join(root, 'build/grounds', name + '_floor.webp')
        for f in (os.path.join(root, 'build/grounds', name + '_look.json'),):  # try other numbers without Blender
            if os.path.exists(f): look.update(json.load(open(f)))
        c = np.clip(paint(z['light'], float(z['tone']), look, float(z['half']), z['shape'] if z['shape'].size else None, z['sun'], int(z['px']), ink=z['ink'] / 255 if 'ink' in z else None), 0, 1)
        Image.fromarray((np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055) * 255 + 0.5).astype(np.uint8)).save(to, quality=86, method=5); subprocess.run(['node', os.path.join(root, 'tools/ground.mjs'), os.path.join(root, 'assets/grounds', name, 'ground.glb'), to], check=True)
