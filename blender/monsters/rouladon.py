"""Rouladon: a Swiss roll as a ram. The roll is the trunk and turns like a wheel, cream horns are its horns."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#c2164e', '#5e0626', '#ff5a86'
m = Monster('rouladon', 'Rouladon, Ram of the Rolled Field', deck='Candy', role='small', attribute='EARTH', type='Beast', level=4,
            atk=1700, defense=1300, accent='#ff9fc8', range='melee', reach=3.3,
            lore='The baker rolled it up to end an argument. It has been unrolling the hills behind the village ever since, and nobody has reached the end of it.')
C, R, W, TH = np.array((0, .10, 1.02)), .60, .92, .185                      # the roll: middle, radius, width, thickness of the sheet
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .1, .72), (0, .1, 1.0), 'root')
m.bone('roll', C, C + (0, 0, .4), 'hips')
m.bone('neck', (0, -.42, 1.06), (0, -.62, 1.12), 'hips')
m.bone('head', (0, -.62, 1.12), (0, -.95, 1.10), 'neck')
m.bone('tail', (0, .66, 1.12), (0, .92, 1.34), 'hips')
LEG = {'f': [(.30, -.26, .70), (.33, -.36, .42), (.33, -.30, .17)], 'b': [(.30, .44, .70), (.35, .38, .42), (.35, .52, .17)]}
for k, q in LEG.items():
    m.bone(f'{k}1.L', q[0], q[1], 'hips')
    m.bone(f'{k}2.L', q[1], q[2], f'{k}1.L')
    m.bone(f'{k}3.L', q[2], np.add(q[2], (0, -.2, -.1)), f'{k}2.L')
m.mirror_bones()
m.bone('fx_burst', (0, -2.9, 1.0), (0, -2.9, 1.4), 'root')
m.bone('fx_ward', (0, -1.35, 1.0), (0, -1.35, 1.4), 'root')

# ---- the roll: a sheet wound up, with the step where its end lies on the outside
START = math.radians(52)                                                    # the end of the sheet, measured from the front (-Y) upwards


def turn_of(y, z):
    return ((np.arctan2(z, -y) - START) % (2 * np.pi)) / (2 * np.pi)


def drum():
    n = 100
    k = np.linspace(0, 1, n)                       # way round, from the inner side of the step back to the end of the sheet
    ang = START + k * 2 * np.pi * .988
    rad = R - TH * .8 * (1 - k)
    rad[-6:] += TH * .10 * np.array([.1, .3, .6, .8, .9, .6])                  # the end lifts a little: a brow
    pos = lambda f: (lambda q: np.stack([-np.cos(ang) * q, np.sin(ang) * q], 1))(rad - f if f < .1 else np.full(len(rad), R - f - .08))
    rings_, w = [], W / 2
    for x, f in ((-w - .035, .42), (-w - .03, .20), (-w, .055), (-w + .03, .012), (-w + .07, 0), (-w * .45, 0), (0, 0), (w * .45, 0), (w - .07, 0), (w - .03, .012), (w, .055), (w + .03, .20), (w + .035, .42)):
        q = pos(f)
        rings_.append(np.column_stack([np.full(len(q), x), q]))
    from forge import _stitch
    return _stitch(rings_, True, 60)


def cut(t):
    """Outside the baked skin, on both ends the open spiral: sponge, a line of jam, cream."""
    r = np.hypot(t.y, t.z)
    end = smoothstep(np.abs(t.n[:, 0]), .55, .75)
    # outside
    up = t.n[:, 2]
    t.paint(t.ramp(up, [(-1, '#c2447c'), (-.2, '#ef86b0'), (.8, '#ffb9d3')]))
    pores(t, .10, .014, '#b23468', .4, 3, 1 - end)
    a = np.arctan2(t.z, -t.y) * R
    zig = (.5 + .5 * np.cos(t.x / .46 * 6.283)) * .16                               # broad waves of piped cream round the back
    e = t.soft(.040 - np.abs(((a + zig) % (R * math.pi / 5)) - .16) * .72, .004) * (1 - end) * t.soft(.36 - np.abs(t.x), .02)
    t.shade(.4, t.soft(.054 - np.abs(((a + zig) % (R * math.pi / 5)) - .14) * .72, .01) * (1 - end) * t.soft(.37 - np.abs(t.x), .02), WINE)
    t.paint(CREAM, e).raise_(.014, e)
    t.shade(.45, t.band(np.abs(t.x), W / 2 - .02, .05, .02), '#a03058')
    # ends
    v = (r + TH * (1 - turn_of(t.y, t.z)) - (R - TH * 3.0)) / TH + 6
    k = v % 1
    inner = t.soft(r - .055, .01)
    t.paint(t.ramp(r, [(0, '#ff9cc0'), (R, '#ffc6d8')]), end)
    pores(t, .085, .013, '#c8487c', .5, 7, end)
    cr = t.soft(.33 - np.abs(k - .20) * 1.0 - .13, .02) * end * inner
    t.shade(.45, t.soft(.27 - np.abs(k - .19), .03) * end * inner, '#c23a6c')
    t.paint(CREAM, cr).raise_(.012, cr)
    j = t.soft(.055 - np.abs(k - .455), .012) * end * inner
    t.paint(FRUIT, j).raise_(.006, j)
    t.paint(FRUIT, end * (1 - inner))
    t.shade(.4, end * smoothstep(r, R - .05, R - .0), '#a03058')
    t.shade(.42, t.hollow, WINE)
    seal(t, (0, 1.10), .2, 'back', FRUIT)


m.add(dough(drum(), cut).move(*C), 'roll')

# ---- head: a wedge of sponge with a mirror of glaze on the brow
h0 = np.array((0, -.80, 1.12))
hd = fuse([ball((.24, .25, .235), 20, 14).move(0, .06, .02), tube([(0, .0, .0), (0, -.17, -.06), (0, -.30, -.12)], [(.215, .20), (.19, .165), (.155, .13)], 18, 4),
           tube([(0, .34, -.02), (0, .1, 0)], [.24, .22], 18, 3)], .03, 5, 4200).move(*h0)


def face(t):
    x, y, z = t.wx, t.wy - h0[1], t.wz - h0[2]
    t.paint(t.ramp(z, [(-.28, '#d9608e'), (-.05, '#f79cbf'), (.2, '#ffc4d8')]))
    b = t.shape([(-.30, .02), (-.30, .13), (-.02, .17), (.14, .13), (.12, .0), (-.10, -.05)], 'side', at=(h0[1], h0[2]))
    t.paint(CHOC, b)
    muz = t.edge(-(y - z * .4), .235, .012)                                  # the nose dipped in cream
    t.paint(t.ramp(z, [(-.25, '#f7c3c9'), (-.05, '#fff6ea')]), muz)
    n = t.shape([(.045, -.12), (.10, -.085), (.115, -.12), (.07, -.15)], 'front', at=(0, h0[2])) + t.shape([(-.045, -.12), (-.10, -.085), (-.115, -.12), (-.07, -.15)], 'front', at=(0, h0[2]))
    t.paint(WET, n).raise_(-.01, n)
    t.shade(.45, t.hollow, WINE)


m.add(dough(hd, face), 'head')
bl = drape([(0, .25), (.09, .245), (.18, .19), (.235, .11), (.255, .02), (.25, -.06)], lambda a: drips(7, .24, (.0, .09), .28, 5)(a) - .10 * np.exp(-((np.abs(np.abs((a + np.pi / 2 + np.pi) % (2 * np.pi) - np.pi) - .95)) / .4) ** 2), 72, 12, .028)
m.add(icing(bl, glaze('#7a3a22', '#3a140c', '#b06a48')).scale(1.0, 1.10, 1).rot(14).move(*(h0 + (0, .03, .02))), 'head')
fc = (.62, -.78, .10)
ep, en = land(hd, h0 + (.155, -.16, .075), fc)
eyes(m, 'head', ep - en * .012, tuple(en * .9 + np.array(fc) * .1), .08, -18, socket=1.2)

# cream horns: pastry wound to a cone, curled like a ram's
q = np.linspace(0, 1, 14)
an = math.radians(100) - q * 2 * math.pi * 1.02
rh = .235 * (1 - .55 * q)
horn = np.stack([.20 + .17 * q ** .9 + .04 * np.sin(q * 3), .16 - rh * np.cos(an) * 1.0 + .02, .16 + rh * np.sin(an) - .06], 1)
ht = tube(horn + h0, np.append(np.linspace(.112, .045, 13), .02), 18, 4)


def pastry(t):
    up = t.n[:, 2]
    k = (t.z / .105) % 1
    t.paint(t.ramp(up, [(-1, '#9a5420'), (0, '#dc994a'), (1, '#ffd894')]))
    t.shade(.55, smoothstep(k, .16, 0) + smoothstep(k, .86, 1) * .6, '#7a3420').light(.3, t.band(k, .45, .3, .12), '#fff0c8')
    t.raise_(.012, np.sin(k * np.pi))
    t.shade(.4, t.hollow, WINE)


m.add(dough(ht, pastry), 'head', mirror=True)

# collar, legs, tail
m.add(whip(border(.225, .15, 11), bordered(11)).rot(90).move(0, -.55, 1.08), 'neck')
paint = cream(.15, .95, 6)
for k, p in LEG.items():
    l = rope([np.add(p[0], (-.06, 0, .10)), p[0], p[1], p[2]], [.15, .165, .125, .11], 6, .18, 60)
    m.add(whip(l, paint), bones=[f'{k}1.L', f'{k}2.L'], power=7, mirror=True)
    m.add(dough(boot(.17, 1.35), cookie()).move(*p[2]), f'{k}3.L', mirror=True)
m.add(whip(kiss(.19, .34), paint).rot(-52).move(0, .62, 1.10), 'tail')


m.add(icing(lathe([(0, .0), (.07, .0), (.105, .05), (.095, .13), (.05, .19), (0, .205)], 24, 3), drupes(FRUIT, WET, '#f04a78', .052)).rot(-52).move(0, .62 + .235, 1.10 + .185), 'tail')

burst(m, 'fx_burst', (0, -2.9, 1.0), 16, .95, .075, (FRUIT, CREAM, PINK))
doily(m, 'fx_ward', (0, -1.35, 1.0), 1.05)

# ---- moves
SOLE = lambda f: ((0, 0, 1), (math.sin(math.radians(f)), -math.cos(math.radians(f)), 0))
st = {'hips': dict(loc=(0, 0, -.03), rot=(-4, 0, -6)), 'neck': (0, 0, 8), 'head': (8, 0, 10)}
st = P(m, st, L=(.34, -.36, .17), R=(-.34, -.20, .17), out=(.2, -1, 0), chain=('f1', 'f2', 'f3'), hold=0, f3_L=SOLE(8), f3_R=SOLE(-8))
st = P(m, st, L=(.38, .46, .17), R=(-.38, .62, .17), out=(.2, -1, 0), chain=('b1', 'b2', 'b3'), hold=0, b3_L=SOLE(12), b3_R=SOLE(-12))
m.stance(st)
for k in 'fb':
    for s in 'LR':
        m.ik(k + s, (f'{k}1.{s}', f'{k}2.{s}', f'{k}3.{s}'))
wag = [dict(bones=['tail'], axis='x', amp=6, cycles=2)]
m.clip('idle', 72, {36: {'hips': dict(loc=(0, 0, -.025), rot=(1, 0, 0)), 'head': (5, 0, -4), 'roll': (-5, 0, 0)}}, wave=wag, loop=True)
turn = lambda d: dict(rot=(d, 0, 0))
m.clip('attack', 62, {
    12: {'hips': dict(loc=(0, .34, -.10), rot=(4, 0, 4)), 'neck': (14, 0, 0), 'head': (22, 0, -6), 'roll': turn(-60)},
    17: {'hips': dict(loc=(0, -.35, .16), rot=(-10, 0, 4)), 'neck': (18, 0, 0), 'head': (30, 0, -6), 'roll': turn(60)},
    22: {'hips': dict(loc=(0, -1.50, .04), rot=(8, 0, 4)), 'neck': (12, 0, 0), 'head': (30, 0, -6), 'roll': turn(200)},
    27: {'hips': dict(loc=(0, -1.56, -.03), rot=(4, 0, 4)), 'neck': (-10, 0, 0), 'head': (-24, 0, -6), 'roll': turn(320)},
    34: {'hips': dict(loc=(0, -1.45, -.03), rot=(0, 0, 4)), 'neck': (0, 0, 0), 'head': (-6, 0, -6), 'roll': turn(360)},
    50: {'hips': dict(loc=(0, -.4, .0), rot=(0, 0, 0)), 'roll': turn(360)}, 62: {'roll': turn(360)},
}, fx=[dict(bone='fx_burst', start=21, peak=30, hold=31, end=39)], wave=wag, hit=22,
    ik={**{f'f{s}': {13: (0, 0, 0), 17: (0, -.7, .36), 21 + d: (0, -1.55, 0), 38: (0, -1.55, 0), 44 + d: (0, -.8, .14), 50 + d: (0, 0, 0)} for s, d in (('L', 0), ('R', 1))},
        **{f'b{s}': {15: (0, 0, 0), 19: (0, -.7, .24), 23 + d: (0, -1.45, 0), 36: (0, -1.45, 0), 42 + d: (0, -.7, .14), 48 + d: (0, 0, 0)} for s, d in (('L', 0), ('R', 1))}})
low = lambda y, r: {'hips': dict(loc=(0, y, -.10), rot=(4, 0, 6)), 'neck': (10, 0, 0), 'head': (28, 0, -8), 'roll': turn(r)}
m.clip('defend', 54, {8: low(0, 0), 20: low(.14, 24), 38: low(.03, 0)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], wave=wag, guard=(8, 40))
m.clip('summon', 60, {0: {'hips': dict(loc=(0, .0, -.26), rot=(4, 0, 6)), 'neck': (24, 0, 0), 'head': (30, 0, -10), 'roll': turn(-360)},
                      12: {'hips': dict(loc=(0, .0, -.26), rot=(4, 0, 6)), 'neck': (24, 0, 0), 'head': (30, 0, -10), 'roll': turn(-300)},
                      22: {'roll': turn(-150), 'hips': dict(loc=(0, 0, -.1), rot=(0, 0, 3))}, 32: {'hips': dict(loc=(0, .06, .05), rot=(-10, 0, 0)), 'neck': (-14, 0, 0), 'head': (-26, 0, -6), 'roll': turn(-20)},
                      44: {'hips': dict(loc=(0, .05, .04), rot=(-8, 0, 0)), 'neck': (-12, 0, 0), 'head': (-22, 0, -6), 'roll': turn(0)}}, wave=wag)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=48, pitch=8, zoom=1.15))
