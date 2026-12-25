"""Locks: three stills for a possible deck. Blackened iron, pewter edges, one white-hot keyhole in each; everything sweeps one way round the light.
    /opt/blender-venv/bin/python blender/decks/new/locks.py small|medium|ace [w=1024]   -> locks_<size>.webp beside this file (work files in build/locks)"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '..')
sys.path[:0] = [os.path.join(HERE, '..', '..'), os.path.join(HERE, '..')]
WHICH = sys.argv[1]; OUT = os.path.abspath(os.path.join(ROOT, 'build', 'locks', WHICH)); os.makedirs(OUT, exist_ok=True)
sys.argv = [sys.argv[0], '--out=' + OUT] + [a.replace('w=', '--texture=') for a in sys.argv[2:]]
from yokai import *

I0, I1, I2 = '#141112', '#322d2c', '#5c5450'                                # blackened iron
W0, W1, W2 = '#80766e', '#bdb2a8', '#f6ece0'                                # pewter
H0, H1, H2 = '#ff8a3a', '#ffd9a0', '#fffaf0'                                # white heat and its edge
m = Yokai('locks_' + WHICH, 'Locks', deck='Magician', level=8, atk=0, defense=0, role='ace', range='melee', accent='#fff0d8', lore='')
m.budget = 200000
m.bone('b', (0, 0, 0), (0, 0, .5), 'root')


def iron(t, k=1.):
    """The ground of everything: nearly black, uneven as iron from the fire, a breath lighter where it looks up."""
    n = t.noise(.5, 3, 3); f = t.noise(.09, 8, 2)
    t.paint(t.ramp(.45 + .30 * n + .10 * f + .22 * t.n[:, 2] * 0, [(0, I0), (.5, I1), (1, I2)])).shade(.5, t.hollow, '#1a0c0a').raise_(.0012, f * k)
    return t


def pewter(t, mask, relief=.006):
    k = np.clip(mask, 0, 1)
    return t.paint(t.ramp(.5 + .5 * t.noise(.22, 5, 2), [(0, W0), (.5, W1), (1, W2)]), k).raise_(relief, k)


def heat(t, d, reach, k=1.):
    """What the keyhole throws on the iron round it. d: metres from the light."""
    x = np.clip(1 - d / reach, 0, 1)
    return t.paint(t.ramp(x, [(0, '#4a1c0c'), (.5, H0), (1, H1)]), x ** 2.2 * .9 * k)


def wards(t, r, a, r0, r1, n, seed, mask=1.):
    """The maze inside a lock: rings of pewter inlay, broken by gaps and joined by short bars."""
    g = np.random.default_rng(seed); w = (r1 - r0) / n * .30; M = np.zeros(len(r))
    for i in range(n):
        rr = r0 + (r1 - r0) * (i + .5) / n; gap = np.zeros(len(r))
        for c in g.uniform(-pi, pi, 3 if i else 2):
            gap = np.maximum(gap, smoothstep(np.abs((a - c + pi) % (2 * pi) - pi) * rr, .11, .08))
        M = np.maximum(M, t.band(r, rr, w) * (1 - gap))
        if i:
            for c in g.uniform(-pi, pi, 4):
                M = np.maximum(M, t.soft(w * .5 - np.abs((a - c + pi) % (2 * pi) - pi) * rr) * (r > rr - (r1 - r0) / n) * (r < rr))
    return pewter(t, M * mask, .008)


def disc(prof, seg=96, mat='metal'):
    """A turned body that looks to the front (-y). Own coordinates: x, y in its face, z towards us."""
    g = lathe(prof, seg, 1, 24).use(mat); g.p0 = g.v.copy()
    return g.rot(90, 0, 0)


def keyhole(s, y, at=(0, 0), thick=.10):
    """The sign of the family: a round eye over a widening slot, burning."""
    a = np.radians(np.linspace(-62, 242, 34)); o = [(.30 * cos(q), .16 + .30 * sin(q)) for q in a] + [(-.27, -.58), (.27, -.58)]
    g = extrude(np.array(o) * s, thick, .012 * s, 1, 30).use('glow:' + H2); g.p0 = g.v.copy()
    return g.move(at[0], y, at[1]).brush(lambda t: t.paint(t.ramp(np.minimum(1.4 - np.hypot(t.x, t.z) / s, 1) + 0 * t.x, [(.6, '#fff0d0'), (1, H2)])))


def plate_at(t, s, pad=.10, x='x', y='y'):
    """How far a pixel lies from the keyhole (< 0 inside), for the pewter collar and the heat round it."""
    u, v = getattr(t, x) / s, getattr(t, y) / s
    d1 = np.hypot(u, v - .16) - .30; w = np.interp(v, [-.58, .0], [.27, .15]); d2 = np.maximum(np.abs(u) - w, np.maximum(-.58 - v, v - .05))
    return np.minimum(d1, d2) * s


def fang(P, r, mat='metal', flat=.62, sides=14):
    """A curved blade that runs out to a point."""
    P = np.asarray(P, float); n = len(P)
    rr = [(r * (1 - (i / (n - 1)) ** 1.7) + .003, r * flat * (1 - (i / (n - 1)) ** 1.5) + .003) for i in range(n)]
    sec = [(cos(q) * (1 if abs(cos(q)) < .98 else 1.12), sin(q) * abs(sin(q)) ** .35) for q in np.linspace(0, 2 * pi, sides, endpoint=False)]
    return tube(P, rr, sides, 7, up=(0, 1, 0), section=sec, sharp=40).use(mat)


def bladep(L=None, dark=.55):
    def fn(t):
        l = L or float(np.percentile(t.z, 99)); k = np.clip(t.z / l, 0, 1)
        iron(t); w = np.maximum(1 - k, .02)
        edge = smoothstep(np.abs(t.x) / (float(np.percentile(np.abs(t.x), 99.5)) * w ** .55 + 1e-6), .40, .62)
        pewter(t, np.maximum(edge * .9, smoothstep(k, dark, 1.0)))
    return fn


def tooth(w):
    """A scythe: black flat, pewter edge, and the red heat along its groove."""
    def fn(t):
        k = t.z / t.z.max(); e = np.abs(t.x) / np.maximum(np.interp(k, np.linspace(0, 1, 5), w), .01); iron(t)
        x = smoothstep(e, .62, .12) * smoothstep(k, .92, .70) * smoothstep(k, .04, .12); t.paint(t.ramp(x, [(0, '#5a1c0a'), (.5, H0), (1, H1)]), x * .80); pewter(t, np.maximum(smoothstep(e, .66, .78), smoothstep(k, .86, .96)))
    return fn


def ship(**card):
    m.move('idle', 10, {0: {}, 10: {}}, None, (), loop=True)
    m.finish(card=dict(clip='idle', frame=0, **card), ao_tint='#140a0a', ao=.6, soft=1)
    from PIL import Image, ImageFilter
    im = Image.open(os.path.join(OUT, m.slug + '_art.png')).convert('RGBA'); a = np.asarray(im).astype(float) / 255
    hot = smoothstep(a[..., :3].min(2), .80, .93) * a[..., 3] * (a[..., 0] > a[..., 2] - .02); H = Image.fromarray((hot * 255).astype('uint8'))       # the light spills into the air round it
    B = sum(np.asarray(H.filter(ImageFilter.GaussianBlur(r))).astype(float) / 255 * k for r, k in ((5, .7), (16, .8), (44, 1.1)))
    B = np.clip(B, 0, 1)[..., None]; c = np.array(rgb('#ffb476')) ** .45; rgb_ = a[..., :3] * a[..., 3:]; al = a[..., 3:]
    out = np.clip(rgb_ + B * c * (1 - .55 * rgb_), 0, 1); al2 = np.clip(al + B * .85 * (1 - al), 0, 1); a = np.concatenate([np.clip(out / np.maximum(al2, 1e-3), 0, 1), al2], 2)
    im = Image.fromarray((a * 255).astype('uint8'), 'RGBA'); bb = Image.fromarray(((a[..., 3] > .02) * 255).astype('uint8')).getbbox(); print('box', bb)
    im = im.crop((max(bb[0] - 12, 0), max(bb[1] - 12, 0), min(bb[2] + 12, im.width), min(bb[3] + 12, im.height))); k = 900 / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); im.save(os.path.join(HERE, m.slug + '.webp'), quality=90, method=6); print(im.size)


P3 = lambda x, z, y=0.: A(x, y, z)


# ---------------------------------------------------------------- small: a padlock whose shackle is a jaw
def small():
    C = 1.12
    prof = [(0, -.36), (.52, -.36), (.84, -.27), (1.0, -.12), (1.05, -.05), (1.05, .05), (1.0, .12), (.90, .24), (.80, .30), (.74, .30), (.71, .25), (.38, .27), (.36, .33), (0, .35)]

    def body(t):
        r, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x); f = (t.z > 0) * 1.0
        iron(t); d = plate_at(t, .52)
        wards(t, r, a, .43, .70, 2, 5, f)
        pewter(t, t.band(r, .77, .075) * f); pewter(t, t.soft(r - 1.015)); pewter(t, t.band(r, .36, .035) * f)
        pewter(t, t.band(d, .035, .034) * f); heat(t, np.maximum(d, 0), .34, f)
        for q in np.arange(12) * pi / 6 + .26:                                # rivets, hammered flat
            e = np.hypot(t.x - .885 * cos(q), t.y - .885 * sin(q)); pewter(t, t.soft(.030 - e) * f, .010); t.shade(.6, t.band(e, .038, .012) * f, I0)
    m.add(disc(prof).move(0, 0, C).brush(body), 'b'); m.add(keyhole(.52, -.33, (0, C)), 'b')
    J = np.array([P3(-.70, C + .52), P3(-1.08, C + 1.02), P3(-1.18, C + 1.72), P3(-.70, C + 2.42), P3(.20, C + 2.62), P3(1.10, C + 2.26), P3(1.62, C + 1.50), P3(1.60, C + .78)])
    R = [(.20, .19), (.25, .20), (.29, .21), (.31, .21), (.28, .19), (.22, .15), (.12, .09), (.004, .004)]
    g = tube(J, R, 26, 9, up=(0, 1, 0), sharp=180).use('metal')

    def jaw(t):
        k = t.z / t.z.max(); iron(t)
        w = np.interp(k, np.linspace(0, 1, 8), [q[0] for q in R]); pewter(t, smoothstep(np.abs(t.x) / np.maximum(w, .02), .62, .76)); pewter(t, smoothstep(k, .80, .97))
        for c in (.10, .135, .17):
            pewter(t, t.band(t.z, c * t.z.max(), .040))
    m.add(g.brush(jaw), 'b')
    hub = disc([(0, -.27), (.24, -.27), (.31, -.20), (.31, .20), (.24, .27), (.12, .27), (.10, .30), (0, .30)], 40).move(-.72, 0, C + .50)      # the hinge it swings on
    m.add(hub.brush(lambda t: (iron(t), pewter(t, t.band(np.hypot(t.x, t.y), .24, .05)), pewter(t, t.soft(.12 - np.hypot(t.x, t.y))))), 'b')
    fine = spline(J, 12); mid = P3(.10, C + 1.42)
    for k, L in ((.37, .40), (.48, .56), (.59, .66), (.70, .54), (.80, .38)):       # fangs on the jaw, all leaning the way it snaps
        p = fine[int(k * (len(fine) - 1))]; tg = unit(fine[int(k * (len(fine) - 1)) + 1] - p); n = unit(mid - p); w = np.interp(k, np.linspace(0, 1, 8), [q[0] for q in R])
        s = p + n * w * .55; m.add(fang([s, s + n * L * .40 + tg * L * .02, s + n * L * .78 + tg * L * .16, s + n * L * 1.05 + tg * L * .42], .135 * L ** .4).brush(bladep(dark=.25)), 'b')
    for q, L in ((112, .30), (86, .44), (58, .46), (31, .36)):           # and in the rim of the case
        r = math.radians(q); n = P3(cos(r), sin(r)); tg = P3(-sin(r), cos(r)); s = P3(0, C) + n * .93
        m.add(fang([s, s + n * L * .45, s + n * L * .85 + tg * L * .10, s + n * L * 1.12 + tg * L * .32], .150 * L ** .4).brush(bladep(dark=.25)), 'b')
    for g in m.parts:                                                          # it leans into the bite
        g.v = (g.v - A(0, 0, C)) @ np.array(Euler((0, math.radians(13), 0)).to_matrix()).T + A(0, 0, C)
    ship(yaw=26, pitch=-3, zoom=.98)


# ---------------------------------------------------------------- medium: the vault door that has left its wall
def medium():
    C = 2.15
    prof = [(0, -.95), (.98, -.95), (1.06, -.88), (1.10, -.62), (1.22, -.60), (1.27, -.52), (1.30, -.30), (1.46, -.28), (1.60, -.20), (1.62, .02), (1.56, .14), (1.48, .20), (1.30, .20), (1.25, .15), (1.24, -.02), (.92, -.02), (.90, .10), (.84, .16), (.60, .20), (.56, .30), (.50, .34), (0, .38)]

    def door(t):
        r, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x); f = (t.z > -.1) * 1.0
        iron(t); d = plate_at(t, .74)
        pewter(t, t.band(r, 1.46, .05) * f); pewter(t, t.band(r, 1.31, .035) * f); pewter(t, t.soft(r - 1.59)); pewter(t, t.band(r, .87, .05) * f); pewter(t, t.band(r, .53, .05) * f); pewter(t, t.band(r, 1.08, .03) * (1 - f)); pewter(t, t.band(r, 1.28, .03) * (1 - f))
        wards(t, r, a, .58, .84, 2, 9, f)
        tick = np.abs(((a / (2 * pi) * 72) % 1) - .5) / 72 * 2 * pi * r; big = (np.floor(a / (2 * pi) * 72) % 6 == 0)     # the scale of the combination
        pewter(t, t.soft(.010 + .006 * big - tick) * (r > 1.335) * (r < 1.40 + .035 * big) * f)
        heat(t, np.abs(r - 1.08) - .10, .16, f * (r > .9)); pewter(t, t.band(d, .045, .045) * f); heat(t, np.maximum(d, 0), .40, f)
    m.add(disc(prof, 128).move(0, 0, C).brush(door), 'b'); m.add(keyhole(.74, -.36, (0, C)), 'b')
    g = disc([(1.0, -.05), (1.16, -.05), (1.16, .0), (1.0, .0)], 128, 'glow:' + H1)                                          # behind the arms burns a ring
    m.add(g.move(0, 0, C).brush(lambda t: t.paint(t.ramp(np.abs(np.hypot(t.x, t.y) - 1.08) / .08, [(0, H2), (.6, H1), (1, H0)]))), 'b')
    pt = lambda r, q, y: A(r * cos(q), y, C + r * sin(q))
    for i in range(7):                                                         # seven arms sweep one way, like the shutter of a lens
        q = 2 * pi * i / 7 + .3
        m.add(fang([pt(.52, q, -.16), pt(.80, q + .16, -.22), pt(1.08, q + .44, -.24), pt(1.30, q + .84, -.22), pt(1.40, q + 1.22, -.20)], .165, flat=.42).brush(bladep(dark=.35)), 'b')
    for i in range(11):                                                        # the bolts are out, and they have become the teeth of a wheel
        q = 2 * pi * i / 11 + .1; c = .02
        m.add(tube([pt(1.44, q, c), pt(1.74, q, c)], .165, 22, 1, cap='flat', up=(0, 1, 0), sharp=40).use('metal').brush(lambda t: (iron(t), pewter(t, t.band(t.z, .24, .07)))), 'b')
        m.add(fang([pt(1.70, q, c), pt(1.90, q - .02, c), pt(2.10, q - .10, c), pt(2.24, q - .24, c)], .150, flat=.85, sides=18).brush(bladep(dark=.10)), 'b')
    Rm = np.array((Euler((0, 0, math.radians(0))).to_matrix() @ Euler((math.radians(-8), math.radians(10), 0)).to_matrix()))
    for g in m.parts:
        g.v = (g.v - A(0, 0, 0)) @ Rm.T
    ship(yaw=38, pitch=-7, zoom=.98)


# ---------------------------------------------------------------- ace: the key that is a lance
def ace():
    Z = .85                                                                  # middle of the bow
    g = tube([P3(0, Z + .40), P3(0, 2.2), P3(0, 3.6), P3(0, 5.0), P3(0, 6.1)], [.115, .100, .095, .100, .075], 20, 8, sharp=180).use('metal')

    def shaft(t):
        iron(t); a = np.arctan2(t.x, t.y) / (2 * pi); L = t.z; y = (L / .62 + a) % 1
        pewter(t, t.soft(.045 - np.abs(y - .5) * .62) * smoothstep(L, .5, .7) * smoothstep(L, 2.55, 2.35))
    m.add(g.brush(shaft), 'b')
    for z, r in ((1.66, .22), (1.84, .16), (3.42, .17), (3.56, .21), (3.70, .17), (5.72, .15), (5.84, .19), (5.96, .14)):
        g = lathe([(.06, -.07), (r * .9, -.07), (r, -.03), (r, .03), (r * .9, .07), (.06, .07)], 40, 1, 30).use('metal'); g.p0 = g.v.copy(); m.add(g.move(0, 0, z).brush(lambda t: (iron(t), pewter(t, t.band(t.z, 0, .06)))), 'b')
    g = tube([P3(0, 5.95), P3(0, 6.22), P3(0, 6.55), P3(0, 7.55)], [(.07, .06), (.20, .085), (.17, .075), (.003, .003)], 4, 3, up=(0, 1, 0), sharp=20).use('metal')
    m.add(g.brush(lambda t: (iron(t), pewter(t, np.maximum(smoothstep(np.abs(t.x) / .2 + .5 * t.z / 1.6, .52, .66), smoothstep(t.z, .75, 1.2))))), 'b')
    # the bit: the three teeth of a key, each one a scythe with a groove that burns
    for (z, w0, P) in ((5.18, .40, [(0, 5.18), (.62, 5.36), (1.36, 5.20), (1.98, 4.62), (2.30, 3.72)]), (4.52, .32, [(0, 4.52), (.50, 4.62), (1.08, 4.46), (1.54, 3.96), (1.76, 3.24)]), (3.98, .26, [(0, 3.98), (.38, 4.03), (.78, 3.88), (1.10, 3.48), (1.24, 2.90)])):
        w = np.array([.80, 1.0, .92, .62, .012]) * w0; sec = [(cos(q), sin(q) * abs(sin(q)) ** .5) for q in np.linspace(0, 2 * pi, 20, endpoint=False)]
        Q = [P3(*q) for q in P]; m.add(tube(Q, np.stack([w, np.array([.105, .10, .08, .05, .003])], 1), 20, 9, up=(0, 1, 0), section=sec, sharp=180).use('metal').brush(tooth(w)), 'b')
        c = spline(np.array(Q), 9); c = c[int(len(c) * .10):int(len(c) * .80)]; k = np.linspace(0, 1, len(c)); v = np.interp(np.linspace(.10, .80, len(c)), [0, .25, .5, .75, 1], [.105, .10, .08, .05, .003])
        m.add(tube(c, np.stack([w0 * .21 * np.maximum(sin(pi * np.clip(k * .9 + .06, 0, 1)), 0) ** .6 + .002, v * 1.0 + .012], 1), 14, 1, up=(0, 1, 0), sharp=180).use('glow:' + H2).brush(lambda t: t.paint('#fff6e6')), 'b')
    # on the other side two hooks answer them
    for z0, s, L in ((5.35, 1, 1.0), (4.55, 1, .72)):
        m.add(fang([P3(-.04, z0), P3(-.42 * L, z0 + .06), P3(-.92 * L, z0 - .24 * L), P3(-1.18 * L, z0 - .86 * L)], .17 * L, flat=.42).brush(bladep(dark=.45)), 'b')
    # the bow: three crescents that chase each other round the keyhole
    prof = [(0, -.17), (.45, -.17), (.55, -.09), (.55, .09), (.48, .17), (.42, .17), (.40, .14), (0, .15)]

    def eye_(t):
        r = np.hypot(t.x, t.y); iron(t); d = plate_at(t, .68); pewter(t, t.soft(r - .44)); pewter(t, t.band(d, .030, .028)); heat(t, np.maximum(d, 0), .28)
    m.add(disc(prof, 72).move(0, 0, Z).brush(eye_), 'b')
    for y in (-.155, .175):
        m.add(keyhole(.68, y, (0, Z), .06), 'b')
    for i in range(3):
        q = np.radians(210 + 120 * i) - np.linspace(0, 1, 7) * 2.75; r = np.interp(np.linspace(0, 1, 7), [0, .2, .6, 1], [.48, .76, 1.06, 1.50]); w = np.array([.12, .18, .22, .21, .16, .09, .004])
        g = tube([P3(rr * cos(a), Z + rr * sin(a)) for rr, a in zip(r, q)], [(a, a * .55 + .001) for a in w], 20, 8, up=(0, 1, 0), sharp=180).use('metal'); m.add(g.brush(bladep(dark=.6)), 'b')
    R_ = np.array(Euler((0, math.radians(-24), 0)).to_matrix())
    for g in m.parts:
        g.v = (g.v - A(0, 0, 3.6)) @ R_.T + A(0, 0, 3.6)
    ship(yaw=20, pitch=-6, zoom=.98)


{'small': small, 'medium': medium, 'ace': ace}[WHICH]()
