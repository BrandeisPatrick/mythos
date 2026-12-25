"""Ordnar, the heavy gunner of the deck Trooper: a drum on his back, a cannon at his hip."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *

m = Trooper('ordnar', 'Ordnar, Drum of the Long Barrage', '40', H=2.35, build='big', role='medium', level=5, atk=2300, defense=1700, range='ranged',
            lore='He carries nine hundred rounds on his back and counts them aloud. Nobody has ever heard him arrive at the last number.')
U = m.U
m.armour(bulk=1.06, shoulder=1.12, sweep=.70, helmet=dict(flare=1.6, horn=.7, size=.86), hands=(120, 120), boots=1.1, fist=1.3)
m.tails(2.4, 3.3, .55)
SH = m.P['shoulder'][2] / U
CY = m.P['chest'][2]

# ---- the drum on the back lies across: a barrel of rounds
R, HW = .60 * U, .92 * U
DC = A(0, 1.36 * U, CY + .42 * U)
g = pod([(-HW, .80 * R, .80 * R), (-.86 * HW, R, R), (.86 * HW, R, R), (HW, .80 * R, .80 * R)], 44, 2.0, 1, .03 * U, None, (0, 0))


def drum(t):
    z, a = t.z / HW, t.around('z')
    end = t.soft((np.abs(z) - .985) * HW)
    coat(t, -HW * .86, HW * .86, 'olive', t.band(np.abs(z), .70, .16), rims=(0, 0))
    for e in (.60, .80):
        groove(t, t.band(np.abs(t.z), e * HW, .014))
    k = t.band(t.z, 0, 1.06 * HW) * 0
    ri = t.stripes(a, .19 * U, .44) * t.band(np.abs(z), .92, .10)                      # the ribs at both ends
    t.shade(.5, ri, OLIVE_D).raise_(-.006, ri)
    S = Stencil(t, (0, .1 * U, 0), (0, 0, -1), (-1, 0, 0), size=.62 * U)                 # up on the drum = -x of the pod
    t.paint(BONE, S.text(m.num))
    b = Stencil(t, (.30 * U, .1 * U, .0), (0, 0, -1), (-1, 0, 0), size=U)
    h, d = Stencil(t, (.36 * U, .1 * U, 0), (0, 0, -1), (-1, 0, 0), size=U).hazard(1.05, .13, .16)
    t.paint(YELLOW, h); t.paint(INK, d)
    r = np.hypot(t.x, t.y)
    t.paint(t.ramp(r / R, [(0, YELLOW), (.34, YELLOW), (.35, INK), (.41, INK), (.42, BONE), (.55, BONE), (.56, OLIVE_D), (1, OLIVE)]), end)
    for e in (.27, .55):
        groove(t, end * t.band(r, e * R, .012))


g.v = g.v * 1.28 @ np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]])                               # its axis along x, its -x upwards
m.add(g.move(*DC).use('bone').brush(drum), 'chest')
m.pack(w=.46, h=.90, d=.22, z=-.16, y=.62, num=False)

# ---- the cannon: a receiver, one thick shroud, a square mouth
L0, L1 = -.75 * U, 1.10 * U
rec = barrel([(L0, .15 * U, .20 * U), (L0 + .15 * U, .20 * U, .27 * U), (0, .23 * U, .30 * U), (L1 - .15 * U, .23 * U, .30 * U), (L1, .19 * U, .25 * U)], 32, 4., 1, .04 * U).move(0, 0, .28 * U)


def recp(t):
    coat(t, L0, L1, 'olive', t.soft(t.z - .62 * U))
    for q in (1, -1):
        S = flank(t, q, .32 * U, U)
        groove(t, np.clip(S.box(0, 0, 1.0, .36, .06) - S.box(0, 0, .955, .315, .05), 0, 1))
        t.paint(BONE, flank(t, q, .42 * U, .24 * U).text(m.num)); t.paint(BONE, flank(t, q, -.02 * U, .22 * U).sign())
        t.paint(INK, flank(t, q, .87 * U, .13 * U).letters('140'))
        rivets(t, S, [(a, b) for a in (-.42, .42) for b in (.12, -.12)], .022)
    p = t.band(t.x, 0, .10 * U) * (t.y > 0); t.paint(YELLOW, p * t.band(t.z, .0 * U, .9 * U))


rec.v = (rec.v - [0, 0, .28 * U]) * [1.75, 1.05, 1.75] + [0, 0, .50 * U]                    # thickened after the paint was laid out
m.gun(rec.use('bone'), recp)
B0, B1 = 1.05 * U, 3.05 * U
bar = barrel([(B0, .20 * U, .20 * U), (B0 + .10 * U, .25 * U, .25 * U), (B1 - .75 * U, .25 * U, .25 * U), (B1 - .70 * U, .18 * U, .18 * U), (B1 - .42 * U, .18 * U, .18 * U), (B1 - .38 * U, .33 * U, .28 * U, 0, 0, 3.6), (B1, .33 * U, .28 * U, 0, 0, 3.6)], 30, 2.0, 1, .03 * U, (0, 1)).move(0, 0, .30 * U)


def barp(t):
    steel(t); t.paint(t.ramp(t.n[:, 2], [(-1, '#33352d'), (1, '#6d7163')]))
    a = np.arctan2(t.x, t.y)
    for i in range(4):                                                                   # long cooling slots, staggered
        c = (B0 + (.32 + .36 * i) * U)
        k = t.soft(.013 - np.maximum(np.abs(((a / (pi / 3) + .5 * (i % 2)) % 1) - .5) * pi / 3 * .24 * U, np.abs(t.z - c) - .11 * U)) * (t.z < B1 - .8 * U)
        t.paint(INK, k).raise_(-.010, k)
    z = t.band(t.z, B1 - .56 * U, .10 * U); t.paint(YELLOW, z)
    h = t.soft(t.z - B1 + .40 * U)
    t.paint(t.ramp(t.n[:, 2], [(-1, BONE_D), (1, BONE_L)]), h)
    for q in (1, -1):
        S = flank(t, q, B1 - .19 * U, U)
        k = np.maximum(S.box(-.07, 0, .07, .26, .03), S.box(.07, 0, .07, .26, .03)); t.paint(INK, k).raise_(-.012, k)
    t.paint('#7d6a48', t.soft(t.z - B1 + .05 * U) * .8)
    inside(t)


bar.v = (bar.v - [0, 0, .30 * U]) * [1.85, 1.22, 1.85] + [0, .22 * 1.05 * U, .54 * U]
m.gun(bar.use('metal'), barp)
HA = .82 * U                                                                             # the bail handle on top, for the left hand
m.gun(tube([(0, .02 * U, .70 * U), (0, -.12 * U, 1.04 * U), (0, -.45 * U, 1.10 * U), (0, -.95 * U, 1.10 * U), (0, -1.18 * U, 1.04 * U), (0, -1.28 * U, .60 * U)], .055 * U, 12, 5).paint(DARK).use('metal'))
m.gun(tube([(0, .04 * U, .10 * U), (0, .0, -.32 * U)], [(.07 * U, .10 * U), (.065 * U, .09 * U)], 14, 3).paint(DARK).use('metal'))
m.clasp((0, -.70 * U, 1.10 * U), (0, -1, 0), (-1, 0, 0), (.9, .5, -.4))

# ---- the belt of rounds from the drum to the gun
a, b = DC + A(-HW * .72, -.10 * U, -.66 * U), m.gun_at((-.24 * U, .10 * U, .30 * U))
P = spline(np.array([a + A(.05, .02, .25) * U, a, (a * .55 + b * .45) + A(-.50, .25, -.35) * U, b + A(-.36, .10, -.12) * U, b + A(.02, 0, 0) * U]), 9)
N = np.tile(A(-1, .2, 0), (len(P), 1))
belt = sweep(P, N, .13 * U, .035 * U, 0, 14, sq=.6)
Lb = belt.p0[:, 2].max()


def beltp(t):
    t.paint('#6b5c3c')
    k = t.stripes(t.z, .105 * U, .62)
    t.paint(t.ramp(np.abs(t.x) / (.13 * U), [(0, '#f0c760'), (.6, '#c99334'), (1, '#8a6424')]), k).raise_(.010, k)
    t.paint(BONE_D, t.stripes(t.z, .105 * U, .62) * t.soft(t.x - .085 * U))


w = smoothstep(belt.t, .12, .95)
weigh(belt, chest=1 - w, hand_R=w)
m.add(belt.use('metal').brush(beltp))

MZ = (0, -(B1 * 1.22 - .20 * U), .54 * U)
m.muzzle(MZ, .20, .55)
for i in range(3):
    m.round_(f'slug{i}', .05, .55)
m.dust(9, r=.15)
m.shockring('ring', 1.0, .18)


def aim(p, at, fwd, up=(0, 0, 1)):
    return m.wield(p, -1, at, fwd, up, pole=(-1, .9, -.5))


def ready(b=0.):
    p = m.fight(1, .12 + .02 * b, 1.0, 30, 2 + 1.2 * b)
    return aim(p, (-1.16, -.62, 4.05 + .02 * b), (.74, -.70, .10 - .01 * b))


READY = ready(); m.stance(READY)
live = m.grip2()
m.play('idle', 90, {0: READY, 45: ready(1)}, live=live, loop=True, step=3)

# ---- attack: he sits down into the recoil and sends three slow heavy rounds
K = {}
BRACE = aim(m.fight(1, .55, 1.15, 26, 10), (-.82, -.30, 3.72), (.10, -1, .0))
KICK = aim(m.fight(1, .50, 1.15, 34, -2, (0, .10)), (-.90, .22, 3.86), (.10, -1, .10))
SHOTS = (18, 27, 36); FLY = 7
G = A(-.55 * U, -4.3 * U, 1.35)
T = {0: READY, 13: BRACE}
for i, f in enumerate(SHOTS):
    T[f] = BRACE; T[f + 3] = KICK; T[f + 8] = BRACE
    show(K, 'fx_muzzle', (f - 1, .25), (f + 1, 1.), (f + 3, .8), (f + 6, .1))
    e = A(-.10 + .10 * i, -6.2, 1.1 - .15 * i)
    m.fly(K, f'fx_slug{i}', f, f + FLY, G, e)
    m.puff(K, f + FLY, A(*e[:2], .35), .55, 3, 14, .5, 1.1, 3 * i)
    show(K, 'fx_ring', (f + FLY, .15, (*e[:2], .04)), (f + FLY + 3, .55, (*e[:2], .04)), (f + FLY + 7, .75, (*e[:2], .04)), (f + FLY + 8, .01, (*e[:2], .04)))
T[52] = BRACE
m.play('attack', 68, T, K, live, step=1, hit=SHOTS[0] + FLY)

# ---- defend: he turns the drum side in, the cannon held across like a bar
K = {}
TURN = aim(m.fight(1, .45, 1.0, 10, 14), (-.95, -.95, 4.35), (.80, -.55, .22))
HIT_ = aim(m.fight(1, .62, 1.0, 14, 18, (0, .12)), (-.95, -.80, 4.18), (.80, -.55, .18))
m.puff(K, 13, (0, -.5, 0), .7, 6, 14)
m.play('defend', 60, {12: TURN, 26: TURN, 29: HIT_, 35: TURN, 45: TURN}, K, live, step=2, guard=(12, 45))

# ---- summon: two heavy steps out of the dust, the cannon swings down into his hands
K = {}
UPR = aim(m.fight(-1, .05, .8, 10, 4, (0, 1.6)), (-.95, 1.05, 4.75), (.25, -.45, .85), (0, 1, .2))
S1 = aim(m.fight(1, .25, .8, 14, 9, (0, .8)), (-.95, .25, 4.55), (.25, -.55, .75), (0, 1, .2))
S2 = aim(m.fight(1, .42, 1.0, 26, 12), (-.86, -.20, 3.72), (.22, -1, -.22))
m.puff(K, 14, (.1, .0, 0), .7, 4, 14, first=0); m.puff(K, 28, (0, -.3, 0), .9, 5, 16, first=4)
m.play('summon', 58, {0: UPR, 14: S1, 20: S1, 30: S2, 36: S2, 58: READY}, K, live, step=2)

m.make(dict(clip='attack', frame=14, yaw=34, pitch=-7, zoom=1.12))
