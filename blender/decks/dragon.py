"""The Dragon deck: what every dragon and every dragon warrior shares. See dragon.md for the design.

Painters   hide() scales and belly plates for a body along its Axes, wing_skin() veins and hem, horn(), scale_mail() for warriors, sign()
Shapes     head() with jaw, teeth and eyes, wing(), foot(), claw(), curve_horn(), body() = tubes melted into one skin
Rig        Wyrm (a Monster whose parts may carry exact weights), move() = clips with planted feet and swinging tails, fx pieces for each element

Axes: a pixel asks its place on the nearest limb: s = way along it, a = angle round it (0 = the back, pi = the belly). So one pattern runs over
neck, body, tail and legs of one melted skin, and the rows of scales grow and shrink with the limb.
"""
import copy
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human
import forge as _kit
from forge import _stitch

# ---------------------------------------------------------------- colour: 60 % crimson, 30 % the partner colour, 10 % gold
C0, C1, C2, C3, C4 = '#4a0a1e', '#8e1428', '#c62a2e', '#e2483c', '#ff9a70'
IV0, IV1, IV2 = '#9a5a3c', '#f0cf9e', '#fff0d2'                            # ivory: belly, claws, teeth
GOLD1 = '#ffc04a'
INK = '#2a0a1a'
ICE = dict(k0='#1f3f6e', k1='#5f9fd0', k2='#b4e2f4', k3='#f2fcff', eye='#8ff0ff', deep='#16315c')
STORM = dict(k0='#0f4a4c', k1='#1f9a86', k2='#7fe0b4', k3='#eafff0', eye='#fff07a', deep='#0c3a44')
MIRE = dict(k0='#2e1030', k1='#6e2a5c', k2='#f0b83a', k3='#fff0a8', eye='#ffe23c', deep='#260c2a')
CLIFF = dict(k0='#6a2420', k1='#c98a5a', k2='#eebf88', k3='#fff0d0', eye='#ffb02e', deep='#34101a')
STONE = dict(k0='#7a2a10', k1='#e2761e', k2='#ffb53e', k3='#ffecb4', eye='#ffd24a', deep='#3a1220')
EMBER = dict(k0='#7a1e08', k1='#e06a1c', k2='#ffb23c', k3='#ffe9b0', eye='#ffd23c', deep='#4a1008')


def sm(x, lo=0.0, hi=1.0):
    """Smooth step; lo and hi may be arrays, and lo > hi runs downwards."""
    d = np.asarray(hi, float) - lo
    x = np.clip((np.asarray(x, float) - lo) / np.where(np.abs(d) < 1e-9, 1e-9, d), 0, 1)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- where a pixel lies on the body
class Axis:
    """A limb: points, radii, and which way its back looks (n: a vector, or None = spine in the plane x = 0, points from tail to head)."""

    def __init__(s, pts, r, n=None, name='', scales=14, belly=.70, res=8, mirror=False, dens=1.0):
        s.name, s.N, s.belly, s.mirror = name, scales, belly, mirror
        s.P = spline(pts, res)
        r = np.asarray(r, float)
        s.r = spline(np.stack([r.mean(1) if r.ndim == 2 else r] * 2, 1), res)[:, 0]
        T = np.gradient(s.P, axis=0); s.T = T / (np.linalg.norm(T, axis=1, keepdims=True) + 1e-12)
        nn = np.cross(s.T, A(1, 0, 0)) if n is None else spline(n, res) if np.ndim(n) == 2 else np.broadcast_to(np.asarray(n, float), s.P.shape).copy()
        nn = nn - s.T * (nn * s.T).sum(1, keepdims=True); s.n = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12)
        s.b = np.cross(s.n, s.T)
        d = np.linalg.norm(np.diff(s.P, axis=0), axis=1)
        s.S = np.concatenate([[0], np.cumsum(d)])
        size = np.maximum(2 * pi * s.r / s.N, .034) * dens                     # width of a scale: follows the girth
        s.V = np.concatenate([[0], np.cumsum(d / ((size[1:] + size[:-1]) / 2))])
        s.L = s.S[-1]

    def where(s, w):
        """w: points (n, 3) -> s (0..1 along), a (0 back .. pi belly, signed), q (distance in radii), v (rows of scales), r"""
        out = [np.empty(len(w), np.float32) for _ in range(5)]
        w = np.stack([np.abs(w[:, 0]), w[:, 1], w[:, 2]], 1) if s.mirror else w
        for i in range(0, len(w), 60000):
            q = w[i:i + 60000]
            d2 = (q ** 2).sum(1)[:, None] - 2 * q @ s.P.T + (s.P ** 2).sum(1)[None]
            k = np.clip(d2.argmin(1), 0, len(s.P) - 1)
            f = ((q - s.P[k]) * s.T[k]).sum(1)
            j = np.clip(k + np.where(f > 0, 1, -1), 0, len(s.P) - 1)
            h = np.abs(s.S[j] - s.S[k]); e = np.where(h > 0, np.clip(np.abs(f) / np.maximum(h, 1e-9), 0, 1), 0)
            mixd = lambda y: y[k] * (1 - (e if y.ndim == 1 else e[:, None])) + y[j] * (e if y.ndim == 1 else e[:, None])
            c, n, b, r = mixd(s.P), mixd(s.n), mixd(s.b), mixd(s.r)
            g = q - c
            sl = slice(i, i + 60000)
            out[0][sl] = mixd(s.S) / s.L
            out[1][sl] = np.arctan2((g * b).sum(1), (g * n).sum(1))
            out[2][sl] = np.linalg.norm(g, axis=1) / np.maximum(r, 1e-3)
            out[3][sl] = mixd(s.V)
            out[4][sl] = r
        return out


class Skin:
    """Several axes: every pixel belongs to the one it lies closest to (measured in girths)."""

    def __init__(s, *axes):
        s.ax = axes

    def where(s, t):
        R = [a.where(t.w) for a in s.ax]
        q = np.stack([r[2] for r in R])
        k = q.argmin(0); o = np.sort(q, 0)
        pick = lambda i: np.choose(k, [r[i] for r in R]) if len(R) > 1 else R[0][i]
        N = np.array([a.N for a in s.ax])[k]; B = np.array([a.belly for a in s.ax])[k]
        edge = sm(o[1] - o[0], .03, .22) if len(R) > 1 else np.ones(len(k))
        return Bag(k=k, s=pick(0), a=pick(1), aa=np.abs(pick(1)), v=pick(3), r=pick(4), N=N, belly=B, edge=edge.astype(np.float32))


# ---------------------------------------------------------------- painters
def tiles(t, u, v, seed=0, long=1.1):
    """Scales in counted coordinates (one unit = one scale)."""
    px, t.px = t.px, .035
    out = t.scales(u, v, 1.0, long, seed)
    t.px = px
    return out


def hide(skin, el=None, cols=(C0, C1, C2, C3), scale=1.0, belly=(IV0, IV1, IV2), glove=None, over=None, keep=.55, raise_=.011, back=None):
    """The skin of a dragon: crimson, light on the back, rich below; round scales gather on the back and outside of the limbs and dissolve one by
    one into a calm flank; broad ivory plates under throat, belly and tail, framed by one clean dark line. glove: colour the feet turn into."""
    def fn(t):
        c = skin.where(t)
        up = np.clip(1 - c.aa / pi, 0, 1)                                          # 1 back, 0 belly
        sky = t.n[:, 2] * .5 + .5
        k = .55 * up + .45 * sky
        t.paint(t.ramp(k, [(.05, cols[0]), (.34, cols[1]), (.62, cols[2]), (.95, cols[3])]))
        t.shade(.45, sm(t.hollow, .25, .85), '#5a0a30')
        if back:                                                                 # a saddle of the partner colour down the back
            w = back[1] * (1 + .22 * cos(c.v * 1.4))
            m = t.soft(w - c.aa, .05) * (c.k == 0)
            t.paint(t.ramp(1 - c.aa / w, [(0, back[0][0]), (1, back[0][1])]), m * .92)
        r, rim, n = tiles(t, c.aa * c.N / (2 * pi), c.v / scale, 3)
        show = t.soft((1 - c.aa / pi) - (1 - keep) + (n - .5) * .34, .02) * c.edge
        big = sm(c.r, .035, .09)
        t.shade(.62, rim * show * big, '#3a0424')
        t.light(.26, sm(r, .55, .95) * show * big, '#ff9c84')
        t.shade(.16, (n > .72) * show * big, '#6a0a30')
        t.raise_(raise_, r * show * big * sm(c.r, .03, .16))
        # belly plates
        if belly is not None:
            e = c.belly * pi
            d = (c.aa - e) * c.r                                                    # metres inside the plates
            y = (c.v * .62 + .10 * cos((c.aa - pi) * 1.6)) % 1
            has = c.belly < 1
            m = t.soft(d, .006) * has
            t.shade(.75, t.band(d, -.004, .030, .006) * has * c.edge, '#3a0424')
            t.paint(t.ramp(y, [(0, belly[0]), (.16, belly[1]), (.75, belly[2]), (1, belly[2])]), m)
            t.shade(.55, (sm(y, .10, .0) + sm(y, .965, 1.0)) * m, '#7a2a30')
            t.shade(.35, sm(d, .10, .0) * m, '#a03a34')
            t.raise_(.012, (y ** .7) * m * sm(c.r, .04, .15))
        t.paint('#4a0c1c', sm(c.s, .984, .997) * (c.belly < 1))                               # the end of the neck, seen in the open mouth
        if over:
            over(t, c)
        if glove:
            for i, a in enumerate(skin.ax):
                if a.mirror and a.belly >= 1:
                    g = (c.k == i) * sm(c.s, glove[1] if len(glove) > 1 else .55, .95)
                    t.paint(glove[0], g * .92)
    return fn


def wing_skin(cols=(C1, C2, C4), vein=C0, hem=GOLD1, n=5, over=None, veins=7):
    """Skin of a wing. Own coordinates: x = panel + 0..1 across it, z = 0..1 from root to free edge. Rich at the root, glowing towards the rim;
    veins leave the fingers and fork; one clean hem line."""
    def fn(t):
        a, u, P = t.x % 1, t.z, np.floor(t.x)
        m = np.minimum(a, 1 - a)
        t.paint(t.ramp(u * .72 + .5 * m * u + t.noise(.35, 2, 2) * .03, [(0, cols[0]), (.45, cols[1]), (.98, cols[2])]))
        t.shade(.55, sm(m, .085, .0) * (1 - .5 * u), '#4a0620')
        V = np.zeros(len(t.p), np.float32)
        for side, x in ((0, a), (1, 1 - a)):                                       # they leave a finger, run outwards and fork once
            for q in range(veins):
                u0 = .05 + .92 * q / veins + .035 * ((q * 7 + side * 3) % 3 - 1)
                path = u0 + .42 * x + .30 * x * x + .012 * sin(x * 22 + q)
                w = .0085 * (1 - 1.5 * x)
                V = np.maximum(V, sm(np.abs(u - path), w + .005, w - .001) * (x < .56))
                p2 = u0 + .42 * .2 + .012 + .95 * (x - .2)
                V = np.maximum(V, sm(np.abs(u - p2), w * .7 + .004, w * .7 - .001) * (x > .2) * (x < .46))
        t.shade(.62, V, vein).raise_(.006, V)
        t.light(.22, sm(m, .10, .30) * sm(u, .35, .8) * (1 - V), '#ffd8a0')
        if over:
            over(t, a, u, P, m)
        if hem:
            t.paint(hem, t.soft(u - .955, .006))
            t.shade(.7, sm(np.abs(u - .945), .012, .004), '#4a0620')
    return fn


def ferns(el, at=.52):
    """Frost that grows in from the rim of a wing: one fern to a panel, only on its outer half."""
    def fn(t, a, u, P, mm):
        x = np.abs(a - .5)
        b = sm(u + .10 * cos((a - .5) * 2 * pi) * -1 + t.noise(.30, 9, 2) * .03, at + .02, at + .30)    # the outer third is clear ice
        t.paint(t.ramp(u, [(at, el['k1']), (at + .18, el['k2']), (.95, el['k3'])]), b)
        t.shade(.5, sm(mm, .07, .0) * b, el['k0'])
        st = sm(x, .020, .010) * sm(u, at, at + .05) * sm(u, .97, .93)
        y = (u * 9 + x * 5.5) % 1
        br = sm(np.abs(y - .5), .14, .07) * sm(x, .03 + .36 * sm(u, at, .74), .0) * sm(u, at + .03, at + .08) * (x < .32)
        t.paint(t.ramp(u, [(at + .1, el['k3']), (at + .32, el['k1'])]), np.maximum(st, br) * .85).raise_(.005, np.maximum(st, br))
        return None
    return fn


def top_(z):
    """The length of a part, without the stray pixels at the rims of the picture."""
    return float(np.percentile(z, 99)) or 1.


def horn(cols, rings=9, tip=None, ring=None):
    """Horn: dark root to light tip, growth rings that fade towards the point. Own z runs along it."""
    def fn(t):
        L = top_(t.z)
        k = np.clip(t.z / L, 0, 1)
        t.paint(t.ramp(k, [(i / (len(cols) - 1), c) for i, c in enumerate(cols)]))
        y = (k ** .8 * rings) % 1
        f = sm(k, .82, .45)
        t.shade(.42, sm(y, .78, 1.0) * f, '#2a0a2a').light(.25, sm(y, .0, .25) * sm(y, .5, .25) * f)
        t.raise_(.008, y * f)
        t.light(.18, sm(t.n[:, 2], .3, 1))
        if ring:
            t.paint(ring[0], t.band(k, ring[1], ring[2], .004)).raise_(.006, t.band(k, ring[1], ring[2], .01))
    return fn


def claw_paint(cols=(INK, '#6a3a34', IV1)):
    def fn(t):
        k = np.clip(t.z / top_(t.z), 0, 1)
        t.paint(t.ramp(k, [(0, cols[0]), (.45, cols[1]), (1, cols[2])])).light(.25, sm(t.n[:, 2], .4, 1))
    return fn


# the sign of the family: a flame between two horns
_FL = [(0, .52), (.10, .30), (.20, .08), (.16, -.14), (0, -.24), (-.16, -.14), (-.20, .08), (-.08, .22)]
_HN = [(.06, -.52), (.30, -.46), (.50, -.22), (.54, .08), (.44, .46), (.38, .14), (.28, -.12), (.10, -.30)]


