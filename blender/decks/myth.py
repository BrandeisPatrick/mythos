"""The shared workshop of the Greek deck (deck='Myth'): see myth.md for the rules. Every monster of the deck imports this file.

    from myth import *
    S = Stone()                                         # sculpt one body out of soft forms: S.limb(path, radii), S.egg(centre, radii), cut=True digs
    m.add(S.mesh(.018, 24000, paint), bones=[...])      # one skin without seams; paint(t) is a brush (see ../brush.py)
    marble(t, 0, 2); cracks(t, .6); frieze(t, u, v, .9, .14, 'key'); sign(t, p, n, .12)     # the family's paint
    m = Beast(...); m.leg(...); m.move('attack', 60, keys, feet)                             # paws and hooves stay where they stand
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
bpy.utils.expose_bundled_modules()
import openvdb
from human import *
import forge as _kit
from brush import Tex

# ---------------------------------------------------------------- the three colours of the family and their steps
M0, M1, M2, M3 = '#bfb0cc', '#dccfdc', '#f4eee8', '#fffdf8'      # white marble: violet and rose in the shade, warm white in the light
B0, B1, B2, B3 = '#262e1a', '#47522a', '#737d42', '#b9bd86'      # olive: the glaze of the friezes and old bronze with its green skin
O0, O1, O2, O3 = '#a3640e', '#cf8f1e', '#e0a92e', '#ffe59a'      # gold
L0, L1, L2 = '#3a4a1c', '#73853a', '#b4bd6a'                      # olive and laurel, the accent
EYE = 'glow:#ffb52e'
SIDES = ((1, '.L'), (-1, '.R'))
sst = smoothstep


# ---------------------------------------------------------------- sculpting: soft forms melt into one skin
def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * h * k / 6


class Stone:
    def __init__(s):
        s.ops, s.locks = [], []

    def _add(s, fn, lo_, hi_, k, cut, tag, mirror):
        s.ops.append((fn, np.asarray(lo_, float), np.asarray(hi_, float), k, cut, tag))
        if mirror:
            f = np.array([-1, 1, 1])
            a, b = np.asarray(lo_, float) * f, np.asarray(hi_, float) * f
            s.ops.append((lambda P, fn=fn: fn(P * f), np.minimum(a, b), np.maximum(a, b), k, cut, tag))
        return s

    def limb(s, path, r, k=.05, cut=False, tag='', mirror=False, squash=None, res=5):
        """A tapering form along a curve. squash=(axis, f): f < 1 flattens it along that axis."""
        p = spline(np.asarray(path, float), res)
        rr = np.asarray(r, float)
        rr = np.full(len(path), float(rr)) if rr.ndim == 0 else rr
        rr = np.maximum(spline(np.stack([rr, rr], 1), res)[:, 0], .002)
        ax, f = (unit(squash[0]), squash[1]) if squash else (None, 1)

        def fn(P):
            d = np.full(len(P), 9.)
            for a, b, ra, rb in zip(p[:-1], p[1:], rr[:-1], rr[1:]):
                e = b - a
                t = np.clip(((P - a) @ e) / max(e @ e, 1e-12), 0, 1)
                o = P - a - np.outer(t, e)
                if ax is not None:
                    o = o + np.outer(o @ ax, ax) * (1 / f - 1)
                d = np.minimum(d, (np.linalg.norm(o, axis=1) - (ra + (rb - ra) * t)) * (.5 + .5 * f if f < 1 else 1))
            return d
        m_ = rr.max() * max(1, f)
        s._add(fn, p.min(0) - m_, p.max(0) + m_, k, cut, tag, mirror)
        if tag.startswith('lock'):
            s.locks += [p] + ([p * [-1, 1, 1]] if mirror else [])
        return s

    def egg(s, c, r, rot=(0, 0, 0), k=.05, cut=False, tag='', mirror=False):
        """An ellipsoid; rot in degrees, X then Y then Z."""
        c, r = np.asarray(c, float), np.asarray((r,) * 3 if np.isscalar(r) else r, float)
        R = np.array(Euler([math.radians(a) for a in rot], 'XYZ').to_matrix())

        def fn(P):
            q = (P - c) @ R
            k0, k1 = np.linalg.norm(q / r, axis=1), np.linalg.norm(q / r ** 2, axis=1)
            return np.where(k0 < 1e-6, -r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-9))
        e = np.sqrt(((R * r) ** 2).sum(1))
        return s._add(fn, c - e, c + e, k, cut, tag, mirror)

    def dist(s, P, tag=None):
        """Signed distance of points to the body (or to the forms with this tag)."""
        P = np.asarray(P, float)
        d = np.full(len(P), .30)
        for fn, a, b, k, cut, g in s.ops:
            if tag is not None and (g != tag or cut):
                continue
            w = k + .06 if tag is None else .30
            i = np.nonzero(((P > a - w) & (P < b + w)).all(1))[0]
            if len(i):
                q = fn(P[i])
                d[i] = -smin(-d[i], q, k) if cut else smin(d[i], q, k)
        return d

    def mesh(s, voxel=.02, tris=20000, paint=None, mat='stone', col=M2, ground=None):
        lo_ = np.min([a for _, a, _, _, c, _ in s.ops if not c], 0) - .08
        hi_ = np.max([b for _, _, b, _, c, _ in s.ops if not c], 0) + .08
        n = np.ceil((hi_ - lo_) / voxel).astype(int) + 1
        ax = [lo_[i] + voxel * np.arange(n[i]) for i in range(3)]
        D = np.full(n, .30, np.float32)
        for fn, a, b, k, cut, g in s.ops:
            i0 = [max(int((a[i] - k - .06 - lo_[i]) / voxel), 0) for i in range(3)]
            i1 = [min(int((b[i] + k + .06 - lo_[i]) / voxel) + 2, n[i]) for i in range(3)]
            sl = tuple(slice(x, y) for x, y in zip(i0, i1))
            G = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
            q, d = fn(G), D[sl].ravel()
            D[sl] = (-smin(-d, q, k) if cut else smin(d, q, k)).reshape(D[sl].shape)
        if ground is not None:                                       # cut flat where it stands
            D = np.maximum(D, (ground - ax[2])[None, None, :]).astype(np.float32)
        g = openvdb.FloatGrid(.30)
        g.copyFromArray(D)
        p, q = g.convertToQuads(0.0)
        p = p * voxel + lo_
        out = Geo(p, q[:, ::-1], mat=mat, sharp=180)
        v = out.v[out.f[0][0]]
        nn = out.normals()
        i = int(np.argmax(out.v[:, 2]))
        if nn[i, 2] < 0:
            out.f = [x[::-1] for x in out.f]
        _kit._modify(out, 'SMOOTH', factor=.4, iterations=2)
        out.decimate(tris)
        out.p0 = out.v.copy()
        out.paint(col)
        return out.surface('smooth').brush(paint) if paint else out.surface('smooth')

    def snap(s, pts, out=0.0):
        """Bring points onto the skin."""
        P = np.asarray(pts, float).reshape(-1, 3).copy()
        for _ in range(12):
            P -= s.normal(P) * (s.dist(P) - out)[:, None] * .8
        return P

    def normal(s, P):
        P, e = np.asarray(P, float).reshape(-1, 3), 2e-3
        n = np.stack([s.dist(P + e * np.eye(3)[i]) - s.dist(P - e * np.eye(3)[i]) for i in range(3)], 1)
        return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)

    def relief(s, t, most=.012):
        """Gives back to the light mesh what thinning took from the sculpted form."""
        t.raise_(1, np.clip(-s.dist(t.w), -most, most) * (np.abs(s.dist(t.w)) < .03))
        return t

    def strands(s, t, tag, n=5, depth=.006, dark=.5):
        """Sculpted hair: grooves that run along every lock."""
        d, side, along = np.full(len(t.w), 9., np.float32), np.zeros(len(t.w), np.float32), np.zeros(len(t.w), np.float32)
        on = s.dist(t.w, tag) < .02
        i_ = np.nonzero(on)[0]
        P = t.w[i_].astype(float)
        dd, ss, aa = np.full(len(P), 9.), np.zeros(len(P)), np.zeros(len(P))
        for p in s.locks:
            near_ = ((P > p.min(0) - .12) & (P < p.max(0) + .12)).all(1)
            j_ = np.nonzero(near_)[0]
            if not len(j_):
                continue
            Q = P[j_]
            for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
                e = b - a
                k = np.clip(((Q - a) @ e) / max(e @ e, 1e-12), 0, 1)
                o = Q - a - np.outer(k, e)
                q = np.linalg.norm(o, axis=1)
                u = np.cross(unit(e), A(.31, .77, .55)); u /= np.linalg.norm(u)
                w = np.cross(unit(e), u)
                hit = q < dd[j_]
                jj = j_[hit]
                dd[jj], ss[jj], aa[jj] = q[hit], np.arctan2(o[hit] @ u, o[hit] @ w), (i + k[hit]) / (len(p) - 1)
        g = .5 + .5 * cos(ss * n + aa * 1.5)
        m_ = np.zeros(len(t.w), np.float32)
        m_[i_] = sst(g, .55, .98) * sst(aa, 0, .15)
        side[i_] = aa
        t.shade(dark, m_, '#8a4312').raise_(-depth, m_)
        return on.astype(np.float32), side


# ---------------------------------------------------------------- painting
def ways(t, paths, reach=.2):
    """Distance of every pixel to the nearest of several curves in space, and how far along it lies (0..1)."""
    d, k = np.full(len(t.w), 9., np.float32), np.zeros(len(t.w), np.float32)
    for p in paths:
        p = np.asarray(p, float)
        i_ = np.nonzero(((t.w > p.min(0) - reach) & (t.w < p.max(0) + reach)).all(1))[0]
        if not len(i_):
            continue
        Q = t.w[i_]
        for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
            e = b - a
            q = np.clip(((Q - a) @ e) / max(e @ e, 1e-12), 0, 1)
            f = np.linalg.norm(Q - a - np.outer(q, e), axis=1)
            hit = f < d[i_]
            d[i_[hit]], k[i_[hit]] = f[hit], ((i + q) / (len(p) - 1))[hit]
    return d, k


def draw3(t, paths, width=.014, taper=.7, soft=None, on=None):
    """Lines in space, laid on the skin. on: the Stone whose skin they are pressed to first."""
    P = [spline(np.asarray(p, float), 5) for p in paths]
    d, k = ways(t, [on.snap(p) for p in P] if on else P)
    return t.soft(width / 2 * (1 - taper * np.abs(k * 2 - 1) ** 2) - d, soft)


def gold(t, m, relief=.006, dark=.55):
    """Lays gold on: light where it looks up, amber where it looks down, a dark seat round it."""
    n = t.n[:, 2] * .55 + t.n[:, 0] * .2 - t.n[:, 1] * .15 + .10 * t.noise(.12, 91, 1)
    t.paint(t.ramp(n, [(-.6, O0), (-.05, O1), (.25, O2), (.62, O3)]), m)
    t.raise_(relief, m)
    return t


def marble(t, lo_=0., hi_=2., seed=1, vein=1., deep=M0, mid=M1, light=M2, top=M3, cut=.16):
    """White marble, matt: violet below, warm white above, a few fine grey veins, and the flat planes a chisel leaves (cut: their size)."""
    z = (t.wz - lo_) / (hi_ - lo_) + .06 * t.noise(.55, seed, 2, 'w')
    t.paint(t.ramp(z, [(-.05, mix(deep, mid, .45)), (.22, mid), (.55, light), (1.0, top)]))
    q = t.w @ unit(A(.55, .35, 1.)) + .30 * t.noise(.75, seed + 5, 2, 'w') + .04 * t.noise(.16, seed + 6, 2, 'w')
    a = np.abs((q / .55 + seed * .37) % 1 - .5) * .55
    k = sst(t.noise(.6, seed + 3, 1, 'w'), -.5, .3)
    t.paint('#cdc2d4', (1 - sst(a, .0, .075)) * k * .40 * vein).paint('#9d92ac', (1 - sst(a / (.003 + .006 * k), .3, 1.5)) * k * .60 * vein)
    if cut:
        from brush import _hash
        p = t.w / cut
        c = np.floor(p).astype(np.int32); best = np.full(len(p), 9., np.float32); at = np.zeros((len(p), 3), np.float32); no = np.zeros((len(p), 3), np.float32)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for l in (-1, 0, 1):
                    I = [c[:, 0] + i, c[:, 1] + j, c[:, 2] + l]
                    o = np.stack([_hash(*I, seed + e) for e in (1, 2, 3)], 1)
                    C = np.stack(I, 1) + .5 + (o - .5) * .9
                    d = np.linalg.norm(C - p, axis=1); h = d < best
                    best = np.where(h, d, best); at = np.where(h[:, None], C, at); no = np.where(h[:, None], o[:, ::-1] - .5, no)
        tilt = ((p - at) * no).sum(1)                                              # every cell is one plane, leaning a little its own way
        t.raise_(.07 * cut, tilt)
        t.shade(.13, sst(-tilt, .0, .35), '#8f7fb0')
    t.shade(.30, sst(-t.n[:, 2], .1, .95), '#a592c4')
    t.shade(.80, sst(t.hollow, .14, .70), '#a58fc0').shade(.25, sst(t.hollow, .5, .95), '#c98ea0')
    t.light(.35, sst(t.n[:, 2], .45, .95) * (1 - t.hollow), '#fffef8')
    return t


def joint(t, c, n, reach, width=.045, seed=0, where=1.):
    """One broad joint of gold right through a form, where the stone broke: the plane through c with normal n, felt within `reach` metres of c."""
    c, n = np.asarray(c, float), unit(n)
    q = t.w - c
    s1 = unit(np.cross(n, A(.3, .8, .52)))
    zig = np.abs(((q @ s1) / .30 + seed * .31) % 1 - .5) * .16 + .10 * t.noise(.30, 60 + seed, 2, 'w') + .03 * t.noise(.09, 70 + seed, 1, 'w')
    slant = np.sqrt(np.maximum(1 - (t.n @ n) ** 2, .10))
    d = np.abs(q @ n + zig - .04) / slant
    r = np.linalg.norm(q, axis=1)
    k = sst(reach - r, 0, reach * .25) * where
    w = width * (1 + .30 * t.noise(.14, 80 + seed, 1, 'w'))
    m = t.soft(w / 2 * k - d) * (k > .02)
    t.shade(.55, t.soft(w / 2 * k + .010 - d, .008) * (k > .02) * (1 - m), '#8a6a9a')
    gold(t, m, .009)
    return m


def chip(t, c, r, seed=0, where=1.):
    """A piece that broke off and was made again in gold: all that lies within r of c, with a jagged edge."""
    d = np.linalg.norm(t.w - np.asarray(c, float), axis=1) + r * (.28 * t.noise(r * .7, 90 + seed, 2, 'w'))
    m = t.soft(r - d) * where
    t.shade(.6, t.soft(r + .012 - d, .008) * (1 - m) * where, '#8a6a9a')
    gold(t, m, .010)
    f, _, k = t.cells(max(r * .5, .05), 5 + seed, 'w')
    t.shade(.25, (k > .5) * m, '#a8661c')
    return m


def cracks(t, size=.5, seed=3, width=.016, much=.45, where=1., relief=.007):
    """Broken once and joined with gold: long joints that run out, never a net. much: the share of the joints that shows."""
    from brush import _hash
    q = (t.w + np.stack([t.noise(.34, seed + 20 + i, 2, 'w') for i in range(3)], 1) * .085) / size
    c = np.floor(q).astype(np.int32)
    f1, f2, i1, i2 = (np.full(len(q), v, np.float32) for v in (9, 9, 0, 0))
    p1, p2 = np.zeros((len(q), 3), np.float32), np.zeros((len(q), 3), np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for d in (-1, 0, 1):
                i, j, k = c[:, 0] + a, c[:, 1] + b, c[:, 2] + d
                o = np.stack([_hash(i, j, k, seed + e) for e in (1, 2, 3)], 1)
                C = np.stack([i, j, k], 1) + .5 + (o - .5) * .95
                D, n = np.linalg.norm(C - q, axis=1), _hash(i, j, k, seed + 9)
                near, mid = D < f1, (D >= f1) & (D < f2)
                f2, i2 = np.where(near, f1, np.where(mid, D, f2)), np.where(near, i1, np.where(mid, n, i2))
                p2 = np.where(near[:, None], p1, np.where(mid[:, None], C, p2)); p1 = np.where(near[:, None], C, p1)
                f1, i1 = np.where(near, D, f1), np.where(near, n, i1)
    e = p2 - p1; el = np.linalg.norm(e, axis=1) + 1e-6
    slant = np.abs((e * t.n).sum(1)) / el                                      # where the joint runs flat under the skin it would spread to a blot
    d = (f2 ** 2 - f1 ** 2) / (2 * el) * size / np.sqrt(np.maximum(1 - slant ** 2, .02))
    shown = ((i1 + i2) * 37.7) % 1 < much
    k = shown * (.45 + .55 * sst(t.noise(size * .8, seed + 40, 1, 'w'), -.5, .4)) * where * sst(slant, .97, .85)
    t.shade(.12, i1 > .5, '#9886b8')                                           # each piece has its own tone
    m = t.soft(width / 2 * k - d) * (k > .05)
    t.shade(.65, t.soft(width / 2 * k + .007 - d, .006) * (k > .05) * (1 - m), '#9886b8')
    gold(t, m, relief)
    return m


def about(t, a, b, up=(0, 0, 1)):
    """Coordinates round an axis from a to b: turn 0..1 (0 = where `up` points), metres along from a, distance from the axis."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    e = unit(b - a); up = np.asarray(up, float)
    up = FRONT if abs(unit(up) @ e) > .98 else up
    u = unit(up - e * (up @ e)); s = np.cross(e, u)
    q = t.w - a
    x, y = q @ u, q @ s
    return (np.arctan2(y, x) / (2 * pi)) % 1, q @ e, np.hypot(x, y)


