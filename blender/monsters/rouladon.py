"""Rouladon: a Swiss roll as a battering ram. The roll is the shoulders and turns like a wheel, the horns are pastry wound twice, the face a plate of chocolate."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#c2164e', '#5e0626', '#ff5a86'
m = Monster('rouladon', 'Rouladon, Ram of the Rolled Field', deck='Candy', role='small', attribute='EARTH', type='Beast', level=4,
            atk=1700, defense=1300, accent='#ff9fc8', range='melee', reach=3.3,
            lore='The baker rolled it up to end an argument. It has been unrolling the hills behind the village ever since, and nobody has reached the end of it.')
C, R, W, TH = np.array((0, .02, 1.02)), .62, .90, .19                       # the roll: middle, radius, width, thickness of the sheet
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .1, .72), (0, .1, 1.0), 'root')
m.bone('roll', C, C + (0, 0, .4), 'hips')
m.bone('neck', (0, -.46, .98), (0, -.80, .98), 'hips')
m.bone('head', (0, -.80, 1.0), (0, -1.15, .96), 'neck')
m.bone('tail', (0, 1.04, 1.02), (0, 1.40, .86), 'hips')
LEG = {'f': [(.40, -.22, .84), (.47, -.38, .52), (.46, -.26, .20)], 'b': [(.32, .78, .84), (.40, .60, .54), (.38, .88, .26)]}
for k, q in LEG.items():
    m.bone(f'{k}1.L', q[0], q[1], 'hips')
    m.bone(f'{k}2.L', q[1], q[2], f'{k}1.L')
    m.bone(f'{k}3.L', q[2], np.add(q[2], (0, -.2, -.1)), f'{k}2.L')
m.mirror_bones()
m.bone('fx_burst', (0, -2.9, 1.0), (0, -2.9, 1.4), 'root')
m.bone('fx_ward', (0, -1.55, 1.0), (0, -1.55, 1.4), 'root')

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
    t.paint(t.ramp(up, [(-1, '#7a1840'), (-.2, '#d8407c'), (.8, '#ff86b4')]))
    pores(t, .10, .014, '#b23468', .4, 3, 1 - end)
    a = np.arctan2(t.z, -t.y) * R
    w_ = .19 + .035 * np.sin(a / (R * 2 * math.pi) * 6.283 * 9)                                       # one tyre of dark glaze, its edge runs
    e = t.soft(w_ - np.abs(t.x), .005) * (1 - end)
    t.shade(.5, t.soft(w_ + .03 - np.abs(t.x), .015) * (1 - end), WINE)
    t.paint(t.ramp(up, [(-1, '#230a12'), (.1, '#5c2228'), (.75, '#a4584a'), (1, '#7a3834')]), e).raise_(.014, e)
    k_ = t.band(np.abs(t.x), W / 2 - .075, .040, .004) * (1 - end)
    t.paint(TRIM, k_).raise_(.010, k_)
    t.shade(.45, t.band(np.abs(t.x), W / 2 - .02, .05, .02), '#a03058')
    # ends
    v = (r + TH * (1 - turn_of(t.y, t.z)) - (R - TH * 3.0)) / TH + 6
    k = v % 1
    inner = t.soft(r - .055, .01)
    t.paint(t.ramp(r, [(0, '#c98540'), (R, '#f0be74')]), end)
    pores(t, .085, .013, '#8a4a1c', .5, 7, end)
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
sp = []
for i_ in range(9):                                                         # the studs of the tyre: chocolate points that lean against the turn
    b_ = math.radians(18 + 40 * i_)
    o_ = lambda q, w: np.array((0, -math.cos(b_ + w) * q, math.sin(b_ + w) * q))
    x_ = (.085, -.085)[i_ % 2]
    sp.append(tube([C + (x_, 0, 0) + o_(R - .10, 0), C + (x_, 0, 0) + o_(R + .012, .0), C + (x_, 0, 0) + o_(R + .055, .015), C + (x_, 0, 0) + o_(R + .23, .20)], [.095, .092, .056, 0], 10, 3, sharp=180))
    sp[-1].p0 = np.column_stack([np.zeros(len(sp[-1].v)), np.zeros(len(sp[-1].v)), np.linalg.norm(sp[-1].v[:, 1:] - C[1:], axis=1) - R])
m.add(icing(join(sp), lambda t: t.paint(t.ramp(t.z, [(-.02, '#2c0c14'), (.012, '#2c0c14'), (.018, TRIM), (.045, TRIM), (.052, '#4a1a22'), (.12, '#a85a2a'), (.20, '#ffd894')]))), 'roll')

# ---- the beast behind it: dark chocolate, lean loins
bod = fuse([tube([(0, -.84, .98), (0, -.30, .92), (0, .20, .84), (0, .62, .92), (0, 1.04, .98)], [(.23, .25), (.34, .36), (.30, .32), (.30, .31), (.20, .22)], 20, 4),
            tube([(-.34, .78, .88), (0, .76, .92), (.34, .78, .88)], [.22, .28, .22], 14, 3)], .04, 5, 2400)
m.add(dough(bod, noir(-.1, 1.5, scale=.12)), bones=['hips', 'neck'], power=4)
# a crupper of three plates down to the tail
for i, (y, z, w, h, p) in enumerate(((.68, 1.21, .30, .24, -78), (.90, 1.20, .25, .22, -84), (1.08, 1.12, .19, .20, -104))):
    o = np.array([(-w, .3 * h), (-w * .5, h), (0, h * 1.15), (w * .5, h), (w, .3 * h), (w * .7, -h * .5), (0, -h), (-w * .7, -h * .5)])
    m.add(shell(o, .04, .09, .022, rings=3, res=2).rot(0, 0, 180).rot(-p - 180 + 4).move(0, y, z + .005), 'hips')

# ---- the head: carried low, a face plate like the prow of a ship
first = len(m.parts)
HD = np.array((0, -1.02, 1.00))
hs = skull([(.30, .17, .17, .0, -.15, 2, 2), (.12, .215, .225, .02, -.17, 2.3, 2.4), (-.06, .205, .205, .02, -.18, 2.4, 2.6), (-.20, .165, .125, .0, -.20, 2.3, 2.6), (-.31, .140, .06, -.05, -.21, 2.2, 2.4), (-.385, .080, -.02, -.09, -.19, 2, 2)], 28, 3).rot(10)
m.add(dough(hs.copy(), noir(.4, 1.2)).move(*HD), 'head')


def visage(t, d):
    k = t.soft(.026 + .05 * smoothstep(t.z, -.3, .3) - np.abs(t.x), .004)
    t.shade(.5, t.soft(.044 + .05 * smoothstep(t.z, -.3, .3) - np.abs(t.x), .010), '#1c0410').paint(t.ramp(t.z, [(-.4, '#ffc6de'), (.1, PINK), (.3, DEEP)]), k).raise_(.010, k)


fp = np.array([(0, .30), (.13, .27), (.215, .12), (.150, -.02), (.130, -.18), (.085, -.31), (0, -.37), (-.085, -.31), (-.130, -.18), (-.150, -.02), (-.215, .12), (-.13, .27)])
m.add(shell(fp, .05, .07, .022, visage, rings=4, res=3).rot(-52).move(*(HD + (0, -.17, .085))), 'head')
slits(m, 'head', hs.copy().move(*HD), HD + (.17, -.17, .045), (.86, -.50, .22), .075, -16, .40, socket=1.25)
m.add(horn([HD + (.10, -.33, .055), HD + (.185, -.20, .130), HD + (.24, -.04, .165)], [(.02, .02), (.040, .040), (.03, .03)], (), low='#4a1a22', tip='#a4584a', mid=('#5c2228', '#84403a')), 'head', mirror=True)

# ---- the horns: pastry wound to a cone, a turn and a quarter, the points forward: nearly half of the outline
q = np.linspace(0, 1, 16)
an = math.radians(140) - q * math.radians(385)                                # from the crown up and back, round the ear, the point forward beside the jaw
rh = .30 * (1 - .30 * q)
hp = np.stack([.165 + .45 * q ** .72, .10 + rh * np.cos(an) * .92, .09 + rh * np.sin(an)], 1)


def pastry(t):
    L = .165
    k = (t.z / L) % 1
    far = smoothstep(t.z, .75, 1.35)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#4a1f0c'), (0, '#a05a22'), (.8, '#dc9a48'), (1, '#f0be74')]))
    t.paint(t.ramp(t.n[:, 2], [(-1, '#230a12'), (0, '#5c2228'), (1, '#a4584a')]), far)                          # dipped in chocolate at the points
    k = np.where(far > .5, .5, k)
    t.shade(.65, smoothstep(k, .16, 0) + smoothstep(k, .86, 1) * .6, '#5a2414').light(.3 * 1, t.band(k, .45, .3, .12) * (1 - far), '#fff0c8').raise_(.016, np.sin(k * np.pi))
    t.shade(.45, t.hollow, WINE)


ht = tube(hp + HD, np.append(.150 * (1 - np.linspace(0, 1, 15) ** 1.2 * .82), 0), 14, 5)
far_ = smoothstep(ht.p0[:, 2], 1.0, .55)
gr = np.abs(np.sin(np.pi * ht.p0[:, 2] / .165)) ** .55                       # every turn of the pastry is a ring that stands out
ht.v = ht.v + ht.normals() * ((gr - .75) * far_ * .045)[:, None]
m.add(dough(ht, pastry), 'head', mirror=True)
for p in m.parts[first:]:
    p.v = HD + (p.v - HD) * 1.22

# ---- collar, legs, tail
for g0 in storey(.36, .15, 8, seed=6, deep=(.0, .07), width=.18, seg=36):
    m.add(g0.aim((0, -.34, .98), (0, -1, -.02), (0, 0, 1)), 'neck')
for k, p in LEG.items():
    a0 = np.array(p[0])
    m.add(dough(fuse([tube([a0 + (-.12, 0, -.06), a0 + (0, 0, -.10), p[1]] if k == 'f' else [a0 + (-.10, 0, .10), a0, p[1]], [.17, .18, .125] if k == 'f' else [.20, .20, .125], 14, 3), tube([p[1], p[2], np.add(p[2], (0, -.02, -.10))], [.125, .085, .09], 12, 3)], .036, 4, 800), noir(-.1, 1.4)), bones=[f'{k}1.L', f'{k}2.L', f'{k}3.L'], power=8, mirror=True)
    m.add(sleeve(np.add(p[1], np.subtract(p[2], p[1]) * .10), np.add(p[2], np.subtract(p[2], p[1]) * -.06), [.135, .150, .125, .14], .024), f'{k}2.L', mirror=True)
    kn = np.array([(0, .15), (.10, .06), (.09, -.05), (0, -.17), (-.09, -.05), (-.10, .06)])
    m.add(shell(kn, .03, .06, .018, rings=3, res=2).move(p[1][0], p[1][1] - .115, p[1][2]), f'{k}1.L', mirror=True)
    hz = p[2][2]
    hf = skull([(.12, .09, -hz + .13, -hz + .05, -hz, 2, 6), (.04, .125, .02, -hz + .06, -hz, 2, 6), (-.10, .130, -.02, -hz + .06, -hz, 2, 6), (-.20, .105, -hz + .10, -hz + .05, -hz, 2, 6)], 18, 2)
    m.add(icing(hf, lambda t: (t.paint(t.ramp(t.wz, [(0, '#e8a040'), (.05, '#8a4a22'), (.12, '#2c0c14'), (.2, '#5c2228')])), t.shade(.7, t.soft(.010 - np.abs(t.x), .004) * t.soft(-t.y - .05, .02), '#1c0410'))).move(*p[2]), f'{k}3.L', mirror=True)
m.add(horn([(0, 1.02, 1.02), (0, 1.22, 1.00), (0, 1.40, .82), (0, 1.46, .56)], [.085, .075, .05, 0], (.16, .5)), 'tail')

burst(m, 'fx_burst', (0, -2.9, 1.0), 16, .95, .075, (FRUIT, CREAM, PINK))
doily(m, 'fx_ward', (0, -1.35, 1.0), 1.05)

# ---- moves
SOLE = lambda f: ((0, 0, 1), (math.sin(math.radians(f)), -math.cos(math.radians(f)), 0))
st = {'hips': dict(loc=(0, 0, -.07), rot=(6, 0, -8)), 'neck': (2, 0, 8), 'head': (4, 0, 10)}
st = P(m, st, L=(.50, -.50, .20), R=(-.48, -.12, .20), out=(.3, -1, 0), chain=('f1', 'f2', 'f3'), hold=0, f3_L=SOLE(8), f3_R=SOLE(-8))
st = P(m, st, L=(.40, .78, .26), R=(-.40, 1.08, .26), out=(.2, -1, 0), chain=('b1', 'b2', 'b3'), hold=0, b3_L=SOLE(12), b3_R=SOLE(-12))
m.stance(st)
for k in 'fb':
    for s in 'LR':
        m.ik(k + s, (f'{k}1.{s}', f'{k}2.{s}', f'{k}3.{s}'))
wag = [dict(bones=['tail'], axis='x', amp=6, cycles=2)]
m.clip('idle', 72, {36: {'hips': dict(loc=(0, 0, -.025), rot=(1, 0, 0)), 'head': (5, 0, -4), 'roll': (-5, 0, 0)}}, wave=wag, loop=True)
turn = lambda d: dict(rot=(d, 0, 0))
m.clip('attack', 62, {
    12: {'hips': dict(loc=(0, .34, -.10), rot=(4, 0, 4)), 'neck': (6, 0, 0), 'head': (10, 0, -6), 'roll': turn(-60)},
    17: {'hips': dict(loc=(0, -.35, .16), rot=(-10, 0, 4)), 'neck': (10, 0, 0), 'head': (20, 0, -6), 'roll': turn(60)},
    22: {'hips': dict(loc=(0, -1.50, .04), rot=(8, 0, 4)), 'neck': (4, 0, 0), 'head': (12, 0, -6), 'roll': turn(200)},
    27: {'hips': dict(loc=(0, -1.56, -.03), rot=(4, 0, 4)), 'neck': (-10, 0, 0), 'head': (-24, 0, -6), 'roll': turn(320)},
    34: {'hips': dict(loc=(0, -1.45, -.03), rot=(0, 0, 4)), 'neck': (0, 0, 0), 'head': (-6, 0, -6), 'roll': turn(360)},
    50: {'hips': dict(loc=(0, -.4, .0), rot=(0, 0, 0)), 'roll': turn(360)}, 62: {'roll': turn(360)},
}, fx=[dict(bone='fx_burst', start=21, peak=30, hold=31, end=39)], wave=wag, hit=22,
    ik={**{f'f{s}': {13: (0, 0, 0), 17: (0, -.7, .36), 21 + d: (0, -1.55, 0), 38: (0, -1.55, 0), 44 + d: (0, -.8, .14), 50 + d: (0, 0, 0)} for s, d in (('L', 0), ('R', 1))},
        **{f'b{s}': {15: (0, 0, 0), 19: (0, -.7, .24), 23 + d: (0, -1.45, 0), 36: (0, -1.45, 0), 42 + d: (0, -.7, .14), 48 + d: (0, 0, 0)} for s, d in (('L', 0), ('R', 1))}})
low = lambda y, r: {'hips': dict(loc=(0, y, -.10), rot=(4, 0, 6)), 'neck': (2, 0, 0), 'head': (10, 0, -8), 'roll': turn(r)}
m.clip('defend', 54, {8: low(0, 0), 20: low(.14, 24), 38: low(.03, 0)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], wave=wag, guard=(8, 40))
m.clip('summon', 60, {0: {'hips': dict(loc=(0, .0, -.26), rot=(4, 0, 6)), 'neck': (0, 0, 0), 'head': (4, 0, -10), 'roll': turn(-360)},
                      12: {'hips': dict(loc=(0, .0, -.26), rot=(4, 0, 6)), 'neck': (0, 0, 0), 'head': (4, 0, -10), 'roll': turn(-300)},
                      22: {'roll': turn(-150), 'hips': dict(loc=(0, 0, -.1), rot=(0, 0, 3))}, 32: {'hips': dict(loc=(0, .06, .05), rot=(-10, 0, 0)), 'neck': (-14, 0, 0), 'head': (-26, 0, -6), 'roll': turn(-20)},
                      44: {'hips': dict(loc=(0, .05, .04), rot=(-8, 0, 0)), 'neck': (-12, 0, 0), 'head': (-22, 0, -6), 'roll': turn(0)}}, wave=wag)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=38, pitch=-2, zoom=1.12, fov=42))
