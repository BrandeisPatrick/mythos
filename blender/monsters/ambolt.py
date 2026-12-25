"""Ambolt, Smith below the Mountain: a dwarf as broad as a door. Spectacle helm with a closed face, a great brown beard in two plaits, mail, a leather apron,
a wide iron belt of knotwork, a two-handed hammer with beast heads on its cheeks; and on his back, instead of a pack, the anvil.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Folk('ambolt', 'Ambolt, Smith below the Mountain', H=1.62, build=dict(mix=1.15, wide=1.52, legs=.80, jaw=1.0, heads=5.1, arm=1.10), deck='Norse', attribute='EARTH', type='Warrior', role='small', accent='#8fdcff',
         level=4, atk=1700, defense=1800, range='melee', reach=2.9,
         lore='He carries the anvil himself. An anvil, he says, that you have to come back to is a chair. Half the swords of the North were straightened over his shoulder, during the battle, while their owners waited.')
U, P, HC = m.U, m.P, m.HC
EMB, EMB1 = '#ff9a3c', '#ffd9a0'                                            # the warm light: embers in hammer and beard
m.hands(left=205, right=205)
for q in (1, -1):                                                        # the shaft lies in the closed fingers
    g_, a_, p_ = m.grip[q]
    m.grip[q] = (g_ + p_ * .02 * U, a_, p_)
yT = P['chest'][1]


def ring_(t, z0=None):
    """Round the trunk: metres to her left from the front, height."""
    return np.arctan2(t.wx, -(t.wy - yT)) * .30


def mail(t):
    iron(t, t.wz, .45, 1.25, (IR0, IR1, IR2))
    arm = smoothstep(np.abs(t.wx), .34, .40)
    u = np.where(arm > .5, np.arctan2(t.wy - yT, t.wz - P['shoulder'][2] + .1) * .12, ring_(t))
    v = np.where(arm > .5, -np.abs(t.wx) * 1.0, t.wz)
    r, rim, k = t.scales(u, v, .046, 1.15)
    t.shade(.75, rim, IR0).light(.34, smoothstep(r, .55, .95), ICE2).raise_(.006, r)


def cloth_(t):
    t.paint(t.ramp(t.wz, [(.05, BR0), (.5, BR1)])).shade(.4, t.hollow, NIGHT)


m.shell(lambda c: lo(c.headless, 140 - c.z, c.z - 80, 1.0 - c.fo * 1.0 if 0 else (1.02 - c.fo) * 24), .030, mat='metal', brush=mail, relax=4, share=.28)
m.shell(lambda c: lo(78 - c.z, c.leg + 4, c.z - 9), .025, mat='cloth', brush=cloth_, relax=6, share=.22, lift=lambda c: .04 * smoothstep(c.z, 20, 35) * smoothstep(c.z, 55, 40))


def glove(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, LE0), (1, LE1)])).shade(.5, t.hollow, NIGHT)


m.shell(lambda c: hi(c.hand, lo((c.fo - .90) * 24, c.arm)), .016, mat='skin', brush=glove, relax=1, share=.34)


def bracer(t):
    w, e = P['wrist'], P['elbow']
    d = unit(e - w)
    p = np.stack([np.abs(t.wx), t.wy, t.wz], 1) - w
    v = p @ d
    s1 = unit(np.cross(d, FRONT)); s2 = np.cross(d, s1)
    a = np.arctan2(p @ s1, p @ s2)
    iron(t, v, 0, .25, shoulder=.9)
    belt(t, a * .105, v - .115, .058, 3, count=(3, 2 * pi * .105), line=.012)
    band_(t, v, .012, .004, .014); band_(t, v, .215, .004, .014)


m.shell(lambda c: lo((c.fo - .30) * 24, (.98 - c.fo) * 24, c.arm), .075, mat='metal', brush=bracer, dens=1.3, relax=3, share=.7, lift=lambda c: .04 * smoothstep(c.fo, .7, .3))
boots(m, lambda t: (t.paint(t.ramp(t.wz, [(0, IR0), (.12, LE1), (.2, LE1)])), band_(t, t.wz, .135, .004, .014, BR3), t.shade(.5, t.hollow, NIGHT)), 1.45, 1., 900)

# ---------------------------------------------------------------- tunic, apron, belt
TUN = ('#3d5669', '#7f9bad')
n0 = len(m.parts)
m.skirt(99, 1.12, .50, pleats=9, deep=.030, off=.07, col=TUN, trim=None, nb=10, seg=72)
SK = m.parts[n0]


def tunic(t):
    r = np.arctan2(t.wx, -(t.wy - P['hips'][1])) * .42
    t.paint(t.ramp(t.wz, [(.45, ICE1), (.65, ICE2), (.85, ICE3)])).shade(.6, t.hollow, NIGHT)
    out = smoothstep(t.wx * t.n[:, 0] + (t.wy - P['hips'][1]) * t.n[:, 1], -.02, .03)
    z0 = SK.v[:, 2].min()
    belt(t, r, t.wz - z0 - .085, .062, 3, (BR2, BR3), BR0, .012, .006, area=out)
    t.paint(IR0, 1 - out)


m.mark(n0, tunic)
S = Skin(Geo(m.V, m.F[(m.C.arm[m.F] < 0).all(1)]))                          # the trunk alone
n0 = len(m.parts)
m.panel(0, 112, 2.0, 1.20, (LE0, LE1), trim=None, off=.155, flare=.30, tip=.25, mat='skin', thick=.035)


def apron(t):
    L_ = 2.0 * U
    v, x = t.z / L_, t.x
    w = .60 * U
    t.paint(t.ramp(v, [(0, LE1), (.6, '#5b3a25'), (1, LE0)])).light(.25, np.exp(-((v - .42) / .10) ** 2) * (np.abs(x) < w * .8), BR3)
    e = np.abs(np.abs(x) - w * .80)
    t.paint(BR3, t.soft(.007 - e) * (v < .90)).raise_(.004, t.soft(.007 - e) * (v < .9))
    front = t.y < .05
    beast(t, x - .015, -(t.z - L_ * .60), .27, (BR2, BR3), deep=.008, area=front * 1.)
    belt(t, x, t.z - L_ * .80, .055, 3, (BR2, BR3), LE0, .011, .006, area=front * (np.abs(x) < w * .80))
    t.shade(.5, t.hollow, NIGHT)


m.mark(n0, apron, 1.1)
a = np.linspace(0, 2 * pi, 26, endpoint=False)
bl = strap(S, [A(0, yT, m.M(A(0, 0, 1.005))[2])] * 26, [A(sin(x), -cos(x), 0) for x in a], .155, .065, .040, True, 3)


def belt_(t):
    iron(t, t.n[:, 2], -1, 1)
    belt(t, t.z, t.x, .076, 3, count=(8, bl.long), line=.013)


m.add(dens(bl.use('metal').brush(belt_), 1.3), bones=['hips', 'spine'], power=3)
R = .115
p, n, _ = m.spot(0, 100.5)
m.add(dens(brooch(R).brush(sign(R)).aim(p + n * .115, unit(n + UP * .15), UP), 1.7), 'hips')

# ---------------------------------------------------------------- helm and beard
zH = HC[2]


def dome(t):
    x, y, z = t.wx, t.wy - HC[1], t.wz - zH
    iron(t, z, -.12, .19, shoulder=.62, wide=.16)
    a = np.arctan2(y, z)
    belt(t, a * .185, x, .042, 2, line=.010, area=smoothstep(z, .02, .05) * 1., deep=.008)      # the band over the crown
    v = z - .035 - .01 * np.abs(x) / .15
    belt(t, np.arctan2(x, -y) * .19, v, .034, 2, line=.009, deep=.008, count=(12, 2 * pi * .19))
    P_ = Pad(t, y, z - .10, np.abs(t.n[:, 0]) > .3)
    shine(t, mark(t, P_, 0, .0, 0, .085, 0, .013))


def face(t):
    x, y, z = t.wx, t.wy - HC[1], t.wz - zH
    iron(t, z, -.20, .06, (IR1, IR2, IR3))
    for q in (1, -1):
        for i in range(4):                                               # slots to breathe through
            k = t.soft(.0050 - np.abs(np.abs(x) - .036 - .019 * i)) * t.soft(.022 - np.abs(z + .092 - .004 * i))
            t.paint('#05080c', k).raise_(-.004, k)
    k = t.band(z, -.056 + .20 * np.abs(x), .010)
    t.paint(PALE, k).raise_(.004, k)


F = helm_(m, dome, face, slant=.26)
BE = ('#5a2a12', '#b5612a', '#f2b468')
hair_ = fur(BE[0], BE[1], BE[2], strands=3, sheen=.40)
B0 = [m.bone('beard1', HC + A(0, -.42, -.36) * U, HC + A(0, -.62, -.95) * U, 'chest'), m.bone('beard2', HC + A(0, -.62, -.95) * U, HC + A(0, -.72, -1.75) * U, 'beard1')]
m.soft.append(dict(bones=B0, w=.42, gain=.7, amp=1.6, phase=.4, most=22))
L = []
rnd = np.random.default_rng(3)
for j, (n, l, dz, dy, w) in enumerate(((9, 1.55, -.34, -.33, .36), (8, 1.40, -.27, -.40, .34), (6, 1.10, -.22, -.45, .30))):
    for i in range(n):
        x = (i - (n - 1) / 2) / ((n - 1) / 2)
        o = HC + A(.40 * sin(x * 1.45), dy * cos(x * 1.25), dz + .14 * abs(x) ** 2) * U
        L.append(dict(p=o, n=unit(A(sin(x * 1.2), -cos(x * 1.0), .15)), d=unit(A(.10 * x, -.42 - .05 * j, -1)), l=l * U * (1 - .40 * abs(x) ** 1.6) * rnd.uniform(.92, 1.08), w=w * U, lift=.16, curl=.30, side=-.10 * x + rnd.uniform(-.05, .05)))
g = locks(L, .5)
k = smoothstep(HC[2] - .55 * U - g.v[:, 2], 0, .7 * U)
g.w = ('map', {'head': 1 - smoothstep(HC[2] - .30 * U - g.v[:, 2], 0, .35 * U), 'beard1': smoothstep(HC[2] - .30 * U - g.v[:, 2], 0, .35 * U) * (1 - k), 'beard2': smoothstep(HC[2] - .30 * U - g.v[:, 2], 0, .35 * U) * k}, 0)
m.add(dens(g.brush(hair_), .9))
for q in (1, -1):                                                        # two plaits with iron rings
    pts = [HC + A(q * .22, -.52, -.42) * U, HC + A(q * .25, -.86, -.85) * U, HC + A(q * .27, -.92, -1.35) * U, HC + A(q * .26, -.88, -1.85) * U]
    C = spline(pts, 10); s = np.linspace(0, 1, len(C))
    T, S1, N1 = frame_along(C, FRONT)
    tot = None
    for i in range(3):
        b0 = 2 * pi * (2.6 * s + i / 3)
        Q = C + S1 * (.075 * U * np.sin(b0))[:, None] + N1 * (.045 * U * np.sin(2 * b0))[:, None]
        t_ = tube(Q, np.interp(s, [0, .8, 1], [.080, .062, .05]) * U, 7, 1, sharp=180)
        t_.p0 = t_.p0 * [1, 1, 1]
        tot = t_ if tot is None else tot + t_
    tot.w = ('map', {'beard1': 1 - smoothstep(HC[2] - tot.v[:, 2], .9 * U, 1.3 * U), 'beard2': smoothstep(HC[2] - tot.v[:, 2], .9 * U, 1.3 * U)}, 0)

    def plaited(t):
        t.paint(t.ramp(np.clip(np.cos(t.z * 38) * .5 + .5, 0, 1), [(0, BE[0]), (.5, BE[1]), (1, BE[2])])).shade(.6, t.hollow, NIGHT)
    m.add(dens(tot.paint('#ffffff').use('hair').brush(plaited), .8))
    e = C[-1]
    m.add(lathe([(.070 * U, -.10 * U), (.118 * U, -.10 * U), (.125 * U, 0), (.118 * U, .10 * U), (.070 * U, .10 * U)], 16, 2, 180).move(*e).paint(EMB).use('glow:' + EMB), 'beard2')
    m.add(dens(locks([dict(p=e - UP * .06 * U, n=A(sin(b), -cos(b), 0), d=(0, 0, -1), l=.32 * U, w=.15 * U, lift=.15, curl=.1) for b in (0, 2.1, 4.2)]).brush(hair_), .7), 'beard2')

# ---------------------------------------------------------------- shoulders: one dome each, over a mantle of fur
Rp = .52 * U


def pad(t):
    r, a = np.hypot(t.x, t.y), np.arctan2(t.x, t.y)
    iron(t, t.z, 0, Rp * .8, (IR2, IR3, PALE1), shoulder=.70)
    t.paint(IR3, smoothstep(t.n[:, 2], .3, .8) * .6)
    s = np.arcsin(np.clip(r / Rp, 0, 1)) * Rp
    belt(t, a * .185, s - .195, .038, 2, count=(9, 2 * pi * .185), line=.010)
    knot(t, t.x, t.y, .095, ground=IR0)


for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    kk = np.linspace(0, 1.42, 9)
    g = lathe([(Rp * sin(v), Rp * .80 * cos(v)) for v in kk] + [((Rp - .02) * sin(v), (Rp - .02) * .8 * cos(v)) for v in kk[::-1]], 30, 1, 180).scale(1, 1.12, 1)
    m.add(dens(g.paint('#ffffff').use('metal').brush(pad), 1.3).aim(P['shoulder'] * [q, 1, 1] + A(q * .10, 0, -.06) * U, unit(A(q * .62, -.05, .78)), FRONT), 'upper' + n)
L = []
for j, (z, r, n, l) in enumerate(((134, 0, 13, .55), (138, 0, 11, .45))):
    for i in range(n):
        a = 2 * pi * (i + .5 * j) / n
        if abs(((a + pi) % (2 * pi)) - pi) < .45:
            continue
        p = m.torso(np.array([a]), z, np.array([.07 * U]))[0]
        o = A(sin(a), -cos(a), 0)
        L.append(dict(p=p, n=unit(o * .55 + UP), d=unit(o * 1.0 - UP * (.38 + .2 * j)), l=l * U * rnd.uniform(.9, 1.1), w=.40 * U, lift=.12, curl=.28, side=rnd.uniform(-.08, .08)))
g = locks(L).brush(fur(ICE0, ICE2, ICE4))
m.add(dens(g, .8), bones=['chest', 'neck'], power=3)

# ---------------------------------------------------------------- the anvil on his back
AN = m.torso(np.array([pi]), 121, np.array([.0]))[0] + A(0, .60 * U, .0)
m.bone('anvil', AN, AN + UP * .3, 'chest')
prof = [(-.36, .24), (.30, .24), (.30, .10), (.13, .02), (.13, -.16), (.25, -.24), (.25, -.36), (-.27, -.36), (-.27, -.24), (-.13, -.16), (-.13, .02), (-.36, .10)]
body_ = extrude([(x * 1.18, z) for x, z in prof], .30, .022, 1, 40)
horn = tube([(.30, 0, .165), (.45, 0, .165), (.60, 0, .18), (.70, 0, .205)], [(.12, .072), (.095, .062), (.055, .042), (.012, .012)], 16, 3, up=(0, 0, 1), sharp=180)


def anvil(t):
    top = t.n[:, 2] > .75
    iron(t, t.z, -.36, .26, (IR0, IR1, IR2), .92, .10)
    t.paint(PALE1, top * (t.z > .15) * .75)
    back = t.n[:, 1] > .5
    P_ = Pad(t, -t.x, t.z, back * 1.)
    belt(t, t.x, t.z - .172, .055, 3, line=.011, area=back * (np.abs(t.x) < .34) * 1.)
    belt(t, t.x, t.z + .302, .046, 2, line=.010, area=back * (np.abs(t.x) < .27) * 1.)
    knot(t, t.x, t.z + .07, .115, area=back * 1.)
    P2 = Pad(t, t.x, t.y, top * (t.z > .15) * 1.)                        # the sign on the face of the anvil, a mark of light on each side
    knot(t, t.x + .07, t.y, .140, deep=.010, area=top * (t.z > .15) * 1.)
    for i, x in ((0, -.31), (2, .16)):
        shine(t, mark(t, P2, (0, 4, 2)[i], x, 0, .17), mark(t, P2, (0, 4, 2)[i], x, 0, .17, width=.045))
    t.shade(.5, t.hollow, NIGHT)


for g in (body_, horn):
    m.add(dens(g.paint('#ffffff').use('metal').brush(anvil), 1.2).move(*AN), 'anvil')
for q in (1, -1):                                                        # the straps that carry it, over the shoulders to the belt
    h = [m.torso(np.array([x]), z, np.array([.065 * U]))[0] for x, z in ((q * 2.75, 120), (q * 2.5, 131))] + [m.M(A(q * .098, -.005, 1.40)) + UP * .045] + [m.torso(np.array([x]), z, np.array([.07 * U]))[0] for x, z in ((q * .75, 131), (q * .60, 120), (q * .55, 108), (q * .55, 101))]
    g = sweep(spline(h, 4), np.array([unit(x - A(0, yT, x[2] - .06)) for x in spline(h, 4)]), .045, .010, 0, 10)

    def st(t):
        t.paint(LE1); band_(t, t.x, 0, .034, .010, BR3, .003); t.shade(.5, t.hollow, NIGHT)
    m.add(g.paint('#ffffff').use('skin').brush(st), bones=['chest', 'spine', 'hips'], power=4)

# ---------------------------------------------------------------- the hammer
g_, ax, pn = m.grip[-1]
ax = unit(ax); side = unit(np.cross(ax, pn)); pn = np.cross(side, ax)
B = lambda x, y, z: g_ + side * x + pn * y + ax * z
LONG = 1.02
m.bone('hammer', B(0, 0, .1), B(0, 0, LONG), 'hand.R')


def shaft(t):
    oak(t, t.x, t.z, .2)
    for z in (-.10, -.48, .62):
        k = t.band(t.z, z + .10, .13)
        t.paint(LE1, k).raise_(.003, k)
        w = t.stripes(t.z + t.around('z') * .5, .030, .22) * k
        t.shade(.6, w, LE0)


rod_ = tube([(0, 0, -.60), (0, 0, .3), (0, 0, LONG + .02)], [.029, .030, .030], 12, 6, sharp=180).paint('#ffffff').use('stone').surface('smooth').brush(shaft)
rod_.v = g_ + np.outer(rod_.v[:, 0], side) + np.outer(rod_.v[:, 1], pn) + np.outer(rod_.v[:, 2], ax)
m.add(rod_, 'hammer')
hd = block((.62, .27, .27), 1, .035, 3)                                   # long axis = across the shaft
wv = np.abs(hd.v[:, 0]) / .31
hd.v[:, 1:] *= (1 - .20 * np.exp(-(wv / .38) ** 2))[:, None]              # a waist in the middle
hd.p0 = hd.v.copy()


def head_(t):
    x, y, z = t.x, t.y, t.z
    iron(t, z, -.14, .14, shoulder=.86, wide=.12)
    f = smoothstep(np.abs(x), .292, .300)
    v = np.where(np.abs(y) > np.abs(z), z, y)
    for q in (1, -1):
        beast(t, x * q - .120, v, .235, deep=.012, area=(1 - f) * (x * q > -.02) * (np.abs(v) < .125))
    knot(t, y, z, .11, area=f)
    band_(t, np.abs(x), .270, .012, .012, PALE, .006, 1 - f)
    c = np.hypot(y, z)
    t.paint(EMB, f * t.band(c, .101, .016)).paint(EMB1, f * t.soft(.022 - c))           # the faces of the hammer are still hot
    g = t.soft(.013 - np.abs(v)) * t.soft(np.abs(x) - .018) * 0 + t.band(np.abs(x), .245, .013) * (1 - f)
    t.paint(EMB, g).raise_(-.004, g)


hd.v = B(0, 0, LONG) + np.outer(hd.v[:, 0], pn) + np.outer(hd.v[:, 1], side) + np.outer(hd.v[:, 2], ax)
if np.linalg.det(np.array([pn, side, ax])) < 0:
    hd.f = [q[::-1] for q in hd.f]
m.add(dens(hd.paint('#ffffff').use('metal').brush(head_), 1.5), 'hammer')
m.add(brooch(.05, .5).paint(PALE).aim(B(0, 0, LONG + .13), ax, side), 'hammer')
m.add(brooch(.042, .5).paint(PALE).aim(B(0, 0, -.59), -ax, side), 'hammer')

# ---------------------------------------------------------------- posture
X = effects(m, hit=(0, -2.75, .35), ward=(0, -1.15, .95), R=.95, big=.8, ice=6, flakes=6)
LEFT = m.two(-1, -.38, -pn, (.7, .4, -.8))


def arms(p, at, along, palm=(.2, -.3, -1), pole=(-.9, .5, -.4)):
    m.hold(p, -1, at, along, palm, pole)
    m.place(p, 'arm.L', A(*at) - unit(along) * .38 + A(.05, 0, 0), (.8, .3, -.8))
    return p


Y = lambda k: k / U                                                      # metres -> heads
m.aim = 28000
READY = arms(m.fight(1, .14, .95, 14, 4), (-.27, -.40, .72), (-.86, -.22, .50), (.1, -1, -.2))
m.stance(READY)
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.play(n, 10, {0: READY}, {}, LEFT, **e)
else:
    BR = arms(m.fight(1, .10, .95, 16, 2), (-.28, -.40, .74), (-.85, -.20, .54), (.1, -1, -.2)); BR['head'] = (-4, 0, 10)
    m.play('idle', 90, {0: READY, 45: BR}, m.blink({}, 30, 70), LEFT, loop=True, step=3)

    ATT, HIT = 66, 28
    WIND = arms(m.fight(1, .30, .72, 34, -6, (0, .5)), (-.34, .04, 1.32), (-.25, .75, .62), (-1, 0, 0), (-1, .1, .3))
    LEAP = arms(m.fight(1, .10, .80, 10, -10, (0, Y(-.80))), (-.10, -.75, 1.95), (0, .55, .85), (-1, 0, 0), (-1, .2, .2))
    LEAP['hips']['loc'] = (0, -.75, .30)
    for l, d in (('leg.L', (.16, -1.10, .42)), ('leg.R', (-.20, -.55, .36))):
        m.place(LEAP, l, d, (.2 if l[-1] == 'L' else -.3, -1, .2), quat((38, 0, 0)))
    DOWN = arms(m.fight(1, .55, .95, 4, 20, (0, Y(-1.25))), (-.06, -1.80, .62), (0, -.97, -.24), (-1, 0, 0), (-.9, .3, .4))
    STAY = arms(m.fight(1, .52, .95, 4, 18, (0, Y(-1.25))), (-.06, -1.78, .64), (0, -.97, -.21), (-1, 0, 0), (-.9, .3, .4))
    LIFT = arms(m.fight(1, .25, .70, 12, 6, (0, Y(-.70))), (-.22, -1.02, .80), (-.55, -.65, .25), (-.4, -.8, 0))
    K = m.blink({}, 52)
    blow(m, K, HIT)
    whirl(m, K, 6, 24, .7, (0, -.2, 0))
    m.play('attack', ATT, {10: WIND, 14: WIND, 21: LEAP, HIT: DOWN, 40: STAY, 53: LIFT}, K, LEFT, hit=HIT)

    DEF, GA, GB = 64, 14, 46                                             # he turns the anvil to the blow
    ANV = arms(m.fight(1, .55, .72, -150, 16, (0, .1)), (-.20, .10, .70), (-.75, .35, .40), (0, -1, 0))
    BR_ = arms(m.fight(-1, .60, .80, 26, 14, (0, .15)), (-.24, -.52, .98), (-.93, .05, .30), (0, -1, -.2), (-1, .3, .1))
    KN = arms(m.fight(-1, .72, .82, 26, 18, (0, .45)), (-.24, -.40, .94), (-.93, .05, .30), (0, -1, -.2), (-1, .3, .1))
    K = m.blink({}, 30, shut=.3)
    guard_(m, K, GA, GB, 27)
    m.play('defend', DEF, {12: BR_, 25: BR_, 30: KN, 37: BR_, GB: BR_}, K, LEFT, guard=(GA, GB))

    SUM = 64                                                             # three steps of the hammer: he drops from the rock, the ground answers, he stands
    KNE = arms(m.fight(1, .80, .80, 6, 26), (-.08, -.62, .48), (-.10, -.93, -.24), (-1, 0, 0), (-.9, .3, .3))
    HIGH = arms(m.fight(1, .05, .66, 20, -8), (-.30, -.30, 1.62), (-.30, -.12, .95), (.2, -1, 0), (-1, .2, 0))
    FALL = arms(m.fight(1, .30, .70, 6, 4), (-.10, -.50, 1.75), (0, .35, .9), (-1, 0, 0), (-1, .2, .2)); FALL['hips']['loc'] = (0, 0, 1.0)
    for l, d in (('leg.L', (.18, -.20, 1.15)), ('leg.R', (-.20, .10, 1.05))):
        m.place(FALL, l, d, (.2 if l[-1] == 'L' else -.3, -1, .2), quat((30, 0, 0)))
    K = m.blink({}, 22, shut=.2)
    whirl(m, K, 1, 30, 1.1)
    blow(m, K, 10, (0, -1.35, .2), ice=True, stay=14)
    m.play('summon', SUM, {0: FALL, 10: KNE, 22: KNE, 38: HIGH, 46: HIGH, SUM: READY}, K, LEFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=32, pitch=8, zoom=1.12), ao_tint=NIGHT)
