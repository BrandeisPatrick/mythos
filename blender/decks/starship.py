"""The shared yard of the Starship deck: one hull line, one engine, one row of windows, one eye, one sign. See starship.md.

    S = Ship('slug', 'Name, Class', level=4, atk=.., defense=.., lore='..', centre=(0, 0, 1.1))
    h = hull([(y, half width, height of the edge, top, bottom), ...])       # nose at -y; h.at(y, u) is a point on it, u -1..1 across
    S.add(h.brush(livery(...)), 'ship'); S.eye(...); S.engine(...)

Coordinates of a hull for its painter: t.x metres from the sweeping edge up over the deck (below 0: down the belly), t.y metres behind the nose
(world y), t.z metres from the middle. Of a wing: t.x metres from its root, t.y along its chord (below 0: the front edge), t.z -1 or 1 its two sides.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *
from forge import _stitch

PEARL, PEARL_HI, PEARL_LO, PEARL_DEEP = '#eceae4', '#faf7f0', '#cdbfc4', '#9d8aa2'
ORANGE, ORANGE_HI, ORANGE_LO = '#f0802a', '#ffa850', '#b84a1c'
BLUE, BLUE_HI, BLUE_LO = '#1f3a72', '#3f6cb4', '#101d40'
ROOF = [(-.2, '#0c1836'), (.35, '#172f63'), (.8, '#24477f'), (1, '#33609f')]
LINE = [1.]          # width of all painted lines: 1 on a small ship, more on a big one, see lines()
LIT = ['#ffd890', '#ffe6b4', '#ffc870']
STEEL = '#8a90a6'
GLOW = 'glow:#ffa040'
A = lambda *q: np.array(q, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)


# ================================================================ painter's tools
def rbox(a, b, w, h, r=.02):
    """Metres inside a rounded box w x h around (0, 0) of the coordinates a, b."""
    x, y = np.abs(a) - w / 2 + r, np.abs(b) - h / 2 + r
    return -(np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - r)


def pearl(t, lo=0.):
    """Step one on every light shell: mother-of-pearl, warm and light on top, lilac below."""
    n = t.n[:, 2] + lo
    t.paint(t.ramp(n, [(-1, PEARL_DEEP), (-.35, PEARL_LO), (.15, '#e2dcd9'), (.6, PEARL), (1, PEARL_HI)]))
    t.shade(.55, t.hollow, '#7a4a8a')
    return t


def coat(t, mask, lo=ORANGE_LO, mid=ORANGE, hi=ORANGE_HI):
    """The orange coat, 4 mm of lacquer with a gradient of its own and a fine dark seam along its border."""
    n = t.n[:, 2]
    t.paint(t.ramp(n, [(-.6, lo), (.25, mid), (1, hi)]), mask).raise_(.004, mask)
    t.shade(.3, t.hollow * mask, '#7a1a4a')
    return t


def lines(k):
    LINE[0] = k


def roof(t, mask):
    """The dark blue the camera of the table sees: spine, roofs of decks and engines. 4 mm sunk, a lighter rim."""
    t.paint(t.ramp(t.n[:, 2], ROOF), mask).raise_(-.004, mask)
    t.paint(BLUE_HI, 4 * mask * (1 - mask) * .8)
    return t


def seam(t, mask, deep=.45):
    t.shade(min(deep * 1.55, .95), mask, '#5b4688').raise_(-.008, mask)
    return t


def panels(t, ys, vs, on=1., seed=0):
    """The plates between the seams differ a little in tone, as if each had been cast on another day."""
    i, j = np.searchsorted(np.sort(np.asarray(ys, float)), t.y), np.searchsorted(np.sort(np.asarray(vs, float)), t.x) if len(vs) else 0
    k = np.abs(np.sin((i * 7.13 + j * 3.77 + seed + 1) * 12.9898) * 43758.5453) % 1
    t.shade(.26, (k < .34) * on, '#a58ab8').light(.5, (k > .72) * on, '#ffffff')


def windows(t, a, b, h=.045, pitch=.075, seed=3, on=1.):
    """The family's narrow row: a dark blue ribbon with small lit panes. a: along the row, b: across it (0 = middle)."""
    on = np.broadcast_to(np.asarray(on, np.float32), len(t.p))
    r = t.soft(h * .95 - np.abs(b)) * on
    t.paint(t.ramp(b, [(-h, BLUE_LO), (h, BLUE)]), r).raise_(-.006, r)
    i = np.floor(a / pitch)
    k = np.abs(np.sin((i + seed) * 12.9898) * 43758.5453) % 1
    d = t.soft(rbox((a / pitch - i - .5) * pitch, b, pitch * .58, h * .95, h * .25)) * r
    t.paint(t.pick(k, LIT), d * (k > .18)).paint(BLUE_HI, d * (k <= .18) * .7)
    return t


def hatch(t, a, b, w, h, on=1., bolts=True, colour=None):
    """A door in the shell: a sunk line, a lighter field, four bolts."""
    d = rbox(a, b, w, h, min(w, h) * .28)
    if colour:
        t.paint(colour, t.soft(d) * on)
    seam(t, t.soft(.006 - np.abs(d)) * on, .6)
    t.light(.25, t.soft(d - .018) * on)
    if bolts:
        q = np.hypot(np.abs(a) - w / 2 + min(w, h) * .27, np.abs(b) - h / 2 + min(w, h) * .27)
        t.shade(.6, t.soft(.007 - q) * on, '#5b4688')


def vents(t, a, b, w=.12, n=4, pitch=.036, on=1.):
    """Slots side by side, the edge above each one lit."""
    c = np.clip(np.round(a / pitch - (n - 1) / 2) + (n - 1) / 2, -(n - 1) / 2, (n - 1) / 2) * pitch
    d = t.soft(rbox(a - c, b, pitch * .5, w, pitch * .24)) * on
    t.paint(BLUE_LO, d * .88).raise_(-.01, d)