def decal(t, at, nrm, up=(0, 0, 1), reach=.6):
    """A picture plane laid on the body: -> a copy of t whose shape() and line() draw at `at`, looking along nrm. Share col and h afterwards with back()."""
    n = unit(nrm); y = unit(np.asarray(up, float) - n * (n @ np.asarray(up, float))); x = np.cross(y, n)
    d = t.w - np.asarray(at, float)
    q = copy.copy(t)
    f = (t.n @ n) * (np.abs(d @ n) < reach)
    q.w = np.stack([d @ x, -(d @ n), d @ y], 1).astype(np.float32)
    q.n = np.stack([0 * f, -f, 0 * f], 1).astype(np.float32)
    return q


def sign(t, at, nrm, up=(0, 0, 1), size=.3, col=GOLD1, edge='#4a0a1c', mirror=True):
    """Paints the sign of the family, gold with a dark rim, 5 mm proud. mirror: on both sides of the body."""
    for q in ((1, -1) if mirror else (1,)):
        f = A(q, 1, 1)
        d = decal(t, np.asarray(at) * f, np.asarray(nrm) * f, up)
        g = [d.shape(_FL, size=size), d.shape(_HN, size=size), d.shape([(-x, y) for x, y in _HN], size=size)]
        w = [d.shape(_FL, size=size, grow=.055 * size), d.shape(_HN, size=size, grow=.055 * size), d.shape([(-x, y) for x, y in _HN], size=size, grow=.055 * size)]
        g, w = np.clip(sum(g), 0, 1), np.clip(sum(w), 0, 1)
        t.paint(edge, w * .9).paint(col, g).raise_(.006, g)
    return t


# ---------------------------------------------------------------- the texture: packed tightly, more of it for heads
class _Via:
    """Stands in for a module and replaces a few of its names."""

    def __init__(s, real, **own):
        s.__dict__.update(own, _real=real)

    def __getattr__(s, n):
        return getattr(s._real, n)


_M = [None]


def _unwrap(**kw):
    import bmesh
    kw['angle_limit'] = math.radians(72)
    bpy.ops.uv.smart_project(**kw)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    ob = bpy.context.edit_object
    bm = bmesh.from_edit_mesh(ob.data)
    pid, uv = bm.verts.layers.float.get('PID'), bm.loops.layers.uv.active
    share = {i + 1: 1.5 if g.w[0] == 'rigid' and g.w[1][0] in ('head', 'jaw') else .7 if g.mat.startswith('glow') else 1. for i, g in enumerate(p for p in _M[0].parts if not p.fx)}
    if pid:
        for f in bm.faces:
            k = share.get(int(round(f.verts[0][pid])), .8)
            for l in f.loops:
                l[uv].uv *= k
    bmesh.update_edit_mesh(ob.data)
    bpy.ops.uv.pack_islands(rotate=True, margin_method='ADD', margin=1.6 / 2048, shape_method='CONCAVE')


_kit.bpy = _Via(bpy, ops=_Via(bpy.ops, uv=_Via(bpy.ops.uv, smart_project=_unwrap)))
_fin0 = Monster.finish


def _finish(s, *a, **kw):
    _M[0] = s
    return _fin0(s, *a, **kw)


Monster.finish = _finish

# ---------------------------------------------------------------- the monster
_mir0 = Geo.mirrored


def _mirrored(s):
    """The twin on the other side, also for parts with exact weights."""
    w = s.w
    if w and w[0] == 'map':
        s.w = None
        g = _mir0(s); s.w = w
        flip = lambda n: n[:-2] + ('.R' if n.endswith('.L') else '.L') if n[-2:] in ('.L', '.R') else n
        g.w = ('map', {flip(b): v for b, v in w[1].items()}, 0)
        return g
    return _mir0(s)


Geo.mirrored = _mirrored


class Wyrm(Monster):
    """A Monster whose parts may carry exact weights (g.w = ('map', {bone: array}, 0)) and whose clips have planted feet and trailing tails."""

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)

    def add(s, geo, *a, **kw):
        geo = geo.copy() if isinstance(geo, Geo) else geo
        if geo.surf is None and not geo.mat.startswith(('fx', 'glow')):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)


def melt(parts, voxel=.03, smooth=8, tris=14000):
    """Tubes and balls -> one skin."""
    for p in parts:
        p.paint(C2)
    return fuse(parts, voxel, smooth, tris).surface('smooth')


def limb_tube(pts, r, sides=20, res=6):
    return tube(pts, r, sides, res, sharp=180)


def chain_w(g, bones, m, stops=None, soft=.5):
    """Weights along a row of bones by the way along their polyline (stable for necks and tails)."""
    P = np.array([m.bones[bones[0]][0]] + [m.bones[b][1] for b in bones])
    ax = Axis(P, np.ones(len(P)), n=(1, 0, 0), res=4)
    f = ax.where(g.v)[0] * ax.L
    S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    k = np.interp(f, S * ax.L / S[-1], np.arange(len(P)))
    return {b: np.clip(sm(k, i - soft, i + soft) * (i > 0) + (i == 0) - (sm(k, i + 1 - soft, i + 1 + soft) if i < len(bones) - 1 else 0), 0, 1) for i, b in enumerate(bones)}


def curve_horn(pts, r, sides=14, res=7, section=None):
    """A smooth horn through points; r at the root, runs out to a point."""
    n = len(pts); k = np.linspace(0, 1, n)
    rr = [r * (1 - q ** 1.5) + .004 for q in k] if np.isscalar(r) else r
    return tube(pts, rr, sides, res, sharp=180, section=section).use('bone').surface('smooth').tile('bone', plain=True)


def claw(o, d, down, L, r, cols=None):
    d, dn = unit(d), unit(down)
    P = [np.asarray(o) - d * L * .15, np.asarray(o) + d * L * .35 + dn * L * -.04, np.asarray(o) + d * L * .75 + dn * L * .10, np.asarray(o) + d * L + dn * L * .34]
    return tube(P, [r, r * .92, r * .52, .003], 10, 4, sharp=180).use('bone').surface('smooth').brush(claw_paint(cols) if cols else claw_paint())


# ---------------------------------------------------------------- the second look: an option, asked for by duel() in the script of a monster
DUEL = [False]


def duel(on=True):
    """Call it right after the import: wedge heads with hard brows and small slit eyes, dark mail and visor, larger shoes. Without it everything keeps the first look."""
    DUEL[0] = on


PLATE = ('#1e0814', '#4a0e22', '#8a1a2e', '#c8323a')


def scute(o, d, nrm, L, W, el, bend=14, curl=0, cols=PLATE, trim=None, base=.55, wide=.40, tip=.96, crest=.22, thick=.03, cup=-.22, line=.030, n=13, sides=16):
    """One large pointed plate of dragon armour from o along d, outer side nrm: a ridge down the middle (one side lit, one in shade), dark at the root,
    a trim line in the colour of the pair along both edges. The second layer of the whole deck: brows, shoulders, hips, collars, back."""
    sh = bud(n, tip, base, wide, .01)
    g = petal(np.asarray(o, float), d, nrm, L, W, bend, sh, thick, cup, sides, curl, crest * sh[1] * W / 2 * 1.6)
    tr = trim or el['k2']

    def fn(t):
        k = np.clip(t.z / L, 0, 1)
        e = np.interp(k, sh[0], sh[1]) * W / 2 - np.abs(t.x)
        lw = max(line * W, .011)
        t.paint(t.ramp(k * .85 + .15 * (t.n[:, 2] * .5 + .5), [(0, cols[0]), (.30, cols[1]), (.70, cols[2]), (1, cols[3])]))
        t.shade(.30, sm(t.x / W, -.01, .02) * sm(np.abs(t.x) / W, .5, .2), '#1a0414').light(.30, sm(np.abs(t.x), .020 * W + .004, .002) * sm(k, 1, .7), '#ffb8a0')
        t.shade(.8, t.band(e, lw * 1.35, lw * .9, .004), INK)
        b = t.soft(lw - e, .003)
        t.paint(t.ramp(k, [(0, el['k1']), (.35, tr), (1, el['k3'])]), b).raise_(.006, b)
    return g.use('bone').surface('smooth').tile('lacquer', plain=True).brush(fn)


# ---------------------------------------------------------------- head
class Frame:
    """Place, tilt and size of a head: own coordinates are x = her left, f = forward, z = up, in head lengths."""

    def __init__(s, o, size=1.0, pitch=0.0, fwd=(0, -1, 0)):
        s.o, s.k = np.asarray(o, float), size
        f = unit(fwd); x = unit(np.cross(UP, f)) if abs(f[2]) < .95 else A(1, 0, 0)
        x = x if x[0] >= 0 else -x
        p = math.radians(pitch); z = np.cross(x, f); z = z if z[2] > 0 else -z
        s.f, s.z, s.x = f * cos(p) + z * sin(p), z * cos(p) - f * sin(p), x

    def __call__(s, x, f, z):
        return s.o + s.k * (np.multiply.outer(x, s.x) + np.multiply.outer(f, s.f) + np.multiply.outer(z, s.z))

    def loc(s, w):
        d = (w - s.o) / s.k
        return d @ s.x, d @ s.f, d @ s.z

    def dir(s, x, f, z):
        return unit(s.x * x + s.f * f + s.z * z)


def hull(fr, rows, res=5, cross=4):
    """rows: [(f, [(x, z) ... half section from the top middle round to the bottom middle])] -> closed smooth skin."""
    H = []
    for f, h in rows:
        h = np.asarray(h, float)
        full = np.vstack([h, (h * [-1, 1])[-2:0:-1]])
        n = len(full)
        P = np.vstack([full[-1:], full, full[:2]])
        q = spline(P, cross)[cross:cross + n * cross]
        H.append(np.column_stack([q[:, 0], np.full(len(q), f), q[:, 1]]))
    H = np.array(H)
    H = np.stack([spline(H[:, j], res) for j in range(H.shape[1])], 1)
    rr = [np.array(fr(r[:, 0], r[:, 1], r[:, 2])) for r in H]
    return _stitch(rr, True, 180)


SKULL = [(-.46, .15, (.10, .13), (.15, .00), (.11, -.10), (.07, -.13), -.14), (-.18, .235, (.15, .215), (.235, .04), (.20, -.12), (.13, -.13), -.10),
         (.08, .245, (.16, .235), (.225, .07), (.195, -.085), (.14, -.09), -.05), (.30, .185, (.125, .175), (.165, .07), (.155, -.060), (.115, -.06), -.02),
         (.55, .145, (.090, .135), (.125, .06), (.125, -.050), (.090, -.05), -.02), (.80, .140, (.082, .130), (.112, .05), (.108, -.065), (.075, -.06), -.03),
         (.96, .095, (.062, .085), (.080, .03), (.066, -.095), (.045, -.09), -.07), (1.02, .035, (.030, .03), (.040, -.005), (.034, -.075), (.022, -.075), -.07)]
JAW = [(-.30, -.02, (.10, -.03), (.135, -.10), (.10, -.18), (.05, -.20), -.205), (-.05, -.09, (.15, -.09), (.200, -.13), (.150, -.22), (.07, -.25), -.255),
       (.25, -.085, (.125, -.08), (.158, -.115), (.120, -.185), (.06, -.205), -.21), (.55, -.080, (.095, -.075), (.124, -.105), (.095, -.165), (.05, -.185), -.19),
       (.80, -.075, (.076, -.065), (.100, -.095), (.076, -.160), (.04, -.180), -.185), (.93, -.080, (.040, -.08), (.056, -.105), (.042, -.145), (.02, -.155), -.16)]


SKULL2 = [(-.46, .15, (.09, .14), (.15, .02), (.12, -.10), (.07, -.13), -.14), (-.18, .225, (.12, .21), (.235, .05), (.215, -.13), (.13, -.13), -.10),
         (.08, .215, (.12, .205), (.215, .08), (.205, -.075), (.14, -.08), -.05), (.30, .160, (.085, .150), (.158, .05), (.150, -.050), (.110, -.05), -.02),
         (.55, .125, (.058, .118), (.116, .03), (.118, -.040), (.085, -.04), -.01), (.80, .105, (.045, .098), (.090, .01), (.092, -.055), (.066, -.05), -.02),
         (.97, .060, (.034, .052), (.058, -.02), (.052, -.110), (.034, -.105), -.08), (1.05, -.020, (.016, -.022), (.022, -.05), (.018, -.150), (.010, -.150), -.145)]
JAW2 = [(-.30, -.02, (.10, -.03), (.150, -.10), (.13, -.19), (.05, -.20), -.205), (-.05, -.09, (.15, -.09), (.215, -.13), (.165, -.24), (.06, -.27), -.285),
       (.25, -.085, (.115, -.08), (.146, -.115), (.105, -.185), (.04, -.215), -.225), (.55, -.080, (.085, -.075), (.110, -.105), (.075, -.165), (.03, -.190), -.200),
       (.80, -.080, (.060, -.070), (.080, -.100), (.052, -.165), (.02, -.195), -.205), (.93, -.090, (.028, -.09), (.040, -.115), (.028, -.160), (.01, -.175), -.18)]


def section(rows, wide=1.0, high=1.0, snout=1.0):
    out = []
    for f, t, a, b, c, d, e in rows:
        w = wide * (1 + (snout - 1) * sm(f, .1, .6))
        q = lambda p: (p[0] * w, p[1] * high)
        out.append((f, [(0, t * high), q(a), q(b), q(c), q(d), (0, e * high)]))
    return out


