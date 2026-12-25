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


if __name__ == '__main__':
    todo = [a for a in sys.argv[1:] if not a.startswith('-')]
    if len(todo) == 1:
        DRAFTS[todo[0]](Still(todo[0]))
    else:
        for n in todo or DRAFTS:
            subprocess.run([sys.executable, os.path.abspath(__file__), n])
