"""Drafts of the Tech deck, round three: stills only, no rig, no clips. Nothing here writes into assets/.
  /opt/blender-venv/bin/python blender/decks/draft3/tech.py omnistar_a [...]   -> blender/decks/draft3/<slug>_<a|b>.webp
"""
import os
import subprocess
import sys
import tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from tech import *

DRAFTS = {}


def draft(f):
    DRAFTS[f.__name__] = f
    return f


def crop(png, name, side=900):
    """The whole monster on clear ground, its longest side 900 px."""
    from PIL import Image
    im = Image.open(png).convert('RGBA')
    b = im.getbbox()
    if min(b[0], b[1], im.width - b[2], im.height - b[3]) < 4:
        print('WARNING', name, 'touches the edge', b)
    im = im.crop(b)
    k = side / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(os.path.join(HERE, name + '.webp'), quality=90, method=6)
    print('DRAFT', name, im.size, b, flush=True)


class Still(Whole):
    """A monster that only has to stand for its picture: one bone, one moment."""

    def __init__(s, name):
        super().__init__(name, name, level=8, atk=0, defense=0, lore='')

    def p(s, g, art=None, mirror=False):
        return s.put(plain_(g) if g.mat == 'skin' or art else g, 'rig', mirror, art)

    def lit(s, g, c='#dffbff'):
        return s.add(g.use(LIGHT).paint(c), 'rig')

    def air(s, g, c=CYAN, a=.3):
        g.use('fx').paint(c); g.col[:, 3] = a
        return s.add(g, 'rig', fx=True)

    def bolt(s, a, b, r=.02, seed=1, rough=.16, n=9, forks=1, c=CYAN):
        """Lightning: a white thread in a soft blue sleeve."""
        g = np.random.RandomState(seed)
        a, b = A(*a), A(*b); L = np.linalg.norm(b - a)
        P = [a + (b - a) * k / n + (g.normal(0, rough * L / n * 2, 3) if 0 < k < n else 0) for k in range(n + 1)]
        s.air(tube(P, [r] * (n + 1), sides=6, res=1), '#f2fdff', 1.); s.air(tube(P, [r * 2.6] * (n + 1), sides=8, res=1), c, .28)
        for _ in range(forks):
            i = g.randint(2, n - 1); d = (b - a) / L + g.normal(0, .8, 3)
            s.bolt(P[i], P[i] + d * L * g.uniform(.18, .32), r * .6, g.randint(9999), rough, 5, 0, c)

    def star(s, c, r, glow=2.1):
        s.lit(egg(r, c, 28, 16), '#f2fdff')
        for k, a in ((1.35, .34), (glow, .13)):
            s.air(egg(r * k, c, 26, 14), CYAN, a)

    def still(s, yaw=34, pitch=4, zoom=1., fov=34, shift=(0, 0)):
        s.stance({'rig': dict(loc=(0, 0, 0))})
        s.play('idle', 20, {10: {}}, loop=True)
        with tempfile.TemporaryDirectory() as d:
            s.finish(ao=.3, texture=1024, out=d, card=dict(clip='idle', frame=10, yaw=yaw, pitch=pitch, zoom=zoom, fov=fov, shift=shift))
            crop(os.path.join(d, s.slug + '_art.png'), s.slug)


BLACKGLASS = [(-1, '#04060b'), (-.3, '#0a0f18'), (.25, '#131c2a'), (.7, '#24344b'), (1, '#4a6684')]


def dark(t, ramp=BLACKGLASS):
    steel(t, ramp, .9)


def shell(c, r0, r1, az, el, out=0., n=12, gap=.03):
    """A piece of a thick ball: az, el = (from, to) in degrees; out: how far it has flown from the middle. Painter: t.x azimuth, t.y elevation (0..1), t.z 1 outside, 0 inside."""
    a0, a1, e0, e1 = np.radians([*az, *el])
    d0 = A(np.cos((e0 + e1) / 2) * np.cos((a0 + a1) / 2), np.cos((e0 + e1) / 2) * np.sin((a0 + a1) / 2), np.sin((e0 + e1) / 2))
    v, own = [], []
    for k, r in ((1, r1), (0, r0)):
        for i in range(n + 1):
            for j in range(n + 1):
                a, e = a0 + (a1 - a0) * i / n, e0 + (e1 - e0) * j / n
                v.append(A(np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)) * r + A(*c) + d0 * out); own.append((i / n, j / n, k))
    N = n + 1; I = lambda k, i, j: k * N * N + i * N + j
    f = [(I(1 - k, i, j), I(1 - k, i + 1, j), I(1 - k, i + 1, j + 1), I(1 - k, i, j + 1))[::1 if k else -1] for k in (0, 1) for i in range(n) for j in range(n)]
    for i in range(n):
        f += [(I(0, i, 0), I(0, i + 1, 0), I(1, i + 1, 0), I(1, i, 0)), (I(0, i + 1, n), I(0, i, n), I(1, i, n), I(1, i + 1, n)), (I(0, 0, i + 1), I(0, 0, i), I(1, 0, i), I(1, 0, i + 1)), (I(0, n, i), I(0, n, i + 1), I(1, n, i + 1), I(1, n, i))]
    g = outward(Geo(np.array(v), f, sharp=40)); g.p0 = np.array(own)
    g.d0 = d0
    return g


# ================================================================ omnistar
@draft
def omnistar_a(m):
    """A gyroscope of great dark blades turns round a black sun that swallows the light."""
    C = A(0, 0, 2.2)
    def band(R, w):
        def fn(t):
            dark(t)
            groove(t, np.abs(t.y) - w * .30, .012); L_ = 2 * np.pi * R; k = (t.x / (L_ / 24)) % 1
            groove(t, np.minimum(k, 1 - k) * L_ / 24, .010, on=t.soft(w * .30 - np.abs(t.y)))
            t.paint(CYAN, t.soft(.018 - np.abs(t.y)) * t.soft(-t.z) * 1.)
            t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(np.abs(t.y) - w * .40) * t.soft(t.z))
        return fn
    for R, w, h, rot in ((2.05, .56, .20, (8, 0, 12)), (1.58, .36, .13, (62, 24, 0)), (1.16, .28, .11, (-48, 52, 20))):
        m.p(hoop(R, w, h, (0, 0, 0), seg=96, K=8).rot(*rot).move(*C), band(R, w))
        r_ = hoop(R - h * .55, .045, .03, (0, 0, 0), seg=96, K=4).rot(*rot).move(*C); m.lit(r_, '#9ff0ff')
    # four crescent blades grow out of the outer ring, all in the sense of its turning
    for k in range(4):
        a = np.radians(90 * k + 20); pts = []
        for q in np.linspace(0, 1, 6):
            b = a + q * .95; r = 2.05 + .05 + q ** 1.4 * .80
            pts.append(A(np.cos(b) * r, 0, np.sin(b) * r))
        g = wing(pts, [(.03, .02), (.20, .14), (.22, .15), (.15, .12), (.08, .07), (.004, .004)], [.08, .15, .13, .09, .05, .006], up=(0, 1, 0), along=(np.cos(a), 0, np.sin(a)), tip=0, N=40, K=8, curl=True)
        m.p(g.rot(8, 0, 12).move(*C), lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(-t.y - .02)), t.paint(CYAN, t.soft(.010 - np.abs(t.y + .01)))))
    # the black sun: glass that shows nothing, a thin burning rim, tongues of light drawn in
    m.p(egg(.60, C, 44, 26), lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#010205'), (.6, '#05080e'), (1, '#16283c')])))
    y, p = np.radians(28), np.radians(6); V = A(np.sin(y) * np.cos(p), -np.cos(y) * np.cos(p), np.sin(p))      # towards the camera: the light stands behind the sun
    B = C - V * .25; e = unit(np.cross(V, (0, 0, 1))); u = np.cross(e, V)
    n = 72; rr, al = (.50, .635, .70, .86, 1.12), (1., 1., .55, .20, 0.)
    g = Geo([B + (e * np.cos(b) + u * np.sin(b)) * q for q in rr for b in np.linspace(0, 2 * np.pi, n, endpoint=False)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)], mat='fx', sharp=180).paint('#a8f0ff')
    g.col[:n * 2, :3] = rgb('#f4feff'); g.col[:, 3] = np.repeat(al, n); m.add(g, 'rig', fx=True)
    for k in range(11):                                                      # tongues of light, all drawn round the same way
        b = k * 2 * np.pi / 11 + .3 * np.sin(k * 5); L_ = .34 + .22 * ((k * 7) % 5) / 4
        P = [B + (e * np.cos(b + q * .75) + u * np.sin(b + q * .75)) * (.60 + L_ * q ** 1.2) for q in np.linspace(0, 1, 6)]
        m.air(tube(P, [.055, .05, .04, .028, .014, 0], sides=8, res=4), '#c8f7ff', .8)
    m.still(yaw=28, pitch=6, zoom=1.0)


