"""Spinarok, Tide Tyrant: Spinosaurus aegyptiacus. A sail taller than a man on the spines of its back, the snout of a crocodile with a rosette of teeth, fore
limbs with hooked claws, short hind legs, and a tail like an oar (found in 2020)."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#6a2408', '#ac4812', '#d6762c', '#ecb06e')

m = Dino('spinarok', 'Spinarok, Tide Tyrant', role='ace', attribute='WATER', level=8, atk=3100, defense=1900, accent='#ff9a3a', range='melee', reach=5.1,
         lore='The shoal in his sail set out before there were kings. When it stands above the flood, the river halts to learn which way it is to run.')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hips', (0, .58, 1.70), (0, .10, 1.68), 'root')
m.bone('chest', (0, .10, 1.68), (0, -.72, 1.70), 'hips')
m.bone('neck', (0, -.86, 1.76), (0, -1.24, 2.04), 'chest')
m.bone('neck2', (0, -1.24, 2.04), (0, -1.56, 2.34), 'neck')
m.bone('head', (0, -1.60, 2.42), (0, -3.00, 2.24), 'neck2')
m.bone('jaw', (0, -1.76, 2.28), (0, -3.00, 2.10), 'head')
TAIL = [(0, 1.00, 1.66), (0, 1.48, 1.58), (0, 1.98, 1.50), (0, 2.50, 1.45), (0, 3.04, 1.44), (0, 3.66, 1.48)]
tail = m.chain('tail', TAIL, 'hips')
m.chain('arm', [(.38, -.76, 1.50), (.60, -.48, 1.10), (.54, -.88, .86)], 'chest', '.L')
m.bone('hand.L', (.54, -.88, .86), (.52, -1.08, .70), 'arm2.L')
leg = Leg(m, 'leg', 'hips', (.33, .56, 1.56), (.53, .10, 1.06), (.51, .60, .54), (.51, .36, .12), [(.33, .48), (.30, .41), (.215, .26), .180, .165, .120, .098, .092, .108],
          [(.71, .00, 0), (.52, -.12, 0), (.33, .00, 0)], .078, .15, k=.16, thigh_top=(.24, .58, 1.76), hallux=(.37, .56, 0))
eye = Eye(m, (.178, -1.975, 2.510), (.84, -.50, .18), .072, turn=14)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([(0, -1.70, 2.46), (0, -1.50, 2.30), (0, -1.18, 2.00), (0, -.80, 1.76), (0, -.25, 1.66), (0, .20, 1.66), (0, .60, 1.72), *TAIL],
             [(.205, .20, .20), (.215, .235, .25), (.275, .29, .34), (.39, .35, .48), (.49, .40, .58), (.47, .40, .54), (.40, .38, .42), (.29, .33, .34), (.20, .265, .27), (.135, .20, .20), (.088, .14, .14), (.058, .10, .10), (.040, .060, .060)], k=.18, bones=None)
shape = Limb(spine.path, spine.rad, k=.18, bones=['neck2', 'neck', 'chest', 'hips', *tail])
upper = Limb([(0, -1.68, 2.49), (0, -1.92, 2.485), (0, -2.20, 2.420), (0, -2.52, 2.345), (0, -2.80, 2.290), (0, -3.02, 2.262), (0, -3.15, 2.240)],
             [(.205, .170, .165), (.200, .150, .155), (.125, .125, .110), (.092, .095, .080), (.080, .078, .066), (.112, .086, .072), (.080, .062, .055)], k=.10, bones=['head'], up=(0, -.18, .98))
cheek = Ell((.150, -1.80, 2.40), (.085, .19, .135), rot=(-8, 0, 6), k=.11, bones=['head'])
brow = Limb([(.085, -2.24, 2.535), (.150, -2.10, 2.595), (.195, -1.96, 2.622), (.185, -1.78, 2.615)], [.026, .044, .050, .042], k=.045, bones=['head'])
comb = Limb([(0, -2.46, 2.440), (0, -2.26, 2.575), (0, -2.08, 2.645), (0, -1.92, 2.625)], [(.022, .040), (.030, .062), (.030, .066), (.024, .04)], k=.045, bones=['head'])
nos = Ell((.072, -2.500, 2.405), (.024, .056, .022), rot=(12, 0, -8), k=.024, bones=['head'], cut=True)
gape = Limb([(0, -1.82, 2.285), (0, -2.15, 2.275), (0, -2.50, 2.235), (0, -2.82, 2.198), (0, -3.24, 2.155)], [(.160, .040, .13), (.115, .038, .13), (.082, .034, .13), (.072, .032, .13), (.095, .028, .13)], k=.03, bones=['head'], cut=True, up=(0, -.14, .99))
arm = Limb([(.30, -.74, 1.62), (.48, -.66, 1.36), (.60, -.48, 1.10), (.58, -.70, .96), (.54, -.88, .86)], [.215, .165, .118, .110, .080], k=.15, bones=['arm1.L', 'arm2.L'], up=(0, -1, 0))
FING = [((.620, -1.110, .665), .042), ((.525, -1.170, .640), .044), ((.425, -1.080, .675), .046)]
fingers = [Limb([(.54, -.88, .86), (V(*p) + V(.54, -.88, .86)) / 2 + V(0, -.03, .03), p], [r_ * 1.25, r_, r_ * .85], k=.045, bones=['hand.L']) for p, r_ in FING]
trunk = [shape, upper, cheek]
body = Body(shape, upper, comb, *two(*leg.prims, arm, *fingers, cheek, brow, *eye.flesh()), *two(*eye.hole()), *two(nos), gape)
cut = lambda p: (V(0, -1.58, 2.38) - p) @ unit(V(0, 1, -.15))
parts = skin(body, .084, [(.031, (-.6, -3.5, 1.9), (.6, -1.2, 3.0), cut), (.040, (0, -.35, -.05), (1.1, .95, .76)), (.038, (.36, -1.4, .5), (.95, -.25, 1.26))], tau=.065,
             rigid=[('head', lambda p: smoothstep(cut(p), -.07, .13) * smoothstep(p[:, 2], 1.70, 2.08))])
jaw = Limb([(0, -1.72, 2.300), (0, -2.02, 2.215), (0, -2.36, 2.165), (0, -2.72, 2.125), (0, -2.98, 2.100), (0, -3.10, 2.095)], [(.165, .090, .13), (.130, .050, .115), (.088, .042, .080), (.072, .038, .066), (.096, .036, .062), (.070, .030, .045)], k=.05, bones=['jaw'], up=(0, -.12, .99))
jbody = Body(jaw, Limb([(0, -1.98, 2.285), (0, -2.40, 2.220), (0, -3.04, 2.150)], [(.086, .045, .044), (.054, .035, .036), (.046, .030, .026)], k=.026, bones=['jaw'], cut=True))
jparts = skin(jbody, .028, tau=.05)
limbs = [leg.thigh, arm, *leg.toes, *fingers]


def hide(t):
    h = Hide(t, spine, trunk, limbs, .13)
    h.base(line=.60)
    at = smoothstep(cut(t.w.astype(float)), -.08, .10) * (t.wz > 1.95)
    b = 1 - at
    x = np.stack([h.x, t.wy, t.wz], 1)
    h.pebbles(.070, b * (1 - smoothstep(h.b, .6, .8)) * .9, .004)
    # the crocodile's bars: broad, broken, low on the flank and tail
    m1 = h.stripes(.52, 122, .46, '#1c0c06', 9, .10, .06, b * smoothstep(h.s, .35, .6) * (h.s < 4.7), .5, start=26, amount=.88, limbs=smoothstep(t.wz, 1.15, 1.40) * (t.wy > -.1))
    h.bosses([(30, .26, .058), (62, .30, .050)], TAWNY, 5, .016, b * (h.s > .5) * (1 - smoothstep(h.s, 4.4, 4.9)) * (1 - m1 * .7), .6)
    h.belly(.15, 138, b)
    h.rings(leg.thigh, .20, .44, UMBER, .42, .80)
    h.rings(arm, .15, .40, UMBER, .42, .92)
    h.rings(spine, .24, .5, UMBER, .86, 1.0)
    h.light(.12)
    t.shade(.30, smoothstep(t.wz, .45, .06) * h.limb, '#4a1f10')
    # head
    t.paint(t.ramp(t.wz + (t.wy + 2.1) * .20, [(2.27, SAND), (2.35, TAWNY), (2.46, CHESTNUT), (2.60, BARK)]), at)
    t.paint(t.ramp(t.wy, [(-3.1, '#9a5c30'), (-2.5, CHESTNUT), (-2.1, BARK)]), at * smoothstep(t.n[:, 2], .15, .75) * .85)
    h.pebbles(.048, at * .85, .003, 3)
    h.mask(eye.at, (.07, -2.500, 2.405), (.2, -1.42, 2.36), .062)
    c = (1 - smoothstep(comb(x.astype(float))[0], .006, .030)) * at * smoothstep(t.wz + (t.wy + 2.1) * .3, 2.53, 2.56)
    t.paint(t.ramp(t.wy, [(-2.46, OCHRE), (-2.2, '#c8541f'), (-1.95, BRICK)]), c)
    lipz = 2.262 + np.interp(-t.wy, [1.8, 2.15, 2.5, 2.82, 3.2], [.055, .045, .005, -.030, -.065])
    lip = np.exp(-((t.wz - lipz - .010) / .020) ** 2) * at * (t.wy < -1.95) * (h.x > .04)
    u = np.abs((t.wy / .075) % 1 - .5) * 2
    t.light(.35, lip, CREAM).shade(.5, lip * smoothstep(u, .78, 1), '#6a2a1a').raise_(.005, lip * (1 - u ** 4))
    sp, _ = t.spots(.075, .010, 6, 'w', .004, .5)                               # the pores of a snout that feels fish in dark water
    t.paint(UMBER, sp * at * smoothstep(-t.wy, 2.55, 2.75) * (t.n[:, 2] > -.2) * .55)
    inside = smoothstep(-t.n[:, 2], .10, .30) * (t.wy < -1.86) * (t.wz < lipz + .045) * at * (h.x < .17)
    t.paint(MOUTH, inside).paint(GUM, inside * smoothstep(h.x, .035, .055))
    hinge_paint(t, x, h, at, eye, (.072, -2.500, 2.405), (.024, .056, .022))


def under(t):
    t.paint(t.ramp(t.wz + (t.wy + 2.1) * .11, [(2.10, CREAM), (2.18, SAND), (2.27, TAWNY)]))
    top = smoothstep(t.n[:, 2], .10, .35) * (t.wy < -1.88)
    t.paint(GUM, top)
    w = np.interp(-t.wy, [1.95, 2.4, 3.05], [.080, .048, .040])
    t.paint(MOUTH, top * t.soft(w - np.abs(t.wx), .006)).paint(TONGUE, top * t.soft(w * .62 - np.abs(t.wx), .006) * (t.wy > -2.75))


m.hide(parts, hide)
m.hide(jparts, under)
eye.add()
leg.add()
for p, r_ in FING:
    d = unit(V(*p) - V(.54, -.88, .86))
    big = 1.35 if p[0] < .5 else 1.0
    m.add(claw([V(*p) - d * .03, V(*p) + d * .06 * big, V(*p) + d * .13 * big + V(0, .02, -.03), V(*p) + d * .17 * big + V(0, .075, -.085) * big], [r_ * .85 * big, r_ * .75 * big, r_ * .45 * big, r_ * .06], sides=12, res=4), 'hand.L', mirror=True)
swell = lambda *p: (lambda u: float(np.interp(u, [q[0] for q in p], [q[1] for q in p])))
teeth(m, 'head', [(.028, -3.165, 2.205), (.088, -3.080, 2.200), (.094, -2.94, 2.208), (.070, -2.74, 2.222), (.078, -2.46, 2.250), (.105, -2.14, 2.290)], 12,
      swell((0, .070), (.12, .125), (.24, .100), (.34, .050), (.55, .085), (.75, .070), (1, .045)), .22, True, .06, .04)
teeth(m, 'jaw', [(.024, -3.110, 2.125), (.076, -3.030, 2.125), (.080, -2.90, 2.135), (.062, -2.68, 2.155), (.074, -2.38, 2.200), (.100, -2.10, 2.250)], 11,
      swell((0, .060), (.14, .115), (.26, .085), (.38, .045), (.6, .070), (1, .040)), .22, False, .04, .05)

# ---------------------------------------------------------------- the sail, and the fins that make an oar of the tail
back = lambda y: float(np.interp(y, *zip(*sorted((float(p[1]), float(p[2] + r_[1])) for p, r_ in zip(spine.c, spine.r)))))
under_ = lambda y: float(np.interp(y, *zip(*sorted((float(p[1]), float(p[2] - r_[2])) for p, r_ in zip(spine.c, spine.r)))))
SAIL = [(-.92, -1.02, .03), (-.80, -.94, .44), (-.62, -.76, .92), (-.36, -.46, 1.22), (-.06, -.12, 1.36), (.24, .24, 1.40), (.54, .62, 1.26), (.80, .96, .94), (1.02, 1.22, .52), (1.20, 1.38, .06)]
sail = sheet(body, [(0, y, back(y) - .06 - .05 * (y < -.7)) for y, _, _ in SAIL], [(0, q, back(y) + H) for y, q, H in SAIL], .115, 12, .16, .15)
k = smoothstep(sail.v[:, 1], -1.1, 1.3)                                    # it bends as one bow between chest and hips, and never with the neck
sail.w = ('fixed', ['chest', 'hips'], np.column_stack([1 - k, k]))


def sail_paint(t):
    """Between the spines the skin is amber, and in it swims a shoal that has been on its way for a hundred million years."""
    L, k = t.x, t.y
    LL = float(L.max())
    H = np.interp(L / LL, np.linspace(0, 1, len(SAIL)), [q[2] for q in SAIL]) + .06
    y = k * H
    shoal = np.full(len(L), -.05, np.float32)
    for cx, cy, size, a in ((.62, .42, .50, .25), (1.18, .80, .66, .16), (1.72, .46, .44, -.05), (1.12, .30, .36, .10), (1.62, .92, .34, .02), (.98, 1.16, .28, .14)):
        u, v = L - cx, y - cy
        c, s = math.cos(a), math.sin(a)
        shoal = np.maximum(shoal, fish(u * c - v * s, u * s + v * c, size))
    heart = smoothstep(k, .03, .42) * (1 - .75 * smoothstep(k, .72, .98)) * smoothstep(np.minimum(L, LL - L), .05, .45)
    amber(t, heart, L, y, 1.0, 12, cut_in(shoal, .035), .7, PALE)
    rib = np.abs((L / .30 + .12 * np.sin(k * 3)) % 1 - .5) * 2
    spine_ = smoothstep(rib, .84, .97) * (1 - cut_in(shoal, .02) * .8)
    t.shade(.60, spine_ * (1 - .5 * k), '#4a1206').raise_(.010, smoothstep(rib, .6, 1))
    t.paint(BRICK, t.edge(bow_ := k + .03 * np.cos(L / .30 * 2 * np.pi), .885, .012) * .92).paint(UMBER, t.band(bow_, .875, .022, .006)).paint(CREAM, t.edge(k, .968, .008) * .9)
    t.paint(UMBER, 1 - smoothstep(k - .03 * np.sin(L * 9), .02, .13))


m.add(sail.use('gem').brush(sail_paint))
FIN = [(1.36, .02), (1.62, .20), (1.95, .33), (2.35, .38), (2.75, .34), (3.10, .26), (3.38, .16), (3.56, .04)]
top_fin = sheet(body, [(0, y, back(y) - .035) for y, _ in FIN], [(0, y + .10 + .10 * H, back(y) + H) for y, H in FIN], .060, 7, .10, .13)
low_fin = sheet(body, [(0, y, under_(y) + .035) for y, _ in FIN[1:]], [(0, y + .08 + .10 * H, under_(y) - H * .62) for y, H in FIN[1:]], .055, 6, .10, .13)


def fin_paint(t):
    L, k = t.x, t.y
    amber(t, smoothstep(k, .05, .5) * (1 - .7 * smoothstep(k, .75, 1)), L, k * .3, .6, 14, None, .8, PALE)
    rib = np.abs((L / .22) % 1 - .5) * 2
    t.shade(.55, smoothstep(rib, .80, .97), '#4a1206').raise_(.007, smoothstep(rib, .6, 1))
    t.paint(BRICK, t.edge(k, .80, .03) * .9).paint(CREAM, t.edge(k, .94, .02) * .85).paint(UMBER, 1 - smoothstep(k, .03, .16))


for g in (top_fin, low_fin):
    m.add(g.use('gem').brush(fin_paint))

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR']
base = {'jaw': (2, 0, 0), **{b: (0, 0, z) for b, z in zip(tail, (4, 7, 9, 10, 9, 7))}}
for n in range(3):
    dust(m, f'fx_dust{n}', .85, 8)
sweep(m, 'fx_hit', (0, -3.8, 1.7), .85, 1.30, 30, 150, CREAM, .6, (15, 0, 0))
sweep(m, 'fx_claw', (.35, -2.7, 1.0), .75, 1.15, -40, 100, SAND, .6, (70, 0, -30))
mo = Motion(m, base, LEGS, [(tail, 3.6, 2.2, .7)])
K0 = lambda: Keys(m, (0, .3, 1.7))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)


def idle(f):
    w = 2 * math.pi * f / 108
    return {'hips': dict(loc=(.030 * math.sin(w), 0, .018 * math.sin(2 * w)), rot=(0, 1.2 * math.sin(w), 0)), 'chest': (1.0 * math.sin(2 * w - .5), 0, .8 * math.sin(w)), 'neck': (1.6 * math.sin(2 * w - 1), 0, 4 * math.sin(w - .4)), 'neck2': (1.2 * math.sin(2 * w - 1.2), 0, 4 * math.sin(w - .6)),
            'head': (-2 * math.sin(2 * w - 1.4), 3 * math.sin(w - .8), 6 * math.sin(w - .7)), 'jaw': (2 + 2 * math.sin(2 * w - .3), 0, 0), **both('arm1', 4 * math.sin(2 * w - .8)), **both('arm2', -5 * math.sin(2 * w - 1.1)),
            **{b: (1.0 * math.sin(2 * w - .5 * i), 0, 6 * math.sin(w - .5 * i)) for i, b in enumerate(tail)}}


K = K0()
for f, a in ((36, 0), (40, 1), (42, 1), (47, 0), (84, 0), (88, 1), (89, 1), (94, 0)):
    K.put(f, eye.shut(a))
IDLE = mo.clip('idle', 108, K, live=idle, loop=True)

# attack: one long step with a hooked claw from the side, then the jaws close where the claw has opened
K, HIT = K0(), 40
K.body(10, 0, .18, .05, -7, 0, 14); K.body(17, 0, .24, .02, -8, 0, 20); K.body(26, 0, -.70, -.14, 6, 0, -14); K.body(33, 0, -1.10, -.10, 2, 0, -4); K.body(HIT, 0, -1.60, -.18, 9, 0, 0); K.body(45, 0, -1.62, -.17, 8, 0, 3); K.body(53, 0, -1.45, -.06, 1, 0, 0); K.body(64, 0, -.80, -.03, 0); K.body(76, 0, -.10, -.01, 0); K.body(84)
K.at(10, neck=(-8, 0, 0), neck2=(-6, 0, 0), head=(6, 0, 0), jaw=(8, 0, 0)); K.at(18, neck=(-12, 0, -6), neck2=(-8, 0, -6), head=(10, 0, -8), jaw=(14, 0, 0)); K.at(27, neck=(-4, 0, 6), neck2=(-10, 0, 6), head=(8, 0, 6), jaw=(20, 0, 0)); K.at(35, neck=(2, 0, 2), neck2=(-6, 0, 0), head=(-8, 6, 0), jaw=(36, 0, 0))
K.at(HIT, neck=(10, 0, 0), neck2=(8, 0, 0), head=(-8, 6, 0), jaw=(1, 0, 0)); K.at(44, neck=(8, 0, -4), neck2=(6, 0, -4), head=(-10, -10, -8), jaw=(0, 0, 0)); K.at(49, neck=(6, 0, 4), neck2=(4, 0, 4), head=(-4, 8, 7), jaw=(2, 0, 0)); K.at(58, neck=(-3, 0, 0), neck2=(-2, 0, 0), head=(0, 0, 0), jaw=(10, 0, 0)); K.at(70, neck=(0, 0, 0), neck2=(0, 0, 0), jaw=(0, 0, 0))
K.put(10, {'arm1.L': (10, -20, 10), 'arm2.L': (-10, 0, 0), **{}}); K.put(18, {'arm1.L': (0, -48, 26), 'arm2.L': (-26, 0, 0), 'hand.L': (-20, 0, 0), 'arm1.R': (16, 0, 0)}); K.put(25, {'arm1.L': (-62, -22, -26), 'arm2.L': (-20, 0, 0), 'hand.L': (0, 0, 0)}); K.put(29, {'arm1.L': (-40, 18, -44), 'arm2.L': (10, 0, 0), 'hand.L': (24, 0, 0), 'arm1.R': (8, 0, 0)}); K.put(HIT, {**both('arm1', 16), **both('arm2', -10), 'hand.L': (0, 0, 0)}); K.put(56, {**both('arm1', 0), **both('arm2', 0)})
K.step(17, 26, 'L', 0, -1.05, .34, 32); K.step(30, 38, 'R', 0, -1.95, .36, 32); K.plant(37, 'L', -1.05, 0, 0, 14, -14); K.plant(HIT + 2, 'L', -1.05, 0, 0, 22, -22); K.plant(50, 'L', -1.05)
K.step(52, 61, 'R', -1.95, -.85, .24, 14); K.step(60, 69, 'L', -1.05, 0, .22, 14); K.step(68, 78, 'R', -.85, 0, .20, 12)
K.chain(17, tail, (6, 4, 2, 0, 0, 0), (-10, -9, -8, -6, -4, 0)); K.chain(28, tail, (-6, -4, -2, 0, 2, 2), (10, 10, 8, 6, 4, 0)); K.chain(HIT + 2, tail, (-10, -8, -4, -1, 0, 0), (2, 3, 3, 3, 2, 0)); K.chain(60, tail, 0, 0)
for f, a in ((14, 0), (20, .2), (36, .35), (HIT, .8), (46, .7), (56, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 86, K, hit=HIT)
tip = W[HIT]['head'][0] @ (V(0, -3.10, 2.18) - m.bones['head'][0]) + W[HIT]['head'][1]
hand = [W[f]['hand.L'][0] @ (V(.52, -1.2, .6) - m.bones['hand.L'][0]) + W[f]['hand.L'][1] for f in (22, 25, 28, 31)]
print('jaws at the blow', np.round(tip, 2), 'claw', [tuple(np.round(q, 2)) for q in hand])
mo.clip('attack', 86, K, hit=HIT, fx=[dict(bone='fx_dust0', start=25, peak=31, hold=32, end=42, loc=foot(W, 'toe.L', 27)), dict(bone='fx_dust1', start=37, peak=43, hold=44, end=54, loc=foot(W, 'toe.R', 39)),
        dict(bone='fx_claw', start=23, peak=28, hold=29, end=36, loc=tuple(hand[2] + V(0, .5, 0) - V(.35, -2.7, 1.0))), dict(bone='fx_hit', start=HIT - 2, peak=HIT + 2, hold=HIT + 4, end=HIT + 11, loc=tuple(tip + V(0, .1, 0) - V(0, -3.8, 1.7)))])

# defend: he turns the whole sail to the enemy and hisses over his shoulder
K = K0()
S = (54, -.05, .12, .06)
for f, (yw, x, y, _), z, p, r_ in ((8, (10, 0, .04, 0), .04, -3, 0), (16, S, -.16, 0, -4), (29, S, -.17, 0, -4), (33, (56, 0, .32, 0), -.20, 0, 5), (42, S, -.15, 0, -5), (54, S, -.16, 0, -4), (72, (0, 0, 0, 0), 0, 0, 0)):
    K.body(f, x, y, z, p, r_, yw)
for a, b, l in ((4, 12, 'R'), (9, 17, 'L')):
    K.wheel(a, b, l, (0, 0, 0, 0), S, .20, 16)
for a, b, l in ((54, 63, 'R'), (61, 71, 'L')):
    K.turned(a - 1, l, *S[:3], wide=S[3]); K.wheel(a, b, l, S, (0, 0, 0, 0), .20, 16)
for f in (16, 54):
    K.at(f, neck=(8, 0, -18), neck2=(4, 0, -20), head=(4, 0, -22), jaw=(16, 0, 0)); K.chain(f, tail, (-2, 0, 0, 2, 2, 2), (-12, -10, -8, -5, -2, 0))
K.at(30, neck=(8, 0, -18), neck2=(4, 0, -20), head=(4, 0, -22), jaw=(18, 0, 0)); K.at(33, neck=(2, 0, -14), neck2=(0, 0, -16), head=(-2, 0, -18), jaw=(6, 0, 0)); K.at(42, neck=(10, 0, -18), neck2=(6, 0, -20), head=(4, 0, -22), jaw=(26, 0, 0)); K.at(71, neck=(0, 0, 0), neck2=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0)); K.chain(71, tail, 0, 0)
for f, a in ((9, 0), (16, .25), (31, .25), (33, .95), (40, .3), (54, .25), (64, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 76, K, guard=(16, 53))
mo.clip('defend', 76, K, guard=(16, 53), fx=[dict(bone='fx_dust0', start=15, peak=21, hold=22, end=32, loc=foot(W, 'toe.L', 18)), dict(bone='fx_dust1', start=32, peak=38, hold=39, end=49, loc=foot(W, 'toe.R', 34))])

# summon: first only the sail and the eyes, low as over water; then he rises under them, and the jaws open
K, SL = K0(), 66
K.body(0, 0, .20, -.62, 2); K.body(12, 0, .10, -.62, 2); K.body(28, 0, 0, .05, -4); K.body(34, 0, 0, -.05, 0); K.body(42, 0, .04, .05, -9); K.body(52, 0, .02, .02, -7); K.body(62, 0, 0, 0, 0)
for l, s_ in (('L', 1), ('R', -1)):
    K.plant(0, l, .10 * s_, 0, .12); K.plant(30 if s_ > 0 else 35, l, .10 * s_, 0, .12); K.step(30 if s_ > 0 else 35, 38 if s_ > 0 else 43, l, .10 * s_, 0, .16, 14, .12)
K.at(0, neck=(8, 0, 0), neck2=(18, 0, 0), head=(-14, 0, 0), jaw=(0, 0, 0)); K.at(12, neck=(8, 0, 6), neck2=(18, 0, 6), head=(-14, 0, 4)); K.at(27, neck=(4, 0, 0), neck2=(6, 0, 0), head=(-2, 0, 0)); K.at(41, neck=(-14, 0, 0), neck2=(-8, 0, 0), head=(-8, 0, 0), jaw=(32, 0, 0)); K.at(47, neck=(-13, 0, 4), neck2=(-8, 0, 4), head=(-8, 5, 4), jaw=(36, 0, 0)); K.at(53, neck=(-10, 0, -3), neck2=(-6, 0, -3), head=(-6, -3, -3), jaw=(28, 0, 0)); K.at(62, neck=(0, 0, 0), neck2=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.chain(0, tail, (0, 0, 0, 0, 0, 0), (6, 8, 8, 8, 6, 4)); K.chain(14, tail, (0, 0, 0, 0, 0, 0), (-8, -10, -10, -10, -8, -4)); K.chain(30, tail, (-5, -3, 0, 0, 0, 0), (4, 4, 4, 4, 2, 0)); K.chain(42, tail, (6, 4, 0, -2, -3, -3), 0); K.chain(58, tail, 0, 0)
K.put(0, {**both('arm1', 30, -20), **both('arm2', -40)}); K.put(14, {**both('arm1', 30, -20), **both('arm2', -40)}); K.put(30, {**both('arm1', 0, 0), **both('arm2', 0)}); K.put(42, {**both('arm1', -10, -26), **both('arm2', -14)}); K.put(52, {**both('arm1', -8, -22), **both('arm2', -10)}); K.put(62, {**both('arm1', 0, 0), **both('arm2', 0)})
for f, a in ((0, .7), (10, .7), (16, 0), (42, .4), (53, .4), (60, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('summon', SL, K)
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL), fx=[dict(bone='fx_dust0', start=37, peak=43, hold=44, end=54, loc=foot(W, 'toe.L', 39)), dict(bone='fx_dust1', start=42, peak=48, hold=49, end=59, loc=foot(W, 'toe.R', 44))])

# defeat: he sinks as he came, until only the sail stands, and then the eyes close
K, DL = K0(), 46
K.body(7, 0, .08, .04, -5); K.body(18, 0, 0, -.40, 5, 2); K.body(29, 0, 0, -.80, 3, 5); K.body(35, 0, 0, -.77, 2, 4); K.body(DL, 0, 0, -.82, 2, 6)
for l, y in (('L', -.26), ('R', .20)):
    a = 6 if l == 'L' else 11
    K.plant(a, l); K.plant(a + 5, l, y * .6, .10, .08, 10, 10); K.plant(a + 10, l, y, 0, .16); K.plant(DL, l, y, 0, .16)
K.at(7, neck=(-10, 0, 0), neck2=(-6, 0, 0), head=(-6, 0, 0), jaw=(24, 0, 0)); K.at(18, neck=(6, 0, 4), neck2=(10, 0, 4), head=(-4, 0, 4), jaw=(18, 0, 0)); K.at(31, neck=(16, 0, 6), neck2=(22, 0, 6), head=(-28, 5, 6), jaw=(5, 0, 0)); K.at(DL, neck=(15, 0, 6), neck2=(21, 0, 6), head=(-26, 6, 6), jaw=(2, 0, 0))
K.chain(14, tail, (6, 5, 3, 0, 0, 0)); K.chain(31, tail, (-12, -8, -2, 4, 6, 5), (4, 6, 8, 8, 6, 3)); K.chain(DL, tail, (-13, -8, -1, 5, 7, 6), (5, 7, 9, 9, 6, 3))
K.put(18, {**both('arm1', 10, -10), **both('arm2', -14)}); K.put(DL, {**both('arm1', 34, -26), **both('arm2', -46)})
for f, a in ((10, 0), (26, .5), (38, 1), (DL, 1)):
    K.put(f, eye.shut(a))
W = mo.clip('defeat', DL, K)
print('defeat: lowest of the jaw', round(float((W[DL]['jaw'][0] @ (V(0, -3.0, 2.05) - m.bones['jaw'][0]) + W[DL]['jaw'][1])[2]), 2))
mo.clip('defeat', DL, K, fx=[dict(bone='fx_dust0', start=27, peak=33, hold=35, end=45, loc=(0, 0, 0), scale=1.4)])

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=46, yaw=48, pitch=4, zoom=1.2)
