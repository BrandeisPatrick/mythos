"""The shared kitchen of the Kitchen deck: colours, three materials, painters (crust, crumb, cheese, lettuce, tomato, ham, patty, skin, the checked
cloth), layers of any outline (slab, frill, slices, melted cheese), limbs, eyes with lids, calm effects, and the stacking and falling apart of a
sandwich. See kitchen.md. Posing by hand positions (P, stand) and poured forms (drape) come from the Cake deck."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cake import *                                                               # forge, P, stand, fk, drape, drips, runs, fist, burst, sweep, land
import brush as _B
from forge import _stitch, _to_mesh

CORAL, DEEP, LIGHT, CREAM, WINE = '#ff6a4d', '#d43a28', '#ff9d7e', '#fff2dc', '#8a1f2a'
GOLD, BURNT, CRUMB, HONEY = '#dc9440', '#8a4318', '#ffedc8', '#f4bd68'
CHEESE, CHEESE_D, RED, RED_D, LEAF, LEAF_D, HAM, HAM_D = '#ffcb3a', '#e8921c', '#e8291c', '#9c1016', '#7cc63a', '#2f8a2c', '#ff93a4', '#d9506c'


# ================================================================ materials

def _mk(mat, tile):
    def f(g, fn):
        return g.paint('#ffffff').use(mat).surface('smooth').tile(tile, plain=True).brush(fn)
    return f


matt = _mk('skin', 'stone')                    # crumb, toast, patty, cloth
satin = _mk('skin', 'skin')                    # crust, cheese, skin, lettuce, ham
wet = _mk('bone', 'lacquer')                   # sauce, tomato, eyes, olive


# ================================================================ painters

def lit(t, amount=.25, mask=1.):
    """The soft band of light on the shoulder of a form."""
    t.light(amount, smoothstep(t.n[:, 2], .35, .95) * mask, '#fff1cf')
    return t


def skin_(lo=0., hi=1.2, belly=None, more=None, main=CORAL, deep=DEEP, light=LIGHT, hol=.32):
    """The family's flesh: coral, darker at the feet, cream below. belly: fn(t) -> mask of the cream part."""
    def fn(t):
        k = (t.wz - lo) / (hi - lo)
        t.paint(t.ramp(k + t.n[:, 2] * .22, [(-.2, deep), (.35, main), (.85, main), (1.25, light)]))
        up = smoothstep(t.n[:, 2], -.35, .35)
        r = smoothstep(t.noise(.22, 4, 3, on='w') + .35 * t.n[:, 2], .10, .42) * up                # roasted where the fire reached it, with a broken edge
        t.paint('#d9682c', r * .72).paint('#b04a1c', smoothstep(t.noise(.22, 4, 3, on='w') + .35 * t.n[:, 2], .48, .85) * up * .7)
        f, _ = t.spots(.10, .012, 7, on='w', vary=.7, jitter=.95)
        f = f * smoothstep(t.noise(.3, 9, 1, on='w'), -.1, .4) * up
        t.paint('#ffd9a8', f * .75).raise_(.004, f)
        b = belly(t) if belly else smoothstep(-t.n[:, 2], .45, .8) * .8
        t.paint(t.ramp(k, [(0, '#f3c9a4'), (.7, CREAM)]), b)
        if more:
            more(t)
        t.shade(hol, t.hollow, WINE)
    return fn


def crust(t, mask=1., bake=1., seed=3, up=None, dust=.5):
    """Bread crust: gold where it is thin, brown where the oven caught it, small blisters, a breath of flour."""
    up = t.n[:, 2] if up is None else up
    t.paint(t.ramp(up, [(-1, '#a55f26'), (-.2, '#cf8536'), (.5, '#e39f4c'), (1, '#efb562')]), mask)
    c = np.maximum(smoothstep(t.noise(.34, seed, 2), -.15, .8), smoothstep(up, .55, 1.05) * .75)
    t.paint('#b05c1f', c * .60 * bake * mask).paint('#8a3f14', smoothstep(t.noise(.34, seed, 2), .45, 1.1) * .5 * bake * mask)
    m, k = t.spots(.085, .011, seed + 4, vary=.8, jitter=.95, soft=.006)
    m = m * smoothstep(t.noise(.3, seed + 6, 1), -.1, .4) * mask                      # blisters sit in groups, where the crust was thin
    t.light(.30, m, '#ffdf9c').raise_(.005, m)
    if dust:
        d = smoothstep(t.noise(.42, seed + 9, 3), .28, .75) * smoothstep(up, .0, .8)
        t.paint('#fff0d2', d * .55 * dust * mask)
    t.shade(.45, t.hollow * mask, BURNT)
    return t


def crumb(t, mask=1., seed=5, size=1., tone=CRUMB):
    """The inside of bread: cream, matt, with open holes of very different size, each with a lit lower lip."""
    t.paint(tone, mask)
    t.paint('#f8d79a', smoothstep(t.noise(.2, seed, 2), .1, .9) * .5 * mask)
    a, _ = t.spots(.10 * size, .012 * size, seed, vary=.6, jitter=.95)
    b, _ = t.spots(.21 * size, .032 * size, seed + 3, vary=.5, jitter=.95)
    e = .013 * size
    q, _ = t.spots(.21 * size, .032 * size, seed + 3, on=(t.x + e * .5, t.y + e, t.z + e), vary=.5, jitter=.95)      # light on the lower lip only
    t.light(.45, np.clip(q - b, 0, 1) * mask, '#ffffff')
    m = np.maximum(a, b) * mask
    t.shade(.62, m, '#c07c34').raise_(-.008, m)
    return t


def score(t, d, width, mask=1., seed=2):
    """A baker's cut. d: metres across the cut, 0 in its middle, growing towards the lifted lip. The crumb tore open there."""
    e = t.noise(.07, seed, 2) * width * .16
    m = t.soft(width / 2 - np.abs(d + e), .004) * mask
    t.paint(t.ramp(d / width, [(-.5, '#f7cf86'), (.1, '#ffe9b8'), (.5, '#e2a452')]), m)
    r = np.abs(((d / width + t.noise(.09, seed + 5, 1) * .3) * 2.6) % 1 - .5)
    t.shade(.25, m * smoothstep(r, .34, .5), '#c98a3c')
    lip = t.band(d, width * .60, width * .24, .006) * mask
    t.paint('#8f4716', lip).raise_(.013, lip)
    t.raise_(-.006, m)
    return m


def cheese(lo=None, holes=True, more=None, seed=4):
    """Melted cheese from drape(): t.z is the way to the running edge."""
    def fn(t):
        t.paint(t.ramp(t.n[:, 2], [(-1, '#ee9d20'), (-.1, '#ffbe2e'), (.7, CHEESE), (1, '#ffdc6a')]))
        t.light(.5, t.band(t.z, .055, .03, .02), '#fff0a8')
        t.shade(.32, smoothstep(t.z, .035, 0), '#c8641a')
        if more:
            more(t)
        t.shade(.4, t.hollow, '#b0501c')
    return fn


def sauce(main='#e3261a', deep='#8c0f14', light='#ff6a4a'):
    def fn(t):
        t.paint(t.ramp(t.n[:, 2], [(-1, deep), (0, main), (1, light)]))
        t.light(.55, t.band(t.z, .045, .02, .014), '#ffd9c8')
        t.shade(.4, t.hollow, deep)
    return fn


def meat(t, seed=6):
    """A grilled patty: coarse, dark at the rim, juicy where it broke."""
    t.paint(t.ramp(t.n[:, 2], [(-1, '#5a2413'), (0, '#8c4526'), (1, '#a85932')]))
    d, rim, k = t.cells(.085, seed, jitter=.95)
    t.paint(t.pick(k, ['#7a3a20', '#93492a', '#a65a34', '#8a4226']), .6)
    t.shade(.5, smoothstep(rim, .22, 0), '#3a0f0c').raise_(.012, smoothstep(d, .75, .2))
    t.light(.25, smoothstep(d, .34, .1), '#ffb27a')
    t.shade(.45, t.hollow, '#3a0f0c')


