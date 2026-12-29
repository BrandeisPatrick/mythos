"""Atelier - three stills for a new deck: a tailor's tools, and gowns worn by nobody. Black enamel, old bronze, satin, one thread of golden light that sews the family together.
python atelier.py small|medium|ace   -> atelier_<name>.webp beside this file (transparent, longest side 900 px). Only pictures: what the builder writes elsewhere is taken away again."""
import os
import shutil
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from marionette import *

BRONZE, WARM, DEEPB = '#997700', '#e2b948', '#3a2a06'
ENAMEL, SATIN, GLINT = '#0b090c', '#17110f', '#6a5a60'
THREAD, HOT, GOLDL = 'glow:#ffb930', '#fff0b8', '#ffb62e'


def bronze(t, lo=0., hi=3.):
    t.paint(BRONZE).light(.55, S(t.n[:, 2], .1, .95), WARM).light(.25, S(-t.n[:, 1], .6, 1), '#ffe08a').shade(.6, S(-t.n[:, 2], 0, .9), DEEPB)
    return dusk(t, lo, hi, .85, .5)


def enamel(t, lo=0., hi=3.):
    t.paint(ENAMEL).paint('#4a4450', S(t.n[:, 2], .45, .95) * .6).paint('#b8a88a', S(t.n[:, 2] * .8 - t.n[:, 0] * .5, .86, .98) * .55).paint('#5a4408', S(t.n[:, 0], .6, 1) * .5)
    return dusk(t, lo, hi, .85, .4)


def edge(m, path, wide, side, flat=.12, res=5, line=True, lo=0., hi=3.4, body=ENAMEL):
    """A blade: enamel in the middle, a line of bronze, a bright ground edge."""
    w = np.asarray(wide, float)
    g = tube(path, np.stack([w, np.maximum(w * flat, .0005)], 1), section=[(1, 0), (.55, .9), (0, 1.1), (-.55, .9), (-1, 0), (-.55, -.9), (0, -1.1), (.55, -.9)], res=res, sharp=25, cap='flat', up=side).use('metal')

    def fn(t):
        q = t.z / float(t.z.max())
        e = np.abs(t.x) / (np.interp(q, np.linspace(0, 1, len(w)), w) + 1e-4)
        t.paint(body).light(.28, S(t.n[:, 2], .1, .9), '#66606a')
        t.paint('#aeb2bc', S(e, .60, .64)).light(.5, S(e, .80, .95), '#ffffff').shade(.35, S(-t.n[:, 2], .1, 1) * S(e, .6, .7), '#0a0612')
        if line:
            t.paint(WARM, S(e, .50, .53) * (1 - S(e, .60, .63)))
        dusk(t, lo, hi, .9, .2)
    m.add(g.brush(fn), 'body')


def thread(m, pts, r=.012, ends=True):
    p = spline(np.asarray(pts, float), 10)
    n = len(p)
    rr = np.full(n, r) * (np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / 12 + .05) if ends else 1)
    g = tube(p, rr, 7, 1, sharp=180).paint('#ffba34').use(THREAD)
    m.add(g, 'body')


def satin(folds, lining=False, hem=True):
    def fn(t):
        fd = .5 + .5 * np.cos(t.x * folds)
        t.paint(SATIN).paint('#54401c', S(fd, .35, .80) * .75).paint('#d9b45a', S(fd, .84, .97) * .60).shade(.75, (1 - fd) ** 1.3, '#040204')
        if hem:
            t.paint(BRONZE, S(t.y, .93, .94)).light(.5, S(t.y, .93, .94) * fd, WARM)
    return fn


