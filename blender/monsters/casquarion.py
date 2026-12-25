"""Casquarion, Helm of the Rainforest - the southern cassowary of the Bird deck: a dome of hanging plumes, a blue neck, a crown of horn."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from bird import *

RED, WINE = '#d8323c', '#7a1424'
m = Bird('casquarion', 'Casquarion, Helm of the Rainforest', deck='Bird', attribute='EARTH', type='Winged Beast', level=5, atk=2200, defense=1700, range='melee', reach=3.5,
         accent=RED, lore='It gave up flying long ago, having found nobody up there worth kicking. The forest keeps a path open for it, and keeps it empty.')

sp = Spine([(.86, 1.12), (.60, 1.30), (.20, 1.46), (-.18, 1.52), (-.44, 1.68), (-.54, 1.96), (-.56, 2.20), (-.64, 2.36), (-.80, 2.38)])
Z = lambda y, z: sp.near(y, z)
m.rig(sp, [('hips', 0), ('chest', Z(.16, 1.47)), ('neck1', Z(-.40, 1.62)), ('neck2', Z(-.54, 1.94)), ('head', Z(-.57, 2.22))],
      tail=[(0, .74, 1.24), (0, 1.02, 1.0)],
      wing=[(.36, -.16, 1.60), (.60, -.11, 1.60), (.86, -.16, 1.60), (1.08, -.26, 1.60)],
      leg=[(.22, .12, 1.18), (.24, .30, .70), (.26, .06, .11)], jaw=[(0, -.74, 2.32), (0, -1.0, 2.29)])
m.fold.update(R1=(4, -20, 54), R2=(0, 0, 20), R3=60, scale=.85, loc=(.10, .06, .02))
m.lag = 1.6
m.settle, m.fine = True, False
m.ready = {'open': .9, 'flap': 26, 'twist': 26, 'sweep': 10, 'pitch': 13, 'neck': 34, 'head': -30, 'z': -.16, 'fy.L': -.44, 'fy.R': .30, 'necky': 5}

# ---- body: one great shaggy dome whose hem hangs down in points
trunk = tube([(0, .98, 1.02), (0, .78, 1.20), (0, .48, 1.36), (0, .12, 1.44), (0, -.20, 1.50), (0, -.40, 1.60), (0, -.50, 1.76)],
             [(.08, .10), (.30, .26), (.48, .43), (.53, .47), (.42, .38), (.26, .26), (.15, .15)], 32, 7)


def hem(v):
    """The lower rim of the coat falls in long soft locks."""
    a = np.arctan2(v[:, 0], v[:, 1] - .25)
    k = S(1.42 - v[:, 2], 0, .32) * S(np.hypot(v[:, 0], (v[:, 1] - .25) * .7), .12, .30)
    lock = np.abs(np.sin(a * 11)) ** .8
    v[:, 2] -= k * (.05 + .13 * lock)
    v[:, 0] *= 1 + .05 * k * lock
    return v


neck = tube([(0, -.42, 1.62), (0, -.53, 1.90), (0, -.555, 2.14), (0, -.60, 2.30)], [.165, .108, .098, .105], 20, 7)
skull = tube([(0, -.52, 2.32), (0, -.63, 2.375), (0, -.77, 2.375), (0, -.88, 2.345)], [(.08, .08), (.122, .115), (.112, .100), (.066, .062)], 22, 6)
brow = [tube([(q * .05, -.88, 2.405), (q * .098, -.80, 2.435), (q * .118, -.68, 2.43)], [.014, .025, .013], 10, 5) for q in (1, -1)]


def coat_(t, s, a, g):
    y, z, x = t.wy, t.wz, np.abs(t.wx)
    bare = S(s, Z(-.46, 1.70), Z(-.50, 1.78)).astype(np.float32)
    plume_ = 1 - bare
    # hair-like double quills: long streaks that fall from the ridge of the back
    way = z + .55 * (y - .2) * S(np.abs(t.n[:, 2]), .0, 1)
    u = np.where(np.abs(t.n[:, 0]) > .5, y + .25 * z, t.wx + .0 * y)
    k = tiles(u + 4, way, .105, 4.2)
    f = tiles(u + 9, way, .050, 6.)
    t.shade(.60, plume_ * (1 - S(np.where(k['on'], 1, -k['d']), 0, .022)), INK)
    t.shade(.25, plume_ * (1 - S(np.where(f['on'], 1, -f['d']), 0, .010)), INK)
    t.light(.42, plume_ * S(k['y'], .55, .95) * (.4 + .6 * k['k']), '#8fd0f6').raise_(.012, plume_ * k['y']).raise_(.004, plume_ * f['y'])
    t.light(.25, plume_ * S(t.n[:, 2], .5, 1), '#a5d8f8')
    # its own sky: the red evening burns on the last plumes and cools into the blue of the back, one low sun behind them
    e = S(y + .10 * np.sin(np.arctan2(t.wx, z - 1.1) * 5) + (1.36 - z) * .55 + (k['k'] - .5) * .16, .52, 1.12) * plume_
    t.paint(t.ramp(e, [(0, '#2b78b8'), (.35, '#8a4a8e'), (.7, '#c8364a'), (1, '#f07a4a')]), S(e, .04, .4) * .88)
    t.shade(.45, plume_ * (1 - S(np.where(k['on'], 1, -k['d']), 0, .022)) * S(e, .1, .4), WINE)
    # the bare neck: sky blue in front, violet-blue behind, a red patch low on the nape, wrinkled like hammered enamel
    c = t.ramp(s, [(Z(-.46, 1.7), '#2466b8'), (Z(-.54, 1.95), '#2f8fdc'), (Z(-.56, 2.2), '#58c0f0'), (sp.long, '#8ed8f6')])
    t.paint(c, bare)
    nape = S(70 - a, 0, 26) * (1 - S(s, Z(-.545, 2.0), Z(-.555, 2.12))) * bare
    t.paint(t.ramp(z, [(1.7, '#a81e30'), (1.95, RED), (2.1, '#f0703c')]), nape)
    d, rim, tone = t.cells(.062, 5, stretch=(1, 1, .55))
    fold = (1 - S(rim, .03, .22)) * bare * (1 - S(s, Z(-.57, 2.24), Z(-.60, 2.33)) * .6)
    t.shade(.45, fold, '#14307a').light(.20, S(rim, .3, .8) * bare, '#d8f4ff').raise_(.007, S(rim, .02, .35) * bare)
    face = t.shape([(-.92, 2.385), (-.80, 2.415), (-.66, 2.40), (-.60, 2.35), (-.70, 2.325), (-.92, 2.33)], 'side', soft=.010) * bare
    t.paint('#1d4f96', face * .75)


body = coat(sp, [(0, '#12365f'), (.5, '#1c5792'), (1.1, '#2b78b8'), (1.6, DEEP)], [(0, '#0e2a4e'), (.6, '#143a63'), (1.2, '#1c5792')], 100, size=.10, show=lambda s, a: s * 0, after=coat_)
g = fuse([trunk, neck, skull, *brow], voxel=.024, smooth=5, tris=9000)
g.warp(hem)
g.p0 = g.v.copy()
g.use('hair').surface('smooth').brush(body)
g.sharp = 180
m.add(m.along(g, .10))

# ---- the casque: a high blade of layered horn
cq = tube([(0, -.93, 2.40), (0, -.90, 2.52), (0, -.78, 2.68), (0, -.62, 2.72), (0, -.51, 2.60), (0, -.53, 2.44)],
          [(.030, .035), (.048, .060), (.056, .085), (.056, .090), (.046, .070), (.030, .035)], 18, 7, sharp=180)
fill = ball((.055, .20, .17), 18, 12).move(0, -.68, 2.50)
cq = fuse([cq, fill], voxel=.016, smooth=5, tris=1800)


def casque(t):
    y, z = t.wy, t.wz
    r = np.hypot((y + .68) / .27, (z - 2.42) / .32)
    t.paint(t.ramp(r, [(.2, '#8a5a34'), (.6, '#c79a62'), (.95, '#f0dcb4'), (1.15, '#fff2d6')]))
    b = np.abs((r / .15 + t.noise(.16, 3, 1) * .16) % 1 - .5) * 2
    t.shade(.38, S(b, .7, .98), '#4a2a18').light(.18, S(1 - b, .4, 1), '#fff6e0').raise_(.004, 1 - b ** 3)
    k = S(t.noise(.07, 8, 2, stretch=(1, 1.5, 4)), .35, .85)
    t.paint('#5a3a28', k * .35)
    t.light(.35, S(np.abs(t.wx), .02, .0) * S(r, .95, 1.1), '#ffffff')


m.add(cq.use('bone').surface('smooth').brush(casque), 'head')

# ---- beak and wattles
sec = [(math.cos(a) * (1 if math.sin(a) < 0 else 1 - .2 * math.sin(a)), math.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
up = tube([(0, -.82, 2.355), (0, -.94, 2.352), (0, -1.06, 2.325), (0, -1.13, 2.275)], [(.066, .050), (.050, .042), (.030, .030), (.004, .005)], res=7, section=sec, sharp=180)
lo = tube([(0, -.82, 2.312), (0, -.94, 2.302), (0, -1.08, 2.270)], [(.056, .026), (.042, .022), (.005, .005)], 14, 6, sharp=180)
m.add(up.use('bone').surface('smooth').brush(horn_paint([(0, '#3a5674'), (.12, '#24364a'), (.3, '#16222f')])), 'head')
m.add(lo.use('bone').surface('smooth').brush(horn_paint([(0, '#5a7896'), (.25, '#24364a')])), 'jaw')
wt = m.chain('wattle', [(0, -.63, 2.02), (0, -.70, 1.80), (0, -.72, 1.56)], 'neck2')
for q in (1, -1):
    w_ = tube([(q * .028, -.62, 2.08), (q * .050, -.675, 1.94), (q * .062, -.705, 1.78), (q * .064, -.71, 1.64)], [(.030, .034), (.044, .050), (.058, .062), (.040, .044)], 16, 6, sharp=180)

    def flesh(t):
        t.paint(t.ramp(t.wz, [(1.60, '#ff6a5c'), (1.78, RED), (2.06, '#a81e30')])).shade(.4, t.hollow, WINE)
        d, rim, tone = t.cells(.045, 3)
        t.shade(.45, 1 - S(rim, .03, .22), WINE).light(.3, S(rim, .4, .9) * S(-t.n[:, 1], .1, .8), '#ffd8c8').raise_(.005, S(rim, .02, .35))
    m.add(w_.use('skin').surface('smooth').brush(flesh), bones=wt, power=3)
ax = (.90, -.42, .04)
m.eyes((.098, -.765, 2.385), .043, ax, eye_paint(('#e8882c', '#a8401c'), ax, pupil=.38, wide=.66), flat=.72)

# ---- the wing: a short stump under the plumes with the family's band, and five bare quills like wires
N, A = 9, 5
w = Quills(N, [(0, -.03, .02), (2.5, .22, .05), (5, .50, 0), (9, .72, -.10)], [(0, 0), (5, 12), (9, 62)], [(0, .56), (4, .60), (6, .48), (9, .30)], thick=[(0, .05), (N, .022)], notch=.12, camber=.10, arch=.02, cols=6,
           keep=[(0, 1), (5, 1), (6, .9), (9, .8)])
m.wings(w, 2.5, 5, quill_paint(w, [(0, NAVY), (1, '#1c5792')], [(0, '#1c5792'), (1, NAVY)], rows=[dict(end=.66, c=[(0, DEEP), (1, SKY)]), dict(end=.36, c=[(0, NAVY), (1, DEEP)])], sign=(2.5, 4.6, 0), size=.08))
for i, a in enumerate((20, 34, 48, 62, 76)):
    r_ = math.radians(a)
    b0 = np.array([.36 + .46 + .06 * i, -.16 - .01 - .022 * i, 1.60])
    wire = tube([b0, b0 + (math.sin(r_) * .28, math.cos(r_) * .28, .01), b0 + (math.sin(r_) * .52, math.cos(r_) * .52, -.06)], [.013, .011, .004], 8, 5, sharp=180)
    m.add(wire.use('bone').surface('smooth').brush(lambda t: t.paint(t.ramp(t.z, [(0, '#8cc6ec'), (.5, NAVY)]))), 'wing3.L', mirror=True)

# ---- legs: heavy, scaled, and the inner toe carries the dagger
thigh = tube([(.18, .08, 1.36), (.225, .18, 1.08), (.24, .29, .82), (.242, .30, .66)], [(.23, .25), (.20, .215), (.125, .13), (.082, .082)], 22, 7, sharp=180)


def breeches(t):
    k = tiles(t.around(), t.z, .10, 2.4)
    t.paint(t.ramp(t.wz, [(.66, '#58aee6'), (.9, DEEP), (1.3, NAVY)])).shade(.4, t.hollow, INK)
    t.shade(.5, 1 - S(np.where(k['on'], 1, -k['d']), 0, .018), INK).light(.25, S(k['y'], .6, 1), '#8fd0f6').raise_(.008, k['y'])


m.add(thigh.use('hair').surface('smooth').brush(breeches), bones=['hips', 'leg1.L'], power=3, mirror=True)
m.feet(toe=.34, r=.068, leg=(.082, .074), claw=.30, back=.02, paint='#9fb9cc', dark='#33526e', scute=.09, horn='#141c28', big={0: 1.9})

# ---- effects
m.bone('fx_kick1', (0, -1.9, 1.6), (0, -1.9, 2.0), 'root')
m.bone('fx_ring', (0, -.75, .03), (0, -.75, .4), 'root')
k1 = None
for i in range(3):                                                             # three claws, three soft furrows of air
    c_ = gust(.72 + .20 * i, .80 + .20 * i, -62, 60, (WHITE, '#ffd0c8', SKY)[i], .8).rot(0, 0, -90).move((i - 1) * .16, -1.35, 1.55)
    k1 = c_ if k1 is None else k1 + c_
m.add(k1, 'fx_kick1')
m.add(ripple(.8, .18, WHITE, .65).move(0, -.75, .02) + ripple(1.25, .15, SKY, .5).move(0, -.75, .015), 'fx_ring')

swing = lambda amp, n, L: (lambda f: {wt[0]: (amp * math.sin(2 * math.pi * (n * f / L)), 0, amp * .6 * math.sin(2 * math.pi * (n * f / L + .2))), wt[1]: (amp * .8 * math.sin(2 * math.pi * (n * f / L - .12)), 0, 0)})


def dangle(keys):                                                              # the wattles trail behind the neck
    c = pchip(list(keys), list(keys.values()))
    return lambda f: {wt[0]: (float(c(f)), 0, 0), wt[1]: (float(c(max(f - 3, 0))), 0, 0)}


m.tuckway = (0, .3, .5)
m.act('idle', 100, {'heady': {18: 0, 26: 30, 44: 30, 52: -24, 70: -24, 80: 0}, 'necky': {18: 0, 28: 12, 44: 12, 54: -10, 70: -10, 82: 0}, 'head': {30: 0, 36: 8, 42: 0}},
      loop=True, wave={'chest': (1.3, 2, 0), 'neck': (3, 2, .1), 'z': (.012, 2, .25)}, bones=swing(5, 2, 100))
# a leap, and both feet forward one after the other
m.act('attack', 78, {
    'z': {10: -.22, 18: .30, 25: .55, 32: .42, 38: -.18, 48: -.02, 62: 0}, 'y': {10: .22, 18: -.15, 26: -.85, 33: -1.05, 38: -.95, 50: -.6, 66: 0}, 'pitch': {10: 14, 18: -18, 26: -36, 33: -28, 39: 12, 50: 0, 66: 0},
    'neck': {10: 20, 18: 0, 27: 26, 34: 20, 40: 10, 56: 0}, 'head': {10: -8, 27: 12, 40: -6, 56: 0}, 'jaw': {14: 0, 24: 22, 34: 18, 44: 0},
    'open': {8: 0, 16: .8, 40: .8, 58: 0}, 'flap': {8: 0, 18: 60, 26: 20, 32: 56, 40: 0, 58: 0},
    'air': {12: 0, 16: 1, 33: 1, 38: 0}, 'fy.R': {14: 0, 20: -.30, 26: -1.15, 30: -.7, 38: -.95, 50: -.95, 57: -.45, 64: 0}, 'fz.R': {14: 0, 20: .30, 26: .92, 30: .5, 37: 0, 50: 0, 57: .2, 64: 0}, 'frot.R': {14: 0, 20: -10, 26: -62, 31: -40, 38: 0},
    'fy.L': {14: 0, 24: -.10, 30: -.95, 34: -.7, 38: -.80, 42: -.80, 49: -.4, 55: 0}, 'fz.L': {14: 0, 24: .25, 30: .70, 34: .3, 38: 0, 42: 0, 49: .2, 55: 0}, 'frot.L': {14: 0, 24: -10, 30: -56, 38: 0}, 'toes': {16: 0, 22: 28, 27: -20, 36: 0}},
    fx=[dict(bone='fx_kick1', start=23, peak=29, hold=31, end=41, scale=1.1), dict(bone='fx_ring', start=37, peak=48, hold=50, end=62, scale=1.2)], bones=dangle({0: 0, 10: -14, 26: 34, 38: -24, 48: 10, 60: 0, 78: 0}), hit=27)
# no wings to hide behind: it turns its helmet forward and stands under its own coat
m.act('defend', 69, {'z': {13: -.30, 20: -.36, 50: -.30, 63: 0}, 'y': {13: .12, 19: .28, 26: .20, 50: .18, 63: 0}, 'pitch': {13: 10, 19: 4, 26: 12, 50: 12, 63: 0}, 'neck': {13: 64, 50: 64, 63: 0}, 'head': {13: 22, 50: 22, 63: 0},
                     'open': {4: 0, 13: .9, 50: .9, 62: 0}, 'flap': {13: 24, 50: 24, 62: 0}, 'twist': {13: 40, 50: 40, 62: 0}, 'sweep': {13: -40, 50: -40, 62: 0}}, guard=(13, 50), bones=dangle({0: 0, 14: -50, 50: -50, 63: 0, 69: 0}))
# it does not land, it arrives: a long jump out of the forest
m.act('summon', 63, {
    'z': {0: .9, 10: .95, 22: .20, 28: -.34, 38: -.10, 50: 0}, 'y': {0: 1.9, 10: 1.0, 22: .1, 28: 0}, 'pitch': {0: -18, 12: 0, 22: 10, 29: 20, 40: -10, 52: 0}, 'neck': {0: -10, 20: 16, 29: 34, 41: -18, 54: 0}, 'head': {20: 0, 29: -14, 41: -8, 54: 0},
    'jaw': {33: 0, 41: 28, 50: 0}, 'open': {0: .8, 26: .8, 44: .5, 56: 0}, 'flap': {0: 50, 12: 10, 22: 54, 42: 30, 56: 0}, 'air': {0: 1, 18: 1, 25: 0}, 'tuck': {0: .7, 12: .5, 22: 0}, 'toes': {0: 36, 18: -15, 27: 0}},
    fx=[], bones=dangle({0: 20, 16: 30, 29: -34, 41: 16, 52: 0, 63: 0}))

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=NAVY, card=dict(clip='attack', frame=22, yaw=48, pitch=2, zoom=1.08), soft=1)
