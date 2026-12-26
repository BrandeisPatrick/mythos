"""forge - a small modelling, rigging and animation kit on top of Blender (bpy).

Every monster is one script in blender/monsters/ that uses this module, so all
of them share one look, one skeleton convention and one export format.
See blender/README.md for the conventions and blender/monsters/_example.py for
a complete small monster.

Axes: Z up, the monster faces -Y, its own left hand is +X. Units are metres.
"""
import contextlib
import fcntl
import json
import math
import os
import sys
import tempfile
import time

import bpy
import numpy as np
from mathutils import Euler, Matrix, Quaternion, Vector, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = os.environ.get('FORGE_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 30
HIDDEN = 1e-6  # scale of an fx bone while its effect is off


# ---------------------------------------------------------------- colour

def rgb(c):
    """'#rrggbb' (sRGB) or a linear (r, g, b) tuple -> linear numpy rgb."""
    if isinstance(c, str):
        h = c.lstrip('#')
        s = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
        return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
    return np.asarray(c, float)[:3]


def mix(a, b, t):
    t = np.asarray(t, float)
    t = t[..., None] if t.ndim else t
    return rgb(a) * (1 - t) + rgb(b) * t


def smoothstep(x, lo=0.0, hi=1.0):
    x = np.clip((np.asarray(x, float) - lo) / ((hi - lo) or 1e-9), 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- geometry

TILES = 'weave brocade leather scales hide hammered brushed bone stone lacquer skin hair bark veins crystal fur'.split()  # as LAYERS in game/surface.js

class Geo:
    """A mesh part: vertices, faces, vertex colours (rgba), material, skinning."""

    def __init__(s, v, f, col=None, mat='skin', sharp=40):
        s.v = np.asarray(v, float).reshape(-1, 3)
        s.f = [tuple(int(i) for i in x) for x in f]
        s.col = np.ones((len(s.v), 4)) if col is None else np.asarray(col, float)
        s.mat, s.sharp, s.w = mat, sharp, None
        s.p0 = s.v.copy()  # the part's own unbent coordinates: surface patterns follow these
        s.surf = None
        s.art = None
        s.grain = None

    def copy(s):
        g = Geo(s.v.copy(), list(s.f), s.col.copy(), s.mat, s.sharp)
        g.w, g.surf, g.art, g.grain, g.p0 = s.w, s.surf, s.art, s.grain, s._p0().copy()
        return g

    def _p0(s):
        return s.p0 if len(s.p0) == len(s.v) else s.v

    def surface(s, name, size=1.0, depth=1.0):
        """Fine detail baked into the textures: scales hide feather growth rock cracked metal engraved weave
        leather membrane gem smooth. size scales the pattern, depth its relief. Each material has a default."""
        if name not in SURFACES:
            raise ValueError(f'unknown surface {name!r}, use one of {" ".join(SURFACES)}')
        s.surf = (name, float(size), float(depth))
        return s

    def brush(s, fn):
        """fn(t) paints design into the texture, pixel by pixel: patterns, seams, glaze, signs, relief. See brush.py."""
        s.art = fn
        return s

    def tile(s, name, plain=False):
        """What the part is made of when the game draws it: the fine grain and the shine laid over the texture (game/surface.js).
        weave brocade leather scales hide hammered brushed bone stone lacquer skin hair bark veins crystal fur.
        plain=True keeps the shine and the light of that material and leaves its grain away: glaze, porcelain, jelly.
        tile('plain') does that with the part's own material; every part with a .brush() has it unless it asks for something else.
        Any other part without tile() goes by its material: skin fine pores, cloth weave, bone lacquer, metal brushed, stone, hair strands, gem crystal."""
        if name not in (*TILES, 'plain'):
            raise ValueError(f'unknown tile {name!r}, use plain or one of {" ".join(TILES)}')
        s.grain = 31 if name == 'plain' else TILES.index(name) + 1 + (32 if plain else 0)
        return s

    def __add__(s, o):
        """Join two parts. They must share a material; skinning is reset."""
        n = len(s.v)
        g = Geo(np.vstack([s.v, o.v]), s.f + [tuple(i + n for i in x) for x in o.f],
                np.vstack([s.col, o.col]), s.mat, s.sharp)
        g.p0, g.surf, g.art, g.grain = np.vstack([s._p0(), o._p0()]), s.surf, s.art or o.art, s.grain or o.grain
        return g

    # -- placement (all return self, so calls chain)
    def move(s, x=0, y=0, z=0):
        s.v += np.array([x, y, z], float)
        return s

    def scale(s, x=1, y=None, z=None):
        y, z = (x if y is None else y), (x if z is None else z)
        s.p0 = s._p0() * np.abs([x, y, z])
        s.v *= np.array([x, y, z], float)
        if x * y * z < 0:
            s.f = [q[::-1] for q in s.f]
        return s

    def rot(s, x=0, y=0, z=0):
        """Rotate about the origin, degrees, X then Y then Z."""
        m = np.array(Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_matrix())
        s.v = s.v @ m.T
        return s

    def aim(s, origin, direction, face=(0, -1, 0)):
        """Send local +Z along `direction` and local -Y (the front) towards `face`, then move to origin."""
        z = Vector(direction).normalized()
        y = -Vector(face)
        y = y - z * y.dot(z)
        if y.length < 1e-5:
            y = z.orthogonal()
        y.normalize()
        x = y.cross(z)
        s.v = s.v @ np.array([x, y, z]) + np.asarray(origin, float)
        return s

    def bend_z(s, radius):
        """Wrap a plate around a vertical cylinder so its sides curve back (+Y)."""
        a = s.v[:, 0] / radius
        r = radius + s.v[:, 1] * -1
        s.v[:, 0], s.v[:, 1] = np.sin(a) * r, radius - np.cos(a) * r
        return s

    def bend_x(s, radius):
        """Curve a plate's top and bottom back (+Y)."""
        a = s.v[:, 2] / radius
        r = radius + s.v[:, 1] * -1
        s.v[:, 2], s.v[:, 1] = np.sin(a) * r, radius - np.cos(a) * r
        return s

    def warp(s, fn):
        """fn(v: Nx3 array) -> Nx3 array."""
        s.v = np.asarray(fn(s.v.copy()), float)
        return s

    def mirrored(s):
        g = s.copy()
        g.v[:, 0] *= -1
        g.f = [q[::-1] for q in g.f]
        if g.w:
            kind, names, p = g.w
            g.w = (kind, [_flip(n) for n in names], p)
        return g

    # -- surface
    def normals(s):
        n = np.zeros_like(s.v)
        for q in s.f:
            p = s.v[list(q)]
            c = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
            n[list(q)] += c
        l = np.linalg.norm(n, axis=1, keepdims=True)
        return n / np.where(l < 1e-12, 1, l)

    def subdiv(s, n=1, simple=False):
        return _modify(s, 'SUBSURF', levels=n, subdivision_type='SIMPLE' if simple else 'CATMULL_CLARK')

    def bevel(s, width=0.02, seg=2, angle=30):
        return _modify(s, 'BEVEL', width=width, segments=seg, limit_method='ANGLE',
                       angle_limit=math.radians(angle))

    def solidify(s, t=0.02):
        return _modify(s, 'SOLIDIFY', thickness=t, offset=0)

    def decimate(s, tris):
        n = sum(len(q) - 2 for q in s.f)
        return s if n <= tris else _modify(s, 'DECIMATE', ratio=tris / n)

    def displace(s, amount=0.03, scale=3.0, seed=0, ridged=False):
        """Push vertices along their normals by 3D noise. Subdivide first."""
        n = s.normals()
        d = np.array([noise.noise(Vector(p * scale) + Vector((seed * 7.1, seed * 3.3, seed))) for p in s.v])
        if ridged:
            d = 0.5 - 2 * np.abs(d)
        s.v += n * (d * amount * 0.5)[:, None]  # gentle: forms stay smooth
        return s

    # -- colour
    def paint(s, c, alpha=None):
        s.col[:, :3] = rgb(c)
        if alpha is not None:
            s.col[:, 3] = alpha
        return s

    def grad(s, c0, c1, axis='z', lo=None, hi=None, a0=None, a1=None):
        """Colour gradient c0 -> c1 along an axis ('x','y','z' or a vector). a0/a1 fade alpha (fx only)."""
        d = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis
        p = s.v @ np.asarray(d, float)
        t = smoothstep(p, p.min() if lo is None else lo, p.max() if hi is None else hi)
        s.col[:, :3] = mix(c0, c1, t)
        if a0 is not None:
            s.col[:, 3] = a0 + (a1 - a0) * t
        return s

    def tint(s, c, mask):
        """Blend towards c. mask: array of 0..1 per vertex, or fn(v, normals) -> array."""
        t = np.clip(mask(s.v, s.normals()) if callable(mask) else mask, 0, 1)
        s.col[:, :3] = s.col[:, :3] * (1 - t[:, None]) + rgb(c) * t[:, None]
        return s

    def mottle(s, c, scale=4.0, amount=0.5, seed=0, sharp=0.15):
        """Soft clouds of colour c. Use sparingly: the look is clean."""
        d = np.array([noise.noise(Vector(p * scale) + Vector((seed * 5.7, 0, seed))) for p in s.v])
        return s.tint(c, smoothstep(d, 0.05, 0.3 + sharp) * amount * 0.35)  # soft clouds, never speckle

    def use(s, mat, sharp=None):
        s.mat = mat
        if sharp is not None:
            s.sharp = sharp
        return s

    # -- skinning
    def rigid(s, bone):
        """Every vertex follows one bone. Right for armour, horns, weapons, eyes."""
        s.w = ('rigid', [bone], 0)
        return s

    def skin(s, bones, power=4):
        """Smooth weights by distance to these bones. Higher power = tighter joints."""
        s.w = ('skin', list(bones), power)
        return s


def torn(R, seed, c0='#a89a90', c1='#fbf4ea', alpha=.62, n=5):
    """Smoke and dust as an anime draws them: thin torn ribbons that curl round one place, thick in the middle, gone at both ends. R: about how far they reach. No round balls: those look like cotton."""
    rnd = np.random.default_rng(seed + 11); k = np.linspace(0, 1, 11); v, f, col = [], [], []
    a0, a1 = (rgb(c)[:3] for c in (c0, c1))
    for i in range(n):
        turn, r, high = 2 * np.pi * i / n + rnd.uniform(-.4, .4), R * rnd.uniform(.5, .95), rnd.uniform(-.5, .6)
        a = turn + (1.5 + rnd.uniform(0, .9)) * k; q = r * (1.05 - .45 * k)
        mid = np.stack([q * np.cos(a), q * np.sin(a), R * (high + .55 * k ** 1.5 - .15)], 1)
        w = R * rnd.uniform(.2, .32) * np.sin(np.pi * np.clip(k, .02, .98)) ** .7; rag = 1 + .5 * rnd.uniform(-1, 1, (2, 11))
        up = np.stack([.35 * np.cos(a), .35 * np.sin(a), np.ones(11)], 1); o = sum(len(x) for x in v)
        v.append(np.concatenate([mid + up * (w * h)[:, None] for h in (-rag[0], 0 * k, rag[1])]))
        c = a0 + (a1 - a0) * np.clip(.5 + v[-1][:, 2:3] / (1.8 * R), 0, 1); fade = np.sin(np.pi * k) ** .8
        col.append(np.concatenate([c, (alpha * 1.25 * np.concatenate([.12 * fade, fade, .3 * fade]))[:, None].clip(0, .95)], 1))
        f += [(o + 11 * j + t, o + 11 * j + t + 1, o + 11 * j + t + 12, o + 11 * j + t + 11) for j in (0, 1) for t in range(10)]
    return Geo(np.concatenate(v), f, np.concatenate(col), mat='fx', sharp=180)


def _flip(n):
    return n[:-2] + '.R' if n.endswith('.L') else n[:-2] + '.L' if n.endswith('.R') else n


def _to_mesh(g, name='tmp'):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in g.v], [], g.f)
    a = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', g.col.astype(np.float32).ravel())
    b = me.attributes.new('P0', 'FLOAT_VECTOR', 'POINT')
    b.data.foreach_set('vector', g._p0().astype(np.float32).ravel())
    return me


