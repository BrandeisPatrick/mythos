"""Tytonelle, Hush of Midnight - the barn owl of the Bird deck: a white heart on silent wings."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from bird import *
from bird import _Mirror
from brush import _curve

GOLD, UMBER = '#e2ae52', '#8a5a22'
m = Bird('tytonelle', 'Tytonelle, Hush of Midnight', deck='Bird', attribute='LIGHT', type='Winged Beast', level=3, atk=1200, defense=2000, range='melee', reach=3.3,
         accent=GOLD, lore='Its wings make no sound, and so nobody has ever been able to say when it arrived. The mice believe that it was always there.')

sp = Spine([(.34, .42), (.24, .56), (.10, .82), (.02, 1.08), (-.02, 1.30), (-.04, 1.48), (-.10, 1.60), (-.22, 1.62)])
Z = lambda y, z: sp.near(y, z)
m.sink = .15
m.rig(sp, [('hips', 0), ('chest', Z(.12, .8)), ('neck1', Z(-.01, 1.22)), ('head', Z(-.03, 1.36))],
      tail=[(0, .30, .46), (0, .42, .30), (0, .54, .12)],
      wing=[(.17, .06, 1.22), (.44, .10, 1.22), (.76, .0, 1.22), (1.02, -.08, 1.22)],
      leg=[(.14, .06, .58), (.15, .13, .36), (.16, .0, .21)], jaw=[(0, -.24, 1.42), (0, -.33, 1.36)])
m.settle, m.fine = True, False
m.ready = {'open': 1, 'flap.L': 38, 'flap.R': 30, 'flap': 34, 'sweep': 16, 'twist': 30, 'cup': 20, 'pitch': 20, 'neck': -8, 'head': -12, 'headr': 9, 'z': -.07, 'fy.L': -.12, 'fy.R': .06, 'fan': 1.6}
m.fold.update(R1=(9, -58, 40), R2=(0, 0, 38), R3=62, scale=.74, loc=(0, .08, .06))

trunk = tube([(0, .38, .36), (0, .27, .52), (0, .14, .74), (0, .05, .98), (0, .0, 1.20), (0, -.02, 1.38)],
             [(.06, .05), (.16, .13), (.255, .22), (.285, .25), (.26, .235), (.24, .22)], 28, 6)
skull = ball((.29, .215, .285), 28, 18).move(0, -.035, 1.505)
# the disc: a shallow heart-shaped dish in front of the head, with a soft raised rim
HEART = [(0, 1.655), (.10, 1.735), (.205, 1.70), (.25, 1.57), (.215, 1.42), (.12, 1.30), (0, 1.235), (-.12, 1.30), (-.215, 1.42), (-.25, 1.57), (-.205, 1.70), (-.10, 1.735)]
hc = _curve(np.array(HEART), True, 5)
deep = lambda x, z: 1.65 * x * x + .85 * (z - 1.5) ** 2
rim = tube([(x * .98, -.285 + deep(x, z), z) for x, z in np.vstack([hc, hc[:1]])], .030, 10, 1, cap='none', sharp=180)
dish = plate(HEART, .05, -.012, 5, 5).move(0, -.262, 0)
dish.v[:, 1] += deep(dish.v[:, 0], dish.v[:, 2])
dish.sharp = 180


def heart(t):
    """How far a point lies inside the heart, in metres (seen from the front)."""
    x, y = t.wx, t.wz
    d, _ = t._way(x, y, hc, True, 1)
    inside = np.zeros(len(x), bool)
    for (x0, y0), (x1, y1) in zip(hc, np.roll(hc, -1, 0)):
        inside ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
    return np.where(inside, d, -d)


def coat_(t, s, a, g):
    z = t.wz
    head = t.soft(z - 1.27, .03)
    # pearls: on the back single feathers end in a white drop inside a dark one
    drop = S(np.hypot(g['x'] * 1.2, g['y'] - .74), .24, .16) * (g['k'] > .45) * S(g['d'], -.002, .004)
    core = S(np.hypot(g['x'] * 1.2, g['y'] - .80), .13, .08) * (g['k'] > .45) * S(g['d'], -.002, .004)
    bk = 1 - S(a, 84, 104)
    t.paint(NAVY, drop * bk * .85).paint(WHITE, core * bk)
    t.paint(GOLD, S(t.noise(.22, 5, 2), .15, .7) * bk * .42 * (1 - drop))      # a breath of old gold in the blue
    # fine dark specks on the white breast
    k, n = t.spots(.075, .0085, 8, vary=.5)
    t.paint(NAVY, k * (n > .35) * (1 - bk) * S(s, .30, .5) * (1 - head) * .9)
    # the face
    h = heart(t)
    f = t.soft(-.225 + deep(t.wx, z) - t.wy, .006) * t.soft(z - 1.2, .01)
    t.paint(t.ramp(z, [(1.25, '#cfe2f0'), (1.5, WHITE), (1.7, '#ffffff')]), t.soft(h, .004) * f)
    ex, ez = np.abs(t.wx) - .108, z - 1.535
    r = np.hypot(ex, ez)
    ray = np.abs((np.arctan2(ez, ex) / .16) % 1 - .5) * 2
    t.shade(.16, S(ray, .4, 1) * t.soft(h, .01) * f * S(r, .06, .12), SKY).raise_(.002, ray * t.soft(h - .02, .02) * f)
    t.shade(.55, (1 - S(r, .055, .125)) * f, '#7a4a3a')                      # brown shade round the eye
    t.shade(.4, S(.05 - np.abs(t.wx), 0, .03) * S(z, 1.44, 1.52) * (1 - S(z, 1.60, 1.68)) * f, '#a8803c')
    t.paint(GOLD, t.soft(.030 - np.abs(h + .012), .004) * f).paint(UMBER, t.soft(.013 - np.abs(h + .004), .004) * f)
    tick = np.abs((np.arctan2(z - 1.5, t.wx) / .17) % 1 - .5) * 2
    t.paint(NAVY, S(tick, .72, .9) * t.soft(.026 - np.abs(h + .014), .003) * f)


brow = [tube([(q * .030, -.285, 1.585), (q * .105, -.275, 1.612), (q * .185, -.225, 1.655)], [.016, .024, .012], 10, 5) for q in (1, -1)]
body = coat(sp, [(0, DEEP), (.5, '#2f86c8'), (.9, SKY), (1.4, '#3a90cc')], [(0, '#cfe2f0'), (.4, WHITE), (.8, WHITE), (1.3, '#f7ead2')], 94, size=.085,
            show=lambda s, a: np.where(a < 100, .25 + .75 * S(s, .3, .6), .10 + .55 * S(s, .55, .9)), after=coat_)
m.trunk([trunk, skull, rim, dish, *brow], body, voxel=.017, tris=8000, blend=.07, smooth=4)

# ---- beak: small, ivory, half hidden in the feathers of the face
up = tube([(0, -.24, 1.475), (0, -.315, 1.455), (0, -.355, 1.40), (0, -.340, 1.335)], [(.040, .040), (.036, .040), (.024, .028), (.003, .003)], 14, 6, sharp=180)
lo = tube([(0, -.24, 1.405), (0, -.302, 1.385), (0, -.325, 1.355)], [(.030, .020), (.022, .016), (.004, .004)], 12, 5, sharp=180)
m.add(up.use('bone').surface('smooth').brush(horn_paint([(0, '#f3d9a4'), (.18, '#fff0cc'), (.24, '#d9b878')])), 'head')
m.add(lo.use('bone').surface('smooth').brush(horn_paint([(0, '#e6c98c'), (.1, '#c9a868')])), 'jaw')
ax = (.30, -.95, -.05)
m.eyes((.108, -.246, 1.535), .058, ax, eye_paint(('#20130c', '#4a2a18'), ax, pupil=.52, wide=.70, lid=('#c9b79a', .50, .42)), flat=.66)

# ---- wings: broad, soft, barred
N, A = 14, 7
w = Quills(N, *plan(N, A, .60, .24, .50, .80, last=72), thick=[(0, .05), (A, .038), (N, .016)], notch=[(0, .06), (A, .08), (N, .20)], camber=.12, arch=.03, power=4, cols=5, rows=9)


def night(t, q, v, m_, T):
    """The night over both wings: dark towards the hand, a full moon on the left, a crescent on the right, a few stars of different size."""
    left = t.wx > 0
    dark = S(q, 1.5, 6.5) * T * S(v, .02, .10)
    t.paint(t.ramp(v, [(0, '#16386a'), (.5, '#0f2850'), (1, '#1c4d86')]), dark * .82 * S(q, 5.6, 7.4))
    with _Mirror(t):
        x, y = t.w[:, 0] - .17, t.w[:, 1] - .06
        up = T * S(v, .02, .05)
        d = np.hypot(x - .80, y - .20)
        moon = t.soft(.125 - d, .006)
        cut = np.where(left, 0, t.soft(.112 - np.hypot(x - .855, y - .175), .006))
        t.light(.30, S(.30 - d, 0, .18) * up, '#6cc0ef')
        t.paint(t.ramp(d, [(0, '#fff8e0'), (.125, '#f3dfa4')]), moon * (1 - cut) * up).raise_(.004, moon * (1 - cut) * up)
        for a, b, r in ((.765, .165, .026), (.835, .235, .018), (.80, .125, .013)):
            t.shade(.22, t.soft(r - np.hypot(x - a, y - b), .006) * moon * (1 - cut) * up, '#b8904a')
        for a, b, r in ((1.02, .16, .020), (.62, .42, .015), (1.12, .34, .012), (.94, .46, .024), (.70, .02, .012), (1.20, .10, .015)):
            k = np.abs(x - a) ** .6 + np.abs(y - b) ** .6                      # four-pointed
            t.paint('#fff6dc', t.soft((r * 1.9) ** .6 - k, .02) * up)


def barred(t, q, v, m_, T):
    b = t.stripes(v, .19, .36, soft=.012) * S(v, .3, .4)
    t.paint(NAVY, b * T * .62).paint('#8fb4d0', b * (1 - T) * .6)
    t.paint(GOLD, S(t.noise(.09, 7, 1, on=(q * .07, m_, q * 0)), .1, .6) * T * .30)


def pearls(t, q, v, m_, T):
    b = tiles(q * .062, -m_, .062, 1.5)
    k = (b['k'] > .35) * T * t.soft(.20 - m_, .005)
    t.paint(NAVY, S(np.hypot(b['x'] * 1.1, b['y'] - .70), .27, .20) * k * .7).paint(WHITE, S(np.hypot(b['x'] * 1.1, b['y'] - .72), .17, .10) * k)


m.wings(w, 3.5, A, quill_paint(w, [(0, DEEP), (.45, '#5aa9de'), (1, '#8cc6ec')], [(0, WHITE), (.6, '#eef6fb'), (1, '#cfe2f0')], tip=('#3a7cb4', .86), bars=barred,
                               rows=[dict(end=[(0, .60), (N, .50)], c=[(0, DEEP), (1, SKY)], u=[(0, WHITE)]), dict(end=[(0, .38), (N, .30)], per=1.5, c=[(0, DEEP), (1, '#3f98d6')], u=[(0, '#fbf3e2')])],
                               sign=(4.0, 5.0, 0), over=lambda *k: (pearls(*k), night(*k)), size=.062))
tl = Quills(6, [(0, -.075, 0), (6, .075, 0)], [(0, -13), (6, 13)], [(0, .34), (3, .37), (6, .34)], thick=.018, notch=.10, camber=.03, cols=6, rows=7)
g = tl.sheet().use('hair').surface('smooth').brush(quill_paint(tl, [(0, DEEP), (1, '#8cc6ec')], [(0, WHITE), (1, '#dcecf7')], bars=lambda t, q, v, m_, T: t.paint(NAVY, t.stripes(v, .30, .3, soft=.015) * T * .6)))
g.rot(-52).move(0, .29, .48)
y = g.v[:, 1]
g.w = ('own', ['hips', 'tail1'], np.stack([1 - S(y, .30, .38), S(y, .30, .38)]))
m.add(g)

# ---- legs: long, in white down almost to the toes
leg = tube([(.12, .05, .68), (.143, .10, .50), (.152, .125, .37), (.158, .06, .28), (.16, .005, .21)], [.13, .105, .070, .054, .046], 18, 6, sharp=180)


def downy(t):
    g_ = tiles(t.around(), t.z, .06, 1.6)
    t.paint(t.ramp(t.wz, [(.2, '#a9d3ef'), (.38, '#e4f0f9'), (.6, WHITE)])).shade(.4, t.hollow, SKY)
    t.shade(.28, 1 - S(np.where(g_['on'], 1, -g_['d']), 0, .012), SKY).raise_(.003, g_['y'])


m.add(leg.use('hair').surface('smooth').brush(downy), bones=['leg1.L', 'leg2.L'], power=5, mirror=True)
m.feet(toe=.19, r=.032, leg=(.034, .032), claw=.55, paint='#c9b79a', dark='#6a4a2c', scute=.05)

# ---- effects: rings of hush, and three loose feathers
m.bone('fx_ring', (0, -2.4, .03), (0, -2.4, .4), 'root')
m.add(ripple(.6, .16, WHITE, .7).move(0, -2.4, .02) + ripple(.95, .12, GOLD, .4).move(0, -2.4, .015), 'fx_ring')
plumes = []
for i, x in enumerate((-.35, .1, .45)):
    b = m.bone(f'fx_plume{i}', (x, -2.2, .7), (x, -2.2, 1.0), 'root')
    m.add(plume(.30, .10, SKY, WHITE).rot(20 + 30 * i, 40 * i, 60 * i).move(x, -2.2, .7), b)
    k = 28 + 2 * i
    plumes.append(fly(b, (k, k + 32), z={k: 0, k + 10: .45, k + 32: -.45}, x={k: 0, k + 32: (-.4, .15, .45)[i]}, grow={k: 0, k + 7: 1, k + 24: 1, k + 32: 0}))

m.tuckway = (0, .08, .26)
m.act('idle', 110, {'heady': {16: 0, 26: 62, 46: 62, 60: -58, 80: -58, 92: 0}, 'headr': {30: 0, 38: 16, 48: 0, 64: 0, 72: -16, 82: 0}},
      loop=True, wave={'chest': (1.4, 2, 0), 'z': (.008, 2, .25), 'neck': (1.2, 2, .1)})
# a silent glide, claws first
# a silent glide, claws first; it grips, pushes off from him and is away
m.act('attack', 75, {
    'z': {6: -.10, 14: .70, 22: .95, 27: .62, 30: .44, 34: .30, 37: .62, 42: 1.10, 50: .85, 60: .20, 68: 0}, 'y': {6: .08, 14: .10, 22: -.70, 27: -1.55, 30: -1.90, 34: -2.02, 38: -1.72, 44: -1.05, 54: -.35, 66: 0},
    'pitch': {6: 8, 14: 6, 21: 30, 26: -8, 30: -44, 34: -36, 38: -52, 44: -24, 54: -14, 66: 0}, 'neck': {21: -14, 30: 24, 35: 30, 42: 14, 52: 0}, 'head': {21: -18, 30: 24, 36: 22, 48: 0}, 'jaw': {24: 0, 29: 16, 36: 0},
    'open': {4: 0, 11: 1, 60: 1, 71: 0}, 'flap': {6: 0, 11: 58, 16: -20, 21: 14, 26: 34, 30: 62, 34: 66, 38: -36, 42: 52, 47: -14, 53: 36, 60: 44, 71: 0}, 'twist': {20: 0, 28: 46, 34: 44, 39: 6, 56: 34, 66: 0}, 'sweep': {22: 6, 29: -18, 35: -14, 39: 0},
    'fan': {12: 1.4, 28: 2.2, 60: 2, 70: 1}, 'tail': {12: 40, 22: 46, 30: 6, 38: 34, 60: 10, 70: 0},
    'air': {5: 0, 9: 1, 61: 1, 67: 0}, 'tuck': {8: 0, 15: 1, 23: .6, 28: 0, 35: .45, 38: 0, 46: .9, 62: 0}, 'fy': {21: 0, 28: -.44, 35: -.36, 38: -.50, 46: 0}, 'fz': {21: 0, 28: .26, 35: .2, 38: .02, 46: 0}, 'frot': {21: 0, 28: -38, 34: -28, 38: 10, 46: 0},
    'toes': {8: 0, 14: 40, 22: 0, 27: -34, 30: -30, 32: 46, 36: 46, 40: -10, 48: 40, 60: 20, 68: 0}},
    bones=together(*plumes), step=1, hit=30)
m.act('defend', 69, {'hug': {4: 0, 15: 1, 50: 1, 63: 0}, 'z': {14: -.12, 21: -.15, 50: -.12, 63: 0}, 'y': {14: .03, 20: .12, 27: .06, 50: .05, 63: 0}, 'pitch': {14: 6, 20: -4, 27: 3, 50: 3, 63: 0},
                     'neck': {15: 8, 50: 8, 63: 0}, 'head': {15: 6, 50: 6, 63: 0}, 'headr': {24: 0, 32: 12, 46: 12, 56: 0}}, guard=(15, 50))
# it drops out of the night like a stone, wings shut, without a sound; an arm's length above the card the wings open, once, and it stands
m.act('summon', 62, {
    'z': {0: 3.7, 5: 3.3, 10: 2.3, 15: .98, 18: .62, 23: .40, 28: .16, 32: -.20, 40: -.04, 50: None}, 'pitch': {0: 6, 13: 10, 18: -34, 24: -26, 32: 26, 42: 16, 52: None}, 'neck': {0: 10, 14: 14, 20: 22, 32: 6, 46: None}, 'head': {0: 12, 14: 16, 22: 20, 32: -8, 46: None},
    'headr': {0: .1, 38: .1, 44: 26, 50: 26, 58: None}, 'open': {0: .001, 14: .001, 19: 1, 62: 1}, 'flap': {0: .1, 14: 10, 18: 74, 22: 62, 28: -18, 34: 46, 44: None}, 'flap.L': {0: .1, 14: 10, 18: 74, 22: 62, 28: -18, 34: 46, 44: None}, 'flap.R': {0: .1, 14: 10, 18: 74, 22: 62, 28: -18, 34: 46, 44: None},
    'sweep': {0: 30, 14: 26, 18: -8, 28: 4, 40: None}, 'twist': {0: .1, 14: .1, 19: 52, 27: 34, 40: None}, 'cup': {0: .1, 16: -14, 24: 4, 40: None}, 'fan': {0: .7, 14: .7, 19: 2.5, 28: 2.2, 46: None}, 'tail': {0: -8, 14: -8, 19: 46, 28: 34, 42: 0},
    'air': {0: 1, 27: 1, 32: 0}, 'tuck': {0: 1, 16: 1, 27: 0}, 'toes': {0: 40, 16: 30, 23: -34, 32: 0}, 'fy.L': {0: .001, 26: .001, 34: None}, 'fy.R': {0: .001, 26: .001, 34: None}}, step=1)

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=NAVY, card=dict(clip='attack', frame=29, yaw=28, pitch=2, zoom=1.12), soft=1)