def gingham(t, u, v, size=.07, mask=1.):
    """The checked cloth. u, v in metres; size is one square."""
    a, b = (t.soft(size / 2 - np.abs((q / (2 * size)) % 1 - .5) * 2 * size, .003) for q in (u, v))
    t.paint(CREAM, mask).paint('#ff9f88', np.clip(a + b, 0, 1) * mask).paint(DEEP, a * b * mask)
    w = np.sin((u + v) / size * 6.283 * 1.0) * .5 + .5
    t.light(.10, w * mask, '#ffffff')
    return t


def sash(t, u, v, at, width, size=.07, mask=1.):
    """A checked band laid round a part: hem lines above and below, a shadow under it."""
    m = t.band(v, at, width, .004) * mask
    t.shade(.45, t.band(v, at - .02, width + .03, .02) * mask * (1 - m), WINE)
    gingham(t, u, v - at, size, m)
    h = t.band(np.abs(v - at), width / 2 - .012, .014, .003) * mask
    t.paint(DEEP, h)
    t.raise_(.014, t.band(v, at, width, .012) * mask)
    return m


def cloth(size=.07):
    """For knot() and napkins: checks along the part's own x and z."""
    def fn(t):
        gingham(t, t.x + .5 * size, t.z, size)
        t.shade(.45, t.hollow, WINE)
    return fn