def _from_mesh(me, like):
    v = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get('co', v)
    a = me.color_attributes.get('Color')
    col = None
    if a is not None and len(a.data) == len(me.vertices):
        col = np.empty(len(me.vertices) * 4, np.float32)
        a.data.foreach_get('color', col)
        col = col.reshape(-1, 4)
    g = Geo(v, [tuple(p.vertices) for p in me.polygons], col, like.mat, like.sharp)
    b = me.attributes.get('P0')
    if b is not None and len(b.data) == len(me.vertices):
        q = np.empty(len(me.vertices) * 3, np.float32)
        b.data.foreach_get('vector', q)
        g.p0 = q.reshape(-1, 3).astype(float)
    g.w, g.surf, g.art, g.grain = like.w, like.surf, like.art, like.grain
    return g


def _modify(g, kind, **kw):
    ob = bpy.data.objects.new('tmp', _to_mesh(g))
    bpy.context.collection.objects.link(ob)
    md = ob.modifiers.new('m', kind)
    for k, val in kw.items():
        setattr(md, k, val)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    out = _from_mesh(me, g)
    old = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(old)
    bpy.data.meshes.remove(me)
    g.v, g.f, g.col, g.p0 = out.v, out.f, out.col, out.p0
    return g


def spline(pts, res=6):
    """Catmull-Rom curve through the points, `res` samples a segment."""
    p = np.asarray(pts, float)
    if len(p) < 3 or res <= 1:
        t = np.linspace(0, len(p) - 1, (len(p) - 1) * max(res, 1) + 1)
        return np.stack([np.interp(t, range(len(p)), p[:, k]) for k in range(p.shape[1])], 1)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, res, endpoint=False):
            a, b, c, d = q[i - 1:i + 3]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                              + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def tube(path, r, sides=12, res=5, cap='round', up=(0, 0, 1), section=None, twist=0, sharp=60):
    """Sweep a cross-section along a smooth curve. The main tool for limbs, necks, tails, horns, blades.

    r: a number, one radius per control point, or one (side, up) pair per control point for an oval.
       A radius of 0 at an end makes a clean point.
    cap: 'round', 'flat' or 'none'. section: optional closed 2D outline [(side, up)...] of about unit size
    instead of a circle (a diamond gives a blade, a star gives a ridged horn). twist: degrees along the length.
    """
    path = np.asarray(path, float)
    rr = np.asarray(r, float)
    if rr.ndim == 0:
        rr = np.full(len(path), float(rr))
    if rr.ndim == 1:
        rr = np.stack([rr, rr], 1)
    p, rr = spline(path, res), np.maximum(spline(rr, res), 0)
    if section is None:
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        sec = np.stack([np.cos(a), np.sin(a)], 1)
    else:
        sec = np.asarray(section, float)
        if np.sum(sec[:, 0] * np.roll(sec[:, 1], -1) - np.roll(sec[:, 0], -1) * sec[:, 1]) < 0:
            sec = sec[::-1]
    k = len(sec)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    side = np.cross(t[0], np.asarray(up, float))
    if np.linalg.norm(side) < 1e-3:
        side = np.cross(t[0], (0, 1, 0) if abs(t[0][1]) < 0.9 else (1, 0, 0))
    side /= np.linalg.norm(side)
    rings, flat = [], []
    dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])

    def ring(c, sd, tt, rad, ang, z):
        flat.append(np.column_stack([sec * np.maximum(rad, 1e-4), np.full(k, z)]))
        u = np.cross(sd, tt)
        ca, sa = math.cos(ang), math.sin(ang)
        q = np.stack([sec[:, 0] * ca - sec[:, 1] * sa, sec[:, 0] * sa + sec[:, 1] * ca], 1)
        return c + np.outer(q[:, 0] * rad[0], sd) + np.outer(q[:, 1] * rad[1], u)

    n = len(p)
    for i in range(n):
        side = side - t[i] * side.dot(t[i])
        side /= np.linalg.norm(side) + 1e-12
        ang = math.radians(twist) * i / max(n - 1, 1)
        tip = max(rr[i]) < 1e-4
        if i == 0 and cap == 'round' and not tip:
            for h in (0.95, 0.75, 0.4):
                c = math.sqrt(1 - h * h)
                rings.append(ring(p[0] - t[0] * h * min(rr[0]), side, t[0], rr[0] * c, ang, -h * min(rr[0])))
        if tip:
            flat.append(np.array([[0, 0, dist[i]]]))
        rings.append(p[i][None] if tip else ring(p[i], side, t[i], rr[i], ang, dist[i]))
        if i == n - 1 and cap == 'round' and not tip:
            for h in (0.4, 0.75, 0.95):
                c = math.sqrt(1 - h * h)
                rings.append(ring(p[-1] + t[-1] * h * min(rr[-1]), side, t[-1], rr[-1] * c, ang,
                                  dist[-1] + h * min(rr[-1])))
    return _stitch(rings, cap != 'none', sharp, flat)


def _stitch(rings, close, sharp, flat=None):
    v, f, start = [], [], []
    for q in rings:
        start.append(len(v))
        v.extend(q)
    for i in range(len(rings) - 1):
        a, b, na, nb = start[i], start[i + 1], len(rings[i]), len(rings[i + 1])
        k = max(na, nb)
        if na == nb == 1:
            continue
        for j in range(k):
            j2 = (j + 1) % k
            if na == 1:
                f.append((a, b + j2, b + j))
            elif nb == 1:
                f.append((a + j, a + j2, b))
            else:
                f.append((a + j, a + j2, b + j2, b + j))
    if close:
        for i, rev in ((0, True), (len(rings) - 1, False)):
            k = len(rings[i])
            if k > 2:
                c = len(v)
                v.append(np.mean(rings[i], axis=0))
                for j in range(k):
                    q = (start[i] + j, start[i] + (j + 1) % k, c)
                    f.append(q[::-1] if rev else q)
    g = Geo(np.array(v), f, sharp=sharp)
    if flat is not None:
        q = [x for r in flat for x in r]
        if close:
            q += [np.mean(flat[i], axis=0) for i in (0, -1) if len(flat[i]) > 2]
        g.p0 = np.array(q)
    # Point the faces outwards whatever the sweep direction.
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[j]], g.v[q[j + 1]])) for q in f for j in range(1, len(q) - 1))
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def lathe(profile, seg=24, res=1, sharp=40):
    """Revolve [(radius, z), ...] about Z. res > 1 smooths the profile. Good for helmets, cups, bells, robes."""
    prof = spline(profile, res) if res > 1 else np.asarray(profile, float)
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    rings = [np.array([[0, 0, z]]) if r < 1e-5 else np.stack([r * np.cos(a), r * np.sin(a), np.full(seg, z)], 1)
             for r, z in prof]
    return _stitch(rings, True, sharp)


