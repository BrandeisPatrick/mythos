"""Yokai: what all monsters of the deck Shadow share. Colours, brushes (waves, clouds, ink strokes, gold cracks, paper, silk, rope, the family moon),
a few plain forms made to be painted on, ink and mist as effects, and a short way to animate. The sheet is yokai.md.

    from yokai import *
    m = Yokai('slug', 'Name', level=3, ...)
    m.add(sheet(...).use('cloth').brush(paint), bones=[...])
    m.move('attack', 60, KEYS, live, soft, hit=25)
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import brush as _brush

# ---------------------------------------------------------------- colours: 60 indigo, 30 paper, 10 vermilion; gold only as a thin line
INK, N0, N1, N2, N3 = '#0f0f26', '#1b1a42', '#2f2d66', '#4b489a', '#8b88d6'
P0, P1, P2 = '#b7a283', '#ecdfc4', '#fbf4e2'
V0, V1, V2 = '#761a1f', '#d23a2a', '#f7764c'
G0, G1, G2 = '#8f6424', '#d9a441', '#ffe09a'
EMBER = '#ffb45a'
brush_hash = _brush._hash
hexmix = lambda a, b, k: '#%02x%02x%02x' % tuple(int(round(255 * float(x))) for x in _brush.srgb(np.array(mix(a, b, k))))


class Yokai(Monster):
    def __init__(s, slug, name, **info):
        super().__init__(slug, name, **{'deck': 'Shadow', **info})
        s.bone('root', (0, 0, 0), (0, 0, .25))

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.surf is None and not geo.mat.startswith(('glow', 'fx')):
            geo.surface('smooth')
        if kw.get('mirror') and geo.w and geo.w[0] == 'map' and not a and not kw.get('bone') and not kw.get('bones'):
            kw = {k: v for k, v in kw.items() if k != 'mirror'}
            h, w = geo.copy(), geo.w[1]
            h.w = None; h = h.mirrored()
            h.w = ('map', {b[:-2] + ('.R' if b[-1] == 'L' else '.L') if b[-2:] in ('.L', '.R') else b: x for b, x in w.items()}, 0)
            super().add(h, **kw)
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)

    def finish(s, **kw):
        count(s)
        super().finish(**kw)

    def move(s, name, length, keys, live=None, soft=(), loop=False, step=2, **events):
        s.clip(name, length, Act(s, length, keys, live, soft, loop, step).done(), loop=loop, **events)


# ---------------------------------------------------------------- plain forms
def sheet(out, inn, closed=False, uv=None, sharp=180, mat='cloth'):
    """A piece of cloth or paper with two sides. out, inn: points [rows][columns][3] of its outer and inner side. closed: the columns run round a body.
    Open sheets get flat coordinates of their own, (u, side, v): uv = [rows][columns][2] in metres; t.y > .5 is the inside.
    Closed ones keep their place in space: use turn(t), and inner(t) for the inside."""
    out, inn = np.asarray(out, float), np.asarray(inn, float)
    n, k = out.shape[:2]
    a = np.arange(n * k).reshape(n, k); b = a + n * k
    F = []
    for i in range(n - 1):
        for j in range(k if closed else k - 1):
            q = (j + 1) % k
            F.append((a[i, j], a[i, q], a[i + 1, q], a[i + 1, j])); F.append((b[i, j], b[i + 1, j], b[i + 1, q], b[i, q]))
    for i, up in ((0, 1), (n - 1, 0)):
        for j in range(k if closed else k - 1):
            q = (j + 1) % k
            F.append((a[i, q], a[i, j], b[i, j], b[i, q]) if up else (a[i, j], a[i, q], b[i, q], b[i, j]))
    if not closed:
        for j, up in ((0, 0), (k - 1, 1)):
            for i in range(n - 1):
                F.append((a[i + 1, j], a[i, j], b[i, j], b[i + 1, j]) if up else (a[i, j], a[i + 1, j], b[i + 1, j], b[i, j]))
    g = Geo(np.vstack([out.reshape(-1, 3), inn.reshape(-1, 3)]), F, mat=mat, sharp=sharp)
    c = (n // 2) * k + k // 3                                              # outer faces look away from the inner side
    if g.normals()[c] @ (g.v[c] - g.v[c + n * k]) < 0:
        g.f = [q[::-1] for q in g.f]
    if uv is not None:
        uv = np.asarray(uv, float).reshape(-1, 2)
        g.p0 = np.vstack([np.stack([uv[:, 0], 0 * uv[:, 0] + s, uv[:, 1]], 1) for s in (0, 1)])
    return g


def cloth(fn, nu, nv, thick=.012, uv=None, mat='cloth'):
    """A sheet from fn(u, v) -> points (arrays; u -1..1 across, v 0..1 down), thickness laid on along its own normal. uv: metres (across, down)."""
    v, u = np.meshgrid(np.linspace(0, 1, nv), np.linspace(-1, 1, nu), indexing='ij')
    P = fn(u, v)
    d1, d2 = np.gradient(P, axis=0), np.gradient(P, axis=1)
    N = np.cross(d1, d2); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    w = np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1).mean() if uv is None else uv[0]
    h = np.linalg.norm(np.diff(P, axis=0), axis=2).sum(0).mean() if uv is None else uv[1]
    g = sheet(P + N * thick / 2, P - N * thick / 2, False, np.stack([u * w / 2, v * h], -1), mat=mat)
    g.U, g.V = np.tile(u.ravel(), 2), np.tile(v.ravel(), 2)
    return g


def turned(prof, seg=40, res=3, mat='bone'):
    g = lathe(prof, seg, res, 180); g.mat = mat
    return g


def chain_w(m, g, names, k, soft=.5):
    """Weights along a chain: k = 0..len(names) for each vertex."""
    k, w, n = np.clip(np.asarray(k, float), 0, len(names)), {}, len(names)
    for i, b in enumerate(names):
        a = 1 if i == 0 else smoothstep(k, i - soft, i + soft)
        e = smoothstep(k, i + 1 - soft, i + 1 + soft) if i < n - 1 else 0
        w[b] = w.get(b, 0) + a * (1 - e)
    t = sum(w.values())
    g.w = ('map', {b: np.broadcast_to(x / t, len(g.v)).copy() for b, x in w.items()}, 0)
    return g


def eye(r=.1, slit=.22, white=P2, deep=.80, iris=.60):
    """The eye of the family: a pale ball, a gold iris that glows, a slit of ink. Looks along -Y."""
    g = ball((r, r * deep, r), 22, 12).use('glow:#ffc76a')

    def fn(t):
        d = np.hypot(t.x, t.z) / r
        front_ = (t.y < 0)
        t.paint(hexmix(white, P0, .25)).shade(.55, smoothstep(d, .72, 1.0), V0)
        t.paint(t.ramp(d / iris, [(0, '#ffd070'), (.5, '#ffac34'), (1, V1)]), t.soft(iris * r - d * r) * front_)
        t.paint(INK, t.band(d * r, iris * r, .075 * r) * front_)
        t.paint(INK, t.soft(slit * r * np.sqrt(np.clip(1 - (t.z / (.87 * iris * r)) ** 2, 0, 1)) - np.abs(t.x)) * (np.abs(t.z) < .87 * iris * r) * front_)
        t.paint(P2, t.soft(.10 * r - np.hypot(t.x + .22 * r, t.z - .26 * r)) * front_)
    return g.brush(fn)


def lid_shell(r, seg=22, rings=12):
    """The upper half of a hollow ball: a lid that turns over an eye. r = (x, y, z)."""
    g = ball(r, seg, rings)
    f = [q for q in g.f if min(g.v[list(q)][:, 2]) > -.004]
    use = sorted({i for q in f for i in q}); new = {i: k for k, i in enumerate(use)}
    g = Geo(g.v[use], [tuple(new[i] for i in q) for q in f], None, 'cloth', 180).solidify(.010)
    g.p0 = g.v.copy()
    return g


# ---------------------------------------------------------------- brushes
def turn(t, r=None, at=(0, 0)):
    """Metres round the upright axis of the monster, 0 in front, + its left."""
    x, y = t.wx - at[0], t.wy - at[1]
    return np.arctan2(x, -y) * (r or float(np.median(np.hypot(x, y))))


def inner(t, at=(0, 0)):
    return smoothstep(-(t.n[:, 0] * (t.wx - at[0]) + t.n[:, 1] * (t.wy - at[1])) / (np.hypot(t.wx - at[0], t.wy - at[1]) + 1e-6), .0, .12).astype(np.float32)


def where(t, view, on='w'):
    """(across, up, seen) for a view name or a ready triple."""
    if isinstance(view, str):
        return t._flat(view, on)
    return (*view, 1.0) if len(view) == 2 else view


def wash(t, v, stops, tint='#1a1040', deep=.55):
    """Step one and two of every surface: a gradient along v, hollows richer, never grey."""
    t.paint(t.ramp(v, stops))
    dark = smoothstep(t.col.mean(1), .16, .05)                              # what looks up at the table's camera is a lighter indigo
    t.paint('#6f6bc4', dark * smoothstep(t.n[:, 2], .15, .95) * .42)
    return t.shade(deep, t.hollow, tint)


def seigaiha(t, u, v, R=.09):
    """Waves of the sea as overlapping fans -> (0 middle .. 1 rim, a number for each)."""
    best, idn, done = np.ones(len(u), np.float32), np.zeros(len(u), np.float32), np.zeros(len(u), bool)
    k0 = np.floor((v - R) / (R / 2)).astype(np.int32)
    for i in range(0, 6):
        k = k0 + i
        off = (k % 2) * R
        c = np.round((u - off) / (2 * R)).astype(np.int32)
        d = np.hypot(u - off - c * 2 * R, v - k * R / 2) / R
        hit = (d < 1) & ~done
        best, idn, done = np.where(hit, d, best), np.where(hit, _brush._hash(c, k, k * 0, 3), idn), done | hit
    return best.astype(np.float32), idn


def fans(t, u, v, R, mask=1., line=P1, amount=.8, relief=.004, rings=(.95, .66, .37)):
    d, k = seigaiha(t, u, v, R)
    s = sum(t.band(d * R, a * R, .10 * R) for a in rings)
    t.shade(.35, smoothstep(d, .8, 1.0) * mask, INK).paint(line, np.clip(s, 0, 1) * mask * amount).raise_(relief, np.clip(s, 0, 1) * mask)
    return t


def surf(t, u, v, at, amp=.10, every=.5, seed=0, deep=N0, line=P1, foam=P2, mask=1., lines=4, step=.045, relief=.008):
    """One painted sea: crests that lean and curl, foam with fingers along them, lines of the brush that follow below. Everything under `at` becomes water."""
    x = (u + .55 * (v - at)) / every + .12 * t.noise(every * 1.6, seed, 1, on=(u, 0 * u, 0 * v))
    f = x % 1
    h = amp * (np.where(f < .62, (f / .62) ** 1.8, ((1 - f) / .38) ** 1.15) - .25)          # slow up, quick down
    d = at + h - v                                                                        # metres below the crest line
    on = t.soft(d, .003) * mask
    t.paint(deep, on * .85)
    for i in range(lines):
        w = .016 * (1 - .13 * i)
        t.paint(line, t.band(d, .062 + step * (i + .6) + .010 * np.sin(x * 2 * pi * 2 + i), w) * mask * (.75 - .14 * i))
    fing = .030 + .022 * np.abs(np.sin(x * pi * 5)) + .022 * smoothstep(f, .3, .62) * (f < .75)
    k = t.soft(fing - d, .003) * on
    t.paint(foam, k).raise_(relief, k)
    t.paint(INK, t.band(d, 0, .012) * mask * .9)
    s, _ = t.spots(.055, .008, seed + 5, on=(u, 0 * u, v))
    t.paint(foam, s * t.soft(.05 - np.abs(d + .055)) * mask * (f > .35) * (f < .8))
    return d


def clouds(t, u, v, every=.36, size=.09, seed=0, share=.75, long=1.0):
    """Drifts of cloud with a flat foot -> how far inside, metres (below 0 outside)."""
    W, H = every, every * .62
    ci, cj = np.floor(u / W).astype(np.int32), np.floor(v / H).astype(np.int32)
    best = np.full(len(u), -9., np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            i, j = ci + a, cj + b
            h = [_brush._hash(i, j, j * 0, seed + e) for e in range(4)]
            cx, cz = (i + .5 + .5 * (j % 2) + (h[0] - .5) * .35) * W, (j + .5 + (h[1] - .5) * .4) * H
            s = size * (.75 + .5 * h[2])
            x, z = (u - cx) * np.where(h[1] > .5, 1, -1) / long, v - cz
            d = np.maximum.reduce([s * .62 - np.hypot(x + s * .75, z), s * .80 - np.hypot(x, z - s * .18), s * .50 - np.hypot(x - s * .82, z + s * .06), np.minimum(s * 1.9 - np.abs(x), s * .16 - np.abs(z + s * .14))])
            d = np.minimum(d, z + s * .32)
            best = np.maximum(best, np.where(h[3] < share, d, -9))
    return best


def drift(t, u, v, every=.36, size=.09, seed=0, mask=1., fill=P1, line=INK, share=.75, amount=.9, long=1.0, relief=.006):
    d = clouds(t, u, v, every, size, seed, share, long)
    on = t.soft(d, .003) * mask
    t.paint(fill, on * amount).raise_(relief, t.soft(d, .012) * mask)
    t.shade(.35, on * smoothstep(d, .035, .0), N1)
    t.paint(line, t.band(d, .0, .012) * mask * .9).paint(line, t.band(d, size * .34, .009) * mask * .55)
    return on


def stroke(t, pts, width=.04, view='front', on='w', seed=0, dry=.5, taper=.35):
    """A stroke of a loaded brush: full where it lands, streaked and dry where it leaves -> mask."""
    x, y, seen = where(t, view, on)
    d, k = t._way(x, y, pts, False, 8)
    n = t.noise(width * .9, seed, 2, on=(x, 0 * x, y))
    w = width / 2 * (taper + (1 - taper) * np.sin(np.pi * np.clip(k * .9 + .08, 0, 1)) ** .5) * (1 + .22 * n)
    m = t.soft(w - d, .003)
    hair = np.abs(((d / width * 7 + n * .5) % 1) - .5) * 2
    return (m * (1 - smoothstep(k, 1 - dry, 1.0) * (hair > .45) * .9) * seen).astype(np.float32)


def gold(t, line, on=1., relief=.004):
    """Lays gold lacquer along a mask."""
    k = np.clip(line * on, 0, 1)
    return t.paint(t.ramp(t.n[:, 2] + .3 * t.noise(.15, 4, 1), [(-.6, G0), (.1, G1), (.8, G2)]), k).raise_(relief, k)


def mended(t, mask, size=.22, seed=0, width=.10):
    """Broken once and joined again with gold: `mask` says where."""
    _, rim, _ = t.cells(size, seed, jitter=.95)
    return gold(t, t.soft((width - rim) * size * .35, .002) * mask)


def paper(t, seed=0, amount=.10, fibre=V0):
    """Long fibres in handmade paper, few and soft."""
    n = np.abs(t.noise(.07, seed, 1, stretch=(1, 1, 3.5)))
    t.paint(fibre, t.soft((.035 - n) * .05, .001) * (t.noise(.25, seed + 3, 1) > .35) * amount)
    return t


def fold(t, d, width=.05, amount=.35, relief=.006):
    """A crease where d = 0: one side catches light, the other falls away."""
    t.light(amount, smoothstep(d, width, 0) * (d > 0), P2).shade(amount * 1.4, smoothstep(-d, width, 0) * (d <= 0), N0)
    return t.raise_(relief, t.band(d, 0, width * .5, width * .4))


def rope(t, c0=P0, c1=P2, every=.09, seed=0, relief=.012, line=V0):
    """A twisted rope, on a tube."""
    r = max(float(np.median(np.hypot(t.x, t.y))), 1e-3)
    a = np.arctan2(t.y, t.x) / (2 * pi)
    f = (t.z / every + a * max(1, round(2 * pi * r / every))) % 1
    b = np.sin(pi * f)
    t.paint(t.ramp(b, [(0, V0 if line == V0 else line), (.25, c0), (.8, c1)])).raise_(relief, b ** .6)
    return t


def flat(g, path, thin=.42, high=1.3):
    """Presses a tube round a neck or a waist into a flat band that stands upright. A round twisted cord with strips hanging from it is a sign of faith, whatever its colour: here is a collar."""
    path = np.asarray(path, float); mid = path.mean(0)
    k = np.argmin(((g.v[:, None, :] - path[None]) ** 2).sum(2), 1); c = path[k]; d = g.v - c; o = c - mid; o[:, 2] = 0; o /= np.linalg.norm(o, axis=1)[:, None] + 1e-9
    d -= o * (d * o).sum(1)[:, None] * (1 - thin); d[:, 2] *= high
    g.p0 = np.column_stack([g.v[:, :2], g.p0[:, 2]]); g.v = c + d                           # t.z stays the way along the band
    return g


def leather(t, r, every=0., c0=V0, c1=V1, hem=G1):
    """Paint for flat(): lacquered red, a gold line along both edges, round studs every so many metres."""
    n = np.abs(t.n[:, 2]); t.paint(t.ramp(n, [(0, c1), (.8, c0)]))
    t.paint(hem, smoothstep(n, .62, .74) * (1 - smoothstep(n, .93, .98)))
    if every:
        q = np.hypot((t.z / every % 1 - .5) * every, n * r * 1.3); gold(t, t.soft(.034 - q)); t.paint(N0, t.band(q, .042, .012) * .7)
    return t


def crest(t, x, z, r, view='front', on='w', col=P2, col2=None, turn_=0.):
    """The sign of the deck: a paper lantern, five hoops, a lid and a foot, the same as on its coin. No ring round it and no blossom: that is the crest of a real family and of real shrines."""
    u, v, seen = where(t, view, on)
    a = radians_(turn_); u, v = (u - x) / r, (v - z) / r; u, v = u * cos(a) + v * sin(a), v * cos(a) - u * sin(a)
    wide = .72 * np.sqrt(np.clip(1 - (v / .88) ** 2, 0, 1)); d = np.full(np.shape(u), -9.)
    for i in range(5):
        d = np.maximum(d, np.minimum(wide - np.abs(u), .092 - np.abs(v - (i - 2) * .246)))
    for y, w, h in ((.74, .32, .070), (-.74, .27, .070), (.92, .05, .12), (-.93, .06, .13)):
        d = np.maximum(d, np.minimum(w - np.abs(u), h - np.abs(v - y)))
    k = t.soft(d * r) * seen
    t.paint(col, k).raise_(.005, k)
    return k


radians_ = math.radians


def moon(t, x, z, r, view='back', on='w', mist=True, line=V1, relief=.006):
    """The sign of the family: a pale moon laid on with a wide brush, a drift of ink across its foot, a thin vermilion ring left open."""
    u, v, seen = where(t, view, on)
    u, v = u - x, v - z
    d = r - np.hypot(u, v) + .02 * r * t.noise(.35 * r, 2, 2, on=(u, 0 * u, v))
    k = t.soft(d, .003) * seen
    t.shade(.55, smoothstep(-d, .30 * r, 0) * (d < 0) * seen, INK)
    n = t.noise(.7 * r, 6, 2, on=(u, 0 * u, v), stretch=(2.2, 1, 1))
    t.paint(t.ramp(n - .9 * u / r * .4 + .5 * v / r, [(-1., '#d9c49c'), (0., '#f3e7ca'), (.9, '#fffaf0')]), k).raise_(relief, k)
    a = np.arctan2(v, u)
    t.paint(line, t.band(d, -.15 * r, .055 * r) * seen * (np.abs((a - 1.0 + pi) % (2 * pi) - pi) > .45))
    if mist:
        for i, (c, h, o) in enumerate(((-.42, .13, .15), (-.66, .10, -.25), (-.20, .06, .55))):
            f = t.soft(h * r * np.sqrt(np.clip(1 - ((u / r - o) / .85) ** 2, 0, 1)) * (1 + .25 * n) - np.abs(v - c * r + .03 * r * np.sin(u / r * 5 + i)), .003)
            t.paint(N1, f * k * (.92 - .16 * i))
    return k


def brocade(t, u, v, R=.06, mask=1., c=N2, amount=.5):
    """Silk with a woven ground: small lozenges with a dot, tone on tone."""
    a, b = ((u + v) / R) % 1 - .5, ((u - v) / R) % 1 - .5
    l = np.minimum(.5 - np.abs(a), .5 - np.abs(b)) * R
    t.paint(c, (t.soft(.10 * R - l) + t.soft(.17 * R - np.hypot(a, b) * R)) * mask * amount)
    return t


def fur(t, u, v, size=.12, seed=0, c0=N0, c1=N2, amount=.5, long=2.4):
    """Coat laid in locks by a flat brush: u across, v along the hair (tips towards lower v)."""
    r, rim, k = t.scales(u + .25 * size * np.sin(v / size * 1.3), v, size, long, seed)
    hair = t.noise(size * .16, seed + 3, 1, on=(u, 0 * u, v), stretch=(1, 1, 9))
    t.shade(amount, rim, c0).paint(c1, smoothstep(r, .55, .95) * amount * .55).paint(c1, smoothstep(hair, .45, .8) * .22).shade(.16, k, c0)
    return t.raise_(.010, r)


# ---------------------------------------------------------------- ink and mist (effects; no white flashes)
def fx_bone(m, n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def fx_cut(m, n, at, nrm, out, R=1.5, w=.5, a=80, cols=(P2, N3, N1), al=.95):
    """A stroke of ink through the air: pale edge, indigo body, two dry hairs behind."""
    fx_bone(m, n, at)
    for i, (r, wd, c, q) in enumerate(((R, w, cols, al), (R * .80, w * .16, (N3, N1, N0), al * .8), (R * .68, w * .10, (N1, N0, INK), al * .7))):
        g = crescent(r, -a + 9 * i, a - 14 * i, wd, c, 34, q)
        g.v = g.v - A(0, R * .72, 0)
        m.add(g.aim(np.asarray(at, float) + np.asarray(nrm, float) * .02 * i, nrm, np.asarray(out, float) * -1), n)
    return n


def fx_mist(m, n, at, size=.8, k=6, seed=1, cols=(N1, N2, N3), al=.55, flat_=.35):
    """A bank of mist: soft lying ribbons that curl round the middle."""
    fx_bone(m, n, at)
    rn = np.random.default_rng(seed)
    for i in range(k):
        t = np.linspace(0, 1, 13)
        v = rn.uniform(0, 1, 4)
        b = 2 * pi * (i / k + (.25 + .20 * v[0]) * t)
        rr = size * (.35 + (.35 + .35 * v[1]) * sin(pi * (.1 + .8 * t)))
        P = np.stack([rr * cos(b), rr * sin(b), size * flat_ * (v[2] * 1.6 + .5 * (t - .5))], 1) + np.asarray(at, float)
        g = sweep(P, np.stack([cos(b) * .5, sin(b) * .5, 0 * t + 1], 1), size * (.10 + .14 * v[3]) * sin(pi * t) ** 1.8 + .003, .05 * size * sin(pi * t) ** 1.5 + .002, .1, 6)
        g.col = np.concatenate([ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t), (al * .55 * smoothstep(np.minimum(g.t, 1 - g.t), 0, .5))[:, None]], 1)
        m.add(g.use('fx'), n)
    return n


def fx_ring(m, n, at, nrm, R=1., w=.16, cols=(P1, N2), al=.8):
    fx_bone(m, n, at)
    m.add(disc_ring(R, w, 56, cols[0], cols[1], al, 0).aim(at, nrm, UP if abs(unit(nrm)[2]) < .9 else FRONT), n)
    return n


def fx_moon(m, n, at, nrm, R=.8, al=.9):
    """A pale moon that stands in the air, with bars of mist across it."""
    fx_bone(m, n, at)
    a = np.linspace(0, 2 * pi, 48, endpoint=False)
    V_, C, F = [[0, 0, 0]], [np.append(rgb('#fff6dc'), al)], []
    for i, (r, c, q) in enumerate(((.6, '#f8ebcb', al), (.97, '#ead9b2', al), (1.0, '#ead9b2', 0))):
        V_ += [[R * r * cos(x), R * r * sin(x), 0] for x in a]; C += [np.append(rgb(c), q)] * 48
    for j in range(48):
        k = (j + 1) % 48
        F.append((0, 1 + j, 1 + k)); F += [(1 + 48 * i + j, 1 + 48 * (i + 1) + j, 1 + 48 * (i + 1) + k, 1 + 48 * i + k) for i in range(2)]
    parts = [Geo(np.array(V_), F, np.array(C), mat='fx', sharp=180)]
    for i, (y, L, o) in enumerate(((-.36, .98, .08), (-.60, .72, -.12), (-.12, .62, -.30))):
        x = np.linspace(-1, 1, 13)
        g = sweep(np.stack([(x * L * .8 + o) * R, 0 * x + (y + .03 * sin(4 * x)) * R, 0 * x + .03 + .01 * i], 1), UP, .075 * R * (1 - x ** 2) ** .6 + .002, .006, 0, 6)
        g.col = np.concatenate([np.tile(rgb(N2), (len(g.v), 1)), np.full((len(g.v), 1), .85)], 1)
        parts.append(g.use('fx'))
    for g in parts:
        m.add(g.aim(at, nrm, -UP), n)
    return n


def fx_drops(m, n, at, k=9, spread=.6, r=.045, seed=3, col=(N0, N2), d=None):
    """Drops of ink thrown off a stroke, all on one bone that grows from the middle."""
    fx_bone(m, n, at)
    for i, v in enumerate(fib(k, .7 * seed)):
        v = v if d is None else unit(v + np.asarray(d, float) * 1.2)
        q = np.linspace(0, 1, 7); s = r * (.6 + .8 * ((i * .618) % 1))
        P = np.asarray(at, float) + np.outer(spread * (.55 + .45 * ((i * .37) % 1)) + (q - .5) * s * 5, v)
        g = tube(P, list(s * sin(pi * q ** .6) ** .8 * (q > 0) * (q < 1)), 7, 1, sharp=180)
        g.col[:, :3] = ramp([(0, col[1]), (1, col[0])], np.linspace(0, 1, len(g.v))); g.col[:, 3] = .95
        m.add(g.use('fx'), n)
    return n


def play_eye(K, bones, *frames, shut=.06):
    """Blink."""
    for f in frames:
        for g, k in ((f - 3, 1), (f, shut), (f + 4, 1)):
            for e in bones:
                K.setdefault(g, {})[e] = dict(scale=(1, 1, k) if 0 else (1, k, 1))
    return K


def merge(*ks):
    out = {}
    for K in ks:
        for f, p in K.items():
            for b, v in p.items():
                out.setdefault(f, {}).setdefault(b, {}).update(v if isinstance(v, dict) else dict(rot=v))
    return out


# ---------------------------------------------------------------- people: the body of human.py in robes that are painted, not built
class Person(Human):
    """Human with robes for the brush. A garment made by human.py whose colour is a key of `m.brushes` gets that painter: m.brushes['#ff0010'] = fn (a loud colour that nobody paints with)."""

    def __init__(s, slug, name, **info):
        super().__init__(slug, name, deck='Shadow', **info)
        s.brushes, s.sleeves, s.budget = {}, [], 70000

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.art is None and s.brushes:
            c = np.median(geo.col[:, :3], 0)
            for k, fn in s.brushes.items():
                if np.abs(c - rgb(k)).max() < 2e-3:
                    geo.brush(fn)
        if geo.surf is None and not geo.mat.startswith(('glow', 'fx')):
            geo.surface('smooth')
        if kw.get('mirror') and geo.w and geo.w[0] == 'map' and not a:
            kw = {k: v for k, v in kw.items() if k != 'mirror'}
            h, w = geo.copy(), geo.w[1]
            h.w = None; h = h.mirrored()
            h.w = ('map', {b[:-2] + ('.R' if b[-1] == 'L' else '.L') if b[-2:] in ('.L', '.R') else b: x for b, x in w.items()}, 0)
            super().add(h, **kw)
        return super().add(geo, *a, **kw)

    def _dress(s):
        """Close garments of human.py are made of many small triangles: calm cloth needs a third of them."""
        n0 = len(s.parts)
        super()._dress()
        for g in s.parts[n0:]:
            n = sum(len(f) - 2 for f in g.f)
            if n > 900 and g.w[0] == 'map':
                _slim(g, max(.30, 700 / n))

    def finish(s, **kw):
        s._dress()
        for f in s._forms:
            n0 = len(s.parts)
            f._dress()
            for g in s.parts[n0:]:
                n = sum(len(q) - 2 for q in g.f)
                if n > 2600:
                    _slim(g, 2600 / n)
        count(s)
        super().finish(**kw)

    def shoes(s, *a, **kw):
        n0 = len(s.parts)
        super().shoes(*a, **kw)
        for g in s.parts[n0:]:
            n = sum(len(q) - 2 for q in g.f)
            if n > 1100:
                w = Monster._weights(s, g); g.w = ('map', w, 0)
                _slim(g, 1100 / n)

    def sleeve(s, fn, drop=1.15, wide=.30, t0=.30, thick=.012, lining=V0):
        """The wide sleeve of a robe on both arms: a tube round the arm that opens at the wrist, and a bag of cloth below it that hangs down whatever the arm
        does (call m.hang(a, f) in `live`). drop, wide in heads. fn paints: t.x runs along the arm, t.z down the cloth, t.y > .5 is the inside."""
        U = s.U
        S0, E, W = s.P['shoulder'], s.P['elbow'], s.P['wrist']
        path = spline(np.array([S0 + (E - S0) * t0, S0 + (E - S0) * .7, E, E + (W - E) * .5, E + (W - E) * .97]), 5)
        n, k = len(path), 28
        q = np.linspace(0, 1, n)
        a = np.linspace(0, 2 * pi, k, endpoint=False)
        T = unit(W - S0); side = unit(np.cross(T, UP)); up_ = np.cross(side, T)
        dn = smoothstep(q, .20, .52) * drop * U
        rows = []
        for o in (0, thick / U):
            R = []
            for i in range(n):
                r = (wide * (.84 + .16 * q[i]) - o) * U
                c, sn = cos(a), sin(a)
                low = np.clip(-sn, 0, 1)
                w = r * np.where(sn < 0, 1 - .80 * smoothstep(low * dn[i], .05 * U, .55 * U) , 1)
                R.append(path[i] + np.outer(w * c * .85, side) + np.outer(np.where(sn > 0, r * sn * .80, 0), up_) + np.outer(-(np.sign(low) * low ** .75) * (r * .8 + dn[i] - o * U), UP))
            rows.append(np.array(R))
        g = sheet(rows[0], rows[1], True)
        hang = np.clip((np.repeat(path[None], k, 0).transpose(1, 0, 2).reshape(-1, 3)[:, 2] - rows[0].reshape(-1, 3)[:, 2]) / U, 0, 9)
        qq = np.repeat(q, k); dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        g.p0 = np.vstack([np.stack([np.repeat(dist, k), np.full(n * k, float(j)), hang * U], 1) for j in (0, 1)])
        g.LEN, g.DROP = dist[-1], (wide * .8 + drop) * U
        el = q[10]
        fore = smoothstep(qq, el - .10, el + .10)
        h = smoothstep(hang, wide * .7, wide * .7 + .45) * smoothstep(qq, .25, .55)
        b = E + (W - E) * .45
        s.bone('slv.L', b, b - UP * drop * U, 'fore.L'); s.bone('slv.R', b * [-1, 1, 1], b * [-1, 1, 1] - UP * drop * U, 'fore.R')
        w = {'upper.L': (1 - fore) * (1 - h), 'fore.L': fore * (1 - h), 'slv.L': h}
        g.w = ('map', {x: np.tile(y, 2) for x, y in w.items()}, 0)
        s.slv = (T, E, W)
        s.sleeve_size = (g.LEN, g.DROP)
        s.add(g.use('cloth').brush(fn), mirror=True)
        return g

    def hang(s, a, f, lag=.55):
        """Sleeves hang from the arm, turned with it, and trail a little behind its movement."""
        T, E, W = s.slv
        for q, n in ((1, '.L'), (-1, '.R')):
            d0 = (W - E) * [q, 1, 0]
            e, w = a.at('fore' + n, E * [q, 1, 1]), a.at('fore' + n, W * [q, 1, 1])
            d = np.array(w - e) * [1, 1, 0]
            flat_ = np.linalg.norm(d) / (np.linalg.norm(np.array(w - e)) + 1e-9)
            yaw = math.atan2(d0[0] * d[1] - d0[1] * d[0], d0 @ d) if flat_ > .12 else s._yaw.get(n, 0)
            old = s._yaw.get(n, yaw) if f else yaw
            yaw = old + ((yaw - old + pi) % (2 * pi) - pi) * .6
            s._yaw[n] = yaw
            p = np.array(e + (w - e) * .5); v = p - s._last.get(n, p) if f else p * 0
            s._last[n] = p; s._vel[n] = s._vel.get(n, 0) * .72 + v * .28 if f else v
            t = -s._vel[n] * lag / s.U * 3.2
            tilt = Vector((0, 0, -1)).rotation_difference(Vector((*np.clip(t[:2], -1.1, 1.1), -1 + .4 * min(1, abs(t[2])))))
            a.turn('slv' + n, tilt @ Quaternion((0, 0, 1), yaw))

    _yaw, _last, _vel = {}, {}, {}


def _slim(g, keep):
    """Fewer triangles for a calm garment; weights come from the nearest old points, left and right kept apart."""
    w = g.w[1]
    side = sum((np.asarray(x) * (1 if b.endswith('.L') else -1) for b, x in w.items() if b[-2:] in ('.L', '.R')), np.zeros(len(g.v)))
    old, art, surf = g.v + np.outer(side, [2., 0, 0]), g.art, g.surf
    keep_ = g.v.copy()
    g.p0 = old.copy()
    g.decimate(int(sum(len(f) - 2 for f in g.f) * keep))
    kd = KDTree(len(old))
    for i, v in enumerate(old):
        kd.insert(v, i)
    kd.balance()
    near = [kd.find_n(v, 4) for v in g.p0]
    ix = np.array([[x[1] for x in n] for n in near]); iw = np.array([[1 / (x[2] ** 2 + 1e-8) for x in n] for n in near]); iw /= iw.sum(1, keepdims=True)
    g.w = ('map', {b: (np.asarray(x)[ix] * iw).sum(1) for b, x in w.items()}, 0)
    g.p0 = g.v.copy()


def hem(t, at, axis_v, w=.03, c=V1):
    """A sewn border: a band of colour with a thin gold line above it."""
    k = t.band(axis_v, at, w)
    t.paint(c, k).raise_(.006, k)
    return gold(t, t.band(axis_v, at - w * .95, .010))


class Wing:
    """A wing like a cloak: five rays that turn about the shoulder, one sheet of cloth-thin feathers over them.
    fold(P, k): 0 closed on the back .. 1 as built .. 1.4 wide open."""

    def __init__(s, m, root, parent, ang=(6, 27, 50, 74, 100), L=(1.5, 1.8, 1.95, 1.8, 1.25), n=9, back=.18, art=None, thick=.016, name='wg', mat='cloth', cut=.13):
        s.m, s.ang, s.name = m, np.radians(ang), name
        root = np.asarray(root, float)
        ray = lambda th, r: root + np.stack([r * sin(th), .10 * r + back * r * r * .5, -r * cos(th)], -1)
        s.bones = []
        for i, th in enumerate(s.ang):
            b = m.chain(f'{name}{i}_', [ray(np.array(th), np.array(x * L[i])) for x in (.02, .45, 1.0)], parent, '.L')
            s.bones.append(b)
        for b in [x for c in s.bones for x in c]:
            h, t, p = m.bones[b]; f = np.array([-1, 1, 1])
            m.bones[b[:-2] + '.R'] = (h * f, t * f, p[:-2] + '.R' if p.endswith('.L') else p)
        U = np.linspace(0, 1, n * 8 + 1); V = np.linspace(.05, 1, 12)
        uu, vv = np.meshgrid(U, V)
        x = uu * (len(ang) - 1); th = np.interp(x, range(len(ang)), s.ang); ln = _smooth_interp(x, L)
        tip = np.abs(((uu * n) % 1) - .5) * 2
        r = vv * ln * (1 - cut * tip ** 1.6 * smoothstep(vv, .5, 1))
        P = ray(th, r); P[..., 1] += .022 * np.cos(uu * n * 2 * pi) * smoothstep(vv, .3, .9)
        d1, d2 = np.gradient(P, axis=0), np.gradient(P, axis=1)
        N = np.cross(d1, d2); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
        N *= np.sign(N[6, len(U) // 2, 1])
        t_ = thick * (1.4 - .8 * vv)[..., None]
        g = sheet(P + N * t_ / 2, P - N * t_ / 2, False, np.stack([uu * 1.0, vv * 1.0], -1), mat=mat)
        w, uv, xx = {}, np.tile(vv.ravel(), 2), np.tile(x.ravel(), 2)
        far_ = smoothstep(uv, .30, .62)
        for i, c in enumerate(s.bones):
            h = np.clip(1 - np.abs(xx - i), 0, 1)
            w[c[0]] = h * (1 - far_); w[c[1]] = h * far_
        g.w = ('map', w, 0)
        s.n, s.L = n, L
        m.add(g.brush(art or s.feathers), mirror=True)

    def feathers(s, t, dark=(INK, N0, N1, N2), tip=N3, sign=None):
        """Rows of feathers: long flights below, two rows of coverts, small ones at the shoulder. The outside is t.y < .5."""
        u, v = t.x, t.z
        wash(t, v, [(0, dark[3]), (.35, dark[2]), (.7, dark[1]), (1, dark[0])], INK, .4)
        rad = np.interp(u, np.linspace(0, 1, len(s.L)), s.L) * v
        for (n, a, b, off) in ((s.n, .50, 1.01, 0), (s.n + 2, .34, .66, .3), (s.n + 4, .18, .46, .6)):
            f = (u * n + off) % 1 - .5
            end = b - (.10 * (np.abs(f) * 2) ** 2 if a < .5 else 0)
            on = t.soft((end - v) * 1.4, .004) * (v > a - .25 if a < .5 else 1) * (v > .10)
            k = _brush._hash(np.floor(u * n + off).astype(np.int32), np.zeros(len(u), np.int32) + n, np.zeros(len(u), np.int32), 1)
            if a < .5:
                t.shade(.75, smoothstep((v - end) * 1.4, .07, 0) * (v > end), INK)
            lo_ = np.clip((v - (end - (b - a) * 1.25)) / ((b - a) * 1.25), 0, 1)
            t.paint(t.ramp(lo_, [(0, dark[1]), (.55, dark[2]), (.86, dark[3]), (1, tip)]), on).shade(.30, on * k, INK)
            w = rad / n * 1.6 + 1e-3                                         # width of a feather here, metres
            t.paint(P1, t.band(f * w, 0, .012) * on * (.65 if a >= .5 else .35)).raise_(.004, t.band(f * w, 0, .012) * on)
            barb = np.abs(((lo_ * (b - a) * 2.0 - np.abs(f) * .30) / .055) % 1 - .5) * 2
            t.shade(.28, smoothstep(barb, .72, .95) * on, INK)
            t.shade(.55, smoothstep(np.abs(f), .42, .5) * on, INK)

    def fold(s, P, k, up=0.0, sweep=0.0, R=None):
        """Adds the pose of both wings to P. k opens, up lifts the whole wing (degrees), sweep takes it back (+) or forward (-)."""
        for n, q, (kk, u_, sw) in (('.L', 1, (k, up, sweep)), ('.R', -1, R or (k, up, sweep))):
            for c, th in zip(s.bones, s.ang):
                d = math.degrees(th) * (kk - 1) + u_ * (.35 + .65 * th / s.ang[-1])
                P[c[0][:-2] + n] = dict(rot=(sw * .3 * (1 - th), -q * d, q * sw * smoothstep(th, 0, 1.2)))
                P[c[1][:-2] + n] = dict(rot=(0, -q * d * .06, q * sw * .4 * smoothstep(th, 0, 1.2)))
        return P

    def soft(s, w=.34, gain=.8, amp=2.0):
        return [dict(bones=[c[1][:-2] + n], w=w, gain=gain, amp=amp, phase=i * .5, most=30) for i, c in enumerate(s.bones) for n in ('.L', '.R')]


def _smooth_interp(x, y):
    return pchip(np.arange(len(y)), np.asarray(y, float), np.ravel(x)).reshape(np.shape(x))


# ---------------------------------------------------------------- folded paper
def facet(g):
    """Every face gets its own corners, so that light breaks at each crease. Call it last (weights and coordinates come along)."""
    ix = np.array([i for f in g.f for i in f])
    n, F = 0, []
    for f in g.f:
        F.append(tuple(range(n, n + len(f)))); n += len(f)
    p0, w = g._p0()[ix], g.w
    g.v, g.col, g.f = g.v[ix], g.col[ix], F
    g.p0, g.sharp = p0, 180
    if w and w[0] == 'map':
        g.w = ('map', {b: np.asarray(x)[ix] for b, x in w[1].items()}, 0)
    return g


def folded_tube(path, r, k=8, up=(0, 0, 1), waist=.88):
    """A tube of paper pressed into triangles, as a sheet does that is wrung round a pole. path: points, one ring at each; r: radius of each ring.
    Own coordinates: (metres round, 0, metres along). g.s = 0..1 along, g.step = (metres between corners, metres between rings)."""
    P = np.asarray(path, float); n = len(P)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.zeros_like(P); v = np.asarray(up, float)
    for i in range(n):
        v = v - T[i] * (v @ T[i]); v = v / np.linalg.norm(v); N[i] = v
    S = np.cross(T, N)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    V_, Q, F, s = [], [], [], []
    R = float(np.max(r))
    def corner(i, j):
        a = 2 * pi * (j + .5 * (i % 2)) / k
        q = r[i] * (1 if i % 2 else waist)
        V_.append(P[i] + S[i] * q * sin(a) + N[i] * q * cos(a)); Q.append((a * R, 0, L[i])); s.append(L[i] / L[-1])
        return len(V_) - 1
    for i in range(n - 1):
        for j in range(k):
            if i % 2 == 0:
                F.append((corner(i, j), corner(i, j + 1), corner(i + 1, j))); F.append((corner(i, j + 1), corner(i + 1, j + 1), corner(i + 1, j)))
            else:
                F.append((corner(i, j), corner(i + 1, j + 1), corner(i + 1, j))); F.append((corner(i, j), corner(i, j + 1), corner(i + 1, j + 1)))
    g = Geo(np.array(V_), F, mat='cloth', sharp=180)
    g.p0, g.s, g.R, g.N, g.S = np.array(Q, float), np.array(s), R, N, S
    c = g.v[list(g.f[2 * k + 1])]
    if np.cross(c[1] - c[0], c[2] - c[0]) @ (c.mean(0) - (P[1] + P[2]) / 2) < 0:
        g.f = [f[::-1] for f in g.f]
    g.step = (2 * pi * R / k, L[-1] / (n - 1))
    return g


def creases(t, step, amount=.5):
    """Worn, pale creases and facets of slightly different tone on a folded_tube whose rings lie evenly."""
    a, b = t.x / step[0], t.z / step[1]
    tri = np.abs(np.stack([b, a - b / 2, a + b / 2]) - np.round(np.stack([b, a - b / 2, a + b / 2]))) * np.array([[step[1]], [step[0] * .9], [step[0] * .9]])
    d = tri.min(0).astype(np.float32)
    side = (np.floor(b) + np.floor(a - b / 2) + np.floor(a + b / 2)) % 2
    t.shade(.13, side, N0).light(.05, 1 - side, P2)
    t.paint(P0, t.soft(.006 - d, .004) * amount).raise_(.004, t.soft(.010 - d, .010))
    return d


def poly(points, faces, mat='cloth', mirror=True):
    """A folded form from named points {'nose': (x, y, z), ...} and faces 'nose brow cheek', mirrored in x: a name with ' is its twin."""
    P = {k: A(*p) for k, p in points.items()}
    P.update({k + "'": p * [-1, 1, 1] for k, p in list(P.items())})
    F = []
    for f in faces:
        q = f.split(); F.append(q)
        tw = [x[:-1] if x.endswith("'") else x + "'" for x in q]
        if mirror and {tuple(P[x]) for x in tw} != {tuple(P[x]) for x in q}:
            F.append(tw[::-1])
    c = np.mean([P[k] for k in points], 0) * [0, 1, 1]
    V_, out = [], []
    for q in F:
        p = np.array([P[x] for x in q]); nrm = np.cross(p[1] - p[0], p[2] - p[0])
        if nrm @ (p.mean(0) - c) < 0:
            p = p[::-1]
        out.append(tuple(range(len(V_), len(V_) + len(p)))); V_ += list(p)
    return Geo(np.array(V_), out, mat=mat, sharp=180)


