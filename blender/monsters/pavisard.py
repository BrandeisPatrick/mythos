"""Pavisard, the shield of the deck Trooper: three tall shields that circle one burning spike, and close on whoever comes near."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper_machines import *
from human import spline as _sp
from mathutils import Quaternion

m = Machine('pavisard', 'Pavisard, Three Walls of One Fire', '27', tall=4., role='small', level=4, atk=1300, defense=2100, range='melee', reach=2.6,
            lore='Three shields were sent to guard one fire, and now nobody can say which of them keeps the other alive.')
CZ, H, Z0 = 2.40, 3.7, .50
m.bone('hull', (0, 0, CZ), (0, 0, CZ + .5), 'root'); m.bone('orbit', (0, 0, CZ), (0, 0, CZ + .5), 'hull')

# ---- one shield, bent round the fire; its edges are blades
W = cv({0: .04, .12: .26, .40: .68, .66: .88, .84: .68, 1: .04}); R = cv({0: .80, .25: 1.34, .55: 1.62, .8: 1.66, 1: 1.52})
vs = np.linspace(0, 1, 60); ws = np.array([W(q) for q in vs])


def P(u, v):
    a = W(v) * u / 1.45; r = R(v) + .06 * (1 - abs(u)); return r * sin(a), -r * cos(a), Z0 + H * v


def paint(t):
    v, x, F = t.z / H, t.x, t.y > 0; e = np.interp(v, vs, ws) - np.abs(x); N = lambda z, k: Stencil(t, (0, 0, z * H), (1, 0, 0), (0, 0, 1), k, 'p', 9)
    metal(t, (GRN_D, GRN, GRN_L), .1); iv = t.band(v, .665, .25) * F; t.paint(t.ramp(v, [(.5, IVO_D), (.8, IVO)]), iv)
    for k in (.54, .79, .27, .90): cut(t, t.band(v, k, .006) * F)
    cut(t, t.band(x, 0, .014) * F * ((v < .27) | (v > .79))); cut(t, t.band(e, .13, .016) * F)
    t.paint(GRN_D, N(.665, .60).text(m.num) * iv); t.paint(IVO, N(.40, .40).sign() * F)
    t.paint('#e0a020', t.band(v, .495, .012) * F * (e > .13)); bolts(t, N(.0, 1.), [(q * k, z * H) for q in (1, -1) for k, z in ((.60, .565), (.60, .765), (.42, .30), (.30, .82))], .020)
    B = 1. * ~F; t.paint(t.ramp(v, [(0, GUN_D), (.6, GUN), (1, GUN_D)]), B); r = t.stripes(v * H, .46, .10) * B * (e > .16); t.paint(GUN_L, r).raise_(.012, r); t.paint('#ffb43a', B * t.band(e, .20, .045))
    t.paint(GUN, (e < .11) * 1. * F); t.paint('#c3cccc', t.soft(.045 - e)); worn(t, np.where(F, np.abs(e - .13), 9), 3, .7)


def th(u, v): return .03 + .15 * (1 - abs(u) ** 3) * min(1, 5 * v, 5 * (1 - v))


AZ = (59, -61, 179); AX = []
for i, a in enumerate(AZ):
    g = sheet(P, 19, 27, th, 1, H); g.p0[:, 0] *= np.interp(g.p0[:, 2] / H, vs, ws)
    c, s_ = cos(math.radians(a)), sin(math.radians(a)); AX.append((Vector((c, s_, 0)), Vector((s_, -c, 0))))
    m.bone(f'arm{i}', (0, 0, CZ), (0, 0, CZ + .4), 'orbit'); h = A(1.62 * s_, -1.62 * c, CZ); m.bone(f'sh{i}', h, h + A(0, 0, .5), f'arm{i}')
    m.add(turned(g.rot(z=a)).use('stone').brush(paint), f'sh{i}')
    fin = panel([(-.62, 0), (-.30, .13), (.30, .13), (.62, 0), (.30, -.10), (-.30, -.10)], .09, .012); fin.p0 = fin.v.copy(); fin.v = np.stack([fin.v[:, 1], -1.50 + .0 * fin.v[:, 0] + .18 - fin.v[:, 2], CZ + fin.v[:, 0]], 1)      # the magnet on the back
    m.add(turned(fin).rot(z=a).use('metal').brush(lambda t: (metal(t, GREY, 0.), t.paint('#e0a020', t.band(np.abs(t.x), .36, .06)))), f'sh{i}')

# ---- the fire: one upright spike in two caps of steel
m.lit(lathe(dense([(.10, 1.36), (.46, 2.16), (.52, 2.40), (.46, 2.64), (.10, 3.40)], .16), 10, 1, 20), 'hull', '#fff1c0', '#f08414', lambda t: np.clip(np.abs(t.wz - CZ) / .95, 0, 1))
for q in (1, -1):
    f = lambda z: CZ + q * (z - CZ)
    pr = [(0, f(4.95)), (.05, f(4.45)), (.20, f(3.52)), (.30, f(3.30)), (.32, f(3.20)), (.25, f(3.10)), (.10, f(3.02)), (0, f(3.0))]
    m.add(turned(lathe(dense(pr[::-q], .3), 24, 1, 32)).use('metal').brush(lambda t, q=q: (metal(t, GREY, 0.), t.paint('#e0a020', t.band(np.abs(t.wz - CZ), 1.0, .07)), t.paint('#c3cccc', t.soft(np.abs(t.wz - CZ) - 2.15)), cut(t, t.band(np.abs(t.wz - CZ), 1.35, .016)))), 'hull')
    for k in range(3):                                                     # claws that hold the fire
        a = math.radians(120 * k); r_ = lambda z, r: (r * sin(a), -r * cos(a), f(z)); g = pipe(_sp(np.array([r_(3.22, .28), r_(2.98, .46), r_(2.70, .56), r_(2.52, .52)]), 4), list(np.linspace(.055, .012, 13)), 8, 1)
        m.add(g.use('metal').brush(lambda t: metal(t, GREY, 0.)), 'hull')

# ---- light and dust
m.bone('fx_glow', (0, 0, CZ), (0, 0, CZ + .3), 'hull')
for r, al in ((.74, .20), (.98, .09)): m.add(fade(ball((r, r, r * 1.5), 24, 16).move(0, 0, CZ), '#ff9a2a', al), 'fx_glow', fx=True)
m.dust(12, r=.19, col=('#7f7460', '#c2b697')); m.shockring('ring', 1.0, .14); m.shockring('ring2', 1.0, .2, '#ffd98a', '#c08a3a', .7)
m.bone('fx_band', (0, 0, CZ), (0, 0, CZ + .3), 'orbit')                      # the ring of light that ties the shields together
m.add(fade(hoop([(1.70, -.04), (1.74, 0), (1.70, .04), (1.66, 0)], 72, 180).move(0, 0, CZ), '#ffc860', .8), 'fx_band', fx=True)
m.stance({'hull': dict(rot=(4, -3, 0), loc=(0, 0, .42))})


def act(spin, tilt, out=None, arms=None, third=None):
    """spin: degrees of the ring; tilt: how far the shields lean out at the top; out: metres away from the fire; arms: turned round the fire, one curve each; third: the last shield goes round outside."""
    S, TL, O = cv(spin), cv(tilt), cv(out or {0: 0, 1: 0}); O3 = cv(third or {0: 0, 1: 0}); G = [cv(q) for q in arms] if arms else None

    def fn(a, f):
        a._set('orbit', quat((0, 0, (S(f) + 180) % 360 - 180)))
        for i, (ax, o) in enumerate(AX):
            if G: a._set(f'arm{i}', quat((0, 0, (G[i](f) + 180) % 360 - 180)))
            a._set(f'sh{i}', Quaternion(ax, math.radians(TL(f))), o * (O(f) + (O3(f) if i == 2 else 0)))
    return fn


z0 = (0, 0, 0); glow = lambda K, L, *k: show(K, 'fx_glow', *(k or ((0, 1, z0), (L // 2, 1.08, z0), (L, 1, z0))))

K = {}; T(K, 'hull', {0: (0, 0, 0), 36: (1, 1, 0, 0, 0, .07), 72: (0, 0, 0), 108: (-1, -1, 0, 0, 0, -.05), 144: (0, 0, 0)}); glow(K, 144)
idle = act({0: 0, 144: 120}, {0: 7, 72: 10, 144: 7}, {0: 0, 144: 0}); S_ = lambda a, f: (idle(a, f), a._set('orbit', quat((0, 0, 120. * f / 144))))
m.move('idle', 144, K, live=S_, loop=True, step=3)

K, HIT = {}, 28                                                             # it shuts to a spinning lance, dives, and bursts open in the enemy
T(K, 'hull', {0: (0, 0, 0), 10: (-14, 0, 0, 0, .45, .25), 18: (52, 0, 0, 0, .10, .10), HIT: (78, 0, 0, 0, -2.6, -1.35), HIT + 12: (64, 0, 0, 0, -2.3, -.95), 52: (-6, 0, 0, 0, -.7, .15), 72: (0, 0, 0)})
glow(K, 72, (0, 1, z0), (16, .7, z0), (HIT, .8, z0), (HIT + 3, 1.4, z0), (HIT + 12, 1.2, z0), (72, 1, z0)); impact(m, K, HIT, (0, -4.1), 1.35)
m.move('attack', 72, K, live=act({0: 0, 10: -30, HIT: 420, HIT + 14: 500, 72: 720}, {0: 7, 12: -14, HIT - 1: -16, HIT + 4: 44, HIT + 16: 30, 60: 7, 72: 7}, {0: 0, 12: -.55, HIT - 1: -.60, HIT + 4: .35, 60: 0, 72: 0}), step=1, hit=HIT)

K, GA, GB = {}, 14, 50                                                      # all three stand before the fire as one wall
T(K, 'hull', {0: (0, 0, 0), GA: (-4, 3, 0, 0, .20, -.05), 29: (-4, 3, 0, 0, .20, -.05), 31: (-7, 3, 0, 0, .42, -.05), 38: (-4, 3, 0, 0, .20, -.05), GB: (-4, 3, 0, 0, .20, -.05), 68: (0, 0, 0)}); glow(K, 68, (0, 1, z0), (29, 1, z0), (32, 1.3, z0), (40, 1, z0), (68, 1, z0))
show(K, 'fx_band', (GA - 2, .7, z0), (GA + 3, 1.12, z0), (29, 1.10, z0), (31, 1.22, z0), (38, 1.10, z0), (GB, 1.10, z0), (GB + 5, .7, z0)); m.puff(K, GA, (0, -1.3, 0), 1.7, 12, 18, .35, 1.)
to = lambda d: {0: 0, GA: d, GB: d, 68: 0}
m.move('defend', 68, K, live=act({0: 0, 68: 0}, {0: 7, GA: 0, GB: 0, 68: 7}, {0: 0, GA: .10, 29: .10, 31: .0, 38: .10, GB: .10, 68: 0}, [to(0.), to(1.), {0: 0, GA: -179, GB: -179, 68: -360}], {0: 0, 5: .38, 10: .38, GA: 0, GB: 0, 55: .38, 62: .38, 68: 0}), step=1, guard=(GA, GB))

K = {}                                                                      # it falls shut and spinning, stops a hand above the ground, opens
T(K, 'hull', {0: (0, 0, 0, 0, .8, 7.2), 17: (0, 0, 0, 0, 0, -.62), 26: (0, 0, 0, 0, 0, .16), 36: (0, 0, 0), 72: (0, 0, 0)}); glow(K, 72, (0, .5, z0), (24, .6, z0), (31, 1.45, z0), (44, 1, z0), (72, 1, z0)); m.puff(K, 16, (0, 0, .1), 1.9, 12, 24, .45, 1.1)
e = (0, 0, .04); show(K, 'fx_ring', (17, .3, e), (24, 1.7, e), (33, 2.2, e), (34, .01, e)); show(K, 'fx_ring2', (28, .3, e), (35, 1.9, e), (44, 2.4, e), (45, .01, e))
m.move('summon', 72, K, live=act({0: -720, 20: -180, 40: -20, 60: 0, 72: 0}, {0: -14, 25: -14, 34: 24, 48: 5, 60: 7, 72: 7}, {0: -.55, 25: -.55, 34: .30, 48: 0, 72: 0}), step=1)
m.make(dict(clip='idle', frame=0, yaw=26, pitch=-3, zoom=1.05))
