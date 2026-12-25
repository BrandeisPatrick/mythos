"""Bulwarq, Gate Sentry: a gate that walks. The arch of the old gate stands on its back, its two curved doors hang on its arms and shut in front with a
wheel, two bolts and a round peephole for the single lens. Opened edge-on, the doors become the rails of the round cannon in its chest.

The doors are modelled where they stand when the gate is shut (`D`: along the wall, height, thickness) and then laid into the hands (`into`), so that
they always meet exactly. `gate()` puts both hands so that the doors stand at a chosen opening angle.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import forge as _kit

m = Human('bulwarq', 'Bulwarq, Gate Sentry', H=1.95, build=dict(mix=1.18, wide=2.4, legs=.62, jaw=1.0, heads=6.6, arm=1.16), deck='Tech', role='small', attribute='EARTH',
          type='Machine', level=3, atk=900, defense=2100, range='ranged', accent='#ffab2e',
          lore='The gate it was built for fell to dust an age ago, and the wall went after it. '
               'It still stands in the same place, and nothing has passed.')
m.budget = 120000
_ring = ring
ring = lambda R, r, seg=32, sides=6: (lambda g: (setattr(g, 'sharp', 180), g)[1])(_ring(R, r, seg, sides))
U = m.U
B0, B1, B2 = '#171a21', '#272c36', '#4a5362'                             # black lacquer: shade, body, light
G0, G1, G2 = '#3d4550', '#5d6774', '#828d9b'                             # joints and linings
STEEL, SIL = '#9aa5b2', '#cdd5dd'
AM, HOT, DEEP = '#ff9d1e', '#fff0cf', '#d95f08'
GO, GH = 'glow:' + AM, 'glow:#ffdf9a'
SIDES = ((1, '.L'), (-1, '.R'))
black = lambda k: ramp([(0, B0), (.5, B1), (1, B2)], k)


def shade(g, z0, z1, ax=2):
    g.col[:, :3] = black(np.clip((g.v[:, ax] - z0) / (z1 - z0), 0, 1)); return g


def turned(pf, col, mat='bone', seg=32, res=2):
    """A round part turned about Z from [(radius, height)], in metres."""
    g = lathe(pf, seg, res, 180).use(mat)
    return g.paint(col) if isinstance(col, str) else g.grad(col[0], col[-1], 'z')


def lamp(p, n, r, bone, col=AM, mt=GO, trim=STEEL):
    n = unit(n)
    if trim:
        m.add(ring(r * 1.16, r * .24, 20, 6).aim(p, n).paint(trim).use('metal'), bone)
    t = np.linspace(0, pi / 2, 5)
    return m.add(lathe([(0, -.1 * r)] + [(r * cos(x), r * .5 * sin(x)) for x in t[:-1]] + [(0, r * .5)], 16, 1, 180).aim(p, n).paint(col).use(mt), bone)


def rivet(p, n, r, bone, col=STEEL):
    m.add(ball((r, r, r * .6), 7, 4).aim(p, unit(n)).paint(col).use('metal'), bone)


def loop(P, R, n=7, dens=7):
    """A closed outline through the points with round corners of radius R, evenly dense."""
    P = np.asarray(P, float); k = len(P); R = np.broadcast_to(R, k); out = []
    for i in range(k):
        a, b, c = P[i - 1], P[i], P[(i + 1) % k]
        u, v = unit(a - b), unit(c - b); r = min(R[i], .49 * np.linalg.norm(a - b), .49 * np.linalg.norm(c - b))
        for t in np.linspace(0, 1, n):
            out.append((1 - t) ** 2 * (b + u * r) + 2 * t * (1 - t) * b + t * t * (b + v * r))
    q = np.vstack([out, out[:1]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    s = np.linspace(0, d[-1], dens, endpoint=False)
    return np.stack([np.interp(s, d, q[:, j]) for j in range(2)], 1)


def normals2(o):
    T = np.roll(o, -1, 0) - np.roll(o, 1, 0); N = np.stack([T[:, 1], -T[:, 0]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
    return N if ((o - o.mean(0)) * N).sum() > 0 else -N


def slab(o, r0, r1, rd, put, ks=(.80, .48, .16), bulge=0.0, back=True):
    """A plate with the outline o [(u, v)], from thickness r0 to r1, its rims rolled with radius rd. put(u, v, r) -> points."""
    o = np.asarray(o, float); c = o.mean(0); N = normals2(o); i_ = o - N * rd; rows = []
    lay = lambda q, r: put(q[:, 0], q[:, 1], np.broadcast_to(r, len(q)))
    if back:
        rows += [lay(c + (i_ - c) * k, r0) for k in ks[::-1]] + [lay(o - N * rd * (1 - sin(t)), r0 + rd * (1 - cos(t))) for t in np.linspace(0, pi / 2, 3)]
    else:
        rows += [lay(o, r0)]
    rows += [lay(o - N * rd * (1 - cos(t)), r1 - rd * (1 - sin(t))) for t in np.linspace(0, pi / 2, 5)]
    rows += [lay(c + (i_ - c) * k, r1 + bulge * (1 - k * k)) for k in ks]
    return _kit._stitch(rows, True, 180).use('bone')


def hull(rows, bone, col=None, n=44, p=.86, sh=None):
    """A round body from rows (height, half width, front, back, y); closed at both ends."""
    a = np.linspace(0, 2 * pi, n, endpoint=False); s, c = sin(a), cos(a)
    f = lambda x: np.sign(x) * np.abs(x) ** p
    q = [np.stack([rx * f(s), y - np.where(c > 0, rf, rb) * f(c), np.full(n, z)], 1) for z, rx, rf, rb, y in rows]
    g = rings(q, True).use('bone')
    if col:
        g.paint(col)
    else:
        shade(g, *(sh or (rows[0][0] - .10, rows[-1][0])))
    return m.add(g, bone) if bone else g


def barrel(a, b, R, bone, col=None, n=30, sq=.84, trim=(0, -1), mat='bone', tr=.011, front=FRONT):
    """A round shell round a limb from a to b; R = [(t, radius)] in metres."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); f = unit(np.asarray(front, float) - d * (np.asarray(front, float) @ d)); s = np.cross(d, f); L = np.linalg.norm(b - a)
    t_, r_ = spline(np.array(R, float), 3).T; an = np.linspace(0, 2 * pi, n, endpoint=False); pw = lambda x: np.sign(x) * np.abs(x) ** sq
    rows = [a + d * t * L + (np.outer(pw(cos(an)), s) + np.outer(pw(sin(an)), f)) * r for t, r in zip(t_, r_)]
    g = rings([a + d * (t_[0] + .03) * L + (rows[0] - a - d * t_[0] * L) * .7] + rows + [a + d * (t_[-1] - .03) * L + (rows[-1] - a - d * t_[-1] * L) * .7]).use(mat)
    if col:
        g.paint(col)
    else:
        g.col[:, :3] = black(1 - np.repeat(np.concatenate([[0], np.linspace(0, 1, len(rows)), [1]]), n) * .85)
    m.add(g, bone)
    for i in trim:
        m.add(cord(rows[i], rows[i] - rows[i].mean(0), tr, 1, True, None, STEEL, 4, 'metal'), bone)
    return lambda t, an_, o=0.0: (a + d * t * L + (s * sin(an_) + f * cos(an_)) * (np.interp(t, t_, r_) + o), s * sin(an_) + f * cos(an_))


m.hands(left=215, right=215)
m.shell(lambda c: lo(c.arm + 1.5, (c.fo - .5) * 30), .006, G1, None, mat='skin', relax=1)      # rubber hands; everything else is machine
PADS = {}
# ---------------------------------------------------------------- the doors
Rc, Yc = 1.12, .16                                                       # the gate is a piece of a round wall
HW, ZT, ZB = .80, 1.93, .08
GRIP = lambda q: A(q * .36, -.70, 1.02)


def D(q, u, z, r=0.0):
    u, z, r = np.broadcast_arrays(np.asarray(u, float), z, r)
    return np.stack([q * (Rc + r) * sin(u / Rc), Yc - (Rc + r) * cos(u / Rc), z + 0.0], -1)


out_ = lambda q, u: np.stack(np.broadcast_arrays(q * sin(np.asarray(u) / Rc), -cos(np.asarray(u) / Rc), 0.0 * np.asarray(u)), -1)


def into(g, q, bone=None):
    """From the shut gate into the hand."""
    g_, ax, pn = m.grip[q]; r = g.v - GRIP(q); N = q * np.cross(ax, pn)
    g.v = g_ + np.outer(r @ A(-q, 0, 0), pn) + np.outer(-r[:, 1], N) + np.outer(r[:, 2], ax)
    return m.add(g, bone or ('hand.L' if q > 0 else 'hand.R'))


def at_hand(p, q):
    g_, ax, pn = m.grip[q]; r = np.asarray(p, float) - GRIP(q); return g_ + pn * (r[0] * -q) - q * np.cross(ax, pn) * r[1] + ax * r[2]


def dline(q, uz, w, col, mat, r, bone=None, t=.006, close=False):
    """A flat strip on the door along (u, z)."""
    uz = np.asarray(uz, float); P = D(q, uz[:, 0], uz[:, 1], r)
    return into(sweep(P, out_(q, uz[:, 0]), np.broadcast_to(w, len(P)) * 1.0, t, 0, 6, 0, True, .6).paint(col).use(mat), q, bone)


PZ = 1.44                                                                # peephole
WZ, WR = .98, .185                                                       # the wheel
arch_ = lambda k, d=0.0: np.array([(d + (HW - 2 * d) * sin(t), ZT - HW + (HW - d) * cos(t)) for t in k])
edge = np.vstack([[(0, ZB)], [(0, z) for z in np.linspace(.3, PZ - .16, 7)], [(.078 * cos(t), PZ + .125 * sin(t)) for t in np.linspace(-pi / 2, pi / 2, 9)], [(0, PZ + .16), (0, ZT - .09), (.012, ZT - .045), (.045, ZT - .008)],
                  arch_(np.linspace(.12, pi / 2, 16)), [(HW, z) for z in np.linspace(1.0, .34, 6)], [(HW - .012, .24), (HW - .06, .155), (HW - .14, .10), (HW - .24, ZB)]]) + [.006, 0]