def ball(r=1.0, seg=20, rings=12, sharp=180):
    """Sphere; r may be (x, y, z) for an ellipsoid."""
    a = np.linspace(-np.pi / 2, np.pi / 2, rings + 1)
    g = lathe([(abs(math.cos(t)) if 0 < i < rings else 0, math.sin(t)) for i, t in enumerate(a)], seg, sharp=sharp)
    rx, ry, rz = (r, r, r) if np.isscalar(r) else r
    return g.scale(rx, ry, rz)


def block(size, taper=1.0, bevel=0.03, seg=2, shear=(0, 0), sharp=40):
    """Box centred on the origin. taper: scale of the top face, number or (x, y). shear moves the top."""
    sx, sy, sz = [q / 2 for q in ((size,) * 3 if np.isscalar(size) else size)]
    tx, ty = (taper, taper) if np.isscalar(taper) else taper
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz)]
    v += [(x * tx + shear[0], y * ty + shear[1], sz) for x, y, _ in v]
    g = Geo(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], sharp=sharp)
    return g.bevel(bevel, seg) if bevel else g


def plate(outline, thick=0.04, bulge=0.05, rings=4, res=1, sharp=50):
    """Domed armour plate. outline: [(x, z), ...] around the shape, in the XZ plane, front towards -Y.

    The outline must be 'star shaped' (every edge visible from the centroid): shields, pauldrons, scales,
    breastplates, leaves. For crescents and other concave shapes use `extrude`. res > 1 rounds the outline.
    """
    o = np.asarray(outline, float)
    if res > 1:
        o = spline(np.vstack([o, o[:1]]), res)[:-1]
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    c, k = o.mean(0), len(o)

    def layer(t, y):
        q = c + (o - c) * t
        return np.stack([q[:, 0], np.full(k, y), q[:, 1]], 1)
    rs = [np.array([[c[0], thick / 2, c[1]]]), layer(0.93, thick / 2), layer(1.0, 0)]
    for i in range(rings):
        t = 1 - (i + (0.35 if i == 0 else 0)) / rings
        t = min(t, 0.93)
        rs.append(layer(t, -thick / 2 - bulge * (1 - t ** 2)))
    rs.append(np.array([[c[0], -thick / 2 - bulge, c[1]]]))
    return _stitch(rs, False, sharp)


def extrude(outline, thick=0.05, bevel=0.012, res=1, sharp=30):
    """Flat slab from any outline [(x, z), ...], concave allowed. Centred on Y = 0, front towards -Y."""
    o = np.asarray(outline, float)
    if res > 1:
        o = spline(np.vstack([o, o[:1]]), res)[:-1]
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    k = len(o)
    v = [(x, -thick / 2, z) for x, z in o] + [(x, thick / 2, z) for x, z in o]
    f = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))]
    f += [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]
    g = Geo(v, f, sharp=sharp)
    return g.bevel(bevel, 1) if bevel else g


def leaf(length=1.0, width=0.25, thick=0.03, ridge=0.02, tip=0.65, curve=0.0, seg=8, sharp=30):
    """Feather, scale or blade: grows along +Z from the origin, front (-Y) with a centre ridge.
    tip: where along the length it is widest (0..1). curve bends the tip towards -Y (positive) or +Y."""
    t = np.linspace(0, 1, seg + 1)
    w = width / 2 * np.where(t < tip, 0.35 + 0.65 * np.sin(np.pi / 2 * t / tip),
                             np.maximum(np.cos(np.pi / 2 * (t - tip) / (1 - tip)), 0) ** 0.8)
    v, f = [], []
    for ti, wi in zip(t, w):
        y = -curve * length * ti * ti
        v += [(-wi, y, ti * length), (0, y - thick / 2 - ridge, ti * length), (wi, y, ti * length),
              (0, y + thick / 2, ti * length)]
    for i in range(seg):
        a, b = 4 * i, 4 * i + 4
        f += [(a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j) for j in range(4)]
    f += [(3, 2, 1, 0), tuple(4 * seg + j for j in range(4))]
    return Geo(v, f, sharp=sharp)


def crystal(r=0.1, h=0.5, sides=6, tip=0.35, base=0.75, seed=0):
    """Faceted gem or rock shard growing along +Z."""
    rs = np.random.RandomState(seed)
    j = lambda: 1 + rs.uniform(-0.15, 0.15, sides)
    a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = lambda q, z: np.stack([q * r * np.cos(a), q * r * np.sin(a), np.full(sides, z)], 1)
    return _stitch([ring(base * j(), 0), ring(j(), h * (1 - tip) * 0.6), ring(0.9 * j(), h * (1 - tip)),
                    np.array([[rs.uniform(-.2, .2) * r, rs.uniform(-.2, .2) * r, h]])], True, 5)


def ring(R=1.0, r=0.05, seg=32, sides=8, section=None, sharp=40):
    """Torus about Z. section: optional closed [(outward, up), ...] outline in metres instead of a circle."""
    if section is None:
        a = np.linspace(0, 2 * np.pi, sides, endpoint=False)
        section = np.stack([r * np.cos(a), r * np.sin(a)], 1)
    sec = np.asarray(section, float)
    k, v, f = len(sec), [], []
    for t in np.linspace(0, 2 * np.pi, seg, endpoint=False):
        v += [((R + x) * math.cos(t), (R + x) * math.sin(t), z) for x, z in sec]
    for i in range(seg):
        for j in range(k):
            a, b = i * k, ((i + 1) % seg) * k
            f.append((a + j, b + j, b + (j + 1) % k, a + (j + 1) % k))
    return Geo(v, f, sharp=sharp)


def loft(curves, res=1, cross=1, thick=0.0, closed=False, sharp=60):
    """Surface through several curves (each a list of points, same count). For capes, robes, sails."""
    c = np.array([spline(q, res) for q in curves])
    if closed:
        c = np.concatenate([c, c[:1]])
    if cross > 1:
        c = np.stack([spline(c[:, j], cross) for j in range(c.shape[1])], 1)
    if closed:
        c = c[:-1]
    n, k = c.shape[:2]
    f = [(i * k + j, i * k + j + 1, ((i + 1) % n) * k + j + 1, ((i + 1) % n) * k + j)
         for i in range(n if closed else n - 1) for j in range(k - 1)]
    g = Geo(c.reshape(-1, 3), f, sharp=sharp)
    return g.solidify(thick) if thick else g


def membrane(ribs, scallop=0.15, res=8, cross=5, thick=0.012, sag=0.0):
    """Bat-wing skin stretched between ribs (each a list of points from root to tip).
    scallop pulls the free edge in between ribs; sag pushes the skin along +Y between ribs."""
    out = None
    cs = [spline(r, 12) for r in ribs]

    def at(c, u):
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        return np.stack([np.interp(u * d[-1], d, c[:, j]) for j in range(3)], -1)
    rows = []
    for i in range(len(cs) - 1):
        for t in np.linspace(0, 1, cross, endpoint=False):
            s = math.sin(math.pi * t)
            u = np.linspace(0, 1, res + 1) * (1 - scallop * s)
            p = at(cs[i], u) * (1 - t) + at(cs[i + 1], u) * t
            p[:, 1] += sag * s * u
            rows.append(p)
    rows.append(at(cs[-1], np.linspace(0, 1, res + 1)))
    out = loft(rows, thick=thick, sharp=180)
    return out


def fuse(parts, voxel=0.04, smooth=6, tris=8000, sharp=180):
    """Melt overlapping parts into one organic skin (voxel union + smoothing), keeping their colours.
    This is what makes a torso, neck and limbs read as one body instead of a pile of balloons."""
    src = parts[0].copy()
    for p in parts[1:]:
        src = src + p
    g = Geo(src.v.copy(), list(src.f), src.col.copy(), parts[0].mat, sharp)
    g.surf, g.art = parts[0].surf, next((p.art for p in parts if p.art), None)
    g.grain = next((p.grain for p in parts if p.grain), None)
    _modify(g, 'REMESH', mode='VOXEL', voxel_size=voxel)
    if smooth:
        _modify(g, 'SMOOTH', factor=0.5, iterations=smooth)
    g.decimate(tris)
    kd = KDTree(len(src.v))
    for i, p in enumerate(src.v):
        kd.insert(p, i)
    kd.balance()
    g.col = np.ones((len(g.v), 4))
    for i, p in enumerate(g.v):
        near = kd.find_n(p, 5)
        w = np.array([1 / (d * d + 1e-6) for _, _, d in near])
        g.col[i] = (src.col[[j for _, j, _ in near]] * w[:, None]).sum(0) / w.sum()
    return g


