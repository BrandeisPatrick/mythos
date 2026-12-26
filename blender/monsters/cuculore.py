"""Cuculore, Herald of the Little Door: a cuckoo clock that walks. The house is the shell, the bird on its spring is the head, pine cones for weights."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('cuculore', 'Cuculore, Herald of the Little Door', H=1.75, role='small', attribute='WIND', type='Machine Bird', level=4, atk=1700, defense=1300, accent='#ffcf70', range='melee', reach=3.3,
          lore='For ninety years it told the village when to wake. One morning it opened the little door, looked at the hour, and went out to tell the rest of the world.')
c.bone('body', (0, 0, .62), (0, 0, 1.0), 'root')

# ---------------------------------------------------------------- the house
W = [(-.35, .56), (.35, .56), (.41, 1.02), (.0, 1.50), (-.41, 1.02)]


def wall(t):
    walnut(t, 'z', figure=(t.x, t.z, .0, .50))
    side = smoothstep(np.abs(t.n[:, 0]), .5, .8)
    for z in (.60, .985):                                                 # brass fillets round the house
        b = t.band(t.z, z, .034) * np.maximum(side, smoothstep(np.abs(t.n[:, 1]), .6, .9) * (z < .7))
        t.paint(BRASS, b).raise_(.006, b).light(.3, t.band(t.z, z + .008, .010) * b)
    d = rbox(t.y, t.z - .79, .40, .24, .05)                               # a sunk panel on each flank, the sign in it
    t.shade(.5, t.soft(.012 - np.abs(d)) * side, '#5a1f24').raise_(-.008, t.soft(d) * side)
    sign(t, t.y, t.z - .79, .20, BRASS, side)
    back = smoothstep(t.n[:, 1], .5, .8)
    r = np.hypot(t.x, t.z - .96)
    t.paint(NIGHT, t.soft(.17 - r) * back).paint(BRASS, t.band(r, .175, .026) * back).raise_(.006, t.band(r, .175, .03) * back)


c.add(extrude(W, .62, .018).use('bone').surface('smooth').brush(wall), 'body')
O = spline([(-.70, .93), (-.55, .985), (-.36, 1.16), (0, 1.60)], 5)
I = O + A(.055, -.075)
I[-1] = (0, 1.49)
roof = np.vstack([O, O[-2::-1] * [-1, 1], I[:-1] * [-1, 1], I[::-1]])


def shingles(t):
    top = smoothstep(t.n[:, 2], .15, .4)
    v = np.abs(t.x) * 1.28
    r, rim, k = t.scales(t.y, -v, .135, 1.15)
    t.paint(t.ramp(v / .9, [(0, '#e39468'), (.5, COPPER), (1, '#b0603f')]))
    t.shade(.20, k * top).shade(.75, rim * top, '#5a1a2a').light(.18, smoothstep(r, .6, .95) * top).raise_(.012, r * top)
    e = np.maximum(smoothstep(np.abs(t.n[:, 1]), .6, .9), 1 - smoothstep(t.n[:, 2], -.3, .1))
    t.paint(WALNUT_LO, e)
    f = smoothstep(np.abs(t.n[:, 1]), .6, .9)
    t.paint(BRASS, f * .95).light(.3, f * t.band(t.n[:, 2], 0, 2) * 0)
    q = np.maximum(t.band(np.abs(t.y), .455, .05), t.band(np.abs(t.x), 0, .06)) * top
    t.paint(BRASS, q).raise_(.008, q)
    light(t, .9, band=0)


c.add(extrude(roof, .96, .016).move(0, -.02, 0).use('bone').surface('smooth').brush(shingles), 'body')
c.dial('d', (0, -.315, .80), (0, -1, .0), .235, metal=brass, cracks=True, num=.19)

# ---------------------------------------------------------------- the little door: a dark arch, two shutters, and what lives behind it
DZ = 1.205
arch_ = [(-.135, -.14), (.135, -.14), (.135, .03), (.095, .115), (0, .155), (-.095, .115), (-.135, .03)]
c.add(extrude([(x * 1.22, z * 1.2 + .005) for x, z in arch_], .05, .014).move(0, -.312, DZ).use('metal').surface('smooth').brush(brass), 'body')
c.add(extrude(arch_, .05, .004).move(0, -.322, DZ).use('bone').surface('smooth').brush(lambda t: t.paint(t.ramp(t.z, [(DZ - .14, '#5a1c3a'), (DZ + .14, '#1c0d2a')]))), 'body')
c.bone('shut', (0, -.345, DZ - .15), (0, -.60, DZ - .15), 'body')          # the little door folds down and is his balcony
leaf_ = extrude([(x * 1.02, z * 1.02 + .15) for x, z in arch_], .032, .009)
c.add(fresh(leaf_).rot(x=90).move(0, -.345, DZ - .15).use('bone').surface('smooth').brush(lambda t: walnut(t, 'z', .8).paint(BRASS, t.soft(.020 + np.abs(t.x) * 0 - np.abs(rbox(t.x, t.z - .14, .22, .24, .09) - .02)))), 'shut')

NECK = [(0, -.26, DZ - .01), (0, -.37, DZ + .01), (0, -.48, DZ + .05), (0, -.58, DZ + .11), (0, -.66, DZ + .17)]
nk = c.chain('neck', NECK, 'body')
c.bone('head', NECK[-1], (0, -.95, DZ + .22), nk[-1])
c.bone('beak', (0, -.86, DZ + .20), (0, -1.04, DZ + .15), 'head')
p = spline(NECK, 12)
q = np.linspace(0, 1, 121)
pp = np.stack([np.interp(q, np.linspace(0, 1, len(p)), p[:, k]) for k in range(3)], 1)
tt = np.gradient(pp, axis=0); tt /= np.linalg.norm(tt, axis=1)[:, None]
s_ = A(1, 0, 0); u_ = np.cross(tt, s_)
w = 2 * np.pi * 7.5 * q
coil = pp + .078 * (np.cos(w)[:, None] * s_ + np.sin(w)[:, None] * u_)
c.add(tube(coil, .019, 8, 1).use('metal').surface('smooth').brush(steel), bones=nk, power=6)
h0 = A(0, -.76, DZ + .235)


def plume(t):
    night(t)
    y, z = t.wy - h0[1], t.wz - h0[2]
    f = smoothstep(-y * .8 - z * .62 + np.abs(t.wx) * .12, .040, .056)       # the white mask runs down the throat
    r, rim, k = t.scales(np.arctan2(t.wx, z + .3) * .55, -y + z * .3, .075)
    t.shade(.55, rim * (1 - f), '#1a0a40').light(.16, k * (1 - f)).raise_(.006, r * (1 - f))
    t.paint(t.ramp(z, [(-.2, '#e2cdbf'), (.05, ENAMEL)]), f)
    t.paint(BRASS, t.band(-y * .8 - z * .62 + np.abs(t.wx) * .12, .040, .016))


head = tube([h0 + (0, .24, -.12), h0 + (0, .15, -.06), h0, h0 + (0, -.12, .0), h0 + (0, -.21, -.035)], [.075, .135, .185, .145, .055], 24, 6).use('bone').surface('smooth').brush(plume)
c.add(head, 'head')
crest = join([leaf(l, .085, .028, .012, .6, -.35).rot(x=a).move(0, y, z) for l, a, y, z in ((.27, -28, -.04, .14), (.25, -58, .06, .11), (.20, -84, .13, .05))])
c.add(crest.move(*h0).use('metal').surface('smooth').brush(steel), 'head')
bk = tube([h0 + (0, -.17, -.005), h0 + (0, -.29, .000), h0 + (0, -.44, -.075)], [(.085, .075), (.055, .045), (.004, .004)], 14, 5)
c.add(bk.use('metal').surface('smooth').brush(copper), 'head')
bk = tube([h0 + (0, -.15, -.065), h0 + (0, -.26, -.075), h0 + (0, -.36, -.115)], [(.070, .035), (.045, .024), (.004, .004)], 12, 5)
c.add(bk.use('metal').surface('smooth').brush(copper), 'beak')
c.eye(h0 + (.140, -.105, .050), (.80, -.55, .22), .050)

# ---------------------------------------------------------------- wheels on the roof, the key in the gable, weights and pendulum
for q, s in ((1, 'l'), (-1, 'r')):
    n = unit((q * .775, 0, .632))
    c.geardial(s + '1', A(q * .315, .10, 1.225) + n * .070, n, .27, 24, thick=.05, cracks=False, num=.2, up=(0, -.0, 1))
    c.mesh(s + '2', s + '1', -98 if q > 0 else 98, 9, spokes=3, thick=.055, metal=copper, inlay=ENAMEL)
c.key('key', (0, .30, .96), (0, 1, 0), .30)
fin = hand(.30, 'hour', .035, 1.5)
c.add(fin.move(0, -.47, 1.60), 'body')
for q, s in ((1, '.L'), (-1, '.R')):
    c.bone('cone' + s, (q * .57, .05, .93), (q * .57, .05, .5), 'body')


def cone(t):
    r, rim, k = t.scales(t.around(), t.z, .075)
    t.paint(t.ramp(t.z, [(-.16, '#8a4a2c'), (.12, '#d98a5c')])).shade(.7, rim, '#4a1428').light(.25, smoothstep(r, .6, .95)).raise_(.012, r)
    light(t, .85)


g = fresh(lathe([(0, -.17), (.05, -.14), (.085, -.06), (.088, .02), (.055, .10), (.02, .13), (0, .135)], 18, 4))
c.add(g.move(.57, .05, .49).use('bone').surface('smooth').brush(cone), 'cone.L', mirror=True)
c.add(tube([(.57, .05, .95), (.57, .05, .60)], .013, 6, 1).use('metal').surface('smooth').brush(lambda t: brass(t).shade(.5, t.stripes(t.wz, .06, .4))), 'cone.L', mirror=True)
c.bone('bob', (0, -.05, .58), (0, -.05, .2), 'body')
g = tube([(0, -.05, .58), (0, -.05, .30)], .014, 8, 1) + disc([(0, .03), (.05, .026), (.09, 0), (.05, -.026), (0, -.03)], 28, 3).move(0, -.05, .27)
c.add(fresh(g).use('metal').surface('smooth').brush(brass), 'bob')

# ---------------------------------------------------------------- legs of a bird
def shank(t):
    walnut(t, 'z', lit=False)
    k = smoothstep(t.wz, .335, .325)
    t.paint(t.ramp(t.n[:, 2], [(-1, BRASS_LO), (.2, BRASS), (1, BRASS_HI)]), k)
    t.paint(BRASS, t.band(t.wz, .35, .03)).raise_(.006, t.band(t.wz, .35, .03))
    light(t, .7)


c.leg('leg', (.23, .03, .66), (.36, .17, .32), (.37, -.02, .075), [.125, .115, .052, .036, .04], paint=shank, toe=(0, -.2, -.02))
toes = [tube([(.37, -.02, .085), (.37 + .10 * math.sin(a), -.02 - .10 * math.cos(a), .085), (.37 + .20 * math.sin(a), -.02 - .20 * math.cos(a), .035), (.37 + .27 * math.sin(a), -.02 - .27 * math.cos(a), .005)], [.042, .038, .032, .004], 8, 3) for a in (-.55, .02, .6, 3.1)]
c.add(join(toes).use('metal').surface('smooth').brush(brass), 'leg3.L', mirror=True)

c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), .8, .10, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -.95, .95), (0, -1, 0), .80, .10)
c.fx_ring('fx_hit', (0, -3.1, 1.25), (0, -1, 0), .55, .10)
c.fx_sparks('fx_spark', (0, -3.1, 1.25), .75, 8, .08)
c.ready()

# ================================================================ movement
HM = ['d_m', 'l1_m', 'r1_m']
L1, R1 = ['l1', 'l2'], ['r1', 'r2']
WAY = [(0, 1), (0, -1)]
sw = lambda L, n, a, b, ph=0.: {f: {b: (0, a * math.sin(2 * math.pi * (n * f / L + ph)), 0)} for f in range(0, L + 1, max(2, L // (n * 8)))}
teeth = c.loop_teeth(L1)
def head(x=0, y=0, z=0, **k): return {'neck2': (x * .3, y * .3, z * .3), 'neck3': (x * .3, y * .3, z * .3), 'head': dict(rot=(x * .4, y * .4, z * .4), **k)}
def out(d, up=0., **k): return {**{f'neck{i}': dict(loc=(0, -d / 4, up / 4)) for i in (1, 2, 3, 4)}, 'head': dict(loc=(0, -d / 4, up / 4), **k)}
def reach(d, up=0., **k):
    """As out(), for the long way of the attack: the coil stays fixed in the house and only what lies before it is drawn out."""
    w_ = {'neck1': .02, 'neck2': .25, 'neck3': .33, 'neck4': .33}
    return {**{n: dict(loc=(0, -d * q, up * q)) for n, q in w_.items()}, 'head': dict(loc=(0, -d * .32, up * .32), **k)}
IN = {**{f'neck{i}': dict(loc=(0, .13, -.04)) for i in (1, 2, 3, 4)}, 'head': dict(loc=(0, .12, -.05), scale=.5)}
REST = {**{f'neck{i}': dict(loc=(0, 0, 0)) for i in (1, 2, 3, 4)}, 'head': dict(loc=(0, 0, 0), scale=1.)}
SHUT, OPEN = {'shut': (-90, 0, 0)}, {'shut': (0, 0, 0)}

c.play('idle', 120, *[c.ticks(b, 120, 6, 60) for b in HM], c.train(L1, {0: 0, 120: teeth}, 5), c.train(R1, {0: 0, 120: -teeth}, 5), sw(120, 2, 16, 'bob'), sw(120, 2, 5, 'cone.L', .1), sw(120, 2, 5, 'cone.R', .1),
       {0: {}, 20: head(), 25: head(4, 14, 34), 50: head(4, 14, 34), 55: head(0, -8, -30), 84: head(0, -8, -30), 90: {**head(), 'beak': (0, 0, 0)}, 96: {**head(-10), 'beak': (22, 0, 0)}, 104: {**head(-10), 'beak': (22, 0, 0)}, 110: {'beak': (0, 0, 0)}, 120: head()},
       {0: {}, 30: {'body': dict(loc=(0, 0, -.018), rot=(0, 1.5, 0))}, 60: {'body': dict(loc=(0, 0, 0))}, 90: {'body': dict(loc=(0, 0, -.018), rot=(0, -1.5, 0))}, 120: {}}, loop=True)

H, L = 36, 72
hop = {0: 0, 24: 0, 29: 1, 34: 1, 56: 1, 60: .5, 65: 0}
step = lambda d: {'leg.L': {0: (0, 0, 0), 25: (0, 0, 0), 29: (0, -.55 * d, .20), 34: (0, -d - .12, 0), 54: (0, -d - .12, 0), 59: (0, -.5 * d, .14), 64: (0, 0, 0), L: (0, 0, 0)}, 'leg.R': {0: (0, 0, 0), 24: (0, 0, 0), 28: (0, -.5 * d, .18), 33: (0, -d + .12, 0), 56: (0, -d + .12, 0), 61: (0, -.5 * d, .12), 66: (0, 0, 0), L: (0, 0, 0)}}
c.play('attack', L, *[c.run(b, {0: 0, 12: 120, 34: 1440, 56: 1440, L: 1440}, 2) for b in HM], c.train(L1, {0: 0, 10: -2, 34: 22, 56: 24, L: 24}, 2), c.train(R1, {0: 0, 10: 2, 34: -22, 56: -24, L: -24}, 2),
       {0: REST | OPEN, 9: REST | OPEN, 13: IN | OPEN, 16: SHUT, 28: SHUT | IN, 31: OPEN | IN, 33: {**reach(.55, -.04, scale=1.), 'beak': (34, 0, 0)}, H: {**reach(1.50, -.34, scale=1.12), 'beak': (30, 0, 0)}, H + 2: {**reach(2.05, -.42, scale=1.16), 'beak': (0, 0, 0)}, H + 4: {**reach(1.90, -.30, scale=1.1), 'beak': (0, 0, 0)}, H + 7: reach(.95, .10, scale=1.), H + 8: OPEN | IN, H + 10: {'shut': (-62, 0, 0)}, H + 12: OPEN | IN, H + 15: {**out(.52, .20, scale=1.06), 'beak': (32, 0, 0)}, H + 18: {**out(.24, .10, scale=1.), 'beak': (0, 0, 0)}, H + 21: {**out(.44, .17, scale=1.04), 'beak': (28, 0, 0)}, H + 25: {**out(.08, .03, scale=1.), 'beak': (0, 0, 0)}, H + 30: out(.05, .02, scale=1.), L: REST | OPEN},   # he bites, the spring snatches him home so hard that he bounces out again, twice: cuckoo, cuckoo
       {0: {}, 14: {'body': dict(loc=(0, .10, -.17), rot=(-7, 0, 0))}, 24: {'body': dict(loc=(0, .16, -.21), rot=(-12, 0, 0))}, 29: {'body': dict(loc=(0, -.45, .16), rot=(4, 0, 0))}, H: {'body': dict(loc=(0, -.98, -.13), rot=(11, 0, 0))}, H + 3: {'body': dict(loc=(0, -1.02, -.15), rot=(13, 0, 0))}, H + 9: {'body': dict(loc=(0, -.80, -.02), rot=(-10, 0, 0))}, H + 13: {'body': dict(loc=(0, -.86, -.12), rot=(3, 0, 0))}, H + 18: {'body': dict(loc=(0, -.80, -.06), rot=(-1, 0, 0))}, 60: {'body': dict(loc=(0, -.40, .05), rot=(-3, 0, 0))}, 66: {'body': dict(loc=(0, 0, -.05))}, L: {}},
       {0: {}, 24: {'cone.L': (-14, 0, 0), 'cone.R': (-14, 0, 0), 'bob': (-12, 0, 0)}, H + 1: {'cone.L': (34, 0, 0), 'cone.R': (34, 0, 0), 'bob': (30, 0, 0)}, H + 9: {'cone.L': (-30, 0, 0), 'cone.R': (-30, 0, 0), 'bob': (-30, 0, 0)}, H + 16: {'cone.L': (16, 0, 0), 'cone.R': (16, 0, 0), 'bob': (16, 0, 0)}, 62: {'cone.L': (12, 0, 0), 'cone.R': (12, 0, 0), 'bob': (10, 0, 0)}, L: {}},
       c.show('fx_hit', (H - 1, .3, (0, -1.1, -.3)), (H + 6, 1.25, (0, -1.1, -.3)), (H + 12, 1.55, (0, -1.1, -.3)), (H + 16, .01, (0, -1.1, -.3))), c.show('fx_spark', (H, .3, (0, -1.1, -.3)), (H + 7, 1.2, (0, -1.1, -.3)), (H + 13, .5, (0, -1.1, -.3))), ik=step(1.0), hit=H)

c.play('defend', 64, *[c.run(b, {0: 0, 12: 60, 46: 60, 64: 0}) for b in HM], c.train(L1, {0: 0, 12: 2, 46: 2, 64: 0}, 4), c.train(R1, {0: 0, 12: -2, 46: -2, 64: 0}, 4),
       {0: REST | OPEN, 5: REST, 10: IN | OPEN, 13: SHUT, 45: SHUT | IN, 49: OPEN | IN, 55: out(.12, .04), 64: REST | OPEN},
       {0: {}, 11: {'body': dict(loc=(0, .06, -.26), rot=(9, 0, 0))}, 15: {'body': dict(loc=(0, .06, -.23), rot=(7, 0, 0))}, 44: {'body': dict(loc=(0, .06, -.24), rot=(7, 0, 0))}, 54: {'body': dict(loc=(0, 0, .02), rot=(-2, 0, 0))}, 64: {}},
       c.show('fx_wall', (9, .2), (14, 1.12), (17, 1.), (44, 1.), (50, .1)), guard=(14, 45))

c.play('summon', 78, c.run('key', {0: 0, 6: 0, 14: 180, 17: 180, 25: 360, 28: 360, 36: 540, 78: 540}), *[c.run(b, {0: -330, 36: -330, 50: 0, 78: 0}, 2) for b in HM], c.train(L1, {0: -18, 28: -18, 60: 0, 78: 0}, 3), c.train(R1, {0: 18, 28: 18, 60: 0, 78: 0}, 3),
       {0: IN | SHUT, 47: IN | SHUT, 50: OPEN | IN, 54: {**out(.42, .30, rot=(-22, 0, 0), scale=1.1), 'beak': (34, 0, 0)}, 62: {**out(.30, .26, rot=(-20, 0, 0), scale=1.05), 'beak': (30, 0, 0)}, 68: {**REST, 'beak': (0, 0, 0)}, 78: REST},
       {0: {'body': dict(loc=(0, 0, -.33))}, 6: {'body': dict(loc=(0, 0, -.33))}, 14: {'body': dict(loc=(0, 0, -.31), rot=(0, 5, 0))}, 17: {'body': dict(loc=(0, 0, -.33))}, 25: {'body': dict(loc=(0, 0, -.30), rot=(0, -5, 0))}, 28: {'body': dict(loc=(0, 0, -.33))}, 36: {'body': dict(loc=(0, 0, -.29), rot=(0, 5, 0))}, 41: {'body': dict(loc=(0, 0, -.33))}, 50: {'body': dict(loc=(0, 0, .05), rot=(-5, 0, 0))}, 60: {'body': dict(loc=(0, 0, .02), rot=(-4, 0, 0))}, 78: {}},
       c.show('fx_ring', (50, .4), (60, 1.7), (68, 2.1), (72, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='attack', frame=34, yaw=38, pitch=12, zoom=1.1))