def head(m, fr, bone='head', jaw='jaw', el=EMBER, wide=1.0, high=1.0, snout=1.0, cols=(C0, C1, C2, C3), over=None, teeth=True, open_=0, brow=1.0,
         mask=None, tris=5200, crown=(), throat=(IV0, IV1, IV2), **kw):
    """A dragon's head: skull with brow ridges, jaw, sockets with a glowing slit eye, painted scales, lips and nostrils, twelve teeth.
    mask: a partner palette (ICE ...) for a smooth face plate from brow to nose. over(t, x, f, z) paints on. -> the frame"""
    if DUEL[0]:
        return head_duel(m, fr, bone, jaw, el, wide, high, snout, cols, over, teeth, open_, brow, mask, tris, crown, throat, **kw)
    K = fr.k
    up = [hull(fr, section(SKULL, wide, high, snout))]
    for q in (1, -1):
        W = wide
        up.append(tube([fr(q * .060 * W, .40, .160 * high), fr(q * .130 * W, .22, .225 * high), fr(q * .185 * W, .04, .262 * high), fr(q * .215 * W, -.16, .270 * high)],
                       np.array([.020, .036, .044, .030]) * K * brow, 12, 4, sharp=180))                                     # brow
        up.append(tube([fr(q * .195 * W, .16, .02), fr(q * .235 * W, -.02, -.02), fr(q * .240 * W, -.22, .02)], np.array([.030, .062, .040]) * K, 12, 4, sharp=180))      # cheek
        up.append(ball((.040 * K, .050 * K, .034 * K), 12, 8).move(*fr(q * .058 * W * snout, .86, .130 * high)))              # nostril
    g = melt(up, .0165 * K, 4, tris)
    ey = [(q, fr(q * .188 * wide, .115, .125 * high), fr.dir(q * .92, .30, .26)) for q in (1, -1)]
    lipz = lambda f: np.interp(f, [r[0] for r in SKULL], [r[4][1] for r in SKULL])

    def paint(t):
        x, f, z = fr.loc(t.w); ax = np.abs(x)
        k = sm(z / high, -.10, .26)
        t.paint(t.ramp(k, [(0, cols[0]), (.35, cols[1]), (.75, cols[2]), (1, cols[3])]))
        inner = (z < lipz(f) + .012) * (t.n @ fr.z < -.35) * (f > -.1)
        r, rim, n = tiles(t, ax / .070, (f + .1 * ax) / -.070, 5, 1.2)                                                       # small scales from the brow to the nape and on the cheek
        on = sm(f, .20, -.02) * c_edge(t.soft((.16 - f) + (n - .5) * .12, .02)) * sm(t.n @ fr.f, -.80, -.45)
        t.shade(.6, rim * on, '#3a0424').light(.30, sm(r, .5, .95) * on, '#ffb48a').raise_(.007, r * on)
        if mask is not None:
            w = np.interp(f, [-.12, .10, .40, .75, .95, 1.05], [.02, .13, .115, .10, .085, .06]) * wide * 1.05
            e = np.minimum(w - ax, (z - .055 * high) * .9 + .02)
            t.shade(.8, t.band(e, .0, .030, .006), INK)
            pm = t.soft(e - .008, .006)
            t.paint(t.ramp(f + .4 * z, [(-.1, mask['k1']), (.30, mask['k2']), (.95, mask['k3'])]), pm).raise_(.012, pm)
            t.light(.5, t.band(ax, .0, .020, .012) * pm)
            for f0 in (.02, .20, .36):                                                                                       # three engraved chevrons between the eyes
                y = np.abs(f - f0 - ax * 1.1)
                t.paint(mask['k0'], sm(y, .020, .008) * pm * sm(ax, .125, .06) * .85).raise_(-.006, sm(y, .022, .006) * pm)
            t.shade(.55, sm(e, .055, .015) * pm, mask['k0'])
        lip = np.abs(z - lipz(f) * high - .012)
        t.paint(cols[0], sm(lip, .034, .014) * (f > -.22) * (1 - inner) * .95)                                                 # lip
        t.light(.35, sm(np.abs(z - lipz(f) * high - .055), .016, .004) * (f > -.10) * (f < .97) * (1 - inner), '#ff9c84')
        for q, o, n_ in ey:                                                                                                  # dark socket, light lid
            d = np.linalg.norm((t.w - o) * 1.0, axis=1) / K
            t.paint(INK, sm(d, .125, .095)); t.light(.45, sm(np.abs(d - .138), .014, .004) * (z < .13), '#ffcf9a')
        for q in (1, -1):
            no = fr(q * .080 * wide * snout, .905, .125 * high)
            t.paint(INK, sm(np.linalg.norm((t.w - no) * [1, 1, 1.3], axis=1) / K, .034, .022)).raise_(-.01, sm(np.linalg.norm(t.w - no, axis=1) / K, .036, .01))
        t.paint('#6a0f26', inner * 1.0)
        if over:
            over(t, x, f, z)
    m.add(g.brush(paint), bone)
    # jaw
    g = hull(fr, section(JAW, wide, high, snout), 4, 3)

    def jp(t):
        x, f, z = fr.loc(t.w)
        t.paint(t.ramp(z / high, [(-.24, throat[1]), (-.17, throat[2]), (-.13, cols[1]), (-.07, cols[2])]))
        y = (f / .13) % 1
        lowm = sm(z / high, -.135, -.160)
        t.shade(.55, sm(y, .84, 1) * lowm, '#7a2a30').raise_(.006, y * lowm)
        t.shade(.8, t.band(z / high, -.140, .018, .004), '#3a0424')
        t.paint('#6a0f26', (t.n @ fr.z > .5) * (f > -.12) * (np.abs(x) < .13))
        t.paint('#d8505a', (t.n @ fr.z > .5) * sm(np.abs(x), .050 * wide, .035 * wide) * (f > -.1) * (f < .74))
    m.add(g.surface('smooth').brush(jp), jaw)
    for q, o, n_ in ey:                                                                                                       # eye: a glowing lens with a slit
        g = ball((.082 * K, .058 * K, .050 * K), 18, 10).aim(o + n_ * .006 * K, n_, fr.dir(0, 1, -.28))

        def eye(t, o=o, n_=n_, q=q):
            d = (t.w - o) / K; a = d @ fr.dir(0, 1, -.28); b = d @ fr.z
            t.paint(t.ramp(b, [(-.05, el['eye']), (.045, '#ff9a2a' if el in (EMBER, STONE) else el['k1'])]))
            t.paint('#14060c', sm(np.abs(a) + .14 * np.abs(b), .017, .011))
            t.paint('#fffdf0', sm(np.hypot(a - .028, b - .018), .013, .008))
        m.add(g.paint(el['eye']).use('glow:' + el['eye']).brush(eye), bone)
        lid = tube([fr(q * .185 * wide, .25, .150 * high), fr(q * .222 * wide, .14, .196 * high), fr(q * .235 * wide, .0, .205 * high)], np.array([.010, .020, .012]) * K, 9, 4, sharp=180)
        m.add(lid.paint(cols[1]).surface('smooth'), bone)
    if teeth:
        T = []
        for q in (1, -1):
            for f, L, r in ((.90, .13, .022), (.70, .075, .017), (.50, .095, .019), (.28, .065, .016)):
                w = np.interp(f, [r_[0] for r_ in SKULL], [r_[4][0] for r_ in SKULL]) * wide * (1 + (snout - 1) * float(sm(f, .1, .6))) * .93
                T.append((bone, fr(q * w, f, lipz(f) * high + .012), fr(q * w * .97, f + .012, lipz(f) * high - L * .5), fr(q * w * .93, f - .01, lipz(f) * high - L), r))
            for f, L, r in ((.80, .10, .018), (.58, .065, .015)):
                w = np.interp(f, [r_[0] for r_ in JAW], [r_[2][0] for r_ in JAW]) * wide * (1 + (snout - 1) * float(sm(f, .1, .6)))
                T.append((jaw, fr(q * w, f, -.10 * high), fr(q * w * 1.03, f, -.075 * high + L * .5), fr(q * w * 1.02, f - .015, -.075 * high + L), r))
        for b, p0, p1, p2, r in T:
            m.add(tube([p0, p1, p2], [r * K, r * .75 * K, .002], 8, 3, sharp=180).grad(IV1, IV2, 'z').use('bone').surface('smooth'), b)
    return fr


def head_duel(m, fr, bone='head', jaw='jaw', el=EMBER, wide=1.0, high=1.0, snout=1.0, cols=(C0, C1, C2, C3), over=None, teeth=True, open_=0, brow=1.0,
         mask=None, tris=5200, crown=(), throat=(IV0, IV1, IV2), blades=1.0, plate_cols=None, trim=None):
    """A dragon's head: skull with brow ridges, jaw, sockets with a glowing slit eye, painted scales, lips and nostrils, twelve teeth.
    mask: a partner palette (ICE ...) for a smooth face plate from brow to nose. over(t, x, f, z) paints on. -> the frame"""
    K = fr.k
    wide, snout = 1 + (wide - 1) * .7, 1 + (snout - 1) * .5
    up = [hull(fr, section(SKULL2, wide, high, snout))]
    for q in (1, -1):
        W = wide
        up.append(tube([fr(q * .060 * W, .40, .160 * high), fr(q * .130 * W, .22, .225 * high), fr(q * .185 * W, .04, .262 * high), fr(q * .215 * W, -.16, .270 * high)],
                       np.array([.020, .036, .044, .030]) * K * brow, 12, 4, sharp=180))                                     # brow
        up.append(tube([fr(q * .195 * W, .16, .02), fr(q * .235 * W, -.02, -.02), fr(q * .240 * W, -.22, .02)], np.array([.030, .062, .040]) * K, 12, 4, sharp=180))      # cheek
        up.append(ball((.026 * K, .060 * K, .020 * K), 12, 8).move(*fr(q * .050 * W * snout, .84, .088 * high)))              # nostril
    g = melt(up, .0165 * K, 4, tris)
    ey = [(q, fr(q * .188 * wide, .115, .125 * high), fr.dir(q * .92, .30, .26)) for q in (1, -1)]
    lipz = lambda f: np.interp(f, [r[0] for r in SKULL2], [r[4][1] for r in SKULL2])

    def paint(t):
        x, f, z = fr.loc(t.w); ax = np.abs(x)
        k = sm(z / high, -.10, .26)
        t.paint(t.ramp(k, [(0, cols[0]), (.35, cols[1]), (.75, cols[2]), (1, cols[3])]))
        inner = (z < lipz(f) + .012) * (t.n @ fr.z < -.35) * (f > -.1)
        r, rim, n = tiles(t, ax / .070, (f + .1 * ax) / -.070, 5, 1.2)                                                       # small scales from the brow to the nape and on the cheek
        on = sm(f, .20, -.02) * c_edge(t.soft((.16 - f) + (n - .5) * .12, .02)) * sm(t.n @ fr.f, -.80, -.45)
        t.shade(.6, rim * on, '#3a0424').light(.30, sm(r, .5, .95) * on, '#ffb48a').raise_(.007, r * on)
        if mask is not None:
            w = np.interp(f, [-.12, .10, .40, .75, .95, 1.05], [.02, .13, .115, .10, .085, .06]) * wide * 1.05
            e = np.minimum(w - ax, (z - .055 * high) * .9 + .02)
            t.shade(.8, t.band(e, .0, .030, .006), INK)
            pm = t.soft(e - .008, .006)
            t.paint(t.ramp(f + .4 * z, [(-.1, mask['k1']), (.30, mask['k2']), (.95, mask['k3'])]), pm).raise_(.012, pm)
            t.light(.5, t.band(ax, .0, .020, .012) * pm)
            for f0 in (.02, .20, .36):                                                                                       # three engraved chevrons between the eyes
                y = np.abs(f - f0 - ax * 1.1)
                t.paint(mask['k0'], sm(y, .020, .008) * pm * sm(ax, .125, .06) * .85).raise_(-.006, sm(y, .022, .006) * pm)
            t.shade(.55, sm(e, .055, .015) * pm, mask['k0'])
        lip = np.abs(z - lipz(f) * high - .012)
        t.paint(cols[0], sm(lip, .034, .014) * (f > -.22) * (1 - inner) * .95)                                                 # lip
        t.light(.35, sm(np.abs(z - lipz(f) * high - .055), .016, .004) * (f > -.10) * (f < .97) * (1 - inner), '#ff9c84')
        for q, o, n_ in ey:                                                                                                  # dark socket, light lid
            w_ = (t.w - o) / K
            t.paint(INK, sm(np.hypot(w_ @ fr.dir(0, 1, -.42) / .150, w_ @ fr.dir(0, .42, 1) / .085), 1.15, .85) * (np.linalg.norm(w_, axis=1) < .2))
        for q in (1, -1):
            no = fr(q * .066 * wide * snout, .885, .080 * high)
            t.paint(INK, sm(np.linalg.norm((t.w - no) * [1, 1, 1.3], axis=1) / K, .034, .022)).raise_(-.01, sm(np.linalg.norm(t.w - no, axis=1) / K, .036, .01))
        t.paint('#3a0618', inner * 1.0)
        if over:
            over(t, x, f, z)
    m.add(g.brush(paint), bone)
    # jaw
    g = hull(fr, section(JAW2, wide, high, snout), 4, 3)

    def jp(t):
        x, f, z = fr.loc(t.w)
        t.paint(t.ramp(z / high, [(-.24, throat[1]), (-.17, throat[2]), (-.13, cols[1]), (-.07, cols[2])]))
        y = (f / .13) % 1
        lowm = sm(z / high, -.135, -.160)
        t.shade(.55, sm(y, .84, 1) * lowm, '#7a2a30').raise_(.006, y * lowm)
        t.shade(.8, t.band(z / high, -.140, .018, .004), '#3a0424')
        t.paint('#3a0618', (t.n @ fr.z > .5) * (f > -.12) * (np.abs(x) < .13))
        t.paint('#7a1630', (t.n @ fr.z > .5) * sm(np.abs(x), .045 * wide, .025 * wide) * (f > -.1) * sm(f, .72, .4))
    m.add(g.surface('smooth').brush(jp), jaw)
    for q, o, n_ in ey:                                                                                                       # eye: a glowing lens with a slit
        g = ball((.088 * K, .050 * K, .033 * K), 18, 10).aim(o + n_ * .010 * K, n_, fr.dir(0, 1, -.42))

        def eye(t, o=o, n_=n_, q=q):
            d = (t.w - o) / K; a = d @ fr.dir(0, 1, -.42); b = d @ fr.dir(0, .42, 1)
            t.paint(t.ramp(b, [(-.035, el['eye']), (.030, '#ff9a2a' if el in (EMBER, STONE) else el['k1'])]))
            t.paint('#14060c', sm(np.abs(a - .01) + .20 * np.abs(b), .012, .007))
        m.add(g.paint(el['eye']).use('glow:' + el['eye']).brush(eye), bone)
    if blades:
        bc = plate_cols or PLATE
        for q in (1, -1):                                                                                                    # a hard brow that sweeps back into a point; a blade at the cheek
            m.add(scute(fr(q * .085 * wide, .36, .125 * high), fr.dir(q * .30, -1, .34 * high), fr.dir(q * .50, .25, 1), .92 * K * blades, .25 * K, el, bend=-14, curl=16, cols=bc, trim=trim, base=.30, wide=.42, crest=.26, thick=.034 * K), bone)
            m.add(scute(fr(q * .150 * wide, .24, -.055 * high), fr.dir(q * .30, -1, -.06), fr.dir(q, .1, .05), .74 * K * blades, .25 * K, el, bend=-20, curl=10, cols=bc, trim=trim, base=.25, wide=.5, crest=.22, thick=.030 * K), bone)
    if teeth:
        T = []
        for q in (1, -1):
            for f, L, r in ((.88, .15, .024), (.66, .075, .018), (.44, .105, .021)):
                w = np.interp(f, [r_[0] for r_ in SKULL2], [r_[4][0] for r_ in SKULL2]) * wide * (1 + (snout - 1) * float(sm(f, .1, .6))) * .93
                T.append((bone, fr(q * w, f, lipz(f) * high + .012), fr(q * w * .97, f + .012, lipz(f) * high - L * .5), fr(q * w * .93, f - .01, lipz(f) * high - L), r))
            for f, L, r in ((.78, .12, .020), (.55, .070, .016)):
                w = np.interp(f, [r_[0] for r_ in JAW2], [r_[2][0] for r_ in JAW2]) * wide * (1 + (snout - 1) * float(sm(f, .1, .6)))
                T.append((jaw, fr(q * w, f, -.10 * high), fr(q * w * 1.03, f, -.075 * high + L * .5), fr(q * w * 1.02, f - .015, -.075 * high + L), r))
        for b, p0, p1, p2, r in T:
            m.add(tube([p0, p1, p2], [r * K, r * .75 * K, .002], 8, 3, sharp=180).grad(IV1, IV2, 'z').use('bone').surface('smooth'), b)
    return fr


