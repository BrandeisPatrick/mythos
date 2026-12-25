"""Horleon, the Mantel Lion: a tambour mantel clock as a lion. The arched case is his trunk with a dial on each flank, a toothed wheel with a dial and twelve blue hands is the mane, the tail ends in a pendulum."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('horleon', 'Horleon, Lion of the Mantelpiece', H=2.7, role='medium', attribute='EARTH', type='Machine Beast', level=5, atk=2200, defense=2000, accent='#ffcf70', range='melee', reach=3.7,
          lore='He sat above the fire for two hundred years and watched the family leave the room one by one. When the last chair was empty he stretched, and stepped down.')
c.bone('hips', (0, .62, 1.24), (0, .10, 1.26), 'root')
c.bone('chest', (0, .10, 1.26), (0, -.70, 1.38), 'hips')

# ---------------------------------------------------------------- the case: a deep chest, a narrow waist
PTS = [(0, 1.06, 1.20), (0, .86, 1.23), (0, .50, 1.23), (0, .14, 1.23), (0, -.28, 1.31), (0, -.66, 1.38), (0, -.98, 1.46)]
RAD = [(.12, .13), (.29, .29), (.29, .30), (.32, .36), (.46, .51), (.45, .48), (.24, .28)]


def case(t):
    walnut(t, 'y', figure=(t.wz, t.wy, 1.26, .55))
    side = smoothstep(np.abs(t.n[:, 0]), .1, .35)
    z = t.wz - np.interp(t.wy, [q[1] for q in PTS[::-1]], [q[2] for q in PTS[::-1]])
    b = t.soft(.022 - np.abs(z + .19)) * side * t.soft(.95 - t.wy)         # the moulding of the plinth runs round the whole beast
    t.paint(BRASS, b).raise_(.010, b)
    k = t.soft(-.21 - z, .01)
    v = ((t.wy + 2) / .13) % 1                                             # the belly in plates
    t.paint(t.ramp(v, [(0, BRASS_LO), (.35, BRASS), (1, BRASS_HI)]), k * t.soft(.9 - t.wy)).shade(.6, k * t.soft((.12 - v) * .13), '#4a1426').raise_(.014, k * v)


c.add(tube(PTS, RAD, 30, 7).use('bone').surface('smooth').brush(case), bones=['hips', 'chest'], power=3)


def saddle(t):
    """The plate along the back: a piece of the night in a brass rim, cut like a clock hand."""
    night(t)
    w = np.interp(t.wy, [-.60, -.30, .10, .55, .95], [.02, .24, .19, .17, .0])
    d = w - np.abs(t.wx)
    t.paint(BRASS, t.soft(.030 - d)).raise_(.010, t.soft(.030 - d))
    star(t, t.wx, t.wy + .16, .12, 0)
    star(t, t.wx, t.wy - .60, .08, 0)


ys = np.linspace(-.58, .94, 15)
cs = []
for y in ys:
    w = float(np.interp(y, [-.60, -.30, .10, .55, .95], [.02, .24, .19, .17, .0])) + .004
    zc, rx, rz = (float(np.interp(y, [q[1] for q in PTS[::-1]], v)) for v in ([q[2] for q in PTS[::-1]], [q[0] for q in RAD[::-1]], [q[1] for q in RAD[::-1]]))
    cs.append([(w * u, y, zc + (rz + .03) * math.sqrt(max(1 - (w * u / rx) ** 2, 0))) for u in np.linspace(-1, 1, 9)])
c.add(loft(cs, thick=.05).use('bone').surface('smooth').brush(saddle), bones=['hips', 'chest'], power=3)
for y, l in ((-.10, .60), (.20, .56), (.48, .46)):                           # three blades sweep back along the spine
    zc, rz = (float(np.interp(y, [q[1] for q in PTS[::-1]], v)) for v in ([q[2] for q in PTS[::-1]], [q[1] for q in RAD[::-1]]))
    d = unit((0, .80, .60))
    c.add(board(hand(l, 'blade', .05, 1.05, eye=False), A(0, y, zc + rz + .02), (1, 0, 0), d), 'chest' if y < 0 else 'hips')

# ---------------------------------------------------------------- the mane: one dial, and the hands of twelve hours as a sunburst
MN = unit((0, -.66, .75))                                                 # leaning back, so that both sides of the table see a wheel
MC = A(0, -.92, 1.96)
c.bone('neck', (0, -.70, 1.48), MC, 'chest')
c.bone('head', MC, MC + MN * .5, 'neck')
c.add(tube([(0, -.50, 1.42), (0, -.74, 1.66), MC + A(0, .03, 0)], [(.34, .36), (.28, .30), (.22, .22)], 22, 5).use('bone').surface('smooth').brush(lambda t: walnut(t, 'z')), bones=['chest', 'neck'], power=4)


def sunburst(t):
    brass(t)
    r, a = np.hypot(t.x, t.z), np.arctan2(t.x, t.z)
    k = t.soft(.48 - r)
    guilloche(t, t.x, t.z, k * smoothstep(t.n[:, 1], .5, .8), 24, .28, .48, 1.4, .006)
    t.paint(NIGHT, t.band(r, .505, .045)).paint(BRASS_HI, t.band(r, .505, .010))


c.gear('mane', MC, MN, .62, 30, 'head', thick=.11, solid=True)
c.parts[-1].art = sunburst
c.dial('m', MC + MN * .06, MN, .515, 'head', num=.17, place=.76, crest=False, centre=False, rim=.08, deep=.045, cracks=False)
for n in ('m_h', 'm_m'):                                                  # the head sits where the axle would be: instead of two hands there are twelve
    c.parts = [q for q in c.parts if q.w[1][0] != n]
    del c.bones[n], c.axes[n]
c.bone('fan', MC + MN * .02, MC + MN * .2, 'head')
c.bone('rays', MC + MN * .02, MC + MN * .2, 'fan')
c.axes['rays'] = -MN
for i in range(12):
    q = hand(.96 if i % 3 == 0 else .74, 'blade', .05, 1.0 if i % 3 == 0 else 1.05, eye=False)
    c.add(board(q.move(0, 0, .54).rot(y=30 * i), MC - MN * .05, MN), 'rays')
fl = [(r * math.sin(math.radians(q)), r * math.cos(math.radians(q))) for i in range(12) for q, r in ((30 * i, .58), (30 * i + 10, .62), (30 * i + 15, 1.04), (30 * i + 20, .62))]
c.add(board(fresh(extrude(fl, .035, .008)), MC - MN * .085, MN).use('metal').surface('smooth').brush(lambda t: guilloche(copper(t), t.x, t.z, t.soft(.52 - np.hypot(t.x, t.z)), 24, .3, .5, 1.4, .006).paint(BRASS, t.band(np.hypot(t.x, t.z), .55, .05))), 'rays')

# ---------------------------------------------------------------- head: a lion's helm
H0 = A(0, -1.15, 1.90)
MAPLE = '#c98d55'


def face(t):
    walnut(t, 'y', .8, lo='#4a2217', mid='#7c4328', hi='#a9663d')
    x, y, z = t.wx, t.wy - H0[1], t.wz - H0[2]
    m = smoothstep(-y - np.abs(x) * .25, .24, .30) * t.soft(z + .16 + .0 * x)   # the muzzle a shade lighter
    t.paint(t.ramp(z, [(-.24, '#8f5433'), (.0, MAPLE)]), m * .9)
    n = smoothstep(-y, .44, .47) * t.soft(.115 - np.abs(x) - np.maximum(.01 - z, 0) * .95) * t.soft(z + .11) * t.soft(.075 - z)
    t.paint('#1c1530', n)                                                 # a dark nose
    for q in (0, 1, 2):                                                   # three lines sweep back over the cheek
        k = t.soft(.011 - np.abs(z + .035 + q * .05 + (y + .1) * (.10 + q * .16))) * smoothstep(np.abs(x), .10, .14) * smoothstep(y, -.42, -.34) * smoothstep(-y, .0, .06)
        t.paint(BRASS, k).raise_(.006, k)
    b = t.soft(.018 - np.abs(z + .195 - (y + .3) * .16)) * smoothstep(-y, .02, .08)
    t.paint(BRASS, b).raise_(.008, b)
    t.paint('#1c0a1e', t.soft(-.215 - z + (y + .3) * .16))


hd = tube([H0 + A(0, .22, .05), H0, H0 + A(0, -.17, -.005), H0 + A(0, -.31, -.05), H0 + A(0, -.44, -.065), H0 + A(0, -.53, -.075)], [(.28, .26), (.345, .295), (.32, .255), (.265, .20), (.245, .175), (.17, .12)], 32, 6)
c.add(hd.use('bone').surface('smooth').brush(face), 'head')
c.bone('jaw', H0 + A(0, .0, -.16), H0 + A(0, -.5, -.27), 'head')


def chin(t):
    walnut(t, 'y', .8, lo='#4a2217', mid='#7c4328', hi='#a9663d')
    t.paint('#1c0a1e', t.soft(t.n[:, 2] - .45, .06))
    t.paint(BRASS, t.band(t.n[:, 2], .30, .20) * .95)


c.add(tube([H0 + A(0, .06, -.20), H0 + A(0, -.18, -.262), H0 + A(0, -.35, -.300), H0 + A(0, -.475, -.300)], [(.28, .135), (.265, .125), (.225, .115), (.13, .075)], 24, 5).use('bone').surface('smooth').brush(chin), 'jaw')
c.fangs([H0 + A(.245, -.24, -.19), H0 + A(.235, -.37, -.205), H0 + A(.18, -.49, -.21), H0 + A(.06, -.545, -.205)], [.07, .08, .20, .07, .06], 'head', mirror=True)
c.fangs([H0 + A(.20, -.30, -.215), H0 + A(.16, -.42, -.21), H0 + A(.06, -.47, -.215)], [.07, .15, .06], 'jaw', down=-1., mirror=True)
c.slit(H0 + A(.198, -.292, .098), (.52, -.80, .30), .056, slant=18)
bw = tube([H0 + A(.035, -.42, .075), H0 + A(.14, -.325, .165), H0 + A(.27, -.14, .235), H0 + A(.36, .08, .30), H0 + A(.42, .34, .42)], [(.026, .026), (.052, .040), (.058, .044), (.044, .034), (.004, .004)], 12, 6)
c.add(bw.use('metal').surface('smooth').brush(brass), 'head', mirror=True)
ns = tube([H0 + A(0, -.515, .035), H0 + A(0, -.36, .125), H0 + A(0, -.18, .225), H0 + A(0, .04, .285)], [(.045, .012), (.062, .022), (.095, .028), (.05, .015)], 14, 5)
c.add(ns.use('metal').surface('smooth').brush(brass), 'head')
c.gem(H0 + A(0, -.155, .262), (0, -.55, .83), .19, 'head', up=(0, -1, 0))
ear = fresh(plate([(-.10, 0), (.10, 0), (.125, .10), (.085, .19), (0, .225), (-.085, .19), (-.125, .10)], .05, .03, 3, 2))
c.add(board(ear, H0 + A(.265, -.03, .175), unit((.45, -.75, .35)), unit((.72, .30, .62))).use('bone').surface('smooth').brush(lambda t: walnut(t, 'z', lo='#4a2217', mid='#7c4328', hi='#a9663d')), 'head', mirror=True)
c.gem((0, -1.105, 1.36), (0, -.95, -.30), .34, 'chest')

# ---------------------------------------------------------------- tail with a blade, the key
TL = [(0, 1.02, 1.22), (0, 1.32, 1.18), (.04, 1.62, 1.28), (.10, 1.84, 1.54), (.14, 1.90, 1.86), (.14, 1.80, 2.14)]
tl = c.chain('tail', TL, 'hips')
c.add(tube(TL, [.085, .066, .056, .048, .042, .036], 14, 6).use('metal').surface('smooth').brush(copper), bones=tl, power=5)
d = unit((-.02, -.50, .86))
c.add(board(hand(.80, 'blade', .06, 1.25, eye=False), A(*TL[-1]) - d * .04, (1, 0, 0), d), tl[-1])
c.key('key', (.24, .66, 1.44), (.62, .30, .72), .40, 'hips', up=(0, 1, 0))

# ---------------------------------------------------------------- legs in armour
def limb(t):
    walnut(t, 'z', figure=(np.where(np.abs(t.n[:, 0]) > .5, t.wy - np.sign(t.wy) * .55, t.wx), t.wz, 0, .7), lit=False)
    k = t.soft(.56 - t.wz)
    t.paint(t.ramp(t.n[:, 2] * .5 - t.n[:, 1] * .5, [(-.7, BRASS_LO), (0, BRASS), (.7, BRASS_HI)]), k)       # bracers
    for z in (.555, .30):
        t.paint(COPPER, t.band(t.wz, z, .045)).raise_(.010, t.band(t.wz, z, .045))
    light(t, .72)


def paw(t):
    walnut(t, 'y', lit=False, lo='#4a2217', mid='#7c4328', hi='#a9663d')
    y = t.wy - np.where(t.wy < 0, -.74, .72)
    t.paint(t.ramp(t.n[:, 2], [(-1, STEEL_LO), (0, STEEL), (1, STEEL_HI)]), t.soft(-y - .315 - .0 * t.x))
    light(t, .75)


def foot(x, y, b):
    g = [tube([(0, .08, .15), (0, -.04, .13), (0, -.16, .10)], [(.12, .13), (.15, .125), (.13, .09)], 18, 4)]
    for k in (-1.5, -.5, .5, 1.5):
        g.append(tube([(.075 * k, -.08, .10), (.088 * k, -.21, .115), (.094 * k, -.31, .085), (.098 * k, -.40, .055), (.10 * k, -.47, .004)], [.062, .068, .056, .036, .003], 10, 4))
    f = fuse(g, .016, 3, 2600)
    c.add(fresh(f).move(x, y, 0).use('bone').surface('smooth').brush(paw), b, mirror=True)


c.leg('fore', (.36, -.62, 1.26), (.56, -.50, .74), (.54, -.72, .22), [(.23, .31), (.215, .26), .15, .14, .115], 'chest', paint=limb, sides=20)
c.leg('hind', (.26, .66, 1.18), (.50, .40, .72), (.48, .74, .22), [(.21, .32), (.21, .27), .14, .115, .10], 'hips', paint=limb, sides=20)
foot(.54, -.74, 'fore3.L'); foot(.48, .72, 'hind3.L')
c.armour((.63, -.56, 1.26), unit((.92, -.18, .34)), .66, .80, 'fore1.L', up=(0, .15, 1), bulge=.20)
c.armour((.50, .56, 1.12), unit((.94, .10, .30)), .50, .62, 'hind1.L', up=(0, .2, 1), bulge=.18, lozenge=False)
c.base = {'hips': dict(rot=(2, 0, 7), loc=(0, 0, -.05)), 'chest': (3, 0, -5), 'neck': (0, 0, -4), 'head': (0, 0, -10)}
c.feet = {'fore.L': (.04, -.36, 0), 'fore.R': (0, .10, 0), 'hind.L': (.02, .24, 0), 'hind.R': (-.02, -.16, 0)}

c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), 1.3, .14, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -2.05, 1.35), (0, -1, 0), 1.15, .14)
c.fx_ring('fx_hit', (0, -3.6, 1.3), (0, -1, 0), .8, .14)
c.fx_sparks('fx_spark', (0, -3.6, 1.3), 1.05, 9, .11)
for i, q in enumerate((-.30, 0, .30)):
    c.fx_arc(f'fx_claw{i}', (.1 + q, -2.9, 1.25), (1, 0, 0), .62, .95, -80, 80)
c.ready()

# ================================================================ movement
HM, G = [], ['mane']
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
       {0: {**b(), **hd_(), 'fan': dict(scale=1)}, 12: {**b(.20, -.12, 3, 0, 8), **hd_(2), 'fan': dict(scale=1.16)}, 17: {**b(.18, -.10, 3, 0, 7), **hd_(0), 'fan': dict(scale=1.10)}, 48: {**b(.18, -.10, 3, 0, 7), **hd_(0), 'fan': dict(scale=1.10)}, 58: {**b(0, .02, -1), **hd_(-4), 'fan': dict(scale=1)}, 66: {**b(), **hd_(), 'fan': dict(scale=1)}}, wag((0, 0, 0), (16, 6, 10), (48, 6, 10), (66, 0, 0)),
       c.show('fx_wall', (10, .2), (15, 1.1), (18, 1.), (47, 1.), (53, .1)), guard=(15, 47))

c.play('summon', 86, c.run('key', {0: 0, 6: 0, 14: 180, 17: 180, 25: 360, 28: 360, 36: 540, 86: 540}), *[c.run(n, {0: -330, 38: -330, 54: 0, 86: 0}, 2) for n in HM], c.run('rays', {0: -90, 36: -90, 54: 0, 70: 0, 86: 0}, 2), c.train(G, {0: -15, 28: -15, 62: 0, 86: 0}, 3),
       {0: {**b(.05, -.42, 4, 0, 6), **hd_(26), 'fan': dict(scale=.45)}, 6: b(.05, -.42, 4, 0, 6), 14: b(.05, -.39, 4, 2, 6), 17: b(.05, -.42, 4, 0, 6), 25: b(.05, -.39, 4, -2, 6), 28: b(.05, -.42, 4, 0, 6), 36: {**b(.05, -.38, 4, 2, 6), **hd_(26), 'fan': dict(scale=.45)}, 42: {**b(.08, -.42, 5, 0, 7), **hd_(28)}, 53: {**b(0, .05, -5, 0, -4), **hd_(-8, 0, 0, 34), 'fan': dict(scale=1.18)}, 66: {**b(0, .02, -4, 0, -3), **hd_(-6, 0, 0, 30), 'fan': dict(scale=1.06)}, 76: {**b(0, -.03, 1), **hd_(3), 'fan': dict(scale=1)}, 86: {**b(), **hd_()}},
       wag((0, -14, 16), (40, -14, 16), (54, 8, -8), (70, 0, 6), (86, 0, 0)), c.show('fx_ring', (53, .4), (64, 1.6), (72, 2.0), (77, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='attack', frame=37, yaw=32, pitch=2, zoom=1.12))