def count(m, top=14):
    """Where the triangles are: call with --parts."""
    if '--parts' not in sys.argv:
        return
    T = {}
    for g in m.parts:
        k = ('fx ' if g.fx else '') + g.mat[:6] + ' ' + (g.art.__name__ if g.art else '-') + ' ' + list(g.w[1])[0].split('.')[0].rstrip('0123456789')
        a = T.setdefault(k, [0, 0]); a[0] += sum(len(f) - 2 for f in g.f); a[1] += 1
    print('PARTS total', sum(v[0] for v in T.values()), 'effects', sum(v[0] for k, v in T.items() if k[:2] == 'fx'))
    for k, v in sorted(T.items(), key=lambda q: -q[1][0])[:top]:
        print('PARTS', v[0], v[1], k)


# ---------------------------------------------------------------- armour of lacquer and silk cord
def lames(t, u, v, h=.20, lace=.16, mask=1., c=(INK, N0, N1), cord=V1):
    """Rows of lacquered scales tied with silk: every row h high, dark above, with a row of broad cords that hang over the next. v runs up."""
    k = np.floor(v / h); f = v / h - k
    t.paint(t.ramp(f, [(0, c[0]), (.18, c[1]), (.9, c[2]), (1, N2)]), mask)
    t.raise_(.012, smoothstep(f, 0, .14) * mask)
    a = np.abs(((u / lace + .5 * (k % 2)) % 1) - .5) * lace
    w = t.soft(lace * .20 - a) * t.soft((.62 - f) * h) * t.soft((f - .10) * h) * mask
    t.paint(cord, w).shade(.45, w * smoothstep(f, .35, .10), V0).raise_(.010, w)
    gold(t, t.band(f * h, .95 * h, .014) * mask)
    return t


