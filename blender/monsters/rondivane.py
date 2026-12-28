"""Rondivane, Fork of the Wind - the barn swallow of the Bird deck: two sickles and a fork."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from bird import *
from bird import _Mirror

RUSSET, BRICK = '#c8482c', '#7e2214'
m = Bird('rondivane', 'Rondivane, Fork of the Wind', deck='Bird', attribute='WIND', type='Winged Beast', level=4, atk=1700, defense=1200, range='melee', reach=3.4,
         accent=RUSSET, lore='It left in autumn with the last warm day under its wing, and has been bringing it back ever since. Whoever stands in the way feels only a draught.')

# low and level, like a bird that has touched down for a moment
sp = Spine([(.62, .62), (.40, .70), (.12, .82), (-.14, .95), (-.30, 1.08), (-.42, 1.17), (-.60, 1.18)])
Z = lambda y, z: sp.near(y, z)
m.sink = .16
m.rig(sp, [('hips', 0), ('chest', Z(.14, .81)), ('neck1', Z(-.20, 1.0)), ('head', Z(-.32, 1.10))],
      tail=[(0, .58, .63), (0, .95, .58), (0, 1.6, .56)],
      wing=[(.13, -.08, 1.06), (.36, -.03, 1.06), (.62, -.12, 1.06), (.86, -.21, 1.06)],
      leg=[(.11, .06, .66), (.12, .14, .42), (.13, .00, .21)], jaw=[(0, -.56, 1.145), (0, -.74, 1.14)])
m.fold.update(R1=(9, -14, 38), R2=(0, 0, 30), R3=66, scale=.6, loc=(0, .08, .02))
m.settle, m.fine = True, False
m.ready = {'open': 1, 'flap.L': 34, 'flap.R': 16, 'flap': 25, 'sweep': 30, 'twist': 14, 'cup': 20, 'pitch': 8, 'neck': -6, 'yaw': 8, 'roll': -7, 'heady': -8, 'z': -.05, 'fy.L': -.10, 'fy.R': .10}                    # wings swept back, ready to be gone
m.lag = 1.8

trunk = tube([(0, .70, .60), (0, .48, .67), (0, .20, .78), (0, -.06, .91), (0, -.24, 1.03), (0, -.36, 1.12)],
             [(.05, .04), (.13, .11), (.215, .19), (.225, .205), (.185, .175), (.165, .155)], 26, 6)
skull = tube([(0, -.22, 1.13), (0, -.33, 1.17), (0, -.46, 1.185), (0, -.60, 1.165), (0, -.67, 1.15)], [(.09, .09), (.17, .155), (.178, .155), (.115, .095), (.05, .04)], 24, 6)
brow = [tube([(q * .06, -.64, 1.215), (q * .13, -.55, 1.262), (q * .155, -.42, 1.27)], [.014, .026, .014], 10, 5) for q in (1, -1)]


def coat_(t, s, a, g):
    y, z, x = t.wy, t.wz, np.abs(t.wx)
    head = S(s, Z(-.26, 1.05), Z(-.31, 1.10)).astype(np.float32)
    front = S(s, Z(-.10, .93), Z(-.16, .97))
    # steel-blue collar under a red throat
    collar = front * (1 - S(s, Z(-.27, 1.05), Z(-.30, 1.09))) * S(a, 70, 96)
    t.paint(NAVY, collar).light(.3, collar * S(g['y'], .6, 1), '#6cc0ef')
    red = t.shape([(-.72, 1.165), (-.60, 1.155), (-.52, 1.135), (-.42, 1.11), (-.33, 1.05), (-.30, .98), (-.42, .96), (-.72, 1.08)], 'side', soft=.006)
    red = np.maximum(red * head, S(-t.n[:, 1] - .3 * t.n[:, 2], .3, .6) * head * t.soft(1.125 - z, .008)) * (1 - collar)
    t.paint(t.ramp(z, [(1.0, BRICK), (1.1, RUSSET), (1.16, '#e0683c')]), red)
    t.shade(.3, red * (1 - S(np.where(g['on'], 1, -g['d']), 0, .012)), BRICK)
    brow_ = t.soft(z - 1.222 + .35 * (y + .62), .006) * S(-y, .575, .60) * head
    t.paint(RUSSET, brow_)
    lore = t.shape([(-.70, 1.178), (-.60, 1.198), (-.50, 1.222), (-.38, 1.21), (-.40, 1.165), (-.52, 1.155), (-.70, 1.160)], 'side', soft=.006) * head
    t.paint(INK, lore)
    gl = S(t.n[:, 2], .55, .95) * (a < 70)
    t.light(.35, gl * (.3 + .7 * S(g['y'], .5, 1)), '#8fd8ff')                # the steel shine of the back


body = coat(sp, [(0, DEEP), (.5, '#2f86c8'), (1.0, DEEP), (1.5, '#1c5fa0')], [(0, '#d6e9f6'), (.4, WHITE), (.8, WHITE), (1.4, '#fbe3cb')], curve([(0, 100), (.6, 102), (1.0, 98), (1.6, 100)]), size=.075,
            show=lambda s, a: .2 + .8 * S(s, .35, .65), after=coat_)
m.trunk([trunk, skull, *brow], body, voxel=.018, tris=6500, blend=.08)

# ---- beak: small, flat, wide at the gape
up = tube([(0, -.60, 1.158), (0, -.70, 1.157), (0, -.80, 1.142), (0, -.835, 1.118)], [(.072, .036), (.050, .030), (.018, .018), (.003, .003)], 16, 6, sharp=180)
lo = tube([(0, -.60, 1.130), (0, -.70, 1.129), (0, -.79, 1.124)], [(.066, .022), (.044, .018), (.005, .005)], 14, 6, sharp=180)
m.add(up.use('bone').surface('smooth').brush(horn_paint([(0, '#22364e'), (.24, '#16222f')])), 'head')
m.add(lo.use('bone').surface('smooth').brush(horn_paint([(0, '#e8b45a'), (.06, '#4a4a4a'), (.2, '#16222f')])), 'jaw')
ax = (.88, -.47, .06)
m.eyes((.140, -.528, 1.197), .045, ax, eye_paint(('#4a2a18', '#7a4424'), ax, pupil=.42, wide=.64), flat=.7)

def wind(t, q, v, m_, T):
    """Three driven clouds that stream along the hand of the wing, each a round head with a long tail of wind."""
    up = T * S(v, .02, .06)
    for q0, v0, r in ((7.2, .56, .070), (9.6, .44, .058), (11.6, .66, .046)):
        mq = t.w[:, 0] * 0 + 1
        dx, dy = (q - q0) * .075, (v - v0) * .85
        head = t.soft(r - np.hypot(dx, dy), .006)
        tail = t.soft(r * .62 * np.clip(1 - (dy + .0) / .42, 0, 1) - np.abs(dx - .35 * r + .12 * np.sin(dy * 9) * r * 4), .008) * (dy > 0)
        ring = t.soft(r * .20 - np.abs(np.hypot(dx - r * .18, dy + r * .1) - r * .45), .004)
        t.paint('#dff1fc', tail * up * .85).paint(WHITE, head * up).paint('#5fb0e4', ring * head * up)


# ---- wings: long narrow sickles; the hand is longer than the arm
N, A = 14, 5
b_, a_, l_ = plan(N, A, .50, .24, .36, 1.12, last=76, wrist=20, mid=52, end=1.0)
l_ = [(0, .30), (3, .33), (5, .37), (8, .62), (11, .92), (13, 1.10), (14, 1.10)]
w = Quills(N, b_, a_, l_, thick=[(0, .04), (A, .032), (N, .014)], notch=[(0, .08), (A, .10), (10, .12), (N, .10)], camber=.08, arch=.02, cols=5, rows=9)
m.wings(w, 2.5, A, quill_paint(w, [(0, NAVY), (.5, '#1f62a2'), (1, '#10305a')], [(0, '#fbe9da'), (.3, '#dcecf7'), (.7, '#7fb0d6'), (1, '#3a6f9e')], tip=('#0e2a4e', .75),
                               rows=[dict(end=[(0, .62), (5, .55), (N, .28)], c=[(0, DEEP), (1, SKY)], u=[(0, WHITE)]), dict(end=[(0, .36), (5, .32), (N, .16)], per=1.5, c=[(0, NAVY), (1, '#3a92d4')], u=[(0, '#fbe3cb')])],
                               sign=(3.0, 4.0, 0), size=.05, over=wind))

# ---- tail: the fork. Outer quills run out into streamers; each quill but the middle pair carries a white window
F = 10
tl = Quills(F, [(0, -.075, 0), (F, .075, 0)], [(0, -21), (3, -9), (5, 0), (7, 9), (F, 21)],
            [(0, 1.34), (.75, 1.26), (1.3, .70), (2.2, .50), (4, .40), (5, .38), (6, .40), (7.8, .50), (8.7, .70), (9.25, 1.26), (F, 1.34)], thick=.012, notch=[(0, .04), (2, .12), (8, .12), (F, .04)], camber=.03, cols=6, rows=9)


def windows(t, q, v, m_, T):
    c = np.abs(q - F / 2)
    end = np.where(c > 4, .52, .80 * tl.len(q))
    d = .045 - np.hypot((m_ - end * .80) * .8, ((q % 1) - .5) * tl.width(q, v) * 1.3)
    t.paint(WHITE, t.soft(d, .003) * (c > 1))


g = tl.sheet().use('hair').surface('smooth').brush(quill_paint(tl, [(0, '#2a78ba'), (.4, DEEP), (1, '#10305a')], [(0, '#cfe2f0'), (.5, '#6fa0c8'), (1, '#24507c')], bars=windows, size=.05))
g.rot(-6).move(0, .56, .635)
y = g.v[:, 1]
g.w = ('own', ['hips', 'tail1', 'tail2'], np.stack([1 - S(y, .56, .66), S(y, .56, .66) * (1 - S(y, .85, 1.25)), S(y, .85, 1.25)]))
m.add(g)

# ---- legs: short, dark, in white down
m.add(tube([(.095, .04, .72), (.115, .11, .54), (.12, .14, .42)], [.105, .075, .036], 14, 5, sharp=180).use('hair').surface('smooth').brush(
    lambda t: t.paint(t.ramp(t.wz, [(.42, '#8fc4e6'), (.52, '#e4f0f9'), (.7, WHITE)])).shade(.4, t.hollow, SKY)), 'leg1.L', mirror=True)
m.feet(toe=.15, r=.026, leg=(.032, .028), claw=.5, paint='#6f8aa6', dark='#1f3550', scute=.045)

# ---- effects: two soft sickles of air cross at the hit
m.bone('fx_cut1', (0, 0, .85), (0, 0, 1.3), 'root')
k = np.linspace(0, 1, 16)
v = np.concatenate([np.stack([0 * k, 1.9 * k, z + 0 * k], 1) for z in (-.035, 0, .035)]); c = np.concatenate([np.column_stack([np.tile(rgb(WHITE), (16, 1)), al * np.sin(math.pi * np.clip(k * .96 + .04, 0, 1)) ** .7]) for al in (.0, .95, .0)])
line = Geo(v, [(i + 16 * j, i + 1 + 16 * j, i + 17 + 16 * j, i + 16 + 16 * j) for j in range(2) for i in range(15)], c, mat='fx')
m.add((line + line.copy().rot(0, 90, 0)).move(0, 0, .85), 'fx_cut1')        # a thin line of air behind the tip of the wing

m.tuckway = (0, .16, .20)
m.act('idle', 80, {'heady': {14: 0, 20: 26, 34: 26, 40: -14, 54: -14, 62: 0}, 'headr': {40: 0, 46: 10, 54: 10, 62: 0}, 'flap.L': {58: None, 64: 46, 70: 26, 76: None}, 'flap.R': {58: None, 64: 28, 70: 10, 76: None}},
      loop=True, wave={'chest': (1.5, 2, 0), 'z': (.008, 2, .25), 'neck': (1.5, 2, .1), 'cup': (3, 1, 0), 'tail': (3, 2, .2), 'sweep': (2, 1, .3)})
# up, down to his height, then flat and fast, and in one whole roll through him: the open wings are the blade and cut from above and from below, and it flies on and climbs
m.act('attack', 72, {
    'z': {4: -.08, 10: 1.0, 15: 1.02, 20: .42, 25: .22, 29: .24, 33: .55, 38: 1.25, 45: 1.55, 54: .85, 62: .10, 67: 0}, 'y': {4: .08, 10: .10, 15: -.05, 20: -.60, 25: -1.45, 29: -2.20, 33: -2.95, 38: -3.45, 45: -2.7, 54: -1.1, 64: 0},
    'x': {30: 0, 38: .55, 46: .95, 56: .35, 65: 0}, 'pitch': {4: 10, 9: -24, 14: 6, 19: 30, 24: 6, 29: 0, 34: -18, 40: -16, 48: 0, 58: -18, 66: 0}, 'roll': {12: 0, 17: -24, 21: -34, 24: -10, 26: 26, 28: 72, 29: 96, 31: 146, 33: 200, 36: 272, 39: 322, 43: 350, 48: 360, 72: 360},
    'yaw': {29: 0, 36: 22, 44: 34, 54: 12, 62: 0}, 'neck': {9: 8, 20: -12, 29: -8, 40: 4, 60: 0}, 'headr': {20: 0, 25: -40, 31: -40, 40: -12, 50: 0}, 'jaw': {24: 0, 28: 14, 34: 0},
    'flap': {4: 42, 8: -34, 12: 50, 16: 10, 20: 4, 30: 2, 36: 34, 41: -26, 46: 40, 51: -20, 57: 48, 66: None}, 'flap.L': {4: 42, 8: -34, 12: 50, 16: 10, 20: 4, 30: 2, 36: 34, 41: -26, 46: 40, 51: -20, 57: 48, 66: None},
    'sweep': {8: 6, 16: 20, 22: 4, 30: 0, 36: 8, 54: 0, 66: None}, 'sweep.L': {8: 6, 16: 20, 22: 4, 30: 0, 37: 8, 54: 0, 66: None}, 'cup': {10: 0, 60: 4, 68: None}, 'twist': {10: 4, 29: 0, 46: 8, 58: 30, 68: None},
    'fan': {10: 1.5, 20: .8, 30: .8, 38: 1.8, 56: 2, 66: 1}, 'tail': {10: 14, 20: -4, 38: 16, 56: 26, 66: 0}, 'taily': {22: 0, 30: -10, 38: 14, 50: 0},
    'air': {4: 0, 7: 1, 60: 1, 66: 0}, 'tuck': {6: 0, 12: 1, 50: 1, 63: 0}, 'toes': {8: 0, 14: 45, 54: 40, 63: 0}}, step=1,
    bones=fly('fx_cut1', (20, 40), y={20: -.3, 25: -1.10, 29: -1.85, 33: -2.55, 40: -3.0}, z={20: .60, 25: .84, 29: .92, 33: 1.15, 40: 1.6}, x={20: -.40, 25: -.10, 30: -.05, 40: 0}, grow={0: 0, 72: 0}), hit=29)
m.act('defend', 63, {'hug': {4: 0, 13: 1, 46: 1, 58: 0}, 'z': {12: -.07, 20: -.09, 46: -.07, 58: 0}, 'y': {12: .04, 18: .16, 24: .08, 46: .06, 58: 0}, 'pitch': {12: -14, 18: -22, 24: -15, 46: -15, 58: 0},
                     'neck': {13: 14, 46: 14, 58: 0}, 'head': {13: 6, 46: 6, 58: 0}, 'tail': {13: -8, 46: -8, 58: 0}, 'fan': {13: 1.8, 46: 1.8, 58: 1}}, guard=(13, 46))
# over the card, one tight loop on stiff wings, head over tail, and out of its lowest point it brakes and sits
RAD, LOW, F0, F1 = .62, .62, 5, 33
loop_ = {f: 360 * u + 14 * math.sin(2 * math.pi * u) for f in range(F0, F1 + 1) for u in [(f - F0) / (F1 - F0)]}      # faster at the bottom; an even turn would lose its keys when the file is packed, and go the short way round
m.act('summon', 62, {
    'y': {0: .95, **{f: -RAD * math.sin(math.radians(a)) + .06 for f, a in loop_.items()}, 37: -.16, 43: 0, 50: None}, 'z': {0: .74, **{f: LOW + RAD * (1 - math.cos(math.radians(a))) for f, a in loop_.items()}, 37: .52, 42: .16, 46: -.16, 54: None},
    'pitch': {0: 364, **{f: 360 - a for f, a in loop_.items()}, 37: -34, 42: -32, 47: 20, 56: None}, 'yaw': {0: .001, 40: .001, 54: None}, 'roll': {0: .001, 40: .001, 54: None}, 'neck': {0: -8, 6: 10, 28: 10, 38: 18, 47: 4, 57: None}, 'head': {0: -4, 6: 14, 28: 14, 38: 16, 48: 0}, 'heady': {0: .001, 44: .001, 56: None},
    'jaw': {12: 0, 18: 14, 26: 0}, **{'flap' + sd: {0: -10, 5: 34, 12: 4, 28: 8, 34: 26, 38: 58, 42: -22, 46: 44, 56: None} for sd in ('', '.L', '.R')}, 'sweep': {0: 26, 8: 4, 28: 4, 36: -10, 46: 8, 57: None}, 'twist': {0: .1, 30: .1, 38: 40, 46: 20, 57: None}, 'cup': {0: .1, 44: .1, 57: None},
    'fan': {0: .8, 8: 1.3, 28: 1.3, 38: 2.2, 48: 1.5, 58: 1}, 'tail': {0: 0, 8: -16, 28: -16, 38: 32, 48: -6, 56: 0}, 'air': {0: 1, 41: 1, 46: 0}, 'tuck': {0: 1, 32: 1, 42: 0}, 'toes': {0: 40, 32: 40, 41: -20, 47: 0}, 'fy.L': {0: .001, 40: .001, 48: None}, 'fy.R': {0: .001, 40: .001, 48: None}}, step=1)

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=NAVY, card=dict(clip='summon', frame=25, yaw=32, pitch=6, zoom=1.1), soft=1)
