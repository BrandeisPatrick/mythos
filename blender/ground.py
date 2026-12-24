"""Battlegrounds for the live 3D duel: built here, lit and baked by Cycles, loaded by game/world.js.

  /opt/blender-venv/bin/python blender/ground.py <name> [draft]   -> assets/grounds/<name>/{ground.glb, sky.webp, ground.json}
                                                                     and a look from two cameras in build/grounds/<name>.png

A ground has four parts, and every helper below takes the part it belongs to:
  floor  the flat arena at height 0. It is drawn from straight above, so slabs, inlays and carving may be as fine as you like.
  land   what lies lower around it (water, lava, clouds, rubble): also drawn from above, on a gently shaped sheet.
  prop   everything that stands up: columns, statues, ribs, the edge of the arena. Baked onto its own texture; at most 40,000 triangles.
  sky    a painted panorama (numpy); it also lights the scene and gives the monsters their reflections.
Axes here are Blender's: x right, y away from the player, z up (in the game: x, -z, y). Keep |x| < 10.5, |y| < 8.8 free of props,
and nothing taller than 1.5 m in front (y < -9, |x| < 14). A theme is a function theme(G), here or as build(G) in blender/grounds/<name>.py.
"""
import json
import math
import os
import random
import sys
import time

import bpy
import bmesh
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from battle import Mesh, glyph, nodes, plain, rgb, setup, stone  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
T = 2 * math.pi
ZONES = [(x, y) for y in (3.1, -3.1) for x in (-6, -3, 0, 3, 6)]
SPELLS = [(x, y) for y in (6.7, -6.7) for x in (-6, -3, 0, 3, 6)]
lin = lambda h: np.array(rgb(h)[:3], np.float32)
mix = lambda a, b, t: a + (b - a) * t
def ease(x, a=0.0, b=1.0):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ noise and sky
def noise(p, seed=0):
    """Smooth value noise, -1..1, at points (..., 3)."""
    rnd = np.random.RandomState(seed)
    tab = rnd.rand(4096).astype(np.float32)
    i = np.floor(p).astype(np.int64); f = (p - i).astype(np.float32); f = f * f * (3 - 2 * f)
    h = lambda a, b, c: tab[((i[..., 0] + a) * 73856093 ^ (i[..., 1] + b) * 19349663 ^ (i[..., 2] + c) * 83492791) & 4095]
    x = [mix(h(0, b, c), h(1, b, c), f[..., 0]) for c in (0, 1) for b in (0, 1)]
    return mix(mix(x[0], x[1], f[..., 1]), mix(x[2], x[3], f[..., 1]), f[..., 2]) * 2 - 1


def fbm(p, n=5, seed=0):
    out, a = 0, 0.5
    for k in range(n):
        out = out + a * noise(p * 2 ** k + 17.3 * k, seed + k); a *= 0.5
    return out


class Sky:
    """A panorama in linear light. d holds the direction of every pixel (Blender axes)."""
    def __init__(s, w=2048):
        h = w // 2
        u, v = np.meshgrid((np.arange(w) + 0.5) / w, 1 - (np.arange(h) + 0.5) / h)
        az, up = -(u - 0.5) * T, (v - 0.5) * math.pi
        s.d = np.stack([np.cos(up) * np.cos(az), np.cos(up) * np.sin(az), np.sin(up)], -1).astype(np.float32)
        s.up, s.az, s.c = s.d[..., 2], az, np.zeros((h, w, 3), np.float32)

    def fade(s, *stops):
        """Colours by height: (sine of the angle, colour, brightness)..."""
        hs = [x[0] for x in stops]
        cs = np.array([lin(x[1]) * (x[2] if len(x) > 2 else 1) for x in stops])
        s.c = np.stack([np.interp(s.up, hs, cs[:, k]) for k in range(3)], -1).astype(np.float32)

    def lay(s, col, a):
        s.c = s.c * (1 - a[..., None]) + (lin(col) if isinstance(col, str) else col) * a[..., None]

    def light(s, at, col, size=3, glow=0.5, power=6, wide=6):
        """Sun or moon: a disc with a halo. size in degrees."""
        a = np.array(at, np.float32); a /= np.linalg.norm(a)
        k = np.clip((s.d * a).sum(-1), -1, 1); ang = np.degrees(np.arccos(k))
        s.c += lin(col) * (glow * np.exp(-ang / wide) + 0.35 * glow * np.exp(-ang / (wide * 4)))[..., None]
        s.lay(lin(col) * power, ease(-ang, -size, -size * 0.93))
        return ang

    def clouds(s, col, shade, much=0.5, scale=2.2, low=0.0, high=0.7, seed=3, flat=2.5):
        q = s.d * np.array([scale, scale, scale * flat], np.float32)
        n = fbm(q + 0.35 * noise(q * 1.7, seed + 9)[..., None], 6, seed)
        a = ease(n, 0.35 - much * 0.6, 0.62 - much * 0.6) * ease(s.up, low, low + 0.08) * (1 - ease(s.up, high * 0.6, high))
        body = ease(n, 0.35 - much * 0.6, 0.95 - much * 0.5)[..., None]
        s.lay(mix(lin(shade), lin(col), 1 - body) if True else 0, a * 0.92)

    def stars(s, n=2600, seed=1, power=1.6, band=None):
        r = np.random.RandomState(seed); h, w = s.up.shape
        v = np.arccos(r.uniform(0.0, 0.99, n)) / math.pi; x, y = (r.rand(n) * w).astype(int), (v * h).astype(int)
        b = (r.rand(n) ** 5 * power + 0.12)[:, None] * mix(np.array([0.75, 0.85, 1.2]), np.array([1.2, 1, 0.8]), r.rand(n)[:, None])
        for dx, dy, k in ((0, 0, 1), (1, 0, 0.45), (0, 1, 0.45), (1, 1, 0.2)):
            np.add.at(s.c, ((y + dy) % h, (x + dx) % w), (b * k).astype(np.float32))
        if band:
            q = fbm(s.d * 3.2, 6, 21); a = np.exp(-((s.d @ np.array([0.5, 0.35, 0.79], np.float32) - 0.12 * q) / 0.2) ** 2) * ease(s.up, 0.0, 0.3)
            for c, k, sd in band:
                s.c += lin(c) * (k * a * ease(fbm(s.d * 4.1, 5, sd), -0.25, 0.7))[..., None]

    def hills(s, col, height=8, base=-6, rough=1.4, seed=5, haze=None, sharp=0.6, steps=6):
        """A far ridge all round; haze: the colour it fades to at its foot."""
        a = np.linspace(-math.pi, math.pi, s.up.shape[1], endpoint=False)
        p = np.stack([np.cos(a), np.sin(a), a * 0], -1).astype(np.float32) * rough
        n = sum(0.55 ** k * (1 - 2 * np.abs(noise(p * 2 ** k * 1.9, seed + k)) if sharp else noise(p * 2 ** k * 1.9, seed + k)) for k in range(steps))
        n = (n - n.min()) / np.ptp(n)
        col_az = np.interp((-(s.az) + 0) % T, (-(a)) % T, n, period=T) if False else n[np.clip(((s.az + math.pi) / T * len(a)).astype(int), 0, len(a) - 1)]
        top = np.sin(np.radians(base + height * col_az))
        m = ease(top - s.up, -0.0015, 0.0025)
        c = np.broadcast_to(lin(col), s.c.shape)
        if haze:
            c = mix(c, lin(haze), (0.85 * ease(math.sin(math.radians(base + height)) - s.up, 0.0, math.radians(height) * 1.25))[..., None])
        s.lay(c, m)


# ------------------------------------------------------------------ geometry
class Geo:
    """Collects shapes of one material."""
    def __init__(s): s.v, s.f = [], []

    def grid(s, P, close=(False, False), cap=(False, False)):
        """P: (rows, cols, 3) points. close: join (last row to first, last column to first)."""
        P = np.asarray(P, float); a, b = P.shape[:2]; k = len(s.v); s.v += [tuple(p) for p in P.reshape(-1, 3)]
        for i in range(a if close[0] else a - 1):
            for j in range(b if close[1] else b - 1):
                s.f.append((k + i * b + j, k + i * b + (j + 1) % b, k + (i + 1) % a * b + (j + 1) % b, k + (i + 1) % a * b + j))
        if cap[0]: s.f.append(tuple(k + j for j in reversed(range(b))))
        if cap[1]: s.f.append(tuple(k + (a - 1) * b + j for j in range(b)))

    def lathe(s, prof, at=(0, 0, 0), n=24, wave=None, squash=(1, 1), turn=0.0, lean=(0, 0)):
        """prof: (radius, height)... wave(angle, height share) scales the radius, for flutes and folds."""
        a = np.linspace(0, T, n, endpoint=False); top = max(h for _, h in prof) or 1; rows = []
        for r, h in prof:
            q = r * (wave(a, h / top) if wave else 1.0)
            x, y = q * np.cos(a) * squash[0], q * np.sin(a) * squash[1]
            rows.append(np.stack([at[0] + x * math.cos(turn) - y * math.sin(turn) + lean[0] * h, at[1] + x * math.sin(turn) + y * math.cos(turn) + lean[1] * h, np.full(n, at[2] + h)], -1))
        s.grid(rows, (False, True), (prof[0][0] > 0.01, prof[-1][0] > 0.01))

    def tube(s, pts, r, n=12, flat=1.0, smooth=0, twist=0.0):
        """A tube through points; r: one radius or one per point. smooth: how many points to draw between."""
        p = np.asarray(pts, float); r = np.broadcast_to(np.asarray(r, float), (len(p),)).copy()
        if smooth:
            t, q = np.arange(len(p)), np.linspace(0, len(p) - 1, (len(p) - 1) * smooth + 1); i = np.clip(q.astype(int), 0, len(p) - 2); f = (q - i)[:, None]
            g = lambda k: p[np.clip(i + k, 0, len(p) - 1)]
            p = 0.5 * (2 * g(0) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f ** 2 + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * f ** 3); r = np.interp(q, t, r)
        d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        u = np.cross(d[0], (0, 0, 1) if abs(d[0][2]) < 0.9 else (1, 0, 0)); u /= np.linalg.norm(u); rows = []
        for i in range(len(p)):
            u = u - d[i] * (u @ d[i]); u /= np.linalg.norm(u) + 1e-9; w = np.cross(d[i], u)
            a = np.linspace(0, T, n, endpoint=False) + twist * i
            rows.append(p[i] + r[i] * (np.cos(a)[:, None] * u + flat * np.sin(a)[:, None] * w))
        s.grid(rows, (False, True), (True, True))

    def blob(s, at, size, seed=0, rough=0.18, n=14, scale=1.2, flat=None):
        """A rounded boulder or cloud. size: (x, y, z) half sizes."""
        u, v = np.meshgrid(np.linspace(0, T, n * 2, endpoint=False), np.linspace(0.02, math.pi - 0.02, n))
        d = np.stack([np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), -np.cos(v)], -1)
        k = 1 + rough * 2 * fbm((d * scale + seed * 3.7).astype(np.float32), 3, seed)[..., None]
        p = d * k * np.array(size)
        if flat is not None: p[..., 2] = np.maximum(p[..., 2], flat)
        s.grid(p + np.array(at), (False, True), (True, True))

    def box(s, at, size, turn=0.0, r=0.06, taper=1.0, tilt=0.0):
        """A block with rounded edges, standing on at."""
        x, y, h = size[0] / 2, size[1] / 2, size[2]; r = min(r, x * 0.45, y * 0.45, h * 0.45); rows = []
        for inset, z in ((r, 0), (r * 0.3, r * 0.3), (0, r), (0, h - r), (r * 0.3, h - r * 0.3), (r, h)):
            k = mix(1, taper, z / h); q = []
            for sx, sy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
                for t in (0, 0.5, 1):
                    a = (a0 + t) * math.pi / 2
                    q.append(((sx * (x - r) + (r - inset) * math.cos(a)) * k, (sy * (y - r) + (r - inset) * math.sin(a)) * k))
            q = np.array(q); c, w = math.cos(turn), math.sin(turn)
            rows.append(np.stack([at[0] + q[:, 0] * c - q[:, 1] * w, at[1] + q[:, 0] * w + q[:, 1] * c, at[2] + z + q[:, 1] * tilt], -1))
        s.grid(rows, (False, True), (True, True))

    def band(s, outer, inner, z0, z1, ch=0.02):
        """A flat ring between two loops with the same number of points."""
        o, i = np.asarray(outer, float), np.asarray(inner, float); d = i - o; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        rows = [np.c_[q, np.full(len(q), z)] for q, z in ((o, z0), (o, z1 - ch), (o + d * ch, z1), (i - d * ch, z1), (i, z1 - ch), (i, z0))]
        s.grid(rows, (False, True))

    def arc(s, r0, r1, z0, z1, a0=0.0, a1=T, n=96, ch=0.05):
        """A curved step or wall, whole or in part."""
        full = a1 - a0 > T - 1e-3; a = np.linspace(a0, a1, n, endpoint=not full); c, w = np.cos(a), np.sin(a)
        rows = [np.stack([r * c, r * w, np.full(n, z)], -1) for r, z in ((r0, z0), (r0, z1 - ch), (r0 + ch, z1), (r1 - ch, z1), (r1, z1 - ch), (r1, z0))]
        P = np.array(rows)[::-1]
        s.grid(P, (False, full))
        if not full:
            k = len(s.v) - len(rows) * n
            s.f += [tuple(k + i * n for i in range(6)), tuple(k + i * n + n - 1 for i in reversed(range(6)))]


def rrect(x, y, w, h, r=0.18, n=5):
    return [(x + sx * (w / 2 - r) + r * math.cos((a0 + t / n) * math.pi / 2), y + sy * (h / 2 - r) + r * math.sin((a0 + t / n) * math.pi / 2))
            for sx, sy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in range(n + 1)]