# ---------------------------------------------------------------- what the warriors of the deck share: lit slits instead of eyes, a black blade, claws
def slits(m, bone, at, w=.055, h=.016, x=.07, tilt=18, yaw=24, col='#ffc76a'):
    """Two narrow lights under a brow: no ball, no lid."""
    for q in (1, -1):
        g = ball((w, w * .35, h), 16, 8); v = g.v; k = v[:, 0] * q / w
        v[:, 2] *= np.interp(k, [-1, -.2, 1], [.55, 1.15, .75]); g.p0 = v.copy(); g.sharp = 180
        m.add(g.use('glow:' + col).brush(lambda t: t.paint(t.ramp(np.hypot(t.x / w, t.z / h), [(0, '#fff0c4'), (.55, col), (1, '#d8622a')]))).rot(0, -q * tilt, 0).rot(0, 0, q * yaw).move(*(np.asarray(at, float) + A(q * x, 0, 0))), bone)


def frame(m, q):
    """The place in a hand where a weapon goes: P(x, y, z) with z along the grip, x across, y away from the palm; and the three axes."""
    gr, ax, pn = m.grip[q]; side = np.cross(ax, pn); y = np.cross(ax, side)
    return (lambda x, y_=0.0, z=0.0: gr + side * x + y * y_ + ax * z), side, y, ax