KEY = np.array([(0, 0), (0, 1), (.80, 1), (.80, .30), (.36, .30), (.36, .64), (.50, .64)])
WAVE = np.array([(-.12, .02), (.12, .10), (.30, .36), (.44, .72), (.66, .97), (.90, .88), (.98, .62), (.86, .40), (.68, .44), (.66, .60), (.76, .64)])


def frieze(t, u, v, at, h, kind='key', around=None, where=1., ground=(B0, B1), ink=None, seed=0, rim=True, relief=.005):
    """A painted band of height h (metres) with its middle at v = at. u: metres along it; or around=(turn 0..1, girth in metres), then the
    pattern closes on itself. kind: key, wave, laurel, tongue, plain."""
    e = h * .5
    on = t.soft(e - np.abs(v - at)) * where
    if np.max(on) <= 0:
        return on
    t.paint(t.ramp((v - at) / h + .5, [(0, ground[0]), (1, ground[1])]), on)
    t.shade(.4, sst(t.hollow, .2, .7) * on, '#141c0c')
    ih = h * (.56 if rim else .74)                                              # the pattern stands between two lines
    per = ih * dict(key=1.18, wave=1.30, laurel=.95, tongue=.62, plain=1).get(kind, 1)
    if around is not None:
        g = around[1]
        n = max(round(g / per), 3)
        per, u = g / n, around[0] * g
    x, y = (u % per), v - at + ih / 2
    m = np.zeros(len(t.w), np.float32)
    i = np.nonzero(on > 0)[0]
    sub = Tex.__new__(Tex)
    sub.px = t.px
    X, Y = x[i], y[i]
    sc = np.array([per, ih])
    if kind == 'key':
        d = np.minimum(sub._way(X, Y, KEY * sc, False, 1)[0], np.minimum(sub._way(X - per, Y, KEY * sc, False, 1)[0], np.abs(Y)))
        r = t.soft(ih * .075 - d)
    elif kind == 'wave':
        d = np.full(len(i), 9.)
        for o in (-1, 0, 1):
            q, k = sub._way(X - o * per, Y, WAVE * sc, False, 5)
            d = np.minimum(d, q - ih * (.12 - .07 * k))
        r = np.maximum(t.soft(-d), t.soft(ih * .06 - np.abs(Y)))
    elif kind == 'laurel':
        r = t.soft(ih * .045 - np.abs(Y - ih / 2))
        for o in (-1, 0, 1):
            for q in (1, -1):
                cx, cy = X - (o + .52 + .10 * q) * per, Y - ih / 2 - q * ih * .25
                a = math.radians(33 * q); a_, b_ = cx * cos(a) + cy * sin(a), -cx * sin(a) + cy * cos(a)
                r = np.maximum(r, t.soft(ih * .20 * (1 - np.minimum(np.abs(a_) / (ih * .42), 1) ** 2) - np.abs(b_)) * (np.abs(a_) < ih * .42))
    elif kind == 'tongue':
        cx = (X / per - .5) * per
        top_ = np.where(Y > ih * .45, 0, 1) * 9
        d = np.where(Y > ih * .38, np.abs(cx) - per * .34, np.hypot(cx, (Y - ih * .38) * .9) - per * .34)
        r = t.soft(-d) * (Y < ih)
    else:
        r = np.zeros(len(i))
    m[i] = r
    m *= on
    if rim:
        m = np.maximum(m, on * t.soft(h * .045 - np.abs(np.abs(v - at) - e + h * .075)))
    if ink:
        t.paint(ink, m).raise_(relief, m)
    else:
        gold(t, m, relief)
    return on


