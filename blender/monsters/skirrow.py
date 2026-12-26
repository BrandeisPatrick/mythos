"""Skirrow, the scout of the deck Trooper: a needle of a skimmer that flies a hand above the ground, almost all of it barrel and engine."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper_machines import *
from human import spline as _sp

m = Machine('skirrow', 'Skirrow, Needle of the First Line', '03', tall=1.6, role='small', level=3, atk=1500, defense=1200, range='ranged',
            lore='It goes ahead of the line by a day and sends back one word at a time. So far the word has always been "come".')
m.hull(.72)

# ---- the body: one long wedge, sharp in front, cut off square behind
body = slab([(-2.55, .05, .04, .62, .70), (-1.80, .20, .15, .52, .84), (-.90, .36, .28, .46, 1.00), (.10, .52, .38, .42, 1.14), (1.00, .56, .40, .44, 1.12), (1.46, .46, .34, .52, 1.02)], .07, .016)


def bp(t):
    top = t.soft(t.n[:, 2] - .3); D = above(t, (0, .42, 1.12))
    t.paint(GRN_D, Stencil(t, (0, -1.02, 1.), (-1, 0, 0), (0, -1, 0), .30, 'w', 9).text(m.num) * top)
    for q in (1, -1):
        F = flank_(t, q, (q * .5, .46, .76)); o = F.box(0, 0, .62, .26, .05); t.paint('#15181a', o).raise_(-.014, o); f = o * t.stripes(t.wy, .085, .5); t.paint(GUN, f)      # the intake
        t.paint(IVO, flank_(t, q, (q * .4, -.42, .74), .24).sign()); bolts(t, F, [(a, b) for a in (-.40, .40) for b in (.10, -.10)], .013)


m.add(body.use('stone').brush(armour(lambda t: t.soft(-t.wy - .62), lambda t: [t.band(t.wy, k, .016) for k in (-.62, -1.72, .02, .92)], bp, low=.2, edge=lambda t: t.wy + 2.55)), 'hull')
cano = slab([(-.62, .05, .03, 1.00, 1.06), (-.20, .17, .10, 1.02, 1.22), (.42, .19, .12, 1.08, 1.27), (.86, .10, .07, 1.08, 1.17)], .05, .016)      # the dark hood over the pilot's place
m.add(cano.use('gem').brush(lambda t: (t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#12181c'), (.7, '#27343c'), (1, '#5d7480')])), t.paint('#e0921c', t.band(t.wy, .34, .035)))), 'hull')

# ---- the long gun under the nose, longer than the craft
GZ = .47
gun = barrel([(-1.10, .12, .13), (-.98, .16, .17), (.80, .16, .17), (.92, .095, .10), (2.35, .070, .075), (2.40, .115, .12), (2.92, .115, .12), (2.97, .085, .09)], 24, 3.4, 1, .018, (0, 1)).move(0, -.55, GZ)
m.bone('gun', (0, .2, GZ), (0, -.4, GZ), 'hull')


def gp(t):
    z = t.z; metal(t, GREY, .1)
    t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, IVO_D), (.6, IVO), (1, '#f6f1e2')]), np.maximum(t.band(z, 1.40, .50), t.band(z, 2.44, .05)))
    for e in (.0, .40, 1.14, 1.66):
        cut(t, t.band(z, e, .016))
    for q in (1, -1):
        for e in (2.56, 2.68, 2.80):
            k = flank(t, q, e, 1.).box(0, 0, .045, .13, .015); t.paint('#0f1214', k).raise_(-.010, k)
    k = t.band(z, .62, .10); t.paint('#e0a020', k); t.paint('#15181a', k * t.stripes(z + t.x + t.y, .10, .45)); inside(t, '#0f1214')


m.add(gun.use('metal').brush(gp), 'gun')
for q in (1, -1):                                                          # light along the breech
    m.lit(slab([(-.95, .012, .012, GZ - .025, GZ + .025), (-.35, .012, .012, GZ - .025, GZ + .025)], .005, 0).move(q * .160), 'gun', '#ffd98a', '#f0a024', lambda t: np.abs(t.wy + .65) / .3)

# ---- two blades swept forward carry the hover pads
for q, n in ((1, '.L'), (-1, '.R')):
    c = A(q * .48, .62, .82); m.bone('arm' + n, c, c + A(q * .5, -.2, -.1), 'hull')
    P = np.array([(q * .40, .74, .86), (q * .82, .56, .90), (q * 1.20, .16, .80), (q * 1.34, -.48, .62)])
    w = sweep(_sp(P, 5), (0, 0, 1), np.interp(np.linspace(0, 1, 16), [0, .5, 1], [.40, .32, .20]), .055, 0, 14, sq=.55)

    def wg(t, L=w.p0[:, 2].max(), q=q):
        k = t.z / L; metal(t, (GRN_D, GRN, GRN_L), .15); t.paint(IVO, t.band(k, .50, .20)); cut(t, t.band(k, .39, .012) + t.band(k, .61, .012)); worn(t, .30 - np.abs(t.x) + 9 * (k > .9), 3, 1.)
        t.paint('#e0a020', t.band(k, .68, .03))
    m.add(w.use('stone').brush(wg), 'arm' + n)
    pad = slab([(-1.28, .06, .05, .40, .52), (-1.06, .19, .16, .32, .66), (.10, .21, .17, .32, .70), (.38, .13, .10, .40, .60)], .06, .016).move(q * 1.36)
    m.add(pad.use('stone').brush(armour(lambda t: t.soft(-t.wy - .74), lambda t: [t.band(t.wy, k, .015) for k in (-.74, -.14)], lambda t, q=q: (t.paint(IVO, flank_(t, q, (q * 1.57, -.44, .52), .22).text(m.num)), bolts(t, flank_(t, q, (q * 1.57, -.1, .52)), [(a * q, b) for a in (-.12, .12) for b in (.09, -.09)], .013)), low=.2)), 'arm' + n)
    m.lit(slab([(-.92, .10, .10, .295, .33), (.02, .11, .11, .295, .33)], .02, 0).move(q * 1.36), 'arm' + n, '#ffd27a', '#ee9418', lambda t: np.abs(t.wy + .45) / .5)

# ---- the engine: one ring as big as the hull, a turbine in it, two fins
EC = A(0, 1.48, .86)
nac = lathe([(.44, -.34), (.52, -.26), (.55, -.06), (.55, .16), (.47, .44), (.41, .46), (.40, .38), (.45, .10), (.44, -.22), (.40, -.30)], 40, 1, 35)
nac.f = nac.f; nac = nac.rot(x=-90).move(*EC)
m.add(turned(nac).use('stone').brush(armour(lambda t: t.band(t.z, .06, .16), lambda t: [t.band(t.z, k, .014) for k in (-.03, .15)] + [t.stripes(np.arctan2(t.x, t.y) * .55, .345, .045)], lambda t: t.paint('#2a2624', t.soft(t.z - .33) * .8), c=GREY, low=.1)), 'hull')
m.bone('fan', EC, EC + A(0, 0, .3), 'hull')
bl = [slab([(-.03, .05, .03, .10, .41), (.03, .05, .03, .10, .41)], .012, 0).rot(z=24).rot(y=i * 40) for i in range(9)]
m.add(many(bl).move(EC[0], EC[1] - .10, EC[2]).use('metal').brush(lambda t: metal(t, ('#3a444c', '#66737c', '#b3bec3'), 0.)), 'fan')
m.lit(lathe([(.0, .0), (.10, .02), (.26, .02), (.385, .0)], 30, 1, 60).rot(x=-90).move(EC[0], EC[1] + .22, EC[2]), 'hull', '#fff0c4', '#e87f12', lambda t: np.hypot(t.x, t.y) / .385)
for q in (1, -1):
    fin = panel([(1.0, 1.06), (1.62, 1.26), (2.16, 1.86), (2.34, 1.86), (1.98, 1.02), (1.72, .94)], .055, .014); fin.p0 = fin.v.copy(); v = fin.v
    fin.v = np.stack([q * (.30 + (v[:, 2] - 1.0) * .42) + v[:, 1], v[:, 0], v[:, 2]], 1)
    m.add(turned(fin).use('stone').brush(armour(lambda t: t.soft(t.z - 1.50), lambda t: [t.band(t.z, 1.49, .016)], lambda t: t.paint('#e0a020', t.band(t.z, 1.42, .05)), low=0.)), 'hull')

# ---- light
m.flash((0, -3.55, GZ), 'gun', .15, .55)
for i in range(3): tracer(m, f'shot{i}', .20, 1.55)
torn(m, 'spray', 1.5, 1.2, 7, EARTH_)
m.bone('fx_jet', EC + A(0, .3, 0), EC + A(0, .8, 0), 'hull')
for k, l, c, al in ((1., 1., '#ff8f22', .22), (.66, .8, '#ffb23c', .4), (.34, .6, '#fff0c8', .85)):
    g = tube([(0, .24, 0), (0, .5, 0), (0, .24 + .6 * l, 0), (0, .24 + 1.5 * l, 0)], [.34 * k, .37 * k, .24 * k, 0], 16, 4, sharp=180).paint(c).use('fx'); g.col[:, 3] = al * (1 - smoothstep(g.v[:, 1], .4, .24 + 1.5 * l) * .85); m.add(g.move(EC[0], EC[1] + .1, EC[2]), 'fx_jet', fx=True)
m.dust(10, r=.15, col=('#7f7460', '#c2b697')); m.shockring('ring', 1.0, .14)
BANK = -7.
m.stance({'hull': dict(rot=(-3, BANK, 0), loc=(0, 0, .16))})
spin = lambda n: (lambda a, f: a._set('fan', quat((0, (n * f * 40. / 3 + 180) % 360 - 180, 0))))

K = {}; T(K, 'hull', {0: (0, 0, 0), 24: (.6, 1.5, 0, 0, 0, .05), 48: (0, 0, 0, 0, 0, .0), 72: (-.6, -1.5, 0, 0, 0, .05), 96: (0, 0, 0)}); T(K, 'arm.L', {0: (0, 0, 0), 48: (0, -2, 0), 96: (0, 0, 0)}); T(K, 'arm.R', {0: (0, 0, 0), 48: (0, 2, 0), 96: (0, 0, 0)})
m.move('idle', 96, K, live=spin(1.), loop=True, step=2)

K, H, END = {}, 31, -9.5                                                    # the tail dips, it darts forward low on its side, levels, three rounds one behind the other, rolls away and comes round
T(K, 'hull', {0: (0, 0, 0), 6: (-9, 0, 0, 0, .50, .02), 10: (-2, 22, 8, .35, .10, -.04), 14: (5, 58, 17, 1.05, -.75, -.04), 18: (3, 30, -6, 1.25, -1.55, -.08), 22: (2, -24, -13, .60, -2.15, -.06), 24: (1, -BANK, 0, .22, -2.32, -.02),
              25: (-1, -BANK, 0, .14, -2.12, .0), 26: (0, -BANK, 0, .10, -2.24, .0), 27: (-2, -BANK, 0, .06, -2.00, .02), 28: (0, -BANK, 0, .02, -2.12, .02), 29: (-3, -BANK, 0, 0, -1.84, .05), H: (-5, 0, -4, -.08, -1.86, .16),
              35: (-10, -80, -22, -.55, -1.95, .62), 39: (-8, -190, -58, -1.15, -1.70, 1.02), 44: (-2, -318, -122, -1.70, -1.05, 1.18), 50: (6, -398, -200, -1.62, -.05, .92), 56: (4, -390, -282, -.95, .70, .50), 61: (0, -372, -334, -.32, .45, .18), 66: (0, -360, -360)})
gy = {0: (0, 0, 0)}
for i, f in enumerate((24, 26, 28)):
    gy.update({f: (0, 0, 0), f + 1: (0, 0, 0, 0, .24, 0)}); y0 = -5.95 + .1 * i
    send(K, f'shot{i}', {f: (.12 - .05 * i, y0, .66), H + 2 * i: ((.0, .35, -.3)[i], END - .1 * i, (1.35, 1.7, 1.1)[i])})
gy.update({34: (0, 0, 0), 66: (0, 0, 0)}); T(K, 'gun', gy); show(K, 'fx_muzzle', (23, .2), (25, 1.1), (26, .7), (27, 1.1), (28, .7), (29, 1.), (32, .1))
show(K, 'fx_jet', (1, .3), (6, .7), (10, 1.6), (20, 1.4), (24, .5), (34, .6), (40, 1.4), (56, .8), (62, .1)); burst(K, 'spray', H, (0, END, .03), 1., 18)
m.move('attack', 66, K, live=spin(1.6), step=1, hit=H)

K, GA, GB = {}, 12, 44                                                      # it lies on its side and shows only the edge of its belly
T(K, 'hull', {0: (0, 0, 0), GA: (0, 52, 8, .35, .2, .42), 26: (0, 50, 8, .35, .2, .46), 29: (0, 60, 8, .50, .25, .44), 35: (0, 52, 8, .35, .2, .42), GB: (0, 52, 8, .35, .2, .42), 60: (0, 0, 0)}); m.puff(K, 6, (0, 0, 0), 1.3, 10, 18, .25, .9)
m.move('defend', 60, K, live=spin(1.6), step=2, guard=(GA, GB))

K = {}                                                                      # it comes in fast and low, brakes with its nose up
T(K, 'hull', {0: (3, 0, 0, 0, 6.5, .1), 16: (3, 14, 0, 0, .8, .1), 23: (-17, 6, 0, 0, -.55, .22), 34: (4, -4, 0, 0, .10, -.02), 44: (0, 0, 0), 60: (0, 0, 0)}); show(K, 'fx_jet', (0, 1.5), (14, 1.3), (19, .2))
for i, f in enumerate((4, 11, 22)):
    m.puff(K, f, (0, (4., 2., -.6)[i], 0), 1.1, (3, 3, 4)[i], 18, .35, 1., first=3 * i)
m.move('summon', 60, K, live=spin(1.6), step=2)
m.make(dict(clip='idle', frame=0, yaw=38, pitch=17, zoom=1.12))
