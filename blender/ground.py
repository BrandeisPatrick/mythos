"""Battlegrounds for the live 3D duel: built here, lit and baked by Cycles, loaded by game/world.js.

  /opt/blender-venv/bin/python blender/ground.py <name> [draft]   -> assets/grounds/<name>/{ground.glb, sky.webp, ground.json}
                                                    [floor]    only the picture of the floor, put into the ground.glb that is there
                                                                  and a look from two cameras in build/grounds/<name>.png

A ground has four parts, and every helper below takes the part it belongs to:
  floor  the flat arena at height 0. It is drawn from straight above, so slabs, inlays and carving may be as fine as you like.
  land   what lies lower around it (water, lava, clouds, rubble): also drawn from above, on a gently shaped sheet.
  prop   everything that stands up: columns, statues, ribs, the edge of the arena. Baked onto its own texture; at most 40,000 triangles.
  sky    a painted panorama (numpy); it also lights the scene and gives the monsters their reflections.
What moves (water, flames, wheels, cloth, the crowd) is marked with move=dict(do=...) in G.add and set in motion by game/life.js.
Axes here are Blender's: x right, y away from the player, z up (in the game: x, -z, y). Keep |x| < 10.5, |y| < 8.8 free of props,
and nothing taller than 0.3 m in front (y < -8, |x| < 10; the game presses down what is higher there), 1.5 m beside it (|x| < 14). A theme is a function theme(G), here or as build(G) in blender/grounds/<name>.py.
"""
import json
import math
import os
import random
import subprocess
import sys
import time

import bpy
import bmesh
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carve  # noqa: E402
import floors  # noqa: E402
import tones  # noqa: E402
import battle  # noqa: E402
from battle import Mesh, glyph, nodes, plain, rgb, setup, soft  # noqa: E402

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
        s.up, s.az, s.c = s.d[..., 2], az, np.zeros((h, w, 3), np.float32); s.open, s.points = np.ones((h, w), np.float32), None  # open: how much of the sky can still be seen behind what was laid over it

    def fade(s, *stops):
        """Colours by height: (sine of the angle, colour, brightness)..."""
        hs = [x[0] for x in stops]
        cs = np.array([lin(x[1]) * (x[2] if len(x) > 2 else 1) for x in stops])
        s.c = np.stack([np.interp(s.up, hs, cs[:, k]) for k in range(3)], -1).astype(np.float32)

    def lay(s, col, a):
        s.c = s.c * (1 - a[..., None]) + (lin(col) if isinstance(col, str) else col) * a[..., None]; s.open = s.open * (1 - a)

    def light(s, at, col, size=3, glow=0.5, power=6, wide=6):
        """Sun or moon: a disc with a halo. size in degrees."""
        a = np.array(at, np.float32); a /= np.linalg.norm(a)
        k = np.clip((s.d * a).sum(-1), -1, 1); ang = np.degrees(np.arccos(k))
        s.c += lin(col) * (glow * np.exp(-ang / wide) + 0.35 * glow * np.exp(-ang / (wide * 4)))[..., None]
        s.lay(lin(col) * power, ease(-ang, -size, -size * 0.93))
        return ang

    def ball(s, at, size, day, night, sun):
        """A planet, lit from sun. size in degrees."""
        a = np.array(at, np.float32); a /= np.linalg.norm(a); u = np.cross(a, (0, 0, 1)); u /= np.linalg.norm(u); v = np.cross(u, a); r = math.sin(math.radians(size)); x, y = (s.d @ u) / r, (s.d @ v) / r; q = x * x + y * y; f = (s.d @ a) > 0
        n = x[..., None] * u + y[..., None] * v - np.sqrt(np.clip(1 - q, 0, 1))[..., None] * a; L = np.array(sun, np.float32) / np.linalg.norm(sun); lit = np.clip(n @ L.astype(np.float32) + 0.25, 0, 1.2); band = 0.5 + 0.5 * np.sin(y * 9 + 1.6 * fbm(s.d * 9, 3, 7))
        c = mix(lin(night), lin(day), band[..., None] * 0.7 + 0.15) * (0.06 + lit)[..., None]; s.lay(c.astype(np.float32), (ease(1 - q, 0, 0.03) * f).astype(np.float32)); s.c += lin(day) * (0.16 * np.exp(-np.maximum(np.sqrt(q) - 1, 0) * 6) * f * (q > 1))[..., None]

    def clouds(s, col, shade, much=0.5, scale=2.2, low=0.0, high=0.7, seed=3, flat=2.5):
        q = s.d * np.array([scale, scale, scale * flat], np.float32)
        n = fbm(q + 0.35 * noise(q * 1.7, seed + 9)[..., None], 6, seed)
        a = ease(n, 0.35 - much * 0.6, 0.62 - much * 0.6) * ease(s.up, low, low + 0.08) * (1 - ease(s.up, high * 0.6, high))
        body = ease(n, 0.35 - much * 0.6, 0.95 - much * 0.5)[..., None]
        s.lay(mix(lin(shade), lin(col), 1 - body) if True else 0, a * 0.92)

    def stars(s, n=2600, seed=1, power=1.6, band=None):
        """The game draws the stars itself, as sharp points; here only their places are chosen, and the milky way (band) is painted."""
        s.points = (n, seed, power); s.open = np.ones_like(s.open)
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
    """Collects shapes of one material. t: two numbers per point for what moves, e.g. how loose it is."""
    def __init__(s): s.v, s.f, s.t = [], [], []

    def mark(s, t, k):
        """Marks the points from number k on: t is an array of pairs, or a function of their positions that gives the second number."""
        if callable(t): t = np.stack([np.zeros(len(s.v) - k), t(np.array(s.v[k:]))], -1)
        s.t += [(0.0, 0.0)] * (k - len(s.t)); s.t[k:] = [tuple(q) for q in np.asarray(t, float).reshape(-1, 2)]

    def grid(s, P, close=(False, False), cap=(False, False), t=None):
        """P: (rows, cols, 3) points. close: join (last row to first, last column to first)."""
        P = np.asarray(P, float); a, b = P.shape[:2]; k = len(s.v); s.v += [tuple(p) for p in P.reshape(-1, 3)]
        if t is not None: s.mark(t, k)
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
        if r <= 0:  # a plain block, for small lights and cubes
            c, w = math.cos(turn), math.sin(turn); s.grid([[(at[0] + u * k * c - v * k * w, at[1] + u * k * w + v * k * c, at[2] + z + v * k * tilt) for u, v in ((x, y), (-x, y), (-x, -y), (x, -y))] for z, k in ((0, 1), (h, taper))], (False, True), (True, True)); return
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
RENEW = [False]  # set by Ground: this place gets the calm finish without a word in its theme


def stone(name, a, b, rough=0.8, scale=3.0, bump=0.35, moss=0.0, cracks=0.6):
    """Stone, wood, leaves in two tones; in a renewed place without cracks and speckles."""
    if not RENEW[0]: return battle.stone(name, a, b, rough, scale, bump, moss, cracks)
    h = lambda c: '#' + ''.join('%02x' % int(min(max(v, 0), 1) * 255) for v in c); A, B = (np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for c in (a, b)); return soft(name, h(B * 0.9), h((A + B) / 2), h(A * 1.08), 'stone', rough, min(max(scale, 0.6), 1.4), 0.5, 0.05)


def marble(name, a, b, vein, rough=0.25, scale=0.5, slab=0.2, veins=0.3):
    """Polished stone with soft veins; every slab its own shade."""
    if RENEW[0]: return soft(name, b, a, vein, 'marble', rough, 0.8, 0.3)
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


def painted(mat, half, f, px=1536):
    """Colour on a floor: f(x, y) gives (red, green, blue, cover) for the square of 2 * half metres. The joints between the stones stay visible."""
    y, x = np.meshgrid(np.linspace(-half, half, px), np.linspace(-half, half, px), indexing='ij'); im = bpy.data.images.new('paint', px, px, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.asarray(f(x, y), np.float32).ravel())
    nt, N, L = nodes(mat); p = nt.nodes['Principled BSDF']; g, v, t, m = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'), N('ShaderNodeTexImage'), N('ShaderNodeMix'); t.image = im; v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = (0.5 / half,) * 3; v.inputs[2].default_value = (0.5,) * 3; L(g.outputs['Position'], v.inputs[0]); L(v.outputs[0], t.inputs['Vector'])
    m.data_type = 'RGBA'; old = p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].links else None
    if old: L(old, m.inputs[6])
    else: m.inputs[6].default_value = p.inputs['Base Color'].default_value
    L(t.outputs[0], m.inputs[7]); L(t.outputs[1], m.inputs[0]); L(m.outputs[2], p.inputs['Base Color']); return mat