def sesame(t, every=.17, size=.034, seed=2, mask=1., view=None):
    """Sesame seeds: drops that lie flat, each with its shadow; own x, y."""
    c = np.floor(np.stack([t.x, t.y], 1) / every).astype(np.int32)
    best, tone = np.full(len(t.x), 9., np.float32), np.zeros(len(t.x), np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            i, j = c[:, 0] + a, c[:, 1] + b
            h = [_B._hash(i, j, i * 0, seed + e) for e in range(3)]
            dx, dy = t.x - (i + .5 + (h[0] - .5) * .6) * every, t.y - (j + .5 + (h[1] - .5) * .6) * every
            q = h[2] * 6.283
            x, y = dx * np.cos(q) + dy * np.sin(q), -dx * np.sin(q) + dy * np.cos(q)
            d = np.hypot(x / (.60 + .25 * np.clip(-y / size, -1, 1)), y)
            best, tone = np.minimum(best, d), np.where(d < best, h[2], tone)
    m = t.soft(size - best, .003) * mask
    t.shade(.5, t.soft(size * 1.5 - best, .012) * mask * (1 - m), BURNT)
    t.paint('#ffeec4', m).light(.6, t.soft(size * .45 - best, .006) * mask, '#ffffff').raise_(.013, m * np.clip(1 - (best / size) ** 2, 0, 1) ** .5)
    return m


def tomato_cut(t, x, y, r, mask=1., n=5, seed=1):
    """The face of a tomato slice at x, y (arrays about its middle): skin, flesh wall, chambers of clear jelly with seeds."""
    q, a = np.hypot(x, y), np.arctan2(y, x)
    k = q / r
    t.paint(t.ramp(k, [(0, '#ff9a78'), (.3, '#ff6c50'), (.8, '#f2402c'), (.93, '#ff7a58'), (1, '#d01f18')]), mask)
    s = np.abs((a / 6.283 * n + .07 * np.sin(k * 5 + seed)) % 1 - .5) * 2
    ch = t.soft((1 - s) * q * np.pi / n - r * .065, .006) * t.soft(r * .80 - q, .008) * t.soft(q - r * .27, .008) * mask
    t.paint(t.ramp(k, [(.25, '#ff8a34'), (.8, '#e8371c')]), ch).raise_(-.006, ch)
    c, _, h = t.cells(r * .17, seed, jitter=.8, on=(x, y, x * 0))
    sd = t.soft(r * .040 - c * r * .17, .004) * ch
    t.paint('#ffe6a0', sd).raise_(.008, sd)
    t.light(.35, ch * t.band(k, .40, .10, .04), '#ffd9a0')
    return t


def leafy(t, k, u, mask=1.):
    """Lettuce: k 0 at the pale heart, 1 at the frilled rim; u metres round. Veins run out and fork."""
    t.paint(t.ramp(k, [(0, '#eef7b8'), (.45, '#b5e05c'), (.8, LEAF), (1, '#4faa30')]), mask)
    for every, w, lo in ((.26, .020, .0), (.13, .013, .45)):
        d = np.abs(((u + .05 * np.sin(k * 6)) / every) % 1 - .5) * every
        l = t.soft(w * (1.3 - k) - d, .005) * t.soft(k - lo, .05) * mask
        t.paint('#eaf6b4', l * .75).raise_(.006, l)
    t.light(.35, smoothstep(k, .93, 1) * mask, '#e8ff9a')
    t.shade(.5, t.hollow * mask, '#1f5a34')
    return t


def ham_(t, k, u, mask=1.):
    """A slice of cooked ham: k 0 inside, 1 at the rim of fat."""
    t.paint(t.ramp(k + t.noise(.2, 3, 2) * .06, [(0, '#ffb0b8'), (.6, HAM), (.84, '#f9788e'), (.87, '#fff0e2'), (1, '#ffe3cc')]), mask)
    v = np.abs(t.noise(.24, 8, 2))
    t.light(.55, t.soft(.05 - v, .03) * t.soft(.8 - k, .03) * mask, '#fff0ee')
    t.shade(.45, t.hollow * mask, '#a82a4c')
    return t


# ================================================================ outlines and layers

def circle(R, n=72):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.stack([R * np.cos(a), R * np.sin(a)], 1)


def pill(w, l, n=96, p=2.6):
    """A long roll seen from above: half width w, half length l, running along y."""
    a = np.linspace(0, 2 * np.pi, n * 4, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    q = np.stack([w * np.sign(c) * np.abs(c) ** (2 / p), l * np.sign(s) * np.abs(s) ** (2 / p)], 1)
    return even(q, n)


def toast(w, d, n=96):
    """A slice of toast from above: straight sides, rounded corners, the two soft lobes of the tin loaf at the back (+y)."""
    return even(np.array(spline(np.array([(0, -d), (.62, -d), (.93, -d * .96), (1, -d * .82), (.97, -d * .2), (.95, d * .28), (1.07, d * .52), (1.06, d * .84), (.78, d), (.4, d * .97), (0, d * .92),
                                          (-.4, d * .97), (-.78, d), (-1.06, d * .84), (-1.07, d * .52), (-.95, d * .28), (-.97, -d * .2), (-1, -d * .82), (-.93, -d * .96), (-.62, -d), (0, -d)]) * (w, 1), 8))[:-1], n)


def even(q, n):
    """n points at equal distance round a closed outline, running left about the middle."""
    q = np.asarray(q, float)
    if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0:
        q = q[::-1]
    c = np.vstack([q, q[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    u = np.linspace(0, s[-1], n, endpoint=False)
    return np.stack([np.interp(u, s, c[:, i]) for i in (0, 1)], 1)


def out_(o):
    """Normals of an outline, and the way round it."""
    d = np.roll(o, -1, 0) - np.roll(o, 1, 0)
    n = np.stack([d[:, 1], -d[:, 0]], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return n, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))])


def slab(o, prof, wave=None):
    """A layer of any outline. prof: [(k, out, z)...] from the middle of its top over the rim to the middle of its bottom: the outline
    scaled by k, then pushed out by `out` metres. wave: fn(way round 0..1, k) -> (more out, more z)."""
    o = np.asarray(o, float)
    n, s = out_(o)
    s = s / (s[-1] + np.linalg.norm(o[0] - o[-1]))
    rings, own = [], []
    for k, w, z in prof:
        if k <= 1e-6:
            rings.append(np.array([[0, 0, z]]))
            own.append(np.array([[0, 0, z]]))
            continue
        dr, dz = wave(s, k) if wave else (0, 0)
        p = o * k + n * (w + dr)[:, None] if np.ndim(dr) else o * k + n * (w + dr)
        rings.append(np.column_stack([p, np.full(len(o), z) + dz]))
        own.append(np.column_stack([o * k + n * w, np.full(len(o), z)]))
    return _stitch(rings, True, 180, own)


def bun_top(o, h, over=.0, flat=.0, res=5, lip=.05):
    """The dome of a roll with a closed underside."""
    p = spline([(0, 0, h), (.30, 0, h * .985), (.58, 0, h * .88), (.80, 0, h * .68), (.94, 0, h * .42), (1.0, 0, h * .20), (.995, 0, lip * .5), (.955, 0, 0)], res)
    return slab(o, np.vstack([p, [(.6, 0, .0), (0, 0, .0)]]))


def bun_low(o, h, res=4):
    p = spline([(.955, 0, h), (.995, 0, h * .86), (1.0, 0, h * .6), (.965, 0, h * .24), (.86, 0, 0)], res)
    return slab(o, np.vstack([[(0, 0, h), (.6, 0, h)], p, [(.5, 0, 0), (0, 0, 0)]]))


def cutlet(o, h, soft=.45, res=4, wave=None):
    """A layer with a round rim: patty, tomato slice, toast, cucumber."""
    r = h * soft
    p = [(0, 0, h), (.5, 0, h), (.86, -r, h)] + [(1, -r + r * math.sin(a), h - r + r * math.cos(a)) for a in np.linspace(.15, 1.5, res)]
    p += [(1, -r + r * math.cos(a), r - r * math.sin(a)) for a in np.linspace(.07, 1.42, res)] + [(.86, -r, 0), (.5, 0, 0), (0, 0, 0)]
    return slab(o, p, wave)


def frill(o, inner=.6, out=.16, waves=11, amp=.07, thick=.022, droop=.05, seed=1, rows=7, seg=None):
    """A leaf of lettuce (or a fold of ham) between two layers: flat inside, its rim ruffled. Own coordinates: x = way round in
    metres, y = 0 inside .. 1 at the rim, z = height."""
    o = even(o, seg or len(o))
    n, s = out_(o)
    full = s[-1] + np.linalg.norm(o[0] - o[-1])
    a = s / full * 2 * np.pi
    q = np.random.RandomState(seed)
    f1, f2, f3 = q.uniform(0, 6.28, 3)
    w1 = np.sin(a * waves + 1.1 * np.sin(a * 3 + f1) + f2)
    w2 = np.sin(a * (waves * 2 + 1) + f3)
    ln = 1 + .16 * np.sin(a * 5 + f1) + .10 * w2
    rings, own = [], []
    U = 1 - (1 - np.linspace(0, 1, rows)) ** 1.35
    for sgn, us in ((1, U), (-1, U[::-1])):
        for u in us:
            p = o * (inner + (1 - inner) * min(u * 1.6, 1)) + n * (out * max(u - .35, 0) / .65 * ln)[:, None]
            z = (w1 * amp + w2 * amp * .32) * u ** 2.2 - droop * u ** 2
            th = thick / 2 * (1 - .75 * u ** 4)
            rings.append(np.column_stack([p, z + sgn * th]))
            own.append(np.column_stack([s, np.full(len(s), u), z]))
    k, N, f = len(o), len(rings), []
    for i in range(N - 1):
        f += [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for j in range(k)]
    g = Geo(np.vstack(rings), f, sharp=180)
    g.p0 = np.vstack(own)
    g.full = full
    return g


def lettuce(o, **kw):
    g = frill(o, **kw)
    e = g.full / max(round(g.full / .26), 1) / .26
    return satin(g, lambda t: leafy(t, t.y, t.x / e))


def hamfold(o, **kw):
    kw = {**dict(waves=7, amp=.06, thick=.045, droop=.03), **kw}
    return satin(frill(o, **kw), lambda t: ham_(t, t.y, t.x))


def melt(o, prof, run, thick=.034, seg=None, rows=12, **kw):
    """A slice of cheese that melts over the layer below. o: outline of that layer, prof: its [(radius, z)...], run: metres for each point of o or fn(angle)."""
    a = np.arctan2(o[:, 1], o[:, 0]) % (2 * np.pi)
    k = np.argsort(a)
    r = run(a[k]) if callable(run) else np.asarray(run)[k] if np.ndim(run) else run
    return satin(drape(prof, r, rows=rows, thick=thick, outline=np.asarray(o)[k]), cheese(**kw))


def square(side, over=.0, turn=0., soft=.10):
    """-> fn(angle): how far a square slice reaches from the middle; with drape() its corners hang over."""
    def fn(a):
        q = (a - math.radians(turn)) % (np.pi / 2) - np.pi / 4
        r = side / 2 / np.cos(q)
        return np.minimum(r, side / 2 * 1.414 - soft) + over
    return fn


def tomatoes(o_list, h=.09, n=5):
    """Slices of tomato as one part: [(x, y, r, tilt x, tilt y)...]."""
    gs = []
    for x, y, r, tx, ty in o_list:
        g = cutlet(circle(r, 26), h, .5, 3)
        q = g.p0.copy()
        g.rot(tx, ty, 0).move(x, y, 0)
        g.p0 = np.column_stack([q[:, 0] / r, q[:, 1] / r, q[:, 2]])
        gs.append(g)
    R = o_list[0][2]

    def fn(t):
        x, y = t.x * R, t.y * R
        q = np.hypot(x, y)
        face = smoothstep(np.abs(t.n[:, 2]), .5, .75) * t.soft(R * .97 - q, .01)
        t.paint(t.ramp(t.n[:, 2], [(-1, RED_D), (-.2, '#e0281c'), (.5, '#ff5a3e')]))
        t.light(.35, t.band(t.z, h * .62, h * .16, .01), '#ffc0a0')                 # light comes through the thin rim
        tomato_cut(t, x, y, R, face, n)
        t.shade(.45, t.hollow, RED_D)
    return wet(join(gs), fn)


def carve(g, balls, voxel=.022, tris=5000, smooth=3):
    """Round holes cut out of a part: balls = [(x, y, z, r)...]. Comes back as one even skin; its own coordinates are where it lies now."""
    a = bpy.data.objects.new('a', _to_mesh(g))
    bpy.context.collection.objects.link(a)
    cut = []
    for x, y, z, r in balls:
        b = bpy.data.objects.new('b', _to_mesh(ball(r, 28, 18).move(x, y, z)))
        bpy.context.collection.objects.link(b)
        md = a.modifiers.new('cut', 'BOOLEAN')
        md.operation, md.solver, md.object = 'DIFFERENCE', 'EXACT', b
        cut.append(b)
    me = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    out = Geo([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], sharp=180)
    for o in (a, *cut):
        bpy.data.objects.remove(o)
    return fuse([out], voxel, smooth, tris)


def quad(m, front, back, r=(.12, .13, .11, .09), foot=.13, toes=3, turn=(6, 14), lo=0., hi=1., wide=1., long=1.45, paint=None):
    """Four legs. front, back = (hip, knee, ankle) of the left side. Bones fleg1.L .. ffoot.L and bleg1.L .. bfoot.L, feet planted by ik (call plant() after the stance)."""
    for p, pts in (('f', front), ('b', back)):
        h, k, a = (np.asarray(q, float) for q in pts)
        top = h + (h - k) * .25 + (-.10, 0, .02)
        leg(m, [p + 'leg1.L', p + 'leg2.L'], [top, h, k, a], r, tuple(a), foot, p + 'foot.L', toes=toes, turn=turn[p == 'b'], wide=wide, long=long, paint=paint or skin_(lo, hi))


def quad_bones(m, front, back, trunk='hips'):
    for p, pts in (('f', front), ('b', back)):
        m.chain(p + 'leg', pts, trunk if isinstance(trunk, str) else trunk[p], '.L')
        a = np.asarray(pts[2], float)
        m.bone(p + 'foot.L', a, a + (0, -.2, -a[2] * .6), p + 'leg2.L')


FEET = ('fleg.L', 'fleg.R', 'bleg.L', 'bleg.R')


def plant(m):
    for k in FEET:
        p, s = k[0], k[-2:]
        m.ik(k, (p + 'leg1' + s, p + 'leg2' + s, p + 'foot' + s))


def gallop(d, h, out, back=None):
    """Steps for a dash of four feet: out = (off, land) of the bound forward by d, back = the same for the way home."""
    r = {}
    for k in FEET:
        e = 0 if k[0] == 'f' else 2
        a, b = out[0] + e, out[1] + (0 if k[0] == 'f' else 1)
        t = {a: (0, 0, 0), (a + b) // 2: (0, -d * .55, h if k[0] == 'f' else h * 1.15), b: (0, -d, 0)}
        if back:
            c, f = back[0] + (2 if k[0] == 'f' else 0), back[1] + (2 if k[0] == 'f' else 0)
            t.update({c: (0, -d, 0), (c + f) // 2: (0, -d * .5, h * .7), f: (0, 0, 0)})
        r[k] = t
    return r


# ================================================================ limbs, cloth, eyes

def floury(lo, hi, base=None):
    """Skin for a limb on tube(): where it leaves the bread (its first centimetres, own z) it is baked and dusted with flour. lo, hi: from where to where."""
    base = base or skin_(0, 1.2)

    def fn(t):
        base(t)
        e = t.z + t.noise(.07, 5, 2) * .035
        c = smoothstep(e, hi, lo)
        t.paint(t.ramp(t.n[:, 2], [(-1, '#b5692c'), (1, '#e6a650')]), t.soft(hi - e, .015))
        t.paint('#fff0d2', smoothstep(t.noise(.09, 8, 2), -.2, .5) * t.soft(hi - e, .02) * .7)
        t.shade(.4, t.band(e, hi + .012, .024, .010), WINE).raise_(.010, t.soft(hi - e, .015))
    return fn


def paw(s=.16, toes=3, long=1.6, wide=1., lo=0., paint=None):
    """A broad foot: ankle at the origin, sole at z = -s, toes towards -Y. -> (foot, nails)"""
    p = [tube([(0, 0, .8), (0, 0, .1), (0, -.02, -.4)], [.60, .70, .84 * wide], 16, 3),
         tube([(0, .42, -.55), (0, -.1, -.45), (0, -long * .45, -.62)], [(.62, .4), (.92 * wide, .52), (.95 * wide, .36)], 16, 4)]
    tips = []
    for i in range(toes):
        x = (i - (toes - 1) / 2) * 1.02 * wide * 2 / max(toes, 2)
        y = -long + .22 * abs(i - (toes - 1) / 2) * 2 / max(toes - 1, 1)
        p.append(tube([(x * .5, -.2, -.45), (x * .95, y * .62, -.52), (x * 1.1, y + .3, -.68)], [.34, .40, .31], 12, 3))
        tips.append((x * 1.12, y + .16, -.66))
    g = fuse(p, voxel=.085, smooth=5, tris=700)
    g.v[:, 2] = np.maximum(g.v[:, 2], -1.0)
    nails = join([tube([(x, y + .12, z + .02), (x * 1.02, y - .06, z), (x * 1.05, y - .24, z - .16)], [.18, .20, .04], 8, 2) for x, y, z in tips])
    nails.v[:, 2] = np.maximum(nails.v[:, 2], -1.0)
    return satin(g.scale(s), paint or skin_(lo, lo + s * 5)), satin(nails.scale(s), lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#e2b48c'), (.6, CREAM)])))


def toasted(t, o, seed=5, grill=0):
    """A slice of toast from slab(): crumb browned from the middle outwards, a dark crust round it. grill: grill bars across the face."""
    q, _ = t._way(t.x, t.y, o, True, 1)
    face = smoothstep(np.abs(t.n[:, 2]), .55, .8)
    crust(t, 1 - face, 1.2, seed, up=t.n[:, 2] * .5 + .05, dust=0)
    crumb(t, face, seed, 1.5, '#f6cd86')
    b = smoothstep(t.noise(.5, seed + 2, 3), -.35, .75)
    t.paint('#d98f3e', face * b * .62).paint('#b9682a', face * smoothstep(t.noise(.5, seed + 2, 3), .35, 1.1) * .5)
    t.light(.30, face * t.band(q, .16, .10, .05), '#ffe9b0')
    t.paint(t.ramp(q, [(0, '#8f4818'), (.045, '#b9682a'), (.09, '#e8ae5c')]), face * t.soft(.085 - q, .02))
    if grill:
        g = t.stripes(t.x + t.y, grill, .20, .02, .4, seed, .02) * face * t.soft(q - .10, .04)
        t.paint('#7e3a14', g * .8).raise_(-.010, g)
    t.shade(.4, t.hollow, BURNT)
    return face


def hand_(s=.13, paint=None):
    """A closed fist: arm along +Z, what it holds along Y, palm towards +X."""
    return satin(fist(s), paint or skin_(0, 1.2))


def closed(s=.13, paint=None):
    """The same fist with nothing in it."""
    g = fuse([fist(1.), tube([(.32, -.60, .66), (.32, 0, .66), (.32, .60, .66)], .30, 12, 2)], .085, 4, 1300)
    return satin(g.scale(s), paint or skin_(0, 1.2))


def leg(m, bones, pts, r, foot_at, s, foot_bone, mirror=True, paint=None, toes=3, turn=0., wide=1., long=1.6):
    """One limb from its points, with its foot."""
    m.add(satin(tube(pts, r, 16, 4, sharp=180), paint or skin_(0, max(p[2] for p in pts))), bones=bones, power=5, mirror=mirror)
    for g in paw(s, toes, long, wide, paint=None):
        m.add(g.rot(0, 0, turn).move(*foot_at), foot_bone, mirror=mirror)


def knot(s=.12):
    """The knot of the cloth with its two pointed ends, hanging along -Z, front towards -Y. Paint: cloth()."""
    gs = [ball((s * .62, s * .5, s * .5), 16, 10)]
    for x, tn, ln in ((-.45, 28, 2.6), (.42, -20, 2.2)):
        gs.append(plate([(-.22 * s, .1 * s), (.22 * s, .1 * s), (.95 * s, -ln * .72 * s), (.25 * s, -ln * s), (-.75 * s, -ln * .66 * s)], s * .16, s * .16, 3, 3, 180).rot(-8, tn, 0).move(x * s * .5, .05 * s, -.1 * s))
    return matt(join(gs), cloth(s * .55))


def eye(m, bone, lids, at, r, look=(.12, -1, -.05), slant=22, lid=None, open_=34, mirror=True, iris='#8aa526', big=.66, seg=18):
    """An eye that belongs to the body: at = middle of the left ball. The lid hangs over its upper part, lower at the inner end; it sits on the
    bone `lids`, whose head must lie on the line through both eyes, so that turning it by x shuts them (shut() below)."""
    d = np.array(look, float) / np.linalg.norm(look)

    def ballp(t):
        q = t.p / (np.linalg.norm(t.p, axis=1, keepdims=True) + 1e-9)
        a = np.arccos(np.clip(q @ d.astype(np.float32), -1, 1))
        t.paint(t.ramp(a, [(big, '#fff8e8'), (1.5, '#f0c8a8')]))
        i = t.soft((big - a) * r, .003)
        t.paint(t.ramp(a / big, [(.3, '#c9dc4a'), (.8, iris), (1, '#3f5212')]), i)
        t.paint('#1c0c12', t.soft((big * .52 - a) * r, .003))
        e = d + np.array((-.24, 0, .34))
        e /= np.linalg.norm(e)
        t.paint('#ffffff', t.soft((.15 - np.arccos(np.clip(q @ e.astype(np.float32), -1, 1))) * r, .003))
    m.add(wet(ball(r, seg, 11), ballp), bone, mirror=False) if not mirror else [m.add(q, bone) for q in _pair(wet(ball(r, seg, 11), ballp), at, d, ballp, r, seg)]
    # the lid: a cap a little larger than the ball
    R, n = r * 1.13, 7
    pr = [(R * math.sin(k), R * math.cos(k)) for k in np.linspace(0, math.radians(92), n)]
    pr += [(R * 1.05 * math.sin(math.radians(97)), R * 1.05 * math.cos(math.radians(97))), (r * 1.0 * math.sin(math.radians(98)), r * math.cos(math.radians(98)))]
    c = lathe(pr, seg)
    c.f = [f for f in c.f if len(set(f)) > 2]
    c.rot(-open_, 0, 0).rot(0, -slant, 0)                                          # tips its rim up in front, then lower towards the nose
    yaw = math.degrees(math.atan2(d[0], -d[1]))
    c.rot(0, 0, yaw * .6).move(*at)
    m.add(satin(c, lid or skin_(at[2] - r * 3, at[2] + r)), lids, mirror=mirror)
    if not mirror:
        m.parts[-2].v += np.asarray(at, float)


def _pair(g, at, d, fn, r, seg):
    """Both eyeballs: the right one looks to the mirrored side, its light stays on the same side."""
    a = g.copy().move(*at)
    f = np.array((-1, 1, 1))

    def other(t):
        t.p = t.p * f
        fn(t)
    b = wet(ball(r, seg, 11), other).move(*(np.asarray(at) * f))
    return a, b


def shut(k=1., deg=62):
    """The pose of `lids`: 0 open, 1 shut."""
    return dict(rot=(deg * k, 0, 0))


# ================================================================ effects: few, calm, solid

def napkin(m, bone, at, R=1., pitch=0, n=4):
    """The ward of the family: a checked cloth held up like a shield, see-through, its corners rounded."""
    N, v, f, col = 20, [], [], []
    for i in range(N + 1):
        for j in range(N + 1):
            x, z = j / N * 2 - 1, i / N * 2 - 1
            k = 1 - .10 * (x * x * z * z)
            a, b = (math.floor((q + 1) / 2 * (2 * n + 1) * .9999) % 2 == 0 for q in (x, z))
            e = max(abs(x), abs(z))
            al = (.62 if a and b else .40 if a or b else .16) + .35 * float(smoothstep(e, .9, .97))
            c = rgb(DEEP) if a and b else rgb('#ff8f76') if a or b else rgb(CREAM)
            v.append((x * k * R, .16 * R * (x * x + z * z) + .035 * R * math.sin(x * 5 + z * 3), z * k * R))
            col.append((*mix(c, CREAM, float(smoothstep(e, .92, .96)) * .8), al * float(smoothstep(1.02 - e, 0, .03))))
    for i in range(N):
        for j in range(N):
            q = i * (N + 1) + j
            f.append((q, q + 1, q + N + 2, q + N + 1))
    m.add(Geo(v, f, col, 'fx', 180).rot(0, 45, 0).rot(pitch, 0, 0).move(*at), bone, fx=True)


def crumbs(m, bone, at, n=14, R=.8, size=.06, colours=('#f4bd68', CREAM, CORAL), flat=.6, seed=3):
    burst(m, bone, at, min(n, 18), R, size, colours, flat, seed)


def shock(m, bone, at, R=1.2, w=.09, colour='#f4bd68'):
    """A low ring of flour that runs out over the ground."""
    g = ring(R, w, 48, 8, section=[(-w * 2.2, 0), (-w, w * 1.3), (w * .3, w * 1.7), (w, 0)])
    k = smoothstep(np.hypot(g.v[:, 0], g.v[:, 1]), R - w * 2.2, R + w)
    g.col[:, :3] = mix(CREAM, colour, k)
    g.col[:, 3] = .15 + .75 * k
    m.add(g.move(*at).use('fx'), bone, fx=True)


# ================================================================ stacking and falling apart

def stack_in(keys, layers, start=2, gap=4, drop=6, high=1.6, squash=.06):
    """Entrance: layer after layer falls on the pile and gives a little. layers: bones from below, each the parent of the next. -> frame of the last landing."""
    for i, b in enumerate(layers):
        f = start + drop + i * gap
        h = high
        for q, z in ((0, h), (max(f - drop, 1), h), (f, 0), (f + 2, -squash), (f + 5, squash * .35), (f + 8, 0)):
            keys.setdefault(q, {}).setdefault(b, {})
            keys[q][b] = {**keys[q][b], 'loc': (0, 0, z)}
    return start + drop + (len(layers) - 1) * gap


def merge(*poses):
    out = {}
    for p in poses:
        for b, k in p.items():
            out[b] = {**out.get(b, {}), **(dict(k) if isinstance(k, dict) else {'rot': tuple(k)})}
    return out


def loose(m, name, length, keys):
    """A clip whose feet follow the bones instead of staying planted, and that may end anywhere: the defeat."""
    m.clip(name, length, keys, ik={k: {0: 0, length: 0} for k in m._ik})


# ================================================================ round two: armour of crust, black iron, oven light. No rubber skin, no eyeballs.

DARK, TOAST, MID, PALE = '#3a180c', '#8a4318', '#b8692a', '#e6a552'
OVEN, IRON = '#ffa52a', '#2c2930'
_iron = _mk('metal', 'hammered')


def armour(lo=0., hi=1.2, grill=0., lean_=.5, more=None, seed=3, cracks=0., ends=None):
    """Crust baked hard, for limbs, plates and heads: burnt below and at the ends, gold on the shoulders of the form. grill: distance of the grill bars.
    cracks: how much oven light shows in the breaks. ends: (length, width) of the dark lip on a tube, along its own z."""
    def fn(t):
        k = np.clip((t.wz - lo) / (hi - lo), 0, 1)
        up = np.clip(t.n[:, 2] * .55 + k * .9 - .35, -1, 1)
        t.paint(t.ramp(up, [(-.8, DARK), (-.25, TOAST), (.2, MID), (.75, PALE)]))
        c = smoothstep(t.noise(.30, seed, 3, on='w'), -.05, .75)
        t.paint('#7c3a14', c * .66)
        m, _ = t.spots(.10, .012, seed + 4, on='w', vary=.8, jitter=.95)
        m = m * smoothstep(t.noise(.3, seed + 6, 1, on='w'), -.1, .4)
        t.light(.35, m * k, '#ffd890').raise_(.004, m)
        if grill:
            v = t.wz + lean_ * (t.wx * np.sign(t.wx) + t.wy * .6)
            g = t.stripes(v, grill, .24, .018, .3, seed, .014) * smoothstep(np.abs(t.n[:, 2]), .95, .7)
            t.paint('#2e120a', g * .82).raise_(-.010, g)
        if ends:
            L, w = ends
            e = np.maximum(t.soft(w - t.z + t.noise(.08, 5, 2) * .02, .02), t.soft(t.z - L + w + t.noise(.08, 6, 2) * .02, .02))
            t.paint(DARK, e * .85).raise_(.008, e)
        if cracks:
            d, r, _ = t.cells(.26, seed + 2, on='w', jitter=.9)
            w = smoothstep(t.noise(.5, seed + 8, 2, on='w'), .25, .6) * cracks
            t.paint(DARK, t.soft(.10 * w - r, .03) * (w > 0)).paint('#ffb03a', t.soft(.045 * w - r, .015) * (w > 0)).raise_(-.012, t.soft(.10 * w - r, .04) * (w > 0))
        if more:
            more(t)
        t.shade(.55, t.hollow, '#3a120c')
    return fn


def iron(g, more=None, light='#8f8a99'):
    """Black cast iron: dark body, one clear lighter band where the light turns."""
    def fn(t):
        u = t.n[:, 2] * .7 - t.n[:, 1] * .3
        t.paint(t.ramp(u, [(-1, '#131116'), (0, '#2a262e'), (.45, '#4a4552'), (.75, light), (1, '#5a5562')]))
        if more:
            more(t)
        t.shade(.6, t.hollow, '#120a14')
    return _iron(g, fn)


def lids_as_light(m, bone='lids'):
    """The eyes are light, so `lids` is no flap: turned shut (more than 40 degrees) in a clip, the light goes out; everything else leaves it on."""
    clip, stance = m.clip, m.stance

    def conv(pose):
        pose = {b: dict(k) if isinstance(k, dict) else {'rot': tuple(k)} for b, k in pose.items()}
        if bone in pose:
            r = pose[bone].get('rot', (0, 0, 0))[0]
            pose[bone] = dict(scale=.02 if r > 40 else 1.)
        return pose
    m.clip = lambda name, length, keys, **kw: clip(name, length, {f: conv(p) for f, p in keys.items()}, **kw)
    m.stance = lambda p: stance(conv(p))


SLIT = [(-1, -.10), (-.35, .26), (.45, .40), (1.05, .46), (.62, .02), (.05, -.22), (-.55, -.26)]


def slits(m, bone, at, size, face=(.35, -1, .05), slant=0., colour=OVEN, core='#fff0b8', depth=.10, lids='lids', socket=True, mirror=True, up=(0, 0, 1)):
    """Eyes of the family: a narrow cut with oven light in it, its outer end higher. Lies in the surface under a hard brow; the light sits on the bone `lids`."""
    o = np.array(SLIT) * size
    if socket:
        s = plate(o * (1.42, 1.75), .02, .008, 2, 3, 180).rot(0, slant, 0).aim(at, up, face)
        m.add(matt(s, lambda t: t.paint('#160806')), bone, mirror=mirror)
    e = plate(o, .02, size * depth, 3, 3, 180).move(0, -.014, 0)
    q = np.linalg.norm(e.p0[:, [0, 2]] / (size, size * .34), axis=1)
    e.paint(colour).tint(core, smoothstep(q, .85, .15))
    m.add(e.rot(0, slant, 0).aim(at, up, face).use('glow:' + colour), lids, mirror=mirror)


def claw(r=.06, L=.3, bend=.35, res=4):
    """A curved claw or horn along +Z that bends to -Y."""
    return tube([(0, 0, -r), (0, -.02 * L, L * .3), (0, -bend * L * .45, L * .68), (0, -bend * L, L)], [r * .95, r, r * .62, 0], 10, res, sharp=180)


def talon(s=.2, toes=3, spread=26, long=1.5, claw_=.75, paint=None, back=True):
    """A beast's foot of crust with iron claws: ankle at the origin, sole at z = -s, toes to -Y. -> (foot, claws)"""
    p, c = [tube([(0, .06, .9), (0, 0, .2), (0, -.05, -.35)], [.52, .58, .66], 14, 3)], []
    for i in range(toes):
        a = math.radians((i - (toes - 1) / 2) * spread)
        d = np.array((math.sin(a), -math.cos(a), 0.))
        k = long * (1 - .10 * abs(i - (toes - 1) / 2))
        p.append(tube([d * .1 + (0, 0, -.35), d * k * .45 + (0, 0, -.28), d * k * .78 + (0, 0, -.50), d * k + (0, 0, -.68)], [.42, .40, .33, .27], 10, 3))
        c.append(claw(.21, claw_, .5).rot(98, 0, 0).rot(0, 0, math.degrees(a)).move(*(d * (k + .10) + (0, 0, -.58))))
    if back:
        p.append(tube([(0, .1, -.4), (0, .55, -.6)], [.36, .24], 10, 2))
        c.append(claw(.17, claw_ * .7, .5).rot(98, 0, 180).move(0, .62, -.66))
    g = fuse(p, voxel=.085, smooth=4, tris=900)
    for q in c:
        q.v[:, 2] = np.maximum(q.v[:, 2], -1.)
    g.v[:, 2] = np.maximum(g.v[:, 2], -1.)
    return satin(g.scale(s), paint or armour(0, s * 6)), iron(join(c).scale(s))


def flames(at, n=5, h=.6, r=.12, lean=(0, .5), fan=60, colours=('#1f6bff', '#8fe0ff'), axis='x', seed=1):
    """Tongues of gas flame in a fan, one part: blue below, nearly white at the heart."""
    gs, q = [], np.random.RandomState(seed)
    for i in range(n):
        a = math.radians((i / max(n - 1, 1) - .5) * fan)
        k = h * (1 - .45 * abs(i / max(n - 1, 1) - .5) * 2)
        d = np.array((math.sin(a), 0, math.cos(a))) if axis == 'x' else np.array((0, math.sin(a), math.cos(a)))
        b = np.array((lean[0], lean[1], 0))
        gs.append(tube([d * -.05, d * k * .30, d * k * .65 + b * k * .25, d * k + b * k * .7], [r * .5, r, r * .55, 0], 10, 4, sharp=180))
    g = gs[0]
    for x in gs[1:]:
        g = g + x
    z = g.v @ np.array((0, 0, 1.))
    g.paint(colours[0]).tint(colours[1], smoothstep(z, h * .95, h * .1))
    return g.move(*at).use('glow:' + colours[0])


def tatter(w0, w1, L, n=30, rows=16, teeth=6, waves=3.2, depth=.10, seed=2, thick=.022):
    """A hanging cloth with a torn lower edge: top edge along x at z = 0, falls to -L, its back to +Y. Own x, z for the checks."""
    q, v = np.random.RandomState(seed), []
    cut = q.uniform(.0, .30, teeth + 1)
    for i in range(rows + 1):
        u = i / rows
        for j in range(n + 1):
            s = j / n * 2 - 1
            e = abs(((s + 1) / 2 * teeth) % 1 - .5) * 2
            l = L * (1 - (.10 + .16 * np.interp((s + 1) / 2 * teeth, range(teeth + 1), cut) / .3) * e)
            v.append((s * (w0 + (w1 - w0) * u ** .8), depth * u ** .7 * math.sin(s * waves * math.pi + seed) + .02 * u, -u * l))
    g = Geo(v, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(rows) for j in range(n)], sharp=180)
    return g.solidify(thick)


def banner_cloth(size=.2, L=2., burnt=True):
    """The checked cloth as cape or banner: deep coral and cream, folds in shadow, its torn hem singed."""
    def fn(t):
        gingham(t, t.x + size / 2, t.z, size)
        t.shade(.30, smoothstep(-t.z / L, .1, 1.), '#7a1420')
        f = t.noise(.32, 3, 1, on=(t.x, t.x * 0, t.z * .15))
        t.shade(.34, smoothstep(f, .05, -.55), WINE).light(.12, smoothstep(f, .2, .7), '#fff4e0')
        if burnt:
            e = smoothstep(-t.z / L + t.noise(.16, 5, 2) * .06, .74, .90)
            t.paint('#4a1a12', e * .75)
        t.shade(.5, t.hollow, WINE)
    return fn


# ================================================================ round three: food that is only food. No face, no limbs. Dark bakes, black iron, live coals.

def brioche(t, lo=0., hi=.8, seed=3):
    """A bun with egg wash: nearly black-brown on the crown, gold where it touched its neighbour, fine wrinkles, glossy by its material."""
    k = np.clip((t.z - lo) / (hi - lo), 0, 1)
    v = k * .9 + np.maximum(t.n[:, 2], 0) * .25 + t.noise(.55, seed, 3) * .16
    t.paint(t.ramp(v, [(0, '#e0a552'), (.22, '#c07a30'), (.5, '#93501d'), (.85, '#6a3112'), (1.15, '#4c1f0c')]))
    w = np.abs(t.noise(.16, seed + 3, 2, stretch=(1, 1, .45)))
    t.shade(.28, t.soft(.05 - w, .04) * smoothstep(k, .1, .5), '#3a140a').raise_(-.004, t.soft(.05 - w, .05))
    m, _ = t.spots(.12, .014, seed + 4, vary=.8, jitter=.95)
    t.light(.22, m * smoothstep(t.noise(.4, seed + 6, 1), 0, .5), '#ffcf86')
    t.shade(.5, t.hollow, '#2e100a')


def seared(t, R, seed=6, ember=1.):
    """A patty off a very hot grate: coarse, black where it touched the iron, fat shining in the cracks, live coal light deep inside."""
    side = 1 - smoothstep(np.abs(t.n[:, 2]), .5, .8)
    d, rim, k = t.cells(.13, seed, jitter=.95, on='w')
    t.paint(t.pick(k, ['#4a2012', '#5c2a16', '#3c180e', '#6b3218']))
    d2, r2, k2 = t.cells(.055, seed + 1, jitter=.95, on='w')
    t.shade(.45, smoothstep(r2, .25, 0), '#1c0806').light(.16, smoothstep(d2, .35, .1), '#d98a4a').raise_(.006, smoothstep(d2, .7, .2))
    t.raise_(.022, smoothstep(d, .85, .2))
    crack = t.soft(.13 - rim, .05)
    t.paint('#140605', crack * .9)
    hot = smoothstep(t.noise(.5, seed + 5, 2, on='w'), -.05, .5) * side * ember
    t.paint('#ff6a12', t.soft(.075 - rim, .03) * hot).paint('#ffc24a', t.soft(.035 - rim, .02) * hot)
    for q in (t.x + t.y, t.x - t.y):
        g = t.stripes(q, .36, .20, .02, .4, seed, .02) * (1 - side)
        t.paint('#120504', g * .85).raise_(-.014, g)
    t.shade(.45, t.hollow, '#1c0806')


def amber(more=None):
    """Aged cheese at the moment it melts: deep amber, nearly liquid light at the running edge."""
    def fn(t):
        t.paint(t.ramp(t.n[:, 2], [(-1, '#a8500c'), (-.1, '#d98412'), (.6, '#f2a81e'), (1, '#ffc44a')]))
        t.paint('#ffb52a', smoothstep(t.z, .22, .03) * .6).light(.6, t.band(t.z, .06, .03, .02), '#ffe9a0')
        s = np.abs(t.noise(.22, 5, 2, stretch=(1, 1, 3)))
        t.shade(.14, t.soft(.10 - s, .08), '#8a3a08')
        if more:
            more(t)
        t.shade(.45, t.hollow, '#6a2408')
    return fn


def cloche(m, bone, at, R=1.6, colour=OVEN):
    """The ward: a serving dome of oven light, a net of ribs that meet under the knob."""
    N, M, v, f, col = 40, 12, [], [], []
    for i in range(M + 1):
        a = i / M * math.pi / 2
        for j in range(N):
            b = 2 * math.pi * j / N
            v.append((R * math.cos(a) * math.cos(b), R * math.cos(a) * math.sin(b), R * math.sin(a)))
            rib_ = .5 + .5 * math.cos(b * 10)
            al = .16 + .22 * rib_ ** 4 + .55 * math.exp(-(i / 1.1) ** 2) + .25 * math.exp(-((i - 7) / .6) ** 2)
            col.append((*mix(colour, '#fff0c8', min(al, .8)), min(al, .8)))
    f = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(M) for j in range(N)]
    m.add(Geo(v, f, col, 'fx', 180).move(*at), bone, fx=True)


def steam(m, bone, at, h=1.4, r=.10, seed=1):
    """One soft curl of steam, see-through, thin at both ends. Grows from its foot."""
    q = np.random.RandomState(seed).uniform(0, 6.28, 2)
    n = 9
    p = [(.16 * h * math.sin(i / n * 4.5 + q[0]) * (i / n) ** .7, .12 * h * math.sin(i / n * 3.6 + q[1]) * (i / n) ** .7, h * i / n) for i in range(n + 1)]
    g = tube(p, [r * (math.sin(math.pi * min(i / n * .93 + .05, 1)) ** .8) if i < n else 0 for i in range(n + 1)], 8, 3, sharp=180)
    k = g.v[:, 2] / h
    g.paint('#fff2dc')
    g.col[:, 3] = .34 * np.sin(np.pi * np.clip(k, 0.02, .98)) ** .8
    m.add(g.move(*at).use('fx'), bone, fx=True)


def cleaver_steel(o):
    """Forged iron: black scale on the flat, a wide bright bevel along the edge (below), hammer marks."""
    def fn(t):
        t.paint(t.ramp(t.z + t.x * .15, [(-.45, '#5a5660'), (-.15, '#38343c'), (.4, '#221f26')]))
        d, _, k = t.cells(.16, 4, jitter=.9)
        t.light(.16, smoothstep(d, .5, .1), '#a8a0b0').raise_(-.006, smoothstep(d, .6, .1))
        t.paint('#cfc8d0', t.soft(-.30 - t.z, .012)).paint('#fff6ea', t.soft(-.43 - t.z, .010))
        t.shade(.5, t.band(t.z, -.293, .016, .006), '#120c12')
    return fn


def fire_bed(m, bone, at, R=(.4, .4), flames_=8, coals=14, h=(.25, .5), seed=4, square_=False):
    """Live coals and flames on a bone of their own (its scale is the fire's height). R: half width and half depth."""
    rs, (x0, y0, z0) = np.random.RandomState(seed), at
    o = circle(1., 40) * R if not square_ else pill(R[0], R[1], 44, 8)
    bed = slab(o, [(0, 0, .04), (.5, 0, .035), (.85, 0, .01), (1, 0, -.03), (.98, 0, -.09), (0, 0, -.10)])
    bed.paint('#ff5a0c').tint('#ffc23a', smoothstep(np.sin(bed.v[:, 0] * 13) * np.sin(bed.v[:, 1] * 11 + 1), -.2, .8))
    m.add(bed.move(*at).use('glow:#ff7a14'), bone)
    spot = lambda i, n: (lambda r, a: (r * math.cos(a) * R[0], r * math.sin(a) * R[1]))(math.sqrt((i + .5) / n) * .88, i * 2.4)
    co = []
    for i in range(coals):
        x, y = spot(i, coals)
        r = min(R) * rs.uniform(.20, .30)
        co.append(crystal(r, r * 1.5, 6, .3, .8, i).rot(rs.uniform(0, 180), rs.uniform(0, 180), rs.uniform(0, 360)).bevel(r * .14, 1, 20).move(x0 + x, y0 + y, z0 + rs.uniform(.03, .08)))

    def coal(t):
        t.paint(t.ramp(t.n[:, 2], [(-1, '#ff8a1e'), (-.4, '#c8380a'), (.1, '#3a1210'), (.7, '#2a2024'), (1, '#6a5c5c')]))
        d_, r_, _ = t.cells(.07, 3, jitter=.9)
        t.paint('#ff7a14', t.soft(.07 - r_, .04) * smoothstep(t.noise(.16, 5, 1), -.2, .3))
    m.add(matt(join(co), coal), bone)
    fl = None
    for i in range(flames_):
        x, y = spot(i + .4, flames_ + 1)
        H = rs.uniform(*h)
        w = min(R) * rs.uniform(.13, .20)
        b = np.array((x0 + x, y0 + y, z0 + .02))
        k = tube([b, b + (rs.uniform(-.03, .03), 0, H * .35), b + (rs.uniform(-.05, .05), rs.uniform(-.05, .05), H * .72), b + (rs.uniform(-.10, .10), rs.uniform(-.08, .08), H)], [w * .8, w, w * .5, 0], 8, 3, sharp=180)
        k.paint('#ff6a10').tint('#ffd864', smoothstep(k.v[:, 2], b[2] + H * .75, b[2]))
        fl = k if fl is None else fl + k
    m.add(fl.use('glow:#ff8a1e'), bone)


def forged(t):
    """Hammer marks and a trace of rust-red heat for iron(): iron(g, forged)."""
    d_, _, k_ = t.cells(.12, 4, jitter=.9)
    t.light(.13, smoothstep(d_, .5, .1), '#a8a0b0').raise_(-.004, smoothstep(d_, .6, .1))


class Spine:
    """A long body along a curve: places, a skin of rings, bones, and for every pixel where on the body it lies. pts from the tail to the neck, base = the
    point that rests on `hips`. rise: from which height on the back turns from up to backwards."""

    def __init__(s, m, pts, rad, base, rise=(.6, 1.3), flat=1.):
        s.m, s.P, s.base, s.rise, s.flat = m, np.array(pts, float), base, rise, flat
        s.PT, s.RT = spline(s.P, 9), spline(np.array(rad, float)[:, None], 9)[:, 0]
        s.DS = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.PT, axis=0), axis=1))])
        s.L = s.DS[-1]
        s.at = [float(s.DS[9 * i]) for i in range(len(pts))]
        m.bone('hips', s.P[base], s.P[base] + (0, 0, .3), 'root')
        s.up, s.dn = m.chain('s', s.P[base:], 'hips'), m.chain('t', s.P[base::-1], 'hips')
        s.FS = np.linspace(0, s.L, 240)
        fr = [s.frame(q) for q in s.FS]
        s.FP, s.FT, s.FB, s.FN = (np.array([q[i] for q in fr]) for i in range(4))
        s.FR = np.array([q[4] for q in fr])

    def frame(s, q):
        p = np.array([np.interp(q, s.DS, s.PT[:, i]) for i in range(3)])
        a, b = (np.array([np.interp(np.clip(q + e, 0, s.L), s.DS, s.PT[:, i]) for i in range(3)]) for e in (-.06, .06))
        t = (b - a) / np.linalg.norm(b - a)
        k = float(smoothstep(p[2], *s.rise))
        d = np.array((0, k, 1 - k * .9))
        d -= t * (d @ t)
        d /= np.linalg.norm(d)
        return p, t, np.cross(t, d), d, float(np.interp(q, s.DS, s.RT))

    def skin(s, n=84, sides=30, shape=None):
        """shape: fn(q, angle from the back) -> factor of the radius; the body is s.flat as wide as high."""
        v, f, A = [], [], np.linspace(-np.pi, np.pi, sides, endpoint=False)
        for i in range(n + 1):
            q = s.L * i / n
            p, t, sd, bk, r = s.frame(q)
            for a in A:
                k = r * (shape(q, a) if shape else 1.)
                v.append(p + sd * math.sin(a) * k * s.flat + bk * math.cos(a) * k)
        for i in range(n):
            f += [(i * sides + j, (i + 1) * sides + j, (i + 1) * sides + (j + 1) % sides, i * sides + (j + 1) % sides) for j in range(sides)]
        for i, rev in ((0, 1), (n, 0)):
            c = len(v)
            v.append(s.frame(s.L * i / n)[0])
            f += [(i * sides + j, i * sides + (j + 1) % sides, c)[::-1 if rev else 1] for j in range(sides)]
        g = Geo(v, f, sharp=180)
        if sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]])) for q in g.f) < 0:
            g.f = [q[::-1] for q in g.f]
        return g

    def along(s, t):
        """-> metres along the body, angle from the back, index into s.F*."""
        w = np.stack([t.wx, t.wy, t.wz], 1)
        k = np.zeros(len(w), int)
        for a in range(0, len(w), 60000):
            k[a:a + 60000] = np.argmin(((w[a:a + 60000, None] - s.FP[None]) ** 2).sum(2), 1)
        d = w - s.FP[k]
        q = s.FS[k] + (d * s.FT[k]).sum(1)
        d -= s.FT[k] * (d * s.FT[k]).sum(1)[:, None]
        return q.astype(np.float32), np.arctan2((d * s.FB[k]).sum(1), (d * s.FN[k]).sum(1)).astype(np.float32), k

    def fin(s, q0, q1, high, n=130, k=6, wave=(.06, 9.), thick=.022, sink=.9):
        """One fin on edge along the back from q0 to q1. high: fn(0..1) -> metres. Own coordinates: way along, 0..1 to the rim."""
        v, ow = [], []
        for i in range(n + 1):
            u = i / n
            q = q0 + (q1 - q0) * u
            p, t, sd, bk, r = s.frame(q)
            for sg in (1, -1):
                for j in range(k + 1):
                    e = j / k if sg > 0 else 1 - j / k
                    h = high(u)
                    v.append(p + bk * (r * sink + e * h) - t * e * h * .35 + sd * (e ** 1.7 * wave[0] * math.sin(q * wave[1] + .6 * math.sin(q * 3)) + sg * thick / 2 * (1 - e ** 3 * .8)))
                    ow.append((q, e, 0))
        K = 2 * (k + 1)
        g = Geo(v, [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n) for j in range(K)], sharp=180)
        g.p0 = np.array(ow)
        return g

    def bend(s, up=(), dn=(), pose=None):
        return merge({b: tuple(k) for b, k in list(zip(s.up, up)) + list(zip(s.dn, dn))}, pose or {})