@draft
def omnistar_b(m):
    """A floating needle as tall as a tower, split along its length; in the gap stands one bolt of light."""
    def half(t):
        dark(t); k = (t.x / .42) % 1
        groove(t, np.minimum(k, 1 - k) * .42, .011, on=t.soft(np.abs(t.y) - .03)); groove(t, np.abs(t.y) - .17, .010)
        t.paint(t.ramp(t.n[:, 2] * .3 + .5, IVORY), t.soft(t.y - .235))
        t.paint(CYAN, t.soft(.010 - np.abs(np.abs(t.y) - .10)) * t.soft((np.sin(t.x * 3.1)) - .2))
    Zs = np.array([-2.7, -1.9, -1.0, -.1, .7, 1.7, 2.8, 4.0]); w = np.array([.0, .16, .30, .40, .34, .24, .13, .0])
    for q in (1, -1):
        P = [A(q * (.12 + w_ * .55 + (.10 if z > 0 else .04) * (1 - abs(z) / 4.2)), 0, z) for z, w_ in zip(Zs, w)]
        g = wing(P, [(k * .95 + .004, k * .95 + .004) for k in w], [k * .95 + .004 for k in w], up=(q, 0, 0), along=(0, 1, 0), tip=0, N=70, K=10, power=.8)
        m.p(g, half)
        for z, L, s in ((-.55, 1.35, 1), (.75, .72, 1)):                      # swept fins, like the feathers of an arrow
            r = .62 if z < 0 else .50
            f = wing([A(q * r * .7, 0, z + .35), A(q * (r + L * .35), 0, z - .05), A(q * (r + L * .75), 0, z - .75), A(q * (r + L * .82), 0, z - 1.55)], [(.30, .26), (.24, .20), (.12, .12), (.004, .004)], [.10, .08, .05, .006], up=(0, 1, 0), along=(q * .5, 0, 1), tip=0, N=34, K=8)
            m.p(f, lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .4 + .4, IVORY), t.soft(np.abs(t.y) - .15)), t.paint(CYAN, t.soft(.010 - np.abs(t.y)))))
    m.air(tube([(0, 0, z) for z in (-2.6, -1.2, 0, 1.6, 3.7)], [0, .035, .055, .04, 0], sides=10, res=6), '#f4feff', 1.); m.air(tube([(0, 0, z) for z in (-2.7, -1.2, 0, 1.6, 3.9)], [0, .10, .16, .11, 0], sides=14, res=6), CYAN, .35)
    m.star(A(0, 0, .02), .17, 2.4)
    for k, z in enumerate((-1.7, -.9, .9, 1.8, 2.7)):
        x = .16 + .30 * (1 - abs(z) / 4); m.bolt((-x, 0, z), (x, 0, z + .25), .012, k + 3, .2, 6, 0)
    for R, z, h in ((1.05, -.05, .10), (.72, 1.15, .07)):                     # two thin rings hold the halves in their field
        m.p(ring(R, .03, 72, 8, section=[(.02, 0), (.055, h * .5), (0, h), (-.05, h * .5)]).rot(10, 0, 0).move(0, 0, z), lambda t: steel(t, GUNMETAL)); m.lit(ring(R - .06, .012, 72, 6).rot(10, 0, 0).move(0, 0, z + h * .5), '#9ff0ff')
    m.still(yaw=26, pitch=-6, zoom=1.0)


# ================================================================ palmagon
@draft
def palmagon_a(m):
    """A horseshoe magnet as high as a gate; between its clawed poles it crushes a ball of lightning."""
    a = np.linspace(-200, 20, 15)
    P = [A(np.cos(np.radians(q)) * 1.28, 0, np.sin(np.radians(q)) * 1.28 + 1.62) for q in a]
    P = [P[0] + A(.10, 0, .62)] + P + [P[-1] + A(-.10, 0, .62)]
    g = pebble(P, [(.36, .33)] * len(P), 5.5, 36, 5, cap='flat', up=(0, 1, 0)); L = g.L
    def u(t):
        dark(t); e = np.minimum(t.z, L - t.z)
        t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(.78 - e)); groove(t, e - .78, .016); t.paint(CYAN, t.soft(.012 - np.abs(e - .82)))
        for z in (1.10, 1.25, 1.40, 1.55, 1.70):
            groove(t, e - z, .026)
        for z in (1.175, 1.325, 1.475, 1.625):
            t.paint('#8a4f26', t.soft(.045 - np.abs(e - z))); t.light(.5, t.soft(.02 - np.abs(e - z)) * smoothstep(t.n[:, 2], 0, .6), '#ffc890')
        k = (e / .42) % 1; groove(t, np.minimum(k, 1 - k) * .42, .009, on=t.soft(e - 1.85)); groove(t, np.abs(t.x) - .22, .009, on=t.soft(e - 1.85))
        bolts(t, np.abs(t.x) - .29, np.minimum(k, 1 - k) * .42 - .07, .022, t.soft(e - 1.85))
    m.p(g, u)
    B = A(0, 0, 3.02)
    for q in (1, -1):                                                        # three steel talons on each pole, bent in over the ball
        T_ = P[-1] if q > 0 else P[0]
        for y, up_ in ((-.24, .55), (0, 1.0), (.24, .55)):
            w = [T_ + A(0, y, -.10), T_ + A(q * .10, y * 1.6, .42), B + A(q * .66, y * 1.9, .30 + .42 * up_), B + A(q * .26, y * 1.3, .28 + .48 * up_)]
            m.p(wing(w, [(.13, .13), (.13, .13), (.09, .09), (.004, .004)], [.20, .17, .11, .008], up=(0, 1, 0), along=(q, 0, .3), tip=0, N=40, K=8, curl=True), lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(t.x - .55)), t.paint(CYAN, t.soft(.010 - np.abs(t.x - .53)))))
    m.star(B, .36, 1.75)
    for k in range(7):
        a = k * .9; d = A(np.cos(a), np.sin(k * 2.2) * .7, np.sin(a)); d = unit(d); q = 1 if d[0] > 0 else -1
        m.bolt(B + d * .3, (P[-1] if q > 0 else P[0]) + A(-q * .30, d[1] * .3, d[2] * .35 - .1), .020, k + 1, .22, 7, 1)
    for k in range(6):
        a = k * 1.05 + .3; m.bolt(B + A(np.cos(a) * .3, -.2, np.sin(a) * .3), B + A(np.cos(a) * .72, -.35, np.sin(a) * .72), .013, k + 30, .3, 5, 0)
    # two hooked feet so that it stands like an anchor
    for q in (1, -1):
        m.p(wing([A(q * .35, 0, .36), A(q * 1.0, -.05, .18), A(q * 1.55, -.12, .22), A(q * 1.95, -.15, .62)], [(.20, .20), (.18, .18), (.13, .13), (.004, .004)], [.42, .32, .18, .01], up=(0, 1, 0), along=(0, 0, 1), tip=0, N=36, K=8, curl=True), lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(t.x - 1.15)), groove(t, t.x - 1.10, .012, True)))
    m.still(yaw=26, pitch=2, zoom=1.0)