def inset(P, k):
    """An outline moved inwards by k metres (outwards when negative). Outlines run anticlockwise."""
    P = np.asarray(P, float); e = np.roll(P, -1, 0) - P; q = np.stack([-e[:, 1], e[:, 0]], -1); q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-9
    m = q + np.roll(q, 1, 0); m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-9; return P + m * (k / np.maximum((m * q).sum(1, keepdims=True), 0.5))


def dense(P, step=0.6):
    """The same outline with a point at least every step metres."""
    P = np.asarray(P, float); out = []
    for a, b in zip(P, np.roll(P, -1, 0)): n = max(1, int(np.ceil(np.linalg.norm(b - a) / step))); out += [a + (b - a) * i / n for i in range(n)]
    return np.array(out)
circle = lambda r, n=128, x=0, y=0: [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, T, n, endpoint=False)]


# ------------------------------------------------------------------ materials
def marble(name, a, b, vein, rough=0.25, scale=0.5, slab=0.2, veins=0.3):
    """Polished stone with soft veins; every slab its own shade."""
    m = bpy.data.materials.new(name); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry')
    big, w = N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise')
    off = N('ShaderNodeVectorMath'); off.operation = 'MULTIPLY_ADD'; off.inputs[1].default_value = (9, 7, 5); L(g.outputs['Random Per Island'], off.inputs[0]); L(g.outputs['Position'], off.inputs[2])
    for n, s, d, dist in ((big, scale, 6, 0.6), (w, scale * 1.6, 8, 1.6)):
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Distortion'].default_value = s, d, dist; L(off.outputs[0], n.inputs['Vector'])
    r1 = N('ShaderNodeValToRGB'); e = r1.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = 0.36, 0.64, rgb(a), rgb(b); L(big.outputs['Fac'], r1.inputs[0])
    r2 = N('ShaderNodeValToRGB'); e = r2.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = 0.47, (0, 0, 0, 1), 0.52, (0, 0, 0, 1); k = e.new(0.5); k.color = (veins,) * 3 + (1,); L(w.outputs['Fac'], r2.inputs[0])
    x, v = N('ShaderNodeMix'), N('ShaderNodeMix')
    for q in (x, v): q.data_type = 'RGBA'
    x.inputs[7].default_value = rgb(vein); L(r2.outputs[0], x.inputs[0]); L(r1.outputs[0], x.inputs[6])
    v.blend_type = 'MULTIPLY'; v.inputs[0].default_value = 1; h = N('ShaderNodeMapRange'); h.inputs['To Min'].default_value, h.inputs['To Max'].default_value = 1 - slab, 1 + slab
    L(g.outputs['Random Per Island'], h.inputs['Value']); L(x.outputs[2], v.inputs[6]); L(h.outputs[0], v.inputs[7]); L(v.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    return m


def molten(name, hot='#ffb040', warm='#d8330a', crust='#170c0b', scale=0.25, power=3.0, cover=0.5):
    """Lava: dark crust with glowing cracks and pools."""
    m = bpy.data.materials.new(name); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry')
    wa, add, vo, no = N('ShaderNodeTexNoise'), N('ShaderNodeVectorMath'), N('ShaderNodeTexVoronoi'), N('ShaderNodeTexNoise')
    wa.inputs['Scale'].default_value, wa.inputs['Detail'].default_value = scale * 1.7, 5; L(g.outputs['Position'], wa.inputs['Vector'])
    add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = (3.2, 3.2, 0); L(wa.outputs['Color'], add.inputs[0]); L(g.outputs['Position'], add.inputs[2])
    vo.feature, vo.inputs['Scale'].default_value = 'DISTANCE_TO_EDGE', scale * 1.5; L(add.outputs[0], vo.inputs['Vector'])
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = scale * 0.8, 6; L(g.outputs['Position'], no.inputs['Vector'])
    k = N('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = -(0.5 + cover); L(no.outputs['Fac'], k.inputs[0]); L(vo.outputs['Distance'], k.inputs[2])
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = 0.0, rgb(hot), 0.5, (0.006, 0.002, 0.002, 1); q = e.new(0.2); q.color = rgb(warm); q = e.new(0.36); q.color = tuple(np.array(rgb(warm)[:3]) * 0.12) + (1,)
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -0.62, 0.12; L(k.outputs[0], mr.inputs['Value']); L(mr.outputs[0], r.inputs[0])
    L(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = power
    p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value = rgb(crust), 0.7
    b, f = N('ShaderNodeBump'), N('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 2.2; f.inputs['Detail'].default_value = 8; L(g.outputs['Position'], f.inputs['Vector']); L(f.outputs['Fac'], b.inputs['Height']); b.inputs['Strength'].default_value = 0.6; L(b.outputs[0], p.inputs['Normal'])
    return m


def liquid(name, deep, foam, scale=0.5, rough=0.12, bump=0.5, much=0.55, glow=0.0):
    """Water seen from above, with soft lines of foam or light."""
    m = bpy.data.materials.new(name); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry')
    wa, add, vo = N('ShaderNodeTexNoise'), N('ShaderNodeVectorMath'), N('ShaderNodeTexVoronoi'); wa.inputs['Scale'].default_value = scale * 1.4; wa.inputs['Detail'].default_value = 5; L(g.outputs['Position'], wa.inputs['Vector'])
    add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = (2.4, 2.4, 0); L(wa.outputs['Color'], add.inputs[0]); L(g.outputs['Position'], add.inputs[2])
    vo.feature = 'SMOOTH_F1'; vo.inputs['Scale'].default_value = scale; L(add.outputs[0], vo.inputs['Vector'])
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = much, rgb(deep), 1.0, rgb(foam); L(vo.outputs['Distance'], r.inputs[0]); L(r.outputs[0], p.inputs['Base Color'])
    if glow: L(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow
    b, f = N('ShaderNodeBump'), N('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 1.3; f.inputs['Detail'].default_value = 4; L(g.outputs['Position'], f.inputs['Vector']); L(f.outputs['Fac'], b.inputs['Height']); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = 0.3; L(b.outputs[0], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = rough
    return m


# ------------------------------------------------------------------ the ground
class Ground:
    def __init__(s, name, draft=False):
        s.name, s.draft, s.rnd = name, draft, random.Random(sum(map(ord, name)))
        s.haze = ('#30303a', 0.6)  # what the far scenery fades into, and how much
        s.calm = 0.8  # how much colour the light may give the floor: monsters of any colour must stand out on it
        s.R, s.shape, s.reach, s.tone = 14.0, None, 46.0, 0.05  # tone: how light the middle of the floor is, the same everywhere
        s.info = dict(bright=1.25, exposure=1.0, sky=1.0, env=0.9, turn=0, fill=['#c8d0e0', '#4a4038', 0.6], shadow=0.55, shade='#000000', fog=None, specks=None)
        s.parts = {'floor': [], 'land': [], 'prop': []}

    # ---- light
    def sun(s, at, col='#ffe0b8', power=3.2, angle=0.04):
        """at: where it stands, Blender axes. The game gets the same sun for the monsters."""
        s.sunat = at
        li = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); li.data.energy, li.data.color, li.data.angle = power, rgb(col)[:3], angle
        li.rotation_euler = (-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(li)
        s.info['sun'] = dict(frm=0, color=col, power=power); s.info['sun'] = {'from': [at[0], at[2], -at[1]], 'color': col, 'power': round(power * 0.95, 2)}

    def lamp(s, at, col, power=200, size=0.4):
        li = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT')); li.data.energy, li.data.color, li.data.shadow_soft_size, li.location = power, rgb(col)[:3], size, at
        bpy.context.scene.collection.objects.link(li)

    def panorama(s, sky, light=1.0):
        s.pan = sky; h, w = sky.c.shape[:2]
        im = bpy.data.images.new('sky', w, h, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
        im.pixels.foreach_set(np.concatenate([sky.c[::-1], np.ones((h, w, 1), np.float32)], -1).astype(np.float32).ravel())
        wd = bpy.data.worlds.new('w'); bpy.context.scene.world = wd; nt, N, L = nodes(wd)
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); e = N('ShaderNodeTexEnvironment'); e.image = im; L(e.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = light

    # ---- shapes
    def add(s, geo, mat, part='prop', smooth=True, sharp=35, turn=True, ink=False):
        """ink: an inlay of the floor, which keeps its colour. turn: let Blender find out which side is outside."""
        me = bpy.data.meshes.new(part); me.from_pydata([tuple(map(float, v)) for v in geo.v], [], geo.f); me.materials.append(mat)
        if part == 'prop' and turn:
            b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        ob = bpy.data.objects.new(part, me); bpy.context.scene.collection.objects.link(ob); s.parts[part].append(ob); ob['ink'] = ink
        if smooth and part == 'prop' or smooth is True and isinstance(geo, Geo):
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
        return ob

    def floor(s, slab, panel, metal, R=14.0, glow=None, layout='rings', shape=None, star=8, rim=True, lines=True, step=1.45, runes=True):
        """The arena floor: slabs, twenty framed places, a medallion in the middle and a border. shape: a loop of points, or None for a circle."""
        rnd = s.rnd; s.shape = None if shape is None else np.asarray(shape, float); R = s.R = R if shape is None else float(np.abs(s.shape).max()) + 0.1
        metal = metal.copy(); q = metal.node_tree.nodes['Principled BSDF'].inputs; q['Metallic'].default_value, q['Roughness'].default_value = 0.45, 0.42  # seen from above it would only mirror the sky
        a, d, m, g = Mesh(), Mesh(), Geo(), Mesh(); end = R - 1.25 if shape is None else R * 1.45
        if layout == 'rings':
            r = 1.75
            while r < end - 0.05:
                w = step * rnd.uniform(0.85, 1.1); n = max(8, int(T * r / (step * 1.35))); off = rnd.random()
                for i in range(n): a.sector(r, min(r + w, end), (i + off) * T / n, (i + 1 + off) * T / n, -0.4, rnd.uniform(-0.05, -0.02), gap=0.035)
                r += w
        elif layout == 'hex':
            for i in range(-14, 15):
                for j in range(-14, 15): a.prism([((i + 0.5 * (j % 2)) * step * 1.732 + (step - 0.03) * math.cos(k * T / 6 + T / 12), j * step * 1.5 + (step - 0.03) * math.sin(k * T / 6 + T / 12)) for k in range(6)], -0.4, rnd.uniform(-0.04, -0.02), chamfer=0.03)
        elif layout == 'rock':  # one natural slab
            a.prism([(-R, -R), (R, -R), (R, R), (-R, R)], -0.4, -0.03)
        else:  # brick, grid, plank, diamond
            sx, sy = (step * 3.4, step * 0.42) if layout == 'plank' else (step * 1.5, step) if layout == 'brick' else (step, step); n = int(R * 1.5 / min(sx, sy)) + 2; c, w = (math.cos(T / 8), math.sin(T / 8)) if layout == 'diamond' else (1, 0)
            for i in range(-int(R * 1.5 / sx) - 2, int(R * 1.5 / sx) + 2):
                for j in range(-n, n):
                    x, y = (i + 0.5 + (0.5 * (j % 2) if layout == 'brick' else 0.37 * j % 1 if layout == 'plank' else 0)) * sx, (j + 0.5) * sy
                    if max(abs(x * c - y * w), abs(x * w + y * c)) < R + 1: a.prism([(u * c - v * w, u * w + v * c) for u, v in rrect(x, y, sx - 0.03, sy - 0.03, 0.03, 1)], -0.4, rnd.uniform(-0.05, -0.02), chamfer=0.025)
        if shape is None:
            n = 40
            for i in range(n): d.sector(R - 1.2, R, i * T / n, (i + 1) * T / n, -0.4, 0.0, gap=0.03)
            for r, w in ((R - 1.22, 0.05), (R - 0.12, 0.09)): m.band(circle(r + w), circle(r - w), -0.2, 0.03)
            if runes:
                for i in range(n * 2): glyph(g, (R - 0.66) * math.cos((i + 0.5) * T / n / 2), (R - 0.66) * math.sin((i + 0.5) * T / n / 2), (i + 0.5) * T / n / 2, 0.24, rnd, 0.03)
        elif rim:
            P = s.shape; b = Geo(); b.band(inset(P, 0.1), inset(P, 1.0), -0.2, 0.0); s.add(b, panel, 'floor', False); m.band(inset(P, 0.05), inset(P, 0.2), -0.2, 0.03); m.band(inset(P, 0.96), inset(P, 1.05), -0.2, 0.03)
            if runes:
                Q = dense(inset(P, 0.58), 0.12); k = 7
                for i in range(0, len(Q) - k, k): e = Q[(i + 1) % len(Q)] - Q[i]; glyph(g, *Q[i], math.atan2(e[1], e[0]) - T / 4, 0.22, rnd, 0.03)
        # The twenty places: a sunk panel, a frame, and corner pieces on the monsters' ones.
        for i, (x, y) in enumerate(ZONES + SPELLS):
            big = i < 10
            d.prism(rrect(x, y, 2.76, 2.98, 0.22), -0.3, 0.0, chamfer=0.02)
            m.band(rrect(x, y, 2.84, 3.06, 0.24), rrect(x, y, 2.72 if big else 2.76, 2.94 if big else 2.98, 0.2), -0.2, 0.035, 0.012)
            m.band(rrect(x, y, 2.08, 2.9, 0.12), rrect(x, y, 2.05, 2.87, 0.12), -0.2, 0.02, 0.006) if not big else None
            if big:
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        c = np.array([x + sx * 1.2, y + sy * 1.31]); m.band([c + np.array(q) * (sx, sy) for q in ((0.1, 0.1), (-0.34, 0.1), (-0.1, -0.1), (0.1, -0.34))][::sx * sy], [c + np.array(q) * (sx, sy) * 0.55 for q in ((0.1, 0.1), (-0.34, 0.1), (-0.1, -0.1), (0.1, -0.34))][::sx * sy], -0.1, 0.03, 0.01)
        # The middle: medallion with a star, a line to both sides.
        d.prism(circle(1.5, 48), -0.3, 0.0, chamfer=0.02)
        for r, w in ((1.52, 0.06), (1.18, 0.02), (0.44, 0.03)): m.band(circle(r + w, 96), circle(r - w, 96), -0.2, 0.035, 0.012)
        st = Mesh()
        for i in range(star * 2):
            t, long, w = i * T / star / 2 + T / 4, 1.1 if i % 2 == 0 else 0.72, 0.13 if i % 2 == 0 else 0.07; c, q = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
            st.prism([tuple(p) for p in (c * 0.46 - q * w * 0.4, c * 0.66 - q * w, c * long, c * 0.66 + q * w, c * 0.46 + q * w * 0.4)], -0.1, 0.035, chamfer=0.02)
        st.prism(circle(0.2, 24), -0.1, 0.06, chamfer=0.04)
        s.add(st, metal, 'floor', False, ink=True)
        if lines:
            for sg in (-1, 1):
                for y0 in (-0.24, 0.24): m.band([(sg * 1.75, y0 - 0.02), (sg * 9.6, y0 - 0.02), (sg * 9.6, y0 + 0.02), (sg * 1.75, y0 + 0.02)][::sg], [(sg * 1.76, y0), (sg * 9.59, y0), (sg * 9.59, y0), (sg * 1.76, y0)][::sg], -0.1, 0.02, 0.004)
                for i in range(6): d.prism([(sg * (2.6 + i * 1.28) + dx, dy) for dx, dy in ((0.16, 0), (0, 0.16), (-0.16, 0), (0, -0.16))], -0.1, 0.02, chamfer=0.02)
                d.prism(circle(0.62, 32, sg * 9.75, 0), -0.2, 0.0, chamfer=0.02); m.band(circle(0.66, 48, sg * 9.75, 0), circle(0.56, 48, sg * 9.75, 0), -0.1, 0.03, 0.01)
        s.add(a, slab, 'floor', False); s.add(d, panel, 'floor', False); s.add(m, metal, 'floor', ink=True); s.add(g, glow or metal, 'floor', False, ink=True)
        b = Mesh(); b.prism([(-R, -R), (R, -R), (R, R), (-R, R)], -0.6, -0.09); s.add(b, plain('joint', '#0b090a', 0, 0.9), 'floor', False)

    def edge(s, mat, metal, depth=2.2, steps=2, wide=0.7, flare=0.0, rough=0.0):
        """The side of the platform: a lip and steps down (rough = 0), or a broken cliff."""
        P = dense(s.shape, 0.8 if not rough else 0.5) if s.shape is not None else np.array(circle(s.R, 96)); g, h = Geo(), Geo(); row = lambda q, z: np.c_[inset(P, -q), np.full(len(P), z)]
        if rough:
            rows = [np.c_[P, np.zeros(len(P))]]
            for i, k in enumerate(np.linspace(0, 1, 9)[1:]):
                q = row(flare * k + 0.1, -depth * k); n = noise((q * [0.8, 0.8, 1.6]).astype(np.float32), 4) + 0.6 * noise((q * 2.3).astype(np.float32), 5); q[:, :2] += (q[:, :2] / np.linalg.norm(q[:, :2], axis=1, keepdims=True)) * (n * rough * min(1, k * 4))[:, None]; rows.append(q)
            g.grid(rows[::-1], (False, True))
        else:
            h.grid([row(q, z) for q, z in ((0.0, 0.0), (0.06, -0.03), (0.08, -0.12), (0.08, -0.34))][::-1], (False, True)); rows = [(0.02, -0.3), (0.02, -0.5)]; o, z, k = 0.02, -0.5, (depth - 0.5) / steps
            for i in range(steps): rows += [(o + wide - 0.05, z), (o + wide, z - 0.05), (o + wide + flare, z - k)]; o += wide + flare; z -= k
            g.grid([row(q, z) for q, z in rows][::-1], (False, True)); s.add(h, metal, turn=False)
        s.add(g, mat, turn=False)

    def ground(s, mat, height, n=(112, 26), r0=None, r1=None):
        """The land around: height(x, y, r, angle) in metres, as an array function."""
        a = np.linspace(0, T, n[0], endpoint=False); r = np.linspace(0, 1, n[1]) ** 1.25; r0, r1 = r0 or s.R - 1.5, r1 or s.reach
        A, Q = np.meshgrid(a, r0 + (r1 - r0) * r); x, y = Q * np.cos(A), Q * np.sin(A); g = Geo(); g.grid(np.stack([x, y, height(x, y, Q, A)], -1), (False, True)); return s.add(g, mat, 'land')

    def column(s, stone_, metal, x, y, z, h, r=0.62, broken=False, n=12):
        g, k = Geo(), Geo(); top = h if not broken else h * s.rnd.uniform(0.35, 0.7)
        g.box((x, y, z), (r * 3, r * 3, 0.4), r=0.08)
        g.lathe([(r * 1.35, 0.4), (r * 1.42, 0.5), (r * 1.35, 0.62), (r * 1.08, 0.7), (r, 0.85), (r * 0.97, top * 0.5), (r * 0.86, top - (0 if broken else 0.8))] + ([] if broken else [(r * 0.95, h - 0.7), (r * 1.3, h - 0.35)]), (x, y, z), n * 2, lambda a, t: 1 - 0.06 * (np.cos(a * n) > 0.2) * (0.12 < t < 0.9))
        if not broken: g.box((x, y, z + h - 0.35), (r * 2.9, r * 2.9, 0.42), r=0.07); k.lathe([(r * 1.0, 0), (r * 1.09, 0.05), (r * 1.09, 0.14), (r * 0.98, 0.19)], (x, y, z + h - 0.98), n * 2)
        k.lathe([(r * 1.1, 0), (r * 1.18, 0.05), (r * 1.18, 0.12), (r * 1.05, 0.17)], (x, y, z + 0.72), n * 2)
        s.add(g, stone_); s.add(k, metal)

    def brazier(s, metal, fire, x, y, z=0.0, k=1.0, power=260, col='#ff8a3c'):
        g, f = Geo(), Geo()
        g.lathe([(0.62 * k, 0), (0.62 * k, 0.12 * k), (0.3 * k, 0.24 * k), (0.16 * k, 0.6 * k), (0.2 * k, 0.95 * k), (0.62 * k, 1.2 * k), (0.78 * k, 1.42 * k), (0.72 * k, 1.44 * k), (0.5 * k, 1.3 * k)], (x, y, z), 20)
        f.lathe([(0.5 * k, 1.32 * k), (0.52 * k, 1.5 * k), (0.4 * k, 1.8 * k), (0.2 * k, 2.15 * k), (0.02, 2.5 * k)], (x, y, z), 14, lambda a, t: 1 + 0.16 * np.sin(a * 3 + t * 5))
        s.add(g, metal); s.add(f, fire); s.lamp((x, y, z + 2.4 * k), col, power * k)

    def guardian(s, stone_, metal, glow, x, y, z, h, face=None):
        """A hooded stone sentinel with a sword before it."""
        a = face if face is not None else math.atan2(-y, -x); u = h / 7.0; g, e, b = Geo(), Geo(), Geo(); c, w = math.cos(a), math.sin(a); at = lambda f, sd, up: (x + (f * c - sd * w) * u, y + (f * w + sd * c) * u, z + up * u)
        g.box((x, y, z), (3.0 * u, 3.0 * u, 0.7 * u), a, 0.12 * u); g.box((x, y, z + 0.7 * u), (2.5 * u, 2.5 * u, 0.3 * u), a, 0.08 * u)
        fold = lambda t, k: 1 + 0.05 * np.cos(t * 11) * (1 - k * 0.9) + 0.03 * np.cos(t * 5 + 1) * (1 - k)
        g.lathe([(1.12 * u, 0), (1.02 * u, 0.4 * u), (0.86 * u, 1.6 * u), (0.76 * u, 2.6 * u), (0.8 * u, 3.4 * u), (0.95 * u, 4.1 * u), (0.98 * u, 4.5 * u), (0.8 * u, 4.85 * u), (0.42 * u, 5.05 * u)], (x, y, z + u), 40, fold, (0.72, 1.12), a)
        g.lathe([(0.3 * u, 4.6 * u), (0.46 * u, 4.95 * u), (0.5 * u, 5.35 * u), (0.42 * u, 5.75 * u), (0.22 * u, 6.05 * u), (0.03 * u, 6.2 * u)], (x, y, z + u), 22, lambda t, k: 1 - 0.3 * np.exp(-(((t + math.pi) % T - math.pi) / 0.42) ** 2) * (0.78 < k < 0.97), (1.05, 0.92), a)
        for sd in (-1, 1):
            g.tube([at(0, sd * 0.92, 5.4), at(0.42, sd * 1.08, 4.5), at(0.86, sd * 0.62, 3.95), at(1.02, sd * 0.1, 3.95)], np.array([0.36, 0.34, 0.27, 0.17]) * u, 12, smooth=4)
            b.blob(at(0.42, sd * 0.14, 6.4), (0.05 * u,) * 3, n=6, rough=0); g.blob(at(0, sd * 0.95, 5.45), (0.5 * u, 0.5 * u, 0.4 * u), sd + 2, 0.04, 10)
        e.box(at(1.06, 0, 1.0), (0.09 * u, 0.36 * u, 2.7 * u), a, 0.03 * u); e.box(at(1.06, 0, 3.7), (0.16 * u, 1.3 * u, 0.18 * u), a, 0.05 * u); e.tube([at(1.06, 0, 3.85), at(1.06, 0, 4.7)], 0.08 * u, 8); e.blob(at(1.06, 0, 4.78), (0.15 * u,) * 3, n=8, rough=0)
        s.add(g, stone_); s.add(e, metal); s.add(b, glow)

    def rocks(s, mat, n, r0, r1, z, size=(0.4, 1.6), part='prop', front=True, seg=9, tall=0.8):
        g = Geo()
        for i in range(n):
            a, r, k = s.rnd.uniform(0, T), s.rnd.uniform(r0, r1), s.rnd.uniform(*size); x, y = r * math.cos(a), r * math.sin(a)
            if not front and y < -8 and abs(x) < 15: k *= 0.5
            g.blob((x, y, z), (k * s.rnd.uniform(0.8, 1.3), k * s.rnd.uniform(0.8, 1.3), k * tall * s.rnd.uniform(0.7, 1.4)), i, 0.28, seg, 1.5)
        s.add(g, mat, part, sharp=60)

    # ---- pictures
    def camera(s, at, look, lens=None, ortho=None):
        sc = bpy.context.scene; cam = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
        if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
        sc.camera = cam; cam.location = at; cam.data.clip_end = 500; cam.data.type = 'ORTHO' if ortho else 'PERSP'
        if ortho: cam.data.ortho_scale = ortho; cam.rotation_euler = (0, 0, 0)
        else: cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(lens); cam.rotation_euler = (Vector(look) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()

    def shoot(s, w, h, spp, clear=False):
        """Render to linear light, as an array with the top row first."""
        sc = bpy.context.scene; r = sc.render; f = f'/tmp/ground_{s.name}.exr'; sc.cycles.samples = spp; r.resolution_x, r.resolution_y, r.film_transparent = w, h, clear
        r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth, r.filepath = 'OPEN_EXR', 'RGBA', '16', f; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f); im.colorspace_settings.name = 'Linear Rec.709'; p = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); os.remove(f)
        return p.reshape(h, w, 4)[::-1].copy()

    def image(s, name, a):
        """Array (top row first, linear) -> packed sRGB picture for the model file."""
        h, w = a.shape[:2]; c = np.clip(a[..., :3], 0, 1); c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055); al = a[..., 3:] if a.shape[2] == 4 else np.ones((h, w, 1), np.float32)
        im = bpy.data.images.new(name, w, h, alpha=a.shape[2] == 4); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.concatenate([c, al], -1)[::-1].astype(np.float32).ravel()); im.pack(); return im

    def finish(s):
        t0, d = time.time(), s.draft; sc = bpy.context.scene; px, lp, bp = (768, 512, 1024) if d else (1792, 1024, 1792); say = lambda *a: print(s.name, f'{time.time() - t0:.0f}s', *a, flush=True)
        setup(16); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0; sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces, sc.cycles.sample_clamp_indirect = 3, 2, 1, 3; sc.cycles.adaptive_threshold = 0.08
        for m in bpy.data.materials:  # fine enough for these pictures, and three times quicker
            for n in (m.node_tree.nodes if m.use_nodes else []):
                if n.type == 'TEX_NOISE': n.inputs['Detail'].default_value = min(n.inputs['Detail'].default_value, 3.5)
        P = s.parts; k = s.haze; done = set()
        for o in P['prop'] + P['land']:  # far things fade into the haze
            for m in o.data.materials:
                if m.name in done: continue
                done.add(m.name); nt, N, L = nodes(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket; g, v, r, e, x = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'), N('ShaderNodeMapRange'), N('ShaderNodeEmission'), N('ShaderNodeMixShader')
                v.operation = 'LENGTH'; L(g.outputs['Position'], v.inputs[0]); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Max'].default_value = 17, 46, k[1]; L(v.outputs['Value'], r.inputs['Value']); e.inputs[0].default_value = rgb(k[0]); L(r.outputs[0], x.inputs[0]); L(src, x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0])
        for o in P['prop'] + P['land']: o.visible_camera = False
        s.camera((0, 0, 30), None, ortho=1.6 * s.R); q = s.shoot(256, 256, 2)[..., :3] @ np.array([0.21, 0.72, 0.07], np.float32); k = s.tone / float(np.median(q)); say('light x', round(k, 2))
        for o in bpy.data.objects:
            if o.type == 'LIGHT': o.data.energy *= k
        next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value *= k
        s.camera((0, 0, 30), None, ortho=2 * s.R); fl = s.shoot(px, px, 3 if d else 5)[..., :3]; g = (fl @ np.array([0.21, 0.72, 0.07], np.float32))[..., None]; fl = mix(fl, g, s.calm * (1 - s.ink(px))); say('floor')
        loop = [tuple(q) for q in s.shape] if s.shape is not None else circle(s.R, 96); me = bpy.data.meshes.new('floor'); me.from_pydata([(x, y, 0) for x, y in loop], [], [tuple(range(len(loop)))]); fo = bpy.data.objects.new('floor', me); sc.collection.objects.link(fo); me.materials.append(plain('bounce', '#55524f', 0, 0.8))
        for o in P['floor']: bpy.data.objects.remove(o)  # it reaches beyond the outline, so a plain sheet takes its place for the rest
        P['floor'] = [fo]
        if P['land']:
            for o in P['prop'] + P['floor']: o.visible_camera = False
            for o in P['land']: o.visible_camera = True
            s.camera((0, 0, 60), None, ortho=2 * s.reach); la = s.shoot(lp, lp, 3 if d else 5, True); say('land')
            y, x = np.mgrid[0:lp, 0:lp]; r = np.hypot(x - lp / 2 + 0.5, y - lp / 2 + 0.5) / (lp / 2) * s.reach; la[..., :3] /= np.maximum(la[..., 3:], 0.01); la[..., 3] = 1 - ease(r, s.reach * 0.74, s.reach * 0.985)
        for o in P['land'] + P['floor'] + P['prop']: o.visible_camera = True
        # Props: one object, one texture.
        bpy.ops.object.select_all(action='DESELECT'); share = []
        for o in P['prop']:
            o.select_set(True); co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); r = np.linalg.norm(co.reshape(-1, 3)[:, :2], axis=1); share.append(np.full(len(r), np.clip(17 / np.median(r), 0.36, 1)))
        prop = P['prop'][0]; bpy.context.view_layer.objects.active = prop
        if len(P['prop']) > 1: bpy.ops.object.join()
        co = np.empty(len(prop.data.vertices) * 3); prop.data.vertices.foreach_get('co', co); prop.data.vertices.foreach_set('co', (co.reshape(-1, 3) * np.concatenate(share)[:, None]).ravel())  # far things get less of the picture
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.001, area_weight=0.3); bpy.ops.object.mode_set(mode='OBJECT'); prop.data.vertices.foreach_set('co', co); prop.data.update()
        tris = sum(len(p.vertices) - 2 for p in prop.data.polygons); say('unwrapped', tris, 'triangles')
        im = bpy.data.images.new('bake', bp, bp, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
        for m in prop.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
        sc.cycles.samples = 3 if d else 5; sc.render.bake.margin = 6; sc.render.use_persistent_data = False;  # a kept scene bakes black
        say(bpy.ops.object.bake(type='COMBINED', use_clear=False, target='IMAGE_TEXTURES', save_mode='INTERNAL')); pr = np.empty(bp * bp * 4, np.float32); im.pixels.foreach_get(pr); pr = pr.reshape(bp, bp, 4)[::-1, :, :3]; say('baked')
        # The simple meshes the game loads.
        for o in list(bpy.data.objects):
            if o is not prop and o is not fo and o.type in ('MESH', 'LIGHT') and o not in P['land']: bpy.data.objects.remove(o)
        def show(o, name, pic, blend=False):
            m = bpy.data.materials.new(name); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; x = N('ShaderNodeTexImage'); x.image = pic; L(x.outputs[0], p.inputs['Base Color'])
            if blend: L(x.outputs[1], p.inputs['Alpha']); m.surface_render_method = 'BLENDED'
            o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); return m, x
        def flat(o, half):
            uv = o.data.uv_layers.new(name='UVMap') if not o.data.uv_layers else o.data.uv_layers[0]; co = np.array([o.data.vertices[l.vertex_index].co[:2] for l in o.data.loops]); uv.data.foreach_set('uv', ((co / half + 1) / 2).ravel())
        flat(fo, s.R)
        out = [show(fo, 'floor', s.image('floor', fl)), show(prop, 'props', s.image('props', pr))]
        land = None
        if P['land']:
            bpy.ops.object.select_all(action='DESELECT')
            for o in P['land']: o.select_set(True)
            land = P['land'][0]; bpy.context.view_layer.objects.active = land
            if len(P['land']) > 1: bpy.ops.object.join()
            flat(land, s.reach); out.append(show(land, 'land', s.image('land', la), True))
        to = os.path.join(ROOT, 'assets/grounds', s.name); os.makedirs(to, exist_ok=True)
        bpy.ops.object.select_all(action='SELECT')
        glb = os.path.join(to, 'ground.glb'); bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=False, export_normals=False, export_image_format='WEBP', export_image_quality=80, export_animations=False, export_yup=True, export_cameras=False, export_lights=False, export_apply=True)
        from PIL import Image
        c = np.clip(s.pan.c, 0, 1); c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055); Image.fromarray((c * 255 + 0.5).astype(np.uint8)).save(os.path.join(to, 'sky.webp'), quality=84, method=5)
        s.info['tris'] = tris + (sum(len(p.vertices) - 2 for p in land.data.polygons) if land else 0); json.dump(s.info, open(os.path.join(to, 'ground.json'), 'w'), indent=1)
        kb = [os.path.getsize(os.path.join(to, f)) >> 10 for f in ('ground.glb', 'sky.webp')]; say('written', kb, 'KB,', s.info['tris'], 'triangles'); s.look(out)

    def ink(s, px):
        """Where the floor's inlays are: 1 there, 0 on stone."""
        sc = bpy.context.scene; kept = []; flat = {}
        for k in (0, 1): m = bpy.data.materials.new('ink'); nt, N, L = nodes(m); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (k, k, k, 1); L(e.outputs[0], nt.nodes['Material Output'].inputs[0]); flat[k] = m
        for o in s.parts['floor']: kept.append((o, o.data.materials[0])); o.data.materials[0] = flat[int(o['ink'])]
        sc.cycles.use_denoising = False; a = s.shoot(px, px, 4)[..., :1]; sc.cycles.use_denoising = True
        for o, m in kept: o.data.materials[0] = m
        return np.clip(a, 0, 1)

    def look(s, mats):
        """What the game will show: the same flat pictures and the same tone curve as three.js, from the player's seat and from a battle camera."""
        sc = bpy.context.scene
        for m, x in mats:
            nt, N, L = m.node_tree, m.node_tree.nodes.new, m.node_tree.links.new; e = N('ShaderNodeEmission'); L(x.outputs[0], e.inputs[0]); e.inputs[1].default_value = s.info['bright']; o = nt.nodes['Material Output']
            if m.name.startswith('land'): t, k = N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); L(x.outputs[1], k.inputs[0]); L(t.outputs[0], k.inputs[1]); L(e.outputs[0], k.inputs[2]); L(k.outputs[0], o.inputs[0])
            else: L(e.outputs[0], o.inputs[0])
        nt = sc.world.node_tree; next(n for n in nt.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value = s.info['sky']; sc.cycles.use_denoising = False
        def aces(c):
            c = np.maximum(c, 0) * s.info['exposure'] / 0.6; A = np.array([[0.59719, 0.35458, 0.04823], [0.076, 0.90834, 0.01566], [0.0284, 0.13383, 0.83777]]); B = np.array([[1.60475, -0.53108, -0.07367], [-0.10208, 1.10813, -0.00605], [-0.00327, -0.07276, 1.07602]])
            c = c @ A.T; c = (c * (c + 0.0245786) - 0.000090537) / (c * (0.983729 * c + 0.4329510) + 0.238081); c = np.clip(c @ B.T, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
        pics = []
        for at, to, fov in (((0, -21.5, 25.5), (0, -0.6, 0), 32), ((11, -7.5, 5.6), (-1.5, 1.5, 1.2), 34), ((-10, 8.5, 5.2), (1, -1, 1.3), 34)):
            s.camera(at, to, fov); pics.append(aces(s.shoot(1120, 630, 6)[..., :3]))
        from PIL import Image
        a = np.concatenate([pics[0], np.concatenate(pics[1:], 0)[::2, ::2]], 1); Image.fromarray((a * 255).astype(np.uint8)).save(os.path.join(ROOT, 'build/grounds', f'{s.name}.png')); print(s.name, 'finished', flush=True)


# ------------------------------------------------------------------ the themes
def arena(G):
    """A dark colosseum at dusk, bronze set into slate, sentinels all round."""
    k = Sky(); k.fade((-1, '#0d0c12'), (-0.12, '#231c22'), (0.0, '#c8713c', 1.3), (0.1, '#a5564a'), (0.3, '#4a3a5c'), (1, '#121830')); at = (-10, 11, 12)
    k.light((-10, 11, 2.6), '#ffb060', 2.2, 1.2, 5, 9); k.clouds('#ff9a5c', '#4a2c40', 0.42, 2.0, 0.03, 0.6); k.hills('#2a1c26', 7, -2, haze='#b0624a'); k.hills('#17121b', 6, -4, seed=11, haze='#5a3238')
    G.panorama(k, 0.95); G.sun(at, '#ffd0a0', 3.4)
    slab, dark, wall, br, fire, glow = stone('slab', '#6a6568', '#454149', 0.5, 0.9, 0.16, cracks=0.35), stone('dark', '#25262e', '#1a1b22', 0.4, 1.2, 0.05, cracks=0), stone('wall', '#75685f', '#5a4f4b', 0.75, 0.8, 0.3, cracks=0.3), plain('bronze', '#b5793a', 1, 0.3, bump=0.05), plain('fire', '#ff8a2c', glow=1.1), plain('eye', '#ffb050', glow=1.2)
    G.floor(slab, dark, br); G.edge(wall, br, 2.4, 3, 0.75)
    G.ground(stone('sand', '#4a3f3a', '#39302f', 0.9, 0.5, 0.4, cracks=0.4), lambda x, y, r, a: -2.35 + 0.12 * noise(np.stack([x, y, x * 0], -1) * 0.5))
    g, m = Geo(), Geo()
    for i in range(6):  # the stands: tiers all round, lower in front
        r = 19.5 + i * 1.7; g.arc(r, r + 1.8, -2.6, -1.4 + i * 0.95, n=96, ch=0.08)
    for r, z in ((19.46, -1.45),): m.arc(r - 0.05, r + 0.12, z - 0.1, z + 0.12, n=120, ch=0.02)
    for a in np.linspace(0, T, 8, endpoint=False) + T / 16:  # stairs up through the tiers
        for i in range(11): r = 18.9 + i * 0.85; g.arc(r, r + 0.86, -2.5, -1.45 + i * 0.52, a - 1.0 / r, a + 1.0 / r, 3, 0.04)
    G.add(g, wall); G.add(m, br)
    for i in range(14):
        a = i * T / 14 + T / 28; x, y = 30.5 * math.cos(a), 30.5 * math.sin(a); G.column(wall, br, x, y, 3.2, 7 if y > -6 else 4, 0.8, broken=i % 5 == 3)
    for a in (0.62, 2.52, 1.25, 1.89): G.guardian(wall, br, glow, 17 * math.cos(a), 17 * math.sin(a), -2.35, 9.5)
    for a in (-0.62, math.pi + 0.62): G.guardian(wall, br, glow, 18.2 * math.cos(a), 18.2 * math.sin(a), -2.35, 7)
    for a in (0.0, 0.93, 2.21, math.pi, 1.571, -0.95, -2.19): G.brazier(br, fire, 13.1 * math.cos(a), 13.1 * math.sin(a), 0, 0.72, 150)
    G.info.update(fill=['#b8a8c0', '#4a3830', 0.65], fog=['#5a3a3c', 46, 120], specks=dict(n=130, color='#ffb070', light=1.4, speed=0.35, size=0.07, sway=0.7))


def polar(r, a, z=0.0): return (r * math.cos(a), r * math.sin(a), z)
def swell(x, y, k, seed=0): return noise(np.stack([x * k, y * k, x * 0 + seed], -1), seed)


def hexes(G, mat, spots, z=-5, part='prop'):
    """Basalt: clusters of six-sided columns. spots: (x, y, radius of the cluster, height)."""
    g = Geo()
    for x, y, R, h in spots:
        k = 0.95
        for i in range(-4, 5):
            for j in range(-4, 5):
                px, py = (i + 0.5 * (j % 2)) * k * 1.74, j * k * 1.5; d = math.hypot(px, py)
                if d < R:
                    t = h * (1 - 0.55 * (d / R) ** 1.5) * G.rnd.uniform(0.82, 1.08) - z; g.lathe([(k * 0.98, 0), (k * 0.98, t - 0.1), (k * 0.86, t)], (x + px, y + py, z), 6, turn=math.pi / 6)
    G.add(g, mat, part, True, 20)


def ribs(G, mat, r=17, n=5, y0=-6.5, step=4.4, z=-4, high=10, thick=0.62, inward=6):
    g = Geo()
    for sg in (-1, 1):
        for i in range(n):
            y = y0 + i * step; k = 1 - 0.08 * abs(i - 2)
            g.tube([(sg * (r - 1), y, z), (sg * (r + 1.6), y + 0.2, z + high * 0.35), (sg * (r + 1.2), y + 0.5, high * 0.45), (sg * (r - 1.6), y + 0.9, high * 0.82 * k), (sg * (r - inward), y + 1.3, high * k)], np.array([1.0, 1.05, 0.9, 0.62, 0.1]) * thick, 14, 0.8, 7)
    G.add(g, mat)


def arches(G, stone_, metal, spots, w=3.4, h=6.5, z=0.0, thick=0.42, point=1.25):
    """Pointed arches: (x, y, direction it faces)."""
    g, m = Geo(), Geo()
    for x, y, a in spots:
        c, s_ = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2); P = lambda u, v: (x + c * u, y + s_ * u, z + v)
        for sg in (-1, 1):
            g.box(P(sg * w / 2, 0), (1.25, 1.25, 0.6), a, 0.08); g.tube([P(sg * w / 2, 0.5), P(sg * w / 2, h * 0.6), P(sg * w * 0.43, h * 0.78), P(sg * w * 0.24, h * 0.92), P(0, h * 0.86 * point)], thick, 10, smooth=4)
            m.lathe([(thick * 1.1, 0), (thick * 1.32, 0.08), (thick * 1.32, 0.2), (thick * 1.1, 0.28)], P(sg * w / 2, h * 0.56), 16)
        m.blob(P(0, h * 0.86 * point + 0.15), (0.4, 0.4, 0.5), n=8, rough=0)
    G.add(g, stone_); G.add(m, metal)


def dragon(G):
    """Basalt over a burning caldera, inside the ribs of something ancient."""
    k = Sky(); k.fade((-1, '#3a0c06'), (-0.15, '#8a2410', 1.1), (0.0, '#e0541c', 1.5), (0.12, '#7a2018'), (0.4, '#2a1016'), (1, '#0f090d'))
    k.clouds('#d8502a', '#2a0f12', 0.62, 2.2, 0.0, 0.95, flat=2); k.hills('#1c0b0d', 17, -4, 1.7, haze='#a03012'); k.hills('#100708', 9, -5, 2.5, 21, haze='#5a1a0c'); G.panorama(k, 1.0); G.calm = 0.62; G.sun((-3.5, 11, 14), '#ffd0a8', 3.0)
    slab, dark, rock, gold, bone, lava = stone('slab', '#4f4244', '#2f282c', 0.45, 0.9, 0.2, cracks=0.5), stone('dark', '#231a1e', '#17120f', 0.35, 1.2, 0.05, cracks=0), stone('rock', '#3c3032', '#241c20', 0.7, 0.8, 0.4, cracks=0.3), plain('gold', '#d8923a', 1, 0.27, bump=0.05), stone('bone', '#b8a184', '#8a7058', 0.5, 0.5, 0.25, cracks=0.2), molten('lava', power=1.0, scale=0.22, cover=0.55)
    G.floor(slab, dark, gold, star=6, glow=plain('rune', '#ff7a2a', glow=0.9)); G.edge(rock, gold, 5.4, 4, 0.55, 0.1); G.ground(lava, lambda x, y, r, a: -5 + 0.25 * swell(x, y, 0.3), r0=12)
    ribs(G, bone, 17.5, 5, -5.5, 4.6, -5.5, 11.5, 0.7, 6.5)
    sp = [(*polar(r, a)[:2], 3.4, h) for a, r, h in ((0.5, 26, 5), (1.0, 23.5, 3), (1.35, 26, 8), (1.8, 26, 6), (2.15, 23, 2.5), (2.65, 26, 6), (3.5, 24, 1), (5.9, 24, 1.5), (3.05, 25, 3), (0.1, 25.5, 3))] + [(-9, -21, 2.6, -2.5), (10, -20, 2.8, -2.8), (1, -22, 2.2, -3.4)]
    hexes(G, rock, sp, -5.5)
    g, h = Geo(), Geo()  # the skull behind the arena: two horns and a brow
    g.blob((0, 21.5, 0.5), (4.6, 4.2, 3.8), 3, 0.12, 18); g.blob((0, 17.6, -1.6), (2.7, 3.4, 1.8), 4, 0.08, 14)
    for sg in (-1, 1):
        g.tube([(sg * 2.6, 21, 3), (sg * 5.6, 21.5, 5.2), (sg * 8.0, 21, 8.0), (sg * 8.2, 19.5, 11.4), (sg * 6.6, 18, 13.6)], [1.25, 1.1, 0.8, 0.45, 0.06], 16, smooth=6); g.blob((sg * 2.5, 18.9, 1.2), (1.35, 1.2, 0.75), 5, 0.1, 10); h.blob((sg * 1.95, 17.75, 0.35), (0.55, 0.45, 0.4), 1, 0, 8)
        for i in range(4): g.tube([(sg * (0.6 + i * 0.55), 14.6 + i * 0.55, -2.3), (sg * (0.66 + i * 0.58), 14.4 + i * 0.55, -3.7)], [0.28, 0.03], 8)
    G.add(g, bone); G.add(h, plain('eyes', '#ff6a1c', glow=1.3)); G.rocks(rock, 26, 16, 30, -5.2, (0.5, 1.6))
    for a in (0.3, 1.2, 1.94, 2.84, -0.9, -2.24): G.brazier(gold, plain('fire', '#ff7a22', glow=1.1), *polar(13.1, a)[:2], 0, 0.72, 160, '#ff6a28')
    for x, y in ((18, 6), (-18, 6), (0, -19), (12, 18), (-12, 18)): G.lamp((x, y, -2.5), '#ff5a1c', 900, 2)
    G.info.update(fill=['#c08070', '#a03a18', 0.7], fog=['#6a1f12', 48, 120], specks=dict(n=220, color='#ff7a30', light=2.2, speed=0.9, size=0.075, sway=0.9))


def magician(G):
    """A violet marble observatory adrift among the stars."""
    k = Sky(); k.fade((-1, '#120b2c'), (-0.2, '#2a1a58'), (0.0, '#5a3a9c', 1.1), (0.2, '#241a56'), (1, '#070614'))
    k.stars(4200, power=2.2, band=[('#8a5cff', 0.7, 31), ('#ff7ac8', 0.32, 32), ('#6ad0ff', 0.4, 33)]); k.light((-14, 14, 9), '#dcd0ff', 3.2, 0.5, 2.2, 8); k.clouds('#a58ae0', '#3a2872', 0.4, 2.4, -0.16, 0.22, 8); G.panorama(k, 1.1); G.sun((-10, 10, 12), '#d6ccff', 2.6)
    slab, dark, wall, gold, glow = marble('slab', '#5c5480', '#3c3560', '#a894d8', 0.3, 0.3, 0.2, 0.22), marble('dark', '#1f1738', '#161029', '#5a4a90', 0.22, 0.5, 0.05, 0.15), marble('wall', '#8f80bc', '#6a5a98', '#d8ccf4', 0.35, 0.4, 0.1), plain('gold', '#e0b45c', 1, 0.24), plain('glow', '#b48cff', glow=1.0)
    G.calm = 0.45; G.floor(slab, dark, gold, star=12, glow=glow); G.edge(wall, gold, 3.4, 3, 0.6, -0.5); G.reach = 38
    G.ground(liquid('mist', '#120c2c', '#55409a', 0.12, 0.8, 0.2, 0.3, 0.1), lambda x, y, r, a: -9 + 1.2 * swell(x, y, 0.16), r0=10)
    g = Geo(); g.lathe([(0.3, -9), (3.5, -6.5), (7.5, -4.6), (12, -3.4), (14.8, -2.9)], (0, 0, 0), 48, lambda a, t: 1 + 0.05 * np.sin(a * 7)); G.add(g, wall)
    for i in range(12):
        a = T * i / 12 + T / 24
        if math.sin(a) > -0.5: G.column(wall, gold, *polar(15.2, a)[:2], -2.0, 8.4, 0.55, broken=False)
    for i in range(12):
        a = T * i / 12 + T / 24
        if math.sin(a) > -0.5 and math.sin(a + T / 12) > -0.5: q = Geo(); q.arc(14.7, 15.7, 6.3, 6.95, a, a + T / 12, 10, 0.08); G.add(q, wall); q = Geo(); q.arc(14.62, 14.74, 6.45, 6.62, a, a + T / 12, 10, 0.03); G.add(q, gold)
    m, w, b = Geo(), Geo(), Geo(); c = np.array((0, 23, 5.0))  # the orrery
    for r, tx, ty in ((9.6, 0.35, 0.1), (7.4, -0.5, 0.45), (5.2, 0.9, -0.3)):
        a = np.linspace(0, T, 72, endpoint=False); p = np.stack([np.cos(a), 0 * a, np.sin(a)], -1) * r; R = lambda t, i, j: np.array([[1 if u == v and u not in (i, j) else math.cos(t) if u == v else (-math.sin(t) if (u, v) == (i, j) else math.sin(t) if (u, v) == (j, i) else 0) for v in range(3)] for u in range(3)])
        p = p @ R(tx, 1, 2) @ R(ty, 0, 1) + c; d = np.roll(p, -1, 0) - p; m.grid([[pp + 0.17 * (math.cos(t) * np.array(u) + math.sin(t) * np.cross(dd / np.linalg.norm(dd), u)) for t in np.linspace(0, T, 8, endpoint=False)] for pp, dd, u in ((p[i], d[i], (p[i] - c) / r) for i in range(72))], (True, True)); w.blob(p[int(9 + r * 3)], (0.85, 0.85, 0.85), 1, 0.02, 12)
    b.blob(c, (1.9, 1.9, 1.9), 2, 0.02, 18); G.add(m, gold); G.add(w, wall); G.add(b, plain('star', '#ffd8a0', glow=1.0)); G.lamp(tuple(c - (0, 3, 0)), '#ffcf9a', 1500, 1.5)
    q = Geo()
    for i in range(14): a = G.rnd.uniform(0, T); q.blob(polar(G.rnd.uniform(20, 30), a, G.rnd.uniform(-7, 6 if math.sin(a) > -0.2 else -5)), (G.rnd.uniform(0.6, 1.8),) * 2 + (G.rnd.uniform(0.5, 1.2),), i, 0.3, 9)
    G.add(q, wall)
    cr = Geo()
    for a in (0.15, 0.75, 1.3, 1.84, 2.39, 2.99, -0.85, -2.29): x, y, _ = polar(13.05, a); cr.lathe([(0.02, 0.7), (0.3, 1.2), (0.3, 1.7), (0.02, 2.6)], (x, y, 0), 6); z = Geo(); z.lathe([(0.5, 0), (0.5, 0.12), (0.2, 0.25), (0.14, 0.5), (0.34, 0.8), (0.3, 0.84)], (x, y, 0), 18); G.add(z, gold); G.lamp((x, y, 2.1), '#a880ff', 130)
    G.add(cr, glow, sharp=20); G.info.update(fill=['#a99ae8', '#3a2a6a', 0.75], fog=['#2a1c58', 50, 130], specks=dict(n=170, color='#cdb4ff', light=1.6, speed=0.22, size=0.07, sway=0.8))


def shadow(G):
    """The roof of a moonlit temple."""
    k = Sky(); k.fade((-1, '#0b0d22'), (-0.15, '#1c2450'), (0.0, '#5a6cae', 1.0), (0.15, '#26305f'), (1, '#070916')); k.stars(2200, power=1.5); k.light((-18, 12, 7.5), '#e8ecff', 3.4, 0.55, 5.5, 9); k.clouds('#8f9cd0', '#1c2348', 0.42, 2.0, 0.0, 0.55, 14, 4); k.hills('#2a3566', 9, -3, 1.3, haze='#6a7ab8'); k.hills('#12173a', 8, -5, 2.0, 8, haze='#36417a'); G.panorama(k, 1.1); G.calm = 0.35; G.sun((-13, 4.5, 12), '#dbe0ff', 2.9)
    slab, dark, tile, wood, silver, red = stone('slab', '#4a4c6c', '#30324e', 0.42, 0.9, 0.14, cracks=0.25), stone('dark', '#191a30', '#111224', 0.35, 1.2, 0.04, cracks=0), stone('tile', '#4a5280', '#333a64', 0.35, 1.2, 0.12, cracks=0), stone('wood', '#3a2c38', '#261d28', 0.55, 1.4, 0.2, cracks=0), plain('silver', '#c4cbe4', 1, 0.28), stone('red', '#8a2430', '#64182a', 0.4, 1.2, 0.08, cracks=0)
    lamp = plain('lamp', '#ffc27a', glow=0.95); G.reach = 38
    P = rrect(0, 0, 26.6, 22, 1.2, 6); G.floor(slab, dark, silver, R=13.6, layout='brick', shape=P, star=4, step=1.7, glow=silver); G.edge(wood, silver, 1.6, 1, 0.5)
    t, rd = Geo(), Geo()  # tiled roofs falling away on all four sides
    for ax, (hx, hy) in enumerate(((13.6, 11.3), (11.3, 13.6))):
        for sg in (-1, 1):
            n = int(hx * 2 / 0.62) * 5 + 1; u = np.linspace(-hx, hx, n); wv = 0.13 * np.abs(np.sin(u / 0.62 * math.pi)); rows = []
            for q in np.linspace(0, 1, 7): o = 9.5 * q; z = -1.35 - 5.2 * q + 1.6 * q ** 3; X, Y = u * (1 + o / hx), np.full(n, sg * (hy + 0.2 + o)); rows.append(np.stack([X, Y, z + wv], -1) if ax == 0 else np.stack([Y, X, z + wv], -1))
            t.grid(rows if (sg > 0) == (ax == 0) else rows[::-1])
            for q in np.linspace(0, 1, 5)[1:]: o = 9.5 * q; z = -1.2 - 5.2 * q + 1.6 * q ** 3; e = [(-hx - o, sg * (hy + 0.2 + o), z), (hx + o, sg * (hy + 0.2 + o), z)]; e = e if ax == 0 else [(b, a, c) for a, b, c in e]; rd.tube(e, 0.1 if q < 1 else 0.24, 8)
    for sx in (-1, 1):
        for sy in (-1, 1): rd.tube([(sx * 13.5, sy * 11.2, -1.2), (sx * 17.5, sy * 15.2, -3.4), (sx * 21, sy * 18.8, -4.8), (sx * 23.6, sy * 21.4, -4.9), (sx * 25, sy * 22.8, -3.9)], [0.36, 0.36, 0.4, 0.42, 0.2], 12, smooth=4)
    G.add(t, tile, turn=False); G.add(rd, silver if False else tile)
    G.ground(liquid('mist', '#0f1430', '#56639c', 0.13, 0.8, 0.2, 0.2, 0.3), lambda x, y, r, a: -8.2 + 0.8 * swell(x, y, 0.2), r0=12)
    b, s2, l = Geo(), Geo(), Geo()  # the great gate behind the rival
    for sg in (-1, 1): b.tube([(sg * 5.8, 14.6, -2), (sg * 5.3, 14.6, 8.4)], 0.55, 18); s2.lathe([(0.66, 0), (0.72, 0.1), (0.72, 0.7), (0.6, 0.8)], (sg * 5.72, 14.6, -0.1), 18)
    b.box((0, 14.6, 6.1), (12.6, 0.55, 0.8), 0, 0.08); b.tube([(-8.6, 14.6, 9.5), (-4.5, 14.6, 8.75), (0, 14.6, 8.55), (4.5, 14.6, 8.75), (8.6, 14.6, 9.5)], 0.6, 14, 0.8, 6); s2.tube([(-9.1, 14.6, 10.2), (-4.7, 14.6, 9.35), (0, 14.6, 9.1), (4.7, 14.6, 9.35), (9.1, 14.6, 10.2)], 0.34, 12, 1.5, 6); s2.box((0, 14.25, 6.9), (1.5, 0.3, 1.75), 0, 0.08); G.add(b, red); G.add(s2, silver)
    for x, y in ((-12.1, 9.8), (12.1, 9.8), (-12.1, 0), (12.1, 0), (-12.1, -9.8), (12.1, -9.8), (-8, 10.2), (8, 10.2)):  # stone lanterns
        g = Geo(); g.lathe([(0.55, 0), (0.55, 0.16), (0.2, 0.3), (0.17, 0.95), (0.5, 1.1), (0.5, 1.2)], (x, y, 0), 6); g.lathe([(0.78, 1.85), (0.7, 1.95), (0.3, 2.25), (0.1, 2.4), (0.14, 2.55), (0.02, 2.75)], (x, y, 0), 6); G.add(g, wood if False else tile, sharp=25); l.lathe([(0.34, 1.2), (0.36, 1.5), (0.34, 1.86)], (x, y, 0), 12); G.lamp((x * 0.93, y * 0.93, 1.6), '#ffa858', 130)
    G.add(l, lamp); w = Geo()
    for sx, y, h in ((-1, 20, 9), (1, 21, 12)):  # pagodas beyond
        for i in range(4): r = 4.4 - i * 0.7; z = -7 + i * h / 3.6; w.lathe([(r * 1.5, z), (r * 1.46, z + 0.15), (r * 0.9, z + 0.8), (r * 0.62, z + 1.1), (r * 0.6, z + h / 3.6)], (sx * 21, y, 0), 4, turn=math.pi / 4)
    G.add(w, tile, sharp=20); G.info.update(fill=['#8f9ce0', '#2a2c5a', 0.75], fog=['#222b58', 50, 130], specks=dict(n=120, color='#c8d4ff', light=1.1, speed=0.18, size=0.08, sway=1.1))


def myth(G):
    """A golden temple above the clouds, early in the morning."""
    k = Sky(); k.fade((-1, '#e8d8c0'), (-0.1, '#f8d8a0', 1.05), (0.0, '#ffd488', 1.2), (0.1, '#f4c890'), (0.24, '#b8b4b4'), (0.45, '#6c98c8'), (1, '#2c5a9c')); at = (10, 12, 13); k.light((14, 15, 5), '#fff0c8', 3, 0.8, 5, 9); k.clouds('#fff4e0', '#c0a898', 0.55, 1.7, -0.12, 0.75, 4, 3); k.hills('#b89884', 8, -5, 1.6, haze='#f8d49c'); G.panorama(k, 0.55); G.calm = 0.0; G.sun(at, '#ffdca0', 3.6)
    slab, dark, wall, gold = marble('slab', '#a8977c', '#85735c', '#e8d4a0', 0.35, 0.4, 0.14), marble('dark', '#4a3a28', '#36291c', '#b08a4a', 0.3, 0.5, 0.05, 0.2), marble('wall', '#e4d6bc', '#c8b498', '#fff2d4', 0.45, 0.35, 0.06), plain('gold', '#f0b83c', 1, 0.24, bump=0.03)
    G.tone = 0.075; G.floor(slab, dark, gold, star=16); G.edge(wall, gold, 3.2, 4, 0.7); G.reach = 40
    G.ground(stone('cloud', '#fff4e4', '#d8ccd0', 0.95, 0.25, 0.3, cracks=0), lambda x, y, r, a: -6.5 + 1.9 * swell(x, y, 0.17) + 0.9 * swell(x, y, 0.42, 3), (150, 40), 14)
    for i in range(16):
        a = T * i / 16 + T / 32
        if math.sin(a) > -0.62: G.column(wall, gold, *polar(17.4, a)[:2], -3.2, 11.4, 0.72)
    for i in range(16):
        a, b = T * i / 16 + T / 32, T * (i + 1) / 16 + T / 32
        if math.sin(a) > -0.62 and math.sin(b) > -0.62 and i not in (0, 6): q, m = Geo(), Geo(); q.arc(16.7, 18.1, 8.15, 9.0, a, b, 8, 0.08); q.arc(16.5, 18.3, 9.0, 9.35, a, b, 8, 0.08); m.arc(16.62, 16.74, 8.4, 8.75, a, b, 8, 0.03); G.add(q, wall); G.add(m, gold)
    m, g = Geo(), Geo(); c = (0, 20.5, 6.6)  # the sun wheel
    a = np.linspace(0, T, 72, endpoint=False)
    for r, th in ((4.6, 0.34), (3.3, 0.16)): m.grid([[(math.cos(t) * (r + th * math.cos(u)), c[1] + th * math.sin(u), c[2] + math.sin(t) * (r + th * math.cos(u))) for u in np.linspace(0, T, 10, endpoint=False)] for t in a], (True, True))
    for i in range(16): t = i * T / 16; long = 8.2 if i % 2 == 0 else 6.6; m.tube([(math.cos(t) * r, c[1], c[2] + math.sin(t) * r) for r in (3.4, 5.2, long)], [0.16, 0.42, 0.03], 8, 0.5)
    m.blob(c, (2.0, 0.8, 2.0), 1, 0, 16); g.box((0, 20.5, -6), (7, 3, 6.6), 0, 0.2); G.add(m, gold); G.add(g, wall)
    for t in (0.52, 2.62): G.guardian(wall, gold, gold, *polar(16.9, t)[:2], -3.0, 9.5)
    for t in (0.0, math.pi, 1.2, 1.94, -0.8, -2.34): G.brazier(gold, plain('fire', '#ffb850', glow=1.2), *polar(13.05, t)[:2], 0, 0.72, 90, '#ffb060')
    q = Geo()
    for i in range(7): t = G.rnd.uniform(0.2, 2.9); q.blob(polar(G.rnd.uniform(28, 34), t, G.rnd.uniform(-6, -3)), (3.4, 3, 1.4), i, 0.25, 10)
    G.add(q, wall); G.info.update(fill=['#dce6f4', '#b09a78', 0.8], fog=['#ecd8bc', 55, 150], shadow=0.42, shade='#2a1a08', specks=dict(n=110, color='#ffe6a8', light=1.0, speed=0.2, size=0.07, sway=0.8))


def undead(G):
    """A roofless cathedral in jade fog."""
    k = Sky(); k.fade((-1, '#0c1c1a'), (-0.15, '#20443c'), (0.0, '#79b89c', 1.0), (0.14, '#35655a'), (0.5, '#122a2a'), (1, '#060f12')); k.light((-12, 17, 9), '#dcfff0', 3.0, 0.5, 4, 9); k.clouds('#a8d8c0', '#1c3c38', 0.5, 1.9, 0.0, 0.7, 6, 3); k.hills('#2c564c', 9, -4, 1.8, haze='#7ab89e'); G.panorama(k, 1.05); G.sun((-9, 11, 11), '#c8f4e0', 2.7)
    slab, dark, wall, bronze, glow, earth = stone('slab', '#56605e', '#38423f', 0.6, 0.9, 0.22, 0.0, 0.55), stone('dark', '#1a2424', '#121a1b', 0.4, 1.2, 0.06, cracks=0.1), stone('wall', '#6a7a72', '#47544f', 0.8, 0.7, 0.35, 0.1, 0.4), plain('bronze', '#8c9c5e', 1, 0.36, bump=0.1), plain('glow', '#7dffcf', glow=0.95), stone('earth', '#3a4640', '#27302c', 0.95, 0.7, 0.6, 0.05, 0.2)
    G.calm = 0.35; G.floor(slab, dark, bronze, star=8, glow=glow); G.edge(wall, bronze, 1.8, 2, 0.7); G.ground(earth, lambda x, y, r, a: -1.75 + 0.35 * swell(x, y, 0.3) + 0.1 * np.maximum(r - 22, 0))
    arches(G, wall, bronze, [(*polar(17.2, a)[:2], a) for a in (0.15, 0.6, 1.1, 1.57, 2.04, 2.54, 2.99)], 4.6, 9.5, -1.9, 0.5); g = Geo()
    for i in range(46):
        a, r = G.rnd.uniform(0, T), G.rnd.uniform(18.5, 30); x, y, _ = polar(r, a); f = G.rnd.uniform(-0.4, 0.4); h = G.rnd.uniform(0.9, 1.9); c, w = math.cos(f), math.sin(f); th = 0.3; n = 10
        L = [(-0.5, 0), (-0.5, h * 0.7)] + [(0.5 * math.cos(t), h * 0.7 + 0.5 * math.sin(t)) for t in np.linspace(math.pi, 0, n)] + [(0.5, h * 0.7), (0.5, 0)]; ti = G.rnd.uniform(-0.15, 0.15)
        g.grid([[(x + u * k * c - d * w, y + u * k * w + d * c + v * ti, -2 + v * (1 if k == 1 else 0.97)) for u, v in L] for d, k in ((-th / 2, 0.9), (-th / 2 + 0.05, 1), (th / 2 - 0.05, 1), (th / 2, 0.9))], (False, True), (True, True))
    G.add(g, wall); t = Geo()
    def branch(p, d, r, l, n):
        q = [np.array(p)]; e = np.array(d, float)
        for i in range(3): e = e + np.array([G.rnd.uniform(-0.35, 0.35) for _ in range(3)]); e /= np.linalg.norm(e); q.append(q[-1] + e * l / 3)
        t.tube(q, np.linspace(r, r * 0.55, 4), 7)
        if n:
            for _ in range(3): f = e + np.array([G.rnd.uniform(-0.9, 0.9) for _ in range(3)]); f[2] = abs(f[2]) * 0.7 + 0.15; branch(q[-1], f / np.linalg.norm(f), r * 0.55, l * 0.72, n - 1)
    for a, r, h in ((0.36, 21, 4.2), (0.85, 23, 4.8), (2.3, 22, 4.6), (2.8, 21, 4.0), (1.3, 25, 5), (3.5, 21, 2.4), (5.9, 21, 2.4)): branch(polar(r, a, -2), (0, 0, 1), 0.5, h, 3)
    G.add(t, stone('bark', '#2c3230', '#1a1f1e', 0.9, 2, 0.4, cracks=0))
    for a in (0.38, 1.33, 1.81, 2.76, -0.85, -2.29, 0, math.pi): x, y, _ = polar(13.05, a); m, l = Geo(), Geo(); m.lathe([(0.42, 0), (0.42, 0.1), (0.1, 0.25), (0.08, 2.0), (0.34, 2.1), (0.34, 2.16)], (x, y, 0), 14); m.lathe([(0.4, 2.75), (0.3, 2.9), (0.05, 3.15)], (x, y, 0), 8); l.lathe([(0.2, 2.16), (0.27, 2.4), (0.2, 2.76)], (x, y, 0), 10); G.add(m, bronze); G.add(l, glow); G.lamp((x * 0.95, y * 0.95, 2.4), '#7affd0', 100)
    for a in (0.87, 2.27): G.guardian(wall, bronze, glow, *polar(18.6, a)[:2], -1.9, 8)
    G.info.update(fill=['#a0d8c4', '#24443c', 0.75], fog=['#2f5a4e', 40, 105], specks=dict(n=130, color='#9cffd8', light=1.3, speed=0.25, size=0.085, sway=1.0))


def fish(G):
    """A drowned temple that rises from a stormy sea."""
    k = Sky(); k.fade((-1, '#0a2c48'), (-0.1, '#1c5a80'), (0.0, '#a8d8e4', 1.05), (0.12, '#5c94b8'), (0.5, '#244a78'), (1, '#122a50')); k.light((12, 16, 8), '#f0fbff', 3, 0.8, 4, 10); k.clouds('#e0f0f4', '#3c6080', 0.6, 1.8, 0.0, 0.85, 12, 3); k.hills('#3c6c88', 6, -3, 1.6, haze='#9ccadc'); G.panorama(k, 1.0); G.sun((9, 11, 12), '#f0f6ff', 3.0)
    slab, dark, wall, gold, coral, pearl = stone('slab', '#5c7688', '#3c5468', 0.35, 0.8, 0.16, cracks=0.35), stone('dark', '#152f48', '#0e2238', 0.25, 1.2, 0.05, cracks=0), stone('wall', '#8ea6ac', '#5f7c88', 0.6, 0.7, 0.3, 0.06, 0.35), plain('gold', '#e4c078', 1, 0.25), stone('coral', '#e0634c', '#b83a48', 0.55, 2, 0.4, cracks=0), marble('pearl', '#f0e4e0', '#d8c8d4', '#ffffff', 0.18, 0.5, 0.03)
    G.floor(slab, dark, gold, star=8); G.edge(wall, gold, 2.6, 3, 0.8); G.reach = 40; G.ground(liquid('sea', '#0b4a74', '#8fd8e4', 0.42, 0.1, 0.7, 0.5), lambda x, y, r, a: -1.9 + 0.35 * swell(x, y, 0.35))
    for i, a in enumerate((0.05, 0.42, 0.8, 1.2, 1.94, 2.34, 2.72, 3.1)): G.column(wall, gold, *polar(17 + (i % 3) * 1.6, a)[:2], -3, 10.5, 0.75, broken=i in (1, 4, 6))
    for a in (0.61, 2.53): q = Geo(); q.box(polar(22, a, -2.6), (5, 1.4, 1.3), a + 0.5, 0.15); G.add(q, wall)
    s2, m = Geo(), Geo(); u, v = np.meshgrid(np.linspace(-1.25, 1.25, 61), np.linspace(0, 1, 16))  # the great shell
    rr = 7.2 * np.sin(np.clip(v, 0, 1) * math.pi / 2) ** 0.8; rib = 1 + 0.05 * np.abs(np.sin(u * 14)); s2.grid(np.stack([rr * np.sin(u) * rib, 21 + 2.6 * np.cos(v * math.pi * 0.62) * 1.0 + 0.5 * np.abs(np.sin(u * 14)) * v, -1.6 + rr * np.cos(u) * rib + 0.2], -1)); G.add(s2, pearl, turn=False); m.blob((0, 18.6, 0.4), (1.5, 1.5, 1.5), 1, 0, 16); G.add(m, pearl)
    t = Geo()
    def grow(p, d, r, l, n):
        e = np.array(d) + [G.rnd.uniform(-0.3, 0.3) for _ in range(3)]; q = np.array(p) + e * l; t.tube([p, (np.array(p) + q) / 2 + [G.rnd.uniform(-0.12, 0.12) * l for _ in range(3)], q], [r, r * 0.85, r * 0.75], 6, smooth=2)
        if n: [grow(q, np.array(d) * 0.7 + [G.rnd.uniform(-0.7, 0.7), G.rnd.uniform(-0.7, 0.7), G.rnd.uniform(0.1, 0.6)], r * 0.72, l * 0.86, n - 1) for _ in range(3)]
        else: t.blob(q, (r, r, r), n=4, rough=0)
    for a, r in ((0.25, 16.3), (1.0, 18), (2.15, 18), (2.9, 16.3), (3.6, 17.5), (5.8, 17.5), (1.38, 23), (1.8, 24)): grow(polar(r, a, -2.4), (0, 0, 1), 0.34, 1.5 if math.sin(a) > -0.1 else 1.0, 3)
    G.add(t, coral); G.rocks(wall, 24, 18, 32, -2.2, (0.5, 1.7))
    for a in (0.3, 1.25, 1.89, 2.84, -0.85, -2.29): x, y, _ = polar(13.05, a); q, l = Geo(), Geo(); q.lathe([(0.5, 0), (0.5, 0.12), (0.2, 0.3), (0.15, 0.9), (0.45, 1.15), (0.42, 1.2)], (x, y, 0), 16); l.blob((x, y, 1.5), (0.4, 0.4, 0.4), 1, 0, 10); G.add(q, gold); G.add(l, plain('light', '#aef4ff', glow=1.0)); G.lamp((x * 0.95, y * 0.95, 1.9), '#8ae8ff', 80)
    G.info.update(fill=['#c4e4f4', '#1c5070', 0.75], fog=['#7ab0c8', 60, 170], specks=dict(n=140, color='#e4fbff', light=0.8, speed=0.3, size=0.07, sway=0.9))


def garden(G):
    """A royal glasshouse that the forest has taken back."""
    k = Sky(); k.fade((-1, '#24401f'), (-0.1, '#4c7838'), (0.0, '#dcecb8', 1.05), (0.15, '#a8d0b0'), (0.5, '#6aa4b8'), (1, '#3c7898')); k.light((10, 14, 12), '#fff4c8', 3, 0.9, 5, 10); k.clouds('#fffbe8', '#a8c0b0', 0.45, 1.8, 0.05, 0.8, 5, 3); k.hills('#4a7840', 13, -5, 2.6, haze='#b4d494', sharp=0); k.hills('#2c5428', 9, -5, 4, 12, haze='#6c9c54', sharp=0); G.panorama(k, 0.95); G.sun((12, 4, 13), '#fff0c0', 3.6)
    slab, dark, wall, gold, bark, leaf, pale, rose = stone('slab', '#666a58', '#484c40', 0.6, 0.8, 0.2, 0.05, 0.4), stone('dark', '#22331f', '#182617', 0.45, 1.2, 0.06, cracks=0), stone('wall', '#b4b096', '#8c8c74', 0.7, 0.7, 0.3, 0.16, 0.3), plain('gold', '#c8b050', 1, 0.3, bump=0.05), stone('bark', '#5c4430', '#3c2c20', 0.9, 1.4, 0.6, 0.12, 0), stone('leaf', '#78b050', '#3c7c34', 0.6, 2.6, 1.0, cracks=0), stone('leaf2', '#b8d468', '#74a844', 0.6, 2.6, 1.0, cracks=0), stone('rose', '#d8587c', '#b03058', 0.6, 3, 0.4, cracks=0)
    G.tone = 0.066; G.floor(slab, dark, gold, star=5); G.edge(wall, gold, 1.8, 2, 0.8); G.ground(stone('grass', '#6c9c44', '#4a7830', 0.95, 1.1, 1.0, cracks=0), lambda x, y, r, a: -1.7 + 0.5 * swell(x, y, 0.25) + 0.12 * np.maximum(r - 20, 0))
    m = Geo()
    for i in range(14):  # iron ribs of the broken dome
        a = T * i / 14 + T / 28
        if math.sin(a) > -0.45 and i % 2: m.tube([polar(18.5 - 9.0 * (q ** 2.2) * (1 if i % 3 else 0.55), a, -1.5 + 13 * math.sin(q * math.pi / 2) * (1 if i % 3 else 0.7)) for q in np.linspace(0, 1, 9)], 0.2, 8)
    for z, r in ((3.2, 18.2), (7.4, 16.4)): a = np.linspace(-0.42, math.pi + 0.42, 60); m.tube(np.stack([r * np.cos(a), r * np.sin(a), a * 0 + z], -1), 0.12, 6)
    G.add(m, gold); t, l, p, f = Geo(), Geo(), Geo(), Geo()
    def tree(x, y, h, r, s_):
        q = [(x, y, -2)]; [q.append((q[-1][0] + G.rnd.uniform(-0.6, 0.6), q[-1][1] + G.rnd.uniform(-0.6, 0.6), -2 + h * i / 3)) for i in (1, 2, 3)]; t.tube(q, np.array([1.5, 0.95, 0.8, 0.6]) * r, 14, smooth=4)
        for i in range(6): a = i * T / 6 + G.rnd.random(); t.tube([(x, y, -0.6), (x + 1.7 * r * math.cos(a), y + 1.7 * r * math.sin(a), -1.3), (x + 3.4 * r * math.cos(a + 0.3), y + 3.4 * r * math.sin(a + 0.3), -2)], [0.6 * r, 0.42 * r, 0.12 * r], 9, smooth=4)
        for i in range(9): a = i * T / 9; k_ = 0.0 if i == 0 else 1; (l if i % 3 else p).blob((q[-1][0] + k_ * s_ * 0.85 * math.cos(a), q[-1][1] + k_ * s_ * 0.85 * math.sin(a), q[-1][2] + G.rnd.uniform(-0.5, 1.4)), (s_ * 0.72, s_ * 0.72, s_ * 0.5), i, 0.24, 9, 1.7)
    for x, y, h, r, s_ in ((0, 23, 9, 1.5, 4.6), (-19, 12, 7.5, 0.95, 3.2), (19, 13, 8, 1.0, 3.4), (-22, -2, 6, 0.8, 2.6), (22, -1, 6, 0.8, 2.6), (-11, 22, 7, 0.8, 3), (12, 22, 6.5, 0.8, 2.8)): tree(x, y, h, r, s_)
    for i in range(44):
        a, r = G.rnd.uniform(0, T), G.rnd.uniform(16.3, 25); k_ = G.rnd.uniform(0.5, 1.2) * (0.7 if math.sin(a) < -0.4 else 1); x, y, _ = polar(r, a); (l if i % 2 else p).blob((x, y, -1.4), (k_, k_, k_ * 0.75), i, 0.3, 7, 2)
        if i % 3 == 0: [f.blob((x + G.rnd.uniform(-k_, k_), y + G.rnd.uniform(-k_, k_), -1.35 + k_ * 0.75), (0.24, 0.24, 0.17), n=4, rough=0) for _ in range(5)]
    for i in range(7): a = (0.2, 0.7, 1.15, 2.0, 2.45, 2.95, 5.6)[i]; t.tube([polar(20, a, -1), polar(16, a + 0.1, 0.1), polar(14.2, a + 0.22, 0.25), polar(13.3, a + 0.42, 0.12), polar(14.4, a + 0.6, -0.6)], [0.42, 0.38, 0.3, 0.2, 0.05], 9, smooth=5)
    G.add(t, bark, sharp=70); G.add(l, leaf, sharp=89); G.add(p, pale, sharp=89); G.add(f, rose, sharp=80)
    for a in (0.45, 2.69, -0.7, -2.44): G.column(wall, gold, *polar(15.8, a)[:2], -1.8, 6.5 if math.sin(a) > 0 else 2.4, 0.6, broken=math.sin(a) < 0)
    G.info.update(fill=['#dcecd0', '#4c6838', 0.8], fog=['#a8c890', 50, 140], shadow=0.5, shade='#0c1808', specks=dict(n=130, color='#fff6b8', light=0.9, speed=0.2, size=0.075, sway=1.2))


def dino(G):
    """A canyon at sunset, built round the bones of giants."""
    k = Sky(); k.fade((-1, '#5c3420'), (-0.1, '#a86038'), (0.0, '#ffc880', 1.15), (0.12, '#e89858'), (0.4, '#8c6c78'), (1, '#3c4c74')); k.light((-14, 13, 5), '#ffe0a0', 3, 1.0, 5, 10); k.clouds('#ffd0a0', '#a06058', 0.45, 1.6, 0.04, 0.7, 7, 4); k.hills('#a85c3c', 12, -4, 1.3, haze='#f0b070', sharp=0); k.hills('#70382a', 9, -5, 2.3, 9, haze='#c07848'); G.panorama(k, 0.95); G.sun((-10, 10, 10.5), '#ffd49a', 3.4)
    slab, dark, wall, gold, bone, moss = stone('slab', '#8c684a', '#664a36', 0.7, 0.8, 0.25, cracks=0.45), stone('dark', '#38241a', '#281a14', 0.5, 1.2, 0.06, cracks=0), stone('wall', '#a86c44', '#7c4c34', 0.85, 0.5, 0.45, cracks=0.35), plain('gold', '#d89a48', 1, 0.33, bump=0.08), stone('bone', '#e4d0a8', '#b89c74', 0.6, 0.6, 0.25, cracks=0.15), stone('moss', '#5c7034', '#3c5428', 0.9, 2, 0.8, cracks=0)
    G.floor(slab, dark, gold, star=6, layout='rings'); G.edge(wall, gold, 2.8, 3, 0.7); G.ground(stone('sand', '#b07c50', '#8c5c3c', 0.95, 0.35, 0.8, cracks=0), lambda x, y, r, a: -2.7 + 0.5 * swell(x, y, 0.28) + 0.16 * np.maximum(r - 20, 0))
    ribs(G, bone, 17.2, 5, -5, 4.4, -3.2, 10.5, 0.62, 6); g = Geo(); c = Geo()
    for i in range(7): y = 15.6 + i * 0.1; x = -9 + i * 3; g.blob((x, 24.5 - 0.12 * x * x * 0.2, 0.6 + 0.6 * math.sin(i)), (1.5, 1.2, 1.2), i, 0.12, 9); g.tube([(x, 24.5, 1), (x, 25, 3.6)], [0.45, 0.1], 8)
    s2 = 1.15; z = -0.6  # the skull, resting on its jaw
    g.blob((0, 19.8, z + 2.2), (2.5 * s2, 2.7 * s2, 2.0 * s2), 2, 0.07, 16); g.blob((0, 16.6, z + 1.2), (1.55 * s2, 2.7 * s2, 1.15 * s2), 5, 0.05, 14); g.blob((0, 16.9, z - 0.9), (1.4 * s2, 2.9 * s2, 0.55 * s2), 6, 0.05, 12)
    h = Geo()
    for sg in (-1, 1):
        h.blob((sg * 1.85, 18.0, z + 2.7), (0.8, 0.75, 0.7), 1, 0, 9); h.blob((sg * 0.7, 14.05, z + 1.75), (0.32, 0.4, 0.3), 1, 0, 7); g.tube([(sg * 1.2, 19, z + 4.0), (sg * 2.6, 18.2, z + 3.95), (sg * 3.0, 19.4, z + 2.6), (sg * 2.7, 20.4, z + 0.6)], [0.4, 0.5, 0.42, 0.3], 10, smooth=4)
        for i in range(6): g.tube([(sg * (0.75 + 0.14 * i), 13.9 + i * 0.75, z + 0.35), (sg * (0.8 + 0.14 * i), 13.7 + i * 0.75, z - 0.75)], [0.23, 0.03], 7)
    G.add(g, bone); G.add(h, plain('hollow', '#1c100c', 0, 0.9))
    for a, r, w, t in ((0.15, 28, 5, 8), (0.6, 30, 6, 13), (1.05, 30, 5, 9), (2.1, 30, 6, 11), (2.6, 29, 6, 14), (3.0, 28, 5, 7), (3.6, 29, 4, 1.5), (5.8, 29, 4, 1.5)):  # mesas in layers
        x, y, _ = polar(r, a); n = 7; pr = []
        for i in range(n): q = i / n; pr += [(w * (1.12 - 0.3 * q) + 0.25 * (i % 2), t * q), (w * (1.08 - 0.3 * q) - 0.12 * (i % 2), t * (q + 0.8 / n))]
        c.lathe(pr + [(w * 0.7, t), (0.02, t + 0.1)], (x, y, -3), 26, lambda u, k_, s_=a: 1 + 0.13 * np.sin(u * 3 + s_ * 9) + 0.07 * np.sin(u * 7 + s_ * 5))
    G.add(c, wall, sharp=50); G.rocks(wall, 22, 17, 27, -2.7, (0.4, 1.5)); f = Geo()
    for i in range(15):
        a, r = G.rnd.uniform(0, T), G.rnd.uniform(16.5, 22); x, y, _ = polar(r, a)
        for j in range(8): u = j * T / 8 + i; q = G.rnd.uniform(1.0, 1.7); f.tube([(x, y, -2.5), (x + 0.5 * q * math.cos(u), y + 0.5 * q * math.sin(u), -1.5), (x + 1.2 * q * math.cos(u), y + 1.2 * q * math.sin(u), -1.6), (x + 1.7 * q * math.cos(u), y + 1.7 * q * math.sin(u), -2.2)], [0.08, 0.22, 0.2, 0.02], 5, 0.25, 3)
    G.add(f, moss)
    for a in (0.0, 0.95, 2.19, math.pi, -0.9, -2.24): G.brazier(gold, plain('fire', '#ff9a3c', glow=1.1), *polar(13.05, a)[:2], 0, 0.72, 130, '#ff9a4c')
    G.info.update(fill=['#e8c8a8', '#7c4c30', 0.75], fog=['#d89860', 55, 150], shade='#1c0c04', specks=dict(n=140, color='#ffd8a0', light=0.8, speed=0.18, size=0.07, sway=1.3))


def tech(G):
    """The landing deck of a white station, high above the night side of a planet."""
    k = Sky(); k.fade((-1, '#04060a'), (1, '#06080f')); k.stars(3800, power=2.0, band=[('#8a9cc0', 0.35, 31), ('#c0a890', 0.2, 32)]); k.c = np.where(k.up[..., None] < 0.05, 0.4 * k.c + 0.6 * k.c[::-1], k.c)
    ang = np.degrees(np.arccos(np.clip(k.d @ (np.array([0.25, 0.95, -0.35], np.float32) / np.linalg.norm([0.25, 0.95, -0.35])), -1, 1))); lit_ = ease(k.d @ np.array([-0.8, 0.2, 0.6], np.float32), -0.2, 0.75); q = fbm(k.d * np.array([3, 3, 9], np.float32), 6, 4)
    pl = mix(lin('#0a1c34'), lin('#c8dcec'), (ease(q, -0.15, 0.4) * 0.8)[..., None]) * (0.05 + 1.0 * lit_)[..., None]; k.lay(pl, ease(-ang, -34.3, -33.9)); k.c += lin('#7ac0ff') * (0.9 * np.exp(-np.abs(ang - 34) / 1.6) * (0.15 + lit_))[..., None]; k.light((-12, 6, 9), '#ffffff', 1.1, 0.7, 14, 3); G.panorama(k, 1.6); G.sun((-11, 6, 12), '#f4f8ff', 3.4)
    G.lamp((0, 0, 26), '#b8ccf0', 5000, 9)
    slab, dark, white, steel, line, warm = plain('slab', '#6c7178', 0.2, 0.42, bump=0.05), plain('dark', '#181b21', 0.3, 0.35, bump=0.03), plain('white', '#d8dce2', 0.1, 0.35, bump=0.03), plain('steel', '#b8c0cc', 1, 0.26), plain('line', '#a8e4ff', glow=1.0), plain('warm', '#ffb468', glow=0.95)
    P = [polar(13.8, i * T / 48)[:2] for i in range(48)]; P = [(13.8 * math.cos(a) / max(abs(math.cos((a % (T / 8)) - T / 16)), 0.01) * math.cos(T / 16), 13.8 * math.sin(a) / max(abs(math.cos((a % (T / 8)) - T / 16)), 0.01) * math.cos(T / 16)) for a in np.linspace(0, T, 48, endpoint=False)]
    G.floor(slab, dark, steel, layout='grid', shape=P, star=3, step=1.5, glow=line); e = Geo(); e.band(np.array(P) * 0.955, np.array(P) * 0.949, -0.1, 0.03, 0.005); e.band(circle(1.32), circle(1.27), -0.1, 0.04, 0.005); [e.band(rrect(x, y, 2.6, 2.8, 0.16), rrect(x, y, 2.55, 2.75, 0.14), -0.1, 0.03, 0.005) for x, y in ZONES]; G.add(e, line, 'floor'); G.edge(white, line, 2.6, 2, 0.5, -0.2)
    g, d, s2, l = Geo(), Geo(), Geo(), Geo()
    for r, z, w in ((18.5, -3.2, 1.3), (25.5, -5.2, 1.8)): a = np.linspace(0, T, 64, endpoint=False); g.grid([[polar(r + w * math.cos(u), t, z + w * 0.6 * math.sin(u)) for u in np.linspace(0, T, 12, endpoint=False)] for t in a], (True, True)); l.grid([[polar(r + u, t, z + w * 0.6 + 0.02) for u in (-0.09, 0.09)] for t in a], (True, False))
    for i in range(8):
        a = T * i / 8 + T / 16; g.tube([polar(13.6, a, -2), polar(18, a, -3), polar(25.5, a, -5)], [0.9, 0.7, 0.8], 12, 0.6, 4); x, y, _ = polar(18.5, a); up = 1 if math.sin(a) > -0.3 else 0.25
        s2.lathe([(1.5, -3), (1.5, -2.2), (1.15, -1.9), (1.0, 3.5 * up), (0.85, 6.4 * up), (0.5, 7.3 * up), (0.02, 7.6 * up)], (x, y, 0), 20); d.lathe([(1.18, -0.6 * up), (1.2, -0.5 * up), (1.12, 1.2 * up), (1.08, 1.3 * up)], (x, y, 0), 20)
        if up == 1:
            for z in (2.4, 4.4): l.lathe([(1.06, z), (1.08, z + 0.05), (1.06, z + 0.16), (1.0, z + 0.2)], (x, y, 0), 20)
            q = Geo(); a2 = a + math.pi; q.box(polar(22.5, a, 1), (0.25, 5.2, 3.0), a, 0.1); G.add(q, dark if i % 2 else white); s2.tube([(x, y, 2.6), polar(22.5, a, 2.4)], 0.22, 8)
        G.lamp((x * 0.86, y * 0.86, 1.4), '#a8d8ff', 160)
    s2.lathe([(3.4, -8), (3.4, -3), (2.6, -2), (2.2, 4), (2.8, 5), (2.8, 6), (1.8, 7.5), (1.6, 11), (0.4, 12), (0.1, 15)], (0, 25.5, 0), 28); d.lathe([(2.86, 5.2), (2.9, 5.3), (2.9, 5.8), (2.86, 5.9)], (0, 25.5, 0), 28); g.lathe([(0.3, -14), (3, -11), (6.5, -6), (9, -3.2), (12.5, -2.4)], (0, 0, 0), 32)
    G.add(g, white); G.add(d, dark); G.add(s2, white); G.add(l, line); w = Geo()
    for i in range(24): a = T * i / 24; w.blob(polar(13.55, a, 0.08), (0.1, 0.1, 0.07), n=5, rough=0)
    G.add(w, warm); G.info.update(fill=['#c8d8f0', '#3c4654', 0.7], env=1.0, fog=None, specks=dict(n=70, color='#dcecff', light=0.8, speed=0.12, size=0.05, sway=0.6))


def sports(G):
    """The final under floodlights: a dark court in a full stadium."""
    k = Sky(); k.fade((-1, '#141018'), (-0.05, '#2a2430'), (0.02, '#6a5468', 1.0), (0.2, '#1c2038'), (1, '#070a16')); k.stars(900, power=0.8); k.clouds('#7c6880', '#1c1c30', 0.4, 2, 0.02, 0.6, 9, 4); G.panorama(k, 1.1); G.sun((-9, 11, 14), '#fff6e8', 3.0, 0.08)
    slab, dark, wall, br, org, white = stone('slab', '#5a4034', '#46322a', 0.32, 0.5, 0.03, cracks=0), stone('dark', '#1c1a22', '#15131a', 0.3, 1.2, 0.03, cracks=0), stone('wall', '#4c4852', '#38353e', 0.7, 0.8, 0.15, cracks=0), plain('bronze', '#d8742c', 1, 0.3), plain('orange', '#e06a1c', 0, 0.35), plain('lamp', '#fff4dc', glow=1.0)
    P = rrect(0, 0, 27, 22.4, 3.2, 8); G.floor(slab, dark, br, R=13.8, layout='brick', shape=P, star=5, step=1.2); w = Geo(); w.band(rrect(0, 0, 24.6, 20, 2.4, 8), rrect(0, 0, 24.4, 19.8, 2.35, 8), -0.1, 0.02, 0.005); G.add(w, plain('white', '#d8d4cc', 0, 0.5), 'floor'); G.edge(wall, br, 1.2, 1, 0.6)
    G.ground(stone('track', '#8c3a20', '#702c1a', 0.85, 0.6, 0.15, cracks=0), lambda x, y, r, a: -1.25 + 0 * x, r0=9); g, c, o, l, f = Geo(), Geo(), Geo(), Geo(), Geo(); ell = lambda r, a: (r * 1.16 * math.cos(a), r * math.sin(a))
    n = 96; A = np.linspace(0, T, n, endpoint=False)
    for q in np.array([18.2, 18.5]): o.grid([[(*ell(q + u, a), -1.24 + v) for u, v in ((0, 0), (0, 1.1), (0.25, 1.1), (0.25, 0))][::-1] for a in A], (True, False)) if q < 18.3 else None
    for i in range(9): r = 18.6 + i * 1.25; z = -0.7 + i * 0.95; g.grid([[(*ell(q, a), h) for q, h in ((r, z - 1), (r, z - 0.05), (r + 0.05, z), (r + 1.27, z))][::-1] for a in A], (True, False))
    cols = [Geo() for _ in range(4)]
    for i in range(9):  # the crowd: rounded heads and shoulders
        r = 19.3 + i * 1.25; z = -0.7 + i * 0.95; m = int(T * r / 1.5)
        for j in range(m):
            a = T * (j + G.rnd.uniform(-0.25, 0.25)) / m
            if abs((a % (T / 8)) - T / 16) < 0.05 or G.rnd.random() < 0.12: continue
            x, y = ell(r, a); cols[G.rnd.randrange(4)].lathe([(0.3, 0), (0.33, 0.45), (0.12, 0.68), (0.2, 0.85), (0.14, 1.05), (0.01, 1.1)], (x, y, z), 6)
    for q, col in zip(cols, ('#e0701c', '#c8c0b4', '#2c2a38', '#a03c1c')): G.add(q, plain('crowd' + col, col, 0, 0.8))
    G.add(g, wall, turn=False); G.add(o, org)
    for a in (0.5, 1.05, 2.09, 2.64, -0.45, -2.69):  # floodlight masts
        x, y = ell(30.5, a); h = 15 if math.sin(a) > 0 else 8; c.tube([(x, y, 4), (x * 0.99, y * 0.99, h)], [0.5, 0.35], 10); u = math.atan2(-y, -x); c.box((x * 0.985, y * 0.985, h), (0.7, 6, 3.2), u, 0.15)
        for i in range(5):
            for j in range(3): dx, dy = -math.sin(u) * (i - 2) * 1.1, math.cos(u) * (i - 2) * 1.1; l.blob((x * 0.985 + math.cos(u) * 0.4 + dx, y * 0.985 + math.sin(u) * 0.4 + dy, h + 0.6 + j), (0.36, 0.36, 0.36), n=6, rough=0)
    G.add(c, plain('mast', '#3a3842', 0.6, 0.4)); G.add(l, white); b = Geo()
    for i in range(18): a = T * i / 18; x, y = ell(18.1, a); b.box((x, y, -1.2), (0.12, 2.6, 1.0), math.atan2(y, x * 1.0), 0.04)
    G.add(b, plain('board', '#ff8a34', 0, 0.5, glow=0.55)); G.info.update(fill=['#d8d4e0', '#50382c', 0.75], fog=['#2a2030', 60, 160], specks=dict(n=60, color='#fff0d8', light=0.7, speed=0.15, size=0.06, sway=0.8))


THEMES = dict(arena=arena, dragon=dragon, magician=magician, shadow=shadow, myth=myth, undead=undead, fish=fish, garden=garden, dino=dino, tech=tech, sports=sports)


def main():
    name, draft = sys.argv[1], 'draft' in sys.argv[2:]
    os.environ['TMPDIR'] = '/tmp'; bpy.ops.wm.read_factory_settings(use_empty=True)
    G = Ground(name, draft); own = os.path.join(ROOT, 'blender/grounds', name + '.py')
    if os.path.exists(own):
        import importlib.util
        sp = importlib.util.spec_from_file_location(name, own); m = importlib.util.module_from_spec(sp); sys.modules.setdefault('ground', sys.modules['__main__']); sp.loader.exec_module(m); m.build(G)
    else: THEMES[name](G)
    G.finish()


if __name__ == '__main__':
    main()