OUT = loop(edge, [.10] + [.03] * (len(edge) - 1), 7, 104)
def inset(d, dens=62, u0=None):
    """The door's outline drawn in by d; its inner edge runs straight, clear of the peephole."""
    u0 = d if u0 is None else u0
    return loop(np.vstack([[(u0, ZB + d), (u0, ZT - .30)], arch_(np.linspace(.12 + u0 / HW * 1.05, pi / 2, 12), d), [(HW - d, .42), (HW - d - .10, ZB + d)]]), .07, 6, dens)


for q, n in SIDES:
    pt = lambda u, v, r, q=q: D(q, u, v, r)
    g = slab(OUT, -.050, .0, .016, pt); shade(g, -.3, 2.1); into(g, q)
    into(cord(D(q, OUT[:, 0] + .0, OUT[:, 1], -.004), out_(q, OUT[:, 0]), .013, 1, True, None, STEEL, 5, 'metal'), q)
    g = slab(inset(.085, 52, .165), -.002, .030, .016, pt, back=False); shade(g, -.2, 1.9); into(g, q)
    # the line of light in the groove round the raised plate
    k = np.linspace(.17, pi / 2, 16); L = np.vstack([arch_(k, .062), [(HW - .062, z) for z in np.linspace(1.0, .44, 6)]])
    dline(q, L, .0085, AM, GO, .008)
    # upper field: a second, smaller plate with a soft bulge, steel edge
    up = loop(np.vstack([[(.225, 1.24), (.225, 1.60)], arch_(np.linspace(.42, 1.36, 9), .15), [(HW - .15, 1.22)]]), .045, 5, 44)
    g = slab(up, .026, .052, .014, pt, back=False, bulge=.008); shade(g, .8, 1.85); into(g, q)
    # strap hinges: two long bars from the outer edge, a round eye and a point at the end
    for z, u1 in ((1.17, .30), (.545, .16)):
        x = np.linspace(u1, HW + .02, 14); w = np.interp(x, [u1, u1 + .05, u1 + .12, HW], [.004, .050, .040, .046])
        g = sweep(D(q, x, z, .040), out_(q, x), w, .018, 0, 12, 0, True, .7).grad(G1, SIL, 'z').use('metal'); into(g, q)
        for x_ in np.linspace(u1 + .10, HW - .06, 4):
            g = ball((.013, .013, .010), 8, 5).aim(D(q, x_, z, .058), out_(q, x_)).paint(B1).use('bone'); into(g, q)
        g = turned([(0, -.05), (.036, -.05), (.042, -.03), (.042, .03), (.036, .05), (0, .05)], (G1, SIL), 'metal', 18, 1).move(*D(q, HW + .012, z, .010)); into(g, q)
    # warning bars of light on the skirt of the door
    lowp = loop([(.10, .155), (.10, .43), (HW - .14, .43), (HW - .14, .30), (HW - .24, .155)], .035, 5, 44)
    g = slab(lowp, .026, .042, .010, pt, back=False); g.paint(B0); into(g, q)
    for i in range(5):
        u0 = .150 + .098 * i; k = np.linspace(0, 1, 5); hi_ = min(.405, .405)
        dline(q, np.stack([u0 + .075 * k, .185 + (hi_ - .185) * k], 1), .0185, AM, GO, .043)
    # half of the seat of the wheel, a half round steel frame
    a = np.linspace(-pi / 2 * .97, pi / 2 * .97, 20); W_ = np.stack([.012 + (WR + .045) * cos(a), WZ + (WR + .045) * sin(a)], 1)
    P = D(q, W_[:, 0], W_[:, 1], .036); into(sweep(P, out_(q, W_[:, 0]), np.full(20, .034), .020, 0, 12, 0, True, .7).paint(B2).use('bone'), q)
    a = np.linspace(-pi / 2 * .9, pi / 2 * .9, 18); dline(q, np.stack([.012 + (WR + .045) * cos(a), WZ + (WR + .045) * sin(a)], 1), .007, AM, GO, .054)
    # frame of the peephole
    a = np.linspace(-pi / 2 * .93, pi / 2 * .93, 14); W_ = np.stack([.006 + .098 * cos(a), PZ + .146 * sin(a)], 1)
    into(sweep(D(q, W_[:, 0], W_[:, 1], .022), out_(q, W_[:, 0]), np.full(14, .022), .030, 0, 12, 0, True, .7).grad(G1, SIL, 'z').use('metal'), q)
    # the inside: a grey lining, ribs, the grip on two arms, two rails of light
    lin = inset(.055, 38, .125)
    g = slab(lin, .050, .064, .010, lambda u, v, r, q=q: D(q, u, v, -r), back=False); g.grad(B2, G0, 'z'); into(g, q)
    for z in (.42, 1.02, 1.36):
        x = np.linspace(.13, HW - .10, 10)
        into(sweep(D(q, x, z, -.074), -out_(q, x), np.full(10, .038), .022, 0, 10, 0, True, .7).grad(G1, G2, 'z').use('bone'), q)
        for x_ in (.18, HW - .15):
            into(ball((.013, .013, .010), 7, 4).aim(D(q, x_, z, -.097), -out_(q, x_)).paint(SIL).use('metal'), q)
    for z in (.72, 1.58):
        x = np.linspace(.15, HW - (.13 if z < 1 else .22), 10); g = sweep(D(q, x, z, -.074), -out_(q, x), np.full(10, .014), .012, 0, 6, 0, True, .6).paint(AM).use(GO); into(g, q)
    gp = GRIP(q)
    into(turned([(0, -.17), (.026, -.17), (.030, -.14), (.024, -.12), (.024, .12), (.030, .14), (.026, .17), (0, .17)], G0, 'bone', 14, 1).move(*gp), q)
    for z in (-.150, .150):
        P = np.array([gp + A(0, 0, z), gp + A(0, -.09, z * 1.12), D(q, .355, gp[2] + z * 1.35, -.06)]); into(tube(P, .024, 10, 3, sharp=180).paint(STEEL).use('metal'), q)
# the wheel sits on the left door and reaches over the seam; the bolts slide across
WP = D(1, .0, WZ, .046); wc, wd = at_hand(WP, 1), unit(at_hand(WP + FRONT, 1) - at_hand(WP, 1))
m.bone('wheel', wc, wc + wd * .1, 'hand.L')
for pf, col, mt in (([(0, -.012), (WR, -.012), (WR + .006, .004), (WR - .014, .022), (WR - .05, .026), (WR - .06, .016), (0, .016)], (B0, B2), 'bone'), ([(0, .012), (.074, .012), (.078, .040), (.060, .056), (0, .060)], (G1, SIL), 'metal')):
    into(turned(pf, col, mt, 44, 1).aim(WP, FRONT, UP), 1, 'wheel')
into(ring(WR - .012, .017, 48, 8).aim(WP + FRONT * .040, FRONT).paint(SIL).use('metal'), 1, 'wheel')
for i in range(5):
    d = A(sin(2 * pi * i / 5), 0, cos(2 * pi * i / 5)); into(rod(np.array([WP + FRONT * .036 + d * .05, WP + FRONT * .040 + d * (WR - .012)]), .013, 8, 1).paint(STEEL).use('metal'), 1, 'wheel')
    d = A(sin(2 * pi * (i + .5) / 5), 0, cos(2 * pi * (i + .5) / 5)); into(ball((.017, .017, .010), 10, 5).aim(WP + FRONT * .018 + d * .112, FRONT).paint(AM).use(GO), 1, 'wheel')
into(ring(.050, .010, 24, 6).aim(WP + FRONT * .058, FRONT).paint(B1).use('bone'), 1, 'wheel')
into(ball((.034, .034, .022), 16, 8).aim(WP + FRONT * .058, FRONT).paint(HOT).use(GH), 1, 'wheel')
BZ = (.665, 1.262)
BOLT = {}
for i, z in enumerate(BZ):
    p = A(.17, Yc - Rc - .052, z); b = f'bolt{i}'; h = at_hand(p, 1); BOLT[b] = h
    m.bone(b, h, h + UP * .1, 'hand.L')
    P = np.array([p + A(x, 0, 0) for x in (.13, -.15)])
    into(tube(P, .026, 14, 1, sharp=180).paint(SIL).use('metal'), 1, b); into(ring(.027, .007, 14, 6).aim(p + A(-.09, 0, 0), A(1, 0, 0)).paint(AM).use(GO), 1, b)
    into(rod(np.array([p + A(.02, 0, 0), p + A(.02, -.060, 0)]), .011, 8, 1).paint(STEEL).use('metal'), 1, b)
    for q, xs in ((1, (.10, .275)), (-1, (.045, .165))):                 # sleeves
        for x in xs:
            into(tube(np.array([A(q * (x - .024), p[1], z), A(q * (x + .024), p[1], z)]), .040, 14, 1, cap='round', sharp=180).grad(B1, B2, 'z').use('bone'), q)
            into(slab(loop([(x - .036, z - .055), (x + .036, z - .055), (x + .036, z + .055), (x - .036, z + .055)], .014, 4, 20), -.0, .034, .008, lambda u, v, r, q=q: D(q, u, v, r), (.5,), back=False).paint(B1), q)

# ---------------------------------------------------------------- trunk: a pile of round armour rings under one great breast with the cannon in it
hull([(.52, .16, .14, .15, 0), (.55, .25, .20, .22, 0), (.63, .30, .235, .25, 0), (.72, .30, .235, .25, 0), (.76, .26, .20, .22, 0)], 'hips')
hull([(.70, .22, .17, .19, -.02), (.80, .24, .19, .21, -.02), (.92, .26, .21, .23, -.02), (1.04, .30, .24, .25, -.02)], 'spine', G0, 30)      # rubber core
for z, w, f_, b_, bn in ((.785, .305, .250, .262, 'hips'), (.868, .325, .268, .275, 'spine'), (.952, .350, .288, .290, 'spine')):
    t = np.linspace(-pi / 2, pi / 2, 9); rr = .040 * cos(t); zz = z + .038 * sin(t)
    hull([(zz_, w - .040 + r_, f_ - .040 + r_, b_ - .040 + r_, -.02) for zz_, r_ in zip(zz, rr)], bn, None, 44, .86, (z - .06, z + .05))
    a = np.linspace(-.95, .95, 22); pw = lambda x: np.sign(x) * np.abs(x) ** .86
    for a0 in (0, pi):                                                    # a thin line of light let into each ring
        a_ = a * (.62 if a0 == 0 else .8) + a0; N = np.stack([sin(a_), -cos(a_), 0 * a_], 1)
        P = np.stack([(w + .001) * pw(sin(a_)), -.02 - (f_ if a0 == 0 else b_) * pw(cos(a_)) * 1.004, np.full(22, z)], 1)
        m.add(sweep(P, N, np.full(22, .0065), .006, 0, 6, 0, True, .6).paint(AM).use(GO), bn)