@draft
def palmagon_b(m):
    """A black mine: its armour has burst open into hanging spiked plates, and between them burns the heart."""
    C = A(0, 0, 2.0)
    g_ = np.random.RandomState(3)
    def plate(t):
        dark(t); e = np.minimum(np.minimum(t.x, 1 - t.x), np.minimum(t.y, 1 - t.y))
        groove(t, e - .13, .012, on=t.soft(t.z - .5)); t.paint('#0b2a40', t.soft(.5 - t.z)); t.paint(CYAN, t.soft(.5 - t.z) * t.soft(.030 - np.abs(e - .14), .02)); t.paint(CYAN, t.soft(.5 - np.abs(t.z - .5)) * t.soft(.06 - np.abs(t.z - .5)))
        t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(.045 - e) * t.soft(t.z - .6))
        bolts(t, (np.abs(t.x - .5) - .30), (np.abs(t.y - .5) - .30), .035, t.soft(t.z - .6))
    for ring_, (e0, e1, n, tw) in enumerate(((22, 82, 4, 30), (-22, 18, 6, 0), (-82, -26, 4, 60))):
        for k in range(n):
            a0 = tw + 360 / n * k
            out = .38 + .20 * g_.rand() + (.22 if ring_ == 1 and k in (4, 5) else 0)
            g = shell(C, .80, 1.10, (a0 + 4, a0 + 360 / n - 4), (e0, e1), out)
            m.p(g, plate); d, p = g.d0, C + g.d0 * (1.06 + out)
            s = turned_on([(-.06, .25), (.02, .25), (.08, .19), (.12, .16), (.75, .012), (.77, 0)], p, d, 6, 20)
            m.p(s, lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .5 + .3, IVORY), t.soft(t.z - .42)), t.paint(CYAN, t.soft(.016 - np.abs(t.z - .10)))))
            if k % 2 == ring_ % 2:
                m.bolt(C + d * .42, C + d * (.78 + out), .018, k * 7 + ring_, .25, 6, 1)
    m.star(C, .46, 1.7)
    m.still(yaw=20, pitch=8, zoom=1.0)


# ================================================================ repulsar
def cap_(t, z0=.42):
    dark(t); t.paint(t.ramp(t.n[:, 2] * .6 + .3, IVORY), t.soft(t.z - z0)); t.paint(CYAN, t.soft(.012 - np.abs(t.z - z0 + .03)))


@draft
def repulsar_a(m):
    """A low black crab swings two magnet hammers bigger than itself; between their poles the air tears."""
    def back(t):
        dark(t); x, y = t.wx, t.wy; r = np.hypot(x / 1.35, (y - .1) / 1.0)
        up_ = smoothstep(t.n[:, 2], .1, .3)
        for k in (.42, .72):
            groove(t, r - k, .014, k > .5, on=up_)
        groove(t, np.abs(x) - .16 - .30 * np.clip(.4 - y, 0, 2), .012, on=up_ * t.soft(r - .42)); t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(.055 - np.abs(r - .92)) * up_)
        t.paint(CYAN, t.soft(.16 - r) * up_); groove(t, r - .20, .016, on=up_)
    g = egg((1.35, 1.0, .46), seg=48, rings=24, sq=2.5); m.p(g.move(0, .1, .98), back)
    m.p(pebble([(-.95, -.62, .82), (0, -.86, .78), (.95, -.62, .82)], [(.16, .20)] * 3, 3, 24, 8), lambda t: (steel(t, GUNMETAL), groove(t, np.abs(t.wz - .80) - .02, .012, True)))
    for k in range(-4, 5):                                                   # a row of short horns along the front edge
        a = np.radians(-90 + k * 17); p = A(np.cos(a) * 1.30, .1 + np.sin(a) * .96, 1.02)
        m.p(tube([p, p + A(np.cos(a) * .16, np.sin(a) * .16, .06), p + A(np.cos(a) * .30, np.sin(a) * .30, .20)], [.075, .055, 0], sides=8, res=4), lambda t: cap_(t, .16))
    for q in (1, -1):
        for y0, y1, y2 in ((-.30, -.85, -1.25), (.20, .15, .10), (.65, 1.05, 1.45)):
            r = 1.55 if y0 == .20 else 1.38
            w = [A(q * .95, y0 + .1, .92), A(q * r, (y0 + y1) / 2 + .1, 1.22), A(q * (r + .42), y1, .95), A(q * (r + .72), y2, 0)]
            m.p(wing(w, [(.15, .15), (.14, .14), (.115, .115), (.004, .004)], [.24, .22, .17, .01], up=(0, 1, 0), along=(q * .4, 0, 1), tip=0, root=.05, N=44, K=8, curl=True), lambda t: cap_(t, 1.22))
        # the arm: two thick links, and the hammer: a drum of steel, its pole face turned to the other one
        S_, E_, H_ = A(q * .98, -.42, 1.10), A(q * 1.95, -.55, 1.72), A(q * 1.52, -.72, 2.88)
        m.p(pebble([S_, (S_ + E_) / 2 + A(0, 0, .08), E_], [(.20, .22), (.21, .24), (.18, .20)], 3, 22, 6), lambda t: (dark(t), groove(t, t.z - .25, .014, True), groove(t, t.z - .85, .014)))
        m.p(pebble([E_, (E_ + H_) / 2 + A(q * .10, 0, 0), H_], [(.18, .20), (.17, .19), (.18, .20)], 3, 22, 6), lambda t: (steel(t, GUNMETAL), groove(t, t.z - .32, .014, True)))
        m.p(egg(.25, E_, 26, 14), lambda t: (steel(t, GUNMETAL), t.paint(CYAN, t.soft(.012 - np.abs(np.hypot(t.x, t.z) - .13)))))
        def drum(t):
            dark(t); r = np.hypot(t.x, t.y); side = 1 - smoothstep(np.abs(t.n[:, 0]), .6, .8)
            t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(.27 - t.z) * t.soft(r - .15)); groove(t, t.z - .28, .016, True, on=side)
            for z in (.46, .56, .66):
                t.paint('#8a4f26', t.soft(.032 - np.abs(t.z - z)) * side); t.light(.5, t.soft(.014 - np.abs(t.z - z)) * side * smoothstep(t.n[:, 2], 0, .6), '#ffc890')
            groove(t, t.z - .82, .014, on=side); t.paint(CYAN, t.soft(.17 - r) * t.soft(.12 - t.z)); a = np.arctan2(t.y, t.x); k = (a / (np.pi / 4)) % 1; bolts(t, np.minimum(k, 1 - k) * r * np.pi / 4, r - .44, .030, t.soft(.05 - t.z))
        m.p(turned_on([(.06, 0), (.06, .20), (0, .24), (0, .54), (.06, .62), (.34, .62), (.38, .56), (.74, .56), (.78, .64), (1.10, .64), (1.26, .46), (1.30, 0)], H_ + A(-q * .62, 0, .0), (q, 0, 0), 48), drum)
    H = A(1.52, -.72, 2.88)
    m.star(A(0, -.72, 2.88), .20, 2.3)
    for k in range(9):
        a = k * .7; o = A(0, np.cos(a) * .32, np.sin(a) * .32); q = 1 if k % 2 else -1
        m.bolt(A(q * .10, -.72, 2.88) + o * .3, A(q * .88, -.72, 2.88) + o, .020, k + 2, .20, 8, 1)
    m.still(yaw=22, pitch=6, zoom=1.0)


