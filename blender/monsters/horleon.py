"""Horleon, the Mantel Lion: a tambour mantel clock as a lion. The arched case is his trunk with a dial on each flank, a toothed wheel with a dial and twelve blue hands is the mane, the tail ends in a pendulum."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('horleon', 'Horleon, Lion of the Mantelpiece', H=2.4, role='medium', attribute='EARTH', type='Machine Beast', level=5, atk=2200, defense=2000, accent='#ffcf70', range='melee', reach=3.7,
          lore='He sat above the fire for two hundred years and watched the family leave the room one by one. When the last chair was empty he stretched, and stepped down.')
c.bone('hips', (0, .60, 1.12), (0, .10, 1.22), 'root')
c.bone('chest', (0, .10, 1.22), (0, -.60, 1.22), 'hips')

# ---------------------------------------------------------------- the case
PTS = [(0, .98, 1.10), (0, .80, 1.13), (0, .42, 1.20), (0, .0, 1.29), (0, -.38, 1.26), (0, -.72, 1.24), (0, -.92, 1.32)]
RAD = [(.14, .16), (.29, .30), (.32, .35), (.37, .46), (.37, .42), (.31, .34), (.20, .22)]


def case(t):
    walnut(t, 'y', figure=(t.wz, t.wy, 1.26, .55))
    side = smoothstep(np.abs(t.n[:, 0]), .1, .35)
    z = t.wz - np.interp(t.wy, [q[1] for q in PTS[::-1]], [q[2] for q in PTS[::-1]])
    b = t.soft(.026 - np.abs(z + .17)) * side                              # the moulding of the plinth runs round the whole beast
    t.paint(BRASS, b).raise_(.010, b).light(.35, t.soft(.009 - np.abs(z + .163)) * side)
    k = t.soft(-.20 - z, .01)
    t.shade(.25, k, '#5a1f24')
    top = t.soft(.05 - np.abs(t.wx)) * smoothstep(t.n[:, 2], .3, .6)      # an inlaid line along the spine
    t.paint(BRASS, top * t.soft(.05 - np.abs(t.wx)) - top * t.soft(.022 - np.abs(t.wx))).paint(NIGHT, top * t.soft(.022 - np.abs(t.wx)))


c.add(tube(PTS, RAD, 30, 7).use('bone').surface('smooth').brush(case), bones=['hips', 'chest'], power=3)
for q, s in ((1, 'l'), (-1, 'r')):
    n = unit((q * .86, 0, .50))
    p = A(0, .0, 1.27) + n * .455
    c.add(board(disc([(0, .02), (.345, .02), (.35, -.02), (.34, -.20), (0, -.20)], 44), p, n).use('bone').surface('smooth').brush(lambda t: walnut(t, 'y')), 'chest')
    c.dial('d' + s, p + n * .02, n, .315, 'chest', num=.185, wide=1.4, beads=26, rim=.15)

# ---------------------------------------------------------------- the mane
MN = unit((0, -.64, .77))                                                 # leaning back, so that both sides of the table see a wheel
MC = A(0, -.82, 1.80)
c.bone('neck', (0, -.72, 1.35), MC, 'chest')
c.bone('head', MC, MC + MN * .5, 'neck')
c.add(tube([(0, -.62, 1.30), (0, -.78, 1.47), MC + A(0, .02, 0)], [(.24, .28), (.22, .25), (.20, .20)], 20, 5).use('bone').surface('smooth').brush(lambda t: walnut(t, 'z')), bones=['chest', 'neck'], power=4)


def sunburst(t):
    brass(t)
    r, a = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
    k = t.soft(.43 - r)
    t.paint(t.ramp(t.n[:, 1], [(.6, BRASS_LO), (1, BRASS)]), k * 0)
    guilloche(t, t.x, t.z, k * smoothstep(t.n[:, 1], .5, .8), 24, .28, .43, 1.4, .006)
    t.paint(NIGHT, t.band(r, .455, .045)).paint(BRASS_HI, t.band(r, .455, .010))


c.gear('mane', MC, MN, .56, 30, 'head', thick=.10, solid=True)
c.parts[-1].art = sunburst
c.dial('m', MC + MN * .055, MN, .465, 'head', num=.17, place=.72, crest=False, centre=False, rim=.08, deep=.045, cracks=False)
for n in ('m_h', 'm_m'):                                                  # the head sits where the axle would be: instead of two hands there are twelve
    c.parts = [q for q in c.parts if q.w[1][0] != n]
    del c.bones[n], c.axes[n]
c.bone('fan', MC + MN * .02, MC + MN * .2, 'head')
c.bone('rays', MC + MN * .02, MC + MN * .2, 'fan')
c.axes['rays'] = -MN
rays = [hand(.50 if i % 3 else .62, 'blade' if i % 3 else 'hour', .042, 1.12, eye=i % 3 == 0) for i in range(12)]
rays = [board(q.move(0, 0, .50).rot(y=30 * i), MC - MN * .035, MN) for i, q in enumerate(rays)]
for i, q in enumerate(rays):
    c.add(q, 'rays')
for q, s in ((-122, 'l'), (122, 'r')):
    c.mesh('p' + s, 'mane', q, 10, spokes=5, thick=.09, metal=copper, inlay=ENAMEL, lift=-.01)

# ---------------------------------------------------------------- head
MAPLE = '#f0cf9c'
def face(t):
    walnut(t, 'y', .8)
    y, z = -(t.wy + 1.26), t.wz - 1.69
    m = smoothstep(y - np.abs(z + .10) * .3 + np.minimum(-z, .1) * .8, .02, .05)     # the light muzzle
    t.paint(t.ramp(z, [(-.22, '#d6a468'), (.05, MAPLE)]), m)
    b = t.soft(.022 - np.abs(t.wx)) * smoothstep(z, .06, .10)
    t.paint(BRASS, b).raise_(.006, b)
    n = t.soft(.105 - np.hypot(t.wx * 1.0, (z - .045 + np.abs(t.wx) * .55) * 1.5)) * smoothstep(y, .15, .20)
    t.paint(COPPER, n).raise_(.010, n)
    t.shade(.8, t.soft(.010 - np.abs(t.wx)) * smoothstep(y, .1, .2) * smoothstep(-z, .07, .10), '#4a1a2c')


hd = tube([MC + A(0, .02, .0), (0, -1.04, 1.76), (0, -1.18, 1.765), (0, -1.32, 1.70), (0, -1.45, 1.655), (0, -1.545, 1.645)], [(.30, .28), (.325, .29), (.29, .245), (.235, .175), (.215, .145), (.13, .085)], 32, 6)
c.add(hd.use('bone').surface('smooth').brush(face), 'head')
c.bone('jaw', (0, -1.12, 1.56), (0, -1.5, 1.47), 'head')


def chin(t):
    walnut(t, 'y', .8)
    t.paint('#8a2433', t.soft(t.n[:, 2] - .6, .1)).paint(MAPLE, t.soft(-1.34 - t.wy, .03) * (t.n[:, 2] < .5))


c.add(tube([(0, -1.02, 1.565), (0, -1.20, 1.520), (0, -1.36, 1.495), (0, -1.485, 1.50)], [(.23, .12), (.225, .105), (.185, .085), (.10, .05)], 20, 5).use('bone').surface('smooth').brush(chin), 'jaw')
fang = [tube([(x, y, z), (x * .98, y - .012, z - q * .55), (x * .9, y + .008, z - q)], [.028, .020, .002], 10, 2) for x, y, z, q in ((.135, -1.47, 1.585, .15), (-.135, -1.47, 1.585, .15))]
c.add(join(fang).use('bone').surface('smooth').brush(lambda t: t.paint(ENAMEL)), 'head')
fang = [tube([(x, y, z), (x, y, z + q * .55), (x * .95, y + .01, z + q)], [.022, .016, .002], 10, 2) for x, y, z, q in ((.105, -1.44, 1.545, .10), (-.105, -1.44, 1.545, .10))]
c.add(join(fang).use('bone').surface('smooth').brush(lambda t: t.paint(ENAMEL)), 'jaw')
c.eye((.165, -1.318, 1.852), (.42, -.84, .34), .072, pupil=.25)
c.add(tube([(.040, -1.425, 1.850), (.135, -1.37, 1.935), (.25, -1.26, 1.965), (.31, -1.12, 1.96)], [(.026, .026), (.042, .042), (.036, .036), (.006, .006)], 12, 5).use('bone').surface('smooth').brush(lambda t: walnut(t, 'y')), 'head', mirror=True)
ear = fresh(plate([(-.085, 0), (.085, 0), (.095, .09), (.04, .165), (-.04, .165), (-.095, .09)], .05, .03, 3, 3)).warp(lambda v: v * [1, -1, 1])
def earp(t):
    walnut(t, 'z')
    t.paint(MAPLE, t.soft(.055 - np.hypot(t.x, t.z - .075)) * (t.n[:, 1] < 0))
c.add(ear.rot(z=24).rot(y=30).move(.235, -1.02, 1.95).use('bone').surface('smooth').brush(earp), 'head', mirror=True)

# ---------------------------------------------------------------- tail with the pendulum, the key
TL = [(0, .96, 1.12), (0, 1.22, 1.10), (0, 1.44, 1.24), (0, 1.54, 1.50), (0, 1.50, 1.78), (0, 1.40, 2.0)]
tl = c.chain('tail', TL, 'hips')
c.add(tube(TL, [.075, .058, .050, .045, .040, .036], 14, 6).use('metal').surface('smooth').brush(copper), bones=tl, power=5)
def bob(t):
    brass(t)
    r = np.hypot(t.x, t.z)
    guilloche(t, t.x, t.z, t.soft(.145 - r), 16, .26, .15, 1.8, .005)
    t.paint(COPPER, t.band(r, .160, .022)).raise_(.005, t.band(r, .160, .022))
g = disc([(0, .045), (.10, .040), (.165, .022), (.19, 0), (.165, -.022), (.10, -.040), (0, -.045)], 36, 2)
c.add(board(g, (0, 1.32, 2.13), (0, .55, .83)).use('metal').surface('smooth').brush(bob), tl[-1])
c.key('key', (0, .44, 1.50), (0, .25, .97), .44, 'hips', up=(0, 1, 0))

# ---------------------------------------------------------------- legs
def limb(t):
    walnut(t, 'z', figure=(np.where(np.abs(t.n[:, 0]) > .5, t.wy - np.sign(t.wy) * .55, t.wx), t.wz, 0, .7), lit=False)
    b = t.band(t.wz, .27, .05)
    t.paint(BRASS, b).raise_(.008, b)
    light(t, .72)


def paw(t):
    brass(t)
    y = t.wy - np.where(t.wy < 0, -.62, .62)
    d = np.minimum(np.abs(t.x - .055), np.abs(t.x + .055))
    k = t.soft(.011 - d, .004) * smoothstep(-(t.y + .16), 0, .04) * smoothstep(t.n[:, 2], -.3, .1)
    t.shade(.8, k, '#4a1a2c').raise_(-.010, k)


def foot(x, y, b):
    g = fresh(tube([(0, .07, .13), (0, -.02, .11), (0, -.17, .085), (0, -.29, .055)], [(.095, .115), (.125, .108), (.150, .085), (.105, .045)], 22, 5))
    c.add(g.move(x, y, 0).use('metal').surface('smooth').brush(paw), b, mirror=True)
    cl = [tube([(x + q, y - .27, .075), (x + q, y - .345, .055), (x + q, y - .385, .008)], [.026, .022, .002], 8, 3) for q in (-.095, 0, .095)]
    c.add(join(cl).use('metal').surface('smooth').brush(steel), b, mirror=True)


c.leg('fore', (.27, -.58, 1.12), (.38, -.42, .66), (.39, -.64, .20), [(.17, .23), (.165, .20), .125, .105, .10], 'chest', paint=limb, sides=18)
c.leg('hind', (.25, .60, 1.08), (.40, .42, .66), (.39, .74, .20), [(.18, .27), (.185, .24), .135, .10, .095], 'hips', paint=limb, sides=18)
foot(.39, -.64, 'fore3.L'); foot(.39, .74, 'hind3.L')

c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), 1.3, .14, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -2.05, 1.35), (0, -1, 0), 1.15, .14)
c.fx_ring('fx_hit', (0, -3.6, 1.3), (0, -1, 0), .8, .14)
c.fx_sparks('fx_spark', (0, -3.6, 1.3), 1.05, 9, .11)
for i, q in enumerate((-.30, 0, .30)):
    c.fx_arc(f'fx_claw{i}', (.1 + q, -2.9, 1.25), (1, 0, 0), .62, .95, -80, 80)
c.ready()

# ================================================================ movement
HM, G = ['dl_m', 'dr_m'], ['mane', 'pl', 'pr']
T = c.loop_teeth(G)
b = lambda y=0, z=0, x=0, rz=0, ch=0, chz=0: {'hips': dict(loc=(0, y, z), rot=(x, 0, rz)), 'chest': (ch, 0, chz)}
hd_ = lambda x=0, z=0, y=0, j=0: {'neck': (x * .5, 0, z * .5), 'head': (x * .5, y, z * .5), 'jaw': (j, 0, 0)}
wag = lambda *r: {f: {n: (x, 0, z * (.6 + .2 * i)) for i, n in enumerate(tl)} for f, x, z in r}
c.play('idle', 120, *[c.ticks(n, 120, 6, 60) for n in HM], c.ticks('rays', 120, 3, 90, back=4), c.train(G, {0: 0, 120: T}, 5), wag((0, 0, 0), (30, 0, 9), (90, 0, -9), (120, 0, 0)),
       {0: {**b(), **hd_()}, 26: hd_(2, 14), 54: hd_(3, 14), 66: {**b(0, -.025, 0, 0, 1.5)}, 74: hd_(0, -12), 104: hd_(2, -12), 120: {**b(), **hd_()}}, loop=True)

H, L = 40, 82
ft = lambda a, s: {0: (0, 0, 0), 20 + a: (0, 0, 0), 27 + a: (0, -.75, .45), 33 + a: (0, -1.6, .55), H + 1: (0, -2.05 + s, 0), 58: (0, -2.05 + s, 0), 64: (0, -1.2, .26), 70: (0, -.35, .20), 75: (0, 0, 0), L: (0, 0, 0)}
claw = {**ft(-1, 0), 30: (.05, -1.5, 1.0), 35: (.0, -2.2, 1.25), H - 1: (-.22, -2.55, .55), H + 3: (-.18, -2.3, .0), 58: (-.05, -2.1, 0)}
c.play('attack', L, *[c.run(n, {0: 0, 10: 60, 36: 1440, 56: 1440, L: 1440}, 2) for n in HM], c.run('rays', {0: 0, 14: -30, 40: 540, 62: 720, L: 720}, 2), c.train(G, {0: 0, 14: -3, 40: 24, 60: 30, L: 30}, 2),
       {0: b(), 12: b(.16, -.14, 3, 0, 3), 20: b(.24, -.24, 5, 0, 6), 27: b(-.65, .30, -20), 33: b(-1.45, .50, -12, 0, -4), H: b(-2.05, -.02, 10, 6, 6), H + 5: b(-2.08, -.10, 9, 6, 6), 58: b(-1.98, -.06, 4), 65: b(-1.15, .14, -7), 71: b(-.35, .10, 3), 76: b(0, -.08, 2), L: b()},
       {0: hd_(), 20: hd_(-14), 27: hd_(6, 0, 0, 10), 33: hd_(-12, 0, 0, 32), H: hd_(12, -6, 0, 26), H + 6: hd_(14, -6, 0, 0), 58: hd_(-4), L: hd_()}, wag((0, 0, 0), (20, -10, 0), (30, 22, 4), (H, -14, 0), (56, 8, 6), (L, 0, 0)),
       *[c.show(f'fx_claw{i}', (36 + i, .5, (0, -.35, .1)), (H + 1 + i, 1.15, (0, -.55, 0)), (H + 6 + i, 1.2, (0, -.65, -.1)), (H + 10 + i, .05, (0, -.7, -.2))) for i in range(3)],
       c.show('fx_hit', (H - 1, .3), (H + 6, 1.2), (H + 12, 1.45), (H + 16, .01)), c.show('fx_spark', (H, .3), (H + 7, 1.2), (H + 13, .5)), ik={'fore.L': ft(0, .1), 'fore.R': claw, 'hind.L': ft(3, .0), 'hind.R': ft(2, .1)}, hit=H)

c.play('defend', 66, *[c.run(n, {0: 0, 12: -60, 48: -60, 66: 0}) for n in HM], c.run('rays', {0: 0, 14: 165, 18: 180, 48: 180, 60: 360, 66: 360}, 2), c.train(G, {0: 0, 16: 6, 48: 6, 66: 12}, 3),
       {0: {**b(), **hd_(), 'fan': dict(scale=1)}, 12: {**b(.20, -.24, 3, 0, 8), **hd_(18), 'fan': dict(scale=1.22)}, 17: {**b(.18, -.21, 3, 0, 7), **hd_(16), 'fan': dict(scale=1.16)}, 48: {**b(.18, -.21, 3, 0, 7), **hd_(16), 'fan': dict(scale=1.16)}, 58: {**b(0, .02, -1), **hd_(-4), 'fan': dict(scale=1)}, 66: {**b(), **hd_(), 'fan': dict(scale=1)}}, wag((0, 0, 0), (16, 6, 10), (48, 6, 10), (66, 0, 0)),
       c.show('fx_wall', (10, .2), (15, 1.1), (18, 1.), (47, 1.), (53, .1)), guard=(15, 47))

c.play('summon', 86, c.run('key', {0: 0, 6: 0, 14: 180, 17: 180, 25: 360, 28: 360, 36: 540, 86: 540}), *[c.run(n, {0: -330, 38: -330, 54: 0, 86: 0}, 2) for n in HM], c.run('rays', {0: -90, 36: -90, 54: 0, 70: 0, 86: 0}, 2), c.train(G, {0: -15, 28: -15, 62: 0, 86: 0}, 3),
       {0: {**b(.05, -.42, 4, 0, 6), **hd_(26), 'fan': dict(scale=.45)}, 6: b(.05, -.42, 4, 0, 6), 14: b(.05, -.39, 4, 2, 6), 17: b(.05, -.42, 4, 0, 6), 25: b(.05, -.39, 4, -2, 6), 28: b(.05, -.42, 4, 0, 6), 36: {**b(.05, -.38, 4, 2, 6), **hd_(26), 'fan': dict(scale=.45)}, 42: {**b(.08, -.42, 5, 0, 7), **hd_(28)}, 53: {**b(0, .05, -5, 0, -4), **hd_(-8, 0, 0, 34), 'fan': dict(scale=1.18)}, 66: {**b(0, .02, -4, 0, -3), **hd_(-6, 0, 0, 30), 'fan': dict(scale=1.06)}, 76: {**b(0, -.03, 1), **hd_(3), 'fan': dict(scale=1)}, 86: {**b(), **hd_()}},
       wag((0, -14, 16), (40, -14, 16), (54, 8, -8), (70, 0, 6), (86, 0, 0)), c.show('fx_ring', (53, .4), (64, 1.6), (72, 2.0), (77, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=62, yaw=34, pitch=26, zoom=1.08))
