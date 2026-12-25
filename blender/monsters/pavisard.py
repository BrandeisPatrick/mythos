"""Pavisard, the shield bearer of the deck Trooper: a small man behind a very large wall."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *

m = Trooper('pavisard', 'Pavisard, Wall of the Third Line', '27', H=1.95, build='m', role='small', level=4, atk=1300, defense=2100, range='melee', reach=2.6,
            lore='He was given a shield as tall as a door and told to hold the doorway. When the house around it fell, he saw no reason to change his orders.')
U = m.U
m.armour(bulk=1.06, shoulder=1.06, sweep=.85, helmet=dict(horn=.6, fin=.16))
m.tails(2.5, 2.7, .6)
m.pack(w=.50, h=.86, d=.22, z=.10, y=.66)

# ---- the shield: one bent slab, all the rest is paint
W, LO, UP_ = 1.42 * U, -4.02 * U, .72 * U


def bent(v):
    x = v[:, 0] / U
    v[:, 1] += .17 * U * x ** 2 - .30 * U
    v[:, 1] += .16 * U * smoothstep(v[:, 2], LO + 1.2 * U, LO)
    up = smoothstep(v[:, 2], UP_ - 1.1 * U, UP_)                          # its upper corners rise like horns, its foot runs to a point
    v[:, 2] += U * up * (.85 * np.abs(x) ** 2.2 - .22); v[:, 0] *= 1 + .16 * up
    v[:, 2] -= .30 * U * smoothstep(v[:, 2], LO + .9 * U, LO) * np.maximum(1 - np.abs(x), 0) * 0
    return v


D = .085 * U
g = pod([(LO, .94 * U, D), (LO + .16 * U, 1.22 * U, D), (LO + .55 * U, W, D), (LO + 1.6 * U, W, D), (UP_ - .7 * U, W, D), (UP_ - .22 * U, 1.30 * U, D), (UP_, 1.06 * U, D)], 44, 5, 6, .04 * U, bent, (0, 0))


def shield(t):
    F = t.y < .004
    x, z = t.x / U, (t.z - (LO + UP_) / 2) / U
    S = Stencil(t, (0, .01, (LO + UP_) / 2), size=U)
    chev = lambda c, w: t.band(z + .0 - c - .34 * np.abs(x), 0, w)
    bone = np.maximum(chev(-.62, .46), 0) * F
    coat(t, LO, UP_, 'olive', bone, dust=0)
    edge = W / U - np.abs(x)                                              # worn sides
    n1 = t.noise(.13, 21, 2)
    t.paint(OLIVE_W, t.soft((.050 + .035 * n1 - edge) * U) * .85); t.paint(BARE, t.soft((.022 + .026 * n1 - edge) * U))
    rim = np.clip(S.box(0, 0, 2.56, 4.12, .34) - S.box(0, 0, 2.50, 4.06, .32), 0, 1) * F
    groove(t, rim, .008)
    groove(t, (t.band(t.x, 0, .014) * (np.abs(z + .62) > .40) * (z < .95)) * F, .006)
    k = Stencil(t, (0, .01, (LO + UP_) / 2 + .68 * U), size=.78 * U)       # number to the left, sign to the right of the keel
    t.paint(BONE, Stencil(t, (-.62 * U, .01, (LO + UP_) / 2 + .50 * U), size=.84 * U).text(m.num) * F)
    t.paint(BONE, Stencil(t, (.64 * U, .01, (LO + UP_) / 2 + .50 * U), size=.84 * U).sign() * F)
    v = visor(x * .42, (z - 1.46) * .42, .40, .062, .24, 0.) / .42             # the window has the shape of the visor
    r = t.soft((v + .075) * U) * F
    t.paint(INK, r).raise_(-.010, r)
    w = t.soft(v * U) * F
    t.paint(t.ramp(v, [(0, '#c9760f'), (.14, '#ffcf5a')]), w).raise_(.006, w)
    h, d = Stencil(t, (0, .01, LO + .70 * U), size=U).hazard(2.2, .22, .24)
    t.paint(YELLOW, h * F); t.paint(INK, d * F)
    rivets(t, S, [(q * a, b) for q in (1, -1) for a in (1.12,) for b in (1.62, 1.50, .10, -.02, -1.72, -1.60)], .030)
    t.paint(INK, Stencil(t, (.46 * U, .01, (LO + UP_) / 2 - .47 * U), (1, 0, 0), size=.17 * U).letters('2501') * F)
    t.paint(DUST, .8 * (1 - smoothstep((t.z - LO) / U + .16 * t.noise(.3, 4, 2), .05, .62)))
    B = t.y > .006
    t.paint(OLIVE_D, B * .8)
    inside(t)


SY = -.42 * U
g.v += [0, SY, 0]
m.gun(g.use('bone'), shield, 1)
m.gun(pod([(-.50 * U, .30 * U, .14 * U), (.42 * U, .30 * U, .14 * U)], 20, 3.5, 2, .05 * U, None, (0, 0)).move(0, SY + .10 * U, 0).use('metal'), lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, STEEL_D), (1, STEEL_L)])), inside(t)), 1)
m.gun(tube([(0, 0, -.30 * U), (0, 0, .30 * U)], .055 * U, 12, 1).paint(DARK).use('metal'), None, 1)

# ---- a heavy ram bar in the right hand
bar = pod([(-.42 * U, .070 * U, .070 * U), (.20 * U, .070 * U, .070 * U), (.30 * U, .13 * U, .13 * U), (.42 * U, .145 * U, .145 * U), (1.18 * U, .155 * U, .155 * U), (1.28 * U, .12 * U, .12 * U)], 24, 2.3, 1, .03 * U, None, (0, 0))


def barp(t):
    z = t.z / U
    t.paint(t.ramp(t.n[:, 2], [(-1, STEEL_D), (0, STEEL), (1, STEEL_L)]))
    t.paint('#4a3b28', t.soft((.22 - z) * U)); groove(t, t.stripes(t.z, .10 * U, .3) * (z < .20), .004, '#2a2015')
    k = t.band(z, .72, .34); t.paint(YELLOW, k); t.paint(INK, k * t.stripes(t.z + t.around('z') * .8, .16 * U, .45))
    t.paint(BONE, t.band(z, .47, .05)); t.paint(BONE, t.band(z, .97, .05)); groove(t, t.band(z, 1.08, .03), .006, STEEL_D)
    inside(t)


bar.v[:, :2] *= 1 + .75 * smoothstep(bar.v[:, 2], .20 * U, .34 * U)[:, None]                 # thick where it strikes
m.gun(bar.use('metal'), barp)
m.gun(pod([(1.24 * U, .15 * U, .15 * U), (1.40 * U, .15 * U, .15 * U), (1.50 * U, .07 * U, .07 * U)], 22, 2.1, 2, .02 * U, None, (0, 0)).use('glow:' + LIT), lambda t: t.paint(t.ramp(t.z / U, [(1.2, '#e07a10'), (1.45, '#ffcf5a')])))
m.dust(8, r=.15)
m.shockring('ring', 1.0, .20)

SH = m.P['shoulder'][2] / U
GH = 4.14                                                                 # height of the shield grip when it stands on the ground


def pose(p, s_at, s_fwd, b_at, b_up, tilt=0., b_fwd=(0, -1, 0)):
    """shield grip, where it looks; bar grip, where it points"""
    f = unit(s_fwd)
    m.wield(p, 1, s_at, (*f[:2], f[2]), (0, tilt, 1), pole=(.9, .5, -.6))
    m.wield(p, -1, b_at, b_fwd, b_up, pole=(-.8, .7, -.6))
    return p


def ready(b=0.):
    p = m.fight(1, .16 + .02 * b, .95, 12, 5 + 1.5 * b)
    return pose(p, (1.92, -.62 - .02 * b, GH * .93 + .05), (.42, -1, .0), (-1.12, -.70, SH - 2.05 + .03 * b), (-.30, -.75, .55), .40)


READY = ready(); m.stance(READY)
m.play('idle', 90, {0: READY, 45: ready(1)}, loop=True, step=3)

# ---- attack: he lifts the wall, runs three heavy steps and rams it forward
K, HIT = {}, 30
DRAW = pose(m.fight(1, .45, .95, 44, -2, (0, .35)), (.50, -.85, GH + .45), (.30, -1, 0), (-1.05, .35, SH - 2.2), (-.35, -.3, .8))
STEP = pose(m.fight(-1, .30, .9, 10, 16, (0, -1.4)), (.30, -2.75, GH + .75), (.05, -1, -.10), (-1.00, -1.10, SH - 2.4), (-.35, -.2, .8), -.22)
RAM = pose(m.fight(1, .75, 1.25, 12, 32, (0, -2.9)), (.16, -5.25, GH + .10), (0, -1, .10), (-1.10, -2.30, SH - 2.7), (-.3, .1, .9), .10)
HOLDR = pose(m.fight(1, .68, 1.25, 12, 27, (0, -2.9)), (.16, -5.10, GH - .02), (0, -1, .06), (-1.10, -2.35, SH - 2.6), (-.3, .1, .9), .06)
BACK = pose(m.fight(-1, .20, .7, 0, 8, (0, -1.2)), (.40, -2.75, GH + .22), (.10, -1, 0), (-1.0, -1.45, SH - 2.2), (-.3, -.5, .7))
at = A(.16, -6.0, 0) * U
show(K, 'fx_ring', (HIT, .25, tuple(at + UP * .03)), (HIT + 4, 1.0, tuple(at + UP * .03)), (HIT + 12, 1.35, tuple(at + UP * .03)), (HIT + 13, .02, tuple(at)))
m.puff(K, HIT, at, .95, 8, 18)
m.play('attack', 66, {10: DRAW, 20: STEP, HIT: RAM, 40: HOLDR, 53: BACK}, K, step=2, hit=HIT)

# ---- defend: the wall is planted, he kneels in its shadow
K, GA, GB = {}, 14, 46
LIFT = pose(m.fight(1, .12, .9, 16, 0), (.30, -1.35, GH + .55), (.05, -1, 0), (-1.05, -.35, SH - 2.0), (-.35, -.4, .8))


def kneel(b=0.):
    p = m.kneel(8 + 2 * b, 6, .04 * b)
    return pose(p, (.10, -1.95 + .06 * b, GH), (0, -1, 0), (-1.05, .30, SH - 3.7), (-.5, .2, .8), .02 * b)


show(K, 'fx_ring', (GA - 1, .25, (0, -1.9 * U, .03)), (GA + 4, .8, (0, -1.9 * U, .03)), (GA + 11, 1.0, (0, -1.9 * U, .03)), (GA + 12, .02, (0, -1.9 * U, 0)))
m.puff(K, GA - 1, A(0, -1.9, 0) * U, .8, 8, 16)
m.play('defend', 62, {8: LIFT, GA: kneel(), 28: kneel(), 31: kneel(2), 36: kneel(), GB: kneel()}, K, step=2, guard=(GA, GB))

# ---- summon: kneeling behind the wall; he rises, strikes it twice with the bar and sets himself
K = {}
KN = kneel()
RISE = pose(m.fight(1, .02, .8, 20, -3), (.35, -1.45, GH + .30), (.12, -1, 0), (-1.1, -.7, SH - 1.2), (-.35, .1, .9))
RAP = pose(m.fight(1, .10, .8, 26, 4), (.42, -1.50, GH), (.16, -1, 0), (-.72, -1.62, SH - 1.35), (.70, -.45, .45))
OFF = pose(m.fight(1, .08, .8, 30, 0), (.42, -1.50, GH), (.16, -1, 0), (-1.15, -1.05, SH - 1.15), (-.2, -.3, .9))
m.puff(K, 0, A(0, -1.8, 0) * U, .9, 8, 18)
m.play('summon', 60, {0: KN, 10: KN, 22: RISE, 29: RAP, 34: OFF, 39: RAP, 45: OFF, 60: READY}, K, step=2)

m.make(dict(clip='idle', frame=0, yaw=30, pitch=-6, zoom=1.08))