@draft
def repulsar_b(m):
    """Two crowns of steel teeth hang one above the other and slam shut; between them they are forging a star."""
    def body(t):
        dark(t); r = np.hypot(t.x, t.y); a = np.arctan2(t.y, t.x); k = (a / (np.pi / 5)) % 1; e = np.minimum(k, 1 - k) * np.pi / 5 * r
        side = 1 - smoothstep(np.abs(t.n[:, 2]), .75, .9)
        t.paint(t.ramp(t.n[:, 2] * .7 + .2, IVORY), t.soft(.10 - np.abs(t.z - .27)) * side); groove(t, np.abs(t.z - .27) - .11, .014, True, on=side)
        groove(t, e, .012, on=side * t.soft(t.z - .42)); bolts(t, e - .10, t.z - .56, .028, side); t.paint(CYAN, t.soft(.05 - r / 1.2 * .06 - np.abs(t.z - .0) + 0) * t.soft(r - .55) * t.soft(1.0 - r) * t.soft(.04 - np.abs(t.z)))
        for z in (1.02, 1.14, 1.26):
            t.paint('#8a4f26', t.soft(.032 - np.abs(t.z - z)) * side); t.light(.5, t.soft(.014 - np.abs(t.z - z)) * side, '#ffc890')
    C = A(0, 0, 1.95)
    for q, k in ((1, 1.), (-1, .86)):
        base = C + A(0, 0, q * .74)
        m.p(turned_on([(.10, 0), (.10, .52), (0, .60), (0, 1.12 * k), (.10, 1.28 * k), (.48, 1.28 * k), (.62, 1.12 * k), (.92, .66 * k), (.98, .58 * k), (1.32, .55 * k), (1.40, .62 * k), (1.58, .56 * k), (1.70, .30 * k), (1.74, 0)], base, (0, 0, q), 60), body)
        n = 10
        for i in range(n):                                                   # the teeth of one crown stand in the gaps of the other
            a = 2 * np.pi * (i + (.5 if q < 0 else 0)) / n; d = A(np.cos(a), np.sin(a), 0); p = base + d * 1.12 * k
            m.p(wing([p + A(0, 0, q * .10), p + d * .10 - A(0, 0, q * .25), p + d * .02 - A(0, 0, q * .62), p - d * .16 - A(0, 0, q * .96)], [(.16, .16), (.16, .16), (.10, .10), (.004, .004)], [.24, .22, .14, .01], up=tuple(d), along=tuple(np.cross(d, (0, 0, 1))), tip=0, N=34, K=8), lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .5 + .4, IVORY), t.soft(t.x - .34)), t.paint(CYAN, t.soft(.012 - np.abs(t.x - .31)))))
        for i in range(5):                                                   # and swept fins on its back
            a = 2 * np.pi * (i + .5) / 5; d = A(np.cos(a), np.sin(a), 0); p = base + A(0, 0, q * .45)
            m.p(wing([p + d * 1.05 * k, p + d * 1.52 * k + A(0, 0, q * .30), p + d * 1.55 * k + A(0, 0, q * .85), p + d * 1.25 * k + A(0, 0, q * 1.45)], [(.22, .22), (.20, .20), (.13, .13), (.004, .004)], [.16, .13, .09, .008], up=tuple(np.cross(d, (0, 0, 1))), along=tuple(d), tip=0, root=.1, N=36, K=8, curl=True), lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .5 + .4, IVORY), t.soft(t.x - .85)), t.paint(CYAN, t.soft(.012 - np.abs(t.x - .82)))))
    m.star(C, .42, 1.7)
    for k in range(10):
        a = k * 2 * np.pi / 10 + .16; d = A(np.cos(a), np.sin(a), .12 * np.sin(k * 3)); m.air(tube([C + d * .3, C + d * .9, C + d * (1.75 + .35 * (k % 2))], [.06, .035, 0], sides=6, res=3), '#e8fcff', .9)
    for k in range(6):
        a = k * 1.05; q = 1 if k % 2 else -1; m.bolt(C + A(np.cos(a) * .3, np.sin(a) * .3, q * .2), C + A(np.cos(a) * .7, np.sin(a) * .7, q * .74), .018, k + 5, .2, 6, 1)
    m.still(yaw=24, pitch=3, zoom=1.0)