def blade_in(m, q, L=1.2, w=.032, curve=.16, grip=(-.20, .16), hand='hand.R', c=(INK, N0, N1), edge='#eef2ff', wrap=V1):
    """A long blade: dark back, an edge of light with a wave where they meet, a gold guard, a wrapped grip. Returns the point."""
    P, side, y, ax = frame(m, q)
    m.add(tube([P(0, 0, grip[0]), P(0, 0, 0), P(0, 0, grip[1])], [(.022, .027)] * 3, 14, 4, sharp=180, up=side).use('cloth').brush(lambda t: (wash(t, t.z, [(0, V0), (.4, wrap)], V0), t.paint(P1, t.soft(.012 - np.abs(((t.z / .070) % 1) - .5) * .070 - np.abs(t.x) * .45)))), hand)
    m.add(turned([(0, -.012), (.055, -.012), (.064, 0), (.055, .012), (0, .012)], 26, 2, 'metal').scale(1, 1.25, 1).aim(P(0, 0, grip[1] + .012), ax, side).brush(lambda t: gold(t, 1 + 0 * t.x, relief=0)), hand)
    k = np.linspace(0, 1, 28); B = np.array([P(-curve * i ** 2, 0, grip[1] + .02 + L * i) for i in k])
    g = sweep(B, y, np.interp(k, [0, .1, .88, 1], [w, w * .95, w * .85, .002]), np.interp(k, [0, .92, 1], [.011, .008, .001]), 0, 10).use('metal')
    s = 1.0 if np.dot(g.v[np.argmax(g.u * (np.abs(g.t - .5) < .05))] - B[14], side) > 0 else -1.0

    def fn(t):
        v = t.x / w * s
        t.paint(t.ramp(v, [(-1, c[0]), (.1, c[1]), (.42, c[2])]))
        t.paint(t.ramp(v, [(.2, N3), (.8, edge)]), t.soft((v - .40 - .11 * np.sin(t.z * 21) - .05 * np.sin(t.z * 47)) * w, .002))
    m.add(g.brush(fn), hand)
    return B[-1]


