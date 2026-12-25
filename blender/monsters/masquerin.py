"""Masquerin, the hero himself. One idea: a slim black figure, an ivory cloak over one shoulder, and a banner taller than he is with his two half moons."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero_armour import *

m = Hero('masquerin', 'Masquerin, the One Who Changes', 'base', H=2.15, role='small', level=4, atk=1600, defense=1400, reach=3.6,
         build=dict(mix=.74, wide=.95, legs=1.17, jaw=.28, heads=8.2, arm=1.02),
         lore='Nobody has seen the face, and seven cities claim it as their own. The clasp turns, the light runs, and someone stands between you and the end of the world.')
ANG[0], LOD[0] = False, .85
U, P_ = m.U, m.P
BK = ('#08080e', '#17161f', '#3a3848')                               # black
IV = ('#b7aa9a', '#efe6d4', '#fffcf2')                               # ivory
m.shoe, m.trim_, m.c2, m.star = BK, IV[1], BK, .55
m.body(hands=(150, 150), thigh=False, out=.20, clasp=1.10, scarf=.0, hand=1.08, slim=.90, yoke=False, wraps=False)
SH, CH, ZH, ZW = P_['shoulder'] / U, P_['chest'] / U, P_['hips'][2], P_['waist'][2]
shade = lambda t, k=.45: t.shade(k, sstep(t.hollow, .2, .85), '#4a3c5c')


def moons(t, x, z, R, c, on):
    """His sign: two half moons, slid along their cut; a thin ring round them."""
    t.paint(c, on * t.soft(emblem('base', x / R, z / R) * R)); r = np.hypot(x, z)
    t.paint(c, on * t.soft(.028 * R - np.abs(r - 1.06 * R)))


# ---- the cloak: from the left side of the breast round the left arm and over the whole back, down to the ankles
W0 = SH[0]


def cloak(u, v):
    w = (u + 1) / 2; a = (.62 - .30 * v) * (1 - w) + (pi + .42 + .55 * v) * w
    vv = [0, .045, .10, .17, .30, .60, 1.]
    r = pchip(vv, [.40, .66, W0 + .16, W0 + .44, W0 + .62, W0 + .72, W0 + .98], np.ravel(v)).reshape(np.shape(v))
    z = pchip(vv, [.50, .42, .32, .02, -.95, -3.0, .42 - SH[2]], np.ravel(v)).reshape(np.shape(v))
    d = pchip([0, .2, .6, 1], [.80, .74, .80, .90], np.ravel(v)).reshape(np.shape(v))
    fo = np.cos(a * 6.5) * v ** .8 * .085; left = np.maximum(sin(a), 0)
    r = r * (.86 + .14 * left) + fo
    return np.stack([sin(a) * r, CH[1] + .10 - cos(a) * r * d, SH[2] + z - .22 * (1 - left) * np.minimum(v * 5, 1) * (1 - v) + .10 * cos(a * 6.5) * v ** 3], -1) * U


def cloak_art(t, S):
    a = (S.u + 1) / 2 * 2.94 + .62; f = np.cos(a * 6.5); o = S.out
    t.paint(t.ramp(S.v, [(0, IV[2]), (.5, IV[1]), (1, IV[1])])); t.shade(.42, sstep(-f, .15, 1.) * sstep(S.v, .06, .4), '#8a7898'); t.light(.2, sstep(f, .7, 1.))
    t.paint(tone3(t, BK), t.soft(.46 * U - (S.L - S.z))); t.paint(BK[1], t.band(S.L - S.z, .60 * U, .030 * U)); t.paint(BK[1], t.soft(.075 * U - np.minimum(S.d, 9)) * (S.v < .97))
    t.paint(t.ramp(S.v, [(0, BK[0]), (1, BK[1])]), 1 - o); shade(t, .3)


m.cloth_('cloak', cloak, [-.85, -.28, .28, .85], 4, 'chest', cloak_art, 40, 20, .022 * U, dict(w=.26, gain=.55, amp=1.4, most=22), (.6, .8, 0), v0=.24)

# ---- a sash with one long end, black boots with an ivory edge come from the kit
def sash(u, v):
    a = u * pi; z = ZW / U - .30 + .46 * v
    return m._chest(a * .995 + 1e-4, 99.5 + 8.5 * v, .085 * U)


m.add(slate(outward(sash, FRONT), 36, 4, .04 * U, lambda t, S: t.paint(tone3(t, IV)).paint(BK[1], t.band(S.v * S.L, .5 * S.L, .035 * U)), bevel=.06, sharp=180, mat='cloth'), 'hips')

# ---- the head: a smooth black shell with one ivory crescent over the brow
def cap(u, v):
    au = np.abs(u); phi = 18 + 30 * sstep(au, .0, .60) * (1 - v) - 40 * sstep(au, .60, .98) * (1 - v) + 170 * v
    az, el = m.over(u * (1.26 - .10 * v), phi)
    return az, el, .055 + .10 * np.exp(-((v - .02) / .06) ** 2) * (1 - .5 * au)


m.cap_(cap, m.plate(BK, trim=IV[1], tw=.075), nu=22, nv=14)

# ---- the banner: a black pole, a plain leaf for its point, a great ivory cloth with a black edge
LO, HI = -4.70, 4.75
m.hand_('ar_banner', pod([(LO * U, .05 * U, .05 * U), ((LO + .12) * U, .10 * U, .10 * U), ((LO + .5) * U, .062 * U, .062 * U), (0, .065 * U, .065 * U), ((HI - .05) * U, .055 * U, .055 * U), (HI * U, .10 * U, .10 * U), ((HI + .14) * U, .03 * U, .03 * U)], 12, 2., 1, .02 * U),
        lambda t: t.paint(tone3(t, BK)).paint(tone3(t, IV), np.maximum(t.soft((LO + .5) * U - t.z), t.soft(t.z - (HI - .12) * U))), frm=A(-1.0, .4, 1.6) * m.H, away=m.frame()[1][0])
m.hand_('ar_banner', blade(np.array([(0, 0, HI + .06), (0, 0, HI + .5), (0, 0, HI + 1.25)]) * U, (1, 0, 0), [(0, .05 * U), (.35, .20 * U), (1, .008 * U)], th=.09 * U, ridge=.04 * U, nu=6, nv=12, art=m.plate(IV, tw=.03)))
F0, F1, FW = .25, 4.45, 2.80


def flag(u, v):
    mid = (F0 + F1) / 2; h = (F1 - F0) / 2; w = FW * (1 - .26 * (1 - np.abs(u)) ** 1.0 * 1.) * v
    y = .07 + w; x = .16 * np.sin(v * 5.2 + u * .8) * v ** .8
    zz = mid + u * h * (1 - .06 * v) - .22 * v ** 1.6
    q = np.stack([-y, x, zz], -1) * U
    return m.hold_at(q.reshape(-1, 3)).reshape(q.shape)


def flag_art(t, S):
    y = S.v * FW * U; z = S.u * (F1 - F0) / 2 * U; w = 1 - .26 * (1 - np.abs(S.u))
    t.paint(tone3(t, IV)); t.shade(.35, sstep(-np.sin(S.v * 5.2 + S.u * .8), .2, 1.), '#8a7898')
    x = y * w - .98 * U
    moons(t, x, z, .80 * U, BK[1], np.ones(len(x)))
    e = np.minimum((1 - S.v) * FW * w * U, (1 - np.abs(S.u)) * (F1 - F0) / 2 * U)
    t.paint(tone3(t, BK), t.soft(.13 * U - e)); t.paint(BK[1], t.soft(.020 * U - np.abs(e - .24 * U))); shade(t, .25)


m.cloth_('bann', flag, [-.8, 0, .8], 4, 'ar_banner', flag_art, 22, 16, .022 * U, dict(w=.34, gain=.8, amp=3.2, most=34), (0, 1, 0), v0=.10)
m._grow, m._grow2 = [f'cloak{c}1' for c in 'abcd'], [f'bann{c}1' for c in 'abc']
m.lines_(); m.ward_(1.5); m.hit_ring(R=.8, c=('#fffaf0', MAG))
for i, (r, w) in enumerate(((7.0, 1.2), (6.0, .5))):
    m.bone(f'fx_cut{i}', (0, 0, 0), (0, 0, .2)); m.add(crescent(r * U, -62, 62, w * U, ('#ffffff', '#f3e9d6', '#8d86b0'), 44, .8).use('fx'), f'fx_cut{i}', fx=True)


def hold(p, at, along, trail, pole=(-1, .5, -.5)):
    """The banner's grip to a point, the pole along `along`, the cloth flying towards `trail`; the left arm rests under the cloak."""
    m.hold(p, -1, A(*at) * U, along, -np.asarray(trail, float), pole)
    s_ = m._D(p, 'chest') @ Vector(P_['shoulder']); m.place(p, 'arm.L', s_ + (m._D(p, 'chest').to_quaternion() @ Vector((.16, -.22, -2.45))) * U, (1, .5, 0)); return p