BR = [(1.005, .30, .23, .24, -.02), (1.000, .36, .28, .28, -.02), (1.030, .405, .325, .31, -.02), (1.12, .452, .362, .335, -.02), (1.25, .475, .375, .345, -.015), (1.37, .462, .352, .34, -.005),
      (1.47, .405, .295, .315, .01), (1.545, .305, .215, .255, .025), (1.575, .18, .13, .17, .03)]
sp = spline(np.array(BR), 3)
hull(sp, 'chest', None, 56, .84, (.80, 1.58))
rowat = lambda z: np.array([np.interp(z, sp[4:, 0], sp[4:, i]) for i in range(1, 5)])


def on_chest(a, z, off=0.0):
    """A place on the breast: angle from the front, height."""
    w, f_, b_, y = rowat(z); pw = lambda x: np.sign(x) * np.abs(x) ** .84
    e = 1e-3; g_ = lambda a: A(w * pw(sin(a)), y - (f_ if cos(a) > 0 else b_) * pw(cos(a)), z)
    w2, f2, b2, y2 = rowat(z + .01); up = A(w2 * pw(sin(a)), y2 - (f2 if cos(a) > 0 else b2) * pw(cos(a)), z + .01) - g_(a)
    N = unit(np.cross(g_(a + e) - g_(a - e), up)); N = N if N @ (g_(a) - A(0, y, z)) > 0 else -N
    return g_(a) + N * off, N


def patch(o, r0, r1, rd, bone, ks=(.7, .3), bulge=0.0, f=on_chest):
    """A raised plate on the breast; outline in (angle, height)."""
    def put(u, v, r):
        return np.array([f(a, z, x)[0] for a, z, x in zip(u, v, r)])
    o = np.asarray(o, float); S_ = .42                                    # angles as lengths
    g = slab(o * [S_, 1], r0, r1, rd, lambda u, v, r: put(u / S_, v, r), ks, bulge, False); return m.add(g, bone) if bone else g


def cline(az, w, col, mat, off, bone='chest', t=.006):
    PN = [on_chest(a, z, off) for a, z in az]; P = np.array([x[0] for x in PN]); N = np.array([x[1] for x in PN])
    return m.add(sweep(P, N, np.broadcast_to(w, len(P)) * 1.0, t, 0, 6, 0, True, .6).paint(col).use(mat), bone)


for q, n in SIDES:                                                       # breast plates, side plates, back plates
    shade(patch(loop([(q * .72, 1.09), (q * .62, 1.42), (q * 1.12, 1.44), (q * 1.24, 1.12)], .06, 5, 40), -.004, .026, .014, 'chest', bulge=.006), 1.0, 1.55)
    cline([(q * a, z) for a, z in zip(np.linspace(.80, 1.10, 7), [1.16] * 7)], .0085, AM, GO, .030)
    cline([(q * a, z) for a, z in zip(np.linspace(.80, 1.10, 7), [1.20] * 7)], .0085, AM, GO, .031)
    shade(patch(loop([(pi - q * .22, 1.08), (pi - q * .20, 1.46), (pi - q * .72, 1.44), (pi - q * .92, 1.12)], .06, 5, 40), -.004, .028, .014, 'chest', bulge=.006), 1.0, 1.55)
    for i in range(4):                                                   # vents
        cline([(pi - q * a, 1.17 + .045 * i) for a in np.linspace(.36, .70 - .03 * i, 8)], .0105, (AM if i == 1 else B0), (GO if i == 1 else 'bone'), .036)
# the cannon: a round house in the breast, three rings that run out, the muzzle with its fire inside
LEAN = math.radians(10)
AXG = unit(A(0, -cos(LEAN), sin(LEAN)))                                   # level when it crouches
GC = A(0, -.33, 1.215)
put_g = lambda pf, col, mt, seg=44, res=1: turned(pf, col, mt, seg, res).aim(GC, AXG, UP)
m.add(put_g([(0, -.06), (.232, -.06), (.240, .012), (.226, .052), (.196, .064), (.184, .050), (.180, -.02), (0, -.02)], (B0, B2), 'bone'), 'chest')
m.add(ring(.211, .010, 44, 6).aim(GC + AXG * .062, AXG).paint(STEEL).use('metal'), 'chest')
for i in range(8):
    a = 2 * pi * (i + .5) / 8; s_ = np.cross(AXG, UP); rivet(GC + AXG * .036 + (unit(np.cross(s_, AXG)) * cos(a) + unit(s_) * sin(a)) * .234, AXG + (unit(np.cross(s_, AXG)) * cos(a) + unit(s_) * sin(a)), .012, 'chest')
GUN = []
for i, (R_, z0, z1) in enumerate(((.176, .0, .085), (.148, .02, .120), (.120, .03, .155))):
    b = m.bone(f'gun{i}', GC, GC + AXG * .1, 'chest'); GUN.append(b)
    m.add(put_g([(R_ - .026, z0 - .05), (R_ - .002, z0 - .05), (R_ - .002, z1 - .022), (R_ + .004, z1 - .010), (R_, z1), (R_ - .020, z1 + .002), (R_ - .026, z1 - .012), (R_ - .026, z0 - .05)][::-1], ((G0, G2), (B1, B2), (G1, SIL))[i], ('bone', 'bone', 'metal')[i]), b)
    m.add(ring(R_ - .001, .0065, 40, 6).aim(GC + AXG * (z1 - .036), AXG).paint(AM).use(GO), b)
m.bone('fire', GC, GC + AXG * .1, 'chest')
m.add(turned([(0, .012), (.092, .012), (.094, .020), (.070, .030), (0, .034)], DEEP, 'glow:' + DEEP, 32, 1).aim(GC, AXG, UP), 'chest')
for i in range(6):                                                       # blades of the iris
    a = 2 * pi * i / 6; m.add(block((.030, .072, .010), bevel=.004, seg=1, sharp=180).move(0, .062, .036).rot(z=60 * i).aim(GC, AXG, UP).paint(B1).use('bone'), 'chest')
m.add(ball((.042, .042, .026), 20, 10).aim(GC + AXG * .034, AXG).paint(HOT).use(GH), 'fire')