def c_edge(x):
    return np.clip(x, 0, 1)


# ---------------------------------------------------------------- wings
def wing_bones(m, W, parent, sides=('.L',)):
    """W: dict(shoulder, elbow, wrist, tips=[...]) in metres for the left side. Bones: warm, wfore, whand, wf1a wf1b ... (.L, then mirror_bones)."""
    m.bone('warm.L', W['shoulder'], W['elbow'], parent)
    m.bone('wfore.L', W['elbow'], W['wrist'], 'warm.L')
    k = unit(np.mean([np.asarray(t) for t in W['tips']], 0) - W['wrist'])
    m.bone('whand.L', W['wrist'], np.asarray(W['wrist']) + k * .15, 'wfore.L')
    for i, tip in enumerate(W['tips']):
        R = rib_(W, i)
        mid = R[len(R) // 2]
        m.bone(f'wf{i + 1}a.L', W['wrist'], mid, 'whand.L')
        m.bone(f'wf{i + 1}b.L', mid, R[-1], f'wf{i + 1}a.L')


def rib_(W, i, n=17):
    """Finger i as a soft bow from the wrist to its tip."""
    a, b = np.asarray(W['wrist'], float), np.asarray(W['tips'][i], float)
    k = np.linspace(0, 1, n)[:, None]
    bow = np.asarray(W.get('bow', (0, 0, .16)), float) * np.linalg.norm(b - a)
    return a + (b - a) * k + bow * (4 * k * (1 - k)) * (1 - .35 * k)


def wing(m, W, paint, el=EMBER, mirror=True, r=.05, scallop=.17, res=12, cross=8, sag=.10, thick=.0, arm=None, bone_paint=None, claw_=True, root_w=None, arm_cols=(C0, C1, C2, C3)):
    """One wing: arm, fingers, and one skin over everything between them and the flank (W['flank'] = where the last panel ends on the body;
    W['trail'] = end of the panel edge that leaves the elbow)."""
    P = {k: np.asarray(W[k], float) for k in ('shoulder', 'elbow', 'wrist', 'flank', 'trail')}
    n = len(W['tips'])
    ribs, wts = [], []
    for i in range(n):
        R = rib_(W, i); u = np.linspace(0, 1, len(R))
        ribs.append(R)
        wts.append(lambda u, i=i: {'whand.L': 1 - sm(u, 0, .12), f'wf{i + 1}a.L': sm(u, 0, .12) * (1 - sm(u, .38, .62)), f'wf{i + 1}b.L': sm(u, .38, .62)})
    k = np.linspace(0, 1, 17)[:, None]
    ribs.append(P['elbow'] + (P['trail'] - P['elbow']) * k + A(0, 0, -.06) * (4 * k * (1 - k)))
    wts.append(lambda u: {'wfore.L': .55 * (1 - sm(u, .1, .9)), 'warm.L': .45 + .55 * sm(u, .1, .9)})
    ribs.append(P['shoulder'] + (P['flank'] - P['shoulder']) * k)
    par = root_w or m.bones['warm.L'][2]
    wts.append(lambda u: {'warm.L': .5 * (1 - sm(u, 0, .4)), par: .5 + .5 * sm(u, 0, .4)})
    V, F, PP, WW = [], [], [], {}
    rows = 0
    cen = np.mean(ribs[:n], (0, 1))
    for i in range(len(ribs) - 1):
        for j, t in enumerate(np.linspace(0, 1, cross + 1)):
            u = np.linspace(0, 1, res + 1)
            s_ = math.sin(pi * t)
            uu = u * (1 - scallop * s_)
            at = lambda R: np.stack([np.interp(uu, np.linspace(0, 1, len(R)), R[:, q]) for q in range(3)], 1)
            pa, pb = at(ribs[i]), at(ribs[i + 1])
            p = pa * (1 - t) + pb * t
            e = ribs[i + 1][-1] - ribs[i][-1]; nn = unit(np.cross(ribs[i][-1] - ribs[i][0], e)); nn = nn if nn[1] > 0 else -nn
            p = p + nn * (sag * s_ * uu * np.linalg.norm(e))[:, None]
            V.append(p); PP.append(np.stack([np.full(res + 1, i + np.clip(t, .001, .999)), np.zeros(res + 1), u], 1))
            wa, wb = wts[i](uu), wts[i + 1](uu)
            for b in {*wa, *wb}:
                WW.setdefault(b, {})[rows] = wa.get(b, 0) * (1 - t) + wb.get(b, 0) * t
            if j:
                a0, a1 = (rows - 1) * (res + 1), rows * (res + 1)
                F += [(a0 + q, a0 + q + 1, a1 + q + 1, a1 + q) for q in range(res)]
            rows += 1
    V = np.vstack(V); PP = np.vstack(PP)
    g = Geo(V, F, mat='skin', sharp=180); g.p0 = PP
    nr = g.normals()
    w = {b: np.concatenate([np.broadcast_to(d.get(i, 0.), res + 1) for i in range(rows)]) for b, d in WW.items()}
    # two sheets that meet at the rim
    N = len(V); rim = sm(PP[:, 2], 1.0, .97)[:, None]
    G = Geo(np.vstack([V + nr * thick / 2 * np.maximum(rim, .15), V - nr * thick / 2 * np.maximum(rim, .15)]), F + [tuple(i + N for i in q[::-1]) for q in F], mat='skin', sharp=180)
    G.p0 = np.vstack([PP, PP]); G.w = ('map', {b: np.concatenate([x, x]) for b, x in w.items()}, 0)
    if not thick:                                                                        # one sheet, seen from both sides: twice the paint for each metre
        G = Geo(V, F, mat='skin', sharp=180); G.p0 = PP; G.w = ('map', w, 0)
    m.add(G.paint(C2).surface('smooth').brush(paint), mirror=mirror)
    bp = bone_paint or horn((C1, C2, C3), 0.001)
    for i in range(n):
        g = tube(ribs[i], [r * .62 * (1 - q) ** .8 + .007 for q in np.linspace(0, 1, 17)], 9, 1, sharp=180)
        kk = np.clip(g.p0[:, 2] / g.p0[:, 2].max(), 0, 1)
        g.w = ('map', wts[i](kk), 0)
        m.add(g.paint(C1).use('bone').surface('smooth').brush(bp), mirror=mirror)
    g = melt([limb_tube([P['shoulder'], (P['shoulder'] + P['elbow']) / 2 + A(0, 0, .02), P['elbow']], arm or [r * 2.1, r * 1.9, r * 1.15], 14, 5),
              limb_tube([P['elbow'], (P['elbow'] + P['wrist']) / 2 + A(0, 0, .02), P['wrist']], [r * 1.2, r * 1.15, r * .85], 14, 5), ball(r * 1.05, 14, 10).move(*P['wrist'])], r * .34, 4, 2200)
    ax = Skin(Axis([P['shoulder'], P['elbow'], P['wrist']], [r * 1.9, r * 1.2, r * .9], n=(0, -.6, 1), scales=9, belly=1.0, mirror=True))
    m.add(g.brush(hide(ax, el, cols=arm_cols, belly=None, keep=.62)), bones=['warm.L', 'wfore.L'], power=6, mirror=mirror)
    if claw_:
        d = unit(P['wrist'] - P['elbow'])
        m.add(claw(P['wrist'] + d * r * .6, unit(d + A(0, -.6, .5)), A(0, -1, -.3), r * 4.2, r * .55), 'wfore.L', mirror=mirror)
    return ribs


# ---------------------------------------------------------------- feet
def foot(m, at, bone, r=.075, L=.30, yaw=0., toes=3, spread=26, back=True, cl=None, mirror=True, skinp=None, claw_l=.17, heel=None):
    """Three strong toes and a back toe with claws, painted with broad ring scales. at = the ankle joint, r its girth. -> parts to melt into the leg"""
    at = np.asarray(at, float); g0 = A(at[0], at[1], 0)
    out = []
    a0 = math.radians(yaw)
    for i in range(toes):
        a = a0 + math.radians((i - (toes - 1) / 2) * spread)
        d = A(sin(a), -cos(a), 0)
        k = 1 if i == (toes - 1) / 2 else .88
        tip = g0 + d * (L * k + r) + UP * r * .50
        out.append(limb_tube([at, g0 + d * (r * .8) + UP * r * 1.15, g0 + d * (L * .55 * k + r) + UP * r * .95, tip], [r * .9, r * .95, r * .66, r * .50], 12, 4))
        m.add(claw(tip + UP * r * .22, d + UP * .16, -UP, claw_l * k, r * .46, cl), bone, mirror=mirror)
    if back:
        d = A(-sin(a0), cos(a0), 0); tip = g0 + d * (L * .55) + UP * r * .62
        out.append(limb_tube([at, g0 + d * L * .25 + UP * r * 1.2, tip], [r * .8, r * .6, r * .42], 10, 4))
        m.add(claw(tip + UP * r * .2, d + UP * .14, -UP, claw_l * .7, r * .36, cl), bone, mirror=mirror)
    return out


# ---------------------------------------------------------------- a whole body
def leg_bones(m, name, pts, parent):
    """pts = hip, knee, hock, toe on the left. -> the three bones, for planter()"""
    B = [f'{name}thigh.L', f'{name}shin.L', f'{name}foot.L']
    for i, b in enumerate(B):
        m.bone(b, pts[i], pts[i + 1], B[i - 1] if i else parent)
    return tuple(B), tuple(b[:-1] + 'R' for b in B)


def body_weights(v, spine, SP, names, legs):
    """Exact weights: along the spine from bone to bone (names from tail tip to neck), legs where they are nearer than the trunk."""
    r = spine.where(v)
    stops = [float(spine.where(np.asarray(p, float)[None])[0][0]) for p in SP]
    k = np.interp(r[0], stops, np.arange(len(SP)))
    w = {}
    for i, b in enumerate(names):
        a = 1 if i == 0 else sm(k, i - .5, i + .5); z = 0 if i == len(names) - 1 else sm(k, i + .5, i + 1.5)
        w[b] = w.get(b, 0) + np.broadcast_to(a - z, len(k)).astype(float)
    for name, pts, rad in legs:
        pts = [np.asarray(p, float) for p in pts]
        ax = Axis(pts, rad, n=(1, 0, .1), mirror=True)
        ql = ax.where(v)[2]
        L = sm(r[2] - ql, -.35, .45) * sm(np.abs(v[:, 0]), .02, .12) 
        if not isinstance(name, str):                                                       # a side neck: its bones (left names) by the way along it
            sk = np.interp(ax.where(v)[0], [float(ax.where(p[None])[0][0]) for p in pts], np.arange(len(pts)))
            for q, s in ((1, '.L'), (-1, '.R')):
                me = L * (v[:, 0] * q > 0)
                for b in w:
                    w[b] = w[b] * (1 - me)
                for i, b in enumerate(name):
                    a = 1 if i == 0 else sm(sk, i - .5, i + .5); z = 0 if i == len(name) - 1 else sm(sk, i + .5, i + 1.5)
                    w[b[:-2] + s] = (a - z) * me
            continue
        for q, s in ((1, '.L'), (-1, '.R')):
            me = L * (v[:, 0] * q > 0)
            u = v * [q, 1, 1]
            d = []
            for a, b in zip(pts[:3], pts[1:]):
                ab = b - a; t = np.clip(((u - a) @ ab) / (ab @ ab), 0, 1); d.append(np.linalg.norm(u - a - t[:, None] * ab, axis=1) + 1e-3)
            d = np.array(d); x = (d.min(0) / d) ** 6; x /= x.sum(0)
            for b in w:
                w[b] = w[b] * (1 - me)
            for n, y in zip(('thigh', 'shin', 'foot'), x):
                w[f'{name}{n}{s}'] = y * me
    return ('map', w, 0)


def beast(m, SP, SR, names, legs, paint, extra=(), scales=16, belly=.72, voxel=.034, smooth=7, tris=14000, sides=28, necks=()):
    """Trunk with neck and tail, and pairs of legs, melted into one painted skin.
    legs: [dict(name, pts=(hip, knee, hock, toe), r=[radii of hip, thigh, knee, calf, hock, ball], foot=dict(...) or None, n=out direction, scales)]
    necks: [dict(bones=[left names], pts=, r=[(w, h) ...], n=back directions, scales=)] = pairs of side necks.
    paint(skin) -> painter. -> (geo, spine axis, skin)"""
    spine = Axis(SP, SR, scales=scales, belly=belly, name='spine')
    parts, axes = [limb_tube(SP, SR, sides, 6)], [spine]
    info = []
    for g in legs:
        H, K, O, T = (np.asarray(p, float) for p in g['pts'])
        r = g['r']; mean = lambda q: float(np.mean(q))
        for q in (1, -1):
            f = A(q, 1, 1)
            back = unit(np.cross(A(1, 0, 0), O - K)) * .03
            parts.append(limb_tube([H * f + UP * .08, H * f + (K - H) * f * .45, K * f, K * f + (O - K) * f * .42 + back, O * f, T * f + UP * .05], r, 18, 5))
        if g.get('foot') is not None:
            for x in foot(m, A(T[0], T[1] + .02, r[-1] * 2 if np.isscalar(r[-1]) else r[-1][0] * 2), g['name'] + 'foot.L', **g['foot']):
                parts += [x, x.mirrored()]
        rad = [mean(r[1]), mean(r[2]), mean(r[4]) * 1.3, mean(r[5]) * 3.2]               # wide at the ball, so that the toes belong to the leg
        axes.append(Axis([H, K, O, T], rad, n=g.get('n', (1, -.2, .2)), scales=g.get('scales', 11), belly=1, mirror=True))
        info.append((g['name'], g['pts'], rad))
    for g in necks:
        t = limb_tube(g['pts'], g['r'], 22, 7)
        parts += [t, t.mirrored()]
        rr = np.asarray(g['r'], float); rr = rr.mean(1) if rr.ndim == 2 else rr
        axes.append(Axis(g['pts'], rr, n=np.asarray(g['n'], float), scales=g.get('scales', 13), belly=belly, mirror=True))
        info.append((g['bones'], g['pts'], rr))
    body = melt(parts + list(extra), voxel, smooth, tris)
    sk = Skin(*axes)
    body.w = body_weights(body.v, spine, SP, names, info)
    m.add(body.brush(paint(sk)))
    return body, spine, sk


def serpent(m, P, R, N, names, stops, paint, scales=15, belly=.70, sides=24, res=9):
    """One long coil as a clean tube. P, R, N: points from tail to head, radii, where the back looks. names: bones from tail to head, each holding
    the stretch between two of the control points numbered in stops (len(names) + 1). -> (geo, axis)"""
    ax = Axis(P, R, n=np.asarray(N, float), scales=scales, belly=belly, res=res, name='spine')
    g = tube(P, R, sides, res, sharp=180).paint(C2).use('skin').surface('smooth')
    at_ = [float(ax.S[min(i * res, len(ax.S) - 1)]) for i in stops]
    k = np.interp(g.p0[:, 2], at_, np.arange(len(at_)))
    w = {}
    for i, b in enumerate(names):
        a = 1 if i == 0 else sm(k, i - .5, i + .5); z = 0 if i == len(names) - 1 else sm(k, i + .5, i + 1.5)
        w[b] = np.broadcast_to(a - z, len(k)).astype(float)
    g.w = ('map', w, 0)
    m.add(g.brush(paint(Skin(ax))))
    return g, ax


def curls(t, c, col, L, at=1.25, every=.85, size=.26, width=.030, deep=None, from_=.05, to=.95, seed=0):
    """Rolled clouds along the flank: spirals with a long tail, one after the other. L = length of the axis in metres."""
    x = c.s * L; k = np.floor(x / every); u = x - (k + .5) * every
    v = (c.aa - at) * np.maximum(c.r, .05); f = np.clip(c.r / .30, .35, 1.2)
    q = size * f
    rad = np.hypot(u, v); th = np.arctan2(v, u) / (2 * pi) % 1
    pitch = q / 1.9
    d = np.abs((rad / pitch - th + .5) % 1 - .5) * pitch
    line = sm(d, width * f * .55 + .004, width * f * .55 - .004) * sm(rad, q * 1.06, q * .98) * (rad > .02 * f)
    tail = np.abs(v + q * .98 * cos(np.clip((u) / (every * .62), -1, 1) * pi * .5) ** 1) if False else np.abs(v - q * .95 + .25 * (u - 0) ** 2 / every)
    line = np.maximum(line, sm(tail, width * f * .55 + .004, width * f * .55 - .004) * (u > -q * .1) * (u < every * .52))
    m_ = line * (c.k == 0) * (c.s > from_) * (c.s < to) * c.edge
    if deep:
        t.shade(.5, np.clip(sm(rad, q * 1.3, q * .9) * (c.k == 0) * (c.s > from_) * (c.s < to), 0, 1) * .6, deep)
    t.paint(col, m_).raise_(.007, m_)
    return m_


def lock_(o, d, nrm, L, W, cols, bend=22, curl=-40, tip=.9):
    """One great flame of a mane: broad, pointed, painted with three soft strands."""
    g = petal(o, d, nrm, L, W, bend, bud(13, tip, .55, .35), .05 * L ** .5, -.25, 14, curl, .02)

    def fn(t):
        k = np.clip(t.z / L, 0, 1); x = t.x / (W * .5)
        t.paint(t.ramp(k, [(0, cols[0]), (.45, cols[1]), (.85, cols[2]), (1, cols[3])]))
        y = np.abs(((x * (1.3 + .8 * k) + .12 * sin(k * 7)) * 1.5 + .5) % 1 - .5)
        t.shade(.5, sm(y, .10, .02) * sm(k, 1, .7), cols[0]).light(.25, sm(y, .30, .5) * .8).raise_(.006, y * 2)
    return g.use('skin').surface('smooth').brush(fn)


def fx_bolt(m, n, cols, H=4.2, seed=2, w=.075, al=.95):
    """One steady bolt that stands from the sky to the ground (no flicker): a bright core in a soft sleeve, with one branch."""
    fxb(m, n)
    rs = np.random.RandomState(seed)
    z = np.linspace(0, H, 9); x = np.append([0], np.cumsum(rs.uniform(.12, .34, 8) * np.array([1, -1] * 4))); x -= np.linspace(0, x[-1], 9) * .4
    P = np.stack([x, .3 * x[::-1] - .3 * x[-1], z], 1)
    B = np.array([P[4], P[4] + A(.35, .1, -.35), P[4] + A(.30, .1, -.75), P[4] + A(.62, .15, -1.2)])
    for Q, k in ((P, 1), (B, .6)):
        for r, c, a in ((2.4, cols[1], .35), (1, cols[0], al)):
            rr = w * r * k * np.linspace(.6, 1.1, len(Q)); rr = rr if k == 1 else rr[::-1]
            g = tube(Q + REST, rr, 7, 1, sharp=180).paint(c, a)
            m.add(g.use('fx'), n)


# ---------------------------------------------------------------- movement
def planter(m, L, feet, live=None):
    """live(act, f) that plants feet. feet: {(upper, lower, end): {frame: (dx, dy, dz[, pitch])}}: where the stance has it, plus an offset; None = free."""
    st = human.Act(m, 1, {})
    st.P, st.D = st.poses[0], {}
    rest = {}
    for tri in (feet or {}):
        h, k, e = (Vector(st.at(b, st.h[b])) for b in tri)
        pole = (k - h) - (e - h) * ((k - h).dot(e - h) / max((e - h).length_squared, 1e-9))
        rest[tri] = (e.copy(), pole.normalized(), st.d(tri[2]).to_quaternion())

    def run(a, f):
        if live:
            live(a, f)
        for tri, ks in (feet or {}).items():
            fr = sorted({0: (0, 0, 0), L: (0, 0, 0), **ks}.items())
            x = [q[0] for q in fr]; y = np.array([[*(v or (0, 0, 0)), 0][:4] for _, v in fr], float); w = [0. if v is None else 1. for _, v in fr]
            o = [float(pchip(x, list(y[:, i]), float(f))) for i in range(4)]; g = float(pchip(x, w, float(f)))
            e, pole, W = rest[tri]
            if g > .02:
                T = e + Vector(o[:3])
                free = Vector(a.at(tri[2], a.h[tri[2]])); fw = a.d(tri[2]).to_quaternion()
                T = free.lerp(T, g); Wq = fw.slerp(Quaternion((1, 0, 0), math.radians(o[3])) @ W, g)
                a.reach(*tri, T, pole, Wq)
    return run


def move(m, name, L, keys, feet=None, soft=(), live=None, loop=False, step=2, **ev):
    """A clip. keys as in the kit (rotations on top of the stance); feet: see planter(); soft: chains that swing behind."""
    m.clip(name, L, human.Act(m, L, keys, planter(m, L, feet, live), soft, loop, step).done(), loop=loop, **ev)


def at_pose(m, pose, bone, p):
    """Where point p of a bone lies in a pose given as keys."""
    a = human.Act(m, 1, {0: pose, 1: pose})
    a.P, a.D = a.poses[0], {}
    return np.array(a.at(bone, p))


def wag(bones, frames, amp, axis=2, lag=2, taper=0.0):
    """Keys for a wave that runs down a chain: frames {f: value}, each bone `lag` frames later."""
    K = {}
    for i, b in enumerate(bones):
        for f, v in frames.items():
            r = [0, 0, 0]; r[axis] = v * amp * (1 + taper * i)
            K.setdefault(max(0, f + lag * i), {})[b] = tuple(r)
    return K


def merge(*ks):
    out = {}
    for K in ks:
        for f, p in K.items():
            for b, v in p.items():
                o = out.setdefault(int(f), {}).get(b)
                if o is None:
                    out[int(f)][b] = dict(v) if isinstance(v, dict) else dict(rot=v)
                else:
                    v = v if isinstance(v, dict) else dict(rot=v)
                    for w, x in v.items():
                        o[w] = tuple(np.add(o[w], x)) if w in o and w != 'scale' else x
    return out


# ---------------------------------------------------------------- effects: few, soft, clear in shape
REST = A(0, 0, .5)
off = lambda p: tuple(np.asarray(p, float) - REST)


def fxb(m, n, d=UP, L=.4):
    return m.bone(n, REST, REST + unit(d) * L, 'root' if 'root' in m.bones else None)


def fx_ring(m, n, cols, R=1.0, w=.26, al=.85):
    """A flat ring on the ground that widens and fades by getting thin."""
    fxb(m, n)
    a = np.linspace(0, 2 * pi, 49); r = R * np.array([1 - w, 1 - w * .45, 1 - w * .1, 1])
    P = np.stack([np.stack([q * cos(a), q * sin(a), 0 * a], 1) for q in r], 1) + REST
    g = Geo(P.reshape(-1, 3), [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(48) for j in range(3)], mat='fx', sharp=181)
    g.col[:, :3] = np.tile([rgb(cols[2]), rgb(cols[1]), rgb(cols[0]), rgb(cols[1])], (49, 1)); g.col[:, 3] = np.tile([0, al * .5, al, 0], 49)
    m.add(g, n)


def fx_drop(m, n, cols, L=.6, r=.13, al=.92, shape='flame', layers=2):
    """A flying piece that points along -Y: a flame, a shard or a curl, soft at the tail."""
    fxb(m, n, FRONT)
    for i in range(layers):
        k = 1 - .38 * i
        if shape == 'shard':
            g = tube([(0, .55 * L * k, 0), (0, 0, 0), (0, -.45 * L * k, 0)], [.004, r * k, .004], 6, 1, sharp=20)
        else:
            g = tube([(0, .85 * L * k, 0), (.02, .40 * L * k, .03), (0, 0, 0), (0, -.22 * L * k, 0)], [.003, r * .55 * k, r * k, .02], 9, 3, sharp=180)
        y = g.v[:, 1]
        g.col[:, :3] = ramp([(0, cols[0]), (.4, cols[1]), (1, cols[2])], sm(y, -.2 * L, .7 * L) if i == 0 else 0 * y)
        g.col[:, 3] = al * (sm(y, .8 * L, .05 * L) if i == 0 else sm(y, .5 * L, .0))
        m.add(g.move(*REST).use('fx'), n)


def fx_shards(m, n, cols, num=7, R=.55, H=1.0, seed=1, al=.96, sides=6, lean=.45):
    """A cluster of crystals growing out of the ground."""
    fxb(m, n)
    rs = np.random.RandomState(seed)
    for i in range(num):
        a = 2 * pi * i / max(num - 1, 1) + rs.uniform(-.2, .2); q = 0 if i == num - 1 else 1
        d = unit(A(cos(a) * lean * q, sin(a) * lean * q, 1)); h = H * (1 if not q else rs.uniform(.5, .8)); r = .13 * H * (1.15 if not q else rs.uniform(.6, .9))
        o = REST + A(cos(a), sin(a), 0) * R * q * rs.uniform(.6, 1) - d * .08
        g = crystal(r, h, sides, .42, .7, seed + i)
        k = g.v[:, 2] / h
        g.col[:, :3] = ramp([(0, cols[2]), (.5, cols[1]), (1, cols[0])], k); g.col[:, 3] = al
        m.add(g.aim(o, d, (cos(a), sin(a), 0)).use('fx', 5), n)


def fx_arc(m, n, cols, R=1.4, a0=-75, a1=70, w=.34, al=.9):
    """A clean crescent for a blow, in the plane x-y, the open side towards +Y."""
    fxb(m, n, FRONT)
    m.add(crescent(R, a0, a1, w, cols, 40, al).aim(REST, UP, A(0, 1, 0)), n)


def fx_curl(m, n, cols, R=.5, al=.9, turns=1.4, w=.12):
    """A rolled cloud line (storm), standing upright, seen from both sides."""
    fxb(m, n)
    k = np.linspace(0, 1, 40); a = 2 * pi * turns * k
    rr = R * (1 - .82 * k); P = np.stack([rr * cos(a), 0 * a, rr * sin(a)], 1) + REST
    g = tube(P, w * R * (1.2 - .7 * k) * np.minimum(1, .15 + k * 8), 8, 1, sharp=180)
    q = np.append(np.repeat(np.linspace(0, 1, (len(g.v) - 2) // 8), 8), [0, 1])
    g.col[:, :3] = ramp([(0, cols[2]), (.4, cols[1]), (1, cols[0])], q); g.col[:, 3] = al
    m.add(g.use('fx'), n)


def fly(K, names, f0, a, b, life=9, lag=1.2, arc=.0, big=1.0, spread=.25, seed=3, n=None):
    """Pieces leave a one after the other and reach b."""
    rs = np.random.RandomState(seed); a, b = np.asarray(a, float), np.asarray(b, float)
    for i, nm in enumerate(names):
        o = rs.uniform(-1, 1, 3) * spread; f = int(round(f0 + lag * i)); mid = (a + b) / 2 + o * .8 + UP * arc
        d = b + o * [1, 1, .6] - a; yaw = math.degrees(math.atan2(d[0], -d[1])); pit = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
        rot = (-pit, 0, yaw)
        s = big * (.8 + .4 * rs.rand())
        show(K, nm, (f, .35 * s, off(a), rot), (f + life // 2, s, off(mid), rot), (f + life, 1.05 * s, off(b + o * [1, 1, .6]), rot), (f + life + 3, .05, off(b + o * [1, 1, .6] + d * .04), rot))
    return K


# ---------------------------------------------------------------- the warriors
class Knight(Human):
    """A human whose shells can be painted: shell(..., art=painter)."""

    def shell(s, field, *a, art=None, **kw):
        super().shell(field, *a, **kw)
        s._wear[-1]['art'] = art
        return s

    def _shell(s, *a, art=None, **kw):
        g = super()._shell(*a, **kw)
        if g is not None and art is not None:
            g.brush(art)
            if g.mat == 'bone':
                g.tile('lacquer', plain=True)
        return g

    def axes(s, n=17):
        """Axes of trunk and limbs, a = 0 on the back (trunk) and on the outside (limbs)."""
        P = s.P; U = s.U
        T = Axis([A(0, P['hips'][1], P['hips'][2] - .75 * U), P['hips'], P['waist'], P['chest'], P['neck']], np.array([.78, .74, .58, .68, .40]) * U, n=(0, 1, 0), scales=n, belly=1)
        arm = Axis([P['shoulder'], P['elbow'], P['wrist'], P['palm']], np.array([.26, .21, .15, .16]) * U, n=(.6, .5, .6), scales=9, belly=1, mirror=True)
        leg = Axis([P['thigh'], P['knee'], P['ankle']], np.array([.40, .27, .18]) * U, n=(1, 0, 0), scales=11, belly=1, mirror=True)
        return Skin(T, arm, leg)


def mail(skin, el, cols=None, front=None, scale=1.0, low=None):
    """Scale mail: small dark scales with light tips, rows as on the dragon. front: (dark, light) of the smooth plates down the belly (trunk only)."""
    cols = cols or (('#16060f', '#2e0a1a', '#4a0f22', '#7a1c2e') if DUEL[0] else ('#3c0a1c', '#7a1226', '#a81e2c', '#cf3a34'))

    def fn(t):
        c = skin.where(t)
        k = .5 + .35 * t.n[:, 2] - .25 * t.n[:, 1]
        t.paint(t.ramp(k, [(.05, cols[0]), (.4, cols[1]), (.7, cols[2]), (1, cols[3])]))
        t.shade(.5, sm(t.hollow, .25, .85), '#3a0430')
        r, rim, n = tiles(t, c.aa * c.N / (2 * pi), c.v / scale, 3)
        q = c.edge * np.where(c.k == 1, .30, 1.)                                             # the arms stay calm
        t.shade(.62, rim * q, '#2a0424').light(.24, sm(r, .6, .95) * q, '#ff9c84').shade(.2, (n > .75) * q, '#3a0430').raise_(.007, r * q)
        if front:
            m_ = t.soft((c.aa - .74 * pi) * c.r, .005) * (c.k == 0) * (1 if low is None else t.wz > low)
            y = (c.v * .5 - .12 * cos((c.aa - pi) * 2)) % 1
            t.shade(.8, t.band((c.aa - .74 * pi) * c.r, -.004, .026, .005) * (c.k == 0) * (1 if low is None else t.wz > low), INK)
            t.paint(t.ramp(y, [(0, front[0]), (.2, front[1]), (1, front[2])]), m_).raise_(.008, y * m_)
    return fn


def lacquer(el, cols=(C0, C1, C2, C3), axis=2, lo_=None, hi_=None, ridge=None, over=None, band=None):
    """A plate of dragon armour: crimson lacquer from dark to light, a soft light on its shoulder, large faint scales in the dark part.
    ridge: a line of the partner colour down the middle; band: (from, to) in own height 0..1, a painted border in the partner colour."""
    def fn(t):
        w = t.w[:, axis]; a, b = (w.min() if lo_ is None else lo_), (w.max() if hi_ is None else hi_)
        k = (w - a) / max(b - a, 1e-6)
        t.paint(t.ramp(.55 * k + .45 * (t.n[:, 2] * .5 + .5), [(.02, cols[0]), (.35, cols[1]), (.65, cols[2]), (.95, cols[3])]))
        t.shade(.4, sm(t.hollow, .3, .9), '#3a0430')
        if band:
            for y0, y1 in band:
                e = t.band(k, (y0 + y1) / 2, y1 - y0, .02)
                t.paint(t.ramp(k * 0 + sm(t.n[:, 2], -.4, .8), [(0, el['k1']), (1, el['k3'])]), e).raise_(.006, e)
        t.light(.20, sm(t.n[:, 2], .45, .95), '#ffb8a0')
        if over:
            over(t, k)
    return fn


def wing_cape(m, el, length=4.0, width=1.0, flare=1.0, panels=4, z=132, over=None, cols=(C1, C2, '#e8606a'), z_off=.10, tail=.16):
    """A cape cut from the wing of the dragon: panels between finger bones, a scalloped rim, painted with the same skin as the wing."""
    n0 = len(m.parts)
    hem = lambda u: 1 - tail * math.sin(pi * (((u + 1) / 2 * panels) % 1)) ** .8 if abs(u) < .999 else 1.0
    m.cape((C1, C2), length, width, flare, folds=panels, trim=None, z=z, hem=hem, off=z_off)
    g = m.parts[-1]
    u = np.linspace(-1, 1, 73); q = np.linspace(0, 1, 28)
    uu = np.concatenate([np.tile(np.concatenate([u, [1], u[::-1], [-1]]), 28), [0, 0]]); qq = np.concatenate([np.repeat(q, 148), [0, 1]])
    g.p0 = np.stack([np.clip((uu + 1) / 2 * panels, .001, panels - .001), 0 * uu, qq], 1)
    g.use('skin').surface('smooth').brush(wing_skin(cols, hem=el['k3'], over=over, veins=6))
    P = g.v[:28 * 148].reshape(28, 148, 3); W = {b: v[:28 * 148].reshape(28, 148) for b, v in g.w[1].items()}
    for i in range(panels + 1):                                                          # the fingers of the wing
        j = int(round(i / panels * 72))
        L = P[:, j] + A(0, .012, 0)
        c = tube(L, np.linspace(.040, .012, 28) * m.U, 8, 1, sharp=180)
        kk = np.clip((len(c.v) - 2) // 8, 1, None)
        ix = np.clip(np.append(np.repeat(np.arange(kk) - 3, 8), [0, 27]), 0, 27)
        c.w = ('map', {b: v[ix, j] for b, v in W.items()}, 0)
        m.add(c.paint(el['k2']).use('bone').surface('smooth').brush(horn((el['k1'], el['k2'], el['k3']), .001)))
    return g


CASQUE = [(-.64, .16, (.10, .14), (.17, .02), (.13, -.14), (.06, -.18), -.18), (-.42, .47, (.22, .43), (.41, .16), (.41, -.20), (.20, -.30), -.30),
          (-.06, .59, (.26, .56), (.475, .28), (.49, -.02), (.30, -.06), -.06), (.26, .53, (.24, .51), (.42, .30), (.455, .11), (.30, .08), .08),
          (.50, .385, (.185, .375), (.305, .24), (.34, .085), (.20, .06), .06), (.74, .275, (.125, .265), (.205, .16), (.205, .01), (.12, .0), .0),
          (.90, .175, (.075, .165), (.125, .07), (.105, -.075), (.05, -.08), -.08), (.96, .06, (.03, .055), (.05, .0), (.04, -.07), (.02, -.075), -.075)]


def dragon_helm(m, el, horns, eye=None, hornpaint=None, over=None, cols=(C0, C1, C2, C3), long=1.0, plate=True, brow=1.0, face=None):
    """A closed helmet: over a dark visor with glowing eyes sits the upper skull of the dragon, its beak above the brow of the wearer, its face plate,
    its brow ridges and its horns. horns: [(points in heads from the middle of the head, radius in heads)] for the left side."""
    U, hc = m.U, m.HC
    F = m.helm((cols[0], cols[1], cols[1]), eye=eye or el['eye'], trim=None, slant=.50, slit=1.05, brow_=(cols[0], cols[1]), visor=face[-2:] if face else ('#4a0e22', '#a8283a') if DUEL[0] else (el['k1'], el['k3']), crest=False, holes=False,
               keel=.10, muzzle=.10, jaw=.34, brow=.02, wide=.93, top=.50)

    def visor(t):
        x, y, z = ((t.w - hc) / U).T
        a = face or (('#1e0814', '#4a0e22', '#a8283a') if DUEL[0] else (el['k0'], el['k2'], el['k3']))
        t.paint(t.ramp(z, [(-.5, cols[0]), (-.2, cols[1]), (.1, cols[2])]))
        e = .15 + .22 * sm(z, -.48, -.05) - np.abs(x)
        pm = t.soft(e * U, .005) * sm(y, .05, -.05)
        t.shade(.8, t.band(e * U, -.003, .020, .004) * sm(y, .05, -.05), INK).paint(t.ramp(z, [(-.5, a[0]), (-.25, a[1]), (0, a[2])]), pm)
        for i in range(4):                                                                   # breathing slits
            t.shade(.85, sm(np.abs(z + .20 + .075 * i + .35 * np.abs(x)), .016, .008) * sm(np.abs(x), .04, .06) * sm(np.abs(x), .24, .20) * pm, INK)
    F._shell_art = visor
    fr = Frame(hc, U, 0)
    rows = [(f * (long if f > .1 else 1), [(0, a), b, c, d, e, (0, g)]) for f, a, b, c, d, e, g in CASQUE]
    up = [hull(fr, rows)]
    for q in (1, -1):
        up.append(tube([fr(q * .09, .78 * long, .27), fr(q * .24, .50, .385), fr(q * .37, .20, .47), fr(q * .43, -.16, .47)], np.array([.030, .055, .070, .045]) * U * brow, 12, 4, sharp=180))
    g = melt(up, .034 * U, 3, 3000)

    def paint(t):
        x, f, z = fr.loc(t.w); ax = np.abs(x)
        t.paint(t.ramp(.5 * t.n[:, 2] + .5 * sm(z, -.2, .6), [(-.1, cols[0]), (.25, cols[1]), (.6, cols[2]), (1, cols[3])]))
        r, rim, n = tiles(t, np.arctan2(x, z + .25) / .22, (f - .3) / -.17, 4)
        on = c_edge(t.soft((-.02 - f) + (n - .5) * .20, .02))
        t.shade(.6, rim * on, '#3a0424').light(.26, sm(r, .55, .95) * on, '#ff9c84').raise_(.006, r * on)
        d = np.hypot((f - .40) / .150, (z - .235 + .55 * (f - .40)) / .046)                    # the eye of the dragon, painted under its brow
        sd = (np.abs(t.n @ fr.x) > .15) * (0. if DUEL[0] else 1.)
        t.paint(INK, sm(d, 1.5, 1.2) * sd).paint(el['eye'], sm(d, 1.0, .88) * sd).paint(INK, sm(np.abs(f - .40), .022, .012) * sm(d, 1.0, .9) * sd)
        if plate:
            w = np.interp(f, [-.10, .10, .45, .80, .97], [.02, .17, .165, .105, .05])
            e = (w - ax) * U
            pm = t.soft(e, .005) * (t.n @ fr.z > -.3)
            t.shade(.8, t.band(e, -.002, .022, .005) * (t.n @ fr.z > -.3), INK)
            t.paint(t.ramp(f, [(-.1, el['k1']), (.35, el['k2']), (.9, el['k3'])]), pm).raise_(.008, pm)
            for q in (.06, .24, .42):
                t.paint(el['k0'], sm(np.abs(f - q - ax * 1.1), .026, .010) * pm * sm(ax, .15, .09) * .85)
        lipz = np.interp(f, [r_[0] for r_ in CASQUE], [r_[4][1] for r_ in CASQUE])
        rimm = sm(z - lipz, .065, .045) * (f > -.1)
        t.paint(t.ramp(f, [(0, el['k1']), (.9, el['k3'])]), rimm).raise_(.005, rimm)
        for q in (1, -1):
            no = np.linalg.norm(np.stack([x - q * .075, f - .90 * long, z - .13], 1), axis=1)
            t.paint(INK, sm(no, .040, .026))
        if over:
            over(t, x, f, z)
    m.add(g.use('bone').tile('lacquer', plain=True).brush(paint), 'head')
    hp = hornpaint or horn((el['k0'], el['k1'], el['k2'], el['k3'], el['k3']), 7)
    for P, r in horns:
        m.add(curve_horn([hc + A(*p) * U for p in P], r * U, 12, 6).brush(hp), 'head', mirror=True)
    return F


_fs0 = human.Form._shell if '_shell' in human.Form.__dict__ else Human._shell


def _form_shell(f, *a, **kw):
    kw.pop('art', None)
    g = Human._shell(f, *a, **kw)
    if g is not None and f.__dict__.get('_shell_art'):
        g.brush(f.__dict__['_shell_art'])
    return g


human.Form._shell = _form_shell


def slim(m, body=.45, cords=.6):
    """Thins the dense cuts of the body and the hidden parts of a warrior before the build; weights follow. Call it by m.slim = (..)."""
    make = m._make_object

    def lean(name, parts):
        for g in parts:
            k = sum(len(f) - 2 for f in g.f)
            if g.fx or k < 900 or getattr(g, 'keep', False):
                continue
            v0, w0 = g.v.copy(), g.w
            g.decimate(int(max(700, k * (body if g.mat != 'metal' else cords))))
            if w0[0] == 'map':
                kd = KDTree(len(v0))
                for i, v in enumerate(v0):
                    kd.insert(v, i)
                kd.balance()
                ix = np.array([kd.find(v)[1] for v in g.v])
                g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)
        return make(name, parts)
    m._make_object = lean


def dragon_shoe(m, el, claws=True, big=1.28):
    """Boots like a dragon's foot: dark ring scales, three ivory claws painted on the toes."""
    n0 = len(m.parts)
    m.shoes(C0, INK, shaft=None, trim=None)
    P, U = m.P, m.U
    an, to = P['ankle'], P['toe']; d = unit((to - an) * [1, 1, 0]); L = np.linalg.norm((to - an)[:2]); sd = np.cross(UP, d)

    def paint(t):
        w = np.stack([np.abs(t.wx), t.wy, t.wz], 1) - an
        f, x = w @ d / L, w @ sd / U
        t.paint(t.ramp(.6 * sm(t.wz, 0, .5 * U) + .4 * sm(t.n[:, 2], -.5, 1), [(0, el['deep']), (.45, C0), (.8, C1), (1, C2)]))
        y = (f * 4.2 + t.wz / U * 1.2) % 1
        t.shade(.55, sm(y, .12, .0) + sm(y, .94, 1), INK).raise_(.006, y)
        for q in (-1, 0, 1):
            e = .042 * sm(f, 1.55, 1.05) - np.abs(x - q * .082 * (1 - .25 * sm(f, 1, 1.4)) + .008)
            c = sm(e, -.004, .006) * (f > .96) * (t.wz > .035 * U)
            t.paint(t.ramp(f, [(.96, el['k1']), (1.15, el['k3'])]), c).raise_(.008, c)
    for g in m.parts[n0:]:
        if DUEL[0]:
            c = an * [np.sign(g.v[:, 0].mean()), 1, 0]
            g.v = c + (g.v - c) * [big, big, 1 + (big - 1) * .5]
        g.decimate(1300)
        g.surface('smooth').brush(paint)


def dome(m, q, el, r=.46, layers=2, drop=.0, over=None, flat=.80, cols=(C0, C1, C2, C3), mark=True):
    """A shoulder guard: one great scale over a smaller one, painted, with the sign of the family on its top."""
    U, n = m.U, '.L' if q > 0 else '.R'
    c = m.P['shoulder'] * [q, 1, 1]
    for i in range(layers):
        R = r * (1 - .16 * i) * U
        e = unit(A(q * (.55 + .35 * i), 0, .84 - .40 * i))
        k = np.linspace(0, 1.25, 9)
        pf = [(R * sin(v), R * flat * cos(v)) for v in k] + [((R - .035 * U) * sin(v), (R - .035 * U) * flat * cos(v)) for v in k[::-3]]
        g = lathe(pf, 36, 1, 180)
        a = np.arctan2(g.v[:, 0], -g.v[:, 1]); rad = np.hypot(g.v[:, 0], g.v[:, 1]) / R
        x_ = g.v @ A(1, 0, 0) / R                                                      # +x points out over the arm after aim(): pull it to a blunt point
        g.v[:, 0] *= 1 + .22 * sm(x_ * 0 + rad, .5, 1) * (np.abs(np.sin(a)) ** 6)
        o = c + A(q * (.02 + .11 * i), 0, -.12 - .15 * i + drop) * U
        g.aim(o, e, FRONT)
        top = o + e * R * flat

        def paint(t, e=e, o=o, R=R, top=top, i=i):
            h = (t.w - o) @ e / (R * flat)
            t.paint(t.ramp(h, [(.25, cols[0]), (.5, cols[1]), (.75, cols[2]), (1, cols[3])]))
            v = (h - .30) * R
            t.shade(.8, t.band(v, .030 * U, .020 * U, .004), INK)
            b = t.soft(.024 * U - v, .004)
            t.paint(t.ramp(t.n[:, 2], [(-.5, el['k1']), (.7, el['k3'])]), b).raise_(.006, b)
            if i == 0 and mark:
                sign(t, top, e, up=(0, 1, .0), size=r * U * .95, col=el['k3'] if cols[2] == C2 else C2, edge=el['deep'], mirror=False)
            t.light(.2, t.band(h, .82, .10, .05), '#ffb8a0')
            if over:
                over(t, h)
        m.add(g.use('bone').surface('smooth').tile('lacquer', plain=True).brush(paint), 'upper' + n)


# ---- the same armour for every warrior, in the colours of the pair
def breast_art(m, el, col=GOLD1, keel=1.0, back=.95):
    """Belly plates of the dragon as a keel down the breastplate; the sign of the family on the back."""
    U, zc = m.U, m.P['chest'][2]

    def fn(t, k):
        x, y, z = t.wx, t.wy, t.wz
        v = (z - zc) / U; fr = (t.n[:, 1] < .1)
        w = (.10 + .26 * sm(v, -.6, .9)) * U * keel
        pm = t.soft(w - np.abs(x), .005) * fr
        t.shade(.8, t.band(w - np.abs(x), -.004, .026, .005) * fr, INK)
        q = (v * 2.2 + np.abs(x) / U * 1.5) % 1
        t.paint(t.ramp(q, [(0, el['k1']), (.2, el['k2']), (1, el['k3'])]), pm).raise_(.010, pm * q)
        sign(t, (0, y.max(), zc + .42 * U), (0, 1, .1), size=back * U, col=col, edge=el['deep'], mirror=False)
    return fn


def greave_art(m, el):
    P, U = m.P, m.U

    def fn(t, k):
        v = (P['knee'][2] - t.wz) / U
        x = np.abs(np.abs(t.wx) - np.interp(t.wz, [P['ankle'][2], P['knee'][2]], [P['ankle'][0], P['knee'][0]]))
        w = .16 * U * sm(v, 1.5, .1); f = (t.n[:, 1] < 0)
        pm = t.soft(w - x, .005) * f
        q = (v * 2.4 - x / U * 2) % 1
        t.shade(.8, t.band(w - x, -.004, .022, .005) * f, INK)
        t.paint(t.ramp(q, [(0, el['k0']), (.2, el['k1']), (1, el['k2'])]), pm).raise_(.008, pm * q)
        t.shade(.35, sm(v, .6, 1.7), C0)
    return fn


def armour(m, el, trim=None, mail_n=17, legs=True, col=GOLD1, keel=1.0, off_=0.0, shoulders=.48, layers=2, cols=(C0, C1, C2, C3), over=None, mark=True):
    """Scale mail from neck to sole, breastplate, vambraces, greaves, gloves, dragon shoes, gorget, shoulder scales: ten pieces, all painted."""
    P, trim = m.P, trim or el['k2']
    SK = m.axes(mail_n)
    m.shell((lambda c: lo(c.headless, 140.6 - c.z, (1.04 - c.sh) * 37)) if legs else (lambda c: lo(c.headless, 140.6 - c.z, c.z - 88)), .010, C2, None, mat='skin', relax=1, art=mail(SK, el, front=(el['k0'], el['k1'], el['k2']), low=m.M(A(0, 0, .985))[2]))
    bust = lambda c: 131.5 - c.z - .15 * np.maximum(c.ax - 8.0, 0) ** 1.35
    m.shell(lambda c: lo(c.z - 109.5 + .5 * np.maximum(9 - c.ax, 0) * (c.y < 0), bust(c), c.trunk + 1), .040 + off_, C2, trim, mat='bone', relax=14, trim_r=.012, art=lacquer(el, cols, over=over or breast_art(m, el, col, keel)))
    m.shell(lambda c: lo((c.fo - .16) * 24, (1.02 - c.fo) * 24, c.arm), .034 + off_, C2, trim, mat='bone', lift=lambda c: .06 * smoothstep(c.fo, .55, .16), art=lacquer(el, cols, lo_=P['wrist'][2], hi_=P['elbow'][2]))
    m.gaunt = lacquer(el, cols=(el['deep'], C0, C1, C2))
    m.shell(lambda c: lo(c.hand + 1.5, 60), .018, C0, None, mat='skin', relax=1, art=m.gaunt)
    if legs:
        m.shell(lambda c: lo((c.sh + .06) * 37 + 3 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.97 - c.sh) * 37, c.leg), .044 + off_, C2, trim, mat='bone', art=lacquer(el, over=greave_art(m, el)))
        dragon_shoe(m, el)
    m.gorget((C0, C2), 1, trim, point=2.6)
    for q in (1, -1):
        dome(m, q, el, shoulders, layers, cols=cols, mark=mark)


def scale_kilt(m, el, z0=99.5, length=1.35, flare=.42, gap=1.0, hem=None, rows=.20, n=18, over=None, trim=None, **kw):
    """A coat of great painted scales from the belt down."""
    P, U = m.P, m.U
    top = m.M(A(0, 0, z0 / 100))[2]

    def fn(t):
        v = (top - t.wz) / U
        r, rim, k = tiles(t, np.arctan2(t.wx, -(t.wy - P['hips'][1])) / (2 * pi) * n, -v / rows, 7)
        q = sm(v, 0, length)
        t.paint(t.ramp(q, [(0, '#2e0a1a'), (.5, '#5a1024'), (1, C1)] if DUEL[0] else [(0, C1), (.5, C2), (1, C2)])).shade(.6, rim, '#1a0414' if DUEL[0] else '#3a0424').light(.24, sm(r, .6, .95), '#ff7a58').raise_(.009, r)
        if over:
            over(t, v, q)
    m.skirt(z0, length, flare, gap=gap, pleats=kw.pop('pleats', 6), deep=.03, col=(C1, C2), trim=trim or el['k2'], inside=C0, line=False, off=kw.pop('off', .06), nb=8, seg=kw.pop('seg', 64), hem=hem, **kw)
    g = [g for g in m.parts if g.mat == 'cloth'][-1].use('skin').surface('smooth').brush(fn)
    return g


def bond(g, **w):
    """Fixed shares of several bones for a rigid plate: bond(g, chest=.5, upper_L=.5)."""
    n = len(g.v); g.w = ('map', {b.replace('_L', '.L').replace('_R', '.R'): np.full(n, float(x)) for b, x in w.items()}, 0)
    return g


def regalia(m, el, size=1.0, shoulder=((1.0, .42, .78, 1.25, .80), (1.0, .10, .28, .95, .70)), collar=.95, hips=1.15, elbow=.75, knee=.70, trim=None, gem=None, cols=PLATE, legs=True):
    """The armour that makes a duellist: great swept shoulder plates (dx, dy, dz, length, width in heads), a collar that hides the neck, hip plates,
    blades at elbow and knee, one gem in the breast."""
    P, U = m.P, m.U * size; u = m.U
    kw = dict(el=el, cols=cols, trim=trim)
    for q, s_ in ((1, 'L'), (-1, 'R')):
        c = P['shoulder'] * [q, 1, 1]
        for i, (x, y, z, L, W) in enumerate(shoulder):
            d = unit(A(q * x, y, z)); o = c + A(q * (.16 + .20 * i), .02, .34 - .26 * i) * u - d * .20 * U
            m.add(bond(scute(o, d, A(-q * z, -.35, abs(x)), L * U, W * U, bend=26, curl=22, base=.55, wide=.34, crest=.20, thick=.07 * U, **kw), **{'chest': .55 - .25 * i, 'upper_' + s_: .45 + .25 * i}))
        if collar:
            o = P['neck'] * [0, 1, 1] + A(q * .30, .10, -.10) * u
            m.add(scute(o, A(q * .42, .22, 1), A(q, .25, -.2), collar * U, .74 * U, bend=-10, curl=26, base=.7, wide=.3, crest=.08, thick=.045 * U, **kw), 'chest')
        if hips:
            for a, L in ((62, 1.0), (128, .92)):
                r = math.radians(a); n = A(q * sin(r), -cos(r), .15)
                o = P['hips'] * [0, 1, 1] + A(q * sin(r) * .92, -cos(r) * .70, .34) * u
                m.add(scute(o, unit(A(n[0] * .50, n[1] * .40, -1)), n, hips * L * U, .72 * U, bend=-6, curl=18, base=.62, wide=.45, crest=.16, thick=.05 * U, **kw), 'hips')
        if elbow:
            d = unit(P['elbow'] - P['wrist']) * [q, 1, 1]
            m.add(scute((P['elbow'] * [q, 1, 1]) - d * .42 * U + A(q * .05, .16, 0) * u, unit(d + A(q * .22, .55, 0)), A(q * .5, 1, .1), elbow * U, .40 * U, bend=-8, curl=12, base=.55, wide=.3, crest=.3, thick=.05 * U, **kw), 'fore.' + s_)
        if knee and legs:                                                                     # one great plate from the instep to over the knee
            a0, k0 = P['ankle'] * [q, 1, 1], P['knee'] * [q, 1, 1]
            up_ = k0 - a0; h = np.linalg.norm(up_)
            m.add(scute(a0 + up_ * .10 + A(0, -.21, 0) * u, unit(up_) + A(0, -.06, 0), A(q * .15, -1, 0), h * (1 + knee * .28), .60 * U, bend=-4, curl=-10, base=.5, wide=.62, crest=.22, thick=.05 * U, cup=-.55, **{k: v for k, v in kw.items()}), 'shin.' + s_)
    if gem:
        a = m.spot(0, 127.0)
        if a is not None:
            m.jewel((a[0] + a[1] * .07 * u, a[1], None), .13 * size, gem, trim or el['k2'], 0, 1.35, 'chest')


# ---------------------------------------------------------------- a whole winged dragon in one call
def paw(m, at, d, bone, r=.05, L=.17, cl=None, spread=34):
    """A raised claw: three toes that reach along d. -> tubes to melt into the leg (left side)"""
    at, d = np.asarray(at, float), unit(d); sd = unit(np.cross(d, UP)); out = []
    for i in (-1, 0, 1):
        e = unit(d + sd * math.tan(math.radians(spread)) * i)
        out.append(limb_tube([at - d * r, at + e * L * .5 + UP * r * .5, at + e * L], [r * 1.1, r * .85, r * .60], 10, 4))
        m.add(claw(at + e * L * .92, e + A(0, 0, -.1), -UP, L * 1.05, r * .55, cl), bone, mirror=True)
    return out


def drake(m, E, SP, SR, fr, HL, FL, W, rh, rf, foot_h, foot_f, paint, wingpaint, headkw=None, wingkw=None, tris=9500, voxel=.030, scales=16, hang=None, extra=(), belly=.71):
    """Spine of 11 points (4 hips, 5 trunk, 6 chest, 7.. neck), two pairs of legs, wings, head. foot_f None = raised claws that reach along `hang`.
    -> Bag(neck, tail, hind, front, wings(a, f, h, s), bend(x, z, head))"""
    m.bone('root', (0, 0, 0), (0, 0, .3))
    m.bone('hips', SP[4], SP[5], 'root'); m.bone('chest', SP[5], SP[6], 'hips')
    N, T = m.chain('neck', SP[6:], 'chest'), m.chain('tail', SP[4::-1], 'hips')
    m.bone('head', SP[10], fr(0, .5, .1), N[-1]); m.bone('jaw', fr(0, -.12, -.06), fr(0, .7, -.10), 'head')
    hind, front = leg_bones(m, 'h', HL, 'hips'), leg_bones(m, 'f', FL, 'chest')
    wing_bones(m, W, 'chest')
    m.mirror_bones()
    ex = list(extra)
    if foot_f is None:
        for x in paw(m, FL[3], hang, 'ffoot.L', float(np.mean(rf[-1])) * 1.05, float(np.mean(rf[-1])) * 3.4, foot_h.get('cl')):
            ex += [x, x.mirrored()]
    beast(m, SP, SR, [*T[::-1], 'hips', 'chest', *N], [dict(name='h', pts=HL, r=rh, foot=foot_h, n=(1, -.2, .3), scales=10), dict(name='f', pts=FL, r=rf, foot=foot_f, n=(1, -.2, .3), scales=10)],
          paint, scales=scales, belly=belly, tris=tris, voxel=voxel, sides=26, extra=ex)
    wing(m, W, wingpaint, E, **{**dict(res=10, cross=7), **(wingkw or {})})
    head(m, fr, el=E, **(headkw or {}))
    wings = lambda a, f=0, h=0, s=0: merge({0: both('warm', 0, a, s)}, {0: both('wfore', 0, f, 0)}, {0: both('whand', 0, h, 0)}, {0: {k: v for i in range(1, len(W['tips']) + 1) for k, v in both(f'wf{i}b', 0, a * .2, 0).items()}})[0]
    bend = lambda x, z=0, hd=0: {**{b: (x * k, 0, z / 4) for b, k in zip(N, (.6, 1, 1, 1))}, 'head': (hd, 0, z / 4)}
    return Bag(neck=N, tail=T, hind=hind, front=front, wings=wings, bend=bend)


# ---------------------------------------------------------------- stone: agate rings, amber veins, crystals
def agate(t, d, el, w=.030, mask=1.):
    """Rings of a cut geode where d (metres from the edge of the hollow, positive inside) runs inwards: bark, cream, amber, dark heart."""
    q = d + t.noise(.18, 6, 2) * .010
    i = np.clip(q / w, 0, 5.999)
    cols = np.array([rgb(c) for c in (el['deep'], '#f6d9a0', el['k1'], '#fff0cc', el['k2'], el['deep'])], np.float32)
    m = t.soft(q, .004) * mask
    t.paint(cols[i.astype(int)], m).raise_(-.010, sm(q, 0, w * 5) * mask).raise_(.012, t.band(q, w * .4, w, .006) * mask)
    return m


def veins(t, c, el, size=.44, seed=4, width=.030, mask=1., wob=.05):
    """Broad glowing cracks between a few great plates."""
    q = np.stack([t.wx, t.wy, t.wz], 1) + np.stack([t.noise(.22, seed + e, 2) for e in (1, 2, 3)], 1) * wob
    _, rim, k = t.cells(size, seed, on=(np.abs(q[:, 0]), q[:, 1], q[:, 2]), jitter=.75)
    d = rim * size * .5
    m = np.asarray(mask, np.float32)
    t.shade(.55, sm(d, width * 2.4, width * .6) * m, '#3a0418')
    v = sm(d, width * .62, width * .30) * m
    t.paint(t.ramp(d, [(0, el['k3']), (width * .35, el['k2']), (width * .7, el['k1'])]), v).raise_(-.010, sm(d, width * 1.2, 0) * m)
    return v


def gem_(o, d, h, r, el, seed=0, sides=6):
    """One great crystal: painted from a dark foot to a light tip, a bright edge on each facet."""
    g = crystal(r, h, sides, .36, .78, seed)
    a0 = np.linspace(0, 2 * pi, sides, endpoint=False)

    def fn(t):
        k = np.clip(t.z / h, 0, 1); a = np.arctan2(t.y, t.x) % (2 * pi / sides) / (2 * pi / sides)
        t.paint(t.ramp(k + .10 * a, [(0, el['k0']), (.35, el['k1']), (.75, el['k2']), (1.05, el['k3'])])).light(.55, sm(np.abs(a - .5), .40, .48) * sm(k, .05, .4), '#fffbe8')
        t.light(.30, sm(np.abs((k * 1.3 + a * .5) % 1 - .5), .10, .02) * .7, '#fff4d0')
    g = g.aim(o - unit(d) * h * .10, d, FRONT).use('gem').surface('smooth').brush(fn).tile('crystal', plain=True)
    return g


# ---------------------------------------------------------------- fire: obsidian over embers, black horns with gold rings
FIRE = dict(k0='#7a1e08', k1='#e8641c', k2='#ffb23c', k3='#ffe9b0', eye='#ffd23c', deep='#24101c')
OBS = ('#1c0c18', '#3a1826', '#6a2a34')


def black_horn(ring=((.22, .055), (.52, .040)), tip='#e8935a'):
    """The horn of the fire pair: black, a warm tip, rolled gold rings painted round it."""
    def fn(t):
        k = np.clip(t.z / top_(t.z), 0, 1)
        t.paint(t.ramp(k, [(0, '#1a0e18'), (.5, '#3a2430'), (.82, '#8a4a3a'), (1, tip)])).light(.22, sm(t.n[:, 2], .2, .9), '#ffd8b0')
        for at, w in ring:
            b = t.band(k, at, w, .004)
            t.shade(.8, t.band(k, at, w * 1.5, .004), INK).paint(t.ramp(t.n[:, 2], [(-.6, '#a8641e'), (.6, '#ffd870')]), b).raise_(.010, b)
    return fn


def ember_wing(seed=0):
    """Outer rim of a wing that glows like paper about to catch fire: orange, then a thin line of gold; dark tongues run up between the fingers."""
    def fn(t, a, u, P, m):
        x = np.abs(a - .5)
        h = u + .10 * sin(a * 2 * pi * 2 + P * 1.7) * sm(m, .0, .2) + t.noise(.26, 4 + seed, 2) * .04
        t.paint(t.ramp(h, [(.62, '#d8401c'), (.80, '#f58a28'), (.97, '#ffcf5a')]), sm(h, .60, .84))
    return fn


def obsidian(t, field, el, size=.62, seed=5, width=.034):
    """A few great plates of black glass with embers burning in the joints between them. field: mask 0..1 where they lie."""
    q = np.stack([np.abs(t.wx), t.wy, t.wz], 1) + np.stack([t.noise(.30, seed + e, 2) for e in (1, 2, 3)], 1) * .05
    _, rim, k = t.cells(size, seed, on=tuple(q.T), jitter=.7)
    d = rim * size * .5
    f = np.asarray(field, np.float32)
    t.paint(t.ramp(t.n[:, 2] * .5 + .5 + (k - .5) * .16, [(.1, OBS[0]), (.55, OBS[1]), (1, OBS[2])]), f)
    t.light(.30, sm(d, .10, .06) * sm(d, .035, .05) * f * sm(t.n[:, 2], -.1, .6), '#ff9a6a')
    v = sm(d, width, width * .55)
    t.paint(t.ramp(d, [(0, '#fff0a8'), (width * .35, '#ffb52e'), (width * .8, '#e8501c')]), v * f).raise_(.014, (1 - v) * f)
    rimf = sm(f, .02, .35) * sm(f, .98, .65)
    t.paint('#f58a28', rimf)
    return v


def fx_flame(m, n, cols, H=1.2, r=.24, al=.95, seed=0):
    """A flame that stands on the ground: a full foot, a bowed tip, a bright heart in it and a small tongue beside it."""
    fxb(m, n)
    s = 1 if seed % 2 else -1
    for (x, y), h, w, c, a in (((0, 0), 1., 1., cols[1:], .82), ((0, -.05 * H), .58, .55, cols[:2], al), ((s * .20 * H, .03), .52, .50, cols[1:], .82)):
        P = [(x, y, -.04), (x + s * .05 * H * h, y, .22 * H * h), (x - s * .07 * H * h, y, .58 * H * h), (x + s * .10 * H * h, y, H * h)]
        g = tube(np.array(P) + REST, [r * .55 * w, r * w, r * .52 * w, .004], 7, 2, sharp=180)
        k = (g.v[:, 2] - REST[2]) / (H * h)
        g.col[:, :3] = ramp([(0, c[0]), (.35, c[0]), (.9, c[1])], k); g.col[:, 3] = a * sm(k, 1.02, .55) * .75 + a * .25
        m.add(g.use('fx'), n)


def stand_up(K, n, p, f0, f1, s=1.):
    """A flame grows at p, breathes and goes out by growing thin."""
    m_ = (f0 + f1) // 2
    show(K, n, (f0, (.5 * s, .5 * s, .08 * s), off(p)), (f0 + 5, (s, s, 1.08 * s), off(p)), (m_, (.94 * s, .94 * s, .92 * s), off(p)), (f1, (s, s, 1.05 * s), off(p)), (f1 + 7, (.15 * s, .15 * s, .7 * s), off(np.asarray(p) + UP * .25 * s)))


def fx_vein(m, n, P, cols, w=.16, al=.95):
    """A piece of a burning crack in the floor along P: a white-hot heart in a red bed, pointed at both ends. The bone lies at its start and points at its end, so that it can be drawn open."""
    P = np.asarray(P, float); m.bone(n, P[0], P[0] + unit(P[-1] - P[0]) * .4, 'root')
    k = np.linspace(0, 1, 25); s = np.append(0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))); Q = np.stack([np.interp(k * s[-1], s, P[:, i]) for i in range(3)], 1)
    side = unit(np.cross(UP, P[-1] - P[0])); ww = w * (.35 + .65 * np.minimum(1, 6 * np.minimum(k, 1 - k))) * (1 + .22 * sin(k * 23))
    for q, c, a, z in ((1.9, (cols[2], cols[2]), .8, 0), (1., (cols[0], cols[1]), al, .012)):
        X = [Q + side * (ww * q * u)[:, None] + UP * z for u in (-1, 0, 1)]
        g = Geo(np.vstack(X), [(u * 25 + i, u * 25 + i + 1, u * 25 + i + 26, u * 25 + i + 25) for u in range(2) for i in range(24)], mat='fx', sharp=181)
        g.col[:, :3] = np.repeat([rgb(c[1]), rgb(c[0]), rgb(c[1])], 25, 0); g.col[:, 3] = a if q == 1 else np.repeat([.0, a, .0], 25)
        m.add(g, n)


def fx_slab(m, n, cols, dark, H=1.3, W=.8, T=.24, seed=0):
    """A plate of the floor that the lava has broken off: dark stone, still glowing at its foot and along one edge. It stands on the ground, its broad side to the front."""
    fxb(m, n); rs = np.random.RandomState(seed)
    out = np.array([(-.5, -.12), (.5, -.12), (.58, .45), (.22, 1.), (-.18, .84), (-.52, .5)]) * (W, H) + rs.uniform(-.06, .06, (6, 2)) * W
    c = out.mean(0); v = [(*(c + (p - c) * q), y) for y, q in ((-T / 2, .86), (-T / 2 + .05, 1), (T / 2 - .05, 1), (T / 2, .86)) for p in out]; v = np.array(v)[:, [0, 2, 1]]
    f = [tuple(range(5, -1, -1)), tuple(range(18, 24))] + [(r * 6 + i, r * 6 + (i + 1) % 6, r * 6 + 6 + (i + 1) % 6, r * 6 + 6 + i) for r in range(3) for i in range(6)]
    g = Geo(v + REST, f, mat='fx', sharp=20); g = g.subdiv(1, True)
    z = (g.v[:, 2] - REST[2]) / H; e = z + .10 * np.sin(g.v[:, 0] * 11 + seed)
    g.col[:, :3] = ramp([(0, cols[0]), (.10, cols[1]), (.24, cols[2]), (.36, dark[0]), (.75, dark[1]), (1, dark[2])], e); g.col[:, 3] = 1.
    m.add(g, n)


def fx_breath(m, n, cols, L=4., r0=.12, r1=.8, al=.8, turns=1.6, folds=5, seed=0, part=(0, 1)):
    """One closed stream that widens from the mouth: a soft body with a few long folds that wind once round it. The bone lies in the mouth and points along the stream; it is drawn out along it."""
    fxb(m, n, FRONT); N, S = (26, 30) if part == (0, 1) else (9, 20)       # part: only this share of it, soft at both ends, so that several lie half over one another
    k = np.linspace(*part, N); a = np.linspace(0, 2 * pi, S, endpoint=False)
    for q, c, al_ in ((1, cols, al), (.55, (cols[0], cols[0], cols[1]), al)):
        V_, C = [], []
        for i, u in enumerate(k):
            r = (r0 + (r1 - r0) * u ** .85) * q; w = np.cos(folds * a + turns * 2 * pi * u + seed); end = 1 + .10 * w * u
            V_.append(np.stack([r * end * cos(a), -L * (u - part[0]) * (1 + .05 * w * u), r * end * sin(a)], 1) + REST)
            C.append(np.concatenate([ramp([(0, c[0]), (.55, c[1]), (1, c[2])], np.clip(.5 - .5 * w * (.3 + .7 * u) + .15 * u, 0, 1)), np.full((S, 1), al_ * min(1, .25 + u * 6) * (1 - u ** 5 * .55) * (1 if part == (0, 1) else min(1, .12 + 3.2 * (u - part[0]) / (part[1] - part[0]) if part[0] else 1, .12 + 3.2 * (part[1] - u) / (part[1] - part[0]))))], 1))
        m.add(Geo(np.vstack(V_), [(i * S + j, i * S + (j + 1) % S, (i + 1) * S + (j + 1) % S, (i + 1) * S + j) for i in range(N - 1) for j in range(S)], np.vstack(C), mat='fx', sharp=181), n)
