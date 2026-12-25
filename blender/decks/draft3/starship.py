"""Drafts for the third round of the Starship deck: still pictures only, nothing goes to assets/.
  /opt/blender-venv/bin/python blender/decks/draft3/starship.py remendra_a [remendra_b tridorne_a tridorne_b one at a time]"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from warship import *

V = lambda *a: A(*a)
KN = lambda t: np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8                    # worn edge of a slab


def glowline(m, pts, r, c='#d8eeff', soft_=2.6, n=60):
    """A line of light: a hot core and a soft coat."""
    P = way3(pts, n) if len(pts) > 2 else np.asarray(pts, float)
    m.add(tube(P, r, 8, 1).use(HOT).paint(c), 'ship')
    for k, a in ((soft_, .30), (soft_ * 2, .12)):
        g = tube(P, r * k, 8, 1).use('fx').paint(ICE); g.col[:, 3] = a
        m.add(g, 'ship')


def bolt_(m, a, b, r, seed, kink=.13, n=9):
    a, b = V(*a), V(*b)
    q = np.random.RandomState(seed)
    P = [a + (b - a) * k + (q.uniform(-1, 1, 3) * kink * np.linalg.norm(b - a) * np.sin(np.pi * k) if 0 < i < n else 0) for i, k in enumerate(np.linspace(0, 1, n + 1))]
    glowline(m, np.repeat(np.array(P), 1, 0), r, '#f4fbff', 2.4, len(P))


def remendra_a():
    """Needle and thread: a needle through a great ring, wound in a thread of light."""
    m = War('remendra', 'draft', centre=(0, 0, 1.6), level=5, atk=0, defense=0)
    Z = 1.6
    h = keel([(-3.5, [(.004, Z + .006), (.010, Z), (.004, Z - .008)]), (-1.9, [(.045, Z + .085), (.115, Z), (.045, Z - .09)]), (-.2, [(.10, Z + .20), (.24, Z + .01), (.10, Z - .19)]), (1.0, [(.12, Z + .23), (.29, Z + .02), (.13, Z - .20)]), (2.0, [(.08, Z + .15), (.19, Z + .02), (.09, Z - .12)])], a=.009, b=.019)

    def body(t):
        y, ax, up = t.y, np.abs(t.wx), t.n[:, 2] > .05
        iv = t.soft(-y - 1.5 + ax * 1.2) * t.soft(y + 2.75 - ax) + t.soft(.07 - np.abs(y - 1.05))
        steel(t, y, t.x, NAVY, iv, t.soft(y - 1.5) + t.soft(-y - 3.05), .26, .7, 3, bevels(t), lights=dots(t, y, t.wz - Z - .06, .085, .012, .3) * (np.abs(t.n[:, 0]) > .3) * t.soft(y - .15) * t.soft(.9 - y))
    m.put(h, art=body)
    g, art = canopy([(-1.35, [(.008, Z + .12), (.04, Z + .11), (.03, Z + .05)]), (-.95, [(.04, Z + .26), (.10, Z + .20), (.08, Z + .09)]), (-.45, [(.05, Z + .33), (.115, Z + .26), (.10, Z + .14)]), (.05, [(.03, Z + .28), (.08, Z + .25), (.07, Z + .17)])], (-1.02, -.68, -.36, -.10), warm=False)
    m.put(g, art=art)
    R, C = 1.52, V(0, .30, Z)
    d = unit((0, -1, .17))
    rg = ring(R, 0, 80, 7, [(-.17, -.10), (-.17, .10), (-.02, .18), (.08, .14), (.40, 0), (.08, -.14), (-.02, -.18)], 30)
    rg.p0 = rg.v.copy()

    def ring_(t):
        r = np.hypot(t.x, t.y); a = np.arctan2(t.x, t.y); s = a * R
        w = np.abs((np.degrees(a) / 120 + .5) % 1 - .5) * 120               # degrees to the nearest of three places
        steel(t, s, r * 1.0 + t.z, NAVY, t.soft((7 - np.abs(w - 30)) * .024) + t.soft((1. - np.abs(w - 41)) * .024), t.soft((9 - w) * .024), .5, .62, 9, t.soft(r - R - .30) * .9)
        t.paint('#0a1424', t.soft(R - .160 - r)); t.paint(ICE, t.soft(R - .160 - r) * t.soft(.055 - np.abs(t.z)))
        t.paint('#7a1f22', t.soft(.010 - np.abs((np.abs(w - 30) - 9.5) * .024)))
        t.paint(AMBER, dots(t, s, r - R - .02, .12, .013, .35, 3) * (np.abs(t.z) > .1) * (w > 50))
    m.put(rg.use('bone').surface('smooth').aim(C, d, (0, 0, 1)), art=ring_)
    li = ring(R - .175, .030, 80, 8, None, 180)
    m.add(li.use(HOT).paint('#c4e4ff').aim(C, d, (0, 0, 1)), 'ship')
    for a in (0, 120, 240):                                                 # three swept arms carry the ring
        f = slab([(.08, .30), (.70, .16), (R - .10, .12), (R - .10, .52), (.70, .72), (.08, 1.30)], thick=lambda x, y: np.interp(x, (.1, 1.3), (.10, .06)), edge=.07)
        lean = .17 * np.cos(np.radians(a)); f.v[:, 1] += f.v[:, 0] * lean
        m.put(upright(f, (0, 0, Z), a if a < 180 else a - 360, 1), art=lambda t: steel(t, t.y, t.x, NAVY, t.soft(.05 - np.abs(t.x - .92)), None, .3, .5, 15, KN(t)))
    k = np.linspace(0, 1, 160)                                               # the thread: from the tail through the ring to the point
    rad = .03 + .74 * np.sin(np.pi * k ** .8) ** 1.3; an = 2 * np.pi * 4.5 * k + 1.0
    glowline(m, np.stack([rad * np.cos(an), 2.9 - 6.35 * k, Z + rad * np.sin(an)], 1), .024, n=160)
    m.drive((0, 1.95, Z + .02), .17, .36)
    m.drive((.21, 1.55, Z), .10, .26, mirror=True)
    return m, dict(yaw=50, pitch=8, zoom=1.2), (8, 10, -4)


def remendra_b():
    """The moon that carries a star: an upright crescent, a dock of light between its tips."""
    m = War('remendra', 'draft', centre=(0, 0, 1.9), level=5, atk=0, defense=0)
    Z, R = 1.9, 1.75
    a = np.radians(np.linspace(-146, 146, 72))                              # 0 = back, the tips close towards the front
    P = np.stack([0 * a, .10 + R * np.cos(a), Z + R * np.sin(a)], 1)
    w = lambda k: .98 * np.sin(np.pi * np.clip(k, .004, .996)) ** 1.15 + .010
    th = lambda k: .44 * np.sin(np.pi * np.clip(k, .004, .996)) ** .9 + .008
    c = rail(P, lambda k: [(-w(k) * .5, 0), (-w(k) * .16, th(k) / 2), (w(k) * .20, th(k) / 2), (w(k) * .5, 0), (w(k) * .20, -th(k) / 2), (-w(k) * .16, -th(k) / 2)], up=(1, 0, 0), a=.010, b=.022)

    def moon(t):
        y, z = t.wy - .10, t.wz - Z
        r = np.hypot(y, z); g = np.degrees(np.arctan2(z, y)); s = np.radians(g) * R
        iv = t.soft((13 - np.abs(np.abs(g) - 74)) * .030) + t.soft((1.1 - np.abs(np.abs(g) - 56)) * .030)
        steel(t, s, r, NAVY, iv, t.soft((np.abs(g) - 128) * .03), .27, .66, 5, bevels(t), lights=(dots(t, s, r - R - .02, .12, .015, .3) + dots(t, s, r - R - .14, .12, .013, .45, 5)) * (np.abs(g) < 42))
        t.paint('#7a1f22', t.soft((.5 - np.abs(np.abs(g) - 91)) * .030))
        t.paint(ICE, np.clip(1 - np.hypot(y + .72, z) / 1.5, 0, 1) ** 1.6 * .55 * (r < R + .1))
    m.put(c, art=moon)
    inner = P[8:-8] + np.stack([0 * a, -np.cos(a), -np.sin(a)], 1)[8:-8] * (np.array([w(k) for k in np.linspace(0, 1, 72)]) * .5)[8:-8, None]
    m.add(rail(inner, knife_(.05, .05), up=(1, 0, 0), a=.002, b=.004).use(HOT).paint('#c4e4ff'), 'ship')
    S = V(0, -.62, Z)
    m.core(S, .40, cage=(0, 60, 120), d=(0, -1, 0))
    for sg in (1, -1):                                                      # four thin claws of steel hold it
        nk = keel([(-.30, [(.03, sg * .0 + Z + .05), (.05, Z), (.03, Z - .05)]), (1.25, [(.07, Z + .12), (.12, Z), (.07, Z - .12)])], a=.005, b=.010) if sg > 0 else None
        if nk is not None:
            m.put(nk, art=lambda t: (steel(t, t.y, t.x, GUN, None, None, .2, .4, 6, bevels(t)), t.paint(ICE, t.soft(-t.y + .2) * .5)))
    tip = [P[2], P[-3]]
    for i, p in enumerate(tip):
        q = 1 if p[2] > Z else -1; bolt_(m, p, S + V(0, -.08, .42 * q), .020, 4 + i, .10, 10)
    # the bridge hull at the thick back, wings that are only knives
    b = keel([(.95, [(.06, Z + .10), (.20, Z), (.06, Z - .10)]), (1.45, [(.17, Z + .30), (.38, Z + .02), (.17, Z - .28)]), (2.15, [(.18, Z + .30), (.40, Z + .02), (.18, Z - .28)]), (2.65, [(.12, Z + .19), (.27, Z + .02), (.12, Z - .17)])], a=.010, b=.02)
    m.put(b, art=lambda t: steel(t, t.y, t.x, NAVY, t.soft(.07 - np.abs(t.y - 1.80)), t.soft(t.y - 2.2), .28, .7, 7, bevels(t), lights=dots(t, t.y, t.wz - Z - .10, .085, .013, .2) * (np.abs(t.n[:, 0]) > .3) * t.soft(t.y - 1.35) * t.soft(1.7 - t.y)))
    wg = slab([(.22, 1.35), (.80, 1.60), (1.55, 2.50), (1.62, 2.95), (1.15, 2.62), (.22, 2.40)], lambda x, y: 0 * x + Z, lambda x, y: np.interp(x, (.2, 1.6), (.12, .03)), .09)
    m.put(wg, mirror=True, art=lambda t: steel(t, t.y - .9 * t.x, t.x, NAVY, t.soft(.13 - np.abs(t.x - 1.12)) + t.soft(.018 - np.abs(t.x - .92)), None, .3, .6, 11, KN(t)))
    m.drive((.16, 2.60, Z), .16, .34, mirror=True)
    return m, dict(yaw=52, pitch=6, zoom=1.2), (2, 12, -6)


def tridorne_a():
    """A trident thrown through space: three barbed prongs, lightning between them."""
    m = War('tridorne', 'draft', centre=(0, 0, 1.5), level=7, atk=0, defense=0)
    Z = 1.5
    # the middle prong and the shaft in one line
    h = keel([(-3.7, [(.004, Z + .006), (.008, Z), (.004, Z - .006)]), (-2.75, [(.07, Z + .09), (.30, Z), (.07, Z - .09)]), (-2.45, [(.06, Z + .10), (.13, Z), (.06, Z - .10)]), (-.6, [(.10, Z + .19), (.21, Z), (.10, Z - .18)]), (.55, [(.20, Z + .32), (.46, Z + .01), (.20, Z - .28)]), (1.35, [(.13, Z + .22), (.27, Z + .01), (.13, Z - .20)]), (3.0, [(.12, Z + .19), (.24, Z + .01), (.12, Z - .17)])], a=.010, b=.021)

    def shaft(t):
        y, ax, up = t.y, np.abs(t.wx), t.n[:, 2] > .05
        iv = t.soft(-y - 2.46) * t.soft(y + 3.28) + t.soft(.11 - np.abs(y - 1.60)) + t.soft(.02 - np.abs(y - 1.42))
        steel(t, y, t.x, NAVY, iv, t.soft(y - 2.5) + t.soft(-y - 3.28), .28, .75, 3, bevels(t), lights=dots(t, y, t.wz - Z - .07, .09, .013, .25) * (np.abs(t.n[:, 0]) > .3) * t.soft(y - .15) * t.soft(1.2 - y))
        s_ = t.soft(.045 - ax) * (t.n[:, 2] > .85) * t.soft(-y - .1) * t.soft(y + 2.3)
        t.paint('#0a1424', s_); t.paint(ICE, s_ * t.soft(.018 - ax))
    m.put(h, art=shaft)
    P = way3([(.10, 1.05, Z), (.62, .78, Z + .02), (1.12, .18, Z + .02), (1.28, -.70, Z), (1.16, -1.75, Z - .02), (1.02, -3.0, Z - .02)], 60)
    W_ = lambda k: np.interp(k, (0, .22, .55, .755, .765, .80, 1), (.50, .46, .28, .20, .20, .50, .008))
    H_ = lambda k: np.interp(k, (0, .22, .55, .78, 1), (.34, .28, .20, .15, .008))
    pr = rail(P, lambda k: [(-W_(k) * .5, 0), (-W_(k) * .14, H_(k) / 2), (W_(k) * .14, H_(k) / 2), (W_(k) * .5, 0), (W_(k) * .14, -H_(k) / 2), (-W_(k) * .14, -H_(k) / 2)], a=.008, b=.017)
    LEN = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()

    def prong(t):
        l = t.y / LEN
        steel(t, t.y, t.x, NAVY, t.soft((l - .765) * LEN) * t.soft((.93 - l) * LEN) + t.soft(.10 - np.abs(t.y - LEN * .40)) + t.soft(.018 - np.abs(t.y - LEN * .40 + .17)), t.soft((l - .93) * LEN), .26, .62, 11, bevels(t),
              lights=dots(t, t.y, t.x - .20, .11, .013, .3, 4) * (t.n[:, 2] > .1) * t.soft(t.y - .45) * t.soft(1.1 - t.y))
        t.paint('#7a1f22', t.soft(.011 - np.abs(t.y - LEN * .40 - .20)))
    m.put(pr, mirror=True, art=prong)
    m.core((0, .30, Z + .33), .24, d=(0, -.8, .6))
    for q in (1, -1):
        bolt_(m, (q * .24, -2.72, Z), (q * .98, -2.35, Z), .018, 3 + q); bolt_(m, (q * .16, -1.5, Z + .02), (q * 1.10, -1.55, Z), .022, 9 + q); bolt_(m, (q * .22, -.45, Z + .06), (q * 1.16, -.60, Z), .024, 16 + q)
        f = slab([(0, -.40), (.55, .28), (1.05, 1.10), (1.12, 1.50), (.66, 1.18), (0, .80)], thick=lambda x, y: np.interp(x, (0, 1.1), (.09, .025)), edge=.06)
        m.put(upright(f, (q * .10, 2.0, Z + .12), 38, q), art=lambda t: steel(t, t.y - t.x, t.x, NAVY, t.soft(t.x - .52) - t.soft(.03 - np.abs(t.x - .64)), None, .3, .5, 19, KN(t)))
        m.put(upright(f.copy() if False else slab([(0, -.25), (.42, .30), (.46, .58), (0, .45)], thick=.05, edge=.05), (q * .12, 2.25, Z - .08), 135, q), art=lambda t: steel(t, t.y, t.x, NAVY, None, None, .3, .5, 21, KN(t)))
    m.drive((0, 2.95, Z + .01), .21, .42)
    m.drive((.27, 2.55, Z), .12, .30, mirror=True)
    return m, dict(yaw=30, pitch=20, zoom=1.2), (4, 22, -6)


def tridorne_b():
    """A battle axe that flies: the whole bow is one curved blade, its edge burns."""
    m = War('tridorne', 'draft', centre=(0, 0, 1.5), level=7, atk=0, defense=0)
    Z = 1.5
    h = keel([(-1.95, [(.16, Z + .12), (.34, Z), (.16, Z - .12)]), (-.95, [(.11, Z + .21), (.23, Z + .01), (.11, Z - .19)]), (.35, [(.13, Z + .25), (.27, Z + .01), (.13, Z - .22)]), (1.75, [(.26, Z + .38), (.58, Z + .02), (.26, Z - .32)]), (2.55, [(.20, Z + .29), (.44, Z + .02), (.20, Z - .25)])], a=.011, b=.023)

    def spine(t):
        y, ax = t.y, np.abs(t.wx)
        iv = t.soft(.12 - np.abs(y - .30)) + t.soft(.02 - np.abs(y - .10)) + t.soft(.10 - np.abs(y - 1.62))
        steel(t, y, t.x, NAVY, iv, t.soft(y - 1.95), .30, .80, 3, bevels(t), lights=(dots(t, y, t.wz - Z - .08, .09, .013, .25) + dots(t, y, t.wz - Z - .17, .09, .011, .5, 5)) * (np.abs(t.n[:, 0]) > .3) * t.soft(y - .55) * t.soft(1.45 - y))
        s_ = t.soft(.055 - ax) * (t.n[:, 2] > .85) * t.soft(.0 - y) * t.soft(y + 1.8)
        t.paint('#0a1424', s_); t.paint(ICE, s_ * t.soft(.022 - ax))
    m.put(h, art=spine)
    # the blade: rail across, its edge an arc that swings back to two horns
    X0 = 2.15
    xs = np.linspace(-X0, X0, 61)
    u = lambda x: np.abs(x) / X0
    FY = lambda x: -2.95 + 1.45 * u(x) ** 2.1                               # the edge
    BY = lambda x: np.interp(u(x), (0, .12, .30, .55, .80, 1), (-1.05, -1.25, -1.72, -1.66, -1.52, -1.492))
    HH = lambda x: np.interp(u(x), (0, .15, .5, 1), (.34, .27, .15, .012))
    bl = rail(np.stack([xs, 0 * xs, Z + 0 * xs], 1), lambda k: (lambda x: (lambda f, b, h_: [(f, 0), (f + (b - f) * .42, h_), (b - (b - f) * .16, h_), (b, 0), (b - (b - f) * .16, -h_), (f + (b - f) * .42, -h_)])(FY(x), BY(x), HH(x) / 2))(-X0 + 2 * X0 * k), a=.007, b=.015)

    def blade(t):
        ax, y = np.abs(t.wx), t.wy
        e = y - FY(t.wx)
        steel(t, e, ax, NAVY, t.soft(.10 - np.abs(e - .40)) * t.soft(1.75 - ax), None, .34, .7, 7, bevels(t))
        t.paint(t.ramp(np.abs(t.n[:, 2]), GUN), t.soft(.26 - e) * .9)
        t.paint('#0a101c', t.soft(.014 - np.abs(e - .27))); t.paint('#7a1f22', t.soft(.011 - np.abs(e - .545)) * t.soft(1.7 - ax))
        t.paint(ICE, np.clip(1 - e / .30, 0, 1) ** 1.6 * .9)
        t.paint(AMBER, dots(t, ax, e - .66, .12, .013, .2) * (t.n[:, 2] > .1) * t.soft(1.2 - ax) * t.soft(ax - .35))
    m.put(bl, art=blade)
    E = np.stack([xs, FY(xs) - .004, Z + 0 * xs], 1)
    m.add(rail(E, lambda k: knife_(.10 * (1 - abs(2 * k - 1) ** 3) + .02, .05 * (1 - abs(2 * k - 1) ** 3) + .012), a=.002, b=.004).use(HOT).paint('#e4f4ff'), 'ship')
    for w, al in ((.20, .24), (.42, .10)):
        g = tube(E[::3], w / 2, 8, 1).use('fx').paint(ICE); g.col[:, 3] = al
        m.add(g, 'ship')
    m.core((0, -1.18, Z + .20), .23, d=(0, -.75, .66))
    br = keel([(1.10, [(.06, Z + .50), (.10, Z + .46), (.16, Z + .28)]), (1.28, [(.08, Z + .66), (.13, Z + .60), (.22, Z + .30)]), (1.72, [(.07, Z + .64), (.12, Z + .58), (.22, Z + .32)]), (1.95, [(.04, Z + .50), (.07, Z + .47), (.16, Z + .32)])], a=.007, b=.015)
    m.put(br, art=lambda t: (steel(t, t.y, t.x, GUN, t.soft(t.wz - Z - .59), None, .2, .5, 17, bevels(t) * .5), t.paint(AMBER, np.clip(sum(dots(t, np.where(np.abs(t.n[:, 1]) > .45, t.wx, t.wy), t.wz - Z - z, .055, .010, .35, i) for i, z in enumerate((.40, .47, .54))) * (np.abs(t.n[:, 2]) < .8), 0, 1))))
    for q in (1, -1):
        f = slab([(0, -.55), (.62, .15), (1.15, 1.05), (1.20, 1.42), (.70, 1.10), (0, .72)], thick=lambda x, y: np.interp(x, (0, 1.2), (.10, .025)), edge=.07)
        m.put(upright(f, (q * .34, 1.75, Z + .10), 62, q), art=lambda t: steel(t, t.y - t.x, t.x, NAVY, t.soft(t.x - .60) - t.soft(.03 - np.abs(t.x - .72)), None, .3, .5, 19, KN(t)))
    m.drive((.22, 2.48, Z + .02), .20, .40, mirror=True)
    m.drive((0, 2.50, Z + .20), .11, .28)
    return m, dict(yaw=32, pitch=22, zoom=1.2), (4, 20, -6)


if __name__ == '__main__':
    from PIL import Image
    n = sys.argv[1]
    m, cam, (rx, ry, rz) = globals()[n]()
    m.stance({'ship': dict(rot=(0, 0, 0))})
    m.idle(20, 0, 0)                                                        # the builder asks for it
    m.fly('attack', 20, {8: {'ship': dict(rot=(rx, ry, rz))}, 14: {'ship': dict(rot=(rx, ry, rz))}}, jet={6: 2., 14: 2.}, hit=10)
    out = os.path.join(HERE, '../../../build/drafts', n)
    m.finish(ao=.5, ao_tint='#0c1226', out=out, card=dict(clip='attack', frame=10, fov=44, **{**cam, 'zoom': 1.0}))
    im = Image.open(os.path.join(out, m.slug + '_art.png')).convert('RGBA')
    b = im.getchannel('A').point(lambda v: 255 * (v > 6)).getbbox()
    print('box', b, im.size)
    im = im.crop(b); k = 860 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    c = Image.new('RGBA', (im.width + 40, im.height + 40)); c.paste(im, (20, 20)); c.save(os.path.join(HERE, n + '.webp'), quality=90)