def flat(t, view):
    """Coordinates and visibility of the drawing board: 'top' reads from behind the ship, 'side' from either flank."""
    if view == 'top':
        return -t.wx, -t.wy, smoothstep(t.n[:, 2], .1, .4)
    return t.wy * np.where(t.wx > 0, 1, -1), t.wz, smoothstep(np.abs(t.n[:, 0]), .1, .4)


def way(x, y, pts):
    d = np.full(len(x), 9.)
    for a, b in zip(np.asarray(pts, float)[:-1], np.asarray(pts, float)[1:]):
        e = b - a
        k = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - k * e[0], y - a[1] - k * e[1]))
    return d


def sign(t, x, y, s, colour=ORANGE, on=1.):
    """The sign of the yard: half a sun over the water line, and the keel under it as three bars that grow shorter. s = its width; x to the right, y up."""
    x, y = x / s, y / s
    w = lambda d: t.soft(d * s)
    m = np.maximum.reduce([w(np.minimum(.36 - np.hypot(x, y - .06), y - .06)),
                           w(rbox(x, y + .035, 1., .085, .04)), w(rbox(x, y + .175, .62, .085, .04)), w(rbox(x, y + .315, .30, .085, .04))]) * on
    ray = np.zeros(len(x))
    for a in (30, 60, 90, 120, 150):
        c, q = np.cos(np.radians(a)), np.sin(np.radians(a))
        ray = np.maximum(ray, w(.035 - way(x, y - .06, [(c * .46, q * .46), (c * .58, q * .58)])))
    m = np.maximum(m, ray * on)
    t.paint(colour, m).raise_(.005, m)


DIGIT = {'0': [[(0, .25), (0, 1.35), (.25, 1.6), (.75, 1.6), (1, 1.35), (1, .25), (.75, 0), (.25, 0), (0, .25)]],
         '1': [[(.15, 1.3), (.55, 1.6), (.55, 0)]], '2': [[(0, 1.35), (.25, 1.6), (.75, 1.6), (1, 1.35), (1, 1.05), (0, 0), (1, 0)]],
         '3': [[(0, 1.6), (1, 1.6), (.5, .95), (.75, .95), (1, .7), (1, .25), (.75, 0), (.25, 0), (0, .25)]],
         '4': [[(.7, 0), (.7, 1.6), (0, .45), (1.05, .45)]], '5': [[(1, 1.6), (.1, 1.6), (.05, .95), (.75, .95), (1, .7), (1, .25), (.75, 0), (0, 0)]],
         '6': [[(.9, 1.6), (.3, 1.6), (0, 1.2), (0, .25), (.25, 0), (.75, 0), (1, .25), (1, .65), (.75, .9), (0, .9)]],
         '7': [[(0, 1.6), (1, 1.6), (.4, 0)]], '8': [[(.25, .85), (0, 1.1), (0, 1.35), (.25, 1.6), (.75, 1.6), (1, 1.35), (1, 1.1), (.75, .85), (.25, .85), (0, .6), (0, .25), (.25, 0), (.75, 0), (1, .25), (1, .6), (.75, .85)]],
         '9': [[(.1, 0), (.7, 0), (1, .4), (1, 1.35), (.75, 1.6), (.25, 1.6), (0, 1.35), (0, .95), (.25, .7), (1, .7)]]}


def number(t, x, y, s, text, colour=BLUE, on=1., bold=.34):
    """The hull number, s = height of a digit; its middle at x = y = 0."""
    k, d = s / 1.6, np.full(len(x), 9.)
    for i, c in enumerate(text):
        for p in DIGIT[c]:
            d = np.minimum(d, way(x / k - (i - (len(text) - 1) / 2) * 1.55 + .5, y / k + .8, p))
    m = t.soft((bold / 2 - d) * k) * on
    t.paint(colour, m).raise_(.003, m)


# ================================================================ shells
class Hull(Geo):
    """A long shell. The upper half hangs a finger's width over the belly: that rim is the sweeping edge every ship of the yard has."""


def _rows(rows, N, nose, tail):
    r = np.asarray(rows, float)
    q = spline(r, 24)
    y0, y1 = r[0, 0], r[-1, 0]
    a = np.linspace(0, np.pi, N)
    s = .62 * (.5 - .5 * np.cos(a)) + .38 * a / np.pi                     # closer together at both ends
    s = np.clip(s, 0, 1)
    y = y0 + (y1 - y0) * s
    c = np.stack([np.interp(y, q[:, 0], q[:, k]) for k in range(1, 5)], 1)
    f = np.ones(N)
    if nose:
        f *= np.sqrt(np.clip(1 - (1 - np.minimum(s / nose, 1)) ** 2, 0, 1))
    if tail:
        f *= np.sqrt(np.clip(1 - (1 - np.minimum((1 - s) / tail, 1)) ** 2, 0, 1))
    return y, c[:, 0] * f, c[:, 1], c[:, 2] * f, c[:, 3] * f


