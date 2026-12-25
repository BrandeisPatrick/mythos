"""Masquerin, the hero of the deck Hero before any armour: quick, light, bare handed; he waits low like a cat, one hand on the ground."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero_armour import *

m = Hero('masquerin', 'Masquerin, the One Who Changes', 'base', H=1.95, role='small', level=4, atk=1600, defense=1400, reach=2.6,
         build=dict(mix=.90, wide=1.04, legs=1.13, jaw=.3, heads=7.9, arm=1.04),
         lore='Nobody has seen the face, and seven cities claim it as their own. The clasp turns, the light runs, and someone stands between you and the end of the world.')
ANG[0] = True
U = m.U
m.body(hands=(150, 150), scarf=1.62, clasp=1.12, hand=1.18)
sh = m.P['shoulder'] / U

# ---- a cape from both shoulders, longer on his left: white outside, magenta inside; its two corners end in points
def cape(u, v):
    au = np.abs(u)
    w = .62 + 2.55 * v ** .70
    L = 3.9 - .75 * u - 1.5 * (1 - au) * v ** 2 * .55 - .55 * np.abs(((u * 1.5 + .25) % 1) - .5) * 2 * v
    y = .56 + .15 * v + 1.65 * v ** 1.25 - .55 * au ** 2.2 * (1 - .85 * v) + .15 * v ** .6 * np.cos(u * 3.4 * pi)
    z = sh[2] + .30 - .22 * au * au * (1 - v) - L * v ** 1.08
    return np.stack([(u + .10 * v) * w, y, np.maximum(z, .08)], -1) * U


m.cloth_('cape', cape, [-.75, 0, .75], 4, 'chest', m.cape_paint(trim=BLACK, at=.50, size=.95, folds=3.4, inner=('#4a0830', MAG)), 28, 14, .016 * U, dict(gain=.9, w=.34, amp=2.6, most=34), bevel=.04)
# shoulders: two short white blades that hold the cape; a crest like a drawn blade on the cowl
for q, n in ((1, '.L'), (-1, '.R')):
    o = m.P['shoulder'] * [q, 1, 1] / U
    P = o + np.array([(-.42 * q, -.05, .30), (q * .12, -.06, .48), (q * .62, .02, .46), (q * 1.05, .16, .74)])
    m.add(blade(P * U, (q * -.12, -.2, 1), [(0, .22 * U), (.35, .44 * U), (.7, .30 * U), (1, .01 * U)], th=.05 * U, cup=.45, ridge=.07 * U, nu=8, nv=10, art=m.plate((WHITE_D, WHITE, WHITE_L), trim=BLACK)), 'chest')
H0 = m.HC / U
P = H0 + np.array([(0, -.50, .26), (0, -.30, .56), (0, .14, .66), (0, .85, .62)])
m.add(blade(P * U, (1, 0, 0), [(0, .03 * U), (.35, .06 * U), (1, .01 * U)], [(0, .05 * U), (.35, .20 * U), (1, .01 * U)], th=.075 * U, ridge=.03 * U, nu=6, nv=11, art=m.plate((WHITE_D, WHITE, WHITE_L), trim=BLACK)), 'head')
m.lines_(); m.ward_(1.5); m.hit_ring(R=.75)


def crouch(b=0.):
    """Low on both feet, the right hand on the ground, the left arm swept back, the chin up."""
    p = m.fight(-1, .0, 1, 24, 30)
    p['hips'] = dict(rot=(30 + b, 0, 26), loc=(-.05 * U, .30 * U, (-(m.P['thigh'][2] / U - 1.62) + .03 * b) * U))
    p['spine'] = (10, 0, 4); p['chest'] = (6, 0, 6); p['neck'] = (-22, 0, -8); p['head'] = (-26 - b, 0, -24)
    an = m.P['ankle'][2] / U
    m.place(p, 'leg.R', A(-.62, -.62, an) * U, (-.45, -1, .45), -14)
    m.place(p, 'leg.L', A(2.15, .95, an + .10) * U, (.75, -.65, .75), quat((8, 0, 58)))
    m.place(p, 'arm.R', A(-.25, -2.05, .62) * U, (-1, .3, .5), quat((0, 0, 0)))
    c = m._D(p, 'chest') @ Vector(m.P['shoulder'])
    m.place(p, 'arm.L', c + Vector((1.55, .75, .10 + .04 * b)) * U, (.6, .4, .9))
    return p


READY = crouch(); m.stance(READY)
m.play('idle', 84, {0: READY, 42: crouch(1)}, loop=True, step=3)


def fly(at, high, turn, lean, right, left, arms, rf=-70, lf=40):
    """In the air: at = step forward in heads, high = hips above their height at rest, feet from the hips."""
    p = m.fight(-1, .0, 1, turn, lean, (at[0], at[1]))
    p['hips']['loc'] = (at[0] * U, at[1] * U, high * U)
    hp = m._D(p, 'hips')
    for n, q, o, w in (('leg.R', -1, right, rf), ('leg.L', 1, left, lf)):
        m.place(p, n, hp @ Vector(m.P['thigh'] * [q, 1, 1]) + Vector(o) * U, (q * .25, -1, .5), quat((w, 0, 0)))
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    for n, q, o in (('arm.R', -1, arms[0]), ('arm.L', 1, arms[1])):
        m.place(p, n, c + Vector(o) * U, (q, .5, -.4))
    return p


# ---- attack: out of the crouch, a leap, one flying kick, and down again on one hand
K, HIT = {}, 28
RUN = m.fight(1, .45, 1.2, -10, 26, (0, -1.6))
JUMP = fly((0, -3.4), 1.25, 20, 4, (-.10, -1.0, -1.7), (.20, .55, -2.3), ((-.9, .1, .5), (1.0, -.6, .6)), -20, 45)
KICK = fly((0, -5.6), 1.0, 46, -34, (-.05, -3.80, -.35), (.35, -.55, -1.75), ((-1.15, .75, .10), (1.15, -.30, -.10)), -68, 20)
HOLD = fly((0, -5.9), .82, 46, -30, (-.05, -3.74, -.55), (.35, -.50, -1.85), ((-1.15, .75, .05), (1.15, -.30, -.15)), -66, 20)
LAND = m.fight(-1, 1.1, 1.3, 34, 26, (0, -5.0))
BACK = m.fight(-1, .55, 1.0, 30, 12, (0, -1.8))
tip = A(-.10, -9.6, m.P['thigh'][2] / U + .5) * U
show(K, 'fx_hit', (HIT, .4, tuple(tip)), (HIT + 4, .85, tuple(tip)), (HIT + 9, 1.0, tuple(tip)), (HIT + 12, .7, tuple(tip)))
m.ring_floor(K, 40, 1.2, (0, -5.0 * U, 0), 14)
m.play('attack', 66, {13: RUN, 21: JUMP, HIT: KICK, 33: HOLD, 41: LAND, 54: BACK}, K, step=1, hit=HIT)

# ---- defend: forearms crossed, a round pane of light before them
K, GA, GB = {}, 12, 44


def cross(b=0.):
    p = m.fight(-1, .62 + .03 * b, 1.3, 24, 10 + b, (0, .10 * b))
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    m.place(p, 'arm.R', c + Vector((.42, -1.35, .55)) * U, (-1, .2, -.5)); m.place(p, 'arm.L', c + Vector((-.40, -1.60, .50)) * U, (1, .2, -.5))
    return p


at = tuple(A(0, -2.6, 4.5) * U)
show(K, 'fx_ward', (GA - 4, .3, at, (0, 0, -50)), (GA + 1, 1.0, at), (30, 1.06, at, (0, 0, 0)), (GB, 1.0, at), (GB + 5, .3, at))
m.play('defend', 58, {GA: cross(), 28: cross(), 31: cross(2.5), 36: cross(), GB: cross()}, K, step=2, guard=(GA, GB))

# ---- he comes: a fist before the clasp, it turns, the light runs through the suit; then he drops into his crouch
K = {}
m.turn_clasp(K, 6, 26); m.light_up(K, 12, 42); m.ring_floor(K, 22, 1.4)
m.play('summon', 62, {0: m.calm(), 10: m.calm(), 27: m.opened(), 38: m.opened(), 62: READY}, K, step=2)
m.defeat(first=99)
m.make(dict(clip='idle', frame=0, yaw=26, pitch=-4, zoom=1.10, fov=38))
