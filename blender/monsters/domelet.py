"""Domelet, Gate Breaker: Pachycephalosaurus. A dome of solid bone over a small stubborn face, a broad pelvis, long shins, a stiff tail."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#96703a', '#c09858', '#dcbb82', '#ead4a6')

m = Dino('domelet', 'Domelet, Gate Breaker', role='small', attribute='EARTH', level=4, atk=1700, defense=1400, accent='#ffc04a', range='melee', reach=3.6,
         lore='A sea shell lies in the amber of his brow, and nobody has told him that the sea is gone. He knocks at every gate to ask. Not one of them was ever closed again.')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .22, 1.02), (0, -.06, 1.05), 'root')
m.bone('chest', (0, -.06, 1.05), (0, -.36, 1.14), 'hips')
m.bone('neck', (0, -.40, 1.18), (0, -.56, 1.40), 'chest')
m.bone('head', (0, -.58, 1.44), (0, -1.0, 1.40), 'neck')
m.bone('jaw', (0, -.62, 1.355), (0, -.98, 1.27), 'head')
TAIL = [(0, .40, 1.03), (0, .68, 1.03), (0, .98, 1.02), (0, 1.28, 1.02), (0, 1.58, 1.03), (0, 1.92, 1.06)]
tail = m.chain('tail', TAIL, 'hips')
m.chain('arm', [(.20, -.36, 1.00), (.27, -.24, .80), (.23, -.43, .68)], 'chest', '.L')
m.bone('hand.L', (.23, -.43, .68), (.215, -.52, .62), 'arm2.L')

leg = Leg(m, 'leg', 'hips', (.17, .22, .98), (.255, -.05, .66), (.25, .26, .34), (.25, .10, .075), [(.17, .21), (.15, .19), (.115, .13), .098, .095, .072, .050, .046, .055],
          [(.335, -.11, 0), (.245, -.17, 0), (.155, -.10, 0)], .042, .085, thigh_top=(.13, .24, 1.06))
eye = Eye(m, (.118, -.800, 1.452), (.86, -.50, .10), .058, turn=10)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([(0, -.60, 1.46), (0, -.52, 1.36), (0, -.42, 1.19), (0, -.20, 1.07), (0, .02, 1.02), (0, .24, 1.03), *TAIL[1:]],
             [(.125, .125), (.145, .155, .16), (.195, .195, .22), (.260, .225, .27), (.270, .215, .265), (.235, .20, .20), (.150, .145), (.105, .11), (.072, .078), (.044, .048), .010], k=.06, bones=None)
shape = Limb(spine.path[1:], spine.rad[1:], k=.10, bones=['neck', 'chest', 'hips', *tail[1:]])
arm = Limb([(.15, -.36, 1.06), (.22, -.31, .92), (.27, -.24, .80), (.25, -.34, .73), (.23, -.43, .685)], [.085, .066, .048, .042, .032], k=.07, bones=['arm1.L', 'arm2.L'], up=(0, -1, 0))
hand = Ell((.225, -.465, .660), (.034, .046, .030), k=.03, bones=['hand.L'])
FING = [((.255, -.545, .625), .018), ((.222, -.560, .612), .019), ((.190, -.535, .618), .017)]
fingers = [Limb([(.225, -.465, .660), (V(*p) + V(.225, -.465, .660)) / 2 + V(0, -.01, .012), p], [r * 1.1, r, r * .85], k=.02, bones=['hand.L']) for p, r in FING]
skull = Ell((0, -.70, 1.46), (.155, .22, .125), k=.07, bones=['head'])
dome = Ell((0, -.735, 1.545), (.160, .208, .150), rot=(-12, 0, 0), k=.045, bones=['head'])
snout = Limb([(0, -.78, 1.42), (0, -.93, 1.385), (0, -1.045, 1.335), (0, -1.075, 1.30)], [(.125, .085, .07), (.082, .068, .05), (.050, .045, .035), (.026, .02, .03)], k=.06, bones=['head'], up=(0, -.3, .95))
cheek = Limb([(.105, -.62, 1.40), (.115, -.75, 1.375), (.075, -.90, 1.345)], [.052, .045, .03], k=.05, bones=['head'])
brow = Limb([(.085, -.895, 1.475), (.166, -.80, 1.515), (.180, -.68, 1.520), (.12, -.55, 1.50)], [.026, .036, .038, .035], k=.03, bones=['head'])
KN = [(.095, -.500, 1.500, .036), (.150, -.560, 1.492, .036), (.182, -.640, 1.490, .032), (.030, -.475, 1.500, .036), (.062, -.955, 1.465, .020), (.040, -1.005, 1.430, .017)]
knobs = [Ell(p[:3], p[3], k=.026, bones=['head']) for p in KN]
nos = Ell((.050, -1.020, 1.372), (.016, .024, .012), rot=(20, 0, -20), k=.012, bones=['head'], cut=True)
gape = Limb([(0, -.60, 1.325), (0, -.85, 1.318), (0, -1.10, 1.272)], [(.075, .03, .05), (.062, .026, .05), (.035, .015, .05)], k=.015, bones=['head'], cut=True)
trunk = [shape, skull, dome, snout]
body = Body(shape, skull, snout, dome, *two(arm, hand, *fingers, *leg.prims, cheek, brow, *knobs, *eye.flesh()), *two(*eye.hole()), *two(nos), gape)
at_head = lambda p: smoothstep((V(0, -.60, 1.42) - p) @ unit(V(0, 1, -.25)), -.03, .08)
parts = skin(body, .046, [(.0165, (-.4, -1.3, 1.1), (.4, -.50, 1.95), lambda p: (V(0, -.52, 1.42) - p) @ unit(V(0, 1, -.35))),
                          (.023, (0, -.35, -.05), (.6, .4, .49)), (.021, (.15, -.7, .51), (.45, -.08, .92))], tau=.03, rigid=[('head', at_head)])

jaw = Limb([(0, -.60, 1.345), (0, -.78, 1.315), (0, -.93, 1.285), (0, -1.035, 1.262)], [(.095, .035, .055), (.085, .024, .046), (.055, .020, .036), (.022, .018, .02)], k=.03, bones=['jaw'], up=(0, .15, 1))
jbody = Body(jaw, Ell((0, -.66, 1.31), (.10, .10, .04), k=.04, bones=['jaw']), Limb([(0, -.70, 1.355), (0, -.95, 1.312)], [(.055, .022, .02), (.035, .014, .02)], k=.02, bones=['jaw'], cut=True))
jparts = skin(jbody, .014, tau=.03)
limbs = [arm, leg.thigh, *leg.toes]


def beak(t, y, z=9):
    return t.edge(-t.wy + (t.wz - 1.33) * .3, y, .006, .008, .05) * (t.wz < 1.445)


def hide(t):
    h = Hide(t, spine, trunk, limbs)
    h.base(line=.60)
    at = smoothstep(-t.wy, .50, .62) * (t.wz > 1.2)
    b = 1 - at
    h.pebbles(.036, b * (1 - smoothstep(h.b, .55, .75)) * .8, .002)
    h.dapples(.21, .056, '#6e4220', 5, 6, 66, b * (h.s > .45), vary=.55)
    h.bosses([(0, .125, .030), (17, .125, .024)], TAWNY, 2, .010, b * (h.s > .3) * (h.s < 2.3))
    h.belly(.085, 142, b)
    h.rings(leg.thigh, .10, .42, UMBER, .52, .98)
    h.rings(spine, .13, .5, UMBER, .72, 1.0)
    h.light(.14)
    # the head: quiet, with the mask, a horny beak and the painted dome
    c = t.ramp(t.wz, [(1.28, SAND), (1.34, TAWNY), (1.44, CHESTNUT), (1.55, BARK)])
    t.paint(c, at * (1 - h.limb))
    h.pebbles(.030, at * .7, .0015, 3)
    h.mask(eye.at, (.05, -1.02, 1.375), (.1, -.42, 1.36), .040)
    r = (t.w - V(0, -.735, 1.555).astype(np.float32)) @ np.array(dome.M, np.float32) / V(.165, .215, .165).astype(np.float32)
    rr = np.linalg.norm(r, axis=1)
    up = np.degrees(np.arccos(np.clip(r[:, 2] / np.maximum(rr, 1e-6), -1, 1))) / 78
    on = (1 - smoothstep(rr, 1.10, 1.22)) * (t.wz > 1.46)
    t.paint(UMBER, (1 - smoothstep(up, 1.0, 1.25)) * on * .9)
    for p in KN:
        for sg in (1, -1):
            d = np.linalg.norm(t.w - V(p[0] * sg, p[1], p[2]).astype(np.float32), axis=1) / p[3]
            t.shade(.5, np.exp(-((d - 1.35) / .25) ** 2), '#3a140c').paint(t.ramp(d, [(.5, SAND), (1.1, '#a5673a')]), 1 - smoothstep(d, 1.1, 1.3))
    k = beak(t, .985)
    t.paint(t.ramp(-t.wy, [(.98, '#6b4a34'), (1.08, HORN)]), k).raise_(.004, k)
    inside = (t.wz < 1.350) * (h.x < .075) * (t.n[:, 2] < -.3) * (t.wy < -.64) * (t.wz > 1.295) * (h.limb < .5) * at
    t.paint(MOUTH, inside)
    nn = np.linalg.norm((t.w * [np.sign(t.wx), 1, 1][0] if False else np.stack([h.x, t.wy, t.wz], 1)) - V(.050, -1.020, 1.372).astype(np.float32), axis=1)
    t.shade(.85, 1 - smoothstep(nn, .012, .024), '#160806')
    e = np.linalg.norm(np.stack([h.x, t.wy, t.wz], 1) - eye.at.astype(np.float32), axis=1) / eye.R
    t.paint(UMBER, (1 - smoothstep(e, .95, 1.18)) * at)


def under(t):
    t.paint(t.ramp(t.wz, [(1.24, CREAM), (1.31, SAND)]))
    k = beak(t, .965)
    t.paint(HORN, k)
    top = smoothstep(t.n[:, 2], .1, .4) * (np.abs(t.wx) < .068)
    t.paint(MOUTH, top)
    t.paint(TONGUE, top * t.soft(.030 - np.abs(t.wx), .006) * (t.wy > -.93))


m.hide(parts, hide)
m.hide(jparts, under)
R3 = V(.176, .226, .178)
g = ball(1, 40, 24, sharp=180)
g.p0 = g.v * R3
g.v = (g.v * R3) @ np.array(dome.M).T + V(0, -.735, 1.558)
g.dense = 2.0


def resin(t):
    """The dome: polished amber, and in it, seen from above, an old coiled shell."""
    up = np.degrees(np.arccos(np.clip(t.z / R3[2], -1, 1)))
    r = np.radians(up) * .19
    k = r / np.maximum(np.hypot(t.x, t.y), 1e-5)
    x, y = t.x * k, t.y * k                                                # rolled out flat from the crown
    amber(t, 1 - smoothstep(up, 50, 112), x, y, .34, 3, cut_in(ammonite(x, y + .015, .155), .012), .7)
    t.paint(UMBER, t.band(up, 97, 6, 2)).paint(CREAM, t.band(up, 103, 6, 2)).paint(UMBER, t.edge(up, 106, 2))


m.add(g.paint('#ffffff').use('gem').surface('smooth').brush(resin), 'head')
eye.add()
leg.add()
for p, r in FING:
    d = unit(V(*p) - V(.225, -.465, .66))
    m.add(claw([V(*p) - d * .01, V(*p) + d * .02, V(*p) + d * .045 + V(0, .008, -.008)], [r * .75, r * .6, r * .1], sides=9, res=3), 'hand.L', mirror=True)
teeth(m, 'head', [(.052, -.97, 1.325), (.080, -.86, 1.345), (.085, -.72, 1.352)], 7, lambda u: .018, .32, True)

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR']
base = {b: (0, 0, z) for b, z in zip(tail, (1, 2, 3, 3, 3, 2))}
torn(m, 'fx_torn', .55, 5, ahead=-.9); torn(m, 'fx_torn2', .5, 5, ahead=.6, seed=3)
dust(m, 'fx_dust', .55, 7)
dust(m, 'fx_dust2', .45, 6)
sweep(m, 'fx_hit', (0, -1.35, 1.0), .34, .62, 20, 160, CREAM, .7, (62, 0, 0))
mo = Motion(m, base, LEGS, [(tail, 5.0, 3.0, .6)])
K0 = lambda: Keys(m, (0, .1, 1.0))


def idle(f):
    w = 2 * math.pi * f / 90
    return {'hips': dict(loc=(.012 * math.sin(w), 0, .012 * math.sin(2 * w)), rot=(0, 1.2 * math.sin(w), 0)), 'chest': (1.6 * math.sin(2 * w - .5), 0, 0), 'neck': (2 * math.sin(2 * w - 1), 0, 5 * math.sin(w - .4)),
            'head': (-2 * math.sin(2 * w - 1.3), 4 * math.sin(w - .8), 9 * math.sin(w - .6)), 'jaw': (1.5 + 1.5 * math.sin(2 * w), 0, 0), **both('arm1', 4 * math.sin(2 * w - .8)), **both('arm2', -5 * math.sin(2 * w - 1)),
            **{b: (1.2 * math.sin(2 * w - .5 * i), 0, 4 * math.sin(w - .4 * i)) for i, b in enumerate(tail)}}


K = K0()
for f, a in ((30, 0), (33, 1), (34, 1), (38, 0), (72, 0), (75, 1), (76, 1), (80, 0)):
    K.put(f, eye.shut(a))
IDLE = mo.clip('idle', 90, K, live=idle, loop=True)

# attack: he scrapes, lowers the dome, runs three steps and breaks the gate
K, HIT = K0(), 33
K.body(9, 0, .16, -.05, -6); K.body(16, 0, .24, -.16, 8); K.body(19, 0, .22, -.17, 9); K.body(24, 0, -.45, -.08, 16); K.body(29, 0, -1.25, -.06, 18); K.body(HIT, 0, -1.85, -.10, 14); K.body(35, 0, -1.72, -.02, 2); K.body(39, 0, -1.44, -.03, -9); K.body(43, 0, -1.40, -.12, 2); K.body(48, 0, -1.36, -.07, 0); K.body(52, 0, -.95, -.02, 1); K.body(60, 0, -.25, -.02, 0); K.body(66, 0, 0, 0, 0)
K.at(9, neck=(-10, 0, 0), head=(-6, 0, 0), jaw=(10, 0, 0), chest=(-4, 0, 0)); K.at(17, neck=(26, 0, 0), head=(38, 0, 0), jaw=(0, 0, 0), chest=(6, 0, 0))
K.at(29, neck=(30, 0, 0), head=(44, 0, 0), chest=(6, 0, 0)); K.at(HIT, neck=(20, 0, 0), head=(36, 0, 0), chest=(8, 0, 0)); K.at(35, neck=(6, 0, 0), head=(16, 0, 0), chest=(0, 0, 0)); K.at(39, neck=(-8, 0, 0), head=(-8, 0, 0), jaw=(8, 0, 0))
for f, r in ((42, 20), (45, -22), (48, 19), (51, -14), (54, 8), (58, 0)):                 # his own skull rings: he shakes it off
    K.at(f, neck=(2, r * .35, r * .4), head=(2, r, r * .8), jaw=(6 if f < 54 else 0, 0, 0))
K.at(62, neck=(0, 0, 0), head=(0, 0, 0))
K.plant(5, 'R'); K.plant(9, 'R', -.10, .14, 0, 10, 14); K.plant(12, 'R', -.12, .01); K.plant(16, 'R', .16, .0, 0, 10, -10)
K.step(19, 25, 'R', .16, -.95, .24, 34); K.step(23, 29, 'L', 0, -1.70, .26, 36); K.plant(28, 'R', -.95, 0, 0, 14, -14); K.step(28, HIT, 'R', -.95, -2.15, .24, 34); K.plant(HIT + 1, 'L', -1.70); K.plant(HIT + 1, 'R', -2.15); K.step(HIT + 1, HIT + 7, 'R', -2.15, -1.70, .14, 14); K.step(HIT + 4, HIT + 10, 'L', -1.70, -1.20, .12, 14)
K.step(47, 53, 'L', -1.20, -.70, .14, 12); K.step(50, 56, 'R', -1.70, -.60, .16, 12); K.step(55, 61, 'L', -.70, 0, .14, 12); K.step(58, 65, 'R', -.60, 0, .12, 10)
for f, x in ((9, 14), (17, 34), (29, 40), (HIT, 10), (40, 4), (56, 0)):
    K.put(f, both('arm1', x)); K.put(f, both('arm2', -x * .8))
K.chain(17, tail, (5, 4, 3, 1, 0, 0)); K.chain(29, tail, (-4, -3, -2, 0, 0, 0)); K.chain(HIT + 3, tail, (-10, -8, -5, -3, 0, 0)); K.chain(50, tail, 0)
for f, a in ((10, 0), (16, .45), (30, .5), (32, 1), (36, 1), (42, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 72, K, hit=HIT)
tip = W[HIT]['head'][0] @ (V(0, -.80, 1.70) - m.bones['head'][0]) + W[HIT]['head'][1]
print('dome at the blow', np.round(tip, 2))
mo.clip('attack', 72, K, hit=HIT, fx=[dict(bone='fx_torn', start=11, peak=15, hold=16, end=24, loc=(-.25, .15, 0)), dict(bone='fx_torn2', start=HIT, peak=HIT + 4, hold=HIT + 5, end=HIT + 14, loc=(0, -2.15, 0)),
        dict(bone='fx_hit', start=HIT - 1, peak=HIT + 3, hold=HIT + 5, end=HIT + 12, loc=tuple(tip - V(0, -1.35, 1.0)), scale=1.25)])

# defend: he plants both feet, turns the dome to the blow and takes it
K = K0()
for f, y, z, p in ((6, .06, .03, -4), (13, .02, -.22, 12), (26, .02, -.23, 12), (30, .16, -.27, 15), (38, .04, -.22, 12), (48, .02, -.22, 12), (56, 0, .02, -2), (63, 0, 0, 0)):
    K.body(f, 0, y, z, p)
K.at(6, neck=(-10, 0, 0), head=(-8, 0, 0)); K.at(13, neck=(24, 0, 0), head=(34, 0, 0), chest=(5, 0, 0)); K.at(27, neck=(24, 0, 0), head=(34, 0, 0)); K.at(30, neck=(10, 0, 0), head=(26, 0, 0), jaw=(4, 0, 0)); K.at(38, neck=(25, 0, 0), head=(35, 0, 0), jaw=(0, 0, 0)); K.at(48, neck=(24, 0, 0), head=(34, 0, 0), chest=(5, 0, 0)); K.at(57, neck=(-4, 0, 0), head=(-6, 0, 0), jaw=(10, 0, 0), chest=(0, 0, 0))
K.step(5, 12, 'L', 0, -.22, .12, 10, 0, .08); K.step(6, 13, 'R', 0, .20, .10, 10, 0, .08); K.plant(49, 'L', -.22, 0, .08); K.plant(49, 'R', .20, 0, .08); K.step(50, 58, 'L', -.22, 0, .10, 10, .08); K.step(53, 61, 'R', .20, 0, .10, 10, .08)
K.chain(13, tail, (-5, -4, -2, 0, 2, 3), (4, 5, 6, 6, 6, 6)); K.chain(30, tail, (6, 5, 4, 2, 0, 0)); K.chain(48, tail, (-5, -4, -2, 0, 2, 3)); 
for f, a in ((7, 0), (13, .5), (28, .5), (30, 1), (36, .5), (48, .5), (56, 0)):
    K.put(f, eye.shut(a))
mo.clip('defend', 66, K, guard=(13, 48), fx=[dict(bone='fx_dust', start=11, peak=16, hold=17, end=25), dict(bone='fx_dust2', start=28, peak=33, hold=34, end=42, loc=(0, .1, 0))])

# summon: he comes in with his head low, stamps, shakes the dome and looks up
K, SL = K0(), 60
K.body(0, 0, .50, -.16, 16); K.body(12, 0, .10, -.12, 12); K.body(20, 0, -.02, -.20, 10); K.body(28, 0, 0, -.06, 0); K.body(38, 0, .02, .04, -8); K.body(50, 0, 0, 0, 0)
for f, n, h in ((0, 26, 40), (20, 28, 40), (27, 14, 16), (38, -12, -16), (44, -10, -12), (54, 0, 0)):
    K.at(f, neck=(n, 0, 0), head=(h, 0, 0))
for f, r in ((22, 0), (25, 14), (28, -14), (31, 9), (34, -5), (37, 0)):
    K.put(f, {'neck': (14 - (f - 25) * 1.6, r * .5, r * .5), 'head': (18 - (f - 25) * 2.4, r, r * .6)})
K.at(36, jaw=(4, 0, 0)); K.at(41, jaw=(24, 0, 0)); K.at(46, jaw=(20, 0, 0)); K.at(53, jaw=(0, 0, 0)); K.at(0, jaw=(0, 0, 0))
K.step(0, 9, 'L', .50, 0, .18, 24); K.step(8, 20, 'R', .20, 0, .30, 22); K.plant(0, 'R', .20)
K.chain(0, tail, (4, 3, 2, 0, 0, 0)); K.chain(20, tail, (-8, -6, -4, -2, 0, 0)); K.chain(38, tail, (8, 5, 2, 0, -3, -4)); K.chain(52, tail, 0)
for f, a in ((0, .5), (20, .5), (24, 1), (36, 1), (40, .3), (52, 0)):
    K.put(f, eye.shut(a))
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL), fx=[dict(bone='fx_dust', start=19, peak=25, hold=26, end=35, loc=(-.25, 0, 0), scale=1.2)])

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=42, yaw=42, pitch=10, zoom=1.2)
