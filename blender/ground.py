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
            c = mix(c, lin(haze), (0.85 * ease(top - s.up, 0.0, math.radians(height) * 1.1))[..., None])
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
circle = lambda r, n=128, x=0, y=0: [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, T, n, endpoint=False)]


# ------------------------------------------------------------------ materials
def marble(name, a, b, vein, rough=0.25, scale=0.5, slab=0.2):
    """Polished stone with soft veins; every slab its own shade."""
    m = bpy.data.materials.new(name); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry')
    big, w = N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise')
    off = N('ShaderNodeVectorMath'); off.operation = 'MULTIPLY_ADD'; off.inputs[1].default_value = (9, 7, 5); L(g.outputs['Random Per Island'], off.inputs[0]); L(g.outputs['Position'], off.inputs[2])
    for n, s, d, dist in ((big, scale, 6, 0.6), (w, scale * 1.6, 8, 1.6)):
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Distortion'].default_value = s, d, dist; L(off.outputs[0], n.inputs['Vector'])
    r1 = N('ShaderNodeValToRGB'); e = r1.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = 0.36, 0.64, rgb(a), rgb(b); L(big.outputs['Fac'], r1.inputs[0])
    r2 = N('ShaderNodeValToRGB'); e = r2.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = 0.485, (0, 0, 0, 1), 0.53, (0, 0, 0, 1); k = e.new(0.505); k.color = (1, 1, 1, 1); L(w.outputs['Fac'], r2.inputs[0])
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
        s.R, s.shape, s.reach, s.tone = 14.0, None, 34.0, 0.05  # tone: how light the middle of the floor is, the same everywhere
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
        im.pixels.foreach_set(np.concatenate([sky.c[::-1], np.ones((h, w, 1), np.float32)], -1).ravel())
        wd = bpy.data.worlds.new('w'); bpy.context.scene.world = wd; nt, N, L = nodes(wd)
        bg = next(n for n in nt.nodes if n.type == 'BACKGROUND'); e = N('ShaderNodeTexEnvironment'); e.image = im; L(e.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = light

    # ---- shapes
    def add(s, geo, mat, part='prop', smooth=True, sharp=35, turn=True):
        me = bpy.data.meshes.new(part); me.from_pydata([tuple(map(float, v)) for v in geo.v], [], geo.f); me.materials.append(mat)
        if part == 'prop' and turn:
            b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        ob = bpy.data.objects.new(part, me); bpy.context.scene.collection.objects.link(ob); s.parts[part].append(ob)
        if smooth and part == 'prop' or smooth is True and isinstance(geo, Geo):
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
        return ob

    def floor(s, slab, panel, metal, R=14.0, glow=None, layout='rings', shape=None, star=8, rim=None, lines=True, step=1.45, runes=True, high=0.0):
        """The arena floor: slabs, twenty framed places, a medallion in the middle and a border. shape: a loop of points, or None for a circle."""
        rnd = s.rnd; s.R, s.shape = R, shape; a, d, m, g = Mesh(), Mesh(), Geo(), Mesh()
        if layout == 'rings':
            r, k = 1.75, 0
            while r < R - 1.3:
                w = step * rnd.uniform(0.85, 1.1); n = max(8, int(T * r / (step * 1.35))); off = rnd.random()
                for i in range(n): a.sector(r, min(r + w, R - 1.25), (i + off) * T / n, (i + 1 + off) * T / n, -0.4, rnd.uniform(-0.05, -0.02), gap=0.035)
                r += w; k += 1
        else:
            n = int(R / step) + 2
            for i in range(-n, n):
                for j in range(-n, n):
                    q = 0.5 * step * (j % 2) if layout == 'brick' else 0
                    a.prism(rrect((i + 0.5) * step + q, (j + 0.5) * step, step - 0.035, step - 0.035, 0.03, 1), -0.4, rnd.uniform(-0.05, -0.02), chamfer=0.03)
        if shape is None:
            n = 40
            for i in range(n): d.sector(R - 1.2, R, i * T / n, (i + 1) * T / n, -0.4, 0.0, gap=0.03)
            for r, w in ((R - 1.22, 0.05), (R - 0.12, 0.09)): m.band(circle(r + w), circle(r - w), -0.2, 0.03)
            if runes:
                for i in range(n * 2): glyph(g, (R - 0.66) * math.cos((i + 0.5) * T / n / 2), (R - 0.66) * math.sin((i + 0.5) * T / n / 2), (i + 0.5) * T / n / 2, 0.24, rnd, 0.03)
        else:
            P = np.array(shape); inn = lambda k: P * (1 - k / np.linalg.norm(P, axis=1).min())
            m.band(P, inn(0.18), -0.2, 0.03); m.band(inn(0.9), inn(1.0), -0.2, 0.03)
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
        s.add(st, metal, 'floor', False)
        if lines:
            for sg in (-1, 1):
                for y0 in (-0.24, 0.24): m.band([(sg * 1.75, y0 - 0.02), (sg * 9.6, y0 - 0.02), (sg * 9.6, y0 + 0.02), (sg * 1.75, y0 + 0.02)][::sg], [(sg * 1.76, y0), (sg * 9.59, y0), (sg * 9.59, y0), (sg * 1.76, y0)][::sg], -0.1, 0.02, 0.004)
                for i in range(6): d.prism([(sg * (2.6 + i * 1.28) + dx, dy) for dx, dy in ((0.16, 0), (0, 0.16), (-0.16, 0), (0, -0.16))], -0.1, 0.02, chamfer=0.02)
                d.prism(circle(0.62, 32, sg * 9.75, 0), -0.2, 0.0, chamfer=0.02); m.band(circle(0.66, 48, sg * 9.75, 0), circle(0.56, 48, sg * 9.75, 0), -0.1, 0.03, 0.01)
        s.add(a, slab, 'floor', False); s.add(d, panel, 'floor', False); s.add(m, metal, 'floor'); s.add(g, glow or metal, 'floor', False)
        b = Mesh(); b.prism([(-R - 1, -R - 1), (R + 1, -R - 1), (R + 1, R + 1), (-R - 1, R + 1)], -0.6, -0.09); s.add(b, plain('joint', '#0b090a', 0, 0.9), 'floor', False)

    def edge(s, mat, metal, depth=2.2, steps=2, wide=0.7, flare=0.0, n=96):
        """The side of the platform: a lip and steps down, following the floor's outline."""
        P = np.array(s.shape or circle(s.R, n)); u = P / np.linalg.norm(P, axis=1, keepdims=True); g, h = Geo(), Geo()
        rows = [(0.0, 0.0), (0.06, -0.03), (0.08, -0.12), (0.08, -0.34), (0.0, -0.42)]; z = -0.42
        h.grid([np.c_[P + u * q, np.full(len(P), k)] for q, k in rows[:4]][::-1], (False, True)); rows = [(0.02, -0.34), (0.02, -0.5)]; o = 0.02; z = -0.5
        for i in range(steps): o2 = o + wide; k = (depth - 0.5) / steps; rows += [(o2 - 0.06, z), (o2, z - 0.06), (o2 + flare, z - k)]; o = o2 + flare; z -= k
        g.grid([np.c_[P + u * q, np.full(len(P), k)] for q, k in rows][::-1], (False, True)); s.add(g, mat, turn=False); s.add(h, metal, turn=False)

    def ground(s, mat, height, n=(150, 40), r0=None, r1=None):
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
        s.add(g, mat, part)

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
        t0, d = time.time(), s.draft; sc = bpy.context.scene; px = 1024 if d else 2048; say = lambda *a: print(s.name, f'{time.time() - t0:.0f}s', *a, flush=True)
        setup(16); sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = 0; sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces, sc.cycles.sample_clamp_indirect = 3, 2, 1, 3; sc.cycles.adaptive_threshold = 0.08
        for m in bpy.data.materials:  # fine enough for these pictures, and three times quicker
            for n in (m.node_tree.nodes if m.use_nodes else []):
                if n.type == 'TEX_NOISE': n.inputs['Detail'].default_value = min(n.inputs['Detail'].default_value, 3.5)
        P = s.parts
        for o in P['prop'] + P['land']: o.visible_camera = False
        s.camera((0, 0, 30), None, ortho=1.6 * s.R); q = s.shoot(256, 256, 2)[..., :3] @ np.array([0.21, 0.72, 0.07], np.float32); k = s.tone / float(np.median(q)); say('light x', round(k, 2))
        for o in bpy.data.objects:
            if o.type == 'LIGHT': o.data.energy *= k
        next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND').inputs['Strength'].default_value *= k
        s.camera((0, 0, 30), None, ortho=2 * s.R); fl = s.shoot(px, px, 4 if d else 10)[..., :3]; say('floor')
        if P['land']:
            for o in P['prop'] + P['floor']: o.visible_camera = False
            for o in P['land']: o.visible_camera = True
            s.camera((0, 0, 60), None, ortho=2 * s.reach); la = s.shoot(px, px, 3 if d else 6, True); say('land')
            y, x = np.mgrid[0:px, 0:px]; r = np.hypot(x - px / 2 + 0.5, y - px / 2 + 0.5) / (px / 2) * s.reach; la[..., :3] /= np.maximum(la[..., 3:], 0.01); la[..., 3] = 1 - ease(r, s.reach * 0.74, s.reach * 0.985)
        for o in P['land'] + P['floor'] + P['prop']: o.visible_camera = True
        # Props: one object, one texture.
        bpy.ops.object.select_all(action='DESELECT')
        for o in P['prop']: o.select_set(True)
        prop = P['prop'][0]; bpy.context.view_layer.objects.active = prop
        if len(P['prop']) > 1: bpy.ops.object.join()
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0012, area_weight=0.3); bpy.ops.object.mode_set(mode='OBJECT')
        tris = sum(len(p.vertices) - 2 for p in prop.data.polygons); say('unwrapped', tris, 'triangles')
        im = bpy.data.images.new('bake', px, px, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'
        for m in prop.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
        sc.cycles.samples = 3 if d else 10; sc.render.bake.margin = 6; sc.render.use_persistent_data = False;  # a kept scene bakes black
        say(bpy.ops.object.bake(type='COMBINED', use_clear=False, target='IMAGE_TEXTURES', save_mode='INTERNAL')); pr = np.empty(px * px * 4, np.float32); im.pixels.foreach_get(pr); pr = pr.reshape(px, px, 4)[::-1, :, :3]; say('baked')
        # The simple meshes the game loads.
        for o in list(bpy.data.objects):
            if o is not prop and o.type in ('MESH', 'LIGHT') and o not in P['land']: bpy.data.objects.remove(o)
        def show(o, name, pic, blend=False):
            m = bpy.data.materials.new(name); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; x = N('ShaderNodeTexImage'); x.image = pic; L(x.outputs[0], p.inputs['Base Color'])
            if blend: L(x.outputs[1], p.inputs['Alpha']); m.surface_render_method = 'BLENDED'
            o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); return m, x
        def flat(o, half):
            uv = o.data.uv_layers.new(name='UVMap') if not o.data.uv_layers else o.data.uv_layers[0]; co = np.array([o.data.vertices[l.vertex_index].co[:2] for l in o.data.loops]); uv.data.foreach_set('uv', ((co / half + 1) / 2).ravel())
        loop = s.shape or circle(s.R, 96); me = bpy.data.meshes.new('floor'); me.from_pydata([(x, y, 0) for x, y in loop], [], [tuple(range(len(loop)))]); fo = bpy.data.objects.new('floor', me); sc.collection.objects.link(fo); flat(fo, s.R)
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
            s.camera(at, to, fov); pics.append(aces(s.shoot(1120, 630, 12)[..., :3]))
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


THEMES = dict(arena=arena)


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