def needles(at, rows, sg=-1, lean=.25, r=.019):
    """Teeth of a hunter as one part: rows = [(y, x, length)...] on both sides of `at`; sg -1 hangs down, 1 stands up; they lean inwards."""
    gs = []
    for y, x, h in rows:
        for s in (-1, 1) if x > 1e-4 else (1,):
            b = np.asarray(at, float) + (s * x, y, 0)
            gs.append(tube([b - (0, 0, sg * h * .25), b + (0, h * lean * .2, sg * h * .5), b + (-s * h * .06, h * lean, sg * h)], [r * (1 + h * 2), r * (.8 + h), 0], 8, 3, sharp=180))
    z = float(np.asarray(at)[2])
    return satin(join(gs), lambda t: t.paint(t.ramp((t.wz - z) * sg / .12, [(-.1, '#b87a42'), (.5, '#f0d8a8'), (1, '#fff6e0')])))


def cutout(g, cutter, voxel=.03, tris=8000, smooth=3):
    """g without cutter (any closed part), as one even skin; its own coordinates are where it lies now."""
    a, b = (bpy.data.objects.new(n, _to_mesh(q)) for n, q in (('a', g), ('b', cutter)))
    for o in (a, b):
        bpy.context.collection.objects.link(o)
    md = a.modifiers.new('cut', 'BOOLEAN')
    md.operation, md.solver, md.object = 'DIFFERENCE', 'EXACT', b
    me = bpy.data.meshes.new_from_object(a.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    out = Geo([tuple(v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons], sharp=180)
    for o in (a, b):
        bpy.data.objects.remove(o)
    return fuse([out], voxel, smooth, tris)


def oak(t, axis=1):
    """Old dark wood: long grain, burnt ends."""
    u = (t.x, t.y, t.z)[axis]
    g = t.noise(.07, 3, 2, stretch=tuple(9 if i == axis else 1 for i in range(3)))
    t.paint(t.ramp(t.n[:, 2] * .35 + g * .45, [(-.7, '#1c0c08'), (0, '#45220f'), (.45, '#6e3a1a'), (.9, '#8a5226')]))
    l = np.abs(g) * .1
    t.shade(.45, t.soft(.010 - l, .006), '#120605').raise_(-.004, t.soft(.010 - l, .008))
    t.shade(.4, t.hollow, '#120605')
