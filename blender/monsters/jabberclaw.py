"""Jabberclaw: a punch ball that grew legs. One claw is a boxing glove, far too big; the other is the punch pad that goes with it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Monster('jabberclaw', 'Jabberclaw, Bell of the First Round', deck='Sports', role='small', attribute='EARTH', type='Beast', level=3,
            atk=1300, defense=1900, accent=ORANGE, range='melee', reach=3.5,
            lore='The gym closed, the lights went out, and the lost gloves in the corner began to spar. By morning they had found legs, a temper and the key.')
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .70), (0, 0, 1.05), 'root')
LEGS, KN = [('a', -30, .98), ('b', 12, 1.06), ('c', 54, .98)], {}
for k, an, far in LEGS:
    c, s = math.cos(math.radians(an)), math.sin(math.radians(an))
    KN[k] = [(.38 * c, .34 * s, .62), (.76 * c, .74 * s, .86), (far * c, far * s, .26)]
quad(m, KN)
SH, EL, WR = np.array((.42, -.30, .72)), np.array((.74, -.50, .70)), np.array((.78, -.86, .92))
m.chain('arm', [SH, EL, WR], 'hips', '.L')
m.bone('hand.L', WR, WR + (0, -.3, 0), 'arm2.L')
m.bone('thumb.L', WR + (-.10, -.20, -.10), WR + (-.22, -.44, -.08), 'hand.L')
m.mirror_bones()
m.bone('fx_burst', (0, -3.3, 1.0), (0, -3.3, 1.4), 'root')
m.bone('fx_ring', (0, -3.3, 1.0), (0, -3.3, 1.4), 'root')
m.bone('fx_ward', (0, -2.0, 1.0), (0, -2.0, 1.4), 'root')

# ---- the punch ball
B, C = (.56, .50, .43), np.array((0, .06, .93))


def ball_(t):
    x, y, z = t.wx - C[0], t.wy - C[1], t.wz - C[2]
    tone(t)
    a, r = np.arctan2(x / B[0], -y / B[1]), np.hypot(x, y)
    e = 2 * np.pi / 8
    d = ((a / e + .5) % 1 - .5) * e * np.maximum(r, .03)
    p = np.floor(a / e + .5) % 2
    t.paint(t.ramp(t.n[:, 2], [(-1, '#0c1122'), (.1, INK), (1, STEEL)]), t.soft(np.where(p > .5, .5 * e * r - np.abs(d), -1.), .004) * t.soft(r - .20, .006))      # every other panel ink
    t.paint(CHALK, t.soft(.20 - r, .004) * t.soft(z, .02)).paint(INK, t.band(r, .20, .018, .003) * t.soft(z, .02))
    t.paint(INK, np.maximum(t.shape([(-.40, .885), (-.2, .80), (0, .775), (.2, .80), (.40, .885), (.30, .97), (0, .92), (-.30, .97)], 'front'), 0))
    seam(t, (np.abs(d) - .5 * e * r), z * 1.3 + r, t.soft(r - .22, .02))
    seam(t, (z + .10) * 1.0, a * .5, 1., None)
    t.light(.25, t.band(z, .20, .10, .06), '#fff0d0')
    number(t, '1', (0, .88), .30, 'back')


bd = ball(B, 48, 26).move(*C)
m.add(hide(bd, ball_), 'hips')
# laces over the crown, a mouth guard in front, two punch balls on stalks for eyes
ls = [tube([(x * .15, C[1] + .02 + i * .115, C[2] + B[2] * math.sqrt(1 - ((.02 + i * .115) / B[1]) ** 2 - (x * .15 / B[0]) ** 2) + .012) for x in (-1, -.5, 0, .5, 1)], [.018, .029, .031, .029, .018], 8, 2) for i in range(-2, 3)]
m.add(cloth_(join(ls), lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (.1, CHALK), (1, '#ffffff')]))), 'hips')
q = np.linspace(math.radians(-44), math.radians(44), 9)
gd = tube([(B[0] * .97 * math.sin(a), C[1] - B[1] * .97 * math.cos(a), .835 + .10 * abs(math.sin(a)) ** 1.5) for a in q], [(.02, .03)] + [(.045, .075)] * 7 + [(.02, .03)], 12, 2)


def guard_(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (0, CHALK), (1, '#ffffff')]))
    k = t.stripes(t.wx, .105, .10, soft=.006)
    t.shade(.55, np.maximum(k, t.band(t.wz - .10 * np.abs(t.wx / B[0]) ** 1.5, .835, .016, .005)), INK)


m.add(cloth_(gd, guard_), 'hips')
E_ = np.array((.21, -.40, 1.50))
m.add(hide(tube([(.15, -.20, 1.18), (.18, -.32, 1.32), tuple(E_)], [.075, .055, .05], 12, 4), bandage(1.1, 1.5)), 'hips', mirror=True)


def eyeball(t):
    tone(t)
    z = t.wz - E_[2]
    t.paint(INK, t.soft(.062 - np.abs(z - .01), .004) * t.soft(E_[1] + .05 - t.wy, .004)).paint(CHALK, t.band(z, .085, .022, .004))


eb = ball(.165, 22, 14).move(*E_)
m.add(hide(eb, eyeball), 'hips', mirror=True)
fc = (.26, -1, .10)
ep, en = land(eb, E_ + (.02, -.1, .01), fc)
eyes(m, 'hips', ep + en * .003, tuple(en), .115, -20, socket=1.02, wide=.55)
lid_ = tube([(E_[0] - .15, E_[1] - .09, E_[2] + .075), (E_[0], E_[1] - .14, E_[2] + .125), (E_[0] + .16, E_[1] - .05, E_[2] + .155)], [.024, .044, .024], 10, 4)
m.add(cloth_(lid_, lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (.1, CHALK), (1, '#ffffff')]))), 'hips', mirror=True)

# ---- legs of bandage
for k, an, far in LEGS:
    p = KN[k]
    m.add(hide(rope([p[0], p[1], np.array(p[1]) * .45 + np.array(p[2]) * .55, p[2]], [.08, .105, .085, .07], 6, 0, 0), bandage(.25, .95)), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    c, s = math.cos(math.radians(an)), math.sin(math.radians(an))
    tip = tube([np.add(p[2], np.subtract(p[1], p[2]) * .10), p[2], (far * c * 1.05, far * s * 1.05, .12), (far * c * 1.07, far * s * 1.07, 0)], [.062, .088, .07, .012], 14, 4)
    m.add(cloth_(tip, rubber()), f'{k}3.L', mirror=True)

# ---- the gloves
ar = rope([SH - (.12, -.12, 0), SH, EL, WR + (0, .06, 0)], [.08, .125, .115, .10], 6, 0, 0)
m.add(hide(ar, bandage(.5, 1.0)), bones=['arm1.L', 'arm2.L'], power=8, mirror=True)


def glove(t):
    side_ = np.where(t.wx > 0, 1, -1)
    k_ = np.where(t.wx > 0, 1.05, 1.8)                                       # the two gloves differ in size
    x, y, z = (t.wx - side_ * WR[0]) / k_, (t.wy - WR[1]) / k_, (t.wz - WR[2]) / k_
    tone(t)
    seam(t, z - .02 - .10 * np.sin((y + .1) * 4), y, smoothstep(np.abs(t.n[:, 0]), .2, .5))
    f = t.soft(.24 + y, .004)                                               # fold over the knuckles
    t.shade(.35, t.band(y, -.40, .03, .02) * smoothstep(t.n[:, 2], .1, .6), DUSK)
    t.light(.22, smoothstep(t.n[:, 2] - t.n[:, 1] * .4, .8, 1.1), '#fff0d0')
    kickoff(t, (0, 0), .10, 'top', on=(-x, -(y + .26), t.wz))
    t.paint(CHALK, t.band(y, -.02, .05, .004)).paint(INK, t.band(y, -.055, .018, .003))


mt = fuse([ball((.225, .27, .235), 22, 14).move(.02, -.32, .06), ball((.19, .20, .20), 18, 12).move(.02, -.12, .02), ball((.20, .17, .19), 18, 12).move(.03, -.47, .0),
           tube([(0, .02, 0), (0, -.1, 0)], [.13, .17], 16, 3)], .03, 6, 2600).move(*WR)
m.add(hide(mt, glove), 'hand.L', mirror=True)
th = fuse([tube([(-.06, -.14, -.10), (-.19, -.26, -.13), (-.24, -.42, -.10), (-.18, -.56, -.05)], [.10, .118, .11, .075], 16, 4)], .026, 4, 900).move(*WR)


def thumb(t):
    tone(t)
    seam(t, (t.wz - WR[2]) / np.where(t.wx > 0, 1.05, 1.8) + .115, t.wy, smoothstep(np.abs(t.n[:, 0]), .2, .5))


m.add(hide(th, thumb), 'thumb.L', mirror=True)
cf = lathe([(.115, 0), (.155, .0), (.168, .02), (.162, .14), (.172, .23), (.16, .25), (.11, .25)], 32, 2)


def cuff(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (0, CHALK), (1, '#ffffff')]))
    a = np.arctan2(t.x, -t.y)
    for z in (.045, .205):
        t.paint(INK, t.band(t.z, z, .026, .003))
    laces(t, a * .16, t.z - .125, 2, .075, .10, .036, smoothstep(np.abs(a), 1.2, .8))
    t.shade(.4, t.hollow, INK)


m.add(cloth_(cf, cuff).aim(WR + (0, .19, -.03), (0, -1, .10), (0, 0, 1)), 'hand.L', mirror=True)

for p_ in m.parts:                                                           # gloves are always too big for the one who wears them
    if p_.w[1][0][:4] in ('hand', 'thum'):
        c_ = WR * (1 if p_.w[1][0][-1] == 'L' else -1, 1, 1)
        p_.v = c_ + (p_.v - c_) * (1.05 if p_.w[1][0][-1] == 'L' else 1.8)            # one hand for the jab, one for the knock-out

# the left claw is a punch pad: a thick curved cushion on a strap
m.parts = [p_ for p_ in m.parts if not (p_.w[1][0] in ('hand.L', 'thumb.L') and p_.w[1][0] == 'thumb.L') and not (p_.w[1][0] == 'hand.L' and p_.art is glove)]
aa = np.linspace(0, 2 * np.pi, 40, endpoint=False)
o_ = np.stack([.29 * np.sign(np.cos(aa)) * np.abs(np.cos(aa)) ** .75, .36 * np.sign(np.sin(aa)) * np.abs(np.sin(aa)) ** .75], 1)
pd_ = plate(o_, .15, .05, 5).bend_x(.75).move(*(WR + (0, -.24, .06)))


def pad_(t):
    x, z, y = t.wx - WR[0], t.wz - WR[2] - .06, t.wy
    front = smoothstep(-t.n[:, 1], .45, .7)
    tone(t, '#0c1122', INK, STEEL, '#070a14')
    e = np.maximum(np.abs(x) - .215, np.abs(z) - .285)
    t.paint(CHALK, t.band(e, .0, .030, .004) * front)
    kickoff(t, (0, .0), .175, 'front', on=(x, y, z))
    t.paint(ORANGE, t.soft(.05 - np.abs(z), .004) * (1 - front) * smoothstep(t.n[:, 1], .2, .5))


m.add(hide(pd_, pad_), 'hand.L')

burst(m, 'fx_burst', (0, -3.3, 1.0), 16, .95, .07, CONFETTI)
rings(m, 'fx_ring', (0, -3.3, 1.0))
net(m, 'fx_ward', (0, -2.0, 1.0), 2.0, 1.5)

# ---- moves
H = lambda s, up=.1, inn=.2: ((0, up, 1), (-s * inn, -1, up))
B_ = dict(out=(1, .5, -.4), hold=0)
FEET = {k: ((far * math.cos(math.radians(an)), far * math.sin(math.radians(an)), .26), (-far * math.cos(math.radians(an)), far * math.sin(math.radians(an)), .26)) for k, an, far in LEGS}
st = plant(m, {'hips': dict(rot=(-7, 0, -6), loc=(0, 0, .02))}, FEET, (.5, 0, 1), 0)
m.stance(P(m, st, L=(1.00, -.80, 1.04), R=(-1.02, -.70, .86), hand_L=H(1, .15), hand_R=H(-1, .1), **B_))
pin(m, KN)
bob = lambda dz, l, r: P(m, {'hips': dict(loc=(0, 0, dz))}, L=l, R=r, hand_L=H(1, .15), hand_R=H(-1, .1), **B_)
m.clip('idle', 60, {15: bob(.035, (1.00, -.82, 1.08), (-1.02, -.67, .89)), 30: bob(-.025, (.98, -.78, .99), (-1.04, -.72, .83)), 45: bob(.035, (1.02, -.78, 1.07), (-1.00, -.72, .91))}, loop=True)
open_ = lambda a: {'thumb.L': (0, 0, -a), 'thumb.R': (0, 0, a)}
hop = {f'{k}{s}': {9: (0, 0, 0), 13 + i: (0, -.6, .20), 16 + i: (0, -1.05, 0), 34: (0, -1.05, 0), 40 + i: (0, -.5, .12), 46 + i: (0, 0, 0)} for i, k in enumerate(KN) for s in 'LR'}
S = lambda y, z, turn, l, r, a=0: {**P(m, {'hips': dict(loc=(0, y, z), rot=(4, 0, turn))}, L=l, R=r, hand_L=H(1, 0, .1), hand_R=H(-1, 0, .1), **B_), **open_(a)}
m.clip('attack', 58, {9: S(.22, -.08, -14, (.62, -.70, 1.02), (-1.05, .10, .90), 10), 15: S(-.85, .03, -22, (.10, -2.05, 1.05), (-1.10, -.55, .90)), 18: S(-1.0, -.02, 0, (.55, -1.75, 1.0), (-.70, -1.35, .95)),
                      21: S(-1.08, -.05, 24, (.90, -1.45, 1.0), (-.08, -2.12, 1.02)), 30: S(-1.10, -.05, 25, (.90, -1.45, 1.0), (-.08, -2.14, 1.01)), 42: S(-.4, .02, 4, (.78, -1.35, 1.08), (-.95, -1.05, .92))},
       fx=[dict(bone='fx_burst', start=20, peak=28, hold=29, end=37), dict(bone='fx_ring', start=20, peak=26, hold=27, end=33)], hit=21, ik=hop)
up = lambda y: P(m, {'hips': dict(loc=(0, y, -.16), rot=(8, 0, 6))}, L=(.62, -.80 + y, .98), R=(-.36, -.80 + y, .90), hand_L=((-.15, -.3, 1), (-.1, -1, -.3)), hand_R=((.15, -.3, 1), (.1, -1, -.3)), **B_)
m.clip('defend', 54, {8: up(0), 20: up(.12), 38: up(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
low = P(m, {'hips': dict(loc=(0, 0, -.30), rot=(6, 0, 6))}, L=(.48, -.88, .45), R=(-.75, -.62, .62), hand_L=H(1, 0), hand_R=H(-1, 0), **B_)
beat = lambda x: P(m, {'hips': dict(loc=(0, .03, .08), rot=(-12, 0, 4))}, L=(x, -.80, 1.42), R=(-x - .18, -.66, 1.36), hand_L=((-.3, .2, 1), (-.8, -1, 0)), hand_R=((.3, .2, 1), (.8, -1, 0)), **B_)
m.clip('summon', 60, {0: low, 13: low, 25: beat(1.0), 30: beat(.62), 36: beat(.92), 41: beat(.62), 47: beat(.70)})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=14, zoom=.95))
