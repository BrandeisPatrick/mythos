"""bird - what every monster of the Bird deck shares: a body along a spine, wings that fold, painted feathers, eyes, legs, flight.

The wing is one large sheet. It is modelled open and flat, along +X, and folds on three bones a side (wing1 arm, wing2 forearm, wing3 hand):
the arm goes down along the flank and draws the sheet together, the hand swings back under the elbow, and the quills in between follow
the hand a little each, as in a real bird. Only the outermost finger feathers are shapes of their own. Everything else is painted:
the painter knows for every pixel on which quill it lies (t.x, whole numbers are the joints) and how far along it (t.y, 0..1).
Clips are written in channels (open, flap, neck, tuck ...), not in bones; flight and planted feet are worked out from them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *  # noqa
from forge import HIDDEN
import forge

SKY, WHITE, DEEP, NAVY = '#4aa3df', '#f4f8fb', '#1f6fb2', '#143a63'
INK = '#0f2238'


# ---------------------------------------------------------------- small tools
def pchip(x, y):
    """A smooth curve through the points that never swings past them."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) == 1:
        return lambda q: np.full(np.shape(q), y[0])
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (a + b) / (a / d[i - 1] + b / d[i])

    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1])
        i = np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2)
        t = (q - x[i]) / h[i]
        return ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])
    return f


def curve(knots):
    """[(at, value), ...] -> a soft function that keeps the slope at its ends."""
    k = np.asarray(knots, float)
    c = spline(k, 10)
    return lambda q: np.interp(q, c[:, 0], c[:, 1])


def S(x, lo, hi):
    return smoothstep(x, lo, hi)


def col(t, stops, v):
    return t.ramp(np.asarray(v, np.float32), stops)


def tiles(u, v, size, long=1.3, point=2.):
    """Rows of round feathers hanging towards lower v -> dict(d: metres inside the rim, below 0 in its shadow; cu, cv: middle of the
    feather; x: -.5..5 across; y: 0 at the root .. 1 at the tip; k: a number for each)."""
    from brush import _hash
    a, b = u / size, v / (size * long * .5)
    k = np.floor(b).astype(np.int32)

    def row(r):
        off = (r % 2) * .5
        c = np.floor(a - off).astype(np.int32)
        return a - off - c - .5, r - b, _hash(c, r, r * 0, 3), (c + .5 + off) * size, (r - 1) * size * long * .5
    f, g = row(k + 2), row(k + 1)
    d = (.5 - (np.abs(f[0]) ** point + np.abs((f[1] - 1) * .5) ** point) ** (1 / point)) * size       # point 2 round, 1.4 a lance
    on = d > 0
    pick = lambda i: np.where(on, f[i], g[i])
    return dict(d=d, on=on, x=pick(0), y=pick(1) / 2, k=pick(2), cu=pick(3), cv=pick(4))


# ---------------------------------------------------------------- the spine: body, neck and head as one skin
class Spine:
    """A line through the bird from the root of the tail to the front of the head, in the plane of symmetry: [(y, z), ...]."""

    def __init__(s, pts, res=10):
        s.c = spline(np.asarray(pts, float), res)
        s.l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s.c, axis=0), axis=1))])
        s.long = s.l[-1]

    def point(s, a):
        return np.array([0, np.interp(a, s.l, s.c[:, 0]), np.interp(a, s.l, s.c[:, 1])])

    def near(s, y, z):
        """The nearest place on the spine to a point -> metres along."""
        return float(s.read(np.array([[0, y, z]]))[0][0])

    def read(s, P):
        """-> metres along, the angle from the back (0) round to the belly (pi, minus on its right), metres from the spine."""
        P = np.asarray(P, np.float32)
        best, at, up = np.full(len(P), 1e9, np.float32), np.zeros(len(P), np.float32), np.zeros(len(P), np.float32)
        for i in range(len(s.c) - 1):
            a, e = s.c[i], s.c[i + 1] - s.c[i]
            n = np.linalg.norm(e)
            q = (P[:, 1] - a[0]) * e[0] + (P[:, 2] - a[1]) * e[1]
            t = np.clip(q / (n * n), 0, 1)
            dy, dz = P[:, 1] - a[0] - t * e[0], P[:, 2] - a[1] - t * e[1]
            d = dy * dy + dz * dz
            k = d < best
            best = np.where(k, d, best)
            at = np.where(k, s.l[i] + t * n, at)
            up = np.where(k, dy * e[1] / n - dz * e[0] / n, up)
        return at, np.arctan2(P[:, 0], up), np.hypot(P[:, 0], np.sqrt(best))


