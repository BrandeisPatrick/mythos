"""Jabberclaw: two boxing gloves that grew a crab. The trunk is a punch ball, the thumbs of the gloves are the pincers."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Monster('jabberclaw', 'Jabberclaw, Bell of the First Round', deck='Sports', role='small', attribute='EARTH', type='Beast', level=3,
            atk=1300, defense=1900, accent=ORANGE, range='melee', reach=3.2,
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
m.bone('fx_burst', (0, -2.9, 1.0), (0, -2.9, 1.4), 'root')
m.bone('fx_ring', (0, -2.9, 1.0), (0, -2.9, 1.4), 'root')
m.bone('fx_ward', (0, -1.6, .95), (0, -1.6, 1.4), 'root')

# ---- the punch ball
B, C = (.56, .50, .43), np.array((0, .06, .93))


def ball_(t):
    x, y, z = t.wx - C[0], t.wy - C[1], t.wz - C[2]
    tone(t)
    a, r = np.arctan2(x / B[0], -y / B[1]), np.hypot(x, y)
    e = 2 * np.pi / 8
    d = ((a / e + .5) % 1 - .5) * e * np.maximum(r, .03)
    seam(t, d, z * 1.3 + r, t.soft(r - .20, .02))
    seam(t, (z + .10) * 1.0, a * .5, 1., None)
    t.light(.25, t.band(z, .20, .10, .06), '#fff0d0')
    kickoff(t, (0, -.06), .20, 'top')
    number(t, '1', (0, .90), .27, 'back')


bd = ball(B, 48, 26).move(*C)
m.add(hide(bd, ball_), 'hips')
# head guard: a padded roll as the brow, the ink band below it
q = np.linspace(math.radians(-68), math.radians(68), 13)
roll_ = tube([(B[0] * 1.01 * math.sin(a), C[1] - B[1] * 1.01 * math.cos(a), 1.10 - .05 * abs(math.sin(a)) ** 2) for a in q], [.03] + [.082] * 11 + [.03], 14, 2)


def pad(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (0, CHALK), (1, '#ffffff')]))
    k = t.stripes(t.z, .19, .10, soft=.008)
    t.shade(.5, k, DUSK).raise_(-.012, k).shade(.4, t.hollow, INK)


m.add(cloth_(roll_, pad), 'hips')


def brow_(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#0c1122'), (.6, INK)]))


bz = tube([(B[0] * .985 * math.sin(a), C[1] - B[1] * .985 * math.cos(a), .945) for a in q[1:-1]], [(.03, .05)] + [(.055, .105)] * 9 + [(.03, .05)], 12, 2)
m.add(cloth_(bz, brow_), 'hips')
fc = (.34, -1, .14)
ep, en = land(join([bz.copy()]), (.19, -.40, .950), fc)
eyes(m, 'hips', ep + en * .002, tuple(en * .6 + np.array(fc) / np.linalg.norm(fc) * .4), .118, -20, socket=1.02)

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
    x, y, z = t.wx - WR[0], t.wy - WR[1], t.wz - WR[2]
    tone(t)
    seam(t, z - .02 - .10 * np.sin((y + .1) * 4), y, smoothstep(np.abs(t.n[:, 0]), .2, .5))
    f = t.soft(.24 + y, .004)                                               # fold over the knuckles
    t.shade(.35, t.band(y, -.40, .03, .02) * smoothstep(t.n[:, 2], .1, .6), DUSK)
    t.light(.22, smoothstep(t.n[:, 2] - t.n[:, 1] * .4, .8, 1.1), '#fff0d0')
    kickoff(t, (0, 0), .10, 'top', on=(-(t.wx - WR[0]), -(t.wy - WR[1] + .26), t.wz))


mt = fuse([ball((.225, .27, .235), 22, 14).move(.02, -.32, .06), ball((.19, .20, .20), 18, 12).move(.02, -.12, .02), ball((.20, .17, .19), 18, 12).move(.03, -.47, .0),
           tube([(0, .02, 0), (0, -.1, 0)], [.13, .17], 16, 3)], .03, 6, 2600).move(*WR)
m.add(hide(mt, glove), 'hand.L', mirror=True)
th = fuse([tube([(-.06, -.14, -.10), (-.19, -.26, -.13), (-.24, -.42, -.10), (-.18, -.56, -.05)], [.10, .118, .11, .075], 16, 4)], .026, 4, 900).move(*WR)


def thumb(t):
    tone(t)
    seam(t, t.wz - WR[2] + .115, t.wy, smoothstep(np.abs(t.n[:, 0]), .2, .5))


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
        p_.v = c_ + (p_.v - c_) * 1.2

burst(m, 'fx_burst', (0, -2.9, 1.0), 16, .95, .07, CONFETTI)
rings(m, 'fx_ring', (0, -2.9, 1.0))
net(m, 'fx_ward', (0, -1.6, .95), 2.0, 1.5)

# ---- moves
H = lambda s, up=.1, inn=.2: ((0, up, 1), (-s * inn, -1, up))
B_ = dict(out=(1, .5, -.4), hold=0)
FEET = {k: ((far * math.cos(math.radians(an)), far * math.sin(math.radians(an)), .26), (-far * math.cos(math.radians(an)), far * math.sin(math.radians(an)), .26)) for k, an, far in LEGS}
st = plant(m, {'hips': dict(rot=(-7, 0, -6), loc=(0, 0, .02))}, FEET, (.5, 0, 1), 0)
m.stance(P(m, st, L=(1.00, -.80, 1.04), R=(-.92, -.92, .80), hand_L=H(1, .15), hand_R=H(-1, .1), **B_))
pin(m, KN)
bob = lambda dz, l, r: P(m, {'hips': dict(loc=(0, 0, dz))}, L=l, R=r, hand_L=H(1, .15), hand_R=H(-1, .1), **B_)
m.clip('idle', 60, {15: bob(.035, (1.00, -.82, 1.08), (-.92, -.89, .83)), 30: bob(-.025, (.98, -.78, .99), (-.94, -.94, .78)), 45: bob(.035, (1.02, -.78, 1.07), (-.90, -.94, .85))}, loop=True)
open_ = lambda a: {'thumb.L': (0, 0, -a), 'thumb.R': (0, 0, a)}
hop = {f'{k}{s}': {9: (0, 0, 0), 13 + i: (0, -.6, .20), 16 + i: (0, -1.05, 0), 34: (0, -1.05, 0), 40 + i: (0, -.5, .12), 46 + i: (0, 0, 0)} for i, k in enumerate(KN) for s in 'LR'}
S = lambda y, z, turn, l, r, a=0: {**P(m, {'hips': dict(loc=(0, y, z), rot=(4, 0, turn))}, L=l, R=r, hand_L=H(1, 0, .1), hand_R=H(-1, 0, .1), **B_), **open_(a)}
m.clip('attack', 58, {9: S(.22, -.08, -14, (.62, -.70, 1.02), (-.92, .02, .84), 10), 15: S(-.85, .03, -22, (.10, -2.05, 1.05), (-.95, -.75, .85)), 18: S(-1.0, -.02, 0, (.55, -1.75, 1.0), (-.5, -1.6, .9)),
                      21: S(-1.08, -.05, 24, (.90, -1.45, 1.0), (-.04, -2.42, 1.0)), 30: S(-1.10, -.05, 25, (.90, -1.45, 1.0), (-.04, -2.44, .99)), 42: S(-.4, .02, 4, (.78, -1.35, 1.08), (-.68, -1.35, .9))},
       fx=[dict(bone='fx_burst', start=20, peak=28, hold=29, end=37), dict(bone='fx_ring', start=20, peak=26, hold=27, end=33)], hit=21, ik=hop)
up = lambda y: P(m, {'hips': dict(loc=(0, y, -.16), rot=(8, 0, 6))}, L=(.24, -.86 + y, 1.0), R=(-.24, -.88 + y, .96), hand_L=((-.15, -.3, 1), (-.1, -1, -.3)), hand_R=((.15, -.3, 1), (.1, -1, -.3)), **B_)
m.clip('defend', 54, {8: up(0), 20: up(.12), 38: up(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
low = P(m, {'hips': dict(loc=(0, 0, -.30), rot=(6, 0, 6))}, L=(.48, -.88, .45), R=(-.48, -.88, .45), hand_L=H(1, 0), hand_R=H(-1, 0), **B_)
beat = lambda x: P(m, {'hips': dict(loc=(0, .03, .08), rot=(-12, 0, 4))}, L=(x, -.80, 1.42), R=(-x, -.80, 1.42), hand_L=((-.3, .2, 1), (-.8, -1, 0)), hand_R=((.3, .2, 1), (.8, -1, 0)), **B_)
m.clip('summon', 60, {0: low, 13: low, 25: beat(.85), 30: beat(.50), 36: beat(.80), 41: beat(.50), 47: beat(.60)})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=14, zoom=.95))