def capital(x, y, r):
    """The heart of the family's sign, the head of an Ionic column: a slab, two scrolls that roll to the outside, a fluted neck. -> how deep inside the shape, how near to a drawn line (minus = away)."""
    X = np.abs(x)
    slab = np.minimum(r * .92 - X, r * .11 - np.abs(y - r * .66))
    cx, cy, R = X - r * .60, y - r * .08, r * .40
    q = np.hypot(cx, cy)
    band = np.minimum(r * .62 - X, r * .20 - np.abs(y - r * .30 + r * .07 * (1 - np.minimum(X / (r * .6), 1) ** 2)))
    neck = np.minimum(r * (.40 - .06 * (y / r + .4)) - X, np.minimum(y + r * .92, r * .15 - y))
    solid = np.maximum.reduce([slab, R + r * .02 - q, band, neck])
    th = (np.arctan2(cy, cx) / (2 * pi) - .25) % 1                                # the line of a scroll starts on top and winds inwards, one turn and a half
    ln = np.full(len(x), 9.)
    for j in range(3):
        k = 1 - th + j
        ln = np.where(k < 1.75, np.minimum(ln, np.abs(q - R * (1 - k / 2.05))), ln)
    ln = np.minimum(ln, np.maximum(q - r * .035, 0))
    ln = np.minimum(ln, np.where((X < r * .60), np.abs(y - r * .08 + r * .13 * (1 - (X / (r * .6)) ** 2) - r * .0), 9.) + np.where(q < R, 9., 0.))
    ln = np.minimum(ln, np.where((y < -r * .12) & (y > -r * .86) & (X < r * .33), np.abs(np.abs(X - r * .0) - r * .15), 9.) + np.where(q < R + r * .03, 9., 0.))
    return solid, -ln


def capital_on(t, x, y, r, on=1., ground=False):
    """Paints it: olive with lines of gold; on an olive ground the other way round."""
    solid, ln = capital(x, y, r)
    if ground:
        gold(t, t.soft(solid) * on, .008)
        t.paint(B0, t.soft(ln + r * .032) * t.soft(solid - r * .05) * on)
    else:
        t.shade(.6, t.soft(solid + r * .12, .010) * on, '#9886b8')
        gold(t, t.soft(solid + r * .035) * on, .006)
        t.paint(t.ramp(y / r, [(-.9, B0), (.8, B1)]), t.soft(solid - r * .035) * on)
        gold(t, t.soft(ln + r * .036) * t.soft(solid) * on, .004)
    return t.soft(solid) * on


def sign(t, c, n, r=.13, up=UP, depth=.30):
    """The sign of the family: the head of an Ionic column, olive and gold, standing free. No ring round it, no wreath, no winding line. On the left and right shoulder."""
    n = unit(n); up = np.asarray(up, float); up = unit(up - n * (up @ n)); s = np.cross(up, n)
    q = t.w - np.asarray(c, float)
    on = sst(t.n @ n, .05, .3) * (np.abs(q @ n) < depth)
    return capital_on(t, q @ s, q @ up, r, on)


def bronze(t, lo_, hi_, seed=0):
    """Old bronze: dark brown below, honey above, a clean band of light on the shoulder."""
    z = (t.wz - lo_) / (hi_ - lo_) + .06 * t.noise(.2, seed, 1, 'w')
    t.paint(t.ramp(z, [(0, B1), (.5, B2), (1, B3)]))
    t.shade(.8, sst(t.hollow, .15, .7), '#1c2612')
    t.light(.35, sst(t.n[:, 2], .5, .95) * (1 - t.hollow), '#eef0b8')
    return t


def eye(m, p, n, r, bone, up=UP, tall=.62, lid=True, ring_=True, pupil=(.16, .45)):
    """An inlaid eye as on old bronzes: amber that glows, a dark pupil, set in a rim of bronze."""
    n = unit(n)

    def iris(t):
        q = t.w - p
        up_ = unit(np.asarray(up) - n * (np.asarray(up) @ n)); s = np.cross(up_, n)
        x, y = (q @ s) / r, (q @ up_) / r
        d = np.hypot(x, y)
        t.paint(t.ramp(d, [(0, '#ffe9a0'), (.55, '#ffb52e'), (1, '#d86a08')]))
        t.paint('#241408', t.soft((pupil[0] - np.hypot(x, y * pupil[1])) * r))
    g = ball((r, r * tall, r * .55), 16, 10).aim(p, n, up)
    # ball's z looks along n: give it the width across
    g = Geo(ball((r, r * tall, r * .55), 16, 10).v, ball((r, r * tall, r * .55), 16, 10).f, mat=EYE, sharp=180).aim(p, n, -np.asarray(up)).paint('#ffb52e')
    m.add(g.use(EYE).brush(iris), bone)
    if ring_:
        a = np.linspace(0, 2 * pi, 20, endpoint=False)
        k = Geo(ring(1, .16, 20, 6).v * [r * 1.05, r * tall * 1.1, r], ring(1, .16, 20, 6).f, sharp=180).aim(p, n, -np.asarray(up)).paint(B0)
        m.add(k.use('metal'), bone)