def needle(m, A, B, r, up=(0, 0, 1), eye=.17):
    """A great needle from its eye A to its point B: three-edged at the point, engraved bronze below the eye."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    L = np.linalg.norm(B - A)
    d = (B - A) / L
    up = unit(np.asarray(up, float) - d * (np.asarray(up, float) @ d))
    q = lambda s_, u=0.: A + d * s_ * L + up * u
    ps, rs = [], []
    for s_, k in ((eye, .95), (eye + .05, 1.25), (eye + .10, 1.0), (.45, .96), (.66, 1.12), (.80, 1.10), (.92, .62), (1, 0)):
        ps.append(q(s_)); rs.append(r * k)

    def shaft(t):
        z = t.z / float(t.z.max())
        a = t.around()
        t.paint('#8f939e').light(.6, S(t.n[:, 2], .1, .9), '#ffffff').shade(.55, S(-t.n[:, 2], 0, .9), '#141018')
        k = 1 - S(z, .40, .42)
        t.paint(ENAMEL, k).light(.4, k * S(t.n[:, 2], .3, .9), GLINT)
        h = ((t.z / (r * 5.5) + a / (2 * np.pi * r) * 1.0) % 1)
        t.paint(WARM, k * S(np.abs(h - .5), .36, .40)).raise_(.006, k * S(np.abs(h - .5), .36, .40))
        for c in (.02, .41, .125):
            t.paint(BRONZE, S(1 - np.abs(z - c) / .016, 0, .3)).light(.5, S(1 - np.abs(z - c) / .016, 0, .3) * S(t.n[:, 2], 0, .8), WARM)
    m.add(tube(ps, rs, 26, 8, sharp=60).use('metal').brush(shaft), 'body')
    loop = [q(eye + .012), q(eye - .03, r * 1.5), q(eye * .55, r * 2.25), q(eye * .16, r * 1.7), q(-.005), q(eye * .16, -r * 1.7), q(eye * .55, -r * 2.25), q(eye - .03, -r * 1.5), q(eye + .012)]
    m.add(tube(loop, [(r * .62, r * .95)] * 9, 14, 6, sharp=180, cap='flat').use('metal').brush(lambda t: bronze(t, 0, 3)), 'body')
    m.add(ball(1, 18, 12).scale(r * .7, r * .55, L * eye * .36).aim(q(eye * .50), d, up).paint('#ffd270').use(THREAD), 'body')
    return q


def banner(m, way, wide, folds, side, seed=1, twist=0., tail=.35, n=57, hem=True):
    """A length of satin along a way, narrow where it is held, torn at its end."""
    p = spline(np.asarray(way, float), 10)
    s_ = np.linspace(0, 1, len(p))
    pt = lambda q: np.array([np.interp(q, s_, p[:, j]) for j in range(3)])
    rs = np.random.RandomState(seed)
    k = 17
    tr = np.interp(np.linspace(-1, 1, n), np.linspace(-1, 1, k), np.where(np.arange(k) % 2, 1 - tail * (.6 + .4 * rs.rand(k)), .94 + .06 * rs.rand(k)))
    cols = []
    for u, r_ in zip(np.linspace(-1, 1, n), tr):
        c = []
        for v in np.linspace(0, 1, 17):
            q = v * r_
            d = unit(pt(min(q + .02, 1)) - pt(max(q - .02, 0)))
            a = unit(np.asarray(side, float) - d * (np.asarray(side, float) @ d))
            b = np.cross(d, a)
            tw = twist * q
            a, b = a * math.cos(tw) + b * math.sin(tw), b * math.cos(tw) - a * math.sin(tw)
            w = np.interp(q, np.linspace(0, 1, len(wide)), wide)
            c.append(pt(q) + a * u * w + b * math.cos(u * folds + q * 3) * w * .13 * S(q, .02, .25))
        cols.append(c)
    torn(m, cols, ['body'], lambda u, v, p_: np.ones((1, len(u))), satin(folds, hem=hem), .016)


# ---------------------------------------------------------------- the three
def small(m):
    """A needle as a flying lance; the satin it has just run through is dragged along like a comet's tail, and the thread of light leaves its eye."""
    A, B = V3(1.62, .55, 1.98), V3(-1.95, -.75, .70)
    q = needle(m, A, B, .118, (0, -.45, 1), .17)
    d = unit(B - A)
    c = q(.60)
    way = [c + V3(-.16, -.10, -.02), c + V3(.18, .02, .22), c + V3(.66, .20, .62), c + V3(1.24, .42, .74), c + V3(1.80, .62, 1.12), c + V3(2.42, .80, 1.12), c + V3(2.95, .95, 1.52)]
    banner(m, way, [.13, .30, .50, .60, .62, .56, .44], 8, (0, -.75, .8), 3, .55, .40)
    way = [c + V3(-.12, -.10, -.06), c + V3(.22, .02, -.26), c + V3(.66, .14, -.44), c + V3(1.10, .28, -.34), c + V3(1.56, .40, -.58)]
    banner(m, way, [.12, .24, .34, .32, .22], 7, (0, -.8, .7), 9, -.5, .45)
    for k in (.555, .635):
        m.add(ring(.150, .036, 30, 10).aim(q(k), d).use('metal').brush(lambda t: bronze(t, 0, 3)), 'body')
    e = q(.085)
    thread(m, [e + V3(.02, .14, .02), e + V3(-.02, -.16, .02), e + V3(.26, -.10, -.22), e + V3(.62, .05, -.10), e + V3(.70, .10, -.62), e + V3(.12, -.05, -1.02), e + V3(-.60, -.15, -1.02), e + V3(-.98, -.2, -1.42), e + V3(-.55, -.1, -1.66)], .020)


