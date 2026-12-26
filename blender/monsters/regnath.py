"""Regnath, Last of the Tyrants: Tyrannosaurus rex. A deep skull with the eyes turned forward, a neck like a tree, two small fingers, and a tail that balances it all."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#0e0908', '#1c1311', '#38251e', '#7c5338')

m = Dino('regnath', 'Regnath, Last of the Tyrants', role='ace', attribute='EARTH', level=7, atk=3200, defense=1800, accent='#e0801e', range='melee', reach=4.2,
         lore='Every wound he ever took has closed in amber, and the teeth that made it stand in his crown. The herds do not listen for his roar. They listen for the birds, and for the moment when the birds have nothing more to say.')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hips', (0, .45, 2.05), (0, .0, 2.02), 'root')
m.bone('chest', (0, .0, 2.02), (0, -.75, 2.12), 'hips')
m.bone('neck', (0, -.85, 2.20), (0, -1.40, 2.66), 'chest')
m.bone('head', (0, -1.45, 2.74), (0, -2.60, 2.72), 'neck')
m.bone('jaw', (0, -1.56, 2.60), (0, -2.70, 2.44), 'head')
TAIL = [(0, .90, 2.08), (0, 1.40, 2.07), (0, 1.92, 2.05), (0, 2.46, 2.04), (0, 3.02, 2.06), (0, 3.70, 2.12)]
tail = m.chain('tail', TAIL, 'hips')
m.chain('arm', [(.36, -.84, 1.86), (.45, -.70, 1.62), (.40, -.92, 1.50)], 'chest', '.L')
m.bone('hand.L', (.40, -.92, 1.50), (.38, -1.06, 1.42), 'arm2.L')
leg = Leg(m, 'leg', 'hips', (.32, .42, 1.92), (.50, -.06, 1.28), (.49, .52, .66), (.49, .24, .13), [(.37, .56), (.34, .50), (.245, .31), .205, .195, .135, .108, .100, .115],
          [(.68, -.14, 0), (.49, -.27, 0), (.31, -.12, 0)], .090, .17, k=.18, thigh_top=(.24, .46, 2.14), hallux=(.35, .42, 0))
eye = Eye(m, (.252, -1.955, 2.950), (.80, -.58, .10), .084, turn=14)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([(0, -1.62, 2.82), (0, -1.36, 2.62), (0, -.95, 2.28), (0, -.45, 2.04), (0, .05, 2.00), (0, .50, 2.08), *TAIL],
             [(.34, .34, .33), (.40, .42, .46), (.53, .47, .60), (.61, .47, .69), (.54, .44, .56), (.45, .44, .44), (.37, .38, .40), (.265, .29, .29), (.185, .205, .20), (.120, .135, .13), (.070, .08), .016], k=.2, bones=None)
shape = Limb(spine.path, spine.rad, k=.2, bones=['neck', 'chest', 'hips', *tail])
upper = Limb([(0, -1.52, 2.83), (0, -1.84, 2.85), (0, -2.14, 2.80), (0, -2.44, 2.755), (0, -2.70, 2.71), (0, -2.83, 2.675)],
             [(.31, .29, .24), (.305, .27, .24), (.225, .255, .19), (.190, .235, .155), (.165, .200, .13), (.110, .125, .085)], k=.12, bones=['head'], up=(0, .05, 1))
cheek = Ell((.225, -1.66, 2.70), (.125, .24, .22), rot=(-12, 0, 6), k=.14, bones=['head'])
brow = Limb([(.135, -2.30, 3.015), (.205, -2.12, 3.065), (.272, -1.94, 3.075), (.280, -1.74, 3.055), (.215, -1.58, 3.03)], [.030, .056, .066, .056, .04], k=.06, bones=['head'])
ridge = Limb([(.030, -2.70, 2.905), (.036, -2.52, 2.975), (.032, -2.30, 3.035)], [.030, .040, .025], k=.045, bones=['head'])
fen = Ell((.235, -2.27, 2.80), (.045, .13, .095), rot=(6, 0, 10), k=.09, bones=['head'], cut=True)           # the soft hollow before the eye
nos = Ell((.135, -2.735, 2.780), (.032, .050, .026), rot=(24, 0, -14), k=.022, bones=['head'], cut=True)
gape = Limb([(0, -1.60, 2.565), (0, -2.05, 2.565), (0, -2.50, 2.555), (0, -2.95, 2.555)], [(.235, .055, .16), (.180, .060, .16), (.120, .055, .16), (.090, .045, .16)], k=.04, bones=['head'], cut=True)
arm = Limb([(.29, -.84, 1.98), (.40, -.80, 1.80), (.45, -.70, 1.62), (.43, -.82, 1.55), (.40, -.92, 1.50)], [.150, .105, .072, .062, .050], k=.12, bones=['arm1.L', 'arm2.L'], up=(0, -1, 0))
FING = [((.435, -1.045, 1.395), .030), ((.355, -1.050, 1.400), .029)]
fingers = [Limb([(.40, -.92, 1.50), (V(*p) + V(.40, -.92, 1.50)) / 2 + V(0, -.02, .015), p], [r_ * 1.15, r_, r_ * .85], k=.03, bones=['hand.L']) for p, r_ in FING]
trunk = [shape, upper, cheek]
body = Body(shape, upper, *two(*leg.prims, arm, *fingers, cheek, brow, ridge, *eye.flesh()), *two(fen), *two(*eye.hole()), *two(nos), gape)
cut = lambda p: (V(0, -1.42, 2.70) - p) @ unit(V(0, 1, .25))
parts = skin(body, .086, [(.032, (-.7, -3.2, 2.2), (.7, -1.0, 3.4), cut), (.048, (0, -.5, -.05), (1.1, .85, .86)), (.034, (.30, -1.2, 1.3), (.75, -.45, 1.78))], tau=.07,
             rigid=[('head', lambda p: smoothstep(cut(p), -.10, .26) * smoothstep(p[:, 2], 1.95, 2.40))])
jaw = Limb([(0, -1.50, 2.60), (0, -1.84, 2.49), (0, -2.22, 2.445), (0, -2.56, 2.445), (0, -2.78, 2.480)], [(.24, .14, .18), (.220, .075, .175), (.175, .060, .135), (.150, .055, .115), (.095, .045, .070)], k=.06, bones=['jaw'], up=(0, .1, 1))
jbody = Body(jaw, Limb([(0, -1.80, 2.590), (0, -2.20, 2.530), (0, -2.70, 2.545)], [(.140, .06, .055), (.115, .05, .050), (.080, .05, .035)], k=.035, bones=['jaw'], cut=True))
jparts = skin(jbody, .029, tau=.05)
limbs = [leg.thigh, arm, *leg.toes, *fingers]
LIP = V(0, -2.20, 2.63)


def hide(t):
    h = Hide(t, spine, trunk, limbs, .14)
    h.base(line=.60)
    at = smoothstep(cut(t.w.astype(float)), -.10, .12) * (t.wz > 2.2)
    b = 1 - at
    h.pebbles(.062, b * (1 - smoothstep(h.b, .6, .8)) * .9, .004)
    h.stripes(.66, 122, .30, '#8a2f14', 4, .14, .07, b * smoothstep(h.s, .30, .55) * (h.s < 5.1), .26, amount=.97, limbs=smoothstep(t.wz, 1.25, 1.55) * (t.wy > -.45))
    h.rings(spine, .26, .5, UMBER, .82, 1.0)
    h.bosses([(0, .20, .050), (15, .24, .042)], TAWNY, 2, .016, b * (h.s > .35) * (1 - smoothstep(h.s, 4.4, 5.0)), .6)
    h.belly(.16, 140, b)
    h.rings(leg.thigh, .24, .46, UMBER, .30, .74)
    h.light(.14)
    t.shade(.30, smoothstep(t.wz, .50, .06) * h.limb, '#4a1f10')
    # head
    x = np.stack([h.x, t.wy, t.wz], 1)
    t.paint(t.ramp(t.wz + (t.wy + 2.2) * -.06, [(2.56, SAND), (2.64, TAWNY), (2.78, CHESTNUT), (2.96, BARK)]), at)
    h.pebbles(.050, at * .85, .003, 3)
    h.mask(eye.at, (.12, -2.72, 2.775), (.2, -1.40, 2.72), .068)
    red = lambda p, r0: 1 - smoothstep(p(x.astype(float))[0], r0 * .15, r0)
    t.paint(BRICK, red(brow, .034) * at * .92).paint(BRICK, red(ridge, .030) * at * .85)
    t.light(.30, np.clip(t.n[:, 2], 0, 1) ** 3 * np.maximum(red(brow, .034), red(ridge, .03)) * at, '#ffb070')
    d, k = t.cells(.075, 7, 'w', .4)[1:]                                      # rough horny shields on nose and brow
    r_ = np.maximum(red(brow, .034), red(ridge, .030)) * at
    t.shade(.5, (1 - smoothstep(d, .02, .18)) * r_, '#4a0f0c').raise_(.007, smoothstep(d, 0, .6) * r_)
    lip = np.exp(-((t.wz - 2.605) / .020) ** 2) * at * (t.wy < -1.75) * (h.x > .06)
    u = np.abs((t.wy / .075) % 1 - .5) * 2
    t.light(.35, lip, CREAM).shade(.5, lip * smoothstep(u, .78, 1), '#6a2a1a').raise_(.006, lip * (1 - u ** 4))
    inside = smoothstep(-t.n[:, 2], .10, .30) * (t.wy < -1.62) * ((h.x < .19) | (t.wy < -1.93)) * (t.wz < 2.645) * at * (t.wz > 2.5)
    t.paint(MOUTH, inside)
    t.paint(GUM, inside * smoothstep(h.x, .07, .10))
    t.shade(.92, 1 - smoothstep(np.linalg.norm((x - V(.135, -2.735, 2.780).astype(np.float32)) / V(.032, .050, .026).astype(np.float32), axis=1), .8, 1.25), '#120604')
    e = np.linalg.norm(x - eye.at.astype(np.float32), axis=1) / eye.R
    t.paint(UMBER, (1 - smoothstep(e, 1.0, 1.25)) * at)


def under(t):
    t.paint(t.ramp(t.wz, [(2.35, CREAM), (2.47, SAND), (2.56, TAWNY)]))
    u = np.abs((t.wy / .085) % 1 - .5) * 2
    lip = np.exp(-((t.wz - 2.505) / .022) ** 2) * (t.n[:, 2] < .5) * (t.wy < -1.85)
    t.shade(.4, lip * smoothstep(u, .78, 1), '#6a2a1a').raise_(.006, lip * (1 - u ** 4))
    top = smoothstep(t.n[:, 2], .10, .35) * (t.wy < -1.62)
    t.paint(GUM, top)
    t.paint(MOUTH, top * t.soft(.12 - np.abs(t.wx) - (-t.wy - 1.8) * .055, .008))
    t.paint(TONGUE, top * t.soft(.070 - np.abs(t.wx) - (-t.wy - 1.8) * .030, .008) * (t.wy > -2.62))
    t.shade(.4, top * t.soft(.010 - np.abs(t.wx), .008), '#6a1a24')


m.hide(parts, hide)
m.hide(jparts, under)
eye.add()
leg.add()
for p, r_ in FING:
    d = unit(V(*p) - V(.40, -.92, 1.50))
    m.add(claw([V(*p) - d * .02, V(*p) + d * .03, V(*p) + d * .085 + V(0, .02, -.02)], [r_ * .75, r_ * .62, r_ * .08], sides=11, res=4), 'hand.L', mirror=True)
bell = lambda a, b, at, w: (lambda u: a + (b - a) * math.exp(-((u - at) / w) ** 2))
teeth(m, 'head', [(.034, -2.865, 2.625), (.100, -2.800, 2.615), (.148, -2.57, 2.608), (.180, -2.25, 2.608), (.215, -1.95, 2.612)], 11, bell(.055, .135, .40, .28), .22, True, .18, .06)
teeth(m, 'jaw', [(.030, -2.790, 2.515), (.085, -2.725, 2.520), (.128, -2.48, 2.510), (.152, -2.20, 2.508), (.178, -1.95, 2.530)], 10, bell(.045, .090, .30, .28), .24, False, .14, .08)

# ---------------------------------------------------------------- the crown: one crest of amber from the brow down the neck, with the teeth of his rivals in it
top = lambda y: max((float(p[2]) for g in parts for p in g.v[(np.abs(g.v[:, 0]) < .05) & (np.abs(g.v[:, 1] - y) < .05)]), default=2.5)
CR = [(-2.36, .03, .0), (-2.18, .20, .10), (-1.98, .36, .22), (-1.74, .44, .32), (-1.48, .42, .40), (-1.20, .33, .42), (-.92, .22, .36), (-.66, .11, .26), (-.44, .02, .1)]
FT = [(0, y, top(y) - .05) for y, _, _ in CR]
crest = sheet(body, FT, [(0, y + back_, z + .05 + H) for (_, y, z), (_, H, back_) in zip(FT, CR)], .090, 9, .12, .19)
yy = np.linspace(-2.6, -.2, 60)
_, names, W_ = cling(parts, np.column_stack([yy * 0, yy, np.interp(yy, [p[1] for p in FT], [p[2] for p in FT])]))
gs = np.exp(-.5 * ((yy[:, None] - yy[None]) / .16) ** 2)                    # a soft pull along the crest: it bends as one bow
W_ = gs @ W_ / gs.sum(1, keepdims=True)
crest.w = ('fixed', names, np.stack([np.interp(crest.v[:, 1], yy, W_[:, i]) for i in range(len(names))], 1))


def crown(t):
    L = t.x / float(t.x.max())
    h = np.interp(L, np.linspace(0, 1, len(CR)), [q[1] for q in CR]) + .05
    y = t.y * h
    fang = np.full(len(t.x), -.05, np.float32)
    for at_, s, lean in ((.30, .25, .15), (.46, .30, -.1), (.63, .26, .2), (.78, .16, 0)):
        u = (y - .035) / s
        x_ = t.x - at_ * float(t.x.max()) - lean * y - .10 * s * u ** 2
        fang = np.maximum(fang, np.where((u > 0) & (u < 1), .17 * s * (1 - u) ** .7 * (.75 + .25 * smoothstep(u, 0, .15)) - np.abs(x_), -.05))
    amber(t, smoothstep(t.y, .02, .40) * (1 - .55 * smoothstep(t.y, .80, 1)) * smoothstep(L, 0, .15) * (1 - smoothstep(L, .85, 1)), t.x, y, .5, 9, cut_in(fang, .022), .8, EMBER)
    rib = np.cos(t.x / .19 * 2 * np.pi)
    t.shade(.30, smoothstep(-rib, .5, 1), '#6a1e06').raise_(.008, smoothstep(rib, -.4, .7))
    t.paint(UMBER, 1 - smoothstep(t.y, .03, .12)).paint(BRICK, t.edge(t.y, .90, .03) * .9)


m.add(crest.use('gem').brush(crown))
# old wounds that healed in amber: the light of the boss
SCARS = [('head', [(.06, -2.62, 2.98), (.15, -2.52, 2.90), (.195, -2.42, 2.80), (.215, -2.30, 2.70)]), ('head', [(.03, -2.48, 3.03), (.13, -2.38, 2.97), (.20, -2.28, 2.86)]),
         ('chest', [(.42, -.62, 2.42), (.55, -.44, 2.20), (.60, -.30, 1.92)]), ('chest', [(.40, -.40, 2.44), (.54, -.22, 2.22), (.60, -.10, 1.96)]), ('chest', [(.38, -.18, 2.46), (.53, .0, 2.24), (.58, .10, 2.02)])]
for bone, path in SCARS:
    p, nrm = body.pull(spline(np.array(path, float), 6), 6)
    k = np.sin(np.pi * np.linspace(.04, .96, len(p))) ** .7 * (.017 if bone == 'head' else .024)
    for r_, up_, col, mat_ in ((2.0, -.25, UMBER, 'skin'), (1.0, .30, '#ff9d1e', 'glow:#ff9a2a')):
        g = tube(p + nrm * (k * up_)[:, None], [(q * r_, q * .75) for q in k], sides=8, res=1, up=(0, 0, 1), sharp=180)
        g.w = cling(parts, g.v)
        m.add(g.paint(col).use(mat_).surface('smooth'))

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR']
base = {'jaw': (15, 0, 0), 'hips': (5, 0, 0), 'neck': (9, 0, 0), 'head': dict(rot=(-12, 0, 0), scale=1.24), **{b: dict(rot=(x, 0, z), scale=.86 if b == 'tail1' else 1.) for b, x, z in zip(tail, (10, 5, 1, 0, -2, -2), (16, 23, 27, 29, 27, 20))}}
for n in range(4):
    dust(m, f'fx_dust{n}', .9, 8)
sweep(m, 'fx_hit', (0, -3.6, 1.9), .80, 1.25, 30, 150, CREAM, .6, (15, 0, 0))
sweep(m, 'fx_hit', (0, -3.6, 1.9), .80, 1.25, 210, 330, CREAM, .5, (15, 0, 0))
mo = Motion(m, base, LEGS, [(tail, 3.6, 2.2, .6)])
K0 = lambda: Keys(m, (0, .3, 2.0))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)


def idle(f):
    w = 2 * math.pi * f / 108
    return {'hips': dict(loc=(.035 * math.sin(w), 0, .020 * math.sin(2 * w)), rot=(0, 1.4 * math.sin(w), 0)), 'chest': (1.0 * math.sin(2 * w - .5), 0, 1.0 * math.sin(w)), 'neck': (1.8 * math.sin(2 * w - 1), 0, 4 * math.sin(w - .4)),
            'head': (-1.8 * math.sin(2 * w - 1.4), 3 * math.sin(w - .8), 7 * math.sin(w - .6)), 'jaw': (2.5 * math.sin(2 * w - .3), 0, 0), **both('arm1', 5 * math.sin(2 * w - .8)), **both('arm2', -6 * math.sin(2 * w - 1.1)),
            **{b: (1.2 * math.sin(2 * w - .5 * i), 0, 4.5 * math.sin(w - .45 * i)) for i, b in enumerate(tail)}}


K = K0()
for f, a in ((36, 0), (40, 1), (42, 1), (47, 0), (84, 0), (88, 1), (89, 1), (94, 0)):
    K.put(f, eye.shut(a))
IDLE = mo.clip('idle', 108, K, live=idle, loop=True)

# attack: he draws himself up, takes two long steps and closes his jaws
K, HIT = K0(), 37
K.body(10, 0, .20, .08, -9); K.body(17, 0, .30, .06, -11); K.body(23, 0, -.10, -.10, 2); K.body(30, 0, -.95, -.18, 12); K.body(HIT, 0, -1.65, -.20, 13); K.body(42, 0, -1.68, -.19, 12); K.body(49, 0, -1.55, -.08, 2); K.body(60, 0, -.90, -.03, 0); K.body(72, 0, -.12, -.02, 0); K.body(80)
K.at(10, neck=(-12, 0, 0), head=(-4, 0, 0), jaw=(-2, 0, 0)); K.at(18, neck=(-18, 0, 6), head=(6, 0, 4), jaw=(14, 0, 0)); K.at(28, neck=(2, 0, 4), head=(-6, 6, 3), jaw=(20, 0, 0)); K.at(34, neck=(22, 0, 0), head=(-20, 8, 0), jaw=(22, 0, 0))
K.at(HIT, neck=(19, 0, 0), head=(-14, 6, 0), jaw=(-12, 0, 0)); K.at(41, neck=(18, 0, -10), head=(-14, -20, -17), jaw=(-13, 0, 0)); K.at(45, neck=(17, 0, 10), head=(-14, 21, 17), jaw=(-13, 0, 0)); K.at(49, neck=(14, 0, -8), head=(-12, -16, -13), jaw=(-12, 0, 0)); K.at(52, neck=(6, 0, 3), head=(-6, 7, 5), jaw=(-6, 0, 0)); K.at(57, neck=(-4, 0, 0), head=(0, 0, 0), jaw=(3, 0, 0)); K.at(66, neck=(0, 0, 0), jaw=(0, 0, 0))
K.step(17, 25, 'R', 0, -1.20, .42, 34); K.step(26, 35, 'L', 0, -2.15, .42, 34); K.plant(33, 'R', -1.20, 0, 0, 14, -14); K.plant(HIT + 2, 'R', -1.20, 0, 0, 22, -22); K.plant(49, 'R', -1.20)
K.step(51, 58, 'L', -2.15, -.95, .26, 14); K.step(56, 65, 'R', -1.20, 0, .24, 14); K.step(64, 74, 'L', -.95, 0, .22, 12)
for f, a in ((17, 20), (30, -10), (HIT, 30), (50, 0)):
    K.put(f, {**both('arm1', a), **both('arm2', -a)})
LONG = lambda q, s=0: tuple(-q * z + s for z in (16, 22, 25, 26, 24, 18))                 # out of its curl: long and level behind him, the weight against the head
K.chain(10, tail, (0, 0, 0, 0, 0, 0), LONG(.35)); K.chain(18, tail, (0, 1, 1, 0, 0, 0), LONG(.8)); K.chain(30, tail, (-7, -6, -4, -2, 0, 0), LONG(1)); K.chain(HIT, tail, (-9, -7, -5, -2, 0, 0), LONG(1)); K.chain(42, tail, (-8, -7, -4, -2, 0, 0), LONG(1, 5)); K.chain(46, tail, (-8, -7, -4, -2, 0, 0), LONG(1, -5)); K.chain(51, tail, (-5, -4, -2, 0, 0, 0), LONG(1, 3)); K.chain(76, tail, 0, 0)
for f, a in ((14, 0), (20, .25), (34, .35), (HIT, .8), (43, .7), (52, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 82, K, hit=HIT)
tip = W[HIT]['head'][0] @ (V(0, -2.75, 2.58) - m.bones['head'][0]) + W[HIT]['head'][1]
print('jaws at the blow', np.round(tip, 2))
mo.clip('attack', 82, K, hit=HIT, fx=[dict(bone='fx_dust0', start=24, peak=30, hold=31, end=41, loc=foot(W, 'toe.R', 26)), dict(bone='fx_dust1', start=34, peak=40, hold=41, end=52, loc=foot(W, 'toe.L', 36)), dict(bone='fx_dust2', start=56, peak=62, hold=63, end=72, loc=foot(W, 'toe.L', 58), scale=.8),
        dict(bone='fx_hit', start=HIT - 2, peak=HIT + 2, hold=HIT + 4, end=HIT + 11, loc=tuple(tip + V(0, .1, 0) - V(0, -3.6, 1.9)))])

# defend: he turns a shoulder, lowers the head behind it and shows the teeth
K = K0()
for f, y, z, p, r_, yw in ((7, .08, .04, -4, 0, 0), (15, .10, -.24, 4, 5, 20), (27, .10, -.25, 4, 5, 20), (31, .34, -.28, 1, 9, 24), (40, .14, -.24, 4, 5, 20), (52, .10, -.24, 4, 5, 20), (63, 0, .02, -3, 0, 0), (72, 0, 0, 0, 0, 0)):
    K.body(f, 0, y, z, p, r_, yw)
K.at(15, neck=(18, 0, -14), head=(4, 6, -12), jaw=(8, 0, 0)); K.at(28, neck=(18, 0, -14), head=(4, 6, -12), jaw=(9, 0, 0)); K.at(31, neck=(8, 0, -20), head=(-2, 10, -16), jaw=(-2, 0, 0)); K.at(40, neck=(18, 0, -14), head=(4, 6, -12), jaw=(12, 0, 0)); K.at(52, neck=(18, 0, -14), head=(4, 6, -12), jaw=(6, 0, 0)); K.at(64, neck=(-6, 0, 0), head=(-2, 0, 0), jaw=(2, 0, 0))
K.step(5, 14, 'L', 0, -.35, .20, 14, 0, .10); K.step(7, 16, 'R', 0, .32, .18, 14, 0, .10); K.plant(52, 'L', -.35, 0, .10); K.plant(54, 'R', .32, 0, .10); K.step(53, 63, 'L', -.35, 0, .18, 12, .10); K.step(58, 68, 'R', .32, 0, .18, 12, .10)
K.chain(15, tail, (-3, -2, 0, 0, 2, 2), (-10, -8, -6, -4, -2, 0)); K.chain(31, tail, (6, 4, 2, 0, 0, 0), (-12, -9, -6, -4, 0, 0)); K.chain(52, tail, (-3, -2, 0, 0, 2, 2), (-10, -8, -6, -4, -2, 0)); K.chain(66, tail, 0, 0)
for f, a in ((8, 0), (15, .3), (29, .3), (31, .95), (38, .3), (52, .3), (61, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 74, K, guard=(15, 51))
mo.clip('defend', 74, K, guard=(15, 51), fx=[dict(bone='fx_dust0', start=13, peak=19, hold=20, end=30, loc=foot(W, 'toe.L', 15)), dict(bone='fx_dust1', start=30, peak=36, hold=37, end=47, loc=foot(W, 'toe.R', 32)), dict(bone='fx_dust2', start=62, peak=67, hold=68, end=74, loc=foot(W, 'toe.L', 64), scale=.7)])

# summon: one step out of the ferns, the whole beast settles on it, then the head comes up and he roars
K, SL = K0(), 66
K.body(0, 0, .75, -.10, 8); K.body(12, 0, .40, .04, 5); K.body(20, 0, .0, -.22, 6); K.body(28, 0, 0, -.06, 0); K.body(38, 0, .04, .06, -10); K.body(50, 0, .02, .02, -8); K.body(61, 0, 0, 0, 0)
K.at(0, neck=(22, 0, 0), head=(8, 0, 0), jaw=(-13, 0, 0)); K.at(18, neck=(24, 0, 0), head=(10, 0, 0)); K.at(27, neck=(6, 0, -8), head=(0, 0, -8), jaw=(-11, 0, 0)); K.at(37, neck=(-16, 0, 0), head=(-12, 0, 0), jaw=(16, 0, 0)); K.at(43, neck=(-14, 0, 5), head=(-12, 5, 4), jaw=(21, 0, 0)); K.at(50, neck=(-12, 0, -4), head=(-9, -4, -3), jaw=(18, 0, 0)); K.at(60, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.plant(0, 'L', .95, .10, 0, 20, 10); K.plant(9, 'L', .30, .42, 0, 12, 20); K.plant(15, 'L', .02, .12, 0, -8, 0); K.plant(18, 'L', 0); K.plant(0, 'R')
K.chain(0, tail, (5, 3, 0, 0, 0, 0)); K.chain(20, tail, (-10, -8, -5, -2, 0, 0)); K.chain(38, tail, (9, 6, 2, -2, -4, -5)); K.chain(56, tail, 0)
for f, a in ((37, 25), (50, 22), (60, 0)):
    K.put(f, {**both('arm1', a), **both('arm2', -a)})
for f, a in ((0, .6), (18, .6), (26, 0), (38, .5), (50, .5), (58, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('summon', SL, K)
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL), fx=[dict(bone='fx_dust0', start=17, peak=24, hold=26, end=38, loc=foot(W, 'toe.L', 19), scale=1.3)])

# defeat: a last step, the knees give way, the head goes down slowly and the tail after it
K, DL = K0(), 46
K.body(7, 0, .10, .04, -6); K.body(17, 0, -.05, -.45, 8, 3); K.body(28, 0, -.05, -1.06, 6, 7); K.body(34, 0, -.03, -1.02, 5, 6); K.body(DL, 0, -.03, -1.08, 4, 8)
for l, y in (('L', -.30), ('R', .22)):
    a = 6 if l == 'L' else 11
    K.plant(a, l); K.plant(a + 5, l, y * .6, .12, .08, 10, 10); K.plant(a + 10, l, y, 0, .16); K.plant(DL, l, y, 0, .16)
K.at(7, neck=(-12, 0, 0), head=(-8, 0, 0), jaw=(12, 0, 0)); K.at(18, neck=(2, 0, 4), head=(2, 0, 4), jaw=(8, 0, 0)); K.at(30, neck=(14, 0, 8), head=(-8, 6, 6), jaw=(-6, 0, 0)); K.at(DL, neck=(12, 0, 8), head=(-6, 7, 6), jaw=(-9, 0, 0))
K.chain(14, tail, (6, 5, 3, 0, 0, 0)); K.chain(30, tail, (-16, -12, -6, 2, 6, 6), (4, 5, 6, 6, 5, 3)); K.chain(DL, tail, (-17, -12, -6, 4, 8, 8), (5, 6, 7, 7, 5, 3))
K.put(DL, {**both('arm1', 20), **both('arm2', -20)})
for f, a in ((10, 0), (24, .5), (37, 1), (DL, 1)):
    K.put(f, eye.shut(a))
W = mo.clip('defeat', DL, K)
print('defeat: lowest of the jaw', round(float((W[DL]['jaw'][0] @ ((V(0, -2.75, 2.42) - m.bones['jaw'][0]) * 1.24) + W[DL]['jaw'][1])[2]), 2))
mo.clip('defeat', DL, K, fx=[dict(bone='fx_dust0', start=26, peak=32, hold=34, end=45, loc=(0, 0, 0), scale=1.5)])

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=42, yaw=42, pitch=4, zoom=1.2)
