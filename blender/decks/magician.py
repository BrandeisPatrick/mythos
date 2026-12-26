"""Living pop-up books: what all monsters of the deck Magician share. Board covers with gilt tooling, pages of old print, star charts, gilt initials in a script
nobody can read, the sign of the house, page blocks, teeth of folded paper, and flying leaves as effects. Forms and movement come from yokai.py. Sheet: magician.md."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yokai import *
import yokai as _y

INKV, D0, D1, D2, D3 = '#1a1030', '#2c1a55', '#4f2d8f', '#7a45c8', '#b48cf0'       # violet, dark to light
C0, C1, C2 = '#b99a68', '#ecd9b0', '#fbf1d6'                                        # paper
A0, A1, A2 = '#8a5a1c', '#dca23c', '#ffe08e'                                        # gilt
R1 = '#c8324a'                                                                       # rubric red: one letter, one ribbon


class Book(Yokai):
    def __init__(s, slug, name, **info):
        super().__init__(slug, name, **{'deck': 'Magician', **info})


def hsh(a, b, s=0):
    return brush_hash(np.asarray(a).astype(np.int32), np.asarray(b).astype(np.int32), np.zeros(len(a), np.int32), s)


# ---------------------------------------------------------------- print
def leaf_(t, v=None):
    """The ground of every page: warm paper, browner in the hollows."""
    v = np.zeros(len(t.x)) + .7 if v is None else v
    return t.paint(t.ramp(v, [(0, C0), (.35, C1), (1, C2)])).shade(.55, t.hollow, '#7a4a5a')


def script(t, u, v, mask=1., h=.085, amount=.72, seed=0, ink=INKV):
    """Lines of print in letters that do not exist. u along the line, v up."""
    k = np.floor(v / h); f = v / h - k
    w = h * .62; c = np.floor(u / w + hsh(k * 0, k, 7) * 3); x = u / w + hsh(k * 0, k, 7) * 3 - c
    a, b = hsh(c, k, seed), hsh(c, k, seed + 1)
    sl = np.where(b > .5, 1, -1) * .55                                         # a slanting stroke, a hook on its head, sometimes a drop beside it
    bar = t.soft((.13 - np.abs(x - .48 - sl * (f - .5))) * w) * (f > .24) * (f < .80)
    r_ = np.hypot(x - .48 - sl * .06 - .20 * np.sign(sl), f - .62)
    hook = t.soft((.095 - np.abs(r_ - .19)) * w) * (f > .60) * (a > .30)
    tail = t.soft((.095 - np.abs(np.hypot(x - .48 + sl * .10 + .20 * np.sign(sl), f - .40) - .19)) * w) * (f < .42) * (a < .62)
    drop = t.soft((.13 - np.hypot(x - .5 + .33 * np.sign(sl), f - .66)) * w) * (a > .72)
    g = np.clip(bar + hook + tail + drop, 0, 1) * (hsh(c, k, seed + 2) > .20) * mask
    return t.paint(ink, g * amount)


def gilt(t, m, relief=.005):
    k = np.clip(m, 0, 1)
    return t.paint(t.ramp(t.n[:, 2] + .35 * t.noise(.18, 4, 1), [(-.7, A0), (.0, A1), (.8, A2)]), k).raise_(relief, k)


def initial(t, u, v, x, z, s, mask=1., ground=R1):
    """A big first letter: a painted square, a gilt rim, a tendril that is almost a sign."""
    a, b = (u - x) / s, (v - z) / s
    box = np.maximum(np.abs(a), np.abs(b))
    t.paint(ground, t.soft((.5 - box) * s) * mask); gilt(t, t.band(box * s, .5 * s, .09 * s) * mask)
    r = np.hypot(a, b); th = np.arctan2(b, a)
    sp = np.abs(((r / .16 - th / (2 * pi)) % 1) - .5)
    gilt(t, t.soft((sp - .30) * .16 * s) * t.soft((.37 - r) * s) * mask)
    return t


def rule_frame(t, u, v, w, h, d=.05, mask=1., thick=.022):
    """Two gilt lines inside the edge of a board or page of half size w x h, with a quarter round in each corner."""
    e = np.minimum(w - np.abs(u), h - np.abs(v))
    c = np.hypot(w - np.abs(u) - d, h - np.abs(v) - d)
    k = np.maximum(t.band(e, d, thick), t.band(e, d + thick * 1.8, thick * .5)) * (c > d * 2.3)
    k = np.maximum(k, t.band(c, d * 2.3, thick * .8) * (e > d * .6))
    return gilt(t, k * mask * (e > 0))


def star_sign(t, u, v, s, mask=1., col=None, eye_=D0):
    """The sign of the house: an eight-pointed star of gilt with a keyhole in its middle."""
    r, a = np.hypot(u, v), np.arctan2(v, u) + pi / 8
    k = np.floor(a / (pi / 4)); f = 1 - np.abs(a / (pi / 4) - k - .5) * 2
    long_ = (k.astype(int) % 2 == 0)
    R = s * np.where(long_, .27 + .73 * f ** 2.4, .27 + .33 * f ** 2.0)
    m = t.soft(R - r) * mask
    t.shade(.5, smoothstep(r - R, .06 * s + .01, 0) * (r > R) * mask, INKV)
    gilt(t, m, .009) if col is None else t.paint(col, m)
    t.paint(eye_, t.soft(.155 * s - r) * mask)
    t.paint(A2, np.maximum(t.soft(.055 * s - np.hypot(u, v - .035 * s)), t.soft(.026 * s - np.abs(u)) * (v < .04 * s) * (v > -.10 * s)) * mask)
    return m


def chart(t, u, v, R, mask=1., col=A1, seed=3, n=13, amount=.85):
    """A map of stars that nobody has sailed by: rings, a divided rim, a few figures drawn from star to star."""
    r, a = np.hypot(u, v), np.arctan2(v, u)
    w = max(.012 * R, .010)
    k = t.band(r, R, w * 1.5) + t.band(r, .88 * R, w) + t.band(r, .52 * R, w * .8) * .7
    k = k + t.soft(w * .5 - np.abs(((a / (pi / 12)) % 1) - .5) * (pi / 12) * r + (pi / 24) * r * 0) * 0
    tick = np.abs(((a / (pi / 9)) % 1) - .5) * (pi / 9) * r
    k = k + t.soft(w * .6 - tick) * (r > .88 * R) * (r < R)
    rn = np.random.default_rng(seed)
    P = np.stack([(q := np.sqrt(rn.uniform(.03, .66, n))) * cos(b := rn.uniform(0, 2 * pi, n)), q * sin(b)], 1) * R
    o = np.argsort(np.arctan2(P[:, 1], P[:, 0])); P = P[o]
    for i in range(n - 1):
        if np.hypot(*(P[i + 1] - P[i])) < .75 * R:
            d, _ = t._way(u, v, [tuple(P[i]), tuple(P[i + 1])], False, 1)
            k = k + t.soft(w * .42 - d) * .8
    t.paint(col, np.clip(k, 0, 1) * mask * amount)
    for i, p in enumerate(P):
        d, b = np.hypot(u - p[0], v - p[1]), np.arctan2(v - p[1], u - p[0])
        s = R * (.030, .050, .075)[i % 3]
        t.paint(A2 if col != INKV else INKV, t.soft(s * (.45 + .55 * np.abs(cos(2 * b)) ** 4) - d) * mask).raise_(.004, t.soft(s * .5 - d) * mask)
    return t


def woodcut(t, v, dark, every=.062, amount=.55, ink=INKV, mask=1.):
    """Shade as the old printers cut it: lines that swell where it is dark (dark 0..1)."""
    d = np.abs(((v / every) % 1) - .5) * every
    return t.paint(ink, t.soft(every * .36 * np.clip(dark, 0, 1) - d, .003) * (dark > .12) * amount * mask)


def board(t, u, v, w, h, sign=None, mask=1.):
    """The outside of a cover: violet leather, light in the middle, gilt frame, the sign."""
    e = np.minimum(w - np.abs(u), h - np.abs(v))
    t.paint(t.ramp(np.hypot(u / w, v / h), [(0, '#8f5ad8'), (.6, D2), (1.05, D1), (1.4, D0)]), mask).shade(.5, t.hollow * mask, INKV)
    t.raise_(-.006, t.band(e, .045 + .22 * w, .02, .015) * mask * 0)
    rule_frame(t, u, v, w, h, .075 * max(w, h) + .02, mask, max(.026, .035 * w))
    if sign:
        star_sign(t, u, v, sign, mask)
    return t


def edges(t, z, mask=1., every=.036):
    """The cut side of a block of pages."""
    t.paint(C1, mask)
    return t.shade(.34, np.abs(((z / every) % 1) - .5) * 2 * mask, C0)


# ---------------------------------------------------------------- forms
def slab(w, h, th, bevel=.018, mat='bone'):
    """A cover board in the XZ plane, front -Y, middle at the origin; own coordinates (x, y, z)."""
    g = block((w, th, h), bevel=bevel, seg=2).use(mat)
    g.p0, g.sharp = g.v.copy(), 180
    return g


def pages(w, d, th, hump=.5, n=22, mat='cloth', dip=1.0):
    """An open block of pages lying flat: half width w, half depth d, thickness th. The leaves rise beside the fold and run down to the edge.
    Own coordinates are its place about the middle (x, y, z)."""
    x = np.linspace(-1, 1, 2 * n + 1); a = np.abs(x)
    top = th * (1 + hump * (np.sin(pi * np.clip(a, 0, 1) ** .55) ** 1.4) - .85 * dip * np.exp(-(a / .07) ** 2))
    y = np.linspace(-1, 1, 9)
    T = np.stack(np.broadcast_arrays(x[None] * w, y[:, None] * d, top[None]), -1)
    B = np.stack(np.broadcast_arrays(x[None] * w, y[:, None] * d, 0 * top[None]), -1)
    g = sheet(T, B, False, None, 40, mat)
    g.p0 = g.v.copy()
    return g


def teeth(path, out, n, tall, up, thick=.010, back=.05):
    """A row of folded paper teeth in one piece along `path`, leaning towards out, pointing to up."""
    k = n * 2 + 1
    s = np.linspace(0, 1, len(path)); q = np.linspace(0, 1, k)
    P = np.stack([np.interp(q, s, np.asarray(path)[:, i]) for i in range(3)], 1); O = np.stack([np.interp(q, s, np.asarray(out)[:, i]) for i in range(3)], 1)
    tip = np.where(np.arange(k) % 2, 1.0, .06)[:, None]; big = (.62 + .38 * np.sin(pi * q) ** .5)[:, None]
    zz = np.where(np.arange(k) % 2, .5, -.5)[:, None] * back
    rows = [P - np.asarray(up) * .05, P + O * zz, P + O * (.10 * tall * tip + zz * .4) + np.asarray(up) * tall * tip * big]
    R = np.array(rows); off = O[None] * thick
    return sheet(R + off, R - off, False, np.stack(np.meshgrid(q, [0, .3, 1.0]), -1))


def leg_ik(m, legs, pole):
    """legs: {name: (upper, lower, end bone, foot point)}. Returns feet(L, off) for m.move(live=...): off = {name: {frame: (x, y, z, tip)}}."""
    def feet(L, off=None, yaw=None):
        yk = dict(yaw or {}); yk.setdefault(0, 0); yk.setdefault(L, 0); x = sorted(yk); Y = pchip(x, [yk[k] for k in x], np.arange(L + 1))
        T = {}
        for n, ks in (off or {}).items():
            ks = dict(ks); ks.setdefault(0, (0, 0, 0, 0)); ks.setdefault(L, (0, 0, 0, 0)); x = sorted(ks)
            T[n] = np.stack([pchip(x, [ks[k][i] for k in x], np.arange(L + 1)) for i in range(4)], 1)

        def live(a, f):
            r = quat((0, 0, Y[f]))
            for n, (u, l, e, p) in legs.items():
                o = T[n][f] if n in T else np.zeros(4)
                pl = pole[n] if isinstance(pole, dict) else pole
                a.reach(u, l, e, r @ Vector(p) + Vector(o[:3]), r @ Vector(pl), r @ quat((o[3], 0, 0)))
        return live
    return feet


# ---------------------------------------------------------------- effects
def fx_leaf(m, n, at, s=.34, trail=1.0):
    """One flying page, folded once, with a line of violet behind it."""
    fx_bone(m, n, at)
    V_ = np.array([(-.62, -.75, .10), (0, -.82, 0), (0, .72, 0), (-.62, .62, .14), (.62, -.75, .10), (.62, .62, .14)]) * s + np.asarray(at, float)
    g = Geo(np.vstack([V_[[0, 1, 2, 3]], V_[[1, 4, 5, 2]]]), [(0, 1, 2, 3), (4, 5, 6, 7)], mat='fx', sharp=1)
    g.col[:, :3] = np.array([rgb(c) for c in (C2, C1, C1, C2, C1, C0, C0, C1)]); g.col[:, 3] = 1
    m.add(g, n)
    for x in (-.32, .32):
        for y in (-.42, -.12, .18):
            q = sweep(np.asarray(at, float) + np.array([(x * s - .17 * s, y * s, .085 * s), (x * s, y * s, .085 * s), (x * s + .17 * s, y * s, .085 * s)]), UP, .045 * s, .004, 0, 4)
            q.col[:, :3] = rgb(D1); q.col[:, 3] = .9
            m.add(q.use('fx'), n)
    k = np.linspace(0, 1, 8)
    g = sweep(np.asarray(at, float) + np.stack([0 * k, s * .8 + trail * k, 0 * k], 1), UP, .10 * s * (1 - k) + .003, .005, 0, 6)
    g.col = np.concatenate([np.tile(rgb(D3), (len(g.v), 1)), (.6 * (1 - g.t))[:, None]], 1)
    m.add(g.use('fx'), n)
    return n


def fx_star(m, n, at, nrm, R=.6, al=.9):
    """The sign of the house drawn in the air."""
    fx_bone(m, n, at)
    a = np.arange(16) * pi / 8; r = np.where(np.arange(16) % 4 == 0, 1., np.where(np.arange(16) % 2 == 0, .58, .26)) * R
    V_ = np.vstack([[0, 0, 0], np.stack([r * cos(a), r * sin(a), 0 * a], 1)])
    C = np.vstack([[*rgb(A2), al]] + [[*rgb(A1 if i % 2 == 0 else A2), al * (.55 if i % 2 == 0 else .9)] for i in range(16)])
    m.add(Geo(V_, [(0, i + 1, (i + 1) % 16 + 1) for i in range(16)], C, mat='fx', sharp=180).aim(at, nrm, UP), n)
    m.add(disc_ring(R * 1.12, R * .10, 40, A1, D2, al * .8, 0).aim(at, nrm, UP), n)
    return n


# ---------------------------------------------------------------- what flies: solid from every side, so that it is seen whichever way the eye looks
def fx_solid(m, n, at, g, lo, hi, al=1.0):
    """A lit body on one bone, from colour lo at its foot to hi at its head."""
    fx_bone(m, n, at)
    z = g.v[:, 2]; k = (z - z.min()) / (np.ptp(z) + 1e-9)
    g.col = np.concatenate([ramp([(0, lo), (.55, mix(lo, hi, .75)), (1, hi)], k), np.full((len(k), 1), al)], 1); g.sharp = 180
    m.add(g.move(*at).use('fx'), n)
    return n


def fx_moonball(m, n, at, r, lo, hi):
    return fx_solid(m, n, at, ball(r, 18, 10), lo, hi)


def fx_star3(m, n, at, R=.30, trail=1.0, lo=A1, hi='#fff0b8'):
    """A star with six points and, behind it (+Y), a tail of gold that runs out."""
    fx_bone(m, n, at)
    w = R * .24; V_, F, C = [], [], []
    for ax in range(3):
        for s_ in (1, -1):
            tip = np.zeros(3); tip[ax] = s_ * R * (1.25 if ax == 2 else 1.0)
            a, b = [q for q in range(3) if q != ax]; o = len(V_)
            V_.append(tip); C.append([*rgb(lo), 1])
            for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                p = np.zeros(3); p[a], p[b], p[ax] = x * w, y * w, s_ * w; V_.append(p); C.append([*rgb(hi), 1])
            F += [(o, o + 1 + j, o + 1 + (j + 1) % 4) for j in range(4)]
    for u_ in (A(1, 0, 0), A(0, 0, 1)):
        o = len(V_); k = np.linspace(0, 1, 6)
        for q in k:
            for s_ in (-1, 1):
                V_.append(u_ * s_ * R * .34 * (1 - q) + A(0, R * .3 + trail * q, 0)); C.append([*(np.array(rgb(hi)) * (1 - q) + np.array(rgb(lo)) * q), .85 * (1 - q)])
        F += [(o + 2 * j, o + 2 * j + 1, o + 2 * j + 3, o + 2 * j + 2) for j in range(5)]
    m.add(Geo(np.array(V_) + np.asarray(at, float), F, np.array(C), mat='fx', sharp=180), n)
    return n


def way(K, n, f0, f1, at, size, rot=None):
    """Keys on every frame: at(f), size(f), rot(f) in frames."""
    show(K, n, *[(f, float(size(f)), tuple(at(f)), tuple(rot(f)) if rot else (0, 0, 0)) for f in range(f0, f1 + 1)])
