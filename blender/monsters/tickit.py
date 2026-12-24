"""Tickit, Pocket-Watch Raven: a raven of dark copper in overlapping feather plates, an open dial beating in the chest, one eye a lens, the other a slit
of light. The tail is a chain that carries the winding key. Every flight feather has its own bone, so the wings fold, spread and shut like a lid.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Monster('tickit', 'Tickit, Pocket-Watch Raven', deck='Clockwork', attribute='LIGHT', type='Machine Bird', level=3, atk=1300, defense=1700,
            accent='#ffe9a0', range='melee', reach=3.0,
            lore='It steals only hours. Those who meet it at midnight are found at dawn, unharmed, and a great deal older.')
C0, C1, C2, C3 = '#4f1d0e', '#a94c25', '#e08650', '#ffc79c'            # copper, dark to light
B0, B1, B2 = '#6d4210', '#d39a35', '#ffe3a0'                            # brass
BK0, BK1, BK2 = '#120c0c', '#2c1a18', '#6b4336'                         # burnt metal: beak, legs, tips
IV, IV2 = '#fff6e4', '#d9c7a8'
LI, LI2 = '#fff3c4', '#ffd35a'                                          # its light

# ================================================================ skeleton (built with the wings spread)
B0_ = A(0, .04, .60)
HC = A(0, -.215, 1.055)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', B0_, B0_ + A(0, -.05, .12), 'root')
m.bone('chest', (0, -.07, .70), (0, -.14, .84), 'body')
m.bone('neck', (0, -.15, .86), (0, -.18, .99), 'chest')
m.bone('head', (0, -.18, .99), (0, -.21, 1.14), 'neck')
m.bone('jaw', (0, -.27, 1.025), (0, -.45, .985), 'head')
DN = unit(A(0, -1, .16))
DC = A(0, -.296, .742)
m.bone('hour', DC, DC + DN * .05, 'chest'); m.bone('minute', DC, DC + DN * .06, 'chest')
m.bone('eye.R', HC + A(-.085, -.06, .02), HC + A(-.085, -.06, .06), 'head'); m.bone('eye.L', HC + A(.085, -.06, .02), HC + A(.085, -.06, .06), 'head')
HIP, HEEL, FOOT = A(.085, .05, .545), A(.105, .160, .290), A(.110, .000, .045)
for q, n in ((1, '.L'), (-1, '.R')):
    f = A(q, 1, 1)
    m.bone('thigh' + n, HIP * f, HEEL * f, 'body'); m.bone('shank' + n, HEEL * f, FOOT * f, 'thigh' + n); m.bone('foot' + n, FOOT * f, (FOOT + A(0, -.09, -.03)) * f, 'shank' + n)

# the wing in its states: directions of the three arm bones, of the first, middle and last feather, and where their upper side looks (her left, body axes)
WING = dict(
    OPEN=dict(u=((.72, .15, .52), (.82, -.05, .36), (.88, .0, .52)), d=((.22, .30, -1), (.62, .15, -.72), (1, .05, .62)), n=((0, 1, .2), (0, 1, 0), (0, 1, 0))),
    UP=dict(u=((.55, .18, .80), (.50, .0, .85), (.42, .1, .90)), d=((.55, .40, -.70), (.90, .25, .20), (.55, .10, .85)), n=((-.2, 1, .2), (-.2, 1, 0), (-.2, 1, 0))),
    FOLD=dict(u=((.30, .80, -.42), (.20, -.95, .06), (.02, .62, -.76)), d=((.05, .86, -.50), (.03, .82, -.58), (-.03, .78, -.66)), n=((1, .05, .35), (1, .05, .20), (1, .0, .10))),
    MANTLE=dict(u=((.74, .22, .50), (.66, -.50, .16), (.52, .42, -.62)), d=((.06, .60, -.82), (.42, .34, -.88), (.92, .26, -.42)), n=((.30, .85, .55), (.50, .80, .50), (.40, .90, .40))),      # arched over its prey: the ready pose
    GUARD=dict(u=((.86, -.50, .20), (-.12, -1, .10), (-.90, -.30, -.12)), d=((.30, .10, -1), (.14, -.10, -1), (-.10, -.12, -1)), n=((1, -.35, .1), (.6, -.8, .1), (.1, -1, .1))),
    DIVE=dict(u=((.62, .52, .22), (.45, .85, .05), (.25, .97, 0)), d=((.08, 1, -.05), (.30, 1, -.02), (.52, .88, 0)), n=((0, .05, 1), (0, .02, 1), (.05, 0, 1))),
)
SHO, UL = A(.135, -.075, .835), (.20, .26, .17)
FEA = [(0, .45, .30, .105), (0, .95, .36, .110), (1, .22, .42, .112), (1, .48, .47, .114), (1, .74, .52, .114), (1, 1.0, .56, .112), (2, .22, .60, .110), (2, .42, .64, .106), (2, .62, .66, .102), (2, .82, .64, .096), (2, 1.0, .58, .090)]
NF = len(FEA)


def frame_(d, n):
    d = unit(d); n = np.asarray(n, float); n = unit(n - d * (n @ d))
    return np.stack([np.cross(d, n), d, n], 1)


def wing_frames(name, q):
    """{bone: 3x3 frame (side, along, up)} of one wing in a state."""
    s, f, out = WING[name], A(q, 1, 1), {}
    tri = lambda v, k: unit(A(*[np.interp(k, (0, .5, 1), [unit(x)[i] for x in v]) for i in range(3)]))
    for i in range(3):
        out[f'w{i}'] = frame_(A(*s['u'][i]) * f, tri(s['n'], i / 2) * f)
    for i in range(NF):
        out[f'f{i}'] = frame_(tri(s['d'], i / (NF - 1)) * f, tri(s['n'], i / (NF - 1)) * f)
    return out


REST = {q: wing_frames('OPEN', q) for q in (1, -1)}
for q, n in ((1, '.L'), (-1, '.R')):
    p, J = SHO * [q, 1, 1], []
    for i in range(3):
        e = p + REST[q][f'w{i}'][:, 1] * UL[i]
        m.bone(f'w{i}' + n, p, e, f'w{i - 1}' + n if i else 'chest')
        J.append((p, e)); p = e
    for i, (b, k, L, W) in enumerate(FEA):
        o = J[b][0] * (1 - k) + J[b][1] * k
        m.bone(f'f{i}' + n, o, o + REST[q][f'f{i}'][:, 1] * L * .5, f'w{b}' + n)

# ================================================================ body: a dark core under rows of feather plates
CP = spline(np.array([(0, .32, .520), (0, .15, .585), (0, -.02, .665), (0, -.125, .775), (0, -.155, .895), (0, -.175, 1.00)]), 8)
CR = np.interp(np.linspace(0, 1, len(CP)), (0, .2, .4, .6, .8, 1), (.045, .130, .172, .168, .112, .088))
TT = np.gradient(CP, axis=0); TT /= np.linalg.norm(TT, axis=1, keepdims=True)


def skin_(t, a):
    """Point, outward normal and direction to the tail; t 0 tail .. 1 throat, a 0 back .. pi belly."""
    x = np.linspace(0, 1, len(CP))
    g = lambda M: A(*[np.interp(t, x, M[:, i]) for i in range(3)])
    T = unit(g(TT)); up = unit(np.cross(T, A(1, 0, 0))); up = up if up @ A(0, .3, 1) > 0 else -up
    n = up * cos(a) + A(1, 0, 0) * sin(a) * 1.0
    return g(CP) + n * np.interp(t, x, CR), unit(n), -T


m.add(tube(CP[::4], CR[::4] * .97, 20, 2, sharp=180).paint(BK1).use('metal'), bones=['body', 'chest', 'neck'])
own = lambda t: 'body' if t < .47 else 'chest' if t < .80 else 'neck'
plate_ = lambda g, cols=(C0, C1, C2), rim=GOLD, w=.13: tone(g, [(0, cols[0]), (.5, cols[1]), (1, cols[2])], cols[0], rim, w).use('metal')
round_ = lambda n=9: bud(n, .22, .60, .55)
for i, t in enumerate(np.linspace(.10, .97, 11)):
    n = int(np.interp(t, (.1, .45, .97), (8, 13, 10)))
    for j in range(n):
        a = 2 * pi * (j + .5 * (i % 2)) / n
        p, nn, d = skin_(t, a)
        if np.linalg.norm(p + d * .05 - DC) < .125:
            continue
        r = np.interp(t, np.linspace(0, 1, len(CP)), CR)
        L = np.interp(t, (0, .5, 1), (.15, .165, .12))
        k = .5 - .5 * cos(a)                                              # the belly is lighter
        m.add(plate_(petal(p + nn * .004, unit(d + nn * .20), nn, L, 2 * pi * r / n * 1.30, 10, round_(), .012, -.18, 10), (C0, C1 if k > .3 else '#8a3a1c', mix(C1, C2, .35 + .65 * k)), GOLD, .10), own(t))
# hackles: a ragged beard of longer plates over the breast
for row, (t, n, L) in enumerate(((.86, 7, .17), (.98, 7, .15))):
    for j in range(n):
        a = pi + (j - (n - 1) / 2) * .34 + .1 * row
        if row == 0 and abs(j - 3) < 2:
            continue                                                      # the dial stays free
        p, nn, d = skin_(t, a)
        m.add(plate_(petal(p + nn * .014, unit(d + nn * (.42 - .1 * row)), nn, L * (.72 if row else 1), .066, 16, bud(9, .75, .5, .45), .012, -.22, 10, 12), (BK1, C0, C1 if row else C2), None if row else GOLD), 'chest' if row == 0 else 'neck')

# ---- the dial
at_dial = lambda g: g.aim(DC, DN, -UP)
m.add(at_dial(lathe([(0, -.06), (.120, -.055), (.150, -.02), (.156, .012), (.146, .032), (.128, .034), (.122, .012)], 40, 2, 180).paint(GOLD)).use('metal'), 'chest')
m.add(at_dial(lathe([(.124, .012), (.06, .015), (0, .016)], 36, 1, 180).paint(IV)).use('bone'), 'chest')
m.add(at_dial(ring(.112, .0035, 40, 5, sharp=180).move(0, 0, .016).paint(LI2)).use('glow:' + LI2), 'chest')
for i in range(12):
    a = 2 * pi * i / 12
    m.add(at_dial(ball((.0065 if i % 3 else .010, .0145 if i % 3 else .021, .004), 8, 5).move(0, .090, .017).rot(0, 0, -math.degrees(a)).paint(BK0 if i else '#c8442a')).use('bone'), 'chest')
for i in range(8):                                                        # rivets on the bezel
    a = 2 * pi * (i + .5) / 8
    m.add(at_dial(ball(.009, 8, 6).move(.138 * cos(a), .138 * sin(a), .036).paint(B2)).use('metal'), 'chest')


def clock_hand(L, W, h, t=.004):
    """A clock hand along +Y with a leaf-shaped tip."""
    q = np.linspace(0, 1, 13)
    w = W * np.interp(q, (0, .12, .2, .55, .72, .9, 1), (.55, .5, .38, .34, 1.0, .5, .05))
    return sweep(np.stack([0 * q, -.18 * L + 1.18 * L * q, 0 * q + h], 1), A(0, 0, 1), w / 2, np.full(13, t / 2), 0, 10)


m.add(at_dial(clock_hand(.058, .026, .022).paint(BK0)).use('metal'), 'hour'); m.add(at_dial(clock_hand(.088, .020, .028).paint(BK0)).use('metal'), 'minute')
m.add(at_dial(ball(.012, 12, 8).move(0, 0, .030).paint(B1)).use('metal'), 'minute')

# ================================================================ head
h_ = lambda x, y, z: HC + A(x, y, z)
m.add(ball((.092, .125, .092), 24, 16).move(*HC).paint(BK1).use('metal'), 'head')
q_ = np.linspace(0, 1, 14)                                                # beak: heavy, hooked, with a rolled ridge
P = spline(np.array([h_(0, -.060, .010), h_(0, -.155, .018), h_(0, -.255, -.004), h_(0, -.325, -.052), h_(0, -.343, -.096)]), 4)
k = np.linspace(0, 1, len(P))
g = sweep(P, UP + FRONT * .2, np.interp(k, (0, .3, .7, 1), (.060, .048, .028, .008)), np.interp(k, (0, .3, .7, 1), (.046, .038, .024, .008)), -.45, 16)
m.add(tone(g, [(0, BK1), (.5, BK2), (1, BK0)], BK0, None).use('metal'), 'head')
m.add(cord(P[2:-2] + A(0, -.004, .036) * np.interp(k[2:-2], (0, 1), (1.0, .35))[:, None], UP, .0055, .8, False, None, GOLD), 'head')
P = spline(np.array([h_(0, -.050, -.032), h_(0, -.150, -.034), h_(0, -.240, -.050), h_(0, -.292, -.074)]), 4)
k = np.linspace(0, 1, len(P))
g = sweep(P, -UP, np.interp(k, (0, .4, 1), (.050, .038, .008)), np.interp(k, (0, .4, 1), (.022, .018, .006)), -.4, 14)
m.add(tone(g, [(0, BK1), (.6, BK2), (1, BK0)], BK0, None).use('metal'), 'jaw')
m.add(ball((.030, .085, .008), 14, 8).move(*h_(0, -.13, -.020)).paint('#c8442a').use('skin'), 'jaw')
for q in (1, -1):
    for j, (a, L) in enumerate(((.95, .24), (.55, .27), (.15, .25), (-.30, .21))):       # plates that sweep back over skull and cheek
        o = HC + A(q * .070 * cos(a) + q * .012, -.085 + .012 * j, .084 * sin(a) + .012)
        nr = unit(A(q * cos(a), -.1, sin(a) + .05))
        m.add(plate_(petal(o, unit(A(q * .16, 1, .10 + .22 * a)), nr, L, .088, 6, bud(11, .7, .5, .45), .014, -.22, 12, 18), (C0, C1, C2)), 'head')
    o = h_(q * .030, -.150, .058)                                          # brow: low over the eye, rising to the back
    m.add(plate_(petal(o, unit(A(q * .55, 1, .36)), unit(A(q * .55, -.3, .75)), .215, .058, 4, bud(11, .6, .45, .5), .020, -.2, 12, 14), (C0, C2, C3), GOLD, .16), 'head')
for j, (x, L) in enumerate(((0, .33), (-.034, .27), (.034, .27))):         # crest
    m.add(plate_(petal(h_(x, -.045, .082), unit(A(x * 4, 1, .62 - .1 * (j > 0))), UP, L, .062, 20, bud(11, .8, .55, .40), .014, -.25, 12, 34), (C0, C1, C3)), 'head')
# her right eye: a slit of light in a dark socket; the left: a lens in three rings
o, n = h_(-.084, -.066, .022), unit(A(-1, -.62, .12))
m.add(ball((.036, .036, .014), 18, 10).aim(o - n * .004, n, UP).paint(BK0).use('metal'), 'head')
sl = np.linspace(-1, 1, 11)
ez = unit(np.cross(n, unit(np.cross(UP, n))))
ex = unit(np.cross(UP, n))
P = np.array([o + n * .013 + ex * s * .031 + ez * (-.012 * s if ex @ A(0, 1, 0) < 0 else .012 * s) for s in sl])
m.add(sweep(P, n, .0125 * np.sqrt(np.clip(1 - sl ** 2, .01, 1)), .003, 0, 10).paint(LI2).use('glow:' + LI2), 'eye.R')
m.add(sweep(P[2:-2] + n * .002, n, .0060 * np.sqrt(np.clip(1 - sl[2:-2] ** 2 * 1.5, .02, 1)), .003, 0, 8).paint('#ffffff').use('glow:#ffffff'), 'eye.R')
o, n = h_(.082, -.070, .022), unit(A(1, -.80, .10))
m.add(lathe([(0, -.02), (.052, -.02), (.056, .004), (.050, .012), (.044, .014), (.044, .030), (.040, .034), (.036, .034), (.036, .050), (.032, .054), (.027, .052), (.025, .042)], 30, 1, 60).aim(o, n, UP).paint(GOLD).use('metal'), 'head')
m.add(lathe([(.027, .042), (.014, .049), (0, .051)], 24, 2, 180).aim(o, n, UP).paint(LI2).use('glow:' + LI2), 'eye.L')
m.add(ball((.010, .010, .004), 12, 6).move(0, 0, .051).aim(o, n, UP).paint('#ffffff').use('glow:#ffffff'), 'eye.L')
for i in range(6):
    a = 2 * pi * i / 6
    m.add(ball(.0055, 6, 5).move(.050 * cos(a), .050 * sin(a), .012).aim(o, n, UP).paint(B2).use('metal'), 'head')


def gear(R, n=12, h=.05, tooth=.18):
    """A round-toothed wheel about +Z, front at +h."""
    a = np.linspace(0, 2 * pi, n * 4, endpoint=False) + pi / (n * 4)
    r = R * (1 + tooth * np.clip(1.6 * cos(a * n), -1, 1) * .5)
    return rings([np.stack([r * s_ * cos(a), r * s_ * sin(a), np.full(len(a), z)], 1) for s_, z in ((1.0, -h), (1.0, h * .7), (.94, h), (.66, h), (.60, h * .5))], True)


# ================================================================ wings
for q, n_ in ((1, '.L'), (-1, '.R')):
    for i in range(3):
        p, e, _ = m.bones[f'w{i}' + n_]
        up = REST[q][f'w{i}'][:, 2]
        m.add(tube([p, (p + e) / 2 + up * .012, e], [(.040, .034, .028)[i], (.036, .030, .022)[i], (.034, .026, .012)[i]], 14, 4, sharp=180).paint(BK2).use('metal'), f'w{i}' + n_)
        m.add(ball((.050, .040, .034)[i], 14, 9).move(*p).paint(C1).use('metal'), f'w{i}' + n_)
        R = (.066, .050, .040)[i]
        for s_ in (1, -1):
            m.add(gear(R, (12, 10, 9)[i], .010).aim(p + up * s_ * (.045, .036, .031)[i], up * s_, UP).paint(B1).use('metal'), f'w{i}' + n_)
            m.add(ball((R * .34, R * .34, .010), 12, 6).aim(p + up * s_ * (.055, .046, .041)[i], up * s_, UP).paint(LI2).use('glow:' + LI2), f'w{i}' + n_)
    for i, (b, k, L, W) in enumerate(FEA):
        o = m.bones[f'f{i}' + n_][0]
        S, D, N = REST[q][f'f{i}'].T
        lay = N * (.010 - .0035 * i)                                      # each lies a little under the last
        m.add(tone(petal(o + lay - D * .02, D, N, L, W, 5, bud(13, .38, .62, .42), .012, -.16, 12), [(0, C0), (.45, C1), (.74, C2), (.86, BK1), (1, BK0)], BK1, GOLD, .10, B2, .05).use('metal'), f'f{i}' + n_)
        m.add(plate_(petal(o + lay + N * .015 - D * .03, D, N, L * .50, W * 1.02, 5, round_(10), .012, -.20, 10), (C0, C1, C2)), f'f{i}' + n_)
        m.add(plate_(petal(o + lay + N * .027 - D * .04, D, N, L * .27 + .02, W * .92, 6, round_(9), .012, -.22, 10), (C0, C2, C3)), f'f{i}' + n_)
        m.add(plate_(petal(o + lay - N * .014 - D * .02, D, -N, L * .36, W * .95, 4, round_(9), .010, -.18, 10), (BK0, C0, C1), GOLD, .10), f'f{i}' + n_)

# ================================================================ legs: plated thighs, thin dark shanks, great claws
for q, n_ in ((1, '.L'), (-1, '.R')):
    f = A(q, 1, 1)
    a, b, c = HIP * f, HEEL * f, FOOT * f
    m.add(tube([a + A(0, -.01, .04), a * .5 + b * .5 + A(0, -.012, 0), b], [.075, .058, .022], 16, 5, sharp=180).paint(BK1).use('metal'), 'thigh' + n_)
    dd = unit(b - a)
    for r_, (t, nn, L) in enumerate(((.62, 6, .12), (.34, 7, .13), (.02, 8, .14))):
        for j in range(nn):
            an = 2 * pi * (j + .5 * (r_ % 2)) / nn
            e1 = unit(np.cross(dd, A(1, 0, 0))); e2 = np.cross(dd, e1)
            nr = e1 * cos(an) + e2 * sin(an)
            R = np.interp(t, (0, .5, 1), (.076, .062, .030))
            m.add(plate_(petal(a + (b - a) * t + nr * R, unit(dd + nr * .08), nr, L, 2 * pi * R / nn * 1.3, 10, round_(8), .011, -.2, 8), (C0, C1, C2)), 'thigh' + n_)
    m.add(tube([b, (b + c) / 2 + A(0, .006, 0), c], [.022, .017, .020], 12, 4, sharp=180).paint(BK2).use('metal'), 'shank' + n_)
    m.add(gear(.040, 9, .014).aim(b + A(q * .016, 0, 0), A(q, 0, 0), UP).paint(B1).use('metal'), 'shank' + n_)
    for t in (.3, .5, .7):
        m.add(ring(.0215, .0045, 18, 6, sharp=180).aim(b * (1 - t) + c * t + A(0, .005, 0), unit(c - b), FRONT).paint(GOLD).use('metal'), 'shank' + n_)
    m.add(ball(.026, 14, 9).move(*c).paint(C1).use('metal'), 'foot' + n_)
    for an, L in ((-34, .115), (0, .135), (34, .115), (180, .095)):
        d = A(sin(math.radians(an)) * 1.0, -cos(math.radians(an)), 0)
        P = np.array([c, c + d * L * .45 + UP * .012, c + d * L * .82 - UP * .022])
        m.add(tube(P, [.017, .016, .015], 10, 4, sharp=180).paint(BK2).use('metal'), 'foot' + n_)
        P = np.array([P[-1] - d * .008, P[-1] + d * .030 + UP * .006, P[-1] + d * .058 - UP * .019])
        m.add(tube(P, [.0155, .012, .004], 10, 4, sharp=180).paint(BK0).use('metal'), 'foot' + n_)
        m.add(ring(.0165, .004, 14, 5, sharp=180).aim(P[0], d, UP).paint(GOLD).use('metal'), 'foot' + n_)

# ================================================================ tail: a short fan, a chain, the winding key
m.bone('fan', (0, .30, .525), (0, .42, .50), 'body')
for j, x in enumerate((0, -1, 1, -2, 2)):
    d = unit(A(x * .26, 1, -.24))
    m.add(tone(petal(A(x * .018, .27, .535 - .006 * abs(x)), d, UP, .36 - .03 * abs(x), .098, 6, bud(12, .35, .6, .45), .012, -.18, 12), [(0, C0), (.5, C1), (.78, C2), (.9, BK1), (1, BK0)], BK1, GOLD, .11, B2, .05).use('metal'), 'fan')
TP = spline(np.array([(0, .31, .555), (0, .46, .580), (0, .62, .660), (0, .72, .800), (0, .74, .960), (0, .68, 1.10)]), 12)
s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(TP, axis=0), axis=1))])
tp = lambda x: A(*[np.interp(x * s_[-1], s_, TP[:, i]) for i in range(3)])
CH = m.chain('tail', [tp(x) for x in np.linspace(0, 1, 7)], 'body')
NL = 15
for i in range(NL):
    x = (i + .5) / NL
    p, t = tp(x), unit(tp(min(x + .02, 1)) - tp(x - .02))
    L = s_[-1] / NL
    sec = [(cos(b) * .0075, sin(b) * .0075) for b in np.linspace(0, 2 * pi, 7, endpoint=False)]
    a = np.linspace(0, 2 * pi, 18, endpoint=False)
    e = A(1, 0, 0) if i % 2 else unit(np.cross(t, A(1, 0, 0)))
    P = np.array([p + t * cos(b) * L * .74 + e * sin(b) * .024 for b in a])
    m.add(cord(P, P - p, .0085, 1, True, None, B1 if i % 2 else C2, 7), CH[min(int(x * 6), 5)])
KP = tp(1)
KD = unit(tp(1) - tp(.96))
m.bone('key', KP, KP + KD * .1, CH[-1])
ky = lambda g, c=B1: m.add(g.aim(KP, KD, A(1, 0, 0)).paint(c).use('metal'), 'key')
ky(rod(np.array([(0, 0, -.01), (0, 0, .16)]), .013, 12, 2)); ky(ball(.024, 14, 9).move(0, 0, .02), GOLD); ky(ball(.020, 14, 9).move(0, 0, .15), GOLD)
for q in (1, -1):                                                         # the two wings of the key
    a = np.linspace(0, 2 * pi, 26, endpoint=False)
    P = np.stack([0 * a, q * (.058 + .050 * cos(a)), .190 + .050 * sin(a) + .012 * q * 0], 1)
    ky(cord(P, P - A(0, q * .058, .190), .0125, 1, True, None, B1, 8)); ky(ball((.007, .022, .022), 12, 8).move(0, q * .058, .190), LI2)
    ky(ball(.012, 10, 7).move(0, q * .118, .190), GOLD)

# ================================================================ effects
FAR = A(0, 0, .75)
at_ = lambda p: tuple(np.asarray(p, float) - FAR)


def fxnew(n, parts):
    m.bone(n, FAR, FAR + UP * .3, 'root')
    for g in parts:
        m.add(g.move(*FAR), n)


def rays(n, L, W, cols, up=.0):
    out = []
    for i in range(n):
        a = 2 * pi * i / n
        d = A(cos(a), sin(a), up)
        g = petal(d * .10 * L, d, UP, L * (1 if i % 2 == 0 else .66), W, -14, bud(9, .75, .30, .42), .05 * W, 0, 10)
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), (1, .95, .55))
        out.append(g.use('fx'))
    return out


mark_ = lambda R, L, W, c, k: [petal(A(cos(b), sin(b), 0) * (R - L), A(cos(b), sin(b), 0), UP, L * (1.25 if j % 3 == 0 else .8), W * (1.5 if j % 3 == 0 else 1), 0, bud(5, .3, .5, .5), .004, 0, 6).paint(c, alpha=.95).use('fx') for j, b in enumerate(np.linspace(0, 2 * pi, k, endpoint=False))]
fxnew('fx_clock', [disc_ring(1.10, .10, 60, '#ffffff', LI2, 1, .35), disc_ring(1.22, .035, 60, LI2, LI2, .95, .6), disc_ring(.36, .025, 40, LI2, LI2, .9, .6)] + mark_(.95, .17, .055, LI, 12))
fxnew('fx_h1', [clock_hand(.58, .13, .02, .01).paint('#ffffff', alpha=1).use('fx')]); fxnew('fx_h2', [clock_hand(.88, .10, .03, .01).paint(LI, alpha=1).use('fx')])
W_ = []
for i in range(8):                                                        # a whirl of clock hands round the diving bird
    a = 2 * pi * i / 8
    d = A(cos(a), 0, sin(a))
    g = clock_hand(.46, .10, 0, .012).paint(LI if i % 2 else '#ffffff', alpha=.95).use('fx')
    g.v = np.array([d * (.34 + .05 * (i % 2)) + d * v[0] * .8 + A(0, 1, 0) * v[1] * .85 + np.cross(d, A(0, 1, 0)) * (v[1] * .55 + v[2]) for v in g.v])
    W_.append(g)
fxnew('fx_whirl', W_)
fxnew('fx_boom', rays(16, 1.35, .27, ('#ffffff', LI2, '#f08a3a'), .26))
fxnew('fx_boom2', rays(12, .80, .22, ('#ffffff', LI, LI2), .75) + [ball(.24, 16, 10).paint('#ffffff', alpha=.95).use('fx')])
fxnew('fx_ring', [disc_ring(1.0, .13, 56, '#ffffff', LI2, 1, .2), disc_ring(1.16, .045, 56, LI2, LI2, .95, .6)] + mark_(.84, .10, .04, LI, 12))
for i in range(6):
    fxnew(f'fx_spark{i}', [(clock_hand(.17, .06, 0, .016) if i % 2 else gear(.065, 8, .016, .3)).paint(B1).use('metal')])
fxnew('fx_gust', [disc_ring(.80, .16, 48, '#ffffff', LI, .85, 0), disc_ring(1.0, .05, 48, LI, LI, .8, .2)])
fxnew('fx_hit', rays(10, .70, .20, ('#ffffff', LI, LI2)) + [ball(.16, 14, 9).paint('#ffffff', alpha=.95).use('fx')])
fxnew('fx_wave', [disc_ring(1.0, .10, 52, '#ffffff', LI2, 1, .2), disc_ring(1.22, .04, 52, LI2, LI2, .9, .5)])
# the lid of the watch: two engraved halves that shut before it, each hinged at its outer edge
LR, LM = .70, A(0, -.86, .76)
for q, nm in ((1, 'fx_lidL'), (-1, 'fx_lidR')):
    H = A(q * LR, 0, 0)
    m.bone(nm, FAR, FAR + UP * .3, 'root')
    put_ = lambda g, mat='metal': m.add(g.move(*(FAR - H)).use(mat), nm)
    r, a = np.linspace(0, 1, 12), np.linspace(-pi / 2, pi / 2, 25)
    dome = lambda r_: -.10 * (1 - r_ ** 2)
    pt = lambda r_, a_, o=0.0: np.stack(np.broadcast_arrays(q * r_ * LR * cos(a_), dome(r_) - o, r_ * LR * sin(a_)), -1)
    G = np.vstack([pt(r[:, None], a[None], .010).reshape(-1, 3), pt(r[:, None], a[None], -.010).reshape(-1, 3)])
    N_ = len(r) * len(a); ix = np.arange(N_).reshape(len(r), len(a)); F_ = []
    for i in range(len(r) - 1):
        for j in range(len(a) - 1):
            c = (ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1])
            F_ += [c if q > 0 else c[::-1], tuple(x + N_ for x in (c[::-1] if q > 0 else c))]
    g = Geo(G, F_, sharp=180)
    rr, aa = np.repeat(r, len(a)), np.tile(a, len(r))
    wv = .5 + .5 * cos(aa * 24) * smoothstep(rr, .2, .5)
    g.col[:, :3] = np.tile(ramp([(0, C1), (.5, C2), (1, C3)], .25 + .55 * wv * (rr < .72) + .25 * (rr > .84)), (2, 1))
    put_(g)
    b = np.linspace(-pi / 2, pi / 2, 30)
    for k_, w_ in ((1.0, .024), (.84, .009), (.74, .009), (.34, .010)):
        put_(cord(pt(np.full(30, k_), b, .012), A(0, -1, 0), w_, 1, False, None, GOLD, 8))
    z = np.linspace(-1, 1, 16)
    put_(cord(np.stack([0 * z + q * .010, dome(np.abs(z)) - .012, z * LR], 1), A(0, -1, 0), .012, 1, False, None, GOLD, 8))
    for i in range(6):                                                    # hours, and rays from the middle
        b = -pi / 2 + pi * (i + .5) / 6
        put_(cord(pt(np.linspace(.76, .82, 4), np.full(4, b), .014), A(0, -1, 0), .013, .7, False, None, BK0, 8))
        put_(cord(pt(np.linspace(.36, .70, 6), np.full(6, b), .012), A(0, -1, 0), .010, .8, False, None, B2, 8))
    b = np.linspace(-pi / 2, pi / 2, 14)
    put_(cord(pt(np.full(14, .17), b, .02), A(0, -1, 0), .020, 1, False, None, LI2, 8), 'glow:' + LI2)

# ================================================================ driving: everything is placed from a few curves
BASE = dict(p=(0, 0, 0), rot=(9, 0, 0), rol=(0,), nk=(10, 0), hd=(9, 0, 0), jaw=(0,), air=(0,), fl=(0,), fan=(0, 1), tail=(0,), key=(0,), mi=(60,), ho=(-55,), foot=(0, 0))
curve = lambda f, t: float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f)))


def tracks(keys, L):
    tr = {}
    for n, b in BASE.items():
        t = {0: b, L: b}
        t.update({f: k[n] for f, k in keys.items() if n in k})
        x = sorted(t)
        tr[n] = (x, np.array([np.atleast_1d(np.asarray(t[f], float)) for f in x]))
    return lambda f: {n: A(*[pchip(x, list(y[:, i]), float(f)) for i in range(y.shape[1])]) for n, (x, y) in tr.items()}


def wing_track(keys, L):
    """Turns of every wing bone, from its built direction, between the named states."""
    t = {0: 'MANTLE', L: 'MANTLE'}; t.update(keys)
    x, out = sorted(t), {}
    for q, n_ in ((1, '.L'), (-1, '.R')):
        fr = [wing_frames(t[f], q) for f in x]
        for b, R0 in REST[q].items():
            Q = [Matrix((F[b] @ R0.T).tolist()).to_quaternion() for F in fr]
            for i in range(1, len(Q)):
                if Q[i].dot(Q[i - 1]) < 0:
                    Q[i] = -Q[i]
            out[b + n_] = np.array([[*z] for z in Q])
    return lambda f: {b: Quaternion([pchip(x, list(y[:, i]), float(f)) for i in range(4)]).normalized() for b, y in out.items()}


ORDER = [f'w{i}' for i in range(3)] + [f'f{i}' for i in range(NF)]


def drive(L, keys, wings, extra=None, tick=None):
    T, W = tracks(keys, L), wing_track(wings, L)

    def live(a, f):
        c = T(f)
        if tick:
            tick(f, c)
        Q = quat(c['rot']) @ quat((0, float(c['rol'][0]), 0))
        a.put('body', B0_ + c['p'], Q)
        a.turn('chest', Q); a.turn('neck', Q @ quat((c['nk'][0], 0, c['nk'][1])))
        a.turn('head', quat(c['hd']) if abs(c['rol'][0]) < 1 else Q @ quat(c['hd']))
        a._set('jaw', quat((float(c['jaw'][0]), 0, 0)))
        a._set('hour', Quaternion(Vector(DN), math.radians(-float(c['ho'][0])))); a._set('minute', Quaternion(Vector(DN), math.radians(-float(c['mi'][0]))))
        a._set('fan', quat((float(c['fan'][0]), 0, 0)), None, (float(c['fan'][1]), 1, 1))
        a._set('key', Quaternion(Vector(KD), math.radians(float(c['key'][0]))))
        a._set('tail1', quat((float(c['tail'][0]), 0, 0)))
        w = W(f)
        for q, n_ in ((1, '.L'), (-1, '.R')):
            F = Q @ Quaternion(Vector((0, 1, 0)), math.radians(-q * float(c['fl'][0])))
            for i, b in enumerate(ORDER):
                a.turn(b + n_, F @ w[b + n_])
        k = float(c['air'][0])
        for q, n_ in ((1, '.L'), (-1, '.R')):
            g = (FOOT + A(0, c['foot'][0] * q, 0)) * [q, 1, 1] + A(0, c['foot'][1], 0)
            t = Vector(a.at('body', (FOOT * .0 + A(.075, .20, .36)) * [q, 1, 1]))
            a.reach('thigh' + n_, 'shank' + n_, 'foot' + n_, Vector(g).lerp(t, k), Q @ Vector((q * .1, 1, .1)), Quaternion().slerp(Q @ quat((62, 0, 0)), k))
        if extra:
            extra(a, f, c)
    return live


SOFT = [dict(bones=CH, w=.55, gain=.45, amp=2.6, lag=.5, most=30)]


def clip(name, L, keys, wings, fx=None, extra=None, tick=None, loop=False, step=1, **ev):
    a = Act(m, L, fx or {}, drive(L, keys, wings, extra, tick), SOFT, loop, step)
    m.clip(name, L, a.done(), loop=loop, **ev)


# the stance is the first moment of the idle clip
a_ = Act(m, 2, {}, drive(2, {}, {}), (), False, 1)
m.stance({b: dict(rot=deg(q), loc=tuple(lo)) for b, (q, lo, sc) in a_.poses[0].items() if not b.startswith('fx')} | {'fan': dict(rot=(0, 0, 0))})

# ---- idle: it breathes; the head moves like a second hand, in short clean steps
IDLE = 96
TICKS = 12


def ticking(f, c):
    x = f / IDLE * TICKS
    k = int(x) + float(smoothstep(x - int(x), .72, .98))
    c['mi'][0] = 60 + 30 * k


m_ = {0: {}, 14: dict(hd=(9, 0, 0)), 18: dict(hd=(13, 6, 24)), 38: dict(hd=(13, 6, 24)), 42: dict(hd=(7, -4, -20)), 66: dict(hd=(7, -4, -20)), 70: dict(hd=(9, 0, 0)),
      24: dict(p=(0, 0, .014), rot=(7, 0, 0), nk=(7, 0), fl=(3,)), 48: dict(p=(0, 0, 0), rot=(9, 0, 0), nk=(10, 0), fan=(5, 1.06), fl=(0,)), 72: dict(p=(0, 0, .014), rot=(7, 0, 0), nk=(7, 0), fl=(3,))}
K = {}
for f in (30, 78):
    for g_, k_ in ((f - 2, 1), (f, .12), (f + 3, 1)):
        K.setdefault(g_, {})['eye.R'] = dict(scale=(1, k_, 1))
clip('idle', IDLE, m_, {}, K, tick=ticking, loop=True, step=2)

# ---- attack: the hands leap to twelve; it climbs, and dives in a whirl of clock hands
ATT, HIT = 78, 33
END = A(0, -3.0, 1.0)
M_ = {
    4: dict(mi=(60,), ho=(-55,)),
    8: dict(p=(0, .04, -.105), rot=(16, 0, 0), hd=(-6, 0, 0), mi=(360,), ho=(0,), nk=(8, 0), fan=(12, 1.2), jaw=(0,), tail=(8,)),
    11: dict(p=(0, .02, -.06), air=(0,), jaw=(16,)),
    15: dict(p=(0, .02, .42), rot=(-8, 0, 0), air=(1,), fan=(-8, 1.5), hd=(-4, 0, 0), nk=(0, 0), tail=(-10,)),
    20: dict(p=(0, .12, .88), rot=(-20, 0, 0), hd=(10, 0, 0), jaw=(20,), fan=(-10, 1.6), rol=(0,), air=(1,), nk=(6, 0)),
    24: dict(p=(0, .16, 1.00), rot=(10, 0, 0), hd=(18, 0, 0), rol=(0,), nk=(-10, 0), jaw=(6,)),
    27: dict(p=(0, -.42, .92), rot=(34, 0, 0), hd=(-22, 0, 0), nk=(-24, 0), fan=(0, .7), tail=(10,)),
    HIT: dict(p=(0, -2.50, .42), rot=(18, 0, 0), rol=(700,), hd=(-10, 0, 0), nk=(-22, 0), air=(1,), jaw=(0,)),
    36: dict(p=(0, -2.62, .56), rot=(-16, 0, 0), rol=(720,), hd=(2, 0, 0), nk=(0, 0), fan=(-10, 1.6), jaw=(22,)),
    44: dict(p=(0, -2.10, .98), rot=(-24, 0, 0), hd=(8, 0, 0), jaw=(4,), mi=(360,), ho=(0,), tail=(-8,)),
    54: dict(p=(0, -.85, .74), rot=(-20, 0, 0), hd=(8, 0, 0), air=(1,)),
    61: dict(p=(0, -.06, .26), rot=(-14, 0, 0), air=(.75,), fan=(-10, 1.6), mi=(420,)),
    65: dict(p=(0, .02, -.09), rot=(12, 0, 0), air=(0,), hd=(-2, 0, 0), fan=(8, 1.2), nk=(4, 0), rol=(720,), ho=(-55,)),
    70: dict(p=(0, 0, .012), rot=(7, 0, 0), air=(0,)),
    ATT: dict(rol=(720,), mi=(420,)),
}
W_K = {9: 'FOLD', 14: 'UP', 19: 'OPEN', 23: 'UP', 27: 'DIVE', HIT: 'DIVE', 36: 'OPEN', 41: 'UP', 46: 'OPEN', 51: 'UP', 56: 'OPEN', 60: 'UP', 65: 'OPEN', 72: 'MANTLE'}


def whirl(a, f, c):
    if 24 <= f <= HIT + 1:
        k = float(smoothstep(f, 23, 27) * (1 - smoothstep(f, HIT, HIT + 2)))
        Q = quat(c['rot'])
        a.put('fx_whirl', a.at('body', B0_ + A(0, -.10, .10)), Q @ quat((0, f * 47, 0)), k * 1.15 + 1e-4)


ed = at_(END)
K = {}
ck = lambda s: at_(A(0, .62, 1.52 + s))
show(K, 'fx_clock', (13, .3, ck(0), (90, 0, 0)), (18, 1.0, ck(0), (90, 0, 0)), (24, 1.04, ck(0), (90, 0, 0)), (29, 0, ck(0), (90, 0, 0)))
show(K, 'fx_h1', (13, .3, ck(0), (90, -200, 0)), (18, 1.0, ck(0), (90, 0, 0)), (24, 1.0, ck(0), (90, 0, 0)), (29, 0, ck(0), (90, 0, 0)))
show(K, 'fx_h2', (13, .3, ck(0), (90, -500, 0)), (19, 1.0, ck(0), (90, 0, 0)), (24, 1.0, ck(0), (90, 0, 0)), (29, 0, ck(0), (90, 0, 0)))
gd = lambda y: at_(A(0, y, .04))
show(K, 'fx_gust', (11, .3, gd(0)), (15, 1.0, gd(0)), (20, 0, gd(0)))
show(K, 'fx_boom', (HIT - 1, .2, ed, (0, 0, 0)), (HIT + 1, 1.0, ed, (0, 0, 14)), (HIT + 4, 1.22, ed, (0, 0, 30)), (HIT + 9, .8, ed, (0, 0, 44)), (HIT + 13, 0, ed, (0, 0, 56)))
show(K, 'fx_boom2', (HIT - 1, .5, ed, (0, 0, 0)), (HIT + 1, 1.35, ed, (0, 0, -16)), (HIT + 6, .9, ed, (0, 0, -34)), (HIT + 10, 0, ed, (0, 0, -44)))
show(K, 'fx_ring', (HIT, .3, gd(-3)), (HIT + 4, 1.25, gd(-3), (0, 0, -30)), (HIT + 9, 1.6, gd(-3), (0, 0, -60)), (HIT + 12, 0, gd(-3), (0, 0, -70)))
for i in range(6):
    a = 2 * pi * i / 6 + .4
    d = A(cos(a), sin(a), .6)
    show(K, f'fx_spark{i}', (HIT, .4, ed, (0, 0, 0)), (HIT + 5, 1.2, at_(END + d * .75), (200, 100, 60 * i)), (HIT + 11, 1.0, at_(END + d * 1.15 + A(0, 0, -.10)), (420, 200, 60 * i)), (HIT + 17, 0, at_(END + d * 1.35 + A(0, 0, -.75)), (620, 300, 60 * i)))
clip('attack', ATT, M_, W_K, K, whirl, hit=HIT)

# ---- defend: the wings shut before it, and the engraved lid of the watch snaps to
DEF, GA, GB = 68, 13, 47


def lids(a, f, c):
    k = curve(f, {0: 0, 6: 0, GA: 1.04, GA + 2: 1, GB: 1, GB + 9: 0, DEF: 0})
    if k <= .02:
        return
    j = math.exp(-((f - 28) / 2.0) ** 2) - .35 * math.exp(-((f - 33) / 2.2) ** 2)
    for q, nm in ((1, 'fx_lidL'), (-1, 'fx_lidR')):
        a.put(nm, LM + A(q * LR, .12 * j + .06, 0), Quaternion(Vector((0, 0, 1)), math.radians(q * (-118 * (1 - k)))) , max(min(1.0, k * 1.6), 1e-4))


K = {}
h1 = at_(LM + A(0, -.24, .02))
show(K, 'fx_hit', (26, .4, h1, (75, 0, 0)), (28, 1.15, h1, (75, 0, 14)), (32, 0, h1, (75, 0, 24)))
show(K, 'fx_wave', (27, .35, h1, (85, 0, 0)), (31, 1.0, h1, (85, 0, 0)), (34, 1.35, h1, (85, 0, 0)), (36, 0, h1, (85, 0, 0)))
show(K, 'fx_ring', (GA - 2, .4, gd(-.1)), (GA + 2, 1.0, gd(-.1), (0, 0, 20)), (GB, 1.0, gd(-.1), (0, 0, 120)), (GB + 6, 0, gd(-.1), (0, 0, 140)))
shut = dict(p=(0, .05, -.10), rot=(12, 0, 0), nk=(10, 0), hd=(12, 0, 0), fan=(8, 1.2), foot=(.05, 0))
clip('defend', DEF, {6: dict(p=(0, .02, .01), rot=(-6, 0, 0), hd=(-2, 0, 0), jaw=(16,)), GA: {**shut, 'jaw': (0,)}, 26: shut, 29: {**shut, 'p': (0, .17, -.13), 'rot': (4, 0, 0)}, 36: shut, GB: shut, GB + 8: dict(foot=(.02, 0), jaw=(8,))},
     {6: 'OPEN', GA - 1: 'GUARD', GB: 'GUARD', GB + 12: 'MANTLE'}, K, lids, guard=(GA, GB))

# ---- summon: a closed watch; the key winds, the wings burst open, it calls the hour
SUMN = 62
tuck = dict(p=(0, .06, -.15), rot=(20, 0, 0), nk=(34, 0), hd=(66, 0, 0), fan=(14, .6), jaw=(0,), mi=(-300,), ho=(-55,), key=(0,), tail=(10,), foot=(.03, 0))
K = {}
c0 = at_(A(0, .55, 1.02))
show(K, 'fx_clock', (22, .2, c0, (90, 0, 0)), (27, 1.0, c0, (90, 0, 0)), (40, 1.03, c0, (90, 0, 0)), (47, 0, c0, (90, 0, 0)))
show(K, 'fx_h1', (22, .2, c0, (90, -220, 0)), (30, 1.0, c0, (90, 0, 0)), (40, 1.0, c0, (90, 0, 0)), (47, 0, c0, (90, 0, 0)))
show(K, 'fx_h2', (22, .2, c0, (90, -560, 0)), (31, 1.0, c0, (90, 0, 0)), (40, 1.0, c0, (90, 0, 0)), (47, 0, c0, (90, 0, 0)))
show(K, 'fx_gust', (23, .3, gd(0)), (28, 1.15, gd(0)), (34, 0, gd(0)))
show(K, 'fx_ring', (24, .3, gd(0)), (30, 1.1, gd(0), (0, 0, -30)), (40, 1.25, gd(0), (0, 0, -70)), (45, 0, gd(0), (0, 0, -80)))
for i in range(6):
    a = 2 * pi * i / 6 + .2
    o, d = A(0, .05, .8), A(cos(a), .4 * sin(a), .55 + .3 * (i % 2))
    show(K, f'fx_spark{i}', (24, .4, at_(o), (0, 0, 0)), (30, 1.1, at_(o + d * .85), (200, 100, 60 * i)), (37, 1.0, at_(o + d * 1.2 + A(0, 0, -.10)), (420, 200, 60 * i)), (44, 0, at_(o + d * 1.35 + A(0, 0, -.8)), (620, 300, 60 * i)))
clip('summon', SUMN, {0: tuck, 4: tuck, 18: {**tuck, 'key': (900,), 'p': (0, .06, -.165), 'mi': (-60,)}, 21: {**tuck, 'key': (900,), 'hd': (40, 0, 0)},
                      26: dict(p=(0, .0, .03), rot=(-14, 0, 0), nk=(-6, 0), hd=(-10, 0, 0), jaw=(28,), fan=(-10, 1.7), mi=(0,), ho=(0,), key=(1080,), tail=(-8,), foot=(.03, 0), fl=(0,)),
                      32: dict(fl=(8,), jaw=(30,)), 38: dict(p=(0, .0, .025), rot=(-12, 0, 0), hd=(-8, 0, 0), jaw=(24,), fan=(-10, 1.6), fl=(0,), nk=(-6, 0), mi=(0,), ho=(0,)),
                      45: dict(jaw=(0,), hd=(6, 0, 0)), 54: dict(p=(0, 0, -.02), rot=(12, 0, 0), foot=(0, 0), hd=(10, 0, 0)), SUMN: dict(key=(1080,))},
     {0: 'GUARD', 20: 'GUARD', 26: 'OPEN', 39: 'OPEN', 53: 'MANTLE'}, K)

CARD = dict(clip='defend', frame=6, yaw=20, pitch=5, zoom=1.12, shift=(.045, .02))

if __name__ == '__main__':
    print('triangles', sum(sum(len(f) - 2 for f in g.f) for g in m.parts))
    m.finish(card=CARD, ao_tint='#3a1c10', ao=0 if '--draft' in sys.argv else .5)
