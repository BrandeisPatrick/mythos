"""Hollow - stills for a new deck: armour with nobody in it. Broken black plates float round a body of periwinkle ghost fire; the fire alone holds them together.
python hollow.py small|medium|ace|entrance   -> hollow_<name>.webp beside this file. Only pictures: what the builder writes elsewhere is taken away again."""
import os
import shutil
import subprocess
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from marionette import *

BLACK, SHINE, RIM = '#0c0d14', '#4a5070', '#9aa2c8'
FIRE = 'glow:#7777ff'
DEEP_, MID, HOT = '#231c9a', '#6f6cff', '#e6eaff'
PARTS = []                                                   # (geometry, 'plate' or 'fire', place): kept until the armour is where the picture wants it


def keep(g, kind, at, grp):
    PARTS.append((g, kind, np.asarray(at, float), grp))


class Rail:
    """A curve with a frame that does not twist: s 0..1 along it."""
    def __init__(s, pts, up=(0, 0, 1), n=80):
        p = spline(np.asarray(pts, float), 14)
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        s.L = l[-1]
        s.q = np.linspace(0, 1, n)
        s.p = np.stack([np.interp(s.q * s.L, l, p[:, k]) for k in range(3)], 1)
        T = np.gradient(s.p, axis=0)
        s.T = T / np.linalg.norm(T, axis=1)[:, None]
        u = np.asarray(up, float)
        s.U = []
        for t in s.T:
            u = unit(u - t * (u @ t))
            s.U.append(u)
        s.U = np.array(s.U)

    def at(s, q):
        q = float(np.clip(q, 0, 1))
        f = lambda a: np.array([np.interp(q, s.q, a[:, k]) for k in range(3)])
        t, u = unit(f(s.T)), f(s.U)
        u = unit(u - t * (u @ t))
        return f(s.p), t, u, np.cross(t, u)

    def on(s, q, a, r):
        p, t, u, v = s.at(q)
        return p + (u * math.cos(a) + v * math.sin(a)) * r


def black_iron(cracks=0, seed=0):
    rs = np.random.RandomState(seed)
    ln = []
    for _ in range(cracks):
        p = [np.array([rs.uniform(-.75, .75), rs.choice([0., 1.])])]
        d = np.array([rs.uniform(-.25, .25), .22 if p[0][1] < .5 else -.22])
        for _ in range(rs.randint(3, 5)):
            p.append(p[-1] + d + np.array([rs.uniform(-.22, .22), rs.uniform(-.06, .06)]))
        ln.append(p)

    def fn(t):
        u, v, W, L = t.x, t.y, max(float(np.abs(t.z).max()), 1e-3), 1.
        n = t.n
        t.paint(BLACK).paint(SHINE, S(n[:, 2], .15, .95) * .75).paint('#c3cbe8', S(n[:, 2] * .8 - n[:, 0] * .35 - n[:, 1] * .35, .86, 1.) * .50).paint('#1e1a66', S(-n[:, 2], .1, .9) * .85)
        e = np.minimum(1 - np.abs(u), np.minimum(v, 1 - v) * 1.0)
        k = 1 - S(e, .030, .055)
        t.paint(RIM, k * .85).raise_(.006, k).shade(.8, S(1 - np.abs(e - .075) / .016, 0, 1), '#020208')
        r = 1 - S(np.abs(u), .012, .030)
        t.light(.4, r * (1 - k), RIM)
        for p in ln:
            d = np.full(len(u), 9.)
            for a, b in zip(p[:-1], p[1:]):
                w = b - a
                q = np.clip(((u - a[0]) * w[0] + (v - a[1]) * w[1]) / (w @ w), 0, 1)
                d = np.minimum(d, np.hypot(u - a[0] - q * w[0], v - a[1] - q * w[1]))
            t.paint('#2a22b0', 1 - S(d, .020, .055)).paint(HOT, 1 - S(d, .008, .020))
    return fn


