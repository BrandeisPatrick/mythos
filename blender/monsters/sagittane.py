"""Sagittane, Stilt Archer - the secretary bird of the Bird deck: an eagle on stilts, with a crest of quills."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from bird import *

FLAME, EMBER, PALE = '#ff7a2a', '#c23c18', '#a9d3ef'
m = Bird('sagittane', 'Sagittane, Stilt Archer', deck='Bird', attribute='WIND', type='Winged Beast', level=6, atk=2400, defense=1700, range='melee', reach=3.6,
         accent=FLAME, lore='It crosses the plain on foot, because the snakes hear wings. It has never needed to strike the same shadow twice.')

sp = Spine([(.62, 1.56), (.40, 1.62), (.12, 1.74), (-.12, 1.90), (-.24, 2.12), (-.28, 2.36), (-.30, 2.54), (-.36, 2.66), (-.50, 2.68)])
Z = lambda y, z: sp.near(y, z)
m.rig(sp, [('hips', 0), ('chest', Z(.10, 1.74)), ('neck1', Z(-.18, 2.0)), ('neck2', Z(-.27, 2.28)), ('head', Z(-.31, 2.56))],
      tail=[(0, .58, 1.57), (0, .95, 1.40), (0, 1.35, 1.20)],
      wing=[(.16, -.02, 1.94), (.52, .05, 1.94), (.98, -.07, 1.94), (1.40, -.2, 1.94)],
      leg=[(.17, .10, 1.52), (.19, .20, .96), (.21, .04, .09)], jaw=[(0, -.46, 2.62), (0, -.72, 2.60)])
m.fold.update(R1=(9, -22, 42), R2=(0, 0, 31), R3=66, scale=.68, loc=(0, .10, .02))
m.settle, m.fine = True, False
# a running strike: body level, neck stretched at the rival, the legs in a long bent stride, wings half open
m.ready = {'open': 1, 'flap.L': 30, 'flap.R': 20, 'flap': 25, 'sweep': 30, 'twist': 26, 'cup': 24, 'pitch': 8, 'neck': 58, 'head': -52, 'z': -.36, 'y': .06, 'tail': 10, 'fan': 1.5,
           'fy.L': -.74, 'fy.R': 1.12, 'fz.R': .10, 'frot.R': 42, 'toes.R': -20, 'necky': 5}
crest = m.chain('crest', [(0, -.22, 2.70), (0, .10, 2.66), (0, .42, 2.52)], 'head')

# ---- body: slim, level, on a long throat
trunk = tube([(0, .70, 1.53), (0, .48, 1.59), (0, .20, 1.69), (0, -.06, 1.82), (0, -.20, 2.02), (0, -.27, 2.26), (0, -.30, 2.50)],
             [(.08, .06), (.20, .16), (.285, .26), (.27, .25), (.18, .17), (.125, .125), (.12, .12)], 26, 6)
skull = tube([(0, -.17, 2.60), (0, -.27, 2.655), (0, -.40, 2.67), (0, -.53, 2.655)], [(.08, .08), (.135, .125), (.14, .125), (.09, .09)], 24, 6)
brow = [tube([(q * .04, -.56, 2.71), (q * .105, -.47, 2.74), (q * .135, -.36, 2.735)], [.016, .028, .014], 10, 5) for q in (1, -1)]


def coat_(t, s, a, g):
    y, z, x = t.wy, t.wz, np.abs(t.wx)
    head = S(s, Z(-.30, 2.5), Z(-.31, 2.58)).astype(np.float32)
    # the bare face: flame orange, from the beak round the eye, with a crisp rim of small folds
    face = t.shape([(-.62, 2.70), (-.52, 2.735), (-.40, 2.735), (-.31, 2.70), (-.295, 2.645), (-.36, 2.60), (-.46, 2.585), (-.62, 2.59)], 'side', soft=.003)
    face = np.maximum(face, t.soft(-.50 - y, .004) * (z > 2.55)) * head
    t.paint(t.ramp(y, [(-.56, '#ffb43c'), (-.44, FLAME), (-.30, EMBER)]), face).raise_(-.004, face)
    for i in range(3):
        l = t.line([(-.31 - i * .028, 2.705 - i * .004), (-.302 - i * .03, 2.65), (-.35 - i * .03, 2.612 + i * .006)], .007, 'side') * face
        t.shade(.6, l, '#7a1808')
    t.light(.3, face * S(t.n[:, 2], .2, .8), '#fff0c0')
    for i in range(4):                                                       # lashes, as long and dark as on the real bird
        x0 = -.492 + i * .030
        t.paint(INK, t.line([(x0, 2.712 + .004 * min(i, 2)), (x0 + .010, 2.728), (x0 + .034, 2.742)], .011, 'side', soft=.002) * head)
    t.paint(INK, t.line([(-.500, 2.700), (-.455, 2.722), (-.395, 2.708)], .012, 'side', soft=.002) * head)
    # a white bib that thins out on the breast
    t.paint(WHITE, S(a, 120, 160) * S(s, Z(-.06, 1.8), Z(-.2, 2.05)) * (1 - face) * .9)
    # the black rump
    t.paint(NAVY, (1 - S(s, .30, .52)) * S(a, 55, 85) * .9)


body = coat(sp, [(0, DEEP), (.4, SKY), (.9, '#8cc6ec'), (1.4, PALE)], [(0, NAVY), (.45, '#7fb8df'), (.8, '#dfeef8'), (1.6, WHITE)], 96, size=.10,
            show=lambda s, a: .15 + .85 * S(s, .55, .8) * (1 - S(s, 1.35, 1.5)), after=coat_)
m.trunk([trunk, skull, *brow], body, voxel=.024, tris=8500, blend=.12)

# ---- beak: short, strong, hooked
sec = [(math.cos(a) * (1 if math.sin(a) < 0 else 1 - .25 * math.sin(a)), math.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]


def nostril(t, v):
    n = t.shape([(-.60, 2.665), (-.625, 2.672), (-.64, 2.655), (-.61, 2.65)], 'side', soft=.003)
    t.shade(.9, n, '#201008').raise_(-.004, n)


up = tube([(0, -.47, 2.655), (0, -.58, 2.662), (0, -.68, 2.64), (0, -.745, 2.585), (0, -.75, 2.52)], [(.085, .072), (.07, .062), (.046, .05), (.024, .032), (.003, .003)], res=6, section=sec, sharp=180)
lo = tube([(0, -.46, 2.598), (0, -.58, 2.592), (0, -.70, 2.582)], [(.07, .035), (.05, .028), (.006, .006)], 14, 6, sharp=180)
m.add(up.use('bone').surface('smooth').brush(horn_paint([(0, '#ffb43c'), (.11, '#ffc860'), (.14, '#b9cfe0'), (.22, '#7f9db8'), (.30, '#22364e')], after=nostril)), 'head')
m.add(lo.use('bone').surface('smooth').brush(horn_paint([(0, FLAME), (.12, '#a9c3d8'), (.24, '#4c6680')])), 'jaw')
ax = (.88, -.46, .06)
m.eyes((.108, -.435, 2.672), .046, ax, eye_paint(('#c9a24a', '#8a5a22'), ax, pupil=.38, wide=.64), flat=.7)
# ---- the crest of quills: one fan sheet, spoon-shaped ends painted black
cr = Quills(8, [(0, -.075, 0), (8, .075, 0)], [(0, -46), (4, 0), (8, 46)], [(0, .44), (1.5, .62), (4, .78), (6.5, .62), (8, .44)], thick=.014, notch=[(0, .5), (4, .42), (8, .5)], camber=.12, cols=8, rows=12, power=2.6)


def crest_paint(t):
    q, v = np.clip(t.x, 0, 7.999), t.y
    f = q % 1 - .5
    mq = cr.width(q, np.clip(v, 0, 1))
    t.paint(t.ramp(v, [(0, '#8cc6ec'), (.35, DEEP), (.55, NAVY), (1, '#0c2038')]))
    t.shade(.5, S(np.abs(f), .2, .5), INK).light(.25, S(f, 0, .12) * (1 - S(f, .2, .4)), '#9fd0f4')
    s = t.soft(.006 - np.abs(f) * mq, .002)
    t.paint('#dcefff', s * .8).raise_(.003, s)


g = cr.sheet().use('hair').surface('smooth').brush(crest_paint)
g.rot(14).move(0, -.22, 2.71)
W = np.stack([1 - S(g.v[:, 1], .02, .2), S(g.v[:, 1], .02, .2)])
g.w = ('own', crest, W)
m.add(g)

# ---- wings: grey arm, black quills
w = Quills(15, *plan(15, 8, .82, .32, .60, 1.06), thick=[(0, .06), (8, .045), (15, .02)], notch=[(0, .06), (8, .08), (11, .2), (15, .42)], camber=.10, arch=.03, cols=5, rows=9)
m.wings(w, 4, 8, quill_paint(w, [(0, NAVY), (.5, '#1c4c7e'), (1, '#0e2440')], [(0, WHITE), (.3, '#cfe4f3'), (.55, '#5a86ac'), (1, '#24466c')], tip=('#0c2038', .75),
                             rows=[dict(end=[(0, .60), (8, .56), (15, .46)], c=[(0, SKY), (1, '#9fd2f2')], u=[(0, '#e4f1fa')]), dict(end=[(0, .37), (15, .30)], per=1.5, c=[(0, DEEP), (.6, SKY), (1, '#b9dff6')], u=[(0, WHITE)])],
                             sign=(4.8, 5.2, 0), size=.075))

# ---- tail: a short barred fan with two long middle quills
tl = Quills(8, [(0, -.10, 0), (8, .10, 0)], [(0, -26), (8, 26)], [(0, .46), (3.0, .56), (3.4, .98), (4, 1.02), (4.6, .98), (5.0, .56), (8, .46)], thick=.02, notch=.10, camber=.05, cols=6, rows=12)


def bands(t, q, v, m_, T):
    b = t.band(m_, .42, .10, .006)
    t.paint(NAVY, b)
    k = t.soft(.055 - np.abs(m_ - .50), .005) * (np.abs(q - 4) > 1)
    t.paint(WHITE, k)
    mid = np.abs(q - 4) < 1
    t.paint(NAVY, t.band(m_, .82, .09, .006) * mid).paint(WHITE, t.soft(m_ - .90, .01) * mid)


g = tl.sheet().use('hair').surface('smooth').brush(quill_paint(tl, [(0, SKY), (.6, '#8cc6ec'), (1, '#cfe6f5')], bars=bands, rows=[dict(end=.30, c=[(0, NAVY), (1, DEEP)])], size=.07))
g.rot(-26).move(0, .54, 1.60)
y = g.v[:, 1]
g.w = ('own', ['hips', 'tail1', 'tail2'], np.stack([1 - S(y, .55, .68), S(y, .55, .68) * (1 - S(y, .85, 1.1)), S(y, .85, 1.1)]))
m.add(g)

# ---- legs: black feathered breeches, long scaled stilts
thigh = tube([(.14, .06, 1.66), (.175, .12, 1.40), (.19, .18, 1.10), (.192, .20, .93)], [(.14, .17), (.13, .155), (.085, .095), (.05, .05)], 20, 7, sharp=180)


def breeches(t):
    g_ = tiles(t.around(), t.z, .085, 1.6)
    t.paint(t.ramp(t.wz, [(.92, '#0e2440'), (1.2, NAVY), (1.62, '#24568c')]))
    t.shade(.5, 1 - S(np.where(g_['on'], 1, -g_['d']), 0, .016), INK).light(.22, S(g_['y'], .6, 1), '#8cc6ec').raise_(.004, g_['y'])


m.add(thigh.use('hair').surface('smooth').brush(breeches), bones=['hips', 'leg1.L'], power=3, mirror=True)
m.feet(toe=.21, r=.042, leg=(.050, .044), claw=.36, paint='#f6b08a', dark='#9a4a30', scute=.065)

# ---- effects
m.bone('fx_quake', (0, -1.75, .03), (0, -1.75, .4), 'root')
m.bone('fx_ring', (0, -1.75, .03), (0, -1.75, .4), 'root')
m.bone('fx_kick', (.1, -.9, 1.0), (.1, -.9, 1.4), 'root')
m.add(ripple(.55, .16, WHITE, .75).move(0, -1.75, .02), 'fx_quake')
m.add(ripple(1.0, .16, SKY, .6).move(0, -1.75, .015), 'fx_ring')
m.add(gust(.75, 1.05, -95, 45, '#ffd9b8', .7).rot(0, 0, -90).move(.18, -.45, .95), 'fx_kick')


def crested(up_):                                                              # the crest rises with the temper of the bird
    c = pchip(list(up_), list(up_.values()))
    return lambda f: {crest[0]: (float(c(f)), 0, 0), crest[1]: (float(c(max(f - 3, 0))) * .5, 0, 0)}


m.tuckway = (0, .35, .55)
m.act('idle', 100, {'heady': {30: 0, 38: -26, 58: -26, 66: 0}, 'necky': {30: 0, 38: -14, 58: -14, 66: 0}, 'head': {38: 0, 44: 6, 54: 0}},
      loop=True, wave={'chest': (1.4, 2, 0), 'neck': (2, 1, .1), 'z': (.01, 2, .25), 'tail': (2, 1, .3)}, bones=crested({0: 0, 34: 0, 42: 16, 56: 16, 72: 0, 100: 0}))
# the stamp: wings up, the leg goes high, and comes down like a hammer
m.act('attack', 72, {
    'y': {8: .10, 18: -.35, 24: -.75, 28: -.95, 36: -.95, 50: -.4, 64: 0}, 'z': {8: -.10, 18: .06, 24: .10, 28: -.10, 36: -.06, 50: .03, 64: 0},
    'pitch': {8: 6, 18: -16, 24: -20, 28: 12, 36: 8, 50: -4, 64: 0}, 'neck': {8: 14, 20: -10, 28: 24, 38: 16, 58: 0}, 'head': {8: -10, 20: 14, 28: 4, 38: 0, 58: 0}, 'jaw': {24: 0, 28: 16, 40: 8, 50: 0},
    'open': {12: 1, 44: 1, 60: 0}, 'flap': {5: 0, 13: 58, 22: 40, 28: -26, 34: 14, 44: 24, 60: 0}, 'twist': {8: 0, 18: 26, 28: 8, 44: 14, 58: 0}, 'fan': {10: 1.6, 44: 1.6, 62: 1}, 'tail': {18: 12, 28: -14, 44: 6, 62: 0},
    'fy.R': {12: 0, 18: -.75, 23: -1.25, 28: -1.62, 38: -1.62, 46: -.9, 54: 0}, 'fz.R': {12: 0, 18: .85, 23: 1.18, 28: .0, 38: 0, 46: .35, 54: 0}, 'frot.R': {12: 0, 18: -20, 23: -46, 28: 0, 46: 20, 54: 0}, 'toes.R': {14: 0, 20: 30, 24: -25, 28: 0},
    'fy.L': {28: 0, 36: 0}}, fx=[dict(bone='fx_kick', start=22, peak=27, hold=28, end=36), dict(bone='fx_quake', start=27, peak=35, hold=37, end=47, scale=1.25), dict(bone='fx_ring', start=28, peak=40, hold=42, end=54, scale=1.3)],
    bones=crested({0: 0, 10: 34, 26: 46, 44: 30, 62: 0, 72: 0}), hit=28)
m.act('defend', 66, {'hug': {4: 0, 14: 1, 48: 1, 60: 0}, 'z': {13: -.16, 20: -.20, 48: -.16, 60: 0}, 'y': {13: .05, 19: .18, 26: .10, 48: .08, 60: 0}, 'pitch': {13: 6, 19: -4, 26: 3, 48: 3, 60: 0},
                     'neck': {14: 16, 48: 16, 60: 0}, 'head': {14: -14, 48: -14, 60: 0}, 'fan': {14: 1.6, 48: 1.6, 60: 1}}, guard=(14, 48), bones=crested({0: 0, 14: 44, 48: 44, 60: 0, 66: 0}))
m.act('summon', 63, {
    'z': {0: 1.4, 14: .75, 24: .25, 32: -.18, 43: .03, 52: 0}, 'y': {0: 1.3, 14: .6, 26: .05, 32: 0}, 'pitch': {0: 14, 12: -14, 26: -24, 34: 8, 46: 0}, 'neck': {0: 10, 24: 14, 34: 10, 46: -10, 56: 0},
    'head': {24: 12, 36: 0, 46: 4, 56: 0}, 'jaw': {38: 0, 45: 18, 52: 0}, 'open': {0: 1, 42: 1, 56: 0}, 'flap': {0: 34, 7: -30, 13: 50, 20: -28, 27: 44, 34: 30, 44: 44, 56: 0},
    'twist': {0: 0, 14: 20, 26: 34, 42: 10, 54: 0}, 'fan': {0: 1.4, 26: 2, 46: 1}, 'tail': {0: 6, 24: 24, 40: -8, 54: 0}, 'air': {0: 1, 22: 1, 30: 0}, 'tuck': {0: .55, 14: .3, 26: 0}, 'toes': {0: 40, 20: -15, 32: 0}},
    bones=crested({0: 0, 30: 10, 44: 46, 63: 0}))

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=NAVY, card=dict(clip='attack', frame=21, yaw=40, pitch=2, zoom=1.08), soft=1)