def slit(m, S, p, n, L, bone, up=UP, slope=20, tall=.34):
    """The eye of the family: a narrow lit slit without white or pupil, its lid a straight cut that falls towards the nose. p is pressed to the skin of S, n = where it looks, L = half its length,
    slope = how much the outer end stands higher; up = up of the head."""
    n = unit(n); up = unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n)); s = np.cross(up, n)
    q = 1 if s @ A(1, 0, 0) * np.sign(np.asarray(p)[0] or 1) > 0 else -1
    x_ = s * cos(math.radians(slope)) * q + up * sin(math.radians(slope)); y_ = np.cross(n, x_); y_ = y_ if y_ @ up > 0 else -y_
    c = S.snap(p)[0] if S is not None else np.asarray(p, float)
    k = np.linspace(-1, 1, 9)
    hi_ = tall * .55 * (1 - np.abs(k) ** 2.2); lo_ = -tall * (1 - np.abs(k) ** 1.7)                # flat above, deeper below
    rows = [np.stack([k, lo_ + (hi_ - lo_) * v, .30 * (1 - k ** 2) * (1 - (2 * v - 1) ** 2)], 1) for v in np.linspace(0, 1, 5)]
    V = np.vstack(rows) * L
    V = c + np.outer(V[:, 0], x_) + np.outer(V[:, 1], y_) + np.outer(V[:, 2] + L * .10, n)
    F = [(j * 9 + i, j * 9 + i + 1, (j + 1) * 9 + i + 1, (j + 1) * 9 + i) for j in range(4) for i in range(8)]
    g = Geo(V, F, sharp=180)
    if (g.normals()[22] @ n) < 0:
        g.f = [f[::-1] for f in g.f]

    def lit(t):
        w = t.w - c
        d = np.hypot((w @ x_) / L, (w @ y_ + L * tall * .2) / (L * tall))
        t.paint(t.ramp(d, [(0, '#fff3b8'), (.45, '#ffc63a'), (1, '#e07a08')]))
    m.add(g.paint('#ffb52e').use(EYE).brush(lit), bone)


# ---------------------------------------------------------------- the look of war: helm, jaw, plates, talons
def blade(S, path, r, ax, f=.34, k=.022, tag='bl', mirror=False, res=6):
    """A flat plate of bronze along a path, ax = the way it faces. armour() gives it a ridge in the middle and a gold edge."""
    if not hasattr(S, 'blades'):
        S.blades = []
    S.limb(path, r, k=k, mirror=mirror, squash=(ax, f), tag=tag, res=res)
    P_ = spline(np.asarray(path, float), res); R_ = np.maximum(spline(np.stack([np.asarray(r, float)] * 2, 1), res)[:, 0], .002)
    for q in ((1, -1) if mirror else (1,)):
        S.blades.append((P_ * [q, 1, 1], R_, unit(np.asarray(ax, float) * [q, 1, 1])))
    return S


def war_skull(S, h, f, u, s, k, tag='', long=1., wide=1., open_=1.):
    """The marble under the helm: a wedge of a head with an open jaw. All in units of k from the middle of the skull (see looker)."""
    r = lambda *v: [x * k * wide for x in v]
    J = lambda a: h(a, -.20 - .44 * open_ * max(a, 0) / long, 0)
    S.limb([h(-.16, .02), h(.06, .01)], r(.27, .275), k=.05 * k)
    S.limb([h(.08, -.02), h(.46 * long, -.055), h(.86 * long, -.095)], r(.235, .165, .118), k=.05 * k, tag='mz' + tag, squash=(s, .92))
    S.limb([h(-.04, -.21), h(.30 * long, -.24 - .13 * open_), h(.76 * long, -.22 - .31 * open_)], r(.145, .100, .072), k=.035 * k, tag='jaw' + tag)
    for q in (1, -1):
        S.egg(h(.03, -.12, q * .19 * wide), r(.10, .10, .17), k=.07 * k)
        S.egg(h(.335, .045, q * .215 * wide), r(.070, .070, .045), k=.035 * k, cut=True)


def war_helm(S, h, f, u, s, k, long=1., wide=1., horn=1., tag='helm'):
    """The helm that has grown into the skull (a Stone of its own, in bronze): a nose guard, two brows that run out into blades, cheek guards. Between them stays the slit for the eye."""
    r = lambda *v: [x * k for x in v]
    S.limb([h(-.30, .235), h(-.02, .265), h(.26, .205), h(.55 * long, .095), h(.90 * long, .005), h(1.0 * long, -.065)], r(.10, .135, .112, .080, .062, .022), k=.03 * k, tag=tag, squash=(u, .62))
    for q in (1, -1):
        w = q * wide
        blade(S, [h(.56 * long, .050, w * .060), h(.36, .130, w * .185), h(.12, .20, w * .30), h(-.16, .30 + .06 * horn, w * .37), h(-.16 - .30 * horn, .42 + .20 * horn, w * .44), h(-.16 - .46 * horn, .44 + .52 * horn, w * .44)],
              r(.030, .070, .105, .105, .070, .003), unit(u * .8 + s * q * .75), .42, k=.03 * k, tag=tag)
        blade(S, [h(-.36, .16, w * .28), h(-.10, -.01, w * .325), h(.14, -.125, w * .290), h(.44 * long, -.125, w * .185)], r(.085, .125, .090, .004), unit(s * q + f * .3), .40, k=.03 * k, tag=tag)
    S.limb([h(-.26, .16), h(-.10, .17)], r(.235, .235), k=.05 * k, tag=tag)


def war_mouth(t, h, f, u, s, k, long=1., wide=1., open_=1.):
    """Paint: the dark inside of the jaw, a hard edge round it, shade round the eyes."""
    q0 = (t.w - h(0, 0)) / k; a, b, x = q0 @ f / long, q0 @ u, np.abs(q0 @ s) / wide
    near = (x < .30) * (a > .12) * (a < 1.0)
    hi_, lo_ = np.interp(a, [.16, .46, .86], [-.215, -.205, -.196]), np.interp(a, [.16, .30, .76, .95], [-.225, -.245 - .125 * open_ + .080, -.22 - .31 * open_ + .055, -.27 - .33 * open_])
    mo = t.soft(np.minimum(hi_ - b, b - lo_) * k, .006) * near
    ed = t.soft((.030 + np.minimum(hi_ - b, b - lo_)) * k, .006) * near * (1 - mo)
    t.shade(.75, ed, '#6f5f94')
    t.paint('#4a1c30', mo).shade(.8, mo * sst(.70 - a, 0, .4), '#1c0a18')
    no = np.linalg.norm((t.w - h(.985 * long, -.075, 0)) @ np.stack([f, u * 1.3, s * .9], 1), axis=1)
    t.paint(t.ramp(t.n[:, 2], [(-.4, '#140f08'), (.8, B0)]), t.soft(.082 * k - no, .006))                   # the nose
    for q in (1, -1):
        t.paint('#241a38', .96 * t.soft(.125 * k - np.linalg.norm((t.w - h(.325, .035, q * .215 * wide)), axis=1), .03))
    return near


def fangs(m, h, f, u, s, k, head_, jaw_, long=1., wide=1., open_=1., col='#fff0cc'):
    """One row of slightly bent teeth in three sizes above and below, each row one piece."""
    def row(L, bar):
        T = Stone()
        T.limb(bar, [.020 * k] * len(bar), k=.006)
        for p, d, n, r in L:
            p, d = np.asarray(p, float), unit(d)
            T.limb([p - d * n * .15, p + d * n * .5 + f * n * .05, p + d * n - f * n * .12], [r, r * .74, .002], k=.006, res=3)
        return T.mesh(.0095 * k / .8, 520, None, 'bone', col)
    up_, lo_ = [], []
    U = lambda a, q: h(a * long, -.180, q * np.interp(a, [.3, .86], [.160, .078]) * wide)
    D = lambda a, q: h(a * long, np.interp(a, [.30, .76], [-.24 - .13 * open_ + .070, -.22 - .31 * open_ + .045]), q * np.interp(a, [.3, .78], [.085, .048]) * wide)
    for q in (1, -1):
        for a, n, r in ((.845, .085, .027), (.74, .200, .043), (.59, .095, .031), (.45, .110, .032), (.33, .070, .026)):
            up_.append((U(a, q), -u + s * q * .10, n * k, r * k))
        for a, n, r in ((.70, .170, .038), (.55, .085, .028), (.41, .090, .028)):
            lo_.append((D(a, q), u + s * q * .16, n * k, r * k))
    m.add(row(up_, [U(a, 1) for a in (.30, .5, .7, .86)] + [U(a, -1) for a in (.86, .7, .5, .30)]), head_)
    m.add(row(lo_, [D(a, 1) for a in (.38, .55, .74)] + [D(a, -1) for a in (.74, .55, .38)]), jaw_)


