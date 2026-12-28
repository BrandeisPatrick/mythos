"""The second workshop of the deck Hero: grown armour, gems, one-piece weapons. hero.py stays as it was for the forms the owner likes (lancerin, murarin).

    from decks.hero_armour import *
    m = Hero('slug', 'Name, Title', 'swift', H=2.3, level=5, atk=.., defense=.., lore=..)   # 'swift' = his FORM: second colour and emblem
    m.body(hands=(140, 140))                 # suit with its painted seams, mask, scarf, clasp, boots, wraps: the same in every form
    m.shell_('ar_crest', 'head', part, art)  # one large armour shell on a bone of its own: it flies in, locks on, and falls off again
    m.entrance(); m.defeat()                 # the clips every form shares
Two primitives make all shells: slate(fn) (a curved plate with a real bevelled edge) and pod() (rounded rings along an axis).
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from human import *
from forge import _stitch

MAG, MAG_D, MAG_L = '#e6207e', '#9c0f5c', '#ff6fb0'                # main colour: clasp, scarf, light lines
WHITE, WHITE_D, WHITE_L = '#ece8f2', '#a79fc0', '#ffffff'          # mask, boots, wraps, trims
BLACK, BLACK_D, BLACK_L = '#2a2536', '#191524', '#4a4260'          # the suit: a violet black, so that it keeps its form in the game's light
LIT = '#ff3d98'
GOLD_, GOLD_D, GOLD_L = '#eab13c', '#a86a1c', '#ffe193'
# form: second colour (dark, middle, light)
FORM = dict(base=(WHITE_D, WHITE, WHITE_L), swift=('#5f9a1c', '#b4de2e', '#e8ff8c'), bastion=('#1c358f', '#2f5fe0', '#83aaff'), lance=('#46289c', '#7f55ee', '#c1a6ff'),
            wing=('#0d7f92', '#1fc3d0', '#a2f6f2'), ember=('#a8330c', '#f2701c', '#ffc05a'), final=(GOLD_D, GOLD_, GOLD_L))
HOLLOW = '#3d1660'
ANG = [False]                                                       # True: the outline of a blade runs straight from corner to corner, as if cut from plate
LOD = [1.]                                                          # share of the corners of every plate: the boss has them all
CAP = 9.                                                            # own y or z beyond this: the inside of a shell
sstep = smoothstep


# ---------------------------------------------------------------- shapes

def pod(st, seg=28, n=2.4, res=4, lip=.014, warp=None, open_=(0, 0), sharp=180):
    """A closed round shell along +Z. st = [(z, half width x, half depth y[, centre x, centre y[, n]])] in metres; n: 2 round .. 5 boxy."""
    s = np.array([list(q) + [0, 0, n][len(q) - 3:] for q in st], float)
    s = spline(s, res) if res > 1 and len(s) > 2 else s
    s[:, 1:3] = np.maximum(s[:, 1:3], 1e-3)
    ends = []
    for q, d in ((s[0], -1), (s[-1], 1)):
        r = min(lip, .45 * min(q[1:3]))
        ends.append([[q[0] + d * r * sin(a), q[1] - r * (1 - cos(a)), q[2] - r * (1 - cos(a)), *q[3:]] for a in np.radians((45, 90))])
    rows = ends[0][::-1] + [list(q) for q in s] + ends[1]
    a = np.linspace(0, 2 * pi, seg, endpoint=False) - pi / 2
    ca, sa = cos(a), sin(a)

    def ring_(q):
        p = 2 / q[5]
        return np.stack([q[3] + q[1] * np.sign(ca) * np.abs(ca) ** p, q[4] + q[2] * np.sign(sa) * np.abs(sa) ** p, np.full(seg, q[0])], 1)
    R = [ring_(q) for q in rows]
    P0 = [r.copy() for r in R]
    first, last = R[0] * [.985, .985, 1], R[-1] * [.985, .985, 1]
    f2, l2 = first.copy(), last.copy()
    if open_[0]:
        f2[:, 2] = -CAP * 2
    if open_[1]:
        l2[:, 2] = CAP * 2
    g = _stitch([first] + R + [last], True, sharp, [f2] + P0 + [l2])
    if warp:
        g.v = np.asarray(warp(g.v.copy()), float)
    g.z0, g.z1 = s[0, 0], s[-1, 0]
    return g


class Sheet:
    """What the painter of a slate sees: x across and z along (metres on the plate), L its length, d = way to the edge, u -1..1, v 0..1, out = its outer side."""

    def __init__(s, t, g):
        s.t, s.L = t, g.L
        s.x, s.z = t.x, t.z
        s.out = (t.y < .5).astype(np.float32)
        zz = np.linspace(0, g.L, len(g.wl))
        wl, wr = np.interp(t.z, zz, g.wl), np.interp(t.z, zz, g.wr)
        s.u, s.v = np.where(t.x > 0, t.x / np.maximum(wr, 1e-4), t.x / np.maximum(wl, 1e-4)), t.z / g.L
        d = np.full(len(t.x), 9., np.float32)
        o = np.vstack([np.stack([g.wr, zz], 1), np.stack([-g.wl, zz], 1)[::-1]])
        for a, b in zip(o, np.roll(o, -1, 0)):
            e = b - a
            k = np.clip(((t.x - a[0]) * e[0] + (t.z - a[1]) * e[1]) / max(e @ e, 1e-12), 0, 1)
            d = np.minimum(d, np.hypot(t.x - a[0] - k * e[0], t.z - a[1] - k * e[1]))
        s.d = d


def slate(fn, nu=16, nv=18, th=.03, art=None, bevel=.10, sharp=38, mat='bone', us=None, vs=None):
    """A curved plate with thickness and a bevelled edge. fn(u, v) -> points (u -1..1 across, v 0..1 along; arrays), its outer side on the left of u x v or right:
    found by itself from `out` (g.flip()). th in metres. art(t, S) paints it, S = Sheet."""
    nu, nv = max(4, 2 * round(nu * LOD[0] / 2)), max(3, round(nv * LOD[0]))
    u = np.linspace(-1, 1, nu + 1) if us is None else np.asarray(us, float)
    v = np.linspace(0, 1, nv + 1) if vs is None else np.asarray(vs, float)
    u = np.unique(np.concatenate([u[np.abs(u) < 1 - bevel * 1.4], [-1, -1 + bevel, 1 - bevel, 1]]))
    bv = bevel * .6
    v = np.unique(np.concatenate([v[(v > bv * 1.4) & (v < 1 - bv * 1.4)], [0, bv, 1 - bv, 1]]))
    G, Q = np.meshgrid(u, v)
    P = np.asarray(fn(G, Q), float)
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    N = np.cross(du, dv)
    ln = np.linalg.norm(N, axis=2, keepdims=True)
    good = ln[..., 0] > 1e-9
    N = N / np.maximum(ln, 1e-9)
    if not good.all():
        N[~good] = N[good].mean(0)
    for _ in range(2):                                                # calm normals at points and tips
        M = N.copy(); M[1:-1] += N[:-2] + N[2:]; M[:, 1:-1] += N[:, :-2] + N[:, 2:]
        N = M / np.maximum(np.linalg.norm(M, axis=2, keepdims=True), 1e-9)
    if np.asarray(getattr(fn, 'flip', False)):
        N = -N
    k = np.ones_like(G); k[:, [0, -1]] = .25; k[[0, -1]] = .25
    O, I = P + N * (th * k)[..., None], P - N * (th * .35 * k)[..., None]
    mid = u >= 0
    su = np.linalg.norm(np.diff(P, axis=1), axis=2)
    X = np.concatenate([np.zeros((len(v), 1)), np.cumsum(su, 1)], 1)
    c = np.array([np.interp(0, u, r) for r in X])
    X = X - c[:, None]
    m_ = np.array([[np.interp(0, u, P[i, :, q]) for q in range(3)] for i in range(len(v))])
    Z = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(m_, axis=0), axis=1))])
    Zg = np.repeat(Z[:, None], len(u), 1)
    rows = [np.vstack([O[i], I[i][::-1]]) for i in range(len(v))]
    own = [np.vstack([np.stack([X[i], 0 * X[i], Zg[i]], 1), np.stack([X[i], 0 * X[i] + 1, Zg[i]], 1)[::-1]]) for i in range(len(v))]
    n = len(u)
    V, F = np.vstack(rows), []
    K = 2 * n
    for i in range(len(v) - 1):
        for j in range(K):
            j2 = (j + 1) % K
            F.append((i * K + j, i * K + j2, (i + 1) * K + j2, (i + 1) * K + j))
    for i, rev in ((0, True), (len(v) - 1, False)):
        for j in range(n - 1):
            q = (i * K + j, i * K + j + 1, i * K + K - 2 - j, i * K + K - 1 - j)
            F.append(q[::-1] if rev else q)
    g = Geo(V, F, mat=mat, sharp=sharp)
    vol = sum(np.dot(V[f[0]], np.cross(V[f[1]], V[f[2]]) + np.cross(V[f[2]], V[f[3]])) for f in F)
    if vol < 0:
        g.f = [f[::-1] for f in g.f]
    g.p0 = np.vstack(own)
    g.uv = np.stack([np.concatenate([np.concatenate([u, u[::-1]])] * len(v)), np.repeat(v, K)], 1)
    g.L = Z[-1]
    zz = np.linspace(0, g.L, 40)
    g.wr, g.wl = np.interp(zz, Z, X[:, -1]), np.interp(zz, Z, -X[:, 0])
    g.nrm = (N.reshape(-1, 3)).mean(0)
    if art:
        g.brush(lambda t, g=g: art(t, Sheet(t, g)))
    return g


def outward(fn, away):
    """Marks which side of a plate is its outer one: the side that looks along `away` (a direction) in its middle."""
    e = 1e-3
    p = lambda a, b: np.asarray(fn(np.array([[a]]), np.array([[b]])), float)[0, 0]
    n = np.cross(p(.0 + e, .5) - p(-e, .5), p(0, .5 + e) - p(0, .5 - e))

    def f(u, v):
        return fn(u, v)
    f.flip = bool(n @ np.asarray(away, float) < 0)
    return f


def blade(P, nrm, wr, wl=None, th=.03, cup=0., ridge=0., twist=0., nu=8, nv=20, art=None, mat='bone', sharp=38, res=10, gather=1.):
    """A long plate along the curve P: wr, wl = [(v, width)] to its two sides (metres), nrm its outer side, cup bends the edges in, ridge lifts the middle line."""
    P = spline(np.asarray(P, float), res)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= d[-1]
    wl = wl or wr
    T0 = np.gradient(P, axis=0); T0 /= np.linalg.norm(T0, axis=1, keepdims=True)
    N0 = np.broadcast_to(np.asarray(nrm, float), P.shape).copy()
    N0 -= T0 * (N0 * T0).sum(1, keepdims=True); N0 /= np.linalg.norm(N0, axis=1, keepdims=True)
    S0 = np.cross(T0, N0)
    cw = lambda w, v: (np.interp(v, [q[0] for q in w], [q[1] for q in w]) if ANG[0] else pchip([q[0] for q in w], [q[1] for q in w], v))

    def fn(u, v):
        sh = np.shape(v); vv = np.ravel(v); uu = np.ravel(u)
        g_ = lambda A_: np.stack([np.interp(vv, d, A_[:, k]) for k in range(3)], 1)
        p, n, s = g_(P), g_(N0), g_(S0)
        a = np.radians(twist) * vv
        n, s = n * cos(a)[:, None] + s * sin(a)[:, None], s * cos(a)[:, None] - n * sin(a)[:, None]
        w = np.where(uu > 0, cw(wr, vv), cw(wl, vv))
        r = p + s * (uu * w)[:, None] + n * (-cup * uu ** 2 * w + ridge * np.maximum(1 - np.abs(uu) * 1.0, 0) * np.minimum(1, w / (max(q[1] for q in wr) * .5 + 1e-9)))[:, None]
        return r.reshape(*sh, 3)
    mid_ = len(P) // 2; nu, nv = max(4, 2 * round(nu * LOD[0] / 2)), max(4, round(nv * LOD[0]))
    return slate(outward(fn, N0[mid_]), nu, nv, th, art, mat=mat, sharp=sharp, us=np.unique(np.concatenate([np.linspace(-1, 1, nu + 1), [0]])), vs=np.unique(np.round(np.concatenate([np.linspace(0, 1, nv + 1) ** gather, [q[0] for q in (*wr, *wl)] if ANG[0] else []]), 3)))


# ---------------------------------------------------------------- the emblems: d > 0 inside, radius about 1, y up

def _poly(x, y, p):
    p = np.asarray(p, float)
    d, ins = np.full(np.shape(x), 9.), np.zeros(np.shape(x), bool)
    for a, b in zip(p, np.roll(p, -1, 0)):
        e = b - a
        u = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / max(e @ e, 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - u * e[0], y - a[1] - u * e[1]))
        ins ^= ((a[1] > y) != (b[1] > y)) & (x < e[0] * (y - a[1]) / (e[1] or 1e-9) + a[0])
    return np.where(ins, d, -d)


def emblem(form, x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    ax = np.abs(x)
    if form == 'base':                                               # two half moons, slid along their cut: the change
        a = np.radians(58); s_, c_ = x * cos(a) + y * sin(a), -x * sin(a) + y * cos(a)
        h = lambda q: np.minimum(.66 - np.hypot(s_ - q * .20, c_), q * c_ - .075)
        return np.maximum(h(1), h(-1))
    if form == 'swift':                                              # three swept strokes
        out = np.full(np.shape(x), -9.)
        for i, (r, w) in enumerate(((.92, .15), (.60, .13), (.28, .11))):
            cx, cy = -.10 + .10 * i, -.30
            q = np.hypot(x - cx, y - cy); a = np.arctan2(y - cy, x - cx)
            t_ = np.clip((a + .15) / 2.3, 0, 1)
            out = np.maximum(out, np.minimum(w * np.sqrt(np.maximum(1 - t_ ** 1.5, 0)) - np.abs(q - r), np.minimum(a + .15, 2.45 - a) * r))
        return out
    if form == 'bastion':                                            # two halves of one shield about to close
        d = _poly(ax, y, [(.09, .46), (.30, .46), (.30, .80), (.68, .80), (.68, -.34), (.38, -.80), (.09, -.80)])
        return np.minimum(d, np.abs(y + .02 - .35 * (ax - .09)) - .05)
    if form == 'lance':
        return np.maximum(_poly(ax, y, [(0, .98), (.20, .30), (.10, -.95), (0, -.95), (-.1, -.95), (-.1, .98)]), _poly(ax, y, [(.24, -.02), (.66, -.34), (.56, .22), (.24, .46)]))
    if form == 'wing':
        return np.maximum(_poly(ax, y, [(0, -.62), (.40, -.02), (.92, .66), (.86, .10), (.44, -.52), (.0, -.95), (-.1, -.95), (-.1, -.62)]), _poly(ax, y, [(0, .02), (.30, .36), (.52, .84), (.52, .34), (.30, -.04), (0, -.36), (-.1, -.36), (-.1, .02)]))
    if form == 'ember':                                              # a fire of three tongues, whole, the middle one highest
        return _poly(x, y, _curve_([(0, -.86), (.50, -.66), (.74, -.16), (.66, .44), (.40, .02), (.24, .28), (.08, .98), (-.20, .34), (-.38, -.02), (-.60, .30), (-.72, -.20), (-.50, -.66)]))
    a = np.arctan2(x, y); k = 2 * pi / 7                             # final: seven rays, one for each armour
    b = (a + k / 2) % k - k / 2; r = np.hypot(x, y)
    return np.maximum(np.maximum(.30 - r, 0) * 1. - (r > .30) * (r - .30), _poly(np.abs(r * np.sin(b)), r * np.cos(b), [(0, .96), (.15, .46), (.10, .40), (-.1, .40), (-.1, .96)]))


def _curve_(p):
    q = np.vstack([p[-1:], p, p[:2]]) if False else np.asarray(p, float)
    n = len(q); out = []
    for i in range(n):
        a, b, c, d = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]
        for t in np.linspace(0, 1, 5, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


# ---------------------------------------------------------------- paint

def tone3(t, c, up=None):
    """Three tones by the way the surface looks."""
    up = np.clip(t.n[:, 2] * .5 + .5, 0, 1) if up is None else up
    return t.ramp(up, [(.05, c[0]), (.50, c[1]), (.95, c[2])])


def fall(t, H, k=.30):
    """The eye goes up: feet darker than hips, hips darker than breast; hollows richer, never grey."""
    t.shade(k, 1 - sstep(t.wz / H, .02, .60), HOLLOW)
    t.shade(.50, sstep(t.hollow, .25, .85), HOLLOW)
    return t


def cut(t, m, deep=.005, dark=.55):
    return t.shade(dark, m, HOLLOW).raise_(-deep, m)


def lacquer(m, c=None, trim=WHITE, line=True, tw=.085, art=None, inner=BLACK_D, tip=None, both=False):
    """The painter of every armour shell: colour of the form, a white bevelled edge, a cut, and one line of light that runs along the edge.
    both: the other side is painted as well (blades, wings, whatever is seen from everywhere)."""
    c = c or m.c2
    U = m.U

    def fn(t, S):
        if both:
            S.out = np.ones_like(S.out)
        t.paint(tone3(t, c))
        if tip is not None:                                          # runs out into a second colour towards its far end
            t.paint(tone3(t, tip), sstep(S.v, .45, 1.0) * .9)
        t.light(.18, t.band(S.d, tw * U + .16 * U, .16 * U, .08 * U) * (t.n[:, 2] > 0))
        if trim:
            e = t.soft(tw * U - S.d)
            t.paint(tone3(t, (WHITE_D, trim, WHITE_L) if trim == WHITE else (GOLD_D, GOLD_, GOLD_L) if trim == GOLD_ else (trim, trim, trim)), e).raise_(.004, e)
            cut(t, t.band(S.d, (tw + .028) * U, .035 * U), .006, .7)
        if line:
            l = t.band(S.d, (tw + .115) * U, .060 * U)
            t.paint(MAG, l); t.paint(MAG_L, t.band(S.d, (tw + .115) * U, .022 * U)); t.raise_(-.003, l)
        if art:
            art(t, S)
        fall(t, m.H)
        t.paint(inner, 1 - S.out); t.paint(MAG_D, (1 - S.out) * t.band(S.d, .05 * U, .06 * U) * .7)
    return fn


class Hero(Human):
    def __init__(s, slug, name, form, H=2.3, lore='', range='melee', build=None, **info):
        base = dict(attribute='LIGHT', type='Hero', deck='Hero', role='form', accent=LIT)
        base.update(info)
        super().__init__(slug, name, H=H, build=build or dict(mix=.80, wide=.99, legs=1.09, jaw=.25, heads=7.4, arm=1.0), lore=lore, range=range, **base)
        s.form, s.c2, s.budget = form, FORM[form], 70000
        s.ar, s.lines = {}, []

    # -- the body: the same in every form
    def body(s, hands=(140, 140), wraps=True, boots=True, scarf=1., clasp=1., stretch=False, hand=1.22, out=.085, thigh=True, slim=.86, yoke=True):
        s.hands(*hands)
        s.big_hands(hand); s.slim_(slim); s.clasp_out = out
        s.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.0 - c.sh) * 37), .010, lambda c: np.where((c.hand > -2)[:, None], rgb('#ffffff'), rgb(BLACK)), None, mat='cloth', relax=2)
        s._wear[-1]['art'] = s._suit_art()
        s.head_()
        s.clasp_(clasp)
        if yoke:
            s.yoke_()
        if scarf:
            s.scarf_(scarf, stretch)
        for q in (1, -1):
            if boots:
                s.boot_(q)
            if wraps:
                s.wrap_(q)
            if thigh:
                s.thigh_(q)
        return s

    def _shell(s, field, off, col, trim, trim_r, mat, lift, sink, trim_mat, double, relax, hide, art=None):
        g = super()._shell(field, off, col, trim, trim_r, mat, lift, sink, trim_mat, double, relax, hide)
        if g is None:
            return g
        g = s.parts[-1]
        k = sum(len(f) - 2 for f in g.f)
        if k > 7000:
            v0, w0 = g.v.copy(), g.w
            g.decimate(7000)
            kd = KDTree(len(v0))
            for i, v in enumerate(v0):
                kd.insert(v, i)
            kd.balance()
            ix = np.array([kd.find(v)[1] for v in g.v])
            g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)
            g.p0 = g.v.copy()
        g.sharp = 180
        if art:
            g.brush(art)
        if g.w[0] == 'map' and any(b.startswith('hand') for b in g.w[1]):
            # arms and trunk are two parts: as one, the unwrapping laid the hand over the hip, and its white came through there
            W = {b: np.broadcast_to(np.asarray(x, float), len(g.v)) for b, x in g.w[1].items()}
            arm = sum(x for b, x in W.items() if b.split('.')[0] in ('upper', 'fore', 'hand')) > .5
            F = [tuple(q) for q in g.f]; on = [arm[list(q)].mean() > .5 for q in F]
            s.parts.pop()
            for side in (True, False):
                fs = [q for q, o in zip(F, on) if o == side]; ix = np.unique(np.concatenate([np.array(q) for q in fs])); new = np.full(len(g.v), -1); new[ix] = np.arange(len(ix))
                h = Geo(g.v[ix], [tuple(new[list(q)]) for q in fs], g.col[ix], g.mat, 180)
                h.p0, h.art, h.surf, h.grain, h.fx, h.w = g.p0[ix], g.art, g.surf, g.grain, False, ('map', {b: x[ix] for b, x in W.items()}, 0)
                s.parts.append(h)
        return g

    def _suit_art(s):
        """The suit: calm violet black, a few muscle panels, and the lines of light that all start at the clasp."""
        U, P, H = s.U, s.P, s.H
        seg = {a: (np.array(P[a0]), np.array(P[a1])) for a, a0, a1 in (('upper', 'shoulder', 'elbow'), ('fore', 'elbow', 'wrist'), ('thigh', 'thigh', 'knee'), ('shin', 'knee', 'ankle'))}
        zz = lambda c: s.M(A(0, 0, c / 100))[2]
        xx = lambda c: s.M(A(c / 100, 0, 1.2))[0]

        def fn(t):
            glove = t.col[:, 0] > .30                                # the hands come marked from the cut of the suit
            up = np.clip(t.n[:, 2] * .5 + .5, 0, 1)
            t.paint(t.ramp(up, [(0, BLACK_D), (.5, BLACK), (1, BLACK_L)]))
            w = t.w * [1, 1, 1]
            q = np.sign(w[:, 0] + 1e-9); m_ = np.stack([np.abs(w[:, 0]), w[:, 1], w[:, 2]], 1)
            nx = t.n * np.stack([q, 0 * q + 1, 0 * q + 1], 1)
            armz = (m_[:, 0] > P['shoulder'][0] * 1.0) & (m_[:, 2] > zz(74)) & ((m_ - P['shoulder']) @ unit(P['wrist'] - P['shoulder']) > -.02 * U)
            line, pan, ed = 0 * q, 0 * q, 0 * q
            for n in ('upper', 'fore'):                               # outer line of the arm, one cuff
                a, b = seg[n]; d = b - a; L = np.linalg.norm(d); d = d / L
                al = (m_ - a) @ d; r = m_ - a - np.outer(al, d)
                side = unit(np.cross(d, FRONT)); side = side if side[2] > 0 else -side
                f = r @ np.cross(side, d); o = r @ side
                on = armz & (al > (-.35 * U if n == 'upper' else 0)) & (al < L * (1.0 if n == 'upper' else .9))
                line = np.maximum(line, on * (o > 0) * t.soft(.032 * U - np.abs(f)))
                if n == 'upper':
                    pan = np.maximum(pan, on * t.soft(o + .02 * U - np.abs(f) * .3) * t.soft((al - .30 * L)) * t.soft(.92 * L - al - .4 * np.abs(f)))
            leg = (m_[:, 2] < zz(88)) & ~armz
            for n in ('thigh', 'shin'):                               # outer line of the leg
                a, b = seg[n]; d = unit(b - a); al = (m_ - a) @ d; r = m_ - a - np.outer(al, d)
                on = leg & (m_[:, 2] > (P['knee'][2] if n == 'thigh' else 0)) & (m_[:, 2] <= (9 if n == 'thigh' else P['knee'][2]))
                line = np.maximum(line, on * (r[:, 0] > 0) * t.soft(.032 * U - np.abs(r[:, 1] + .02 * U)))
                if n == 'thigh':
                    k = r[:, 1] / U
                    pan = np.maximum(pan, on * (r[:, 0] > -.05 * U) * t.soft((.30 - np.abs(k + .02)) * U) * t.soft(m_[:, 2] - P['knee'][2] - .55 * U - .9 * np.abs(r[:, 1])) * t.soft(zz(82) - m_[:, 2]))
            trunk = ~armz & (m_[:, 2] > zz(76))
            F, B = nx[:, 1] < .15, nx[:, 1] > -.15
            wm = t.w.copy(); 
            def way(pts):
                p = np.array([(xx(a), zz(b)) for a, b in pts]); p = spline(p, 6) if len(p) > 2 else p
                d = np.full(len(q), 9.)
                for a, b in zip(p[:-1], p[1:]):
                    e = b - a; u_ = np.clip(((m_[:, 0] - a[0]) * e[0] + (m_[:, 2] - a[1]) * e[1]) / (e @ e + 1e-12), 0, 1)
                    d = np.minimum(d, np.hypot(m_[:, 0] - a[0] - u_ * e[0], m_[:, 2] - a[1] - u_ * e[1]))
                return d
            line = np.maximum(line, trunk * F * t.soft(.030 * U - way([(1, 122), (8, 128), (15.5, 133.5)])))                    # clasp - shoulder
            line = np.maximum(line, trunk * F * t.soft(.030 * U - way([(1.5, 121), (5.5, 112), (6.4, 103), (9.5, 95), (16.5, 88)])))    # clasp - hip
            line = np.maximum(line, trunk * B * ~F * t.soft(.030 * U - way([(0.0, 118), (6, 110), (7, 101), (10, 94), (17, 87)])))
            line = np.maximum(line, trunk * B * ~F * t.soft(.030 * U - way([(1, 122), (8, 129), (15.5, 133.5)])))
            ab = trunk * F * t.soft(xx(5.0) - m_[:, 0]) * t.soft(m_[:, 2] - zz(88)) * t.soft(zz(113) - m_[:, 2])             # the quiet panel over the belly
            pan = np.maximum(pan, ab)
            pan = np.maximum(pan, trunk * t.soft(m_[:, 0] - xx(9.5)) * t.soft(m_[:, 2] - zz(97)) * t.soft(zz(115) - m_[:, 2]) * (np.abs(nx[:, 1]) < .75))
            # three textures, all painted: ribs round the waist, quilting on the thighs, a broad weave in two darks on breast, back and arms
            tri = lambda x, e: np.abs((x / e) % 1 - .5) * 2             # 1 on a joint, 0 between two
            zc = m_[:, 2]
            wa = trunk * sstep(zc, zz(95), zz(97)) * (1 - sstep(zc, zz(109), zz(111)))
            rib = tri(zc + .10 * np.abs(m_[:, 0]), .19 * U)
            t.light(.16, wa * sstep(rib, .6, .1), '#a99ae0'); t.shade(.50, wa * sstep(rib, .72, .96), HOLLOW).raise_(-.007, wa * sstep(rib, .6, 1.))
            a_, b_ = seg['thigh']; ax_ = m_ - a_ - (b_ - a_) * np.clip(((m_ - a_) @ (b_ - a_)) / ((b_ - a_) @ (b_ - a_)), 0, 1)[:, None]
            an_ = np.arctan2(ax_[:, 0], -ax_[:, 1]) * .36 * U
            qu = leg * sstep(zc, P['knee'][2] + .30 * U, P['knee'][2] + .42 * U) * (1 - sstep(zc, zz(80), zz(83)))
            j_ = np.maximum(tri(an_ + zc * .62, .30 * U), tri(an_ - zc * .62, .30 * U))
            t.light(.15, qu * sstep(j_, .75, .2), '#a99ae0'); t.shade(.50, qu * sstep(j_, .84, .98), HOLLOW).raise_(-.008, qu * sstep(j_, .7, 1.))
            br_ = (trunk * sstep(zc, zz(111), zz(113)) + armz * (~glove)).clip(0, 1)
            we = ((np.floor((zc + m_[:, 0] * .8) / (.24 * U)) + np.floor((zc - m_[:, 0] * .8) / (.24 * U))) % 2)
            t.paint(t.ramp(up, [(0, BLACK), (.5, '#3c3450'), (1, '#5d5279')]), br_ * we * .8)
            t.paint(t.ramp(up, [(0, BLACK), (.5, '#40384f'), (1, '#665b80')]), pan * .30 * (1 - wa) * (1 - qu))
            e = pan * (1 - pan) * 4; cut(t, e, .004, .6)
            for k_ in (.36, .64):                                    # two soft cuts across the belly
                c_ = ab * t.band(m_[:, 2] + .12 * m_[:, 0], zz(88 + 25 * k_), .022 * U); cut(t, c_, .004, .6)
            y_, z_ = m_[:, 1] / U, (m_[:, 2] - P['knee'][2]) / U          # folds: three behind and over each knee, three that run out from the groin
            for e_, sl in ((.34, .5), (.52, .8), (-.24, -.4)):
                f_ = leg * np.exp(-((z_ - e_ - sl * y_ * .6) / .045) ** 2) * sstep(np.abs(y_ - .04), .02, .16)
                t.shade(.45, f_, HOLLOW).raise_(-.010, f_); t.light(.10, leg * np.exp(-((z_ - e_ - .09 - sl * y_ * .6) / .04) ** 2) * sstep(np.abs(y_ - .04), .02, .16), '#b9a8e8')
            for a_ in (.25, .55, .90):
                h_ = (m_[:, 2] - zz(79)) / U - a_ * (m_[:, 0] / U - .05)
                f_ = (m_[:, 2] < zz(95)) * ~armz * np.exp(-(h_ / .035) ** 2) * sstep(m_[:, 0] / U, .06, .16) * (1 - sstep(m_[:, 0] / U, .42, .62)) * (np.abs(nx[:, 1]) > .3)
                t.shade(.45, f_, HOLLOW).raise_(-.010, f_)
            fall(t, H, .22)
            t.shade(.6, (line > 0) * 0)
            halo = line
            t.paint(MAG, halo).raise_(.003, halo)
            # hands: white backs, black palms
            hd = glove & (np.linalg.norm(m_ - P['palm'], axis=1) < .8 * U) & ((m_ - P['wrist']) @ unit(P['palm'] - P['wrist']) > .02 * U)
            back_ = nx @ unit(A(.75, 0, .66))
            t.paint(t.ramp(up, [(0, WHITE_D), (.5, WHITE), (1, WHITE_L)]), hd * sstep(back_, .0, .12))
            if s.back_mark:                                          # the emblem once more between the shoulder blades
                x, y = -t.wx / (.30 * U), (t.wz - zz(121)) / (.30 * U)
                r = np.hypot(x, y) * (.30 * U); on = trunk * (nx[:, 1] > .1)
                t.paint(BLACK_D, on * t.soft(.40 * U - r)); t.paint(MAG, on * t.band(r, .37 * U, .06 * U)); t.paint(WHITE, on * t.soft(emblem(s.form, x, y) * .30 * U))
        return fn
    star = 1.
    hollow_ = HOLLOW                                                 # the colour of his shade: warm forms fall to wine red, green ones to pine
    back_mark, shoe, trim_ = True, (WHITE_D, WHITE, WHITE_L), WHITE

    # -- the head: a black cowl, a white mask, two rising cuts of light
    def hd(s, az, el, off=0.):
        """A point of the head; az 0 = face, el up; off in heads."""
        az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
        x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
        low, fr = sstep(-z, .02, 1.0), sstep(-y, .0, .8)
        r = np.stack([x * (.400 + off) * (1 - .30 * low ** 1.5), y * np.where(y < 0, .430 + off, .480 + off) * (1 - np.where(y < 0, .02, .30) * low), z * np.where(z > 0, .515 + off, .515 + off)], -1)
        r[..., 1] -= fr * (.060 * np.exp(-(az / .16) ** 2) * np.exp(-((el + .25) / .55) ** 2) + .050 * np.exp(-((el + .80) / .30) ** 2) * np.exp(-(az / .45) ** 2) + .022 * np.exp(-((el - .12) / .10) ** 2))
        r[..., 1] += fr * .030 * np.exp(-((el + .10) / .13) ** 2) * np.exp(-((np.abs(az) - .42) / .25) ** 2)                # the eyes lie back
        return s.HC + A(0, .01, 0) * s.U + r * s.U

    def eye_line(s, az):
        """Height (el) of the cut of the eyes over az: low at the nose, rising to the temple."""
        return -.20 + .36 * np.abs(az) ** 1.15

    def head_(s):
        U = s.U
        a = np.linspace(-pi, pi, 36, endpoint=False)
        el = np.linspace(-1.30, 1.45, 18)
        g = rings([s.hd(a, e, 0) for e in el], True)
        k = np.concatenate([np.stack([a, 0 * a, 0 * a + e], 1) for e in el] + [[[0, 0, -1.5], [0, 0, 1.5]]])
        c = s.HC

        def cowl(t):
            t.paint(t.ramp(np.clip(t.n[:, 2] * .5 + .5, 0, 1), [(0, BLACK_D), (.5, BLACK), (1, BLACK_L)]))
            x, y, z = (t.wx - c[0]) / U, (t.wy - c[1]) / U, (t.wz - c[2]) / U
            b = y > -.1
            for q in (1, -1):                                        # the light of the eyes runs on round the head and meets at the nape
                l = t.band(np.abs(x) * .0 + z - (.20 - .42 * sstep(y, -.10, .48)), 0, .060) * b
            t.paint(MAG, t.soft((.030 - np.abs(z - (.19 - .46 * sstep(y, -.15, .50)))) * U) * b)
            cut(t, t.soft((.02 - np.abs(x)) * U) * (z > .05) * b, .005, .5)
            t.shade(.45, sstep(t.hollow, .25, .85), HOLLOW)
        s.add(g.use('cloth').brush(cowl), 'head')
        # the mask: from the chin to a point on the brow, wide at the temples
        W = 1.28

        def mask(u, v):
            au = np.abs(u)
            top = .74 - .52 * au ** 1.1 + .20 * au ** 5                        # a peak on the brow
            bot = -1.18 + .62 * au ** 1.6
            return s.hd(u * W * (.80 + .20 * sstep(v, .15, .6)), bot + (top - bot) * v, .030)

        def mart(t, S):
            x, z = (t.wx - c[0]) / U, (t.wz - c[2]) / U
            y = (t.wy - c[1]) / U
            t.paint(t.ramp(z, [(-.5, WHITE_D), (-.25, WHITE), (.1, WHITE_L)]))
            t.shade(.30, sstep(np.abs(x), .16, .40) * t.soft((-.10 - z) * U, .05 * U), '#7a5fb0')                 # cheeks fall back
            az = np.arctan2(x / .43, np.maximum(-y / .47, .05)); e = np.arcsin(np.clip(z / .545, -1, 1))
            d = e - s.eye_line(az)
            soc = np.exp(-(d / .17) ** 2) * sstep(np.abs(az), .05, .22)
            t.shade(.62, soc * (t.y < .5), '#4a2a80')
            l = t.band(d, 0, .30) * (np.abs(az) > .08) * (np.abs(az) < 1.12)
            t.paint(BLACK_D, t.soft((.135 * np.minimum(1, .4 + 1.0 * np.abs(az)) - np.abs(d)) * U * .5) * (np.abs(az) > .07) * (np.abs(az) < 1.0))
            cut(t, t.soft((.016 - np.abs(x)) * U) * (z < -.20), .005, .55)                                     # the seam below the nose
            for q in (1, -1):                                                                                  # one cut along each jaw
                cut(t, t.band(z - (-.44 + .55 * np.abs(x)), 0, .030 * 1) * (np.abs(x) > .05) * (np.abs(x) < .33) * (y < 0) * 1., .005, .5)
            br = t.soft((.050 - np.abs(x) * .55 - np.abs(z - .33) * .32) * U)                                  # the mark on the brow: a narrow lozenge of light
            t.paint(MAG, br)
            t.paint(BLACK_D, 1 - S.out)
            t.shade(.4, sstep(t.hollow, .3, .9), HOLLOW)
        g = slate(outward(mask, FRONT), 24, 16, .035 * U, mart, bevel=.05, sharp=50)
        s.add(g, 'head')
        # the light of the eyes: two long cuts
        for q in (1, -1):
            def eye(u, v, q=q):
                az = .15 + .70 * v
                h = .072 * (sin(pi * np.clip(v * .86 + .06, 0, 1)) ** .7) * (.55 + .55 * v)
                return s.hd(q * az, s.eye_line(az) + u * h, .074)
            g = slate(outward(eye, FRONT), 4, 14, .014 * U, bevel=.12, sharp=180)
            s.add(g.use('glow:' + LIT).brush(lambda t, g=g: t.paint(t.ramp(np.abs(Sheet(t, g).u), [(0, '#ffc4e0'), (.5, '#ff5aa8'), (1, MAG)]))), 'head')

    def ridge_(s, h=.11, c=None, w=.075, a0=26, a1=196):
        """The low keel of the bare cowl, from the brow to the nape: what the table sees of him from behind."""
        U = s.U
        an = np.radians(np.linspace(a0, a1, 18))
        P = np.array([s.hd(0 if a < pi / 2 else pi, a if a < pi / 2 else pi - a, -.02) for a in an])
        N = np.array([unit(p - s.HC) for p in P])
        u = np.linspace(0, 1, 18); hg = h * U * np.sqrt(np.maximum(sin(pi * np.clip(.10 + u * .87, 0, 1)), 0)) * (.55 + .75 * u)
        g = sweep(P + N * hg[:, None] * .4, N, w * U * (.35 + .65 * sin(pi * np.clip(u * .92 + .05, 0, 1))), hg, 0, 10, sq=.75)
        u_ = g.u.copy(); g.p0 = np.stack([u_, g.t, 0 * u_], 1)

        def art(t):
            t.paint(tone3(t, c or (WHITE_D, WHITE, WHITE_L)))
            t.paint(MAG, t.soft((.34 - np.abs(t.x)) * w * U)); t.paint(BLACK, t.soft((np.abs(t.x) - .93) * w * U))
        s.add(g.use('bone').brush(art), 'head')

    def ward_(s, R=1.15, name='fx_ward'):
        """A calm round pane of his light: a rim, an inner line, the emblem's ring. It stands upright and looks forward."""
        U = s.U
        s.bone(name, (0, 0, 0), (0, 0, .2))
        for r, w, a0, a1 in ((1., .10, .95, .55), (.86, .30, .30, .08), (.52, .05, .8, .8)):
            s.add(disc_ring(R * r * U, w * R * U, 56, '#ffb0d4', MAG, a0, a1).aim((0, 0, 0), (0, -1, 0), UP), name, fx=True)

    def hit_ring(s, name='fx_hit', R=1., c=('#ffd0e4', MAG)):
        """One soft ring at the point of a blow, upright."""
        s.bone(name, (0, 0, 0), (0, 0, .2))
        s.add(disc_ring(R, .20 * R, 48, c[0], c[1], .95, 0.).aim((0, 0, 0), (0, -1, 0), UP), name, fx=True)
        s.add(disc_ring(.62 * R, .10 * R, 40, c[0], c[1], .6, 0.).aim((0, -.06, 0), (0, -1, 0), UP), name, fx=True)

    # -- the clasp: the sign of the family and the source of the light
    def clasp_(s, k=1.):
        U = s.U
        p, n, w = s.spot(0, 121)
        n = unit(n * [0, 1, 1]); p = p * [0, 1, 1] + n * s.clasp_out * U
        s.cl = (p, n)
        R = .285 * U * k
        s.bone('clasp', p, p + n * .2 * U, 'chest')
        g = lathe([(0, -.10 * U), (1.10 * R, -.10 * U), (1.30 * R, -.02 * U), (1.30 * R, .035 * U), (1.18 * R, .075 * U), (1.02 * R, .070 * U), (.98 * R, .03 * U), (0, .03 * U)], 40, 1, 40)

        def rim(t):
            r = np.hypot(t.x, t.y) / R
            a = np.arctan2(t.x, -t.y)
            t.paint(tone3(t, s.c2 if s.form != 'base' else (WHITE_D, WHITE, WHITE_L)))
            t.paint(WHITE_L, t.band(r, 1.10, .10))
            for i in range(6):                                       # six notches: one for each other form
                d = np.abs((a - i * pi / 3 + pi) % (2 * pi) - pi) * r * R
                m_ = t.soft(.045 * U - d) * (r > 1.12)
                t.paint(BLACK_D, m_).raise_(-.004, m_)
        s.add(g.aim(p, n, UP).use('metal').brush(rim), 'clasp')
        s.clasp_disc(p, n, R, s.form, 'clasp', UP)
        tr = s.trim_ if s.form != 'base' else BLACK                  # four points grow out of the ring: a star that holds the heart, no round badge
        for a_, L in ((0, .62), (pi / 2, .50), (pi, .80), (-pi / 2, .50)):
            e = UP * cos(a_) + A(1, 0, 0) * sin(a_); e = unit(e - n * (e @ n))
            P = [p + e * 1.12 * R - n * .02 * U, p + e * (1.30 * R + L * .35 * s.star * U) + n * .02 * U, p + e * (1.25 * R + L * s.star * U) - n * .06 * U]
            s.add(blade(P, n, [(0, .17 * U), (.35, .13 * U), (1, .008 * U)], th=.04 * U, ridge=.05 * U, nu=4, nv=5, art=s.plate(s.c2 if s.form != 'base' else (WHITE_D, WHITE, WHITE_L), trim=tr, tw=.03)), 'chest')

    def clasp_disc(s, p, n, R, form, bone, up=UP, glow=None):
        """The lit glass of a clasp with an emblem."""
        g = lathe([(1.0 * R, .035 * s.U), (.80 * R, .075 * s.U), (.45 * R, .10 * s.U), (0, .11 * s.U)], 32, 2, 180)
        fire = form == 'ember'                                       # his glass is the fire itself: orange and gold, not magenta
        c = (('#8a240a', '#d9500f', '#f98a24') if fire else (MAG_D, MAG, LIT)) if glow is None else glow

        def art(t):
            x, y = t.x / R, -t.y / R
            r = np.hypot(x, y)
            t.paint(t.ramp(r, [(0, c[2]), (.6, c[1]), (1, c[0])]))
            t.paint('#ffe08a' if fire else '#fff2f8', t.soft(emblem(form, -x / .80, y / .80) * .80 * R))
        return s.add(g.aim(p, n, up).use('glow:' + ('#ffb04a' if fire else LIT)).brush(art), bone)

    def yoke_(s):
        """A small white breast shell under the clasp: a shallow V over both collar bones."""
        U = s.U

        def fn(u, v):
            au = np.abs(u)
            top = 131.5 + 3.2 * au ** 1.5
            bot = 113.5 + 15.0 * au ** 1.25
            z = bot + (top - bot) * v
            return s._chest(u * 1.18, z, .035 * U)
        def art(t, S):
            x, z = t.wx / U, t.wz / U
            t.paint(tone3(t, (WHITE_D, WHITE, WHITE_L)))
            cut(t, t.band(S.d, .10 * U, .03 * U), .005, .5)
            r = np.hypot(t.wx, t.wz - s.cl[0][2])
            t.paint(BLACK, t.soft(.47 * U - r)); t.paint(MAG, t.band(r, .455 * U, .055 * U))
            for q in (1, -1):                                        # from the clasp to the shoulders
                l = t.line([(q * .40 * U, s.cl[0][2] + .10 * U), (q * .95 * U, s.cl[0][2] + .42 * U)], .06 * U, 'front')
                t.paint(MAG, l * t.soft(S.d - .10 * U))
            fall(t, s.H); t.paint(BLACK_D, 1 - S.out)
        s.yk = fn
        g = slate(outward(fn, FRONT), 24, 10, .045 * U, art, bevel=.06)
        s.add(g, 'chest')

    def _chest(s, a, z, off, smooth_=2):
        """Points on a calm hull round the breast: a = angle from the front, z in cm. The hollow between the muscles is bridged."""
        a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
        if not hasattr(s, '_hull'):
            aa, zz = np.linspace(-pi, pi, 49), np.linspace(84, 137, 28)
            G, Q = np.meshgrid(aa, zz)
            P = s.torso(G, Q, 0.)
            cy = np.interp(zz, [84, 103, 121, 137], [s.P['hips'][1], s.P['waist'][1], s.P['chest'][1], s.P['neck'][1]])[:, None]
            r = np.hypot(P[..., 0], P[..., 1] - cy)
            for _ in range(6):
                m_ = r.copy(); m_[:, 1:-1] = (r[:, :-2] + r[:, 2:]) / 2; m_[:, 0] = m_[:, -1] = (r[:, 1] + r[:, -2]) / 2
                m_[1:-1] = (m_[1:-1] * 2 + r[:-2] + r[2:]) / 4
                r = np.maximum(r * .35 + m_ * .65, m_)
            s._hull = (aa, zz, r, cy[:, 0], P[..., 2].mean(1))
        aa, zz, r, cy, wz = s._hull
        i = np.clip(((a + pi) % (2 * pi)) / (aa[1] - aa[0]), 0, len(aa) - 1.001); j = np.clip((z - zz[0]) / (zz[1] - zz[0]), 0, len(zz) - 1.001)
        i0, j0 = i.astype(int), j.astype(int); fi, fj = i - i0, j - j0
        rr = (r[j0, i0] * (1 - fi) + r[j0, i0 + 1] * fi) * (1 - fj) + (r[j0 + 1, i0] * (1 - fi) + r[j0 + 1, i0 + 1] * fi) * fj + off
        return np.stack([sin(a) * rr, np.interp(z, zz, cy) - cos(a) * rr, s.M(np.stack([0 * z, 0 * z, z / 100], -1))[..., 2]], -1)

    # -- the scarf
    def scarf_(s, k=1., stretch=False):
        U, c = s.U, s.P['neck']
        n, a = 7, np.linspace(0, 2 * pi, 40, endpoint=False)
        base = c + A(0, .0, .20) * U
        R = []
        for i in np.linspace(0, 2 * pi, 14, endpoint=False):         # a thick soft roll that dips to the clasp in front and stands up at the nape
            rr = .195 * (1 + .10 * cos(a * 3 + .6)) 
            ox, oz = cos(i) * rr * .92, sin(i) * rr * (1.10 + (sin(i) < 0) * (.55 * np.maximum(-cos(a), 0)))
            R.append(np.stack([(.36 + ox) * 1.06 * sin(a) * U, base[1] - (.36 + ox) * 1.02 * cos(a) * U, base[2] + (oz - .22 * np.maximum(cos(a), 0) ** 3 + .06 * np.maximum(-cos(a), 0) ** 2 - .05 * np.abs(sin(a))) * U], 1))
        V = np.stack(R, 1).reshape(-1, 3)
        m_ = 14
        F = [(i * m_ + j, i * m_ + (j + 1) % m_, ((i + 1) % 40) * m_ + (j + 1) % m_, ((i + 1) % 40) * m_ + j) for i in range(40) for j in range(m_)]
        g = Geo(V, F, mat='cloth', sharp=180)
        if sum(np.dot(V[f[0]], np.cross(V[f[1]], V[f[2]])) for f in F) < 0:
            g.f = [f[::-1] for f in g.f]
        g.p0 = np.stack([np.repeat(a, m_) * .40 * U, np.zeros(len(V)), np.tile(np.linspace(0, 2 * pi, 14, endpoint=False), 40)], 1)
        cy = base[1]

        def roll(t):
            an = np.arctan2(t.wx, -(t.wy - cy)); z = (t.wz - base[2]) / U
            t.paint(t.ramp(np.clip(t.n[:, 2] * .5 + .5, 0, 1), [(0, MAG_D), (.5, MAG), (1, '#ff4c9b')]))
            f = np.sin(z * 26 + 2.2 * np.sin(an * 2 + .5) + an * 1.0)          # three long folds that wind round
            t.shade(.42, sstep(f, .55, 1.), '#5a0848').raise_(-.008, sstep(f, .3, 1.))
            t.light(.16, sstep(f, -.6, -1.), '#ffc0dc')
            t.shade(.5, sstep(t.hollow, .25, .85), '#5a0848')
        s.add(g.brush(roll).rigid('chest'))
        # one broad tail, to his left: it leaves the back free
        p = np.array([(.16, .30, .20), (.62, .74, .34), (1.24, 1.12, .16), (1.92, 1.42, -.26), (2.58, 1.74, -.78), (3.20, 2.14, -1.22)]) * k
        p[0] = (.14, .30, .20)
        if stretch:                                                  # the wind has it: long and nearly level
            p = p * [1.05, 1.35, .40] + [0, 0, .10]
        kw = 1 + .9 * max(k - 1.2, 0)
        w = [(0, .20 * U), (.12, .38 * U), (.5, .56 * kw * U), (.9, .74 * kw * U), (1, .74 * kw * U)]
        s.ribbon_('scarfL', c + p * U, A(-.30, -.10, 1), w, s.scarf_art(1), slant=.22, lag=.5)

    def scarf_art(s, q):
        U = s.U

        def art(t, S):
            t.paint(t.ramp(S.v, [(0, MAG_D), (.18, MAG), (.7, '#ee2c88'), (1, '#ff4c9b')]))
            f = np.sin(S.u * 5.2 + 1.6 * np.sin(S.v * 5 + q)) * sstep(S.v, 0, .2)                              # long folds that open towards the end
            t.shade(.40, sstep(f, .45, 1.) * (1 - .55 * S.v), '#5a0848').raise_(-.010, sstep(f, 0, 1))
            t.light(.20, sstep(f, -.5, -1.), '#ffc0dc')
            e = S.L - S.z
            t.paint(WHITE, t.band(e, .30 * U, .15 * U)); t.paint(BLACK, t.band(e, .46 * U, .065 * U)); t.paint(BLACK, t.band(e, .14 * U, .065 * U))
            t.shade(.35, 1 - S.out, '#5a0848')
        return art

    def cloth_(s, name, fn, at, nb, parent, art, nu=16, nv=18, th=.02, soft=None, away=(0, 1, 0), v0=.04, bevel=.05):
        """Cloth: a slate on chains of bones; at = [u, ...] where the chains hang, nb bones each. soft: how it swings."""
        fn = outward(fn, away)
        g = slate(fn, nu, nv, th, art, bevel, 180, 'cloth')
        ch = []
        for i, u in enumerate(at):
            vs = np.linspace(v0, 1, nb + 1)
            pts = fn(np.full((nb + 1, 1), float(u)), vs[:, None])[:, 0]
            ch.append(s.chain(f'{name}{"abcde"[i]}', list(pts), parent))
            s.soft.append(dict(dict(bones=ch[-1], w=.40, gain=.8, amp=3., phase=i * .7, most=40), **(soft or {})))
        uu, vv = g.uv.T
        f = np.clip((vv - v0) / (1 - v0), 0, 1) * nb
        w = {parent: 1 - sstep(f, 0, .5)}
        for i, C in enumerate(ch):
            x = np.interp(uu, at, np.eye(len(at))[i]) if len(at) > 1 else np.ones(len(uu))
            for j, b in enumerate(C):
                a = sstep(f, 0, .5) if j == 0 else sstep(f, j - .5, j + .5)
                e = sstep(f, j + .5, j + 1.5) if j < nb - 1 else 0
                w[b] = a * (1 - e) * x
        g.w = ('map', w, 0)
        return s.add(g)

    def ribbon_(s, name, P, nrm, w, art, slant=0., lag=0., nb=4, parent='chest'):
        P = np.asarray(P, float); C = spline(P, 10)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); d /= d[-1]
        T, S0, N0 = frame_along(C, nrm)

        def fn(u, v):
            sh = np.shape(v); uu, vv = np.ravel(u), np.ravel(v) * (1 + slant * np.ravel(u) * np.ravel(v) ** 4 * .5)
            ex = np.maximum(vv - 1, 0); vv = np.minimum(vv, 1)
            g_ = lambda Q: np.stack([np.interp(vv, d, Q[:, k]) for k in range(3)], 1)
            ww = pchip([q[0] for q in w], [q[1] for q in w], vv)
            r = g_(C) + g_(T) * (ex * 1.2 * s.U * 2)[:, None] + g_(S0) * (uu * ww)[:, None] + g_(N0) * (.055 * s.U * sin(uu * 4.4 + 1.4 * vv * 3) * sstep(vv, 0, .3))[:, None]
            return r.reshape(*sh, 3)
        s.cloth_(name, fn, [0], nb, parent, art, 10, 18, .014 * s.U, dict(phase=lag, gain=1.0, amp=5.), nrm)

    def cape_paint(s, sign=True, trim=GOLD_, inner=(MAG_D, MAG), folds=3.0, size=.95, at=.60, body=(WHITE_L, WHITE, '#cfc8e0')):
        """A long cape: soft folds, a broad border, his emblem in the middle, the lining magenta."""
        U = s.U

        def art(t, S):
            t.paint(t.ramp(S.v, [(0, body[0]), (.5, body[1]), (1, body[2])]))
            f = np.cos(S.u * folds * pi)
            t.shade(.36, sstep(-f, .2, 1.) * sstep(S.v, .05, .5), '#7a5fb0'); t.light(.2, sstep(f, .6, 1.))
            t.paint(t.ramp(S.v, [(0, trim), (1, trim)]) if trim != GOLD_ else t.ramp(f, [(-1, GOLD_D), (0, GOLD_), (1, GOLD_L)]), t.soft(.17 * U - S.d))
            t.paint(BLACK, t.band(S.d, .20 * U, .06 * U)); t.paint(MAG, t.band(S.d, .32 * U, .075 * U))
            if sign:
                e = emblem(s.form, S.x / (size * U), -(S.z - at * S.L) / (size * U)) * size * U
                t.paint(BLACK, t.soft(e + .07 * U)); t.paint(trim, t.soft(e))
            t.paint(t.ramp(S.v, [(0, inner[0]), (1, inner[1])]), 1 - S.out)
            t.shade(.3, (1 - S.out) * sstep(f, .2, 1), '#5a0848')
        return art

    def big_hands(s, k):
        """Fists nearly a head long: they carry the weapons."""
        for q, i in ((1, '.L'), (-1, '.R')):
            wr = s.P['wrist'] * [q, 1, 1]
            w = sstep(s.C.hand, -3.5, 2.) * (s.C.x * q > 0)
            s.V = s.V + (s.V - wr) * ((k - 1) * w)[:, None]
            g, ax, pn = s.grip[q]
            s.grip[q] = (wr + (g - wr) * k, ax, pn)
        s._n = None

    def slim_(s, k):
        """Thighs of a runner, not of a weightlifter: narrower round their own bone, full at the hip."""
        for q in (1, -1):
            a, b = s.P['thigh'] * [q, 1, 1], s.P['knee'] * [q, 1, 1]; d = b - a; L2 = d @ d
            t_ = ((s.V - a) @ d) / L2; ax = a + np.clip(t_, 0, 1)[:, None] * d
            w = sstep(s.C.leg, -2., 3.) * (s.C.x * q > 0) * sstep(t_, .0, .25) * (1 - sstep(t_, .85, 1.05))
            s.V = s.V + (ax - s.V) * ((1 - k) * w)[:, None]
        s._n = None

    # -- limbs
    def limb_(s, name, u, t, off, smooth_=4):
        """Points round a limb on a calm hull: u = angle (0 = front, + outwards), t along it 0..1, off metres."""
        key = '_l_' + name
        if key not in s.__dict__:
            aa, tt = np.linspace(-pi, pi, 25), np.linspace(-.02, 1.02, 22)
            G, Q = np.meshgrid(aa, tt)
            P = s.limb(name, np.clip(Q, .03, .97), G, 0.)
            n, q = name.split('.'); q = 1 if q == 'L' else -1
            o, e = (s.P[k] * [q, 1, 1] for k in s.LIMB[n])
            d = unit(e - o); f = unit(FRONT - d * np.dot(FRONT, d)); sd = np.cross(d, f) * q
            r = np.einsum('ijk,ijk->ij', P - o, np.cos(G)[..., None] * f + np.sin(G)[..., None] * sd)
            for _ in range(smooth_):
                m_ = r.copy(); m_[:, 1:-1] = (r[:, :-2] + r[:, 2:]) / 2; m_[:, 0] = m_[:, -1] = (r[:, 1] + r[:, -2]) / 2; m_[1:-1] = (m_[1:-1] * 2 + r[:-2] + r[2:]) / 4
                r = np.maximum(r, m_) * .5 + m_ * .5
            s.__dict__[key] = (aa, tt, r, o, e, d, f, sd)
        aa, tt, r, o, e, d, f, sd = s.__dict__[key]
        u, t, off = np.broadcast_arrays(np.asarray(u, float), np.asarray(t, float), np.asarray(off, float))
        i = np.clip((u - aa[0]) / (aa[1] - aa[0]), 0, len(aa) - 1.001); j = np.clip((t - tt[0]) / (tt[1] - tt[0]), 0, len(tt) - 1.001)
        i0, j0 = i.astype(int), j.astype(int); fi, fj = i - i0, j - j0
        rr = (r[j0, i0] * (1 - fi) + r[j0, i0 + 1] * fi) * (1 - fj) + (r[j0 + 1, i0] * (1 - fi) + r[j0 + 1, i0 + 1] * fi) * fj + off
        return o + (e - o) * t[..., None] + rr[..., None] * (np.cos(u)[..., None] * f + np.sin(u)[..., None] * sd)

    def guard_(s, name, bone, top, bot, span, off, art, turn=0., nu=16, nv=11, th=.055):
        """A plate round a limb: top(au), bot(au) = where it begins and ends along the limb (au 0 middle .. 1 rim), span half its angle, off(u, v) heads."""
        U = s.U
        fn = lambda u, v: s.limb_(name, u * span + turn, top(np.abs(u)) + (bot(np.abs(u)) - top(np.abs(u))) * v, (off(u, v) if callable(off) else off) * U)
        n, q = name.split('.'); q = 1 if q == 'L' else -1
        aw = fn(np.array([[0.]]), np.array([[.5]]))[0, 0] - s.limb_(name, 0, .5, 0) * 0 - (s.P[s.LIMB[n][0]] + s.P[s.LIMB[n][1]]) / 2 * [q, 1, 1]
        return s.add(slate(outward(fn, aw), nu, nv, th * U, art, bevel=.07), bone)

    def boot_(s, q):
        U, P, n = s.U, s.P, '.L' if q > 0 else '.R'
        an, to = P['ankle'] * [q, 1, 1], P['toe'] * [q, 1, 1]
        d = unit((to - an) * [1, 1, 0]); Lf = np.linalg.norm((to - an)[:2]); k = U
        st = [(-.34 * k, .07 * k, .10 * k, 0, .13 * k), (-.20 * k, .15 * k, .20 * k, 0, .21 * k), (.0, .17 * k, .27 * k, 0, .27 * k), (.28 * k, .18 * k, .20 * k, 0, .19 * k), (Lf + .06 * k, .20 * k, .125 * k, 0, .118 * k), (Lf + .26 * k, .14 * k, .080 * k, 0, .08 * k), (Lf + .42 * k, .025 * k, .03 * k, 0, .045 * k)]
        g = pod(st, 24, 2.0, 4, .03 * k)
        v = g.v.copy(); v[:, 1] = np.maximum(v[:, 1], .004)
        g.p0 = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
        o = an * [1, 1, 0]
        g.v = o + np.outer(v[:, 0], np.cross(d, UP)) * -1 + np.outer(v[:, 2], d) + np.outer(v[:, 1], UP)
        if sum(np.dot(g.v[f[0]], np.cross(g.v[f[j]], g.v[f[j + 1]])) for f in g.f for j in range(1, len(f) - 1)) < 0:
            g.f = [f[::-1] for f in g.f]

        def foot(t):
            c = s.shoe
            t.paint(tone3(t, c)); y = -t.y
            t.paint(tone3(t, (BLACK_D, BLACK, BLACK_L)), t.soft(-.10 * U + .5 * (t.z - .2 * U) - y))                  # black heel and ankle
            for e in (.10, .34, .58):                                # lames over the instep, pointing to the toe
                d = y - (e * U + .30 * (.25 * U - t.z)) + .5 * np.abs(t.x)
                t.shade(.45, np.exp(-np.maximum(-d, 0) / (.05 * U)) * (d < 0) * (y < Lf + .2 * U), HOLLOW); t.paint(s.trim_, t.soft(.026 * U - np.abs(d - .02 * U)))
            t.light(.25, t.soft((.035 * U - np.abs(t.x))) * (t.n[:, 2] > .2))
            sole = t.soft(.055 * U - t.z); t.paint(BLACK_D, sole)
            fall(t, s.H, .24)
        s.add(g.use('bone').brush(foot), 'foot' + n)

        def art(t, S):                                               # the shaft: white, a black cut down the middle, light along the edge
            t.paint(tone3(t, (WHITE_D, WHITE, WHITE_L)))
            cut(t, t.band(S.d, .075 * U, .03 * U), .005, .5)
            m_ = t.soft((.10 * (1 - S.v) + .035) * U - np.abs(S.x)) * t.soft(S.d - .14 * U)
            t.paint(BLACK, m_).raise_(-.005, m_); t.paint(MAG, t.soft(.03 * U - np.abs(S.x)) * t.soft(S.d - .22 * U))
            fall(t, s.H, .30); t.paint(BLACK_D, 1 - S.out)
        s.guard_('shin' + n, 'shin' + n, lambda a: -.02 + .20 * a ** 1.3, lambda a: .97 - .05 * a, 3.06, lambda u, v: .022 + .030 * np.exp(-((v - .06) / .12) ** 2) * (1 - np.abs(u)), art)

    def thigh_(s, q):
        """Two plates on the outside of the thigh, the upper one over the lower: they give the long black leg a build."""
        U, n = s.U, '.L' if q > 0 else '.R'
        dark = ('#2c2540', '#4d4463', '#7d719a')

        def art(t, S):
            t.paint(tone3(t, dark)); e = t.soft(.065 * U - S.d)
            t.paint(tone3(t, (WHITE_D, WHITE, WHITE_L)), e).raise_(.003, e); cut(t, t.band(S.d, .09 * U, .028 * U), .005, .7)
            t.paint(MAG, t.soft(.028 * U - np.abs(S.x)) * t.soft(S.d - .13 * U))
            fall(t, s.H, .22); t.paint(BLACK_D, 1 - S.out)
        s.guard_('thigh' + n, 'thigh' + n, lambda a: .25 + .08 * a ** 1.3, lambda a: .64 - .20 * a ** 1.2, 1.0, lambda u, v: .100 + .015 * v + .045 * np.abs(u) * (1 - v), art, turn=.80, nu=12, nv=10, th=.040)
        s.guard_('thigh' + n, 'thigh' + n, lambda a: .52 + .02 * a, lambda a: .90 - .20 * a ** 1.2, 1.05, lambda u, v: .040 + .030 * v, art, turn=.80, nu=12, nv=8, th=.038)

    def wrap_(s, q):
        """White wrap of the forearm, ending in a point at the elbow."""
        U, n = s.U, '.L' if q > 0 else '.R'

        def art(t, S):
            t.paint(tone3(t, (WHITE_D, WHITE, WHITE_L)))
            cut(t, t.band(S.d, .07 * U, .028 * U), .004, .5)
            m_ = t.band(S.v, .74, .13); t.paint(BLACK, m_); t.paint(MAG, t.soft(.030 * U - np.abs(S.x)) * t.soft(S.d - .10 * U))
            fall(t, s.H, .1); t.paint(BLACK_D, 1 - S.out)
        s.guard_('fore' + n, 'fore' + n, lambda a: -.04 + .26 * a ** 1.2, lambda a: .97 + 0 * a, 2.6, .028, art, turn=2.0, nv=10, th=.035)

    # -- the long coat: a closed outline, calm big faces, the pattern painted on the cloth
    def coat_(s, body, skirt, sleeve, length=4.0, flare=.95, gap=.0, z0=99, off=.10, prefix='sk', pleats=9, hem=None, cuff=.30, upper=True, deep=.045):
        """A coat from the neck to the ankles. body, skirt, sleeve: painters that see the monster at rest (t.wx t.wy t.wz) or the sleeve's own Sheet."""
        U = s.U
        if upper:
            def trunk(u, v):
                z = 135.5 - 38.5 * v
                return s._chest(u * pi * .995 + 1e-4, z, (.105 + .035 * np.exp(-((v - .28) / .25) ** 2) + .02 * v) * U)
            g = slate(outward(trunk, FRONT), 40, 13, .035 * U, None, bevel=.02, sharp=180, mat='cloth')
            zc = g.v[:, 2]; a = sstep(zc, s.P['waist'][2] - .1 * U, s.P['chest'][2] + .3 * U); b = 1 - sstep(zc, s.P['hips'][2], s.P['waist'][2] + .2 * U)
            weigh(g, chest=a, hips=b * (1 - a), spine=(1 - a) * (1 - b))
            s.add(g.brush(body))
            for q, n in ((1, '.L'), (-1, '.R')):
                up = lambda u, v, n=n: s.limb_('upper' + n, u * 3.13, -.10 + 1.18 * v, (.055 + .02 * sin(pi * v)) * U)
                fo = lambda u, v, n=n: s.limb_('fore' + n, u * 3.13 + 2., -.10 + 1.10 * v, (.085 + cuff * v ** 2.2) * U)
                for nm, fn in (('upper', up), ('fore', fo)):
                    aw = fn(np.array([[0.]]), np.array([[.5]]))[0, 0] - (s.P[s.LIMB[nm][0]] + s.P[s.LIMB[nm][1]]) / 2 * [q, 1, 1]
                    h = slate(outward(fn, aw), 18, 8, .03 * U, (lambda t, S, nm=nm, q=q: sleeve(t, S, nm, q)), bevel=.03, sharp=180, mat='cloth')
                    s.add(h, nm + n)
        if skirt:
            s.skirt(z0, length, flare, hem=hem, gap=gap, pleats=pleats, deep=deep, off=off, col='#ffffff', trim=None, inside='#000000', prefix=prefix, nb=12, thick=.03, seg=72)
            s.parts[-1].brush(skirt); s._grow = getattr(s, '_grow', []) + [f'{prefix}{i}' for i in range(12)]

    def mantle_(s, art, rx=1.40, drop=1.0, name='ar_mantle', open_=2.52, tail=0., frm=(0, 1.2, 1.4), lift=0.):
        """A short cape that lies on both shoulders and falls over the arms, open in front so that the heart is seen."""
        U = s.U; o = s.P['neck'] / U; sh = s.P['shoulder'][2] / U; w = s.P['shoulder'][0] / U
        rr = [.36, .62, w + .12, w + .40, rx * .97, rx]; zz = [.52, .42, .34, .10, -.40 * drop, -drop]; vv = [0, .16, .40, .60, .82, 1.]

        def fn(u, v):
            a = pi + u * open_; r, z = pchip(vv, rr, np.ravel(v)).reshape(np.shape(v)), pchip(vv, zz, np.ravel(v)).reshape(np.shape(v))
            e = lambda x, p: np.sign(x) * np.abs(x) ** p
            f = np.maximum(-cos(a), 0)                                   # towards the breast it lies flatter
            y = -cos(a) * (.36 + (r - .36) * np.where(cos(a) > 0, .62, .62 + .30 * f))
            z = z - tail * f ** 3 * v ** 2 - .55 * np.maximum(cos(a), 0) * np.minimum(v * 1.6, 1) - .28 * np.maximum(-cos(a), 0) * np.minimum(v * 2, 1) * (v < 2)
            return np.stack([e(sin(a), .88) * r, y + o[1] + .06, z + sh + lift + .045 * np.cos(a * 7) * v ** 2], -1) * U
        g = slate(outward(fn, (0, 1, 0)), 36, 11, .045 * U, art, bevel=.03, sharp=180, mat='cloth')
        s.shell_(name, 'chest', g, frm=A(*frm) * s.H, away=(0, 0, 1))
        return s.parts[-1]

    def unfold(s, K, f0, f1, out=False, extra=()):
        """The cloth of a form grows out of the waist and the shoulders while the armour comes, and sinks back when he is beaten."""
        a, b = (1., .01) if out else (.01, 1.)
        for n in [*getattr(s, '_grow', ()), *extra]:
            for f, v in ((0, a), (f0, a), (f1, b)):
                K.setdefault(f, {}).setdefault(n, {})['scale'] = v
            if out:
                K.setdefault(200, {})
        K.pop(200, None)
        return K

    @staticmethod
    def turned(t, cy=0.):
        """-> angle round the body (0 front, + his left)"""
        return np.arctan2(t.wx, -(t.wy - cy))

    # -- the armour kit: plates that follow the muscles, one trim line, gems of one cut
    def plate(s, c=None, trim=None, tw=.055, art=None, both=True, engrave=0., gleam=-.30, tip=None, deep=.55):
        """The painter of grown armour: deep colour, a narrow bright band a third of the way in, a dark core, one trim line on the edge, light from above.
        engrave: distance (heads) of a cut line that follows the rim, for breast and head only."""
        c, U = c or s.c2, s.U
        tr = {WHITE: (WHITE_D, WHITE, WHITE_L), GOLD_: (GOLD_D, GOLD_, GOLD_L)}.get(trim or s.trim_, (trim or s.trim_,) * 3)

        def fn(t, S):
            o = np.ones_like(S.out) if both else S.out
            t.paint(tone3(t, c))
            if tip is not None:
                t.paint(tone3(t, tip), sstep(S.v, .35, 1.) * .9)
            t.shade(deep, sstep(S.v, .15, 1.) * .55 + np.exp(-((S.u - .42) / .26) ** 2) * .55, s.hollow_)
            t.light(.62, np.exp(-((S.u - gleam) / .085) ** 2) * sstep(S.d, .06 * U, .14 * U) * (1 - .6 * S.v), '#ffffff')
            t.light(.22, np.exp(-((S.u - gleam) / .26) ** 2) * (1 - .5 * S.v), c[2])
            t.shade(.55, t.band(S.d, (tw + .045) * U, .05 * U, .03 * U), s.hollow_)
            if engrave:
                l = t.band(S.d, engrave * U, .036 * U); cut(t, l, .006, .75); t.light(.30, t.band(S.d, (engrave - .032) * U, .022 * U), '#ffffff')
            e = t.soft(tw * U - S.d); t.paint(tone3(t, tr), e).raise_(.004, e)
            if art:
                art(t, S)
            fall(t, s.H, .30)
            t.paint(BLACK_D, 1 - o)
        return fn

    def gem_(s, name, p, n, up=UP, size=.15, tall=1.7, col=LIT, set_=True):
        """One long six-sided stone in a setting: brow, shoulder, belt, hand, hilt. All alike."""
        U = s.U; p, n = np.asarray(p, float), unit(n); R = size * U
        a = np.arange(6) * pi / 3 + pi / 6
        ring_ = lambda r, z: np.stack([r * cos(a), r * sin(a) * tall, np.full(6, z)], 1)
        if set_:
            g = _stitch([ring_(1.35 * R, -.4 * R), ring_(1.35 * R, .12 * R), ring_(1.05 * R, .30 * R)], True, 20)
            tr = (GOLD_D, GOLD_, GOLD_L) if s.trim_ == GOLD_ else (WHITE_D, WHITE, WHITE_L)
            s.add(g.aim(p, n, up).use('metal').brush(lambda t: t.paint(tone3(t, tr))), name)
        g = _stitch([ring_(1.02 * R, .1 * R), ring_(.98 * R, .32 * R), ring_(.52 * R, .62 * R)], True, 12)

        def art(t):
            f = np.clip(t.x / R * .5 + t.y / (R * tall) * .5, -1, 1)                    # two halves of the cut, one lit
            t.paint(t.ramp(f, [(-1, '#ffd0e8'), (-.25, '#ff6fb8'), (.1, col), (1, MAG_D)]))
        s.add(g.aim(p, n, up).use('glow:' + LIT).brush(art), name)
        if name in s.ar:
            pass

    def cuirass(s, c=None, c_low=None, belly=2, back=True, keel=.13, wide=1.0, art=None, frm=1.7):
        """Breast and back in one wedge each, three lames down to the waist: the body itself, not a thing hung on it."""
        U = s.U; H = s.H

        def breast(u, v):
            au = np.abs(u)
            top = 133.5 - 3.5 * np.maximum(1 - au * 3, 0) + 1.2 * au
            bot = 102.5 + 10.5 * au ** 1.10
            z = top + (bot - top) * v
            return s._chest(u * 1.62, z, (.13 + keel * np.maximum(1 - au / .20, 0) + .05 * v * wide) * U)
        s.shell_('ar_breast', 'chest', slate(outward(breast, FRONT), 18, 12, .06 * U, s.plate(c, engrave=.20, art=art), bevel=.05), frm=A(0, -frm, .2) * H, away=FRONT)
        if back:
            def bk(u, v):
                au = np.abs(u)
                z = 134.5 + (108 - 9 * (1 - au) - 134.5) * v
                return s._chest(pi + u * 1.45, z, (.13 + .10 * np.maximum(1 - au / .22, 0)) * U)
            s.shell_('ar_breast', 'chest', slate(outward(bk, (0, 1, 0)), 14, 10, .06 * U, s.plate(c), bevel=.05))
        for i in range(belly):
            z0 = 108.5 - 5.0 * i

            def lame(u, v, z0=z0, i=i):
                au = np.abs(u)
                return s._chest(u * (1.50 - .06 * i), z0 - 7.4 * v - 3.4 * (1 - au) ** 1.3 * v + 1.0 * au, (.105 - .014 * i + .045 * np.maximum(1 - au / .2, 0) + .02 * v) * U)
            s.shell_('ar_belly', 'spine', slate(outward(lame, FRONT), 14, 4, .045 * U, s.plate(c_low or c, tw=.045), bevel=.05), frm=A(0, -frm, -.2) * H, away=FRONT)

    def belt_(s, c=None, tassets=((.42, 1.25, .40), (1.35, 1.65, .52)), front=1.15, gem=False, spread=.30):
        """A hip ring that dips to a point, long leaves that hang from it: (angle, length, width) on each side, and one in front."""
        U, H = s.U, s.H

        def ring_(u, v):
            au = np.abs(u)
            z = 98.5 - 6.5 * v - 4.2 * np.maximum(1 - au / .30, 0) * v
            return s._chest(u * pi * .985, z, (.10 + .05 * np.maximum(1 - au / .12, 0)) * U)
        s.shell_('ar_belt', 'hips', slate(outward(ring_, FRONT), 26, 4, .06 * U, s.plate(c), bevel=.06), frm=A(0, -1.5, -.3) * H, away=FRONT)
        P0 = s._chest(np.array([0.]), np.array([91.]), .17 * U)[0]
        if gem:
            s.gem_('ar_belt', P0 + A(0, -.01, .10) * U, (0, -1, .1), size=.12)
        if front:
            P = [P0 + A(0, 0, .02) * U, P0 + A(0, -.10, -front * .45) * U, P0 + A(0, -.06, -front) * U]
            s.shell_('ar_belt', 'hips', blade(P, FRONT, [(0, .16 * U), (.45, .26 * U), (1, .01 * U)], th=.045 * U, ridge=.05 * U, nu=6, nv=8, art=s.plate(c, both=True)))
        for q, n in ((1, '.L'), (-1, '.R')):
            for a, L, w in tassets:
                o = A(q * sin(a), -cos(a), 0)
                p = s._chest(np.array([q * a]), np.array([95.]), .13 * U)[0]
                P = [p, p + (o * (.16 + spread * .4) - UP * L * .40) * U, p + (o * (.26 + spread) - UP * L * .78) * U, p + (o * (.20 + spread * 1.5) - UP * L) * U]
                g = blade(P, o + UP * .25, [(0, w * .72 * U), (.35, w * U), (.75, w * .62 * U), (1, .01 * U)], th=.05 * U, cup=.32, ridge=.06 * U, nu=8, nv=10, art=s.plate(c))
                s.shell_('ar_tas' + n if a > .9 else 'ar_tasf' + n, 'thigh' + n, g, at=p, frm=A(q * 1.7, -.3, .0) * H, away=o)

    def pauldron_(s, q, L=1.9, w=.80, up=1.0, c=None, lame=True, gem=True, back=.25, c_low=None):
        """A shoulder that grows out of the breast: one great blade up and out, a second one down over the arm."""
        U, H, n = s.U, s.H, '.L' if q > 0 else '.R'
        o = s.P['shoulder'] * [q, 1, 1] / U
        P = o + np.array([(-.50 * q, .0, .34), (q * .26 * L / 1.9, -.04, .66), (q * .60 * L, .04, .72 + .30 * up), (q * .92 * L, back, .62 + up * .95)])
        g = blade(P * U, (q * -.28, -.18, 1), [(0, w * .55 * U), (.30, w * U), (.66, w * .66 * U), (1, .01 * U)], th=.07 * U, cup=.52, ridge=.12 * U, nu=10, nv=14, art=s.plate(c, engrave=.17))
        s.shell_('ar_sho' + n, 'chest', g, frm=A(q * 1.6, .5, 1.0) * H, away=(q * .5, 0, 1))
        if gem:
            s.gem_('ar_sho' + n, (P[1] + A(q * .10, -.05, .19)) * U, (q * .15, -.35, 1), (q, 0, .3), size=.13)
        if lame:
            P = o + np.array([(q * .0, -.02, .34), (q * .52, -.02, .36), (q * .92, .02, -.05), (q * 1.05, .10, -.78)])
            g = blade(P * U, (q * .7, -.1, .8), [(0, w * .45 * U), (.35, w * .74 * U), (.7, w * .55 * U), (1, .01 * U)], th=.055 * U, cup=.50, ridge=.06 * U, nu=8, nv=10, art=s.plate(c_low or c))
            s.shell_('ar_arm' + n, 'upper' + n, g, frm=A(q * 1.8, .1, .5) * H, away=(q, 0, .4))

    def vambrace_(s, q, c=None, elbow=.95, w=.24, c_el=None):
        """Closed plate round the forearm with a blade that runs out over the elbow, and a plate on the back of the hand."""
        U, H, n = s.U, s.H, '.L' if q > 0 else '.R'

        def tube_(u, v):
            au = np.abs(u); t0 = .02 + .10 * au; t1 = .97
            return s.limb_('fore' + n, u * 3.06 + 2.0, t0 + (t1 - t0) * v, (.060 + .06 * (1 - v) ** 2 + .05 * np.exp(-((v - 1) / .10) ** 2) + .035 * np.maximum(1 - au / .2, 0)) * U)
        wr, el = (s.P[k] * [q, 1, 1] / U for k in ('wrist', 'elbow'))
        d = unit(el - wr); o = unit(A(q * .75, .30, .55) - d * (A(q * .75, .30, .55) @ d))
        s.shell_('ar_fore' + n, 'fore' + n, slate(outward(tube_, o), 16, 7, .045 * U, s.plate(c), bevel=.05), frm=A(q * 1.7, .3, .6) * H, away=o)
        if elbow:
            P = np.array([wr + d * .35 + o * .26, el + o * .40 - d * .15, el + o * .55 + d * .45 * elbow, el + o * .95 * elbow + d * 1.05 * elbow])
            s.shell_('ar_fore' + n, 'fore' + n, blade(P * U, np.cross(d, o) * q, [(0, .03 * U), (.4, w * U), (.65, w * .85 * U), (1, .01 * U)], [(0, .03 * U), (.5, .10 * U), (1, .01 * U)], th=.05 * U, ridge=.05 * U, nu=6, nv=12, art=s.plate(c_el or c)))
        g_, ax, pn = s.grip[q]
        k = -unit(pn); pa = s.P['palm'] * [q, 1, 1]; dh = unit(pa - wr * U)
        P = [wr * U + k * .12 * U, pa + k * .30 * U - dh * .05 * U, pa + k * .22 * U + dh * .30 * U]
        s.shell_('ar_hand' + n, 'hand' + n, blade(P, k, [(0, .15 * U), (.6, .27 * U), (1, .10 * U)], th=.05 * U, cup=.35, ridge=.05 * U, nu=6, nv=7, art=s.plate(c)), frm=A(q * 1.7, .3, .4) * H, away=k)

    def leg_(s, q, c=None, knee=.62, cuisse=True, wing=0., c_top=None, c_knee=None):
        """Greave that follows the calf, a knee like an arrow, a thigh plate that ends in a point above it."""
        U, H, n = s.U, s.H, '.L' if q > 0 else '.R'

        def greave(u, v):
            au = np.abs(u); f = np.maximum(1 - au / .30, 0)
            t0 = .14 - .14 * f; t1 = .90 + .12 * np.maximum(1 - au / .25, 0)
            return s.limb_('shin' + n, u * 3.06, t0 + (t1 - t0) * v, (.085 + .12 * f ** 1.3 * (1 - .35 * v) + .09 * np.exp(-((v - 1) / .14) ** 2) + .05 * np.exp(-((v - .30) / .25) ** 2)) * U)
        s.shell_('ar_shin' + n, 'shin' + n, slate(outward(greave, FRONT), 18, 11, .045 * U, s.plate(c), bevel=.045), frm=A(q * 1.4, -1.0, .1) * H, away=FRONT)
        kn, an = (s.P[k] * [q, 1, 1] / U for k in ('knee', 'ankle'))
        P = np.array([kn + A(q * .02, -.36, -.62), kn + A(q * .04, -.50, -.10), kn + A(q * .10, -.52, .28), kn + A(q * .18, -.44, .22 + knee)])
        s.shell_('ar_shin' + n, 'shin' + n, blade(P * U, (q * .15, -1, 0), [(0, .02 * U), (.38, .27 * U), (.62, .24 * U), (1, .01 * U)], th=.055 * U, cup=.45, ridge=.10 * U, nu=8, nv=11, art=s.plate(c_knee or c)))
        if wing:
            P = np.array([kn + A(q * .30, .05, -.70), kn + A(q * .52, .30, -.10), kn + A(q * .80, .70, .45 * wing), kn + A(q * 1.15, 1.10, 1.05 * wing)])
            s.shell_('ar_shin' + n, 'shin' + n, blade(P * U, (q * .8, -.5, .35), [(0, .05 * U), (.35, .27 * U), (.7, .19 * U), (1, .01 * U)], th=.05 * U, ridge=.05 * U, nu=6, nv=10, art=s.plate(c_knee or c)))
        if cuisse:
            def cu(u, v):
                au = np.abs(u); t0 = .16 + .10 * au; t1 = .92 - .26 * au ** 1.1
                return s.limb_('thigh' + n, u * 1.95 + .30, t0 + (t1 - t0) * v, (.075 + .07 * np.maximum(1 - au / .22, 0) + .03 * v) * U)

            def lames(t, S):                                         # two lames cut into the plate, their rims lit, and a keel stroke in the trim
                for a_ in (.30, .56):
                    d = S.z - a_ * S.L + .55 * np.abs(S.x); o_ = t.soft(S.d - .05 * U)
                    t.shade(.60, o_ * (d > 0) * np.exp(-np.maximum(d, 0) / (.09 * U)), HOLLOW); t.paint(s.trim_, o_ * t.soft(.024 * U - np.abs(d))).raise_(.004, o_ * t.soft(.024 * U - np.abs(d)))
            s.shell_('ar_thi' + n, 'thigh' + n, slate(outward(cu, FRONT), 13, 8, .05 * U, s.plate(c_top or c, art=lames), bevel=.05), frm=A(q * 1.5, -1.0, .1) * H, away=FRONT)

    def collar_(s, c=None, h=.62, open_=2.25, flare=.34):
        """A standing collar: the head sits in it, not on a free neck."""
        U = s.U; o = s.P['neck'] / U

        def fn(u, v):
            a, au = pi + u * open_, np.abs(u)
            r = .52 + flare * v ** .8; z = -.02 + (h * (.55 + .75 * au ** 2.2)) * v
            return (o + np.stack([sin(a) * r * 1.10, .02 - cos(a) * r, z + 0 * a], -1)) * U
        s.shell_('ar_breast', 'chest', slate(outward(fn, (0, 1, 0)), 20, 6, .05 * U, s.plate(c), bevel=.05))

    def helm_(s, c=None, brow=.16, cheek=True, art=None):
        """The shell of the head: a hard brow that stands over the eyes, cheek blades beside the mask. The mask stays his."""
        U = s.U

        def cap(u, v):
            au = np.abs(u)
            phi = 15 + 30 * sstep(au, .0, .62) * (1 - v) - 34 * sstep(au, .62, .98) * (1 - v) + 165 * v
            az, el = s.over(u * (1.26 - .16 * v), phi)
            return az, el, .055 + brow * np.exp(-((v - .02) / .055) ** 2) * (1 - .35 * au) + .05 * np.maximum(1 - au / .12, 0)
        s.cap_(cap, s.plate(c, tw=.05, engrave=.13, art=art), nu=20, nv=14)
        if cheek:
            for q in (1, -1):
                P = [s.hd(q * .72, -.95, .06), s.hd(q * 1.12, -.52, .10), s.hd(q * 1.38, -.06, .12), s.hd(q * 1.62, .30, .22)]
                s.shell_('ar_crest', 'head', blade(P, A(q, -.35, 0), [(0, .01 * U), (.4, .15 * U), (.8, .13 * U), (1, .02 * U)], th=.04 * U, ridge=.03 * U, nu=6, nv=9, art=s.plate(c, tw=.04)))

    def sword(s, name, z0, z1, w, d, c=None, core=True, q=-1, frm=None, prof=None, art=None):
        """A diamond blade in the hand: z0..z1 along the thumb (heads), half width w towards the rival, half thickness d. A line of his light runs in its middle."""
        U = s.U
        prof = prof or [(0, .55), (.06, .85), (.16, .70), (.60, .62), (.86, .52), (1, .01)]
        g = pod([((z0 + (z1 - z0) * a) * U, max(d * b, .012) * U, w * b * U) for a, b in prof], 12, 1.05, 1, .004 * U, sharp=28)
        col = c or (WHITE_D, '#dfe3f2', WHITE_L)

        def fn(t):
            v = (t.z / U - z0) / (z1 - z0); b = np.interp(v, [p[0] for p in prof], [p[1] for p in prof]) * w * U
            y = np.abs(t.y) / np.maximum(b, 1e-4)
            t.paint(tone3(t, col)); t.shade(.45, sstep(y, .72, .30), '#4a3f86')
            e = t.soft((y - .80) * b); t.paint('#ffffff', e * .85)
            if core:
                t.paint(BLACK_D, t.soft((.20 - y) * b) * (v < .84)); t.paint(LIT, t.soft((.115 - y) * b) * (v < .82)); t.paint('#ffd0e8', t.soft((.045 - y) * b) * (v < .80))
            if art:
                art(t, v, y)
        s.hand_(name, g.use('metal'), fn, q, frm, away=s.frame(q)[1][0])

    # -- armour that comes and goes
    def shell_(s, name, parent, g, art=None, at=None, frm=None, away=None):
        """One armour shell on a bone of its own. at: its pivot (default: its middle); frm: from where it flies in (metres, seen from its place);
        several parts may share a name. art(t, S) for a slate, art(t) for a pod."""
        if art:
            g.brush(art)
        if name not in s.ar:
            c = np.asarray(at if at is not None else (g.v.max(0) + g.v.min(0)) / 2, float)
            o = c - A(0, 0, s.P['chest'][2]) if frm is None else np.asarray(frm, float)
            s.bone(name, c, c + A(0, 0, .15 * s.U), parent)
            s.ar[name] = dict(c=c, frm=unit(o) * 1.7 * s.H if frm is None else o, v=[], away=unit(away if away is not None else g.nrm if hasattr(g, 'nrm') else o))
        s.ar[name]['v'].append(g.v.copy())
        return s.add(g, name)

    def carry(s, a, name, k, pos, W=None):
        """In live(): brings a shell from where he wears it to a true place (k 0..1); W = its true turn there."""
        if k <= 0:
            return
        D = a.d(name); p, q = D @ Vector(s.ar[name]['c']), D.to_quaternion()
        a.put(name, p.lerp(Vector(pos), k), q.slerp(W if W is not None else Quaternion(), k))

    @staticmethod
    def over(x, phi):
        """-> az, el of a way over the skull: x = angle to the side, phi = 0 face, 90 crown, 180 nape (degrees)."""
        p = np.radians(phi)
        return np.arctan2(sin(x), cos(x) * cos(p) + 1e-9), np.arcsin(np.clip(cos(x) * sin(p), -1, 1))

    def cap_(s, fnc, art, name='ar_crest', nu=20, nv=12, th=.045, frm=(0, .6, 1.)):
        """A shell over the cowl: fnc(u, v) -> az, el, off."""
        fn = lambda u, v: s.hd(*fnc(u, v))
        g = slate(outward(fn, fn(np.array([[0.]]), np.array([[.5]]))[0, 0] - s.HC), nu, nv, th * s.U, art, bevel=.07)
        return s.shell_(name, 'head', g, frm=np.array(frm) * 1.6 * s.H)

    # -- things in his hand: their own frame looks along -Y, up (towards the thumb) is +Z, the grip is the origin
    def frame(s, q=-1):
        p, ax, pn = s.grip[q]
        z = unit(ax); x = unit(pn - z * (pn @ z)) * (1 if q < 0 else -1)
        return np.asarray(p, float), np.array([x, np.cross(z, x), z])

    def hand_(s, name, g, art=None, q=-1, frm=None, away=None):
        """A weapon: a shell on a bone of its own in his hand. Its painter sees the frame above."""
        o, R = s.frame(q)
        g.v = g.v @ R + o
        if hasattr(g, 'nrm'):
            g.nrm = g.nrm @ R
        return s.shell_(name, 'hand.R' if q < 0 else 'hand.L', g, art, at=o, frm=frm, away=away)

    def hold_at(s, p, q=-1):
        """A point of the weapon's frame (metres) -> where it lies at rest."""
        o, R = s.frame(q)
        return np.asarray(p, float) @ R + o

    def wield(s, pose, at, along, face=(0, -1, 0), q=-1, pole=None):
        """The weapon's grip to a point (heads), its +Z along `along`, its -Y as near as can be to `face`."""
        z = unit(along); f = np.asarray(face, float); y = -unit(f - z * (f @ z)); x = np.cross(y, z)
        return s.hold(pose, q, A(*at) * s.U, z, x if q < 0 else -x, pole)

    # -- light: thin lines that run from the clasp along the seams
    def lines_(s):
        U = s.U
        L = (('chest', None),)
        def cord_(P, N, r=.018):
            g = tube(np.asarray(P), r * U, 6, 1, sharp=180)
            g.col[:, :3] = rgb('#ff9ac8'); g.col[:, 3] = .95
            return g.use('fx')
        for q, n in ((1, '.L'), (-1, '.R')):
            for name in ('upper', 'fore', 'thigh', 'shin'):
                a = pi * .5
                P = s.limb_(name + n, np.full(12, a), np.linspace(.0, 1.0, 12), np.full(12, .035 * U if name in ('upper', 'thigh') else .085 * U))
                h, tl, _ = s.bones[name + n]
                b = f'fx_ln_{name}{n}'
                s.bone(b, h, tl, name + n)
                s.add(cord_(P, None), b, fx=True); s.lines.append((b, name))
            P = np.array([s._chest(q * a, z, .09 * U) for a, z in zip(np.linspace(.12, 1.25, 10), np.linspace(122, 133.5, 10))])
            b = 'fx_ln_top' + n; p = s.cl[0]
            s.bone(b, p, p + A(q * .5, 0, .3) * U, 'chest'); s.add(cord_(P, None), b, fx=True); s.lines.append((b, 'top'))
            P = np.array([s._chest(q * a, z, .045 * U) for a, z in zip((.16, .30, .42, .60, 1.0, 1.45), (116, 110, 103, 97, 91, 87.5))])
            b = 'fx_ln_low' + n
            s.bone(b, p, p + A(q * .3, 0, -.8) * U, 'spine'); s.add(cord_(spline(P, 3), None), b, fx=True); s.lines.append((b, 'low'))
        R = s.cl
        s.bone('fx_clasp', R[0], R[0] + R[1] * .2, 'chest')
        s.add(disc_ring(.62 * U, .20 * U, 48, '#ff9ac8', '#ff3d98', 0., .9).aim(R[0] + R[1] * .10 * U, R[1], UP), 'fx_clasp', fx=True)
        s.bone('fx_floor', (0, 0, 0), (0, 0, .2))
        s.add(disc_ring(1.0, .16, 64, '#ffb0d4', MAG, .85, 0, .025), 'fx_floor', fx=True)

    def light_up(s, K, f0, hold, out=8):
        """The lines run from the clasp to hands and feet, stay, and sink back into the seams."""
        t0 = dict(top=0, low=0, upper=6, thigh=6, fore=11, shin=11)
        for b, n in s.lines:
            a = f0 + t0[n]
            e = (.001, .001, .001) if n in ('top', 'low') else (1, .02, 1)
            f = (1, 1, 1)
            show(K, b, (a, e), (a + 6, f), (hold, f), (hold + out, (.55, 1, .55) if n not in ('top', 'low') else (.8, .8, .8)))
        show(K, 'fx_clasp', (max(f0 - 4, 1), .3), (f0 + 3, 1.25), (hold, 1.0), (hold + out, .3))

    def ring_floor(s, K, f, R=1.4, at=(0, 0, 0), life=16):
        show(K, 'fx_floor', (f, .2, tuple(at)), (f + life * .4, R * .85, tuple(at)), (f + life - 1, R, tuple(at)))

    def turn_clasp(s, K, f0, f1, turns=1):
        n = s.cl[1]
        for i in range(turns * 6 + 1):
            k = i / (turns * 6); k = k * k * (3 - 2 * k)
            K.setdefault(int(round(f0 + (f1 - f0) * i / (turns * 6))), {})['clasp'] = dict(rot=(0, 360 * turns * k, 0))

    # -- the clips every form shares
    def guardpose(s, b=0., deep=.16, wide=1.12, turn=34, lean=6, lead=-1, hands=None):
        """His stance: right foot before, breast open to the table's camera, eyes on the rival; the same in every form."""
        p = s.fight(lead, deep + .02 * b, wide, turn, lean + 1.5 * b)
        k = lead
        zc = s._D(p, 'chest') @ Vector(s.P['chest'])
        h = hands or ((1.10, -.55, -.62), (-.86, -1.16, .30))          # left, right hand from the middle of the breast, in heads
        for q, n, o in ((1, '.L', h[0]), (-1, '.R', h[1])):
            s.place(p, 'arm' + n, zc + Vector((o[0], o[1], o[2] + .04 * b)) * s.U, (q * 1.0, .35, -.7))
            p['hand' + n] = p.get('hand' + n, (0, 0, 0))
        return p

    def kneel(s, lean=26, turn=20, down=1., head=22):
        """Down on the left knee, the right foot before him, one fist on the ground."""
        U = s.U
        p = s.fight(-1, 2.05 * down, .5, turn, lean)
        p['hips']['loc'] = (0, .10 * U, -(s.P['thigh'][2] / U - 2.30) * U)
        p['head'] = (head * .6, 0, -turn * .3); p['neck'] = (head * .4, 0, -turn * .2)
        s.place(p, 'leg.R', A(-.42, -1.10, s.P['ankle'][2] / U) * U, (-.4, -1, .3), -8)
        s.place(p, 'leg.L', A(.50, 1.55, .50) * U, (.25, -1, -.55), quat((56, 0, 10)))
        s.place(p, 'arm.R', A(-.30, -1.00, 2.45) * U, (-1, .3, .2))
        s.place(p, 'arm.L', A(.95, -.95, .62) * U, (1, .5, .3))
        return p

    def entrance(s, L=62, start=None, order=None, stag=3, fly=17, first=16, keys=None, live=None, mid=None):
        """The change: he stands calm with a fist before the clasp, the clasp turns, light runs along the seams, the shells fly in from the edge of the place and lock on."""
        K = keys or {}
        U = s.U
        P0 = start or s.calm()
        s.turn_clasp(K, 4, 18); s.light_up(K, 9, L - 16); s.ring_floor(K, first + 4, 1.25 * s.H / 2)
        for i, n in enumerate(order or list(s.ar)):
            a = s.ar[n]
            f0 = int(first + stag * i)
            o = a['frm']
            sw = unit(np.cross(UP, o)) * .5 * s.H                   # they come in on a bend
            hid = dict(scale=.001, loc=tuple(o + sw), rot=(0, 0, 70))
            K.setdefault(0, {})[n] = hid; K.setdefault(max(f0, 1), {})[n] = hid
            K.setdefault(f0 + 5, {})[n] = dict(scale=.9, loc=tuple(o * .82 + sw * .9), rot=(0, 0, 58))
            K.setdefault(f0 + int(fly * .62), {})[n] = dict(scale=1, loc=tuple(o * .26 + sw * .20), rot=(0, 0, 14))
            K.setdefault(f0 + fly, {})[n] = dict(scale=1, loc=(0, 0, 0), rot=(0, 0, 0))
            K.setdefault(f0 + fly + 2, {})[n] = dict(scale=1.05, loc=(0, 0, 0), rot=(0, 0, 0))
            K.setdefault(f0 + fly + 6, {})[n] = dict(scale=1, loc=(0, 0, 0), rot=(0, 0, 0))
        last = int(first + stag * (len(s.ar) - 1)) + fly
        OPEN = mid or s.opened()
        L = max(L, last + 14); s.play('summon', L, {0: P0, 8: P0, 20: OPEN, last: OPEN, L: s.pose0}, K, live=live, step=2)

    def calm(s, turn=26):
        """Upright, the right fist before the clasp."""
        U = s.U
        p = s.fight(-1, .02, .86, turn, 0)
        c = s._D(p, 'chest') @ Vector(s.cl[0])
        s.place(p, 'arm.R', c + Vector((-.30, -.62, .00)) * U, (-1, .1, -.6))
        s.place(p, 'arm.L', s._D(p, 'chest') @ Vector(s.P['shoulder']) + Vector((.45, .12, -2.35)) * U, (1, .6, 0))
        return p

    def opened(s, turn=30):
        """Arms low and wide, breast up: the shells come."""
        U = s.U
        p = s.fight(-1, .10, 1.05, turn, -7)
        for q, n in ((1, '.L'), (-1, '.R')):
            S = s._D(p, 'chest') @ Vector(s.P['shoulder'] * [q, 1, 1])
            s.place(p, 'arm' + n, S + Vector((q * 1.35, -.45 if q < 0 else .05, -1.75)) * U, (q, .7, -.1))
        p['head'] = (-8, 0, -turn * .45)
        return p

    def defeat(s, L=58, first=10, stag=2, keys=None, live=None, hit=None):
        """A form is beaten: a push backwards, the shells let go, sink and lie down round him; he kneels, one fist on the ground, the clasp still lit."""
        K = keys or {}
        U = s.U
        BACK = s.fight(-1, .30, .95, 30, -14, (0, .35))
        c = s._D(BACK, 'chest') @ Vector(s.P['chest'])
        s.place(BACK, 'arm.R', c + Vector((-.55, -.95, .25)) * U, (-1, .2, -.5)); s.place(BACK, 'arm.L', c + Vector((1.35, .25, -.35)) * U, (1, .6, -.4))
        BACK['head'] = (14, 0, -8)
        KN = s.kneel()
        BR = s.kneel(23, 20, 1., 14)
        st = {}
        names = list(s.ar)

        def go(a, f):
            if live:
                live(a, f)
            for i, n in enumerate(names):
                f0 = first + stag * i; r = s.ar[n]
                if f < f0:
                    continue
                if f == f0 or n not in st:
                    D = a.d(n); p = np.array(D @ Vector(r['c'])); q0 = D.to_quaternion()
                    aw = Vector(r['away']); fl = (aw.rotation_difference(Vector((0, 0, 1))))
                    V = np.vstack(r['v']) - r['c']; low = (V @ np.array(fl.to_matrix()).T)[:, 2].min()
                    o = unit((p - A(0, 0, p[2])) + A(*(np.array(q0 @ aw) * [1, 1, 0])) * .6 + A(1e-3, 0, 0))
                    w_ = math.radians((i % 5 - 2) * 26); o = A(o[0] * cos(w_) - o[1] * sin(w_), o[0] * sin(w_) + o[1] * cos(w_), 0)     # they lie round him, not in one heap
                    st[n] = (p, q0, A(*(p[:2] + o[:2] * (.75 + .30 * (i % 4)) * U), -low + .01), fl)
                p, q0, e, q1 = st[n]
                T = 15 + 2.2 * p[2] / U
                k = min(1, (f - f0) / T); h = k ** 1.9                # it lets go slowly and falls
                x = p + (e - p) * [sstep(k, 0, 1), sstep(k, 0, 1), h] + UP * .16 * U * sin(pi * min(1, k * 2.2)) * (k < .4545)
                a.put(n, x, q0.slerp(q1, float(sstep(k, .1, 1))))
        if getattr(s, '_grow', None):
            s.unfold(K, 12, 30, True, getattr(s, '_grow2', ())); [K.setdefault(L, {}).setdefault(n, {}).update(scale=.01) for n in (*s._grow, *getattr(s, '_grow2', ()))]
        s.play('defeat', L, {9: BACK, 30: KN, 44: BR, L: KN}, K, live=go, step=2)

    # -- build
    def make(s, card, **kw):
        if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
            H = s.H
            return s.preview(sys.argv[1], (((A(0, 0, H * .5), H * 1.35), 25, 6), ((A(0, 0, H * .5), H * 1.35), 45, 58), ((A(0, 0, H * .5), H * 1.35), 160, 10), ((s.HC, H * .30), 20, 4)), size=560)
        s.finish(card=card, ao_tint=HOLLOW, ao=0 if '--draft' in sys.argv else .40, **kw)
