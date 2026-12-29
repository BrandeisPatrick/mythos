"""Casquarion, Helm of the Rainforest - the southern cassowary of the Bird deck: the whole animal, reared on one leg, the dagger claw in the air."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from bird import *

RED, WINE = '#c42a34', '#6d1220'
BLACK, NIGHT = '#0c1728', '#1d3c60'
m = Bird('casquarion', 'Casquarion, Helm of the Rainforest', deck='Bird', attribute='EARTH', type='Winged Beast', level=5, atk=2200, defense=1700, range='melee', reach=3.5,
         accent=RED, lore='It gave up flying long ago, having found nobody up there worth kicking. The forest keeps a path open for it, and keeps it empty.')

sp = Spine([(.92, 1.20), (.62, 1.42), (.20, 1.56), (-.16, 1.62), (-.40, 1.76), (-.50, 2.02), (-.50, 2.30), (-.55, 2.52), (-.72, 2.56)])
Z = lambda y, z: sp.near(y, z)
m.rig(sp, [('hips', 0), ('chest', Z(.16, 1.57)), ('neck1', Z(-.38, 1.72)), ('neck2', Z(-.50, 2.12)), ('head', Z(-.51, 2.40))],
      tail=[(0, .80, 1.30), (0, 1.08, 1.02)],
      wing=[(.36, -.20, 1.62), (.48, -.16, 1.62), (.62, -.19, 1.62), (.76, -.26, 1.62)],
      leg=[(.20, .14, 1.30), (.22, .36, .80), (.23, .06, .10)], jaw=[(0, -.66, 2.50), (0, -.92, 2.47)])
m.fold.update(R1=(4, -34, 66), R2=(0, 0, 14), R3=64, scale=.7, loc=(-.13, .06, .03))
m.settle, m.lag = True, 1.6
# reared up: all the weight on the right leg, the left one drawn high with the toes spread
m.ready = {'pitch': -25, 'x': -.10, 'y': .10, 'z': -.08, 'neck': 66, 'head': -34, 'necky': 5, 'chesty': 6, 'roll': 4, 'jaw': 17, 'open': .04, 'flap': 6, 'twist': 24, 'sweep': 20,
           'fx.L': .02, 'fy.L': -.98, 'fz.L': 1.06, 'frot.L': -46, 'toes.L': -18, 'fx.R': .03, 'fy.R': .10}

# ---- the body under the plumes: long, deep, higher than broad
trunk = tube([(0, 1.02, 1.10), (0, .82, 1.28), (0, .52, 1.44), (0, .14, 1.53), (0, -.16, 1.60), (0, -.36, 1.72), (0, -.46, 1.90)],
             [(.03, .04), (.17, .17), (.33, .36), (.36, .40), (.28, .32), (.18, .21), (.115, .13)], 26, 6)
neck = tube([(0, -.38, 1.72), (0, -.49, 1.98), (0, -.505, 2.24), (0, -.53, 2.44)], [(.150, .165), (.092, .100), (.076, .084), (.082, .090)], 20, 7)
skull = tube([(0, -.45, 2.50), (0, -.54, 2.555), (0, -.67, 2.560), (0, -.79, 2.530), (0, -.85, 2.515)], [(.062, .064), (.098, .096), (.092, .086), (.056, .054), (.034, .032)], 22, 6)
brow = [tube([(q * .046, -.77, 2.585), (q * .078, -.69, 2.612), (q * .090, -.58, 2.606)], [.010, .018, .010], 10, 5) for q in (1, -1)]


def skin_(t):
    s, phi, r = sp.read(t.w)
    a, y, z, x = np.degrees(np.abs(phi)), t.wy, t.wz, np.abs(t.wx)
    t.paint(BLACK)
    n0, n1 = Z(-.40, 1.78), Z(-.47, 1.92)
    bare = S(s + .05 * np.sin(phi * 7) + .03 * np.sin(phi * 17), n0, n1).astype(np.float32)
    # cobalt at the breast, turquoise at the throat, pale sky blue at the cheek: matt skin with long soft folds
    t.paint(t.ramp(s, [(n0, '#1d3fa0'), (Z(-.50, 2.06), '#2468c8'), (Z(-.50, 2.28), '#3aa4dc'), (Z(-.55, 2.50), '#7fcdea'), (sp.long, '#5fb4dc')]), bare)
    t.shade(.32, S(a, 60, 150) * bare, '#16307a')
    k = np.abs(((s + .040 * np.cos(phi * 2) + .012 * np.sin(phi * 5)) / .075) % 1 - .5) * 2
    fold = S(k, .70, .98) * bare * (1 - S(s, Z(-.52, 2.42), Z(-.58, 2.54)))
    t.shade(.42, fold, '#14246a').raise_(-.008, fold).light(.16, S(1 - k, .4, .9) * bare, '#e6fbff')
    nape = S(74 - a + 9 * np.sin(s * 34), 0, 20) * (1 - S(s, Z(-.50, 2.12), Z(-.505, 2.26))) * bare
    t.paint(t.ramp(z, [(1.8, '#8e1c2c'), (2.0, RED), (2.2, '#e8703c')]), nape).shade(.4, nape * S(k, .6, .95), WINE)
    # dark mask round the eye and the ear, sparse black bristles on the crown
    d = np.hypot((y + .665) / 1.45, z - 2.555)
    t.paint('#123a78', (1 - S(d, .045, .080)) * S(x, .03, .05) * bare * .85)
    t.paint(BLACK, S(z, 2.595, 2.625) * S(s, Z(-.52, 2.42), Z(-.54, 2.5)) * .8)
    e = np.hypot(y + .535, z - 2.535)
    t.shade(.7, t.soft(.014 - e, .004) * bare, '#0c1c48')
    t.shade(.35, t.hollow, '#101c50')


g = fuse([trunk, neck, skull, *brow], voxel=.019, smooth=4, tris=8500).use('hair').surface('smooth').brush(skin_)
g.sharp = 180
m.add(m.along(g, .10))

# ---- the coat: three tiers of satin plumes that hang from the ridge of the back
path = [(-.46, 1.90, .13, .14), (-.36, 1.74, .22, .22), (-.16, 1.62, .33, .33), (.14, 1.55, .405, .41), (.50, 1.46, .39, .38), (.80, 1.30, .29, .27), (1.00, 1.08, .17, .16)]
for i, (n, fall, sweep, lift, notch, st) in enumerate((
        (12, [(0, 128), (3, 142), (7, 150), (12, 126)], [(0, .10), (5, .26), (9, .34), (12, .36)], .030, .34, 30),
        (11, [(0, 84), (4, 100), (8, 104), (11, 92)], [(0, .12), (5, .28), (8, .36), (11, .34)], .050, .40, 12),
        (9, [(0, 46), (4, 60), (7, 64), (9, 58)], [(0, .12), (4, .28), (7, .34), (9, .30)], .056, .44, 0))):
    g = drape(n, [(a, b, c * (1 + .025 * i), d * (1 + .025 * i)) for a, b, c, d in path], fall, sweep, lift=lift, notch=notch, start=st, cols=4, rows=9)
    g.use('hair').surface('smooth').brush(plume_paint(g.long, g.wide, [(0, NIGHT if i == 2 else BLACK), (.45, '#1b4270'), (1, '#102844')], strands=(5, 5, 4)[i]))
    m.add(m.along(g, .14), mirror=True)

# ---- the casque: a high keeled blade of brown horn
cq = tube([(0, -.835, 2.560), (0, -.815, 2.670), (0, -.745, 2.815), (0, -.625, 2.895), (0, -.490, 2.835), (0, -.400, 2.700), (0, -.425, 2.590)],
          [(.020, .024), (.034, .044), (.036, .062), (.030, .062), (.032, .064), (.036, .054), (.030, .030)], 16, 6, sharp=180)
cq = fuse([cq, ball((.050, .165, .150), 18, 12).move(0, -.615, 2.690), ball((.074, .165, .075), 18, 12).move(0, -.640, 2.625)], voxel=.013, smooth=5, tris=1500)


def casque(t):
    y, z = t.wy, t.wz
    r = np.hypot((y + .625) / .22, (z - 2.57) / .30)
    t.paint(t.ramp(r, [(.1, '#241c1a'), (.5, '#4a3a30'), (.85, '#7d6650'), (1.08, '#c2a87e')]))
    b = np.abs((r / .17 + t.noise(.14, 3, 1) * .22) % 1 - .5) * 2
    t.shade(.30, S(b, .72, .98), '#2a1a10').light(.14, S(1 - b, .4, 1), '#fff0d0').raise_(.003, 1 - b ** 3)
    t.shade(.5, S(t.noise(.10, 8, 2, stretch=(1, 1, 3)), .25, .8) * (1 - S(r, .9, 1.05)), '#3a2618')
    t.light(.30, S(np.abs(t.wx), .012, .0) * S(r, .95, 1.1), '#ffffff')


m.add(cq.use('bone').surface('smooth').brush(casque), 'head')

# ---- bill: narrow, strong, slightly hooked; two small wattles; the amber eye under its brow
sec = [(math.cos(a) * (1 if math.sin(a) < 0 else 1 - .28 * math.sin(a)), math.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
up = tube([(0, -.74, 2.535), (0, -.86, 2.540), (0, -.98, 2.520), (0, -1.075, 2.465), (0, -1.09, 2.425)], [(.052, .044), (.038, .037), (.026, .030), (.011, .015), (.002, .003)], res=6, section=sec, sharp=180)
lo = tube([(0, -.74, 2.495), (0, -.86, 2.490), (0, -.98, 2.472), (0, -1.04, 2.452)], [(.046, .024), (.032, .021), (.018, .014), (.003, .003)], 14, 6, sharp=180)


def nostril(t, v):
    k = t.shape([(-.90, 2.545), (-.965, 2.538), (-.97, 2.525), (-.90, 2.530)], 'side', soft=.003)
    t.shade(.9, k, '#000000').raise_(-.003, k)


m.add(up.use('bone').surface('smooth').brush(horn_paint([(0, '#2c4258'), (.13, '#1b2836'), (.35, '#2e3e4c')], after=nostril)), 'head')
m.add(lo.use('bone').surface('smooth').brush(horn_paint([(0, '#48647e'), (.25, '#22303e')])), 'jaw')
ax = (.90, -.42, .0)
m.eyes((.079, -.672, 2.566), .033, ax, eye_paint(('#f0a030', '#a84a18'), ax, pupil=.40, wide=.68, ring=INK, lid=('#123a78', .46, .40)), flat=.72)
wt = m.chain('wattle', [(0, -.560, 2.14), (0, -.600, 1.98), (0, -.610, 1.80)], 'neck2')
for q in (1, -1):
    w_ = tube([(q * .020, -.560, 2.15), (q * .034, -.606, 2.05), (q * .044, -.628, 1.92), (q * .042, -.630, 1.80)], [(.015, .020), (.025, .030), (.034, .038), (.015, .018)], 12, 6, sharp=180)
    m.add(w_.use('hair').surface('smooth').brush(lambda t: t.paint(t.ramp(t.wz, [(1.84, '#d8404a'), (2.0, RED), (2.16, '#7c1a2c')])).shade(.35, S(np.abs(((t.wz + .3 * t.wx) / .05) % 1 - .5) * 2, .6, 1), WINE).shade(.4, t.hollow, WINE)), bones=wt, power=3)

# ---- the wing: a stump with five black quills, and the family's band across it
N = 6
w = Quills(N, [(0, -.02, .02), (3, .17, .03), (6, .34, -.05)], [(0, 6), (3, 18), (6, 50)], [(0, .28), (3, .32), (6, .22)], thick=[(0, .024), (N, .012)], notch=.16, camber=.12, arch=.02, cols=5, rows=8)
m.wings(w, 2, 3.4, quill_paint(w, [(0, BLACK), (1, NIGHT)], [(0, BLACK), (1, NIGHT)], rows=[dict(end=.62, c=[(0, BLACK), (1, NIGHT)]), dict(end=.36, c=[(0, BLACK), (1, NIGHT)])], sign=(2.6, 3.8, 0), size=.055, edge='#5f8ab0', shaft='#8fb4d2'))
for i, a in enumerate((14, 28, 42, 57, 72)):
    r_ = math.radians(a)
    b0 = np.array([.36 + .20 + .030 * i, -.20 + .02 - .015 * i, 1.62])
    wire = tube([b0, b0 + (math.sin(r_) * .20, math.cos(r_) * .20, .0), b0 + (math.sin(r_) * .34, math.cos(r_) * .34, -.05)], [.011, .009, .002], 7, 4, sharp=180)
    m.add(wire.use('bone').surface('smooth').brush(lambda t: t.paint('#16263a').light(.3, S(t.n[:, 2], .3, .9), '#8fb4d2')), 'wing3.L', mirror=True)

# ---- legs: the pillars of a runner, three toes, the dagger on the inner one
thigh = tube([(.15, .10, 1.50), (.195, .20, 1.24), (.215, .33, .96), (.22, .365, .77)], [(.19, .26), (.165, .225), (.105, .120), (.068, .070)], 20, 7, sharp=180)


def breeches(t):
    k = tiles(t.around(), t.z, .085, 3.4, 1.4)
    t.paint(t.ramp(t.wz, [(.76, '#2c4a68'), (.92, NIGHT), (1.4, BLACK)])).shade(.4, t.hollow, BLACK)
    t.shade(.5, 1 - S(np.where(k['on'], 1, -k['d']), 0, .014), '#04070d').light(.26, S(k['y'], .6, .95) * (.4 + .6 * k['k']), '#7fb0d6').raise_(.007, k['y'])


m.add(thigh.use('hair').surface('smooth').brush(breeches), bones=['hips', 'leg1.L'], power=3, mirror=True)
m.feet(toe=.33, r=.058, leg=(.070, .062), claw=.34, back=0, spread=(-36, 0, 32), paint='#7f93a0', dark='#27323c', scute=.075, horn='#12161c', big={0: 1.95})

# ---- effects: three soft furrows of air from the claws, a ring of dust
m.bone('fx_kick1', (0, -1.7, 1.5), (0, -1.7, 1.9), 'root')
m.bone('fx_ring', (0, -.75, .03), (0, -.75, .4), 'root')
k1 = None
for i in range(3):
    c_ = gust(.72 + .20 * i, .79 + .20 * i, -62, 60, (WHITE, '#ffd0c8', SKY)[i], .75).rot(0, 0, -90).move(.18 + (i - 1) * .13, -1.20, 1.45)
    k1 = c_ if k1 is None else k1 + c_
m.add(k1, 'fx_kick1')
m.add(ripple(.8, .18, WHITE, .6).move(0, -.75, .02) + ripple(1.25, .15, SKY, .45).move(0, -.75, .015), 'fx_ring')


def dangle(keys, sway=0, cyc=2, L=100):
    """The wattles hang straight down however the neck leans (46 degrees at rest), and trail behind when it moves."""
    c = pchip(list(keys), list(keys.values()))
    s_ = lambda f, lag: sway * math.sin(2 * math.pi * (cyc * f / L - lag))
    return lambda f: {wt[0]: (float(c(f)) + s_(f, 0) - 46, 0, s_(f, .1) * .5), wt[1]: (float(c(max(f - 3, 0))) + s_(f, .15), 0, 0)}


m.tuckway = (0, .3, .5)
# it holds the threat: the raised foot opens and closes, the head measures the distance
m.act('idle', 100, {'heady': {18: 0, 28: 15, 42: 15, 54: -12, 70: -12, 82: 0}, 'neck': {18: None, 30: 74, 44: 72, 60: 58, 84: None}, 'jaw': {40: None, 52: 4, 66: 4, 76: None}, 'toes.L': {20: None, 28: 16, 38: -24, 52: None, 66: 10, 76: None}, 'fz.L': {20: None, 30: 1.12, 46: 1.05, 66: 1.12, 84: None}},
      loop=True, wave={'chest': (1.3, 2, 0), 'z': (.010, 2, .25), 'flap': (3, 2, .1)}, bones=dangle({0: 0, 100: 0}, 4))
# a leap out of the stance, and both daggers forward, one after the other
m.act('attack', 78, {
    'z': {10: -.26, 18: .32, 25: .58, 32: .44, 39: -.18, 50: -.05, 64: None}, 'x': {12: -.04, 20: .001, 40: .001, 60: None}, 'y': {10: .24, 18: -.12, 26: -.85, 33: -1.05, 39: -.92, 52: -.55, 68: None},
    'pitch': {10: 6, 18: -22, 26: -38, 33: -30, 40: 8, 52: -8, 68: None}, 'neck': {10: 58, 18: 24, 27: 52, 34: 48, 41: 34, 58: None}, 'head': {10: -34, 27: -10, 41: -18, 58: None}, 'jaw': {10: 2, 24: 26, 34: 22, 44: 5, 58: None},
    'open': {16: .95, 42: .95, 60: None}, 'flap': {9: 4, 18: 58, 26: 20, 32: 54, 41: 0, 60: None}, 'air': {12: 0, 16: 1, 33: 1, 39: 0},
    'fy.L': {9: -.10, 13: -.05, 20: -.45, 26: -1.28, 30: -.80, 39: -.86, 50: -.86, 62: None}, 'fz.L': {9: .02, 13: .0, 20: .40, 26: 1.00, 30: .55, 38: .001, 50: .001, 62: None}, 'frot.L': {9: .001, 14: .001, 20: -10, 26: -62, 31: -40, 39: .001, 50: .001, 62: None}, 'toes.L': {10: .001, 20: 28, 26: -24, 38: .001, 50: .001, 62: None},
    'fy.R': {14: None, 24: -.10, 30: -1.02, 34: -.72, 39: -.60, 44: -.60, 52: -.28, 60: None}, 'fz.R': {14: 0, 24: .25, 30: .74, 34: .32, 39: 0, 44: 0, 52: .18, 60: 0}, 'frot.R': {14: 0, 24: -10, 30: -56, 39: 0}, 'toes.R': {16: 0, 24: 26, 30: -20, 38: 0}},
    fx=[dict(bone='fx_kick1', start=23, peak=29, hold=31, end=41, scale=1.1), dict(bone='fx_ring', start=38, peak=49, hold=51, end=63, scale=1.2)], bones=dangle({0: 0, 9: -14, 18: 34, 27: 20, 39: 0, 50: 12, 62: 0, 78: 0}), hit=27)
# head down behind the casque, coat towards the blow, both feet planted
m.act('defend', 69, {'z': {13: -.32, 20: -.38, 50: -.32, 63: None}, 'x': {13: .001, 50: .001, 63: None}, 'y': {13: .12, 19: .28, 26: .20, 50: .18, 63: None}, 'pitch': {13: 12, 19: 6, 26: 14, 50: 14, 63: None}, 'neck': {13: 78, 50: 78, 63: None}, 'jaw': {10: .001, 52: .001, 63: None}, 'head': {13: 20, 50: 20, 63: None},
                     'yaw': {13: 24, 50: 24, 63: 0}, 'heady': {13: -20, 50: -20, 63: 0}, 'fy.L': {12: -.34, 52: -.34, 63: None}, 'fz.L': {12: .001, 52: .001, 63: None}, 'frot.L': {12: .001, 52: .001, 63: None}, 'toes.L': {12: .001, 52: .001, 63: None}, 'fy.R': {12: .26, 52: .26, 63: None}},
      guard=(13, 50), bones=dangle({0: 0, 14: -46, 50: -46, 63: 0, 69: 0}))
# out of the forest in one long jump, down, up, and the leg goes high
m.act('summon', 63, {
    'z': {0: .9, 10: .95, 22: .20, 28: -.34, 40: -.06, 54: None}, 'y': {0: 1.9, 10: 1.0, 22: .1, 28: .001, 50: None}, 'pitch': {0: -18, 12: .001, 22: 10, 29: 16, 43: -26, 56: None}, 'neck': {0: 10, 20: 30, 29: 60, 43: 26, 56: None}, 'head': {0: .001, 20: .001, 29: -20, 43: -4, 56: None},
    'jaw': {0: .001, 33: .001, 43: 28, 56: None}, 'open': {0: .9, 44: .95, 58: None}, 'flap': {0: 50, 12: 10, 22: 54, 32: 10, 43: 46, 58: None}, 'air': {0: 1, 18: 1, 25: 0}, 'tuck': {0: .7, 12: .5, 22: 0},
    'fy.L': {0: .001, 32: .001, 44: -.88, 56: None}, 'fz.L': {0: .001, 32: .001, 44: 1.16, 56: None}, 'frot.L': {0: .001, 32: .001, 44: -44, 56: None}, 'toes.L': {0: 30, 20: -12, 30: .001, 44: -26, 56: None}},
    fx=[dict(bone='fx_ring', start=26, peak=37, hold=39, end=52, scale=.9)], bones=dangle({0: 50, 16: 26, 29: -30, 43: 34, 56: 0, 63: 0}))

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint='#101c3a', card=dict(clip='idle', frame=0, yaw=48, pitch=-8, zoom=1.12), soft=1)
