"""Fairquill: a golf ball that learned to bristle. Dimples for skin, tees for spikes."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Monster('fairquill', 'Fairquill, Terror of the Back Nine', deck='Sports', role='small', attribute='EARTH', type='Beast', level=3,
            atk=1200, defense=2000, accent=ORANGE, range='melee', reach=3.2,
            lore='It lay in the rough for eleven years, and eleven caddies walked past. The twelfth bent down to pick it up and has worn thick gloves since.')
C, R = np.array((0, .12, .80)), .58
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .12, .60), (0, .12, 1.0), 'root')
m.bone('ball', C, C + (0, 0, .4), 'hips')
m.bone('head', (0, -.36, .66), (0, -.72, .60), 'hips')
LEG = {'f': [(.26, -.16, .46), (.34, -.26, .30), (.33, -.20, .15)], 'b': [(.26, .38, .46), (.35, .30, .30), (.34, .40, .15)]}
quad(m, LEG)
m.mirror_bones()
m.bone('fx_burst', (0, -2.8, .9), (0, -2.8, 1.3), 'root')
m.bone('fx_ring', (0, -2.8, .9), (0, -2.8, 1.3), 'root')
m.bone('fx_ward', (0, -1.45, .9), (0, -1.45, 1.3), 'root')


def dimpled(t):
    """Chalk, with shallow dimples of three sizes that fade out where the light is strongest; an ink moulding line, the number, the sign."""
    x, y, z = t.wx - C[0], t.wy - C[1], t.wz - C[2]
    t.paint(t.ramp(t.n[:, 2], [(-1, '#b79a8c'), (-.1, '#e8dccb'), (.8, '#ffffff')])).shade(.45, t.hollow, DUSK)
    d, rim, k = t.cells(.135, 6, jitter=.42)
    s = .26 + .16 * k
    q = np.clip((s - d) / (s * .6), 0, 1)
    q = q * q * (3 - 2 * q) * smoothstep(t.n[:, 2], 1.0, .55)
    t.shade(.20, q, '#8a6f8a').raise_(-.010, q)
    e = np.abs(x)
    b = t.soft(e - .40, .004)
    t.paint(t.ramp(t.n[:, 2], [(-1, RUST), (0, ORANGE), (.9, PEACH)]), b).shade(.22, b * q, DUSK)      # orange cheeks on both sides
    t.paint(INK, t.band(e, .405, .022, .003))
    number(t, '2', (0, .74), .32, 'back', ORANGE)
    kickoff(t, (.12, .74), .15, 'side')


m.add(shell_(ball(R, 44, 28).move(*C), dimpled), 'ball')

# ---- the spikes: tees in rows over the back
tees = []
TEE = [(.0, 0), (.022, .0), (.026, .16), (.034, .25), (.062, .305), (.066, .325), (.045, .325), (0, .300)]
for i, el in enumerate((14, 40, 66, 90, 114, 140)):                         # from brow to rump over the top
    n = (3, 5, 6, 5, 6, 4)[i]
    for j in range(n):
        w = (j - (n - 1) / 2) * (30 if n > 4 else 28)
        a, b = math.radians(el), math.radians(w)
        d = np.array((math.sin(b), -math.cos(a) * math.cos(b), math.sin(a) * math.cos(b)))
        lean = d + np.array((0, .55, .10))                                   # all combed backwards
        g = lathe(TEE, 10).scale(1.15, 1.15, 1.25 + .15 * math.sin(a)).aim(C + d * (R - .035), lean, (0, -1, 0))
        tees.append(g)
tk = join(tees)


def tee(t):
    t.paint(t.ramp(t.z, [(0, RUST), (.14, ORANGE), (.34, PEACH)]))
    t.paint(CHALK, t.soft(t.z - .37, .006)).paint(INK, t.band(t.z, .345, .028, .004))


m.add(shell_(tk, tee), 'ball')

# ---- the head: snout of leather under a visor
H0 = np.array((0, -.46, .70))
hd = fuse([ball((.27, .24, .23), 20, 14).move(0, .06, .02), tube([(0, 0, -.01), (0, -.18, -.05), (0, -.33, -.05), (0, -.42, -.03)], [(.21, .185), (.135, .12), (.075, .07), (.05, .05)], 18, 4)], .03, 5, 2600).move(*H0)


def snout(t):
    y, z = t.wy - H0[1], t.wz - H0[2]
    tone(t)
    seam(t, t.wx, y, smoothstep(t.n[:, 2], .3, .6) * t.soft(-y - .05, .02))
    b = t.shape([(-.19, .00), (-.18, .11), (-.03, .155), (.10, .13), (.10, .03), (-.06, -.02)], 'side', on=(t.wx, y, z))
    t.paint(INK, b)
    t.light(.2, smoothstep(z, -.02, -.2) * 0 + smoothstep(t.n[:, 2], .8, 1), '#fff0d0')


m.add(hide(hd, snout), 'head')
fc = (.60, -.78, .10)
ep, en = land(hd, H0 + (.14, -.10, .075), fc)
eyes(m, 'head', ep + en * .003, tuple(en * .85 + np.array(fc) * .15), .092, -16, socket=1.05)
m.add(shell_(ball((.058, .05, .052), 14, 10).move(*(H0 + (0, -.44, -.01))), rubber()), 'head')
a = np.linspace(math.radians(-72), math.radians(72), 13)
vs = []
for r_, z_ in ((.20, .215), (.275, .185), (.315, .195), (.33, .182), (.27, .160), (.19, .185)):      # a sun visor: brow and shade
    vs.append([(r_ * .98 * math.sin(q), -.02 - r_ * math.cos(q) * (1.06 if r_ > .3 else 1), z_ - .05 * abs(math.sin(q)) ** 2) for q in a])
vz = loft(vs, sharp=180)
vz.f = [q[::-1] for q in vz.f]
m.add(cloth_(vz.rot(-13).move(*(H0 + (0, 0, .018))), lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#0c1122'), (.2, INK), (1, STEEL)])).paint(CHALK, t.soft(np.hypot(t.wx * 1.02, (t.wy - H0[1] + .02) * .9) - .305, .004) * t.soft(t.n[:, 2], .1))), 'head')
er = ball((.085, .035, .095), 14, 10)
m.add(hide(er.rot(0, 24, -20).move(*(H0 + (.215, .06, .175))), lambda t: tone(t)), 'head', mirror=True)

for k, p in LEG.items():
    m.add(cloth_(rope([np.add(p[0], (-.08, 0, .08)), p[0], p[1], p[2]], [.10, .125, .105, .09], 6, 0, 0), sock(.12, .55, CHALK, ORANGE, (.62,))), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    m.add(cleat(.15, 1.35).move(*p[2]), f'{k}3.L', mirror=True)

burst(m, 'fx_burst', (0, -2.8, .9), 16, .95, .07, CONFETTI)
rings(m, 'fx_ring', (0, -2.8, .9))
net(m, 'fx_ward', (0, -1.45, .9), 2.0, 1.5)

FT = {'f': ((.34, -.28, .15), (-.34, -.14, .15)), 'b': ((.35, .32, .15), (-.35, .46, .15))}
m.stance(plant(m, {'hips': dict(loc=(0, 0, 0), rot=(-3, 0, -5)), 'head': (0, 0, 8)}, FT, (.25, -1, 0), 10))
pin(m, LEG)
turn = lambda d, **k: {'ball': dict(rot=(d, 0, 0), **k)}
m.clip('idle', 70, {18: {'head': (4, 0, -6)}, 35: {'hips': dict(loc=(0, 0, -.025)), 'ball': dict(rot=(3, 0, 0), scale=1.02), 'head': (3, 0, -2)}, 52: {'head': (-4, 0, 6)}}, loop=True)
tuck = {f'{k}{s}': {8: 1, 11: 0, 34: 0, 40: 1} for k in LEG for s in 'LR'}
legs_in = {**both('f1', 44, 0, 0), **both('f2', -70, 0, 0), **both('b1', -40, 0, 0), **both('b2', 62, 0, 0)}
roll = lambda y, z, d: {'hips': dict(loc=(0, y, z), rot=(0, 0, 4)), **turn(d), 'head': dict(rot=(40, 0, -4), loc=(0, .34, -.05), scale=.62), **legs_in}
m.clip('attack', 60, {8: {'hips': dict(loc=(0, .24, -.12), rot=(-6, 0, 4)), 'head': (20, 0, 0), **turn(-30)}, 12: roll(.05, -.10, 60), 16: roll(-.8, .12, 180), 20: roll(-1.75, .02, 300), 24: roll(-1.70, .30, 420), 30: roll(-1.1, -.12, 520), 36: roll(-.4, .10, 640),
                      42: {'hips': dict(loc=(0, -.05, -.04)), 'head': (6, 0, 0), **turn(720)}, 60: turn(720)},
       fx=[dict(bone='fx_burst', start=19, peak=27, hold=28, end=36), dict(bone='fx_ring', start=19, peak=25, hold=26, end=32)], hit=20, ik=tuck)
low = lambda y: {'hips': dict(loc=(0, y, -.20), rot=(10, 0, 4)), 'head': dict(rot=(30, 0, -4), loc=(0, .16, -.04)), 'ball': dict(rot=(34, 0, 0), scale=1.07)}
m.clip('defend', 54, {8: low(0), 20: low(.12), 38: low(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
m.clip('summon', 60, {0: roll(.9, -.10, -360), 10: roll(.45, .16, -240), 18: roll(.1, -.12, -120), 26: {'hips': dict(loc=(0, 0, .14), rot=(-8, 0, 0)), 'head': (-10, 0, 0), **turn(-30)},
                      34: {'hips': dict(loc=(0, 0, -.06)), 'head': (6, 0, 0), 'ball': dict(rot=(0, 0, 0), scale=1.06)}, 44: {'hips': dict(loc=(0, 0, .02), rot=(-5, 0, 0)), 'head': (-10, 0, -4)}},
       ik={f'{k}{s}': {0: 0, 20: 0, 27: 1} for k in LEG for s in 'LR'})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=38, pitch=14, zoom=1.15))