def arc(r0, r1, a0, a1, seg=24, taper=True):
    """Flat crescent in the XZ plane about the origin, for slash effects. Angles in degrees from +X towards +Z.
    Alpha runs from 1 at the outer edge to 0 at the inner edge and at the tail (a0)."""
    v, f, col = [], [], []
    for i, a in enumerate(np.linspace(math.radians(a0), math.radians(a1), seg + 1)):
        t = i / seg
        w = math.sin(math.pi * min(t * 0.9 + 0.05, 1)) ** 0.7 if taper else 1
        ri = r1 - (r1 - r0) * w
        for q, al in ((ri, 0.0), ((ri + r1) / 2, 0.55), (r1, 1.0)):
            v.append((q * math.cos(a), 0, q * math.sin(a)))
            col.append((1, 1, 1, al * min(1, 0.15 + t)))
    for i in range(seg):
        for j in range(2):
            a = i * 3 + j
            f.append((a, a + 3, a + 4, a + 1))
    return Geo(v, f, col, mat='fx')


# ---------------------------------------------------------------- materials

MATS = {  # name: (metallic, roughness)
    'skin': (0.0, 0.75), 'cloth': (0.0, 0.95), 'stone': (0.0, 0.9), 'bone': (0.0, 0.55),
    'metal': (0.9, 0.3), 'gem': (0.1, 0.1), 'face': (0.0, 0.8), 'hair': (0.0, 0.5),
}


def _material(name):
    """'skin' etc. from MATS, 'glow:#hex' (lit from inside, bloom colour) or 'fx' / 'fx:#hex' (see-through energy)."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ca = nt.nodes.new('ShaderNodeVertexColor')
    ca.layer_name = 'Color'
    nt.links.new(ca.outputs['Color'], b.inputs['Base Color'])
    kind, _, hx = name.partition(':')
    m.use_backface_culling = False
    if kind == 'glow' or kind == 'fx':
        c = rgb(hx or '#ffffff')
        b.inputs['Emission Color'].default_value = (*c, 1)
        b.inputs['Emission Strength'].default_value = 1.0 if kind == 'glow' else 0.6
        b.inputs['Roughness'].default_value = 0.6
        if kind == 'fx':
            nt.links.new(ca.outputs['Alpha'], b.inputs['Alpha'])
            m.surface_render_method = 'BLENDED'
    else:
        b.inputs['Metallic'].default_value, b.inputs['Roughness'].default_value = MATS[kind]
    return m


# ---------------------------------------------------------------- baked surfaces

@contextlib.contextmanager
def _slot(n=2):
    """At most n heavy jobs on this machine at once, however many monsters are being built."""
    fs = [open(os.path.join(tempfile.gettempdir(), f'forge_slot{i}'), 'w') for i in range(n)]
    got = None
    while got is None:
        for f in fs:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                got = f
                break
            except BlockingIOError:
                pass
        else:
            time.sleep(0.3)
    try:
        yield
    finally:
        for f in fs:
            f.close()


class _X:
    """A shader socket with arithmetic, so that the patterns below read like formulas."""

    def __init__(s, nt, o):
        s.nt, s.o = nt, o

    def op(s, kind, *a, clamp=False):
        n = s.nt.nodes.new('ShaderNodeMath')
        n.operation, n.use_clamp = kind, clamp
        for i, q in enumerate((s,) + a):
            if isinstance(q, _X):
                s.nt.links.new(q.o, n.inputs[i])
            else:
                n.inputs[i].default_value = q
        return _X(s.nt, n.outputs[0])

    __add__ = __radd__ = lambda s, b: s.op('ADD', b)
    __mul__ = __rmul__ = lambda s, b: s.op('MULTIPLY', b)
    __sub__ = lambda s, b: s.op('SUBTRACT', b)
    __rsub__ = lambda s, b: s.op('MULTIPLY', -1.0).op('ADD', b)
    sin = lambda s: s.op('SINE')
    abs = lambda s: s.op('ABSOLUTE')
    frac = lambda s: s.op('FRACT')
    max = lambda s, b: s.op('MAXIMUM', b)
    min = lambda s, b: s.op('MINIMUM', b)

    def step(s, lo, hi):
        """Smooth 0 -> 1 between lo and hi (1 -> 0 when lo > hi)."""
        n = s.nt.nodes.new('ShaderNodeMapRange')
        n.interpolation_type = 'SMOOTHSTEP'
        s.nt.links.new(s.o, n.inputs['Value'])
        n.inputs['From Min'].default_value, n.inputs['From Max'].default_value = lo, hi
        return _X(s.nt, n.outputs['Result'])


class _Pat:
    """Pattern sources on a part's own coordinates, in metres."""

    def __init__(s, nt, size):
        s.nt = nt
        a = nt.nodes.new('ShaderNodeAttribute')
        a.attribute_name = 'P0'
        v = nt.nodes.new('ShaderNodeVectorMath')
        v.operation = 'SCALE'
        nt.links.new(a.outputs['Vector'], v.inputs[0])
        v.inputs['Scale'].default_value = 1 / size
        s.p = v.outputs[0]
        x = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(s.p, x.inputs[0])
        s.x, s.y, s.z = (_X(nt, o) for o in x.outputs)

    def vec(s, stretch, wobble=0.0, wscale=3.0):
        m = s.nt.nodes.new('ShaderNodeVectorMath')
        m.operation = 'MULTIPLY'
        s.nt.links.new(s.p, m.inputs[0])
        m.inputs[1].default_value = stretch
        if not wobble:
            return m.outputs[0]
        n = s.nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = wscale
        s.nt.links.new(s.p, n.inputs['Vector'])
        a = s.nt.nodes.new('ShaderNodeVectorMath')
        a.operation = 'MULTIPLY_ADD'
        s.nt.links.new(n.outputs['Color'], a.inputs[0])
        a.inputs[1].default_value = (wobble,) * 3
        s.nt.links.new(m.outputs[0], a.inputs[2])
        return a.outputs[0]

    def noise(s, scale, detail=3.0, stretch=(1, 1, 1), rough=0.55):
        n = s.nt.nodes.new('ShaderNodeTexNoise')
        s.nt.links.new(s.vec(stretch), n.inputs['Vector'])
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, detail
        n.inputs['Roughness'].default_value = rough
        return _X(s.nt, n.outputs[0])

    def cells(s, scale, feature='F1', stretch=(1, 1, 1), wobble=0.0, wscale=3.0):
        """-> (distance, random tone per cell)"""
        n = s.nt.nodes.new('ShaderNodeTexVoronoi')
        n.feature = feature
        s.nt.links.new(s.vec(stretch, wobble, wscale), n.inputs['Vector'])
        n.inputs['Scale'].default_value = scale
        r = None
        if feature != 'DISTANCE_TO_EDGE':
            q = s.nt.nodes.new('ShaderNodeSeparateColor')
            s.nt.links.new(n.outputs['Color'], q.inputs[0])
            r = _X(s.nt, q.outputs[0])
        return _X(s.nt, n.outputs['Distance']), r


# Each surface returns (relief 0..1, brightness about 1, relief in metres). The look is clean: broad smooth
# forms, even colour, and a few deliberate lines. No grain, pores, scratches or pits; detail belongs in the design.

def _scales(p):
    e, _ = p.cells(12, 'DISTANCE_TO_EDGE', (1, 1, .72))
    d, r = p.cells(12, 'F1', (1, 1, .72))
    dome = e.step(0, .22)
    return dome * (1.2 - d * .7), .68 + dome * .3 + r * .1, .014


def _hide(p):
    big, _ = p.cells(4, 'DISTANCE_TO_EDGE', (1, 1, 1.8), wobble=.12)
    return big.step(0, .12), .9 + big.step(0, .12) * .1, .004


def _feather(p):
    ax = p.x.abs()
    barbs = ((p.z - ax * 1.1) * 120).sin() * .5 + .5
    shaft = ax.step(.012, .005)
    return barbs * .35 + shaft * 1.4, .92 + barbs * .07 + shaft * .28, .003


def _growth(p):
    ring = ((p.z * 70).sin() * .5 + .5).step(.05, .8)
    return ring, .84 + ring * .16, .005


def _rock(p):
    c, r = p.cells(2.2, 'DISTANCE_TO_EDGE', wobble=.12, wscale=3)
    line, n = c.step(.004, .03), p.noise(2.2, 2)
    return line + n * .3, .6 + line * .26 + n * .22, .012


def _cracked(p):
    c, _ = p.cells(5, 'DISTANCE_TO_EDGE', wobble=.08, wscale=4)
    line = c.step(.004, .06)
    return line, .52 + line * .46, .014


def _metal(p):
    n = p.noise(2.5, 1)
    return n * .1, .9 + n * .18, .001


def _engraved(p):
    d, _ = p.cells(5.5, 'SMOOTH_F1', wobble=.04)
    line = ((d * 4.2).frac() - .5).abs().step(.05, .1)
    return line, .62 + line * .36, .005


def _weave(p):
    fold = p.noise(3, 1, (1.6, 1.6, .25))
    return fold, .82 + fold * .3, .006


def _leather(p):
    c, _ = p.cells(4, 'DISTANCE_TO_EDGE', wobble=.12)
    line = c.step(0, .06)
    return line, .86 + line * .12, .003