# he stands: the pole on the ground at his right, the cloth beside him
def ready(b=0.):
    p = hold(m.fight(-1, .01 + .012 * b, .62, 26, -2 + .8 * b), (-1.42, -1.05, 4.72 + .01 * b), (-.03, .02, 1), (-.95, -.22, 0))
    p['head'] = (-1, 0, -14); return p


READY = ready(); m.stance(READY)
m.play('idle', 120, {0: READY, 60: ready(1)}, loop=True, step=3)

# ---- attack: he lifts the banner off the ground, and it sweeps the field once from right to left
K, HIT = {}, 31
LIFT = hold(m.fight(-1, .12, .85, -26, -3, (0, .2)), (-1.75, .35, 4.9), (-.62, .55, .56), (.35, .75, -.3))
HOLD = hold(m.fight(-1, .20, .95, -34, -2, (0, .1)), (-1.80, .30, 5.0), (-.86, .42, .28), (.40, .85, 0))
CUT = hold(m.fight(1, .42, 1.25, 26, 12, (0, -2.4)), (-.75, -4.10, 4.6), (.10, -.98, .12), (-1, -.1, 0))
OVER = hold(m.fight(1, .44, 1.25, 44, 11, (0, -2.6)), (.05, -4.40, 4.7), (.78, -.60, .16), (-.6, -.8, 0))
BACK = hold(m.fight(-1, .10, .85, 28, 0, (0, -1.0)), (-1.35, -2.1, 5.0), (-.10, -.25, .96), (-.95, -.1, 0))
o = A(0, -2.4, 4.8) * U
for i, dz in enumerate((.1, -.35)):
    p = tuple(o + A(0, 0, dz) * U); t0 = 180
    show(K, f'fx_cut{i}', (HIT - 3 + i, .6, p, (4, 0, t0 - 62)), (HIT + 1 + i, 1.0, p, (4, 0, t0 - 4)), (HIT + 6, 1.06, p, (4, 0, t0 + 24)), (HIT + 11, .85, p, (4, 0, t0 + 36)))