def plate_(rail, s0, s1, r, a0=-125, a1=125, flare=.18, jag=.10, thick=.03, ridge=.10, seed=0, cracks=0, grp='x', lift=.0, nu=25, nv=10, tip=0.):
    """A broken shell round a stretch of the rail; r: number or fn(s). It stands wider at its far end; its edges are torn; inside it glows. tip: how far the middle of the far edge runs out to a point."""
    rs = np.random.RandomState(seed)
    r_ = r if callable(r) else (lambda q: r)
    za, zb = [np.interp(np.linspace(0, 1, nu), np.linspace(0, 1, 9), rs.rand(9) * np.where(np.arange(9) % 2, 1., .25)) for _ in range(2)]
    grid = np.zeros((nu, nv, 3))
    inn = np.zeros((nu, nv, 3))
    for i, u in enumerate(np.linspace(-1, 1, nu)):
        b0, b1 = za[i] * jag * .6, 1 - zb[i] * jag + tip * (1 - abs(u)) ** 1.2
        for j, v in enumerate(np.linspace(0, 1, nv)):
            q = s0 + (s1 - s0) * (b0 + (b1 - b0) * v)
            a = math.radians(np.interp(u, [-1, 1], [a0, a1]))
            m_ = math.radians((a0 + a1) / 2)
            R = r_(q) * (1 + flare * v ** 2 + ridge * math.exp(-((a - m_) / .22) ** 2)) + lift
            grid[i, j], inn[i, j] = rail.on(q, a, R), rail.on(q, a, R - thick * 1.15)
    def sheet(P, out):
        v = P.reshape(-1, 3)
        f = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]
        c = (nu // 2) * nv + nv // 2
        nn = np.cross(v[c + nv] - v[c], v[c + 1] - v[c])
        mid = rail.at(s0 + (s1 - s0) * .5)[0]
        if (nn @ (v[c] - mid) > 0) != out:
            f = [x[::-1] for x in f]
        g = Geo(v.copy(), f, sharp=50)
        g.p0 = np.stack([np.repeat(np.linspace(-1, 1, nu), nv), np.tile(np.linspace(0, 1, nv), nu), np.zeros(nu * nv)], 1)
        return g
    o = sheet(grid, True)
    o = o.solidify(thick).use('metal').brush(black_iron(cracks, seed))
    n = sheet(inn, False)
    n.paint(DEEP_).tint('#4c46e0', S(n.p0[:, 1], .1, .6))
    c = grid.reshape(-1, 3).mean(0)
    keep(o, 'plate', c, grp)
    keep(n.use(FIRE), 'plate', c, grp)


def fire(rail, r, grp='x', hot=.55, wob=.10, seg=16, seed=0):
    """The body of flame along a rail."""
    rs = np.random.RandomState(seed)
    qs = np.linspace(0, 1, 22)
    r_ = r if callable(r) else (lambda q: r)
    k = 1 + wob * np.interp(qs, np.linspace(0, 1, 11), rs.uniform(-1, 1, 11))
    g = tube([rail.at(q)[0] for q in qs], [max(r_(q) * w, .001) for q, w in zip(qs, k)], seg, 2, sharp=180)
    a = np.arctan2(*(g.p0[:, :2].T))
    z = g.p0[:, 2]
    w = .5 + .5 * np.sin(z * 3.1 + a + 1.3 * np.sin(z * 1.7 + 2 * a + seed))
    g.paint('#5a55f0').tint(DEEP_, S(w, .45, .95) * .70).tint('#b9bcff', S(1 - w, .55, .98) * hot)
    keep(g.use(FIRE), 'fire', rail.at(.5)[0], grp)


def tongue(p, d, L, w, bend=(0, 0, 1), grp='x', hot=.8, flat=.45):
    """One lick of flame from p along d."""
    d, b = unit(d), np.asarray(bend, float)
    s_ = unit(np.cross(d, b) + 1e-6)
    q = lambda k, x: np.asarray(p, float) + d * L * k + b * L * .32 * k * k + s_ * x * L
    pts = [q(0, 0), q(.18, .035), q(.42, -.045), q(.70, .035), q(1., -.02)]
    ww = np.array([.45, 1., .80, .38, 0]) * w
    g = tube(pts, np.stack([ww, np.maximum(ww * flat, .0006)], 1), 10, 5, sharp=180, up=s_)
    z = g.p0[:, 2] / g.p0[:, 2].max()
    g.paint(MID).tint(HOT, (1 - S(z, .05, .55)) * hot).tint(DEEP_, S(z, .55, 1.) * .85)
    keep(g.use(FIRE), 'fire', p, grp)


def horn(pts, r, grp='x', bands=0):
    rr = np.interp(np.linspace(0, 1, len(pts)), [0, .3, .75, 1], [1, .85, .42, 0]) * r
    g = tube(pts, rr, 16, 7, sharp=180).use('bone')
    def fn(t):
        z = t.z / float(t.z.max())
        t.paint(BLACK).paint(SHINE, S(t.n[:, 2], .2, .95) * .8).paint(RIM, S(z, .78, 1) * .9)
        if bands:
            k = np.abs((z * bands) % 1 - .5) * 2
            t.shade(.75, S(k, .74, 1) * (1 - S(z, .75, .85)), '#020208').raise_(.010, 1 - k)
    keep(g.brush(fn), 'plate', np.mean(np.asarray(pts, float), 0), grp)


def talon(p, d, L, w, down=(0, 0, -1), grp='x'):
    d, b = unit(d), np.asarray(down, float)
    p = np.asarray(p, float)
    horn([p, p + d * L * .35 - b * L * .10, p + d * L * .75 + b * L * .02, p + d * L + b * L * .30], w, grp)


def shard(P, along, across, thin, outline, half, th=.05, grp='sword', groove=True):
    """A piece of a great blade: outline in (across, along)."""
    A, C, N = unit(along), unit(across), unit(thin)
    g = extrude([(x, z) for x, z in outline], th, th * .3, res=1)
    g.p0 = g.v.copy()
    M = np.stack([C, np.cross(A, C), A], 1)
    if np.linalg.det(M) < 0:
        g.f = [q[::-1] for q in g.f]
    g.v = g.v @ M.T + np.asarray(P, float)
    zs = [z for x, z in outline]
    def fn(t):
        e = np.abs(t.x) / half
        t.paint('#14161f').light(.45, S(np.abs(t.n[:, 2]), .1, .9), SHINE).paint('#8d95b4', S(e, .58, .66)).paint('#e2e7f8', S(e, .84, .96))
        t.shade(.55, S(-t.n[:, 2], .1, 1) * .7, '#06061a')
        if groove:
            k = 1 - S(np.abs(t.x), half * .10, half * .16)
            t.paint('#2a22b0', k).paint(HOT, 1 - S(np.abs(t.x), half * .035, half * .07))
        end = np.minimum(t.z - min(zs), max(zs) - t.z)
        t.paint(RIM, (1 - S(end, .012, .030)) * .7)
    keep(g.use('metal').brush(fn), 'plate', np.asarray(P, float), grp)


# ---------------------------------------------------------------- the small one
def small():
    """A gauntlet that runs on its fingers; out of its empty cuff the fire lifts a broken sword over it like the sting of a scorpion."""
    hand = Rail([(0, .62, 1.02), (0, .15, 1.20), (0, -.38, 1.08), (0, -.62, .92)], n=60)
    rh = lambda q: np.interp(q, [0, .25, .6, 1], [.26, .34, .43, .38])
    fire(hand, lambda q: rh(q) * .72, 'hand')
    plate_(hand, .02, .40, lambda q: rh(q) * 1.02, -118, 118, .16, .14, .035, .06, 3, 2, 'hand')
    plate_(hand, .34, .72, lambda q: rh(q) * 1.06, -112, 112, .10, .10, .035, .10, 5, 2, 'hand')
    plate_(hand, .68, 1.0, lambda q: rh(q) * 1.10, -108, 108, .06, .12, .035, .08, 9, 1, 'hand', tip=.10)
    # the cuff, wide and torn, open behind
    cuff = Rail([(0, .42, 1.08), (0, .80, 1.02), (0, 1.22, 1.16)], n=40)
    plate_(cuff, .10, 1., lambda q: .25 + .20 * q, -172, 172, .30, .26, .04, .05, 12, 3, 'cuff', nu=49)
    # fingers for legs, the elbows of them high
    F = [((-.36, -.42, 1.04), (-.92, -.86, 1.42), (-1.30, -1.18, .74), (-1.42, -1.42, .04)), ((-.13, -.60, 1.0), (-.40, -1.28, 1.52), (-.52, -1.82, .82), (-.60, -2.02, .05)),
         ((.13, -.60, 1.0), (.42, -1.16, 1.46), (.62, -1.62, .74), (.78, -1.90, .04)), ((.36, -.42, 1.02), (.94, -.70, 1.36), (1.34, -.98, .70), (1.56, -1.14, .04)), ((.40, .02, 1.0), (.98, .42, 1.18), (1.30, .74, .58), (1.52, .92, .04))]
    for i, (a, b, c, d) in enumerate(F):
        a, b, c, d = (np.array(x) for x in (a, b, c, d))
        f = Rail([a, a * .5 + b * .5 + (0, 0, .07), b, b * .5 + c * .5, c, c * .4 + d * .6, d], up=(0, 0, 1), n=70)
        k = .94 if i in (0, 3) else 1. if i < 4 else .98
        r = lambda q, k=k: np.interp(q, [0, .33, .66, .9, 1], [.150, .150, .118, .080, .0]) * k
        fire(f, lambda q: r(q) * .72, f'f{i}', seed=i)
        plate_(f, .03, .33, r, -120, 120, .22, .16, .028, .10, 20 + i, 1, f'f{i}')
        plate_(f, .37, .64, r, -120, 120, .20, .16, .028, .12, 30 + i, 1 if i % 2 else 0, f'f{i}')
        plate_(f, .67, .88, r, -125, 125, .16, .16, .026, .12, 40 + i, 0, f'f{i}')
        p, t, u, v = f.at(.86)
        horn([p - t * .04, p + t * .12 + u * .03, d - t * .02 + (0, 0, .02), d + t * .05], .088, f'f{i}')
        p, t, u, v = f.at(.345)                              # a spike on each knuckle
        horn([p + u * .12, p + u * .26 - t * .05, p + u * .40 - t * .16], .060, f'f{i}')
    # the fire out of the cuff, and the sword it carries
    tail = Rail([(0, .95, 1.10), (.05, 1.55, 1.42), (.10, 1.78, 2.10), (.06, 1.52, 2.78), (0, .92, 3.12)], up=(0, 1, .3), n=70)
    fire(tail, lambda q: np.interp(q, [0, .15, .5, 1], [.30, .25, .15, .085]), 'tail', .7, .16)
    for q, L, sd in ((.10, .62, 1), (.22, .55, -1), (.36, .52, 1), (.52, .46, -1), (.66, .42, 1), (.80, .34, -1)):
        p, t, u, v = tail.at(q)
        tongue(p, u * .8 + v * sd * .55 + t * .3, L, .13, t, 'tail')
    for q0, q1, sd in ((.14, .34, 7), (.42, .58, 8), (.66, .80, 11)):
        plate_(tail, q0, q1, lambda q: np.interp(q, [0, .15, .5, 1], [.36, .31, .20, .13]), -80, 80, .16, .24, .028, .10, sd, 1, 'tail')
    G, d = np.array([0, .92, 3.12]), unit((0, -1, -.16))
    up = unit(V3(0, -.16, 1))
    horn([G - d * .05, G - d * .28, G - d * .52, G - d * .56], .070, 'sword', 6)
    for sg in (1, -1):                                       # the guard, one arm of it broken off
        L = .62 if sg > 0 else .34
        horn([G + d * .02 + up * sg * .02, G + d * .02 + up * sg * L * .5 - d * .04, G + d * .10 + up * sg * L, G + d * .20 + up * sg * L * 1.06], .080, 'sword')
    w = .24
    cen = [(.10, 1.02), (1.10, 1.88), (1.96, 2.62)]
    shard(G, d, up, (1, 0, 0), [(-w, .06), (w, .06), (w, .92), (.08, .84), (.0, 1.04), (-.12, .90), (-w, .98)], w, .075)
    shard(G - up * .03, d, unit(up + d * .06), (1, 0, 0), [(-w, 1.10), (-.10, 1.02), (.02, 1.16), (.10, .98), (w, 1.05), (w * .98, 1.66), (.06, 1.80), (-.05, 1.62), (-w, 1.74)], w, .070)
    shard(G - up * .10, d, unit(up + d * .12), (1, 0, 0), [(-w, 1.86), (-.06, 1.76), (.04, 1.94), (w * .96, 1.80), (w * .80, 2.20), (w * .1, 2.72), (-w * .55, 2.32)], w, .060)
    sw = Rail([G, G + d * .9, G + d * 1.8 - up * .06, G + d * 2.5 - up * .16], up=up, n=40)
    fire(sw, lambda q: .10 * (1 - q * .7), 'sword', .9)
    for q in (.36, .42, .68, .74):
        p, t, u, v = sw.at(q)
        tongue(p, u + t * .1, .34, .08, -t * .6, 'sword')
        tongue(p, -u * .8 - t * .2, .26, .07, -t * .6, 'sword')


# ---------------------------------------------------------------- the medium one
def limb_(pts, rs_, cuts, grp, seed, up=(0, -1, .2), cover=130, cracks=1, k=1., ridge=.10):
    f = Rail(pts, up=up, n=70)
    r = lambda q: np.interp(q, np.linspace(0, 1, len(rs_)), rs_) * k
    fire(f, lambda q: r(q) * .70, grp, seed=seed)
    for j, (a, b) in enumerate(cuts):
        plate_(f, a, b, r, -cover, cover, .20, .15, .030 * k ** .5, ridge, seed + j * 3, cracks if j % 2 == 0 else 0, grp)
    return f


def medium():
    """A knight without a head on a horse that is only armour and fire, in full charge, a broken lance blade levelled."""
    body = Rail([(0, 1.10, 1.72), (0, .45, 1.78), (0, -.35, 1.72), (0, -.85, 1.86)], n=70)
    rb = lambda q: np.interp(q, [0, .25, .6, .85, 1], [.40, .50, .46, .52, .44])
    fire(body, lambda q: rb(q) * .74, 'body')
    plate_(body, .0, .30, rb, -140, 140, .10, .16, .04, .05, 2, 2, 'body', nu=33)
    plate_(body, .34, .60, rb, -138, 138, .06, .16, .04, .05, 4, 1, 'body', nu=33)
    plate_(body, .64, 1., rb, -150, 150, .10, .18, .04, .10, 6, 2, 'body', nu=33, tip=.10)
    neck = Rail([(0, -.72, 1.98), (0, -1.12, 2.42), (0, -1.42, 2.84), (0, -1.66, 2.96)], up=(0, .6, .8), n=60)
    rn = lambda q: np.interp(q, [0, .5, 1], [.42, .30, .22])
    fire(neck, lambda q: rn(q) * .74, 'neck')
    for j, (a, b) in enumerate(((.02, .27), (.30, .52), (.55, .76), (.79, .98))):
        plate_(neck, a, b, rn, -115, 115, .22, .16, .032, .16, 10 + j, j == 1, 'neck')
        plate_(neck, a + .01, b + .02, lambda q: rn(q) * .98, 130, 230, .14, .16, .030, .12, 210 + j, 0, 'neck')
    # the head: a long mask of iron over a jaw, fire between
    head = Rail([(0, -1.52, 3.06), (0, -1.86, 2.92), (0, -2.24, 2.58), (0, -2.44, 2.36)], up=(0, -.6, .8), n=60)
    rd = lambda q: np.interp(q, [0, .25, .6, .85, 1], [.17, .215, .150, .125, .10])
    fire(head, lambda q: rd(q) * .72, 'head', .9)
    plate_(head, .0, .42, rd, -122, 122, .10, .10, .030, .10, 21, 1, 'head', tip=.12)
    plate_(head, .36, 1.0, lambda q: rd(q) * 1.02, -98, 98, .04, .12, .030, .16, 22, 1, 'head')
    plate_(head, .40, .96, lambda q: rd(q) * 1.1, 128, 232, .04, .16, .026, .04, 23, 0, 'head')
    p, t, u, v = head.at(.16)
    horn([p + u * .16, p + u * .42 + t * .10, p + u * .78 + t * .34, p + u * 1.02 + t * .66], .085, 'head', 9)
    for sg in (1, -1):
        horn([p + v * sg * .15 + u * .08, p + v * sg * .22 + u * .24 - t * .10, p + v * sg * .24 + u * .34 - t * .26], .060, 'head')
    for q, L in ((.02, .75), (.18, .85), (.34, .9), (.50, .88), (.66, .8), (.82, .66), (.96, .5)):      # mane
        p, t, u, v = neck.at(q)
        tongue(p + u * rn(q) * .8, u * .8 - t * .55, L, .15, (0, .7, .15), 'mane')
        tongue(p + u * rn(q) * .6 + v * .08, u * .6 - t * .9 + v * .25, L * .7, .11, (0, .6, -.1), 'mane')
    # legs in the gallop
    LG = [([(.26, -.72, 1.62), (.34, -1.18, 1.36), (.34, -1.74, 1.46), (.34, -2.10, 1.10), (.34, -2.28, .86)], 1), ([(-.26, -.66, 1.60), (-.34, -.98, 1.14), (-.34, -1.42, .98), (-.34, -1.20, .52), (-.34, -1.36, .30)], 2),
          ([(.28, .98, 1.66), (.38, .82, 1.14), (.38, 1.32, .80), (.38, 1.20, .34), (.38, 1.04, .07)], 3), ([(-.28, 1.02, 1.66), (-.38, 1.12, 1.12), (-.38, 1.76, .96), (-.38, 2.02, .58), (-.38, 2.12, .32)], 4)]
    for pts, i in LG:
        f = limb_(pts, [.27, .22, .135, .10, .12], ((.02, .30), (.33, .52), (.56, .74), (.77, .94)), f'l{i}', 50 + i * 7, (0, -1, .3) if i < 3 else (0, 1, .3))
        p, t, u, v = f.at(1.)
        hf = hull([(-.16, .125, .15, .11, 0), (-.05, .115, .13, .10, 0), (.06, .085, .09, .08, 0)], 20, .85, 3)
        M = np.stack([v, -u, -t], 1)
        hf.p0 = np.stack([hf.v[:, 0] / .13, (hf.v[:, 2] + .16) / .22, hf.v[:, 0] * 0], 1)
        if np.linalg.det(M) < 0:
            hf.f = [q[::-1] for q in hf.f]
        hf.v = hf.v @ M.T + p
        keep(hf.use('metal').brush(black_iron()), 'plate', p, f'l{i}')
        for k_ in range(3):
            tongue(p - t * .10 + v * (k_ - 1) * .06, -t * .4 + V3(0, .9, .25 + .2 * k_), .42 - .07 * k_, .09, (0, .4, .4), f'l{i}')
    for j, (x, L) in enumerate(((0, 1.35), (.10, 1.1), (-.10, 1.15), (.03, .8), (-.05, .85))):      # the tail
        tongue((x, 1.32, 1.86 - .05 * j), (x * 1.2, 1., .22 - .20 * j), L, .17, (0, .1, .25 - .2 * j), 'tail')
    # the rider: breast, two great shoulders, no head
    tor = Rail([(0, .22, 2.16), (0, .10, 2.52), (0, -.06, 2.92), (0, -.10, 3.10)], up=(0, -1, .2), n=50)
    rt = lambda q: np.interp(q, [0, .3, .75, 1], [.25, .23, .36, .24])
    fire(tor, lambda q: rt(q) * .74, 'rider', .8)
    plate_(tor, .0, .34, rt, -150, 150, -.05, .12, .034, .04, 71, 1, 'rider', nu=33)
    plate_(tor, .36, .94, rt, -152, 152, -.18, .10, .040, .10, 73, 3, 'rider', nu=33)
    gor = Rail([(0, -.09, 3.02), (0, -.11, 3.16), (0, -.12, 3.34)], up=(0, -1, .1), n=20)
    plate_(gor, .0, 1., lambda q: .17 + .06 * q, -165, 165, .30, .28, .030, .02, 77, 1, 'rider', nu=33)
    for a, L, w in ((0, 1.45, .27), (2.1, 1.05, .20), (4.2, 1.0, .20), (1.0, .72, .15), (5.2, .66, .15)):    # where the head was
        tongue((math.sin(a) * .07, -.12 - math.cos(a) * .06, 3.10), (math.sin(a) * .25, .35 - math.cos(a) * .1, 1), L, w, (0, .55, .1), 'rider', 1.)
    for sg in (1, -1):
        sh = Rail([(sg * .22, -.04, 3.04), (sg * .52, -.05, 3.06), (sg * .86, -.04, 2.84)], up=(0, 0, 1), n=30)
        plate_(sh, .0, .55, .26, -115, 115, .20, .14, .036, .14, 81 + sg, 1, 'rider', tip=.16)
        plate_(sh, .45, 1., .25, -110, 110, .22, .18, .034, .14, 85 + sg, 1, 'rider', tip=.22)
        horn([(sg * .42, .02, 3.26), (sg * .62, .08, 3.52), (sg * .72, .22, 3.86)], .085, 'rider', 6)
        limb_([(sg * .28, .16, 2.18), (sg * .56, -.28, 2.10), (sg * .60, -.42, 1.62), (sg * .62, -.18, 1.22), (sg * .62, -.42, 1.12)], [.21, .19, .15, .12, .07], ((.03, .36), (.40, .60), (.63, .84), (.86, 1.)), 'rider', 90 + sg, (sg * .6, -.6, .6))
    aR = limb_([(-.52, -.04, 2.94), (-.80, .02, 2.66), (-.86, -.36, 2.42), (-.84, -.70, 2.44)], [.18, .15, .15, .10], ((.10, .44), (.50, .82), (.84, 1.)), 'rider', 101, (-.6, 0, .8))
    limb_([(.52, -.04, 2.94), (.80, -.12, 2.62), (.58, -.52, 2.42), (.30, -.78, 2.46)], [.18, .15, .14, .09], ((.10, .44), (.50, .82), (.84, 1.)), 'rider', 104, (.6, 0, .8))
    # the lance: a shaft and a very long broken blade
    G, d = V3(-.86, -.70, 2.44), unit((.10, -1, -.10))
    up = unit(V3(0, -.10, 1))
    horn([G - d * 1.10, G - d * .9, G - d * .2, G + d * .5, G + d * .62], .070, 'lance', 0)
    van = Rail([G + d * .02, G + d * .28, G + d * .62], up=up, n=20)
    plate_(van, .0, 1., lambda q: .30 - .20 * q, -180, 180, -.1, .12, .030, .0, 111, 2, 'lance', nu=33)
    w = .20
    shard(G, d, up, (1, 0, 0), [(-w, .66), (0, .54), (w, .66), (w, 1.32), (.07, 1.24), (-.02, 1.44), (-w, 1.30)], w, .07, 'lance')
    shard(G, d, unit(up + d * .05), (1, 0, 0), [(-w, 1.44), (-.02, 1.56), (.08, 1.38), (w, 1.46), (w * .98, 2.04), (.0, 2.18), (-.10, 2.02), (-w, 2.10)], w, .065, 'lance')
    shard(G - up * .03, d, unit(up + d * .08), (1, 0, 0), [(-w, 2.24), (-.08, 2.16), (.02, 2.32), (w * .96, 2.18), (w * .7, 2.70), (0, 3.25), (-w * .7, 2.74)], w, .06, 'lance')
    ln = Rail([G + d * .5, G + d * 1.5, G + d * 2.9], up=up, n=30)
    fire(ln, lambda q: .085 * (1 - .8 * q), 'lance', .9)
    for q in (.36, .40, .68, .72):
        p, t, u, v = ln.at(q)
        tongue(p, u - t * .5, .40, .08, -t * .7, 'lance'); tongue(p, -u - t * .5, .32, .07, -t * .7, 'lance')
    # a cloak of fire, torn
    a_ = [(-.34, .16, 3.02), (-.50, .62, 2.86), (-.62, 1.20, 2.94), (-.66, 1.85, 2.72), (-.78, 2.55, 2.96)]
    b_ = [(0, .24, 3.10), (.0, .74, 3.10), (.02, 1.36, 3.24), (.04, 2.05, 3.06), (.02, 2.85, 3.40)]
    c_ = [(.34, .16, 3.02), (.52, .60, 2.80), (.62, 1.12, 2.82), (.70, 1.72, 2.56), (.84, 2.35, 2.70)]
    wing_fire(a_, b_, a_[0], 'cloak', 3)
    wing_fire(b_, c_, a_[0], 'cloak', 8)


# ---------------------------------------------------------------- the great one
def wing_fire(a, b, root, grp, seed=0):
    """A sail of flame between two fingers (points from the wrist to the tip), torn at its free edge."""
    rs = np.random.RandomState(seed)
    A, B = spline(np.asarray(a, float), 10), spline(np.asarray(b, float), 10)
    nu, nv = 25, 18
    z = np.interp(np.linspace(0, 1, nu), np.linspace(0, 1, 9), np.where(np.arange(9) % 2, .62 + .12 * rs.rand(9), .90 + .08 * rs.rand(9)))
    z[0] = z[-1] = .97
    P = np.zeros((nu, nv, 3))
    ia, ib = np.linspace(0, 1, len(A)), np.linspace(0, 1, len(B))
    for i, u in enumerate(np.linspace(0, 1, nu)):
        sag = 1 - .22 * math.sin(math.pi * u)
        for j, v in enumerate(np.linspace(.04, 1, nv)):
            q = v * z[i] * sag
            pa = np.array([np.interp(q, ia, A[:, k]) for k in range(3)])
            pb = np.array([np.interp(q, ib, B[:, k]) for k in range(3)])
            P[i, j] = pa * (1 - u) + pb * u + V3(0, .16 * math.sin(math.pi * u) * v, 0)
    v = P.reshape(-1, 3)
    f = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]
    g = Geo(v, f, sharp=180)
    uu, vv = np.repeat(np.linspace(0, 1, nu), nv), np.tile(np.linspace(0, 1, nv), nu)
    w = .5 + .5 * np.sin(uu * 19 + 2.2 * np.sin(vv * 5 + uu * 4))
    g.paint('#4a44e6').tint(HOT, (1 - S(vv, .0, .36)) * .85).tint('#8f92ff', S(w, .6, 1) * (1 - S(vv, .5, .95)) * .8).tint('#17115e', S(vv, .52, 1.) * .92).tint('#17115e', S(1 - w, .62, 1) * S(vv, .15, .5) * .55)
    keep(g.solidify(.012).use(FIRE), 'fire', v.mean(0), grp)


