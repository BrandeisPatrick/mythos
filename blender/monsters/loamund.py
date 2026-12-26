"""Loamund, Gardener of the Last Row. A tall quiet man in a coat down to the ground, thistles embroidered round its hem, a wide straw hat, a mask of white porcelain,
and one tool: a lantern spade as tall as he is. On his cloak grows what he has planted."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('loamund', 'Loamund, Gardener of the Last Row', H=2.60, build='m', deck='Undead', role='medium', attribute='EARTH', type='Warrior', level=6, atk=2400, defense=2000, accent=TEAL,
         range='melee', reach=3.7, lore='He plants them in October, feet first, and covers them against the frost. By spring most of them have come up again.')
U, P = m.U, m.P
m.hands(left=45, right=128)
an, nk = P['ankle'], P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]
RH = .54


def thistle(P_, x, y, s, turn=0., stem=1.):
    """A pressed thistle: -> (stem and leaves, cup, tuft)"""
    c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    R = lambda p: [((a * c - b * q) * s + x, (a * q + b * c) * s + y) for a, b in p]
    st = [P_.line(R([(0, 0), (.03, .35), (0, .72)]), .045 * s)]
    for k, b in ((1, .16), (-1, .30), (1, .44)):
        st.append(P_.fill(R([(0, b - .05), (k * .16, b - .02), (k * .34, b + .13), (k * .22, b + .10), (k * .20, b + .20), (k * .10, b + .10), (0, b + .06)]), 1))
    cup = P_.fill(R([(-.06, .70), (.06, .70), (.13, .80), (.085, .91), (-.085, .91), (-.13, .80)]), 4)
    tuft = np.maximum.reduce([P_.fill(R([(a * .5 - .018, .90), (a * .5 + .018, .90), (a * 1.7 + .012, 1.16 - abs(a) * .5), (a * 1.7 - .012, 1.16 - abs(a) * .5)]), 1) for a in (-.12, -.06, 0, .06, .12)])
    return np.maximum.reduce(st), cup, tuft


# ---------------------------------------------------------------- the coat: closed from the collar to the ground, one row of buttons, a hem of thistles
def coat(t):
    cloth(t, .9, 2.2)
    arm = t.soft(np.abs(t.wx) - .285, .004)
    f = (t.wy < 0) * (1 - arm)
    k = t.wz / .092
    t.shade(.5, f * t.soft(.006 - np.abs(t.wx - .055)), VIOLET)
    t.paint(BONE2, f * t.soft(.016 - np.hypot(t.wx, (k - np.floor(k) - .5) * .092)))
    for q in (1, -1):                                                      # seams that run from the shoulder into the skirt
        t.paint(INK3, f * t.soft(.005 - np.abs(t.wx - q * np.interp(t.wz, [z0, Z(133)], [.10, .17]))) * .9)


def skirt(t):
    u, v = t.x, t.z
    cloth(t, .0, 1.75)
    a = np.abs(u) / RH
    f = (a < .8) * 1.
    k = t.wz / .092
    t.shade(.5, (t.wy < 0) * t.soft(.006 - np.abs(t.wx - .055)), VIOLET)
    t.paint(BONE2, (t.wy < 0) * t.soft(.016 - np.hypot(t.wx, (k - np.floor(k) - .5) * .092)) * (v > .62))
    n = 12
    w = RH * 2 * pi / n
    x = u - np.round(u / w) * w
    P_ = Pad(t, x, v - .10, (v < .66) * 1.)
    st, cup, tuft = thistle(P_, 0, .02, .40)
    t.paint(INK4, st).paint(BONE2, cup).paint(TEAL2, tuft).raise_(.004, np.maximum.reduce([st, cup, tuft]))
    x2 = u - (np.floor(u / w) + .5) * w
    s2, c2, t2 = thistle(Pad(t, x2, v - .10, (v < .5) * 1.), 0, .02, .26)
    t.paint(INK4, s2 * .85).paint(BONE1, c2).paint(TEAL, t2)
    for z_, w_ in ((.055, .050), (.105, .010), (.640, .010)):
        t.paint(BONE3 if w_ > .02 else BONE2, t.band(v, z_, w_))


m.gown([(z0 + .03, .195, .145, yw), (z0 - .10, .235, .195, yw), (z0 - .5, .32, .29, .01), (.55, .425, .40, .02), (.02, RH, RH - .01, .04)], skirt, seg=78, pleats=9, deep=.016, nb=8, rows=12, tail=.10, dens_=1.2, from_=.30)
m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 98), c.arm), 137.5 - c.z, (.84 - c.fo) * 25), .050, brush=coat, share=.34, relax=6, lift=lambda c: .07 * smoothstep(c.fo, .35, .85) * smoothstep(c.arm, -1, 4))
m.shell(lambda c: lo(c.arm, (c.fo - .74) * 25, (1.12 - c.fo) * 25), .085, brush=lambda t: (t.paint(BONE3), t.paint(TEAL1, t.stripes(t.wx, .06, .14) * 0), t.shade(.4, t.hollow, PLUM)), share=.5)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM), share=.26, mat='skin')
# a high collar of ivory linen, folded over
a = np.linspace(-pi, pi, 44, endpoint=False)
rows = []
for r, z in ((.115, -.04), (.090, .0), (.092, .10), (.104, .150), (.125, .160), (.165, .085), (.200, .000), (.196, -.012), (.150, .055), (.108, .120)):
    g_ = np.exp(-(a / .24) ** 2)
    rows.append(np.stack([r * 1.06 * sin(a), nk[1] - .005 - r * cos(a), nk[2] + z - .035 * g_ * (z > .05) - .05 * g_ * (r > .15)], 1))
m.add(dens(rings(rows).paint('#ffffff').use('cloth').brush(lambda t: (t.paint(t.ramp(t.wz, [(nk[2] - .05, BONE1), (nk[2] + .12, BONE3)])), t.shade(.55, t.hollow, PLUM), t.paint(INK2, t.soft(.006 - np.abs(np.hypot(t.wx / 1.06, t.wy - nk[1] + .005) - .185)) * (t.wz < nk[2] + .06)))), 1.2), 'neck')


# ---------------------------------------------------------------- head: a still mask, dark hair, the straw hat set back so that the face stays free
def face(t, x, z):
    f = porcelain(t, x, z, wide=.112, high=.056, slant=.02)
    ln = lambda d, w: t.soft((w - np.abs(d)) * U)
    t.paint(INK1, f * ln(z - .112 - .06 * (np.abs(x) - .17), .008) * (np.abs(np.abs(x) - .175) < .10))
    t.paint(PLUM, f * ln(np.abs(x) - .345, .004) * .6)


head_(m, face)
m.eyes(TEAL2, x=.178, z=.004, w=.074, h=.024, slant=.0, lift=.022)
coif(m, lambda a, e: .035 + .06 * np.exp(-((e + .15) / .45) ** 2) * smoothstep(np.abs(a), 1., 1.8), line=lambda a: np.interp(a, [0, .8, 1.15, 1.35, 1.9, 3.2], [.70, .62, .25, -.35, -.62, -.70]))
hat = lathe([(0, .37), (.16, .37), (.29, .345), (.335, .27), (.365, .12), (.395, .035), (.56, .012), (.78, -.015), (.99, -.055), (1.005, -.075), (.78, -.045), (.56, -.018), (.36, -.012), (.33, .05), (0, .10)], 56, 1, 180).scale(U)
hat.p0 = hat.v.copy(); hat.p0[1 + 9 * 56:, 2] -= 1
hat.v[:, 1] *= np.where(hat.v[:, 1] < 0, .76, 1.05)                        # shorter before the face, longer behind


def straw(t):
    r, a = np.hypot(t.x, t.y) / U, np.arctan2(t.x, t.y)
    up = 1. * (t.z > -.5)
    t.paint(t.ramp(r, [(.1, BONE3), (.6, BONE2), (1.0, BONE1)])).paint(t.ramp(r, [(.4, INK1), (1., INK2)]), 1 - up)
    s = (r + .085 * a / (2 * pi)) / .085
    t.shade(.28, up * t.soft((.010 - np.abs(s - np.floor(s) - .5) * .085) * U) * (r > .42), PLUM)
    b = up * (r < .42) * (r > .30)
    t.paint(INK1, b * t.soft(.115 * U - np.abs(t.z - .125 * U))).paint(TEAL, b * t.band(t.z, .215 * U, .022 * U))
    t.paint(INK1, t.soft((.022 - np.abs(r - .975)) * U))
    sign(t, t.x, -t.y, .40 * U, area=up * (r < .29), frame=INK2)
    t.shade(.4, t.hollow, PLUM)


m.add(dens(hat.use('bone').brush(straw), 1.4).rot(-16, 4, 0).move(*(m.HC + A(0, .075, .30) * U)), 'head')

# ---------------------------------------------------------------- the cloak: ivory linen; a great thistle grows on it out of the sign
CZ = Z(134.5)


def cpos(u, k, o):
    a_ = u * (1.55 + .10 * k)
    r = .240 + .03 * k + .43 * k ** 1.2 + o
    f = .030 * k ** .7 * np.cos(u * 6 * pi)
    return np.stack([(r + f) * np.sin(a_) * 1.05, nk[1] + .015 + (r * .90 + f) * np.cos(a_) + .22 * k ** 2.2, CZ - k * (CZ - .03) - .035 * np.abs(u) * (1 - k)], -1)


def linen(t):
    W = .35 + .65 * t.z
    x, z = t.x * 1.12 * W, (1 - t.z) * (CZ - .03)
    out = (t.y < .5) * 1.
    t.paint(t.ramp(t.z, [(0, BONE1), (.25, BONE2), (.7, BONE3), (1, BONE2)]))
    for x0, y0, s, r in ((0, .74, 1.02, 0), (-.10, .70, .72, 24), (.10, .70, .72, -24), (-.17, .60, .50, 46), (.17, .60, .50, -46)):
        st, cup, tuft = thistle(Pad(t, x, z, out), x0, y0, s, r)
        t.paint(INK2, np.maximum(st, cup)).paint(TEAL1, tuft).raise_(.004, np.maximum(st, cup))
    b = t.soft(.245 - np.hypot(x, (z - .50) * .82))
    t.paint(INK1, b).paint(BONE3, t.soft(.008 - np.abs(np.hypot(x, (z - .50) * .82) - .220)))
    sign(t, -x, z - .50, .37, area=out)
    e = np.minimum(z, (1 - np.abs(t.x)) * 1.12 * W)
    t.paint(INK1, t.soft(.050 - e)).paint(TEAL, t.soft(.007 - np.abs(e - .068)))
    t.shade(.32, smoothstep(np.cos(t.x * 6 * pi), .2, -.9) * smoothstep(t.z, .12, .6), VIOLET)
    t.paint(t.ramp(t.z, [(0, INK2), (1, INK0)]), 1 - out).shade(.4, t.hollow, VIOLET)


cg = leaf_sheet(cpos, 41, 14, .018)
m.add(dens(hang(m, cg.brush(linen), cpos, 'chest', name='cl', most=24, amp=.8), 1.25))

# ---------------------------------------------------------------- the lantern spade; modelled upright, the grip of his right hand in the origin of its bone
O = A(*m.grip[-1][0])
LOW, TOP = 1.345, 1.12
m.bone('spade', O, O + UP * .5, 'root')
lx = -.25
m.bone('lamp', O + A(lx, 0, TOP - .03), O + A(lx, 0, TOP - .30), 'spade')
sp = [tube([O - UP * (LOW - .46), O, O + UP * TOP], [.030, .026, .026], 9, 1, sharp=180), tube([O + A(.03, 0, TOP - .20), O + A(-.02, 0, TOP + .02), O + A(-.13, 0, TOP + .11), O + A(-.235, 0, TOP + .06), O + A(lx, 0, TOP - .03)], [.018, .030, .030, .024, .012], 8, 4, sharp=180)]
m.add(many([s.paint('#ffffff').use('bone') for s in sp]).brush(lambda t: (bone(t, t.wz, O[2] - 1., O[2] + .9), t.paint(INK2, np.maximum.reduce([t.band(t.wz, O[2] + z, .05) * (np.abs(t.wx - O[0]) < .05) for z in (-.17, .17, .72)])), t.paint(TEAL, np.maximum.reduce([t.band(t.wz, O[2] + z, .013) * (np.abs(t.wx - O[0]) < .05) for z in (-.17, .17, .72)])))), 'spade')
bl = [(x * 1.35, z * 1.22) for x, z in ((-.20, .52), (.20, .52), (.215, .30), (.17, .13), (0, -.10), (-.17, .13), (-.215, .30))]
BO = O - UP * LOW


def blade(t):
    x, z = t.wx - BO[0], t.wz - BO[2]
    t.paint(t.ramp(z, [(-.1, INK3), (.6, INK1)]))
    d, _ = t._way(x, z, np.array(bl), True, 1)
    t.paint(BONE3, t.soft(.034 - d) * (z < .54)).paint(INK4, t.soft(.044 - d) * t.soft(d - .034) * (z < .54))
    sign(t, x, z - .30, .34, area=(np.abs(t.n[:, 1]) > .4) * 1.)


m.add(dens(plate(bl, .040, .035, 3, 1, 180).move(*BO).use('metal').brush(blade), 1.4), 'spade')
m.add(lathe([(0, .0), (.046, .0), (.054, .08), (.038, .24), (0, .24)], 10, 2, 180).move(*(BO + UP * .57)).paint(INK2).use('metal'), 'spade')
LP = O + A(lx, 0, TOP - .10)
k_ = 1.25
cage = [tube([(.090 * k_ * cos(b), .090 * k_ * sin(b), -.08 * k_), (.090 * k_ * cos(b), .090 * k_ * sin(b), -.31 * k_)], .013, 5, 1, sharp=180) for b in np.linspace(0, 2 * pi, 6, endpoint=False)]
cage.append(ring(.034, .010, 12, 5, sharp=180).rot(90, 0, 0).move(0, 0, .045))
gl = lathe([(0, -.09), (.074, -.09), (.080, -.20), (.074, -.30), (0, -.30)], 12, 1, 180).scale(k_).move(*LP)
m.add(dens(gl.use('glow:' + TEAL).brush(lambda t: (t.paint(TEAL), t.paint(TEAL2, np.exp(-((t.wz - LP[2] + .25) / .075) ** 2)), t.paint(TEAL3, np.exp(-((t.wz - LP[2] + .25) / .04) ** 2)))), 1.2), 'lamp')
m.add(many([c.paint('#ffffff').use('metal') for c in cage]).move(*LP).brush(lambda t: t.paint(BONE2)), 'lamp')
m.add(lathe([(0, .06), (.018, .05), (.030, -.01), (.115, -.065), (.120, -.090), (0, -.088)], 14, 1, 180).scale(k_).move(*LP).use('metal').brush(lambda t: t.paint(BONE2).paint(INK2, t.wz < LP[2] - .085)), 'lamp')
m.add(lathe([(0, -.30), (.115, -.30), (.120, -.34), (0, -.36)], 14, 1, 180).scale(k_).move(*LP).use('metal').brush(lambda t: t.paint(BONE2)), 'lamp')
m.soft.append(dict(bones=['lamp'], w=.45, gain=1., amp=2, axis=(1, .3, 0), most=50))

m.budget = 45000
HIT = A(0, -3.7, .5)
effects(m, hit=tuple(HIT), ward=(0, -1.15, 0), W=1.05, H=2.3, big=1.0, ribs=6, clods=7, pit=(1.6, 1.6), wisps=2, windows=1)

# ---------------------------------------------------------------- moves
cry = carried(m, 'spade')


def pose(at=(-.50, -.16, 1.33), along=(-.05, .04, 1), left=(.10, -.28, 1.50), lal=(-.55, -.40, .60), lpalm=(-.30, .92, .1), lean=0, turn=0, go=0., drop=0., head=(0, 0, 0), step=0., palm=(.92, -.2, .1), pole=(-.9, .4, -.6), lpole=(.95, .3, -.6)):
    """One hand on the spade, the other at rest on his breast."""
    p = {'hips': dict(rot=(lean * .4, -2, -6 + turn * .5), loc=(.03, go, -.02 - drop)), 'spine': (-2 + lean * .3, 2, -4 + turn * .25), 'chest': (1 + lean * .35, 1, -6 + turn * .25), 'neck': (2 - lean * .2, 0, -turn * .3), 'head': (-9 - lean * .5 + head[0], -2 + head[1], 14 + head[2] - turn * .5), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .10, .02 + go - q * step, an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, -1, A(*at) + A(0, go, 0), unit(A(*along)), unit(A(*palm)), pole)
    m.hold(p, 1, A(*left) + A(0, go, 0), unit(A(*lal)), unit(A(*lpalm)), lpole)
    return p


def both_(at, along, off=.42, **kw):
    """Both hands on the shaft."""
    al = unit(A(*along))
    return pose(at, along, tuple(A(*at) + al * off), along, (-.8, -.2, .1), **kw)


READY = pose()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 48: pose(at=(-.50, -.16, 1.338), lean=1.5, head=(3, 0, -7)), L: READY}, m.blink({}, 34, 84), cry, loop=True, step=3)
H = 29
K = eyes_({}, (0, 1), (14, .6), (H - 3, .6), (H + 2, 1.4), (54, 1.1), (78, 1))
ribs_up(m, K, H + 3, 13)
crumbs(m, K, H, (0, -2.9, .08), 1.0, 1.0)
ring_(m, K, H, (0, -2.8, 0), 1.0, 15)
UPS = both_((-.24, -.42, 1.80), (.06, .28, 1), lean=-3, turn=-6, go=.05, head=(2, 0, 0))
STAB = both_((-.14, -.90, 1.14), (.03, .66, .78), lean=14, turn=10, go=-.95, drop=.14, step=.25, head=(-2, 0, 0))
PRY = both_((-.14, -.72, .98), (.03, .93, .42), lean=8, turn=8, go=-.92, drop=.18, step=.25)
m.play('attack', 78, {12: UPS, 20: UPS, H: STAB, H + 3: STAB, H + 9: PRY, H + 21: PRY, 64: pose(go=-.10), 78: READY}, K, cry, hit=H)
K = eyes_({}, (0, 1), (14, .5), (46, .5), (62, 1))
window_(m, K, 14, 46, 28)
GD = lambda y=0., b=0.: both_((-.02, -.52, 1.26), (.02, -.03, 1), .46, lean=4 + b, turn=6, go=y, head=(8, 0, 0))
m.play('defend', 63, {12: GD(), 27: GD(), 30: GD(.10, 4), 37: GD(), 46: GD(), 63: READY}, K, cry, guard=(14, 46))
S = 66
K = eyes_({}, (0, .1), (42, .1), (49, 1.3), (S, 1))
open_grave(m, K, 1, 44)
crumbs(m, K, 14, (0, 0, .05), 1.2, .7)
whisper(m, K, 40, (-.5, -.2, 1.2), .8, 24)
NAP = both_((-.10, -.42, 1.30), (.0, .02, 1), .40, lean=3, head=(20, 0, 0))
m.play('summon', S, {0: NAP, 40: NAP, 52: pose(at=(-.52, -.18, 1.39), head=(-4, 0, 0)), S: READY}, K, cry, root={0: (0, 0, -3.4), 5: (0, 0, -3.35), 28: (0, 0, .02), 32: (0, 0, 0), S: (0, 0, 0)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-16, pitch=0, zoom=1.05), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