def _membrane(p):
    a, _ = p.cells(3.2, 'DISTANCE_TO_EDGE', wobble=.15, wscale=3)
    v, n = a.step(.03, .006), p.noise(3, 1)
    return v, .88 + n * .24 - v * .2, .006


def _gem(p):
    d, r = p.cells(9, 'F1', (1, 1, .4))
    return r * .4, .82 + r * .3, .004


def _hair(p):
    s = p.noise(1, 2, (150, 1, 1.4)) * .65 + p.noise(1, 1, (420, 1, 2.5)) * .35     # fine strands along the lock
    return s, .74 + s * .52, .004


def _smooth(p):
    n = p.noise(3, 1)
    return n * .1, .94 + n * .12, .001


SURFACES = dict(scales=_scales, hide=_hide, feather=_feather, growth=_growth, rock=_rock, cracked=_cracked,
                metal=_metal, engraved=_engraved, weave=_weave, leather=_leather, membrane=_membrane, gem=_gem,
                hair=_hair, smooth=_smooth)
DEFAULT_SURFACE = {'skin': 'hide', 'cloth': 'weave', 'stone': 'rock', 'bone': 'growth', 'metal': 'metal', 'gem': 'gem', 'face': 'smooth', 'hair': 'hair'}


CALM = dict(scales=(.45, .5), engraved=(.7, .6), feather=(.3, .35), membrane=(.5, .45), growth=(.3, .35), cracked=(.5, .4), hair=(.8, .6))


