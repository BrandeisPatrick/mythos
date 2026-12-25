"""Pavisard, the shield wall of the deck Trooper: three plates as tall as a house door and as wide as a street, pushed by a small stubborn crawler."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper_machines import *

m = Machine('pavisard', 'Pavisard, Wall of the Third Line', '27', tall=2.5, role='small', level=4, atk=1300, defense=2100, range='melee', reach=2.6,
            lore='It was given a shield as tall as a door and told to hold the doorway. When the house around it fell, it saw no reason to change its orders.')
m.hull(.6)
m.bone('wall', (0, -.95, .9), (0, -1.4, .9), 'hull')
m.tracks(.62, .40, (-.72, 1.62), .70, links=30, n=3)

hull = slab([(-.80, .42, .42, .40, .90), (-.60, .42, .66, .26, 1.02), (1.10, .42, .66, .26, 1.02), (1.54, .42, .58, .32, .92), (1.68, .38, .46, .46, .74)], .07, .018)


def hp(t):
    D = above(t, (0, .62, 1.02)); top = t.soft(t.n[:, 2] - .4)
    b = D.box(0, -.52, .74, .46, .04); cut(t, np.clip(b - D.box(0, -.52, .69, .41, .03), 0, 1)); f = b * t.stripes(t.wx, .105, .5); t.paint('#15181a', b * .9); t.paint(GUN, f).raise_(.012, f)
    t.paint(IVO, above(t, (0, .30, 1.02), .42).text(m.num) * top); bolts(t, D, [(q * .54, k) for q in (1, -1) for k in (.62, .54, -.78, -.86)], .015)
    S = stern(t, (0, 1.7, .62)); h, d = S.hazard(.70, .11, .15); k = t.soft(t.wy - 1.56); t.paint('#e0a020', h * k); t.paint('#15181a', d * k)


m.add(hull.use('stone').brush(armour(None, lambda t: [t.band(t.wy, k, .016) * t.soft(t.n[:, 2] - .3) for k in (.0, .62)], hp, dirt=.5)), 'hull')
for q in (1, -1):                                                         # exhausts, and the rams that push the wall
    m.add(pipe([(q * .44, 1.02, .98), (q * .44, 1.16, 1.32), (q * .46, 1.42, 1.52)], [.075, .08, .09], 14, 4, cap='flat').use('metal').brush(lambda t: (t.paint(t.ramp(t.wz, [(1., '#3b4043'), (1.35, '#5c4a3a'), (1.5, '#1d1b1a')])), cut(t, t.stripes(t.z, .085, .25)))), 'hull')
    for z in (.62, 1.10):
        m.add(pipe([(q * .36, -.30, z * .5 + .38), (q * .36, -.86, z)], .075, 14, 1).use('metal').brush(lambda t: metal(t, GREY, .1)), 'hull')
        m.add(pipe([(q * .36, -.62, z * .8 + .13), (q * .36, -1.18, z)], .048, 12, 1).use('metal').brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#7f8a8e'), (1, '#dfe6e4')]))), 'wall')

# ---- the wall: a middle plate and two wings on hinges, each a thick bent slab with a crown like a prow
Y, H0, H1 = -1.42, .10, 2.42


def leaf(x0, x1, top0, top1, thick=.20, bow=.0):
    """An upright armour plate from x0 to x1; its top runs from top0 to top1. Drawn in x-z, painted as t.x, t.z."""
    cx, w = (x0 + x1) / 2, (x1 - x0) / 2
    o = [(x0 + .08, H0), (x1 - .08, H0), (x1, H0 + .10), (x1, top1 - .10), (x1 - .10, top1), (x0 + .10, top0), (x0, top0 - .10), (x0, H0 + .10)]
    g = panel(o, thick, .035); g.p0 = g.v.copy()
    return g


def wall_paint(kind, x0, x1):
    c, w = (x0 + x1) / 2, x1 - x0

    def fn(t):
        F = t.soft(-t.n[:, 1] - .4); x, z = t.x, t.z
        metal(t, (GRN_D, GRN, GRN_L), .5)
        S = Stencil(t, (c, 0, 1.25), size=1., deep=9)
        if kind == 0:
            iv = t.band(z, 1.42, .92) * F; t.paint(t.ramp(z, [(.9, IVO_D), (1.9, IVO)]), iv)
            for e in (.955, 1.885):
                cut(t, t.band(z, e, .022) * F)
            t.paint(GRN_D, Stencil(t, (c, 0, 1.42), size=.72, deep=9).text(m.num) * F)
        else:
            t.paint(IVO, Stencil(t, (c, 0, 1.46), size=.52, deep=9).sign() * F); o = S.box(0, .20, w - .22, 1.22, .10); cut(t, np.clip(o - S.box(0, .20, w - .27, 1.17, .08), 0, 1) * F)
        h, d = Stencil(t, (c, 0, .50), size=1., deep=9).hazard(w - .16, .24, .26, .02); t.paint('#e0a020', h * F); t.paint('#15181a', d * F)
        bolts(t, S, [(q * (w / 2 - .10), b) for q in (1, -1) for b in (-.92, -.84, -.38, -.30, .84, .92)], .022)
        B = 1 - t.soft(-t.n[:, 1] + .4)                                      # the back: ribs
        k = t.band(np.abs(x - c), w * .28, .09) * B; t.paint(GUN, k).raise_(.014, k); k = t.band(z, 1.25, .10) * B; t.paint(GUN, k).raise_(.014, k)
        worn(t, np.minimum(np.minimum(z - H0, w / 2 - np.abs(x - c)), 9), 3 + kind, 1.8)
        n = .5 * t.noise(.30, 11 + kind, 2) + .5 * t.noise(.09, 4, 1); t.paint('#8d979a', t.soft((n - .80) * .05) * F * .7)      # a few clean scars
        t.paint('#7b6a4c', .75 * (1 - smoothstep(z + .12 * t.noise(.3, 8, 2), .12, .62)))
    return fn


WX = .92
m.add(leaf(-WX, WX, H1, H1, .22).move(0, Y, 0).use('stone').brush(wall_paint(0, -WX, WX)), 'wall')
for q, n in ((1, '.L'), (-1, '.R')):
    c = A(q * (WX + .07), Y + .02, 1.2)
    m.bone('wing' + n, c, c + A(0, 0, .5), 'wall')
    a, b = sorted((q * (WX + .14), q * (WX + 1.20)))
    g = leaf(a, b, H1 - .02 if q > 0 else H1 + .36, H1 + .36 if q > 0 else H1 - .02, .18)
    m.add(g.move(0, Y, 0).use('stone').brush(wall_paint(q, a, b)), 'wing' + n)
    m.lit(slab([(Y - .035, .030, .030, H0 + .22, H1 - .16), (Y + .035, .030, .030, H0 + .22, H1 - .16)], .01, 0).move(q * (WX + .07)), 'wall', '#ffd27a', '#f0a024', lambda t: np.abs(t.wz - 1.3) / 1.0)      # light in the hinge
    for z in (.42, 1.25, 2.05):
        m.add(lathe([(.075, z - .12), (.085, z - .10), (.085, z + .10), (.075, z + .12)], 16, 1, 40).move(c[0], c[1] + .10, 0).use('metal').brush(lambda t: metal(t, GREY, 0.)), 'wall')
crown = slab([(Y - .20, .60, .52, H1 - .10, H1 + .08), (Y + .14, .60, .52, H1 - .10, H1 + .12)], .05, .018)
m.add(crown.use('stone').brush(armour(None, lambda t: [t.stripes(t.wx, .24, .10)], c=GREY, low=0.)), 'wall')
foot_ = slab([(Y - .34, .84, .84, .05, .11), (Y - .10, .90, .90, .05, .34), (Y + .12, .90, .90, .05, .34)], .03, .014)            # the blade along the ground
m.add(foot_.use('metal').brush(lambda t: (metal(t, GREY, .2), worn(t, t.wy - Y + .33, 4, 2.4))), 'wall')

m.dust(12, r=.19, col=('#7f7460', '#c2b697')); m.shockring('ring', 1.0, .14); m.shockring('ring2', 1.0, .2, '#ffd98a', '#c08a3a', .7)
# a pane of light that closes over the wall
m.bone('fx_pane', (0, 0, 0), (0, 0, .3)); PW, PH_ = 2.35, 2.95
pn = lambda x, z: (x, Y - .42 + .10 * x * x, z)
pane = loft([[pn(x, z) for z in np.linspace(.08, PH_, 8)] for x in np.linspace(-PW, PW, 21)]).paint('#ffb43a').use('fx'); pane.col[:, 3] = .13; m.add(pane, 'fx_pane', fx=True)


def strip(P, w, al, c):
    P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2
    g = loft([[pn(*q) for q in P - n], [pn(*q) for q in P + n]]).paint(c).use('fx'); g.col[:, 3] = al; m.add(g, 'fx_pane', fx=True)


for z in (.08, PH_):
    strip([(x, z) for x in np.linspace(-PW, PW, 21)], .06, .85, '#ffdc92')
for x in (-PW, PW):
    strip([(x, z) for z in np.linspace(.08, PH_, 5)], .06, .85, '#ffdc92')
for z0 in (.55, 1.25, 1.95):
    for q in (1, -1):
        strip([(q * u, z0 + .34 * u) for u in np.linspace(0, 1.9, 9)], .05, .5, '#ffcf73')
m.stance({'wing.L': (0, 0, 34), 'wing.R': (0, 0, -34)})

K = {}; T(K, 'hull', {0: (0, 0, 0), 24: (.15, 0, 0, 0, 0, .008), 48: (0, 0, 0), 72: (-.15, 0, 0, 0, 0, .008), 96: (0, 0, 0)})
for n, q in (('.L', 1), ('.R', -1)):
    T(K, 'wing' + n, {0: (0, 0, 0), 48: (0, 0, q * 4), 96: (0, 0, 0)})
m.move('idle', 96, K, loop=True, step=3)

K, HIT = {}, 30                                                             # it rolls back, folds to a wedge, and rams
T(K, 'hull', {0: (0, 0, 0), 12: (1.2, 0, 0), 20: (-2.2, 0, 0), HIT: (3.6, 0, 0, 0, 0, -.03), HIT + 6: (-.8, 0, 0), HIT + 14: (0, 0, 0), 70: (0, 0, 0)})
T(K, 'wall', {0: (0, 0, 0), 14: (0, 0, 0, 0, .22, .0), HIT - 2: (0, 0, 0, 0, .20, .0), HIT + 1: (0, 0, 0, 0, -.38, 0), HIT + 12: (0, 0, 0, 0, -.30, 0), 56: (0, 0, 0)})
for n, q in (('.L', 1), ('.R', -1)):
    T(K, 'wing' + n, {0: (0, 0, 0), 14: (0, 0, q * 22), HIT - 3: (0, 0, q * 22), HIT + 2: (0, 0, -q * 10), HIT + 14: (0, 0, -q * 10), 60: (0, 0, 0)})
impact(m, K, HIT, (0, -4.1), 1.35)
m.move('attack', 72, K, way={0: 0, 12: -.55, 18: -.4, HIT: 2.35, HIT + 12: 2.35, 62: 0, 72: 0}, step=1, hit=HIT)

K, GA, GB = {}, 14, 48                                                      # the wings swing out, the blade bites, light closes over it
for n, q in (('.L', 1), ('.R', -1)):
    T(K, 'wing' + n, {0: (0, 0, 0), GA: (0, 0, -q * 32), GB: (0, 0, -q * 32), 64: (0, 0, 0)})
T(K, 'hull', {0: (0, 0, 0), 7: (-1.2, 0, 0, 0, 0, .05), GA: (.6, 0, 0, 0, 0, -.05), 28: (.6, 0, 0, 0, 0, -.05), 31: (-1.2, 0, 0, 0, .10, -.05), 38: (.6, 0, 0, 0, 0, -.05), GB: (.6, 0, 0, 0, 0, -.05), 64: (0, 0, 0)})
z0 = (0, 0, 0); show(K, 'fx_pane', (GA - 2, (.8, 1, .04), z0), (GA + 4, (1, 1, 1.02), z0), (29, 1, z0), (31, (1.02, 1, 1.02), z0), (37, 1, z0), (GB, 1, z0), (GB + 5, (.95, 1, .03), z0)); m.puff(K, GA, (0, -1.4, 0), 1.7, 12, 18, .35, 1.)
m.move('defend', 64, K, step=2, guard=(GA, GB))

K = {}
T(K, 'hull', {0: (-1, 0, 0), 18: (-1, 0, 0), 27: (2.8, 0, 0, 0, 0, -.03), 34: (-.8, 0, 0), 42: (0, 0, 0)}); T(K, 'wall', {0: (0, 0, 0, 0, .2, .10), 34: (0, 0, 0, 0, .2, .10), 42: (0, 0, 0), 66: (0, 0, 0)})
for n, q in (('.L', 1), ('.R', -1)):
    T(K, 'wing' + n, {0: (0, 0, q * 50), 32: (0, 0, q * 50), 46: (0, 0, -q * 24), 56: (0, 0, 0)})
for i, f in enumerate((0, 8, 42)):
    m.puff(K, f, (0, (4.0, 2.4, -1.4)[i], 0), 1.3, 4, 18, .4, 1.1, first=4 * i)
m.move('summon', 66, K, way={0: -4.4, 21: -.4, 28: .12, 36: 0, 66: 0}, step=2)
m.make(dict(clip='idle', frame=0, yaw=56, pitch=5, zoom=1.08))