def ace():
    """A dragon of empty plates. The fire holds them; a huge broken sword lies along its back and is its spine: the guard makes the shoulders, the point is the end of the tail."""
    body = Rail([(0, 1.15, 1.72), (0, .55, 1.95), (0, -.15, 2.12), (0, -.80, 2.30)], n=70)
    rb = lambda q: np.interp(q, [0, .3, .7, 1], [.46, .52, .70, .56])
    fire(body, lambda q: rb(q) * .74, 'body', .8)
    for j, (a, b) in enumerate(((.0, .24), (.27, .48), (.51, .74))):
        plate_(body, a, b, rb, 28, 150, .12, .16, .045, .04, 2 + j, 1, 'bodyL')
        plate_(body, a, b, rb, -150, -28, .12, .16, .045, .04, 12 + j, 1, 'bodyR')
    ch = Rail([(0, -.30, 2.02), (0, -.80, 2.22), (0, -1.12, 2.66)], up=(0, -.6, -.8), n=50)
    for j, (a, b) in enumerate(((.0, .34), (.36, .66), (.68, .98))):       # the breast, plate over plate
        plate_(ch, a, b, lambda q: .62 - .16 * q, -78, 78, .10, .14, .045, .14, 22 + j, 2 if j == 1 else 1, 'chest', nu=31, tip=.12)
    neck = Rail([(0, -.80, 2.42), (0, -1.12, 2.98), (.02, -1.16, 3.56), (.06, -1.44, 4.02), (.10, -1.78, 4.10)], up=(0, .8, .5), n=80)
    rn = lambda q: np.interp(q, [0, .5, 1], [.50, .34, .25])
    fire(neck, lambda q: rn(q) * .74, 'neck', .8)
    for j, (a, b) in enumerate(((.02, .20), (.22, .39), (.41, .57), (.59, .74), (.76, .93))):
        plate_(neck, a, b, rn, -118, 118, .24, .15, .038, .22, 30 + j, j % 2, 'neck', tip=.16)
        plate_(neck, a + .01, b + .02, lambda q: rn(q) * .98, 133, 227, .16, .16, .036, .14, 230 + j, 0, 'neck', tip=.10)
    # the head: brow plate, snout plate, jaw; between them the fire looks out
    hd = Rail([(.08, -1.62, 4.16), (.11, -1.94, 4.16), (.14, -2.34, 3.98), (.17, -2.74, 3.72)], up=(0, .1, 1), n=60)
    rd = lambda q: np.interp(q, [0, .3, .62, .9, 1], [.28, .33, .215, .165, .12])
    fire(hd, lambda q: rd(q) * .70, 'head', 1.)
    plate_(hd, .0, .46, rd, -112, 112, .10, .10, .038, .16, 41, 1, 'head', tip=.20)
    plate_(hd, .44, 1.0, lambda q: rd(q) * .98, -100, 100, .02, .08, .036, .20, 42, 1, 'head')
    jw = Rail([(.09, -1.68, 3.92), (.11, -1.98, 3.72), (.13, -2.30, 3.44), (.15, -2.58, 3.22)], up=(0, .3, -1), n=50)
    rj = lambda q: np.interp(q, [0, .4, 1], [.24, .20, .10])
    plate_(jw, .0, 1., rj, -100, 100, .02, .10, .034, .14, 43, 1, 'head')
    thr = Rail([(.09, -1.62, 3.98), (.12, -2.0, 3.90), (.14, -2.36, 3.68)], up=(0, 0, 1), n=30)
    fire(thr, lambda q: .20 - .15 * q, 'head', 1.4)
    for rl, sgn, q0, q1, n_ in ((hd, 1, .50, .985, 8), (jw, 1, .34, .97, 7)):
        for sg in (1, -1):
            for i in range(n_):
                q = q0 + (q1 - q0) * i / (n_ - 1)
                rr = rd(q) if rl is hd else rj(q)
                p, t, u, v = rl.at(q)
                b = p + v * sg * rr * .92 - u * rr * .10
                L = (.20 if i % 3 == 1 else .13) * (1 if rl is hd else .85)
                horn([b, b - u * L * .55, b - u * L + t * -.03], .034, 'head')
    p, t, u, v = hd.at(.10)
    for sg in (1, -1):
        horn([p + v * sg * .22 + u * .16, p + v * sg * .40 + u * .42 - t * .28, p + v * sg * .62 + u * .56 - t * .82, p + v * sg * .62 + u * 1.00 - t * 1.34], .125, 'head', 11)
        horn([p + v * sg * .28 - u * .02, p + v * sg * .50 + u * .04 - t * .20, p + v * sg * .66 + u * .10 - t * .56], .080, 'head', 6)
        horn([p + v * sg * .24 - u * .20, p + v * sg * .36 - u * .30 - t * .16, p + v * sg * .42 - u * .36 - t * .40], .062, 'head')
    # tail
    tail = Rail([(0, 1.10, 1.70), (-.04, 1.75, 1.52), (.10, 2.45, 1.10), (.65, 3.05, .80), (1.45, 3.20, .86), (2.10, 2.85, 1.30)], up=(0, 0, 1), n=90)
    rl_ = lambda q: np.interp(q, [0, .3, .7, 1], [.44, .30, .17, .07])
    fire(tail, lambda q: rl_(q) * .72, 'tail')
    for j, (a, b) in enumerate(((.02, .14), (.17, .28), (.31, .42), (.45, .55), (.58, .68), (.71, .80))):
        plate_(tail, a, b, rl_, 30, 140, .20, .18, .034, .05, 50 + j, j % 2, 'tail')
        plate_(tail, a, b, rl_, -140, -30, .20, .18, .034, .05, 60 + j, 0, 'tail')
    # the sword: shards that stand on edge along the back, from the guard at the shoulders to the point at the end of the tail
    back = Rail([(0, -.52, 2.98), (0, .20, 2.78), (0, .90, 2.42), (0, 1.60, 1.98), (.06, 2.30, 1.50), (.42, 2.92, 1.10), (1.10, 3.28, 1.02), (1.90, 3.05, 1.30), (2.60, 2.50, 1.95)], up=(0, 0, 1), n=100)
    cu = [(.02, .165), (.185, .33), (.35, .48), (.50, .62), (.64, .76), (.78, 1.0)]
    for j, (a, b) in enumerate(cu):
        p, t, u, v = back.at((a + b) / 2)
        p0, p1 = back.at(a)[0], back.at(b)[0]
        d, H = unit(p1 - p0), np.linalg.norm(p1 - p0) / 2
        w = np.interp(j, [0, 2, 5], [.56, .48, .30])
        u = unit(u - d * (u @ d))
        o = [(-w, -H * .96), (-.06, -H * .84), (.05, -H * 1.06), (w, -H * .90), (w, H * .92), (.08, H * .82), (-.03, H * 1.04), (-w, H * .88)] if j < 5 else [(-w, -H * .9), (0, -H * .8), (w, -H * .96), (w * 1.05, H * .1), (w * .1, H * 1.15), (-w * .9, H * .2)]
        shard((p0 + p1) / 2 + u * (w * .45), d, u, v, o, w, .12)
    sf = Rail(back.p[::9], n=60)
    fire(sf, lambda q: .16 - .10 * q, 'sword', 1.)
    for q in (.175, .34, .49, .63, .77):
        p, t, u, v = back.at(q)
        tongue(p + u * .15, u + t * .4, .95, .16, t * .6, 'sword'); tongue(p + u * .1, u * .9 - t * .1 + v * .25, .62, .12, t * .7, 'sword')
    G = back.at(0.)[0]
    d = unit(back.at(0.)[1])
    for sg in (1, -1):                                       # the guard: a great curved bar over the shoulders
        horn([G + V3(sg * .02, 0, .02), G + V3(sg * .45, .04, .14), G + V3(sg * .95, .02, .06), G + V3(sg * 1.34, -.25, .40)], .190, 'guard', 0)
    horn([G + d * .05, G - d * .22 + (0, 0, .12), G - d * .46 + (0, 0, .30), G - d * .62 + (0, 0, .46), G - d * .64 + (0, 0, .48)], .110, 'guard', 7)
    bl = ball((.15, .15, .15), 20, 14).move(*(G + V3(0, -.02, .05)))
    keep(bl.paint(MID).tint(HOT, S(bl.v[:, 2], G[2] - .02, G[2] + .16)).use(FIRE), 'fire', G, 'guard')
    # legs
    def leg(pts, rs_, cuts, grp, seed, fw):
        f = limb_(pts, rs_, cuts, grp, seed, fw, 128, 1, 1., .14)
        p, t, u, v = f.at(1.)
        return p
    for sg, fore, hind in ((1, [(.52, -.62, 2.10), (1.02, -.36, 1.62), (1.16, -.42, 1.10), (1.16, -1.02, .62), (1.20, -1.20, .22)], [(.46, 1.10, 1.72), (.98, .74, 1.42), (1.04, .62, 1.0), (.98, 1.36, .62), (1.06, 1.14, .20)]),
                           (-1, [(-.52, -.62, 2.10), (-1.10, -.58, 1.74), (-1.40, -.86, 1.42), (-1.46, -1.52, 1.58), (-1.46, -1.86, 1.62)], [(-.46, 1.10, 1.72), (-1.02, .90, 1.36), (-1.10, .78, .96), (-1.06, 1.52, .60), (-1.16, 1.30, .20)])):
        p = leg(fore, [.34, .30, .24, .18, .16], ((.02, .30), (.33, .54), (.58, .78), (.81, .98)), f'fore{sg}', 120 + sg, (sg * .8, -.3, .5))
        up_ = sg < 0
        for k_, a in enumerate((-34, -8, 18, 44)):
            r = math.radians(a)
            dd = V3(math.sin(r) * .9, -math.cos(r), .30 if up_ else -.02)
            talon(p + V3(0, 0, .02 if up_ else -.04), dd, .62 if up_ else .50, .085, (0, -.3, -1), f'fore{sg}')
        p = leg(hind, [.44, .38, .26, .18, .16], ((.02, .32), (.35, .55), (.59, .78), (.81, .98)), f'hind{sg}', 140 + sg, (sg * .9, -.2, .4))
        for a in (-30, 0, 30):
            r = math.radians(a)
            talon(p + V3(0, 0, -.04), (math.sin(r) * .9, -math.cos(r), -.02), .50, .088, (0, -.3, -1), f'hind{sg}')
    # wings: the arm in plates, the fingers long black blades, the sail is flame
    for sg in (1, -1):
        X = lambda x, y, z: V3(sg * x, y, z)
        g_ = f'wing{sg}'
        W = X(1.95, .30, 4.55)
        arm = Rail([X(.42, -.10, 2.72), X(1.00, .52, 3.20), X(1.42, .62, 3.80), W], up=X(-.3, -.5, .9), n=60)
        ra = lambda q: np.interp(q, [0, .5, 1], [.26, .19, .15])
        fire(arm, lambda q: ra(q) * .72, g_)
        for j, (a, b) in enumerate(((.02, .28), (.31, .56), (.59, .80), (.83, 1.))):
            plate_(arm, a, b, ra, -125, 125, .18, .16, .034, .14, 160 + j + sg, j % 2, g_)
        horn([W, W + X(.05, -.18, .30), W + X(.22, -.42, .62)], .10, g_)
        T = [X(4.35, .55, 5.35), X(4.55, 1.05, 3.95), X(3.85, 1.45, 2.75), X(2.55, 1.55, 2.10)]
        fs = []
        for i, tp in enumerate(T):
            mid = W * .5 + tp * .5 + X(.10, .0, .34 - .02 * i)
            f = [W, W * .72 + tp * .28 + X(.04, 0, .24), mid, W * .22 + tp * .78 + X(.03, 0, .22), tp]
            fs.append(f)
            R = Rail(f, up=X(0, -1, .2), n=60)
            for a, b, w0, w1 in ((.03, .36, .105, .095), (.39, .68, .090, .070), (.71, 1., .066, .0)):
                qs = np.linspace(a, b, 5)
                ww = np.linspace(w0, w1, 5)
                ww[0] *= .75
                g = tube([R.at(q)[0] + V3(0, -.03, 0) for q in qs], np.stack([ww, np.maximum(ww * .42, .001)], 1), 12, 4, sharp=60, up=R.at((a + b) / 2)[3]).use('metal')
                def fn(t):
                    t.paint(BLACK).paint(SHINE, S(t.n[:, 2] - t.n[:, 1] * .4, .2, 1.) * .8).paint(RIM, S(np.abs(t.x) / (np.abs(t.x).max() + 1e-5), .72, .92) * .9)
                keep(g.brush(fn), 'plate', R.at((a + b) / 2)[0], g_)
        last = [arm.at(.70)[0] * .5 + W * .5, X(1.75, .80, 3.30), X(1.55, 1.10, 2.62), X(1.40, 1.25, 2.20)]
        for i, (a, b) in enumerate(((fs[0], fs[1]), (fs[1], fs[2]), (fs[2], fs[3]), (fs[3], last))):
            wing_fire(a, b, W, g_, 7 + i + (sg > 0) * 9)
    # licks of flame along the neck and at the joints
    for q, L in ((.08, .7), (.24, .72), (.40, .66), (.58, .6), (.75, .52), (.92, .46)):
        p, t, u, v = neck.at(q)
        tongue(p + u * rn(q) * .9, u * .9 - t * .4, L, .14, (0, .5, .2), 'neck')
    p, t, u, v = hd.at(.04)
    for x in (-.12, 0, .12):
        tongue(p + v * x + u * .1, -t + u * .5 + v * x * 2, .72 - abs(x), .13, u * .3, 'head')


