"""Masquerin, the hero of the deck Hero before any armour: quick, light, bare handed."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero import *

m = Hero('masquerin', 'Masquerin, the One Who Changes', 'base', H=1.95, role='small', level=4, atk=1600, defense=1400, reach=2.6,
         lore='Nobody has seen the face, and seven cities claim it as their own. The clasp turns, the light runs, and someone stands between you and the end of the world.')
U = m.U
m.body(hands=(140, 140))

# ---- half a cape, from the left shoulder: white outside, magenta inside
sh = m.P['shoulder'] / U


def cape(u, v):
    a = pi * (.62 + .40 * u)                                       # from the breast side of the shoulder round to the back
    r = .62 + 1.02 * v ** .85 + .05 * v * np.cos(u * 3.2 * pi)
    top = sh[2] + .32 - .10 * (u + .15) ** 2
    L = 2.95 - .35 * u
    x, y = sh[0] * .55 + sin(a) * r * (.80 + .42 * v), .10 - cos(a) * r * .78 + .45 * v ** 1.4
    drape = .40 * sstep(v, 0, .16) * (1 - np.exp(-((v) / .1)))
    return np.stack([x * sstep(v, -.35, .14), y, top - L * v ** 1.12 - drape * .3], -1) * U


def cape_art(t, S):
    t.paint(t.ramp(S.v, [(0, WHITE_L), (.5, WHITE), (1, '#cfc8e0')]))
    f = np.cos(S.u * 3.2 * pi)
    t.shade(.34, sstep(-f, .2, 1.) * sstep(S.v, .05, .5), '#7a5fb0'); t.light(.2, sstep(f, .6, 1.))
    e = S.L - S.z
    t.paint(MAG, t.band(S.d, .20 * U, .075 * U)); t.paint(BLACK, t.soft(.10 * U - S.d))
    x, y = (S.x + .0) / (.55 * U), -(S.z - .56 * S.L) / (.55 * U)
    t.paint(BLACK, t.soft(emblem('base', x, y) * .55 * U))
    t.paint(t.ramp(S.v, [(0, MAG_D), (1, MAG)]), 1 - S.out)


m.cloth_('cape', cape, [-.7, 0, .7], 3, 'chest', cape_art, 16, 12, .016 * U, dict(gain=.9), (1, .4, 0))
m.lines_(); m.ridge_(); m.ward_(1.5); m.hit_ring(R=.75)

READY = m.guardpose(0, .62, 1.42); m.stance(READY)
m.play('idle', 84, {0: READY, 42: m.guardpose(1, .62, 1.42)}, loop=True, step=3)


def fly(at, high, turn, lean, right, left, arms, rf=-70, lf=40, tuck=0):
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


# ---- attack: three light steps, a leap, one flying kick
K, HIT = {}, 28
LOW = m.guardpose(0, .55, 1.0, 40, 16, hands=((1.05, .30, -.5), (-.7, -.95, .1)))
RUN = m.fight(1, .30, 1.0, -10, 18, (0, -1.5))
JUMP = fly((0, -3.4), 1.15, 20, 4, (-.10, -1.0, -1.7), (.20, .55, -2.3), ((-.9, .1, .5), (1.0, -.6, .6)), -20, 45)
KICK = fly((0, -5.6), .95, 46, -34, (-.05, -3.72, -.35), (.35, -.55, -1.75), ((-1.15, .75, .10), (1.15, -.30, -.10)), -68, 20)
HOLD = fly((0, -5.9), .78, 46, -30, (-.05, -3.66, -.55), (.35, -.50, -1.85), ((-1.15, .75, .05), (1.15, -.30, -.15)), -66, 20)
LAND = m.guardpose(0, .85, 1.15, 34, 26); LAND = m.fight(-1, .85, 1.1, 34, 24, (0, -5.0))
BACK = m.fight(-1, .10, .8, 30, 4, (0, -1.8))
tip = A(-.10, -9.5, m.P['thigh'][2] / U + .45) * U
show(K, 'fx_hit', (HIT, .4, tuple(tip)), (HIT + 4, .85, tuple(tip)), (HIT + 9, 1.0, tuple(tip)), (HIT + 12, .7, tuple(tip)))
m.ring_floor(K, 40, 1.2, (0, -5.0 * U, 0), 14)
m.play('attack', 66, {8: LOW, 15: RUN, 21: JUMP, HIT: KICK, 33: HOLD, 41: LAND, 53: BACK}, K, step=1, hit=HIT)

# ---- defend: forearms crossed, a round pane of light before them
K, GA, GB = {}, 12, 44


def cross(b=0.):
    p = m.fight(-1, .52 + .03 * b, 1.1, 24, 8 + b, (0, .10 * b))
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    m.place(p, 'arm.R', c + Vector((.42, -1.35, .55)) * U, (-1, .2, -.5)); m.place(p, 'arm.L', c + Vector((-.40, -1.60, .50)) * U, (1, .2, -.5))
    return p


at = tuple(A(0, -2.6, 4.7) * U)
show(K, 'fx_ward', (GA - 4, .3, at, (0, 0, -50)), (GA + 1, 1.0, at), (30, 1.06, at, (0, 0, 0)), (GB, 1.0, at), (GB + 5, .3, at))
m.play('defend', 58, {GA: cross(), 28: cross(), 31: cross(2.5), 36: cross(), GB: cross()}, K, step=2, guard=(GA, GB))

# ---- he comes: a fist before the clasp, it turns, the light runs through the suit
K = {}
m.turn_clasp(K, 6, 26); m.light_up(K, 12, 44); m.ring_floor(K, 22, 1.4)
m.play('summon', 60, {0: m.calm(), 10: m.calm(), 28: m.opened(), 40: m.opened(), 60: READY}, K, step=2)
m.defeat(first=99)
m.make(dict(clip='attack', frame=28, yaw=48, pitch=2, zoom=1.0))