def _bake_material(mat, surf, tint, relief):
    """A material that only exists while baking: the painted colour, and a soft trace of the pattern where the pattern is the
    design (scales, feathers, engraving). Everything else stays perfectly smooth: no grime in creases, no worn edges, no bumps.
    Light and shade come from the renderer, not from the paint."""
    m = bpy.data.materials.new('bake')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out, em, ca = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeVertexColor')
    ca.layer_name = 'Color'
    img, d = N('ShaderNodeTexImage'), N('ShaderNodeBsdfDiffuse')
    nt.nodes.active = img
    L(ca.outputs['Color'], em.inputs['Color'])
    L(em.outputs[0], out.inputs['Surface'])
    if mat.startswith('glow') or surf[0] not in CALM:
        return m, img, out, em, d
    name, size, depth = surf
    h, tone, amp = SURFACES[name](_Pat(nt, size))
    kt, kh = CALM[name]
    x = N('ShaderNodeVectorMath')
    x.operation = 'MULTIPLY'
    L(ca.outputs['Color'], x.inputs[0])
    L((tone * kt + (1 - kt)).o, x.inputs[1])
    L(x.outputs[0], em.inputs['Color'])
    bump = N('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 1
    bump.inputs['Distance'].default_value = amp * depth * size ** .5 * relief * kh
    L(h.o, bump.inputs['Height'])
    L(bump.outputs[0], d.inputs['Normal'])
    return m, img, out, em, d


# ---------------------------------------------------------------- monster

def both(name, x=0, y=0, z=0, **kw):
    """The same pose on both sides of the body: both('arm', x=-60) sets arm.L and arm.R as mirror images."""
    l, r = dict(kw), dict(kw)
    l['rot'], r['rot'] = (x, y, z), (x, -y, -z)
    if 'loc' in kw:
        r['loc'] = (-kw['loc'][0], kw['loc'][1], kw['loc'][2])
    return {name + '.L': l, name + '.R': r}


def soften(g, amount=1.0, limit=28):
    """Round every hard edge of a part: a wide bevel, then the rest melts where two faces still meet at an angle.
    Plates keep their outline and place, but light runs over their rims instead of breaking there."""
    d = g.v - g.v.mean(0)
    ax = np.linalg.eigh(d.T @ d)[1]
    size = np.sort(np.ptp(d @ ax, axis=0))
    if size[1] < 1e-5:
        return g
    g.bevel(amount * min(max(size[0], .12 * size[1]) * .30, .16 * size[1]), 2, limit)
    E = {}
    N = []
    for i, q in enumerate(g.f):
        n = np.zeros(3)
        for k in range(len(q)):
            E.setdefault((min(q[k - 1], q[k]), max(q[k - 1], q[k])), []).append(i)
            n += np.cross(g.v[q[k - 1]], g.v[q[k]])
        N.append(n / (np.linalg.norm(n) + 1e-12))
    N, e = np.array(N), np.array(list(E))
    hot = np.zeros(len(g.v))
    cl = math.cos(math.radians(14))
    for (i, j), fs in E.items():
        if len(fs) == 2 and N[fs[0]] @ N[fs[1]] < cl:
            hot[[i, j]] = 1
    open_ = [k for k, fs in E.items() if len(fs) == 1]  # the rim of an open sheet stays where it is
    n = np.zeros(len(g.v))
    np.add.at(n, e.ravel(), 1)
    near = hot.copy()
    np.maximum.at(near, e[:, 0], .5 * hot[e[:, 1]])
    np.maximum.at(near, e[:, 1], .5 * hot[e[:, 0]])
    for k in open_:
        near[list(k)] = 0
    for _ in range(int(round(6 * amount))):
        m = np.zeros_like(g.v)
        np.add.at(m, e[:, 0], g.v[e[:, 1]])
        np.add.at(m, e[:, 1], g.v[e[:, 0]])
        g.v += (m / np.maximum(n, 1)[:, None] - g.v) * (.5 * near)[:, None]
    g.sharp = 180
    return g


class Monster:
    def __init__(s, slug, name, **info):
        """info goes to the json beside the model: attribute, type, level, atk, defense, lore, accent..."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = bpy.context.scene
        sc.render.fps = FPS
        s.slug, s.name, s.info = slug, name, info
        s.bones, s.parts, s.clips, s._stance, s._ik = {}, [], {}, {}, {}
        s.arm, s._art = None, {}

    # -- skeleton
    def bone(s, name, head, tail, parent=None):
        """Bones for smooth parts should run along the limb. Side bones end in .L (x > 0); see mirror_bones."""
        s.bones[name] = (np.asarray(head, float), np.asarray(tail, float), parent)
        return name

    def chain(s, prefix, pts, parent=None, side=''):
        """A row of bones through the points: prefix1, prefix2... (plus '.L' if side='.L'). Returns the names."""
        out = []
        for i in range(len(pts) - 1):
            parent = s.bone(f'{prefix}{i + 1}{side}', pts[i], pts[i + 1], parent)
            out.append(parent)
        return out

    def mirror_bones(s):
        """Create the .R twin of every .L bone. Call after all .L bones are defined."""
        for n, (h, t, p) in list(s.bones.items()):
            if n.endswith('.L'):
                f = np.array([-1, 1, 1])
                s.bones[_flip(n)] = (h * f, t * f, _flip(p) if p else None)

    # -- parts
    def add(s, geo, bone=None, bones=None, power=4, mirror=False, fx=False):
        """Attach a part: bone='head' for rigid, bones=[...] for smooth skinning. mirror adds the .R twin.
        fx parts (effects) go in their own mesh, without outline, and should follow a bone named fx_*."""
        g = geo.copy()
        if bone:
            g.rigid(bone)
        elif bones:
            g.skin(bones, power)
        if not g.w:
            raise ValueError('part has no bone: pass bone= or bones=')
        for n in g.w[1]:
            if n not in s.bones:
                raise KeyError(f'unknown bone {n!r}')
        g.fx = fx or g.mat.split(':')[0] == 'fx'
        s.parts.append(g)
        if mirror:
            h = g.mirrored()
            h.fx = g.fx
            s.parts.append(h)
        return g

    def _weights(s, g):
        kind, names, power = g.w
        if kind == 'rigid':
            return {names[0]: np.ones(len(g.v))}
        d = []
        for n in names:
            a, b, _ = s.bones[n]
            ab = b - a
            t = np.clip(((g.v - a) @ ab) / (ab @ ab + 1e-12), 0, 1)
            d.append(np.linalg.norm(g.v - (a + t[:, None] * ab), axis=1))
        d = np.array(d) + 1e-4
        w = (d.min(0) / d) ** power
        if len(names) > 4:
            cut = np.sort(w, axis=0)[-4]
            w = np.where(w >= cut, w, 0)
        w = np.where(w < 0.02, 0, w)
        w /= w.sum(0)
        return {n: w[i] for i, n in enumerate(names)}

    # -- animation
    def stance(s, pose):
        """The ready pose, shared by every clip. Same format as one frame of keys in clip()."""
        s._stance = _norm(pose)

    def ik(s, name, bones, follow=None, at=None):
        """Pin the end of a limb. bones = (upper, lower, end), each the parent of the next.
        Without follow: a planted foot. It stays where the stance puts it, flat, however the hips move.
        With follow='weapon', at=(x, y, z): a hand that holds that point (rest position) of another bone,
        for two-handed weapons. The followed bone must not be a child of this limb.
        The knee or elbow bends the way the stance bends it, so give the stance a slight bend."""
        s._ik[name] = (tuple(bones), follow, at)

    def clip(s, name, length, keys, wave=(), fx=(), ik=None, loop=False, **events):
        """Animate. 30 frames a second. Clips start and end in the stance, so they always join up.

        keys: {frame: {bone: (x, y, z) or dict(rot=(x, y, z), loc=(x, y, z), scale=n or (x, y, z))}}
          rot is in degrees, added on top of the stance, about the monster's own axes (see README);
          loc is an offset in metres on the same axes; scale axes are the bone's own (y = along the bone).
          A bone is only keyed on the frames where you name it, and moves smoothly between them.
        wave: list of dict(bones=[...], axis='x', amp=8, cycles=1, lag=0.12) - a sine travelling down the bones.
        fx: list of dict(bone='fx_x', start=, peak=, end=, hold=peak, scale=1) - grow from nothing and vanish.
        ik: {ik name: {frame: value}}. value is an offset (x, y, z) of the pinned point in metres, to take a step,
          or a number 0..1 to let go (0 = follow the keys, as in a leap) and take hold again (1).
        events: extra times (in frames) for the game, e.g. hit=24 or guard=(10, 34).
        """
        s.clips[name] = dict(length=length, keys={int(f): _norm(p) for f, p in keys.items()},
                             wave=list(wave), fx=list(fx), ik=ik or {}, loop=loop, events=events)

    def _tracks(s, c):
        """-> {bone: {frame: (rot, loc, scale)}} with the stance at both ends."""
        L, out = c['length'], {}
        for b in s.bones:
            hide = b.startswith('fx')
            st = s._stance.get(b, {})
            rest = ((0, 0, 0), (0, 0, 0), HIDDEN if hide else st.get('scale', 1))
            t = {0: rest, L: rest}
            for f, pose in c['keys'].items():
                if b in pose:
                    if not 0 <= f <= L:
                        raise ValueError(f'frame {f} is outside the clip')
                    k = pose[b]
                    t[f] = (k.get('rot', (0, 0, 0)), k.get('loc', (0, 0, 0)), k.get('scale', rest[2]))
            for e in c['fx']:
                if e['bone'] == b:
                    pk = e['peak']
                    base = {f: v for f, v in t.items() if f not in (0, L)}
                    grab = lambda f: base.get(f, ((0, 0, 0), (0, 0, 0), 0))
                    big = e.get('scale', 1)
                    for f, sc in ((e['start'], HIDDEN), (pk, big), (e.get('hold', pk), big), (e['end'], HIDDEN)):
                        t[f] = (*grab(f)[:2], sc)
            out[b] = t
        for w in c['wave']:
            ax = 'xyz'.index(w.get('axis', 'x'))
            for i, b in enumerate(w['bones']):
                t, fr = out[b], sorted(out[b])
                step = max(2, min(5, L // (max(1, math.ceil(w.get('cycles', 1))) * 8)))
                new = {}
                for f in sorted(set(fr) | set(range(0, L + 1, step))):
                    rot = np.array([np.interp(f, fr, [t[q][0][k] for q in fr]) for k in range(3)], float)
                    loc = tuple(np.interp(f, fr, [t[q][1][k] for q in fr]) for k in range(3))
                    env = 1 if c['loop'] else math.sin(math.pi * f / L)
                    rot[ax] += env * w.get('amp', 8) * math.sin(
                        2 * math.pi * (w.get('cycles', 1) * f / L - w.get('lag', 0.12) * i + w.get('phase', 0)))
                    new[f] = (tuple(rot), loc, t[f][2] if f in t else t[fr[0]][2])
                out[b] = new
        return out

    def _basis(s, b, key):
        """Model-axis pose -> Blender's bone-local loc, quat, scale."""
        rot, loc, sc = key
        st = s._stance.get(b, {})
        B = s.arm.data.bones[b].matrix_local.to_quaternion()
        q = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
        qt = B.inverted() @ q(rot) @ q(st.get('rot', (0, 0, 0))) @ B
        lo = B.inverted() @ (Vector(loc) + Vector(st.get('loc', (0, 0, 0))))
        return lo, qt, Vector((sc,) * 3 if np.isscalar(sc) else sc)

    # -- output
    def _textures(s, body, size, tint, relief):
        """Unwrap the body and bake colour and normal maps with Cycles."""
        import addon_utils
        addon_utils.enable('cycles')
        clock = [time.time()]

        def lap(what):
            print(f'  {what} {time.time() - clock[0]:.1f} s')
            clock[0] = time.time()
        sc, me = bpy.context.scene, body.data
        body.modifiers['rig'].show_render = body.modifiers['rig'].show_viewport = False
        bpy.ops.object.select_all(action='DESELECT')
        body.select_set(True)
        bpy.context.view_layer.objects.active = body
        me.uv_layers.new(name='UVMap')
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=1.5 / size, area_weight=0.0,
                                 correct_aspect=False, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode='OBJECT')
        lap('unwrap')
        real = [m for m in me.materials]
        col = bpy.data.images.new(s.slug + '_color', size, size)
        nor = bpy.data.images.new(s.slug + '_normal', size, size)
        nor.colorspace_settings.name = 'Non-Color'
        tmp = []
        for i, m in enumerate(real):
            q = m.name.split('|')
            tmp.append(_bake_material(q[0], (q[1], float(q[2]), float(q[3])) if len(q) > 1 else None, tint, relief))
            me.materials[i] = tmp[-1][0]
        sc.render.engine = 'CYCLES'
        sc.cycles.device, sc.cycles.use_denoising, sc.cycles.use_adaptive_sampling = 'CPU', False, False
        bk = sc.render.bake
        bk.margin, bk.margin_type, bk.use_clear = max(2, size // 512), 'EXTEND', True
        for im, kind, n in ((col, 'EMIT', 2), (nor, 'NORMAL', 1)):
            for m, node, out, em, d in tmp:
                node.image = im
                m.node_tree.links.new((em if kind == 'EMIT' else d).outputs[0], out.inputs['Surface'])
            sc.cycles.samples = n
            bpy.ops.object.bake(type=kind)
            im.pack()
            lap('bake ' + kind.lower())
        if s._art:
            s._brush(body, size, col, nor, tmp, lap)
        # Back to one material for each kind, all sharing the two maps.
        kinds = []
        for m in real:
            k = m.name.split('|')[0]
            if k not in kinds:
                kinds.append(k)
        idx = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get('material_index', idx)
        remap = np.array([kinds.index(m.name.split('|')[0]) for m in real])
        me.materials.clear()
        for k in kinds:
            m = _material(k)
            nt = m.node_tree
            b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
            nt.nodes.remove(next(n for n in nt.nodes if n.type == 'VERTEX_COLOR'))
            t = nt.nodes.new('ShaderNodeTexImage')
            t.image, t.name = col, 'color'
            nt.links.new(t.outputs[0], b.inputs['Base Color'])
            if k.startswith('glow'):
                nt.links.new(t.outputs[0], b.inputs['Emission Color'])
            else:
                nm, t2 = nt.nodes.new('ShaderNodeNormalMap'), nt.nodes.new('ShaderNodeTexImage')
                t2.image = nor
                nt.links.new(t2.outputs[0], nm.inputs['Color'])
                nt.links.new(nm.outputs[0], b.inputs['Normal'])
            me.materials.append(m)
        me.polygons.foreach_set('material_index', remap[idx].astype(np.int32))
        for m, *_ in tmp:
            bpy.data.materials.remove(m)
        body.modifiers['rig'].show_render = body.modifiers['rig'].show_viewport = True

    def _brush(s, body, size, col, nor, tmp, lap):
        """Bakes where every pixel lies on the monster, lets the parts' own painters work there, and puts the result back."""
        import brush
        got = {}
        for key in ('ident', 'own', 'world', 'facing'):
            im = bpy.data.images.new('brush_' + key, size, size, float_buffer=True, is_data=True)
            for m, node, out, em, d in tmp:
                nt = m.node_tree
                N, L = nt.nodes.new, nt.links.new
                node.image = im
                if key == 'ident':
                    c = N('ShaderNodeCombineXYZ')
                    for q, name in enumerate(('PID', 'OCC')):
                        a = N('ShaderNodeAttribute')
                        a.attribute_name = name
                        L(a.outputs['Fac'], c.inputs[q])
                    o = c.outputs[0]
                elif key == 'own':
                    a = N('ShaderNodeAttribute')
                    a.attribute_name = 'P0'
                    o = a.outputs['Vector']
                else:
                    g = N('ShaderNodeNewGeometry')
                    o = g.outputs['Position' if key == 'world' else 'Normal']
                    if key == 'facing':
                        a = N('ShaderNodeVectorMath')
                        a.operation = 'MULTIPLY_ADD'
                        a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5)
                        L(o, a.inputs[0])
                        o = a.outputs[0]
                L(o, em.inputs['Color'])
                L(em.outputs[0], out.inputs['Surface'])
            bpy.context.scene.cycles.samples = 1
            bpy.ops.object.bake(type='EMIT')
            got[key] = np.empty(size * size * 4, np.float32)
            im.pixels.foreach_get(got[key])
            got[key] = got[key].reshape(-1, 4)
            bpy.data.images.remove(im)
        pic = []
        for im in (col, nor):
            a = np.empty(size * size * 4, np.float32)
            im.pixels.foreach_get(a)
            pic.append(a.reshape(-1, 4))
        brush.apply(s._art, size, *pic, got['ident'], got['own'], got['world'], got['facing'])
        for im, a in zip((col, nor), pic):
            im.pixels.foreach_set(a.ravel())
            im.update()
            im.pack()
        lap('brush')

    def finish(s, ao=0.55, ao_tint='#3a2a55', ao_dist=0.5, card=None, out=None, texture=2048, relief=1.0, soft=0):
        """Build the mesh and rig, bake shading into the colours, write .blend, .glb, .json and the card art.
        card: dict(clip, frame, yaw, pitch, zoom, shift=(x, y), fov) - which moment to paint for the card."""
        for a in sys.argv:
            if a.startswith('--soft='):
                soft = float(a.split('=')[1])
            if a.startswith('--out='):
                out = a.split('=')[1]
        t = [p for p in s.parts]
        if soft:  # rounder: every hard part but effects and cut stones
            for p in t:
                if not p.fx and p.mat.split(':')[0] in ('metal', 'bone', 'skin', 'stone', 'glow') and p.sharp < 180:
                    soften(p, soft)
        s._make_armature()
        body = s._make_object(s.slug + '_body', [p for p in t if not p.fx])
        fx = s._make_object(s.slug + '_fx', [p for p in t if p.fx]) if any(p.fx for p in t) else None
        if ao:
            t0 = time.time()
            _bake_ao(body, ao, ao_tint, ao_dist)
            print(f'  shading {time.time() - t0:.1f} s')
        for a in sys.argv:
            if a.startswith('--texture='):
                texture = int(a.split('=')[1])
        if texture and '--draft' not in sys.argv:
            if fx:
                fx.hide_render = True  # at rest the effects lie around the body and would shade it
            with _slot():
                s._textures(body, texture, ao_tint, relief)
            if fx:
                fx.hide_render = False
        else:
            for i, m in enumerate(body.data.materials):
                if '|' in m.name:
                    body.data.materials[i] = _material(m.name.split('|')[0])
        for o in (body, fx):
            for name in ('P0', 'PID', 'OCC') if o else ():
                if name in o.data.attributes:
                    o.data.attributes.remove(o.data.attributes[name])
        s._make_actions()
        d = out or os.path.join(ROOT, 'assets', 'monsters', s.slug)
        os.makedirs(d, exist_ok=True)
        base = os.path.join(d, s.slug)
        info = s._report(body, fx)
        with open(base + '.json', 'w') as h:
            json.dump(info, h, indent=2)
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=base + '.blend', compress=True)
        bpy.ops.export_scene.gltf(
            filepath=base + '.glb', export_format='GLB', export_animations=True,
            export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_rest_position_armature=False,
            export_optimize_animation_size=True, export_vertex_color='MATERIAL', export_attributes=True, export_yup=True, export_skins=True,
            export_influence_nb=4, export_image_format='JPEG', export_image_quality=88, export_jpeg_quality=88, export_morph=False, export_cameras=False, export_lights=False)
        if card is not None and not {'--nocard', '--draft'} & set(sys.argv):
            with _slot():
                _card(s, body, fx, base + '_art.png', **card)
        print(json.dumps({k: info[k] for k in ('slug', 'tris', 'bones', 'size', 'clips')}))
        for w in info.pop('_warn'):
            print('WARNING', w)
        print('glb KB', os.path.getsize(base + '.glb') // 1024)

    def _make_armature(s):
        ad = bpy.data.armatures.new(s.slug + '_rig')
        s.arm = bpy.data.objects.new(s.slug + '_rig', ad)
        bpy.context.collection.objects.link(s.arm)
        bpy.context.view_layer.objects.active = s.arm
        bpy.ops.object.mode_set(mode='EDIT')
        for n, (h, t, p) in s.bones.items():
            e = ad.edit_bones.new(n)
            e.head, e.tail = h, t
            if (e.tail - e.head).length < 1e-3:
                raise ValueError(f'bone {n} has no length')
        for n, (h, t, p) in s.bones.items():
            if p:
                ad.edit_bones[n].parent = ad.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        for pb in s.arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'

    def _make_object(s, name, parts):
        obs = []
        for i, g in enumerate(parts):
            own = (0, (i * 0.6180339) % 1 * 7, 0)
            g.p0 = g._p0() + own  # so that no two parts share a pattern
            me = _to_mesh(g, f'{name}{i}')
            if g.art and not g.fx:
                s._art[i + 1] = (g.art, own)
                me.attributes.new('PID', 'FLOAT', 'POINT').data.foreach_set('value', np.full(len(g.v), i + 1, np.float32))
            if not g.fx:  # tools/paint.mjs reads it: 0 nothing said, 1.. a tile, + 32 without its grain, 31 plain (also: painted with the brush)
                me.attributes.new('_TILE', 'FLOAT', 'POINT').data.foreach_set('value', np.full(len(g.v), (g.grain or (31 if g.art else 0)) / 64, np.float32))
            mt = _material(g.mat)
            if not g.fx and not g.mat.startswith('glow'):
                # One slot for each material and surface; they are merged again after baking.
                sf = g.surf or (DEFAULT_SURFACE[g.mat], 1.0, 1.0)
                key = f'{g.mat}|{sf[0]}|{sf[1]:g}|{sf[2]:g}'
                if key not in bpy.data.materials:
                    mt.copy().name = key
                mt = bpy.data.materials[key]
            me.materials.append(mt)
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
            sharp = g.sharp if g.mat.split(':')[0] in ('gem', 'stone', 'fx') else max(g.sharp, 55)  # soft shading on living parts and armour
            if sharp < 180:
                me.set_sharp_from_angle(angle=math.radians(sharp))
            ob = bpy.data.objects.new(f'{name}{i}', me)
            bpy.context.collection.objects.link(ob)
            for bn, w in s._weights(g).items():
                vg = ob.vertex_groups.new(name=bn)
                for val in np.unique(np.round(w, 3)):
                    if val > 0:
                        vg.add([int(q) for q in np.nonzero(np.round(w, 3) == val)[0]], float(val), 'REPLACE')
            obs.append(ob)
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        ob.name = ob.data.name = name
        ob.data.color_attributes.active_color_index = 0
        ob.data.color_attributes.render_color_index = 0
        ob.parent = s.arm
        ob.modifiers.new('rig', 'ARMATURE').object = s.arm
        return ob

    def _solve(s, act, L, names, follow, at, keys):
        """Two-bone IK, written as a key every second frame."""
        pbs = [s.arm.pose.bones[n] for n in names]
        rest = [b.bone.matrix_local for b in pbs]
        par = pbs[0].parent
        if pbs[1].parent != pbs[0] or pbs[2].parent != pbs[1] or par is None:
            raise ValueError(f'ik bones {names} must be a parent chain')
        off = {f: v for f, v in keys.items() if not np.isscalar(v)}
        hold = {f: v for f, v in keys.items() if np.isscalar(v)}
        for t, zero in ((off, (0, 0, 0)), (hold, 1)):
            t.setdefault(0, zero)
            t.setdefault(L, zero)
        fo, fh = sorted(off), sorted(hold)
        ease = lambda f, fr, val: np.interp(f, fr, val) if len(fr) < 2 else _ease(f, fr, val)
        sc, poses = bpy.context.scene, {}
        # A planted foot stands where the stance puts it. Every clip ends in the stance (an entrance may begin lying down or in the air), only `defeat` begins in it and ends on the floor.
        sc.frame_set(0 if act.name.startswith('defeat') else L)
        foot0 = pbs[2].matrix.copy()
        for f in sorted(set(range(0, L + 1, 2)) | {L}):
            sc.frame_set(f)
            m = [b.matrix.copy() for b in pbs]
            base = par.matrix @ par.bone.matrix_local.inverted()
            P, K, E = m[0].translation, m[1].translation, m[2].translation
            o = Vector([ease(f, fo, [off[q][k] for q in fo]) for k in range(3)])
            w = float(ease(f, fh, [hold[q] for q in fh]))
            if follow:
                fb = s.arm.pose.bones[follow]
                T = fb.matrix @ fb.bone.matrix_local.inverted() @ Vector(at) + o
            else:
                T = foot0.translation + o
            T = E.lerp(T, w)
            a, b = (K - P).length, (E - K).length
            d = T - P
            D = min(max(d.length, abs(a - b) + 1e-4), (a + b) * 0.9995)
            u = d.normalized()
            pole = (K - P) - (E - P) * ((K - P).dot(E - P) / max((E - P).length_squared, 1e-9))
            if pole.length < 1e-4:
                pole = Vector((0, -1 if not follow else 1, 0))
            pole = pole - u * pole.dot(u)
            pole.normalize()
            x = (a * a + D * D - b * b) / (2 * D)
            K2 = P + u * x + pole * math.sqrt(max(a * a - x * x, 0))
            E2 = P + u * D
            r0 = (K - P).rotation_difference(K2 - P)
            r1 = (E - K).rotation_difference(E2 - K2)
            M0 = Matrix.LocRotScale(P, r0 @ m[0].to_quaternion(), m[0].to_scale())
            M1 = Matrix.LocRotScale(K2, r1 @ m[1].to_quaternion(), m[1].to_scale())
            q2 = r1 @ m[2].to_quaternion()
            if not follow:
                # A planted foot keeps its stance angle, plus whatever the clip keys on it.
                st = q2.slerp(foot0.to_quaternion(), w)
                q2 = st
            M2 = Matrix.LocRotScale(E2, q2, m[2].to_scale())
            out, up = [], base
            for M, R in zip((M0, M1, M2), rest):
                out.append(((up @ R).inverted() @ M).to_quaternion())
                up = M @ R.inverted()
            poses[f] = out
        bag = act.layers[0].strips[0].channelbag(s.arm.animation_data.action_slot)
        tag = tuple(f'pose.bones["{n}"].rotation_quaternion' for n in names)
        for fc in [c for c in bag.fcurves if c.data_path in tag]:
            bag.fcurves.remove(fc)
        prev = [None] * 3
        for f, qs in poses.items():
            for i, (b, q) in enumerate(zip(pbs, qs)):
                if prev[i] is not None and prev[i].dot(q) < 0:
                    q.negate()
                prev[i] = q
                b.rotation_quaternion = q
                b.keyframe_insert('rotation_quaternion', frame=f, group=b.name)

    def _make_actions(s):
        ad = s.arm.animation_data_create()
        skins = [o.modifiers['rig'] for o in bpy.data.objects if 'rig' in o.modifiers]
        for k in skins:
            k.show_viewport = False
        for name, c in s.clips.items():
            act = bpy.data.actions.new(name)
            ad.action = act
            for b, t in s._tracks(c).items():
                pb, prev = s.arm.pose.bones[b], None
                for f in sorted(t):
                    lo, q, sc = s._basis(b, t[f])
                    if prev is not None and prev.dot(q) < 0:
                        q.negate()
                    prev = q
                    pb.location, pb.rotation_quaternion, pb.scale = lo, q, sc
                    for path in ('location', 'rotation_quaternion', 'scale'):
                        pb.keyframe_insert(path, frame=f, group=b)
            for k in c['ik']:
                if k not in s._ik:
                    raise KeyError(f'unknown ik {k!r}')
            for k, (bones, follow, at) in s._ik.items():
                s._solve(act, c['length'], bones, follow, at, c['ik'].get(k, {}))
            tr = ad.nla_tracks.new()
            tr.name = name
            tr.strips.new(name, 0, act)
            tr.mute = True
            c['action'] = act
            ad.action = None
        for k in skins:
            k.show_viewport = True
        s.pose('idle' if 'idle' in s.clips else next(iter(s.clips)), 0)
        for tr in ad.nla_tracks:
            tr.mute = tr.name != 'idle'

    def pose(s, clip, frame):
        ad = s.arm.animation_data
        for tr in ad.nla_tracks:
            tr.mute = True
        ad.action = s.clips[clip]['action']
        bpy.context.scene.frame_set(int(frame))
        bpy.context.view_layer.update()
        if clip == 'idle' and frame == 0:
            ad.action = None

    def _report(s, body, fx):
        warn = []
        tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons) if o else 0
        ev = {}
        for n, c in s.clips.items():
            ev[n] = {'seconds': round(c['length'] / FPS, 3), 'loop': c['loop']}
            for k, val in c['events'].items():
                ev[n][k] = [round(x / FPS, 3) for x in val] if isinstance(val, (list, tuple)) else round(val / FPS, 3)
        for need in ('idle', 'attack', 'defend'):
            if need not in s.clips:
                warn.append(f'missing clip {need}')
        if 'hit' not in ev.get('attack', {}):
            warn.append('attack needs hit=<frame>')
        if 'guard' not in ev.get('defend', {}):
            warn.append('defend needs guard=(<from>, <to>)')
        s.pose('idle', 0)
        o = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        co = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        lo, hi = co.min(0), co.max(0)
        if lo[2] < -0.06:
            warn.append(f'stance goes {-lo[2]:.2f} m below the ground')
        n = tri(body) + tri(fx)
        if n > getattr(s, 'budget', 120000):
            warn.append(f'{n} triangles is over the {getattr(s, "budget", 120000)} budget')
        if len(s.bones) > 140:
            warn.append(f'{len(s.bones)} bones is over the 140 budget')
        for g in s.parts:
            if g.fx and not all(b.startswith('fx') for b in g.w[1]):
                warn.append(f'fx part on bone {g.w[1]}: it will be visible all the time')
        # Loose pieces: every one costs triangles, cuts the texture up and gets an outline of its own.
        me = body.data
        up = list(range(len(me.vertices)))
        def top(i):
            while up[i] != i:
                up[i] = up[up[i]]
                i = up[i]
            return i
        for e in me.edges:
            i, j = top(e.vertices[0]), top(e.vertices[1])
            if i != j:
                up[i] = j
        pieces, most = sum(top(i) == i for i in range(len(up))), 120 if s.info.get('level', 1) >= 7 else 80
        line = f'  loose pieces {pieces} (at most {most})'
        if me.uv_layers:
            uv = np.empty(len(me.loops) * 2)
            me.uv_layers[0].data.foreach_get('uv', uv)
            uv = uv.reshape(-1, 2)
            used = area = 0.
            for q in me.polygons:
                k = uv[q.loop_start:q.loop_start + q.loop_total]
                used += abs(np.sum(k[:, 0] * np.roll(k[:, 1], -1) - np.roll(k[:, 0], -1) * k[:, 1])) / 2
                area += q.area
            line += f', {used * 100:.0f} % of the picture used, one pixel in the game is {1000 * (area / max(used, 1e-9)) ** .5 / (1536 if most == 120 else 1024):.1f} mm'
        print(line)
        if pieces > most:
            warn.append(f'{pieces} loose pieces: join them, melt them together, or paint them (DECKS.md)')
        r = lambda q: [round(float(x), 2) for x in q]
        return dict(slug=s.slug, name=s.name, **s.info, model=f'{s.slug}.glb', art=f'{s.slug}_art.png',
                    tris=n, bones=len(s.bones), size=r(hi - lo), min=r(lo), max=r(hi), clips=ev, _warn=warn)