# ---------------------------------------------------------------- pictures
CARD = dict(small=dict(yaw=34, pitch=-3, zoom=.97, fov=36), medium=dict(yaw=58, pitch=-6, zoom=.95, fov=36), ace=dict(yaw=35, pitch=-7, zoom=.95, fov=40))


WHEN = dict(sword=.0, guard=.05, chest=.08, bodyL=.12, bodyR=.12, body=.08, neck=.14, head=.10, fore1=.42, hind1=.62, hind=.62, tail=.70, wing=.55)


def flat(v):
    """Lays a piece on its broad side."""
    c = v - v.mean(0)
    w, e = np.linalg.eigh(c.T @ c)
    R = e[:, ::-1].T
    if np.linalg.det(R) < 0:
        R[2] *= -1
    return R


def scattered(k, seed=4):
    """The armour of the ace on its way. k 0: it lies about round the sword; then breast, neck and head close first, legs, wings and tail last."""
    rs = np.random.RandomState(seed)
    out, far, n = [], {}, 0
    hub = V3(0, -.25, 2.2)
    for g, kind, c, grp in PARTS:
        t0 = WHEN.get(grp, WHEN.get(grp.rstrip('-1'), .5)) + (.06 * rs.rand())
        w = float(S(k, t0, t0 + .30))
        if k < .05:                                          # on the ground
            size = np.ptp(g.v, axis=0).max()
            if kind == 'fire' or g.mat.startswith('glow') or grp in ('sword', 'guard') or size < .62:
                continue
            n += 1
            if n % 3 == 0 and grp != 'head':
                continue
            R = flat(g.v)
            a, r = n * 2.39996, .75 + .235 * n ** .62
            v = (g.v - g.v.mean(0)) @ R.T @ turn3(rs.uniform(-14, 14), rs.uniform(-14, 14), rs.uniform(0, 360)).T
            g.v = v + V3(math.cos(a) * r, math.sin(a) * r, -v[:, 2].min() - .02)
        elif kind == 'fire':
            if w < .12:
                continue
            g.v = hub + (g.v - hub) * (.25 + .75 * w)
        elif w < .999:                                       # still in the air, on a slow circle round the flame
            key = tuple(np.round(c, 2))
            if key not in far:
                a = math.atan2(c[1] - hub[1], c[0] - hub[0]) + rs.uniform(-.5, .5)
                far[key] = (V3(math.cos(a) * rs.uniform(1.9, 3.1), math.sin(a) * rs.uniform(1.6, 2.6), rs.uniform(.35, 3.3)), rs.uniform(-80, 80, 3))
            f, e = far[key]
            v = (g.v - c) @ turn3(*(e * (1 - w))).T
            g.v = v + f * (1 - w) + c * w
        out.append((g, kind, c, grp))
    PARTS[:] = out
    if k < .05:
        G, d, x = V3(0, .1, 2.95), V3(.06, 0, -1), V3(1, 0, .06)
        h = .40
        shard(G, d, x, (0, 1, 0), [(-h, .06), (h, .06), (h, .92), (.12, .82), (.0, 1.06), (-.18, .90), (-h, 1.0)], h, .10)
        shard(G + V3(.05, 0, 0), d, unit(x + d * .05), (0, 1, 0), [(-h, 1.12), (-.16, 1.02), (.02, 1.18), (.14, .96), (h, 1.06), (h, 1.86), (.06, 2.02), (-.08, 1.84), (-h, 1.98)], h, .10)
        shard(G + V3(.02, 0, 0), d, unit(x - d * .04), (0, 1, 0), [(-h, 2.10), (-.06, 1.98), (.06, 2.16), (h, 2.00), (h, 3.0), (-h, 3.0)], h, .10)
        for sg in (1, -1):
            horn([G + x * sg * .02, G + x * sg * .5 - d * .02, G + x * sg * (.95 if sg > 0 else .6), G + x * sg * (1.25 if sg > 0 else .72) - d * .26], .17, 'sword')
        horn([G - d * .05, G - d * .35, G - d * .70, G - d * .95, G - d * .98], .115, 'sword', 7)
        r = Rail([G + d * .1, G + d * 1.5, G + d * 2.9], up=(0, -1, 0), n=30)
        fire(r, .10, 'sword', 1.)
        for z, L in ((.95, .62), (1.02, .5), (1.98, .7), (2.06, .55)):
            tongue(G + d * z + V3(.10, -.05, 0), (.5, -.2, 1), L, .13, (-.2, 0, .3))
            tongue(G + d * z + V3(-.12, -.05, 0), (-.6, -.1, 1), L * .8, .11, (.2, 0, .3))