def hull(rows, nose=.3, tail=.12, n=2.3, m=1.7, lip=.055, N=60, K=30, B=18, sharp=60):
    """rows: (y, half width, height of the edge, top above it, bottom below it) from the nose (-y) to the stern. nose, tail: share of the length that is rounded off.
    n, m: the shape across: 2, 2 is an ellipse; a bigger n flattens the deck, a smaller m makes the edge keener."""
    y, w, zc, top, bot = _rows(rows, N, nose, tail)
    ua, ub = np.cos(np.linspace(0, np.pi, K + 1)), np.cos(np.linspace(0, -np.pi, B + 1))[::-1]
    up = (1 - np.abs(ua) ** n) ** (1 / m)
    dn = (1 - np.abs(ub) ** 2.2) ** (1 / 1.8)
    rings, own = [], []
    for i in range(N):
        a = np.stack([w[i] * ua, np.full(K + 1, y[i]), zc[i] + top[i] * up], 1)
        k = 1 - lip / max(w[i], lip * 2)
        b = np.stack([w[i] * k * ub, np.full(B + 1, y[i]), zc[i] - min(lip * .35, w[i] * .2) - bot[i] * dn], 1)
        if w[i] < 1e-4:
            rings.append(A(0, y[i], zc[i])[None]); own.append(A(0, y[i], 0)[None])
            continue
        la = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))])
        lb = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))])
        rings.append(np.vstack([a, b]))
        own.append(np.vstack([np.stack([np.minimum(la, la[-1] - la), a[:, 1], np.abs(a[:, 0])], 1),
                              np.stack([-np.minimum(lb, lb[-1] - lb) - 1e-3, b[:, 1], np.abs(b[:, 0])], 1)]))
    g = _stitch(rings, True, sharp, own)
    g.__class__ = Hull
    g.prof = (y, w, zc, top, bot, n, m)
    g.use('bone').surface('smooth').paint(PEARL)

    def at(yy, u=0., low=False):
        """A point on the shell and the way it looks there."""
        def P(yy, u):
            W, Z, T, Q = (np.interp(yy, y, k) for k in (w, zc, top, bot))
            h = -Q * (1 - abs(u) ** 2.2) ** (1 / 1.8) if low else T * (1 - abs(u) ** n) ** (1 / m)
            return A(W * u, yy, Z + h)
        e = 1e-3
        p, uu = P(yy, u), np.clip(u, -.995, .995)
        v = np.cross(P(yy, min(uu + e, 1)) - P(yy, max(uu - e, -1)), P(yy + e, u) - P(yy - e, u))
        v = unit(v)
        return p, v if (v[2] > 0) != low else -v
    g.at = at
    return g


