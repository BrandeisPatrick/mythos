"""Skjalda, Keeper of the Chosen: a shield maiden of the North, tall and upright. Spectacle helm with two real wings, long brown braid, mail under a breastplate with the sign,
a mantle of white fur, a cape with an embroidered border, a round oak shield with a ring of interlace and four beast heads, a leaf-bladed spear with marks of light.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *
from norse import _stitch

m = Folk('skjalda', 'Skjalda, Keeper of the Chosen', H=2.12, build='f', deck='Norse', attribute='LIGHT', type='Warrior', role='medium', accent='#8fdcff', level=5, atk=2100, defense=2200, range='melee', reach=3.6,
         lore='She has carried many brave people off the field and never once asked who had won. The shield has four heads. They look the four ways a person can run, and so far nobody behind it has.')
U, P, HC = m.U, m.P, m.HC
m.hands(left=170, right=215)
yT = P['chest'][1]
zcm = lambda z: float(m.M(A(0, 0, z / 100))[2])


def mail(t):
    iron(t, t.wz, zcm(70), zcm(135), (IR1, IR2, IR3))
    arm = smoothstep(np.abs(t.wx), .24, .28) * (t.wz > zcm(90))
    d = unit(P['wrist'] - P['shoulder'])
    p = np.stack([np.abs(t.wx), t.wy, t.wz], 1) - P['shoulder']
    s1 = unit(np.cross(d, FRONT)); s2 = np.cross(d, s1)
    u = np.where(arm > .5, np.arctan2(p @ s1, p @ s2) * .062, np.arctan2(t.wx, -(t.wy - yT)) * .20)
    v = np.where(arm > .5, -(p @ d), t.wz)
    r, rim, k = t.scales(u, v, .042, 1.15)
    t.shade(.75, rim, IR0).light(.34, smoothstep(r, .55, .95), ICE3).raise_(.005, r)


def suit(t):
    t.paint(t.ramp(t.wz, [(0, IR0), (1.0, IR1)])).shade(.4, t.hollow, NIGHT)


m.shell(lambda c: lo(c.headless, 141.5 - c.z, c.z - 82, (1.0 - c.fo) * 24), .022, mat='metal', brush=mail, relax=3, share=.30)
m.shell(lambda c: lo(70 - c.z, c.leg + 4, c.z - 9.5), .016, mat='cloth', brush=suit, relax=3, share=.22)
m.shell(lambda c: hi(c.hand, lo((c.fo - .90) * 24, c.arm)), .014, mat='skin', brush=lambda t: (t.paint(LE1), t.shade(.5, t.hollow, NIGHT)), relax=1, share=.34)


# ---- breastplate: one smooth form, one band under the breast, the sign above it
def cuirass(t):
    z, x = t.wz, t.wx
    front = smoothstep(-t.n[:, 1], -.1, .15)
    iron(t, z, zcm(101), zcm(134), (IR1, IR2, IR3), .80, .12)
    a = np.arctan2(x, -(t.wy - yT)) * .19
    belt(t, a, z - zcm(107.2) - .10 * np.abs(a) ** 1.3, .040, 3, line=.010, deep=.008)
    for q in (1, -1):                                                    # two beast heads meet under the sign
        beast(t, -(a * q) + .165, z - zcm(115.5), .150, flip=1, deep=.007, area=front * (a * q > .035))
    t.shade(.4, t.hollow, NIGHT)


m.shell(lambda c: lo(c.z - 101.5 + 1.8 * np.exp(-(c.ax / 5) ** 2) * (c.y < 0), 133.5 - c.z - .09 * np.maximum(c.ax - 7, 0) ** 1.4, c.trunk + .5), .070, mat='metal', brush=cuirass, dens=1.3, relax=12, share=.5)
p, n, _ = m.spot(0, 124.5)
R = .088
m.add(dens(brooch(R).brush(sign(R)).aim(p + n * .060, unit(n * [1, 1, .3]), UP), 1.7), 'chest')


def limb_band(up, lo_, w0, half, R_, top):
    d = unit(P[up] - P[lo_]); s1 = unit(np.cross(d, FRONT)); s2 = np.cross(d, s1)

    def fn(t):
        p = np.stack([np.abs(t.wx), t.wy, t.wz], 1) - P[lo_]
        v = p @ d
        a = np.arctan2(p @ s1, p @ s2)
        iron(t, v, 0, top, (IR1, IR2, IR3), .85)
        belt(t, a * R_, v - w0, half, 3, count=(3, 2 * pi * R_), line=.010, deep=.007)
        for e in (.018, top - .015):
            band_(t, v, e, .002, .011)
        t.shade(.5, t.hollow, NIGHT)
    return fn


m.shell(lambda c: lo((c.fo - .28) * 24, (.98 - c.fo) * 24, c.arm), .050, mat='metal', brush=limb_band('elbow', 'wrist', .085, .040, .058, .19), dens=1.3, relax=3, share=.6, lift=lambda c: .035 * smoothstep(c.fo, .6, .3))
m.shell(lambda c: lo((c.sh - .02) * 37 + 2.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.92 - c.sh) * 37, c.leg), .042, mat='metal', brush=limb_band('knee', 'ankle', .27, .045, .068, .47), dens=1.1, relax=4, share=.5)
boots(m, lambda t: (iron(t, t.wz, 0, .17, (IR0, IR1, IR3), .7), band_(t, t.wz, .115, .004, .013), t.shade(.5, t.hollow, NIGHT)))

# ---------------------------------------------------------------- skirt of the tunic, belt, cape
n0 = len(m.parts)
m.skirt(100, 2.05, .56, gap=0, pleats=11, deep=.035, off=.05, col=(ICE1, ICE2), trim=None, nb=12, seg=84, hem=lambda a: 1 + .10 * abs(sin(a)))
SK = m.parts[n0]
zS = float(SK.v[:, 2].min())


def skirt_(t):
    r = np.arctan2(t.wx, -(t.wy - P['hips'][1])) * .38
    z = t.wz - zS - .055 * (1 - np.abs(np.sin(np.arctan2(t.wx, -(t.wy - P['hips'][1]))))) * 1.0
    t.paint(t.ramp(t.wz, [(zS, ICE1), (zS + .25, ICE2), (zS + .55, ICE3)])).shade(.6, t.hollow, NIGHT)
    out = smoothstep(t.wx * t.n[:, 0] + (t.wy - P['hips'][1]) * t.n[:, 1], -.02, .03)
    belt(t, r, z - .085, .052, 3, (BR2, BR3), BR0, .010, .006, area=out)
    t.paint(IR1, 1 - out)


m.mark(n0, skirt_)
S = Skin(Geo(m.V, m.F[(m.C.arm[m.F] < 0).all(1)]))
a = np.linspace(0, 2 * pi, 24, endpoint=False)
bl = strap(S, [A(0, yT, zcm(100.5))] * 24, [A(sin(x), -cos(x), 0) for x in a], .095, .040, .028, True, 3)


def belt_(t):
    t.paint(LE1).shade(.5, t.hollow, NIGHT)
    band_(t, t.x, 0, .040, .010, BR3, .004)
    b, _ = t.spots(.10, .014, 1, vary=0, jitter=0, on=(t.z, 0 * t.z + .05, t.x + .05))
    t.paint(PALE, b).raise_(.006, b)


m.add(bl.use('skin').brush(belt_), bones=['hips', 'spine'], power=3)
p = m.torso(np.zeros(1), 100.5, np.array([.075]))[0]
m.add(dens(brooch(.062).brush(sign(.062)).aim(p, FRONT, UP), 1.7), 'hips')
CW, CF, CL = 1.10, .85, 4.75
n0 = len(m.parts)
m.cape((NIGHT, ICE0), CL, CW, CF, 5, None, 132, inside=IR1, off=.30)
CP = m.parts[n0]
zC0, zC1 = float(CP.v[:, 2].max()), float(CP.v[:, 2].min())


def cape_(t):
    q = np.clip((zC0 - t.wz) / (zC0 - zC1), 0, 1)
    w = (CW * .66 + CF * q ** .8) * U
    back = smoothstep(t.n[:, 1], -.10, .10)
    t.paint(t.ramp(q, [(0, ICE3), (.35, ICE2), (.75, ICE1), (1, ICE0)])).shade(.7, t.hollow, NIGHT)
    t.shade(.32, smoothstep(np.cos(t.wx / w * 5 * pi), .2, -.9) * smoothstep(q, .1, .5), NIGHT)
    e = w - np.abs(t.wx)
    low = t.wz - zC1
    hem = low < e
    s, d = np.where(hem, t.wx, t.wz), np.where(hem, low, e)
    belt(t, s, d - .095, .070, 3, (BR2, BR3), BR0, .012, .007, area=back)
    k = t.band(d, .012, .016) * back
    t.paint(PALE1, k)
    knot(t, t.wx, t.wz - (zC0 - .74), .215, ground=NIGHT, deep=.008, area=back)
    P_ = Pad(t, -t.wx, t.wz - (zC0 - 1.115), back * (np.abs(t.wx) < .3))
    for i, x in enumerate((-.15, 0, .15)):
        shine(t, mark(t, P_, (3, 0, 5)[i], x, 0, .17, 0, .022), mark(t, P_, (3, 0, 5)[i], x, 0, .17, 0, .045), deep=.002)
    t.paint(IR1, (1 - back)).shade(.4, t.hollow * (1 - back), NIGHT)


m.mark(n0, cape_, 1.15)

# ---------------------------------------------------------------- helm, wings, braid
zH = HC[2]


def dome(t):
    x, y, z = t.wx, t.wy - HC[1], t.wz - zH
    iron(t, z, -.12, .17, (IR1, IR2, IR3), shoulder=.66, wide=.14)
    a = np.arctan2(y, z)
    belt(t, a * .16, x, .034, 2, line=.008, area=smoothstep(z, .02, .045), deep=.007)
    belt(t, np.arctan2(x, -y) * .15, z - .032, .028, 2, line=.008, deep=.007, count=(11, 2 * pi * .15))


def face(t):
    x, z = t.wx, t.wz - zH
    iron(t, z, -.16, .05, (IR2, IR3, ICE1))
    for q in (1, -1):
        for i in range(4):
            k = t.soft(.0040 - np.abs(np.abs(x) - .030 - .015 * i)) * t.soft(.017 - np.abs(z + .082 - .004 * i))
            t.paint('#05080c', k).raise_(-.004, k)
    k = t.band(z, -.050 + .22 * np.abs(x), .008)
    t.paint(PALE, k).raise_(.004, k)


F = helm_(m, dome, face, slant=.34)
m.gorget((IR1, IR3), 1, high=140.6, point=2.0, trim=PALE1, mat='metal')


def feather(t):
    _, q, x = strandwise(t)
    t.paint(t.ramp(q, [(0, ICE1), (.35, ICE3), (.85, '#f6fafb'), (1, ICE1)]))
    b = np.cos((q * 26 - np.abs(x) * 3.2) * 2.0)                         # barbs that run out from the shaft
    t.shade(.22, smoothstep(b, .2, .9) * (np.abs(x) > .10), NIGHT).raise_(.003, b * (np.abs(x) > .1))
    s = smoothstep(np.abs(x), .12, .05)
    t.paint(PALE1, s).raise_(.006, s)
    t.shade(.5, smoothstep(np.abs(x), .75, 1.0) * .6, NIGHT).shade(.6, t.hollow, NIGHT)


for q in (1, -1):
    W = []
    o = HC + A(q * .45, .02, .06) * U
    for i, (el, l, w) in enumerate(((78, .98, .25), (60, 1.10, .26), (42, 1.04, .25), (24, .86, .23), (6, .64, .20))):
        e = math.radians(el)
        d = unit(A(q * .30, cos(e), sin(e)))
        W.append(dict(p=o + A(q * (.02 + .012 * i), .05 * i - .06, .05 - .045 * i) * U, n=unit(A(q, -.10, .15)), d=d, l=l * U, w=w * U, th=.018 * U + .004, lift=.10, curl=.16, side=q * .13))
    for i, (el, l) in enumerate(((68, .50), (42, .52), (16, .42))):       # coverts
        e = math.radians(el)
        W.append(dict(p=o + A(q * .075, .06 * i - .05, .02 - .05 * i) * U, n=unit(A(q, -.10, .1)), d=unit(A(q * .25, cos(e), sin(e))), l=l * U, w=.21 * U, th=.018 * U + .004, lift=.10, curl=.16, side=q * .13))
    g = locks(W, .62, 8, melt=.25)
    m.add(dens(g.use('bone').brush(feather), 1.2), 'head')
    m.add(dens(brooch(.13 * U).brush(sign(.13 * U)).aim(HC + A(q * .50, -.04, .03) * U, unit(A(q, -.25, .10)), UP), 1.5), 'head')
BR = (BR0, '#7d4a28', '#d9a868')
C = spline(np.array([HC + A(0, .40, -.10) * U, HC + A(.12, .70, -.55) * U, HC + A(.24, .84, -1.0) * U, HC + A(.26, .92, -1.5) * U, HC + A(.24, 1.02, -1.95) * U]), 12)
s = np.linspace(0, 1, len(C))
_, S1, N1 = frame_along(C, A(0, 1, 0))
tot = None
for i in range(3):
    b0 = 2 * pi * (2.7 * s + i / 3)
    Q = C + S1 * (.115 * U * np.sin(b0) * (1 - .3 * s))[:, None] + N1 * (.060 * U * np.sin(2 * b0))[:, None]
    g = tube(Q[::2], (np.interp(s, [0, .1, .8, 1], [.10, .125, .095, .06]) * U)[::2], 8, 1, sharp=180)
    tot = g if tot is None else tot + g
BB = m.chain('braid', [C[0], C[12], C[24], C[36], C[-1]], 'head')
m.soft.append(dict(bones=BB, w=.42, gain=.8, amp=1.8, phase=.6, most=26))


def plaited(t):
    b = np.cos(t.z * 34)
    t.paint(t.ramp(np.clip(b * .5 + .5, 0, 1), [(0, BR[0]), (.5, BR[1]), (1, BR[2])]))
    c = np.cos(np.arctan2(t.x, t.y) * 6 + t.z * 20)
    t.shade(.3, smoothstep(c, .2, .9), NIGHT).raise_(.003, c).shade(.6, t.hollow, NIGHT)


m.add(dens(tot.paint('#ffffff').use('hair').brush(plaited), .8), bones=BB, power=5)
m.add(lathe([(.09 * U, -.09 * U), (.145 * U, -.09 * U), (.155 * U, 0), (.145 * U, .09 * U), (.09 * U, .09 * U)], 16, 2, 180).move(*C[-1]).paint(PALE1).use('metal'), BB[-1])
m.add(dens(locks([dict(p=C[-1] - UP * .05 * U, n=A(sin(b), -cos(b), 0), d=(0, .1, -1), l=.42 * U, w=.17 * U, lift=.14, curl=.1) for b in (0, 1.57, 3.14, 4.71)]).brush(fur(*BR)), .7), BB[-1])

# ---------------------------------------------------------------- the mantle of white fur
L = []
rnd = np.random.default_rng(5)
for j, (r0, dz, n, l) in enumerate(((.66, -.02, 17, .92), (.42, .16, 14, .82))):
    for i in range(n):
        a = 2 * pi * (i + .5 * j) / n
        a_ = ((a + pi) % (2 * pi)) - pi
        if abs(a_) < .50 - .12 * j:
            continue
        o = A(sin(a) * r0 * 1.28, 0, 0) * U + A(0, P['neck'][1] - r0 * .80 * cos(a) * U, 0)
        z = P['shoulder'][2] + (.20 + dz - .16 * abs(sin(a)) * (j == 0)) * U
        out = unit(A(sin(a) * 1.1, -cos(a), 0))
        L.append(dict(p=A(o[0], o[1], z), n=unit(out * .7 + UP), d=unit(out - UP * (.30 + .22 * abs(sin(a)))), l=l * U * rnd.uniform(.92, 1.1), w=.44 * U, th=.12 * U, lift=.10, curl=.34, side=rnd.uniform(-.08, .08)))
g = locks(L).brush(fur(ICE1, ICE4, '#ffffff', strands=3))
xs = np.abs(g.v[:, 0]) / U
wa = smoothstep(xs, .75, 1.25) * .75
g.w = ('map', {'chest': 1 - wa, 'upper.L': wa * (g.v[:, 0] > 0), 'upper.R': wa * (g.v[:, 0] <= 0)}, 0)
m.add(dens(g, .75))

# ---------------------------------------------------------------- the shield: a bone of its own on the forearm, turned by hand in every frame
RS = .50
SC = P['elbow'] * .35 + P['wrist'] * .65
m.bone('shield', SC, SC + FRONT * .3, 'fore.L')                            # modelled looking forwards (-Y)


def shield(t):
    x, z = t.x, t.y                                                      # the disc looks along its own +Z
    r, a = np.hypot(x, z), np.arctan2(x, z)
    back = smoothstep(-t.z, -.012, .012) * 0
    oak(t, x, z, .135)
    t.shade(.35, smoothstep(r, .25, .54) * .8, NIGHT)
    rim = t.soft(r - RS * .915)
    iron_ = t.ramp(r, [(RS * .9, IR1), (RS, IR2)])
    t.paint(iron_, rim)
    c = 2 * pi * RS * .765
    belt(t, (a / (2 * pi) + .5) * c, r - RS * .765, .072, 3, count=(8, c), line=.013, deep=.011)
    k = np.maximum(t.band(r, RS * .925, .012), t.band(r, RS * .985, .014))
    t.paint(PALE, k).raise_(.006, k)
    for i in range(4):
        b = i * pi / 2 + pi / 4
        beast(t, x - .292 * sin(b), z - .292 * cos(b), .175, ground=IR0, turn=math.degrees(-b), deep=.010)
    ir = t.soft(RS * .30 - r)
    t.paint(t.ramp(r, [(0, IR3), (RS * .3, IR1)]), ir)
    knot(t, x, z, RS * .27, deep=.012)


g = lathe([(0, -.012), (RS * .97, -.012), (RS * 1.01, .002), (RS * .97, .020), (RS * .60, .048), (RS * .30, .062), (RS * .26, .085), (RS * .14, .125), (0, .140)], 48, 2, 180)
m.add(dens(g.paint('#ffffff').use('stone').surface('smooth').brush(shield), 1.35).aim(SC + FRONT * .185, FRONT, UP), 'shield')

# ---------------------------------------------------------------- the spear
g_, ax, pn = m.grip[-1]
ax = unit(ax); side = unit(np.cross(ax, pn)); pn = np.cross(side, ax)
M3 = np.array([side, pn, ax])
place_ = lambda g: (setattr(g, 'v', g_ + g.v @ M3), g)[1]
m.bone('spear', g_, g_ + ax * 1.2, 'hand.R')


def shaft(t):
    oak(t, t.x, t.z, .3)
    for z in (-.03, 1.10):
        k = t.band(t.z, z, .20)
        t.paint(LE1, k).raise_(.002, k).shade(.6, t.stripes(t.z + t.around('z') * .5, .030, .22) * k, LE0)


def blade(t):
    x, z = t.x, t.z - 1.30
    iron(t, np.abs(x), .10, 0, (PALE, ICE3, ICE2))
    e = np.interp(z, [0, .10, .24, .40, .62], [.030, .060, .088, .064, 0])
    t.paint(ICE4, t.soft(np.abs(x) - e * .72))
    k = t.soft(e * .60 - np.abs(x)) * t.soft(z - .05) * t.soft(.44 - z)
    t.paint(IR1, k).raise_(-.004, k)
    P_ = Pad(t, x, z)
    for i, z0 in enumerate((.13, .245, .355)):
        shine(t, mark(t, P_, (3, 0, 4)[i], 0, z0, .085, 0, .012))


m.add(place_(tube([(0, 0, -.98), (0, 0, 0), (0, 0, 1.24)], [.0165, .0185, .0175], 10, 5, sharp=180).paint('#ffffff').use('stone').surface('smooth').brush(shaft)), 'spear')
q_ = np.linspace(0, 1, 18)
bz = np.interp(q_ * .62, [0, .10, .24, .40, .62], [.030, .060, .088, .064, .002]); bz = np.convolve(np.pad(bz, 1, 'edge'), [.25, .5, .25], 'valid'); bz[-1] = .002
rows = [np.stack([bz[i] * np.array([-1, -.35, 0, .35, 1, .35, 0, -.35]), .016 * (1 - q_[i] ** 3) * np.array([0, .7, 1, .7, 0, -.7, -1, -.7]), np.full(8, 1.30 + .62 * q_[i])], 1) for i in range(18)]
g = _stitch(rows, True, 40)
m.add(dens(place_(g.paint('#ffffff').use('metal').brush(blade)), 1.6), 'spear')
m.add(place_(lathe([(.017, 1.14), (.030, 1.15), (.034, 1.20), (.030, 1.30), (.018, 1.36)], 14, 2, 180).paint(PALE1).use('metal')), 'spear')
m.add(place_(tube([(0, 0, -.96), (0, 0, -1.04), (0, 0, -1.14)], [.022, .020, .002], 10, 3, sharp=180).paint(PALE1).use('metal')), 'spear')

# ---------------------------------------------------------------- posture
X = effects(m, hit=(0, -3.6, 1.25), ward=(0, -1.35, 1.25), R=1.2, big=1.0)
SH = {}


def wall(tr_):
    """live(): turns the shield to look along (yaw, pitch) in degrees: 0 0 is straight ahead."""
    f_ = track(tr_)

    def live(a, f):
        y, p = f_(f)[:2]
        a.turn('shield', quat((0, 0, y)) @ quat((p, 0, 0)))
    return live


def arms(p, spear, along, left, palm=(1, 0, 0), pole=(-.9, .5, -.5), lpole=(.8, .4, -.7)):
    m.hold(p, -1, spear, along, palm, pole)
    m.place(p, 'arm.L', left, lpole)
    return p


Y = lambda k: k / U
m.aim = 40000
READY = arms(m.fight(1, .10, .70, 26, 2), (-.44, -.24, 1.22), (-.10, -.26, 1), (.30, -.50, 1.28))
SR = (14, -4)
m.stance(READY)
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.play(n, 10, {0: READY}, {}, wall({0: SR, 10: SR}), **e)

else:
    BR_ = arms(m.fight(1, .07, .70, 28, 1), (-.445, -.24, 1.235), (-.12, -.24, 1), (.30, -.51, 1.30)); BR_['head'] = (-3, 0, 14)
    m.play('idle', 100, {0: READY, 50: BR_}, m.blink({}, 30, 76), wall({0: SR, 50: (18, -6), 100: SR}), loop=True, step=3)

    ATT, HIT = 72, 34                                                    # she opens with the shield, steps through and thrusts
    BASH = arms(m.fight(1, .45, .95, 20, 10, (0, Y(-.45))), (-.46, .15, 1.42), (.05, -1, .02), (.10, -1.22, 1.42), (.2, 0, -1), (-1, .5, .1))
    DRAW = arms(m.fight(-1, .25, .55, 5, 4, (0, Y(-.70))), (-.48, -.05, 1.50), (.04, -1, -.02), (.30, -1.20, 1.38), (.2, 0, -1), (-1, .6, .1))
    LUNGE = arms(m.fight(-1, .85, 1.35, 52, 12, (0, Y(-1.15))), (-.02, -1.88, 1.30), (0, -1, -.03), (.62, -.62, 1.20), (.2, 0, -1), (-.8, .3, -.6))
    STAY = arms(m.fight(-1, .82, 1.35, 55, 12, (0, Y(-1.18))), (-.02, -1.94, 1.31), (.01, -1, -.01), (.62, -.60, 1.20), (.2, 0, -1), (-.8, .3, -.6))
    BACK = arms(m.fight(1, .25, .70, 20, 4, (0, Y(-.45))), (-.46, -.55, 1.24), (-.10, -.75, .55), (.30, -.86, 1.28))
    K = m.blink({}, 56)
    blow(m, K, HIT, stay=14)
    whirl(m, K, 10, 32, .85, (0, -.5, 0))
    m.play('attack', ATT, {12: BASH, 16: BASH, 24: DRAW, HIT: LUNGE, 45: STAY, 58: BACK}, K, wall({0: SR, 12: (0, 4), 17: (0, 4), 24: (14, 0), HIT: (62, 0), 45: (62, 0), 58: (20, -2), ATT: SR}), hit=HIT)

    DEF, GA, GB = 66, 14, 46
    KNL = arms(m.fight(1, .72, .90, 24, 14, (0, .1)), (-.46, -.05, .98), (-.02, -.85, .50), (.10, -.70, .98), (1, 0, .2))
    PUSH = arms(m.fight(1, .82, .92, 24, 18, (0, .35)), (-.46, .05, .94), (-.02, -.85, .50), (.10, -.58, .92), (1, 0, .2))
    K = m.blink({}, 28, shut=.3)
    guard_(m, K, GA, GB, 27)
    m.play('defend', DEF, {11: KNL, 25: KNL, 30: PUSH, 37: KNL, GB: KNL}, K, wall({0: SR, 11: (2, -6), 30: (2, -14), 37: (2, -6), GB: (2, -6), DEF: SR}), guard=(GA, GB))

    SUM = 72                                                             # she comes down out of the snow on one knee, stands, and strikes the spear on the ground
    AIR = arms(m.stand(1, 0, 1.0, 0), (-.46, -.20, 2.75), (-.10, -.45, .9), (.36, -.40, 2.70)); AIR['hips']['loc'] = (0, .1, 1.45)
    for l, d in (('leg.L', (.14, -.12, 1.62)), ('leg.R', (-.16, .30, 1.50))):
        m.place(AIR, l, d, (.2 if l[-1] == 'L' else -.3, -1, .2), quat((40, 0, 0)))
    LAND = arms(m.fight(1, .92, .80, 14, 24), (-.48, -.30, .86), (.0, -.30, .95), (.24, -.60, .72))
    UPR = arms(m.stand(-1, 4, 1.1, 0), (-.40, -.40, 1.62), (-.04, -.06, 1), (.42, -.34, 1.16))
    STR = arms(m.stand(-1, 4, 1.1, 0), (-.40, -.40, 1.155), (-.04, -.06, 1), (.42, -.34, 1.14))
    K = m.blink({}, 24, shut=.2)
    whirl(m, K, 1, 32, 1.2)
    show(m, K, 'fx_ring', (13, .2), (20, 1.3), (26, 1.7), (29, .02), (48, .02), (49, .15, (-.4, -.4, 0)), (56, .8, (-.4, -.4, 0)), (61, 1.1, (-.4, -.4, 0)), (63, .02, (-.4, -.4, 0)))
    m.play('summon', SUM, {0: AIR, 14: LAND, 24: LAND, 40: UPR, 48: STR, 58: STR, SUM: READY}, K, wall({0: (10, 0), 14: (8, -14), 24: (8, -14), 40: (30, 0), 58: (30, 0), SUM: SR}))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-30, pitch=4, zoom=.98), ao_tint=NIGHT)