def Matrix_(R):
    from mathutils import Matrix
    return Matrix([list(map(float, r)) for r in R])


def picture(name, step=None, path=None):
    from PIL import Image
    PARTS.clear()
    globals()[name]()
    if step is not None and step < 1:
        scattered(step)
    slug = f'zz_hollow_{name}_{os.getpid()}'
    m = Puppet(slug, 'Hollow, still', deck='Puppet', attribute='DARK', type='Machine', level=4, atk=1000, defense=1000, range='melee', reach=3., accent='#9a9cff', lore='A still, not a monster.')
    m.bone('root', (0, 0, 0), (0, 0, .25))
    m.bone('body', (0, 0, 1.), (0, 0, 1.4), 'root')
    for g, kind, c, grp in PARTS:
        m.add(g, 'body')
    m.stance({})
    for c, kw in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(3, 6))), ('summon', {})):
        m.clip(c, 10, {0: {}, 10: {}}, **kw)
    m.finish(ao=.4, ao_tint='#06061a', card=dict(clip='idle', frame=0, **{**CARD[name], **(dict(pitch=9, yaw=18) if step == 0 else {})}), soft=0)
    d = os.path.join(HERE, '..', '..', '..', 'assets', 'monsters', slug)
    a = Image.open(os.path.join(d, slug + '_art.png')).convert('RGBA')
    b = a.getbbox()
    print('PICTURE', name, step, a.size, b, 'CUT' if min(b[0], b[1], a.width - b[2], a.height - b[3]) <= 0 else 'whole')
    shutil.rmtree(d)
    if path:
        a.save(path)
        return
    a = a.crop(b)
    k = 900 / max(a.size)
    a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS).save(os.path.join(HERE, f'hollow_{name}.webp'), quality=90, method=6)


