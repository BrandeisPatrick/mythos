"""Arcwright, the arc trooper of the deck Trooper: two tanks on his back, a fork in his hands, and something humming between."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *

m = Trooper('arcwright', 'Arcwright, Keeper of the Low Thunder', '47', H=2.3, build='m', role='medium', attribute='THUNDER', level=5, atk=2200, defense=1800, range='ranged',
            lore='What he carries was made to weld ships. He learned long ago that it does not care what it joins, and he has never raised his voice above its hum.')
U = m.U
SH = m.P['shoulder'][2] / U
CY = m.P['chest'][2]
m.armour(bulk=1.0, shoulder=.96, sweep=.75, helmet=dict(flare=1.2, horn=1.0), hands=(130, 130))
m.tails(3.3, 2.1, .70)
m.pack(w=.50, h=.95, d=.24, z=-.02, y=.66, num=False)

# ---- two pylons that rise from the pack like horns: tank, coil, point; between the points stands a small thunder
TIPS = {}
for q in (1, -1):
    Q = np.array([(.42, 1.02, -.85), (.55, 1.10, -.10), (.78, 1.22, .75), (1.22, 1.24, 1.75), (1.52, .98, 2.60), (1.42, .62, 3.30)]) * [q, 1, 1] * U + [0, 0, CY]
    g = tube(Q, [.24 * U, .33 * U, .32 * U, .20 * U, .135 * U, .035 * U], 20, 4)
    L = g.p0[:, 2].max()

    def pylon(t, L=L, q=q):
        z = t.z / L
        coat(t, None, None, 'bone', np.maximum(t.soft((z - .40) * L), t.soft((.09 - z) * L)))
        for e in (.10, .385):
            k = t.band(z, e, .022); t.paint(YELLOW, k).raise_(.006, k)
        S = Stencil(t, (0, .3 * U, .25 * L), (-1, 0, 0), size=.60 * U, deep=.3)
        t.paint(OLIVE_D, S.text(m.num[(1 - q) // 2]) * (t.wy > 1.0 * U))
        c = t.band(z, .60, .30) * t.stripes(t.z, .13 * U, .58)
        t.paint(t.ramp(t.n[:, 2], [(-1, '#8a5a20'), (.2, '#c98f34'), (1, '#efc66c')]), t.band(z, .60, .30)); t.shade(.6, t.band(z, .60, .30) - c, '#2f2412').raise_(.010, c)
        t.paint(BONE_L, t.soft((z - .80) * L)); t.paint('#ffc94a', t.soft((z - .94) * L))
    m.add(g.use('bone').brush(pylon), 'chest')
    TIPS[q] = Q[-1]
zz = np.array([(-1, 0), (-.72, .34), (-.60, .10), (-.22, .52), (-.08, .16), (.30, .46), (.42, .08), (.76, .30), (1, 0)])
for k_, r_, y_ in ((.9, .15, 0.),):                      # lightning, with corners, thick in the middle
    P = (TIPS[1] + TIPS[-1]) / 2 + np.stack([zz[:, 0] * abs(TIPS[1][0]), y_ * U * (1 - zz[:, 0] ** 2), zz[:, 1] * k_ * U], 1)
    m.add(tube(P, r_ * U * (1 - .82 * np.abs(zz[:, 0])), 6, 1, sharp=40).use('glow:' + LIT).brush(lambda t: t.paint('#ffc94a')), 'chest')
# the yoke that joins them
m.add(tube([(.62 * U, 1.05 * U, CY - .10 * U), (0, 1.40 * U, CY - .05 * U), (-.62 * U, 1.05 * U, CY - .10 * U)], .10 * U, 14, 8).paint(STEEL).use('metal').brush(lambda t: (steel(t), t.paint(YELLOW, t.band(t.x * 0 + t.z, .65 * U, .10 * U)))), 'chest')

# ---- the fork: a long body, a coil, two round prongs
bd = barrel([(-.85 * U, .10 * U, .14 * U), (-.75 * U, .15 * U, .21 * U), (.65 * U, .15 * U, .21 * U), (.80 * U, .11 * U, .13 * U), (1.75 * U, .10 * U, .10 * U)], 26, 3.0, 1, .03 * U).move(0, 0, .20 * U)


def body(t):
    z = t.z / U
    coat(t, -.8 * U, 1.7 * U, 'olive', t.soft((z - .80) * U), rims=(1, 0))
    for q in (1, -1):
        t.paint(BONE, flank(t, q, .28 * U, .20 * U).letters('24')); t.paint(BONE, flank(t, q, -.35 * U, .24 * U).sign())
        rivets(t, flank(t, q, .55 * U, U), [(0, .08), (0, -.08)], .02)
    t.paint(YELLOW, t.band(z, .70, .07)); w = t.band(z, 1.22, .52); t.paint('#5b4931', w); groove(t, w * t.stripes(t.z, .085 * U, .25), .005, '#2a2015')


m.gun(bd.use('bone'), body)
coil = barrel([(1.62 * U, .16 * U, .16 * U), (1.70 * U, .27 * U, .27 * U), (2.45 * U, .27 * U, .27 * U), (2.55 * U, .18 * U, .18 * U)], 30, 2.0, 1, .03 * U).move(0, 0, .20 * U)


def coilp(t):
    z = t.z / U
    k = t.stripes(t.z + .02 * U, .125 * U, .62) * t.band(z, 2.075, .72)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#6b4a1e'), (.2, '#b9822e'), (1, '#e5b85e')])); t.shade(.65, 1 - k, '#2f2412').raise_(.012, k)
    e = np.maximum(t.soft((1.72 - z) * U), t.soft((z - 2.44) * U)); t.paint(BONE, e)


m.gun(coil.use('metal'), coilp)
TIP = 3.75 * U
for q in (1, -1):
    P = [(0, -2.40 * U, 0), (q * .22 * U, -2.62 * U, 0), (q * .34 * U, -2.95 * U, 0), (q * .30 * U, -3.40 * U, 0), (q * .20 * U, -TIP, 0)]
    pr = tube(P, [.10 * U, .105 * U, .10 * U, .085 * U, .07 * U], 14, 4)

    def prong(t):
        steel(t); L = 1.42 * U
        t.paint(BONE, t.band(t.z, .45 * L, .30 * L)); t.paint(INK, t.band(t.z, .45 * L, .05 * L)); t.paint('#ffc24a', t.soft(t.z - .90 * L)); groove(t, t.band(t.z, .88 * L, .02), .005, INK)
    m.gun(pr.move(0, 0, .20 * U).use('metal'), prong)
u = np.linspace(-1, 1, 9)                                               # the low thunder itself: a small arc that never leaves the prongs
for y, a, r in ((-3.62, .10, .045), (-3.30, -.09, .035)):
    m.gun(tube(np.stack([u * .24 * U, y * U + a * U * (1 - u ** 2), (.20 + .10 * np.sin(u * 5.5 + y)) * U], 1), r * U, 6, 1, sharp=40).use('glow:' + LIT), lambda t: t.paint('#ffc94a'))
m.gun(tube([(0, .02 * U, .08 * U), (0, .04 * U, -.32 * U)], [(.06 * U, .09 * U), (.055 * U, .08 * U)], 14, 3).paint(DARK).use('metal'))
m.clasp((0, -1.22 * U, .10 * U), (0, -1, 0), (0, 0, 1), (.8, .3, -1))
hose(m, A(-.50 * U, 1.0 * U, CY - .55 * U), m.gun_at((0, .84 * U, .20 * U)), A(-.25, .30, -.45) * U, .070)

# ---- the arc: three slow ribbons of light that sway, no flicker
OUT = 5.4
for i in range(3):
    b = f'fx_arc{i}'
    m.bone(b, (0, 0, 0), (0, -.3, 0))
    u = np.linspace(0, 1, 26)
    am = .30 * sin(pi * u) ** .8
    P = np.stack([am * sin(u * 9 + i * 2.1), -u * OUT, am * cos(u * 7.5 + i * 2.1) * .8], 1)
    for r, c, al in ((.075, '#ff9f2e', .34), (.032, '#ffe2a0', .92)):
        g = tube(P, r * (.35 + .65 * sin(pi * np.clip(u * .92 + .06, 0, 1))), 7, 1, sharp=180).paint(c).use('fx'); g.col[:, 3] = al
        m.add(g, b, fx=True)
bl = 'fx_ball'
m.bone(bl, (0, 0, 0), (0, 0, .2))
for r, al, c in ((.20, .30, '#ff9f2e'), (.12, .55, '#ffc45a'), (.06, .95, '#ffe9b8')):
    g = ball(r, 20, 14).paint(c).use('fx'); g.col[:, 3] = al; m.add(g, bl, fx=True)
for i in range(3):
    m.shockring(f'hoop{i}', 1.0, .09, '#ffe3a0', '#ffb43a', .85)
m.dust(6, r=.13)


def aim(p, at, fwd, up=(0, 0, 1)):
    return m.wield(p, -1, at, fwd, up, (-1, .7, -.6))


def ready(b=0.):
    p = m.fight(1, .36 + .02 * b, 1.32, 4, 5 + 1.2 * b)                  # legs apart, the fork across him like a gate
    return aim(p, (-1.12, -1.08, SH - 2.12 + .03 * b), (.93, -.30, .20 + .01 * b))


READY = ready(); m.stance(READY)
live = m.grip2()
m.play('idle', 90, {0: READY, 45: ready(1)}, live=live, loop=True, step=3)

K, ON, OFF_ = {}, 22, 42
BR = aim(m.fight(1, .55, 1.15, 28, 6), (-.62, -.25, SH - 2.35), (.10, -1, .10))
TH = aim(m.fight(1, .60, 1.25, 20, 13, (0, -.25)), (-.50, -1.35, SH - 2.25), (.08, -1, .06))
TH2 = aim(m.fight(1, .66, 1.25, 20, 10, (0, -.12)), (-.52, -1.12, SH - 2.22), (.08, -1, .05))
S0 = A(-.20 * U, -5.12 * U, (SH - 1.80) * U)
E0 = A(0, -6.3, 1.15); D0 = E0 - S0
rz, rx, k = math.degrees(math.atan2(D0[0], -D0[1])), -math.degrees(math.atan2(D0[2], np.hypot(*D0[:2]))), np.linalg.norm(D0) / OUT
show(K, bl, (10, .15, tuple(S0 + A(0, .33, .04))), (18, .9, tuple(S0 + A(0, .15, .02))), (ON, 1.2, tuple(S0)), (OFF_, 1.0, tuple(S0)), (OFF_ + 5, .05, tuple(S0)))
for i in range(3):
    r0 = [(rx, 0, rz)]
    sw = lambda f, i=i: (rx + 1.6 * sin(f * .35 + i), 0, rz + 1.8 * cos(f * .30 + 2 * i))
    fr = list(range(ON + i, OFF_ + 1, 4))
    show(K, f'fx_arc{i}', (ON - 2 + i, (.4, .06, .4), tuple(S0), sw(ON - 2)), (ON + 2 + i, (1, k, 1), tuple(S0), sw(ON + 2)), *[(f, (1, k, 1), tuple(S0), sw(f)) for f in fr if f > ON + 3 + i], (OFF_ + 5, (.05, k, .05), tuple(S0), sw(OFF_ + 5)))
for i in range(3):
    f = ON + 3 + 6 * i
    show(K, f'fx_hoop{i}', (f, .15, (0, -6.3, .04)), (f + 6, .8, (0, -6.3, .04)), (f + 15, 1.2, (0, -6.3, .04)), (f + 16, .01, (0, -6.3, .04)))
m.puff(K, ON + 4, (0, -6.3, .1), .8, 6, 20, .6)
m.play('attack', 66, {14: BR, ON: TH, 32: TH2, OFF_: TH, 52: BR}, K, live, step=1, hit=ON + 3)

K, GA, GB = {}, 14, 46
PL = aim(m.fight(1, .45, 1.1, 16, 5), (-.42, -1.32, SH - 1.75), (.12, -.08, 1), (0, 1, 0))
PH = aim(m.fight(1, .62, 1.1, 16, 10, (0, .1)), (-.42, -1.22, SH - 1.95), (.12, -.10, 1), (0, 1, 0))
for i, (z, r) in enumerate(((.35, 1.0), (1.05, 1.12), (1.75, 1.0))):
    p = lambda dz=0.: (0, -.1, z + dz)
    show(K, f'fx_hoop{i}', (GA - 4 + 2 * i, .1, (0, -.1, z * .4)), (GA + 1 + 2 * i, r, p()), (28, r, p(.04)), (31, r * 1.08, p(-.05)), (38, r, p()), (GB, r, p(.03)), (GB + 5, .1, p()))
m.play('defend', 62, {GA: PL, 28: PL, 31: PH, 38: PL, GB: PL}, K, live, step=2, guard=(GA, GB))

K = {}
DN = aim(m.kneel(12), (-.62, -.70, SH - 3.1), (.55, -.80, -.10))
UPP = aim(m.fight(1, .05, .9, 24, -3), (-.52, -1.02, SH - 1.35), (.22, -.30, .95), (0, 1, .2))
for i in range(3):
    f = 12 + 5 * i
    show(K, f'fx_hoop{i}', (f, .9, (0, 0, .05)), (f + 7, .72, (0, 0, .9)), (f + 14, .45, (0, 0, 1.9)), (f + 17, .05, (0, 0, 2.2)))
m.puff(K, 0, (0, 0, 0), .9, 6, 16)
m.play('summon', 62, {0: DN, 10: DN, 30: UPP, 42: UPP, 62: READY}, K, live, step=2)

m.make(dict(clip='idle', frame=0, yaw=28, pitch=-7, zoom=1.1))
