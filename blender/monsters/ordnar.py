"""Ordnar, the siege gun of the deck Trooper: one barrel twice as long as everything under it, lying between two steel sickles that turn into its shield."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper_machines import *

m = Machine('ordnar', 'Ordnar, Last Word of the Long Barrage', '40', tall=3.2, role='medium', level=5, atk=2300, defense=1700, range='ranged',
            lore='It fires once a day, at noon, and the towns behind the hills set their clocks by it.')
m.hull(.8); m.tracks(.98, .52, (-1.30, 1.75), .84, links=34, n=3)


def hp(t):
    N = Stencil(t, (0, -1.28, .9), (1, 0, 0), (0, 1, 0), .34, 'w', 9); t.paint(GRN_D, N.text(m.num) * t.soft(-t.wy - 1.06) * t.soft(t.n[:, 2] - .2))
    S = stern(t, (0, 2.1, .72)); h, d = S.hazard(.78, .13, .17); k = t.soft(t.wy - 1.9); t.paint('#e0a020', h * k); t.paint('#15181a', d * k); bolts(t, above(t, (0, .2, .98)), [(q * .56, b) for q in (1, -1) for b in (-.55, -.45, .85, .95)], .02)


m.add(slab([(-1.62, .50, .40, .50, .72), (-1.06, .70, .72, .40, .98), (1.40, .70, .72, .40, .98), (2.05, .50, .42, .54, .80)], .10, .02, 1).use('stone').brush(armour(lambda t: t.soft(-t.wy - 1.06) * t.soft(t.n[:, 2] - .2), lambda t: [t.band(t.wy, k, .02) for k in (-1.05, -.45, 1.15)], hp, dirt=.7)), 'hull')

# ---- the two sickles: the bed of the gun, and its shield
GP = A(0, .55, 2.40); R0, R1 = .86, 1.62; CY = GP[1]
m.bone('sickle', GP, GP + A(0, 0, .5), 'hull'); m.bone('gun', GP, GP + A(0, -.5, 0), 'hull'); m.bone('barrel', GP + A(0, -.6, 0), GP + A(0, -1.2, 0), 'gun')
an = np.radians(np.linspace(187, 353, 26)); ol = [(CY + R1 * cos(a), GP[2] + R1 * sin(a)) for a in an] + [(CY + R1 * .975 * cos(a), GP[2] + R1 * sin(a) + (R1 - R0) * max(0, -sin(a) - .12) ** .7 + .012) for a in an[::-1]]


def sick(q):
    def fn(t):
        y, z = t.x - CY, t.z - GP[2]; r, a = np.hypot(y, z), np.arctan2(z, y); metal(t, (GRN_D, GRN, GRN_L), .1); iv = t.band(a, -pi / 2, .74); t.paint(IVO, iv)
        for k in (-pi / 2 - .37, -pi / 2 + .37, -2.55, -.59): cut(t, t.band(a, k, .014))
        cut(t, t.band(r, 1.50, .016))
        for s_, on in ((q, t.n[:, 0] * q > 0), (-q, t.n[:, 0] * q <= 0)):              # the plate has two faces: the number is written on each of them, so that it is never seen from behind
            t.paint(GRN_D, Stencil(t, (CY, 0, GP[2] - 1.22), (s_, 0, 0), (0, 0, 1), .46, 'p', 9).text(m.num) * on); t.paint(IVO, Stencil(t, (CY - .92, 0, GP[2] - 1.0), (s_, 0, 0), (0, 0, 1), .26, 'p', 9).sign() * on)
        t.paint('#c3cccc', t.soft(r - 1.585)); worn(t, 1.60 - r, 3, 1.6); t.paint('#e0a020', t.band(a, -2.72, .06) + t.band(a, -.42, .06))
    return fn


for q in (1, -1):
    m.add(side_plate(ol, q * .80, .17, .02).use('stone').brush(sick(q)), 'sickle')
    m.add(lathe([(0, 0), (.38, 0), (.42, .05), (.42, .15), (.33, .20), (.30, .14), (.16, .14), (.14, .20), (0, .20)], 36, 1, 35).rot(y=90 * q).move(q * .72, GP[1], GP[2]).use('metal').brush(lambda t: (metal(t, GREY, 0.), t.paint('#ffb43a', t.band(np.hypot(t.x, t.y), .235, .09) * (t.z > .1)))), 'gun')
    # the spade behind: a long tail with a blade
    c = A(q * .55, 1.55, .92); m.bone('spade' + ('.L' if q > 0 else '.R'), c, c + A(0, .4, 0), 'hull')
    m.add(sheet(lambda u, v, q=q: (q * (.55 + .50 * v), 1.5 + 2.1 * v, .98 + .5 * sin(pi * v) - .96 * v ** 2.2 + .17 * u * (1 - .35 * v)), 9, 22, .15, .3, 1).use('stone').brush(armour(None, lambda t: [t.band(t.z, k, .012) for k in (.30, .80)], lambda t: (t.paint('#e0a020', t.soft(t.z - .81)), t.paint('#15181a', t.soft(t.z - .81) * t.stripes(t.z + t.x * .2, .06, .4)), t.paint('#c3cccc', t.soft(t.z - .965))), low=.1)), 'spade' + ('.L' if q > 0 else '.R'))

# ---- the gun: a cradle that stays, and the barrel that slides in it
cr = dense([(0, -1.62), (.40, -1.62), (.62, -1.46), (.71, -1.12), (.71, .52), (.64, .70), (.54, .78), (.40, .78), (0, .78)], .3)


def crp(t):
    z, a = t.z, np.arctan2(t.y, t.x); metal(t, (GRN_D, GRN, GRN_L), .1); t.paint(GUN, t.soft(-1.40 - z))
    for k in (-1.12, -.62, .30): cut(t, t.band(z, k, .018))
    h = t.band(z, .56, .13); t.paint('#e0a020', h); t.paint('#15181a', h * t.stripes(a * .68 + z, .68 * pi / 7, .5)); k = t.band(z, -.87, .30) * t.stripes(a, pi / 9, .4); t.paint('#15181a', k).raise_(-.02, k)
    D = Stencil(t, (0, GP[1] + .12, GP[2] + .7), (-1, 0, 0), (0, -1, 0), .62, 'w', .6); t.paint(IVO, D.sign()); r = np.hypot(t.x, t.y); t.paint('#15181a', t.band(r, .26, .05) * t.soft(-1.6 - z))


m.add(lies(lathe(cr, 44, 1, 32), GP[1], GP[2]).use('stone').brush(crp), 'gun')
br = dense([(.30, .60), (.50, .62), (.51, 2.05), (.45, 2.18), (.40, 2.24), (.33, 5.1), (.33, 5.16), (.47, 5.24), (.50, 5.34), (.50, 6.06), (.46, 6.16), (.31, 6.16), (.27, 5.95), (.26, 5.55), (0, 5.5)], .24)


def bp(t):
    z, a, r = t.z, np.arctan2(t.y, t.x), np.hypot(t.x, t.y); metal(t, GREY, 0.); t.paint(IVORY(t), np.clip(t.band(z, 1.42, .86) + t.band(z, 4.50, .46), 0, 1))
    for k in (.99, 1.85, 2.9, 3.6, 4.27, 4.73): cut(t, t.band(z, k, .018))
    for q in (1, -1): t.paint(GRN_D, Stencil(t, (q * .5, GP[1] - 1.42, GP[2]), (0, q, 0), (0, 0, 1), .44, 'w', .45).text(m.num))
    for z0 in (5.50, 5.70, 5.90): k = t.band(z, z0, .10) * t.soft(np.abs(np.cos(a)) - .50) * (r > .4); t.paint('#ffb43a', k).raise_(-.02, k)
    t.paint(t.ramp(z, [(4.8, GUN), (5.2, '#6b4a34')]), t.band(z, 4.98, .36) * .7); t.paint('#1a1715', (z > 5.4) * (r < .33)); t.paint('#ff9a24', (z < 5.62) * (z > 5.4) * (r < .27)); t.paint('#e0a020', t.band(z, 2.12, .06))


m.add(lies(lathe(br, 44, 1, 32), GP[1], GP[2]).use('metal').brush(bp), 'barrel')
for q in (1, -1):
    m.add(pipe([(q * .34, GP[1] + .5, GP[2] + .72), (q * .34, GP[1] - .95, GP[2] + .72)], .125, 16, 3, cap='flat').use('metal').brush(lambda t: (metal(t, (GRN_D, GRN, GRN_L), 0.), t.paint('#e0a020', t.band(t.z, 1.32, .06)))), 'gun')
    m.add(pipe([(q * .34, GP[1] - .4, GP[2] + .72), (q * .34, GP[1] - 1.98, GP[2] + .72), (q * .30, GP[1] - 2.08, GP[2] + .45)], .075, 12, 3).use('metal').brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#7f8a8e'), (1, '#dfe6e4')]))), 'barrel')

# ---- fire
MZ = GP + A(0, -6.2, 0); m.flash(MZ, 'barrel', .52, 1.9); m.round_('shell', .20, 2.0)
m.bone('fx_heat', MZ + A(0, .6, 0), MZ, 'barrel'); g = ball((.62, .62, .62), 20, 12).move(*(MZ + A(0, .45, 0))); m.add(fade(g, '#ff9a2a', .28), 'fx_heat', fx=True)
m.dust(16, r=.22, col=('#7f7460', '#c2b697')); m.shockring('ring', 1.0, .14); m.shockring('ring2', 1.0, .2, '#ffd98a', '#c08a3a', .7)
UP_ = -27.; m.stance({'gun': (UP_, 0, 0)})
DOWN = 20.                                                                  # barrel nearly level
z0 = (0, 0, 0)

K = {}; T(K, 'hull', {0: (0, 0, 0), 24: (.10, 0, 0, 0, 0, .010), 48: (0, 0, 0), 72: (-.10, 0, 0, 0, 0, .010), 96: (0, 0, 0)}); T(K, 'gun', {0: (0, 0, 0), 30: (-1.8, 0, 0), 66: (1.2, 0, 0), 96: (0, 0, 0)})
m.move('idle', 96, K, loop=True, step=3)

K, S, FLY = {}, 26, 5                                                       # it digs in, lowers the barrel, one shot; everything slides
T(K, 'hull', {0: (0, 0, 0), 12: (-.5, 0, 0, 0, 0, -.06), S: (-.5, 0, 0, 0, 0, -.06), S + 3: (-4.0, 0, 0, 0, .42, .06), S + 9: (1.6, 0, 0, 0, .46, -.05), S + 15: (-.4, 0, 0, 0, .45, -.03), 56: (0, 0, 0, 0, .42, 0), 78: (0, 0, 0)})
T(K, 'gun', {0: (0, 0, 0), 16: (DOWN, 0, 0), S: (DOWN, 0, 0), S + 4: (DOWN - 6, 0, 0), S + 12: (DOWN - 3, 0, 0), 54: (8, 0, 0), 78: (0, 0, 0)}); T(K, 'barrel', {0: (0, 0, 0), S: (0, 0, 0), S + 2: (0, 0, 0, 0, 1.15, 0), S + 7: (0, 0, 0, 0, 1.0, 0), S + 24: (0, 0, 0), 78: (0, 0, 0)})
for n in ('.L', '.R'): T(K, 'spade' + n, {0: (0, 0, 0), 5: (12, 0, 0), 12: (-9, 0, 0), S + 20: (-9, 0, 0), 66: (0, 0, 0)})
show(K, 'fx_heat', (12, .2, z0), (S - 1, 1.25, z0), (S + 1, .3, z0)); show(K, 'fx_muzzle', (S - 1, .2), (S + 1, 1.15), (S + 3, .8), (S + 6, .15))
an_ = math.radians(UP_ + DOWN); s0 = GP + A(0, -6.4 * cos(an_), -6.4 * sin(an_)); E = (0, -7.6, 1.3); m.fly(K, 'fx_shell', S, S + FLY, tuple(s0), E)
impact(m, K, S + FLY, (0, -7.6), 2.0, 9); m.puff(K, S + 1, (0, .6, .1), 2.2, 7, 24, .5, 1.3, first=9)
m.move('attack', 78, K, step=1, hit=S + FLY)

K, GA, GB = {}, 15, 48                                                      # the sickles swing up before it like two shields, the barrel looks to the sky
T(K, 'sickle', {0: (0, 0, 0), 5: (8, 0, 0), GA: (-92, 0, 0), 28: (-92, 0, 0), 31: (-84, 0, 0), 38: (-92, 0, 0), GB: (-92, 0, 0), 68: (0, 0, 0)}); T(K, 'gun', {0: (0, 0, 0), GA: (-38, 0, 0), GB: (-38, 0, 0), 68: (0, 0, 0)})
T(K, 'hull', {0: (0, 0, 0), GA: (0, 0, 0, 0, 0, -.07), 28: (0, 0, 0, 0, 0, -.07), 31: (-2.2, 0, 0, 0, .14, -.06), 38: (0, 0, 0, 0, 0, -.07), GB: (0, 0, 0, 0, 0, -.07), 68: (0, 0, 0)}); m.puff(K, GA - 1, (0, -.4, 0), 1.9, 16, 18, .3, 1.1)
m.move('defend', 68, K, step=1, guard=(GA, GB))

K = {}                                                                      # it drives in with the barrel low, brakes, and lifts it
T(K, 'gun', {0: (DOWN + 3, 0, 0), 28: (DOWN + 3, 0, 0), 34: (DOWN - 2, 0, 0), 54: (-5, 0, 0), 62: (0, 0, 0), 74: (0, 0, 0)}); T(K, 'hull', {0: (-1, 0, 0), 20: (-.8, 0, 0), 28: (2.8, 0, 0, 0, 0, -.04), 35: (-.8, 0, 0), 42: (0, 0, 0), 74: (0, 0, 0)})
for n in ('.L', '.R'): T(K, 'spade' + n, {0: (24, 0, 0), 34: (24, 0, 0), 42: (-5, 0, 0), 48: (0, 0, 0), 74: (0, 0, 0)})
for i, f in enumerate((0, 8, 16)): m.puff(K, f, (0, 4.6 - 1.5 * i, 0), 1.5, 4, 18, .4, 1.1, first=4 * i)
m.puff(K, 41, (0, 3.2, 0), 1., 4, 18, .4, 1.1, first=12)
m.move('summon', 74, K, way={0: -5.0, 22: -.5, 29: .15, 37: 0, 74: 0}, step=2)
m.make(dict(clip='idle', frame=0, yaw=52, pitch=-3, zoom=1.06))