# ================================================================ lodegar
@draft
def lodegar_a(m):
    """A wheel as high as a house, nobody in it, its rim one single saw blade that cuts the ground open."""
    R = 1.75; lean = (0, 16, 90)
    put = lambda g: g.rot(0, 0, 90).rot(0, 16, 0).move(0, 0, 2.28)
    def tread(t):
        dark(t); L_ = 2 * np.pi * R; k = (t.x / (L_ / 28)) % 1
        groove(t, np.minimum(k, 1 - k) * L_ / 28, .013, on=t.soft(np.abs(t.y) - .12)); groove(t, np.abs(t.y) - .12, .014, True)
        t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(np.abs(t.y) - .27)); groove(t, np.abs(t.y) - .27, .010)
    m.p(put(hoop(R, .70, .30, (0, 0, 0), seg=112, K=9)), tread)
    m.lit(put(hoop(R - .17, .10, .05, (0, 0, 0), seg=112, K=4)), '#9ff0ff')
    m.p(put(hoop(R - .42, .30, .12, (0, 0, 0), seg=96, K=7)), lambda t: (steel(t, GUNMETAL), groove(t, np.abs(t.y) - .07, .010), t.paint('#8a4f26', t.soft(.05 - np.abs(((t.x / .42) % 1 - .5) * .42)))))
    for k in range(13):                                                      # the teeth: long, hooked in the sense of its rolling
        a = 2 * np.pi * k / 13; pts = []
        for q in np.linspace(0, 1, 6):
            b = a - q * .50; r = R + .02 + q ** 1.25 * .62; pts.append(A(np.cos(b) * r, 0, np.sin(b) * r))
        g = wing(pts, [(.05, .05), (.22, .15), (.21, .13), (.14, .10), (.08, .06), (.004, .004)], [.10, .16, .13, .09, .05, .006], up=(0, 1, 0), along=(np.cos(a), 0, np.sin(a)), tip=0, N=34, K=7, curl=True)
        m.p(put(g), lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .5 + .4, IVORY), t.soft(-t.y - .02)), t.paint(CYAN, t.soft(.010 - np.abs(t.y + .01)) * t.soft(t.x - .10))))
    c = A(0, 0, 2.28); up_ = lambda b, r: c + A(*(Matrix.Rotation(np.radians(16), 3, 'Y') @ Matrix.Rotation(np.radians(90), 3, 'Z') @ Vector((np.cos(b) * r, 0, np.sin(b) * r))))
    m.star(c, .24, 2.2)                                                      # no hub: the axle is a spark, held by six threads of lightning
    for k in range(6):
        b = k * np.pi / 3 + .25; m.bolt(up_(b, .2), up_(b, R - .48), .020, k + 4, .13, 9, 1)
    m.air(wing([(-.62, .2, .06), (-.62, 1.4, .06), (-.55, 2.6, .06), (-.40, 3.6, .06)], [(.10, .10), (.09, .09), (.05, .05), (.004, .004)], .02, up=(0, 0, 1), along=(1, 0, 0), tip=0, N=30, K=5), '#c8f7ff', .8)
    m.still(yaw=38, pitch=4, zoom=1.0)


def shatter(g, n, out, seed=1, thick=.035, near=None):
    """Breaks a skin into n shards that hang away from it; out(points, normals) -> metres for every shard. Painter: t.x metres to the broken edge, t.y the shard's number."""
    r = np.random.RandomState(seed); N = g.normals(); F = [list(f) for f in g.f]
    fc = np.array([g.v[f].mean(0) for f in F]); fn = np.array([N[f].mean(0) for f in F])
    S = [int(r.randint(len(fc)))]; d = np.full(len(fc), 9.)
    for _ in range(n - 1):
        d = np.minimum(d, np.linalg.norm(fc - fc[S[-1]], axis=1)); S.append(int(np.argmax(d * r.uniform(.6, 1, len(d)))))
    P = fc[S]; own = np.linalg.norm(fc[:, None] - P[None], axis=2).argmin(1); res = []
    for c in range(n):
        fs = [F[k] for k in np.where(own == c)[0]]
        if len(fs) < 4:
            continue
        ids = sorted({q for f in fs for q in f}); at = {q: k for k, q in enumerate(ids)}
        v, m_ = g.v[ids], N[ids]; o = out(P[c], fn[own == c].mean(0))
        D = np.sort(np.linalg.norm(v[:, None] - P[None], axis=2), axis=1); e = (D[:, 1] - D[:, 0]) / 2
        sh = unit(fn[own == c].mean(0)); mid = v.mean(0)
        top = mid + (v - mid) * .90 + sh * o; low = top - m_ * thick; k = len(ids)
        f2 = [tuple(at[q] for q in f) for f in fs]; ed = {}
        for f in f2:
            for a, b in zip(f, f[1:] + f[:1]):
                ed[a, b] = 1
        rim = [(a, b) for a, b in ed if (b, a) not in ed]
        h = Geo(np.vstack([top, low]), f2 + [tuple(q + k for q in f[::-1]) for f in f2] + [(b, a, a + k, b + k) for a, b in rim], sharp=40)
        h.p0 = np.stack([np.r_[e, e], np.full(2 * k, c), np.r_[np.ones(k), np.zeros(k)]], 1); res.append(h)
    return res