def claw(at, out, palm, s=1.0, spread=.30, n=4, tris=1500):
    """An armoured claw in one piece: at = wrist, out = where the fingers go, palm = where they bend to."""
    at, out, palm = np.asarray(at, float), unit(out), np.asarray(palm, float); palm = unit(palm - out * (palm @ out)); e = np.cross(out, palm)
    fs = [ball((.085 * s, .085 * s, .048 * s), 14, 9).aim(at + out * .07 * s, palm, out)]
    for k in [*np.linspace(-1, 1, n), 9]:
        th = k == 9; k = 1.6 if th else k
        d = unit(out + e * k * spread * (1.7 if th else 1)); p = at + out * (.03 if th else .10) * s + e * k * .062 * s; L = (.17 if th else .235 - .03 * abs(k)) * s
        fs.append(tube([p, p + d * L * .45 - palm * .028 * s, p + d * L * .85 + palm * .02 * s, p + d * L + palm * .105 * s], [.034 * s, .032 * s, .024 * s, .002], 8, 4))
    g = fuse(fs, .013 * s, 3, tris); g.p0 = g.v.copy(); g.sharp = 180
    return g


def claw_paint(at, reach=.24, c=(INK, N0, N2)):
    """Lacquer on the back of the hand, pale horn at the points. at = wrist (left hand)."""
    def fn(t):
        l = np.linalg.norm(np.stack([np.abs(t.wx), t.wy, t.wz], 1) - np.asarray(at, float), axis=1)
        wash(t, t.n[:, 2], [(-1, c[0]), (0, c[1]), (1, c[2])], INK); t.paint(t.ramp(l / reach, [(.80, P0), (1.1, P2)]), t.soft(l - reach * .80)); gold(t, t.band(l, reach * .78, .012))
    return fn
