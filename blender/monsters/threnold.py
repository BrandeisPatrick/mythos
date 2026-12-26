"""Threnold, Harpist of the Quiet Ground. A tall man in a long coat with the keys of a piano round its hem; at his side a harp like a new moon, its bow a spine, its strings light."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('threnold', 'Threnold, Harpist of the Quiet Ground', H=2.55, build='m', deck='Undead', role='small', attribute='DARK', type='Spellcaster', level=4, atk=1700, defense=1300, accent=TEAL,
         range='ranged', lore='He plays one note each evening. The front row has been dead for a century and still rises for it, out of politeness.')
U, P = m.U, m.P
m.hands(left=125, right=42)
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]
an, to, nk = P['ankle'], P['toe'], P['neck']
RH = .50

# ---------------------------------------------------------------- the coat: black, chalk stripes, a white waistcoat painted into it
VEST = [(-.0, 1.02 * 1.4), (.0, 0)]


def coat(t):
    cloth(t, .9, 2.15)
    arm = t.soft(np.abs(t.wx) - .262, .004)
    pinstripe(t, t.wx * (1 - arm) + arm * t.wz, .062, .012, area=(t.hollow < .7) * 1.)
    z0, z1 = m.M(A(0, 0, .97))[2], m.M(A(0, 0, 1.36))[2]
    f = (t.n[:, 1] < .1) * (t.wy < 0)
    w = np.interp(t.wz, [z0, z0 + .06, z0 + .30, z1], [.012, .030, .058, .066])
    v = t.soft(w - np.abs(t.wx)) * f * (t.wz > z0)
    lap = t.soft(w + .055 - np.abs(t.wx)) * f * (t.wz > z0 + .02) * (1 - v)
    t.paint(INK3, lap * .8).raise_(.006, lap)
    t.paint(t.ramp(t.wz, [(z0, BONE1), (z1, BONE3)]), v)
    for i in range(5):
        t.paint(INK1, v * t.soft(.013 - np.hypot(t.wx, t.wz - z0 - .06 - .075 * i)))
    t.shade(.35, v * t.soft(.004 - np.abs(t.wx + .028)), PLUM)


def cuffs(t):
    t.paint(BONE3).shade(.45, t.hollow, PLUM)


def legs(t):
    cloth(t, .0, .95)
    pinstripe(t, t.wx, .062, .011, k=.45)


m.shell(lambda c: lo(hi(c.trunk, c.arm), hi(c.z - 98, c.arm), 137.5 - c.z, (1.74 - c.fo * .82) * 25 - 25, 9 - hi(c.neck, -9)), .045, brush=coat, share=.34, relax=6)
m.shell(lambda c: lo(c.arm, (c.fo - .84) * 25, (1.10 - c.fo) * 25), .075, brush=cuffs, share=.5)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM), share=.26, mat='skin')


def skirt(t):
    u, v = t.x, t.z
    a = np.abs(u) / RH
    cloth(t, .0, 1.7)
    k = RH * 2 * pi / 30
    pinstripe(t, u, k, .013, k=.55, area=smoothstep(v, .36, .5))
    w = np.interp(v, [0, .3, 1.55], [.27, .19, .10])                       # the coat stands open a hand's breadth: ivory cloth with one fine line
    p = t.soft((w - a) * .5)
    t.paint(t.ramp(v, [(0, BONE1), (.8, BONE2), (1.5, BONE3)]), p).shade(.45, p * t.soft(.05 - (w - a) * .5, .04), VIOLET).paint(INK3, p * t.soft(.004 - np.abs(u)))
    t.paint(BONE3, t.soft(.010 - np.abs(a - w) * .5))
    n = 42                                                                 # round the hem: the keys of a piano
    x = u / (RH * 2 * pi) * n
    f = np.abs(x - np.round(x)) * RH * 2 * pi / n
    b = t.soft(.245 - v) * t.soft(v - .035) * (1 - p)
    t.paint(t.ramp(v, [(.03, BONE3), (.24, BONE2)]), b).paint(INK2, b * t.soft(.0045 - f))
    bl = np.isin(np.round(x).astype(int) % 7, [1, 2, 4, 5, 6]) * b * t.soft(.018 - f) * t.soft(v - .115)
    t.paint(INK0, bl).raise_(.004, bl)
    for z_, w_ in ((.262, .022), (.310, .010)):
        t.paint(TEAL if z_ < .3 else BONE2, t.band(v, z_, w_) * (1 - p))


m.gown([(z0 + .03, .190, .140, yw), (z0 - .10, .225, .185, yw), (z0 - .5, .30, .27, .01), (.55, .395, .37, .02), (.02, RH, RH - .01, .04)], skirt, seg=76, pleats=10, deep=.018, nb=8, rows=12, tail=.10, dens_=1.15, from_=.30)

# ---------------------------------------------------------------- head: a porcelain mask, black hair combed back, a ruff as wide as his shoulders


def face(t, x, z):
    t.paint(t.ramp(z, [(-.5, INK0), (.1, INK1)]))


head_(m, face, dens_=.6)
# the mask: stiff white paper, folded along the nose, two heavy lids; under each a thin line of light
az, el = np.linspace(-1.20, 1.20, 33), np.linspace(-1.02, .84, 27)
lid = lambda a, e: np.hypot((np.abs(a) - .46) / .27, (e - .03) / .185)
G = []
for e in el:
    d = lid(az, e)
    lift_ = .034 + .034 * np.clip(1 - d ** 2, 0, 1) ** .6 * (e > .0) - .016 * np.clip(1 - d ** 2, 0, 1) * (e <= .0)
    lift_ += .050 * np.maximum(0, 1 - np.abs(az) / .17) * np.exp(-((e + .10) / .26) ** 2)                  # the fold of the nose
    lift_ += .020 * np.maximum(0, 1 - np.abs(np.abs(az) - .62) / .30) * np.exp(-((e + .42) / .24) ** 2)     # folded cheeks
    G.append(m.skull(az * (1 - .16 * smoothstep(-e, .5, 1.0)), e, lift_ * U))
g = loft(G, 1, 1, .012 * U); g.sharp = 180


def mask(t):
    x, z = (t.wx - m.HC[0]) / U, (t.wz - m.HC[2]) / U
    e = np.arcsin(np.clip(z / .50, -.98, .98)); a = np.arcsin(np.clip(x / (.395 * np.maximum(np.cos(e), .2)), -.98, .98))
    d = lid(a, e)
    t.paint(t.ramp(z, [(-.45, BONE1), (-.10, BONE2), (.25, BONE3)])).shade(.16, x < 0, VIOLET)               # one half lies in shade
    ln = lambda q, w: t.soft((w - np.abs(q)) * U)
    t.paint(PLUM, ln(x, .005) * (z > .06) * .5)
    t.shade(.28, t.soft((1 - d) * .1 * U, .006) * (e > .0), PLUM)
    t.paint(INK2, ln((d - 1) * .09, .009) * (e > .0) * .9)                                                 # the rim of the lid
    t.paint(INK1, ln((e - .0) * .5, .010) * (d < 1.05))
    t.paint(INK2, ln(z + .315, .0065) * (np.abs(x) < .085)).paint(TEAL1, ln(z + .345, .010) * (np.abs(x) < .035))      # a straight shut mouth
    t.paint(INK3, ln(np.abs(x) - .335, .004) * .6).shade(.4, t.hollow, PLUM)


m.add(dens(g.paint('#ffffff').use('bone').brush(mask), 1.9), 'head')
m.eyes(TEAL2, x=.178, z=-.012, w=.080, h=.020, slant=.0, lift=.040)
coif(m, lambda a, e: .045 + .17 * np.exp(-((e - .85) / .42) ** 2) * np.exp(-((np.abs(a) - .3) / 1.1) ** 2) + .07 * np.exp(-((e - .2) / .5) ** 2),
     line=lambda a: np.interp(a, [0, .55, .85, 1.25, 1.9, 3.2], [.62, .52, .26, .08, -.38, -.48]))
m.add(dens(ruff(.055, .315, .075, 15, 6, .0, .05, (1.1, 1.0)).brush(ruff_(INK2)), 1.3).move(0, nk[1] - .01, nk[2] + .030), 'neck')
m.add(lathe([(.082, 0), (.075, .05), (.074, .13), (.066, .17)], 22, 2, 180).move(0, nk[1] - .005, nk[2] - .02).paint(BONE2).use('cloth').brush(lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM)), 'neck')

# ---------------------------------------------------------------- the cloak: ivory linen from the shoulders to the floor, on it the ribs and the sign, drawn in ink
CZ = Z(134.5)


def cpos(u, k, o):
    a_ = u * (1.62 + .10 * k)
    r = .225 + .03 * k + .40 * k ** 1.2 + o
    f = .030 * k ** .7 * np.cos(u * 6 * pi)
    return np.stack([(r + f) * np.sin(a_) * 1.04, nk[1] + .015 + (r * .90 + f) * np.cos(a_) + .22 * k ** 2.2, CZ - k * (CZ - .03) - .035 * np.abs(u) * (1 - k)], -1)


def linen(t):
    W = .35 + .65 * t.z
    x, z = t.x * 1.12 * W, (1 - t.z) * (CZ - .03)
    t.paint(t.ramp(t.z, [(0, BONE1), (.25, BONE2), (.7, BONE3), (1, BONE2)]))
    P_ = Pad(t, np.abs(x), z, (t.y < .5) * 1.)
    c = 1.18
    lyre = [(.315, c + .60), (.300, c + .70), (.235, c + .66), (.180, c + .48), (.205, c + .22), (.300, c - .02), (.290, c - .24), (.160, c - .38), (0, c - .42)]      # two harps back to back: a lyre
    t.paint(INK2, P_.line(lyre, .044, taper=.35))
    t.paint(INK2, P_.line([(0, c + .42), (.245, c + .42)], .030, res=1))
    for x0, lo_ in ((.035, c - .40), (.090, c - .39), (.145, c - .37)):
        t.paint(TEAL1, P_.line([(x0, c + .42), (x0, lo_)], .013, res=1))
    b = t.soft(.225 - np.hypot(x, (z - .47) * .82))
    t.paint(INK1, b).paint(BONE3, t.soft(.008 - np.abs(np.hypot(x, (z - .47) * .82) - .200)))
    sign(t, -x, z - .47, .34, area=(t.y < .5) * 1.)
    e = np.minimum(z, (1 - np.abs(t.x)) * 1.12 * W)
    t.paint(INK1, t.soft(.050 - e)).paint(TEAL, t.soft(.007 - np.abs(e - .068)))
    t.shade(.32, smoothstep(np.cos(t.x * 6 * pi), .2, -.9) * smoothstep(t.z, .12, .6), VIOLET)
    t.paint(t.ramp(t.z, [(0, INK2), (1, INK0)]), (t.y > .5) * 1.).shade(.4, t.hollow, VIOLET)


cg = leaf_sheet(cpos, 41, 14, .018)
m.add(dens(hang(m, cg.brush(linen), cpos, 'chest', name='cl', most=24, amp=.8), 1.25))

# ---------------------------------------------------------------- the harp: a straight staff, a spine bent like a new moon, nine strings of light. Modelled upright, his grip in the origin
O = A(*m.grip[1][0])
m.bone('harp', O, O + UP * .5, 'root')
LO_, UP_ = 1.32, 1.16
hp = lambda x, z, y=0.: O + A(x, y, z)
ARC = [(.0, -LO_ + .03), (.16, -LO_ + .10), (.37, -.86), (.50, -.38), (.52, .14), (.43, .62), (.24, .98), (.02, UP_ + .06), (-.13, UP_ + .16), (-.22, UP_ + .08), (-.18, UP_ - .03), (-.115, UP_ + .01)]
RR = [(.026, .024), (.050, .042), (.066, .052), (.072, .055), (.066, .050), (.056, .044), (.046, .038), (.038, .032), (.030, .026), (.024, .022), (.020, .018), (.010, .010)]
parts = [tube([hp(x, z) for x, z in ARC], RR, 10, 5, sharp=180), tube([hp(0, -LO_), hp(0, -LO_ + .25), hp(0, 0), hp(0, UP_ + .06)], [.016, .024, .022, .022], 9, 2, sharp=180)]


def spine(t):
    x, z = t.wx - O[0], t.wz - O[2]
    bone(t, z, -LO_, UP_)
    st = t.soft(.032 - np.abs(x)) * (z < UP_ - .02) * (z > -LO_ + .10)
    a_ = np.arctan2(z + .10, x + .55) * 1.05
    k = a_ / .095
    j = np.abs(k - np.floor(k) - .5) * .095
    t.shade(.60, (1 - st) * t.soft(.010 - j), PLUM).raise_(-.007, (1 - st) * t.soft(.013 - j))
    for c in (-.70, -.17, .17, .72):
        t.paint(INK2, st * t.band(z, c, .055)).paint(TEAL, st * t.band(z, c, .014))


m.add(dens(many([x.paint('#ffffff').use('bone') for x in parts]).brush(spine), 1.2), 'harp')
arc_ = spline(np.array(ARC[:8]), 8)
top_, low_ = arc_[arc_[:, 1] > .16], arc_[arc_[:, 1] < -.36]
XS = np.linspace(.075, .455, 7)
ST = []
for x in XS:
    zt = np.interp(x, top_[::-1, 0], top_[::-1, 1]); zl = np.interp(x, low_[:, 0], low_[:, 1])
    ST.append((x, zl, zt))
PLK = 3
m.add(many([tube([hp(x, z) for z in (a_, a_ + .03, *np.linspace(a_, b_, 9)[1:-1], b_ - .03, b_)], .0080, 5, 1, 'flat', sharp=180).paint(TEAL2).use('glow:' + TEAL2) for i, (x, a_, b_) in enumerate(ST) if i != PLK]), 'harp')
x_, zl, zt = ST[PLK]
zm = .12
m.bone('string', hp(x_, zm), hp(x_, zm + .2), 'harp')
g = tube([hp(x_, z) for z in (zl, zl + .03, *np.linspace(zl, zt, 9)[1:-1], zt - .03, zt)], .0095, 5, 1, 'flat', sharp=180).paint(TEAL3).use('glow:' + TEAL3)
w_ = np.clip(1 - np.abs(g.v[:, 2] - O[2] - zm) / np.where(g.v[:, 2] - O[2] > zm, zt - zm, zm - zl), 0, 1)
m.add(weigh(g, string=w_, harp=1 - w_))

m.budget = 45000
effects(m, hit=(0, -6.0, .9), ward=(0, -1.10, 0), W=1., H=2.2, big=1.05, ribs=6, clods=5, pit=(1.5, 1.6), wisps=2, windows=1)

# ---------------------------------------------------------------- moves


def pose(at=(.50, -.13, 1.33), along=(.07, .04, 1), right=None, ralong=(.55, -.45, .55), rpalm=(.35, .92, .1), lean=0, turn=0, head=(0, 0, 0), go=0., rpole=(-.95, .35, -.6)):
    """at: the hand on the staff of the harp; right: the other one, at rest on his breast."""
    p = {'hips': dict(rot=(lean * .35, 2, 6 + turn * .4), loc=(-.03, go, -.02)), 'spine': (-2 + lean * .3, -2, 4 + turn * .25), 'chest': (1 + lean * .35, -1, 6 + turn * .35), 'neck': (2, 0, 0), 'head': (-7 - lean * .4 + head[0], 2 + head[1], -14 + head[2] - turn * .5), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .10, .02 + go, an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, 1, A(*at) + A(0, go, 0), unit(A(*along)), (-.92, -.25, .1), (.9, .4, -.7))
    r = A(-.09, -.27, 1.47) if right is None else A(*right)
    m.hold(p, -1, r + A(0, go, 0), unit(A(*ralong)), unit(A(*rpalm)), rpole)
    return p


def harp_(tr, L):
    """live(): the harp stands in his left hand, its broad side to the front; the string follows the fingers."""
    x = sorted({0: 0., L: 0., **tr})
    v = pchip(x, [float({0: 0., L: 0., **tr}[i]) for i in x], np.arange(L + 1))
    c = carried(m, 'harp', 1)

    def live(a, f):
        c(a, f)
        a._set('string', None, Vector((v[f] * .25, -v[f], 0)))
    return live


READY = pose()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 48: pose(at=(.50, -.13, 1.338), lean=1.5, head=(3, 0, 7)), L: READY}, m.blink({}, 40, 88), harp_({}, L), loop=True, step=3)
H = 34
K = {}
ribs_up(m, K, H, 13)
crumbs(m, K, H - 3, (0, -6, .1), .9, .7)
ring_(m, K, H - 2, (.5, -.4, 0), 1.2, 16)
whisper(m, K, H - 2, (.6, -.4, .6), .9, 26)
eyes_(K, (0, 1), (12, .6), (H - 2, .6), (H + 1, 1.5), (H + 14, 1.2), (78, 1))
FW = (.22, -.48, 1.40)                                                     # he brings the harp before him, the free hand finds one string
TOU = pose(FW, (.03, .04, 1), (.43, -.52, 1.50), (.1, -.2, .95), (.5, .8, .1), 2, 6, (4, 0, 4), rpole=(-.7, .1, -.8))
DRW = pose(FW, (.03, .04, 1), (.36, -.80, 1.52), (.1, -.2, .95), (.5, .8, .1), 1, 0, (3, 0, 4), rpole=(-.8, .1, -.6))
REL = pose((.30, -.44, 1.42), (.05, .05, 1), (-.36, -.92, 1.62), (-.25, -.35, .9), (.2, -.9, .3), 3, -12, (-3, 0, 0), rpole=(-.9, .3, -.5))
m.play('attack', 78, {12: TOU, 22: DRW, H - 2: DRW, H + 1: REL, H + 18: REL, 64: pose((.36, -.28, 1.36)), 78: READY}, K, harp_({12: 0, 22: .24, H - 2: .26, H: -.10, H + 2: .07, H + 4: -.05, H + 6: .03, H + 8: -.02, H + 11: 0}, 78), hit=H)
K = eyes_({}, (0, 1), (13, .5), (46, .5), (60, 1))
window_(m, K, 14, 46, 29)
GD = lambda b=0.: pose((-.18, -.52 + b, 1.38), (.02, .03, 1), (-.30, -.42 + b, 1.62), (.1, -.1, 1), (.9, -.3, .1), 4, -6, (9, 0, 6), b * .5)
m.play('defend', 63, {12: GD(), 28: GD(), 31: GD(.09), 38: GD(), 46: GD(), 63: READY}, K, harp_({}, 63), guard=(14, 46))
S = 66
K = eyes_({}, (0, .1), (42, .1), (48, 1.35), (S, 1))
open_grave(m, K, 1, 44)
crumbs(m, K, 14, (0, 0, .05), 1.0, .5)
whisper(m, K, 42, (.5, -.3, .5), .8, 22)
SL = pose((.24, -.36, 1.33), (.0, .02, 1), lean=3, head=(20, 0, 6))
m.play('summon', S, {0: SL, 40: SL, 52: pose((.42, -.22, 1.39), head=(-4, 0, 0)), S: READY}, K, harp_({}, S), root={0: (0, 0, -3.0), 5: (0, 0, -2.95), 30: (0, 0, .02), 34: (0, 0, 0), S: (0, 0, 0)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=0, zoom=1.05), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