@draft
def lodegar_b(m):
    """A beast of pure lightning in the leap; its armour of black glass has burst and flies behind it in blades."""
    f1, f2 = [A(.22, -.45, 1.62), A(.42, -1.08, 1.50), A(.42, -1.82, 1.72)], [A(-.22, -.45, 1.58), A(-.40, -.98, 1.02), A(-.38, -1.62, .78)]
    h1, h2 = [A(.22, 1.02, 1.95), A(.42, .92, 1.20), A(.36, 1.62, 1.02), A(.34, 1.98, .62)], [A(-.22, 1.02, 1.95), A(-.38, 1.25, 1.18), A(-.34, 1.95, 1.22), A(-.32, 2.35, .92)]
    L = [[(0, 1.16, 2.02, .25, .26), (0, .80, 2.08, .33, .35), (0, .36, 1.98, .28, .27), (0, -.12, 1.82, .36, .41), (0, -.52, 1.76, .33, .38)], [(0, -.45, 1.88, .27, .30), (0, -.85, 1.98, .23, .25), (0, -1.08, 2.02, .21, .21)]]
    for w in (f1, f2):
        L.append([(*(w[0]), .18, .26), (*((w[0] + w[1]) / 2), .165, .20), (*w[1], .11, .12), (*((w[1] + w[2]) / 2), .10, .11), (*w[2], .115, .09), (*(w[2] + unit(w[2] - w[1]) * .14), .12, .07)])
    for w in (h1, h2):
        L.append([(*(w[0]), .20, .31), (*((w[0] + w[1]) / 2), .19, .26), (*w[1], .12, .14), (*w[2], .070, .08), (*w[3], .10, .07), (*(w[3] + unit(w[3] - w[2]) * .10), .10, .06)])
    L += [[(0, -1.10, 2.03, .225, .215), (0, -1.32, 2.05, .215, .195)], [(0, -1.40, 1.99, .155, .13), (0, -1.66, 1.945, .125, .10)], [(.115, -1.32, 1.93, .09, .085), (.07, -1.54, 1.92, .085, .07)], [(-.115, -1.32, 1.93, .09, .085), (-.07, -1.54, 1.92, .085, .07)]]
    g = melted({'rig': L}, .032, 4, 15000, .1); N = g.normals()
    wild = lambda p, n: .035 + .035 * np.clip(p[1] + .8, 0, 9) + .16 * np.clip(p[1] - .3, 0, 3) ** 1.3 * (1 + .6 * n[2])
    def glass_(t):
        t.paint(t.ramp(t.n[:, 2], [(-1, '#020409'), (-.3, '#070c15'), (.3, '#101b2a'), (.7, '#223650'), (1, '#5c7c9c')]))
        t.light(.5, t.soft(.030 - t.x, .02) * t.soft(t.z - .5), '#7fdcff'); t.paint('#35c4ec', t.soft(.6 - t.z)); t.shade(.25, (np.floor(t.y) % 3 == 0) * 1.)
        t.paint('#02040a', t.soft(.035 - np.hypot(np.abs(t.wx) * .8, t.wz - 1.975)) * t.soft(-t.wy - 1.70))
    for h in shatter(g, 64, wild, 5, .045):
        m.p(h, glass_)
    for k, col, a in ((-.045, '#c4f4ff', .95),):           # the beast itself: light in the shape of a panther
        b = Geo(g.v + N * k, list(g.f), sharp=180); m.air(b, col, a)
    r_ = np.random.RandomState(8)
    for k in range(26):                                                      # splinters thrown off behind it
        p = A(r_.normal(0, .45), 1.0 + r_.uniform(0, 1.9), 2.1 + r_.normal(.1, .42)); d = unit(A(p[0] * .7, 1.0, r_.normal(.15, .35))); L_ = r_.uniform(.18, .52)
        m.p(wing([p, p + d * L_ * .5, p + d * L_], [(.01, .01), (.07 * L_ * 3, .05 * L_ * 3), (.003, .003)], .022, up=tuple(unit(np.cross(d, r_.normal(0, 1, 3)))), along=tuple(unit(np.cross(d, r_.normal(0, 1, 3)))), tip=0, N=10, K=4), lambda t: (dark(t), t.paint(CYAN, t.soft(-t.y - .012 * 1) * .8)))
    m.p(pebble([(0, -1.18, 1.83), (0, -1.40, 1.73), (0, -1.62, 1.69)], [(.13, .06), (.105, .045), (.07, .032)], 2.4, 20, 6), lambda t: (dark(t), t.paint('#1b8fc0', smoothstep(t.n[:, 2], .3, .6))))
    for q in (1, -1):
        for y, z, L_ in ((-1.68, 1.875, -.17), (-1.60, 1.715, .11)):
            m.p(tube([(q * .062, y, z), (q * .064, y - .01, z + L_ * .6), (q * .058, y + .016, z + L_)], [.025, .018, 0], sides=8, res=3), lambda t: t.paint(t.ramp(t.n[:, 2] + .5, IVORY)))
        i_ = int(np.argmin(np.linalg.norm(g.v - A(q * .15, -1.47, 2.10), axis=1))); n_ = unit(N[i_] * A(1, 1, .3)); e_ = unit(A(0, .25, 1) - n_ * (A(0, .25, 1) @ n_))
        m.lit(egg((.095, .030, .030), seg=16, rings=8).rot(0, -24 * q, 0).aim(g.v[i_] + n_ * .115, tuple(e_), tuple(n_)))
        m.p(wing([(q * .13, -1.12, 2.18), (q * .20, -1.02, 2.34), (q * .23, -.88, 2.46)], [(.09, .09), (.06, .06), (.004, .004)], [.045, .03, .006], up=(0, 1, 0), along=(1, 0, 0), tip=0, root=.1, N=16, K=6), dark)
    for w in (f1, f2, h1, h2):                                               # four hooked claws on every paw, dark steel with a burning edge
        fore = w is f1 or w is f2; a, b = w[-1], unit(w[-1] - w[-2]); dn = unit(np.cross((1, 0, 0), b)); dn = dn if dn[2] < 0 else -dn; k_ = 1. if fore else .6
        for i in range(4):
            o = a + b * .17 + A(-.115 + .077 * i, 0, 0); s_ = A((-1.5 + i) * .05, 0, 0)
            m.p(wing([o, o + b * .15 * k_ + s_ - dn * .03, o + b * .32 * k_ + s_ * 2 + dn * .04, o + b * .40 * k_ + s_ * 2.4 + dn * .22], [(.040, .040), (.045, .045), (.032, .032), (.003, .003)], [.050, .045, .030, .004], up=(1, 0, 0), along=tuple(dn), tip=0, N=20, K=5, curl=True), lambda t: (t.paint(t.ramp(t.n[:, 2] * .6 + .3, IVORY)), t.paint(CYAN, t.soft(t.y - .014))))
    T_ = [A(0, 1.2, 2.10), A(0, 1.72, 2.46), A(0, 2.35, 2.52), A(0, 2.85, 2.26), A(0, 3.35, 2.40)]; D_ = spline(T_, 10)
    m.air(tube(T_, [.07, .05, .04, .03, .0], sides=8, res=8), '#e8fcff', .95); m.air(tube(T_, [.13, .10, .08, .06, .0], sides=8, res=8), CYAN, .28)
    for k in range(3, 38, 4):                                                # the tail: blades threaded on a line of light
        p, d = D_[k], unit(D_[k + 1] - D_[k]); u_ = unit(A(0, -d[2], d[1])); s_ = .20 - .003 * k
        m.p(wing([p - d * .06, p + u_ * s_ * .7 + d * .08, p + u_ * s_ * 1.6 + d * .26], [(.10, .10), (.07, .07), (.003, .003)], [.09, .05, .004], up=(1, 0, 0), along=tuple(d), tip=0, N=16, K=6), dark)
    m.still(yaw=44, pitch=5, zoom=1.0)


# ================================================================ polarion
def dragon_head(m):
    """The head that the pushed Axivorn wears, at its own place in space (nape at 0, -1.30, 2.12, looking along -y)."""
    src = open(os.path.join(HERE, '..', '..', 'monsters', 'polarion.py')).read()
    a, b = src.index("HB = A(0, -1.30, 2.12)"), src.index("# ---- the pole on the brow")
    g = dict(globals()); g['m'] = m
    exec(src[a:b].replace("'s0')", "'rig')"), g)


def line_of(pts, n):
    """n even steps along a curve: points, directions, and a back that looks up and keeps calm."""
    P = spline(pts, 30); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; S_ = np.linspace(0, d[-1], n)
    P = np.stack([np.interp(S_, d, P[:, j]) for j in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    return S_, P, T


def collar(p, t, u, r0, r1, L, span=125, thick=.035, point=.55, m_=22, n=5):
    """An armour plate bent round a spine: open below, its back edge drawn out to a point. Painter: t.x angle (rad), t.y 0 front .. 1 back edge, t.z 1 outside."""
    t = unit(t); u = unit(u - t * (u @ t)); w = np.cross(t, u); a = np.radians(np.linspace(-span, span, m_ + 1)); v, own = [], []
    for k in (1, 0):
        for i in range(n + 1):
            q = i / n
            for b in a:
                r = r0 + (r1 - r0) * q ** 1.4 - (0 if k else thick) + .10 * r0 * np.cos(b) * q
                l = L * q * (1 + point * max(np.cos(b), 0) ** 3 - .35 * (abs(b) / np.radians(span)) ** 2)
                v.append(p + t * l + (u * np.cos(b) + w * np.sin(b)) * r); own.append((b, q, k))
    N, M = n + 1, m_ + 1; I = lambda k, i, j: k * N * M + i * M + j
    f = [(I(k, i, j), I(k, i + 1, j), I(k, i + 1, j + 1), I(k, i, j + 1))[::1 if k == 0 else -1] for k in (0, 1) for i in range(n) for j in range(m_)]
    f += [(I(0, i, j), I(1, i, j), I(1, i, j + 1), I(0, i, j + 1))[::1 if i else -1] for i in (0, n) for j in range(m_)] + [(I(0, i, j), I(0, i + 1, j), I(1, i + 1, j), I(1, i, j))[::1 if j else -1] for j in (0, m_) for i in range(n)]
    g = outward(Geo(np.array(v), f, sharp=40)); g.p0 = np.array(own, float)
    return g


def plate_(r):
    def fn(t):
        dark(t); e = np.minimum(1 - t.y, t.y) * .2
        t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(t.y - .80, .02) * t.soft(t.z - .5)); t.paint('#050912', t.soft(.03 - np.abs(t.y - .78), .02) * t.soft(t.z - .5))
        t.paint('#35c4ec', t.soft(.5 - t.z)); t.paint(CYAN, t.soft(.022 - np.abs(t.x) * r) * t.soft(.76 - t.y, .02) * t.soft(t.y - .15, .02) * t.soft(t.z - .5))
    return fn


SPINE = [(0, -1.18, 2.10), (0, -.86, 1.98), (0, -.52, 1.62), (0, -.08, 1.40), (0, .45, 1.28), (.06, .95, 1.12), (.30, 1.55, 1.08), (.42, 2.15, 1.40), (.20, 2.62, 2.0), (-.15, 2.70, 2.72), (-.35, 2.40, 3.25)]
SR = [.19, .20, .27, .40, .36, .30, .23, .17, .13, .09, .05]


def talon(m, foot, d, k=1., art=None):
    """Three hooked claws in front, one behind."""
    d = unit(d); s_ = unit(np.cross(d, (0, 0, 1)) if abs(d[2]) < .9 else A(1, 0, 0)); dn = unit(np.cross(s_, d)); dn = dn if dn[2] < 0 else -dn
    for a, l in ((-.55, 1), (0, 1.12), (.55, 1), (np.pi, .7)):
        e = d * np.cos(a) + s_ * np.sin(a); o = A(*foot) + e * .05
        m.p(wing([o, o + e * .13 * k * l - dn * .03, o + e * .27 * k * l + dn * .04 * k, o + e * .34 * k * l + dn * .20 * k], [(.045, .045), (.048, .048), (.034, .034), (.003, .003)], [.07, .06, .04, .005], up=tuple(np.cross(e, dn)), along=tuple(dn), tip=0, N=20, K=6, curl=True), art or (lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .6 + .3, IVORY), t.soft(t.x - .14 * k)))))


