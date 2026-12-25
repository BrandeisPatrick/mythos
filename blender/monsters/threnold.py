"""Threnold, Cellist of the Quiet Ground. Sits on a gravestone and plays a cello that is a rib cage; the bow draws bones out of the earth."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('threnold', 'Threnold, Cellist of the Quiet Ground', H=2.30, build='m', deck='Undead', role='small', attribute='DARK', type='Spellcaster', level=4, atk=1700, defense=1300, accent=TEAL,
         range='ranged', lore='He plays one note each evening. The front row has been dead for a century and still rises for it, out of politeness.')
U, P = m.U, m.P
m.hands(left=95, right=105)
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
    t.paint(t.ramp(z, [(-.5, INK0), (.1, INK1)])).light(.2, np.exp(-((z + .36) / .05) ** 2) * (np.abs(x) < .12), INK4)      # black silk under the mask


head_(m, face, dens_=.8)
# the mask: the upper half of a skull, carved, with sockets that lie deep, a ridge, cheek bones and a row of teeth
az, el = np.linspace(-1.22, 1.22, 35), np.linspace(-.80, .80, 25)
G = []
sock = lambda a, e: np.hypot((np.abs(a) - .46) / .25, (e - .03 - .10 * (np.abs(a) - .46)) / .215)
for e in el:
    d = sock(az, e)
    lift_ = .050 - .085 * (1 - smoothstep(d, .45, 1.10)) + .024 * np.exp(-((d - 1.22) / .20) ** 2)
    lift_ += .040 * np.exp(-((np.abs(az) - .66) / .24) ** 2 - ((e + .36) / .13) ** 2)                   # cheek bones
    lift_ += .045 * np.exp(-(az / .10) ** 2 - ((e + .10) / .20) ** 2) - .060 * np.exp(-(az / .10) ** 2 - ((e + .40) / .085) ** 2)
    lift_ += .022 * np.exp(-((e - .33) / .09) ** 2) * np.exp(-((np.abs(az) - .42) / .30) ** 2)              # brow
    top_ = 1 - .10 * np.abs(az) ** 2 * (e > 0)
    G.append(m.skull(az * (1 - .30 * smoothstep(-e, .45, .80)), e * top_, lift_ * U))
g = loft(G, 1, 1, .012 * U); g.sharp = 180


def mask(t):
    x, z = (t.wx - m.HC[0]) / U, (t.wz - m.HC[2]) / U
    e = np.arcsin(np.clip(z / .50, -.98, .98)); a = np.arcsin(np.clip(x / (.395 * np.maximum(np.cos(e), .2)), -.98, .98))
    d = sock(a, e)
    t.paint(t.ramp(z, [(-.40, BONE1), (-.12, BONE2), (.25, BONE3)]))
    t.shade(.55, np.exp(-np.maximum(d - .95, 0) ** 2 / .05), PLUM).paint(INK0, t.soft((1.0 - d) * .24 * .4 * U)).paint(TEAL0, np.exp(-(d / .6) ** 2) * .7)
    t.paint(INK0, t.soft((1 - np.hypot(x / (.034 + .10 * np.clip(-.13 - z, 0, .1)), (z + .195) / .052)) * .034 * U))
    k = x / .050
    tm = t.soft((-.300 - z) * U)
    t.paint(BONE3, tm).paint(INK1, tm * t.soft((.0075 - np.abs(k - np.floor(k) - .5) * .050) * U)).paint(PLUM, t.soft((.007 - np.abs(z + .300)) * U))
    t.paint(TEAL1, t.soft((.011 - np.abs(np.abs(x) - .185)) * U) * (z < -.12) * (z > -.24))
    t.shade(.4, t.hollow, PLUM)


m.add(dens(g.paint('#ffffff').use('bone').brush(mask), 1.9), 'head')
m.eyes(TEAL2, x=.178, z=.012, w=.075, h=.040, slant=.06, lift=.020)
coif(m, lambda a, e: .045 + .17 * np.exp(-((e - .85) / .42) ** 2) * np.exp(-((np.abs(a) - .3) / 1.1) ** 2) + .07 * np.exp(-((e - .2) / .5) ** 2), streak=BONE2,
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

# ---------------------------------------------------------------- the cello: a rib cage of ivory, its spine the finger board
half = [(.0, 0), (.19, .012), (.32, .10), (.345, .23), (.29, .35), (.205, .44), (.205, .52), (.27, .62), (.27, .74), (.185, .85), (.05, .90)]
line_ = [(x, z) for x, z in half] + [(-x, z) for x, z in half[::-1]][0:-1]
CB = A(-.06, -.74, .14)                                                      # where the body begins
CD = unit(A(.27, .30, 1.0))                                                 # which way it leans
CF = unit(A(-.05, -1, .30))
m.bone('cello', CB, CB + CD * 1.2, 'root')
RIBS = [(z, x) for z, x in ((.785, .215), (.690, .255), (.590, .235), (.395, .245), (.290, .310), (.185, .310), (.090, .240))]


def cello(t):
    x, z = t.x, t.z
    fr = (t.n @ CF.astype(np.float32) > .25) * 1.
    bone(t, z, 0, .9)
    q = Pad(t, np.abs(x), z, fr)
    edge = t.soft(.008 - np.abs(_rim(t, x, z) - .026)) * fr
    t.paint(INK2, edge)
    h = t.soft(_rim(t, x, z) - .062) * fr
    t.paint(INK0, h).paint(TEAL1, h * np.exp(-((z - .24) / .20) ** 2) * .9).paint(TEAL, h * np.exp(-(x / .13) ** 2 - ((z - .24) / .13) ** 2) * .9).paint(TEAL1, h * np.exp(-(x / .12) ** 2 - ((z - .66) / .13) ** 2) * .9)
    t.raise_(-.012, h)
    t.paint(BONE1, (1 - fr) * .5).shade(.5, t.hollow, PLUM)


def _rim(t, x, z):
    d, _ = t._way(x, z, np.array(line_, float), True, 6)
    return d


g = plate(line_, .13, .045, 5, 5, 180)
g.v[:, 1] += np.where(g.v[:, 1] > .06, .035 * np.clip(1 - np.hypot(g.v[:, 0] / .28, (g.v[:, 2] - .42) / .44), 0, 1), 0)
g.p0 = g.v.copy()
pl = lambda g, up=0.: g.move(0, 0, up).aim(CB, CD, CF)
m.add(dens(pl(g.use('bone').brush(cello)), 1.3), 'cello')
rb = []
for z, x in RIBS:
    for q in (1, -1):
        rb.append(tube([(q * .012, -.118, z + .020), (q * x * .45, -.148, z + .032), (q * x * .82, -.128, z + .002), (q * x, -.070, z - .040)], [.017, .021, .019, .013], 7, 3, sharp=180))
rb.append(tube([(0, -.120, .83), (0, -.128, .45), (0, -.112, .05)], [.022, .030, .014], 8, 3, sharp=180))
m.add(dens(pl(many([r.paint('#ffffff').use('bone') for r in rb]).brush(lambda t: (bone(t, t.z * 0 + t.wz, .1, 1.0), t.shade(.35, smoothstep(np.abs(t.x) * 0 + t.hollow, .2, .8), PLUM)))), 1.2), 'cello')
m.add(pl(tube([(0, -.135, .55), (0, -.120, .78), (0, -.060, 1.05), (0, -.030, 1.30)], [(.034, .012), (.030, .014), (.026, .022), (.022, .022)], 10, 3, sharp=180).use('cloth').brush(
    lambda t: t.paint(INK1).paint(BONE2, t.stripes(t.z, .075, .45) * (t.z > .35)).shade(.3, t.hollow, VIOLET)), 0.), 'cello')                # the finger board is a spine: a white vertebra in every step
m.add(pl(block((.030, .006, .92), 1, 0).move(0, -.160, .62).rot(-1.5, 0, 0).paint(TEAL2).use('glow:' + TEAL2)), 'cello')
a = np.linspace(0, 1, 16)
sp = np.stack([0 * a, -.030 - .085 * a * 0 + -.060 * np.sin(a * 4.4 * pi / 2) * (1 - .55 * a), 1.34 + .02 + .062 - .062 * np.cos(a * 4.4 * pi / 2) * (1 - .55 * a)], 1)
m.add(pl(tube(sp, [.030 - .012 * k for k in a], 10, 1, sharp=180).use('bone').brush(lambda t: bone(t, t.z, 1.2, 1.5))), 'cello')
for z in (1.28, 1.36):
    m.add(pl(longbone((-.115, -.03, z), (.115, -.03, z), .012, 1.6, 8, 2).brush(lambda t: bone(t, t.x, -.4, .1))), 'cello')
m.add(pl(tube([(0, 0, .03), (0, 0, -.17)], [.016, .004], 8, 1).paint(INK1).use('metal')), 'cello')

# ---------------------------------------------------------------- the bow: a long thin bone with one line of light
gr, gx, gp = m.grip[-1]
gx = unit(gx)
m.bone('bow', gr, gr + gx * .4, 'hand.R')
b0, b1 = gr - gx * .10, gr + gx * .98
m.add(longbone(b0, b1, .017, 1.6, 9, 3).brush(lambda t: bone(t, t.z, -.3, .5)), 'bow')
bd = unit(np.cross(gx, np.cross(gp, gx)))                                   # the hair lies on the side of the palm
m.add(tube([b0 + gx * .10 + bd * .050, (b0 + b1) / 2 + bd * .052, b1 - gx * .03 + bd * .040], [(.012, .004)] * 3, 6, 2).paint(TEAL2).use('glow:' + TEAL2), 'bow')

m.budget = 45000
effects(m, hit=(0, -6.0, .9), ward=(0, -1.30, 0), W=.95, H=1.75, big=1.0, ribs=6, clods=5, pit=(1.35, 1.65), wisps=2, windows=1)

# ---------------------------------------------------------------- moves
HIP0 = P['hips'][2]
C0 = lambda u, x=0., y=0.: CB + CD * u + unit(np.cross(CD, CF)) * x + CF * y


def sit(bow=0., lift_=0., back=0., head=(0, 0, 0), left=1.06, tilt=0., away=0.):
    """bow: where the bow stands on the strings (-1..1), lift_: it leaves them (metres), left: height of the left hand on the neck."""
    p = {'hips': dict(rot=(-4 - back, 0, 0), loc=(0, .06, SEAT + .10 - HIP0)), 'spine': (5 - back * .5, 0, 0), 'chest': (6 - back, tilt, -6 + bow * 4), 'neck': (2, 0, 3), 'head': (6 + head[0], -8 + head[1], 12 + head[2]), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .47, -.62 + .07 * (q > 0), an[2]), (q * .75, -1, .5), q * 26)
    m.hold(p, 1, C0(left, .02, .045), unit(A(.25, -.35, .8)), unit(-CF * .7 + A(-.8, .2, 0)), (.95, .25, -.55))
    bx = unit(np.cross(CD, CF)); bx = bx * np.sign(bx[0])
    d = unit(bx - CF * .06 + CD * .10)
    x = C0(.40, 0, .185 + away) - d * (.46 - .34 * bow) + A(0, -.4, 1) * lift_
    d = unit(d + A(0, -.1, .7) * lift_)
    m.hold(p, -1, x, d, unit(-CF * .55 - CD * .85), (-.95, .35, -.10))
    return p


READY = sit()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 24: sit(-.28, left=1.06), 72: sit(.30, back=1, left=1.06), L: READY}, m.blink({}, 40, 88), loop=True, step=3)
H = 34
K = {}
ribs_up(m, K, H, 13)
crumbs(m, K, H - 3, (0, -6, .1), .85, .7)
ring_(m, K, H - 12, (0, -.6, 0), 1.2, 16)
whisper(m, K, H - 8, (0, -.8, .4), .8, 26)
for f, v in ((0, 1), (12, .35), (H - 4, .35), (H, 1.35), (H + 14, 1.1), (76, 1)):
    K.setdefault(f, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
m.play('attack', 76, {10: sit(-.75, .0, 0, (4, 0, 0)), 20: sit(-.85, .42, 7, (-12, 0, -4), tilt=3), 26: sit(-.85, .42, 7, (-13, 0, -4), tilt=3), 30: sit(-.85, .02, -3, (6, 0, 0)), H: sit(.70, .0, -6, (10, -4, 8), .98), H + 5: sit(1.0, .03, -5, (8, -6, 10), .98), 56: sit(1.0, .10, 0, (0, -4, 6)), 76: READY}, K, hit=H)
K = {}
window_(m, K, 13, 46, 28)
m.play('defend', 62, {12: sit(.2, .30, 3, (6, 6, -12), away=.03, tilt=-2), 28: sit(.2, .30, 3, (6, 6, -12), away=.03, tilt=-2), 31: sit(.2, .30, 9, (12, 6, -12), away=.03, tilt=-2), 38: sit(.2, .30, 3, (6, 6, -12), away=.03, tilt=-2), 46: sit(.2, .30, 3, (6, 6, -12), away=.03, tilt=-2), 62: READY}, K, guard=(13, 46))
S = 64
K = {}
open_grave(m, K, 1, 44)
crumbs(m, K, 14, (0, -.1, .05), 1.0, .5)
whisper(m, K, 38, (0, -.8, .4), .7, 24)
for f, v in ((0, .05), (40, .05), (46, 1.25), (S, 1)):
    K.setdefault(f, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
DOZE = sit(-.8, .0, -3, (14, 0, -6))
m.play('summon', S, {0: DOZE, 38: DOZE, 44: sit(-.85, .0, 2, (-4, 0, 0)), 56: sit(.35, .0, 0, (2, 0, 2)), S: READY}, K, root={0: (0, 0, -2.5), 5: (0, 0, -2.45), 30: (0, 0, .03), 34: (0, 0, 0), S: (0, 0, 0)})
if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=22, yaw=24, pitch=6, zoom=1.12), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
