"""Alcyrix, Riverbolt - the common kingfisher of the Bird deck: a dagger with wings."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from bird import *

ORANGE, RUST = '#f0802c', '#b8481a'
m = Bird('alcyrix', 'Alcyrix, Riverbolt', deck='Bird', attribute='WATER', type='Winged Beast', level=4, atk=1800, defense=1100, range='melee', reach=3.4,
         accent=ORANGE, lore='It waits above the water until the river forgets that it is there. The splash is only ever heard by those it was not meant for.')

m.sink = .23
sp = Spine([(.40, .50), (.24, .64), (.06, .84), (-.04, 1.04), (-.10, 1.22), (-.20, 1.34), (-.34, 1.36)])
Z = lambda y, z: sp.near(y, z)
m.rig(sp, [('hips', 0), ('chest', Z(.10, .8)), ('neck1', Z(-.06, 1.08)), ('head', Z(-.12, 1.24))],
      tail=[(0, .36, .54), (0, .52, .40), (0, .70, .26)],
      wing=[(.12, .03, 1.09), (.40, .06, 1.09), (.68, -.01, 1.09), (.90, -.09, 1.09)],
      leg=[(.13, .06, .62), (.14, .14, .40), (.15, .02, .28)], jaw=[(0, -.28, 1.31), (0, -.6, 1.30)])
H = np.array([0, -.19, 1.36])                                                # the middle of the head
m.fold.update(R1=(10, -36, 40), R2=(0, 0, 40), R3=64, scale=.72, loc=(0, .10, .03))

# ---- body
trunk = tube([(0, .42, .47), (0, .28, .60), (0, .10, .79), (0, -.03, .98), (0, -.09, 1.16), (0, -.14, 1.28)],
             [(.07, .06), (.19, .16), (.28, .25), (.29, .26), (.235, .22), (.2, .2)], 26, 6)
skull = tube([(0, .06, 1.33), (0, -.06, 1.365), (0, -.2, 1.37), (0, -.31, 1.352)], [(.10, .10), (.21, .19), (.235, .215), (.17, .155)], 26, 6)
nape = tube([(0, -.02, 1.44), (0, .1, 1.36), (0, .15, 1.24)], [(.12, .06), (.09, .06), (.05, .03)], 14, 5)      # the shaggy back of the crown


brow = [tube([(q * .07, -.40, 1.415), (q * .165, -.33, 1.445), (q * .205, -.2, 1.45)], [.02, .034, .02], 10, 5) for q in (1, -1)]


def coat_(t, s, a, g):
    y, z, x = t.wy, t.wz, np.abs(t.wx)
    head = S(s, Z(-.09, 1.2), Z(-.12, 1.27)).astype(np.float32)
    crown = t.soft(z - 1.40 + .28 * (y + .2) * (y > -.2) - .05 * (y < -.32), .006) * head
    # crown: rows of bright bars, as on the real bird
    b = tiles(np.arctan2(t.wx, z - 1.2) * .26, y, .058, 1.5)
    t.paint(DEEP, crown)
    spot = S(b['d'], .004, .012) * S(b['y'], .55, .75) * crown
    t.paint('#9fdcff', spot).raise_(.003, spot)
    # cheek: orange patch from the beak through the eye, white ear patch behind it, blue moustache below, white throat
    side = lambda pts, soft=.004: t.shape(pts, 'side', soft=soft) * head
    ear = side([(-.03, 1.385), (.035, 1.33), (.06, 1.25), (.0, 1.24), (-.075, 1.285), (-.085, 1.35)])
    cheek = side([(-.37, 1.37), (-.27, 1.385), (-.16, 1.37), (-.05, 1.385), (-.07, 1.28), (-.16, 1.25), (-.27, 1.285)])
    must = side([(-.38, 1.325), (-.28, 1.275), (-.16, 1.24), (-.04, 1.215), (.08, 1.13), (.06, 1.07), (-.06, 1.12), (-.18, 1.185), (-.3, 1.245), (-.4, 1.29)])
    t.paint(ORANGE, cheek).shade(.35, cheek * S(1.33 - z, 0, .07), RUST)
    t.paint(DEEP, must).light(.25, must * S(z, 1.14, 1.27), '#8fd4ff')
    t.paint(WHITE, ear).raise_(.004, ear)
    lore = side([(-.42, 1.375), (-.31, 1.385), (-.28, 1.36), (-.33, 1.345), (-.42, 1.35)])
    t.paint(INK, lore)
    th = t.soft(1 - np.hypot(x / (.17 + .03 * np.sin(z * 60)), (z - 1.215) / .125), .08) * S(-t.n[:, 1], .0, .4) * (1 - must) * (1 - cheek) * (1 - ear)
    t.paint(WHITE, th)
    # the bright stripe down the back
    st = t.soft(.07 + .03 * S(z, .6, .9) - x, .012) * (a < 70) * (1 - S(s, Z(-.05, 1.12), Z(-.09, 1.2)))
    t.paint('#7fd0ff', st * .85).light(.25, st * S(g['y'], .5, 1), '#ffffff')


body = coat(sp, [(0, DEEP), (.35, '#2f86c8'), (.8, '#2a7ec4'), (1.3, DEEP)], [(0, '#cfe6f5'), (.3, WHITE), (.5, '#fbe3cb'), (.66, '#f2913f'), (.82, ORANGE), (1.0, '#f39a48')],
            curve([(0, 118), (.3, 100), (.6, 92), (.8, 96), (1.3, 100)]), size=.085,
            show=lambda s, a: .25 + .75 * S(s, .45, .75), after=coat_)
m.trunk([trunk, skull, nape, *brow], body, voxel=.02, tris=9000, blend=.09)

# ---- beak: a spear, black above, orange at the root below
prof = [(1, -.55), (.98, -.1), (.62, .55), (.16, 1), (-.16, 1), (-.62, .55), (-.98, -.1), (-1, -.55)]


def beak(t, v):
    t.light(.45, S(np.abs(t.x), .012, .0) * S(t.n[:, 2], .3, .8), '#9fc4e8')
    n = t.line([(-.50, 1.372), (-.44, 1.378)], .012, 'side')
    t.shade(.9, n, '#000000').raise_(-.004, n)


up = tube([(0, -.30, 1.358), (0, -.45, 1.352), (0, -.68, 1.335), (0, -.92, 1.312)], [(.072, .062), (.052, .05), (.032, .032), (.004, .004)], res=7, section=prof, sharp=180)
lo = tube([(0, -.30, 1.318), (0, -.45, 1.312), (0, -.66, 1.306), (0, -.88, 1.300)], [(.062, .04), (.046, .034), (.028, .022), (.004, .004)], 16, 7, sharp=180)
m.add(up.use('bone').surface('smooth').brush(horn_paint([(0, '#2b3f58'), (.3, '#1a2636'), (.6, '#2e4560')], after=beak)), 'head')
m.add(lo.use('bone').surface('smooth').brush(horn_paint([(0, ORANGE), (.28, '#d2601f'), (.42, '#2a3444'), (.6, '#1a2636')])), 'jaw')
m.eyes((.166, -.275, 1.385), .064, (.86, -.48, .12), eye_paint(('#5a2c12', '#8a4a1e'), (.86, -.48, .12), pupil=.36, wide=.62), flat=.66)

# ---- wings and tail
w = Quills(12, *plan(12, 6, .56, .22, .44, .72), thick=[(0, .045), (6, .035), (12, .016)], notch=[(0, .07), (6, .09), (9, .16), (12, .28)], camber=.10, arch=.02)


def dots(t, q, v, m_, T):                                                    # bright drops on the coverts
    b = tiles(q * .066, -m_, .05, 1.6)
    k = S(b['d'], .003, .01) * S(b['y'], .5, .7) * t.soft(.115 - m_, .004) * T
    t.paint('#8fd8ff', k).raise_(.003, k)


m.wings(w, 3, 6, quill_paint(w, [(0, DEEP), (.45, '#2a78ba'), (1, NAVY)], [(0, '#dcecf7'), (.35, '#c4dcee'), (1, '#7fb0d6')], tip=(NAVY, .8),
                             rows=[dict(end=.60, c=[(0, DEEP), (1, '#4aa3df')], u=[(0, '#eef6fb')]), dict(end=.36, per=2, c=[(0, DEEP), (1, '#3a92d4')], u=[(0, '#f7b27a')])],
                             sign=(3.6, 4.4, 0), over=dots, size=.05))
tl = Quills(5, [(0, -.05, 0), (5, .05, 0)], [(0, -13), (5, 13)], [(0, .30), (2.5, .36), (5, .30)], thick=.016, notch=.12, camber=.02, cols=6, rows=6)
g = tl.sheet().use('hair').surface('smooth').brush(quill_paint(tl, [(0, '#2a78ba'), (1, DEEP)], [(0, '#cfe2f0'), (1, '#7fb0d6')]))
m.add(g.rot(-42).move(0, .36, .51), 'tail1')
for q in m.parts[-1:]:
    q.w = ('own', ['hips', 'tail1', 'tail2'], np.stack([(1 - S(q.v[:, 1], .36, .42)), S(q.v[:, 1], .36, .42) * (1 - S(q.v[:, 1], .46, .58)), S(q.v[:, 1], .46, .58)]))

# ---- legs: tiny and coral red
m.add(tube([(.12, .05, .66), (.14, .11, .51), (.14, .135, .41)], [.14, .105, .05], 14, 5, sharp=180).use('hair').surface('smooth').brush(
    lambda t: t.paint(t.ramp(t.wz, [(.40, '#8fc4e6'), (.52, '#dcebf6'), (.66, WHITE)])).shade(.4, t.hollow, SKY)), 'leg1.L', mirror=True)
m.feet(toe=.17, r=.032, leg=(.042, .036), claw=.42, paint='#f2683a', dark='#8f2a18', scute=.045)

# ---- effects: a crown of water, rings, one soft arc of the dive
m.bone('fx_splash', (0, -3.0, .05), (0, -3.0, .5), 'root')
m.bone('fx_ring', (0, -3.0, .03), (0, -3.0, .4), 'root')
m.bone('fx_arc', (0, -.1, 1.2), (0, -.1, 1.6), 'hips')
m.add(drops(18, 4, .55, .05).move(0, -3.0, .05), 'fx_splash')
m.add(ripple(.6, .14, '#d6f0ff', .8).move(0, -3.0, .02) + ripple(.95, .1, SKY, .6).move(0, -3.0, .015), 'fx_ring')

# ---- clips
m.tuckway = (0, .10, .26)
m.act('idle', 90, {'head': {20: 0, 34: 7, 52: 7, 66: 0}, 'heady': {0: 0, 24: 0, 32: 16, 50: 16, 60: 0}, 'headr': {24: 0, 34: 7, 50: 7, 60: 0}, 'open': {60: 0, 68: .13, 78: 0}, 'tail': {0: 0, 62: 0, 68: -14, 74: 5, 82: 0}},
      loop=True, wave={'chest': (1.6, 2, 0), 'z': (.008, 2, .25), 'neck': (1.5, 2, .1)})
# off the ground with two beats, wings shut, and straight as a dart: the beak goes in at breast height; then it brakes and whirrs back
m.act('attack', 72, {
    'z': {5: -.12, 10: .40, 15: .74, 20: .66, 25: .38, 30: .14, 33: .14, 38: .62, 46: .80, 56: .28, 64: 0}, 'y': {5: .10, 10: .02, 15: -.10, 20: -.45, 25: -1.25, 30: -2.35, 33: -2.52, 38: -2.10, 46: -1.2, 56: -.3, 64: 0},
    'pitch': {5: 14, 10: -14, 15: 4, 20: 34, 25: 42, 30: 40, 33: 36, 38: -26, 46: -16, 56: -14, 64: 0}, 'roll': {18: 0, 24: 40, 30: 0}, 'neck': {5: 10, 12: 0, 20: -14, 30: -18, 33: -14, 40: 10, 60: 0}, 'head': {5: -14, 15: 8, 21: -22, 30: -24, 33: -20, 40: 14, 60: 0},
    'jaw': {22: 0, 27: 14, 30: 2, 36: 0}, 'tail': {10: 14, 18: 10, 24: -8, 32: -6, 38: 28, 54: 22, 62: 0}, 'fan': {10: 1.7, 21: 1, 33: 1, 38: 2.0, 58: 1.7, 64: 1},
    'open': {4: .1, 7: 1, 17: 1, 22: .22, 32: .22, 36: 1, 57: 1, 66: 0}, 'flap': {4: 0, 7: 62, 10: -34, 13: 54, 16: -20, 20: 14, 24: 0, 33: 4, 36: 60, 39: -34, 42: 50, 45: -30, 48: 46, 51: -28, 55: 44, 60: 22, 66: 0},
    'sweep': {17: 0, 22: 50, 33: 50, 37: -8, 46: 0}, 'twist': {33: 0, 38: 30, 48: 16, 58: 0}, 'air': {4: 0, 7: 1, 58: 1, 64: 0}, 'tuck': {6: 0, 11: 1, 48: 1, 60: 0}, 'toes': {8: 0, 14: 45, 52: 40, 62: 0}}, step=1,
    bones=fly('fx_splash', (29, 44), y={29: -.45, 44: -.9}, z={29: .62, 34: .80, 44: .4}, grow={29: .1, 34: .75, 39: .85, 44: 0}), hit=30)
m.act('defend', 64, {'hug': {4: 0, 13: 1, 46: 1, 58: 0}, 'z': {12: -.10, 20: -.11, 46: -.10, 58: 0}, 'y': {12: .04, 18: .14, 24: .08, 46: .06, 58: 0}, 'pitch': {12: 6, 18: -5, 24: 2, 46: 3, 58: 0},
                     'necky': {4: 0, 13: 30, 46: 30, 58: 0}, 'heady': {4: 0, 13: 52, 46: 52, 58: 0}, 'neck': {13: 6, 46: 6, 58: 0}, 'tail': {13: 12, 46: 12, 58: 0}, 'fan': {13: 1.5, 46: 1.5, 58: 1}}, guard=(13, 46))
# head first into the picture as if it were water: gone; then it shoots up out of it, stands, and shakes the drops off
m.act('summon', 64, {
    'z': {0: 3.1, 5: 2.6, 9: 1.7, 13: .45, 16: -.75, 18: -1.45, 21: -1.45, 24: -.75, 27: .25, 31: .95, 35: 1.05, 41: .38, 45: -.12, 50: .02, 64: 0}, 'y': {0: .35, 13: .10, 18: 0, 21: -.22, 28: -.18, 36: 0},
    'pitch': {0: 58, 5: 78, 13: 88, 18: 88, 19: -86, 25: -84, 30: -58, 35: -26, 42: -20, 46: 12, 52: 0}, 'neck': {0: -12, 13: -18, 19: -18, 25: -10, 34: -4, 42: 14, 48: 4, 56: 0}, 'head': {0: -16, 13: -24, 19: -24, 25: -18, 34: -6, 42: 12, 50: 0},
    'jaw': {25: 0, 30: 16, 35: 0}, 'open': {0: .5, 6: .14, 27: .10, 31: 1, 52: 1, 58: 0}, 'flap': {0: 30, 7: .1, 28: 10, 31: 66, 34: -30, 38: 52, 42: -16, 47: 34, 52: 24, 58: 0}, 'sweep': {0: 40, 7: 54, 28: 50, 32: -6, 46: 10, 60: 0}, 'twist': {28: 0, 33: 30, 46: 12, 57: 0},
    'fan': {0: 1, 27: .9, 33: 2.0, 50: 1.4, 60: 1}, 'tail': {0: -6, 30: -10, 38: 26, 48: 0}, 'air': {0: 1, 41: 1, 46: 0}, 'tuck': {0: 1, 34: 1, 42: 0}, 'toes': {0: 45, 34: 40, 41: -20, 47: 0},
    # the shake: it runs from the head into the body and out at the wings
    'headr': {47: 0, 49: 24, 51: -26, 53: 24, 55: -20, 57: 12, 60: 0}, 'neckr': {47: 0, 50: 12, 52: -14, 54: 12, 56: -10, 59: 0}, 'roll': {47: 0, 51: 9, 53: -10, 55: 9, 57: -7, 60: 0}, 'flap.L': {0: 30, 7: .1, 28: 10, 31: 66, 34: -30, 38: 52, 42: -16, 47: 30, 49: 44, 51: 12, 53: 40, 55: 16, 59: 0}, 'flap.R': {0: 30, 7: .1, 28: 10, 31: 66, 34: -30, 38: 52, 42: -16, 47: 30, 49: 12, 51: 44, 53: 14, 55: 36, 59: 0}},
    step=1, bones=together(fly('fx_splash', (13, 27), y={13: 3.0, 27: 3.0}, z={13: .05, 19: .45, 27: -.1}, grow={13: .2, 17: .9, 22: 1.05, 27: 0}), fly('fx_ring', (13, 48), y={13: 3.0, 48: 3.0}, z={13: 0, 48: 0}, grow={13: .2, 18: .8, 23: .75, 28: 1.0, 42: 1.35, 48: 0})))

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=NAVY, card=dict(clip='attack', frame=24, yaw=62, pitch=10, zoom=1.12), soft=1)