@draft
def polarion_a(m):
    """A dragon that has no body: black plates hang on a spine of lightning, and its wings are arcs."""
    dragon_head(m)
    S_, P, T = line_of(SPINE, 25); R = np.interp(S_, np.linspace(0, S_[-1], len(SR)), SR); L_ = S_[1]
    for i in range(1, 24):
        if i % 3 == 0 and i > 2:                                             # every third plate is missing: there the lightning lies bare
            continue
        u = unit(A(0, -T[i][2], T[i][1]) if abs(T[i][1]) + abs(T[i][2]) > .1 else A(0, 0, 1)); u = u if i < 21 else unit(A(0, 1, .2)); u = u if u[2] > -.3 else -u
        m.p(collar(P[i], T[i], u, R[i] * .92, R[i] * 1.42, L_ * .74, 100 if i > 3 else 130), plate_(R[i]))
        h = R[i] * (1.05 if i % 2 else .8) + .05; b = P[i] + T[i] * L_ * .55 + u * R[i] * 1.12
        m.p(wing([b, b + u * h * .5 + T[i] * h * .35, b + u * h * .95 + T[i] * h * 1.1], [(.09, .09), (.06, .06), (.003, .003)], [.05, .03, .004], up=tuple(np.cross(T[i], u)), along=tuple(T[i]), tip=0, N=16, K=5), lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .4 + .5, IVORY), t.soft(t.x - .12))))
    g_ = np.random.RandomState(4)
    J = [P[i] + (g_.normal(0, .035, 3) if 0 < i < 24 else 0) for i in range(25)]
    m.air(tube(J, [.075] * 21 + [.06, .05, .03, .0], sides=8, res=1), '#f4feff', 1.); m.air(tube(J, [.19] * 20 + [.14, .10, .08, .05, 0], sides=12, res=1), CYAN, .30)
    for i in range(2, 22, 2):
        for q in (1, -1):
            w = np.cross(T[i], (0, 0, 1)); w = unit(w) if np.linalg.norm(w) > .1 else A(1, 0, 0); m.bolt(P[i], P[i] + w * q * R[i] * 1.2 - A(0, 0, R[i] * .75), .020, i * 3 + q, .3, 4, 0)
    for q in (1, -1):                                                        # the wings: five arcs, a black blade at the end of each
        f = A(q, 1, 1); s0, el = A(.26, -.18, 1.68) * f, A(1.02, -.02, 2.72) * f
        tips = [A(*v) * f for v in ((1.62, .10, 4.05), (2.42, .35, 3.62), (2.86, .62, 2.86), (2.66, .85, 2.02), (1.86, .95, 1.42))]
        m.p(pebble([s0 + (el - s0) * .10, s0 + (el - s0) * .5 + A(q * .06, 0, -.05), s0 + (el - s0) * .92], [(.10, .13), (.09, .11), (.06, .07)], 3, 18, 5), lambda t: (dark(t), groove(t, t.z - .25, .012, True), groove(t, t.z - .85, .012, True)))
        ribs = []
        for k, e in enumerate(tips):
            o = el if k < 4 else s0 + (el - s0) * .35; mid = (o + e) / 2 + unit(e - s0) * .10 + A(0, 0, .16 - .06 * k); C_ = spline([o, mid, e], 8); ribs.append(C_)
            J = [c_ + (g_.normal(0, .030, 3) if 0 < i < len(C_) - 1 else 0) for i, c_ in enumerate(C_)]
            m.air(tube(J, .024, sides=6, res=1), '#f4feff', 1.); m.air(tube(J, .065, sides=8, res=1), CYAN, .30)
            d = unit(e - mid); w = unit(np.cross(d, (0, 1, 0)))
            m.p(wing([e - d * .30, e - d * .05, e + d * .22, e + d * .52], [(.01, .01), (.10, .12), (.09, .06), (.003, .003)], [.02, .06, .045, .004], up=(0, 1, 0), along=tuple(w), tip=0, N=26, K=7), lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .4 + .5, IVORY), t.soft(np.abs(t.y) - .055)), t.paint(CYAN, t.soft(.010 - np.abs(t.y)))))
        for a, b in zip(ribs[:-1], ribs[1:]):                                # a skin of thin light between the arcs, hollow at its edge
            n = len(a); v, fc = [], []; al = []
            for i in range(n):
                for j in range(7):
                    y = j / 6; k_ = i / (n - 1) * (1 - .30 * np.sin(np.pi * y)); ia = k_ * (n - 1); i0 = int(min(ia, n - 2)); z = ia - i0
                    v.append((a[i0] * (1 - z) + a[i0 + 1] * z) * (1 - y) + (b[i0] * (1 - z) + b[i0 + 1] * z) * y); al.append(.30 - .20 * i / (n - 1))
            fc = [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(n - 1) for j in range(6)]
            g = Geo(np.array(v), fc, mat='fx', sharp=180).paint('#58d8ff'); g.col[:, 3] = al; m.add(g, 'rig', fx=True)
        for i0, k_, d in ((8, 1., A(q * .15, -.6, -.75)), (13, .9, A(q * .2, .15, -1.))):      # feet: three plates and claws on a thread of light
            o = P[i0] + A(q * R[i0] * .95, 0, -R[i0] * .4); d = unit(d); kn = o + A(q * .22, .12, -.34); ft = kn + d * .42
            m.bolt(o, kn, .018, 5, .1, 4, 0); m.bolt(kn, ft, .018, 6, .1, 4, 0)
            m.p(pebble([o * .8 + kn * .2, o * .15 + kn * .85], [(.12, .15), (.08, .10)], 3, 18, 4), lambda t: (dark(t), groove(t, t.z - .12, .010, True))); m.p(pebble([kn * .85 + ft * .15, kn * .12 + ft * .88], [(.075, .09), (.05, .06)], 3, 16, 4), lambda t: steel(t, IVORY))
            talon(m, ft, d * .5 + A(0, -.8, -.1), .9)
    m.still(yaw=36, pitch=2, zoom=1.0)