def medium(m):
    """Tailor's shears, standing on one point like a heron on its leg: two long sickle blades, the upper one lifted and toothed; the satin between them is already cut."""
    P = V3(.25, 0, 1.95)                                     # the screw
    def half(d, u, y, L, wide, bow, big, n_, teeth=False):
        d, u = unit(d), unit(u)
        s_ = unit(np.cross(d, (0, 1, 0)))
        o = P + V3(0, y, 0)
        way = [o - d * .22 - s_ * bow * .02, o + d * .06, o + d * L * .30 + s_ * bow * .13, o + d * L * .60 + s_ * bow * .20, o + d * L * .84 + s_ * bow * .13, o + d * L]
        edge(m, way, np.array([.70, .95, 1., .84, .50, 0]) * wide, V3(0, 1, 0), .15, 8, lo=-.3, hi=2.9)
        if teeth:                                            # the edge is cut like that of pinking shears
            p = spline(np.array(way), 10)
            n = len(p)
            w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 6), np.array([.70, .95, 1., .84, .50, 0]) * wide)
            t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
            e = np.cross(t, V3(0, 1, 0)) * -teeth
            a, b = int(n * .26), int(n * .93)
            g = fangs((p + e * (w * .80)[:, None])[a:b:3], unit(e[(a + b) // 2]), lambda q: .115 - .05 * q, 13, .022, .05)
            m.add(g, 'body')
        n = unit(np.cross(u, (0, 1, 0))) * n_
        shank = [o - d * .20, o + u * .14, o + u * .46 + n * .10, o + u * .80 + n * .10]
        m.add(tube(shank, [(.125, .062), (.105, .064), (.070, .064), (.074, .066)], 18, 7, sharp=180).use('bone').brush(lambda t: enamel(t, 0, 3.6)), 'body')
        c = o + u * (.80 + big * .56) + n * (.10 + big * .10)
        loop = [c + n * (math.sin(t_) * .30 * big * (1 + .25 * math.cos(t_)) + .10 * big * (1 - math.cos(t_)) * .5) - u * math.cos(t_) * .60 * big for t_ in np.linspace(0, 2 * np.pi, 29)]
        rr = [(.056 + .040 * math.sin(k * math.pi) ** 2, .062) for k in np.linspace(0, 1, 29)]
        m.add(tube(loop, rr, 16, 2, sharp=180, cap='flat').use('bone').brush(lambda t: enamel(t, 0, 3.8)), 'body')
        cc = np.mean(loop, 0)
        m.add(tube([cc + (q - cc) * .83 for q in loop], .022, 8, 2, sharp=180, cap='flat').use('metal').brush(lambda t: bronze(t, 0, 3.8)), 'body')
        for k in (.10, .74):
            m.add(ring(.098 - .018 * (k > .3), .024, 24, 8).aim(o + u * k + n * .10 * (k > .3), u).use('metal').brush(lambda t: bronze(t, 0, 3.8)), 'body')
    half((.02, 0, -1), (.12, 0, 1), .055, 1.94, .205, -1, .92, 1)
    half((-.985, 0, -.10), (.90, 0, .50), -.055, 2.10, .200, -1, .78, -1, teeth=-1)
    m.add(lathe([(0, .11), (.08, .105), (.175, .07), (.195, .02), (.195, -.04), (0, -.04)], 36, 3, sharp=60).aim(P + V3(0, -.12, 0), (0, -1, 0)).use('metal').brush(lambda t: bronze(t, 1., 2.6)), 'body')
    m.add(ball((.095, .040, .095), 22, 12).move(*(P + V3(0, -.225, 0))).paint('#ffc648').use(THREAD), 'body')
    # the satin in its jaws: it hangs over the lower blade and is open where it was cut
    c = P + V3(-.50, .0, -.44)
    banner(m, [c + V3(.36, .12, .16), c + V3(.02, .02, -.02), c + V3(-.30, -.05, -.34), c + V3(-.52, -.04, -.82), c + V3(-.98, .02, -1.12), c + V3(-1.32, .05, -1.62)], [.10, .30, .42, .46, .48, .40], 8, (.62, -.45, .62), 5, .35, .40)
    thread(m, [P + V3(*p) for p in ((-1.60, -.16, -.62), (-1.10, -.22, -.32), (-.52, -.24, -.20), (-.10, -.26, -.27), (.24, -.26, -.10), (.20, -.26, .20), (-.12, -.26, .20), (-.26, -.24, .60), (-.12, -.20, 1.10), (.30, .16, 1.46), (.62, .02, 1.02), (1.05, -.16, .86), (1.62, -.05, .92), (1.80, .05, .36), (1.52, 0, -.10), (1.76, 0, -.62))], .018)


def ace(m):
    """An empty ball gown whose skirt is made of blades. Nobody is in it; there is only light under the hem and at the neck."""
    a0 = math.radians(118)                                  # where the train goes
    ext = lambda a: 1 + .62 * max(0., math.cos(a - a0)) ** 3
    pol = lambda a, r, z, k=1.: V3(math.sin(a) * r * (1 + (ext(a) - 1) * k), -math.cos(a) * r * .92 * (1 + (ext(a) - 1) * k), z)
    # the light under the skirt, and dark satin over it
    cols = [[pol(a, r, z, k) for r, z, k in ((.17, 1.74, 0), (.34, 1.42, .1), (.62, .95, .4), (.92, .48, .8), (1.16, .10, 1.))] for a in np.linspace(0, 2 * np.pi, 73)]
    g = loft(cols, res=3, cross=1, sharp=180)
    g.paint('#2a1a02').tint('#d08a10', 1 - S(g.v[:, 2], .25, 1.0)).tint('#ffe6a0', 1 - S(g.v[:, 2], .05, .42))
    m.add(g.use(THREAD), 'body')
    rows = ((13, .19, 1.76, .60, 1.10, .125, .05), (17, .36, 1.42, .92, .66, .150, .15), (21, .60, 1.04, 1.24, .26, .165, .5), (25, .86, .64, 1.52, .015, .170, 1.))
    for i, (n, r0, z0, r1, z1, w, k) in list(enumerate(rows))[::-1]:
        for j in range(n):
            a = 2 * np.pi * (j + .5 * (i % 2)) / n
            q = lambda s_, o: pol(a, r0 + (r1 - r0) * s_ + o, z0 + (z1 - z0) * s_, k * s_ + (1 - s_) * k * .5)
            kk = 1 + .35 * (ext(a) - 1) * k
            out = unit(V3(math.sin(a), -math.cos(a), .55))
            edge(m, [q(0, .015), q(.28, .075), q(.58, .085), q(.84, .045), q(1.02, .10)], np.array([.60, .92, 1., .70, 0]) * w * kk, out, .13, 3, lo=-.2, hi=2.2)
    # the bodice: satin, bronze stays, laced in front with light; above it nobody
    N = 73
    def top(a):
        return 2.44 + .055 * math.cos(2 * a) - .10 * math.exp(-(((a + np.pi) % (2 * np.pi) - np.pi) / .30) ** 2) + .06 * (math.cos(a) < 0)
    cols = []
    for a in np.linspace(0, 2 * np.pi, N):
        c = []
        for v in np.linspace(0, 1, 9):
            z = 1.70 + (top(a) - 1.70) * v
            r = np.interp(z, [1.70, 1.82, 2.05, 2.25, 2.44, 2.6], [.235, .185, .240, .292, .285, .27])
            f = 1 + .10 * math.exp(-(((a + np.pi) % (2 * np.pi) - np.pi) - .5) ** 2 / .08) * S(z, 2.0, 2.3) + .10 * math.exp(-(((a + np.pi) % (2 * np.pi) - np.pi) + .5) ** 2 / .08) * S(z, 2.0, 2.3)
            c.append(V3(math.sin(a) * r * f, -math.cos(a) * r * .78 * f, z))
        cols.append(c)
    g = loft(cols, res=2, cross=1, sharp=180)
    k_ = len(g.v) // N
    g.p0 = np.stack([np.repeat(np.linspace(-np.pi, np.pi, N), k_), np.tile(np.linspace(0, 1, k_), N), np.zeros(len(g.v))], 1)
    def bod(t):
        a = np.abs(t.x)                                     # pi in front
        ins = S(-(t.wx * t.n[:, 0] + t.wy * t.n[:, 1]), 0, .05)
        t.paint('#1a1310').paint('#5a4520', S(t.n[:, 2] + .5 * np.abs(t.n[:, 0]), .30, .9) * .6).light(.35, S(-t.n[:, 1], .75, 1) * S(t.y, .3, .7), '#e8c878')
        for c in (2.62, 2.05, 1.35, .7):
            s_ = S(1 - np.abs(a - c) / .055, 0, .4)
            t.paint(BRONZE, s_).light(.5, s_ * S(t.n[:, 2] - t.n[:, 1], .2, 1), WARM).raise_(.008, s_)
        h = np.maximum(S(t.y, .94, .95), 1 - S(t.y, .04, .05))
        t.paint(BRONZE, h).light(.5, h * S(t.n[:, 2] - t.n[:, 1], .2, 1), WARM)
        t.paint('#1a0e02', ins).paint('#ff9e1a', ins * S(-t.y, -1., -.55) * .8)
    m.add(velvet(g.solidify(.020)).brush(bod), 'body')
    fl = ball((.21, .155, .05), 24, 10).move(0, 0, 2.16)
    m.add(fl.paint('#ffd270').use(THREAD), 'body')
    lace = []
    for i in range(9):
        z = 1.80 + i * .062
        r = np.interp(z, [1.70, 1.82, 2.05, 2.25, 2.44], [.235, .185, .240, .292, .285]) * .78 + .030
        lace.append(V3((.055 if i % 2 else -.055), -r, z))
    m.add(tube(lace, .0095, 6, 1, sharp=180).paint('#ffcf60').use(THREAD), 'body')
    # the collar: a fan of long needles behind the empty neck, tied by one arc of light
    tips = []
    for i, b in enumerate(np.linspace(-78, 78, 13)):
        r = math.radians(b)
        L = 1.02 - .30 * abs(b / 78) ** 1.5
        a, d = V3(math.sin(r) * .20, .20, 2.42 + .05 * math.cos(r)), unit((math.sin(r) * 1.0, .34, math.cos(r) + .06))
        edge(m, [a, a + d * L * .3, a + d * L * .72, a + d * L], np.array([.030, .062, .052, 0]) * (1 - .15 * abs(b / 78)), V3(0, -1, .3), .16, 4, lo=1.6, hi=3.2)
        tips.append(a + d * L * .60 + V3(0, -.022, 0))
        m.add(ball(.026, 10, 8).move(*(a + d * L * .60 + V3(0, -.02, 0))).use('metal').brush(lambda t: bronze(t, 1, 3)), 'body')
    m.add(tube(tips, .0085, 6, 4, sharp=180).paint('#ffcf60').use(THREAD), 'body')
    # two empty sleeves: a puff, a long fall of satin, an open cuff with light in it
    def sleeve(p, w0, bell, sd):
        p = spline(np.asarray(p, float), 8)
        s_ = np.linspace(0, 1, len(p))
        cs = []
        side = V3(0, 1, 0)
        fr = []
        for i in range(len(p)):
            d = unit(p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)])
            side = unit(side - d * (side @ d)); fr.append((side, np.cross(d, side)))
        for a in np.linspace(0, 2 * np.pi, 49):
            c = []
            for i in range(0, len(p), 2):
                q = s_[i]
                r = np.interp(q, [0, .10, .22, .34, .60, .82, 1], [.10, .185, .195, .110, .082, .115, bell]) * w0
                r *= 1 + .10 * math.cos(a * 9) * S(q, .02, .1) * (1 - S(q, .28, .36)) + .12 * math.cos(a * 7 + 1) * S(q, .7, 1)
                u, v = fr[i]
                c.append(p[i] + (u * math.cos(a) + v * math.sin(a)) * r)
            cs.append(c)
        def sl(t):
            fd = .5 + .5 * np.cos(t.x * np.pi * 9)
            t.paint(SATIN).paint('#54401c', S(t.n[:, 2], .1, .8) * .8).paint('#d9b45a', S(t.n[:, 2] - .4 * t.n[:, 1], .80, 1.15) * .6).shade(.5, (1 - fd) * (1 - S(t.y, .28, .36)), '#040204')
            t.paint(BRONZE, S(1 - np.abs(t.y - .33) / .018, 0, .3)).paint(BRONZE, S(t.y, .955, .965)).light(.4, S(t.y, .955, .965), WARM)
        torn(m, cs, ['body'], lambda u, v, p_: np.ones((1, len(u))), sl, .012)
        e = p[-1]; d = unit(p[-1] - p[-3])
        m.add(ball((bell * w0 * .66, bell * w0 * .66, .03), 18, 8).aim(e - d * .06, d).paint('#ffd270').use(THREAD), 'body')
        return e
    eR = sleeve([(-.24, .0, 2.36), (-.42, -.02, 2.42), (-.66, -.10, 2.30), (-.98, -.32, 2.18), (-1.26, -.58, 2.40), (-1.40, -.72, 2.66)], 1., .20, -1)
    eL = sleeve([(.24, .0, 2.36), (.42, -.02, 2.40), (.62, -.05, 2.20), (.86, -.18, 1.86), (1.12, -.40, 1.66), (1.42, -.55, 1.62)], 1., .22, 1)
    # the needle that it leads without a hand, and the thread
    q = needle(m, V3(-1.02, -.95, 3.30), V3(-1.98, -1.05, .95), .060, (1, 0, .2), .13)
    e = q(.065)
    thread(m, [e + V3(0, -.08, 0), e + V3(.22, -.05, .16), e + V3(.12, .10, -.30), eR + V3(.02, -.02, .10), eR + V3(-.02, .02, -.02)], .014)
    thread(m, [eL, eL + V3(.22, -.05, .0), eL + V3(.42, -.1, -.35), eL + V3(.15, -.5, -.80), V3(.75, -1.38, .72), V3(-.15, -1.42, .86), V3(-1.05, -1.05, .60), V3(-1.75, -.65, .30), V3(-2.05, -.55, .62)], .016)


CARD = dict(small=dict(yaw=6, pitch=0, zoom=1.0, fov=36), medium=dict(yaw=10, pitch=3, zoom=.95, fov=34), ace=dict(yaw=8, pitch=4, zoom=.95, fov=34))


def picture(name):
    from PIL import Image
    slug = 'zz_atelier_' + name
    m = Puppet(slug, 'Atelier, still', deck='Puppet', attribute='LIGHT', type='Machine', level=4, atk=1000, defense=1000, range='melee', reach=3., accent='#ffcf70', lore='A still, not a monster.')
    m.bone('root', (0, 0, 0), (0, 0, .25))
    m.bone('body', (0, 0, 1.), (0, 0, 1.4), 'root')
    globals()[name](m)
    m.stance({})
    for c, kw in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(3, 6))), ('summon', {})):
        m.clip(c, 10, {0: {}, 10: {}}, **kw)
    m.finish(ao=.4, ao_tint='#0a0608', card=dict(clip='idle', frame=0, **CARD[name]), soft=0)
    d = os.path.join(HERE, '..', '..', '..', 'assets', 'monsters', slug)
    a = Image.open(os.path.join(d, slug + '_art.png')).convert('RGBA')
    b = a.getbbox()
    print('PICTURE', name, a.size, b, 'CUT' if min(b[0], b[1], a.width - b[2], a.height - b[3]) <= 0 else 'whole')
    a = a.crop(b)
    k = 900 / max(a.size)
    a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS).save(os.path.join(HERE, f'atelier_{name}.webp'), quality=90, method=6)
    shutil.rmtree(d)


if __name__ == '__main__':
    picture(sys.argv[1])