# ---------------------------------------------------------------- sheets of quills: wings, tail, train
class Quills:
    """n quills side by side as one sheet. base(q) -> (x, y), angle(q) in degrees (0 straight back, 90 outwards) and length(q) are
    soft functions of the place q = 0..n; the outline between two quills is cut in by notch(q). Plane: X outwards, Y back, Z up."""

    def __init__(s, n, base, angle, length, thick=.03, notch=.06, camber=.06, arch=0., cols=6, rows=11, keep=None, power=5, asym=0.):
        s.n, s.cols, s.rows, s.arch, s.camber, s.power, s.asym = n, cols, rows, arch, camber, power, asym
        bx, by = curve([(k[0], k[1]) for k in base]), curve([(k[0], k[2]) for k in base])
        s.base = lambda q: np.stack([bx(q), by(q)], -1)
        s.angle, s.len = curve(angle), curve(length)
        s.thick = curve(thick) if not np.isscalar(thick) else (lambda q: np.full(np.shape(q), thick))
        s.notch = curve(notch) if not np.isscalar(notch) else (lambda q: np.full(np.shape(q), notch))
        s.keep = curve(keep) if keep else (lambda q: np.ones(np.shape(q)))     # share of the length the sheet covers (fingers go on)
        q, v = np.linspace(0, n, n * 4 + 1), np.linspace(0, 1, 13)
        Q, V = np.meshgrid(q, v, indexing='ij')
        P = s.at(Q, V)
        s._w = np.linalg.norm(np.gradient(P, q, axis=0), axis=-1).astype(np.float32)
        s.area = 0

    def at(s, q, v):
        q, v = np.asarray(q, float), np.asarray(v, float)
        a, L, b = np.radians(s.angle(q)), s.len(q), s.base(q)
        m = L * v
        z = -s.camber * L * np.maximum(v - .15, 0) ** 1.6 + s.arch * np.sin(np.pi * np.clip(q / s.n, 0, 1))
        return np.stack([b[..., 0] + m * np.sin(a), b[..., 1] + m * np.cos(a), z], -1)

    def width(s, q, v):
        """Metres that one quill is wide at (q, v)."""
        a, b = np.clip(q * 4, 0, s.n * 4 - 1e-3), np.clip(v * 12, 0, 12 - 1e-3)
        i, j = a.astype(int), b.astype(int)
        f, g = a - i, b - j
        w = s._w
        return (w[i, j] * (1 - f) + w[i + 1, j] * f) * (1 - g) + (w[i, j + 1] * (1 - f) + w[i + 1, j + 1] * f) * g

    def _half(s, q, v):
        nose = np.sqrt(np.clip(v / .07, 0, 1) * (2 - np.clip(v / .07, 0, 1)))
        return np.maximum(s.thick(q) * nose * (1 - .86 * S(v, .08, .62)), .0045 * np.minimum(v / .03, 1))

    def _sheet(s, qs, ends, vs, p0q=None, lift=0., wide=None):
        """Rings around each line of constant q, top then underside, stitched together."""
        ring, own, C, R = [], [], len(qs), len(vs)
        for c, (q, e) in enumerate(zip(qs, ends)):
            v = vs * e
            P = s.at(np.full(R, q), v) if wide is None else wide(q, v)
            n = s._half(np.full(R, q if p0q is None else p0q[c]), v)
            n = n * (0 if c in (0, C - 1) else 1) * np.where(vs >= 1, 0, 1)
            top, low = P.copy(), P.copy()
            top[:, 2] += n + lift
            low[:, 2] += -n * .7 + lift
            pq = q if p0q is None else p0q[c]
            ring += [top, low[::-1][1:-1]]
            own += [np.stack([np.full(R, pq), v, np.where((vs > 0) & (vs < 1), 1., 0.)], 1),
                    np.stack([np.full(R, pq), v, np.where((vs > 0) & (vs < 1), -1., 0.)], 1)[::-1][1:-1]]
        k = 2 * R - 2
        v, p = np.concatenate(ring), np.concatenate(own)
        f = [(c * k + j, (c + 1) * k + j, (c + 1) * k + (j + 1) % k, c * k + (j + 1) % k) for c in range(C - 1) for j in range(k)]
        g = Geo(v, f, sharp=180)
        g.p0 = p
        a, b, c_, d = v[f[k * (C // 2) + R // 2][0]], v[f[k * (C // 2) + R // 2][1]], v[f[k * (C // 2) + R // 2][2]], 0
        if np.cross(b - a, c_ - a)[2] < 0:
            g.f = [q[::-1] for q in g.f]
        return g

    def sheet(s, q0=0, q1=None):
        q1 = s.n if q1 is None else q1
        qs = np.linspace(q0, q1, int(round((q1 - q0) * s.cols)) + 1)
        x = np.abs((qs - np.floor(qs + 1e-6)) * 2 - 1 + s.asym * 0)
        ends = s.keep(qs) * (1 - s.notch(qs) * x ** s.power)
        vs = np.concatenate([[0, .012, .035, .08], np.linspace(.15, 1, s.rows)])
        return s._sheet(qs, ends, vs)

    def finger(s, i, wide=.1, start=.3, lift=0., cols=6, rows=12, slim=.62, prof=None):
        """Quill number i as a blade of its own: broad at first, then suddenly slimmer, with a round tip."""
        fs, vs = np.linspace(0, 1, cols + 1), np.concatenate([[0, .02, .06], np.linspace(.14, .9, rows), [.95, .985, 1]])
        q0 = i + .5
        a = math.radians(float(s.angle(q0)))
        side = np.array([math.cos(a), -math.sin(a), 0])
        prof = curve(prof) if prof else curve([(0, .5), (.12, .95), (.4, 1), (.62, slim * 1.1), (.85, slim), (1, slim * .8)])
        L = float(s.len(q0))

        def wide_(f, v):
            u = (v - start) / (1 - start)
            w = wide * prof(u)
            r = np.clip((1 - u) * (1 - start) * L / (wide * .55), 0, 1)
            w = w * np.sqrt(np.maximum(r * (2 - r), 0))
            return s.at(np.full(len(v), q0), v) + side * ((f - .5) * w)[:, None]
        g = s._sheet(fs, [1.] * len(fs), start + vs * (1 - start), p0q=i + .02 + fs * .96, lift=lift, wide=wide_)
        k = np.abs(g.p0[:, 1] - start) < 1e-6
        g.v[k, 2] -= .0
        return g


def plan(n, nw, arm, hand, chord, tip, last=74, first=-4, mid=None, sweep=.0, wrist=12, end=.9):
    """The outline of a wing: nw quills on the arm (length arm), the rest on the hand; chord and tip: how long the quills are at the
    body and at the longest finger; last: the angle of the outermost quill; end: its share of the longest. -> base, angle, length"""
    h = n - nw
    base = [(0, -.05 * arm, .03 * arm), (nw / 2, .47 * arm, .07 * arm), (nw, arm, -.07 * arm + sweep), (nw + h / 2, arm + hand * .55, -.13 * arm + sweep), (n, arm + hand, -.20 * arm + sweep * 1.4)]
    angle = [(0, first), (nw * .6, first * .3 + wrist * .4), (nw, wrist), (nw + h * .5, mid or (wrist + last) * .47), (n, last)]
    length = [(0, chord * .8), (nw * .5, chord), (nw, chord * .6 + (chord * .5 + tip * .5) * .45), (nw + h * .5, chord * .15 + tip * .83), (n - 1.2, tip), (n, tip * end)]
    return base, angle, length


def weigh(g, q, names, joints):
    """Skin by the number of the quill: joints = [(q where the next bone begins, q where it has taken over), ...]."""
    up = [np.ones(len(q))] + [S(q, a, b) if b > a else (q > a) * 1. for a, b in joints] + [np.zeros(len(q))]
    W = np.clip(np.stack([up[i] - up[i + 1] for i in range(len(names))]), 0, 1)
    g.w = ('own', list(names), W / np.maximum(W.sum(0), 1e-9))
    return g


# ---------------------------------------------------------------- painters
def quill_paint(w, top, under=None, tip=None, rows=None, sign=None, bars=None, over=None, size=.09, shaft='#dcefff', edge='#e8f4fc',
                line=INK, depth=1., barbs=1., shaft_at=.6):
    """A painter for a sheet of quills.
    top / under: colours along the quill [(0 at the root .. 1 at the tip, colour)]; tip: (colour, from) of the outer end.
    rows: the coverts from the longest to the shortest: dict(end=share of the quill length covered (number or curve over q), per=feathers for
    each quill, c=[colours along the row]); in front of the last row lie small round feathers of `size`, painted with c of the last row.
    sign: (q in the middle, how many quills wide, row number) of the family's white band with three blue bars.
    bars(t, q, v, m, top): own marks on the quills, before the coverts are laid on. over: the same after everything."""
    rows = rows or []
    ends = [curve(r['end']) if not np.isscalar(r['end']) else (lambda q, e=r['end']: np.full(np.shape(q), e)) for r in rows]

    def feather(t, q, m, end, f, mq, face, body, lit, sh=1.):
        """One row of feathers with round ends at m = end; f runs 0..1 across each, mq is its width in metres."""
        x = f * 2 - 1
        d = end - np.minimum(mq * .55, end * .5) * np.abs(x) ** 2.6 - m          # metres inside the end
        on = t.soft(d, .002)
        t.shade(.62 * sh, (1 - S(-d, 0, .035)) * (1 - on) * face, NAVY)          # it throws a shadow on the row behind
        k = on * face
        t.paint(body, k)
        t.shade(.34 * sh, S(np.abs(x), .55, 1) * k, NAVY)
        t.light(lit, S(1 - np.abs(x), .2, .9) * S(m / np.maximum(end, 1e-3), .3, .95) * k, '#eaf6ff')
        t.paint(edge, t.soft(.008 - np.abs(d - .009), .002) * k * .65)
        t.paint(shaft, t.soft(.0035 - np.abs(x) * mq / 2, .002) * k * .5)
        t.raise_(.004 * depth, k * (1 - .5 * x * x))
        return k

    def fn(t):
        q, v, up = np.clip(t.x, 0, w.n - 1e-3), np.clip(t.y, 0, 1), t.z > 0
        L, mq = w.len(q).astype(np.float32), w.width(q, v).astype(np.float32)
        m, f = v * L, q % 1
        T, U = up.astype(np.float32), 1 - up.astype(np.float32)
        t.paint(col(t, top, v))
        t.paint(col(t, under or top, v), U)
        # the quills: a narrow light vane outside the shaft, a broad darker one inside that dives under the neighbour
        x = f - shaft_at
        t.shade(.30, S(-x, .15, .62), NAVY).light(.16, S(x, .0, .14) * (1 - S(f, .86, 1)), '#eaf6ff')
        if tip:
            t.paint(tip[0], S(v, tip[1], min(tip[1] + .22, 1)))
        if bars:
            bars(t, q, v, m, T)
        c = m - np.abs(x) * mq * 1.5                                                             # barbs run out and back from the shaft
        st = np.abs((c / .05) % 1 - .5) * 2
        t.shade(.13 * barbs, S(st, .45, .9), NAVY).raise_(-.0012 * barbs, S(st, .45, .9))
        gap = np.minimum(f, 1 - f) * mq
        t.shade(.75, t.soft(.0055 - gap, .003) * S(v, .1, .25), line).raise_(-.004 * depth, t.soft(.007 - gap, .005))
        t.paint(edge, t.soft(.0045 - np.abs((1 - f) * mq - .0125), .002) * .5 * S(v, .2, .4))
        t.paint(shaft, t.soft((.006 * (1.15 - .7 * v)) - np.abs(x) * mq, .002) * .8).raise_(.0035 * depth, t.soft(.007 - np.abs(x) * mq, .005))
        # the coverts, row by row towards the front, on both sides (paler and quieter below)
        for i, (r, e) in enumerate(zip(rows, ends)):
            per = r.get('per', 1)
            g = q * per + .5 * (i % 2 == 0)
            end = e(q).astype(np.float32) * L
            face = r.get('on')
            face = np.ones(len(q), np.float32) if face is None else face(q).astype(np.float32)
            body = col(t, r['c'], m / np.maximum(end, 1e-3))
            if under:
                body = np.where(up[:, None], body, col(t, r.get('u', under), np.full(len(q), .1 + .25 * i)))
            k = feather(t, q, m, end, g % 1, mq / per, face, body, .22, .8)
            if sign and sign[2] == i:
                mid, half = sign[0], sign[1] / 2
                e2 = (ends[i + 1](q) if i + 1 < len(rows) else end / L * .3).astype(np.float32) * L
                inside = t.soft((half - np.abs(q - mid)) * mq, .003) * k * T
                t.paint(WHITE, inside)
                t.shade(.16, S(np.abs(g % 1 * 2 - 1), .5, 1) * inside, SKY)
                far = (m - e2) / np.maximum(end - e2, 1e-3)                    # 0 at the row in front .. 1 at the free end
                for j in (-1, 0, 1):
                    a = (np.abs(q - mid - j * half * .56) - half * .15) * mq
                    bar = t.soft(-np.maximum(a, (np.abs(far - .44) - .3) * (end - e2)), .003) * inside
                    t.paint(DEEP, bar).raise_(.003, bar)
        if rows:                                                                              # small round feathers over the arm
            r, e = rows[-1], ends[-1](q).astype(np.float32) * L * .74
            g = tiles(np.cumsum(np.zeros(1)) + q * float(np.median(w._w[:, 1])), -m, size, 1.25)
            on = t.soft(e - m, .004)
            c0 = col(t, r['c'], .15 + .5 * g['k'])
            if under:
                c0 = np.where(up[:, None], c0, col(t, r.get('u', under), np.full(len(q), .8)))
            t.paint(c0, on)
            t.shade(.42, on * (1 - S(np.where(g['on'], 1, -g['d']), 0, .02)), NAVY)
            t.light(.2, on * S(g['y'], .55, 1), '#eaf6ff').raise_(.003 * depth, on * g['y'])
        t.light(.22, (1 - S(m, .0, .07)) * T, '#eaf6ff')                                      # the light on the leading edge
        if over:
            over(t, q, v, m, T)
    return fn


def coat(spine, back, belly, line, size=.09, show=None, after=None, depth=1., long=1.35, jag=1., point=2., group=0.):
    """The painter of a body. back, belly: colours along the spine [(metres, colour)]; line(s): how many degrees from the middle of the
    back the belly begins; the border runs from feather to feather. show(s, a): 0..1 where single feathers may be seen (the rest stays
    quiet). after(t, s, a, g): own patterns on top; a = degrees from the back 0..180, g = the feathers (see tiles)."""
    def fn(t):
        s, phi, r = spine.read(t.w)
        a = np.degrees(np.abs(phi))
        R = float(np.percentile(r, 70))
        n = max(6, round(2 * np.pi * R / size))
        g = tiles(phi / (2 * np.pi) * n * size, s, size, long, point)
        ca, cs = np.degrees(np.abs((g['cu'] / (n * size) * 2 * np.pi + np.pi) % (2 * np.pi) - np.pi)), g['cv']
        vis = np.clip(show(s, a) if show else np.full(len(s), .5), 0, 1).astype(np.float32)
        if group:                                                              # feathers show in groups, the rest stays calm
            vis = vis * (1 - group * S(t.noise(.55, 11, 1), -.1, .35))
        edge_ = line(s) if callable(line) else np.full(len(s), line)
        aa, bb = a * (1 - .8 * jag) + ca * .8 * jag, None
        b = S(aa - edge_, -5, 5)
        t.paint(col(t, back, s * .6 + cs * .4))
        t.paint(col(t, belly, s * .6 + cs * .4), b)
        t.shade(.42, t.hollow, NAVY)
        t.shade(.22, S(a, 60, 110) * (1 - b), NAVY).light(.16, (1 - S(a, 10, 60)) * (1 - b), '#dff1ff')       # light falls on the back
        t.shade(.26, S(a, 150, 180) * S(-t.n[:, 2], .1, .8) * b, SKY)
        rim = (1 - S(np.where(g['on'], 1, -g['d']), 0, size * .16))
        t.shade(.5, rim * vis * (1 - .55 * b), NAVY)
        t.light(.3, S(g['y'], .62, 1) * vis * (1 - .5 * b), '#f2faff')
        t.shade(.12, g['k'] * vis, NAVY)
        t.raise_(.005 * depth, g['y'] * vis)
        if after:
            after(t, s, a, g)
    return fn


def eye_paint(iris, axis, pupil=.42, ring=SKY, wide=.78, rim=INK, lid=None):
    """Pupil, iris with fine rays, a dark rim, the family's sky-blue ring of bare skin, and a painted spark of light."""
    ax = np.asarray(axis, float) / np.linalg.norm(axis)

    def fn(t):
        p = np.stack([t.x, t.y, t.z], 1)
        p = p / np.maximum(np.linalg.norm(p, axis=1, keepdims=True), 1e-9)
        a = np.arccos(np.clip(p @ ax, -1, 1)) / (np.pi / 2)                    # 0 in the middle, 1 at the edge
        e = lambda x: S(x, -.03, .03).astype(np.float32)
        t.paint(ring)
        t.paint(rim, e(wide + .12 - a))
        t.paint(col(t, [(pupil, iris[0]), (wide, iris[1])], a), e(wide - a))
        t.paint('#0a0f18', e(pupil - a))
        up = np.array([0, 0, 1.]) - ax * ax[2]
        up /= np.linalg.norm(up)
        front = np.array([0, -1., 0]) - ax * -ax[1]
        front -= up * (front @ up)
        front /= max(np.linalg.norm(front), 1e-6)
        d = np.hypot(p @ front - .24, p @ up - .30)
        t.paint('#ffffff', e((.15 - d) * 1.4))
        d = np.hypot(p @ front + .26, p @ up + .26)
        t.paint('#cfe8ff', e((.07 - d) * 1.4) * .8)
        if lid:                                                                # (colour, height, slope): a lid that falls towards the beak: a stern look
            inner = -np.sign(ax[0] or 1) * np.array([1., 0, 0])
            k = p @ up - lid[1] + lid[2] * (p @ inner)
            t.paint(lid[0], e(k)).paint(rim, e(.05 - np.abs(k)))
    return fn


def horn_paint(stops, claw=None, gape=None, after=None, axis='z'):
    """Glossy horn along the part's own length: colours, growth lines at the root, light on the ridge."""
    def fn(t):
        v = getattr(t, axis)
        t.paint(col(t, stops, v))
        t.shade(.25, S(-t.y, -.0, .06), NAVY).light(.35, S(t.n[:, 2], .55, .95), '#ffffff')
        if after:
            after(t, v)
    return fn


def leg_paint(c, dark, size=.06, claw_from=None, claw='#1b2430', front=True):
    """Scutes: broad plates down the front, small net-like scales behind; the claw is the end of the same tube, in black horn."""
    def fn(t):
        t.paint(c).shade(.35, t.hollow, NAVY)
        k = (t.z / size) % 1
        plate = S(t.n[:, 2] if not front else -t.n[:, 1], -.1, .25).astype(np.float32)
        cell, rim, tone = t.cells(size * .62, 4)
        t.shade(.4, (1 - S(rim, .04, .2)) * (1 - plate), dark)
        t.light(.3, S(k, .2, .85) * plate, '#ffffff').shade(.75, (1 - S(np.minimum(k, 1 - k) * size, .002, .008)) * plate, dark)
        t.raise_(.004, np.sqrt(np.clip(1 - (2 * k - 1) ** 2, 0, 1)) * plate)
        if claw_from is not None:
            h = t.soft(t.z - claw_from, .003)
            t.paint(claw, h).light(.35, h * S(t.n[:, 2], .3, .9), '#cfe0f0').shade(.6, t.band(t.z, claw_from, .02, .004), dark)
    return fn


# ---------------------------------------------------------------- the bird itself
def _m(x=0, y=0, z=0):
    return Euler([math.radians(float(a)) for a in (x, y, z)], 'XYZ').to_quaternion()


def _raised(fn, by):
    def go(t):
        t.w = t.w + np.array([0, 0, by], np.float32)
        t.wx, t.wy, t.wz = t.w.T
        fn(t)
    return go


REST = dict(x=0, y=0, z=0, pitch=0, yaw=0, roll=0, chest=0, chesty=0, chestr=0, neck=0, necky=0, neckr=0, head=0, heady=0, headr=0, jaw=0, tail=0, taily=0, fan=1, open=0, flap=0,
            sweep=0, twist=0, cup=0, tuck=0, toes=0, air=0, fx=0, fy=0, fz=0, frot=0, hug=0)


class Bird(Monster):
    """Channels of a pose (all 0 = the ready stance), for `act`:
    x y z, pitch yaw roll: the body; chest neck head (+ forward/down), ...y turns to its left, ...r tilts; jaw; tail (+ down) taily fan;
    open 0 folded .. 1 spread, flap degrees up, sweep degrees back, twist (+ = feathers hang down, the wing stands up like a cape),
    cup the hand bends down, hug: both wings close in front as a shield; tuck 0..1 legs drawn up; toes curl; air 1 = the feet travel
    with the body; fx fy fz moves the foot, frot tips it (- = claws forward and up). Wing and foot channels take .L or .R."""

    settle = False # True: zeros at the start and the end of a channel mean the ready stance (for birds that stand with open wings)
    fine = True    # False: fewer triangles in the feet
    headsize = 1.  # the head with beak, eyes and comb, larger than modelled
    sink = 0.      # metres that the finished bird is lowered: a body modelled at an easy height on legs that turn out shorter

    def finish(s, **kw):
        if s.sink:
            dn = np.array([0, 0, s.sink])
            for n, (h, t, p) in s.bones.items():
                if n != 'root' and not (n.startswith('fx') and p == 'root'):
                    s.bones[n] = (h - dn, t - dn, p)
            low = {n for n in s.bones if n != 'root' and not (n.startswith('fx') and s.bones[n][2] == 'root')}
            for g in s.parts:
                if set(g.w[1]) <= low:
                    g.v = g.v - dn
                    if g.art:
                        g.art = _raised(g.art, s.sink)
        Monster.finish(s, **kw)

    def rig(s, spine, joints, tail, wing, leg, jaw=None, size=1.):
        """joints: [(bone, metres along the spine where it begins)], hips first; tail: points; wing: S, E, W, H; leg: hip, heel, ankle."""
        s.spine, s.joints, s.size = spine, joints, size
        s.bone('root', (0, 0, 0), (0, 0, .25 * size))
        up = 'root'
        for i, (n, a) in enumerate(joints):
            b = joints[i + 1][1] if i + 1 < len(joints) else spine.long
            s.bone(n, spine.point(a), spine.point(b), up)
            up = n
        s.necks = [n for n, _ in joints if n.startswith('neck')]
        if jaw:
            s.bone('jaw', *jaw, 'head')
        s.tails = s.chain('tail', tail, 'hips')
        s.wing = [np.asarray(p, float) for p in wing]
        up = 'chest'
        for i in range(3):
            up = s.bone(f'wing{i + 1}.L', wing[i], wing[i + 1], up)
        hip, heel, foot = (np.asarray(p, float) for p in leg)
        s.legs = hip, heel, foot
        s.bone('leg1.L', hip, heel, 'hips')
        s.bone('leg2.L', heel, foot, 'leg1.L')
        s.bone('foot.L', foot, foot + (0, -.12 * size, 0), 'leg2.L')
        s.bone('toes.L', foot + (0, -.02 * size, 0), foot + (0, -.2 * size, 0), 'foot.L')
        s.bone('back.L', foot + (0, .02 * size, 0), foot + (0, .14 * size, 0), 'foot.L')
        s.mirror_bones()
        s.fold = dict(R1=(8, -30, 55), R2=(0, 0, 32), R3=78, scale=.55)    # R1: turn, dip of the tail end, roll | R2 | hand
        s.ready, s.tuckway = {}, (0, .25, .3)
        s.lag = 2.2

    def _weights(s, g):
        if g.w[0] == 'own':
            return {n: w for n, w in zip(g.w[1], g.w[2])}
        return Monster._weights(s, g)

    def along(s, g, blend=.12, extra=None):
        """Skin a part of the trunk by its place on the spine: every bone rules its own stretch."""
        a = s.spine.read(g.v)[0]
        up = [np.ones(len(a))] + [S(a, q - blend, q + blend) for _, q in s.joints[1:]] + [np.zeros(len(a))]
        W = np.clip(np.stack([up[i] - up[i + 1] for i in range(len(s.joints))]), 0, 1)
        g.w = ('own', [n for n, _ in s.joints], W / np.maximum(W.sum(0), 1e-9))
        return g

    def feet(s, toe=.3, r=.04, spread=(-34, 0, 34), back=.55, claw=.32, leg=(.055, .045), paint='#ff8a3c', dark='#8a3a12', horn='#1b2430', scute=.06,
             legcol=None, big=None, talon=False):
        """Shin and foot: one tube, three toes in front and one behind, each with its claw as the end of the same tube.
        talon: long hooked claws, for the storm condor and the king (the others keep their feet as they are)."""
        hip, heel, foot = s.legs
        top = heel + (heel - foot) * .02
        g = tube([heel + (0, 0, leg[0] * .2), heel * .7 + foot * .3, heel * .25 + foot * .75, foot * (1, 1, 0) + (0, 0, s.sink + r * 1.5)],
                 [leg[0] * 1.25, leg[1], leg[1], leg[1] * 1.25], 14, 5, sharp=180).use('bone').surface('smooth')
        s.add(g.brush(leg_paint(legcol or paint, dark, scute)), 'leg2.L', mirror=True)
        s.add(ball((r * 1.5, r * 1.6, r * 1.05), 14, 8).move(*(foot * (1, 1, 0) + (0, 0, s.sink + r * 1.02))).use('bone').surface('smooth').brush(leg_paint(paint, dark, 9)), 'foot.L', mirror=True)
        for i, a in enumerate((*spread, 180) if back else spread):              # back=0: three toes, as on the great runners
            L = toe * (back if a == 180 else 1.12 if a == 0 else 1.)
            c = claw * toe * ((big or {}).get(i, 1.))
            z = r * .85
            q = tube([(0, 0, z), (0, -L * .5, z * 1.25), (0, -L, z), (0, -L - c * (.48 if talon else .55), z * (1.75 if talon else 1.25)), (0, -L - c, z * .1)],
                     [r * .95, r * .85, r * .86, r * (.62 if talon else .55), 0], 12 if s.fine else 9, 6 if s.fine else 4, sharp=180).use('bone').surface('smooth')
            n = np.linalg.norm(np.diff(spline([(0, z), (L * .5, z * 1.25), (L, z)], 6), axis=0), axis=1).sum()
            q.rot(0, 0, a).move(foot[0], foot[1] + (r * .3 if a == 180 else 0), s.sink)
            s.add(q.brush(leg_paint(paint, dark, scute * .8, n + r * .12, horn, front=False)), 'back.L' if a == 180 else 'toes.L', mirror=True)

    def wings(s, w, elbow, wrist, paint, fingers=()):
        """Puts the wing on: w is modelled from the shoulder. elbow, wrist: the numbers of the quills that stand there.
        fingers: [(number, dict of Quills.finger)]. The quills beyond the wrist follow the hand little by little: that closes the fan."""
        nw = wrist
        for g in [w.sheet()] + [w.finger(i, **kw) for i, kw in fingers]:
            g.use('hair').surface('smooth').brush(paint)
            q = g.p0[:, 0].copy()
            if np.ptp(q) < 1:
                q[:] = q.mean()
            g.v += s.wing[0]
            up2 = S(q, elbow - 1.3, elbow + 1.3)
            h = w.n - nw
            hand = pchip([nw - .6, nw + h / 3, nw + h * .67, w.n], [0, .39, .70, 1])(q) * (q > nw - .6)     # each quill turns a little more than the last: no fold in the sheet
            g.w = ('own', ['wing1.L', 'wing2.L', 'wing3.L'], np.stack([1 - up2, up2 * (1 - hand), up2 * hand]))
            s.add(g, mirror=True)

    def trunk(s, parts, paint, voxel=.022, tris=9000, blend=.1, smooth=6):
        """Melts the tubes of body, neck and head into one skin that bends along the spine."""
        g = fuse(parts, voxel=voxel, smooth=smooth, tris=tris).use('hair').surface('smooth').brush(paint)
        g.sharp = 180
        return s.add(s.along(g, blend))

    def eyes(s, at, r, axis, paint, bone='head', flat=.8):
        ax = Vector(axis).normalized()
        g = ball(r, 22, 14).use('gem').surface('smooth')
        g.v = g.v - np.outer(g.v @ np.array(ax), np.array(ax)) * (1 - flat)
        s.add(g.move(*at).brush(paint), bone, mirror=True)

    # ---- posing
    def pose_of(s, c):
        """Channel values -> bones for forge's clip()."""
        out = {}
        g = lambda k, side='': c.get(k + side, c.get(k, 0)) if side else c[k]
        put = lambda n, q, loc=None, sc=None: out.__setitem__(n, dict(rot=tuple(math.degrees(a) for a in q.to_euler('XYZ')), **({'loc': tuple(loc)} if loc is not None else {}), **({'scale': sc} if sc is not None else {})))
        H = _m(c['pitch'], c['roll'], c['yaw'])
        loc = Vector((c['x'], c['y'], c['z']))
        put('hips', H, loc)
        put('chest', _m(c['chest'], c['chestr'], c['chesty']))
        n = max(len(s.necks), 1)
        for i, b in enumerate(s.necks):
            k = c['_lag'](f'neck', i) if '_lag' in c else (c['neck'], c['neckr'], c['necky'])
            put(b, _m(*(q / n for q in k)))
        put('head', _m(c['head'], c['headr'], c['heady']), sc=s.headsize if s.headsize != 1 else None)
        if 'jaw' in s.bones:
            put('jaw', _m(c['jaw']))
        n = len(s.tails)
        for i, b in enumerate(s.tails):
            k = c['_lag']('tail', i) if '_lag' in c else (c['tail'], 0, c['taily'])
            put(b, _m(-k[0] / n, 0, k[2] / n), sc=(c['fan'], 1, 1) if i == 0 else None)
        for sd, sg in (('.L', 1), ('.R', -1)):
            wing = [c['_wing'](sd, i) if '_wing' in c else {k: g(k, sd) for k in ('open', 'flap', 'sweep', 'twist', 'cup', 'hug')} for i in range(3)]
            F, (y1, p1, r1) = s.fold, s.fold['R1']
            R = []
            w = wing[0]
            o = [S(w['open'] * 1.25, 0, 1), S(wing[1]['open'] * 1.15 - .05, 0, 1), S(wing[2]['open'] * 1.2 - .2, 0, 1)]
            fold = [_m(p1) @ _m(0, 0, y1) @ _m(0, r1), _m(0, F['R2'][2], F['R2'][0]), _m(F.get('tip', 0), 0, F['R3'])]
            op = [_m(0, 0, w['sweep']) @ _m(0, -w['flap']) @ _m(-w['twist']), _m(0, -wing[1]['flap'] * .35, -w['sweep'] * .6), _m(0, -wing[2]['flap'] * .5 + wing[2]['cup'], wing[2]['sweep'] * 1.1)]
            hug = [_m(0, 0, -78) @ _m(0, 12) @ _m(-74), _m(0, 0, -34), _m(0, 0, -20)]
            for i in range(3):
                q = fold[i].slerp(op[i], float(o[i]))
                h = float(S(wing[i]['hug'], 0, 1))
                if h > 0:
                    q = q.slerp(s.shield[i] if hasattr(s, 'shield') else hug[i], h)
                R.append(q)
            k = F['scale'] + (1 - F['scale']) * float(max(o[0], S(w['hug'], 0, 1)))
            for i, q in enumerate(R):
                x, y, z = (math.degrees(a) for a in q.to_euler('XYZ'))
                out[f'wing{i + 1}{sd}'] = dict(rot=(x, sg * y, sg * z), **({'scale': (1, k, 1), 'loc': tuple(np.array(F.get('loc', (0, 0, 0))) * (sg, 1, 1) * (1 - max(float(o[0]), float(S(w['hug'], 0, 1)))))} if i == 0 else {}))
            # the leg: the foot stands where it stands, or travels with the body; hip and heel follow
            m = np.array([sg, 1, 1.])
            hip, heel, foot = (Vector(p * m) for p in s.legs)
            pel = Vector(s.bones['hips'][0])
            body = lambda p: H @ (p - pel) + pel + loc
            P = body(hip)
            air, tk = float(g('air', sd)), float(g('tuck', sd))
            tw = Vector(np.array(s.tuckway) * m) * tk
            stay = foot + Vector((sg * g('fx', sd), g('fy', sd), g('fz', sd)))
            E = stay.lerp(body(stay), air) + (H @ tw if air > .5 else tw)
            a, b = (heel - hip).length, (foot - heel).length
            d = E - P
            D = min(max(d.length, abs(a - b) + 1e-3), (a + b) * .9995)
            u = d.normalized()
            pole = H @ ((heel - hip) - (foot - hip) * ((heel - hip).dot(foot - hip) / (foot - hip).length_squared))
            pole = pole - u * pole.dot(u)
            pole = pole.normalized() if pole.length > 1e-4 else Vector((0, 1, 0))
            xx = (a * a + D * D - b * b) / (2 * D)
            K = P + u * xx + pole * math.sqrt(max(a * a - xx * xx, 0))
            E = P + u * D
            D1 = (H @ (heel - hip)).rotation_difference(K - P) @ H
            D2 = (D1 @ (foot - heel)).rotation_difference(E - K) @ D1
            Df = Quaternion().slerp(H, air) @ _m(g('frot', sd))
            for nm, q in ((f'leg1{sd}', H.inverted() @ D1), (f'leg2{sd}', D1.inverted() @ D2), (f'foot{sd}', D2.inverted() @ Df)):
                put(nm, q)
            cl = float(g('toes', sd))
            put(f'toes{sd}', _m(cl))
            put(f'back{sd}', _m(-cl))
        return out

    def act(s, name, length, keys, fx=(), loop=False, wave=None, step=2, bones=None, **events):
        """keys: {channel: {frame: value}}, None = the value of the ready stance. A channel starts and ends in the ready stance unless it says otherwise.
        wave: {channel: (amplitude, cycles, phase)} for breathing. bones: fn(frame) -> more poses, for parts of one bird only."""
        rest = {**REST, **s.ready}
        tr = {}
        for k, v in keys.items():
            b = k.split('.')[0]
            if b not in REST:
                raise KeyError(f'unknown channel {k}')
            for t in [k] + ([k + sd for sd in ('.L', '.R') if k + sd in s.ready and k + sd not in keys] if '.' not in k else []):
                r = s.ready.get(t, s.ready.get(b, REST[b]))                    # each wing or foot starts and ends in its own ready pose
                w = dict(v)
                if s.settle and r != REST[b]:                                  # a rest value at the ends means the ready pose
                    for fr in (sorted(w), sorted(w, reverse=True)):
                        for f in fr:
                            if w[f] is not None and w[f] != REST[b]:
                                break
                            w[f] = None
                w = {0: r, length: r, **{f: r if x is None else x for f, x in w.items()}}
                fr = sorted(w)
                tr[t] = pchip(fr, [w[f] for f in fr])

        def value(k, f):
            f = float(np.clip(f, 0, length)) if not loop else f
            b = k.split('.')[0]
            x = float(tr[k](f)) if k in tr else float(tr[b](f)) if b in tr else rest.get(k, rest[b])
            if wave and (k in wave or b in wave):
                a, n, p = wave.get(k) or wave[b]
                x += a * math.sin(2 * math.pi * (n * f / length + p)) * (1 if loop else math.sin(math.pi * np.clip(f / length, 0, 1)))
            return x
        out = {}
        for f in sorted(set(range(0, length + 1, step)) | {length}):
            c = {k: value(k, f) for k in REST}
            for k in ('open', 'flap', 'sweep', 'twist', 'cup', 'hug', 'tuck', 'toes', 'air', 'fx', 'fy', 'fz', 'frot'):
                for sd in ('.L', '.R'):
                    c[k + sd] = value(k + sd, f)
            c['_lag'] = lambda part, i, f=f: (value(part, f - 1.5 * i), value(part + 'r', f - 1.5 * i) if part == 'neck' else 0, value(part + 'y', f - 1.5 * i))
            c['_wing'] = lambda sd, i, f=f: {k: value(k + sd, f - s.lag * i) for k in ('open', 'flap', 'sweep', 'twist', 'cup', 'hug')}
            out[f] = s.pose_of(c)
            if bones:
                out[f].update(bones(f))
        s.clip(name, length, out, fx=fx, loop=loop, **events)


# ---------------------------------------------------------------- calm effects of the family
def gust(r0, r1, a0, a1, c=SKY, alpha=.75, seg=30):
    """A soft crescent of air."""
    g = arc(r0, r1, a0, a1, seg)
    g.col[:, :3] = rgb(c)
    g.col[:, 3] *= alpha
    return g


def ripple(r, wide=.12, c=WHITE, alpha=.7, seg=48):
    """A flat ring on the ground that fades to both sides."""
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    v, f, cl = [], [], []
    for q, al in ((r - wide, 0), (r, alpha), (r + wide * .6, 0)):
        for t in a:
            v.append((q * math.cos(t), q * math.sin(t), .02))
            cl.append((*rgb(c), al))
    for j in range(2):
        for i in range(seg):
            k = (i + 1) % seg
            f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    return Geo(np.array(v), f, np.array(cl), mat='fx')


def plume(long=.3, wide=.09, c=SKY, tip=WHITE, alpha=.95):
    """A loose feather."""
    g = leaf(long, wide, .006, .004, .55, .12, 8).use('fx')
    g.grad(c, tip, 'z', a0=alpha, a1=alpha)
    return g


def drops(n, seed, spread, size=.05, c='#bfe6ff'):
    """A crown of water drops around the origin."""
    rs, out = np.random.RandomState(seed), None
    for i in range(n):
        a, r = 2 * np.pi * (i + rs.rand() * .6) / n, spread * rs.uniform(.6, 1.1)
        h = rs.uniform(.25, 1) * spread
        k = size * rs.uniform(.6, 1.3)
        g = tube([(0, 0, -k * 1.8), (0, 0, -k * .5), (0, 0, k * .5)], [0, k * .7, k * .62], 8, 3).aim((r * math.cos(a), r * math.sin(a), h), (math.cos(a) * .6, math.sin(a) * .6, 1))
        g.paint(c, alpha=.85).use('fx')
        out = g if out is None else out + g
    return out


def fly(bone, frames, y=None, z=None, x=None, grow=None):
    """An effect that travels: -> fn(frame) for act(bones=...). frames = (start, end); y, z, x: {frame: metres}; grow: {frame: size}."""
    c = {k: pchip(list(v), list(v.values())) if v else (lambda f: 0.) for k, v in (('x', x), ('y', y), ('z', z))}
    g = pchip(list(grow), list(grow.values()))
    return lambda f: {bone: dict(loc=tuple(float(c[k](f)) for k in 'xyz'), scale=max(float(g(f)), HIDDEN) if frames[0] < f < frames[1] else HIDDEN)}


def together(*fns):
    def go(f):
        out = {}
        for fn in fns:
            out.update(fn(f))
        return out
    return go


# ---- the sky each bird carries on its back
class _Mirror:
    """While it lasts, both wings are read as the left one, so that a picture laid on from the top lands on each."""

    def __init__(s, t):
        s.t, s.w = t, t.w

    def __enter__(s):
        s.t.w = s.w * np.array([0, 1, 1], np.float32) + np.abs(s.w[:, :1]) * np.array([1, 0, 0], np.float32)
        return s.t

    def __exit__(s, *_):
        s.t.w = s.w


def cloud(t, x, y, lumps, soft=.012):
    """A heap of round lumps [(x, y, radius), ...] -> (mask, 0 at its foot .. 1 at the lit upper rim of each lump)."""
    m, lit = np.zeros(len(x), np.float32), np.zeros(len(x), np.float32)
    for a, b, r in lumps:
        d = r - np.hypot(x - a, y - b)
        k = t.soft(d, soft)
        lit = lit * (1 - k) + np.clip(.5 + (b - y) / r * .5, 0, 1).astype(np.float32) * k
        m = np.maximum(m, k)
    return m, lit


def stars(t, x, y, every=.2, seed=2, big=.022):
    """A few stars of very different size."""
    m, k = t.spots(every, big, seed, on=(x, y, x * 0), soft=.004, vary=.85)
    return m * (k > .45), k


# ---------------------------------------------------------------- the armour of the deck: beaten storm steel with a rolled gold rim
GOLD, STEEL, STORM = '#e8c25a', ('#1a2c46', '#5d80a4', '#dcecf8'), ('#0c1626', '#2b4766', '#8fb4d2')
CORE = '#7fe0ff'


def shell(path, r, cover, centre=0, up=(0, 0, 1), thick=.03, vee=(0, 0), ridge=0., nu=12, nv=10, steel=STEEL, trim=GOLD, rim=.028, feather=0., line=True, after=None):
    """A curved plate that lies over a limb or a body: part of a tube along path, from -cover to +cover degrees round it (a number or one
    for each point). centre 0: over the side that `up` points to, 180: under the opposite one. r: (side, up) for each point. vee: how far the first and
    the last edge draw back at the corners (share of the length, + makes a point in the middle, - a notch). ridge: a keel down the middle.
    feather: size of the feathers beaten into it. The Geo gets .spot(u, v) -> place and direction on its outside (u -1..1, v 0..1)."""
    c, R = spline(np.asarray(path, float), 8), np.asarray(r, float)
    R = spline(R if R.ndim == 2 else np.stack([R, R], 1), 8)
    A = spline(np.stack([np.arange(len(path)), np.full(len(path), cover) if np.isscalar(cover) else cover], 1), 8)[:, 1]
    k = np.linspace(0, 1, len(c))
    L = float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum())
    T = np.gradient(c, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.asarray(up, float) - T * (T @ np.asarray(up, float))[:, None]
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    B = np.cross(T, N)
    get = lambda a, q: np.stack([np.interp(q, k, a[:, i]) for i in range(a.shape[1])], -1)

    def place(u, v, inner=0.):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        lo, hi = vee[0] * np.abs(u) ** 1.3, 1 - vee[1] * np.abs(u) ** 1.3
        q = np.clip(lo + (hi - lo) * v, -.2, 1.2)
        a = np.radians(np.interp(q, k, A) * u + centre)
        rr = get(R, q) * (1 + ridge * np.exp(-(u / .13) ** 2))[..., None] - inner
        out = get(B, q) * np.sin(a)[..., None] / rr[..., :1] + get(N, q) * np.cos(a)[..., None] / rr[..., 1:]
        return get(c, q) + (np.clip(q, None, 0) + np.clip(q - 1, 0, None))[..., None] * L * get(T, q) + get(B, q) * (np.sin(a) * rr[..., 0])[..., None] + get(N, q) * (np.cos(a) * rr[..., 1])[..., None], out / np.linalg.norm(out, axis=-1, keepdims=True)
    us, vs = np.linspace(-1, 1, nu + 1), np.linspace(0, 1, nv + 1)
    us = np.sort(np.concatenate([us, [-.965, .965]]))
    vs = np.sort(np.concatenate([vs, [.025, .975]]))
    U, V = np.meshgrid(us, vs, indexing='ij')
    outer, _ = place(U, V)
    inner, _ = place(U, V, thick)
    n, m_ = U.shape
    edge = (np.abs(U) > .999) | (V < .001) | (V > .999)
    outer = np.where(edge[..., None], (outer + inner) / 2, outer)
    idx = np.arange(n * m_).reshape(n, m_)
    jdx = np.where(edge, idx, idx + n * m_)
    f = []
    for i in range(n - 1):
        for j in range(m_ - 1):
            f.append((idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
            f.append((jdx[i, j + 1], jdx[i + 1, j + 1], jdx[i + 1, j], jdx[i, j]))
    v = np.concatenate([outer.reshape(-1, 3), inner.reshape(-1, 3)])
    own = np.concatenate([np.stack([U.ravel(), np.where(edge, 0., 1.).ravel(), V.ravel()], 1), np.stack([U.ravel(), np.full(n * m_, -1.), V.ravel()], 1)])
    used = np.unique(np.concatenate([np.asarray(q) for q in f]))
    new = np.full(len(v), -1)
    new[used] = np.arange(len(used))
    g = Geo(v[used], [tuple(new[list(q)]) for q in f], sharp=180)
    g.p0 = own[used]
    p, d = place(np.array([.02]), np.array([.5]))
    a, b, c_ = (g.v[i] for i in g.f[(n // 2) * (m_ - 1) * 2 + (m_ // 2) * 2][:3])
    if np.cross(b - a, c_ - a) @ d[0] < 0:
        g.f = [q[::-1] for q in g.f]
    half = lambda q: np.interp(q, k, np.radians(A) * R.mean(1)).astype(np.float32)

    def paint(t):
        u, w = np.clip(t.x, -1, 1), np.clip(t.z, 0, 1)
        h = np.maximum(half(w), .01)
        out = S(t.y, -.5, .1)
        de = np.minimum((1 - np.abs(u)) * h, np.minimum(w, 1 - w) * L)
        t.paint(col(t, [(0, steel[1]), (.45, steel[2]), (.62, steel[1]), (1, steel[0])], np.abs(u) * .8 + .2 * w))
        t.shade(.35, S(w, .45, 1), INK)
        if feather:
            q = tiles(u * h + 7, -w * L + 9, feather, 1.9, 1.5)
            low = 1 - S(np.where(q['on'], 1, -q['d']), 0, feather * .16)
            t.shade(.62, low, INK).light(.42, S(q['y'], .55, .95), '#ffffff').raise_(.006, q['y'])
            t.paint(steel[2], t.soft(.004 - np.abs(q['x']) * feather, .002) * .5)
        if ridge:
            t.light(.5, S(.10 - np.abs(u), 0, .07), '#ffffff').shade(.3, S(np.abs(u), .10, .13) * (1 - S(np.abs(u), .18, .3)), INK)
        if after:
            after(t, u * h, w * L, de)
        if line:
            t.shade(.7, t.soft(.006 - np.abs(de - rim * 1.75), .002), INK)
        g_ = t.soft(rim - de, .002)
        t.paint(col(t, [(0, '#8a5a1e'), (.35, trim), (.6, '#fff0b8'), (1, '#a8742a')], np.clip(de / rim, 0, 1)), g_).raise_(.007, np.sqrt(np.clip(1 - (2 * de / rim - 1) ** 2, 0, 1)) * g_)
        t.shade(.8, t.soft(.005 - np.abs(de - rim), .002), INK)
        t.shade(.6, 1 - out, INK)
    g.use('metal').surface('smooth').brush(paint)
    g.spot = lambda u, v: tuple(q[0] for q in place(np.array([float(u)]), np.array([float(v)])))
    return g


def core(at, out, r=.09, light=CORE, up=(0, 0, 1), long=1.35, trim=GOLD):
    """The storm in a stone: one lit almond gem in a gold setting, r wide -> (gem, setting)."""
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    sec = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 1.25 * r, np.sin(a) * r * long], 1)
    rings = [np.array([[0, -r * .62, 0]])] + [np.stack([sec[:, 0] * k, np.full(28, -r * h), sec[:, 1] * k], 1) for k, h in ((.35, .58), (.62, .46), (.62, .45), (1, .12), (1, -.2))]
    g = forge._stitch(rings, True, 180)
    d = np.hypot(g.v[:, 0] / r, g.v[:, 2] / (r * long))
    g.col[:, :3] = np.where((d < .5)[:, None], rgb('#ffffff'), mix(light, '#1f6fb2', S(d, .5, 1.05)))
    ring_ = tube(np.vstack([np.column_stack([sec[:, 0] * 1.08, np.full(28, -r * .02), sec[:, 1] * 1.08]), [[sec[0, 0] * 1.08, -r * .02, sec[0, 1] * 1.08]]]), r * .20, 8, 1, cap='none', sharp=180)
    face = (0, -1, 0)
    q = Vector(out).normalized()
    z = Vector(up) - q * Vector(up).dot(q)
    for h in (g, ring_):
        h.aim(at, z, face=q)
    ring_.use('metal').surface('smooth').paint(trim).brush(lambda t: t.paint(col(t, [(-1, '#8a5a1e'), (.2, trim), (1, '#fff0b8')], t.n[:, 2])))
    return g.use('glow:' + light), ring_


def spike(path, r, stops, sides=14, res=7, **kw):
    """A horn, spur or crest blade of polished horn with a gold ferrule at the root."""
    p = np.asarray(path, float)
    L = np.linalg.norm(np.diff(spline(p, res), axis=0), axis=1).sum()

    def fn(t):
        v = np.clip(t.z / L, 0, 1)
        t.paint(col(t, stops, v)).shade(.35, S(-t.n[:, 2], .1, .9), INK).light(.4, S(t.n[:, 2], .5, .95), '#ffffff')
        c = np.abs((v * 9 + .15 * t.x / .1) % 1 - .5) * 2
        t.shade(.25, S(c, .75, 1) * (1 - S(v, .5, .8)), INK)
        f = t.soft((.11 - v) * L, .003)
        t.paint(GOLD, f).light(.4, f * S(t.n[:, 2], .3, .9), '#fff6d0').shade(.7, t.soft(.006 - np.abs(v - .11) * L, .002), INK)
    return tube(p, r, sides, res, sharp=180, **kw).use('bone').surface('smooth').brush(fn)


def slit(at, out, long=.07, high=.024, slant=22, light='#ffd86a', bulge=.5):
    """The lit eye of an armoured bird: a narrow almond, pointed towards the beak and falling to it, white-hot in the middle.
    out: where it looks; its long axis runs along the head (-Y)."""
    a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    y = np.cos(a)
    z = np.sin(a) * (1 - .55 * np.maximum(y, 0) ** 1.4) * np.where(np.sin(a) > 0, .62, 1)      # flat above, as if cut by the brow
    rings = [np.array([[0, -high * bulge * 1.6, 0]])] + [np.stack([y * long * k, np.full(24, -high * bulge * h), z * high * k], 1) for k, h in ((.45, 1.4), (.8, .8), (1, 0), (.95, -1.2))]
    g = forge._stitch(rings, True, 180)
    d = np.hypot(g.v[:, 0] / long, g.v[:, 2] / high)
    g.col[:, :3] = np.where((d < .5)[:, None], rgb('#fffbe8'), mix(light, '#e0701c', S(d, .55, 1.05)))
    q = Vector(out).normalized()
    f = Vector((0, -1, 0))                                                    # +X of the almond runs forward
    f = (f - q * f.dot(q)).normalized()
    f = Quaternion(q, math.radians(slant) * (-1 if out[0] > 0 else 1)) @ f
    z_ = q.cross(f) * (1 if q.cross(f).z > 0 else -1)
    M = np.array([f, -q, z_])
    if np.linalg.det(M) < 0:
        g.f = [k[::-1] for k in g.f]
    g.v = g.v @ M + np.asarray(at, float)
    return g.use('glow:' + light)


def drape(n, path, fall, sweep, lift=.02, thick=.012, notch=.3, cols=4, rows=9, power=1.6, start=4.):
    """A tier of long hanging plumes over one flank (add it with mirror=True): n locks along the back. path: [(y, z, half width, half height)]
    from the neck to the rump; fall(q): how many degrees round the body the locks reach; sweep(q): metres they are drawn towards the tail;
    lift: how far the tier stands off the body at its ends. p0: x number of the lock, y 0..1 along it, z the outside +1 / inside -1."""
    k = np.asarray(path, float)
    c = spline(k, 10)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c[:, :2], axis=0), axis=1))])
    T = np.gradient(c[:, :2], axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    fall, sweep = curve(fall), curve(sweep)

    def P(q, v):
        s_ = np.clip(q / n, 0, 1) * L[-1] * .86 + sweep(q) * v ** 1.35
        o = np.clip(s_ - L[-1], 0, None)
        s_ = np.minimum(s_, L[-1])
        g = [np.interp(s_, L, c[:, i]) for i in range(4)]
        ty, tz = np.interp(s_, L, T[:, 0]), np.interp(s_, L, T[:, 1])
        a = np.radians(start + (fall(q) - start) * v)
        up = np.stack([0 * ty, -tz, ty], -1)                                    # away from the belly
        up = np.where((up[..., 2:] < 0) & (np.abs(ty)[..., None] > .3), -up, up)
        out = 1 + (lift * v ** 1.6 + .006) / np.maximum(g[2], .05)
        return (np.stack([0 * ty, g[0] + o * ty, g[1] + o * tz], -1) + np.stack([np.sin(a) * g[2] * out, 0 * a, 0 * a], -1)
                + up * (np.cos(a) * g[3] * out)[..., None] - np.array([0, 0, 1.]) * (.10 * v ** 3)[..., None])
    qs, vs = np.linspace(0, n, n * cols + 1), np.linspace(0, 1, rows + 1)
    ends = 1 - notch * np.abs((qs - np.floor(qs + 1e-6)) * 2 - 1) ** power * (.75 + .5 * np.sin(np.floor(qs) * 2.4) ** 2)
    Q, V = np.meshgrid(qs, vs, indexing='ij')
    V = V * ends[:, None]
    X = P(Q, V)
    N = np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    N *= np.sign(np.sum(N[:, rows // 2, 0]))                                    # outwards on the left flank
    t = thick * np.minimum(1, (1 - np.linspace(0, 1, rows + 1)) * 5)[None, :, None]
    A, B = X + N * t * .5, X - N * t * .5
    m_, r = X.shape[:2]
    v = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)])
    own = np.concatenate([np.stack([Q.ravel(), V.ravel(), np.full(Q.size, w_)], 1) for w_ in (1., -1.)])
    i = np.arange(m_ * r).reshape(m_, r)
    f = []
    for a in range(m_ - 1):
        for b in range(r - 1):
            f += [(i[a, b], i[a + 1, b], i[a + 1, b + 1], i[a, b + 1]), tuple(m_ * r + e for e in (i[a, b + 1], i[a + 1, b + 1], i[a + 1, b], i[a, b]))]
        f.append((i[a, r - 1], i[a + 1, r - 1], m_ * r + i[a + 1, r - 1], m_ * r + i[a, r - 1]))
    p = [v[e] for e in f[3 * (r // 2)][:3]]
    if np.cross(p[1] - p[0], p[2] - p[0]) @ N[0, r // 2] < 0:
        f = [e[::-1] for e in f]
    g = Geo(v, f, sharp=180)
    g.p0 = own
    g.long = float(np.linalg.norm(np.diff(X[m_ // 2], axis=0), axis=1).sum())
    g.wide = float(np.linalg.norm(np.diff(X[:, r // 2], axis=0), axis=1).sum()) / n
    return g


def plume_paint(long, wide, stops, sheen='#5fa2e0', strands=5, inside='#060b14'):
    """Hair-like plumage: every lock parted in long strands, dark at the root, a soft satin light on its shoulder."""
    def fn(t):
        q, v = t.x, np.clip(t.y, 0, 1)
        f = q % 1 - .5
        k = np.floor(q)
        t.paint(col(t, stops, v))
        wave = .10 * np.sin(v * 5 + k * 1.7) + .05 * np.sin(v * 11 + k)
        a = np.abs(((f + wave) * strands) % 1 - .5) * 2                         # strands inside the lock
        b = np.abs(((f - wave * .6) * strands * 2.3 + .3) % 1 - .5) * 2
        t.shade(.55, S(a, .62, .98) * S(v, .1, .3), '#04070d').shade(.22, S(b, .7, 1) * S(v, .2, .5), '#04070d').raise_(.008, (1 - a * a) * S(v, .1, .3))
        t.shade(.7, S(np.abs(f), .38, .5) * S(v, .25, .5), '#04070d')
        tone = .5 + .5 * np.sin(k * 2.4 + 1)
        t.light(.46, S(1 - a, .35, .9) * S(np.exp(-((v - .58 - .10 * tone) / .15) ** 2), .15, 1) * (.55 + .45 * tone), sheen)
        t.paint(inside, t.soft(-t.z * .01, .001))
    return fn