@draft
def polarion_b(m):
    """A dragon of dark steel throws open its wings, and every feather is a sword."""
    dragon_head(m)
    N, M_ = 230, 34; S_, P, T = line_of(SPINE, N); R = np.interp(S_, np.linspace(0, S_[-1], len(SR)), SR) * 1.04; LEN = S_[-1]
    U = np.stack([unit(A(0, -t[2], t[1]) + A(0, 0, .4)) for t in T]); PL = .20
    for i in range(N):
        U[i] = U[i] if S_[i] < LEN * .80 else unit(A(0, 1, .2))
    for _ in range(40):
        U[1:-1] = (U[:-2] + 2 * U[1:-1] + U[2:]) / 4
    U -= (U * T).sum(1, keepdims=True) * T; U /= np.linalg.norm(U, axis=1, keepdims=True); V = np.cross(T, U); a = np.linspace(0, 2 * np.pi, M_, endpoint=False); rows, own = [], []
    for i in range(N):
        r = R[i] * (1 + .05 * ((S_[i] / PL) % 1) ** 1.5); rows.append(P[i] + np.outer(np.sin(a) * r * .92, V[i]) + np.outer(np.cos(a) * r * 1.06, U[i])); own.append(np.stack([np.abs(np.angle(np.exp(1j * a))), np.full(M_, S_[i]), np.full(M_, R[i])], 1))
    f = [(i * M_ + j, i * M_ + (j + 1) % M_, (i + 1) * M_ + (j + 1) % M_, (i + 1) * M_ + j) for i in range(N - 1) for j in range(M_)] + [tuple(range(M_)), tuple((N - 1) * M_ + j for j in range(M_))[::-1]]
    g = outward(Geo(np.vstack(rows), f, sharp=180)); g.p0 = np.vstack(own)
    def hide(t):
        w, s, r = t.x, t.y, t.z; dark(t); bel = t.soft((w - 2.05) * r)
        t.paint(t.ramp(t.n[:, 2], [(-1, '#22344f'), (0, '#5b789c'), (1, '#c9d8e6')]), bel); q = np.abs((s / (PL / 2)) % 1 - .5) * PL / 2; t.paint('#0a1424', bel * t.soft(q - PL / 4 + .010))
        k = (s / PL + .55 * np.clip(1 - w / 1.2, 0, 1)) % 1; d = np.minimum(k, 1 - k) * PL; t.paint('#050912', (1 - bel) * t.soft(.012 - d)).raise_(-.007, (1 - bel) * t.soft(.012 - d)); t.light(.25, (1 - bel) * t.soft(.012 - np.abs((1 - k) * PL - .024)), '#a9d8ff')
        t.paint(CYAN, t.soft(.008 - np.abs((w - 2.05) * r)))
    m.p(g, hide)
    for i in range(8, N - 6, 9):                                             # one row of swept blades along the back
        h = .10 + R[i] * .75; b = P[i] + U[i] * R[i] * .98
        m.p(wing([b, b + U[i] * h * .6 + T[i] * h * .4, b + U[i] * h + T[i] * h * 1.25], [(.10, .10), (.07, .07), (.003, .003)], [.05, .035, .004], up=tuple(V[i]), along=tuple(T[i]), tip=0, N=16, K=5), lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .4 + .5, IVORY), t.soft(t.x - .12))))
    for q in (1, -1):
        f = A(q, 1, 1); s0, el, wr = A(.24, -.12, 1.62) * f, A(.95, .10, 2.62) * f, A(1.55, -.05, 3.05) * f
        m.p(pebble([s0, (s0 + el) / 2 + A(0, .03, -.04), el], [(.15, .20), (.12, .15), (.085, .10)], 3, 22, 6), lambda t: (dark(t), groove(t, t.z - .30, .013, True), groove(t, t.z - .95, .013, True)))
        m.p(pebble([el, (el + wr) / 2, wr], [(.095, .11), (.08, .095), (.06, .07)], 3, 20, 5), lambda t: (steel(t, GUNMETAL), groove(t, t.z - .35, .012, True)))
        for k in range(8):                                                   # eight swords on each side, the longest at the hand
            z = k / 7; o = (wr * (1 - z / .45) + el * (z / .45)) if z < .45 else (el * (1 - (z - .45) / .55) + (s0 * .55 + el * .45) * ((z - .45) / .55))
            ang = np.radians(74 - 112 * z ** .9); Lk = 1.95 - .85 * z ** 1.3; d = A(q * np.cos(ang), .16 + .25 * z, np.sin(ang)); d = unit(d); w = unit(np.cross(d, (0, 1, 0))) * q
            o = o + A(0, .02 * k, 0)
            m.p(wing([o, o + d * Lk * .12, o + d * Lk * .45 + w * .03, o + d * Lk * .80 + w * .02, o + d * Lk], [(.035, .035), (.085, .10), (.085, .125), (.065, .10), (.002, .002)], [.05, .055, .045, .03, .004], up=(0, 1, 0), along=tuple(w), tip=0, N=44, K=7), lambda t: (dark(t), t.paint(t.ramp(t.n[:, 2] * .3 + .55, IVORY), t.soft(t.y - .035)), t.paint('#050912', t.soft(.008 - np.abs(t.y - .030))), t.paint(CYAN, t.soft(.009 - np.abs(t.y + .015)) * t.soft(t.x - .22) * t.soft(1.05 - t.x)), groove(t, t.x - .16, .012)))
            m.p(egg(.075, o, 16, 10), lambda t: (steel(t, GUNMETAL), t.paint(CYAN, t.soft(.012 - np.abs(np.hypot(t.x, t.z) - .04)))))
        for i0, d, k_ in ((66, A(q * .10, -.9, -.35), 1.), (118, A(q * .15, -.25, -1.), 1.1)):
            o = P[i0] + A(q * R[i0] * .62, 0, -R[i0] * .25); kn = o + A(q * .28, .22, -.42); ft = kn + unit(A(q * .02, -.55, -.55)) * .52
            m.p(pebble([o, (o + kn) / 2, kn], [(.17, .22), (.14, .18), (.09, .10)], 2.8, 22, 5), lambda t: (dark(t), groove(t, t.z - .30, .012, True))); m.p(pebble([kn, (kn + ft) / 2, ft], [(.09, .10), (.075, .08), (.06, .06)], 2.8, 18, 5), lambda t: (steel(t, IVORY), groove(t, t.z - .12, .012))); talon(m, ft, d, 1.05)
    m.still(yaw=34, pitch=2, zoom=1.0)


if __name__ == '__main__':
    todo = [a for a in sys.argv[1:] if not a.startswith('-')]
    if len(todo) == 1:
        DRAFTS[todo[0]](Still(todo[0]))
    else:
        for n in todo or DRAFTS:
            subprocess.run([sys.executable, os.path.abspath(__file__), n])
