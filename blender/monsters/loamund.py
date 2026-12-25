"""Loamund, Gardener of the Last Row. A straw hat like a cart wheel with pressed flowers, a basket of long bones on his back, and a lantern spade that plants the dead."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('loamund', 'Loamund, Gardener of the Last Row', H=2.45, build='big', deck='Undead', role='medium', attribute='EARTH', type='Warrior', level=6, atk=2400, defense=2000, accent=TEAL,
         range='melee', reach=3.7, lore='He plants them in October, feet first, and covers them against the frost. By spring most of them have come up again.')
U, P = m.U, m.P
m.hands(left=125, right=125)
an, nk = P['ankle'], P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]


# ---------------------------------------------------------------- coat, linen apron with stripes, tall boots
def coat(t):
    cloth(t, .9, 2.15)
    arm = t.soft(np.abs(t.wx) - .33, .004)
    q = .085
    u, v = t.wx * (1 - arm) + arm * t.wz, t.wz * (1 - arm) + arm * t.wy
    t.light(.11, np.maximum(t.stripes(u, q * 2, .5), t.stripes(v, q * 2, .5)) * .8, INK4)      # a large quiet check
    f = (t.wy < 0) * 1.
    ap = f * t.soft(np.interp(t.wz, [z0, Z(118), Z(127)], [.27, .22, .155]) - np.abs(t.wx)) * t.soft(Z(126.5) - t.wz)
    apron(t, ap)
    st = f * t.soft(.024 - np.abs(np.abs(t.wx) - .125)) * (t.wz > Z(126))
    t.paint(BONE2, st)
    b = (1 - arm) * t.soft(.030 - np.abs(np.abs(t.wx) - .215)) * (t.wz > Z(112)) * (1 - ap)      # straps of the basket
    t.paint(BONE1, b).raise_(.008, b).shade(.4, (1 - arm) * t.soft(.036 - np.abs(np.abs(t.wx) - .215)) * (1 - b) * (t.wz > Z(112)) * (1 - ap), PLUM)


def apron(t, m_):
    t.paint(t.ramp(t.wz, [(.2, BONE1), (1.0, BONE2), (1.7, BONE3)]), m_)
    t.paint(TEAL1, m_ * t.stripes(t.wx, .165, .10) * .9).paint(INK2, m_ * t.stripes(t.wx + .034, .165, .045) * .8).shade(.5, m_ * t.hollow, PLUM)


m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 97), c.arm), 137.5 - c.z, (.80 - c.fo) * 25), .05, brush=coat, share=.34, relax=6)
m.shell(lambda c: lo(c.arm, (c.fo - .62) * 25, (1.12 - c.fo) * 25), .085, brush=lambda t: (t.paint(BONE2), t.shade(.35, t.stripes(t.wx, .06, .22), PLUM), t.shade(.4, t.hollow, PLUM)), share=.45)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .012, brush=lambda t: t.paint(INK2).shade(.5, t.hollow, VIOLET).light(.2, smoothstep(t.n[:, 2], .3, .9), INK4), share=.26, mat='skin')
m.shell(lambda c: lo(c.leg + 5, 92 - c.z, c.z - 9), .045, brush=lambda t: (cloth(t, 0, .9), t.paint(BONE2, t.band(t.wz, .62, .05)), t.paint(TEAL, t.band(t.wz, .575, .016))), share=.26, relax=5, mat='cloth')
shoe(m, .46, .21, .15, None)
n0 = len(m.parts)
m.skirt(z0=101, length=2.75, flare=.62, gap=0, pleats=9, deep=.035, off=.07, col=INK1, trim=None, line=False, nb=10, seg=64)


def tails(t):
    a = np.arctan2(t.wx, yw - t.wy)
    cloth(t, .2, 1.4)
    u = a * .36
    t.light(.11, np.maximum(t.stripes(u, .36 * 2 * pi / 14, .5), t.stripes(t.wz, .17, .5)) * .8, INK4)
    w = np.interp(t.wz, [.35, 1.3], [.88, .95])
    ap = t.soft((w - np.abs(a)) * .4) * t.soft(t.wz - .54 - .06 * np.abs(a))
    apron(t, ap)
    t.paint(TEAL1, ap * t.soft(.012 - np.abs(t.wz - .61 - .06 * np.abs(a)))).shade(.45, t.soft(.015 - np.abs((w - np.abs(a)) * .4)) * (1 - ap), VIOLET)
    pk = Pad(t, a * .36, t.wz, ap)                                        # a pocket with the sign on it
    t.paint(BONE3, pk.fill([(-.13, .76), (.13, .76), (.13, 1.0), (-.13, 1.0)], 1)).shade(.5, pk.line([(-.13, 1.0), (-.13, .76), (.13, .76), (.13, 1.0), (-.13, 1.0)], .010, res=1), PLUM)
    sign(t, a * .36, t.wz - .875, .17, area=ap, frame=INK2)


for p_ in m.parts[n0:]:
    p_.art, p_.dens = tails, 1.1
m.fit(dens(ring(1, .1, 40, section=[(-.02, -.06), (.02, -.055), (.03, 0), (.02, .055), (-.02, .06)], sharp=180).warp(lambda v: np.column_stack([v[:, 0] * .285, v[:, 1] * .235 + yw, v[:, 2] + z0 - .01])).paint('#ffffff').use('skin').brush(
    lambda t: (t.paint(INK1), t.paint(BONE2, t.soft(.06 - np.abs(t.wx)) * t.soft(.045 - np.abs(t.wz - z0 + .01)) * (t.wy < 0)), t.paint(INK1, t.soft(.036 - np.abs(t.wx)) * t.soft(.024 - np.abs(t.wz - z0 + .01)) * (t.wy < 0)))), 1.))

# ---------------------------------------------------------------- head: a striped scarf up to the eyes, a hat of bone-white straw
head_(m, lambda t, x, z: (t.paint(INK0), t.light(.10, smoothstep(z, .0, .4), INK4)), dens_=.8)
m.eyes(TEAL2, x=.185, z=.030, w=.098, h=.040, slant=.08, lift=.030)
sf = [(.135, -.10), (.215, -.04), (.255, .04), (.235, .10), (.255, .15), (.235, .235), (.215, .285), (.19, .285)]
fz = (m.HC[2] - .17 * U - nk[2]) / .285                                     # up to the bridge of the nose, no higher
sf = [(r, z * fz if z > 0 else z) for r, z in sf]
a = np.linspace(-pi, pi, 44, endpoint=False)
rows = [np.stack([(r + .010 * np.sin(a * 5 + i * 2)) * sin(a) * .98, nk[1] - .015 - (r + .010 * np.sin(a * 5 + i * 2)) * cos(a), nk[2] + z + .018 * cos(a + i)], 1) for i, (r, z) in enumerate(sf)]


def scarf(t):
    a = np.arctan2(t.wx, nk[1] - .015 - t.wy)
    k = np.floor(a / (2 * pi) * 12 + .5 + (t.wz - nk[2]) * 1.6).astype(int) % 3
    t.paint(t.pick((k + .5) / 3, [TEAL1, INK1, BONE2])).shade(.55, t.hollow, VIOLET)


g = rings(rows).paint('#ffffff').use('cloth').brush(scarf)
kk = np.repeat(np.linspace(0, 1, len(sf)), 44)
weigh(g, chest=np.clip(1 - kk * 2.2, 0, 1), head=np.clip(kk * 2.2 - .2, 0, 1) * (kk * 2.2 >= 1) + (kk * 2.2 < 1) * np.clip(kk * 2.2, 0, 1))
m.add(dens(g, 1.2))
HO = m.HC + A(0, .02, .22) * U
hat = lathe([(0, .33), (.10, .33), (.17, .30), (.205, .22), (.225, .10), (.245, .04), (.36, .015), (.52, -.015), (.655, -.06), (.665, -.075), (.52, -.040), (.36, -.012), (.22, .0), (.20, .05), (0, .08)], 56, 1, 180)
hat.p0 = hat.v.copy(); hat.p0[1 + 9 * 56:, 2] -= 1
fr_ = smoothstep(-hat.v[:, 1], .16, .50) * smoothstep(np.hypot(hat.v[:, 0], hat.v[:, 1]), .24, .55)      # the brim is pinned up in front
hat.v[:, 2] += .30 * fr_; hat.v[:, 1] += .20 * fr_; hat.v[1 + 9 * 56:, 1] -= .032 * fr_[1 + 9 * 56:]
hat.v[:, 2] += .020 * np.sin(np.arctan2(hat.v[:, 0], hat.v[:, 1]) * 3 + .6) * smoothstep(np.hypot(hat.v[:, 0], hat.v[:, 1]), .3, .65)


def straw(t):
    r, a = np.hypot(t.x, t.y), np.arctan2(t.x, t.y)
    up = 1. * (t.z > -.5)                                                 # the underside is marked in p0
    t.paint(t.ramp(r, [(.1, BONE3), (.4, BONE2), (.66, BONE1)])).paint(INK1, (1 - up))
    s = (r + .030 * a / (2 * pi) * 1.) / .060                             # one plait that runs round and round
    t.shade(.30, up * t.soft(.006 - np.abs(s - np.floor(s) - .5) * .060) * (r > .25), PLUM)
    t.paint(INK1, up * t.soft(.100 - np.abs(t.z - .100)) * (r < .262) * (r > .19) * (t.z < .215)).paint(TEAL, up * t.band(t.z, .175, .016) * (r < .26))
    P_ = Pad(t, t.x, t.y, up * (r > .27))
    for i in range(7):                                                    # pressed thistles and fern on the brim
        b = 2 * pi * i / 7 + .35
        d, n = A(math.sin(b), math.cos(b), 0), A(math.cos(b), -math.sin(b), 0)
        c = lambda u, v: tuple((d * u + n * v)[:2])
        big = i % 2 == 0
        L_ = .36 if big else .31
        t.paint(INK3, P_.line([c(.285, -.05), c(.40, .0), c(.27 + L_ * .78, .02)], .011))
        for j, u in enumerate((.36, .43, .50)[:3 if not big else 2]):
            for q in (1, -1):
                t.paint(INK3, P_.line([c(u, .0), c(u + .045, .055 * q)], .022, taper=.7))
        if big:
            t.paint(TEAL1, P_.dot(*c(.52, .012), .038)).paint(TEAL, np.maximum.reduce([P_.line([c(.54, .012), c(.615, .012 + s_)], .022, taper=.5) for s_ in (-.05, -.018, .018, .05)]))
    sign(t, t.x, -t.y, .20, area=up * (r < .17), frame=INK2)
    t.shade(.4, t.hollow, PLUM)


m.add(dens(hat.scale(.98).use('bone').brush(straw), 1.4).rot(-20, 4, 0).move(*(HO + A(0, .045, .045))), 'head')

# ---------------------------------------------------------------- the basket on his back: bones and dried thistles, a fan above his shoulders
m.bone('basket', (0, .36, Z(112)), (0, .42, Z(134)), 'chest')
BC = A(0, yw + .40, Z(101))
bk = lathe([(0, .0), (.15, .0), (.17, .02), (.215, .30), (.255, .52), (.275, .53), (.255, .55), (.235, .52), (.0, .42)], 28, 1, 180)


def wicker(t):
    a = np.arctan2(t.x, t.y)
    r = np.floor(t.z / .062)
    k = cos(a * 12 + pi * (r % 2))
    t.paint(t.ramp(t.z, [(0, INK2), (.5, INK3)])).light(.30, smoothstep(k, -.2, .9), BONE1).shade(.5, t.soft(.007 - np.abs(t.z / .062 - r - .5 + .5 * np.sign(.5 - (t.z / .062 - r))) * .062), VIOLET).raise_(.006, k)
    t.paint(BONE2, t.soft(t.z - .505)).paint(INK0, t.soft(.225 - np.hypot(t.x, t.y)) * (t.z > .35) * (t.n[:, 2] > .5))
    sign(t, -t.x, t.z - .26, .26, area=(t.y > 0) * 1.)


m.add(dens(bk.scale(1.15, .92, 1).use('cloth').brush(wicker), 1.2).rot(-6, 0, 0).move(*BC), 'basket')
bn = []
for x, y, tx, ty, L_, r in ((-.12, .08, -.62, .52, 1.00, .034), (.02, .12, .06, .66, 1.12, .036), (.14, .08, .66, .50, .94, .032), (-.05, .14, -.26, .80, .86, .030)):
    p = BC + A(x, y, .30); d = unit(A(tx, ty, 1))
    bn.append(longbone(p, p + d * L_, r, 1.8, 9, 2))
m.add(many(bn).brush(lambda t: bone(t, t.wz, 1.5, 2.6)), 'basket')
th = []
for x, y, tx, ty, L_ in ((.10, .12, .36, .62, 1.02), (-.09, .12, -.32, .60, 1.06), (.20, .08, 1.05, .42, .82), (-.19, .08, -1.05, .42, .84)):
    p = BC + A(x, y, .34); d = unit(A(tx, ty, 1)); e = p + d * L_
    th.append(tube([p, p + d * L_ * .5 + A(0, .02, 0), e], .013, 5, 2, sharp=180))
    h = lathe([(0, -.07), (.05, -.05), (.066, .0), (.045, .045), (.075, .13), (.060, .135), (0, .075)], 10, 1, 180).aim(e, d)
    h.p0 = h.p0 + [0, 0, 5]
    th.append(h)
m.add(many([x.paint('#ffffff').use('cloth') for x in th]).brush(lambda t: (t.paint(INK3), t.paint(t.ramp(t.z, [(4.92, INK2), (5.03, INK3), (5.05, TEAL), (5.14, TEAL2)]), t.z > 4))), 'basket')

# ---------------------------------------------------------------- the lantern spade; modelled upright, the grip of his right hand in the origin of its bone
O = A(*m.grip[-1][0])
LOW, TOP = 1.24, .80
m.bone('spade', O, O + UP * .5, 'root')
m.bone('lamp', O + A(-.24, 0, TOP - .03), O + A(-.24, 0, TOP - .30), 'spade')
sp = [tube([O - UP * (LOW - .40), O, O + UP * TOP], [.026, .024, .026], 9, 1, sharp=180), longbone(O + A(-.29, 0, TOP), O + A(.14, 0, TOP), .026, 1.7, 9, 2)]
m.add(many([s.paint('#ffffff').use('bone') for s in sp]).brush(lambda t: (bone(t, t.wz, O[2] - 1., O[2] + .9), t.paint(INK2, np.maximum.reduce([t.band(t.wz, O[2] + z, .030) * (np.abs(t.wx - O[0]) < .05) for z in (-.16, .34, .74)])))), 'spade')
bl = [(-.20, .52), (.20, .52), (.215, .30), (.17, .13), (0, -.10), (-.17, .13), (-.215, .30)]
bl = [(x * 1.12, z * 1.05) for x, z in bl]
BO = O - UP * LOW


def blade(t):
    x, z = t.wx - BO[0], t.wz - BO[2]
    t.paint(t.ramp(z, [(-.1, INK3), (.5, INK1)]))
    d, _ = t._way(x, z, np.array(bl), True, 1)
    t.paint(BONE3, t.soft(.026 - d) * (z < .46)).paint(INK4, t.soft(.034 - d) * t.soft(d - .026) * (z < .46))
    sign(t, x, z - .25, .27, area=(np.abs(t.n[:, 1]) > .4) * 1.)


m.add(dens(plate(bl, .035, .030, 3, 1, 180).move(*BO).use('metal').brush(blade), 1.4), 'spade')
m.add(lathe([(0, .0), (.040, .0), (.046, .08), (.034, .20), (0, .20)], 10, 2, 180).move(*(BO + UP * .48)).paint(INK2).use('metal'), 'spade')
LP = O + A(-.24, 0, TOP - .10)
lan = lathe([(0, .02), (.020, .02), (.030, -.01), (.105, -.065), (.110, -.085), (.075, -.090), (.075, -.30), (.105, -.305), (.110, -.34), (0, -.345)], 6, 1, 25)
cage = [lan]
for i in range(6):
    b = 2 * pi * i / 6
    cage.append(tube([(.090 * cos(b), .090 * sin(b), -.08), (.090 * cos(b), .090 * sin(b), -.31)], .011, 5, 1, sharp=180))
cage.append(ring(.030, .009, 12, 5, sharp=180).rot(90, 0, 0).move(0, 0, .045))
gl = lathe([(0, -.09), (.074, -.09), (.080, -.20), (.074, -.30), (0, -.30)], 12, 1, 180).move(*LP)
m.add(dens(gl.use('glow:' + TEAL).brush(lambda t: (t.paint(TEAL), t.paint(TEAL2, np.exp(-((t.wz - LP[2] + .21) / .06) ** 2)), t.paint(TEAL3, np.exp(-((t.wz - LP[2] + .21) / .032) ** 2)))), 1.2), 'lamp')
cg = many([c.paint('#ffffff').use('metal') for c in cage[1:]]).move(*LP)
m.add(cg.brush(lambda t: t.paint(BONE2)), 'lamp')
m.add(lathe([(0, .02), (.020, .02), (.030, -.01), (.115, -.065), (.118, -.090), (0, -.088)], 14, 1, 180).move(*LP).use('metal').brush(lambda t: t.paint(BONE2).paint(INK2, t.wz < LP[2] - .07)), 'lamp')
m.add(lathe([(0, -.30), (.115, -.30), (.118, -.34), (0, -.345)], 14, 1, 180).move(*LP).use('metal').brush(lambda t: t.paint(BONE2)), 'lamp')
m.soft.append(dict(bones=['lamp'], w=.45, gain=1., amp=2, axis=(1, .3, 0), most=50))

m.budget = 60000
HIT = A(0, -3.7, .5)
effects(m, hit=tuple(HIT), ward=(0, -1.15, 0), W=1.05, H=2.2, big=1.0, ribs=6, clods=7, pit=(1.5, 1.4), wisps=2, windows=1)

# ---------------------------------------------------------------- moves
two = m.two(-1, .30, m.grip[-1][2], (.75, .15, -.75))
cry = carried(m, 'spade')


def live(a, f):
    two(a, f)
    cry(a, f)


def pose(base, at, along, palm=(.75, -.15, .1), pole=(-.85, .35, -.55), head=(0, 0, 0)):
    p = base
    h = p['head'] if not isinstance(p['head'], dict) else p['head']['rot']
    p['head'] = tuple(np.add(h, head))
    m.hold(p, -1, at, unit(A(*along)), unit(A(*palm)), pole)
    m.hold(p, 1, A(*at) + unit(A(*along)) * .30, unit(A(*along)), unit(A(-.75, -.15, .1)), (.85, .35, -.55))
    return p


def ready(b=0., look=0):
    p = m.stand(1, -6, 1.05, look, .5)
    p['chest'] = (p['chest'][0] + 2 - b, *p['chest'][1:])
    return pose(p, (-.33, -.52, 1.30 + .004 * b), (.02, .04, 1), head=(-8 + b, 0, 0))


READY = ready()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 48: ready(1.5, 10), L: READY}, m.blink({}, 34, 84), live, loop=True, step=3)
H = 29
K = eyes_({}, (0, 1), (14, .5), (H - 3, .5), (H + 2, 1.3), (54, 1.1), (75, 1))
ribs_up(m, K, H + 3, 13)
crumbs(m, K, H, (0, -2.9, .08), 1.0, 1.0)
ring_(m, K, H, (0, -2.8, 0), 1.0, 15)
F = lambda deep, lean, y, turn=16: m.fight(1, deep, 1.0, turn, lean, (0, y / U))
UPS = pose(F(.14, -4, .10), (-.22, -.42, 1.78), (.06, .30, 1), head=(4, 0, 0))
UPS2 = pose(F(.16, -5, .12), (-.22, -.40, 1.82), (.06, .34, 1), head=(4, 0, 0))
STAB = pose(F(.42, 18, -.95), (-.16, -1.86, 1.02), (.03, .70, .74), head=(-8, 0, 0))
PRY = pose(F(.46, 6, -.90), (-.16, -1.66, .84), (.03, .96, .34), head=(-4, 0, 0))
m.play('attack', 78, {11: UPS, 20: UPS2, H: STAB, H + 3: STAB, H + 9: PRY, H + 21: PRY, 64: pose(m.stand(1, -4, 1.05, 0, .5), (-.33, -.54, 1.46), (.02, .10, 1)), 78: READY}, K, live, hit=H)
K = eyes_({}, (0, 1), (14, .5), (46, .5), (62, 1))
window_(m, K, 14, 46, 28)
GD = lambda y=0., d=.20: pose(F(d, 6, y, 10), (-.02, -.70 + y, 1.22), (.02, -.06, 1), head=(6, 0, 0))
m.play('defend', 63, {12: GD(), 27: GD(), 30: GD(.10, .28), 37: GD(), 46: GD(), 63: READY}, K, live, guard=(14, 46))
S = 66
K = eyes_({}, (0, .05), (42, .05), (49, 1.3), (S, 1))
open_grave(m, K, 1, 42)
crumbs(m, K, 14, (0, 0, .05), 1.2, .7)
crumbs_ = None
whisper(m, K, 40, (-.05, -.5, 1.0), .7, 24)
NAP = lambda s=0: pose(m.stand(1, -6 + s, 1.05, 0, .5), (-.33, -.52, 1.30), (.02, .04, 1), head=(20, 0, 0))
m.play('summon', S, {0: NAP(), 37: NAP(), 41: NAP(9), 44: NAP(-9), 47: NAP(6), 50: NAP(-3), 57: ready(-2), S: READY}, K, live, root={0: (0, 0, -3.3), 5: (0, 0, -3.25), 28: (0, 0, .03), 32: (0, 0, 0), S: (0, 0, 0)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=3, zoom=1.08), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