# ---------------------------------------------------------------- head: a low dome under a heavy brow, one round lens
HB = 'head'
HZ = A(0, -.215, 1.565)
t = np.linspace(0, pi / 2, 9)
rows = [(-.115, .150, .130, .150, 0), (-.105, .185, .168, .185, 0), (-.05, .208, .196, .205, 0), (.0, .212, .200, .208, 0)] + [(.150 * sin(x), .212 * cos(x) ** .9 + .001, .200 * cos(x) ** .9 + .001, .208 * cos(x) ** .9 + .001, .02 * sin(x)) for x in t[1:]]
g = hull(rows, None, None, 44, .92, (-.14, .16)); m.add(g.move(*HZ), HB)
LC, LD = HZ + A(0, -.182, -.020), unit(A(0, -1, -.05))
m.add(turned([(0, -.06), (.128, -.06), (.134, .0), (.126, .030), (.108, .040), (.098, .028), (.094, -.004), (0, -.004)], (B0, B2), 'bone', 44, 1).aim(LC, LD, UP), HB)
m.add(ring(.115, .008, 40, 6).aim(LC + LD * .037, LD).paint(SIL).use('metal'), HB)
m.bone('lens', LC, LC + LD * .1, HB)
m.add(turned([(0, .0), (.093, .0), (.093, .010), (.084, .015), (0, .018)], B0, 'bone', 36, 1).aim(LC, LD, UP), HB)
m.add(ring(.070, .0085, 36, 6).aim(LC + LD * .019, LD).paint(AM).use(GO), 'lens')
m.add(ring(.047, .004, 28, 6).aim(LC + LD * .022, LD).paint(DEEP).use('glow:' + DEEP), 'lens')
m.add(ball((.034, .034, .020), 20, 10).aim(LC + LD * .018, LD).paint(HOT).use(GH), 'lens')
m.add(ball((.009, .009, .006), 8, 5).aim(LC + LD * .030 + A(.034, 0, .036), LD).paint('#ffffff').use('glow:#ffffff'), 'lens')
# the brow: a thick lid that overhangs the lens and runs back on both sides
a = np.linspace(-1.75, 1.75, 41); k = np.abs(a) / 1.75; soft_ = np.sqrt(k ** 2 + .004) - .02
P = np.stack([.224 * sin(a), -.212 * cos(a) - .062 * np.maximum(cos(a), 0) ** 6, .080 - .050 * np.maximum(1 - soft_ * 2.9, 0) + .012 * k], 1) + HZ
N = np.stack([sin(a), -cos(a), .75 + 0 * a], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
g = sweep(P, N, .050 * (1 - k ** 5) + .012, .034, 0, 14, 0, True, .7); shade(g, 1.55, 1.70); m.add(g.use('bone'), HB)
P2 = P + N * .032; m.add(sweep(P2[5:-5], N[5:-5], np.full(31, .0065), .006, 0, 6, 0, True, .6).paint(AM).use(GO), HB)
for q in (1, -1):                                                        # ear drums, a short pair of aerials
    o, e = HZ + A(q * .205, .02, -.02), unit(A(q, .02, .10))
    m.add(turned([(0, -.03), (.072, -.03), (.076, .012), (.060, .032), (.034, .036), (.030, .028), (0, .028)], (B1, B2), 'bone', 28, 1).aim(o, e, UP), HB); m.add(ring(.054, .006, 26, 6).aim(o + e * .033, e).paint(STEEL).use('metal'), HB)
    lamp(o + e * .030, e, .020, HB, trim=None)
z = .100; m.add(sweep(np.array([HZ + A(0, -.150 * cos(x) + .02, .02 + .150 * sin(x)) for x in np.linspace(.75, 2.5, 12)]), np.array([A(0, -cos(x), sin(x)) for x in np.linspace(.75, 2.5, 12)]), .030, .014, 0, 12, 0, True, .7).paint(G1).use('bone'), HB)
# the collar: two broad stacked rings round the head, open in front
for i, (R_, z_, h_, y_) in enumerate(((.365, 1.475, .060, -.055), (.300, 1.548, .052, -.085))):
    a = np.linspace(.62 + .1 * i, 2 * pi - .62 - .1 * i, 44); k = np.minimum(1, np.minimum(a - a[0], a[-1] - a) / .22)
    P = np.stack([R_ * 1.06 * sin(a), y_ - R_ * .90 * cos(a), z_ + .020 * (1 - cos(a)) - .03 * (1 - k)], 1); N = np.stack([sin(a), -cos(a), .55 + 0 * a], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
    g = sweep(P, N, h_ * (.35 + .65 * np.sqrt(k)), .034, 0, 14, 0, True, .72); shade(g, z_ - .08, z_ + .10); m.add(g.use('bone'), 'chest')
    P2 = P + N * .032 - A(0, 0, .010); m.add(sweep(P2[4:-4], N[4:-4], np.full(36, .006), .006, 0, 6, 0, True, .6).paint((STEEL, AM)[i]).use(('metal', GO)[i]), 'chest')

# ---------------------------------------------------------------- the arch of the old gate on its back: nine stones of black steel, a keystone with a lamp
AC, AR0, AR1, AY = A(0, 0, 1.215), .600, .775, .335
arcp = lambda a, r, y: A(r * sin(a), y, AC[2] + r * cos(a))
a = np.linspace(-1.98, 1.98, 34)
P = np.array([arcp(x, .69, AY) for x in a]); N = np.array([A(sin(x), 0, cos(x)) for x in a])
g = tube(P, .062, 12, 1, sharp=180).paint(G0).use('bone'); m.add(g, 'chest')
for i in range(-4, 5):
    am, hw = i * .435, .2175 - .016
    r0, r1, y0, y1 = AR0, AR1, AY - .085, AY + .085
    if i == 0:
        hw, r0, r1, y0, y1 = .185, AR0 - .035, AR1 + .050, AY - .115, AY + .100
    sec = loop([(r0, y0), (r1, y0), (r1, y1), (r0, y1)], .060, 6, 24); c_ = sec.mean(0)
    rows = []
    for t_, s_ in ((-1, .80), (-.955, .93), (-.88, 1.0), (-.45, 1.0), (0, 1.0), (.45, 1.0), (.88, 1.0), (.955, .93), (1, .80)):
        w = am + hw * t_ * (1 if i else 1); q_ = c_ + (sec - c_) * s_
        rows.append(np.array([arcp(am + hw * t_ * ((r1 / r) ** .0 if i else (.72 + .42 * (r - r0) / (r1 - r0))), r, y) for r, y in q_]))
    g = rings(rows, True).use('bone'); shade(g, .75, 2.05); m.add(g, 'chest')
    if i:
        for s_ in (-1, 1):                                                # front and back: a thin sunk line of light along the stone, two rivets
            x = np.linspace(am - hw * .62, am + hw * .62, 8); yy = AY + s_ * .087
            m.add(sweep(np.array([arcp(v, .672, yy) for v in x]), np.tile(A(0, s_, 0), (8, 1)), np.full(8, .0095), .006, 0, 6, 0, True, .6).paint(AM).use(GO), 'chest')
            for v in (-.72, .72):
                rivet(arcp(am + hw * v, .738, yy), A(0, s_, 0), .012, 'chest')
        x = np.linspace(am - hw * .8, am + hw * .8, 8)                    # a steel band over the back of each stone
        m.add(sweep(np.array([arcp(v, AR1 + .002, AY) for v in x]), np.array([A(sin(v), 0, cos(v)) for v in x]), np.full(8, .026), .010, 0, 8, 0, True, .7).paint(G1).use('bone'), 'chest')
for s_ in (-1, 1):
    y = AY - .115 if s_ < 0 else AY + .100
    lamp(A(0, y - s_ * -.002, AC[2] + .705), A(0, s_, 0), .044, 'chest', HOT, GH)
    m.add(ring(.072, .007, 28, 6).aim(A(0, y + s_ * .003, AC[2] + .705), A(0, s_, 0)).paint(AM).use(GO), 'chest')
for q, n in SIDES:
    e = arcp(q * 1.98, .69, AY); d = unit(arcp(q * 1.98, .69, AY) - arcp(q * 1.94, .69, AY))                                  # feet of the arch
    m.add(turned([(0, -.05), (.082, -.05), (.090, -.01), (.082, .035), (.050, .060), (0, .064)], (B2, B1), 'bone', 28, 1).aim(e, d, FRONT), 'chest'); m.add(ring(.086, .008, 28, 6).aim(e + d * -.012, d).paint(STEEL).use('metal'), 'chest')
    for an, z_ in ((1.05, 1.38), (1.66, 1.13)):                             # struts to the back
        P = np.array([A(q * .27, .24, z_), arcp(q * an, .60, AY)]); m.add(tube(np.array([P[0], P[0] * .5 + P[1] * .5 + A(0, .02, 0), P[1]]), .036, 12, 3, sharp=180).paint(G1).use('bone'), 'chest')
        m.add(ring(.040, .010, 16, 6).aim(P[0] * .35 + P[1] * .65 + A(0, .018, 0), unit(P[1] - P[0])).paint(STEEL).use('metal'), 'chest')
    # a turning beacon on each shoulder of the arch
    d = A(sin(q * .87), 0, cos(q * .87)); o = arcp(q * .87, AR1 + .010, AY)
    m.add(turned([(0, -.02), (.056, -.02), (.060, .010), (.046, .024), (0, .026)], (G1, SIL), 'metal', 24, 1).aim(o, d, FRONT), 'chest')
    m.add(turned([(0, .02), (.036, .02), (.038, .050), (.030, .072), (.014, .084), (0, .086)], AM, GO, 20, 2).aim(o, d, FRONT), 'chest')
    m.bone('beacon' + n, o, o + d * .1, 'chest')
    a_ = np.linspace(-1.1, 1.1, 9); v = np.vstack([np.stack([r_ * cos(a_), r_ * sin(a_), np.full(9, z_)], 1) for r_, z_ in ((.046, .024), (.047, .055), (.038, .082), (.016, .096))])
    g = Geo(np.vstack([v, v * [.93, .93, .99]]), [f_ for i in range(3) for j in range(8) for f_ in ((i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9), (36 + i * 9 + j, 36 + i * 9 + j + 9, 36 + i * 9 + j + 10, 36 + i * 9 + j + 1))], mat='bone', sharp=180).paint(B1)
    m.add(g.aim(o, d, FRONT), 'beacon' + n)
# back pack between the struts: a round pump with two bottles
o, e = on_chest(pi, 1.27, .0); e = unit(e * [0, 1, .2])
m.add(turned([(0, -.03), (.135, -.03), (.142, .030), (.128, .062), (.096, .072), (.088, .060), (0, .060)], (B0, B2), 'bone', 40, 1).aim(o, e, UP), 'chest'); m.add(ring(.112, .008, 36, 6).aim(o + e * .070, e).paint(STEEL).use('metal'), 'chest')
m.add(ring(.066, .009, 30, 6).aim(o + e * .062, e).paint(AM).use(GO), 'chest'); m.add(ball((.040, .040, .024), 18, 9).aim(o + e * .060, e).paint(SIL).use('metal'), 'chest')
for q in (1, -1):
    x = q * .165; m.add(turned([(0, 0), (.040, 0), (.052, .02), (.052, .19), (.040, .225), (.018, .235), (.018, .26), (0, .26)], (G0, G2), 'bone', 20, 1).move(x, .345, .985), 'chest')
    for z_ in (1.03, 1.15):
        m.add(ring(.053, .007, 20, 6).move(x, .345, z_).paint(STEEL).use('metal'), 'chest')

# ---------------------------------------------------------------- shoulders: three shells one on the other
for q, n in SIDES:
    S = m.P['shoulder'] * [q, 1, 1]
    pad = m.bone('pad' + n, S, S + A(q * .2, 0, 0), 'chest')
    m.add(ball((.150,) * 3, 24, 14).move(*(S + A(q * .06, 0, 0))).paint(G0).use('bone'), 'upper' + n)
    for k_, (R_, dx, dz, tl) in enumerate(((.262, .115, .020, .42), (.236, .165, -.070, .78), (.205, .190, -.155, 1.0))):
        e = unit(A(q * tl, -.04, 1 - .45 * tl)); o = S + A(q * dx, -.005, dz)
        v = np.linspace(0, 1.32, 10); T_ = .016
        pf = [(R_ * sin(x), R_ * .74 * cos(x)) for x in v]; s1, c1 = sin(1.32), cos(1.32)
        pf += [((R_ + .008) * s1, R_ * .74 * c1 - .012), ((R_ - .002) * s1, R_ * .74 * c1 - .026), ((R_ - .02) * s1, R_ * .74 * c1 - .020)] + [((R_ - .024) * sin(x), (R_ - .024) * .74 * cos(x)) for x in v[::-3]]
        g = lathe(pf, 40, 1, 180).use('bone'); g.col[:, :3] = black(np.clip(g.v[:, 2] / (R_ * .74), 0, 1))
        bn = pad if k_ < 2 else 'upper' + n
        m.add(g.aim(o, e, FRONT), bn)
        m.add(ring((R_ + .006) * s1, .0085, 44, 6).aim(o + e * (R_ * .74 * c1 - .014), e).paint(STEEL).use('metal'), bn)
        if k_ == 0:                                                       # the uppermost carries a round boss with light and three warning bars
            f_ = unit(np.cross(A(0, 1, 0), e)); so = lambda x, y, of=0.0: o + (e * .74 * cos(x) + (A(0, -1, 0) * cos(y) + f_ * sin(y)) * sin(x)) * (R_ + of)
            m.add(turned([(0, -.02), (.084, -.02), (.088, .004), (.074, .020), (.052, .024), (.046, .016), (0, .016)], (B1, B2), 'bone', 30, 1).aim(o + e * R_ * .735, e, FRONT), bn); m.add(ring(.066, .006, 28, 6).aim(o + e * (R_ * .735 + .022), e).paint(STEEL).use('metal'), bn)
            lamp(o + e * (R_ * .735 + .014), e, .036, bn, trim=None)
            for y0 in (0, pi):
                for j in (-1, 0, 1):
                    P = np.array([so(x, y0 + j * .30 / max(sin(x), .5), .002) for x in np.linspace(.62, 1.02, 7)]); N = np.array([unit(p - o) for p in P])
                    m.add(sweep(P, N, np.full(7, .0125), .006, 0, 6, 0, True, .6).paint(AM).use(GO), bn)

# ---------------------------------------------------------------- arms and legs, with working pistons
LINK = []


def piston(name, ba, a, bb, b, r=.020):
    """A cylinder that hangs on bone ba at a and a rod that comes from b on bone bb; they always point at each other."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); L = np.linalg.norm(b - a)
    m.bone(name + 'a', a, a + d * .1, 'root'); m.bone(name + 'b', b, b - d * .1, 'root')
    ref = unit(np.cross(d, A(1, 0, .3)))
    m.add(turned([(0, -r * 1.3), (r * .9, -r * 1.2), (r * 1.3, 0), (r * 1.3, L * .50), (r * 1.55, L * .52), (r * 1.55, L * .57), (r * .9, L * .59), (0, L * .59)], (B2, G1), 'bone', 16, 1).aim(a, d, ref), name + 'a')
    m.add(tube(np.array([b, b - d * L * .72]), r * .72, 12, 1, sharp=180).paint(SIL).use('metal'), name + 'b')
    m.add(ball((r * 1.35,) * 3, 12, 8).move(*b).paint(STEEL).use('metal'), name + 'b')
    LINK.append((name, ba, a, bb, b, d))


for q, n in SIDES:
    J = {k: m.P[k] * [q, 1, 1] for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle', 'toe')}
    f_ = barrel(J['shoulder'], J['elbow'], [(.30, .085), (.36, .115), (.60, .122), (.84, .108), (.90, .090)], 'upper' + n)
    ed = unit(np.cross(J['elbow'] - J['shoulder'], J['wrist'] - J['elbow'])); fd = unit(J['wrist'] - J['elbow'])
    m.add(ball((.110,) * 3, 22, 12).move(*J['elbow']).paint(G1).use('bone'), 'fore' + n)
    for s_ in (1, -1):
        m.add(turned([(0, .06), (.082, .06), (.086, .096), (.066, .112), (.040, .116), (.036, .108), (0, .108)], (B1, B2), 'bone', 28, 1).aim(J['elbow'], ed * s_, fd), 'fore' + n); m.add(ring(.058, .006, 24, 6).aim(J['elbow'] + ed * s_ * .113, ed).paint(STEEL).use('metal'), 'fore' + n)
        lamp(J['elbow'] + ed * s_ * .108, ed * s_, .022, 'fore' + n, trim=None)
    back_ = -unit(np.cross(ed, fd))
    f_ = barrel(J['elbow'], J['wrist'], [(.16, .090), (.21, .122), (.50, .142), (.86, .124), (.95, .100)], 'fore' + n, front=back_)
    for s0 in (0, pi):                                                     # an inlaid grey plate and a line of light on two sides
        P = np.array([f_(k, s0, .002)[0] for k in np.linspace(.28, .84, 10)]); N = np.tile(f_(.5, s0)[1], (10, 1))
        m.add(sweep(P, N, .052 * np.interp(np.linspace(0, 1, 10), [0, .2, .8, 1], [.55, 1, 1, .6]), .012, 0, 10, 0, True, .7).paint(G1).use('bone'), 'fore' + n); m.add(sweep(P[2:-2] + N[0] * .012, N[2:-2], np.full(6, .0085), .006, 0, 6, 0, True, .6).paint(AM).use(GO), 'fore' + n)
    g_, ax, pn = m.grip[q]; hd = fd; kd = unit(-pn - hd * (-pn @ hd)); c0 = J['wrist'] + hd * .085
    m.add(block((.120, .055, .125), bevel=.020, seg=3, sharp=180).aim(c0 + kd * .046 - hd * .010, hd, kd).grad(B1, B2).use('bone'), 'hand' + n)
    for i in range(4):                                                     # knuckles
        m.add(ball((.021, .021, .021), 9, 6).move(*(c0 + hd * .058 + kd * .044 + unit(np.cross(hd, kd)) * (i - 1.5) * .034)).paint(STEEL).use('metal'), 'hand' + n)
    # legs
    m.add(ball((.150,) * 3, 24, 14).move(*(J['thigh'] + A(q * .03, 0, .01))).paint(G0).use('bone'), 'thigh' + n)
    f_ = barrel(J['thigh'], J['knee'], [(.12, .125), (.18, .165), (.45, .180), (.80, .150), (.88, .125)], 'thigh' + n)
    P = np.array([f_(k, .0, .002)[0] for k in np.linspace(.24, .78, 10)]); N = np.tile(f_(.5, .0)[1], (10, 1))
    g = sweep(P, N, .075 * np.interp(np.linspace(0, 1, 10), [0, .2, .8, 1], [.6, 1, .9, .55]), .016, 0, 12, 0, True, .7); g.paint(G1); m.add(g.use('bone'), 'thigh' + n)
    for i in (-1, 0, 1):
        x = 4.5 + 1.7 * i; p_ = f_(.24 + .54 * x / 9, 0, .019)[0]; m.add(sweep(np.array([p_ + A(s_ * .042, 0, 0) for s_ in np.linspace(-1, 1, 5)]), N[:5], np.full(5, .0085), .006, 0, 6, 0, True, .6).paint(AM).use(GO), 'thigh' + n)
    m.add(ball((.092,) * 3, 20, 12).move(*(J['ankle'] + UP * .055)).paint(G1).use('bone'), 'foot' + n); m.add(ball((.112,) * 3, 22, 12).move(*J['knee']).paint(G1).use('bone'), 'shin' + n)
    kf = unit(A(q * .10, -1, .10))
    m.add(turned([(0, .0), (.118, .0), (.128, .070), (.112, .108), (.078, .124), (.070, .114), (0, .114)], (B0, B2), 'bone', 36, 1).aim(J['knee'], kf, UP), 'shin' + n); m.add(ring(.096, .009, 32, 6).aim(J['knee'] + kf * .118, kf).paint(STEEL).use('metal'), 'shin' + n)
    m.add(ring(.052, .008, 26, 6).aim(J['knee'] + kf * .117, kf).paint(AM).use(GO), 'shin' + n); m.add(ball((.030, .030, .018), 14, 8).aim(J['knee'] + kf * .114, kf).paint(SIL).use('metal'), 'shin' + n)
    f_ = barrel(J['knee'], J['ankle'], [(.16, .120), (.24, .152), (.46, .168), (.70, .178), (.78, .176), (.82, .150)], 'shin' + n)
    for s0 in (-.62, .62):                                                 # two ribs beside the shin and lines of light
        P = np.array([f_(k, s0, .002)[0] for k in np.linspace(.32, .74, 10)]); N = np.array([f_(k, s0)[1] for k in np.linspace(.32, .74, 10)])
        m.add(sweep(P, N, .026 * np.interp(np.linspace(0, 1, 10), [0, .2, .8, 1], [.6, 1, 1, .7]), .014, 0, 10, 0, True, .7).paint(G1).use('bone'), 'shin' + n)
    P = np.array([f_(k, 0, .001)[0] for k in np.linspace(.46, .73, 7)]); N = np.array([f_(k, 0)[1] for k in np.linspace(.46, .73, 7)])
    m.add(sweep(P, N, np.full(7, .011), .006, 0, 6, 0, True, .6).paint(AM).use(GO), 'shin' + n)
    for s0 in (pi,):
        P = np.array([f_(k, s0, .001)[0] for k in np.linspace(.36, .72, 7)]); N = np.array([f_(k, s0)[1] for k in np.linspace(.36, .72, 7)]); m.add(sweep(P, N, np.full(7, .011), .006, 0, 6, 0, True, .6).paint(AM).use(GO), 'shin' + n)
    # the foot: a round base with three broad toes and a heel
    an, tw = J['ankle'], unit((J['toe'] - J['ankle']) * [1, 1, 0]); sd = np.cross(UP, tw); c0 = an * [1, 1, 0]
    m.add(turned([(0, .012), (.150, .012), (.176, .030), (.176, .062), (.150, .092), (.100, .108), (0, .110)], (B0, B2), 'bone', 34, 1).move(*c0), 'foot' + n); m.add(ring(.170, .009, 34, 6).move(*(c0 + UP * .070)).paint(STEEL).use('metal'), 'foot' + n)
    for ang, L_, W_ in ((-.52, .285, .058), (0, .315, .066), (.52, .285, .058), (pi, .245, .066)):
        d = tw * cos(ang) + sd * sin(ang); t_ = np.linspace(0, 1, 11)
        P = np.array([c0 + d * (.08 + (L_ - .08) * k) + UP * (.012 + .048 * (1 - k ** 2.4)) for k in t_]); Nn = np.array([unit(UP + d * .9 * k ** 3) for k in t_])
        g = sweep(P, Nn, W_ * np.interp(t_, [0, .3, .8, 1], [.8, 1, .95, .62]), .042 * np.interp(t_, [0, .7, 1], [1, .9, .45]), 0, 12, 0, True, .72); shade(g, 0, .13); m.add(g.use('bone'), 'foot' + n)
        p_ = P[8] + Nn[8] * .036; m.add(sweep(np.array([p_ + np.cross(UP, d) * W_ * s_ for s_ in np.linspace(-.55, .55, 5)]), np.tile(Nn[8], (5, 1)), np.full(5, .008), .006, 0, 6, 0, True, .6).paint(AM if ang != pi else STEEL).use(GO if ang != pi else 'metal'), 'foot' + n)
    td, sd_ = unit(J['knee'] - J['thigh']), unit(J['ankle'] - J['knee'])
    for i, x in enumerate((-.062, .062)):
        piston(f'pl{i}{"LR"[q < 0]}', 'thigh' + n, J['thigh'] + td * .06 + A(x, .185, 0), 'shin' + n, J['ankle'] + A(x, .150, .075), .021)
    bk = back_
    piston(f'pa{"LR"[q < 0]}', 'upper' + n, J['shoulder'] + unit(J['elbow'] - J['shoulder']) * .30 + bk * .135, 'fore' + n, J['elbow'] + fd * .27 + bk * .160, .018)
    # hip plates: two in a pile over each thigh
    for i, (aa, L_, W_, dz) in enumerate(((.62, .235, .25, .0), (1.45, .25, .27, .0), (2.45, .235, .25, .0))):
        r_ = A(q * sin(aa), -cos(aa), 0); o = A(q * .285 * sin(aa), -.23 * cos(aa) if cos(aa) > 0 else -.25 * cos(aa), .765)
        b = f'tas{i}{"LR"[q < 0]}0'; m.bone(b, o, o - UP * L_ * .5 + r_ * .05, 'hips'); m.bone(b + 'b', o - UP * L_ * .5 + r_ * .05, o - UP * L_ + r_ * .08, b); m._sk.append((b[:-1], [(q * aa) % (2 * pi)], 14))
        g = petal(o, -UP + r_ * .42, r_, L_, W_, 6, (np.array([0, .08, .25, .45, .62, .76, .87, .95, 1.0]), np.array([.84, .92, .98, 1.0, 1.0, .97, .88, .70, .40])), .030, -.26, 18, 6)
        m.add(tone(g, [(0, B0), (.5, B1), (1, B2)], G0, STEEL, .08).use('bone'), b)
        d_ = unit(-UP + r_ * .42); nn = unit(r_ + UP * .42); s_ = np.cross(d_, nn)
        for j in (-1, 1):
            m.add(sweep(np.array([o + d_ * L_ * k + nn * .026 + s_ * j * W_ * .22 for k in np.linspace(.35, .72, 5)]), np.tile(nn, (5, 1)), np.full(5, .008), .006, 0, 6, 0, True, .6).paint(AM).use(GO), b)
# the seal of the gate on the belt
o = A(0, -.262, .700)
m.add(turned([(0, -.03), (.078, -.03), (.086, .006), (.070, .026), (.050, .030), (.044, .020), (0, .020)], (B1, B2), 'bone', 32, 1).aim(o, FRONT, UP), 'hips'); m.add(ring(.062, .006, 28, 6).aim(o + FRONT * .029, FRONT).paint(STEEL).use('metal'), 'hips')
m.add(turned([(0, .02), (.013, .02), (.013, .027), (0, .028)], AM, GO, 14, 1).aim(o + UP * .010, FRONT, UP), 'hips'); m.add(block((.012, .008, .034), bevel=.003, seg=1).move(*(o + FRONT * .023 - UP * .012)).paint(AM).use(GO), 'hips')      # a keyhole

# ---------------------------------------------------------------- how it stands
def crouch(deep=.13, lean=10, at=(0, 0), turn=0, wide=1.0, lead=0.0, head=0, look=0, up=0.0):
    """Low on both legs, feet broad; at = a shift of the body, lead = how far the left foot stands in front."""
    p = {'hips': dict(rot=(lean * .4, 0, turn), loc=(at[0], at[1], up - deep)), 'spine': (lean * .3, 0, 0), 'chest': (lean * .3, 0, 0), 'neck': (0, 0, 0), 'head': (-lean * .7 + look, 0, head), 'shout': dict(scale=.001)}
    z = m.P['ankle'][2]
    for q, n in SIDES:
        m.place(p, 'leg' + n, (q * .43 * wide , .06 - q * lead, z + up), (q * .75, -1, .1), q * 14)
    return p


def gate(p, fL, fR=None, L=(.36, -.70, 1.02), R=None, tilt=0.0, poles=None):
    """Both doors: opening angle (0 = shut, 90 = edge-on, inner edge forward) and place of the grip; tilt = tops lean back."""
    fR = fL if fR is None else fR; R = L if R is None else R
    for q, f, a_ in ((1, fL, L), (-1, fR, R)):
        x = math.radians(f); t_ = math.radians(tilt); N = A(q * sin(x), -cos(x), 0); up = unit(UP * cos(t_) - N * sin(t_))
        m.hold(p, q, A(a_[0] * q, a_[1], a_[2]), up, A(-q * cos(x), -sin(x), 0), (q * 1, .35, -.45) if poles is None else (q * poles[0], poles[1], poles[2]))
    return p


def links(p):
    """The pistons of a still pose."""
    for name, ba, a, bb, b, d in LINK:
        pa, pb = m._D(p, ba) @ Vector(a), m._D(p, bb) @ Vector(b); W = Vector(d).rotation_difference((pb - pa).normalized())
        p[name + 'a'] = dict(rot=deg(W), loc=tuple(pa - Vector(a))); p[name + 'b'] = dict(rot=deg(W), loc=tuple(pb - Vector(b)))
    return p


READY = gate(crouch(.13, 10, lead=.06), 56, 27, (.84, -.30, .99), (.68, -.60, 1.00), 2)
m.stance(links(dict(READY)))
m._dress()
def lighten(g, k):
    """Fewer triangles for a garment; every new point takes the weights of the nearest old one."""
    if g.w[0] != 'map' or sum(len(q) - 2 for q in g.f) < 420:
        return
    v0, w0 = g.v.copy(), g.w[1]
    g.decimate(int(sum(len(q) - 2 for q in g.f) * k))
    kd = KDTree(len(v0))
    for i, p in enumerate(v0):
        kd.insert(p, i)
    kd.balance()
    near = [kd.find(p)[1] for p in g.v]
    g.w = ('map', {b: np.broadcast_to(v, len(v0))[near] for b, v in w0.items()}, 0)



for g in m.parts:
    c_ = sum(len(q) - 2 for q in g.f)
    if g.mat == 'skin' and g.w[0] == 'map':
        lighten(g, .22)
    elif g.w[0] != 'map' and g.w[1] not in (['hand.L'], ['hand.R']) and g.mat in ('bone', 'metal') and c_ > 300:      # the doors stay as they are: thinning scratches them
        g.decimate(int(c_ * (.80 if g.w[1][0].split('.')[0] in ('upper', 'fore', 'thigh', 'shin') else .62 if c_ > 900 else .75)))

# ---------------------------------------------------------------- effects: flat light of 'fx', chips of steel
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float); return m.bone(n, p, p + unit(d) * L, 'root')


def sheet(o, p, c, al=1.0, x=A(1, 0, 0), z=UP):
    """A flat shape of light: outline [(x, z)] round its middle."""
    o = np.asarray(o, float); v = np.vstack([[o.mean(0)], o]); k = len(o)
    return fxg(Geo(np.asarray(p, float) + np.outer(v[:, 0], x) + np.outer(v[:, 1], z), [(0, 1 + i, 1 + (i + 1) % k) for i in range(k)], sharp=180), c, al)


def portal(W, H, y, z0, w, c0, c1, al=1.0, fade=.10):
    """The outline of a gate in light: hard towards the opening, soft towards the outside."""
    k = np.linspace(-pi / 2, pi / 2, 21); o = np.vstack([[(-W, 0)], np.stack([W * sin(k), H - W + W * cos(k)], 1), [(W, 0)]]); c = A(0, (H - W) * .9)
    N = np.vstack([[(-1, 0)], np.stack([sin(k), cos(k)], 1), [(1, 0)]]); n_ = len(o)
    lay = [o, o + N * w, o + N * (w + fade)]; v = np.vstack([np.stack([q[:, 0], np.full(n_, y), z0 + q[:, 1]], 1) for q in lay])
    col = np.vstack([np.tile([*rgb(c0), al], (n_, 1)), np.tile([*rgb(c1), al * .9], (n_, 1)), np.tile([*rgb(c1), 0], (n_, 1))])
    return Geo(v, [(r * n_ + i, r * n_ + i + 1, (r + 1) * n_ + i + 1, (r + 1) * n_ + i) for r in (0, 1) for i in range(n_ - 1)], col, 'fx', 180)


RAIL = gate(crouch(.20, 12, (0, -.06), wide=1.08, lead=.10), 90, 90, (.44, -.62, 1.02), tilt=0)
MZ = A(*(m._D(RAIL, 'chest') @ Vector(GC + AXG * .30))) * [0, 1, 1]
END = A(0, -6.2, 1.25); SD = unit(END - MZ); SL = np.linalg.norm(END - MZ); FIRE, HIT, ATT = 45, 50, 93
for i in range(3):                                                       # the charge: rings that close on the muzzle
    n = fxb(f'fx_ch{i}', MZ, FRONT); m.add(disc_ring(.46, .10, 44, '#ffffff', AM, 1, 0).aim(MZ, FRONT, UP), n)
IN_ = []
for i, d in enumerate(fib(12, .3)):
    d = unit(d * [1, .5, 1] + A(0, -.9, 0)); n = fxb(f'fx_in{i}', MZ, d); s_ = unit(np.cross(d, A(.2, -.3, 1)))
    m.add(fxg(Geo(np.array([MZ + d * .0, MZ + d * .10 + s_ * .022, MZ + d * .36, MZ + d * .10 - s_ * .022]), [(0, 1, 2, 3)], sharp=180), (HOT, AM)[i % 2]), n); IN_.append((n, d))
fxb('fx_seed', MZ, FRONT); m.add(fxg(ball(.17, 12, 8).move(*MZ), AM, .75), 'fx_seed'); m.add(fxg(ball(.11, 14, 8).move(*MZ), '#ffffff'), 'fx_seed')
GATES = []
for i, y in enumerate((-1.75, -2.85, -4.05, -5.30)):                     # gates of light in a row; the shot runs through all of them
    W_ = .46 + .10 * i; H_ = 1.45 + .20 * i; n = fxb(f'fx_gate{i}', A(0, y, .02)); GATES.append((n, y)); m.add(portal(W_, H_, y, .02, .045 + .008 * i, '#ffffff', AM, 1, .13), n)
fxb('fx_shot', MZ, SD)                                                   # the shot: a heavy round slug with two collars
m.add(fxg(lathe([(0, -.95), (.10, -.55), (.24, -.12), (.29, .10), (.24, .28), (.12, .37), (0, .39)], 20, 2, 180).aim(MZ, SD, UP), AM, .80), 'fx_shot')
m.add(fxg(lathe([(0, -.60), (.08, -.30), (.17, .02), (.19, .12), (.14, .25), (0, .31)], 18, 2, 180).aim(MZ + A(0, 0, .0), SD, UP), '#ffffff'), 'fx_shot')
for z in (-.10, -.42):
    m.add(disc_ring(.36 + (z < -.2) * .10, .12, 36, '#ffffff', DEEP, .9, 0).aim(MZ + SD * z, SD, UP), 'fx_shot')
fxb('fx_beam', MZ, SD, 1.0)                                              # its wake
for R_, c, al in ((.20, AM, .55), (.09, '#ffffff', .95)):
    t = np.linspace(0, 1, 7); a = np.linspace(0, 2 * pi, 16, endpoint=False); ex, ez = A(1, 0, 0), np.cross(A(1, 0, 0), SD)
    v = np.vstack([MZ + SD * SL * x + (np.outer(cos(a), ex) + np.outer(sin(a), ez)) * R_ * (.6 + .4 * x) for x in t]); col = np.column_stack([np.tile(rgb(c), (7 * 16, 1)), np.repeat(al * np.interp(t, [0, .1, 1], [.2, .8, 1]), 16)])
    m.add(Geo(v, [(i * 16 + j, i * 16 + (j + 1) % 16, (i + 1) * 16 + (j + 1) % 16, (i + 1) * 16 + j) for i in range(6) for j in range(16)], col, 'fx', 180), 'fx_beam')
fxb('fx_flash', MZ, FRONT); m.add(star(1.0, 8, .20, '#ffffff', AM).aim(MZ, unit(A(0, -.8, .6)), UP), 'fx_flash'); fxb('fx_puff', MZ, FRONT); m.add(disc_ring(.66, .16, 44, '#ffffff', AM, 1, 0).aim(MZ, FRONT, UP), 'fx_puff')
up_ = unit(A(0, -.65, .76))
fxb('fx_star', END); m.add(star(2.2, 8, .13, '#ffffff', AM).aim(END, up_, UP), 'fx_star'); m.add(star(1.4, 4, .18, '#ffffff', '#ffd27a').aim(END + A(0, .05, .05), up_, UP), 'fx_star')
for i in range(2):
    n = fxb(f'fx_hit{i}', END); m.add(disc_ring((1.05, 1.55)[i], (.26, .12)[i], 56, '#ffffff', (AM, DEEP)[i], 1, 0).aim(END, up_, UP), n)
g0 = END * [1, 1, 0] + A(0, 0, .04); fxb('fx_floor', g0); m.add(disc_ring(1.5, .34, 56, '#ffffff', AM, .95, 0).move(*g0), 'fx_floor')
CHIP = []
for i in range(10):
    d = unit(A(cos(2.4 * i), -.2 + .6 * sin(2.4 * i), .35 + .9 * ((i * 7) % 5) / 5)); n = fxb(f'fx_chip{i}', END); r = (.10, .07, .085)[i % 3]
    m.add(block((r * 1.5, r, r * 1.2), bevel=r * .28, seg=2, sharp=180).move(*END).paint((G2, AM, G1)[i % 3]).use(('bone', GO, 'bone')[i % 3]), n); CHIP.append((n, d))
FT = [A(q * .43, .06 - q * .10, .035) for q, _ in SIDES]
for i, p in enumerate(FT):                                               # the feet dig in
    n = fxb(f'fx_dig{i}', p); m.add(disc_ring(.34, .13, 32, '#ffffff', AM, .9, 0).move(*p), n)
# defend: a lock of light, the wall that grows on both sides of the gate, the ring of the slam
LP = A(0, Yc - Rc - .26, WZ + .02); fxb('fx_lock', LP, FRONT); fxb('fx_shack', LP + UP * .08, UP)
k = np.linspace(-pi / 2, pi / 2, 15)
for r0, r1, c, y in ((.110, .190, AM, .004), (.142, .158, '#ffffff', 0)):   # the shackle
    o = np.vstack([[(-r1, -.12)], np.stack([r1 * sin(k), r1 * cos(k)], 1), [(r1, -.12)]]); i_ = np.vstack([[(-r0, -.12)], np.stack([r0 * sin(k), r0 * cos(k)], 1), [(r0, -.12)]])
    v = np.vstack([np.stack([w[:, 0], np.full(17, y), w[:, 1]], 1) for w in (o, i_)]) + LP + UP * .225; m.add(fxg(Geo(v, [(i, i + 1, 18 + i, 17 + i) for i in range(16)], sharp=180), c), 'fx_shack')
bx = lambda w, h, r: loop([(-w, -h), (w, -h), (w, h), (-w, h)], r, 6, 36)
frame_ = lambda w, h, r, t, y, c, al: (lambda o, i_: fxg(Geo(np.vstack([np.stack([k_[:, 0], np.full(36, y), k_[:, 1]], 1) for k_ in (o, i_)]) + LP - UP * .10, [(i, (i + 1) % 36, 36 + (i + 1) % 36, 36 + i) for i in range(36)], sharp=180), c, al))(bx(w, h, r), bx(w - t, h - t, r - t))
m.add(sheet(bx(.300, .235, .09), LP - UP * .10, '#a84a00', .72), 'fx_lock'); m.add(frame_(.300, .235, .09, .042, -.004, AM, 1), 'fx_lock'); m.add(frame_(.272, .207, .07, .012, -.008, '#ffffff', 1), 'fx_lock')
m.add(disc_ring(.125, .030, 32, HOT, AM, 1, .6).aim(LP - UP * .10 + A(0, -.008, 0), FRONT, UP), 'fx_lock')
a = np.linspace(-.42, pi + .42, 14); key = np.vstack([np.stack([.046 * cos(a), .030 + .046 * sin(a)], 1), [(-.026, -.080), (.026, -.080)]])
m.add(sheet(key, LP - UP * .10 + A(0, -.012, 0), '#ffffff'), 'fx_lock')
for q, n in SIDES:
    b = fxb('fx_wing' + n, D(q, .86, 0, 0), UP); us = np.linspace(.86, 2.05, 13); zs = np.linspace(.04, 1.75, 5)
    f_ = lambda u: 1 - (u - .86) / 1.19
    v = np.vstack([D(q, us, .04 + (z - .04) * (.55 + .45 * f_(us)), 0) for z in zs]); al = np.concatenate([(.42 * f_(us) ** .8) * x for x in (1.0, .62, .42, .42, .62)])
    m.add(Geo(v, [(i * 13 + j, i * 13 + j + 1, (i + 1) * 13 + j + 1, (i + 1) * 13 + j) for i in range(4) for j in range(12)], np.column_stack([np.tile(rgb(AM), (65, 1)), al]), 'fx', 180), b)
    for z, w in ((.04, .030), (.62, .014), (1.18, .014), (1.75, .036)):    # bright courses
        z_ = .04 + (z - .04) * (.55 + .45 * f_(us)); v = np.vstack([D(q, us, z_ - w, .01), D(q, us, z_ + w, .01)]); m.add(Geo(v, [(j, j + 1, 14 + j, 13 + j) for j in range(12)], np.column_stack([np.tile(rgb('#ffdf9e'), (26, 1)), np.tile(f_(us) ** .6, 2)]), 'fx', 180), b)
    for u in (.90, 1.22, 1.54):
        h = .04 + 1.71 * (.55 + .45 * f_(u)); v = np.array([D(q, u - .014, .04, .012), D(q, u + .014, .04, .012), D(q, u + .014, h, .012), D(q, u - .014, h, .012)]); m.add(Geo(v, [(0, 1, 2, 3)], np.column_stack([np.tile(rgb('#ffdf9e'), (4, 1)), np.full(4, .85 * f_(u))]), 'fx', 180), b)
SP = A(0, Yc - Rc - .09, 1.0); fxb('fx_slam', SP); m.add(portal(.86, 1.98, SP[1], .02, .05, '#ffffff', AM, 1, .20), 'fx_slam')
fxb('fx_wave', A(0, 0, .04)); m.add(disc_ring(1.45, .30, 64, '#ffffff', AM, .95, 0).move(0, -.1, .04), 'fx_wave')
fxb('fx_ping', SP + UP * .5); m.add(star(1.0, 8, .15, '#ffffff', AM).aim(SP + UP * .5 - FRONT * -.10, unit(A(0, -.8, .6)), UP), 'fx_ping')
v = np.array([(-.10, 0), (-.012, 0), (.012, 0), (.10, 0)]); fxb('fx_seam', A(0, SP[1] + .10, 0))     # the light that breaks through the seam (summon)
P = np.array([[x, SP[1] + .10, z] for z in (.10, 1.90) for x in v[:, 0]]); m.add(Geo(P, [(i, i + 1, 5 + i, 4 + i) for i in range(3)], np.array([[*rgb(AM), 0], [1, 1, 1, 1], [1, 1, 1, 1], [*rgb(AM), 0]] * 2), 'fx', 180), 'fx_seam')
fxb('fx_mark', A(0, -.1, .03)); m.add(disc_ring(.95, .06, 64, '#ffffff', AM, 1, .3).move(0, -.1, .03), 'fx_mark')


# ---------------------------------------------------------------- everything that turns, slides or pushes by itself
pnL = m.grip[1][2]


def live(wheel=lambda f: 0.0, bolt=lambda f: 0.0, turn=lambda f: 0.0):
    """wheel: its angle; bolt: 0 drawn .. 1 across the seam; turn: angle of the beacons (all radians)."""
    def run(a, f):
        for n in ('.L', '.R'):
            a.turn('pad' + n, a.d('chest').to_quaternion().slerp(a.d('upper' + n).to_quaternion(), .28))
            a.turn('beacon' + n, a.d('chest').to_quaternion() @ Quaternion(Vector(unit(A(sin(.87 if n == '.L' else -.87), 0, cos(.87)))), turn(f)))
        a.turn('wheel', a.d('hand.L').to_quaternion() @ Quaternion(Vector(wd), wheel(f)))
        for b, h in BOLT.items():
            a.put(b, a.at('hand.L', h + pnL * .185 * bolt(f)), a.d('hand.L').to_quaternion())
        for name, ba, p, bb, r, d in LINK:
            p0, p1 = Vector(a.at(ba, p)), Vector(a.at(bb, r)); W = Vector(d).rotation_difference((p1 - p0).normalized())
            a.put(name + 'a', p0, W); a.put(name + 'b', p1, W)
    return run


step_ = lambda f, *k: float(pchip([x[0] for x in k], [x[1] for x in k], np.array([float(np.clip(f, k[0][0], k[-1][0]))]))[0])
eye_ = lambda K, *k: show(K, 'lens', *[(f, (v, 1, v)) for f, v in k])
runs = lambda K, *k: [show(K, b, *[(f + 2 * i, 1, tuple(AXG * (.030, .060, .095)[i] * v)) for f, v in k]) for i, b in enumerate(GUN)]

BREATH = gate(crouch(.158, 11, lead=.06, look=2), 59, 31, (.855, -.31, .97), (.69, -.61, .98), 2)
K = {}
eye_(K, (0, 1), (38, 1), (45, .86), (52, 1), (90, 1)); show(K, 'lens', (0, 1), (38, 1), (45, .86), (52, 1), (90, 1))
runs(K, (0, 0), (43, .35), (86, 0))
m.play('idle', 90, {0: READY, 45: BREATH}, K, live(turn=lambda f: 4 * pi * f / 90), loop=True, step=3)

SHUT = gate(crouch(.22, 14, (0, .05), wide=1.05, lead=.10), 3, 3, (.40, -.66, .99))
CHARGE = gate(crouch(.225, 12, (0, -.03), wide=1.08, lead=.10), 90, 90, (.44, -.60, 1.01))
KICK = gate(crouch(.15, -3, (0, .34), wide=1.08, lead=.10, look=-6), 112, 112, (.66, -.30, 1.10), tilt=8)
SETTLE = gate(crouch(.20, 6, (0, .24), wide=1.08, lead=.10), 100, 100, (.60, -.38, 1.03), tilt=3)
K = {}
show(K, 'lens', (0, 1), (10, .7), (22, 1), (FIRE - 2, 1.22), (FIRE + 2, .75), (60, 1), (ATT, 1))
runs(K, (18, 0), (25, 1), (FIRE - 1, 1.1), (FIRE + 1, -.7), (56, -.5), (72, 0))
show(K, 'fire', (20, 1), (FIRE - 2, 2.1), (FIRE + 2, .5), (70, 1))
for i in range(3):
    f = 22 + 6 * i
    show(K, f'fx_ch{i}', (f, .3, (0, -1.5, 0)), (f + 3, 1.7, (0, -1.25, 0)), (f + 10, .55, (0, -.12, 0)), (f + 12, 0, (0, 0, 0)))
for i, (n, d) in enumerate(IN_):
    f = 22 + (i * 5) % 14; show(K, n, (f, .3, tuple(d * 1.15)), (f + 3, 1, tuple(d * .85)), (f + 8, .5, tuple(d * .1)), (f + 9, 0, (0, 0, 0)))
show(K, 'fx_seed', (22, .1), (30, .45), (32, .38), (37, .75), (39, .66), (FIRE - 1, 1.25), (FIRE + 1, 0))
for i, (n, y) in enumerate(GATES):
    f = 25 + 4 * i; h = FIRE + (HIT - FIRE) * (y - MZ[1]) / (END[1] - MZ[1])
    show(K, n, (f, (1, 1, .03)), (f + 5, (1, 1, 1.06)), (f + 7, 1), (int(h), 1), (int(h) + 2, 1.22), (int(h) + 7, (1.4, 1, .02)))
show(K, 'fx_flash', (FIRE - 1, .3), (FIRE + 1, 1.35), (FIRE + 4, .8), (FIRE + 7, 0)); show(K, 'fx_puff', (FIRE, .3), (FIRE + 4, 1.4), (FIRE + 9, 1.9), (FIRE + 11, 0))
show(K, 'fx_shot', (FIRE - 1, .4, (0, 0, 0)), (FIRE, 1, (0, 0, 0)), (HIT, 1.25, tuple(SD * SL)), (HIT + 1, 0, tuple(SD * SL)))
o_ = [abs(x) for x in SD]
show(K, 'fx_beam', (FIRE, (1, .06, 1)), (FIRE + 2, (1, .40, 1)), (HIT, (1, 1, 1)), (HIT + 4, (.55, 1, .55)), (HIT + 9, (.03, 1, .03)))
show(K, 'fx_star', (HIT - 1, .25), (HIT + 2, 1.25), (HIT + 6, .85), (HIT + 12, 0))
for i in range(2):
    show(K, f'fx_hit{i}', (HIT + 2 * i, .2), (HIT + 6 + 2 * i, 1.2), (HIT + 11 + 2 * i, 1.6), (HIT + 14 + 2 * i, 0))
show(K, 'fx_floor', (HIT, .2), (HIT + 7, 1.15), (HIT + 13, 1.5), (HIT + 16, 0))
for i, (n, d) in enumerate(CHIP):
    s_ = 1.1 + .35 * (i % 3); show(K, n, (HIT, .4, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.2, tuple(d * s_), (160, 40 * i, 90)), (HIT + 17, 1.1, tuple(d * 1.35 * s_ - A(0, 0, .4)), (330, 40 * i, 170)), (HIT + 24, 0, tuple(d * 1.5 * s_ - A(0, 0, 1.0)), (480, 40 * i, 230)))
for i in range(2):
    show(K, f'fx_dig{i}', (FIRE, .3), (FIRE + 5, 1.2), (FIRE + 10, 1.6), (FIRE + 12, 0))
m.play('attack', ATT, {9: SHUT, 12: SHUT, 21: RAIL, 30: CHARGE, FIRE - 1: CHARGE, FIRE + 3: KICK, 56: SETTLE, 64: SETTLE, 80: BREATH}, K, live(turn=lambda f: 2 * pi * step_(f, (0, 0), (20, 1), (45, 5), (ATT, 6))), step=1, hit=HIT)

DEF, GA, GB = 78, 13, 56
SWING = gate(crouch(.12, 4, (0, .06), wide=1.05, lead=.0), 62, 62, (.80, -.44, 1.03))
LOCKED = gate(crouch(.17, 9, (0, .0), wide=1.10, lead=.0), 0, 0)
SLAMMED = gate(crouch(.20, 13, (0, -.05), wide=1.10, lead=.0), 0, 0, (.36, -.735, 1.02))
STRUCK = gate(crouch(.225, 7, (0, .10), wide=1.10, lead=.0), 0, 0, (.36, -.60, 1.015), tilt=2)
K = {}
show(K, 'lens', (0, 1), (8, 1.1), (16, .8), (36, .8), (39, 1.2), (46, .85), (DEF, 1))
show(K, 'fx_slam', (GA - 1, .9, (0, 0, 0)), (GA + 1, 1.03, (0, -.05, 0)), (GA + 6, (1.18, 1, 1.12), (0, -.12, 0)), (GA + 10, 0, (0, -.15, 0)))
show(K, 'fx_wave', (GA - 1, .3), (GA + 5, 1.1), (GA + 9, 1.35), (GA + 11, 0), (35, 0), (36, .4), (41, 1.1), (45, 1.3), (47, 0))
for q, n in SIDES:
    show(K, 'fx_wing' + n, (GA, (1, 1, .02)), (GA + 7, (1, 1, 1.06)), (GA + 10, 1), (36, 1), (38, (1, 1, 1.10)), (43, 1), (GB, 1), (GB + 7, (1, 1, .02)))
show(K, 'fx_lock', (20, .2), (25, 1.12), (28, 1.0), (36, 1.0), (38, 1.28), (44, 1.0), (GB - 3, 1.0), (GB, 1.1), (GB + 4, 0))
show(K, 'fx_shack', (20, .2, (0, 0, .05)), (25, 1.1, (0, 0, .14)), (28, 1.0, (0, 0, .14)), (31, 1.0, (0, 0, 0)), (36, 1.0, (0, 0, 0)), (38, 1.28, (0, 0, .03)), (44, 1.0, (0, 0, 0)), (GB - 3, 1.0, (0, 0, .13)), (GB, 1.1, (0, 0, .15)), (GB + 4, 0, (0, 0, .15)))
show(K, 'fx_ping', (35, .2), (38, 1.3), (41, .8), (46, 0))
m.play('defend', DEF, {6: SWING, 7: SWING, GA - 1: SLAMMED, GA + 5: LOCKED, 34: LOCKED, 37: STRUCK, 45: LOCKED, GB + 4: LOCKED}, K,
       live(lambda f: 2 * pi * step_(f, (GA, 0), (GA + 14, 1.2), (GB - 6, 1.2), (GB + 6, 0)), lambda f: step_(f, (GA + 1, 0), (GA + 6, 1), (GB - 2, 1), (GB + 4, 0)), lambda f: 4 * pi * f / DEF), step=1, guard=(GA, GB))

# the entrance: the shut gate comes down like a portcullis; wheel and bolts turn, light breaks through the seam, the doors swing open and the lens wakes
SUM = 72
fall = lambda up, deep=.19: gate(crouch(deep, 9, (0, 0), wide=1.0, lead=.0, up=up), 0, 0, (.36, -.70, 1.02 + up))
THUD = gate(crouch(.27, 15, (0, 0), wide=1.0, lead=.0), 0, 0, (.36, -.72, .985))
WIDE = gate(crouch(.06, -5, (0, 0), wide=1.0, lead=.0, look=4), 72, 72, (.86, -.38, 1.08), tilt=4)
K = {}
show(K, 'lens', (0, .02), (36, .02), (40, 1.5), (46, 1), (SUM, 1)); show(K, 'fire', (0, .05), (40, .05), (46, 2), (54, 1))
show(K, 'fx_mark', (0, 1.25), (5, 1.0), (10, .9), (12, 0))
show(K, 'fx_wave', (10, .2), (16, 1.2), (21, 1.6), (24, 0)); show(K, 'fx_slam', (30, .96, (0, .06, 0)), (37, 1.0, (0, .06, 0)), (41, (1.12, 1, 1.06), (0, -.05, 0)), (45, 0, (0, -.08, 0)))
for i in range(2):
    show(K, f'fx_dig{i}', (11, .3), (16, 1.2), (21, 1.6), (23, 0))
show(K, 'fx_seam', (28, (.25, 1, .05)), (33, (.6, 1, 1)), (37, (1.6, 1, 1)), (40, (3.4, 1, 1.02)), (43, (.1, 1, 1.05)))
show(K, 'fx_flash', (37, .2, (0, .1, .25)), (40, 1.35, (0, .1, .25)), (46, 0, (0, .1, .25)))
runs(K, (0, -.6), (40, -.6), (46, 1), (56, .8), (66, 0))
m.play('summon', SUM, {0: fall(2.9), 5: fall(1.75), 10: fall(0.0, .16), 12: THUD, 19: LOCKED, 36: LOCKED, 44: WIDE, 52: WIDE, SUM: READY}, K,
       live(lambda f: 2 * pi * step_(f, (18, 1.2), (31, 0)), lambda f: step_(f, (28, 1), (34, 0)), lambda f: 2 * pi * step_(f, (0, 0), (36, 0), (50, 2.5), (SUM, 4))), step=1)

CARD = dict(clip='idle', frame=0, yaw=18, pitch=-5, zoom=1.32, shift=(0, .005))
if '--count' in sys.argv:
    t_ = sorted(((sum(len(f_) - 2 for f_ in g.f), g.mat, list(g.w[1])[:2]) for g in m.parts), key=lambda x: -x[0])
    print(sum(x[0] for x in t_), t_[:45]); sys.exit()
for a_ in sys.argv:
    if a_.startswith('--card='):                                         # try another picture: clip,frame,yaw,pitch,zoom,x,y
        c_ = a_[7:].split(',')
        CARD = dict(clip=c_[0], frame=int(c_[1]), yaw=float(c_[2]), pitch=float(c_[3]), zoom=float(c_[4]), shift=(float(c_[5]), float(c_[6])))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', -16, 4), ('body', 165, 8), ('head', 12, 3), ('chest', 10, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=CARD, ao_tint='#141c30', ao=0 if '--draft' in sys.argv else .38, soft=1)