m.play('attack', 74, {12: LIFT, 23: HOLD, HIT: CUT, 40: OVER, 58: BACK}, K, step=1, hit=HIT)

# ---- defend: he sets the pole before him, and the cloth covers him
K, GA, GB = {}, 13, 46


def wall(b=0.):
    return hold(m.fight(-1, .16 + .03 * b, .85, 22, 3 + b, (0, .10 * b)), (.85, -1.75 + .04 * b, 4.74), (.03, -.02, 1), (-1, -.12, 0))


at = tuple(A(-.45, -2.9, 6.9) * U)
show(K, 'fx_ward', (GA - 1, .3, at, (0, 0, -40)), (GA + 5, 1.0, at), (30, 1.05, at, (0, 0, 0)), (GB, 1.0, at), (GB + 5, .3, at))
m.play('defend', 60, {GA: wall(), 27: wall(), 30: wall(2.5), 36: wall(), GB: wall()}, K, step=2, guard=(GA, GB))

K = m.unfold({}, 18, 38, extra=m._grow2)
m.entrance(L=76, order=['ar_crest', 'ar_banner'], first=26, stag=8, fly=20, keys=K)
m.defeat(L=62, stag=3)
m.make(dict(clip='idle', frame=0, yaw=26, pitch=-4, zoom=1.05, fov=32))
