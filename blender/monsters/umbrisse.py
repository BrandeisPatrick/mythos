"""Umbrisse, Lady of the Long Rain. Her umbrella is as wide as a carriage and its ribs are ribs; where she tips it, the rain falls upwards out of the graves."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('umbrisse', 'Umbrisse, Lady of the Long Rain', H=2.05, build='f', deck='Undead', role='small', attribute='WATER', type='Spellcaster', level=4, atk=1800, defense=1100, accent=TEAL,
         range='ranged', lore='It has rained at every funeral since she began to attend them. She says that it is a coincidence, and folds her umbrella very slowly.')
U, P = m.U, m.P
m.hands(left=45, right=125)
an, nk = P['ankle'], P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]

# ---------------------------------------------------------------- gown: black damask over a striped petticoat
RH = .66


def gown(t):
    u, v = t.x, t.z
    a = u / RH
    cloth(t, .05, 1.35)
    damask(t, u, v, RH * 2 * pi / 16, INK3, area=smoothstep(v, .18, .30) * (1 - smoothstep(v, .72, .95)), k=.75)
    lace(t, u, v, .15, RH * 2 * pi / 26, area=1.)
    w = np.interp(v, [0, .5, 1.05], [.62, .34, .10])
    p = t.soft((w - np.abs(a)) * .5)
    t.paint(BONE2, p).paint(INK1, p * t.stripes(a, .155, .46)).shade(.4, p * smoothstep(v, .7, 1.05), PLUM)
    t.paint(BONE3, t.soft(.016 - np.abs(np.abs(a) - w) * .5))


m.gown([(z0 + .02, .150, .115, yw), (z0 - .10, .23, .20, yw), (z0 - .30, .34, .32, yw + .03), (.62, .44, .45, .04), (.30, .54, .56, .05), (.02, RH, RH + .04, .06)], gown, seg=84, pleats=14, deep=.024, nb=8, rows=13, dens_=1.1, tail=.22, from_=.30)


def bodice(t):
    cloth(t, .9, 1.8)
    arm = t.soft(np.abs(t.wx) - .215, .004)
    pinstripe(t, t.wx * (1 - arm) + arm * t.wz, .050, .010, k=.45)
    f = (t.wy < 0) * (np.abs(t.wx) < .2)
    for i in range(6):
        t.paint(BONE2, f * t.soft(.012 - np.hypot(t.wx, t.wz - z0 - .06 - .052 * i)))


m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 99), c.arm), 137.5 - c.z, (.92 - c.fo) * 25), .04, brush=bodice, share=.36, relax=6, lift=lambda c: .15 * np.exp(-((c.up - .35) / .28) ** 2) * smoothstep(c.arm, -2, 5))
m.shell(lambda c: lo(c.arm, (c.fo - .66) * 25, (1.12 - c.fo) * 25), .085, brush=lambda t: (t.paint(BONE3), t.shade(.4, t.hollow, PLUM)), share=.5, lift=lambda c: .07 * smoothstep(c.fo, .7, 1.1))
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(INK1).shade(.5, t.hollow, VIOLET), share=.26, mat='skin')
# a tall fan of white pleats behind her head, open in front
n = 91
a = np.linspace(-2.45, 2.45, n) + pi
wv = np.sin(np.linspace(-2.45, 2.45, n) * 9)
rows, p0 = [], []
for k, s in ((0, 1), (.35, 1), (.7, 1), (1, 1), (1.02, 0), (1, -1), (.7, -1), (.35, -1), (0, -1)):
    r = .060 + .215 * k + wv * .020 * k + s * .006
    z = nk[2] + .005 + .17 * k * (1 - .75 * smoothstep(np.abs(a - pi), 1.2, 2.45)) - .05 * k * smoothstep(np.abs(a - pi), 1.6, 2.45)
    rows.append(np.stack([r * sin(a) * 1.08, nk[1] - r * cos(a), z], 1)); p0.append(np.stack([a, wv, np.full(n, min(k, 1.))], 1))
g = loft(rows, 1, 1); g.p0 = np.vstack(p0); g.sharp = 180
m.add(dens(g.paint('#ffffff').use('cloth').brush(ruff_(TEAL1)), 1.3), 'neck')
m.add(lathe([(.080, -.03), (.066, 0), (.060, .06), (.066, .13), (.055, .13)], 20, 2, 180).move(0, nk[1] - .005, nk[2] - .015).use('cloth').brush(lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM)), 'neck')
br = plate(arch_(.085, .135, 0, 5), .02, .008, 2).use('bone', 180).brush(lambda t: sign(t, t.x, t.z - .066, .118, frame=BONE3))
m.add(dens(br.rot(-6, 0, 0).move(0, nk[1] - .105, nk[2] - .095), 2.), 'chest')

# ---------------------------------------------------------------- head: a black veil down to the chin, silver hair, a small hat with one feather


def face(t, x, z):
    f = porcelain(t, x, z, sockets=False)
    e = -.27 - .035 * np.abs(np.sin(x * 26))
    v = t.soft((z - e) * U) * f
    t.paint(INK1, v).light(.25, v * np.exp(-((z - .02) / .2) ** 2) * np.exp(-(x / .16) ** 2), INK4)
    q = np.minimum(np.abs(((x + z) / .085) % 1 - .5), np.abs(((x - z) / .085) % 1 - .5))
    t.paint(INK3, v * t.soft((.055 - (.5 - np.maximum(np.abs(((x + z) / .085) % 1 - .5), np.abs(((x - z) / .085) % 1 - .5)))) * .085 * U) * .6)
    t.paint(BONE2, f * t.soft((.013 - np.abs(z - e - .012)) * U))
    t.paint(INK1, f * t.soft((.052 - np.abs(x)) * U) * t.soft((.020 * (1 - (x / .055) ** 2) - np.abs(z + .325)) * U))


head_(m, face)
m.eyes(TEAL2, x=.178, z=.012, w=.080, h=.028, slant=.16, lift=.022)
coif(m, lambda a, e: .06 + .12 * np.exp(-((e - .5) / .5) ** 2) * smoothstep(np.abs(a), .5, 1.4), cols=('#5f6b80', '#b9c0c9', '#f4f3ee'))
bun = ball((.27 * U, .25 * U, .22 * U), 22, 14).move(*(m.HC + A(0, .55 * U, .26 * U)))
m.add(bun.paint('#ffffff').use('hair').brush(lambda t: (t.paint('#d7dadb'), t.shade(.5, t.stripes(np.arctan2(t.wx, t.wz - m.HC[2] - .26 * U) + t.wy * 9, .42, .20), VIOLET), t.shade(.5, t.hollow, VIOLET))), 'head')
hat = lathe([(0, -.02), (.33, -.02), (.37, .0), (.33, .02), (.22, .03), (.205, .20), (.17, .235), (0, .24)], 28, 2, 180).scale(U)
HT = m.HC + A(.10, -.10, .53) * U
m.add(hat.use('cloth').brush(lambda t: (t.paint(INK1), t.light(.25, smoothstep(t.n[:, 2], .4, 1), INK4), t.paint(TEAL, t.band(t.z, .065 * U, .05 * U) * (np.hypot(t.x, t.y) < .25 * U)))).rot(-10, 14, 0).move(*HT), 'head')
fe = petal(HT + A(.12, .02, .06) * U, unit(A(.55, .55, 1)), unit(A(1, -.5, 0)), .80 * U, .22 * U, 60, bud(10, .5, .4, .5), .012, .2, 10)
m.add(fe.paint('#ffffff').use('cloth').brush(lambda t: (t.paint(t.ramp(t.z / U, [(0, INK3), (.35, BONE2), (.8, BONE3)])), t.shade(.35, t.stripes(t.z - np.abs(t.x) * .8, .05, .3), PLUM), t.paint(INK2, t.soft(.004 - np.abs(t.x))))), 'head')

# ---------------------------------------------------------------- the umbrella: modelled upright, its grip in the origin of its bone
gr = m.grip[-1][0]
O = A(*gr)
TOP, RAD, HI = 1.20, .98, .40
m.bone('brolly', O, O + UP * .5, 'root')
m.bone('canopy', O + UP * TOP, O + UP * (TOP + .4), 'brolly')
seg = 80
a = np.linspace(0, 2 * pi, seg, endpoint=False)
rib8 = np.abs(cos(a * 4))                                                   # 1 on a rib, 0 between
rows, p0 = [], []
for side in (1, -1):
    for k in (np.array([.0, .14, .34, .56, .78, .93, 1.]) if side > 0 else np.array([1., .93, .78, .56, .34, .14, 0.])):
        r = RAD * k * (1 - .115 * (1 - rib8 ** .7) * k ** 3)
        z = HI * (1 - (k ** 1.9)) - .035 * (1 - rib8) * sin(pi * min(k, .98)) - (0 if side > 0 else .012)
        if k == 0:
            rows.append(np.array([[0, 0, float(np.mean(z))]])); p0.append(np.array([[0, side, 0.]]))
        else:
            rows.append(np.stack([r * sin(a), -r * cos(a), z + 0 * a], 1)); p0.append(np.stack([a, np.full(seg, side), np.full(seg, k)], 1))
H0 = O + UP * TOP
cp = rings(rows); cp.p0 = np.vstack(p0)
if cp.normals()[1 + seg * 2][2] < 0:
    cp.f = [f[::-1] for f in cp.f]


def silk(t):
    a, k = np.arctan2(t.wx - H0[0], H0[1] - t.wy) % (2 * pi), t.z
    R = k * RAD
    rb = np.abs(((a / (pi / 4)) + .5) % 1 - .5) * (pi / 4) * R              # metres from the next rib
    ed = (1 - .115 * (1 - np.abs(cos(a * 4)) ** .7))
    v = (1 - k) * RAD * ed
    out = (t.y > 0) * 1.
    t.paint(t.ramp(k, [(0, INK2), (1, INK1)]), out)
    f = (a / (pi / 4)) % 1 - .5
    damask(t, f * .60, k * RAD * .9 + .06, .30, INK3, k=.70, area=out * t.soft(rb - .05) * smoothstep(v, .19, .24) * (k > .25))
    lace(t, a * RAD * .93, v, .17, RAD * .93 * 2 * pi / 32, area=out, hole=INK1)
    t.paint(BONE2, out * t.soft(.012 - rb) * (v > .15)).paint(BONE3, out * t.soft(.085 - R))
    t.shade(.35, t.soft(.05 - rb, .04) * out * t.soft(rb - .012), VIOLET)
    b = np.abs(np.arctan2(np.sin(a - pi), np.cos(a - pi)))
    sign(t, -np.sin(a - pi) * R, .50 - R * np.cos(a - pi), .38, area=out * (b < .9))
    inn = 1 - out                                                         # the lining holds the light
    t.paint(t.ramp(k, [(0, TEAL2), (.35, TEAL), (.85, TEAL1), (1, TEAL0)]), inn)
    t.shade(.4, inn * t.soft(.06 - rb, .05), VIOLET).paint(BONE2, inn * t.soft(.03 - v))


H0 = O + UP * TOP
m.add(dens(cp.paint('#ffffff').use('cloth').brush(silk), 1.25).move(*H0), 'canopy')
rbs = []
for i in range(8):
    t_ = pi / 4 * i
    d = A(sin(t_), -cos(t_), 0)
    k = np.array([.04, .35, .7, 1.03])
    rbs.append(tube(H0 + np.outer(k * RAD, d) + np.outer(HI * (1 - k ** 1.9) - .035, UP), [.022, .024, .020, .016], 6, 2, sharp=180))
    rbs.append(ball((.030,) * 3, 8, 5).move(*(H0 + d * RAD * 1.035 + UP * (HI * (1 - 1.035 ** 1.9) - .035))))
    rbs.append(tube([H0 - UP * .16, H0 + d * RAD * .30 + UP * .03, H0 + d * RAD * .56 + UP * (HI * (1 - .56 ** 1.9) - .05)], [.010, .012, .010], 5, 1, sharp=180))
m.add(many([r.paint('#ffffff').use('bone') for r in rbs]).brush(lambda t: bone(t, t.wz, H0[2] - .2, H0[2] + .4)), 'canopy')
sh = tube([O - UP * .34, O + UP * .2, H0 + UP * (HI - .03), H0 + UP * (HI + .10), H0 + UP * (HI + .20)], [.018, .018, .018, .020, .002], 9, 1, sharp=180).use('bone')
hk = tube(O + np.array([(0, 0, -.32), (0, 0, -.42), (0, -.045, -.49), (0, -.11, -.46), (0, -.125, -.38)]), [.024, .026, .028, .026, .030], 9, 3, sharp=180).use('bone')
m.add(many([sh, hk]).paint('#ffffff').brush(lambda t: (bone(t, t.wz, O[2] - .5, O[2] + 1.4), t.paint(INK2, t.band(t.wz, O[2] + .20, .03)))), 'brolly')

m.budget = 45000
HIT = A(0, -5.8, 1.0)
effects(m, hit=tuple(HIT), ward=(0, -1.0, 0), W=.9, H=1.7, big=.95, ribs=0, clods=0, pit=(1.35, 1.45), wisps=2, windows=1)
DR = []
rnd = np.random.default_rng(5)
for i in range(9):                                                        # drops of cold light that shoot up round the rival, blunt end first
    b = 2 * pi * i / 9 + .3
    p = A(HIT[0] + (.25 + .45 * (i % 3) / 2) * sin(b), HIT[1] - (.25 + .45 * (i % 3) / 2) * cos(b), .05)
    n_ = fx_bone(m, f'fx_drop{i}', p)
    g = lathe([(0, 0), (.075, .06), (.085, .14), (.045, .32), (0, .62)], 9, 2, 180)
    g.col = np.column_stack([ramp([(0, TEAL3), (.3, TEAL2), (1, TEAL)], g.v[:, 2] / .62), np.interp(g.v[:, 2] / .62, [0, .3, 1], [.95, .9, .15])])
    g.v[:, 2] = .62 - g.v[:, 2]; g.f = [f[::-1] for f in g.f]
    m.add(g.use('fx').move(*p), n_); DR.append(n_)
fx_bone(m, 'fx_pool', (HIT[0], HIT[1], .02))
m.add(sheet([np.column_stack([k * cos(a[::2]) * .95, k * sin(a[::2]) * .8, 0 * a[::2]]) + [HIT[0], HIT[1], .02] for k in (.02, .7, .86, .95, 1.15)], ['#04070c', '#071a20', TEAL2, TEAL, TEAL], [.95, .95, .95, .8, 0]), 'fx_pool')

# ---------------------------------------------------------------- moves
REST = unit(A(.10, .98, 1.0))


def pose(d=REST, at=(-.245, -.22, 1.13), lean=0, head=(0, 0, 0), turn=0, left=0., go=(0, 0)):
    """d: where the umbrella points; at: the hand that holds it."""
    p = {'hips': dict(rot=(lean * .3, -3, turn * .4), loc=(.03 + go[0], go[1], -.02)), 'spine': (-2 + lean * .3, 2, turn * .3), 'chest': (1 + lean * .4, 2, turn * .3), 'neck': (3, 0, 0), 'head': (4 + head[0], -3 + head[1], head[2]), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .09 + go[0], .02 + go[1], an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, -1, A(*at) + A(go[0], go[1], 0), d, unit(A(.6, .35, -.2)), (-.8, .5, -.8))
    h = A(.30, -.12, .98) * (1 - left) + A(.10, -.36, 1.30) * left
    m.hold(p, 1, h + A(go[0], go[1], 0), unit(A(-.3, -.85, .25) * (1 - left) + A(-.7, 0, .7) * left), unit(A(.1, .1, -1) * (1 - left) + A(0, 1, 0) * left), (.9, .5, -.6))
    return p


def twirl(tr, L):
    x = sorted({0: 0., L: 0., **tr})
    v = pchip(x, [float({0: 0., L: 0., **tr}[i]) for i in x], np.arange(L + 1))
    return carried(m, 'brolly', -1, lambda f: v[f])


READY = pose()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 48: pose(lean=2, head=(-2, 0, -7), at=(-.245, -.22, 1.142)), L: READY}, m.blink({}, 30, 80), twirl({}, L), loop=True, step=3)
H = 33
# At her funerals the rain falls upwards: she bows, dips the umbrella to the ground as if to scoop it up, and throws it over her shoulder. With it the drops shoot up out of the pool under him.
K = eyes_({}, (0, 1), (12, .45), (H - 4, .45), (H + 1, 1.4), (H + 14, 1.1), (75, 1))
for i, n_ in enumerate(DR):
    t = H - 3 + (i * 5) % 9 + (i % 2) * 4
    show(m, K, n_, (t, (1.5, 1.2, 1.5), (0, 0, -1.2)), (t + 2, (1.8, 2.0, 1.8), (0, 0, .25)), (t + 7, (1.7, 2.1, 1.7), (0, 0, 2.5)), (t + 10, (1.2, 1.5, 1.2), (0, 0, 3.4)), (t + 12, (.1, .3, .1), (0, 0, 3.8)))
show(m, K, 'fx_pool', (H - 11, .1), (H - 3, 1.), (H + 8, 1.08), (H + 13, .9), (H + 20, .02))
UPR_ = pose(unit(A(0, .25, 1)), (-.24, -.26, 1.20), -4, (-5, 0, 0))
DIP = pose(unit(A(.04, -1, .55)), (-.14, -.46, 1.16), 5, (2, 0, 0), 5, go=(0, .02))
DIP2 = pose(unit(A(.02, -1, -.02)), (-.10, -.56, .98), 18, (2, 0, 0), 10, go=(0, .0))
FLY = pose(unit(A(.0, -.30, 1)), (-.16, -.44, 1.50), -4, (-10, 0, 0), 0, go=(0, -.05))
OVER = pose(unit(A(.12, .80, .85)), (-.26, -.16, 1.40), -9, (-12, 0, 0), -6, go=(0, .03))
SWNG = pose(unit(A(.06, .45, 1)), (-.24, -.24, 1.26), -2, (-6, 0, 0), 2)
m.play('attack', 75, {8: UPR_, 17: DIP, H - 5: DIP2, H: FLY, H + 5: OVER, H + 11: SWNG, H + 18: pose(unit(A(.12, .92, 1)), (-.25, -.20, 1.20), -4, (-6, 0, 0), -2), H + 29: pose(lean=1, head=(2, 0, 0)), 75: READY}, K,
       twirl({H - 3: 0, H + 9: 200, H + 22: 340, H + 32: 360, 75: 360}, 75), step=1, hit=H)
K = eyes_({}, (0, 1), (13, .4), (45, .4), (60, 1))
ring_(m, K, 28, (0, -1.3, 0), 1.2, 15)
SH = lambda y=0.: pose(unit(A(.04, -1, .05)), (-.10, -.40 + y, 1.02), 3, (10, 0, 0), 4, .6)
m.play('defend', 60, {11: SH(), 27: SH(), 30: SH(.10), 37: SH(), 45: SH(), 60: READY}, K, twirl({}, 60), guard=(13, 45))
# summon: she comes down out of the sky under her open umbrella, swinging like a pendulum, touches the ground with her toes, and gives the umbrella one turn
S = 68
K = eyes_({}, (0, .4), (38, .4), (47, 1.35), (S, 1))
for f, s in ((0, (1.06, .92, 1.06)), (34, (1.06, .92, 1.06)), (42, (.94, 1.10, .94)), (48, (1.04, .96, 1.04)), (54, (1, 1, 1)), (S, (1, 1, 1))):
    K.setdefault(f, {})['canopy'] = dict(scale=s)
ring_(m, K, 41, (0, 0, 0), 1.0, 16)
HNG = pose(unit(A(.02, .12, 1)), (-.20, -.26, 1.34), 0, (6, 0, 0))
TCH = pose(unit(A(.02, .12, 1)), (-.21, -.28, 1.20), 3, (10, 0, 0))
m.play('summon', S, {0: HNG, 38: HNG, 45: TCH, 54: pose(unit(A(.05, .5, 1)), head=(-4, 0, 0)), S: READY}, K, twirl({0: 0, 44: 0, 60: 360, S: 360}, S), step=1)
carry(m, 'summon', {0: (0, 0, 0), 1: (.30, 0, 3.9, 0, 15), 8: (.18, 0, 3.25, 0, 17), 18: (-.12, 0, 2.0, 0, -15), 28: (.08, 0, .85, 0, 11), 36: (-.03, 0, .16, 0, -5), 41: (0, 0, .02, 0, 1.5), 46: (0, 0, 0, 0, 0), S: (0, 0, 0)}, (-.20, -.15, 2.45))
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=2, zoom=1.08), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
