"""Salvard, the lifter of the deck Trooper: two fans as wide as a room, and between them one box that has to arrive."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper_machines import *

m = Machine('salvard', 'Salvard, Lifter of the Line', '11', tall=2.6, role='small', attribute='LIGHT', level=4, atk=1400, defense=1900, range='ranged',
            lore='It has never been asked what is in the box. Wherever the line breaks, the box is set down, and an hour later the line stands again.')
m.hull(1.5)

# ---- the back of the lifter: a blunt wedge that runs out into a tail
body = slab([(-1.72, .26, .20, 1.36, 1.56), (-1.34, .44, .34, 1.20, 1.84), (-.55, .52, .42, 1.14, 2.06), (.86, .52, .42, 1.14, 2.06), (1.30, .34, .28, 1.36, 2.00), (2.20, .15, .12, 1.62, 1.88)], .09, .018, 1)


def bp(t):
    top = t.soft(t.n[:, 2] - .4); D = above(t, (0, .50, 2.06))
    b = D.box(0, 0, .50, .46, .04); cut(t, np.clip(b - D.box(0, 0, .45, .41, .03), 0, 1)); f = b * t.stripes(t.wy, .095, .5); t.paint('#15181a', b * .9); t.paint(GUN, f).raise_(.010, f)
    t.paint(IVO, above(t, (0, -.02, 2.06), .30).text(m.num) * top)
    for q in (1, -1):
        F = flank_(t, q, (q * .5, -.98, 1.62)); bolts(t, F, [(a, b) for a in (-.26, .26) for b in (.16, -.16)], .014)
        t.paint(IVO, flank_(t, q, (q * .2, 1.62, 1.74), .20).text(m.num))


m.add(body.use('stone').brush(armour(lambda t: t.soft(-t.wy - 1.22), lambda t: [t.band(t.wy, k, .016) for k in (-1.22, -.50, .84, 1.36)], bp, low=.1)), 'hull')
hood = slab([(-1.40, .06, .04, 1.72, 1.80), (-1.02, .26, .17, 1.80, 2.08), (-.52, .28, .18, 1.98, 2.20), (-.18, .16, .11, 2.02, 2.12)], .06, .016)
m.add(hood.use('gem').brush(lambda t: (t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#12181c'), (.7, '#27343c'), (1, '#5d7480')])), t.paint('#e0921c', t.band(t.wy, -.62, .035)))), 'hull')

# ---- the box
m.bone('box', (0, .15, 1.16), (0, .15, .8), 'hull')
BZ, BL = .82, 1.0
box = slab([(.15 - BL, .52, .52, BZ - .34, BZ + .34), (.15 - BL + .10, .58, .58, BZ - .40, BZ + .40), (.15 + BL - .10, .58, .58, BZ - .40, BZ + .40), (.15 + BL, .52, .52, BZ - .34, BZ + .34)], .07, .020, 2)


def xp(t):
    for q in (1, -1):
        t.paint(GRN_D, flank_(t, q, (q * .58, .15, BZ + .01), .64).sign()); F = flank_(t, q, (q * .58, .15, BZ))
        bolts(t, F, [(a, b) for a in (-.86, -.66, .66, .86) for b in (.27, -.27)], .018)
        h, d = flank_(t, q, (q * .58, .15, BZ - .30)).hazard(1.06, .08, .13); t.paint('#e0a020', h); t.paint('#15181a', d)
    N = nose_(t, (0, .15 - BL, BZ)); t.paint(GRN_D, nose_(t, (0, .15 - BL, BZ), .44).text(m.num)); bolts(t, N, [(a, b) for a in (-.42, .42) for b in (.24, -.24)], .018)
    S = stern(t, (0, .15 + BL, BZ)); cut(t, t.band(t.wx, 0, .02) * t.soft(t.n[:, 1] - .5)); k = S.box(.09, 0, .035, .34, .01) + S.box(-.09, 0, .035, .34, .01); t.paint(GUN, k).raise_(.02, k)


m.add(box.use('stone').brush(armour(lambda t: 1 - t.soft(np.abs(t.wy - .15) - .97), lambda t: [t.band(t.wy, .15 + k, .020) for k in (-.76, .76)], xp, low=.12)), 'box')
m.bone('fx_box', (0, .15, BZ), (0, .15, BZ + .3))                           # the same box once more, on a bone of its own: this one flies
twin = slab([(.15 - BL, .52, .52, BZ - .34, BZ + .34), (.15 - BL + .10, .58, .58, BZ - .40, BZ + .40), (.15 + BL - .10, .58, .58, BZ - .40, BZ + .40), (.15 + BL, .52, .52, BZ - .34, BZ + .34)], .07, 0)
m.add(twin.use('stone').brush(armour(lambda t: 1 - t.soft(np.abs(t.wy - .15) - .97), lambda t: [t.band(t.wy, .15 + k, .020) for k in (-.76, .76)], xp, low=.12)), 'fx_box')
for y in (-.52, .82):                                                      # the grips that hold it
    for q in (1, -1):
        m.add(slab([(y - .09, .045, .045, .98, 1.44), (y + .09, .045, .045, .98, 1.44)], .02, .010).move(q * .585).use('metal').brush(lambda t: (metal(t, GREY, 0.), t.paint('#e0a020', t.band(t.wz, 1.10, .06)))), 'hull')

# ---- the two fans, each in a ring
FC, FR = A(1.50, .10, 1.80), .80
prof = [(FR - .02, -.26), (FR + .07, -.24), (FR + .13, -.06), (FR + .13, .12), (FR + .08, .23), (FR, .26), (FR - .06, .20), (FR - .08, .05), (FR - .06, -.16)]
for q, n in ((1, '.L'), (-1, '.R')):
    c = FC * A(q, 1, 1)
    m.bone('duct' + n, c, c + A(0, 0, .4), 'hull'); m.bone('rotor' + n, c, c + A(0, 0, .2), 'duct' + n)
    ring = hoop(prof)

    def rp(t, q=q):
        a_, r = np.arctan2(t.y, t.x), np.hypot(t.x, t.y); out = t.soft(r - FR - .04)
        metal(t, (GRN_D, GRN, GRN_L), 0.); iv = t.soft(np.cos(a_ + pi / 2) - .80, .02) ; t.paint(IVO, iv * t.soft(r - FR + .03))
        t.paint('#2a2f33', (1 - t.soft(r - FR + .035)) * .9); t.paint('#e0a020', t.band(t.z, -.19, .04) * out)
        cut(t, t.stripes(a_ + pi / 12, pi / 6, .018) * t.soft(r - FR + .02)); worn(t, .262 - np.abs(t.z), 4, .8)
    m.add(ring.move(*c).use('stone').brush(rp), 'duct' + n)
    m.lit(hoop([(FR - .13, -.215), (FR - .06, -.245), (FR - .02, -.225), (FR - .07, -.17)], 48, 60).move(*c), 'duct' + n, '#ffd27a', '#f0a024', lambda t: np.abs(t.z + .215) / .03)      # the light under the fan
    m.add(many([slab([(-FR + .04, .040, .030, -.17, -.09), (FR - .04, .040, .030, -.17, -.09)], .015, 0).rot(z=45 + 90 * i) for i in range(2)]).move(*c).use('metal').brush(lambda t: metal(t, GREY, 0.)), 'duct' + n)
    bl = [slab([(.10, .07, .07, .0, .03), (.35, .10, .10, .0, .028), (FR - .11, .075, .075, .0, .02)], .008, 0).rot(y=q * 20).rot(z=60 * i) for i in range(6)]
    m.add(many(bl).move(*c).use('metal').brush(lambda t: (metal(t, ('#3a444c', '#66737c', '#b3bec3'), 0.), t.paint('#e0a020', t.band(np.hypot(t.x, t.y), FR - .17, .05)))), 'rotor' + n)
    m.add(lathe([(0, .16), (.07, .13), (.13, .04), (.14, -.16), (.08, -.24), (0, -.26)], 20, 1, 40).move(*c).use('metal').brush(lambda t: (metal(t, (GRN_D, GRN, GRN_L), 0.), t.paint(IVO, t.band(t.z, .02, .03)))), 'rotor' + n)
    a = slab([(-.24, .30, .30, 1.70, 1.86), (.36, .30, .30, 1.72, 1.86)], .05, .014).move(q * .62)
    m.add(a.use('stone').brush(armour(None, lambda t, q=q: [t.band(np.abs(t.wx), .62, .02)], None, c=GREY, low=0.)), 'hull')

# ---- the tail
wing = slab([(1.86, .74, .74, 1.76, 1.82), (2.24, .74, .74, 1.76, 1.82)], .02, .010)
m.add(wing.use('stone').brush(armour(lambda t: t.soft(np.abs(t.wx) - .54), lambda t: [t.band(np.abs(t.wx), .53, .016)], None, low=0.)), 'hull')
for q in (1, -1):
    ol = [(1.72, 1.66), (2.02, 2.42), (2.34, 2.42), (2.36, 1.60), (2.0, 1.52)]
    m.add(side_plate(ol, q * .76, .06, .014).use('stone').brush(armour(lambda t: t.soft(t.wz - 2.10), lambda t: [t.band(t.wz, 2.09, .016)], lambda t, q=q: (t.paint('#e0a020', t.band(t.wz, 2.02, .05)), t.paint(IVO, flank_(t, q, (q * .79, 2.14, 1.82), .20).sign())), low=0.)), 'hull')

# ---- the gun under the chin
GZ = 1.22
m.bone('gun', (0, -1.05, GZ), (0, -1.4, GZ), 'hull')
g = barrel([(-.30, .10, .11), (-.22, .13, .14), (.24, .13, .14), (.30, .070, .078), (.86, .062, .068), (.90, .095, .10), (1.16, .095, .10), (1.20, .07, .075)], 20, 1.5, 1, .018, (0, 1)).move(0, -1.05, GZ)
m.add(g.use('metal').brush(lambda t: (metal(t, GREY, 0.), t.paint(IVO, t.band(t.z, .56, .14)), t.paint('#e0a020', t.band(t.z, .12, .05)), inside(t, '#0f1214'))), 'gun')

# ---- light and wind
torn(m, 'crash', 2.1, 1.7, 8, EARTH_); torn(m, 'planks', 2.3, 1.5, 7, (IVO, GRN_L, GRN_D), seed=4)
m.dust(14, r=.17, col=('#7f7460', '#c2b697')); m.shockring('ring', 1.0, .14); m.shockring('ring2', 1.0, .2, '#ffd98a', '#c08a3a', .7)
m.stance({'hull': dict(rot=(3, -4, 0), loc=(0, 0, .22)), 'duct.L': (8, 0, 0), 'duct.R': (8, 0, 0)})


def spin(L, turns):
    return lambda a, f: [a._set('rotor' + n, quat((0, 0, (q * 360. * turns * f / L + 180) % 360 - 180))) for q, n in ((1, '.L'), (-1, '.R'))]


def ducts(K, tr):
    for n, q in (('.L', 1), ('.R', -1)):
        T(K, 'duct' + n, {f: (v[0], q * v[1], 0) for f, v in tr.items()})


K = {}; T(K, 'hull', {0: (0, 0, 0), 24: (.8, 1.5, 0, .03, 0, .06), 48: (0, 0, 0), 72: (-.8, -1.5, 0, -.03, 0, .06), 96: (0, 0, 0)}); ducts(K, {0: (0, 0), 24: (-4, 0), 72: (4, 0), 96: (0, 0)})
m.move('idle', 96, K, live=spin(96, 4), loop=True, step=2)

K, H, GO, END = {}, 27, 15, -10.                                            # it swings the box on its grips and throws it; lighter, it jumps up; a new one comes down out of the belly
T(K, 'hull', {0: (0, 0, 0), 4: (-3, 0, 0, 0, .15, .35), 8: (-9, 0, 0, 0, .55, .80), 12: (4, 3, 0, 0, .10, .92), GO: (13, 4, 0, 0, -.55, .85), 19: (4, 4, 0, 0, -.45, 1.15), H: (-7, 4, 0, 0, .10, 1.75), 32: (-3, 13, 0, .10, .30, 1.70), 38: (3, -10, 0, -.08, .22, 1.35), 45: (1, 6, 0, .04, .10, .85), 53: (0, -2, 0, 0, .04, .40), 66: (0, 0, 0)})
T(K, 'box', {0: (0, 0, 0), 3: (6, 0, 0), 8: (36, 0, 0), 12: (0, 0, 0), GO: (-46, 0, 0), GO + 1: (-46, 0, 0), 46: (0, 0, 0, 0, 0, .70), 49: (0, 0, 0, 0, 0, .70), 58: (0, 0, 0, 0, 0, -.06), 62: (0, 0, 0), 66: (0, 0, 0)})
for f, k in ((0, 1.), (GO - 1, 1.), (GO, .001), (47, .001), (49, .72), (56, 1.), (66, 1.)): K.setdefault(f, {}).setdefault('box', {})['scale'] = k
ducts(K, {0: (0, 0), 7: (-16, 0), 15: (20, 0), 26: (-8, 0), 34: (4, 0), 46: (-6, 0), 66: (0, 0)})
C0 = A(0, .15, BZ); way = {GO - 1: (0, -1.05, 1.95), GO + 3: (0, -3.4, 3.5), GO + 7: (0, -6.6, 4.1), H - 1: (0, END + .75, 1.75), H: (0, END + .10, 1.10)}
fr = sorted(way); F = np.arange(GO - 1, H + 1); P = np.stack([pchip(fr, [way[f][i] for f in fr], F.astype(float)) for i in range(3)], 1)
R_ = pchip([GO - 1, GO + 3, GO + 7, H], [-44., -150., -280., -398.], F.astype(float))                     # one tumble, and it lands on its corner
show(K, 'fx_box', *((int(f), 1., tuple(p - C0), (r, 10 * smoothstep(f, GO, H) * 2.4, 0)) for f, p, r in zip(F, P, R_)), (H + 2, 1.05, (0, END - .05 - .15, .95 - BZ), (-404., 26, 0)), (H + 4, .5, (0, END - .2, .7 - BZ), (-410., 30, 0)))
burst(K, 'planks', H, (0, END, .25), 1., 18); burst(K, 'crash', H + 1, (0, END, .03), 1., 20)
m.move('attack', 66, K, live=spin(66, 4), step=1, hit=H)

K, GA, GB = {}, 15, 48                                                      # it sets the box down and turns both fans against the enemy
T(K, 'hull', {0: (0, 0, 0), GA: (-3, 4, 0, 0, 0, -.60), 28: (-3, 4, 0, 0, 0, -.60), 31: (-5, 4, 0, 0, .14, -.58), 38: (-3, 4, 0, 0, 0, -.60), GB: (-3, 4, 0, 0, 0, -.60), 66: (0, 0, 0)}); ducts(K, {0: (0, 0), GA: (76, 14), GB: (76, 14), 66: (0, 0)})
e = (0, -1.2, .04); m.puff(K, GA - 3, (0, -.9, .1), 2.2, 14, 20, .4, 1.); show(K, 'fx_ring', (GA, .3, e), (GA + 7, 1.9, e), (GA + 14, 2.3, e), (GA + 15, .01, e)); show(K, 'fx_ring2', (30, .3, e), (37, 1.9, e), (43, 2.3, e), (44, .01, e))
m.move('defend', 66, K, live=spin(66, 5), step=2, guard=(GA, GB))

K = {}                                                                      # it falls out of the sky, catches itself a hand above the ground
T(K, 'hull', {0: (14, -10, -40, 0, 3.4, 5.6), 14: (8, -14, -22, 0, 1.4, 2.4), 25: (-9, 4, 0, 0, -.1, -.40), 35: (3, -2, 0, 0, 0, .16), 46: (0, 0, 0), 66: (0, 0, 0)}); ducts(K, {0: (26, 0), 14: (10, 0), 25: (-16, 0), 40: (0, 0)})
e = (0, 0, .04); m.puff(K, 21, (0, 0, .1), 2.1, 14, 24, .4, 1.1); show(K, 'fx_ring', (22, .3, e), (29, 1.9, e), (37, 2.4, e), (38, .01, e))
m.move('summon', 66, K, live=spin(66, 5), step=2)
m.make(dict(clip='attack', frame=20, yaw=36, pitch=10, zoom=1.10))