def entrance():
    """Three steps side by side on a dark calm ground: the sword among the fallen plates, the fire takes them up, the dragon stands."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    import tempfile
    tmp = tempfile.mkdtemp()
    ks = (0, .45, 1)
    ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), 'step', str(k), os.path.join(tmp, f'{i}.png')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for i, k in enumerate(ks)]
    assert not any(p.wait() for p in ps)
    W, H = 1600, 640
    y, x = np.mgrid[0:H, 0:W].astype(float)
    hor = 470
    v = np.where(y < hor, .10 + .16 * (y / hor) ** 2, .20 - .16 * ((y - hor) / (H - hor)))
    im = np.stack([v * 60, v * 62, v * 150], -1) + 6
    for cx, w, k in ((205, 200, .7), (650, 250, 1.0), (1245, 340, 1.25)):      # the light of the fire on air and ground
        a = np.exp(-(((x - cx) / w) ** 2 + ((y - 330) / 210) ** 2)) * 46 * k + np.exp(-(((x - cx) / (w * 1.1)) ** 2 + ((y - 545) / 46) ** 2)) * 62 * k
        im += a[..., None] * np.array([.42, .42, 1.])
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert('RGBA')
    for i, (cx, foot, h, wmax) in enumerate(((205, 580, 420, 385), (650, 592, 460, 470), (1245, 604, 580, 655))):
        a = Image.open(os.path.join(tmp, f'{i}.png')).convert('RGBA')
        a = a.crop(a.getbbox())
        k = min(h / a.height, wmax / a.width)
        a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS)
        x0, y0 = cx - a.width // 2, foot - a.height
        sh = Image.new('L', (W, H), 0)
        ImageDraw.Draw(sh).ellipse((cx - a.width * .44, foot - 26, cx + a.width * .44, foot + 16), fill=150)
        im = Image.composite(Image.new('RGBA', (W, H), (4, 4, 12, 255)), im, sh.filter(ImageFilter.GaussianBlur(12)))
        # a soft glow from the brightest parts of the fire
        l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); l.paste(a, (x0, y0), a)
        arr = np.asarray(l).astype(float)
        b = np.clip((arr[..., 2] - 150) / 105, 0, 1) * (arr[..., 3] / 255)
        gl = Image.fromarray((np.stack([b * 90, b * 90, b * 230], -1)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))
        im = ImageChops.add(im.convert('RGB'), gl).convert('RGBA')
        im.alpha_composite(l)
    im.convert('RGB').save(os.path.join(HERE, 'hollow_entrance.webp'), quality=90, method=6)
    shutil.rmtree(tmp)


if __name__ == '__main__':
    if sys.argv[1] == 'step':
        picture('ace', float(sys.argv[2]), sys.argv[3])
    elif sys.argv[1] == 'entrance':
        entrance()
    else:
        picture(sys.argv[1])
