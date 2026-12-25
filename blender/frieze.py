"""Paint for things that stand up: patterns drawn with numpy, laid on the shapes of ground.py and grave.py, baked with the light.

  c = Canvas(7, 11, '#e0bc84')            a sheet of 7 x 11 metres; c.x runs from the left edge, c.y from the foot
  c.lay('#2a3cae', d)                     colour wherever the distance d (floors.py) is negative; metal=0.6 makes it shine
  m = c.material('column', 0.7)
  k = Skin(); k.turned(profile, at)       shapes that know their place on the sheet (0..1, 0..1); G.add through k.add(G, m)

Signs, beasts and knots are our own drawings. egypt.py and norse.py use them for ground, graveyard, emblem and card pictures.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from battle import nodes, rgb  # noqa: E402
from floors import disc, ease, lens, line, noise, poly, ring, round_, star, turned  # noqa: E402,F401
from ground import Geo, T  # noqa: E402

lin = lambda h: np.array(rgb(h)[:3], np.float32)
U, C = lambda *a: np.minimum.reduce(a), lambda a, b: np.maximum(a, -b)  # together, and cut out
box = lambda x, y, w, h, u=0.0, v=0.0, r=0.0: np.hypot(np.maximum(np.abs(x - u) - w + r, 0), np.maximum(np.abs(y - v) - h + r, 0)) + np.minimum(np.maximum(np.abs(x - u) - w + r, np.abs(y - v) - h + r), 0) - r
tile = lambda x, w: (x / w - np.floor(x / w) - 0.5) * w  # the same drawing again every w metres, 0 in its middle


class Canvas:
    def __init__(s, w, h, base, ppm=64):
        s.w, s.h, s.ppm = w, h, ppm; a, b = (np.arange(int(w * ppm)) + 0.5) / ppm, (np.arange(int(h * ppm)) + 0.5) / ppm
        s.x, s.y = np.meshgrid(a, b); s.c = np.broadcast_to(lin(base), s.x.shape + (3,)).copy(); s.m = np.zeros(s.x.shape, np.float32)

    def lay(s, col, d, a=1.0, metal=0.0):
        k = (1 - ease(d, -0.6 / s.ppm, 0.6 / s.ppm)) * a; s.c = s.c * (1 - k[..., None]) + (lin(col) if isinstance(col, str) else col) * k[..., None]; s.m = s.m * (1 - k) + metal * k; return s

    def shade(s, k): s.c = s.c * (k[..., None] if k.ndim == 2 else k); return s

    def bands(s, y, *rows, wave=0.0):
        """Stripes one above the other from height y: (colour, height[, metal])...; returns where they end."""
        for col, h, *m in rows: s.lay(col, np.abs(s.y + wave - y - h / 2) - h / 2, 1, *m); y += h
        return y

    def material(s, name, rough=0.7, glow=0.0):
        h, w = s.x.shape; im = bpy.data.images.new(name, w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.concatenate([s.c, s.m[..., None]], -1).astype(np.float32).ravel()); im.pack()
        m = bpy.data.materials.new(name); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; a, t, r = N('ShaderNodeAttribute'), N('ShaderNodeTexImage'), N('ShaderNodeMapRange'); a.attribute_name = 'pt'; t.image = im; t.extension = 'EXTEND'
        L(a.outputs['Vector'], t.inputs['Vector']); L(t.outputs[0], p.inputs['Base Color']); L(t.outputs[1], p.inputs['Metallic']); r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = rough, 0.32; L(t.outputs[1], r.inputs['Value']); L(r.outputs[0], p.inputs['Roughness'])
        if glow: L(t.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow
        return m


class Skin(Geo):
    """A Geo whose points also know their place on a painted sheet."""
    def __init__(s): super().__init__(); s.p = []

    def sheet(s, P, uv, flip=False):
        P, uv = np.asarray(P, float), np.asarray(uv, float)
        if flip: P, uv = P[::-1], uv[::-1]
        s.grid(P); s.p += [tuple(q) + (0.0,) for q in uv.reshape(-1, 2)]

    def turned(s, prof, at=(0, 0, 0), n=28, wave=None, turn=0.0, v=None, rep=1):
        """prof: (radius, height)...; the sheet lies once (rep times) round it, its left edge at the angle turn. v: heights on the sheet, or as they stand."""
        a = np.linspace(0, T, n + 1); top = max(h for _, h in prof); v = [h / top for _, h in prof] if v is None else v
        s.sheet([np.stack([at[0] + r * (wave(a, h / top) if wave else 1) * np.cos(a + turn), at[1] + r * (wave(a, h / top) if wave else 1) * np.sin(a + turn), a * 0 + at[2] + h], -1) for r, h in prof], [np.stack([a / T * rep % 1.000001, a * 0 + q], -1) for q in v])

    def wall(s, a, b, z0, z1, lean=0.0, n=(2, 2), uv=(0, 1, 0, 1)):
        """A standing sheet from a to b, seen from the side where a is on the left; lean: how far its top goes back; tapers to the middle by lean as well."""
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); back = np.array([-d[1], d[0]]); u, v = np.meshgrid(np.linspace(0, 1, n[0]), np.linspace(0, 1, n[1])); w = np.linalg.norm(b - a); t = (u * (w - 2 * lean * v) + lean * v)[..., None]
        P = a + d * t + back * (lean * v)[..., None]; s.sheet(np.concatenate([P, (z0 + (z1 - z0) * v)[..., None]], -1), np.stack([uv[0] + (uv[1] - uv[0]) * u, uv[2] + (uv[3] - uv[2]) * v], -1))

    def add(s, G, mat, **kw):
        o = G.add(s, mat, **kw)
        if o: at = o.data.attributes.new('pt', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', np.asarray(s.p, np.float32).ravel())
        return o


# ------------------------------------------------------------------ signs of the river people: each inside a circle of one metre
def sign(k, x, y):
    k %= 8
    if k == 0: return U(C(disc(x, y, 1.0, 0, 0.35), disc(x, y, 1.06, 0, 0.72)), disc(x, y, 0.34, 0, 0.32), line(x, y, (-0.92, 0.62), (-0.8, 0.9), 0.06), line(x, y, (0.92, 0.62), (0.8, 0.9), 0.06))  # a boat that carries the sun
    if k == 1:  # a beetle with the sun between its feelers
        a = np.abs(x); body = np.hypot(x / 0.46, (y + 0.2) / 0.56) * 0.46 - 0.46; return U(C(body, U(np.abs(x) - 0.025, np.maximum(np.abs(y - 0.02) - 0.03, body))), disc(x, y, 0.22, 0, 0.4), disc(x, y, 0.16, 0, 0.84), line(a, y, (0.3, 0.14), (0.72, 0.5), 0.05), line(a, y, (0.42, -0.2), (0.84, -0.18), 0.05), line(a, y, (0.34, -0.5), (0.7, -0.84), 0.05))
    if k == 2:  # a heron
        return U(lens(*turned(x + 0.12, y - 0.02, -0.5), 0.62, 0.24), line(x, y, (0.2, 0.2), (0.44, 0.44), 0.1, 0.07), line(x, y, (0.44, 0.44), (0.28, 0.76), 0.07), disc(x, y, 0.12, 0.3, 0.8), line(x, y, (0.36, 0.8), (0.82, 0.68), 0.07, 0.015), line(x, y, (0.02, -0.1), (0.02, -0.92), 0.04), line(x, y, (-0.14, -0.1), (-0.14, -0.92), 0.04), line(x, y, (-0.2, -0.93), (0.3, -0.93), 0.045))
    if k == 3:  # three reeds
        return U(*[U(line(x, y, (u * 0.4, -0.92), (u, 0.1), 0.045), lens(*turned(x - u * 1.18, y - 0.42 - h, T / 4 - u * 0.4), 0.42, 0.17)) for u, h in ((0, 0.12), (-0.5, -0.05), (0.5, -0.05))])
    if k == 4:  # an eye over three drops
        e = lens(x, y - 0.2, 0.92, 0.42); return U(np.abs(e) - 0.06, disc(x, y, 0.24, 0, 0.2), *[lens(*turned(x - u, y + 0.62 - abs(u) * 0.35, T / 4), 0.24, 0.09) for u in (-0.42, 0, 0.42)])
    if k == 5: return np.maximum(U(*[np.abs(y - v - 0.13 * np.abs(tile(x, 0.5)) * 4 + 0.13) - 0.07 for v in (-0.45, 0.0, 0.45)]), np.abs(x) - 0.9)  # water
    if k == 6: return U(C(U(disc(x, y, 0.62, -0.45, -0.62), disc(x, y, 0.62, 0.45, -0.62)), -(y + 0.62)), disc(x, y, 0.3, 0, 0.42), np.maximum(np.abs(y + 0.8) - 0.06, np.abs(x) - 0.95))  # sun between two hills
    return U(round_(x, y, 7, lambda u, v: lens(u - 0.58, v, 0.36, 0.13)), disc(x, y, 0.17))  # a blossom


# ------------------------------------------------------------------ knots of the north
def braid(c, s, t, half, wide, col, dark, long, strands=3, edge=0.35, light=None):
    """Strands woven along s, t is the way across (0 in the middle). half: how far they swing, wide: half a strand, long: one full wave."""
    best = np.full(s.shape, -9.0); k = T / long; lit = light or col
    for i in range(strands):
        a = k * s + T * i / strands; d = np.abs(t - half * np.sin(a)) / np.sqrt(1 + (half * k * np.cos(a)) ** 2); z = np.cos(a * (2 if strands == 2 else 1) + (0 if strands == 2 else 0)) if strands == 2 else np.sin(2 * a + 0.5)
        on = (d < wide * (1 + edge)) & (z > best); best = np.where(on, z, best); r = np.clip(d / wide, 0, 2)[..., None]; q = lin(dark) + (lin(lit) * (1 - 0.35 * r ** 2) - lin(dark)) * (1 - ease(r, 0.86, 1.06)); c.c = np.where(on[..., None], q, c.c); c.m = np.where(on, 0, c.m)
    return c


# ------------------------------------------------------------------ shapes both places use
def drifts(G, mat, spots, X=13.9, Y=12.2, ripple=0.12):
    """Low heaps that the wind has blown over the edge of a floor of 2 X by 2 Y metres. spots: (x, y, half width, half depth, height)."""
    g = Geo()
    for x, y, w, d, h in spots:
        a, q = np.meshgrid(np.linspace(0, T, 40, endpoint=False), np.linspace(1, 0.02, 9)); k = 1 + 0.16 * np.sin(a * 2 + x) + 0.1 * np.sin(a * 3 + y); u, v = x + w * q * k * np.cos(a), y + d * q * k * np.sin(a)
        g.grid(np.stack([u, v, h * (1 - q * q) ** 1.6 * (1 + ripple * np.sin((u + v * 0.6) * 5)) + 0.012 - 1.7 * ease(np.maximum(np.abs(u) - X, np.abs(v) - Y), 0, 1.9)], -1), (False, True), (False, True))
    G.add(g, mat, sharp=80, turn=False)


def curve(pts, k):
    """A smooth line through points, k steps from one to the next."""
    p = np.asarray(pts, float); t = np.linspace(0, len(p) - 1, (len(p) - 1) * k + 1); i = np.clip(t.astype(int), 0, len(p) - 2); f = (t - i)[:, None]; g = lambda j: p[np.clip(i + j, 0, len(p) - 1)]
    return 0.5 * (2 * g(0) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f ** 2 + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * f ** 3)


def beam(k, pts, wide, deep, side, smooth=4, n=12, v=(0, 1)):
    """A squared timber along a line, on a Skin. side: the direction of its broad face's width; u = 0.5 lies on the face towards side x way."""
    p = curve(pts, smooth); m = len(p); q = np.linspace(0, len(pts) - 1, m); w, d = (np.interp(q, range(len(pts)), np.broadcast_to(np.asarray(z, float), (len(pts),))) for z in (wide, deep)); S = np.array(side, float); way = np.gradient(p, axis=0); way /= np.linalg.norm(way, axis=1, keepdims=True); N = np.cross(S, way); N /= np.linalg.norm(N, axis=1, keepdims=True)
    a = np.linspace(-math.pi, math.pi, n + 1); c, s = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.45, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.45; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; l = v[0] + (v[1] - v[0]) * l / l[-1]
    k.sheet(p[:, None] + N[:, None] * (d[:, None] * c)[..., None] + S * (w[:, None] * s)[..., None], np.stack(np.broadcast_arrays((a / T + 0.5)[None], l[:, None]), -1))