def wing(P, chord, thick, up=(0, 0, 1), along=(0, 1, 0), tip=.25, root=0., N=30, K=22, sharp=180, power=1.15, curl=False):
    """A blade grown along the points P. chord: (front, back) metres for every point, along `along`; thick: its thickness there; tip: share of the length that is rounded off.
    curl: the chord turns with the path and stays square to it, for sickles; `along` then only says which side is the back edge at the root."""
    P, c, h = np.asarray(P, float), np.asarray(chord, float), np.asarray(thick, float)
    if h.ndim == 0:
        h = np.full(len(P), float(h))
    a = np.linspace(0, np.pi / 2, N) if tip else np.linspace(0, 1, N)
    s = (.55 * np.sin(a) + .45 * a / (np.pi / 2)) if tip else a
    r = max(2, 160 // len(P))
    D = spline(P, r)
    k = np.linspace(0, 1, len(D))
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    Lh, C, H = d[-1], spline(c, r), spline(h[:, None], r)[:, 0]
    at = lambda q: np.stack([np.interp(s * Lh, d, q[:, j]) for j in range(q.shape[1])], 1)
    D, C, H = at(D), at(C), at(H[:, None])[:, 0]
    f = np.ones(N)
    if tip:
        f *= np.sqrt(np.clip(1 - (1 - np.minimum((1 - s) / tip, 1)) ** 2, 0, 1))
    if root:
        f *= np.sqrt(np.clip(1 - (1 - np.minimum(s / root, 1)) ** 2, 0, 1))
    T = np.gradient(D, axis=0)
    al = unit(along)
    flip = 1 if np.cross(up, T[0]) @ al > 0 else -1
    th = np.linspace(0, 2 * np.pi, 2 * K, endpoint=False)
    co, si = np.cos(th), np.sin(th)
    rings, own = [], []
    for i in range(N):
        if f[i] < 1e-4:
            if curl:
                al = unit(np.cross(up, T[i]) * flip)
            q = D[i] + al * (C[i, 1] - C[i, 0]) / 2
            rings.append(q[None]); own.append(A(s[i] * Lh, (C[i, 1] - C[i, 0]) / 2, 0)[None])
            continue
        if curl:
            al = unit(np.cross(up, T[i]) * flip)
        n = np.cross(T[i], al)
        n = unit(n if n @ np.asarray(up, float) > 0 else -n)
        mid, half = (C[i, 1] - C[i, 0]) / 2, (C[i, 1] + C[i, 0]) / 2 * f[i]
        y = mid + half * co
        z = H[i] / 2 * f[i] ** .7 * np.sign(si) * np.abs(si) ** power * (1 - .25 * co)
        rings.append(D[i] + np.outer(y, al) + np.outer(z, n))
        own.append(np.stack([np.full(len(y), s[i] * Lh), y, np.sign(si) * np.abs(si) ** .3], 1))
    return _stitch(rings, True, sharp, own).use('bone').surface('smooth').paint(PEARL)


def hoop(R, chord, thick, at, tilt=0., seg=72, K=12, a0=0, a1=360, tip=.12):
    """A wing bent to a ring around the y axis (or to an arc from a0 to a1 degrees, 0 = its left, 90 = above). R may be (side, up). Painter: t.x along it, t.y chord, t.z 1 outside."""
    full = a1 - a0 >= 360
    q = np.radians(np.linspace(a0, a1, seg, endpoint=not full))
    rx, rz = (R, R) if np.isscalar(R) else R
    th = np.linspace(0, 2 * np.pi, 2 * K, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    rings, own = [], []
    for i, b in enumerate(q):
        k = i / (seg - 1)
        f = 1. if full else np.sqrt(max(1 - (1 - min(min(k, 1 - k) / tip, 1)) ** 2, 0))
        o = unit(A(np.cos(b) * rz, 0, np.sin(b) * rx))
        ch = chord if np.isscalar(chord) else np.interp(k, np.linspace(0, 1, len(chord)), chord)
        p = A(np.cos(b) * rx, 0, np.sin(b) * rz)
        if f < 1e-3:
            rings.append(p[None]); own.append(A((b - np.pi / 2) * (rx + rz) / 2, 0, 0)[None]); continue
        rings.append(p + np.outer(c * ch / 2 * f, A(0, 1, 0)) + np.outer(np.sign(s) * np.abs(s) ** 1.1 * thick / 2 * f ** .7, o))
        own.append(np.stack([np.full(len(c), (b - np.pi / 2) * (rx + rz) / 2), c * ch / 2, s], 1))
    if full:
        rings.append(rings[0]); own.append(own[0] + A(2 * np.pi * (rx + rz) / 2, 0, 0))
        g = _stitch(rings, False, 180, own)
    else:
        g = _stitch(rings, True, 180, own)
    return g.rot(tilt).move(*at).use('bone').surface('smooth').paint(PEARL)


# ================================================================ liveries
def livery(win=None, coatfn=None, frames=(), rails=(), mark=None, num=None, extra=None, belly=True, belt=.05, spine=None):
    """The painter of a hull. win: (from y, to y, height over the edge, size, pitch); coatfn(t) -> where the orange lies; frames: y of the cross seams;
    rails: metres over the edge of the long seams; mark: (y, width) of the sign on the deck; num: (text, x, y, height) on the deck; extra(t) paints on top."""
    def fn(t):
        up, v, y = t.x > 0, t.x, t.y
        on = up.astype(np.float32)
        pearl(t)
        if belly:
            t.paint(t.ramp(v, [(-.6, BLUE_LO), (-.12, BLUE), (0, BLUE_HI)]), 1 - on)
        if coatfn:
            c = coatfn(t) * on
            coat(t, c)
            seam(t, 4 * c * (1 - c) * on * .8, .35)
        if spine:                                                         # (from y, to y, half width there, half width here)
            k = np.clip((y - spine[0]) / (spine[1] - spine[0]), 0, 1)
            w = spine[2] + (spine[3] - spine[2]) * k
            roof(t, t.soft(np.minimum(np.minimum(w - t.z, y - spine[0]), spine[1] - y)) * on)
        for q in frames:
            seam(t, t.band(y, q, .013 * LINE[0]) * np.where(up, 1, .6))
        for q in rails:
            seam(t, t.band(v, q, .013 * LINE[0]) * on)
        if belt:                                                          # the sweeping edge itself: a rolled rim, lit on its shoulder
            b = t.band(v, belt / 2, belt) * on
            t.paint(ORANGE, b).raise_(.007, t.band(v, belt / 2, belt * .8, .012) * on)
            t.light(.45, t.band(v, belt * .62, belt * .3, .008) * on)
            seam(t, t.band(v, belt, .010) * on, .5)
        if win:
            windows(t, y, v - win[2], win[3], win[4], on=on * t.soft(y - win[0]) * t.soft(win[1] - y))
        if mark:
            x, q, see = flat(t, 'top')
            sign(t, x, q + mark[0], mark[1], on=see * on)
        if num:
            x, q, see = flat(t, 'top')
            number(t, x + num[1], q + num[2], num[3], num[0], *num[4:5], on=see * on)
        if extra:
            extra(t)
        t.light(.35, t.band(t.n[:, 2], .80, .10, .06) * on * .5)
    return fn


def bladework(L, stripes=(), tipcoat=.3, num=None, edge=.03, extra=None, seams=()):
    """The painter of a wing of length L: pearl, an orange tip, a rolled front edge, a hinge line at the back."""
    def fn(t):
        pearl(t)
        if tipcoat:
            coat(t, t.soft(t.x - L * (1 - tipcoat) + t.y * .35))
        for q, w in stripes:
            coat(t, t.soft(w / 2 - np.abs(t.x + t.y * .35 - q)))
        lo = t.y.min()
        t.paint(BLUE, t.soft(lo + edge * 1.6 - t.y) * .0)
        for q in seams:
            seam(t, t.band(t.x, q, .010))
        if num:
            x, q, see = flat(t, num[4] if len(num) > 4 else 'top')
            number(t, x - num[1], q - num[2], num[3], num[0], on=see)
        if extra:
            extra(t)
    return fn


def chevron(at, slope=1.5, lines=(.12,), width=.045, start=0.):
    """The yard's coat of paint: the stern in orange, its border a long arrow over the deck that points forward, and one or two thin arrows before it.
    at: y of the border at the sweeping edge; slope: how far it runs forward for every metre up the deck."""
    def fn(t):
        d = t.y - at + t.x * slope
        m = t.soft(d)
        for q in lines:
            m = np.maximum(m, t.soft(width / 2 * (1 + slope * .4) - np.abs(d + q * (1 + slope * .5))))
        return m
    return fn


# ================================================================ the ship
HID = HIDDEN


class Ship(Monster):
    def __init__(s, slug, name, centre=(0, 0, 1.1), attribute='LIGHT', **kw):
        kw.setdefault('range', 'ranged')
        super().__init__(slug, name, deck='Starship', attribute=attribute, type='Machine', accent='#ffb468', **kw)
        s.c = A(*centre)
        s.bone('root', (0, 0, 0), (0, 0, .25))
        s.bone('ship', s.c, s.c + A(0, 0, .3), 'root')
        s.jets, s.eyes, s.wide, s.open = [], [], {}, {}

    def put(s, g, bone='ship', mirror=False, art=None):
        if art:
            g.brush(art)
        return s.add(g, bone, mirror=mirror)

    def eye(s, at, R, pitch=20, lid=24, low=22, mood=10, parent='ship', name='', hood=None, stern=False, wide=1.):
        """The bridge. A globe of dark blue glass that can turn, the ring of lit panes in it is the bridge deck all round. pitch: how far it looks up;
        lid, low: opening above and below the middle in degrees; wide: above 1 the whole bridge is drawn out sideways to a visor (it then only looks up and down). stern: a narrower ring and a flat slit of light in a dark pupil. mood: above 0 the lid hangs in the middle (stern), below 0 it arches (friendly).
        hood: length of the smooth back that carries it into the hull."""
        at, a = A(*at), np.radians(pitch)
        f, u, x = A(0, -np.cos(a), np.sin(a)), A(0, np.sin(a), np.cos(a)), A(1, 0, 0)
        s.bone('eye' + name, at, at + f * R, parent)
        s.bone('lid' + name, at, at + f * R * 1.2, parent)
        s.eyes.append(name)
        s.wide[name], s.open[name], first = wide, lid + low, len(s.parts)

        def glass(t):
            q = np.degrees(np.arccos(np.clip(t.z / R, -1, 1)))
            w = np.degrees(np.arctan2(t.x, -t.y))
            t.paint(t.ramp(q, [(0, '#0a1230'), (13, '#16306c'), (30, '#0e1c44'), (52, '#29559c'), (80, '#3f7cc8')]))
            r = lambda m, b: t.soft(np.radians(b / 2 - np.abs(q - m)) * R)
            t.paint('#0a1026', r(25, 18))
            i = np.abs((w / 22.5) % 1 - .5) * 22.5
            t.paint('#6fa8ea', r(44, 2.6) * .8).paint('#6fa8ea', r(57, 1.6) * .5)
            t.paint('#eaf6ff', t.soft(R * .085 - np.hypot(t.x + R * .36, t.y - R * .40)) * (t.z > 0) * .95)      # one calm highlight
            t.paint('#cfe8ff', t.soft(R * .04 - np.hypot(t.x + R * .20, t.y - R * .52)) * (t.z > 0) * .8)
        g = ball(R, 28, 16).use('gem').surface('smooth').paint(BLUE)
        g.p0 = g.v.copy()
        s.add(g.aim(at, f, -u).brush(glass), 'eye' + name)

        def ring_(a0, a1, r, seg=32, k=2):
            v, fc, p0 = [], [], []
            for i in range(seg):
                for j in range(k + 1):
                    b, e = 2 * np.pi * i / seg, np.radians(a0 + (a1 - a0) * j / k)
                    v.append(A(np.sin(e) * np.cos(b), np.sin(e) * np.sin(b), np.cos(e)) * r)
                    p0.append(A(i / seg, j / k, 0))
            for i in range(seg):
                for j in range(k):
                    p, q = i * (k + 1) + j, ((i + 1) % seg) * (k + 1) + j
                    fc.append((p, p + 1, q + 1, q))
            return Geo(v, fc, sharp=180)

        def panes(t):
            w, q = np.degrees(np.arctan2(t.x, -t.y)), np.degrees(np.arccos(np.clip(t.z / (R * 1.012), -1, 1)))
            i = (w / 24 + .5) % 1 - .5
            t.paint(t.ramp(q, [(17, '#ff8a24'), (24, '#ffb24e'), (32, '#ffe2a0')]))
            t.paint('#7a2c10', t.soft((np.abs(i) - .44) * 24 * np.radians(1) * R * .42))
        s.add(ring_(*((19, 30) if stern else (17.5, 32)), R * 1.012).use(GLOW).paint('#ffb450').aim(at, f, -u).brush(panes), 'eye' + name)
        dot = ball((R * .22, R * .035, R * .03) if stern else (R * .10, R * .10, R * .03), 14, 6).move(0, 0, R * .995).use(GLOW).paint('#ffd694')
        s.add(dot.aim(at, f, -u), 'eye' + name)

        def lid_(e0, e1, r, sgn, k, th=.055):
            """A shell over the globe between two angles above (or below) the way it looks, hinged at its corners."""
            nb, ne = 24, 7
            inner, outer, p = [], [], []
            for i in range(nb + 1):
                b = np.pi * (.012 + .976 * i / nb)
                edge = e0 + k * (np.sin(b) ** 2 - .55) * -1
                for j in range(ne + 1):
                    e = np.radians(sgn * (edge + (e1 - edge) * j / ne))
                    d = np.cos(b) * x + np.sin(b) * (np.cos(e) * f + np.sin(e) * u)
                    outer.append(at + d * r * (1 + th * (1 if j else .55))); inner.append(at + d * r)
                    p.append(A((b - np.pi / 2) * r, np.radians((e1 - edge) * j / ne) * r * np.sin(b), 0))
            n, W = len(outer), ne + 1
            fc = []
            for i in range(nb):
                for j in range(ne):
                    a_, b_ = i * W + j, (i + 1) * W + j
                    fc += [(a_, a_ + 1, b_ + 1, b_), (n + a_, n + b_, n + b_ + 1, n + a_ + 1)]
                fc += [(i * W, (i + 1) * W, n + (i + 1) * W, n + i * W), (i * W + ne, n + i * W + ne, n + (i + 1) * W + ne, (i + 1) * W + ne)]
            for j in range(ne):
                fc += [(j, n + j, n + j + 1, j + 1), (nb * W + j, nb * W + j + 1, n + nb * W + j + 1, n + nb * W + j)]
            g = Geo(np.array(outer + inner), fc, sharp=60)
            c = np.array(p + p)
            if (np.cross(g.v[fc[0][1]] - g.v[fc[0][0]], g.v[fc[0][2]] - g.v[fc[0][0]]) @ (g.v[fc[0][0]] - at)) < 0:
                g.f = [q[::-1] for q in g.f]
            g.p0 = c
            return g.use('bone').surface('smooth').paint(PEARL)

        def lidart(t):
            pearl(t)
            coat(t, t.soft(R * .20 - t.y))
            top = (t.wz > at[2]) * t.soft(t.y - R * .27)
            roof(t, t.soft(R * .40 - np.abs(t.wx)) * top)
            if not hood:                                                  # without a back the lid carries its two thin lines and a seam itself
                coat(t, t.soft(R * .05 - np.abs(np.abs(t.wx) - R * .56)) * top)
                seam(t, t.band(t.y, R * .95, .012) * (t.wz > at[2]))
            t.light(.45, t.band(t.y, R * .10, R * .07, .006))
            seam(t, t.band(t.y, R * .20, .010), .5)
        s.add(lid_(lid, 118, R * 1.035, 1, -mood).brush(lidart), 'lid' + name)
        s.add(lid_(low, 118, R * 1.035, -1, 0).brush(lidart), parent)
        if hood:
            def back(t):
                pearl(t)
                k = t.wy - at[1]
                roof(t, t.soft(R * .40 * (1 - k / L * .5) - np.abs(t.wx)) * (t.n[:, 2] > 0))         # the flash behind the brow, two thin lines beside it
                coat(t, t.soft(R * .05 - np.abs(np.abs(t.wx) - R * .56 * (1 - k / L * .5))) * (t.n[:, 2] > 0) * t.soft(L * .62 - k))
                seam(t, t.band(k, L * .24, .013 * LINE[0]))
            L, d = hood, A(0, 1, 0)
            q = [at + d * R * .12 - f * R * .05, at + d * L * .35 + A(0, 0, -.02 * L), at + d * L * .7 + A(0, 0, -.08 * L), at + d * L + A(0, 0, -.16 * L)]
            s.put(tube(q, [(R * 1.12, R * 1.12), (R * 1.02, R * .95), (R * .7, R * .55), (R * .16, R * .1)], 28, 5, up=(0, 0, 1)).use('bone').surface('smooth').paint(PEARL), parent, art=back)
        s._widen(first, at[0], wide)

    def _widen(s, first, x, k):
        for g in s.parts[first:]:
            g.v[:, 0] = x + (g.v[:, 0] - x) * k

    def engine(s, at, r, L=None, d=(0, 1, 0), bone='ship', plume=1., mirror=False, seg=28, nose=False):
        """The yard's one engine: a smooth barrel with an orange collar, a bell of heat-tinted metal, a warm bowl of light. at: the middle of the barrel."""
        L = L or r * 3.2
        at, d = A(*at), unit(d)
        o = at - d * L / 2

        def cowl(t):
            pearl(t)
            k = t.z / L
            coat(t, t.soft((.17 - np.abs(k - .30)) * L))
            seam(t, t.band(t.z, L * .13, .012 * LINE[0])); seam(t, t.band(t.z, L * .47, .012 * LINE[0]))
            w = t.around()
            c = 2 * np.pi * r
            roof(t, t.soft(np.minimum(t.z - L * .50, L * .82 - t.z)) * t.soft((t.n[:, 2] - .45) * r))
            vents(t, np.abs(w) - c * .25, t.z - L * .66, L * .16, 3, max(r * .20, .036))
            if nose:
                coat(t, t.soft(-L * .06 - t.z))
        g = lathe(([(0, -.42 * L), (r * .20, -.30 * L), (r * .50, -.10 * L), (r * .72, .04 * L)] if nose else [(0, 0), (r * .34, .008 * L), (r * .62, .05 * L)]) + [ (r * .86, .16 * L), (r, .36 * L), (r * .99, .6 * L), (r * .9, .84 * L), (r * .82, .93 * L), (r * .6, .95 * L)], seg, 2, 180)
        s.put(g.use('bone').surface('smooth').paint(PEARL).aim(o, d, (0, 0, 1)), bone, mirror, cowl)

        def bell(t):
            k = (t.z - L * .88) / (L * .30)
            t.paint(t.ramp(k, [(0, '#5a6078'), (.25, '#a9acbc'), (.5, '#e6c078'), (.68, '#d8783a'), (.84, '#8a4a94'), (1, '#3a62b0')]))
            for q in (.2, .42):
                seam(t, t.band(k, q, .035), .5)
        z0, z1 = L * .88, L * 1.18
        g = lathe([(r * .70, z0), (r * .74, z0 + .3 * (z1 - z0)), (r * .86, z0 + .7 * (z1 - z0)), (r * .95, z1 - .01), (r * .93, z1), (r * .86, z1 - .012), (r * .70, z0 + .45 * (z1 - z0)), (r * .60, z0 + .25 * (z1 - z0))], seg, 2 if seg > 20 else 1, 70)
        s.put(g.use('metal').surface('smooth').paint(STEEL).aim(o, d, (0, 0, 1)), bone, mirror, bell)
        g = lathe([(r * .72, z0 + .46 * (z1 - z0)), (r * .5, z0 + .40 * (z1 - z0)), (r * .25, z0 + .38 * (z1 - z0)), (0, z0 + .37 * (z1 - z0))], min(seg, 24), 1, 180)
        q = np.hypot(g.v[:, 0], g.v[:, 1]) / (r * .72)
        g.col[:, :3] = np.stack([np.interp(q, (0, .45, .8, 1), [rgb(c)[i] for c in ('#fff0c4', '#ffc566', '#ff8a2c', '#c8461a')]) for i in range(3)], 1)
        s.add(g.use(GLOW).aim(o, d, (0, 0, 1)), bone, mirror=mirror)
        if plume:
            e = o + d * (z0 + .5 * (z1 - z0))
            for side in ((1, -1) if mirror else (1,)):
                q = A(side, 1, 1)
                b = f'fx_jet{len(s.jets)}'
                s.bone(b, e * q, (e + d * .3) * q, bone if side > 0 else _other(bone))
                for w, ln, c0, c1, a0 in ((.62, 3.4, '#ff8a2c', '#ff5a1a', .42), (.40, 2.3, '#ffe0a0', '#ffa040', .8)):
                    z = np.linspace(0, 1, 9)
                    h = lathe([(r * w * (.9 + .35 * np.sin(k * np.pi * .8)) * (1 - k) ** .55, r * ln * plume * k) for k in z[:-1]] + [(0, r * ln * plume)], min(seg, 14), 1, 180)
                    k = np.clip(h.v[:, 2] / (r * ln * plume), 0, 1)
                    h.col[:, :3], h.col[:, 3] = mix(c0, c1, k), a0 * (1 - k) ** 1.3
                    s.add(h.use('fx').aim(e * q, d * q, (0, 0, 1)), b)
                s.jets.append(b)

    def turret(s, name, at, k=1., parent='ship', pitch=1.5):
        """A low dome with a twin gun; its bone turns it. -> the two muzzles."""
        at = A(*at)
        s.bone(name, at, at + A(0, -.4 * k, 0), parent)

        def dome(t):
            roof(t, np.ones(len(t.p), np.float32))
            coat(t, t.soft(t.z - .105 * k))
            for q in (.035, .105):
                seam(t, t.band(t.z, q * k, .012))

        def barrel(t):
            t.paint(t.ramp(t.z / k, [(0, '#5a6078'), (.30, '#a9acbc'), (.44, '#e6c078'), (.50, '#d8783a'), (.56, '#6a4a9c')]))
            for q in (.16, .22, .28):
                seam(t, t.band(t.z, q * k, .014))
        q = [(.20, -.05), (.205, .02), (.18, .09), (.10, .145), (0, .16)]
        s.put(lathe([(a * k, b * k) for a, b in q], 26, 2, 180).use('bone').surface('smooth').paint(PEARL).move(*at), name, art=dome)
        q, out = [(.030, 0), (.048, .02), (.048, .12), (.036, .16), (.034, .46), (.050, .50), (.050, .58), (.030, .585), (.026, .50)], []
        for x in (1, -1):
            o, d = at + A(x * .085, -.10, .065) * k, A(0, -np.cos(np.radians(pitch)), np.sin(np.radians(pitch)))
            s.put(lathe([(a * k, b * k) for a, b in q], 14, 1, 50).use('metal').surface('smooth').paint(STEEL).aim(o, d, (0, 0, 1)), name, art=barrel)
            out.append(o + d * .60 * k)
        return out

    def gun(s, at, k=1., d=(0, -1, 0), bone='ship', mirror=False):
        """One barrel of the yard's gun, short and thick, on its own: half of it stands out of the hull."""
        def art(t):
            t.paint(t.ramp(t.z / k, [(0, '#3a4058'), (.16, '#7c829a'), (.26, '#c9ccd6'), (.36, '#e6c078'), (.42, '#d8783a'), (.48, '#5a4a9c')]))
            seam(t, t.band(t.z, .17 * k, .016 * LINE[0]))
        q = [(.0, 0), (.058, 0), (.060, .16), (.044, .19), (.042, .36), (.060, .39), (.060, .48), (.040, .485), (.030, .38), (0, .37)]
        s.put(lathe([(a * k, b * k) for a, b in q], 16, 1, 50).use('metal').surface('smooth').paint(STEEL).aim(at, d, (0, 0, 1)), bone, mirror, art)

    # ---- effects, all of them soft
    def beam(s, name, at, to, r, parent='ship', c=('#fff4d8', '#ffc070', '#ff8a2c')):
        """A lance of soft light from at to `to`: key it with (thick, long, thick)."""
        at, to = A(*at), A(*to)
        L, d = np.linalg.norm(to - at), unit(to - at)
        s.bone('fx_' + name, at, at + d * .4, parent)
        for w, col, a in ((1., c[2], .20), (.62, c[1], .45), (.28, c[0], .95)):
            z = np.linspace(0, 1, 7)
            g = lathe([(0, 0)] + [(r * w * (.45 + .55 * smoothstep(k, 0, .14)) * (1 - .25 * k), .02 + k * L) for k in z] + [(0, L + r * w * .7)], 12, 1, 180)
            k = np.clip(g.v[:, 2] / L, 0, 1)
            g.paint(col); g.col[:, 3] = a * smoothstep(k, 0, .05) * (1 - .25 * k)
            s.add(g.use('fx').aim(at, d), 'fx_' + name)

    def halo(s, name, at, R, d=(0, -1, 0), parent='root', c='#ffc070', a=.85, w=.10, disc=0.):
        """A flat soft ring of light, looking along d."""
        at, d = A(*at), unit(d)
        s.bone('fx_' + name, at, at + d * .3, parent)
        r = np.array([1 - w * 2.4, 1 - w, 1, 1 + w * .5]) * R
        al = [0, a, a, 0]
        if disc:
            r, al = np.r_[0.02 * R, r], [disc, disc * .5, a, a, 0]
        n = 36
        v = [A(q * np.cos(b), q * np.sin(b), 0) for q in r for b in np.linspace(0, 2 * np.pi, n, endpoint=False)]
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(r) - 1) for j in range(n)]
        g = Geo(v, f, mat='fx', sharp=180).paint(c)
        g.col[:, 3] = np.repeat(al, n)
        s.add(g.aim(at, d, (0, 0, 1)), 'fx_' + name)

    def bubble(s, R, at=None, c='#a8d4ff'):
        """The shield: a calm bubble with five fine rings, clearer behind than in front."""
        at = s.c if at is None else A(*at)
        R = A(*R)
        s.bone('fx_shield', at, at + A(0, -.4, 0), 'root')
        g = ball(1., 36, 18).rot(90)
        y = -g.v[:, 1]
        front = smoothstep(y, -.7, 1)
        g.paint(c); g.col[:, 3] = .05 + .17 * front
        g.v = g.v * R + at
        s.add(g.use('fx'), 'fx_shield')
        for q, w, a in ((.94, .030, .8), (.72, .022, .65), (.40, .018, .5), (.02, .016, .4), (-.45, .014, .25)):
            k = np.sqrt(1 - q * q)
            h = ring(1., .02, 44, 4).rot(90)
            h.v = h.v * A(R[0] * k, w / .02, R[2] * k) + at + A(0, -q * R[1], 0)
            s.add(h.use('fx').paint('#ffe2b4' if q > .9 or q == .40 else '#d6ecff', alpha=a), 'fx_shield')

    # ---- clips
    def fly(s, name, length, keys, jet=None, look=None, lid=None, fxk=None, **kw):
        """clip(), with the engines always burning: jet {frame: strength}; look {frame: (up, side)} of the eye; lid {frame: degrees it closes};
        fxk {effect: {frame: scale}}; an effect grows from nothing and goes back to nothing."""
        K = {f: dict(p) for f, p in keys.items()}
        put = lambda f, b, v: K.setdefault(f, {}).__setitem__(b, v)
        j = {0: 1., length: 1., **(jet or {})}
        for b in s.jets:
            for f, v in j.items():
                put(f, b, dict(scale=(1, v, 1) if np.isscalar(v) else v))
        for n in s.eyes:
            for f, (a, b) in (look or {}).items():
                put(f, 'eye' + n, dict(rot=(a, 0, b if s.wide[n] == 1 else 0)))
            for f, a in (lid or {}).items():
                a *= min(1, s.open[n] / 55) if 0 < a < 30 else 1                 # a narrow eye squints less; from 30 on it is a blink and closes
                put(f, 'lid' + n, dict(rot=(a, 0, 0)))
        for e, t in (fxk or {}).items():
            fr = sorted(t)
            for f in fr:
                put(f, 'fx_' + e, dict(scale=t[f] or HID))
        s.clip(name, length, K, **kw)

    def idle(s, L=96, roll=4., bob=.05, extra=None):
        q = {f: {'ship': dict(rot=(1.2 * np.sin(a + 1), roll * np.sin(a), 1.2 * np.sin(a + 2)), loc=(0, .02 * np.sin(a), bob * np.sin(a + .9) - bob * np.sin(.9)))}
             for f, a in ((int(L * k / 8), 2 * np.pi * k / 8) for k in range(1, 8))}
        q[0] = q[L] = {'ship': dict(rot=(1.2 * np.sin(1), 0, 1.2 * np.sin(2)))}
        base = q[0]['ship']['rot']                                          # so that idle begins exactly in the stance
        for f in q:
            r = q[f]['ship']
            r['rot'] = tuple(a - b for a, b in zip(r['rot'], base))
        for f, p in (extra or {}).items():
            q.setdefault(f, {}).update(p)
        L4 = L // 4
        s.fly('idle', L, q, jet={L4: .82, 2 * L4: 1.08, 3 * L4: .86}, look={0: (0, 0), L4: (0, 0), L4 + 7: (3, 16), 2 * L4: (3, 16), 2 * L4 + 8: (-2, -14), 3 * L4 + 4: (-2, -14), 3 * L4 + 12: (0, 0), L: (0, 0)},
              lid={0: 0, L4 - 2: 0, L4 + 2: 34, L4 + 7: 0, 2 * L4: 0, 2 * L4 + 8: 8, 3 * L4: 8, L: 0}, loop=True)

    def arrive(s, L=62, far=(0, 4.8, 2.7), extra=None, **kw):
        """summon: comes from far, brakes with the nose up, settles on its place."""
        far = A(*far)
        P = lambda k: tuple(far * k)
        s.fly('summon', L, {0: {'ship': dict(loc=P(1), rot=(16, -10, 0), scale=.10), **(extra or {}).get(0, {})},
                            int(L * .30): {'ship': dict(loc=P(.36), rot=(12, 12, 6), scale=.62)},
                            int(L * .52): {'ship': dict(loc=(0, .1, .22), rot=(-20, 5, 2), scale=1.0)},
                            int(L * .66): {'ship': dict(loc=(0, -.10, .02), rot=(-9, -3, -1), scale=1.0)},
                            int(L * .82): {'ship': dict(loc=(0, .03, -.04), rot=(4, 1, 0), scale=1.0)},
                            **{f: p for f, p in (extra or {}).items() if f}},
              jet={0: 1.8, int(L * .30): 1.7, int(L * .46): .25, int(L * .62): .3, int(L * .82): 1.1}, lid={0: 45, int(L * .5): 40, int(L * .7): -8, L: 0}, look={int(L * .7): (0, 0)}, **kw)

    def guard(s, L=60, back=.18, extra=None, look=(0, 0), **kw):
        """defend: draws in, the bubble closes round it and stays calm."""
        x = extra or {}
        s.fly('defend', L, {9: {'ship': dict(loc=(0, back, -.05), rot=(7, 0, 0)), **x.get('mid', {})}, 18: {'ship': dict(loc=(0, back, -.07), rot=(5, 2, 0)), **x.get('full', {})},
                            42: {'ship': dict(loc=(0, back, -.03), rot=(5, -2, 0)), **x.get('full', {})}},
              jet={9: .4, 42: .4}, lid={9: 22, 42: 20, 54: 0}, look={9: look, 42: look},
              fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 41: 1., 48: 0}}, guard=(9, 43), **kw)


def _other(n):
    return n[:-2] + '.R' if n.endswith('.L') else n