def armour(m, body, plates, bones, tris=6000, power=5, voxel=.0150, trim=.020, brush=None, lo_=0., hi_=2., gap=.012):
    """Bronze plates that follow the body: `plates` is a Stone half sunk in the Stone `body`. What lies inside is thrown away; where plate and body meet runs the one trim line of gold."""
    g = plates.mesh(voxel, tris, None, 'metal', B2)
    c = np.array([g.v[list(q)].mean(0) for q in g.f])
    keep = body.dist(c) > -gap
    F = [q for q, y in zip(g.f, keep) if y]
    ix = np.unique(np.concatenate([np.asarray(q) for q in F])); no = np.full(len(g.v), -1); no[ix] = np.arange(len(ix))
    out = Geo(g.v[ix], [tuple(int(no[i]) for i in q) for q in F], mat='metal', sharp=180)
    out.p0 = out.v.copy()

    def fn(t):
        z = (t.wz - lo_) / (hi_ - lo_)
        t.paint(t.ramp(.55 * z + .30 * t.n[:, 2] + .18, [(0, B0), (.40, B1), (.72, '#5a6a34'), (1.05, B2)]))
        plates.relief(t)
        t.shade(.75, sst(t.hollow, .15, .7), '#141c0c')
        d = body.dist(t.w)
        t.shade(.6, t.soft(trim * 1.9 - d, .012), '#141c0c')
        gold(t, t.soft(trim - d), .006)
        for P_, R_, ax in getattr(plates, 'blades', []):                          # upper face light, lower face dark, gold where the plate turns its edge
            i_ = np.nonzero(((t.w > P_.min(0) - .3) & (t.w < P_.max(0) + .3)).all(1))[0]
            if not len(i_):
                continue
            Q = t.w[i_]; dd, kk, sd, rr = np.full(len(Q), 9.), np.zeros(len(Q)), np.zeros(len(Q)), np.ones(len(Q))
            for j, (a, b_) in enumerate(zip(P_[:-1], P_[1:])):
                e = b_ - a; w = np.clip(((Q - a) @ e) / max(e @ e, 1e-12), 0, 1); o = Q - a - np.outer(w, e)
                oa = o @ ax; r_ = R_[j] + (R_[j + 1] - R_[j]) * w
                sg = np.cross(ax, unit(e)); sg = sg if sg[2] >= 0 else -sg
                n_ = np.sqrt((o ** 2).sum(1) - oa ** 2 + (oa * 2.9) ** 2) / np.maximum(r_, .02)
                hit = n_ < dd; dd[hit], kk[hit], sd[hit], rr[hit] = n_[hit], ((j + w) / (len(P_) - 1))[hit], (o @ sg)[hit] / np.maximum(r_, .012)[hit], r_[hit]
            M = lambda v: np.bincount(i_, weights=v, minlength=len(t.w)).astype(np.float32)
            own = (dd < 1.18) * 1.
            t.light(.42, M(own * sst(sd, -.02, .06) * sst(.80 - sd, 0, .4)), '#c4cf86'); t.shade(.50, M(own * sst(-sd, -.02, .06)), '#18200e')
            ed = t.soft(M(np.where(own > 0, trim - (1 - np.abs(sd)) * rr, -1.)) + (np.bincount(i_, minlength=len(t.w)) == 0) * -1.)
            gold(t, np.maximum(ed, M(own * (kk > .90))), .005)
        if brush:
            brush(t)
    m.add(out.paint(B2).surface('smooth').brush(fn), bones=bones, power=power)
    return out


def gem(m, S, p, r, bone, n=None, up=UP):
    """The one kind of gem of the deck: a pointed drop of amber in a setting of gold, where the force comes from."""
    c = S.snap(p)[0]; n = unit(n if n is not None else S.normal(c)[0])
    o = np.array([(0, -1.35), (.62, -.45), (.70, .25), (0, 1.0), (-.70, .25), (-.62, -.45)]) * r
    k = plate(o * 1.32, r * .30, r * .20, 3, 1, 30).aim(c + n * r * .02, up, n)
    m.add(k.paint(O2).use('metal'), bone)

    def amber(t):
        y = (t.w - c) @ unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n)) / r
        t.paint(t.ramp(y, [(-1.3, '#fff0a0'), (-.4, '#ffb52e'), (.4, '#e07a08'), (1, '#9a3c04')]))
    m.add(plate(o, r * .30, r * .55, 3, 1, 20).aim(c + n * r * .26, up, n).paint('#ffb52e').use(EYE).brush(amber), bone)


def talons(S, p, r, mirror=True, k=.016, turn=0.):
    """A paw that grips: high knuckles, four toes, each ends in a long hooked claw (tag 'talon'). p on the ground, r = half its width."""
    p = np.asarray(p, float)
    c, q_ = cos(math.radians(turn)), sin(math.radians(turn))
    w = lambda x, y, z: p + A(x * c - y * q_, x * q_ + y * c, z) * r
    S.egg(w(0, .20, .70), (r * .78, r * .95, r * .62), k=r * .45, mirror=mirror, tag='paw')
    for x in (-.72, -.25, .25, .72):
        y = -.80 if abs(x) < .5 else -.52
        S.limb([w(x * .75, -.05, .78), w(x * 1.02, y, .74), w(x * 1.12, y - .42, .30)], [r * .27, r * .275, r * .20], k=k, mirror=mirror, tag='paw')
        S.limb([w(x * 1.10, y - .34, .42), w(x * 1.20, y - .86, .40), w(x * 1.25, y - 1.22, .04)], [r * .155, r * .125, .003], k=k * .5, mirror=mirror, tag='talon')


def talon_paint(t, S):
    on = t.soft(.004 - S.dist(t.w, 'talon'), .006)
    gold(t, on, .003)
    t.shade(.6, t.soft(.030 - S.dist(t.w, 'talon'), .02) * (1 - on), '#6f5f94')


def brick(lo_, hi_, cell=.20):
    """A block of stone or bronze in even squares (long thin faces tear when the card picture is smoothed)."""
    lo_, hi_ = np.asarray(lo_, float), np.asarray(hi_, float); n3 = np.maximum(np.round((hi_ - lo_) / cell).astype(int), 1); at_, V, F = {}, [], []

    def pt(k3):
        if k3 not in at_: at_[k3] = len(V); V.append(lo_ + (hi_ - lo_) * np.array(k3) / n3)
        return at_[k3]
    for ax in range(3):
        a1, a2 = (ax + 1) % 3, (ax + 2) % 3
        for end in (0, int(n3[ax])):
            for i in range(n3[a1]):
                for j in range(n3[a2]):
                    w4 = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        k3 = [0, 0, 0]; k3[ax], k3[a1], k3[a2] = end, i + di, j + dj; w4.append(pt(tuple(k3)))
                    F.append(tuple(w4 if end else w4[::-1]))
    g = Geo(np.array(V), F, sharp=40); g.p0 = g.v.copy(); return g


def torus(c, axis, rx, ry, w, h, up=UP, seg=44):
    """A band round a limb or neck: w = its breadth along the axis, h = its thickness; rx along `up` x axis, ry along up."""
    sec = [(0, -.5), (.55, -.52), (1, -.36), (1.0, 0), (1, .36), (.55, .52), (0, .5)]
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    R = [np.stack([(rx + q * h) * cos(a), (ry + q * h) * sin(a), np.full(seg, z * w)], 1) for q, z in sec]
    g = _kit._stitch(R, False, 180)
    return g.aim(c, axis, -np.asarray(up, float)).use('metal')


# ---------------------------------------------------------------- beasts: four legs that stay planted
def track(t):
    x = sorted(t)
    y = np.array([np.asarray(t[k], float) for k in x])
    return lambda f: np.array([float(pchip(x, y[:, i], float(f))) for i in range(y.shape[1])])


class Beast(Monster):
    def __init__(s, slug, name, **info):
        super().__init__(slug, name, deck='Myth', **info)
        s.legs, s.plant, s.soft = {}, {}, []

    def leg(s, name, up, low, end, pole):
        """Three bones in a row; the head of `end` (hock, wrist or ankle) stays in place. pole: where the joint between up and low points."""
        s.legs[name] = (up, low, end, tuple(pole))

    def move(s, name, L, keys, feet=None, loop=False, step=2, soft=None, more=None, **ev):
        """feet: {leg: {frame: (dx, dy, dz, pitch)}} on top of m.plant, metres and degrees; pitch lifts the toes."""
        feet = {k: track(v) for k, v in (feet or {}).items()}
        rest = {}

        def live(a, f):
            for n, (up, low, end, pole) in s.legs.items():
                o = np.zeros(4) + s.plant.get(n, (0, 0, 0, 0))
                if n in feet:
                    o = o + feet[n](f)
                T = np.array(s.bones[end][0]) + o[:3]
                a.reach(up, low, end, T, pole, quat((-o[3], 0, 0)))
            if more:
                more(a, f)
        s.clip(name, L, Act(s, L, keys, live, s.soft if soft is None else soft, loop, step).done(), loop=loop, **ev)


def merge(*ks):
    out = {}
    for K in ks:
        for f, p in K.items():
            for b, k in p.items():
                k = k if isinstance(k, dict) else dict(rot=k)
                out.setdefault(f, {}).setdefault(b, {}).update(k)
    return out


# ---------------------------------------------------------------- the family's effects: gold laurel, gold crumbs, soft arcs. Calm, never white.
GF = ('#ffe9b0', '#f2b63c', '#b8701a')


