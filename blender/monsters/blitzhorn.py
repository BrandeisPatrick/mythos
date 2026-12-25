"""Blitzhorn: a football for a trunk, a helmet for a head, and it charges. The laces run along its back."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Monster('blitzhorn', 'Blitzhorn, Breaker of Lines', deck='Sports', role='medium', attribute='EARTH', type='Beast', level=6,
            atk=2500, defense=1700, accent=ORANGE, range='melee', reach=3.7,
            lore='There was a line here once, painted white from end to end. He was told not to cross it. He has kept a piece of it on his horn.')
C, RB, LB = np.array((0, .52, 1.32)), .74, 1.36                             # the ball
HC = np.array((0, -1.12, 1.44))                                              # the helmet
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .6, 1.05), (0, .6, 1.5), 'root')
m.bone('chest', (0, -.1, 1.30), (0, -.5, 1.38), 'hips')
m.bone('neck', (0, -.55, 1.38), (0, -.85, 1.42), 'chest')
m.bone('head', (0, -.85, 1.42), (0, -1.4, 1.40), 'neck')
tail = m.chain('tail', [(0, 1.80, 1.36), (0, 2.02, 1.30), (0, 2.20, 1.14), (0, 2.30, .92)], 'hips')
LEG = {'f': [(.50, -.18, 1.06), (.58, -.34, .64), (.56, -.24, .24)], 'b': [(.46, 1.10, 1.06), (.56, .96, .64), (.54, 1.18, .24)]}
quad(m, {'f': LEG['f']}, 'chest')
quad(m, {'b': LEG['b']}, 'hips')
m.mirror_bones()
m.bone('fx_burst', (0, -3.4, 1.4), (0, -3.4, 1.8), 'root')
m.bone('fx_ring', (0, -3.4, 1.4), (0, -3.4, 1.8), 'root')
m.bone('fx_ward', (0, -2.35, 1.3), (0, -2.35, 1.8), 'root')

# ---- the ball: four panels, a chalk stripe at each end, laces on top
k = np.linspace(-1, 1, 23)
prof = [(RB * max(math.cos(q * math.pi / 2), 0) ** .80 * (1 - .06 * q * q), q * LB) for q in k]
prof[0], prof[-1] = (0, -LB), (0, LB)
bl = lathe(prof, 48).rot(90)                                                 # its long way runs along Y


def leather(t):
    x, y, z = t.wx - C[0], t.wy - C[1], t.wz - C[2]
    tone(t)
    a = np.arctan2(x, z)
    r = np.maximum(np.hypot(x, z), .05)
    for q in (0, np.pi / 2, np.pi, -np.pi / 2):
        d = (a - q + np.pi) % (2 * np.pi) - np.pi
        seam(t, d * r, y, np.abs(d) < .8, None if q == 0 else CHALK)
    for s in (-1, 1):
        t.paint(CHALK, t.band(y, s * LB * .60, .15, .004)).shade(.3, t.band(y, s * LB * .60, .15, .004) * smoothstep(t.n[:, 2], .1, -.8), DUSK)
        for q in (.60 - .068, .60 + .068):
            t.paint(INK, t.band(y, s * LB * q, .022, .003))
    t.light(.22, t.band(np.abs(a), .75, .35, .2) * t.soft(.7 - np.abs(y), .2), '#fff0d0')
    kickoff(t, (.98, 1.40), .21, 'side')
    number(t, '7', (.34, 1.42), .44, 'side')


m.add(hide(bl.move(*C), leather), bones=['hips', 'chest'], power=2)
ls = [tube([(x * .19, C[1] + .10 + i * .155, C[2] + RB - .035 * abs(x) ** 2) for x in (-1, -.5, 0, .5, 1)], [.02, .033, .036, .033, .02], 8, 2) for i in range(-2, 4)]
ls.append(tube([(0, C[1] - .30, C[2] + RB - .03), (0, C[1] + .15, C[2] + RB + .012), (0, C[1] + .70, C[2] + RB - .06)], [.03, .03, .03], 8, 4))
m.add(cloth_(join(ls), lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (.2, CHALK), (1, '#ffffff')]))), 'hips')

# ---- shoulder pads: one chalk shell across
pd = [ball((.40, .40, .27), 26, 14).move(q * .52, -.16, 1.62) for q in (1, -1)]


def pads(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#a8968c'), (0, CHALK), (1, '#ffffff')])).shade(.45, t.hollow, DUSK)
    r = np.hypot(np.abs(t.wx) - .52, t.wy + .16)
    b = t.band(r, .315, .055, .004)
    t.paint(ORANGE, b)
    t.paint(INK, t.band(r, .27, .018, .003) + t.band(r, .36, .018, .003))


for g, s in zip(pd, 'LR'):
    m.add(cloth_(g.rot(0, 0, 0), pads), 'chest')

# ---- neck: a foam roll
nk = tube([(0, -.42, 1.36), (0, -.62, 1.40), (0, -.86, 1.43)], [.50, .52, .48], 28, 4)
m.add(cloth_(nk, lambda t: (tone(t, '#10162a', INK, STEEL, '#0a0e1c'), t.raise_(-.012, t.stripes(t.wy, .13, .16, soft=.01)))), bones=['chest', 'neck', 'head'], power=5)

# ---- the helmet
hm = fuse([ball((.60, .62, .58), 30, 20).move(0, .02, .05), ball((.55, .40, .40), 24, 16).move(0, -.10, -.18)], .045, 6, 5200).move(*HC)


def helm(t):
    x, y, z = t.wx - HC[0], t.wy - HC[1], t.wz - HC[2]
    tone(t)
    t.light(.35, smoothstep(t.n[:, 2] + .3 * np.abs(t.n[:, 0]), .95, 1.2), '#fff0d0')
    top = smoothstep(t.n[:, 2] + np.abs(t.n[:, 1]) * .7, .2, .5)
    t.paint(CHALK, t.soft(.135 - np.abs(x), .004) * top).paint(INK, t.soft(.082 - np.abs(x), .004) * top)
    # the opening: ink from the brow down, open to the front
    f = t.soft(-.18 - y - .30 * np.clip(-z, 0, 1), .006) * t.soft(.13 - z + .10 * np.abs(x), .006)
    t.paint(t.ramp(z, [(-.5, '#0a0e1c'), (.1, INK)]), f)
    e = np.hypot(y - .10, z + .10)
    s = smoothstep(np.abs(t.n[:, 0]), .5, .7)
    t.paint(INK, t.soft(.085 - e, .005) * s).paint(CHALK, t.soft(.05 - e, .004) * s)
    kickoff(t, (.30, HC[2] + .12), .13, 'side')
    t.shade(.4, t.hollow, DUSK)


m.add(shell_(hm, helm), 'head')
# the rim of the opening, and two bars
a = np.linspace(math.radians(-78), math.radians(78), 13)
rim = tube([(.585 * math.sin(q), HC[1] - .585 * math.cos(q) + .02, HC[2] + .165 + .055 * abs(math.sin(q))) for q in a], .038, 10, 2)
m.add(shell_(rim, lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (.2, CHALK), (1, '#ffffff')]))), 'head')
fc = (.36, -1, .02)
ep, en = land(hm, HC + (.235, -.4, .055), fc)
eyes(m, 'head', ep + en * .004, tuple(en * .8 + np.array(fc) * .2), .125, -18, socket=1.05)

# the muzzle, and the horn that carries the line
mz = fuse([tube([(0, .15, 0), (0, -.25, -.06), (0, -.52, -.12), (0, -.64, -.12)], [(.36, .27), (.33, .25), (.28, .21), (.20, .15)], 22, 4)], .04, 4, 1800).move(0, HC[1] - .28, HC[2] - .30)


def snout(t):
    tone(t, '#0c1122', INK, '#4a587c', '#0a0e1c')
    y = t.wy - HC[1]
    n = t.soft(.045 - np.hypot(np.abs(t.wx) - .12, (t.wz - HC[2] + .36) * 1.2), .006) * smoothstep(-t.n[:, 1], .3, .6)
    t.paint('#070a14', n).raise_(-.012, n)
    k = t.line([(-.9, HC[2] - .44), (-.6, HC[2] - .47), (-.35, HC[2] - .42)], .018, 'side', on=(t.wx, y, t.wz))
    t.shade(.6, k, '#05070f').raise_(-.01, k)


m.add(cloth_(mz, snout), 'head')
hn = tube([(0, HC[1] - .70, HC[2] - .26), (0, HC[1] - .90, HC[2] - .10), (0, HC[1] - 1.05, HC[2] + .20), (0, HC[1] - 1.06, HC[2] + .56), (0, HC[1] - 1.00, HC[2] + .78)], [.175, .155, .115, .06, .008], 22, 6)


def horn(t):
    t.paint(t.ramp(t.z, [(0, '#c9b8a4'), (.35, CHALK), (1.1, '#ffffff')]))
    for z, w in ((.40, .10), (.56, .05)):
        t.paint(ORANGE, t.band(t.z, z, w, .004))
    k = t.stripes(t.z, .10, .14, soft=.012) * t.soft(.30 - t.z, .03)
    t.shade(.35, k, DUSK).raise_(-.008, k)


m.add(shell_(hn, horn), 'head')
h2 = tube([(0, HC[1] - .52, HC[2] + .02), (0, HC[1] - .62, HC[2] + .16), (0, HC[1] - .66, HC[2] + .34)], [.085, .06, .006], 14, 4)
m.add(shell_(h2, horn), 'head')
bars = []
for z, r, dz in ((-.03, .66, .02), (-.52, .56, .05)):
    bars.append(tube([(r * math.sin(q) * .93, HC[1] - .06 - r * math.cos(q) * (1.02 if z > -.1 else 1.42), HC[2] + z + dz * abs(math.sin(q))) for q in np.linspace(math.radians(-84), math.radians(84), 11) if z < -.1 or abs(q) > .42], .030, 8, 2) if z < -.1 else
                join([tube([(s * r * math.sin(q) * .93, HC[1] - .06 - r * math.cos(q) * 1.02, HC[2] + z) for q in np.linspace(math.radians(84), math.radians(24), 6)], .030, 8, 2) for s in (1, -1)]))
for s in (1, -1):
    bars.append(tube([(s * .27, HC[1] - .69, HC[2] - .03), (s * .33, HC[1] - .80, HC[2] - .28), (s * .27, HC[1] - .78, HC[2] - .50)], .030, 8, 3))
m.add(shell_(join(bars), lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#a8968c'), (.2, CHALK), (1, '#ffffff')]))), 'head')
er = tube([(.36, HC[1] + .22, HC[2] + .44), (.48, HC[1] + .20, HC[2] + .62), (.52, HC[1] + .12, HC[2] + .84)], [(.12, .08), (.17, .06), (.02, .01)], 14, 4)
m.add(cloth_(er, rubber()), 'head', mirror=True)

# ---- legs, tail
for k, p in LEG.items():
    b = 'chest' if k == 'f' else 'hips'
    l = rope([np.add(p[0], (-.14, 0, .10)), p[0], p[1], p[2]], [.20, .275, .20, .155], 6, 0, 0)
    m.add(cloth_(l, sock(.24, 1.10, INK, ORANGE, (.42,)) if False else sock(.24, 1.05, CHALK, ORANGE, (.38, .56))), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    m.add(cleat(.235, 1.5).move(*p[2]), f'{k}3.L', mirror=True)
tl = tube([(0, 1.76, 1.36), (0, 2.02, 1.30), (0, 2.20, 1.14), (0, 2.30, .92)], [.075, .05, .042, .04], 10, 4)
m.add(cloth_(tl, rubber()), bones=['hips', *tail], power=5)
tf = tube([(0, 2.27, .98), (0, 2.33, .84), (0, 2.36, .62)], [.045, .095, .006], 12, 4)
m.add(cloth_(tf, lambda t: tone(t)), tail[-1])

burst(m, 'fx_burst', (0, -3.4, 1.4), 18, 1.15, .09, CONFETTI)
rings(m, 'fx_ring', (0, -3.4, 1.4), ((.75, .07, ORANGE), (1.02, .04, CHALK)))
net(m, 'fx_ward', (0, -2.35, 1.3), 2.8, 2.1)

# ---- moves
FT = {'f': ((.56, -.34, .24), (-.56, -.10, .24)), 'b': ((.54, 1.10, .24), (-.54, 1.32, .24))}
m.stance(plant(m, {'hips': dict(loc=(0, 0, -.03), rot=(4, 0, -4)), 'neck': (6, 0, 4), 'head': (4, 0, 8)}, FT, {'f': (.25, -1, 0), 'b': (.25, -1, 0)}, 8))
pin(m, LEG)
wag = [dict(bones=tail, axis='y', amp=12, cycles=2, lag=.12)]
m.clip('idle', 76, {20: {'head': (4, 0, -3)}, 38: {'hips': dict(loc=(0, 0, -.035)), 'neck': (4, 0, 0), 'head': (3, 0, -6)}, 58: {'head': (-4, 0, 2)}}, wave=wag, loop=True)
scrape = {'fL': {4: (0, 0, 0), 8: (0, -.08, .20), 12: (0, .30, .0), 15: (0, .30, .02), 19: (0, -.8, .30), 23: (0, -1.6, 0), 42: (0, -1.6, 0), 49: (0, -.8, .18), 56: (0, 0, 0)}}
gal = lambda a: {15 + a: (0, 0, 0), 20 + a: (0, -.9, .28), 24 + a: (0, -1.6, 0), 40: (0, -1.6, 0), 47 + a: (0, -.8, .16), 54 + a: (0, 0, 0)}
m.clip('attack', 66, {13: {'hips': dict(loc=(0, .36, -.14), rot=(6, 0, 2)), 'neck': (12, 0, 0), 'head': (4, 0, -4)}, 19: {'hips': dict(loc=(0, -.7, .10), rot=(-6, 0, 2)), 'neck': (6, 0, 0), 'head': (-4, 0, -6)},
                      24: {'hips': dict(loc=(0, -1.70, -.06), rot=(6, 0, 2)), 'neck': (10, 0, 0), 'head': (4, 0, -6)}, 28: {'hips': dict(loc=(0, -1.74, -.02), rot=(-3, 0, 2)), 'neck': (-24, 0, 0), 'head': (-26, 0, -6)},
                      36: {'hips': dict(loc=(0, -1.68, -.03), rot=(0, 0, 2)), 'neck': (-14, 0, 0), 'head': (-14, 0, -4)}, 52: {'hips': dict(loc=(0, -.6, .02))}},
       fx=[dict(bone='fx_burst', start=23, peak=32, hold=33, end=42), dict(bone='fx_ring', start=23, peak=30, hold=31, end=37)], wave=wag, hit=24, ik={**scrape, 'fR': gal(1), 'bL': gal(3), 'bR': gal(2)})
low = lambda y: {'hips': dict(loc=(0, y, -.16), rot=(6, 0, 2)), 'neck': (12, 0, 0), 'head': (2, 0, -6)}
m.clip('defend', 56, {9: low(0), 21: low(.16), 40: low(.03)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=40, end=48)], wave=wag, guard=(8, 42))
m.clip('summon', 62, {0: {'hips': dict(loc=(0, 0, -.42), rot=(3, 0, 2)), 'neck': (6, 0, 0), 'head': (-4, 0, -6)}, 14: {'hips': dict(loc=(0, 0, -.42), rot=(3, 0, 2)), 'neck': (6, 0, 0), 'head': (-4, 0, -6)},
                      28: {'hips': dict(loc=(0, .08, .05), rot=(-9, 0, 2)), 'neck': (-20, 0, 0), 'head': (-26, 0, -4)}, 35: {'hips': dict(loc=(0, .08, .05), rot=(-9, 0, 2)), 'neck': (-16, 0, 10), 'head': (-20, 0, 12)},
                      43: {'hips': dict(loc=(0, .06, .04), rot=(-7, 0, 2)), 'neck': (-14, 0, -10), 'head': (-18, 0, -18)}}, wave=wag)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=40, pitch=10, zoom=1.1))
