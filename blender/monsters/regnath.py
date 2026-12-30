"""Regnath, Last of the Tyrants: Tyrannosaurus rex. A deep skull with the eyes turned forward, a neck like a tree, two small fingers, and a tail that balances it all: he stands over the middle of his feet."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#0e0908', '#1c1311', '#38251e', '#7c5338')

m = Dino('regnath', 'Regnath, Last of the Tyrants', role='ace', attribute='EARTH', level=7, atk=3200, defense=1800, accent='#e0801e', range='melee', reach=4.2,
         lore='Every wound he ever took has closed in amber, and the teeth that made it stand in his crown. The herds do not listen for his roar. They listen for the birds, and for the moment when the birds have nothing more to say.')

# ---------------------------------------------------------------- his measures
# Real skeletons (Hutchinson and others 2011, five scanned ones), in lengths of the straight leg: skull .42, hip to shoulder .84, tail 1.9, thigh .40, shin .35, foot .21;
# the weight lies .17 to .24 in front of the hip joint, over the middle of the foot. Head and teeth are drawn once, at O; everything behind them has its own lengths.
D = dict(O=(0, -1.10, .50), head=1.04, deep=1.32, leg=1.06, foot=0., up=0, arm=1.15, jaw=13, neck=((0, -2.13, 2.78), (0, -1.72, 2.50)), chest=(0, -1.08, 2.36), belly=(0, -.34, 2.35), hip=(0, .42, 2.47),
         rad=[(.40, .42, .47), (.55, .52, .70), (.67, .60, .88), (.65, .64, .82), (.55, .60, .66)],
         tail=[(0, 1.05, 2.50), (0, 1.85, 2.48), (0, 2.72, 2.44), (0, 3.62, 2.44), (0, 4.50, 2.50), (0, 5.25, 2.60)], fat=[(.45, .49, .56), (.355, .40, .47), (.265, .30, .345), (.180, .205, .23), (.100, .112, .125), .026])
O = V(*D['O'])
DEEP = D['deep']                                                          # a deep skull: drawn flat once, now as high as a real one
o = lambda *p: tuple(V(p[0], p[1], 2.70 + (p[2] - 2.70) * DEEP) + O)
os_ = lambda l: [o(*p) for p in l]
tall_ = lambda l: [(q[0], *(v * DEEP for v in q[1:])) if np.ndim(q) else q for q in l]
AR = V(.12, D['neck'][1][1] + .96, .10)                 # where the arms hang, from their old place
ar = lambda *p: tuple(V(.36, -.84, 1.88) + (V(*p) - V(.36, -.84, 1.88)) * D['arm'] + AR)

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hips', (0, .42, 2.45), (0, -.2, 2.40), 'root')
m.bone('chest', (0, -.2, 2.40), (0, D['chest'][1] - .3, 2.46), 'hips')
m.bone('neck', tuple(V(*D['neck'][1]) + V(0, -.08, .08)), o(0, -1.40, 2.66), 'chest')
m.bone('head', o(0, -1.45, 2.74), o(0, -2.60, 2.72), 'neck')
m.bone('jaw', o(0, -1.56, 2.60), o(0, -2.70, 2.44), 'head')
TAIL = D['tail']
tail = m.chain('tail', TAIL, 'hips')
m.chain('arm', [ar(.36, -.84, 1.86), ar(.45, -.70, 1.62), ar(.40, -.92, 1.50)], 'chest', '.L')
m.bone('hand.L', ar(.40, -.92, 1.50), ar(.38, -1.06, 1.42), 'arm2.L')
leg = Leg(m, 'leg', 'hips', (.36, .36, 2.42), (.54, -.40 + D['foot'] * .5, 1.53), (.50, .30 + D['foot'], .74), (.48, .03 + D['foot'], .17), tuple(tuple(np.array(q) * D['leg']) if np.ndim(q) else q * D['leg'] for q in [(.42, .66), (.42, .64), (.325, .45), .275, .270, .200, .165, .155, .165]),
          [(x, y + D['foot'], 0) for x, y in ((.72, -.40), (.48, -.56), (.26, -.38))], .118 * D['leg'], .21, k=.2, thigh_top=(.27, .40, 2.52), hallux=(.32, .24 + D['foot'], 0))
eye = Eye(m, o(.252, -1.955, 2.950), (.80, -.58, .10), .084, turn=14)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([o(0, -1.62, 2.82), o(0, -1.36, 2.62), *D['neck'], D['chest'], D['belly'], D['hip'], *TAIL],
             [(.33, .33, .32), (.36, .37, .40), *D['rad'], *D['fat']], k=.2, bones=None)
shape = Limb(spine.path, spine.rad, k=.2, bones=['neck', 'chest', 'hips', *tail])
upper = Limb(os_([(0, -1.52, 2.83), (0, -1.84, 2.85), (0, -2.14, 2.80), (0, -2.44, 2.755), (0, -2.70, 2.71), (0, -2.83, 2.675)]),
             tall_([(.31, .29, .24), (.305, .27, .24), (.225, .255, .19), (.190, .235, .155), (.165, .200, .13), (.110, .125, .085)]), k=.12, bones=['head'], up=(0, .05, 1))
cheek = Ell(o(.225, -1.66, 2.70), (.125, .24, .22 * DEEP), rot=(-12, 0, 6), k=.14, bones=['head'])
brow = Limb(os_([(.135, -2.30, 3.015), (.205, -2.12, 3.065), (.272, -1.94, 3.075), (.280, -1.74, 3.055), (.215, -1.58, 3.03)]), [.030, .056, .066, .056, .04], k=.06, bones=['head'])
ridge = Limb(os_([(.030, -2.70, 2.905), (.036, -2.52, 2.975), (.032, -2.30, 3.035)]), [.030, .040, .025], k=.045, bones=['head'])
fen = Ell(o(.235, -2.27, 2.80), (.045, .13, .095 * DEEP), rot=(6, 0, 10), k=.09, bones=['head'], cut=True)           # the soft hollow before the eye
nos = Ell(o(.135, -2.735, 2.780), (.032, .050, .026 * DEEP), rot=(24, 0, -14), k=.022, bones=['head'], cut=True)
gape = Limb(os_([(0, -1.60, 2.565), (0, -2.05, 2.565), (0, -2.50, 2.555), (0, -2.95, 2.555)]), tall_([(.235, .055, .16), (.180, .060, .16), (.120, .055, .16), (.090, .045, .16)]), k=.04, bones=['head'], cut=True)
arm = Limb([ar(.24, -.84, 2.02), ar(.40, -.80, 1.80), ar(.45, -.70, 1.62), ar(.43, -.82, 1.55), ar(.40, -.92, 1.50)], [r_ * D['arm'] for r_ in (.175, .120, .084, .070, .055)], k=.12, bones=['arm1.L', 'arm2.L'], up=(0, -1, 0))
FING = [(ar(.435, -1.055, 1.385), .034 * D['arm']), (ar(.355, -1.060, 1.390), .033 * D['arm'])]
WR = V(*ar(.40, -.92, 1.50))
fingers = [Limb([tuple(WR), (V(*p) + WR) / 2 + V(0, -.02, .015), p], [r_ * 1.15, r_, r_ * .85], k=.03, bones=['hand.L']) for p, r_ in FING]
trunk = [shape, upper, cheek]
body = Body(shape, upper, *two(*leg.prims, arm, *fingers, cheek, brow, ridge, *eye.flesh()), *two(fen), *two(*eye.hole()), *two(nos), gape)
cut = lambda p: (V(0, -1.42, 2.70) + O - p) @ unit(V(0, 1, .25))
parts = skin(body, .086, [(.032, o(-.7, -3.2, 2.2), o(.7, -1.0, 3.4), cut), (.048, (0, -1.05, -.05), (1.1, .75, 1.0)), (.036, ar(.30, -1.2, 1.3), ar(.75, -.45, 1.78)), (.036, (-.6, TAIL[4][1] - .1, TAIL[4][2] - .6), (.6, TAIL[5][1] + .4, TAIL[5][2] + .5))], tau=.07,
             rigid=[('head', lambda p: smoothstep(cut(p), -.10, .26) * smoothstep(p[:, 2], 1.95 + O[2], 2.40 + O[2]))])
jaw = Limb(os_([(0, -1.50, 2.60), (0, -1.84, 2.49), (0, -2.22, 2.445), (0, -2.56, 2.445), (0, -2.78, 2.480)]), tall_([(.24, .14, .18), (.220, .075, .175), (.175, .060, .135), (.150, .055, .115), (.095, .045, .070)]), k=.06, bones=['jaw'], up=(0, .1, 1))
jbody = Body(jaw, Limb(os_([(0, -1.80, 2.590), (0, -2.20, 2.530), (0, -2.70, 2.545)]), tall_([(.140, .06, .055), (.115, .05, .050), (.080, .05, .035)]), k=.035, bones=['jaw'], cut=True))
jparts = skin(jbody, .029, tau=.05)
limbs = [leg.thigh, arm, *leg.toes, *fingers]
Q = spine.L / 5.6                                                         # his markings stretch with him


def hide(t):
    h = Hide(t, spine, trunk, limbs, .14)
    h.base(line=.60)
    wy, wz = t.wy - O[1], 2.70 + (t.wz - O[2] - 2.70) / DEEP                                         # as the head was drawn
    at = smoothstep(cut(t.w.astype(float)), -.10, .12) * (wz > 2.2)
    b = 1 - at
    h.pebbles(.062, b * (1 - smoothstep(h.b, .6, .8)) * .9, .004)
    h.stripes(.66 * Q ** .5, 122, .30, '#8a2f14', 4, .14, .07, b * smoothstep(h.s / Q, .30, .55) * (h.s / Q < 5.1), .26, amount=.97, limbs=smoothstep(t.wz, 1.55, 1.95) * (t.wy > -.70))
    h.rings(spine, .26, .5, UMBER, .82, 1.0)
    h.bosses([(0, .20, .050), (15, .24, .042)], TAWNY, 2, .016, b * (h.s > .35 * Q) * (1 - smoothstep(h.s / Q, 4.4, 5.0)), .6)
    h.belly(.16, 140, b)
    h.rings(leg.thigh, .24, .46, UMBER, .30, .74)
    h.light(.14)
    t.shade(.30, smoothstep(t.wz, .62, .08) * h.limb, '#4a1f10')
    # head
    x = np.stack([h.x, t.wy, t.wz], 1)
    t.paint(t.ramp(wz + (wy + 2.2) * -.06, [(2.56, SAND), (2.64, TAWNY), (2.78, CHESTNUT), (2.96, BARK)]), at)
    h.pebbles(.050, at * .85, .003, 3)
    h.mask(eye.at, o(.12, -2.72, 2.775), o(.2, -1.40, 2.72), .068)
    red = lambda p, r0: 1 - smoothstep(p(x.astype(float))[0], r0 * .15, r0)
    t.paint(BRICK, red(brow, .034) * at * .92).paint(BRICK, red(ridge, .030) * at * .85)
    t.light(.30, np.clip(t.n[:, 2], 0, 1) ** 3 * np.maximum(red(brow, .034), red(ridge, .03)) * at, '#ffb070')
    d, k = t.cells(.075, 7, 'w', .4)[1:]                                      # rough horny shields on nose and brow
    r_ = np.maximum(red(brow, .034), red(ridge, .030)) * at
    t.shade(.5, (1 - smoothstep(d, .02, .18)) * r_, '#4a0f0c').raise_(.007, smoothstep(d, 0, .6) * r_)
    lip = np.exp(-((wz - 2.605) / .020) ** 2) * at * (wy < -1.75) * (h.x > .06)
    u = np.abs((wy / .075) % 1 - .5) * 2
    t.light(.35, lip, CREAM).shade(.5, lip * smoothstep(u, .78, 1), '#6a2a1a').raise_(.006, lip * (1 - u ** 4))
    inside = smoothstep(-t.n[:, 2], .10, .30) * (wy < -1.62) * ((h.x < .19) | (wy < -1.93)) * (wz < 2.645) * at * (wz > 2.5)
    t.paint(MOUTH, inside)
    t.paint(GUM, inside * smoothstep(h.x, .07, .10))
    t.shade(.92, 1 - smoothstep(np.linalg.norm((x - V(*o(.135, -2.735, 2.780)).astype(np.float32)) / V(.032, .050, .026).astype(np.float32), axis=1), .8, 1.25), '#120604')
    e = np.linalg.norm(x - eye.at.astype(np.float32), axis=1) / eye.R
    t.paint(UMBER, (1 - smoothstep(e, 1.0, 1.25)) * at)


def under(t):
    wy, wz = t.wy - O[1], 2.70 + (t.wz - O[2] - 2.70) / DEEP
    t.paint(t.ramp(wz, [(2.35, CREAM), (2.47, SAND), (2.56, TAWNY)]))
    u = np.abs((wy / .085) % 1 - .5) * 2
    lip = np.exp(-((wz - 2.505) / .022) ** 2) * (t.n[:, 2] < .5) * (wy < -1.85)
    t.shade(.4, lip * smoothstep(u, .78, 1), '#6a2a1a').raise_(.006, lip * (1 - u ** 4))
    top = smoothstep(t.n[:, 2], .10, .35) * (wy < -1.62)
    t.paint(GUM, top)
    t.paint(MOUTH, top * t.soft(.12 - np.abs(t.wx) - (-wy - 1.8) * .055, .008))
    t.paint(TONGUE, top * t.soft(.070 - np.abs(t.wx) - (-wy - 1.8) * .030, .008) * (wy > -2.62))
    t.shade(.4, top * t.soft(.010 - np.abs(t.wx), .008), '#6a1a24')


m.hide(parts, hide)
m.hide(jparts, under)
eye.add()
leg.add()
for p, r_ in FING:
    d = unit(V(*p) - WR)
    m.add(claw([V(*p) - d * .02, V(*p) + d * .03, V(*p) + d * .085 + V(0, .02, -.02)], [r_ * .75, r_ * .62, r_ * .08], sides=11, res=4), 'hand.L', mirror=True)
bell = lambda a, b, at, w: (lambda u: a + (b - a) * math.exp(-((u - at) / w) ** 2))
teeth(m, 'head', os_([(.034, -2.865, 2.625), (.100, -2.800, 2.615), (.148, -2.57, 2.608), (.180, -2.25, 2.608), (.215, -1.95, 2.612)]), 11, bell(.055, .135, .40, .28), .22, True, .18, .06)
teeth(m, 'jaw', os_([(.030, -2.790, 2.515), (.085, -2.725, 2.520), (.128, -2.48, 2.510), (.152, -2.20, 2.508), (.178, -1.95, 2.530)]), 10, bell(.045, .090, .30, .28), .24, False, .14, .08)

# ---------------------------------------------------------------- the crown: one crest of amber from the brow down the neck, with the teeth of his rivals in it
top = lambda y: max((float(p[2]) for g in parts for p in g.v[(np.abs(g.v[:, 0]) < .05) & (np.abs(g.v[:, 1] - y) < .05)]), default=2.5)
CR = [(y + O[1], a, b) for y, a, b in [(-2.36, .03, .0), (-2.18, .20, .10), (-1.98, .36, .22), (-1.74, .44, .32), (-1.48, .42, .40), (-1.20, .33, .42), (-.92, .22, .36), (-.66, .11, .26), (-.44, .02, .1)]]
SINK = .20                                                                # its foot is laid deep into the neck, so that no light comes through behind the head
FT = [(0, y, top(y) - SINK) for y, _, _ in CR]
crest = sheet(body, FT, [(0, y + back_, z + SINK + H) for (_, y, z), (_, H, back_) in zip(FT, CR)], .090, 9, .12, .19)
yy = np.linspace(-2.6, -.2, 60) + O[1]
_, names, W_ = cling(parts, np.column_stack([yy * 0, yy, np.interp(yy, [p[1] for p in FT], [p[2] for p in FT])]))
gs = np.exp(-.5 * ((yy[:, None] - yy[None]) / .16) ** 2)                    # a soft pull along the crest: it bends as one bow
W_ = gs @ W_ / gs.sum(1, keepdims=True)
crest.w = ('fixed', names, np.stack([np.interp(crest.v[:, 1], yy, W_[:, i]) for i in range(len(names))], 1))


def crown(t):
    L = t.x / float(t.x.max())
    h = np.interp(L, np.linspace(0, 1, len(CR)), [q[1] for q in CR]) + SINK
    y = t.y * h - SINK + .05
    fang = np.full(len(t.x), -.05, np.float32)
    for at_, s, lean in ((.30, .25, .15), (.46, .30, -.1), (.63, .26, .2), (.78, .16, 0)):
        u = (y - .035) / s
        x_ = t.x - at_ * float(t.x.max()) - lean * y - .10 * s * u ** 2
        fang = np.maximum(fang, np.where((u > 0) & (u < 1), .17 * s * np.maximum(0, 1 - u) ** .7 * (.75 + .25 * smoothstep(u, 0, .15)) - np.abs(x_), -.05))
    amber(t, smoothstep(t.y, .02, .40) * (1 - .55 * smoothstep(t.y, .80, 1)) * smoothstep(L, 0, .15) * (1 - smoothstep(L, .85, 1)), t.x, y, .5, 9, cut_in(fang, .022), .8, EMBER)
    rib = np.cos(t.x / .19 * 2 * np.pi)
    t.shade(.30, smoothstep(-rib, .5, 1), '#6a1e06').raise_(.008, smoothstep(rib, -.4, .7))
    t.paint(UMBER, 1 - smoothstep(y, .05, .12)).paint(BRICK, t.edge(t.y, .90, .03) * .9)


m.add(crest.use('gem').brush(crown))
# old wounds that healed in amber: the light of the boss
ch = lambda l: [(x + .10, y + AR[1] - .02, z + .42) for x, y, z in l]
SCARS = [('head', os_([(.06, -2.62, 2.98), (.15, -2.52, 2.90), (.195, -2.42, 2.80), (.215, -2.30, 2.70)])), ('head', os_([(.03, -2.48, 3.03), (.13, -2.38, 2.97), (.20, -2.28, 2.86)])),
         ('chest', ch([(.42, -.62, 2.42), (.55, -.44, 2.20), (.60, -.30, 1.92)])), ('chest', ch([(.40, -.40, 2.44), (.54, -.22, 2.22), (.60, -.10, 1.96)])), ('chest', ch([(.38, -.18, 2.46), (.53, .0, 2.24), (.58, .10, 2.02)]))]
for bone, path in SCARS:
    p, nrm = body.pull(spline(np.array(path, float), 6), 6)
    k = np.sin(np.pi * np.linspace(.04, .96, len(p))) ** .7 * (.017 if bone == 'head' else .024)
    for r_, up_, col, mat_ in ((2.0, -.25, UMBER, 'skin'), (1.0, .30, '#ff9d1e', 'glow:#ff9a2a')):
        g = tube(p + nrm * (k * up_)[:, None], [(q * r_, q * .75) for q in k], sides=8, res=1, up=(0, 0, 1), sharp=180)
        g.w = cling(parts, g.v)
        m.add(g.paint(col).use(mat_).surface('smooth'))

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR']
base = {'jaw': (D['jaw'], 0, 0), 'hips': (D['up'], 0, 0), 'neck': (-D['up'] * .4, 0, 0), 'head': dict(rot=(-3 - D['up'] * .6, 0, 0), scale=D['head']), **{b: (x, 0, 0) for b, x in zip(tail, (2 - D['up'] * .7, 2 - D['up'] * .4, 1, 0, 0))}}
for n in range(4):
    dust(m, f'fx_dust{n}', 1.1, 8)
mo = Motion(m, base, LEGS, [(tail, 3.2, 2.0, .6)], damp=.85)
MID = (0, .2, 2.4)
K0 = lambda: Keys(m, MID)
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)

IDLE = dino.stand(mo, m, tail, 162, eye, (.18, .24, .70), sway=.12, tip=2.0, heave=.032, foot=.22, wave=2.8, ribs=.026, breath=1.3, look=18, swing=1.7, late=.02, arms=True, jaw=2)
dino.go(mo, m, MID, tail, 31, 3.5, dino.BIPED, duty=.56, lift=.50, heel=34, narrow=.17, base=-.12, bob=.055, sway=.09, tip=2.4, yaw=5.5, lean=2, answer=2.0, nod=1.6, arms=5, centre=(.12, 0.))
dino.go(mo, m, MID, tail, 38, 2.9, dino.BIPED, duty=.60, lift=.70, heel=32, narrow=.10, base=-.30, bob=.11, sway=.20, tip=4.5, yaw=8, lean=4, answer=3, nod=2.6, arms=5, centre=(.05, 0.), back=True, look=(9, 2), surge=.17, puff=.9)

# attack: the head goes low and level, one long stride, and the next one is the lunge: all his weight comes down on the bent leg, the tail goes up behind him and the jaws shut. He tears the prey to one side and to the other, slowly, the tail against it, and lets go
K, HIT, GO, D_ = K0(), 36, 28, 3.0
way = dino.rushed(HIT, D_, 1.15, .72, .06, even=True)
dino.lift_tail(K, tail, {0: 0, 9: (-2, -1, 0, 0, 0), GO: 0, HIT + 1: (-3, -2, 0, 1, 1), HIT + 8: (0, 0, 0, 0, 0), HIT + 30: 0})
at = dino.legs_go(K, 10, GO, way, [(0, 0, 0, 0), (8, .16, .02, -3), (15, .08, -.08, 0), (22, -.04, -.12, 2), (GO, -.22, -.12, 3)], tail, 3.4, dino.BIPED, duty=.54, lift=.52, heel=34, narrow=.14, end=.64, bob=.05, yaw=5, answer=1.6, begin=4)
K.body(7, 0, .16, .02, -3); K.body(HIT, 0, -.85, -.36, 9); K.body(HIT + 2, 0, -.92, -.41, 11); K.body(HIT + 8, 0, -.80, -.16, 2, 0, -6); K.body(HIT + 15, 0, -.80, -.16, 2, 0, 7); K.body(HIT + 22, 0, -.82, -.18, 4); K.body(HIT + 31, 0, -.68, -.06, 0); K.body(HIT + 42, 0, -.25, -.03, 0); K.body(88)
K.at(7, neck=(-6, 0, 0), head=(-2, 0, 0), jaw=(-5, 0, 0)); K.at(18, neck=(3, 0, 0), head=(-3, 0, 0), jaw=(0, 0, 0)); K.at(GO, neck=(0, 0, 0), head=(-10, 0, 0), jaw=(16, 0, 0)); K.at(32, neck=(6, 0, 0), head=(-14, 0, 0), jaw=(21, 0, 0))
K.at(HIT, neck=(20, 0, 0), head=(-10, 0, 0), jaw=(16, 0, 0)); K.at(HIT + 2, neck=(24, 0, 0), head=(-8, 0, 0), jaw=(-11, 0, 0))
K.at(HIT + 8, neck=(4, 0, -13), head=(-6, -12, -13), jaw=(-11, 0, 0)); K.at(HIT + 15, neck=(2, 0, 15), head=(-7, 14, 16), jaw=(-11, 0, 0)); K.at(HIT + 22, neck=(10, 0, 0), head=(0, 0, 0), jaw=(12, 0, 0)); K.at(HIT + 30, neck=(-2, 0, 0), head=(0, 0, 0), jaw=(4, 0, 0)); K.at(HIT + 40, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
dino.bend_tail(K, tail, {GO: tuple(K[GO][b][2] for b in tail), HIT + 1: 0, HIT + 10: (-2, -3, -3, -3, -2), HIT + 18: (2, 3, 4, 4, 3), HIT + 27: 0, HIT + 34: 0})
back_ = at['R'] + way(HIT) - way(GO)
K.plant(32, 'L', -.85, .46, -.08, 4, 18); K.plant(HIT - 1, 'L', -1.60, 0, -.04); K.plant(HIT + 28, 'L', -1.60, 0, -.04)
K.plant(HIT, 'R', back_, .02, -.12, 24, -24); K.plant(HIT + 5, 'R', back_, .02, -.12, 20, -20); K.step(HIT + 6, HIT + 14, 'R', back_, -.10, .20, 16, -.12, .05); K.plant(HIT + 37, 'R', -.10, 0, .05)
K.step(HIT + 29, HIT + 38, 'L', -1.60, -.20, .28, 14, -.04, 0); K.step(HIT + 38, HIT + 45, 'R', -.10, 0, .14, 12, .05, 0); K.step(HIT + 44, HIT + 51, 'L', -.20, 0, .14, 10)
for f, a in ((7, 10), (20, 6), (32, 18), (HIT, -4), (HIT + 7, 18), (HIT + 17, 18), (HIT + 24, 0)):
    K.put(f, {**both('arm1', a), **both('arm2', -a)})
for f, a in ((16, 0), (25, .2), (32, .35), (HIT, .8), (HIT + 16, .7), (HIT + 24, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 90, K, hit=HIT)
tip = W[HIT]['head'][0] @ ((V(*o(0, -2.75, 2.58)) - m.bones['head'][0]) * D['head']) + W[HIT]['head'][1]
print('jaws at the blow', np.round(tip, 2))
mo.clip('attack', 90, K, hit=HIT, fx=[dict(bone='fx_dust0', start=17, peak=22, hold=23, end=32, loc=(-.5, .3, 0)), dict(bone='fx_dust1', start=HIT - 1, peak=HIT + 5, hold=HIT + 6, end=HIT + 17, loc=foot(W, 'toe.L', HIT))])

# defend: he sets one foot back, lowers the head behind the turned shoulder and shows the teeth; the tail goes over to the other side and holds him there
K = K0()
for f, y, z, p, r_, yw in ((7, .07, .03, -3, 0, 0), (16, .12, -.32, 4, 4, 18), (28, .12, -.33, 4, 4, 18), (32, .38, -.37, 1, 6, 21), (41, .17, -.32, 4, 4, 18), (52, .12, -.32, 4, 4, 18), (64, 0, .01, -2, 0, 0), (74, 0, 0, 0, 0, 0)):
    K.body(f, 0, y, z, p, r_, yw)
K.at(16, neck=(14, 0, -12), head=(2, 5, -11), jaw=(8, 0, 0)); K.at(29, neck=(14, 0, -12), head=(2, 5, -11), jaw=(9, 0, 0)); K.at(32, neck=(8, 0, -16), head=(-3, 7, -13), jaw=(-2, 0, 0)); K.at(41, neck=(14, 0, -12), head=(2, 5, -11), jaw=(12, 0, 0)); K.at(52, neck=(14, 0, -12), head=(2, 5, -11), jaw=(6, 0, 0)); K.at(65, neck=(-3, 0, 0), head=(-2, 0, 0), jaw=(2, 0, 0))
K.step(5, 15, 'L', 0, -.42, .24, 14, 0, .12); K.step(8, 18, 'R', 0, .40, .22, 14, 0, .12); K.plant(53, 'L', -.42, 0, .12); K.plant(55, 'R', .40, 0, .12); K.step(54, 64, 'L', -.42, 0, .22, 12, .12); K.step(60, 70, 'R', .40, 0, .22, 12, .12)
S_ = (-3, -3, -2, -2, -1)
dino.lift_tail(K, tail, {0: 0, 16: (-2, -2, 0, 0, 0), 29: (-2, -2, 0, 0, 0), 34: (1, 1, 0, 0, 0), 43: (-2, -2, 0, 0, 0), 52: (-2, -2, 0, 0, 0), 68: 0})
dino.bend_tail(K, tail, {0: 0, 6: 0, 20: S_, 29: S_, 36: tuple(1.4 * q for q in S_), 45: S_, 54: S_, 71: 0})
for f, a in ((8, 0), (16, .3), (30, .3), (32, .95), (39, .3), (52, .3), (62, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 76, K, guard=(16, 51))
mo.clip('defend', 76, K, guard=(16, 51), fx=[dict(bone='fx_dust0', start=14, peak=20, hold=21, end=31, loc=foot(W, 'toe.L', 16)), dict(bone='fx_dust1', start=31, peak=37, hold=38, end=48, loc=foot(W, 'toe.R', 33))])

# summon: the foot comes down first, and the weight of the whole beast after it; the second foot; he stands, bends down to whoever is there, and then the head comes up and he roars
K, SL = K0(), 84
# Load the right leg under the lowered pelvis. Lead up with the neck,
# followed by the skull, before the other foot takes the first step.
for f, y, z, p in ((0, 1.76, -.58, 10), (4, 1.69, -.48, 8), (8, 1.53, -.17, 2), (11, 1.37, .04, -5), (14, 1.18, -.06, -2), (18, .96, -.17, 3), (26, .42, -.06, 3), (34, .08, -.10, 3), (40, 0, -.32, 6), (47, 0, -.14, 3), (57, .06, .05, -8), (68, .05, .03, -7), (79, 0, 0, 0)):
    K.body(f, 0, y, z, p)
K.plant(0, 'L', 1.1, .28, 0, 14, 22); K.plant(6, 'L', .54, .68, 0, 2, 24); K.plant(11, 'L', .10, .52, 0, -8, 10); K.plant(14, 'L', 0, 0); K.plant(0, 'R', 1.75); K.plant(17, 'R', 1.75, 0, 0, 10, -10); K.step(18, 37, 'R', 1.75, 0, .58, 32)
K.at(0, neck=(15, 0, -14), head=(5, 4, -7), jaw=(-11, 0, 0))
K.at(5, neck=(10, 0, -11), head=(7, 3, -6), jaw=(-11, 0, 0))
K.at(11, neck=(-4, 0, -3), head=(1, 0, 0), jaw=(-8, 0, 0))
K.at(18, neck=(10, 0, 6), head=(4, 0, 6), jaw=(-10, 0, 0)); K.at(29, neck=(8, 0, -7), head=(2, 0, -8), jaw=(-9, 0, 0)); K.at(41, neck=(17, 0, 0), head=(5, 0, 0), jaw=(-11, 0, 0))
K.at(55, neck=(-13, 0, 0), head=(-12, 0, 0), jaw=(13, 0, 0)); K.at(61, neck=(-12, 0, 4), head=(-11, 4, 4), jaw=(18, 0, 0)); K.at(68, neck=(-11, 0, -4), head=(-9, -3, -3), jaw=(15, 0, 0)); K.at(80, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
dino.lift_tail(K, tail, {0: (1, 0, 0, 0, 0), 9: (1, 0, 0, 0, 0), 20: (-4, -3, -1, 0, 0), 30: 0, 42: (-5, -4, -1, 0, 0), 57: (4, 3, 1, 0, 0), 68: (4, 3, 1, 0, 0), 80: 0, SL: 0})
dino.bend_tail(K, tail, {0: 0, 12: 0, 23: (-1, -2, -2, -2, -1), 34: (1, 2, 2, 2, 1), 46: 0, SL: 0})
for f, a in ((52, 0), (57, 18), (68, 16), (78, 0)):
    K.put(f, {**both('arm1', a), **both('arm2', -a)})
for f, a in ((0, .15), (15, .6), (22, .2), (40, .6), (47, 0), (58, .45), (68, .45), (77, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('summon', SL, K)
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL, 10), fx=[dict(bone='fx_dust0', start=13, peak=19, hold=21, end=32, loc=foot(W, 'toe.L', 15), scale=1.35), dict(bone='fx_dust1', start=36, peak=42, hold=44, end=55, loc=foot(W, 'toe.R', 38), scale=1.35)])

dino.fall(mo, m, MID, tail, eye, 50, 1.36, ('L', 'R'), roll=7, spread=.20, tail_x=(-10, -7, -2, 3, 5), head=(12, -4), dust_=('fx_dust0', 1.5), more={**both('arm1', 30, -14, 0), **both('arm2', -35)})

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=42, yaw=42, pitch=4, zoom=1.2)
