"""Laceron: a running shoe that hunts. The toe cap is the skull, the sole comes loose and is the jaw, the bow of the laces hangs as two ears."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Monster('laceron', 'Laceron, Hound of the Last Lap', deck='Sports', role='small', attribute='WIND', type='Beast', level=4,
            atk=1800, defense=1100, accent=ORANGE, range='melee', reach=3.4,
            lore='He was left on the track after the last race with his laces undone. Nobody has beaten him since, and nobody has got the other shoe back.')
ZS = .90                                                                     # where the upper sits on the sole
Y = np.array([-1.20, -1.08, -.86, -.55, -.15, .22, .52, .74, .84])
Wd = np.array([.12, .28, .375, .385, .345, .335, .325, .245, .10])
Hh = np.array([.12, .235, .32, .40, .60, .74, .77, .72, .60])
wide = lambda y: np.interp(y, Y, Wd)
high = lambda y: np.interp(y, Y, Hh)
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .45, .95), (0, .45, 1.3), 'root')
m.bone('chest', (0, .05, 1.0), (0, -.35, 1.05), 'hips')
m.bone('head', (0, -.42, 1.0), (0, -.95, 1.02), 'chest')
m.bone('jaw', (0, -.36, .86), (0, -1.0, .84), 'head')
m.bone('ear.L', (.14, -.30, 1.40), (.46, -.26, 1.34), 'chest')
m.bone('ear2.L', (.46, -.26, 1.34), (.56, -.24, 1.0), 'ear.L')
tail = m.chain('tail', [(0, .80, 1.42), (0, 1.02, 1.56), (0, 1.20, 1.78), (0, 1.26, 2.04)], 'hips')
LEG = {'f': [(.24, -.10, .86), (.30, -.22, .54), (.29, -.12, .17)], 'b': [(.24, .58, .88), (.31, .44, .54), (.30, .66, .17)]}
quad(m, {'f': LEG['f']}, 'chest')
quad(m, {'b': LEG['b']}, 'hips')
m.mirror_bones()
m.bone('fx_burst', (0, -3.0, .95), (0, -3.0, 1.35), 'root')
m.bone('fx_ring', (0, -3.0, .95), (0, -3.0, 1.35), 'root')
m.bone('fx_ward', (0, -1.9, 1.0), (0, -1.9, 1.4), 'root')

# ---- the upper
up = tube([(0, y, ZS) for y in Y], [(w, h) for w, h in zip(Wd, Hh)], 40, 5, 'round', sharp=180)
up.v[:, 2] = np.where(up.v[:, 2] < ZS, ZS - .004, up.v[:, 2])
up.p0 = up.v.copy()


def upper(t):
    x, y, z = t.wx, t.wy, t.wz - ZS
    e = np.maximum(high(y), .1)
    k = z / e                                                                # 0 on the sole, 1 on the ridge
    side = np.abs(t.n[:, 0])
    t.paint(t.ramp(t.n[:, 2] * .5 + k * .6, [(-.3, RUST), (.3, ORANGE), (1, PEACH)]))
    # toe cap and heel counter in chalk, a rand of ink over the sole
    cap = t.soft(-y - .80 - .12 * k, .004)
    t.paint(t.ramp(t.n[:, 2], [(-.4, '#c9b8a4'), (.4, CHALK), (1, '#ffffff')]), cap)
    seam(t, y + .775 + .12 * k, x + z, 1., None)
    heel = t.soft(y - .60 + .16 * k, .004)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#0c1122'), (.3, INK), (1, STEEL)]), heel)
    t.paint(INK, t.soft(.045 - z, .004))
    # a saddle: one broad dark panel across the instep, sewn on
    e_ = np.maximum(np.abs(y + .27 + .16 * k) - .155, .045 - z)
    sd = t.soft(-e_, .004) * (1 - cap)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#0c1122'), (.3, INK), (1, STEEL)]), sd).raise_(.007, sd)
    t.paint(CHALK, t.band(e_, -.026, .013, .003) * t.stripes(y + z, .06, .58, soft=.004) * (1 - cap))
    # throat with the tongue, eyelets
    th = t.soft(.135 - np.abs(x), .004) * t.soft(y + .72, .01) * t.soft(.13 - y, .01) * t.soft(k - .5, .05)
    t.paint(t.ramp(y, [(-.7, '#0c1122'), (.1, STEEL)]), th)
    ee = t.band(np.abs(x), .165, .05, .004) * t.soft(y + .74, .01) * t.soft(.15 - y, .01) * t.soft(k - .5, .05)
    t.paint(CHALK, ee)
    # the opening for the foot
    o = np.hypot(x / .195, (y - .42) / .27)
    t.paint('#0a0e1c', t.soft(.04 * (1 - o) / .2, .004) * t.soft(k - .6, .1)).shade(.4, t.soft((1.25 - o) * .2, .03) * t.soft(k - .6, .1), INK)
    # the eye band, on the edge of the toe cap
    t.paint(INK, t.shape([(-.98, .10), (-.94, .185), (-.72, .255), (-.52, .235), (-.55, .13), (-.76, .10)], 'side', on=(x, y, z)))
    t.paint('#4a1010', smoothstep(-t.n[:, 2], .6, .8)).shade(.45, t.hollow, DUSK)
    number(t, '4', (.36, .30), .27, 'side', on=(x, y * np.sign(x), z))


m.add(cloth_(up, upper), bones=['hips', 'chest', 'head'], power=6)
fc = (.90, -.44, .16)
ep, en = land(up, (.30, -.745, ZS + .185), fc)
eyes(m, 'head', ep + en * .003, tuple(en * .85 + np.array(fc) * .15), .088, 16, socket=1.05)
cl = tube([(.205 * math.sin(a), .42 - .28 * math.cos(a), ZS + float(high(.42 - .28 * math.cos(a))) - .028 - .05 * abs(math.sin(a)) ** 2) for a in np.linspace(0, 2 * math.pi, 15)], .052, 12, 2, 'none', sharp=180)
m.add(cloth_(cl, lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#a8968c'), (.1, CHALK), (1, '#ffffff')]))), 'hips')
tg = plate([(-.12, -.14), (.12, -.14), (.145, .10), (.09, .24), (-.09, .24), (-.145, .10)], .05, .03, 3, 3).rot(-24).move(0, .10, ZS + .80)


def tongue(t):
    tone(t, '#0c1122', INK, STEEL, '#070a14')
    kickoff(t, (0, ZS + .88), .085, 'front')
    kickoff(t, (0, ZS + .88), .085, 'back')


m.add(cloth_(tg, tongue), 'chest')
# laces: four bars, and the bow that makes the ears
br = []
for i, y in enumerate((-.60, -.44, -.28, -.12)):
    h = ZS + float(high(y))
    br.append(tube([(-.17, y, h - .075), (-.08, y - .01, h + .012), (.08, y + .01, h + .018), (.17, y, h - .075)], [.024, .034, .034, .024], 8, 3))
br.append(ball((.062, .055, .055), 12, 8).move(0, -.27, ZS + float(high(-.27)) + .055))
lace_ = lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (.1, CHALK), (1, '#ffffff')])).shade(.18, t.stripes(t.z, .05, .3, soft=.01), DUSK)
m.add(cloth_(join(br), lace_), 'chest')
z0 = ZS + float(high(-.27)) + .055
ea = loft([[(.02 + .04, -.27 + d, z0 + .02), (.20, -.25 + d * 1.6, z0 + .15), (.42, -.23 + d * 2.2, z0 + .10), (.55, -.20 + d * 2.6, z0 - .12), (.58, -.18 + d * 2.4, z0 - .36), (.53, -.17 + d * 1.6, z0 - .52)] for d in (-.035, -.018, .018, .035)], 4, 2, .035, sharp=180)
m.add(cloth_(ea, lambda t: t.paint(t.ramp(t.wz, [(.9, ORANGE), (1.12, CHALK), (1.5, '#ffffff')])).paint(INK, t.band(t.wz, 1.075, .022, .004)).shade(.3, t.hollow, DUSK)), bones=['ear.L', 'ear2.L'], power=4, mirror=True)


# ---- the sole: the back stays on, the front is the jaw
def sole_line(a, b, n=16, more=.035):
    ys = np.linspace(a, b, n)
    r = np.column_stack([wide(ys) + more, ys])
    return np.vstack([r, (r * (-1, 1))[::-1]])


def sole(t):
    z = t.wz - ZS
    t.paint(t.ramp(z, [(-.22, '#b8a79a'), (-.08, CHALK), (0, '#ffffff')]))
    t.paint(ORANGE, t.band(z, -.115, .032, .004))
    s = np.arctan2(t.wx, t.wy) * 0 + t.wy + np.abs(t.wx) * .8
    tr = t.stripes(s, .115, .42, soft=.006) * t.soft(-.150 - z, .004)
    t.paint(INK, t.soft(-.150 - z, .004)).paint(ORANGE, tr * smoothstep(-t.n[:, 2], .3, .6)).raise_(.012, tr)
    t.shade(.35, t.hollow, INK)


m.add(cloth_(prism(sole_line(-.36, .82), ZS - .21, ZS + .015, .025), sole), bones=['hips', 'chest'], power=4)
toe = np.vstack([sole_line(-1.12, -.40, 12), [(-.13, -1.225), (0, -1.25), (.13, -1.225)]])
toe = toe[np.argsort(np.arctan2(toe[:, 1] + .76, toe[:, 0]))]


def jaw(t):
    sole(t)
    x, y = t.wx, t.wy
    i = smoothstep(t.n[:, 2], .6, .8)
    t.paint('#4a1010', i).paint(t.ramp(y, [(-1.1, '#ff8f5a'), (-.5, RUST)]), i * t.soft(1 - np.hypot(x / .17, (y + .66) / .36), .02)).shade(.4, i * t.soft(.012 - np.abs(x), .008) * t.soft(y + 1.0, .02), '#4a1010')


m.add(cloth_(prism(toe, ZS - .21, ZS - .012, .025), jaw), 'jaw')
for x, y, h in ((.10, -1.10, .13), (.24, -.94, .10), (.30, -.72, .085)):       # sprint spikes for teeth
    c = lathe([(0, -.02), (.034, -.02), (.036, .01), (.012, h), (0, h + .004)], 10, 1)
    m.add(shell_(c.copy().rot(180).move(x * .86, y, ZS + .004), lambda t: t.paint(CHALK)), 'head', mirror=True)
    m.add(shell_(c.copy().scale(.9).move(x, y + .06, ZS - .02), lambda t: t.paint(CHALK)), 'jaw', mirror=True)
nose = ball((.085, .06, .055), 14, 10).move(0, -1.225, ZS + .125)
m.add(shell_(nose, rubber()), 'head')

for k, p in LEG.items():
    b = 'chest' if k == 'f' else 'hips'
    m.add(cloth_(rope([np.add(p[0], (-.08, 0, .06)), p[0], p[1], p[2]], [.11, .145, .10, .082], 6, 0, 0), sock(.14, .92, CHALK, ORANGE, (.40, .55))), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    m.add(cleat(.155, 1.45).move(*p[2]), f'{k}3.L', mirror=True)
tl = tube([(0, .74, 1.40), (0, 1.02, 1.56), (0, 1.20, 1.78), (0, 1.26, 2.02)], [.05, .042, .038, .034], 10, 4)
m.add(cloth_(tl, lace_), bones=['hips', *tail], power=5)
m.add(shell_(tube([(0, 1.255, 1.98), (0, 1.27, 2.10), (0, 1.27, 2.22)], [.044, .044, .036], 10, 2), lambda t: tone(t)), tail[-1])

burst(m, 'fx_burst', (0, -3.0, .95), 16, .95, .07, CONFETTI)
rings(m, 'fx_ring', (0, -3.0, .95))
net(m, 'fx_ward', (0, -1.9, 1.0), 2.1, 1.6)

FT = {'f': ((.29, -.24, .17), (-.29, -.02, .17)), 'b': ((.31, .56, .17), (-.31, .80, .17))}
m.stance(plant(m, {'hips': dict(loc=(0, 0, .0), rot=(-3, 0, -6)), 'chest': (-3, 0, 2), 'head': (2, 0, 10), 'jaw': (17, 0, 0)}, FT, {'f': (.2, -1, 0), 'b': (.2, -1, 0)}, 8))
pin(m, LEG)
wag = lambda n=2: [dict(bones=tail, axis='y', amp=13, cycles=n, lag=.12)]
flop = lambda a: both('ear2', 0, a, 0)
m.clip('idle', 60, {15: {'jaw': (-6, 0, 0)}, 30: {'hips': dict(loc=(0, 0, -.025)), 'head': (3, 0, -4), 'jaw': (3, 0, 0), **flop(6)}, 45: {'jaw': (-6, 0, 0)}}, wave=wag(), loop=True)
m.clip('attack', 58, {10: {'hips': dict(loc=(0, .32, -.14), rot=(-5, 0, 2)), 'chest': (4, 0, 0), 'head': (8, 0, -4), 'jaw': (-10, 0, 0), **flop(-14)}, 15: {'hips': dict(loc=(0, -.55, .30), rot=(-14, 0, 2)), 'chest': (-6, 0, 0), 'head': (-16, 0, -4), 'jaw': (30, 0, 0), **flop(38)},
                      19: {'hips': dict(loc=(0, -1.45, .20), rot=(8, 0, 2)), 'chest': (6, 0, 0), 'head': (-4, 0, -6), 'jaw': (26, 0, 0), **flop(26)}, 21: {'hips': dict(loc=(0, -1.62, -.02), rot=(8, 0, 2)), 'chest': (6, 0, 0), 'head': (8, 0, -6), 'jaw': (-17, 0, 0), **flop(-16)},
                      26: {'hips': dict(loc=(0, -1.60, -.05), rot=(6, 0, 2)), 'head': (4, 14, -16), 'jaw': (-17, 0, 0), **flop(12)}, 31: {'hips': dict(loc=(0, -1.55, -.04), rot=(6, 0, 2)), 'head': (4, -14, 8), 'jaw': (-17, 0, 0), **flop(-12)}, 43: {'hips': dict(loc=(0, -.5, .06)), 'jaw': (0, 0, 0), **flop(20)}},
       fx=[dict(bone='fx_burst', start=20, peak=28, hold=29, end=37), dict(bone='fx_ring', start=20, peak=26, hold=27, end=32)], wave=wag(3), hit=21,
       ik={**{f'f{s}': {10: (0, 0, 0), 15: (0, -.8, .55), 20 + d: (0, -1.6, 0), 35: (0, -1.6, 0), 41 + d: (0, -.7, .20), 47 + d: (0, 0, 0)} for s, d in (('L', 0), ('R', 1))},
           **{f'b{s}': {13: (0, 0, 0), 18: (0, -.8, .42), 23 + d: (0, -1.55, 0), 33: (0, -1.55, 0), 39 + d: (0, -.7, .18), 45 + d: (0, 0, 0)} for s, d in (('L', 0), ('R', 1))}})
low = lambda y: {'hips': dict(loc=(0, y, -.15), rot=(6, 0, 2)), 'chest': (4, 0, 0), 'head': (4, 0, -6), 'jaw': (-14, 0, 0), **flop(-18)}
m.clip('defend', 54, {8: low(0), 20: low(.14), 38: low(.03)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], wave=wag(), guard=(8, 40))
lie = {'hips': dict(loc=(0, 0, -.50), rot=(-1, 0, 4)), 'chest': (3, 0, 0), 'head': (0, 0, -8), 'jaw': (-17, 0, 0), **flop(-20)}
howl = lambda k: {'hips': dict(loc=(0, .05, .02), rot=(-10, 0, 2)), 'chest': (-8, 0, 0), 'head': (-20 + k, 0, -6), 'jaw': (16 - k, 0, 0), **flop(24 - k)}
m.clip('summon', 60, {0: lie, 13: lie, 27: howl(0), 34: howl(5), 41: howl(0), 47: howl(4)}, wave=wag(3))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=52, pitch=9, zoom=1.12))
