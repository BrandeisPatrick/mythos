"""Threnold, Harpist of the Quiet Ground. Sits on a gravestone and plays a harp grown from half a rib cage; one plucked string draws bones out of the earth."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('threnold', 'Threnold, Harpist of the Quiet Ground', H=2.30, build='m', deck='Undead', role='small', attribute='DARK', type='Spellcaster', level=4, atk=1700, defense=1300, accent=TEAL,
         range='ranged', lore='He plays one note each evening. The front row has been dead for a century and still rises for it, out of politeness.')
U, P = m.U, m.P
m.hands(left=40, right=60)
SEAT = .66

# ---------------------------------------------------------------- the coat: black, chalk stripes, a white waistcoat painted into it
VEST = [(-.0, 1.02 * 1.4), (.0, 0)]


def coat(t):
    cloth(t, .75, 1.95)
    arm = t.soft(np.abs(t.wx) - .262, .004)
    pinstripe(t, t.wx * (1 - arm) + arm * t.wz, .062, .012, area=(t.hollow < .7) * 1.)
    z0, z1 = m.M(A(0, 0, .97))[2], m.M(A(0, 0, 1.36))[2]
    f = (t.n[:, 1] < .1) * (t.wy < 0)
    w = np.interp(t.wz, [z0, z0 + .06, z0 + .30, z1], [.02, .085, .135, .10])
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


m.shell(lambda c: lo(hi(c.trunk, c.arm), c.z - 92, 137.5 - c.z, (1.74 - c.fo * .82) * 25 - 25, 9 - hi(c.neck, -9)), .045, brush=coat, share=.34, relax=6)
m.shell(lambda c: lo(c.arm, (c.fo - .84) * 25, (1.10 - c.fo) * 25), .075, brush=cuffs, share=.5)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM), share=.26, mat='skin')
m.shell(lambda c: lo(c.leg + 5, 96 - c.z, c.z - 9), .035, brush=legs, share=.32, relax=5)
an, to = P['ankle'], P['toe']
shoe(m, .37, .155, .12, BONE2)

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
nk = P['neck']
m.add(dens(ruff(.055, .345, .085, 15, 6, .0, .05, (1.1, 1.0)).brush(ruff_(INK2)), 1.3).move(0, nk[1] - .01, nk[2] + .030), 'neck')
m.add(lathe([(.082, 0), (.075, .05), (.074, .13), (.066, .17)], 22, 2, 180).move(0, nk[1] - .005, nk[2] - .02).paint(BONE2).use('cloth').brush(lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM)), 'neck')

# ---------------------------------------------------------------- the gravestone he sits on
m.bone('stone', (0, .3, 0), (0, .3, .5), 'root')
SY = .34
ol = arch_(1.0, 1.24, 0, 9)


def stone(t):
    bone(t, t.wz, 0, 1.2, (BONE1, BONE2, BONE2))
    x, y = -t.wx, t.wz
    b = (t.n[:, 1] > .5) * 1.
    r = t.shape(ol, 'back', res=1, grow=-.055) - t.shape(ol, 'back', res=1, grow=-.075)
    t.shade(.6, r, PLUM).raise_(-.006, r)
    sign(t, x, y - .76, .46, area=b, frame=BONE3, ground=INK0)
    for i, w in enumerate((.26, .30, .18)):                               # an inscription nobody can read any more
        t.shade(.55, b * t.soft(.014 - np.abs(y - .42 + .09 * i)) * (np.abs(x) < w) * (np.sin(x * 47 + i * 2) > -.6), PLUM)


m.add(dens(extrude(ol, .17, .035, 1).brush(stone), 1.1).move(0, SY, 0).use('stone', 180).rot(0, 0, 0), 'stone')
m.add(block((.86, .46, SEAT - .10), 1, .04, 2).move(0, SY - .30, (SEAT - .10) / 2).use('stone', 180).paint('#fff').brush(lambda t: bone(t, t.wz, 0, .7, (BONE0, BONE1, BONE2))) if False else
      block((.86, .46, SEAT - .10), 1, .04, 2).move(0, SY - .30, (SEAT - .10) / 2).use('stone', 180).brush(lambda t: bone(t, t.wz, 0, .7, (BONE0, BONE1, BONE2))), 'stone')
cu = block((.80, .46, .11), .92, .045, 3).move(0, SY - .31, SEAT - .045)
m.add(cu.use('cloth', 180).brush(lambda t: (t.paint(TEAL1), damask(t, t.wx, t.wy + t.wz, .20, TEAL, k=.6), t.shade(.5, t.hollow, VIOLET))), 'stone')

# ---------------------------------------------------------------- the harp: one half of a great rib cage, its spine the sound box, its breast bone the pillar, light for strings
YAW = 40.                                                                    # turned so that both cameras of the table look on its broad side
HO = A(-.52, -.90, 0)                                                      # foot of the pillar
HU = A(math.sin(math.radians(YAW)), math.cos(math.radians(YAW)), 0)        # from the pillar towards his shoulder
HN = unit(np.cross(HU, UP))                                                 # the broad side (towards his right)
hp = lambda u, z, n=0.: HO + HU * u + UP * z + HN * n
m.bone('cello', HO + UP * .1, HO + UP * 1.2, 'root')
SPN = [(.06, .10), (.30, .20), (.52, .46), (.68, .82), (.77, 1.18), (.80, 1.46)]      # the spine, from the foot up to his shoulder
NCK = [(.80, 1.46), (.70, 1.66), (.50, 1.62), (.30, 1.66), (.12, 1.86), (.0, 1.90)]   # the neck: a swan's curve
PIL = [(.0, 1.90), (-.06, 1.45), (-.09, .95), (-.05, .45), (.06, .10)]                # the breast bone
HP = []
sc_ = spline(np.array(SPN), 6)
HP.append(tube([hp(u, z) for u, z in SPN], [(.062, .050), (.075, .058), (.078, .060), (.070, .055), (.058, .048), (.046, .044)], 10, 4, sharp=180))
HP.append(tube([hp(u, z) for u, z in NCK], [.046, .052, .044, .042, .046, .030], 9, 4, sharp=180))
HP.append(tube([hp(u, z) for u, z in PIL], [.030, .036, .038, .034, .040], 9, 4, sharp=180))
a = np.linspace(0, 1, 14)
HP.append(tube([hp(-.0 - .075 * math.sin(k * 5.4) * (1 - .5 * k), 1.90 + .075 - .075 * math.cos(k * 5.4) * (1 - .5 * k)) for k in a], [.034 - .014 * k for k in a], 8, 1, sharp=180))
for i, k in enumerate(np.linspace(.16, .90, 7)):                          # ribs on both sides, open like a boat
    u, z = sc_[int(k * (len(sc_) - 1))]
    L_ = .40 * math.sin(pi * (.22 + .62 * k)) + .06
    for q in (1, -1):
        HP.append(tube([hp(u, z, 0), hp(u - .02, z + .05, q * L_ * .55), hp(u - L_ * .34, z + .20, q * L_ * .86), hp(u - L_ * .84, z + .32, q * L_ * .74)], [.026, .029, .024, .008], 7, 3, sharp=180))
HP.append(ball((.13, .13, .07), 12, 6).move(*hp(.06, .07)))


def harp(t):
    bone(t, t.wz, .1, 1.9)
    u = (t.wx - HO[0]) * HU[0] + (t.wy - HO[1]) * HU[1]
    n = np.abs((t.wx - HO[0]) * HN[0] + (t.wy - HO[1]) * HN[1])
    onsp = (n < .075) * (u > np.interp(t.wz, [.1, .2, .46, .82, 1.18, 1.46], [0, .18, .42, .58, .68, .71]))
    k = (t.wz * .8 + u * .6) / .085
    t.shade(.55, onsp * t.soft(.008 - np.abs(k - np.floor(k) - .5) * .085), PLUM).raise_(-.006, onsp * t.soft(.010 - np.abs(k - np.floor(k) - .5) * .085))
    pil = (n < .06) * (u < .02) * (t.wz < 1.75)
    for z in (.42, .95, 1.48):
        t.paint(INK2, pil * np.maximum(t.band(t.wz, z - .035, .014), t.band(t.wz, z + .035, .014))).paint(TEAL1, pil * t.band(t.wz, z, .030))


m.add(dens(many([h.paint('#ffffff').use('bone') for h in HP]).brush(harp), 1.2), 'cello')
nk_ = spline(np.array(NCK), 6)
ST = []
for i, u in enumerate(np.linspace(.12, .70, 8)):
    z1 = np.interp(u, nk_[::-1, 0], nk_[::-1, 1]); z0_ = np.interp(u, sc_[:, 0], sc_[:, 1])
    ST.append(tube([hp(u, z0_), hp(u, z1)], .0085, 5, 1, sharp=180))
PL = ST.pop(4)                                                             # the string he plucks
u_ = np.linspace(.12, .70, 8)[4]
m.add(many([x.paint(TEAL2).use('glow:' + TEAL2) for x in ST]), 'cello')
zm = 1.06
m.bone('string', hp(u_, zm), hp(u_, zm + .2), 'cello')
z1, z0_ = np.interp(u_, nk_[::-1, 0], nk_[::-1, 1]), np.interp(u_, sc_[:, 0], sc_[:, 1])
g = tube([hp(u_, z) for z in np.linspace(z0_, z1, 9)], .0095, 5, 1, sharp=180).paint(TEAL3).use('glow:' + TEAL3)
w_ = np.clip(1 - np.abs(g.v[:, 2] - zm) / np.where(g.v[:, 2] > zm, z1 - zm, zm - z0_), 0, 1)
m.add(weigh(g, string=w_, cello=1 - w_))

m.budget = 45000
effects(m, hit=(0, -6.0, .9), ward=(0, -1.30, 0), W=.95, H=1.75, big=1.0, ribs=6, clods=5, pit=(1.35, 1.65), wisps=2, windows=1)

# ---------------------------------------------------------------- moves
HIP0 = P['hips'][2]


def sit(pull=0., open_=0., back=0., head=(0, 0, 0), left=(.42, 1.20), lay=0.):
    """pull: how far the right hand draws the string (metres), open_: it has let go and stands in the air, left: where the other hand lies on the strings, lay: both palms still the strings."""
    p = {'hips': dict(rot=(-4 - back, 0, 0), loc=(0, .06, SEAT + .10 - HIP0)), 'spine': (4 - back * .5, 0, 0), 'chest': (4 - back, 0, -12), 'neck': (0, 0, 2), 'head': (-10 + head[0], 4 + head[1], 12 + head[2]), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .47, -.60 + .07 * (q > 0), an[2]), (q * .75, -1, .5), q * 26)
    n = -HN if HN[0] > 0 else HN                                          # to his right
    r = hp(u_, zm) + n * (.05 + pull * .9 + .10 * open_) + UP * .22 * open_ + A(0, .06, 0) * open_
    m.hold(p, -1, r * (1 - lay) + (hp(.50, 1.10) + n * .06) * lay, unit(UP * .85 - HU * .35), unit(-n * .9 - HU * .2), (-.95, .35, -.35))
    l = hp(*left) - n * (.07 - .02 * lay)
    m.hold(p, 1, l, unit(UP * .85 - HU * .45), unit(n), (.95, .2, -.55))
    return p


def pluck(tr, L):
    """live(): the string follows the fingers and swings back."""
    x = sorted({0: 0., L: 0., **tr})
    v = pchip(x, [float({0: 0., L: 0., **tr}[i]) for i in x], np.arange(L + 1))
    n = -HN if HN[0] > 0 else HN
    return lambda a, f: a._set('string', None, Vector(n * v[f]))


READY = sit()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 48: sit(back=1.5, head=(3, 0, -6)), L: READY}, m.blink({}, 40, 88), pluck({}, L), loop=True, step=3)
H = 34
K = {}
ribs_up(m, K, H, 13)
crumbs(m, K, H - 3, (0, -6, .1), .85, .7)
ring_(m, K, H - 2, (HO[0] + .3, HO[1] + .35, 0), 1.2, 16)
whisper(m, K, H - 2, tuple(HO + A(.3, .3, .5)), .8, 26)
eyes_(K, (0, 1), (12, .5), (H - 2, .5), (H + 1, 1.6), (H + 14, 1.2), (75, 1))
W1 = lambda k: sit(k, 0, 0, (4, 0, 4))
m.play('attack', 75, {10: W1(.02), 22: W1(.26), H - 3: W1(.28), H: sit(.30, 1., -3, (-4, 0, 0)), H + 5: sit(.34, 1.4, -4, (-6, 0, -2)), 56: sit(.30, 1.2, -3, (-5, 0, -2)), 75: READY}, K,
       pluck({10: 0, 22: .22, H - 3: .24, H: -.10, H + 2: .07, H + 4: -.05, H + 6: .03, H + 8: -.02, H + 11: 0}, 75), hit=H)
K = {}
window_(m, K, 13, 46, 28)
eyes_(K, (0, 1), (12, .4), (46, .4), (60, 1))
ST_ = lambda b=0: sit(0, 0, b, (12, 0, -4), (.40, 1.18), 1.)
m.play('defend', 63, {12: ST_(), 28: ST_(), 31: ST_(6), 38: ST_(), 46: ST_(), 63: READY}, K, pluck({}, 63), guard=(13, 46))
S = 64
K = {}
open_grave(m, K, 1, 44)
crumbs(m, K, 14, (0, -.1, .05), 1.0, .5)
whisper(m, K, 42, tuple(HO + A(.3, .3, .5)), .7, 22)
eyes_(K, (0, .05), (40, .05), (46, 1.4), (S, 1))
DOZE = sit(0, 0, -3, (20, 0, -4), (.40, 1.18), 1.)
m.play('summon', S, {0: DOZE, 38: DOZE, 46: sit(.05, .5, 2, (-4, 0, 0)), S: READY}, K, pluck({}, S), root={0: (0, 0, -2.6), 5: (0, 0, -2.55), 30: (0, 0, .03), 34: (0, 0, 0), S: (0, 0, 0)})
if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=28, yaw=26, pitch=8, zoom=1.12), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
