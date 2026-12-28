"""Kondorath, Lord of the Thermals - the Andean condor of the Bird deck: out of the dive, talons first, in the armour of the storm."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from bird import *
from bird import _Mirror

COMB, WINE = '#c8424a', '#7c1c30'
m = Bird('kondorath', 'Kondorath, Lord of the Thermals', deck='Bird', attribute='WIND', type='Winged Beast', level=8, atk=3000, defense=2300, range='melee', reach=3.9,
         accent=COMB, lore='It has not moved its wings since the last mountain rose. When it does, the valley below writes down the date.')

sp = Spine([(1.02, 1.10), (.72, 1.26), (.28, 1.55), (-.10, 1.98), (-.34, 2.36), (-.56, 2.64), (-.78, 2.80), (-1.04, 2.80)])
Z = lambda y, z: sp.near(y, z)
m.sink, m.headsize, m.fine = .14, 1.42, False
m.rig(sp, [('hips', 0), ('chest', Z(.24, 1.6)), ('neck1', Z(-.28, 2.26)), ('neck2', Z(-.46, 2.52)), ('head', Z(-.66, 2.72))],
      tail=[(0, .95, 1.12), (0, 1.38, .92), (0, 1.85, .72)],
      wing=[(.26, .02, 2.12), (.90, .12, 2.12), (1.62, -.08, 2.12), (2.17, -.27, 2.12)],
      leg=[(.30, .22, 1.30), (.37, .44, .80), (.40, .12, .34)], jaw=[(0, -.98, 2.72), (0, -1.36, 2.70)])
m.fold.update(R1=(10, -40, 40), R2=(0, 0, 38), R3=64, scale=.6, loc=(0, .16, .04))
m.ready = {'open': 1, 'flap.L': 42, 'flap.R': 27, 'flap': 34, 'sweep': 2, 'twist': 34, 'cup': 34, 'pitch': -8, 'neck': 44, 'head': -34, 'necky': 5, 'air': 1, 'z': .34, 'y': .15,
           'fy.L': -1.02, 'fx.L': .24, 'fz.L': .30, 'frot.L': -44, 'toes.L': -18, 'fy.R': -.62, 'fz.R': .10, 'frot.R': -22, 'toes.R': -10, 'tail': 16, 'fan': 1.7}       # out of the dive, talons first
m.lag = 2.8

# ---- body
trunk = tube([(0, 1.12, 1.05), (0, .86, 1.18), (0, .46, 1.42), (0, .08, 1.76), (0, -.18, 2.10), (0, -.32, 2.32)],
             [(.13, .10), (.29, .23), (.47, .42), (.64, .57), (.58, .51), (.34, .31)], 30, 6)
neck = tube([(0, -.26, 2.24), (0, -.44, 2.50), (0, -.62, 2.69), (0, -.74, 2.77)], [.24, .175, .15, .145], 22, 6)
skull = tube([(0, -.58, 2.74), (0, -.72, 2.80), (0, -.90, 2.81), (0, -1.06, 2.78)], [(.09, .09), (.155, .15), (.15, .14), (.10, .10)], 24, 6)


def coat_(t, s, a, g):
    """No bare skin: the face lies in shadow behind the helm, wine-dark; short lance feathers climb the neck out of the ruff."""
    neck_ = S(s, Z(-.30, 2.30), Z(-.36, 2.40)).astype(np.float32)
    k = tiles(np.radians(a) * .17 * np.sign(t.wx) + 3, s, .085, 2.0, 1.45)
    t.paint(t.ramp(s, [(Z(-.34, 2.36), '#b02c3c'), (Z(-.56, 2.64), '#6d1626'), (Z(-.78, 2.80), '#2a0c18'), (sp.long, '#160810')]), neck_)
    t.shade(.6, neck_ * (1 - S(np.where(k['on'], 1, -k['d']), 0, .014)), '#1a0610').light(.30, neck_ * S(k['y'], .6, 1) * (1 - S(s, Z(-.6, 2.68), Z(-.75, 2.79))), '#ff9a80').raise_(.006, neck_ * k['y'])


body = coat(sp, [(0, '#0c2038'), (.6, NAVY), (1.2, '#1d5288'), (1.7, '#17467a')], [(0, '#0c2038'), (.6, '#123256'), (1.2, NAVY), (1.6, '#1d5288')], 105, size=.17, long=2.0, point=1.45, group=.6,
            show=lambda s, a: .30 + .70 * S(s, .7, 1.2), after=coat_)
m.trunk([trunk, neck, skull], body, voxel=.025, tris=11000, blend=.16, smooth=5)

# ---- the ruff: a thick soft wreath of down, open at the throat
R = []
for a in np.linspace(26, 334, 26):
    q = math.radians(a)                                                        # 0 = throat
    R.append((math.sin(q) * .41, -.25 - math.cos(q) * .27, 2.33 - math.cos(q) * .20))
thick = [(.125 + .095 * math.sin(math.radians(a) / 2)) * (1 if 20 < a < 340 else .75) * (1.13 if i % 2 else .87) for i, a in enumerate( np.linspace(12, 348, 26))]
ruff = tube(R, thick, 16, 3, sharp=180)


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


m.add(up.use('bone').surface('smooth').brush(horn_paint([(0, WINE), (.14, '#4a2634'), (.22, '#5c4038'), (.27, '#e9d3a4'), (.42, '#fff2d2'), (.6, '#c89a54')], after=nostril)), 'head')
m.add(lo.use('bone').surface('smooth').brush(horn_paint([(0, WINE), (.16, '#8a5a44'), (.3, '#f0dcb0')])), 'jaw')
m.add(slit((.134, -.930, 2.816), (.90, -.42, .02), .066, .026, 24), 'head', mirror=True)

# ---- wings: white mirrors on the arm, seven fingers
N, A = 18, 10
b_, a_, l_ = plan(N, A, 1.36, .55, 1.12, 1.80, last=80, wrist=14, mid=46, end=.86)
w = Quills(N, b_, a_, l_, thick=[(0, .10), (A, .075), (N, .03)], notch=[(0, .05), (A, .07), (N, .06)], camber=.10, arch=.05, cols=4, rows=9,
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


def bolts(t, q, v, m_, T):
    """Lightning runs out along the shafts of the finger quills: a kinked white-gold core in a pale blue glow, on both sides."""
    i = np.floor(q)
    j = np.abs(((v * 9 + i * .37) % 1) - .5) * 4 - 1                            # the kinks
    x = ((q % 1) - .60 + .085 * j * S(v, .3, .5)) * w.width(q, v)
    k = S(q, 9.6, 10.4) * S(v, .24, .40) * (1 - S(v, .90, .98))
    t.light(.75, k * S(.060 - np.abs(x), 0, .055), '#4fb8ff').paint('#fff3c0', k * t.soft(.0125 * (1.25 - .7 * v) - np.abs(x), .003))


def over_(t, q, v, m_, T):
    thunder(t, q, v, m_, T)
    bolts(t, q, v, m_, T)


def mirror(t, q, v, m_, T):                                                    # the white field of the arm quills, each with a dark tip
    k = (1 - S(q, 8.8, 9.6)) * T * (1 - S(v, .74, .80))
    t.paint(t.ramp(v, [(.3, '#a9cde8'), (.6, '#d9ebf7')]), k * S(np.abs(q % 1 - .5), .5, .40))


paint = quill_paint(w, [(0, '#0c2038'), (.45, NAVY), (.8, '#123a66'), (1, '#0a1a30')], [(0, '#a9cbe4'), (.3, '#5a8fbc'), (.65, '#1f4f80'), (1, '#0c2038')], tip=('#0e2648', .8), bars=mirror,
                    rows=[dict(end=[(0, .56), (A, .47), (N, .30)], c=[(0, NAVY), (1, '#2a78ba')], u=[(0, '#dcecf7')]),
                          dict(end=[(0, .36), (A, .30), (N, .20)], per=1.5, c=[(0, '#0c2038'), (.6, NAVY), (1, '#1f6fb2')], u=[(0, '#8fb8d8')])],
                    sign=(5.0, 6.0, 0), size=.11, barbs=1.1, over=over_)
m.wings(w, 5, A, paint, fingers=[(i, dict(wide=.275, start=.34, lift=.012 * (i - 11), slim=.52)) for i in range(11, N)])

# ---- the armour of the storm
helm = shell([(0, -1.13, 2.775), (0, -1.00, 2.80), (0, -.84, 2.81), (0, -.68, 2.77), (0, -.52, 2.66)], [(.100, .100), (.150, .150), (.186, .186), (.182, .178), (.165, .150)],
             [42, 62, 82, 104, 70], thick=.028, vee=(-.05, .38), ridge=.12, rim=.015, nu=14, nv=16, steel=STORM)
m.add(helm, 'head')
m.add(spike([(0, -1.10, 2.87), (0, -.96, 2.985), (0, -.72, 3.05), (0, -.36, 3.04), (0, .06, 2.93)], [(.016, .03), (.026, .062), (.026, .078), (.018, .055), (.002, .004)], [(0, WINE), (.4, '#b02c3c'), (1, '#ff8a70')], sides=12), 'head')
m.add(spike([(.150, -.80, 2.86), (.225, -.62, 2.95), (.285, -.34, 3.00), (.275, -.04, 2.94), (.215, .20, 2.80)], [.044, .043, .035, .021, .003], [(0, '#22354c'), (.45, '#7f9ab2'), (1, '#fff2d2')]), 'head', mirror=True)
chest = shell([(0, -.36, 2.18), (0, -.22, 1.98), (0, -.02, 1.76), (0, .20, 1.56), (0, .42, 1.42)], [(.44, .36), (.60, .52), (.675, .600), (.625, .555), (.53, .47)], [60, 74, 66, 40, 10],
              centre=180, thick=.045, vee=(-.10, .30), ridge=.05, rim=.040, feather=.165, nu=18, nv=16, steel=STORM)
m.add(m.along(chest, .16))
for g in core(chest.spot(0, .27)[0] + chest.spot(0, .27)[1] * .012, chest.spot(0, .27)[1], .115):
    m.add(m.along(g, .16))
# two collars of steel close the throat
m.add(shell([(0, -.37, 2.42), (0, -.47, 2.555), (0, -.57, 2.66)], [(.215, .205), (.200, .190), (.185, .178)], [92, 84, 66], centre=180, up=(0, .7, .7), thick=.028, vee=(-.10, .34), ridge=.10, rim=.018, steel=STORM), 'neck2')
# shoulder and wrist of the wing; from the wrist grows a talon
m.add(shell([(.16, -.05, 2.10), (.44, .02, 2.16), (.74, .08, 2.15), (.98, .10, 2.10)], [(.22, .13), (.33, .19), (.29, .15), (.16, .08)], [80, 88, 84, 60], thick=.035, vee=(.0, .30), ridge=.10, rim=.030, feather=.14, steel=STORM), 'wing1.L', mirror=True)
m.add(shell([(1.22, .02, 2.10), (1.50, -.03, 2.125), (1.80, -.13, 2.11), (2.02, -.21, 2.08)], [(.13, .08), (.19, .11), (.16, .09), (.08, .05)], [70, 86, 80, 50], thick=.028, vee=(.18, .24), ridge=.10, rim=.022, steel=STORM), 'wing2.L', mirror=True)
m.add(spike([(1.62, -.17, 2.12), (1.64, -.36, 2.16), (1.74, -.54, 2.15), (1.90, -.62, 2.08)], [.060, .052, .034, .003], [(0, '#3c4f68'), (.5, '#8aa3b8'), (1, '#fff2d2')]), 'wing2.L', mirror=True)
# greaves
m.add(shell([(.372, .425, .82), (.385, .31, .66), (.395, .19, .47)], [(.150, .150), (.142, .142), (.150, .150)], [80, 74, 84], up=(0, -1, .6), thick=.028, vee=(.28, .12), ridge=.16, rim=.022, steel=STORM), 'leg2.L', mirror=True)
# the mantle: long pointed plumes from the ruff down the back
capes = m.chain('mantle', [(0, .12, 2.46), (0, .62, 2.10), (0, 1.25, 1.62)], 'chest')
C = 11
mt = Quills(C, [(0, -.34, -.10), (C / 2, 0, .10), (C, .34, -.10)], [(0, -44), (C / 2, 0), (C, 44)], [(0, .98), (2, 1.22), (C / 2, 1.42), (C - 2, 1.22), (C, .98)], thick=.035, notch=.20, camber=.10, arch=.16, cols=4, rows=9, power=1.7)
g = mt.sheet().use('hair').surface('smooth').brush(quill_paint(mt, [(0, WHITE), (.45, '#dcecf7'), (.75, '#6db4e4'), (1, '#1f6fb2')], [(0, '#8fb8d8'), (1, NAVY)], tip=(NAVY, .90),
                                                               rows=[dict(end=.42, c=[(0, '#bcdcf2'), (1, WHITE)]), dict(end=.22, c=[(0, '#dcecf7'), (1, WHITE)])], size=.12, edge='#ffffff'))
g.rot(-37).move(0, .02, 2.60)
y = g.v[:, 1]
g.w = ('own', ['chest', *capes], np.stack([1 - S(y, .15, .35), S(y, .15, .35) * (1 - S(y, .50, .95)), S(y, .50, .95)]))
m.add(g)

# ---- tail
tl = Quills(9, [(0, -.24, 0), (9, .24, 0)], [(0, -20), (9, 20)], [(0, .82), (4.5, .98), (9, .82)], thick=.035, notch=.07, camber=.06, cols=6, rows=9)
g = tl.sheet().use('hair').surface('smooth').brush(quill_paint(tl, [(0, NAVY), (.5, '#17467a'), (1, '#0a1a30')], [(0, '#5a8fbc'), (1, '#12365f')],
                                                               rows=[dict(end=.42, c=[(0, '#0c2038'), (1, '#1f6fb2')]), dict(end=.24, c=[(0, NAVY), (1, DEEP)])], size=.11))
g.rot(-24).move(0, .90, 1.17)
y = g.v[:, 1]
g.w = ('own', ['hips', 'tail1', 'tail2'], np.stack([1 - S(y, .94, 1.12), S(y, .94, 1.12) * (1 - S(y, 1.2, 1.55)), S(y, 1.2, 1.55)]))
m.add(g)

# ---- legs
thigh = tube([(.27, .08, 1.56), (.33, .22, 1.28), (.365, .38, .96), (.37, .44, .78)], [(.33, .36), (.31, .33), (.21, .22), (.12, .12)], 22, 7, sharp=180)


def breeches(t):
    g_ = tiles(t.around(), t.z, .16, 2.2, 1.45)
    t.paint(t.ramp(t.wz, [(.75, '#0c2038'), (1.0, '#123256'), (1.5, NAVY)])).shade(.4, t.hollow, NAVY)
    t.shade(.5, 1 - S(np.where(g_['on'], 1, -g_['d']), 0, .022), INK).light(.2, S(g_['y'], .6, 1), '#a5d8f8').raise_(.006, g_['y'])


m.add(thigh.use('hair').surface('smooth').brush(breeches), bones=['hips', 'leg1.L'], power=3, mirror=True)
m.feet(toe=.50, r=.105, leg=(.112, .104), claw=.74, paint='#5d7690', dark='#14253a', scute=.10, horn='#10151f', talon=True)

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

m.tuckway = (0, .35, .25)
m.settle = True
stir = [fly(f'fx_gust{i}', (45 + 2 * i, 62 + 2 * i), y={45 + 2 * i: -1.5, 62 + 2 * i: -2.3 + .9 * i}, z={45 + 2 * i: -.35, 62 + 2 * i: -.15}, grow={45 + 2 * i: .3, 50 + 2 * i: .75, 57 + 2 * i: .95, 62 + 2 * i: 0}) for i in range(2)]        # what the opening wings press out over the floor
m.act('idle', 120, {'heady': {20: 0, 32: 22, 52: 22, 66: -12, 84: -12, 98: 0}, 'necky': {20: 0, 34: 12, 54: 12, 68: -8, 84: -8, 100: 0}, 'head': {38: 0, 46: 6, 56: 0}},
      loop=True, wave={'chest': (1.6, 2, 0), 'neck': (2, 1, .1), 'z': (.055, 2, .30), 'flap': (10, 2, 0), 'cup': (9, 2, -.18), 'sweep': (2, 2, .1), 'tail': (2.5, 1, .3)})
# two beats up, half a circle on wide wings, then it folds them and stoops; both claws strike, the wings break open behind them, and it presses him down
m.act('attack', 84, {
    'z': {5: -.12, 9: .75, 14: 1.75, 21: 2.15, 28: 2.20, 33: 1.90, 39: 1.00, 44: .42, 48: .16, 53: .10, 57: .42, 62: 1.05, 72: .85, 80: None}, 'y': {5: .10, 14: .25, 21: .75, 28: .35, 33: -.35, 39: -1.60, 44: -2.55, 48: -2.70, 53: -2.65, 58: -2.10, 66: -.95, 76: 0},
    'x': {12: 0, 17: .75, 22: 1.05, 28: .45, 33: .05, 38: 0}, 'yaw': {12: 0, 16: 26, 21: 4, 26: -34, 32: -6, 38: 0}, 'roll': {11: 0, 16: 20, 21: -26, 26: -40, 32: -10, 38: 0},
    'pitch': {5: 10, 9: -14, 14: -8, 21: 4, 28: 10, 33: 44, 38: 40, 41: 2, 44: -30, 48: -14, 53: -4, 58: -24, 66: -10, 78: 0}, 'neck': {5: 14, 14: 4, 28: 10, 34: -20, 40: 0, 44: 26, 50: 34, 55: 22, 64: 0}, 'head': {14: 0, 28: 10, 34: -16, 44: 20, 52: 18, 64: 0},
    'jaw': {30: 0, 42: 22, 50: 8, 58: 0}, 'flap': {5: 58, 9: -30, 12: 56, 16: 0, 22: 14, 28: 12, 33: 6, 39: 8, 42: 26, 45: 62, 49: 48, 53: 58, 57: -30, 61: 52, 65: -16, 71: 24, 80: None}, 'sweep': {5: 4, 14: 0, 28: 4, 33: 54, 39: 56, 42: 14, 45: -16, 52: -12, 58: 6, 70: 10, 80: None},
    'open': {28: 1, 33: .62, 39: .60, 43: 1}, 'twist': {5: 4, 14: 8, 28: 6, 34: 0, 40: 8, 45: 44, 53: 40, 58: 10, 80: None}, 'cup': {5: 10, 14: 0, 28: -8, 34: 0, 44: -10, 52: 10, 60: 20, 80: None},
    'fan': {8: 1.3, 14: 1.7, 28: 1.8, 34: .8, 40: .9, 45: 2.0, 58: 1.9, 74: 1}, 'tail': {9: 14, 21: 6, 34: -6, 44: 34, 53: 14, 62: 18, 76: 0}, 'taily': {14: 0, 19: 16, 26: -18, 34: 0},
    'tuck': {5: None, 14: 1, 34: 1, 40: .35, 43: 0, 55: 0, 62: .9, 74: 1, 82: None}, 'fy': {34: 0, 40: -.55, 44: -.86, 52: -.60, 60: 0}, 'fz': {34: 0, 40: .30, 44: .46, 48: .30, 53: .20, 60: 0}, 'frot': {34: 0, 40: -40, 44: -46, 50: -20, 60: 0}, 'toes': {30: 30, 38: -34, 42: -36, 45: 46, 55: 50, 60: 0, 80: None}},
    bones=together(*stir), step=1, hit=44)
m.act('defend', 72, {'hug': {4: 0, 15: 1, 52: 1, 66: 0}, 'air': {4: 1, 13: .001, 52: .001, 64: 1}, 'fy': {13: .001, 52: .001}, 'fz': {13: .001, 52: .001}, 'frot': {13: .001, 52: .001}, 'toes': {13: .001, 52: .001}, 'z': {14: -.24, 21: -.30, 52: -.24, 66: None}, 'y': {14: .06, 20: .24, 28: .12, 52: .10, 66: None}, 'pitch': {14: 8, 20: -4, 28: 5, 52: 5, 66: 0},
                     'neck': {15: 14, 52: 14, 66: 0}, 'head': {15: -6, 52: -6, 66: 0}, 'tail': {15: 10, 52: 10, 66: 0}, 'fan': {15: 1.5, 52: 1.5, 66: 1}}, guard=(15, 52))
# first he only circles, high over his place, one full turn on wide wings; then he folds them, falls out of the sky, and spreads them over the whole place before he hangs there
round_ = {f: 360. * (1 - ((f - 0) / 25)) for f in range(0, 26)}
rad_ = lambda f: .60 * (1 - (f / 25) ** 3)
m.act('summon', 69, {
    'x': {**{f: rad_(f) * math.cos(math.radians(a)) for f, a in round_.items()}, 27: 0, 60: None}, 'y': {**{f: -rad_(f) * math.sin(math.radians(a)) for f, a in round_.items()}, 28: .30, 34: .20, 40: 0, 58: None},
    'yaw': {**{f: -a for f, a in round_.items()}, 27: 0}, 'roll': {0: -24, 16: -28, 25: 0}, 'z': {0: 2.5, 12: 2.45, 20: 2.6, 25: 2.95, 28: 2.75, 32: 1.75, 36: .40, 40: -.02, 47: .62, 58: None},
    'pitch': {0: 8, 18: 4, 24: -10, 28: 40, 32: 44, 35: 6, 38: -34, 44: -20, 52: -10, 62: None}, 'neck': {0: 10, 24: 20, 30: -8, 38: 40, 46: 30, 60: None}, 'head': {0: 4, 22: 6, 30: -20, 38: -10, 48: -20, 60: None}, 'jaw': {34: 0, 40: 26, 50: 10, 56: 0},
    'open': {0: 1, 24: 1, 28: .55, 33: .55, 37: 1}, **{'flap' + sd: {0: 12, 14: 8, 20: -14, 24: 40, 28: 10, 33: 10, 37: 74, 41: 60, 45: -26, 50: 52, 55: 8, 62: None} for sd in ('', '.L', '.R')}, 'sweep': {0: 4, 23: 4, 28: 52, 33: 54, 37: -18, 45: -6, 53: 6, 61: None},
    'twist': {0: 6, 24: 10, 32: 2, 37: 50, 44: 26, 51: 40, 61: None}, 'cup': {0: 2, 33: 2, 38: -10, 46: 12, 61: None}, 'fan': {0: 1.6, 22: 1.6, 28: .8, 33: .8, 38: 2.2, 50: 1.6, 62: 1}, 'tail': {0: 6, 28: -6, 33: -6, 38: 40, 50: 12, 60: 0}, 'taily': {0: -14, 16: -14, 25: 0},
    'air': {0: 1, 69: 1}, 'tuck': {0: 1, 33: 1, 38: .05, 44: .1, 56: None}, 'toes': {0: 40, 32: 30, 37: -36, 46: -20, 58: None}}, step=1, fx=[dict(bone='fx_ring', start=38, peak=48, hold=50, end=62, scale=1.25)])

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=NAVY, ao_dist=.8, card=dict(clip='idle', frame=0, yaw=40, pitch=-6, zoom=1.12), soft=1)