def _ease(f, fr, val):
    """Smooth interpolation between keys, like Blender's own."""
    i = min(max(int(np.searchsorted(fr, f, 'right')) - 1, 0), len(fr) - 2)
    t = smoothstep(f, fr[i], fr[i + 1])
    return val[i] * (1 - t) + val[i + 1] * t


def _norm(pose):
    out = {}
    for b, k in pose.items():
        out[b] = dict(k) if isinstance(k, dict) else {'rot': tuple(k)}
    return out


def _bake_ao(ob, strength, tint, dist, rays=24):
    """Darken creases by ray casting on the rest pose, shifted towards a cool tint like painted shadows."""
    me = ob.data
    n = len(me.vertices)
    co, no = np.empty(n * 3), np.empty(n * 3)
    me.vertices.foreach_get('co', co)
    me.vertices.foreach_get('normal', no)
    co, no = co.reshape(-1, 3), no.reshape(-1, 3)
    bvh = BVHTree.FromPolygons([tuple(p) for p in co], [tuple(p.vertices) for p in me.polygons])
    k = np.arange(rays) + 0.5
    ph, th = np.arccos(1 - 2 * k / rays), np.pi * (1 + 5 ** 0.5) * k
    dirs = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    occ = np.zeros(n)
    for i in range(n):
        d = dirs + no[i] * 1.05
        o = Vector(co[i] + no[i] * 0.006)
        h = 0.0
        for q in d:
            hit = bvh.ray_cast(o, Vector(q), dist)
            if hit[0] is not None:
                h += 1 - hit[3] / dist
        occ[i] = h / rays
    # Even it out along the surface, so that no single vertex shows as a blotch.
    ed = np.empty(len(me.edges) * 2, np.int64)
    me.edges.foreach_get('vertices', ed)
    ed = ed.reshape(-1, 2)
    deg = np.maximum(np.bincount(ed.ravel(), minlength=n), 1)
    for _ in range(4):
        occ = occ * .4 + .6 * (np.bincount(ed[:, 0], occ[ed[:, 1]], n) + np.bincount(ed[:, 1], occ[ed[:, 0]], n)) / deg
    me.attributes.new('OCC', 'FLOAT', 'POINT').data.foreach_set('value', np.clip(occ * 1.3, 0, 1).astype(np.float32))
    a = me.color_attributes['Color']
    col = np.empty(n * 4, np.float32)
    a.data.foreach_get('color', col)
    col = col.reshape(-1, 4)
    t = np.clip(occ * 1.3, 0, 1)[:, None] * strength * .6
    col[:, :3] *= (1 - t) + t * rgb(tint) * 1.2
    glow = np.zeros(n, bool)
    for p in me.polygons:
        if me.materials[p.material_index].name.startswith('glow'):
            glow[list(p.vertices)] = True
    keep = np.empty(n * 4, np.float32)
    a.data.foreach_get('color', keep)
    col[glow] = keep.reshape(-1, 4)[glow]
    a.data.foreach_set('color', col.ravel())


# ---------------------------------------------------------------- card art (Cycles)

def _card(s, body, fx, path, clip='attack', frame=0, yaw=30, pitch=8, zoom=1.0, shift=(0, 0), fov=32, size=1100):
    import battle
    s.pose(clip, frame)
    battle.portrait(body, fx, path, yaw, pitch, zoom, shift, fov, size, s.info.get('accent', '#88aaff'))