def sheet(name, half, f, px=2048, rough=0.6, bump=1.0):
    """Land drawn point by point: f(x, y, r) gives (colour, glow, height in metres), linear, for the square of 2 * half metres. Blender lights the relief."""
    x, y = np.meshgrid(((np.arange(px) + 0.5) / px * 2 * half - half).astype(np.float32), ((np.arange(px) + 0.5) / px * 2 * half - half).astype(np.float32)); col, glow, high = f(x, y, np.hypot(x, y))
    m = bpy.data.materials.new(name); nt, N, L = nodes(m); p, g, v, b = nt.nodes['Principled BSDF'], N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'), N('ShaderNodeBump'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = (0.5 / half,) * 3; v.inputs[2].default_value = (0.5,) * 3; L(g.outputs['Position'], v.inputs[0])
    def pic(a):
        im = bpy.data.images.new(name, px, px, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; a = np.broadcast_to(a if np.ndim(a) == 3 else np.asarray(a)[..., None], (px, px, 3)); im.pixels.foreach_set(np.concatenate([a, np.ones((px, px, 1))], -1).astype(np.float32).ravel()); im.pack()
        t = N('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Cubic'; L(v.outputs[0], t.inputs['Vector']); return t.outputs[0]
    L(pic(col), p.inputs['Base Color']); L(pic(high), b.inputs['Height']); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = 1.0, bump; L(b.outputs[0], p.inputs['Normal']); p.inputs['Roughness'].default_value = rough
    if glow is not None: L(pic(glow), p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.0
    return m


def fillet(P, r=0.4, n=4):
    """An outline of straight sides whose corners become small arcs."""
    P = np.asarray(P, float); out = []
    for a, b, c in zip(np.roll(P, 1, 0), P, np.roll(P, -1, 0)): u, v = a - b, c - b; k = min(r, 0.45 * np.linalg.norm(u), 0.45 * np.linalg.norm(v)); u, v = b + u / np.linalg.norm(u) * k, b + v / np.linalg.norm(v) * k; out += [(1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * v for t in np.linspace(0, 1, n)]
    return np.array(out)


def smooth(P, k=2):
    """An outline with its corners cut round, k times."""
    P = np.asarray(P, float)
    for _ in range(k): Q = np.roll(P, -1, 0); P = np.stack([P * 0.75 + Q * 0.25, P * 0.25 + Q * 0.75], 1).reshape(-1, 2)
    return P


def court(x, y):
    """The markings of a ball court whose ends lie left and right: (red, green, blue, cover)."""
    a = np.abs(x); r = np.hypot(x, y); line = lambda d, w=0.06: 1 - ease(np.abs(d), w * 0.75, w * 1.25); inside = lambda *c: np.minimum.reduce(c)
    X, Y = 12.3, 10.2; out = np.maximum(a - X, np.abs(y) - Y); key = np.maximum(np.abs(y) - 2.5, 8.3 - a); throw = np.hypot(a - 8.3, y) - 1.85; three = np.where(a > 11.2, np.abs(y) - 6.9, np.hypot(a - 11.2, y) - 6.9)
    o = np.zeros(x.shape + (4,), np.float32)
    def lay(c, m): k = m[..., None].astype(np.float32); o[..., :3] = mix(o[..., :3], lin(c), k / np.maximum(k + o[..., 3:] * (1 - k), 1e-4)); o[..., 3:] = k + o[..., 3:] * (1 - k)
    lay('#22385c', 0.94 * ease(out, -0.02, 0.04)); lay('#d0541c', 0.92 * ease(-key, 0, 0.05) * (out < 0)); lay('#22385c', 0.9 * ease(2.72 - r, 0, 0.05) * (r > 1.5)); lay('#d0541c', 0.92 * line(r - 2.95, 0.2))
    white = np.maximum.reduce([line(out, 0.075) , line(r - 2.72), line(y) * (r > 2.72) * (out < 0), line(key) * (out < 0) * (a > 8.24) * (np.abs(y) < 2.56), line(throw) * (a < 8.36), line(throw) * (a > 8.3) * (np.sin(np.arctan2(y, a - 8.3) * 11) > 0) * 0.9, line(three) * (out < 0) * (a > 4.3)])
    lay('#f6f0e4', white); return o


# ------------------------------------------------------------------ the ground
class Ground:
    def __init__(s, name, draft=False, only=False):
        s.name, s.draft, s.only, s.rnd = name, draft, only, random.Random(sum(map(ord, name)))
        s.haze = ('#30303a', 0.6)  # what the far scenery fades into, and how much
        s.calm = 0.8  # how much colour the light may give the floor: monsters of any colour must stand out on it
        s.R, s.shape, s.reach, s.tone = 14.0, None, 46.0, 0.05  # tone: how light the middle of the floor is, the same everywhere
        s.info = dict(bright=1.25, exposure=1.0, sky=1.0, env=0.9, turn=0, fill=['#c8d0e0', '#4a4038', 0.6], shadow=0.55, shade='#000000', fog=None, specks=None)
        s.lift = dict(floor=(0, 1), land=(0, 1), prop=(0, 1))  # shadows darker than the first number are raised by the power of the second
        s.quiet_ = None; s.renew = name in tones.FAMILY and name not in tones.BY_HAND; RENEW[0] = s.renew; s.kind = tones.FAMILY.get(name, {})  # renew: the kit gives the calm finish by itself
        s.finish_ = None  # the calm, carved floor (carve.py), if the theme asks for one
        s.parts = {'floor': [], 'land': [], 'prop': [], 'live': []}  # live: water, flames: drawn by the game itself, without a baked picture

    # ---- light
    def sun(s, at, col='#ffe0b8', power=3.2, angle=0.04):
        """at: where it stands, Blender axes. The game gets the same sun for the monsters."""
        if s.renew: at, angle = (at[0], at[1], at[2] * 0.82), max(angle, 0.08)  # lower and softer: longer shadows
        s.sunat = at
        li = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); li.data.energy, li.data.color, li.data.angle = power, rgb(col)[:3], angle
        li.rotation_euler = (-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.collection.objects.link(li)
        s.info['sun'] = dict(frm=0, color=col, power=power); s.info['sun'] = {'from': [at[0], at[2], -at[1]], 'color': col, 'power': round(power * 0.95, 2)}

    def lamp(s, at, col, power=200, size=0.4):
        li = bpy.data.objects.new('lamp', bpy.data.lights.new('lamp', 'POINT')); li.data.energy, li.data.color, li.data.shadow_soft_size, li.location = power, rgb(col)[:3], size, at
        bpy.context.scene.collection.objects.link(li)

    def panorama(s, sky, light=1.0):
        s.pan = sky; h, w = sky.c.shape[:2]
        if sky.points:  # az, height and size of every star that nothing covers, in thousandths
            n, seed, power = sky.points; r = np.random.RandomState(seed); m = int(min(900, n * 0.25)); v, x = np.arccos(r.uniform(0.02, 0.97, m)) / math.pi, r.rand(m); row, col = (v * h).astype(int), (x * w).astype(int); b = (0.25 + r.rand(m) ** 6 * 1.5) * min(1.3, power)
            ok = (r.rand(m) < sky.open[row, col] ** 3) & (sky.c[row, col].max(-1) < 0.4); s.info['stars'] = ' '.join(f'{int((0.5 - a) * T * 1000)},{int((0.5 - q) * math.pi * 1000)},{int(k * 100)}' for a, q, k in zip(x[ok], v[ok], b[ok]))
        im = bpy.data.images.new('sky', w, h, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
        im.pixels.foreach_set(np.concatenate([sky.c[::-1], np.ones((h, w, 1), np.float32)], -1).astype(np.float32).ravel())
        wd = bpy.data.worlds.new('w'); bpy.context.scene.world = wd; nt, N, L = nodes(wd)
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); e = N('ShaderNodeTexEnvironment'); e.image = im; L(e.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = light

    def quiet(s, family=None, k=0.45, keep=(), shade=0.8, edge=0.05):
        """Pulls everything that stands around into the family of the ground: three tones, or names of materials -> three tones (None: all others). k: how far (0 to 1); keep: materials that hold their colour, the accent.
        All of them also get round edges and shade in the joints. For themes whose things are painted already; new ones are made with soft()."""
        s.quiet_ = dict(family=family or tones.FAMILY[s.name]['tones'], k=k, keep=set(keep), shade=shade, edge=edge)

    def quieten(s):
        q = s.quiet_; done = set()
        for o in s.parts['prop'] + s.parts['land']:
            for m in o.data.materials:
                if m.name in done: continue
                done.add(m.name); nt, N, L = nodes(m); p = nt.nodes.get('Principled BSDF')
                if p is None or p.inputs['Emission Strength'].default_value > 0.3 or any(n.type == 'AMBIENT_OCCLUSION' for n in nt.nodes): continue
                i = p.inputs['Base Color']; src = i.links[0].from_socket if i.links else None; name = m.name.split('.')[0]; k = 0 if name in q['keep'] else q['k']
                if src is None: c = N('ShaderNodeRGB'); c.outputs[0].default_value = i.default_value; src = c.outputs[0]
                if k:
                    f = q['family'].get(name, q['family'].get(None)) if isinstance(q['family'], dict) else q['family']; w, r, x = N('ShaderNodeRGBToBW'), N('ShaderNodeValToRGB'), N('ShaderNodeMix'); L(src, w.inputs[0]); a, b, c = (np.array(rgb(t)) for t in f); lum = lambda t: float(t[:3] @ np.array([0.21, 0.72, 0.07]))
                    e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = 0.0, tuple(a * 0.25), 1.0, tuple(np.minimum(c * 1.35, 1)); [setattr(e.new(min(max(lum(t), 0.01), 0.95)), 'color', tuple(t)) for t in (a, b, c)]
                    L(w.outputs[0], r.inputs[0]); x.data_type = 'RGBA'; x.inputs[0].default_value = k; L(src, x.inputs[6]); L(r.outputs[0], x.inputs[7]); src = x.outputs[2]
                ao, z, mul = N('ShaderNodeAmbientOcclusion'), N('ShaderNodeMapRange'), N('ShaderNodeMix'); ao.samples = 6; ao.inputs['Distance'].default_value = 1.1; z.inputs['From Min'].default_value, z.inputs['From Max'].default_value, z.inputs['To Min'].default_value = 0.1, 0.85, 0.3; L(ao.outputs['AO'], z.inputs['Value'])
                mul.data_type, mul.blend_type, mul.inputs[0].default_value = 'RGBA', 'MULTIPLY', q['shade']; L(src, mul.inputs[6]); L(z.outputs[0], mul.inputs[7]); L(mul.outputs[2], i)
                if q['edge'] and not p.inputs['Normal'].links and o in s.parts['prop']: v = N('ShaderNodeBevel'); v.samples = 4; v.inputs['Radius'].default_value = q['edge']; L(v.outputs[0], p.inputs['Normal'])

    # ---- shapes
    def add(s, geo, mat, part='prop', smooth=True, sharp=35, turn=True, ink=False, move=None):
        """ink: an inlay of the floor, which keeps its colour. turn: let Blender find out which side is outside. move: what it does, see game/life.js."""
        if not geo.v: return
        me = bpy.data.meshes.new(part); me.from_pydata([tuple(map(float, v)) for v in geo.v], [], geo.f); me.materials.append(mat)
        if part == 'prop' and turn:
            b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        if part == 'live': uv = me.uv_layers.new(name='UVMap'); t = np.array(geo.t + [(0.0, 0.0)] * (len(geo.v) - len(geo.t))); uv.data.foreach_set('uv', t[[l.vertex_index for l in me.loops]].ravel())
        elif move: w = me.attributes.new('_w', 'FLOAT', 'POINT'); w.data.foreach_set('value', [q[1] for q in geo.t] + [0.0] * (len(geo.v) - len(geo.t)) if geo.t else [1.0] * len(geo.v))
        ob = bpy.data.objects.new(part, me); bpy.context.scene.collection.objects.link(ob); s.parts[part].append(ob); ob['ink'] = ink
        if move: ob['move'] = json.dumps(move)
        if smooth and part == 'prop' or smooth is True and isinstance(geo, Geo):
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
        return ob

    def floor(s, slab, panel, metal, R=14.0, glow=None, layout='rings', shape=None, star=8, rim=True, lines=True, step=1.45, runes=True, places=True, finish=None):
        """The arena floor: slabs, twenty framed places, a medallion in the middle and a border. shape: a loop of points, or None for a circle.
        places=False: slabs that run through, marks of wear and light, and the deck's emblem in the middle (floors.py).
        finish: a dict for carve.py, which then draws the whole floor as one carved relief; slab, panel and metal are not needed."""
        if s.renew and finish is None: finish = tones.floor_of(s.name, star=star); s.tone, s.calm = s.kind['tone'], 0.88; s.lift = {**s.lift, 'floor': (0, 1)}; s.quiet_ or s.quiet(k=s.kind.get('quiet', 0.4), keep=s.kind.get('keep', ()))
        rnd = s.rnd; s.shape = None if shape is None else np.asarray(shape, float); R = s.R = R if shape is None else float(np.abs(s.shape).max()) + 0.1
        if finish is not None: s.finish_, s.metal, s.places = finish, (0.5, 0.5, 0.5), True; b = Mesh(); b.prism([(-R, -R), (R, -R), (R, R), (-R, R)], -0.4, 0.0); return s.add(b, plain('calm', finish['tones'][1], 0, 0.75), 'floor', False)
        metal = metal.copy(); q = metal.node_tree.nodes['Principled BSDF'].inputs; q['Metallic'].default_value, q['Roughness'].default_value = 0.45, 0.42  # seen from above it would only mirror the sky
        a, d, m, g = Mesh(), Mesh(), Geo(), Mesh(); end = R - 1.25 if shape is None else R * 1.45
        s.metal, s.places = q['Base Color'].default_value, places
        if layout == 'rings':
            r = 1.5 if places else 2.46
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
                    if max(abs(x * c - y * w), abs(x * w + y * c)) < R + (sx / 2 if layout == 'plank' else 1): a.prism([(u * c - v * w, u * w + v * c) for u, v in rrect(x, y, sx - 0.03, sy - 0.03, 0.03, 1)], -0.4, rnd.uniform(-0.05, -0.02), chamfer=0.025)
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
        # Twenty sunk panels with frames, and corner pieces on the monsters' ones.
        for i, (x, y) in enumerate(ZONES + SPELLS if places else ()):
            big = i < 10
            d.prism(rrect(x, y, 2.76, 2.98, 0.22), -0.3, 0.0, chamfer=0.02)
            m.band(rrect(x, y, 2.84, 3.06, 0.24), rrect(x, y, 2.72 if big else 2.76, 2.94 if big else 2.98, 0.2), -0.2, 0.035, 0.012)
            m.band(rrect(x, y, 2.08, 2.9, 0.12), rrect(x, y, 2.05, 2.87, 0.12), -0.2, 0.02, 0.006) if not big else None
            if big:
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        c = np.array([x + sx * 1.2, y + sy * 1.31]); m.band([c + np.array(q) * (sx, sy) for q in ((0.1, 0.1), (-0.34, 0.1), (-0.1, -0.1), (0.1, -0.34))][::sx * sy], [c + np.array(q) * (sx, sy) * 0.55 for q in ((0.1, 0.1), (-0.34, 0.1), (-0.1, -0.1), (0.1, -0.34))][::sx * sy], -0.1, 0.03, 0.01)
        if places:  # a medallion with a star
            d.prism(circle(1.5, 48), -0.3, 0.0, chamfer=0.02)
            for r, w in ((1.52, 0.06), (1.18, 0.02), (0.44, 0.03)): m.band(circle(r + w, 96), circle(r - w, 96), -0.2, 0.035, 0.012)
            st = Mesh()
            for i in range(star * 2):
                t, long, w = i * T / star / 2 + T / 4, 1.1 if i % 2 == 0 else 0.72, 0.13 if i % 2 == 0 else 0.07; c, q = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
                st.prism([tuple(p) for p in (c * 0.46 - q * w * 0.4, c * 0.66 - q * w, c * long, c * 0.66 + q * w, c * 0.46 + q * w * 0.4)], -0.1, 0.035, chamfer=0.02)
            st.prism(circle(0.2, 24), -0.1, 0.06, chamfer=0.04)
            s.add(st, metal, 'floor', False, ink=True)
            for sg in (-1, 1) if lines else ():  # a line to both sides
                for y0 in (-0.24, 0.24): m.band([(sg * 1.75, y0 - 0.02), (sg * 9.6, y0 - 0.02), (sg * 9.6, y0 + 0.02), (sg * 1.75, y0 + 0.02)][::sg], [(sg * 1.76, y0), (sg * 9.59, y0), (sg * 9.59, y0), (sg * 1.76, y0)][::sg], -0.1, 0.02, 0.004)
                for i in range(6): d.prism([(sg * (2.6 + i * 1.28) + dx, dy) for dx, dy in ((0.16, 0), (0, 0.16), (-0.16, 0), (0, -0.16))], -0.1, 0.02, chamfer=0.02)
                d.prism(circle(0.62, 32, sg * 9.75, 0), -0.2, 0.0, chamfer=0.02); m.band(circle(0.66, 48, sg * 9.75, 0), circle(0.56, 48, sg * 9.75, 0), -0.1, 0.03, 0.01)
        else: d.prism(circle(2.44, 72), -0.3, 0.0, chamfer=0.02); m.band(circle(2.48, 128), circle(2.4, 128), -0.2, 0.03, 0.012)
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

    def brazier(s, metal, fire, x, y, z=0.0, k=1.0, power=260, col='#ff8a3c', hot=None):
        x, y = s.aside(x, y); g, f = Geo(), Geo(); hot = hot or (s.renew and (col, '#' + ''.join('%02x' % int(int(col[i:i + 2], 16) * 0.6 + 102) for i in (1, 3, 5)))) or None
        g.lathe([(0.62 * k, 0), (0.62 * k, 0.12 * k), (0.3 * k, 0.24 * k), (0.16 * k, 0.6 * k), (0.2 * k, 0.95 * k), (0.62 * k, 1.2 * k), (0.78 * k, 1.42 * k), (0.72 * k, 1.44 * k), (0.5 * k, 1.3 * k)], (x, y, z), 20)
        s.flame(f, x, y, z + 1.3 * k, 0.56 * k, 1.5 * k); s.add(g, metal); s.add(f, fire, 'live', turn=False, move=dict(do='flame', col=hot[0], hot=hot[1]) if hot else dict(do='flame', col=col)); s.lamp((x, y, z + 2.4 * k), col, power * k)

    def aside(s, x, y):
        """Lights at the near edge stand beside the field: world.js flattens what stands before the cards."""
        return (math.copysign(10.95, x), max(y, -7.9)) if s.renew and -13.4 < y < -8.1 and 3 < abs(x) < 10.6 else (x, y)

    def flame(s, g, x, y, z, r, h, n=14):
        """The hull of a flame: the game cuts tongues out of it."""
        s.fires = getattr(s, 'fires', 0) + 1; v = np.linspace(0, 1, 8); q = r * np.interp(v, [0, 0.12, 0.3, 0.6, 1], [0.8, 1.0, 0.98, 0.62, 0.05]); a = np.linspace(0, T, n + 1)
        g.grid([np.stack([x + R * np.cos(a), y + R * np.sin(a), a * 0 + z + h * u], -1) for R, u in zip(q, v)], t=np.stack([np.tile(s.fires + np.linspace(0, 0.999, n + 1), (8, 1)), np.tile(v[:, None], (1, n + 1))], -1))

    def guardian(s, stone_, metal, glow, x, y, z, h, face=None):
        """A hooded stone sentinel with a sword before it."""
        a = face if face is not None else math.atan2(-y, -x); u = h / 7.0; g, e, b = Geo(), Geo(), Geo(); c, w = math.cos(a), math.sin(a); at = lambda f, sd, up: (x + (f * c - sd * w) * u, y + (f * w + sd * c) * u, z + up * u)
        g.box((x, y, z), (3.0 * u, 3.0 * u, 0.7 * u), a, 0.12 * u); g.box((x, y, z + 0.7 * u), (2.5 * u, 2.5 * u, 0.3 * u), a, 0.08 * u)
        fold = lambda t, k: 1 + 0.05 * np.cos(t * 11) * (1 - k * 0.9) + 0.03 * np.cos(t * 5 + 1) * (1 - k)
        g.lathe([(1.12 * u, 0), (1.02 * u, 0.4 * u), (0.86 * u, 1.6 * u), (0.76 * u, 2.6 * u), (0.8 * u, 3.4 * u), (0.95 * u, 4.1 * u), (0.98 * u, 4.5 * u), (0.8 * u, 4.85 * u), (0.42 * u, 5.05 * u)], (x, y, z + u), 30, fold, (0.72, 1.12), a)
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
        s.add(g, mat, part, sharp=180 if s.renew else 60)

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
        t0, d = time.time(), s.draft; sc = bpy.context.scene; px, lp, bp = (768, 512, 1024) if d else (1600, 896, 1792) if s.finish_ is None else (1024, 1024, 1024); spp = 3 if d else 4 if s.finish_ is None else 24; say = lambda *a: print(s.name, f'{time.time() - t0:.0f}s', *a, flush=True)
        setup(16); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0; sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces, sc.cycles.sample_clamp_indirect = 3, 1, 1, 3; sc.cycles.adaptive_threshold = 0.08
        for m in bpy.data.materials:  # fine enough for these pictures, and three times quicker
            for n in (m.node_tree.nodes if m.use_nodes else []):
                if n.type == 'TEX_NOISE': n.inputs['Detail'].default_value = min(n.inputs['Detail'].default_value, 3.5)
        if s.quiet_: s.quieten()
        if s.finish_ is not None:
            for o in s.parts['floor']: o.hide_render = not o.data.materials[0].name.startswith('calm')  # only the plain sheet is lit; inlays are carved, and none of them shines
        P = s.parts; k = s.haze; s.info['haze'] = list(k); done = set(); moves = sorted({o['move'] for o in P['prop'] if 'move' in o})
        for o in P['prop'] + P['land'] + P['live']:  # far things fade into the haze
            for m in o.data.materials:
                if m.name in done: continue
                done.add(m.name); nt, N, L = nodes(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket; g, v, r, e, x = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'), N('ShaderNodeMapRange'), N('ShaderNodeEmission'), N('ShaderNodeMixShader')
                v.operation = 'LENGTH'; L(g.outputs['Position'], v.inputs[0]); r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Max'].default_value = 17, 46, k[1]; L(v.outputs['Value'], r.inputs['Value']); e.inputs[0].default_value = rgb(k[0]); L(r.outputs[0], x.inputs[0]); L(src, x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs[0])
        for o in P['prop'] + P['land'] + P['live']: o.visible_camera = False
        s.camera((0, 0, 30), None, ortho=1.6 * s.R); q = s.shoot(256, 256, 2)[..., :3] @ np.array([0.21, 0.72, 0.07], np.float32); k = s.tone / float(np.median(q)); say('light x', round(k, 2))
        for o in bpy.data.objects:
            if o.type == 'LIGHT': o.data.energy *= k
        next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value *= k
        s.camera((0, 0, 30), None, ortho=2 * s.R); fl = s.shoot(px, px, spp)[..., :3]
        if s.finish_ is not None:
            c = slice(int(px * 0.3), int(px * 0.7)); fl /= max(float(np.median(fl[c, c] @ np.array([0.21, 0.72, 0.07], np.float32))), 1e-5); fpx = 1024 if d else 2048
            ink = s.ink(fpx)[..., 0] if any(o['ink'] for o in P['floor']) else np.zeros((1, 1), np.float32)
            carve.save(ROOT, s.name, ink=(ink * 255).astype(np.uint8), light=fl.astype(np.float16), tone=s.tone, look=json.dumps(s.finish_), half=s.R, shape=np.zeros(0) if s.shape is None else s.shape, sun=np.array(s.sunat, float), px=fpx)
            if s.only: return subprocess.run([sys.executable, os.path.join(ROOT, 'blender/carve.py'), s.name], check=True)
            fl = carve.paint(fl, s.tone, s.finish_, s.R, s.shape, s.sunat, fpx, s.calm, ink); say('floor')
        else:
            g = (fl @ np.array([0.21, 0.72, 0.07], np.float32))[..., None]; fl = mix(fl, g, s.calm * (1 - np.maximum(s.ink(px), np.maximum(ease(g, 3.2 * s.tone, 5.5 * s.tone), ease(1 - fl.min(-1, keepdims=True) / np.maximum(fl.max(-1, keepdims=True), 1e-3), 0.8, 0.95)))));
            fl = s.raised(fl, 'floor'); say('floor')
            os.makedirs(os.path.join(ROOT, 'build/grounds'), exist_ok=True); np.savez(os.path.join(ROOT, 'build/grounds', s.name + '.npz'), fl=fl.astype(np.float16), half=s.R, metal=tuple(s.metal)[:3], places=s.places)  # so that floors.py can paint again without Blender
            if s.only: return subprocess.run([sys.executable, os.path.join(ROOT, 'blender/floors.py'), s.name], check=True)
        if not s.places: fl = floors.paint(fl, s.name, s.R, tuple(s.metal)[:3])
        loop = [tuple(q) for q in s.shape] if s.shape is not None else circle(s.R, 96); me = bpy.data.meshes.new('floor'); me.from_pydata([(x, y, 0) for x, y in loop], [], [tuple(range(len(loop)))]); fo = bpy.data.objects.new('floor', me); sc.collection.objects.link(fo); me.materials.append(plain('bounce', '#55524f', 0, 0.8))
        for o in P['floor']: bpy.data.objects.remove(o)  # it reaches beyond the outline, so a plain sheet takes its place for the rest
        P['floor'] = [fo]
        if P['land']:
            for o in P['prop'] + P['floor'] + P['live']: o.visible_camera = False
            for o in P['land']: o.visible_camera = True
            s.camera((0, 0, 60), None, ortho=2 * s.reach); la = s.shoot(lp, lp, spp, True); say('land')
            y, x = np.mgrid[0:lp, 0:lp]; r = np.hypot(x - lp / 2 + 0.5, y - lp / 2 + 0.5) / (lp / 2) * s.reach; la[..., :3] /= np.maximum(la[..., 3:], 0.01); la[..., :3] = s.raised(la[..., :3], 'land'); la[..., 3] = 1 - ease(r, s.reach * 0.74, s.reach * 0.985)
        for o in P['land'] + P['floor'] + P['prop'] + P['live']: o.visible_camera = True
        # Props: one object, one texture.
        bpy.ops.object.select_all(action='DESELECT'); share = []
        for o in P['prop']:
            b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.normal.z < -0.97 and f.calc_center_median().z < 0.2], context='FACES'); b.to_mesh(o.data); b.free()  # nobody ever sees these from below
            m = o.data.attributes.new('mv', 'INT', 'FACE'); m.data.foreach_set('value', [moves.index(o['move']) + 1 if 'move' in o else 0] * len(o.data.polygons))
            if '_w' not in o.data.attributes: o.data.attributes.new('_w', 'FLOAT', 'POINT')
            o.select_set(True); co = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', co); r = np.linalg.norm(co.reshape(-1, 3)[:, :2], axis=1); share.append(np.full(len(r), np.clip(17 / np.median(r), 0.36, 1)))
        prop = P['prop'][0]; bpy.context.view_layer.objects.active = prop
        if len(P['prop']) > 1: bpy.ops.object.join()
        co = np.empty(len(prop.data.vertices) * 3); prop.data.vertices.foreach_get('co', co); prop.data.vertices.foreach_set('co', (co.reshape(-1, 3) * np.concatenate(share)[:, None]).ravel())  # far things get less of the picture
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.001, area_weight=0.3); bpy.ops.object.mode_set(mode='OBJECT'); prop.data.vertices.foreach_set('co', co); prop.data.update()
        tris = sum(len(p.vertices) - 2 for p in prop.data.polygons); say('unwrapped', tris, 'triangles')
        im = bpy.data.images.new('bake', bp, bp, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
        for m in prop.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
        sc.cycles.diffuse_bounces = 2; sc.cycles.samples = 3 if d else 5 if s.finish_ is None else 32; sc.render.bake.margin = 6; sc.render.use_persistent_data = False;  # a kept scene bakes black
        say(bpy.ops.object.bake(type='COMBINED', use_clear=False, target='IMAGE_TEXTURES', save_mode='INTERNAL')); pr = np.empty(bp * bp * 4, np.float32); im.pixels.foreach_get(pr); pr = s.raised(pr.reshape(bp, bp, 4)[::-1, :, :3], 'prop'); say('baked')
        # The simple meshes the game loads.
        for o in list(bpy.data.objects):
            if o is not prop and o is not fo and o.type in ('MESH', 'LIGHT') and o not in P['land'] + P['live']: bpy.data.objects.remove(o)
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
        # What moves becomes an object of its own, with the same picture; its marks go along as an attribute.
        def only(me, keep):
            b = bmesh.new(); b.from_mesh(me); q = b.faces.layers.int['mv']; bmesh.ops.delete(b, geom=[f for f in b.faces if f[q] != keep], context='FACES'); b.to_mesh(me); b.free()
        for i, m in enumerate(moves, 1): o = prop.copy(); o.data = prop.data.copy(); sc.collection.objects.link(o); only(o.data, i); o.name = o.data.name = json.loads(m)['do']; o['move'] = m
        only(prop.data, 0); prop.pop('move', None); prop.data.attributes.remove(prop.data.attributes['_w'])
        for m in sorted({o['move'] for o in P['live']}):
            bpy.ops.object.select_all(action='DESELECT'); q = [o for o in P['live'] if o['move'] == m]; bpy.context.view_layer.objects.active = q[0]
            for o in q: o.select_set(True)
            if len(q) > 1: bpy.ops.object.join()
            v = json.loads(m); q[0].name = q[0].data.name = v['do']; t = plain(v['do'], v.get('b') or v['col'], glow=1); q[0].data.materials.clear(); q[0].data.materials.append(t); q[0].data.polygons.foreach_set('material_index', [0] * len(q[0].data.polygons))
        to = os.path.join(ROOT, 'assets/grounds', s.name); os.makedirs(to, exist_ok=True)
        bpy.ops.object.select_all(action='SELECT')
        glb = os.path.join(to, 'ground.glb'); bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=False, export_normals=False, export_image_format='WEBP', export_image_quality=84, export_animations=False, export_yup=True, export_cameras=False, export_lights=False, export_apply=True, export_extras=True, export_attributes=True); subprocess.run(['node', os.path.join(ROOT, 'tools/ground.mjs'), glb], check=True)
        from PIL import Image
        c = np.clip(s.pan.c, 0, 1); c = np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055); Image.fromarray((c * 255 + 0.5).astype(np.uint8)).save(os.path.join(to, 'sky.webp'), quality=84, method=5)
        s.info['tris'] = tris + (sum(len(p.vertices) - 2 for p in land.data.polygons) if land else 0); json.dump(s.info, open(os.path.join(to, 'ground.json'), 'w'), indent=1)
        kb = [os.path.getsize(os.path.join(to, f)) >> 10 for f in ('ground.glb', 'sky.webp')]; say('written', kb, 'KB,', s.info['tris'], 'triangles'); s.look(out)

    def raised(s, a, part):
        """Shadows that would be black keep a little light."""
        to, p = s.lift[part]; l = np.maximum(a @ np.array([0.21, 0.72, 0.07], np.float32), 1e-4)[..., None]; return a * np.where(l < to, np.maximum(l / max(to, 1e-6), 0.02) ** (p - 1), 1).astype(np.float32)

    def ink(s, px):
        """Where the floor's inlays are: 1 there, 0 on stone."""
        sc = bpy.context.scene; kept = []; flat = {}
        for k in (0, 1): m = bpy.data.materials.new('ink'); nt, N, L = nodes(m); e = N('ShaderNodeEmission'); e.inputs[0].default_value = (k, k, k, 1); L(e.outputs[0], nt.nodes['Material Output'].inputs[0]); flat[k] = m
        for o in s.parts['floor']: o.hide_render = False; kept.append((o, o.data.materials[0])); o.data.materials[0] = flat[int(o['ink'])]
        sc.cycles.use_denoising = False; a = s.shoot(px, px, 3)[..., :1]; sc.cycles.use_denoising = True
        for o, m in kept: o.data.materials[0] = m
        if s.finish_ is not None:
            for o in s.parts['floor']: o.hide_render = not o.data.materials[0].name.startswith('calm')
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
        for at, to, fov in (((0, -25.8, 21.4), (0, -0.4, 0), 32), ((11, -7.5, 5.6), (-1.5, 1.5, 1.2), 34), ((-10, 8.5, 5.2), (1, -1, 1.3), 34)):
            s.camera(at, to, fov); pics.append(aces(s.shoot(1120, 630, 6)[..., :3]))
        from PIL import Image
        a = np.concatenate([pics[0], np.concatenate(pics[1:], 0)[::2, ::2]], 1); Image.fromarray((a * 255).astype(np.uint8)).save(os.path.join(ROOT, 'build/grounds', f'{s.name}.png')); print(s.name, 'finished', flush=True)


# ------------------------------------------------------------------ scenery
MID = lambda n='panel', a='#4c4b50', b='#403f45': stone(n, a, b, 0.5, 0.8, 0.05, cracks=0)  # the twenty panels: calm, a middle grey on which dark and bright monsters both read
def polar(r, a, z=0.0): return (r * math.cos(a), r * math.sin(a), z)
def swell(x, y, k, seed=0): return noise(np.stack([x * k, y * k, x * 0 + seed], -1), seed)


def far(a, r, clear=31):
    """A place in the ring of big scenery. In front it moves back behind the player's camera."""
    if math.sin(a) < 0 and abs(r * math.cos(a)) < 21: r = max(r, clear / -math.sin(a))
    return r * math.cos(a), r * math.sin(a)


def hexes(G, mat, spots, z=-5, part='prop'):
    """Basalt: clusters of six-sided columns. spots: (x, y, radius of the cluster, height)."""
    g = Geo()
    for x, y, R, h in spots:
        k = 0.95
        for i in range(-4, 5):
            for j in range(-4, 5):
                px, py = (i + 0.5 * (j % 2)) * k * 1.74, j * k * 1.5; d = math.hypot(px, py)
                if d < R: t = h * (1 - 0.55 * (d / R) ** 1.5) * G.rnd.uniform(0.82, 1.08) - z; g.lathe([(k * 0.98, 0), (k * 0.98, t - 0.1), (k * 0.86, t)], (x + px, y + py, z), 6, turn=math.pi / 6)
    G.add(g, mat, part, True, 20)


def spires(G, mat, spots, z=-6, n=11, bend=0.1, sharp=50):
    """Rock needles and crags. spots: (x, y, radius, height)."""
    g = Geo()
    for x, y, r, h in spots:
        s = G.rnd.uniform(0, 50); prof = [(r * k * G.rnd.uniform(0.88, 1.12), h * u) for k, u in ((1.25, 0), (1.0, 0.16), (0.86, 0.3), (0.7, 0.48), (0.52, 0.66), (0.33, 0.83), (0.1, 1.0))]
        g.lathe(prof, (x, y, z), n, lambda a, t: 1 + 0.2 * np.sin(a * 3 + s + t * 2) + 0.12 * np.sin(a * 5 + s * 2 - t * 3), lean=(G.rnd.uniform(-bend, bend), G.rnd.uniform(-bend, bend)))
    G.add(g, mat, sharp=180 if G.renew and n > 7 else sharp)


def crags(G, mat, spots, z=-6, n=26, flow=None, calm=False):
    """Mountains of real rock: buttresses, gullies and ledges, with lower shoulders around the peak. spots: (x, y, radius, height).
    flow: a material that runs down every second mountain in winding streams, on the side of the arena. calm: rounded by wind and heat, without splinters."""
    g, f_, R = Geo(), Geo(), G.rnd; calm = calm or G.renew
    def peak(x, y, r, h, n, m, s):
        a, u = np.linspace(0, T, n, endpoint=False), np.linspace(0, 1, m); A, U = np.meshgrid(a, u); lean = R.uniform(-0.16, 0.16), R.uniform(-0.16, 0.16)
        q = np.stack([np.cos(A) * 1.5 + s, np.sin(A) * 1.5, U * h / r * 0.55], -1); ridge = 1 - np.abs(noise(q, 3)) * 2.2; low = noise(np.stack([np.cos(A) * 0.9 + s, np.sin(A) * 0.9, U * 1.6 + s], -1), 8); fine = noise(q * 2.7, 5)
        k = (1.18 * (1 - U) ** 0.8 + 0.13 * (1 - U ** 6)) * (1 + 0.34 * ridge + 0.42 * low + 0.12 * fine); led = 0.07 * np.sin(U * 17 + 4 * low + s)
        if calm: k = (1.18 * (1 - U) ** 0.8 + 0.13 * (1 - U ** 6)) * (1 + 0.2 * noise(q * 0.8, 3) + 0.4 * low); led = 0.05 * np.sin(U * 12 + 3 * low + s)
        H = h * (U + led * 0.35 * (1 - U) + 0.05 * low * U)
        rad = r * np.maximum(k * (1 + led), 0.03); bx, by = lean[0] * h * U ** 1.4, lean[1] * h * U ** 1.4
        P = np.stack([x + bx + rad * np.cos(A), y + by + rad * np.sin(A), z + H], -1); g.grid(P, (False, True), (False, True)); return P
    def stream(P, a, top, wide, s):  # lies on the rock: the surface is read from the mesh of the mountain
        m, n = P.shape[:2]; U, V = np.meshgrid(np.linspace(0, top, 20), np.linspace(-1, 1, 7), indexing='ij'); k = 1 - U / top
        A = a + 0.2 * np.sin(U * 13 + s) * (0.4 + k) + V * wide * (0.3 + 0.7 * k ** 0.7) * (1 + 0.45 * noise(np.stack([U * 9 + s, np.sign(V) * 2, U * 0], -1), 4)) * np.minimum(1, 0.15 + 5 * k)
        i, j = U * (m - 1), (A % T) / T * n; i0, j0 = np.minimum(i.astype(int), m - 2), j.astype(int) % n; u, v = (i - i0)[..., None], (j - np.floor(j))[..., None]; j1 = (j0 + 1) % n
        Q = (P[i0, j0] * (1 - v) + P[i0, j1] * v) * (1 - u) + (P[i0 + 1, j0] * (1 - v) + P[i0 + 1, j1] * v) * u; Q[..., :2] += (np.stack([np.cos(A), np.sin(A)], -1) * (0.5 * (1 - V ** 2) - 0.02)[..., None]); f_.grid(Q, t=np.stack([V + 4 * (len(f_.v) // V.size), U / top * -1 + 1], -1))
    for o, (x, y, r, h) in enumerate(spots):
        s = R.uniform(0, 50); P = peak(x, y, r, h, n, 15, s); b = math.atan2(-y, -x)
        if flow and o % 2: stream(P, b + 0.1, R.uniform(0.55, 0.72), 0.27, s); stream(P, b - 0.62, R.uniform(0.3, 0.45), 0.15, s + 5)
        for i in range(2): c = b + (1.5 if i else -1.5) + R.uniform(-0.35, 0.2); f = R.uniform(0.38, 0.7); peak(x + r * 0.95 * math.cos(c), y + r * 0.95 * math.sin(c), r * R.uniform(0.42, 0.62), h * f, 14, 9, s + i * 7 + 3)
    G.add(g, mat, sharp=180 if calm else 42)
    if flow: G.add(f_, flow, 'live', turn=False, sharp=80, move=json.loads(flow['fall']))


def mesas(G, mat, spots, z=-3):
    """Flat-topped rocks in layers. spots: (x, y, radius, height)."""
    c = Geo()
    for x, y, w, t in spots:
        n = 6; pr = []; s = x + y
        for i in range(n): q = i / n; pr += [(w * (1.12 - 0.3 * q) + 0.3 * (i % 2), t * q), (w * (1.08 - 0.3 * q) - 0.15 * (i % 2), t * (q + 0.8 / n))]
        c.lathe(pr + [(w * 0.7, t), (0.02, t + 0.1)], (x, y, z), 22, lambda u, k, s=s: 1 + 0.13 * np.sin(u * 3 + s * 9) + 0.07 * np.sin(u * 7 + s * 5))
    G.add(c, mat, sharp=50)


def ribs(G, mat, r=17, n=5, y0=-6.5, step=4.4, z=-4, high=10, thick=0.62, inward=6):
    g = Geo()
    for sg in (-1, 1):
        for i in range(n):
            y = y0 + i * step; k = 1 - 0.08 * abs(i - 2)
            g.tube([(sg * (r - 1), y, z), (sg * (r + 1.6), y + 0.2, z + high * 0.35), (sg * (r + 1.2), y + 0.5, high * 0.45), (sg * (r - 1.6), y + 0.9, high * 0.82 * k), (sg * (r - inward), y + 1.3, high * k)], np.array([1.0, 1.05, 0.9, 0.62, 0.1]) * thick, 12, 0.8, 6)
    G.add(g, mat)


def arches(G, stone_, metal, spots, w=3.4, h=6.5, z=0.0, thick=0.42, point=1.25):
    """Pointed arches: (x, y, direction it faces)."""
    g, m = Geo(), Geo()
    for x, y, a in spots:
        c, s_ = math.cos(a + math.pi / 2), math.sin(a + math.pi / 2); P = lambda u, v: (x + c * u, y + s_ * u, z + v)
        for sg in (-1, 1):
            g.box(P(sg * w / 2, 0), (thick * 3, thick * 3, thick * 1.5), a, 0.08); g.tube([P(sg * w / 2, 0.5), P(sg * w / 2, h * 0.6), P(sg * w * 0.43, h * 0.78), P(sg * w * 0.24, h * 0.92), P(0, h * 0.86 * point)], thick, 10, smooth=3)
            m.lathe([(thick * 1.1, 0), (thick * 1.32, 0.08), (thick * 1.32, 0.2), (thick * 1.1, 0.28)], P(sg * w / 2, h * 0.56), 14)
        m.blob(P(0, h * 0.86 * point + 0.15), (0.4, 0.4, 0.5), n=7, rough=0)
    G.add(g, stone_); G.add(m, metal)


def towers(G, wall, metal, glow, spots, z=-8, roof='cone', n=14, windows=3):
    """Round towers with a crown, a roof and lit windows. spots: (x, y, radius, height above 0)."""
    g, m, l = Geo(), Geo(), Geo()
    for x, y, r, h in spots:
        t = h - z; g.lathe([(r * 1.25, 0), (r * 1.05, t * 0.18), (r, t * 0.3), (r * 0.94, t * 0.8), (r * 1.22, t * 0.87), (r * 1.22, t * 0.93), (r * 0.9, t * 0.935), (r * 0.9, t)], (x, y, z), n)
        for q in (0.3, 0.86): m.lathe([(r * 1.04, t * q), (r * 1.1, t * q + 0.1), (r * 1.1, t * q + 0.4), (r * 1.0, t * q + 0.5)] if q < 0.5 else [(r * 1.22, t * q), (r * 1.3, t * q + 0.1), (r * 1.3, t * q + 0.35), (r * 1.2, t * q + 0.45)], (x, y, z), n)
        if roof == 'cone': m.lathe([(r * 1.25, 0), (r * 0.8, r * 1.0), (r * 0.42, r * 2.2), (r * 0.12, r * 3.6), (0.02, r * 4.4)], (x, y, h), n)
        elif roof == 'dome': m.lathe([(r * 1.02, 0), (r * 1.1, r * 0.4), (r * 0.95, r * 0.9), (r * 0.55, r * 1.35), (r * 0.12, r * 1.6), (r * 0.08, r * 2.0), (0.02, r * 2.5)], (x, y, h), n)
        a0 = math.atan2(-y, -x)
        for i in range(windows):
            for da in (-0.62, 0.0, 0.62): l.blob((x + r * 0.95 * math.cos(a0 + da), y + r * 0.95 * math.sin(a0 + da), z + t * (0.42 + 0.14 * i)), (r * 0.15, r * 0.15, r * 0.34), n=4, rough=0)
    G.add(g, wall); G.add(m, metal); G.add(l, glow)


def banners(G, cloth, metal, spots, h=6.0, w=1.7):
    """Long flags on poles: (x, y, foot height, direction they face)."""
    c, m = Geo(), Geo(); u, v = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 8))
    for x, y, z, a in spots:
        fx, fy, sx, sy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a); d = 0.35 + 0.16 * np.sin(u * 5 + v * 3 + x) * v; q = u * w / 2; zz = z + h - 0.4 - v * h * 0.78 - 0.5 * (1 - np.abs(u)) * (v > 0.99)
        for o in (0.0, 0.05): P = np.stack([x + sx * q + fx * (d + o), y + sy * q + fy * (d + o), zz], -1); c.grid(P[::-1] if o else P, t=np.stack([u, v ** 1.5], -1)[::-1 if o else 1])
        m.tube([(x, y, z - 1.5), (x, y, z + h)], 0.12, 8); m.tube([(x + sx * -w * 0.58 + fx * 0.35, y + sy * -w * 0.58 + fy * 0.35, z + h - 0.35), (x + sx * w * 0.58 + fx * 0.35, y + sy * w * 0.58 + fy * 0.35, z + h - 0.35)], 0.09, 6); m.blob((x, y, z + h + 0.2), (0.24, 0.24, 0.34), n=6, rough=0)
    G.add(c, cloth, turn=False, sharp=80, move=dict(do='sway', amp=0.3)); G.add(m, metal)


def falls(G, mat, spots):
    """Falling water, lava or light: (x, y, top, bottom, width, direction it falls towards)."""
    g = Geo(); u, v = np.meshgrid(np.linspace(-1, 1, 13), np.concatenate([[0, 0.02, 0.05, 0.09, 0.14], np.linspace(0.2, 1, 9)]))
    for x, y, z1, z0, w, a in spots:  # it wells up behind the lip, bends over it and falls in uneven strands
        edge = 0.32 * noise(np.stack([v * 0 + x, u * 2.2, v * 0 + y], -1), 4); over = np.clip(v / 0.12, 0, 1); side = 1 + 0.16 * noise(np.stack([v * 5, np.sign(u) * 3 + x, v * 0], -1), 9) * np.minimum(v * 5, 1)
        out = -1.5 + 2.2 * over ** 0.7 + 1.1 * v + 0.2 * np.sin(u * 7 + x) * over - 0.7 * u * u; q = u * w / 2 * (0.72 + 0.2 * over + 0.22 * v) * side; top = z1 + w * (0.12 * edge - 0.16 * np.abs(u) ** 2.5)
        g.grid(np.stack([x - math.sin(a) * q + math.cos(a) * out, y + math.cos(a) * q + math.sin(a) * out, top + (z0 - top) * np.clip((v - 0.03) / 0.97, 0, 1) ** 1.35], -1)[::-1], t=np.stack([u + 4 * (len(g.v) // u.size), v], -1)[::-1])
    G.add(g, mat, 'live', turn=False, sharp=80, move=json.loads(mat['fall']))


def streaks(name, a, b, glow=0.6, scale=1.6, **kind):
    """Water or lava that falls: long streaks. kind: more for game/life.js, such as hot='#ffd080' for lava, speed, shine."""
    m = bpy.data.materials.new(name); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; g, k, n, r = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'), N('ShaderNodeTexNoise'), N('ShaderNodeValToRGB'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = (scale, scale, scale * 0.09); L(g.outputs['Position'], k.inputs[0]); L(k.outputs[0], n.inputs['Vector']); n.inputs['Detail'].default_value = 3
    e = r.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = 0.36, rgb(a), 0.66, rgb(b); L(n.outputs['Fac'], r.inputs[0]); L(r.outputs[0], p.inputs['Base Color']); L(r.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow; p.inputs['Roughness'].default_value = 0.5
    m['fall'] = json.dumps(dict(do='fall', a=a, b=b, **kind)); return m


def windows(name, wall, lit='#ffc880', cool='#8ad0ff', much=0.45, cell=(1.1, 1.3), glow=1.0):
    """Dark walls with rows of lit windows."""
    m = plain(name, wall, 0.2, 0.5); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry'); s, n = N('ShaderNodeSeparateXYZ'), N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); L(g.outputs['Normal'], n.inputs[0])
    def op(k, a, b=0.0):
        q = N('ShaderNodeMath'); q.operation = k
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]
    u, w = op('DIVIDE', op('ADD', s.outputs[0], s.outputs[1]), cell[0]), op('DIVIDE', s.outputs[2], cell[1]); c = N('ShaderNodeCombineXYZ'); L(op('FLOOR', u), c.inputs[0]); L(op('FLOOR', w), c.inputs[1]); r = N('ShaderNodeTexWhiteNoise'); r.noise_dimensions = '2D'; L(c.outputs[0], r.inputs['Vector'])
    on = op('MULTIPLY', op('MULTIPLY', op('GREATER_THAN', op('FRACT', u), 0.25), op('GREATER_THAN', op('FRACT', w), 0.4)), op('MULTIPLY', op('GREATER_THAN', r.outputs['Value'], 1 - much), op('LESS_THAN', op('ABSOLUTE', n.outputs[2]), 0.5)))
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value, x.inputs[7].default_value = rgb(lit), rgb(cool); y = N('ShaderNodeSeparateColor'); L(r.outputs['Color'], y.inputs[0]); L(op('GREATER_THAN', y.outputs[1], 0.72), x.inputs[0]); L(x.outputs[2], p.inputs['Emission Color']); L(op('MULTIPLY', on, glow), p.inputs['Emission Strength'])
    return m


def cracked(name, a, b, hot, cold=9.5, glow=1.6, scale=0.42):
    """Natural rock whose thin cracks glow, but only outside the field."""
    m = stone(name, a, b, 0.55, 0.7, 0.25, cracks=0.35); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry'); wa, add, vo = N('ShaderNodeTexNoise'), N('ShaderNodeVectorMath'), N('ShaderNodeTexVoronoi'); wa.inputs['Scale'].default_value, wa.inputs['Detail'].default_value = 0.8, 3; L(g.outputs['Position'], wa.inputs['Vector'])
    add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = (1.6, 1.6, 0); L(wa.outputs['Color'], add.inputs[0]); L(g.outputs['Position'], add.inputs[2]); vo.feature, vo.inputs['Scale'].default_value = 'DISTANCE_TO_EDGE', scale; L(add.outputs[0], vo.inputs['Vector'])
    k, r, v, q = N('ShaderNodeMapRange'), N('ShaderNodeMapRange'), N('ShaderNodeVectorMath'), N('ShaderNodeMath'); k.inputs['From Min'].default_value, k.inputs['From Max'].default_value, k.inputs['To Min'].default_value, k.inputs['To Max'].default_value = 0.004, 0.03, 1, 0; L(vo.outputs['Distance'], k.inputs['Value'])
    v.operation = 'LENGTH'; L(g.outputs['Position'], v.inputs[0]); r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = cold, cold + 2.6; L(v.outputs['Value'], r.inputs['Value']); q.operation = 'MULTIPLY'; L(k.outputs[0], q.inputs[0]); L(r.outputs[0], q.inputs[1]); z = N('ShaderNodeMath'); z.operation = 'MULTIPLY'; z.inputs[1].default_value = glow; L(q.outputs[0], z.inputs[0])
    p.inputs['Emission Color'].default_value = rgb(hot); L(z.outputs[0], p.inputs['Emission Strength']); return m


def lanterns(G, metal, glow, spots, col, power=90, h=1.2, ball=0.38):
    """A light on a slim stand."""
    q, l = Geo(), Geo()
    for x, y in (G.aside(*p) for p in spots): q.lathe([(0.48, 0), (0.48, 0.12), (0.2, 0.28), (0.13, h * 0.75), (0.42, h * 0.95), (0.38, h)], (x, y, 0), 14); l.blob((x, y, h + 0.3), (ball,) * 3, 1, 0, 9); G.lamp((x * 0.95, y * 0.95, h + 0.8), col, power)
    G.add(q, metal); G.add(l, glow)


# ------------------------------------------------------------------ the themes
def arena(G):
    """A dark colosseum at dusk, bronze set into slate, sentinels all round."""
    k = Sky(); k.fade((-1, '#0d0c12'), (-0.12, '#231c22'), (0.0, '#c8713c', 1.3), (0.1, '#a5564a'), (0.3, '#4a3a5c'), (1, '#121830')); at = (-12, 6.5, 13)
    k.light((-10, 11, 2.6), '#ffb060', 2.2, 1.2, 5, 9); k.clouds('#ff9a5c', '#4a2c40', 0.42, 2.0, 0.03, 0.6); k.hills('#2a1c26', 7, -2, haze='#b0624a'); k.hills('#17121b', 6, -4, seed=11, haze='#5a3238')
    G.panorama(k, 0.95); G.sun(at, '#ffd8b0', 3.4); G.haze = ('#5a3638', 0.45); G.calm = 0.65
    slab, wall, br, fire, glow = stone('slab', '#67656a', '#4a484e', 0.5, 0.9, 0.16, cracks=0.35), stone('wall', '#75685f', '#5a4f4b', 0.75, 0.8, 0.3, cracks=0.3), plain('bronze', '#b5793a', 1, 0.3, bump=0.05), plain('fire', '#ff8a2c', glow=1.1), plain('eye', '#ffb050', glow=1.2)
    G.floor(slab, MID('panel', '#3c3b41', '#323137'), br); G.edge(wall, br, 2.4, 3, 0.75); G.ground(stone('sand', '#6a5a50', '#52463f', 0.9, 0.5, 0.4, cracks=0.4), lambda x, y, r, a: -2.35 + 0.12 * swell(x, y, 0.5))
    g, m = Geo(), Geo()
    for i in range(6): r = 19.5 + i * 1.7; g.arc(r, r + 1.8, -2.6, -1.4 + i * 0.95, n=96, ch=0.08)  # the stands
    m.arc(19.4, 19.6, -1.55, -1.33, n=96, ch=0.02)
    for a in np.linspace(0, T, 8, endpoint=False) + T / 16:  # stairs up through the tiers
        for i in range(11): r = 18.9 + i * 0.85; g.arc(r, r + 0.86, -2.5, -1.45 + i * 0.52, a - 1.0 / r, a + 1.0 / r, 3, 0.04)
    G.add(g, wall); G.add(m, br); red = plain('cloth', '#7a2220', 0, 0.8)
    for i in range(14):
        a = i * T / 14 + T / 28; x, y = 30.5 * math.cos(a), 30.5 * math.sin(a); G.column(wall, br, x, y, 3.2, 8 if y > -6 else 4.5, 0.85, broken=i % 5 == 3)
    q = Geo()
    for i in (1, 2, 4, 5): q.arc(29.5, 31.5, 11.0, 12.0, i * T / 14 + T / 28 - 0.03, (i + 1) * T / 14 + T / 28 + 0.03, 8, 0.1)
    G.add(q, wall); banners(G, red, br, [(*polar(27.4, a)[:2], 2.4, a + math.pi) for a in (0.1, 0.5, 1.12, 2.02, 2.64, 3.04, 3.6, 5.82)], 6.6, 2.0)
    for a in (0.62, 2.52, 1.25, 1.89): G.guardian(wall, br, glow, *polar(17, a)[:2], -2.35, 9.5)
    for a in (-0.62, math.pi + 0.62): G.guardian(wall, br, glow, *polar(18.2, a)[:2], -2.35, 7)
    for a in (0.0, 0.93, 2.21, math.pi, 1.571, -0.95, -2.19): G.brazier(br, fire, *polar(13.1, a)[:2], 0, 0.72, 150)
    G.info.update(fill=['#b8a8c0', '#4a3830', 0.65], fog=['#5a3a3c', 46, 120], specks=dict(n=130, color='#ffb070', light=1.4, speed=0.35, size=0.07, sway=0.7))


def dragon(G):
    """A plateau of dark, smooth basalt in a caldera, between the ribs of something ancient. The lava glows only far below and behind."""
    k = Sky(); k.fade((-1, '#1c100d'), (-0.15, '#5c2616', 1.0), (0.0, '#c0623a', 1.15), (0.12, '#74402f'), (0.4, '#33221f'), (1, '#171110')); k.clouds('#b0694c', '#33221e', 0.5, 1.5, 0.0, 0.9, flat=2.4); k.hills('#2c1c18', 15, -4, 1.3, haze='#8c4830', sharp=0, steps=4); k.hills('#1e1412', 8, -5, 1.9, 21, haze='#5a2e20', sharp=0, steps=4); G.panorama(k, 0.9)
    G.sun((-7, 8, 14), '#ffe2c8', 3.4, 0.09); G.haze = ('#4a2a20', 0.55); G.calm = 0.8; G.tone = 0.08; G.lift = dict(floor=(0, 1), land=(0.012, 0.75), prop=(0.03, 0.7)); r = random.Random(4); dark = ('#312a29', '#4b413e', '#6a5c57')
    rock, crag, iron, bone = soft('rock', *dark, bump=0.6, edge=0.07), soft('crag', '#302624', '#483a36', '#65544c', 'sand', 0.8, 0.5, 0.6, 0, foot=(-6, 4)), soft('iron', '#4a3528', '#7a5a42', '#a07c5c', 'metal', 0.4), soft('bone', '#8a705a', '#b0967c', '#cdb59a', 'bone', 0.55, 0.8, 0.5, 0)
    def land(x, y, q):  # cooled lava in soft folds; far out broad slow rivers still burn
        w, v = floors.fbm(x, y, 0.07, 3, 3), np.abs(floors.fbm(x + 40, y, 0.034, 9, 3)); wide = 0.02 + 0.085 * ease(q, 20, 32) + 0.13 * ease(y, 14, 21) * ease(-np.abs(np.abs(x) - 9), -9, -3); a = ease(wide - v, 0, 0.07) * ease(q, 17.5, 22); near = np.exp(-np.maximum(v - wide, 0) / 0.035) * ease(q, 18, 24)
        fold = np.sin(9 * (0.35 * y + 2.6 * w + 0.5 * floors.noise(x, y, 0.35, 5))); t = 0.5 * floors.fbm(x, y, 0.1, 6, 4) + 0.10 * fold + 0.10 * floors.noise(x, y, 2.4, 7); return ramp(dark, t - 0.1), (lin('#c23c0c') * (0.42 * a + 0.05 * near)[..., None] + lin('#ff8a38') * (0.45 * a ** 3 * (0.75 + 0.9 * floors.fbm(x, y, 0.5, 21, 3)))[..., None]), 0.9 * w + 0.035 * fold + 0.01 * floors.noise(x, y, 2.4, 7) - 0.5 * a
    P = smooth([polar((13.4 + r.uniform(0, 2.0)) * (1.06 if abs(math.cos(a)) > 0.7 else 1), a)[:2] for a in np.linspace(0, T, 20, endpoint=False)], 3)
    G.floor(None, None, None, star=6, shape=P, finish=dict(tones=('#3c3331', '#5e524e', '#83756f'), stones='plates', size=5.4, grain='basalt', star=6, gloss=0.5)); G.edge(soft('cliff', *dark, 'sand', 0.75, 0.6, 0.6, 0, foot=(-6, -1)), iron, 5.4, rough=0.3, flare=1.6); G.ground(sheet('lava', G.reach, land), lambda x, y, q, a: -5 + 0.25 * swell(x, y, 0.3), r0=11)
    ribs(G, bone, 18.6, 5, -5.5, 4.6, -5.5, 11.5, 0.7, 6.5); hexes(G, rock, [(*polar(q, a)[:2], 3.0, h) for a, q, h in ((0.62, 25, 4), (1.15, 23.5, 3), (2.0, 23.5, 2.5), (2.5, 25, 5))] + [(-9, -21, 2.2, -2.5), (10, -20, 2.2, -2.8)], -5.5)
    crags(G, crag, [(*far(a + r.uniform(-0.1, 0.1), q), w, h) for a, q, w, h in ((0.05, 30, 4, 15), (0.35, 34, 5, 24), (0.8, 33, 4, 17), (1.2, 36, 6, 27), (1.95, 36, 6, 25), (2.4, 33, 4.4, 18), (2.8, 34, 5, 23), (3.1, 30, 4, 14), (3.5, 32, 5, 18), (3.9, 34, 5, 22), (4.3, 36, 5, 15), (4.75, 36, 6, 20), (5.2, 36, 5, 17), (5.6, 34, 5, 23), (5.95, 32, 4, 16))], flow=streaks('lavafall', '#b03410', '#f08038', 0.55, 0.8, hot='#ffc078', speed=0.25), calm=True)
    eyes = predator(G, bone, plain('socket', '#140b09', 0, 0.95), soft('fang', '#a88e70', '#d0b898', '#e6d4ba', 'bone', 0.4, 1, 0.3, 0), (6.4, 30.0, 1.5), -T / 4 - 0.5, 1.45, 0.26, 0.05, horns=[([(1.3, 1.2, 3.3), (-0.4, 2.3, 4.6), (-3.0, 3.3, 5.6), (-5.2, 3.5, 7.4), (-6.2, 2.9, 9.8)], [0.75, 0.72, 0.56, 0.34, 0.05]), ([(0.3, 1.9, 2.4), (-1.6, 3.2, 2.9), (-3.6, 4.0, 3.9), (-4.8, 4.1, 5.4)], [0.5, 0.42, 0.28, 0.04])])  # the skull behind the plateau
    h = Geo(); [h.blob(e, (0.42, 0.42, 0.42), 1, 0, 8) for e in eyes]; G.add(h, plain('eyes', '#ff7a30', glow=1.3), move=dict(do='pulse', amp=0.35, speed=1.2)); G.lamp((-3.5, 17.5, 7.5), '#ffd8b8', 2600, 2); G.rocks(rock, 18, 17, 28, -5.2, (0.6, 1.6))
    for a in (0.25, 1.05, 2.09, 2.89, -0.6, T / 2 + 0.6): G.brazier(iron, plain('fire', '#ff8a3a', glow=1.1), *polar(13.0, a)[:2], 0, 0.72, 40, '#ffb080', ('#e0601c', '#ffb868'))
    for x, y in ((10, 21), (-10, 21), (25, 12), (-25, 12), (0, -30), (30, -14), (-30, -14)): G.lamp((x, y, -2.5), '#ff7a3c', 800, 2)
    G.info.update(fill=['#d0b0a0', '#7a4630', 0.7], fog=['#5a3226', 48, 125], flow=dict(do='lava', speed=0.04, far=0.02), specks=dict(n=120, color='#ff9a58', light=1.6, speed=0.6, size=0.06, sway=0.9))


def ramp(tones, t):
    """Three neighbouring tones for a map of numbers around 0."""
    t = np.clip(np.asarray(t) + 0.5, 0, 1)[..., None]; a, b, c = (lin(q) for q in tones); return np.where(t < 0.5, mix(a, b, t * 2), mix(b, c, t * 2 - 1)).astype(np.float32)


def chart(G, mat, seed=5):
    """Fine lines of a star chart: rings outside the places, constellations beside them."""
    g, d, r = Geo(), Geo(), random.Random(seed); ln = lambda a, b, w=0.02: g.tube([(*a, 0.0), (*b, 0.0)], w, 4)
    for q, w in ((11.3, 0.035), (11.62, 0.02)): g.band(circle(q + w, 160), circle(q - w, 160), -0.1, 0.012, 0.004)
    for i in range(96): a = i * T / 96; ln(polar(11.3, a)[:2], polar(11.3 + (0.32 if i % 4 == 0 else 0.15), a)[:2])
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = [(sx * (8.35 + r.uniform(0, 1.9) * (1 - 0.1 * i)), sy * (1.1 + i * 1.05)) for i in range(6)]
            for i, c in enumerate(q):
                d.blob((*c, 0), ((0.13 if i % 2 else 0.09),) * 2 + (0.02,), n=5, rough=0)
                if i: ln(q[i - 1], c)
            ln(q[1], q[3], 0.014); d.blob((sx * 0.6 * 14, sy * 0.4, 0), (0.06, 0.06, 0.02), n=5, rough=0)
    G.add(g, mat, 'floor', ink=True); G.add(d, mat, 'floor', ink=True)


def magician(G):
    """A star-shaped observatory adrift among towers and stars."""
    k = Sky(); k.fade((-1, '#120b2c'), (-0.2, '#2a1a58'), (0.0, '#6a48a8', 1.1), (0.2, '#2a1e5c'), (1, '#070614')); k.stars(4200, power=2.2, band=[('#8a5cff', 0.7, 31), ('#ff7ac8', 0.32, 32), ('#6ad0ff', 0.4, 33)]); k.light((-14, -9, 9), '#dcd0ff', 3.2, 0.5, 2.2, 8); k.ball((13, 22, 9), 9, '#e0a078', '#6a3a78', (-14, -9, 9)); k.ball((-26, -8, 13), 4, '#8ad0d8', '#2a4a8a', (-14, -9, 9)); k.clouds('#b094e8', '#3a2872', 0.4, 2.4, -0.16, 0.22, 8); G.panorama(k, 0.9)
    G.sun((-9, -6, 13), '#ece6ff', 3.2); G.haze = ('#4a3488', 0.55); G.calm = 0.85; G.tone = 0.042
    slab, wall, gold, glow, roof = stone('slab', '#4c4b56', '#3a3943', 0.22, 0.5, 0.06, cracks=0), marble('wall', '#a49cbc', '#7a7098', '#d8ccf4', 0.35, 0.4, 0.1, 0.2), plain('gold', '#e0b45c', 1, 0.24), plain('glow', '#b48cff', glow=1.0), plain('roof', '#5a3a9c', 0.3, 0.4)
    P = [polar(16.6 if i % 2 == 0 else 13.0, i * T / 16 + T / 16)[:2] for i in range(16)]; G.floor(slab, MID('panel', '#5e5d66', '#504f59'), gold, star=12, glow=gold, shape=P, layout='rings', step=2.4); chart(G, gold); G.edge(wall, gold, 2.4, 2, 0.6, -0.3)
    G.ground(liquid('mist', '#1a1240', '#6a54b0', 0.12, 0.8, 0.2, 0.3, 0.12), lambda x, y, r, a: -9 + 1.2 * swell(x, y, 0.16), r0=8); g = Geo(); g.lathe([(0.3, -11), (3.5, -7.5), (7.5, -5.0), (12, -3.0), (13.6, -2.2)], (0, 0, 0), 40, lambda a, t: 1 + 0.05 * np.sin(a * 7)); G.add(g, wall)
    tips = [i * T / 8 + T / 16 for i in range(4)]; q, m = Geo(), Geo()
    for a in tips: G.column(wall, gold, *polar(15.3, a)[:2], 0, 7.4, 0.5)
    for a, b in zip(tips, tips[1:]): q.arc(14.8, 15.8, 7.3, 7.9, a, b, 12, 0.08); m.arc(14.72, 14.84, 7.45, 7.62, a, b, 12, 0.03)
    G.add(q, wall); G.add(m, gold); b = Geo(); c = np.array((0, 24, 6.0))  # the orrery
    for r, tx, ty, v in ((9.6, 0.35, 0.1, 0.07), (7.4, -0.5, 0.45, -0.1), (5.2, 0.9, -0.3, 0.15)):
        m, w = Geo(), Geo(); a = np.linspace(0, T, 56, endpoint=False); p = np.stack([np.cos(a), 0 * a, np.sin(a)], -1) * r; cx, sx, cy, sy = math.cos(tx), math.sin(tx), math.cos(ty), math.sin(ty); p = p @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) + c; d = np.roll(p, -1, 0) - p
        m.grid([[pp + 0.19 * (math.cos(t) * u + math.sin(t) * np.cross(dd / np.linalg.norm(dd), u)) for t in np.linspace(0, T, 8, endpoint=False)] for pp, dd, u in ((p[i], d[i], (p[i] - c) / r) for i in range(56))], (True, True)); w.blob(p[int(5 + r * 3)], (0.95,) * 3, 1, 0.02, 11); go = dict(do='turn', at=[0, 24, 6], axis=[0, 0.3, 1], speed=v); G.add(m, gold, move=go); G.add(w, wall, move=go)
    b.blob(c, (1.9, 1.9, 1.9), 2, 0.02, 16); G.add(b, plain('star', '#ffd8a0', glow=1.0)); G.lamp(tuple(c - (0, 3, 0)), '#ffcf9a', 1200, 1.5)
    S = [(*far(a, r), w, h) for a, r, w, h in ((0.1, 29, 2.2, 7), (0.42, 34, 2.8, 13), (0.85, 31, 2.0, 9), (2.25, 31, 2.0, 10), (2.72, 34, 2.9, 14), (3.06, 29, 2.2, 6), (3.5, 31, 2.6, 10), (3.95, 35, 3, 13), (4.45, 36, 2.4, 9), (4.98, 36, 2.6, 11), (5.45, 35, 3, 14), (5.9, 31, 2.4, 9))]
    towers(G, wall, roof, plain('window', '#ffcf80', glow=1.0), S, -5, 'dome'); i = Geo()
    for n, (x, y, w, h) in enumerate(S): i.lathe([(0.2, -7 - w), (w * 0.9, -4 - w * 0.6), (w * 1.9, -1.4), (w * 2.1, -0.4), (w * 1.7, 0.1)], (x, y, -5), 12, lambda a, t, n=n: 1 + 0.14 * np.sin(a * 3 + n) + 0.08 * np.sin(a * 7 + n))
    G.add(i, stone('isle', '#6a5c8c', '#43386a', 0.85, 0.6, 0.4, cracks=0.2), sharp=60); cr, z = Geo(), Geo()
    for j in range(8):
        a = j * T / 8; x, y, _ = polar(12.35, a); cr.lathe([(0.02, 0.7), (0.3, 1.2), (0.3, 1.7), (0.02, 2.6)], (x, y, 0), 6); z.lathe([(0.5, 0), (0.5, 0.12), (0.2, 0.25), (0.14, 0.5), (0.34, 0.8), (0.3, 0.84)], (x, y, 0), 16); G.lamp((x, y, 2.1), '#a880ff', 100)
    G.add(z, gold); G.add(cr, glow, sharp=20, move=dict(do='bob', amp=0.13)); G.info.update(fill=['#b8ace8', '#3a2a6a', 0.75], fog=['#3a2872', 50, 130], flow=dict(do='mist', speed=0.03, far=0.05), specks=dict(n=170, color='#cdb4ff', light=1.6, speed=0.22, size=0.07, sway=0.8))


def shadow(G):
    """The roof of a moonlit house, above a town of towers."""
    k = Sky(); k.fade((-1, '#0b0d22'), (-0.15, '#1c2450'), (0.0, '#5a6cae', 1.0), (0.15, '#26305f'), (1, '#070916')); k.stars(2200, power=1.5); k.light((-18, 9, 8), '#e8ecff', 3.4, 0.55, 5.5, 9); k.clouds('#8f9cd0', '#1c2348', 0.42, 2.0, 0.0, 0.55, 14, 4); k.hills('#2a3566', 9, -3, 1.3, haze='#6a7ab8'); k.hills('#12173a', 8, -5, 2.0, 8, haze='#36417a'); G.panorama(k, 0.85)
    G.sun((-14, 5.5, 12), '#eef1ff', 3.2); G.haze = ('#33406f', 0.6); G.calm = 0.8; G.tone = 0.078; G.lift = dict(floor=(0.055, 0.5), land=(0.06, 0.6), prop=(0.06, 0.6))
    slab, tile, wood, silver = stone('slab', '#8c8e9a', '#70727e', 0.45, 0.9, 0.12, cracks=0.22), stone('tile', '#3c4474', '#2a3058', 0.35, 1.2, 0.12, cracks=0), stone('wood', '#5a4650', '#3c2e3a', 0.55, 1.4, 0.2, cracks=0), plain('silver', '#c4cbe4', 1, 0.28); lamp = plain('lamp', '#ffc27a', glow=0.95)
    G.floor(slab, MID('panel', '#4a4b56', '#3e3f4a'), silver, layout='brick', shape=rrect(0, 0, 26.6, 22, 1.2, 6), star=4, step=1.5, runes=False); G.edge(wood, silver, 1.6, 1, 0.5); t = Geo()  # tiled roofs falling away on all four sides
    for ax, (hx, hy) in enumerate(((13.6, 11.3), (11.3, 13.6))):
        for sg in (-1, 1):
            n = int(hx * 2 / 0.62) * 4 + 1; u = np.linspace(-hx, hx, n); wv = 0.13 * np.abs(np.sin(u / 0.62 * math.pi)); rows = []
            for q in np.linspace(0, 1, 6): o = 9.5 * q; z = -1.35 - 5.2 * q + 1.6 * q ** 3; X, Y = u * (1 + o / hx), np.full(n, sg * (hy + 0.2 + o)); rows.append(np.stack([X, Y, z + wv], -1) if ax == 0 else np.stack([Y, X, z + wv], -1))
            t.grid(rows if (sg > 0) == (ax == 0) else rows[::-1])
    G.add(t, tile, turn=False); rd = Geo()
    for ax, (hx, hy) in enumerate(((13.6, 11.3), (11.3, 13.6))):
        for sg in (-1, 1):
            for q in (0.5, 1): o = 9.5 * q; z = -1.2 - 5.2 * q + 1.6 * q ** 3; e = [(-hx - o, sg * (hy + 0.2 + o), z), (hx + o, sg * (hy + 0.2 + o), z)]; rd.tube(e if ax == 0 else [(b, a, c) for a, b, c in e], 0.1 if q < 1 else 0.24, 8)
    for sx in (-1, 1):
        for sy in (-1, 1): rd.tube([(sx * 13.5, sy * 11.2, -1.2), (sx * 17.5, sy * 15.2, -3.4), (sx * 21, sy * 18.8, -4.8), (sx * 23.6, sy * 21.4, -4.9), (sx * 25, sy * 22.8, -3.9)], [0.36, 0.36, 0.4, 0.42, 0.2], 10, smooth=4)
    G.add(rd, tile); G.ground(liquid('mist', '#141a3a', '#5a68a4', 0.13, 0.8, 0.2, 0.2, 0.15), lambda x, y, r, a: -8.2 + 0.8 * swell(x, y, 0.2), r0=10)
    def gate(y, k, z):  # a garden gate: two square posts, one beam, a small tiled roof, two paper lanterns. No second beam, no red, no bowed top: that would be the gate of a shrine
        b, r, c, l = Geo(), Geo(), Geo(), Geo(); hx, hy, eave, top = 7.4 * k, 2.3 * k, z + 8.05 * k, z + 9.75 * k; u = np.linspace(-hx, hx, 97); wv = 0.09 * k * np.abs(np.sin(u / (0.62 * k) * math.pi))
        for sg in (-1, 1):
            b.box((sg * 5.4 * k, y, z - 2 * k), (1.05 * k, 1.05 * k, 10.4 * k), 0, 0.08); c.box((sg * 5.4 * k, y, z - 0.1 * k), (1.3 * k, 1.3 * k, 0.8 * k), 0, 0.08)
            for d in (-1, 1): b.tube([(sg * 5.4 * k, y, z + 6.3 * k), (sg * 5.4 * k, y + d * 1.75 * k, z + 8.1 * k)], 0.2 * k, 8)  # brackets under the eaves
            rows = [np.stack([u, np.full(97, y + sg * hy * q), eave + (top - eave) * (1 - q) ** 1.25 + wv], -1) for q in np.linspace(0, 1, 6)]; low = [np.stack([u, p[:, 1], p[:, 2] - wv - 0.3 * k], -1) for p in rows]
            r.grid(rows if sg > 0 else rows[::-1]); b.grid(low[::-1] if sg > 0 else low)
            r.tube([(-hx, y + sg * hy, eave - 0.12 * k), (hx, y + sg * hy, eave - 0.12 * k)], 0.17 * k, 8)
            for d in (-1, 1): r.tube([(d * hx, y + sg * hy * q, eave + (top - eave) * (1 - q) ** 1.25) for q in np.linspace(0, 1, 6)], 0.2 * k, 8)
            x = sg * 2.7 * k; l.lathe([(0.2 * k, -1.75 * k), (0.52 * k, -1.5 * k), (0.62 * k, -1.0 * k), (0.52 * k, -0.5 * k), (0.2 * k, -0.25 * k)], (x, y, z + 7.0 * k), 12); c.lathe([(0.24 * k, -0.27 * k), (0.24 * k, -0.14 * k)], (x, y, z + 7.0 * k), 8); c.lathe([(0.24 * k, -1.86 * k), (0.24 * k, -1.73 * k)], (x, y, z + 7.0 * k), 8)
        b.box((0, y, z + 6.9 * k), (13.0 * k, 0.75 * k, 0.8 * k), 0, 0.08); r.tube([(-hx * 1.02, y, top + 0.1 * k), (hx * 1.02, y, top + 0.1 * k)], 0.34 * k, 10); G.add(b, wood); G.add(r, tile, turn=False); G.add(c, silver); G.add(l, lamp)
    gate(14.8, 1.0, 0); gate(-35, 1.7, -8); g, l = Geo(), Geo()
    for x, y in ((-12.1, 9.8), (12.1, 9.8), (-12.1, 0), (12.1, 0), (-12.1, -9.8), (12.1, -9.8), (-8, 10.0), (8, 10.0)):  # stone lanterns
        g.lathe([(0.55, 0), (0.55, 0.16), (0.2, 0.3), (0.17, 0.95), (0.5, 1.1), (0.5, 1.2)], (x, y, 0), 6); g.lathe([(0.78, 1.85), (0.7, 1.95), (0.3, 2.25), (0.1, 2.4), (0.14, 2.55), (0.02, 2.75)], (x, y, 0), 6); l.lathe([(0.34, 1.2), (0.36, 1.5), (0.34, 1.86)], (x, y, 0), 12); G.lamp((x * 0.93, y * 0.93, 1.6), '#ffb878', 80)
    G.add(g, stone('lantern', '#767c94', '#565c78', 0.6, 1, 0.2, cracks=0), sharp=25); w, li = Geo(), Geo()
    for x, y, r0, h, n in [(*far(a, r), w, h, n) for a, r, w, h, n in ((0.12, 30, 4.2, 11, 4), (0.5, 35, 5, 18, 5), (0.95, 32, 4, 12, 4), (2.15, 32, 4, 13, 4), (2.6, 35, 5.2, 19, 5), (3.02, 30, 4.2, 10, 4), (3.45, 31, 4.6, 14, 4), (3.95, 37, 5, 17, 5), (5.5, 37, 5, 18, 5), (5.95, 31, 4.6, 13, 4))]:  # the towers of the town
        f = (h + 8) / n; a = math.atan2(y, x) + T / 8
        for i in range(n):
            r = r0 * (1 - 0.13 * i); z = -8 + i * f; w.lathe([(r * 0.74, 0), (r * 0.74, f * 0.62), (r * 1.42, f * 0.6), (r * 1.46, f * 0.66), (r * 1.0, f * 0.82), (r * 0.62, f * 1.0)], (x, y, z), 4, turn=a)
            for s in (-0.34, 0.0, 0.34): li.box((x - (r * 0.53) * math.cos(a - T / 8) - s * r * math.sin(a - T / 8), y - (r * 0.53) * math.sin(a - T / 8) + s * r * math.cos(a - T / 8), z + f * 0.2), (0.2, r * 0.2, f * 0.28), a - T / 8, 0.02)
        w.lathe([(r * 0.62, 0), (r * 0.6, f * 0.06), (0.02, f * 0.34)], (x, y, -8 + n * f), 4, turn=a)  # a low roof; a spike would make it the tower of a temple
    G.add(w, stone('town', '#4a5488', '#343c6c', 0.6, 1, 0.1, cracks=0), sharp=20); G.add(li, lamp); banners(G, plain('cloth', '#4a3a9c', 0, 0.8), silver, [(-10.6, 13.2, -1.6, -T / 4), (10.6, 13.2, -1.6, -T / 4), (-15.5, 5.5, -2.6, 0), (15.5, 5.5, -2.6, math.pi), (-15.5, -5.5, -2.6, 0), (15.5, -5.5, -2.6, math.pi)], 6.2, 1.6)
    st, pl, po = Geo(), Geo(), Geo(); loose = lambda p: 0.66 * np.clip(1 - ((np.abs(p[:, 0]) - 10.4) / 5) ** 2, 0, 1)  # paper lanterns on ropes from the gate, which sway
    for sg in (-1, 1):
        q = np.linspace(0, 1, 13); P = np.stack([sg * (5.4 + 10 * q), 14.6 - 2.2 * q, 6.7 - 1.9 * q - 5.2 * q * (1 - q)], -1); st.tube(P, 0.035, 4); po.tube([(sg * 15.4, 12.4, -4), (sg * 15.4, 12.4, 5.1)], 0.13, 7)
        for i in (2, 4, 6, 8, 10): pl.lathe([(0.16, -0.95), (0.36, -0.8), (0.42, -0.5), (0.36, -0.2), (0.16, -0.05)], P[i], 9); st.lathe([(0.19, -0.07), (0.19, 0.02)], P[i], 6); st.lathe([(0.19, -1.0), (0.19, -0.94)], P[i], 6)
    st.mark(loose, 0); pl.mark(loose, 0); sway = dict(do='sway', amp=0.3); G.add(st, wood, move=sway); G.add(pl, lamp, move=sway); G.add(po, wood)
    G.info.update(fill=['#a4b0e8', '#2a2c5a', 0.75], fog=['#2c3768', 50, 130], shade='#04040c', flow=dict(do='mist', speed=0.03, far=0.05), specks=dict(n=130, color='#ffc4dc', light=0.9, speed=-0.32, size=0.1, sway=1.5))


def temple(G, wall, metal, x, y, z, w, h, face, n=6, d=None):
    """A temple front: steps, columns, a gable."""
    c, s = math.cos(face), math.sin(face); P = lambda f, u, v=0.0: (x + c * f - s * u, y + s * f + c * u, z + v); g, m, d = Geo(), Geo(), d or w * 0.6; r = w / n * 0.2
    for i in range(3): g.box(P(0, 0, i * 0.4 - 0.4), (d + 2.4 - i * 0.8, w + 2.4 - i * 0.8, 0.42), face, 0.05)
    for i in range(n): p = P(d / 2 - r * 1.6, (i / (n - 1) - 0.5) * (w - r * 3), 0.8); g.lathe([(r * 1.3, 0), (r * 1.3, 0.2), (r, 0.35), (r * 0.84, h - 0.6), (r * 1.3, h - 0.2), (r * 1.3, h)], p, 9); m.lathe([(r * 0.9, 0), (r * 1.05, 0.05), (r * 1.05, 0.25), (r * 0.9, 0.3)], (p[0], p[1], p[2] + h - 0.95), 12)
    g.box(P(-r * 2, 0, 0.8), (d - r * 6, w - r * 4, h), face, 0.05); g.box(P(0, 0, h + 0.8), (d + 0.5, w + 0.6, h * 0.16), face, 0.06); m.box(P(d / 2 + 0.22, 0, h * 1.05 + 0.8), (0.16, w * 0.98, h * 0.05), face, 0.02)
    u, t, q = w / 2 + 0.5, h * 1.16 + 0.8, h * 0.36; g.grid([[P(f, -u, t), P(f, u, t), P(f, 0, t + q)] for f in (-d / 2 - 0.3, d / 2 + 0.3)], (False, True), (True, True)); m.blob(P(d / 2 + 0.35, 0, t + q * 0.36), (q * 0.22,) * 3, n=8, rough=0); m.blob(P(d / 2, 0, t + q + 0.3), (0.35, 0.35, 0.6), n=7, rough=0)
    G.add(g, wall, sharp=30); G.add(m, metal)


def myth(G):
    """A temple square with stairs on every side, above a sea of clouds in the morning."""
    k = Sky(); k.fade((-1, '#e8d8c0'), (-0.1, '#f8d8a0', 1.05), (0.0, '#ffd488', 1.2), (0.1, '#f4c890'), (0.24, '#b8b4b4'), (0.45, '#6c98c8'), (1, '#2c5a9c')); k.light((18, 10, 6), '#fff0c8', 3, 0.8, 5, 9); k.clouds('#fff4e0', '#c0a898', 0.55, 1.7, -0.12, 0.75, 4, 3); k.hills('#b89884', 8, -5, 1.6, haze='#f8d49c'); G.panorama(k, 0.6)
    G.sun((7.5, 5, 15), '#ffe8c4', 3.6); G.haze = ('#d8b488', 0.55); G.calm = 0.5; G.tone = 0.14; G.lift = dict(floor=(0.12, 0.42), land=(0.2, 0.7), prop=(0.12, 0.6))
    slab, wall, gold, blue = stone('slab', '#b8b0a0', '#a0988a', 0.5, 0.6, 0.08, cracks=0.12), marble('wall', '#dccfb8', '#c0ae94', '#fff2d4', 0.45, 0.35, 0.06, 0.15), plain('gold', '#f0b83c', 1, 0.24, bump=0.03), plain('cloth', '#c8871c', 0, 0.75)
    G.floor(slab, MID('panel', '#6e6b66', '#605d59'), gold, star=16, layout='diamond', step=1.7, shape=rrect(0, 0, 27.6, 24, 0.5, 2), glow=gold); G.edge(wall, gold, 3.4, 7, 0.62)
    G.ground(stone('cloud', '#fff4e4', '#d8ccd0', 0.95, 0.25, 0.3, cracks=0), lambda x, y, r, a: -6.2 + 1.9 * swell(x, y, 0.17) + 0.9 * swell(x, y, 0.42, 3), (120, 30), 10)
    q = Geo(); q.box((0, 0, -9), (38, 35, 5.7), 0, 0.5); G.add(q, wall)
    for x, y in ((-16.2, 14.4), (16.2, 14.4), (-16.2, 5), (16.2, 5), (-16.2, -5), (16.2, -5), (-9, 15.6), (9, 15.6)): G.column(wall, gold, x, y, -3.4 if abs(x) > 10 else -3.4, 11.6, 0.72)
    b, m = Geo(), Geo()
    for sg in (-1, 1): b.box((sg * 16.2, 4.7, 8.0), (1.7, 21.4, 0.9), 0, 0.08); m.box((sg * 15.32, 4.7, 8.3), (0.1, 21.2, 0.3), 0, 0.02)
    G.add(b, wall); m2, g = Geo(), Geo(); c = (0, 22.0, 7.6); a = np.linspace(0, T, 60, endpoint=False)  # the sun: a disc, one ring, straight rays; no second ring and no bars between, that comes too close to a far-right sign
    for r, th in ((4.6, 0.34),): m2.grid([[(math.cos(t) * (r + th * math.cos(u)), c[1] + th * math.sin(u), c[2] + math.sin(t) * (r + th * math.cos(u))) for u in np.linspace(0, T, 8, endpoint=False)] for t in a], (True, True))
    for i in range(16): t = i * T / 16; long = 8.2 if i % 2 == 0 else 6.6; m2.tube([(math.cos(t) * r, c[1], c[2] + math.sin(t) * r) for r in (4.5, 5.2, long)], [0.34, 0.42, 0.03], 8, 0.5)
    m2.blob(c, (2.0, 0.8, 2.0), 1, 0, 14); g.box((0, 22, -7), (8, 4, 7.2), 0, 0.2); g.box((0, 22, 0.1), (4, 2.4, 1.2), 0, 0.1); G.add(m2, gold, move=dict(do='turn', at=list(c), axis=[0, 1, 0], speed=0.06)); G.add(m, gold); G.add(g, wall)
    isl = Geo()
    for a, r, z, w, h in ((0.2, 34, -3, 11, 7.5), (0.72, 36, 0, 12, 8.5), (2.42, 36, 1, 12, 8.5), (2.94, 34, -3, 11, 7.5), (3.55, 34, -2, 12, 9), (4.71, 37, 0, 15, 10), (5.87, 34, -2, 12, 9)): x, y = far(a, r); temple(G, wall, gold, x, y, z, w, h, math.atan2(-y, -x), 6); isl.lathe([(1, -9), (w * 0.5, -5), (w * 0.95, -1.6), (w, -0.3)], (x, y, z), 14, lambda t, k, s=a: 1 + 0.12 * np.sin(t * 3 + s * 9) + 0.06 * np.sin(t * 7 + s))
    G.add(isl, stone('isle', '#c0ac90', '#94806a', 0.8, 0.5, 0.4, cracks=0.3), sharp=60)
    for x in (-1, 1): G.guardian(wall, gold, gold, x * 6.2, 18.4, -3.2, 10.5, -T / 4); G.guardian(wall, gold, gold, *far(4.71 + x * 0.42, 36), -5, 17)
    banners(G, blue, gold, [(sg * 16.2, y, -1.6, 0 if sg < 0 else math.pi) for sg in (-1, 1) for y in (9.7, 0, -9.7)], 7.2, 1.7)
    for x, y in ((-12.4, 10.6), (12.4, 10.6), (-12.4, 0), (12.4, 0), (-12.4, -10.6), (12.4, -10.6)): G.brazier(gold, plain('fire', '#ffb850', glow=1.2), x, y, 0, 0.72, 60, '#ffb060')
    G.info.update(fill=['#dce6f4', '#b09a78', 0.8], fog=['#ecd0a4', 55, 150], shadow=0.42, shade='#2a1a08', flow=dict(do='mist', speed=0.03, far=0.05), specks=dict(n=110, color='#ffe6a8', light=1.0, speed=0.2, size=0.07, sway=0.8))


def undead(G):
    """The cross-shaped floor of a chapel that has lost its roof, in jade fog."""
    k = Sky(); k.fade((-1, '#0c1c1a'), (-0.15, '#20443c'), (0.0, '#79b89c', 1.0), (0.14, '#35655a'), (0.5, '#122a2a'), (1, '#060f12')); k.light((-18, 9, 9), '#dcfff0', 3.0, 0.5, 4, 9); k.clouds('#a8d8c0', '#1c3c38', 0.5, 1.9, 0.0, 0.7, 6, 3); k.hills('#2c564c', 9, -4, 1.8, haze='#7ab89e'); G.panorama(k, 0.85)
    G.sun((-12, 6, 12), '#ecfff6', 3.0); G.haze = ('#4a8472', 0.62); G.calm = 0.8; G.tone = 0.082; G.lift = dict(floor=(0.06, 0.45), land=(0.09, 0.55), prop=(0.07, 0.6)); rnd = G.rnd
    slab, wall, bronze, glow, earth = stone('slab', '#96988f', '#74776f', 0.7, 0.9, 0.22, 0.0, 0.45), stone('wall', '#94a49a', '#68766f', 0.8, 0.7, 0.35, 0.05, 0.4), plain('bronze', '#9aa468', 1, 0.36, bump=0.1), plain('glow', '#7dffcf', glow=0.95), stone('earth', '#66766a', '#444f49', 0.95, 0.7, 0.6, 0.04, 0.2)
    P = [(15.4, -5.6), (15.4, 5.6), (10.4, 5.6), (10.4, 10.2), (5.6, 10.2), (5.6, 14.0), (-5.6, 14.0), (-5.6, 10.2), (-10.4, 10.2), (-10.4, 5.6), (-15.4, 5.6), (-15.4, -5.6), (-10.4, -5.6), (-10.4, -10.2), (-5.6, -10.2), (-5.6, -14.0), (5.6, -14.0), (5.6, -10.2), (10.4, -10.2), (10.4, -5.6)]
    G.floor(slab, MID('panel', '#565a56', '#484c49'), bronze, star=8, glow=glow, layout='brick', step=1.35, shape=P); G.edge(wall, bronze, 1.8, 2, 0.6); G.ground(earth, lambda x, y, r, a: -1.7 + 0.35 * swell(x, y, 0.3) + 0.06 * np.maximum(r - 22, 0), r0=7)
    arches(G, wall, bronze, [(sg * 17.4, y, 0) for sg in (-1, 1) for y in (-3.2, 3.2, 9.6)] + [(sg * 11.6, 15.8, T / 4) for sg in (-1, 1)], 5.0, 9.5, -1.9, 0.5); g, w, m, l = Geo(), Geo(), Geo(), Geo()
    # The front of the cathedral, broken, with its rose window alight.
    y = 23.0; w.box((-8.6, y, -2), (4.4, 3.2, 17), 0, 0.12, 0.92); w.box((8.6, y, -2), (4.4, 3.2, 12.5), 0, 0.12, 0.94)
    for sg, h in ((-1, 15), (1, 10.5)): m.lathe([(2.6, 0), (1.5, 2.6), (0.6, 5.6), (0.05, 8)] if sg < 0 else [(2.5, 0), (2.2, 0.6), (1.9, 0.7)], (sg * 8.6, y, h), 4, turn=T / 8)
    for x in (-5.4, 0.0, 5.4): arches(G, wall, bronze, [(x, y - 0.9, T / 4)], 4.4, 6.6, -2, 0.5)
    w.box((0, y + 0.6, 4.6), (13.2, 1.3, 1.2), 0, 0.1); a = np.linspace(0, T, 40, endpoint=False); c = (0, y, 9.3); w.grid([[(math.cos(t) * (3.4 + 0.42 * math.cos(u)), c[1] + 0.6 * math.sin(u), c[2] + math.sin(t) * (3.4 + 0.42 * math.cos(u))) for u in np.linspace(0, T, 8, endpoint=False)] for t in a], (True, True))
    l.grid([[(math.cos(t) * r, y + 0.25, c[2] + math.sin(t) * r) for r in (0.2, 3.1)] for t in a], (True, False)); [w.tube([(math.cos(t) * 0.5, y - 0.05, c[2] + math.sin(t) * 0.5), (math.cos(t) * 3.1, y - 0.05, c[2] + math.sin(t) * 3.1)], 0.13, 6) for t in np.linspace(0, T, 12, endpoint=False)]; [w.blob((math.cos(t) * 2.0, y + 0.1, c[2] + math.sin(t) * 2.0), (0.35, 0.12, 0.35), n=6, rough=0) for t in np.linspace(0, T, 12, endpoint=False) + T / 24]
    for x, h in ((-5.6, 14), (-3.8, 13.4), (3.9, 13.0), (5.6, 11)): w.box((x, y + 0.4, 5.6), (1.7, 1.4, h - 5.6), 0, 0.1)
    G.add(w, wall); G.add(m, bronze); G.add(l, glow, sharp=80); G.lamp((0, 19, 9), '#7affd0', 700, 2)
    towers(G, wall, stone('roof', '#3c5a54', '#2a423e', 0.6, 1, 0.1, cracks=0), glow, [(*far(a, r), q, h) for a, r, q, h in ((0.15, 33, 2.4, 14), (0.62, 36, 2.8, 19), (2.5, 36, 2.8, 17), (2.98, 33, 2.4, 13), (3.5, 33, 2.8, 16), (3.95, 37, 2.6, 13), (4.5, 37, 3.0, 19), (4.95, 37, 3.0, 18), (5.5, 37, 2.6, 13), (5.9, 33, 2.8, 17))], -2, 'cone', 8, 2)
    for i in range(44):
        a, r = rnd.uniform(0, T), rnd.uniform(17.5, 28); x, y, _ = polar(r, a); f = rnd.uniform(-0.4, 0.4); h = rnd.uniform(1.1, 2.2); c, s = math.cos(f), math.sin(f); th = 0.34; ti = rnd.uniform(-0.15, 0.15); z = -2 + 0.06 * max(r - 22, 0)
        if y > 19 and abs(x) < 12: continue
        L = [(-0.6, 0), (-0.6, h * 0.7)] + [(0.6 * math.cos(t), h * 0.7 + 0.6 * math.sin(t)) for t in np.linspace(math.pi, 0, 7)] + [(0.6, h * 0.7), (0.6, 0)]; g.grid([[(x + u * k * c - d * s, y + u * k * s + d * c + v * ti, z + v * (1 if k == 1 else 0.97)) for u, v in L] for d, k in ((-th / 2, 0.9), (-th / 2 + 0.05, 1), (th / 2 - 0.05, 1), (th / 2, 0.9))], (False, True), (True, True))
    G.add(g, wall); t = Geo()
    def branch(p, d, r, l, n):
        q = [np.array(p)]; e = np.array(d, float)
        for i in range(3): e = e + np.array([rnd.uniform(-0.35, 0.35) for _ in range(3)]); e /= np.linalg.norm(e); q.append(q[-1] + e * l / 3)
        t.tube(q, np.linspace(r, r * 0.55, 4), 6 if n > 1 else 4)
        if n:
            for _ in range(3): f = e + np.array([rnd.uniform(-0.9, 0.9) for _ in range(3)]); f[2] = abs(f[2]) * 0.7 + 0.15; branch(q[-1], f / np.linalg.norm(f), r * 0.55, l * 0.72, n - 1)
    for a, r, h in ((0.36, 24, 4.8), (0.8, 25, 5.2), (2.3, 25, 5.0), (2.8, 24, 4.4), (3.6, 23, 3.4), (5.8, 23, 3.4), (4.25, 36, 6), (5.2, 36, 6)): branch(polar(r, a, -2), (0, 0, 1), 0.55, h, 3)
    G.add(t, stone('bark', '#3a4240', '#232a28', 0.9, 2, 0.4, cracks=0)); m, l = Geo(), Geo()
    for x, y in ((14.4, 4.6), (-14.4, 4.6), (14.4, -4.6), (-14.4, -4.6), (4.8, 13), (-4.8, 13), (4.8, -13), (-4.8, -13)): m.lathe([(0.42, 0), (0.42, 0.1), (0.1, 0.25), (0.08, 1.1 if y < -9 else 2.0), (0.34, 1.2 if y < -9 else 2.1), (0.34, 1.26 if y < -9 else 2.16)], (x, y, 0), 12); h = 0 if y > -9 else -0.9; m.lathe([(0.4, 2.75 + h), (0.3, 2.9 + h), (0.05, 3.15 + h)], (x, y, 0), 8); G.flame(l, x, y, 2.16 + h, 0.24, 0.62, 10); G.lamp((x * 0.95, y * 0.95, 2.4 + h), '#7affd0', 70)
    G.add(m, bronze); G.add(l, glow, 'live', turn=False, move=dict(do='flame', col='#48e8b0', hot='#e8fff4'))
    for sg in (-1, 1): G.guardian(wall, bronze, glow, sg * 12.4, 12.4, -1.8, 8)
    G.info.update(fill=['#b0dccc', '#24443c', 0.75], fog=['#4a8472', 42, 125], flow=dict(do='fog', speed=0.03, far=0.01, glint='#5a9a86', shine=0.62), specks=dict(n=130, color='#9cffd8', light=1.3, speed=0.25, size=0.085, sway=1.0))


def fish(G):
    """The terrace of a drowned temple, broken and half under water."""
    k = Sky(); k.fade((-1, '#123c4c'), (-0.1, '#346a82'), (0.0, '#b4d4d8', 1.05), (0.12, '#7ea8b4'), (0.5, '#3e6c80'), (1, '#22485c')); k.light((18, 9, 9), '#f0fbff', 3, 0.8, 4, 10); k.clouds('#dce9ea', '#5c8490', 0.55, 1.3, 0.0, 0.85, 12, 3.2); k.hills('#54808e', 6, -3, 1.3, haze='#a8c8ce', sharp=0, steps=4); G.panorama(k, 0.85); rnd = G.rnd
    G.sun((12, 6, 13), '#fff6e8', 3.4, 0.09); G.haze = ('#86aab2', 0.6); G.calm = 0.85; G.tone = 0.135
    pale = ('#8c9ca5', '#b0bec5', '#d4dcde'); wall, bronze, coral, pearl, glow = soft('wall', *pale, 'marble', 0.45, 0.8, 0.5, 0.06, foot=(-1.4, 1.6)), soft('bronze', '#4c6a6c', '#6f8e8c', '#9ab4ae', 'metal', 0.35), soft('coral', '#b05a50', '#cc7a6c', '#e0a08e', rough=0.55, scale=2, bump=0.6, edge=0), soft('pearl', '#c0ccd0', '#dce4e4', '#f4f6f4', 'marble', 0.2, 0.6, 0.15, 0), plain('light', '#d8f4f4', glow=1.0)
    def sea(x, y, r):  # clear water: light over the drowned steps, deep further out, long soft swell
        d = carve.slab(x, y, 14.6, 12.2, 1.5); w = floors.fbm(x, y, 0.09, 3, 3); u, v = x + 2.2 * floors.noise(x, y, 0.16, 11), y + 2.2 * floors.noise(x, y, 0.16, 12); net = np.exp(-(floors.noise(u, v, 0.42, 13) / 0.13) ** 2) + 0.6 * np.exp(-(floors.noise(u, v, 0.75, 14) / 0.13) ** 2); near = np.exp(-np.maximum(d, 0) / 3.2)
        c = ramp(('#1f4d66', '#3a7089', '#74a2b4'), 0.62 * near - 0.32 + 0.35 * w + (0.05 + 0.12 * near) * net); return c, c * 0.35, 0.10 * floors.fbm(x, y, 0.5, 15, 3) + 0.05 * floors.noise(u, v, 0.9, 16)
    P = fillet([(15, -10.9), (15, -6.2), (13.7, -6.2), (13.7, -3.2), (15, -3.2), (15, 4.4), (13.5, 4.4), (13.5, 7.4), (15, 7.4), (15, 12.5), (8.6, 12.5), (8.6, 11.3), (4.2, 11.3), (4.2, 12.5), (-6.4, 12.5), (-6.4, 11.6), (-9.2, 11.6), (-9.2, 12.5), (-13.2, 12.5), (-13.2, 11.0), (-15, 11.0), (-15, 5.6), (-13.8, 5.6), (-13.8, 2.6), (-15, 2.6), (-15, -7.0), (-14.0, -7.0), (-14.0, -12.5), (-8.4, -12.5), (-8.4, -11.4), (-3.8, -11.4), (-3.8, -12.5), (12.8, -12.5), (12.8, -10.9)], 0.4)  # the sea has bitten blocks out of its rim
    G.floor(None, None, None, shape=P, finish=tones.floor_of('fish')); G.edge(wall, wall, 1.5, 1, 0.5, 0.0)
    G.ground(sheet('sea', G.reach, sea, rough=0.25), lambda x, y, r, a: -0.62 + 0.16 * swell(x, y, 0.4) - 0.5 * ease(r, 20, 40), r0=8); q = Geo()
    for i in range(26): a = rnd.uniform(0, T); r = rnd.uniform(16.5, 22); x, y, _ = polar(r, a); q.box((x, y, -1.0), (rnd.uniform(1, 2.4), rnd.uniform(1, 1.8), rnd.uniform(0.5, 0.9)), rnd.uniform(0, T), 0.07, tilt=rnd.uniform(-0.25, 0.25))
    G.add(q, wall)
    for i, (x, y) in enumerate(((-16.5, 3), (16.5, 3), (-16.5, 10), (16.5, 10), (-11.5, 16), (11.5, 16), (-5.5, 17), (5.5, 17), (-16.5, -5), (16.5, -5))): G.column(wall, bronze, x, y, -1.4, 9.8, 0.75, broken=i in (1, 2, 8, 9))
    b = Geo(); b.box((-13.2, 13.6, -1.3), (6.4, 1.8, 1.0), -0.6, 0.1, tilt=0.12); b.box((0, 17, 8.2), (12.8, 1.9, 1.0), 0, 0.1); b.box((8.4, 16.5, 8.2), (7.2, 1.9, 1.0), -0.16, 0.1); G.add(b, wall); s2, m = Geo(), Geo(); u, v = np.meshgrid(np.linspace(-1.25, 1.25, 57), np.linspace(0, 1, 14))  # the great shell
    rr = 8.6 * np.sin(v * math.pi / 2) ** 0.8; rib = 1 + 0.05 * np.abs(np.sin(u * 14)); s2.grid(np.stack([rr * np.sin(u) * rib, 25 + 2.6 * np.cos(v * math.pi * 0.62) + 0.5 * np.abs(np.sin(u * 14)) * v, -1.0 + rr * np.cos(u) * rib], -1)[::-1]); G.add(s2, pearl, turn=False); m.blob((0, 22.6, 1.6), (1.8,) * 3, 1, 0, 14); G.add(m, pearl)
    t = Geo()
    def grow(p, d, r, l, n):
        e = np.array(d) + [rnd.uniform(-0.3, 0.3) for _ in range(3)]; q = np.array(p) + e * l; t.tube([p, (np.array(p) + q) / 2 + [rnd.uniform(-0.12, 0.12) * l for _ in range(3)], q], [r, r * 0.85, r * 0.75], 6, smooth=2)
        if n: [grow(q, np.array(d) * 0.7 + [rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), rnd.uniform(0.1, 0.6)], r * 0.72, l * 0.86, n - 1) for _ in range(3)]
        else: t.blob(q, (r, r, r), n=4, rough=0)
    for x, y, l in ((-17.5, 6.5, 1.5), (17.5, 6.5, 1.5), (-9, 18.5, 1.6), (9, 18.5, 1.6), (-18, -8, 1.1), (18, -8, 1.1)): grow((x, y, -1), (0, 0, 1), 0.32, l, 3)
    G.add(t, coral); spires(G, soft('stack', '#4e666e', '#6a838a', '#8ca2a6', 'sand', 0.8, 0.5, 0.6, 0, foot=(-2.5, 3)), [(*far(a, r), w, h) for a, r, w, h in ((0.12, 31, 4, 9), (0.45, 35, 5.5, 16), (0.95, 34, 4, 11), (2.2, 34, 4, 12), (2.65, 35, 5.5, 18), (3.05, 31, 4, 10), (3.5, 32, 4.5, 13), (3.98, 36, 5, 16), (4.6, 36, 5, 11), (5.45, 36, 5, 15), (5.95, 32, 4.5, 12))], -2.5, 16, sharp=180)
    falls(G, streaks('water', '#6aa4b0', '#d8ecee', 0.35), [(*far(a, 31), h, -1, w, a + math.pi) for a, h, w in ((0.5, 8, 3.4), (2.6, 9, 3.6), (3.9, 8, 3), (5.52, 8, 3))]); arches(G, wall, bronze, [(*far(a, 27), a) for a in (0.28, 2.86, 3.42, 6.0)], 6, 11, -1.8, 0.7); G.rocks(wall, 14, 19, 30, -1.0, (0.5, 1.5))
    tr = Geo()  # tridents by the shell
    for sg in (-1, 1):
        x = sg * 12.5; tr.tube([(x, 21, -1), (x, 21, 9.5)], 0.22, 8); tr.tube([(x - 1.5, 21, 12.4), (x - 1.3, 21, 10.4), (x, 21, 9.3), (x + 1.3, 21, 10.4), (x + 1.5, 21, 12.4)], [0.05, 0.24, 0.26, 0.24, 0.05], 8, smooth=5); tr.tube([(x, 21, 9.2), (x, 21, 11.4), (x, 21, 13.2)], [0.22, 0.26, 0.04], 8)
    G.add(tr, bronze); lanterns(G, bronze, glow, [(-12.2, 9.6), (12.2, 9.6), (-12.2, 0), (12.2, 0), (-12.2, -9.6), (12.2, -9.6)], '#d0f0f0', 40)
    G.info.update(fill=['#cce0e4', '#3c6470', 0.75], fog=['#90b4bc', 60, 170], flow=dict(do='water', speed=0.09, far=0.02, glint='#a8d0d4', shine=0.02), specks=dict(n=90, color='#e4f4f4', light=0.7, speed=0.3, size=0.07, sway=0.9))


def garden(G):
    """An eight-sided court of pale stone that the forest has taken back."""
    k = Sky(); k.fade((-1, '#24401f'), (-0.1, '#4c7838'), (0.0, '#dcecb8', 1.05), (0.15, '#a8d0b0'), (0.5, '#6aa4b8'), (1, '#3c7898')); k.light((18, 8, 13), '#fff4c8', 3, 0.9, 5, 10); k.clouds('#fffbe8', '#a8c0b0', 0.45, 1.8, 0.05, 0.8, 5, 3); k.hills('#4a7840', 13, -5, 2.6, haze='#b4d494', sharp=0); k.hills('#2c5428', 9, -5, 4, 12, haze='#6c9c54', sharp=0); G.panorama(k, 0.8); rnd = G.rnd
    G.sun((13, 5, 13), '#fff2d0', 3.6); G.haze = ('#8cb478', 0.6); G.calm = 0.72; G.tone = 0.078
    slab, wall, gold, bark, leaf, pale, rose = stone('slab', '#a09c8c', '#7e7b6e', 0.6, 0.8, 0.2, 0.02, 0.4), stone('wall', '#b8b49c', '#8c8c74', 0.7, 0.7, 0.3, 0.1, 0.3), plain('gold', '#c8b050', 1, 0.3, bump=0.05), stone('bark', '#70563e', '#483626', 0.9, 1.4, 0.6, 0.08, 0), stone('leaf', '#78b050', '#3c7c34', 0.6, 2.6, 1.0, cracks=0), stone('leaf2', '#b8d468', '#74a844', 0.6, 2.6, 1.0, cracks=0), stone('rose', '#e87898', '#c04068', 0.6, 3, 0.4, cracks=0)
    P = [polar(15.2, i * T / 8 + T / 16)[:2] for i in range(8)]; G.floor(slab, MID('panel', '#5e5e54', '#505047'), gold, star=5, shape=P, layout='rings'); G.edge(wall, gold, 1.8, 2, 0.8)
    G.ground(stone('grass', '#6c9c44', '#4a7830', 0.95, 1.1, 1.0, cracks=0), lambda x, y, r, a: -1.7 + 0.5 * swell(x, y, 0.25) + 0.12 * np.maximum(r - 20, 0), r0=9); t, l, p, f = Geo(), Geo(), Geo(), Geo()
    def tree(x, y, h, r, s_, n=7):
        q = [(x, y, -2)]; [q.append((q[-1][0] + rnd.uniform(-0.6, 0.6), q[-1][1] + rnd.uniform(-0.6, 0.6), -2 + h * i / 3)) for i in (1, 2, 3)]; t.tube(q, np.array([1.5, 0.95, 0.8, 0.6]) * r, 10, smooth=3)
        for i in range(4): a = i * T / 4 + rnd.random(); t.tube([(x, y, -0.6), (x + 1.7 * r * math.cos(a), y + 1.7 * r * math.sin(a), -1.3), (x + 3.4 * r * math.cos(a + 0.3), y + 3.4 * r * math.sin(a + 0.3), -2)], [0.6 * r, 0.42 * r, 0.12 * r], 7, smooth=3)
        for i in range(n): a = i * T / n; k_ = 0.0 if i == 0 else 1; (l if i % 3 else p).blob((q[-1][0] + k_ * s_ * 0.85 * math.cos(a), q[-1][1] + k_ * s_ * 0.85 * math.sin(a), q[-1][2] + rnd.uniform(-0.5, 1.4)), (s_ * 0.72, s_ * 0.72, s_ * 0.5), i, 0.24, 8, 1.7)
    for a, r, h, w, s_ in ((0.12, 27, 9, 1.1, 3.8), (0.5, 33, 13, 1.6, 5.4), (0.9, 27, 9, 1.0, 3.6), (2.25, 27, 9, 1.0, 3.6), (2.65, 33, 13, 1.6, 5.4), (3.0, 27, 9, 1.1, 3.8), (3.5, 30, 11, 1.4, 4.6), (4.0, 36, 13, 1.6, 5.4), (4.7, 37, 10, 1.5, 5.2), (5.4, 36, 13, 1.6, 5.4), (5.9, 30, 11, 1.4, 4.6)): tree(*far(a, r), h, w, s_)
    for i in range(26):
        a, r = rnd.uniform(0, T), rnd.uniform(17.5, 25); k_ = rnd.uniform(0.6, 1.3) * (0.7 if math.sin(a) < -0.4 else 1); x, y, _ = polar(r, a); (l if i % 2 else p).blob((x, y, -1.4), (k_, k_, k_ * 0.75), i, 0.3, 7, 2)
        if i % 3 == 0: [f.blob((x + rnd.uniform(-k_, k_), y + rnd.uniform(-k_, k_), -1.35 + k_ * 0.75), (0.26, 0.26, 0.18), n=4, rough=0) for _ in range(5)]
    # The gate of the glasshouse: three arches overgrown with roses, and the old iron ribs behind.
    arches(G, wall, gold, [(-6.4, 17.6, T / 4), (6.4, 17.6, T / 4)], 5.2, 7.6, -1.8, 0.5); arches(G, wall, gold, [(0, 17.6, T / 4)], 6.4, 11.0, -1.8, 0.62); arches(G, wall, gold, [(sg * 18.4, y, 0) for sg in (-1, 1) for y in (-4, 4)], 5.4, 7.6, -1.8, 0.5)
    for cx, w, h, y0 in ((-6.4, 5.2, 7.6, 17.6), (0, 6.4, 11.0, 17.6), (6.4, 5.2, 7.6, 17.6)):
        for i in range(13):
            u = -1 + i / 6; x = cx + u * w / 2 * 0.98; z = -1.8 + h * (1.1 - 0.62 * abs(u) ** 2.4); (l if i % 2 else p).blob((x, y0 + rnd.uniform(-0.3, 0.3), z), (0.62, 0.55, 0.5), i, 0.25, 5, 2)
            if i % 2: f.blob((x + 0.1, y0 - 0.6, z + 0.1), (0.24, 0.2, 0.24), n=4, rough=0)
    m = Geo()
    for i in range(9): a = 0.25 + i * 0.33; m.tube([polar(22 - 9.0 * (q ** 2.2) * (1 if i % 3 else 0.55), a, -1.5 + 16 * math.sin(q * math.pi / 2) * (1 if i % 3 else 0.7)) for q in np.linspace(0, 1, 8)], 0.22, 6)
    for z, r in ((3.4, 21.7), (8.6, 19.8)): a = np.linspace(0.25, 2.89, 40); m.tube(np.stack([r * np.cos(a), r * np.sin(a), a * 0 + z], -1), 0.12, 5)
    G.add(m, gold); cl = stone('cliff', '#8c9080', '#5c6450', 0.85, 0.5, 0.4, 0.12, 0.3); mesas(G, cl, [(0, 34, 9, 15), (-13, 36, 7, 11), (13, 36, 7, 12)], -3); falls(G, streaks('water', '#78b8c4', '#f0fff8', 0.35), [(0, 25.6, 11.6, -1.5, 4.4, -T / 4), (-3.8, 26.0, 11.6, -1.5, 1.6, -T / 4)])
    for a in (0.2, 0.7, 2.45, 2.95, 5.75, 3.7): t.tube([polar(20, a, -1), polar(17, a + 0.1, -0.2), polar(15.4, a + 0.22, 0.15), polar(14.4, a + 0.4, 0.12), polar(15.8, a + 0.6, -0.8)], [0.42, 0.38, 0.3, 0.2, 0.05], 8, smooth=4)
    G.add(t, bark, sharp=70); sway = dict(do='sway', amp=0.1); G.add(l, leaf, sharp=89, move=sway); G.add(p, pale, sharp=89, move=sway); G.add(f, rose, sharp=80, move=sway); lanterns(G, gold, plain('light', '#ffe9a0', glow=1.0), [polar(13.2, i * T / 8 + T / 16)[:2] for i in range(8)], '#ffe0a0', 30)
    G.info.update(fill=['#dcecd0', '#4c6838', 0.8], fog=['#a8c890', 50, 140], shadow=0.5, shade='#0c1808', specks=dict(n=130, color='#ffd4dc', light=0.9, speed=-0.3, size=0.1, sway=1.5))


def fern(g, x, y, z, k, rnd, n=8):
    first = len(g.v)
    for j in range(n): u = j * T / n + x; q = k * rnd.uniform(0.75, 1.2); g.tube([(x, y, z), (x + 0.5 * q * math.cos(u), y + 0.5 * q * math.sin(u), z + 1.0 * k), (x + 1.2 * q * math.cos(u), y + 1.2 * q * math.sin(u), z + 0.9 * k), (x + 1.7 * q * math.cos(u), y + 1.7 * q * math.sin(u), z + 0.3 * k)], np.array([0.08, 0.24, 0.2, 0.02]) * k, 4, 0.22, 2)
    g.mark(lambda p: k * np.clip(np.hypot(p[:, 0] - x, p[:, 1] - y) / (1.7 * k), 0, 1) ** 1.5, first)


def predator(G, bone, dark, tooth, at, face, k=1.0, gape=0.0, nod=0.0, horns=None):
    """The skull of a great meat eater, ten metres long: carved openings under a hard slanting brow, curved fangs, an open jaw.
    at: the hinge of the jaw. face: where the snout points. nod: snout down (radians). Returns the places of the eyes."""
    c, s, cn, sn = math.cos(face), math.sin(face), math.cos(nod), math.sin(nod); L = 10.0; rnd = random.Random(7)
    def put(P): P = np.asarray(P, float); x, y, z = P[..., 0], P[..., 1], P[..., 2]; x, z = x * cn + z * sn, z * cn - x * sn; return np.stack([at[0] + k * (x * c - y * s), at[1] + k * (x * s + y * c), at[2] + k * z], -1)
    U = [0, 0.06, 0.15, 0.27, 0.37, 0.5, 0.65, 0.8, 0.9, 0.96, 1.0]; wide = lambda u: np.interp(u, U, [1.3, 1.9, 2.2, 2.1, 1.7, 1.28, 1.08, 0.92, 0.74, 0.54, 0.2]); top = lambda u: np.interp(u, U, [2.7, 3.4, 3.75, 3.8, 3.4, 2.95, 2.65, 2.25, 1.85, 1.45, 0.85]); low = lambda u: np.interp(u, U, [0.9, 0.6, 0.45, 0.5, 0.5, 0.25, 0.0, -0.05, 0.05, 0.2, 0.45])
    u, v = np.meshgrid(np.linspace(0, 1, 50), np.linspace(0, T, 40, endpoint=False), indexing='ij'); w, a, b = wide(u), top(u), low(u); m, h = (a + b) / 2, (a - b) / 2; cv, sv = np.cos(v), np.sin(v)
    y, z = w * np.sign(cv) * np.abs(cv) ** 0.62 * (1 - 0.42 * np.clip(sv, 0, 1) ** 2), m + h * np.sign(sv) * np.abs(sv) ** 0.75; x = u * L; r = noise(np.stack([x * 1.3, y * 1.3, z * 1.3], -1), 3); y = y * (1 + 0.05 * r); z = z + 0.1 * r * (sv > 0.3)
    holes = [(3.0, 2.3, 0.7, 0.86, -0.55), (5.15, 1.62, 1.15, 0.68, 0.2), (1.15, 1.95, 0.5, 0.85, -0.2), (8.7, 1.2, 0.42, 0.24, 0.3)]; g, d, f = Geo(), Geo(), Geo()
    for hx, hz, rx, rz, q in holes:  # eye socket, the great window before it, temple, nostril
        p, e = (x - hx) * math.cos(q) + (z - hz) * math.sin(q), (z - hz) * math.cos(q) - (x - hx) * math.sin(q); y = y * (1 - 0.6 * ease(-np.hypot(p / rx, e / rz), -1.22, -0.9) * (np.abs(cv) > 0.25))
        for sg in (-1, 1): n = 14; A = np.linspace(0, T, n, endpoint=False); P = np.array([[(hx + math.cos(q) * rx * j * math.cos(t) - math.sin(q) * rz * j * math.sin(t), sg * (wide(hx / L) * (0.52 if j < 0.9 else 0.6)), hz + math.sin(q) * rx * j * math.cos(t) + math.cos(q) * rz * j * math.sin(t)) for t in A] for j in (0.03, 0.6, 0.98)]); d.grid(put(P), (False, True), (True, False))
    g.grid(put(np.stack([x, y, z], -1)), (False, True), (True, True))
    for sg in (-1, 1):
        S = lambda *q: put([(px, sg * py, pz) for px, py, pz in q])
        g.tube(S((0.8, 1.35, 3.1), (1.9, 1.62, 3.46), (3.0, 1.66, 3.28), (4.0, 1.38, 2.7), (4.8, 1.05, 2.3)), np.array([0.18, 0.34, 0.38, 0.3, 0.1]) * k, 9, smooth=4)  # the brow, falling towards the snout
        g.tube(S((4.0, 0.6, 3.05), (5.6, 0.5, 2.66), (7.2, 0.42, 2.3), (8.6, 0.28, 1.82)), np.array([0.14, 0.24, 0.22, 0.06]) * k, 7, smooth=3); g.tube(S((0.4, 1.9, 0.9), (2.2, 2.2, 0.75), (4.2, 1.65, 0.75), (6.0, 1.18, 0.5)), np.array([0.34, 0.36, 0.3, 0.1]) * k, 8, smooth=3)
        for i in range(12):  # fangs, longest at the middle of the snout
            q = 0.4 + 0.55 * i / 11; n = (0.62 + 0.85 * math.exp(-((q - 0.7) / 0.13) ** 2)) * (1.0 if i % 2 == 0 else 0.7) * rnd.uniform(0.9, 1.1); X, Y, Z = q * L, wide(q) * 0.9, low(q) + 0.18
            f.tube(S((X, Y, Z), (X - 0.02, Y * 1.03, Z - n * 0.55), (X - 0.3 * n, Y * 0.98, Z - n)), np.array([0.19, 0.145, 0.012]) * k * (0.8 + 0.3 * n), 5, smooth=1)
        J = lambda X, Z: (X * math.cos(gape) + Z * math.sin(gape), Z * math.cos(gape) - X * math.sin(gape)); K = [(0.3, 1.85, 0.3, 0.5), (1.6, 1.95, -0.45, 0.62), (3.4, 1.62, -0.75, 0.6), (5.6, 1.12, -0.8, 0.47), (7.6, 0.92, -0.72, 0.42), (8.9, 0.55, -0.62, 0.42), (9.3, 0.0, -0.62, 0.36)]
        g.tube(S(*[(J(X, Z)[0], Y, J(X, Z)[1]) for X, Y, Z, _ in K]), np.array([q[3] for q in K]) * k, 10, 1.35, 4)
        for i in range(10): X = 4.3 + 4.5 * i / 9; Y = np.interp(X, [q[0] for q in K], [q[1] for q in K]); n = (0.5 + 0.35 * (i > 5)) * (1 if i % 2 else 0.7); f.tube(S(*[(J(X - o, Z)[0], Y, J(X - o, Z)[1]) for o, Z in ((0, -0.35), (0, 0.1 + n * 0.4), (0.18, 0.1 + n))]), np.array([0.16, 0.125, 0.012]) * k, 5, smooth=1)
        for H, R in horns or (): g.tube(S(*H), np.array(R) * k, 12, smooth=5)
    G.add(g, bone, sharp=60); G.add(d, dark, sharp=80); G.add(f, tooth, sharp=60); return [tuple(put((3.05, sg * 1.2, 2.5))) for sg in (-1, 1)]


def dino(G):
    """A ledge of sandstone high in a canyon at sunset, among the bones of giants."""
    k = Sky(); k.fade((-1, '#6a4630'), (-0.1, '#b4825a'), (0.0, '#f6d6a4', 1.1), (0.1, '#e4b684'), (0.3, '#c08e66'), (1, '#7c5844')); k.light((-12, -20, 6), '#ffe8b8', 3, 0.8, 5, 10); k.clouds('#fbe2bc', '#b88a68', 0.45, 1.3, 0.04, 0.7, 7, 4); k.hills('#c08a60', 12, -4, 1.2, haze='#ecc898', sharp=0, steps=4); k.hills('#a06e4a', 9, -5, 1.8, 9, haze='#d6a678', sharp=0, steps=4); G.panorama(k, 0.7); rnd = G.rnd
    G.sun((-10, -5, 12), '#ffe6c6', 3.5, 0.09); G.haze = ('#cc9c70', 0.5); G.calm = 0.7; G.tone = 0.12; G.lift = dict(floor=(0, 1), land=(0.05, 0.75), prop=(0.05, 0.75))
    sandy = ('#8a5f40', '#ac7f5a', '#c9a07a'); wall, bronze, bone, moss = soft('wall', *sandy, 'sand', 0.8, 0.8, 0.8, 0, foot=(-5, 5)), soft('bronze', '#5a3e28', '#86603e', '#b0865c', 'metal', 0.4), soft('bone', '#b09676', '#d2ba9a', '#e8d8be', 'bone', 0.6, 0.8, 0.5, 0), soft('moss', '#4a5430', '#66703f', '#868e58', rough=0.9, edge=0)
    def sand(x, y, r):  # dunes, and the fine ripples of the wind on them
        w = floors.fbm(x, y, 0.06, 3, 3); q = np.sin(5.2 * (0.8 * x + 0.6 * y + 1.4 * floors.noise(x, y, 0.2, 5) + 3 * w)); near = 0.35 + 0.65 * ease(floors.fbm(x, y, 0.08, 8, 3), -0.2, 0.25); return ramp(sandy, 0.75 * w + 0.07 * q * near + 0.07 * floors.noise(x, y, 2.6, 6) + 0.08), None, 1.3 * w + 0.035 * q * near + 0.006 * floors.noise(x, y, 2.6, 6)
    a = np.linspace(0, T, 64, endpoint=False); r = 14.2 + 0.9 * np.sin(a * 2 + 0.6) + 0.7 * np.sin(a * 3 + 2) + 0.35 * np.sin(a * 7); P = np.stack([r * np.cos(a) * 1.04, r * np.sin(a) * 0.98], -1)
    G.floor(None, None, None, shape=P, finish=dict(tones=('#7c644e', '#a48a70', '#c9b094'), stones='plates', size=5.6, round=0.4, grain='sand', star=6, gloss=0.2)); G.edge(wall, bronze, 5.2, rough=0.3, flare=1.4)
    G.ground(sheet('sand', G.reach, sand, rough=0.95), lambda x, y, r, a: -4.6 + 0.6 * swell(x, y, 0.28) + 0.12 * np.maximum(r - 20, 0), r0=10); river = streaks('river', '#b08c6c', '#f0dcc0', 0.25)
    ribs(G, bone, 18.0, 5, -5, 4.4, -5, 11.0, 0.66, 6); g, h = Geo(), Geo()
    predator(G, bone, plain('socket', '#1c110b', 0, 0.95), soft('fang', '#b89c78', '#dcc8a8', '#f0e4cc', 'bone', 0.4, 1, 0.3, 0), (12.6, 31.0, 0.0), -T / 4 - 0.95, 1.15, 0.22, 0.0)
    c = Geo()
    for x, y, r, q in ((12.5, 34, 5.2, 5.5), (16.5, 30, 3.6, 4.0), (7.2, 33.5, 3.4, 4.2), (13.2, 28.6, 2.2, 2.6), (6.0, 29.4, 1.8, 1.7), (9.4, 26.0, 1.5, 1.2), (3.4, 25.4, 1.3, 0.9), (11.8, 25.4, 1.7, 1.2)): c.blob((x, y, -4.4), (r, r * 0.9, q * 1.05), int(x * 3), 0.24, 10, 1.6)  # the rock it is sunk into
    G.add(c, wall, sharp=180)
    for sg in (-1,):
        q = [(sg * (4 + 3.2 * i), 30 - 0.35 * i, -2 + 11.5 * math.sin(i / 5 * 1.45)) for i in range(7)]; g.tube(q, [1.5, 1.2, 0.95, 0.75, 0.6, 0.5, 0.45], 10, smooth=3); e = q[-1]; g.blob((e[0] - 1.4, e[1] - 0.5, e[2] - 0.1), (2.0, 0.9, 0.8), 3, 0.08, 9); h.blob((e[0] - 1.0, e[1] - 1.2, e[2] + 0.25), (0.35, 0.3, 0.3), 1, 0, 6)
        for a_, b_ in zip(q, q[1:]): g.tube([a_, (a_[0], a_[1], a_[2] + 2.1)], [0.42, 0.08], 6); g.tube([((a_[0] + b_[0]) / 2, a_[1], (a_[2] + b_[2]) / 2), ((a_[0] + b_[0]) / 2, a_[1], (a_[2] + b_[2]) / 2 + 1.9)], [0.36, 0.07], 6)
    G.add(g, bone); G.add(h, plain('hollow', '#1c100c', 0, 0.9)); mesas(G, wall, [(*far(a, r), w, t) for a, r, w, t in ((0.1, 32, 5.5, 13), (0.5, 35, 7, 20), (1.0, 35, 6, 15), (1.5, 42, 9, 24), (2.05, 38, 6, 16), (2.62, 35, 7, 21), (3.05, 32, 5.5, 12), (3.45, 32, 6, 16), (3.95, 37, 7, 20), (4.6, 38, 7, 14), (5.1, 38, 6, 17), (5.6, 36, 7, 20), (6.0, 32, 6, 14))], -5)
    falls(G, river, [(*far(a, r), h_, -4.5, w, a + math.pi) for a, r, h_, w in ((0.5, 28.5, 12, 3.2), (2.62, 28.5, 13, 3.4), (3.95, 31, 11, 3), (5.6, 30, 11, 3))]); G.rocks(wall, 20, 18, 28, -4.5, (0.5, 1.7)); f = Geo()
    for i in range(18): a, r = rnd.uniform(0, T), rnd.uniform(18, 24); x, y, _ = polar(r, a); fern(f, x, y, -4.4, rnd.uniform(1.3, 2.3), rnd)
    for a in (0.35, 1.2, 1.95, 2.8, 3.55, 5.9): x, y, _ = polar(13.7, a); fern(f, x, y, -0.05, 0.75, rnd, 7)
    G.add(f, moss, move=dict(do='sway', amp=0.11))
    for a in (0.0, 0.95, 2.19, math.pi, -0.58, T / 2 + 0.58): G.brazier(bronze, plain('fire', '#ffa850', glow=1.1), *polar(13.0, a)[:2], 0, 0.72, 30, '#ffc898', ('#e88030', '#ffd088'))
    b = Geo()  # gliders on their rounds above the canyon
    for a, r, z, w in ((0.3, 29, 14, 3.4), (1.0, 27, 17, 2.8), (3.9, 30, 15.5, 3.0)):
        c, n, t = np.array(polar(r, a, z)), np.array(polar(1, a)), np.array((-math.sin(a), math.cos(a), 0)); up = np.array((0, 0, 1.0)); at = lambda f, u, h: c + t * f * w + n * u * w + up * (h - u * 0.22) * w
        b.tube([at(-0.42, 0, 0), at(-0.1, 0, 0.02), at(0.18, 0, 0.03), at(0.34, 0, 0.1), at(0.62, 0, 0.02)], np.array([0.01, 0.07, 0.075, 0.06, 0.005]) * w, 7, smooth=2); b.tube([at(0.36, 0, 0.1), at(0.16, 0, 0.2)], np.array([0.05, 0.005]) * w, 5)
        for sg in (-1, 1):
            q = [[at(0.16, 0.03 * sg, 0.03), at(-0.16, 0.03 * sg, 0.02)], [at(0.26, 0.42 * sg, 0.13), at(-0.12, 0.38 * sg, 0.08)], [at(0.12, 0.8 * sg, 0.1), at(-0.12, 0.62 * sg, 0.07)], [at(-0.12, 1.2 * sg, 0.02), at(-0.14, 1.19 * sg, 0.02)]]
            for o in (0.0, 0.012): b.grid([[p + up * o * w for p in l] for l in (q if (o > 0) == (sg > 0) else q[::-1])])
    G.add(b, plain('glider', '#6a4c38', 0, 0.8), sharp=60, turn=False, move=dict(do='turn', at=[0, 0, 0], axis=[0, 0, 1], speed=0.085))
    G.info.update(fill=['#ecd8c0', '#8a6040', 0.78], fog=['#d0a078', 55, 150], shade='#14100c', specks=dict(n=100, color='#ffe0b4', light=0.8, speed=0.18, size=0.07, sway=1.3))


def tech(G):
    """A six-sided hangar platform above a city at night."""
    k = Sky(); k.fade((-1, '#0a0e18'), (-0.12, '#16243c'), (0.0, '#3c5c84', 1.0), (0.12, '#18243e'), (1, '#04060c')); k.stars(2600, power=1.4, band=[('#8a9cc0', 0.3, 31)]); k.light((-18, 9, 10), '#f0f6ff', 2.6, 0.5, 4, 7); k.clouds('#4c6890', '#141e34', 0.45, 1.9, 0.0, 0.6, 9, 4); rnd = G.rnd
    h, w = k.up.shape; col = np.arange(w)  # the skyline all round
    for d, (tone, hi, n, lit) in enumerate((('#1c2c48', 15, 150, 0.25), ('#101a2c', 11, 110, 0.5))):
        r = np.random.RandomState(d + 3); edges = np.sort(r.randint(0, w, n)); hs = r.rand(n) ** 2 * hi + 2.5; b = np.searchsorted(edges, col) % n; top = np.sin(np.radians(hs[b])); m = ease(top[None] - k.up, -0.002, 0.002) * (k.up > -0.25); k.lay(tone, m); y, x = np.mgrid[0:h, 0:w]
        on = (r.rand(h // 5 + 1, w // 4 + 1)[y // 5, x // 4] < lit * 0.5) & (y % 5 < 2) & (x % 4 < 2) & (top[None] - k.up > 0.006) & (k.up > -0.02); k.c += on[..., None] * (lin('#ffcf90') if d else lin('#9ccaff')) * 0.7
    k.c += lin('#5a8cc8') * (0.45 * np.exp(-np.abs(k.up) / 0.05))[..., None]; G.panorama(k, 1.0); G.sun((-13, 6, 13), '#f4f8ff', 3.2); G.haze = ('#2a4468', 0.55); G.calm = 0.8; G.tone = 0.078
    slab, white, steel, line, warm = plain('slab', '#777a80', 0.1, 0.45, bump=0.04), plain('white', '#d8dce2', 0.1, 0.35, bump=0.03), plain('steel', '#e4ecf8', 1, 0.26), plain('line', '#a8e4ff', glow=1.0), plain('warm', '#ffb468', glow=0.95)
    P = [polar(15.4, i * T / 6)[:2] for i in range(6)]; G.floor(slab, MID('panel', '#5c5f66', '#54575e'), steel, layout='hex', shape=P, star=3, step=1.25, glow=line, runes=False); e = Geo(); e.band(inset(P, 0.5), inset(P, 0.62), -0.1, 0.03, 0.005); e.band(circle(1.36), circle(1.28), -0.1, 0.04, 0.005)
    for x, y in ZONES: e.band(rrect(x, y, 2.6, 2.8, 0.16), rrect(x, y, 2.55, 2.75, 0.14), -0.1, 0.03, 0.005)
    for a in range(6): c = np.array(polar(12.6, a * T / 6)[:2]); e.band([c + polar(0.85, i * T / 3 + a * T / 6)[:2] for i in range(3)], [c + polar(0.65, i * T / 3 + a * T / 6)[:2] for i in range(3)], -0.1, 0.03, 0.005)
    G.add(e, line, 'floor', ink=True); G.edge(white, line, 2.2, 2, 0.5, -0.15)
    st = bpy.data.materials.new('streets'); nt, N, L = nodes(st); p = nt.nodes['Principled BSDF']; g, b, no, mu = N('ShaderNodeNewGeometry'), N('ShaderNodeTexBrick'), N('ShaderNodeTexNoise'), N('ShaderNodeMath'); L(g.outputs['Position'], b.inputs['Vector']); b.inputs['Scale'].default_value, b.inputs['Mortar Size'].default_value, b.inputs['Mortar Smooth'].default_value, b.inputs['Brick Width'].default_value, b.inputs['Row Height'].default_value = 0.2, 0.022, 0.6, 0.9, 0.7; L(g.outputs['Position'], no.inputs['Vector']); no.inputs['Scale'].default_value = 0.35
    p.inputs['Base Color'].default_value = rgb('#0c1320'); p.inputs['Emission Color'].default_value = rgb('#ffb468'); mu.operation = 'MULTIPLY'; L(b.outputs['Fac'], mu.inputs[0]); L(no.outputs['Fac'], mu.inputs[1]); L(mu.outputs[0], p.inputs['Emission Strength']); G.ground(st, lambda x, y, r, a: -15 + 0 * x, r0=3)
    tw = [Geo(), Geo()]; s2, l = Geo(), Geo(); wi = [windows('city', '#222e42', much=0.34, cell=(0.9, 1.1), glow=0.5), windows('city2', '#303a4e', '#bfe4ff', '#ffc880', 0.26, (1.2, 0.9), 0.5)]
    for i in range(44):  # the city: the nearer, the lower
        a, r = i * T / 44 + rnd.uniform(-0.05, 0.05), rnd.choice((23, 28, 33, 38)); x, y = far(a, r) if r > 24 else polar(r, a)[:2]; q = math.hypot(x, y); top = -5 + max(0, q - 23) * rnd.uniform(0.5, 1.55) + rnd.uniform(-2, 2); w_ = rnd.uniform(3.2, 5.4); o = tw[i % 2]; o.box((x, y, -15), (w_, w_ * rnd.uniform(0.8, 1.2), 15 + top), 0, 0.1); o.box((x, y, top), (w_ * 0.62, w_ * 0.62, rnd.uniform(1, 3.4)), 0, 0.1)
        if i % 4 == 0: s2.tube([(x, y, top), (x, y, top + 6.5)], [0.14, 0.04], 5); l.blob((x, y, top + 6.6), (0.28,) * 3, n=4, rough=0)
        if i % 5 == 1: l.box((x, y, top - 0.5), (w_ * 1.04, w_ * 1.04, 0.22), 0, 0.03)
    G.add(tw[0], wi[0]); G.add(tw[1], wi[1]); g = Geo()
    for a in (T / 12, 5 * T / 12, 7 * T / 12, 11 * T / 12): x, y, _ = polar(19.5, a); g.tube([polar(13.5, a, -1.5), polar(17, a, -2.0), polar(20.5, a, -4.5), polar(21, a, -15)], [0.8, 0.8, 1.0, 1.4], 10, 0.7, 3)
    for sg in (-1, 1):  # the hangar gate behind the rival, with its light lines; pylons at the corners
        for y, k_ in ((15.6, 1.0), (19.5, 1.12), (23.4, 1.24)):
            Q = [(sg * 9.6 * k_, y, -3), (sg * 9.6 * k_, y, 4.6 * k_), (sg * 6.6 * k_, y, 8.4 * k_), (0, y, 9.2 * k_)]; g.tube(Q, [0.9, 0.8, 0.7, 0.62], 8, 1.5); l.tube([(u * 0.915, v - 0.75, z * (0.93 if z > 0 else 1)) for u, v, z in Q], 0.09, 5)
        g.box((sg * 10.4, 19.5, -3), (0.7, 9, 6.8), 0, 0.15)
    s2.box((0, 19.8, -2.6), (17, 10, 2.2), 0, 0.2); fl = Geo(); fl.box((0, 26.5, -2), (19, 0.5, 11.5), 0, 0.1); G.add(fl, plain('dark', '#1c222c', 0.4, 0.35))
    for z in (0.8, 2.6, 4.4): l.box((0, 26.15, z), (13 - z, 0.15, 0.16), 0, 0.03)
    for sg in (-1, 1):
        for x, y, h_ in ((17.4, 0, 8.5), (15.8, 9.6, 7), (15.8, -9.6, 3)): x *= sg; g.lathe([(1.2, -3), (1.2, -0.8), (0.85, 0), (0.7, h_ * 0.6), (0.95, h_ * 0.7), (0.95, h_ * 0.86), (0.3, h_)], (x, y, 0), 8, turn=T / 16); l.lathe([(0.97, h_ * 0.74), (1.02, h_ * 0.75), (1.02, h_ * 0.8), (0.97, h_ * 0.81)], (x, y, 0), 8, turn=T / 16); G.lamp((x * 0.88, y * 0.88, 2.4), '#b8dcff', 110)
        b = Geo(); b.blob((sg * 27, 17, 9), (4.6, 1.8, 0.9), 2, 0.02, 12); b.box((sg * 27, 17, 9.2), (3.4, 5.4, 0.3), 0, 0.1); b.box((sg * 29.6, 17, 9.4), (1.5, 0.25, 1.8), 0, 0.08); bob = dict(do='bob', amp=0.45); G.add(b, white, move=bob); b = Geo(); b.blob((sg * 24.6, 16.2, 8.6), (0.3,) * 3, n=5, rough=0); G.add(b, line, move=bob)
    for r, z, n, v in ((25.5, 3.0, 11, 0.075), (30, 5.0, 15, -0.055)):  # traffic: small lights on their rounds, high above the city behind the table, low in front of it
        b = Geo()
        for i in range(n): p = polar(r, i * T / n + rnd.uniform(-0.12, 0.12)); b.box((p[0], p[1] * 0.966, z + p[1] * 0.259 + rnd.uniform(-0.6, 0.6)), (0.22, 0.9, 0.16), math.atan2(p[1], p[0]), 0.04)
        G.add(b, line if v > 0 else warm, move=dict(do='turn', at=[0, 0, z], axis=[0, -0.259, 0.966], speed=v))
    G.add(g, white); G.add(s2, white); G.add(l, line, move=dict(do='pulse', amp=0.22, speed=1.6)); q = Geo(); Q = dense(inset(P, 0.3), 1.9)
    for x, y in Q: q.blob((x, y, 0.06), (0.09, 0.09, 0.06), n=4, rough=0)
    G.add(q, warm); G.info.update(fill=['#c8d8f0', '#3c4654', 0.75], env=1.0, fog=['#203450', 55, 150], specks=dict(n=70, color='#dcecff', light=0.8, speed=0.12, size=0.05, sway=0.6))


def hoops(G, metal, white, pad):
    """A basket at both ends of the court."""
    m, w, o, n = Geo(), Geo(), Geo(), Geo()
    for sg in (-1, 1):
        X = lambda x: sg * x
        o.box((X(13.55), 0, 0), (0.9, 1.5, 0.5), 0, 0.1); m.tube([(X(13.55), 0, 0.4), (X(13.5), 0, 2.6), (X(13.2), 0, 3.5), (X(12.5), 0, 3.75)], [0.2, 0.18, 0.15, 0.13], 10, smooth=4); o.box((X(13.55), 0, 0.5), (0.52, 0.62, 1.5), 0, 0.1)
        w.box((X(12.36), 0, 3.0), (0.1, 2.5, 1.6), 0, 0.04)
        for y, z, a, b in ((0, 3.0, 2.56, 0.1), (0, 4.52, 2.56, 0.1), (-1.25, 3.0, 0.1, 1.62), (1.25, 3.0, 0.1, 1.62), (0, 3.24, 0.9, 0.08), (0, 3.9, 0.9, 0.08), (-0.42, 3.24, 0.08, 0.7), (0.42, 3.24, 0.08, 0.7)): o.box((X(12.3), y, z), (0.08, a, b), 0, 0.01)
        c = np.array((X(11.72), 0, 3.2)); t = np.linspace(0, T, 21)[:-1]; m.grid([[c + ((0.5 + 0.045 * math.cos(u)) * math.cos(q), (0.5 + 0.045 * math.cos(u)) * math.sin(q), 0.045 * math.sin(u)) for u in np.linspace(0, T, 6, endpoint=False)] for q in t], (True, True)); m.box((X(12.2), 0, 3.12), (0.3, 0.3, 0.12), 0, 0.02)
        for i in range(12):
            for d in (-1, 1): q = np.linspace(0, 1, 5); r = 0.48 - 0.2 * q ** 0.7; u = i * T / 12 + d * q * 0.8; n.tube(np.stack([c[0] + r * np.cos(u), c[1] + r * np.sin(u), c[2] - 0.75 * q], -1), 0.016, 3)
    G.add(m, metal); G.add(w, white); G.add(o, pad); G.add(n, white)


def sports(G):
    """The final under floodlights, in a full stadium."""
    k = Sky(); k.fade((-1, '#141018'), (-0.05, '#2a2430'), (0.02, '#6a5468', 1.0), (0.2, '#1c2038'), (1, '#070a16')); k.stars(900, power=0.8); k.clouds('#7c6880', '#1c1c30', 0.4, 2, 0.02, 0.6, 9, 4); G.panorama(k, 1.1); G.sun((-12, 7, 14), '#fff8ee', 3.2, 0.08); G.haze = ('#4a3a44', 0.42); G.calm = 0.9; G.tone = 0.066; G.lift = dict(floor=(0.03, 0.6), land=(0.03, 0.7), prop=(0.03, 0.7)); rnd = G.rnd
    dusk = ('#2e2c36', '#494652', '#6c6874'); wall, br, org, white, paint = soft('wall', *dusk, 'stone', 0.7), plain('bronze', '#c87038', 0.4, 0.35), plain('orange', '#e06a1c', 0, 0.35), plain('lamp', '#fff4dc', glow=1.0), plain('white', '#ece8e0', 0, 0.5)
    arc = lambda r, a, b, x, y=0.0, n=24: [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(a, b, n)]; mark = dict(up=-0.008, tone=1.6, soft=0.03); court_ = [dict(P=[(12.3, 10.2), (-12.3, 10.2), (-12.3, -10.2), (12.3, -10.2)], ring=True, w=0.07, **mark), dict(r=2.72, w=0.05, **mark)]
    for sg in (-1, 1): court_ += [dict(P=[(sg * 12.25, 2.5), (sg * 8.3, 2.5), (sg * 8.3, -2.5), (sg * 12.25, -2.5)], w=0.05, **mark), dict(P=[(sg * 12.3, 2.5), (sg * 8.3, 2.5), (sg * 8.3, -2.5), (sg * 12.3, -2.5)][::sg], up=0.0, tone=-0.65, soft=0.03)]
    G.quiet(dusk, 0.55, ('orange', 'lamp', 'cloth')); G.tone = tones.FAMILY['sports']['tone']; G.floor(None, None, None, shape=rrect(0, 0, 28.6, 23.4, 3.2, 8), finish=tones.floor_of('sports', star=5, marks=court_)); hoops(G, br, plain('plate', '#d8d4cc', 0, 0.4), org);
    G.edge(wall, br, 1.2, 1, 0.6); G.ground(soft('track', '#4a3230', '#654540', '#80605a', rough=0.85, edge=0), lambda x, y, r, a: -1.25 + 0 * x, r0=9, n=(96, 6)); g, c, o, l = Geo(), Geo(), Geo(), Geo(); ell = lambda r, a: (r * 1.16 * math.cos(a), r * math.sin(a)); A = np.linspace(0, T, 80, endpoint=False)
    o.grid([[(*ell(18.2 + u, a), -1.24 + v) for u, v in ((0, 0), (0, 1.1), (0.25, 1.1), (0.25, 0))] for a in A], (True, False)); rows = 12
    for i in range(rows): r = 18.6 + i * 1.3; z = -0.7 + i * 0.95; g.grid([[(*ell(q, a), h) for q, h in ((r, z - 1), (r, z - 0.05), (r + 0.05, z), (r + 1.32, z))] for a in A], (True, False))
    g.grid([[(*ell(q, a), h) for q, h in ((34.2, 9.7), (34.2, 13.6), (35.2, 13.6))] for a in A], (True, False)); o.grid([[(*ell(q, a), h) for q, h in ((34.1, 12.2), (34.1, 12.9))] for a in A], (True, False)); cols = [Geo() for _ in range(4)]
    skin = [Geo() for _ in range(3)]
    def card(geo, o, a, P, bulge):  # a rounded shape that looks to the middle: nobody ever sees the crowd from behind
        k = len(geo.v); geo.v += [(o[0] + math.sin(a) * x, o[1] - math.cos(a) * x, o[2] + z) for x, z in P] + [(o[0] - math.cos(a) * bulge, o[1] - math.sin(a) * bulge, o[2] + sum(z for _, z in P) / len(P))]; geo.f += [(k + i, k + (i + 1) % len(P), k + len(P)) for i in range(len(P))]
    for i in range(rows):  # the crowd: shirts, heads, and here and there raised arms
        r = 19.4 + i * 1.3; z = -0.7 + i * 0.95; m = int(T * r * 1.08 / (1.0 + 0.012 * i))
        for j in range(m):
            a = T * (j + rnd.uniform(-0.2, 0.2)) / m; side = int(math.cos(a - 0.4) > 0) * 2
            if abs((a % (T / 8)) - T / 16) < 0.028 or rnd.random() < 0.04: continue
            w_ = (*ell(r + rnd.uniform(-0.15, 0.15), a), z + rnd.uniform(-0.12, 0.12)); c_ = cols[side if rnd.random() < 0.45 else rnd.randrange(4)]; f = rnd.uniform(0.9, 1.12)
            card(c_, w_, a, [(-0.33 * f, 0), (0.33 * f, 0), (0.4 * f, 0.42 * f), (0.2 * f, 0.66 * f), (-0.2 * f, 0.66 * f), (-0.4 * f, 0.42 * f)], 0.26); card(skin[rnd.randrange(3)], (w_[0] - math.cos(a) * 0.05, w_[1] - math.sin(a) * 0.05, w_[2] + 0.84 * f), a, [(0.19 * math.cos(q), 0.23 * math.sin(q)) for q in np.linspace(0, T, 6 if i < 5 else 5, endpoint=False)], 0.16)
            if rnd.random() < 0.13: [card(c_, w_, a, [(sg * 0.3, 0.42), (sg * 0.42, 0.4), (sg * 0.56, 1.25), (sg * 0.44, 1.27)][::sg], 0.05) for sg in (-1, 1)]
    for q, col in zip(cols, ('#b8764c', '#a8a0a0', '#4c4a5c', '#7c4c40')): G.add(q, plain('crowd' + col, col, 0, 0.8), sharp=89, turn=False, move=dict(do='crowd'))
    for q, col in zip(skin, ('#c08c68', '#8a5a3e', '#4a3026')): G.add(q, plain('skin' + col, col, 0, 0.7), sharp=89, turn=False, move=dict(do='crowd'))
    G.add(g, wall, turn=False); G.add(o, org, turn=False)
    for a in (0.42, 1.02, 2.12, 2.72, -0.42, -2.72, -1.1, -2.04):  # floodlight masts
        x, y = ell(34.5, a); h = 20; c.tube([(x, y, 4), (x * 0.99, y * 0.99, h)], [0.6, 0.4], 8); u = math.atan2(-y, -x); c.box((x * 0.985, y * 0.985, h), (0.7, 7.4, 4.0), u, 0.15); G.lamp((x * 0.9, y * 0.9, h), '#fff0dc', 2600, 2)
        for i in range(5):
            for j in range(3): dx, dy = -math.sin(u) * (i - 2) * 1.35, math.cos(u) * (i - 2) * 1.35; card(l, (x * 0.985 + math.cos(u) * 0.42 + dx, y * 0.985 + math.sin(u) * 0.42 + dy, h + 0.8 + j * 1.2), u + math.pi, [(0.5 * math.cos(q), 0.5 * math.sin(q)) for q in np.linspace(0, T, 8, endpoint=False)], 0.14)
    for x, y in ((0, 19), (-17, 14), (17, 14)): G.lamp((x, y, 13), '#ffe8d0', 1500, 3)  # the stand opposite would lie in the shade
    G.add(c, plain('mast', '#4a4852', 0.6, 0.4)); G.add(l, white, turn=False); b, s2, f = Geo(), Geo(), Geo()
    for i in range(18): a = T * i / 18; x, y = ell(18.05, a); b.box((x, y, -1.2), (0.12, 2.6, 1.0), math.atan2(y, x), 0.04)
    G.add(b, plain('board', '#ff8a34', 0, 0.5, glow=0.55))
    for sg in (1, -1):  # big screens over both ends, each with a star
        y = sg * 35.5; s2.box((0, y, 11.5), (17, 1.0, 8.0), 0, 0.2); s2.tube([(-6, y, 4), (-6, y, 12)], 0.4, 8); s2.tube([(6, y, 4), (6, y, 12)], 0.4, 8); y -= sg * 0.62
        P = [(math.sin(i * T / 10) * (3.0 if i % 2 == 0 else 1.3), math.cos(i * T / 10) * (3.0 if i % 2 == 0 else 1.3)) for i in range(10)]; f.grid([[(q * u, y - sg * v, 15.4 + q * z) for u, z in P] for q, v in ((1, 0), (0.94, 0.12), (0.02, 0.12))][:: 1], (False, True)); [f.box((s_ * 7.7, y, 12.1), (0.25, 0.2, 6.8), 0, 0.04) for s_ in (-1, 1)]; [f.box((0, y, z), (15.2, 0.2, 0.25), 0, 0.04) for z in (12.0, 18.7)]
    G.add(s2, plain('screen', '#1c1a22', 0.2, 0.4)); G.add(f, plain('sign', '#ff9a3c', glow=1.0), move=dict(do='pulse', amp=0.25, speed=2.2)); banners(G, plain('cloth', '#d8601c', 0, 0.8), br, [(*ell(33.0, a), 9, a + math.pi) for a in (0.1, 0.72, 1.35, 1.8, 2.42, 3.04, 3.75, 5.65)], 5.6, 2.2)
    G.info.update(fill=['#d8d4e0', '#50382c', 0.75], fog=['#3a2c38', 60, 160], specks=dict(n=60, color='#fff0d8', light=0.7, speed=0.15, size=0.06, sway=0.8))


THEMES = dict(arena=arena, dragon=dragon, magician=magician, shadow=shadow, myth=myth, undead=undead, fish=fish, garden=garden, dino=dino, tech=tech, sports=sports)


def main():
    name, draft = sys.argv[1], 'draft' in sys.argv[2:]
    os.environ['TMPDIR'] = '/tmp'; bpy.ops.wm.read_factory_settings(use_empty=True)
    G = Ground(name, draft, 'floor' in sys.argv[2:]); own = os.path.join(ROOT, 'blender/grounds', name + '.py')
    if os.path.exists(own):
        import importlib.util
        sp = importlib.util.spec_from_file_location(name, own); m = importlib.util.module_from_spec(sp); sys.modules.setdefault('ground', sys.modules['__main__']); sp.loader.exec_module(m); m.build(G)
    else: THEMES[name](G)
    G.finish()


if __name__ == '__main__':
    main()