def fxb(m, n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def wreath(R=1., n=22, size=.26, al=.85, h=0.):
    """A ring of laurel in the XY plane, for the ground or as a shield of light."""
    g = disc_ring(R, .030 * R, 64, GF[1], GF[1], al, al * .5, h)
    for i in range(n):
        a = 2 * pi * (i + .5) / n
        for q in (1, -1):
            t_, w_ = np.linspace(0, 1, 7), np.array([.02, .55, .9, 1, .8, .45, .02])
            d = A(cos(a), sin(a), 0) * q * .62 + A(-sin(a), cos(a), 0) * .78
            s = np.cross(UP, d)
            o = A(cos(a), sin(a), 0) * (R - .015 * R)
            v = np.vstack([o + np.outer(t_ * size * R, d) + np.outer(k * w_ * size * R * .19, s) for k in (-1, 0, 1)]) + UP * h
            f = [(r * 7 + j, r * 7 + j + 1, (r + 1) * 7 + j + 1, (r + 1) * 7 + j) for r in range(2) for j in range(6)]
            c = np.zeros((21, 4)); c[:, :3] = mix(GF[2], GF[0], np.tile(t_, 3)); c[7:14, :3] = rgb(GF[0]); c[:, 3] = al
            g = g + Geo(v, f, c, mat='fx', sharp=180)
    return g


def sweep_arc(R=1.6, a0=-80, a1=80, w=.5, al=.8):
    return crescent(R, a0, a1, w, GF, 48, al)


def crumb(r=.06, seed=0, col=M2):
    """A chip of marble with a gold edge."""
    g = crystal(r, r * 1.8, 5, .4, .8, seed).move(0, 0, -r * .9)
    n = g.normals()
    g.col[:, :3] = mix(M1, M3, np.clip(n[:, 2] * .5 + .5, 0, 1))
    g.col[:, 3] = 1
    return g.use('fx')


class Dust:
    """A handful of chips that fly from a point and fall."""

    def __init__(s, m, name, n=10, r=.05, seed=0, gold_=.4):
        s.m, s.n, s.names = m, n, []
        rs = np.random.default_rng(seed)
        s.v = [A(cos(a) * k, sin(a) * k, u) for a, k, u in zip(np.arange(n) * 2.4 + seed, rs.uniform(.45, 1, n), rs.uniform(.6, 1.2, n))]
        for i in range(n):
            b = fxb(m, f'fx_{name}{i}', (0, 0, .05), UP, .2)
            g = crumb(r * rs.uniform(.7, 1.3), i + seed)
            if rs.uniform() < gold_:
                g.col[:, :3] = mix(O1, O3, np.clip(g.normals()[:, 2] * .5 + .5, 0, 1))
            m.add(g, b)
            s.names.append(b)

    def go(s, K, f0, at, L=16, spread=1., high=.9):
        for i, b in enumerate(s.names):
            o = np.asarray(at, float) - A(0, 0, .05)
            v = s.v[i]
            P = lambda k: tuple(o + A(v[0] * spread * k, v[1] * spread * k, v[2] * high * 4 * k * (1 - k) * .55 - o[2] * k ** 2))
            r = (200 * v[1], 140 * v[0], 90)
            R = lambda k: tuple(x * k for x in r)
            show(K, b, (f0, .5, P(0), R(0)), (f0 + 2, 1, P(.18), R(.18)), (f0 + L // 2, 1, P(.55), R(.55)), (f0 + L - 3, .8, P(.9), R(.9)), (f0 + L, .05, P(1), R(1)))


def rings_fx(m, names, R=1., kind='wreath', h=.03, al=.85):
    for i, n in enumerate(names):
        fxb(m, n, (0, 0, .02))
        m.add((wreath(R, 22, .24, al) if kind == 'wreath' else disc_ring(R, .20 * R, 64, GF[1], GF[2], al * .8, 0)).move(0, 0, h + .012 * i), n)


# ---------------------------------------------------------------- people: a body from human.py, cut in marble, with painted garments
class Statue(Human):
    """Human whose garments take a brush: m.shell(..., brush=fn). slim: how many triangles the whole figure may have."""

    def __init__(s, slug, name, tris=44000, **kw):
        super().__init__(slug, name, deck='Myth', **kw)
        s.tris = tris

    def shell(s, *a, brush=None, keep=1., **kw):
        super().shell(*a, **kw)
        s._wear[-1].update(brush=brush, keep=keep)
        return s

    def _shell(s, *a, brush=None, keep=1., **kw):
        n = len(s.parts)
        g = super()._shell(*a, **kw)
        for p in s.parts[n:n + 1]:
            p.keep = keep
            if brush:
                p.brush(brush)
        return g

    def painted(s, n, fn, keep=1.):
        """Give the parts added since number n a brush."""
        for p in s.parts[n:]:
            p.keep = keep
            if fn:
                p.brush(fn)

    def slim(s):
        cnt = lambda p: sum(len(f) - 2 for f in p.f)
        body = [p for p in s.parts if not p.fx]
        small = [p for p in body if cnt(p) < 200 or getattr(p, 'keep', 1) == 0]
        big = [p for p in body if not any(p is x for x in small)]
        have, room = sum(cnt(p) * getattr(p, 'keep', 1) for p in big), s.tris - sum(map(cnt, small))
        k = room / max(have, 1)
        print(f'  slim {sum(map(cnt, body))} -> {s.tris}, share {k:.2f}')
        if k < 1:
            for p in big:
                thin(p, int(cnt(p) * k * getattr(p, 'keep', 1)))

    def finish(s, **kw):
        s._dress()
        for f in s._forms:
            f._dress()
        s.slim()
        return super().finish(**kw)


def thin(g, n):
    v0, w0 = g.v.copy(), g.w
    p0 = g._p0().copy()
    g.decimate(n)
    if len(g.v) == len(v0):
        return
    kd = KDTree(len(v0))
    for i, v in enumerate(v0):
        kd.insert(v, i)
    kd.balance()
    ix = np.array([kd.find(v)[1] for v in g.v])
    if w0[0] == 'map':
        g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)


def straps(t, turn, v, girth, n=18, top=0., long=.4):
    """Leather strips of a warrior's kilt: turn 0..1 round the body, v metres down from the belt."""
    w = girth / n
    x = ((turn * n) % 1 - .5) * w
    t.paint(t.ramp(v / long, [(0, B0), (.5, B1), (1, B2)]))
    gap = t.soft(.007 - (w / 2 - np.abs(x)), .004)
    t.light(.18, sst(np.abs(x) / w, .30, .05), '#e4e8a8')
    t.shade(.85, gap, '#1c0a04').raise_(-.012, t.soft(.014 - (w / 2 - np.abs(x)), .010))
    m = np.maximum(t.soft(.022 - np.hypot(x, v - long * .30)), t.soft(.005 - np.abs(np.abs(x) - w * .36)) * (v < long * .82))
    gold(t, m, .005)


def hairline(t, S, tags, cols, every=.030, depth=.008, dark=.6, tips=0.):
    """Sculpted hair: every lock gets its strands, drawn along it. -> where the hair is."""
    dl = np.min([S.dist(t.w, g) for g in tags], 0)
    hair = t.soft(.004 - dl, .005)
    i_ = np.nonzero(hair > 0)[0]
    P_, N_ = t.w[i_].astype(float), t.n[i_].astype(float)
    b_, x_, kk, no = np.full(len(P_), 9.), np.zeros(len(P_)), np.zeros(len(P_)), np.zeros(len(P_))
    for j, p in enumerate(S.locks):
        for i, (u, v) in enumerate(zip(p[:-1], p[1:])):
            e = v - u
            q = np.clip(((P_ - u) @ e) / max(e @ e, 1e-12), 0, 1)
            o = P_ - u - np.outer(q, e); r = np.linalg.norm(o, axis=1)
            w = r < b_
            sd = np.cross(e / np.linalg.norm(e), N_[w]); sd /= np.linalg.norm(sd, axis=1, keepdims=True) + 1e-9
            b_[w], x_[w], kk[w], no[w] = r[w], (o[w] * sd).sum(1), (i + q[w]) / (len(p) - 1), j
    g, k, z = (np.zeros(len(t.w), np.float32) for _ in range(3))
    g[i_] = sst(.5 + .5 * cos(2 * pi * (x_ / every * (1 + .7 * kk) + .5)), .60, 1.) * sst(kk, .0, .12) * sst(1 - kk, .03, .15)      # the grooves run together at the tip
    k[i_], z[i_] = kk, (no * .618) % 1
    t.paint(t.ramp(k * .86 + .14 * z, [(i / (len(cols) - 1), c) for i, c in enumerate(cols)]), hair)
    t.light(.25, hair * sst(t.n[:, 2], .3, .9), '#ffe2a0')
    t.shade(dark, g * hair, cols[0]).raise_(-depth, g * hair)
    t.shade(.55, sst(t.hollow, .2, .7) * hair, cols[0])
    if tips:
        gold(t, t.soft((k - 1 + tips) * .3, .004) * hair, .004)                  # the ends are dipped in gold
    return hair


def muscle(t, paths, width=.030, amount=.42, depth=.008):
    """Where one muscle meets the next: a soft dark seam with relief and a light beside it."""
    d, k = ways(t, paths)
    e = 1 - np.abs(k * 2 - 1) ** 3
    t.shade(amount, t.soft(width * .5 - d, width * .55) * e, '#9886b8').raise_(-depth, t.soft(width * .3 - d, width * .45) * e)
    t.light(.16, np.exp(-((d - width * 1.05) / (width * .4)) ** 2) * e, '#fffef6')


# ---------------------------------------------------------------- paws and collars for the beasts
def paw(S, p, r, k=.02, mirror=True, tag='paw'):
    """A great paw that stands at p (on the ground), toes to the front; r = half its width."""
    p = np.asarray(p, float)
    S.egg(p + A(0, r * .15, r * .62), (r * .90, r * 1.0, r * .60), k=r * .5, mirror=mirror, tag=tag)
    for i, x in enumerate((-.66, -.23, .23, .66)):
        S.egg(p + A(x * r, -r * (1.02 if abs(x) < .5 else .78), r * .40), (r * .27, r * .52, r * .42), (0, 0, -x * 18), k=k, mirror=mirror, tag=tag)


def claws(t, p, r, where=1.):
    """Bronze claws, painted on the toes of a paw."""
    m = np.zeros(len(t.w), np.float32)
    for q in (1, -1):
        for x in (-.66, -.23, .23, .66):
            c = np.asarray(p, float) * [q, 1, 1] + A(q * x * r * 1.06, -r * (1.50 if abs(x) < .5 else 1.24), r * .34)
            m = np.maximum(m, t.soft(1 - np.linalg.norm((t.w - c) / [r * .15, r * .30, r * .26], axis=1), .12))
    t.paint(t.ramp(t.n[:, 2], [(-.8, B0), (.2, B1), (.9, B3)]), m * where)
    t.raise_(.006, m * where)


def collar(m, a, b, r, bone, w=.16, h=.03, kind='key', up=(0, 0, 1), girth=None, at=.5):
    """A bronze collar round the axis a-b; r = (sideways, along up). Its pattern is painted."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    e = unit(b - a)
    c = a + (b - a) * at
    r = (r, r) if np.isscalar(r) else r
    g = torus(c, e, r[0], r[1], w, h, up)

    def fn(t):
        bronze(t, t.wz.min(), t.wz.max())
        turn, v, q = about(t, c, c + e, up)
        out = q > min(r)
        frieze(t, 0, v, 0, w * .80, kind, (turn, 2 * pi * (r[0] + r[1]) / 2), out * 1.)
        gold(t, t.soft(np.abs(v) - w * .43) * out, .004)
    m.add(g.paint(B2).surface('smooth').brush(fn), bone)


# ---------------------------------------------------------------- serpents, heads with a frame of their own, fire
def serpent(t, path, r, on, cols=(B1, B2, '#c98a45'), size=.082, belly=(1, 0, 0), wide=2.35, seed=3):
    """Scales in rows along a body that follows `path` (a dense curve) with a mean radius r; gold plates on the belly.
    belly: an axis across the body, square to the plane it bends in."""
    P = np.asarray(path, float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    ax = np.broadcast_to(np.asarray(belly, float), P.shape)
    B = np.cross(T, ax); B /= np.linalg.norm(B, axis=1, keepdims=True) + 1e-9
    C = np.cross(B, T)
    n, i_ = len(t.w), np.nonzero(on > 0)[0]
    Q = t.w[i_].astype(float)
    best, at = np.full(len(Q), 9.), np.zeros(len(Q))
    for i, (a, b) in enumerate(zip(P[:-1], P[1:])):
        e = b - a
        k = np.clip(((Q - a) @ e) / max(e @ e, 1e-12), 0, 1)
        d = np.linalg.norm(Q - a - np.outer(k, e), axis=1)
        h = d < best
        best[h], at[h] = d[h], i + k[h]
    j = np.clip(at.astype(int), 0, len(P) - 2); f = (at - j)[:, None]
    lerp = lambda M: M[j] * (1 - f) + M[j + 1] * f
    o = Q - lerp(P)
    an_, v_ = np.zeros(n, np.float32), np.zeros(n, np.float32)
    an_[i_] = np.arctan2((o * lerp(C)).sum(1), (o * lerp(B)).sum(1)); v_[i_] = np.interp(at, np.arange(len(P)), L)
    rr = np.interp(at, np.linspace(0, len(P) - 1, len(np.atleast_1d(r))), np.atleast_1d(r)) if np.ndim(r) else np.full(len(Q), r)
    u = np.zeros(n, np.float32); u[i_] = an_[i_] * np.median(rr)
    nn = max(round(2 * pi * np.median(rr) / size), 4)
    u = (an_ / (2 * pi)) * nn * size
    s, shade_, z = t.scales(u, -v_, size, 1.15, seed)
    t.paint(t.ramp(v_ / L[-1] * .7 + .3 * z, [(i / (len(cols) - 1), c) for i, c in enumerate(cols)]), on)
    t.shade(.8, shade_ * on, cols[0]).light(.25, sst(s, .6, .95) * on, '#ffe2b0').raise_(.009, s * on)
    be = on * sst(np.abs(an_), wide, wide + .15)
    t.paint(t.ramp((v_ / (size * .95)) % 1, [(0, O0), (.25, O1), (1, O3)]), be)
    t.shade(.5, sst(t.hollow, .2, .7) * on, B0)
    return an_, v_


def looker(o, yaw, pitch, k, roll=0):
    """A frame for a head: h(a, b, x) = a forward, b up, x to its left, in units of k; and f, u, s."""
    y, p = math.radians(yaw), math.radians(pitch)
    f = A(sin(y) * cos(p), -cos(y) * cos(p), sin(p)); s = A(cos(y), sin(y), 0)
    u = np.cross(s, f); u = u if u[2] > 0 else -u
    r = math.radians(roll); s, u = s * cos(r) + u * sin(r), u * cos(r) - s * sin(r)
    o = np.asarray(o, float)
    return (lambda a, b, x=0.: o + (f * a + u * b + s * x) * k), f, u, s


def flame(L=1., W=.3, seed=0):
    """A tongue of soft amber fire that points along -Y, its root at the origin."""
    q = np.linspace(0, 1, 10)
    g = None
    for j, (k, c0, c1, al) in enumerate(((1., O1, '#d8661a', .55), (.66, '#ffd36a', O2, .75), (.34, '#fff0c0', '#ffd98a', .9))):
        P = np.stack([.07 * L * sin(q * 6 + seed + j) * q, -q * L * (.6 + .4 * k), .05 * L * sin(q * 5 + seed * 2) * q], 1)
        w = W * k * (sin(pi * np.clip(q, .02, 1) ** .62) ** .9 + .02)
        x = sweep(P, (0, 0, 1), w, w * .8, 0, 8)
        x.col[:, :3] = ramp([(0, c0), (1, c1)], x.t)
        x.col[:, 3] = al * (1 - .8 * sst(x.t, .55, 1.0)) * sst(x.t, -.02, .15)
        x = x.use('fx')
        g = x if g is None else g + x
    return g


def swell(m, k=.62, chest=1., arms=1., legs=1.):
    """Makes a figure heavier than a man: chest, shoulders, arms and thighs swell. Call it after hands() and before the first shell()."""
    c = m.C
    big = chest * .030 * sst(c.z, 108, 126) * sst(c.z, 141, 134) + arms * (.060 * np.exp(-((c.up - .15) / .28) ** 2) * (c.arm > -5) + .045 * np.exp(-((c.up - .62) / .22) ** 2) * (c.arm > 0) + .042 * np.exp(-((c.fo - .30) / .25) ** 2) * (c.arm > 0)) + legs * .040 * np.exp(-((c.th - .35) / .3) ** 2) * (c.leg > 0)
    m.V = m.V + m.N * (m._spread(big[:, None], 14)[:, 0] * k * m.S)[:, None]
    m._n = None


def anatomy(m):
    """The lines where the muscles of chest, belly and back meet, for muscle()."""
    def on(pts, back=False):
        q = spline(np.array([(a, b, 0) for a, b in pts], float), 6)[:, :2]
        return [np.array([h[0] for h in (m.spot(sx * x, z, back) for x, z in q) if h is not None]) for sx in (1, -1)]
    return on([(1.0, 116.5), (5, 114.6), (10, 116), (13.5, 121)]) + on([(.05, 130), (.05, 122), (.05, 114), (.05, 104)])[:1] + on([(.8, 111.5), (4, 111.2), (7, 112.6)]) + on([(.8, 106.6), (4, 106.2), (7, 107)]) \
        + on([(8.2, 113), (8.8, 107), (7.5, 100)]) + on([(12, 116), (10.5, 111), (11, 105)]) + on([(.05, 132), (.05, 118), (.05, 102)], True)[:1] + on([(3, 128), (7, 121), (12, 118), (14, 123)], True) + on([(2.5, 104), (5, 112), (11, 116)], True)


def small_wing(o, out, d0, L, spread, n=5, short=.50, bulge=.10):
    """A folded wing as one sheet: n quills fan out from d0 by `spread` degrees round `out`; every feather is painted on both sides."""
    out = unit(out); d0 = np.asarray(d0, float); d0 = unit(d0 - out * (d0 @ out)); s = np.cross(out, d0)
    nu, nv = n * 7 + 1, 9
    u, v = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
    b = np.radians(spread * u)
    D = np.outer(cos(b), d0) + np.outer(sin(b), s)
    q = np.abs(sin(pi * u * n)) ** .5
    l = L * (1 - short * u ** 1.1) * (.86 + .16 * q)
    R = np.outer(l, .06 + .94 * v)
    P = np.asarray(o, float) + D[:, None] * R[..., None] + out * (bulge * L * sin(pi * v ** .7))[None, :, None]
    th = (L * (.050 * (1 - v) ** 1.5 + .012))[None, :] * np.ones((nu, 1))
    V = np.concatenate([(P + out * th[..., None]).reshape(-1, 3), (P - out * th[..., None]).reshape(-1, 3)])
    ix = np.arange(nu * nv).reshape(nu, nv); F = []; k = nu * nv
    for i in range(nu - 1):
        for j in range(nv - 1):
            a, b_, c, d = ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]
            F += [(a, b_, c, d), (d + k, c + k, b_ + k, a + k)]
    rim = [(ix[i + 1, 0], ix[i, 0]) for i in range(nu - 1)] + [(ix[i, -1], ix[i + 1, -1]) for i in range(nu - 1)] + [(ix[0, j], ix[0, j + 1]) for j in range(nv - 1)] + [(ix[-1, j + 1], ix[-1, j]) for j in range(nv - 1)]
    F += [(y, x, x + k, y + k) for x, y in rim]
    g = Geo(V, F, mat='stone', sharp=180)
    if g.normals()[ix[nu // 2, nv // 2]] @ out < 0:
        g.f = [f[::-1] for f in g.f]
    UU, VV = np.meshgrid(u, v, indexing='ij')
    g.p0 = np.tile(np.stack([UU.ravel() * n, 0 * UU.ravel(), VV.ravel()], 1), (2, 1)); g.p0[k:, 1] = 1
    w = 2 * math.sin(math.radians(abs(spread)) / 2 / n) * L * .8

    def feathers(t):
        f, y = t.x, t.z
        t.paint(t.ramp(y, [(0, M1), (.3, M2), (.75, M3), (.90, '#fff6e2')]))
        j = np.minimum(f % 1, 1 - f % 1) * w * np.clip(y + .25, .3, 1)
        pr = sst(y, .40, .44)
        t.shade(.35, sst(f % 1, .5, 1.) * pr, '#9886b8').shade(.9, t.soft(.008 - j, .003) * pr, '#9886b8').raise_(-.007, t.soft(.013 - j, .008) * pr)
        gold(t, t.soft(.0045 - np.abs(f % 1 - .5) * w * y, .002) * pr, .003)
        t.paint(t.ramp(y, [(.80, O1), (1, O2)]), sst(y + .03 * cos((f % 1 - .5) * 6), .885, .900))
        cv = 1 - sst(y, .41, .43)                                              # the coverts: two rows of short feathers
        r, sh, z = t.scales(f * .06, 1 - y * .5, .06, 1.8, 5)
        t.shade(.8, sh * cv, '#9886b8').raise_(.007, r * cv)
        t.shade(.8, t.band(y, .43, .03, .012), '#9886b8')
        gold(t, 1 - sst(y, .10, .13), .004)
    return g.paint(M2).surface('smooth').brush(feathers)


# ---------------------------------------------------------------- wings, columns, long fur of the marble beasts
def wing_sheet(LEAD, TIP, NF, hollow=.10, front=(0, -1, 0), thick=.055, scallop=.13, nu=81, nv=13, paint=None, mat='stone'):
    """A wing as one sheet between its front edge LEAD and its row of tips TIP (dense curves): NF broad feathers, their ends round.
    Its own coordinates: t.x = feathers from the root, t.z = 0 at the front edge .. 1 at the tips, t.y = 0 the side that looks to `front`, 1 the other."""
    u, v = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
    samp = lambda C: (lambda C: np.stack([np.interp(u, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]) / np.linalg.norm(np.diff(C, axis=0), axis=1).sum(), C[:, i]) for i in range(3)], 1))(np.asarray(C, float))
    a, b = samp(LEAD), samp(TIP)
    q = np.abs(sin(pi * u * NF)) ** .55
    b = a + (b - a) * (1 - scallop + scallop * q)[:, None]
    P = a[:, None] * (1 - v[None, :, None]) + b[:, None] * v[None, :, None]
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9
    N = N * np.sign((N @ np.asarray(front, float)).sum() or 1)
    P = P - N * (hollow * sin(pi * v ** .8))[None, :, None]
    th = (thick * (1 - v) ** 1.6 + .016)[None, :, None]
    V = np.concatenate([(P + N * th).reshape(-1, 3), (P - N * th).reshape(-1, 3)]); k = nu * nv
    ix = np.arange(k).reshape(nu, nv); F = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            x, y, z, w = ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]
            F += [(x, y, z, w), (w + k, z + k, y + k, x + k)]
    rim = [(ix[i + 1, 0], ix[i, 0]) for i in range(nu - 1)] + [(ix[i, -1], ix[i + 1, -1]) for i in range(nu - 1)] + [(ix[0, j], ix[0, j + 1]) for j in range(nv - 1)] + [(ix[-1, j + 1], ix[-1, j]) for j in range(nv - 1)]
    F += [(y, x, x + k, y + k) for x, y in rim]
    g = Geo(V, F, mat=mat, sharp=180)
    if g.normals()[ix[nu // 2, nv // 2]] @ N[nu // 2, nv // 2] < 0:
        g.f = [f[::-1] for f in g.f]
    UU, VV = np.meshgrid(u, v, indexing='ij')
    g.p0 = np.tile(np.stack([UU.ravel() * NF, 0 * UU.ravel(), VV.ravel()], 1), (2, 1)); g.p0[k:, 1] = 1
    return g.paint(M2).surface('smooth').brush(paint)


def quills(t, w=.25, long=.7, gold_=.90, rows=3, cov=.44, back=None):
    """Broad feathers of stone on a wing_sheet: w = width of one in metres, long = length of the wing from edge to tips."""
    f, y = t.x, t.z
    t.paint(t.ramp(y + .04 * t.noise(.25, 3, 2, 'w'), [(0, M1), (.25, M2), (.7, M3)]))
    if back:
        t.paint(t.ramp(y, [(.4, back[0]), (.9, back[1])]), .75 * (t.y > .5) * sst(y, cov, cov + .1))
    j = np.minimum(f % 1, 1 - f % 1) * w
    pr = sst(y, cov - .02, cov + .02)
    t.shade(.22, sst(f % 1, .45, 1.) * pr, '#9886b8').shade(.85, t.soft(.012 - j, .005) * pr, '#6f5f94').raise_(-.012, t.soft(.022 - j, .014) * pr)
    gold(t, t.soft(.008 - np.abs(f % 1 - .5) * w, .003) * pr * sst(y, gold_ + .02, gold_ - .1), .005)
    gold(t, sst(y + .03 * cos((f % 1 - .5) * 6), gold_, gold_ + .015), .004)
    c = 1 - sst(y, cov + .01, cov + .025)
    size = cov * long / rows / .62
    r, sh, z = t.scales(f * w, (1 - y) * long, size, 1.25, 5)
    t.shade(.10, z * c, '#9886b8').shade(.70, sh * c, '#7f6fa4').raise_(.012, r * c)
    t.shade(.7, t.band(y, cov + .02, .03, .012), '#7f6fa4')


def flutes(n=12, deep=.10, k=4):
    """The section of a Greek column: n shallow grooves with sharp ridges between them."""
    a = np.linspace(0, 2 * pi, n * k, endpoint=False)
    r = 1 - deep * np.sin(((a * n / (2 * pi)) % 1) * pi) ** .8
    return np.stack([r * cos(a), r * sin(a)], 1)


def column(t, n=12, drum=.32, r=.2, wide=.026, seed=0, long=None, olive=None):
    """Paint for a tube with that section: shade in the flutes, a gold joint between every two drums."""
    marble(t, t.wz.min(), t.wz.max(), 31 + seed, .7, cut=0)
    a = (np.arctan2(t.y, t.x) / (2 * pi)) % 1
    s = np.sin(((a * n) % 1) * pi)
    t.shade(.50, s ** 2, '#9886b8').light(.35, sst(s, .28, .0), '#fffef6')
    z = t.z + .012 * t.noise(.12, 5 + seed, 2, 'w')
    i = np.floor(z / drum + .5)
    d = np.abs(z - i * drum)
    t.shade(.10, (i * .618) % 1, '#9886b8')
    t.shade(.5, t.soft(wide * .5 + .012 - d, .008), '#6f5f94').raise_(-.010, t.soft(wide * .5 + .012 - d, .008))
    gold(t, t.soft(wide * .5 * (1 + .25 * t.noise(.1, 8, 1, 'w')) - d) * (i > 0), .012)


def palmette(t, r):
    """Paint for a gold acroterion made with plate(): ribs that fan out."""
    x, z = t.x, t.z
    t.paint(O2); gold(t, 1., 0)
    a = np.arctan2(x, z + r * .4)
    d = np.abs(((a / .30 + .5) % 1) - .5) * .30 * np.hypot(x, z + r * .4)
    t.shade(.6, t.soft(.010 - d, .006), '#7a4408').raise_(-.008, t.soft(.012 - d, .008))
