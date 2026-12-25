"""Kondorath, Lord of the Thermals - the Andean condor of the Bird deck: two walls of feathers and a bare red head in a white ruff."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from bird import *
from bird import _Mirror

COMB, WINE = '#c8424a', '#7c1c30'
m = Bird('kondorath', 'Kondorath, Lord of the Thermals', deck='Bird', attribute='WIND', type='Winged Beast', level=8, atk=3000, defense=2300, range='ranged',
         accent=COMB, lore='It has not moved its wings since the last mountain rose. When it does, the valley below writes down the date.')

sp = Spine([(1.02, 1.10), (.72, 1.26), (.28, 1.55), (-.10, 1.98), (-.34, 2.36), (-.56, 2.64), (-.78, 2.80), (-1.04, 2.80)])
Z = lambda y, z: sp.near(y, z)
m.sink, m.headsize = .34, 1.42
m.rig(sp, [('hips', 0), ('chest', Z(.24, 1.6)), ('neck1', Z(-.28, 2.26)), ('neck2', Z(-.46, 2.52)), ('head', Z(-.66, 2.72))],
      tail=[(0, .95, 1.12), (0, 1.38, .92), (0, 1.85, .72)],
      wing=[(.26, .02, 2.12), (.90, .12, 2.12), (1.62, -.08, 2.12), (2.17, -.27, 2.12)],
      leg=[(.30, .22, 1.30), (.37, .42, .90), (.40, .10, .54)], jaw=[(0, -.98, 2.72), (0, -1.36, 2.70)])
m.fold.update(R1=(10, -40, 40), R2=(0, 0, 38), R3=64, scale=.6, loc=(0, .16, .04))
m.ready = {'open': 1, 'flap.L': 40, 'flap.R': 22, 'flap': 30, 'sweep': 16, 'twist': 50, 'cup': 64, 'pitch': 15, 'neck': 34, 'head': -30, 'z': -.04, 'fy.L': -.26, 'fy.R': .10,
           'necky': 6}                                                         # hunched, the wings a cloak around it, one higher than the other
m.lag = 2.8

# ---- body
trunk = tube([(0, 1.12, 1.05), (0, .86, 1.18), (0, .46, 1.42), (0, .08, 1.76), (0, -.18, 2.10), (0, -.32, 2.32)],
             [(.16, .12), (.38, .30), (.58, .53), (.66, .60), (.54, .48), (.33, .30)], 30, 6)
neck = tube([(0, -.26, 2.24), (0, -.44, 2.50), (0, -.62, 2.69), (0, -.74, 2.77)], [.24, .175, .15, .145], 22, 6)
skull = tube([(0, -.58, 2.74), (0, -.72, 2.80), (0, -.90, 2.81), (0, -1.06, 2.78)], [(.09, .09), (.155, .15), (.15, .14), (.10, .10)], 24, 6)
comb = tube([(0, -.68, 2.93), (0, -.82, 3.01), (0, -.98, 3.00), (0, -1.12, 2.93), (0, -1.20, 2.84)], [(.025, .03), (.045, .085), (.045, .10), (.04, .075), (.03, .03)], 16, 6)
brow = [tube([(q * .06, -1.05, 2.86), (q * .13, -.95, 2.895), (q * .15, -.80, 2.88)], [.02, .034, .016], 10, 5) for q in (1, -1)]
wattle = tube([(0, -1.02, 2.68), (0, -.92, 2.60), (0, -.76, 2.55), (0, -.60, 2.50)], [(.02, .03), (.032, .07), (.032, .075), (.03, .03)], 14, 6)


def coat_(t, s, a, g):
    y, z, x = t.wy, t.wz, np.abs(t.wx)
    bare = S(s, Z(-.30, 2.30), Z(-.34, 2.36)).astype(np.float32)
    t.paint(t.ramp(s, [(Z(-.34, 2.36), '#f0a48e'), (Z(-.56, 2.64), '#d8685e'), (Z(-.78, 2.80), COMB), (sp.long, '#a82c3e')]), bare)
    # folds of the bare neck: soft rings that wander, and wrinkles behind the eye
    k = np.abs(((s + .022 * np.cos(np.radians(a) * 3) + t.noise(.2, 3, 1) * .012) / .062) % 1 - .5) * 2
    fold = S(k, .62, .95) * bare * (1 - S(s, Z(-.62, 2.70), Z(-.74, 2.78)))
    t.shade(.55, fold, WINE).raise_(-.010, fold).light(.22, (1 - S(k, 0, .4)) * bare * S(t.n[:, 2], -.2, .7), '#ffe0c8')
    up = t.soft(z - 2.905 - .02 * (np.abs(y + .95) > .2), .012) * bare * S(.09 - x, 0, .03)
    t.paint(t.ramp(z, [(2.88, WINE), (3.05, '#e8606a')]), up)
    c, rim, tone = t.cells(.05, 6)
    t.shade(.35, (1 - S(rim, .03, .16)) * np.maximum(up, bare * S(-y, 1.0, 1.1) * .4), WINE).raise_(.005, S(rim, .03, .3) * up)
    dark = t.shape([(-1.10, 2.86), (-.94, 2.885), (-.80, 2.87), (-.68, 2.80), (-.80, 2.765), (-.96, 2.77), (-1.10, 2.79)], 'side', soft=.012) * bare
    t.shade(.65, dark, '#3a1030')


body = coat(sp, [(0, '#0c2038'), (.6, NAVY), (1.2, '#1d5288'), (1.7, '#17467a')], [(0, '#0c2038'), (.6, '#123256'), (1.2, NAVY), (1.6, '#1d5288')], 105, size=.15,
            show=lambda s, a: .35 + .65 * S(s, .7, 1.2), after=coat_)
m.trunk([trunk, neck, skull, comb, wattle, *brow], body, voxel=.025, tris=16000, blend=.16, smooth=5)

# ---- the ruff: a thick soft wreath of down, open at the throat
R = []
for a in np.linspace(26, 334, 26):
    q = math.radians(a)                                                        # 0 = throat
    R.append((math.sin(q) * .41, -.25 - math.cos(q) * .27, 2.33 - math.cos(q) * .20))
thick = [(.125 + .095 * math.sin(math.radians(a) / 2)) * (1 if 20 < a < 340 else .75) * (1.13 if i % 2 else .87) for i, a in enumerate( np.linspace(12, 348, 26))]
ruff = tube(R, thick, 20, 4, sharp=180)


def down(t):
    u, v = t.around(), t.z                                                     # v runs along the wreath, u round it
    lock = np.abs(((v + .03 * np.sin(u * 21) + .5 * u * .25) / .075) % 1 - .5) * 2
    t.paint(t.ramp(t.wz, [(1.95, '#bcdcf2'), (2.2, WHITE), (2.6, '#ffffff')])).shade(.5, t.hollow, SKY)
    t.shade(.34, S(lock, .55, 1), SKY).raise_(.010, 1 - lock * lock)
    fine = np.abs((u / .034 + v * 6) % 1 - .5) * 2
    t.shade(.12, S(fine, .5, 1), SKY)


g = ruff.use('hair').surface('smooth').brush(down)
m.add(g, bones=['chest', 'neck1'], power=2)

# ---- beak: long, ivory, with a heavy hook
sec = [(math.cos(a) * (1 if math.sin(a) < 0 else 1 - .22 * math.sin(a)), math.sin(a)) for a in np.linspace(0, 2 * np.pi, 18, endpoint=False)]
up = tube([(0, -.98, 2.775), (0, -1.14, 2.785), (0, -1.30, 2.765), (0, -1.42, 2.69), (0, -1.44, 2.575)], [(.105, .085), (.082, .068), (.078, .07), (.045, .052), (.004, .004)], res=7, section=sec, sharp=180)
lo = tube([(0, -.96, 2.705), (0, -1.14, 2.70), (0, -1.33, 2.685)], [(.085, .045), (.062, .036), (.008, .008)], 16, 6, sharp=180)


def nostril(t, v):
    n = t.shape([(-1.10, 2.80), (-1.17, 2.80), (-1.19, 2.78), (-1.11, 2.775)], 'side', soft=.004)
    t.shade(.95, n, '#180810').raise_(-.006, n)
    t.shade(.5, t.line([(-1.215, 2.86), (-1.225, 2.78), (-1.205, 2.70)], .012, 'side'), '#5a3a28')


m.add(up.use('bone').surface('smooth').brush(horn_paint([(0, WINE), (.14, '#4a2634'), (.22, '#5c4038'), (.27, '#f3e2bc'), (.42, '#fff2d2'), (.6, '#dcb878')], after=nostril)), 'head')
m.add(lo.use('bone').surface('smooth').brush(horn_paint([(0, WINE), (.16, '#8a5a44'), (.3, '#f0dcb0')])), 'jaw')
ax = (.88, -.46, .08)
m.eyes((.122, -.945, 2.835), .050, ax, eye_paint(('#d8a24a', '#7a3c1c'), ax, pupil=.36, wide=.64), flat=.7)

# ---- wings: white mirrors on the arm, seven fingers
N, A = 18, 10
b_, a_, l_ = plan(N, A, 1.36, .55, .86, 1.62, last=80, wrist=14, mid=46, end=.86)
w = Quills(N, b_, a_, l_, thick=[(0, .10), (A, .075), (N, .03)], notch=[(0, .05), (A, .07), (N, .06)], camber=.10, arch=.05, cols=5,
           keep=[(0, 1), (10.4, 1), (11.6, .72), (13, .60), (N, .55)])


def thunder(t, q, v, m_, T):
    """The thunderstorm on the hand of the wing: one tall heap of cloud over the coverts, and a single bolt that runs out into the quills."""
    with _Mirror(t):
        x, y = t.w[:, 0], t.w[:, 1]
        up = T * S(v, .02, .05)
        bolt = t.line([(1.64, .22), (1.86, .44), (1.80, .50), (2.12, .74), (2.05, .82), (2.42, 1.16)], .058, 'top', res=1, soft=.006, taper=.75)
        fork = t.line([(2.08, .80), (2.02, 1.02), (2.12, 1.24)], .034, 'top', res=1, soft=.006, taper=.8)
        near = t.line([(1.64, .22), (1.86, .44), (1.80, .50), (2.12, .74), (2.05, .82), (2.42, 1.16)], .30, 'top', res=1, soft=.14)
        t.light(.28, near * up, '#6cc0ef').paint('#ffe9a0', np.maximum(bolt, fork) * up).raise_(.004, bolt * up)
        c, lit = cloud(t, x, y, [(1.34, .20, .17), (1.90, .16, .15), (1.52, .10, .19), (1.72, .12, .20), (1.60, .25, .16), (1.80, .27, .13), (1.44, .30, .12)], .010)
        t.paint(t.ramp(lit, [(0, '#1c3f68'), (.45, '#5b93c2'), (.8, '#cfe4f3'), (1, WHITE)]), c * up).raise_(.006, c * up)


def mirror(t, q, v, m_, T):                                                    # the white field of the arm quills, each with a dark tip
    k = (1 - S(q, 8.8, 9.6)) * T * (1 - S(v, .74, .80))
    t.paint(t.ramp(v, [(.3, '#cfe6f5'), (.6, WHITE)]), k * S(np.abs(q % 1 - .5), .5, .40))


paint = quill_paint(w, [(0, '#0c2038'), (.45, NAVY), (.8, '#123a66'), (1, '#0a1a30')], [(0, '#a9cbe4'), (.3, '#5a8fbc'), (.65, '#1f4f80'), (1, '#0c2038')], tip=('#0e2648', .8), bars=mirror,
                    rows=[dict(end=[(0, .56), (A, .47), (N, .30)], c=[(0, NAVY), (1, '#2a78ba')], u=[(0, '#dcecf7')]),
                          dict(end=[(0, .36), (A, .30), (N, .20)], per=1.5, c=[(0, '#0c2038'), (.6, NAVY), (1, '#1f6fb2')], u=[(0, '#8fb8d8')])],
                    sign=(5.0, 6.0, 0), size=.11, barbs=1.1, over=thunder)
m.wings(w, 5, A, paint, fingers=[(i, dict(wide=.235, start=.34, lift=.012 * (i - 11), slim=.52)) for i in range(11, N)])

# ---- tail
tl = Quills(9, [(0, -.24, 0), (9, .24, 0)], [(0, -20), (9, 20)], [(0, .82), (4.5, .98), (9, .82)], thick=.035, notch=.07, camber=.06, cols=6, rows=9)
g = tl.sheet().use('hair').surface('smooth').brush(quill_paint(tl, [(0, NAVY), (.5, '#17467a'), (1, '#0a1a30')], [(0, '#5a8fbc'), (1, '#12365f')],
                                                               rows=[dict(end=.42, c=[(0, '#0c2038'), (1, '#1f6fb2')]), dict(end=.24, c=[(0, NAVY), (1, DEEP)])], size=.11))
g.rot(-24).move(0, .90, 1.17)
y = g.v[:, 1]
g.w = ('own', ['hips', 'tail1', 'tail2'], np.stack([1 - S(y, .94, 1.12), S(y, .94, 1.12) * (1 - S(y, 1.2, 1.55)), S(y, 1.2, 1.55)]))
m.add(g)

# ---- legs
thigh = tube([(.27, .08, 1.56), (.33, .22, 1.28), (.365, .37, 1.02), (.37, .42, .86)], [(.33, .36), (.31, .33), (.21, .22), (.12, .12)], 22, 7, sharp=180)


def breeches(t):
    g_ = tiles(t.around(), t.z, .14, 1.6)
    t.paint(t.ramp(t.wz, [(.75, '#0c2038'), (1.0, '#123256'), (1.5, NAVY)])).shade(.4, t.hollow, NAVY)
    t.shade(.5, 1 - S(np.where(g_['on'], 1, -g_['d']), 0, .022), INK).light(.2, S(g_['y'], .6, 1), '#a5d8f8').raise_(.006, g_['y'])


m.add(thigh.use('hair').surface('smooth').brush(breeches), bones=['hips', 'leg1.L'], power=3, mirror=True)
m.feet(toe=.50, r=.105, leg=(.112, .104), claw=.42, paint='#c9d6e2', dark='#3c5670', scute=.10, horn='#182130')

# ---- effects: three crescents of air that roll out over the ground, a ring of dust
for i, (r, c, al) in enumerate(((1.35, WHITE, .75), (1.75, SKY, .7), (2.15, '#a5d8f8', .5))):
    b = m.bone(f'fx_gust{i}', (0, -1.6, 1.15), (0, -1.6, 1.6), 'root')
    c_ = gust(r * .80, r, 18, 162, c, al, 36)
    k = gust(r * .80, r, 162, 18, c, al, 36)
    m.add(c_.rot(-62).move(0, -1.6, 1.15 - r * .30), b)
for sd, sg in (('.L', 1), ('.R', -1)):
    b = m.bone('fx_tip' + sd, (sg * 3.0, .7, 2.05), (sg * 3.0, .7, 2.5), 'wing3' + sd)
    m.add((gust(.40, .52, 200, 330, '#a5d8f8', .8) + gust(.62, .72, 215, 315, WHITE, .55)).rot(-90).move(sg * 3.0, .7, 2.05), b)
m.bone('fx_ring', (0, 0, .03), (0, 0, .5), 'root')
m.add(ripple(1.7, .25, WHITE, .6) + ripple(2.3, .2, SKY, .5), 'fx_ring')

m.tuckway = (0, .5, .30)
m.settle = True
gusts = [fly(f'fx_gust{i}', (31 + i * 3, 56 + i * 3), y={31 + i * 3: 0, 56 + i * 3: -5.2 + i * .5}, grow={31 + i * 3: .3, 40 + i * 3: 1, 50 + i * 3: 1.25, 56 + i * 3: 0}) for i in range(3)]
m.act('idle', 110, {'heady': {20: 0, 32: 22, 52: 22, 66: -12, 84: -12, 98: 0}, 'necky': {20: 0, 34: 12, 54: 12, 68: -8, 84: -8, 100: 0}, 'head': {38: 0, 46: 6, 56: 0}},
      loop=True, wave={'chest': (1.6, 2, 0), 'neck': (2, 1, .1), 'z': (.018, 2, .25), 'flap': (4, 1, 0), 'cup': (4, 1, .2), 'sweep': (2, 2, .1), 'tail': (2.5, 1, .3)})
m.act('attack', 84, {
    'z': {12: -.22, 22: .16, 27: .20, 34: -.20, 44: -.10, 60: 0}, 'y': {12: .16, 24: .22, 34: -.30, 46: -.22, 64: 0}, 'pitch': {12: 12, 24: -26, 28: -27, 35: 18, 46: 10, 64: 0},
    'neck': {12: 16, 24: -8, 35: 6, 46: 0, 64: 0}, 'head': {12: 0, 24: 18, 35: -10, 48: -6, 64: 0}, 'jaw': {14: 0, 24: 14, 34: 22, 46: 6, 56: 0},
    'flap': {12: -16, 24: 66, 28: 68, 35: -30, 42: -34, 54: 14, 68: None}, 'sweep': {12: 26, 24: 10, 34: -34, 42: -36, 54: 10, 68: None}, 'twist': {12: 10, 24: 34, 33: 66, 42: 60, 56: 30, 68: None}, 'cup': {12: 34, 24: -6, 33: 6, 42: 34, 56: 24, 68: None},
    'fan': {12: 1, 24: 1.7, 42: 1.7, 62: 1}, 'tail': {12: -6, 24: 22, 35: -14, 46: 0, 62: 0}},
    fx=[dict(bone='fx_tip.L', start=22, peak=33, hold=38, end=50), dict(bone='fx_tip.R', start=22, peak=33, hold=38, end=50)], bones=together(*gusts), hit=44)
m.act('defend', 72, {'hug': {4: 0, 15: 1, 52: 1, 66: 0}, 'z': {14: -.24, 21: -.30, 52: -.24, 66: 0}, 'y': {14: .06, 20: .24, 28: .12, 52: .10, 66: 0}, 'pitch': {14: 8, 20: -4, 28: 5, 52: 5, 66: 0},
                     'neck': {15: 14, 52: 14, 66: 0}, 'head': {15: -6, 52: -6, 66: 0}, 'tail': {15: 10, 52: 10, 66: 0}, 'fan': {15: 1.5, 52: 1.5, 66: 1}}, guard=(15, 52))
m.act('summon', 66, {
    'z': {0: 2.3, 14: 1.3, 26: .4, 34: -.30, 46: .05, 58: 0}, 'y': {0: 2.0, 14: .9, 28: .08, 34: 0}, 'pitch': {0: 16, 12: -12, 26: -26, 35: 12, 48: -4, 60: 0}, 'neck': {0: 0, 24: 18, 36: 12, 48: -14, 62: 0},
    'head': {24: 14, 36: 0, 48: 8, 62: 0}, 'jaw': {40: 0, 48: 24, 56: 0}, 'open': {0: 1}, 'flap': {0: 30, 9: -26, 18: 54, 26: -16, 34: 46, 46: 56, 62: None}, 'sweep': {0: 6, 26: -10, 44: 0, 62: None},
    'twist': {0: 0, 14: 18, 26: 40, 44: 34, 62: None}, 'cup': {0: 4, 44: -4, 62: None}, 'fan': {0: 1.5, 26: 2, 46: 1.5, 60: 1}, 'tail': {0: 6, 24: 28, 40: -8, 56: 0},
    'air': {0: 1, 23: 1, 31: 0}, 'tuck': {0: .9, 14: .6, 28: 0}, 'toes': {0: 40, 20: -25, 34: 0}}, fx=[dict(bone='fx_ring', start=32, peak=44, hold=46, end=60, scale=1.25)])

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=NAVY, ao_dist=.8, card=dict(clip='idle', frame=0, yaw=20, pitch=-12, zoom=1.05), soft=1)
