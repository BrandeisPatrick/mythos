"""Voxalier, Knight of the Last Continue: a hooded rider with a scythe on a horse of bones. Green fire burns where the horse once had a heart, a mane, a tail and hooves."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

U = .042
m = Fine('voxalier', 'Voxalier, Knight of the Last Continue', U, body='bone', attribute='LIGHT', type='Arcade Knight', level=6, atk=2500, defense=1900, accent='#35d0f2', range='melee', reach=4.3,
         lore='When the last coin is gone and the lamps go out, one blade still burns beside the gate. He does not ask whether you want to go on. He makes room.')
m.glow('e', '#14b4ff', '#6ae0ff'); m.glow('i', '#a8f0ff', '#e4fbff', of='e')
m.letter('h', ['#0b5a98', '#1490c8', '#28bfe8', '#3ad6f8', '#a6f4ff'])                # the horse: whole and blue, with its ribs as a white marking
m.letter('w', ['#7fb0d2', '#b9d8ea', '#e0eff7', '#f7fcff', '#ffffff']); m.letter('g', ['#1a1c26', '#2a2e3e', '#434a62', '#6a7694', '#a8b8d4']); m.letter('p', ['#060f33', '#0b1c58', '#122b80', '#1c40a8', '#3f6cd0']); m.letter('b', ['#07070d', '#10121c', '#1b1f2e', '#2b3248', '#566488'])
J, unit_ = m.joint_, lambda v: v / np.linalg.norm(v)

# ---- bones
m.bone('root', (0, 0, 0), (0, 0, .2)); J('hips', (0, 17, 38), (0, 5, 38)); J('chest', (0, 5, 38), (0, -13, 41), 'hips'); J('neck', (0, -14, 42), (0, -24, 57), 'chest'); J('head', (0, -25, 60), (0, -37, 53), 'neck'); J('jaw', (0, -26, 57), (0, -35, 47), 'head')
J('tail1', (0, 20, 39), (0, 33, 45), 'hips'); J('tail2', (0, 33, 45), (0, 56, 45), 'tail1')
LEGS = {'legF.L': [A_(5, -11, 38), A_(6, -20, 33), A_(6, -30, 34), A_(6, -34, 25), A_(6, -32, 20)], 'legF.R': [A_(-5, -11, 38), A_(-6, -14, 28), A_(-6, -24, 21), A_(-6, -20, 11), A_(-6, -23, 6)],
        'legH.L': [A_(5, 18, 38), A_(6, 14, 27), A_(6, 25, 20), A_(6, 22, 11), A_(6, 19, 6)], 'legH.R': [A_(-5, 18, 38), A_(-6, 20, 27), A_(-6, 33, 22), A_(-6, 36, 11), A_(-6, 34, 6)]}
for n_, P_ in LEGS.items():
    a, s_ = n_.split('.'); J(f'{a}1.{s_}', P_[0], P_[2], 'chest' if 'F' in a else 'hips'); J(f'{a}2.{s_}', P_[2], P_[3], f'{a}1.{s_}'); J(f'{a}3.{s_}', P_[3], P_[4], f'{a}2.{s_}')
    if n_ != 'legF.L': m.ik(n_, (f'{a}1.{s_}', f'{a}2.{s_}', f'{a}3.{s_}'))
J('seat', (0, 4, 41), (0, 3, 52), 'hips'); J('torso', (0, 3, 52), (0, 1, 64), 'seat'); J('hood', (0, 0, 66), (0, 0, 78), 'torso')
J('cloak1', (0, 4, 65), (0, 20, 66), 'torso'); J('cloak2', (0, 20, 66), (0, 36, 56), 'cloak1'); J('cloak3', (0, 36, 56), (0, 54, 50), 'cloak2')
GRIP0, D0 = A_(12, -15, 46) + unit_(A_(-.62, .02, .60)) * 18, unit_(A_(-.62, .02, .60))      # where the draft held the scythe: the clips were written for that
GRIP, D = A_(-7, -12, 56), unit_(A_(-.36, .05, .93)); A0 = GRIP - D * 18                     # now it stands beside his head and the blade reaches outwards
frame = lambda d, b: np.stack([d, unit_(b - d * (b @ d)), np.cross(d, unit_(b - d * (b @ d)))], 1)
TURN = frame(D, A_(-.80, -.60, 0)) @ frame(D0, A_(1, -.17, 0)).T; J('scythe', GRIP, GRIP + D * 14, 'torso')
ARM = {'.L': [A_(10, 0, 62), A_(14, -8, 55), A0 + D * 14], '.R': [A_(-10, 0, 62), A_(-15, -7, 56), A0 + D * 30]}
for s_, (a, b, h) in ARM.items():
    J('arm1' + s_, a, b, 'torso'); J('arm2' + s_, b, h, 'arm1' + s_); J('hand' + s_, h, h + A_(0, -3, 0), 'arm2' + s_)
    m.ik('hand' + s_, ('arm1' + s_, 'arm2' + s_, 'hand' + s_), follow='scythe', at=m.at(*h))

# ---- body
TAKEN = set()


def part(bone, lo, hi, fn):
    c = {q: l for q, l in grid_fill({}, lo, hi, fn).items() if q not in TAKEN}; TAKEN.update(c); m.skin(c, bone)


def draw(*L_):
    """(distance function, letter) in this order, later ones over earlier ones; '+x' only where nothing is yet."""
    def fn(x, y, z):
        o = empty(x)
        for d, l in L_:
            k = d(x, y, z) < 0; o[k & (o == '') if l[0] == '+' else k] = l[-1]
        return o
    return fn


T = lambda P, R, **k: (lambda x, y, z: limb_(x, y, z, P, R, **k))
O = lambda c, r, sx=1.: (lambda x, y, z: np.sqrt(((x - c[0]) / sx) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - r)
flame = lambda a, b, r, r1=.4: (lambda x, y, z: capsule(x, y, z, a, b, r, r1, sx=.75) + .5 * bumps(x, y, z, 6, 6))
fire = lambda *F: [(flame(*f), '+e') for f in F]




part('head', (-7, -46, 46), (7, -18, 74), draw((T([A_(0, -25, 63), A_(0, -31, 60), A_(0, -40, 50)], [4.2, 3.7, 2.5], sx=.84), 'w'), *[(T([A_(2.2 * q, -23, 66), A_(3.4 * q, -21, 72)], [1.7, .5]), 'w') for q in (1, -1)],
     *[(O((3.0 * q, -30, 61), 3.3), 'b') for q in (1, -1)], *[((lambda x, y, z, q=q: np.where((q * x > 1) & (np.abs(y + 30) < 2) & (np.abs(z - 61) < 2), -1, 1)), 'e') for q in (1, -1)], *[(O((2.4 * q, -39.5, 51), 1.3), 'b') for q in (1, -1)]))
part('jaw', (-5, -42, 42), (5, -22, 60), draw((T([A_(0, -27, 56), A_(0, -33, 50), A_(0, -37, 45)], [2.5, 1.9, 1.5], sx=.8), 'w')))
part('neck', (-7, -32, 36), (7, 2, 76), draw((T([A_(0, -13, 40), A_(0, -22, 52), A_(0, -26, 60)], [5.6, 4.4, 3.4], sx=.8), 'h'), *fire(*[(A_(0, -24 + 2.6 * i, 64 - 3.4 * i), A_(0, -13 + 3.4 * i, 71 - 3.2 * i), 2.9) for i in range(6)])))


def ribs(x, y, z):                                                            # a whole chest; the ribs lie on it as a marking, the fire looks out in front
    o = empty(x); d = limb_(x, y, z, [A_(0, 8, 33.5), A_(0, -11, 34.5)], [8.4, 9.0], sx=.95); o[d < 0] = 'h'
    k = (y + 11 - (38 - z) * .30) % 4.6; o[(d < 0) & (k < 1.5) & (y > -10) & (z < 40) & (np.abs(x) > 2.5) & (y < 7)] = 'w'
    f = np.abs(x) + np.abs(z - 35) * .8; o[(d < 0) & (y < -14) & (f < 4.6)] = 'e'; o[(d < 0) & (y < -14) & (f < 2.2)] = 'i'; return o


part('chest', (-11, -22, 21), (11, 13, 47), ribs)
part('hips', (-10, 8, 24), (10, 27, 46), draw((T([A_(0, 17, 35.5), A_(0, 10, 33.5)], [8.2, 8.2], sx=.95), 'h')))
part('tail1', (-5, 19, 34), (5, 36, 54), draw(*fire((A_(0, 21, 39), A_(0, 34, 46), 3.4, 2.6)))); part('tail2', (-5, 30, 32), (5, 62, 54), draw(*fire((A_(0, 32, 45), A_(0, 48, 40), 3.6, 1.2), (A_(0, 44, 41), A_(0, 58, 46), 2.6))))
for n_, P in LEGS.items():
    a, s_ = n_.split('.'); lo, hi = np.min(P, 0) - 8, np.max(P, 0) + (8, 14, 8)
    part(f'{a}1.{s_}', lo, hi, draw((T(P[:3], [4.6, 3.7, 2.6]), 'h'))); part(f'{a}2.{s_}', lo, hi, draw((T(P[2:4], [2.6, 2.2]), 'h'), (O(P[3], 2.5), 'w')))
    part(f'{a}3.{s_}', lo, hi, draw((T(P[3:], [2.2, 2.2]), 'h'), (T([P[4], P[4] - A_(0, 1.5, 2.6)], [2.1, 2.9]), 'g'), *fire((P[4] + A_(0, 2, .5), P[4] + A_(0, 10, 6), 2.9))))
# the rider
part('seat', (-14, -12, 17), (14, 12, 54), draw((T([A_(0, 4, 40), A_(0, 3, 53)], [6.6, 6.0], sy=.8), 'b'), *[(T([A_(5 * q, 2, 42), A_(9 * q, -5, 35), A_(9.5 * q, -2, 24), A_(9.5 * q, -7, 21)], [4.2, 3.4, 2.6, 2.4]), 'b') for q in (1, -1)]))
part('hood', (-9, -10, 63), (9, 16, 90), draw((T([A_(0, 1, 69), A_(0, -1, 74), A_(0, 5, 81), A_(0, 12, 86)], [6.0, 6.2, 3.4, .4]), 'p'), (O((0, -6.2, 72), 4.6, .84), 'b'), *[((lambda x, y, z, q=q: np.where((np.abs(q * x - 2) < 1.2) & (y < -7) & (np.abs(z - 73) < 1.2), -1, 1)), 'e') for q in (1, -1)]))
part('torso', (-18, -8, 48), (18, 10, 76), draw((T([A_(0, 3, 52), A_(0, 1, 62)], [6.2, 7.2], sy=.8), 'b'), (T([A_(0, 1, 63), A_(0, 2, 66)], [8.4, 6.6], sy=.86), 'p'), *[(T([A_(9 * q, 0, 64), A_(12 * q, 1, 62)], [4.1, 3.2]), 'g') for q in (1, -1)], *[(T([A_(11 * q, 1, 65), A_(16 * q, 3, 73)], [1.9, .5]), 'g') for q in (1, -1)]))


def cloak(x, y, z):                                                          # torn, in the wind behind him
    t = np.clip((y - 4) / 50, 0, 1); hw = 8.5 + 10 * t; top = 65 - 13 * t + 7 * np.sin(t * 4.2) + 1.8 * np.cos(x * .75) * (.3 + t); o = empty(x)
    on_ = (y >= 4) & (y <= 54 - 9 * np.abs(np.sin(x * .62 + 1)) - 4 * np.abs(np.sin(x * 1.9))) & (np.abs(x) <= hw) & (np.abs(z - top) <= 1.4); o[on_] = 'p'; o[on_ & (z < top - .4)] = 'b'; return o


for i, (a, b) in enumerate(((4, 20), (21, 36), (37, 56))): part(f'cloak{i + 1}', (-20, a, 40), (20, b, 80), cloak)
for s_, (a, b, h) in ARM.items():
    part('arm1' + s_, np.min([a, b], 0) - 5, np.max([a, b], 0) + 5, draw((T([a, b], [3.5, 2.9]), 'b'))); part('arm2' + s_, np.min([b, h], 0) - 5, np.max([b, h], 0) + 5, draw((T([b, b + (h - b) * .7], [2.9, 3.3]), 'p'))); part('hand' + s_, h - 4, h + 4, draw((O(h, 2.6), 'w')))
Q = GRIP + D * 36; BL = [A_(*b) for b in ((0, 0, 0), (12, -3, 5), (26, -6, 2), (37, -8, -8), (43, -9, -21))]
blade_ = lambda f: (lambda x, y, z: f(*((np.stack([x, y, z], 1) - Q) @ TURN / .86).T))      # drawn as before, then turned with the shaft
part('scythe', (-66, -50, 20), (10, 6, 112), draw((T([GRIP - D * 12, Q], [1.7, 1.7]), 'p'), (blade_(T(BL, [3.0, 4.6, 4.2, 3.0, .4], sy=.40)), 'w'), (blade_(T([q - A_(1.2 * (i > 2), 0, 3.4 - .6 * i) for i, q in enumerate(BL)], [1.4, 2.5, 2.4, 1.9, .9], sy=.9)), 'e'), (O(Q, 3.2), 'g')))

# ---- effects
COL = ('#f0fdff', '#a8f0ff', '#35d0f2', '#1184d8')
m.bone('fx_cut', (0, -1.9, 1.45), (0, -1.9, 1.85), 'root')                       # the way of the blade: it turns with the scythe, from his right through the enemy to his left
for i, (r, w) in enumerate(((2.45, .26), (2.15, .17))): m.cubes_fx('fx_cut', [(r * math.sin(a), -1.9 - r * math.cos(a), 1.45 + .10 * math.sin(a) + i * .06, w * (.30 + .75 * math.cos((a - .1) * 1.35))) for a in np.linspace(-1.05, 1.05, 34)], colours=COL, seed=i)
m.bone('fx_burst', (0, -4.0, .1), (0, -4.0, .5), 'root'); m.fx_crumbs('fx_burst', (0, -4.0, .8), 1.4, 34, (.08, .20), flat=1.0, colours=COL)
m.bone('fx_wall', (0, 0, .05), (0, 0, .5), 'root'); rs = np.random.RandomState(3)
for i in range(17):                                                          # tongues of fire in a half ring before him
    a = -1.25 + 2.5 * i / 16; h = 1.0 + .7 * rs.rand() + .5 * math.cos(a)
    m.cubes_fx('fx_wall', [(2.3 * math.sin(a), .1 - 2.5 * math.cos(a), .12 + h * k / 5, .25 - .036 * k) for k in range(6)], colours=COL, seed=i)
m.bone('fx_rise', (0, 0, .05), (0, 0, .5), 'root')
for i in range(16):
    a = 2 * math.pi * i / 16; h = .9 + .9 * rs.rand(); m.cubes_fx('fx_rise', [(1.1 * math.sin(a), 1.7 * math.cos(a), .12 + h * k / 5, .28 - .04 * k) for k in range(6)], colours=COL, seed=i)
m.bone('fx_sparks', (0, 0, 1.6), (0, 0, 2.), 'root'); m.fx_crumbs('fx_sparks', (0, 0, 2.0), 2.2, 46, (.07, .18), flat=1.2, seed=9, colours=COL)

# ---- moves
m.stance({})
from mathutils import Euler, Matrix


def hold(sc, sl):
    """sc, sl as the clips were written, for the scythe across his breast -> the same place in the world for the one that now stands beside him; near rest it simply stays where it stands."""
    q = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion(); w = float(np.clip((np.abs(sc).max() - 6) / 18, 0, 1))
    r = q(sc).slerp((q(sc).to_matrix() @ Matrix(TURN.T.tolist())).to_quaternion(), w).to_euler('XYZ'); return dict(rot=tuple(math.degrees(a) for a in r), loc=tuple(np.asarray(sl, float) + (GRIP0 - GRIP) * U * w))


def K(y=0, z=0, rx=0, chest=0, neck=0, head=0, jaw=0, seat=0, torso=(0, 0, 0), hood=(0, 0, 0), sc=(0, 0, 0), sl=(0, 0, 0), F=(0, 0, 0), R=(0, 0, 0), HL=(0, 0, 0), HR=(0, 0, 0), cloak=0, tail=0):
    """F, R: the front legs, HL, HR: the hind ones (three joints about x; only the raised one counts while the others are pinned); sc, sl: turn and place of the scythe."""
    k = {'hips': dict(loc=(0, y, z), rot=(rx, 0, 0)), 'chest': (chest, 0, 0), 'neck': (neck, 0, 0), 'head': (head, 0, 0), 'jaw': (jaw, 0, 0), 'seat': (seat, 0, 0), 'torso': torso, 'hood': hood, 'scythe': hold(sc, sl), 'tail1': (tail, 0, 0)}
    for i in (1, 2, 3): k[f'cloak{i}'] = (cloak, 0, 0)
    for n_, v in (('legF', (F, R)), ('legH', (HL, HR))):
        for i in range(3): k[f'{n_}{i + 1}.L'] = (v[0][i], 0, 0); k[f'{n_}{i + 1}.R'] = (v[1][i], 0, 0)
    return k


wind = lambda a, n=1: [dict(bones=['cloak1', 'cloak2', 'cloak3'], axis='x', amp=a, cycles=n, lag=.17), dict(bones=['tail1', 'tail2'], axis='x', amp=a * 1.3, cycles=n, lag=.2, phase=.3), dict(bones=['tail1', 'tail2'], axis='z', amp=a, cycles=n, lag=.2)]
m.clip('idle', 90, {22: K(0, -.03, 0, 1, 2, -3, 3, 0, (1, 0, 1), (0, 0, 4), (1, 0, 1), F=(6, -8, 0)), 45: K(0, -.05, .5, 1, 4, -6, 8, 0, (2, 0, 2), (2, 0, 8), (2, 0, 2), F=(-4, 12, 6)), 67: K(0, -.02, 0, 0, 1, 2, 2, 0, (1, 0, 0), (0, 0, -3), (1, 0, 0), F=(5, -6, 0))}, loop=True, wave=wind(6))
gather, reach = dict(F=(34, -40, 10), R=(40, -46, 10), HL=(-26, 10, 0), HR=(-34, 14, 0)), dict(F=(-22, 26, 10), R=(-52, 40, 16), HL=(30, -14, -6), HR=(34, -16, -6))
off, on = (0, -2.35, 0), {}
m.clip('attack', 74, {
    8: K(.22, -.14, -4, 2, -6, 8, 0, 3, (-6, 0, 14), (4, 0, -8), (-24, 0, 26), (0, .1, 0), F=(-10, 14, 0), cloak=-3), 14: K(-.1, .20, -13, -4, -10, 10, 16, 8, (-10, 0, 30), (4, 0, -20), (-42, 0, 46), (0, .15, .1), cloak=-6, F=(-24, 20, 0), R=(-46, 34, 10)),
    20: K(-1.1, .48, 0, 0, 4, -4, 20, 0, (-4, 0, 34), (4, 0, -24), (-34, 0, 50), (0, .1, .15), cloak=-10, tail=-10, **reach), 25: K(-1.9, .34, 6, 2, 8, -8, 24, -2, (6, 0, 30), (0, 0, -16), (46, 0, 62), (0, -.20, -.02), cloak=-12, tail=-12, **gather),
    29: K(-2.35, -.06, 5, 3, 10, -10, 26, -2, (19, 0, -4), (-6, 0, 4), (62, 0, 4), (0, -.38, .04), F=(-12, 10, 0), cloak=-4), 33: K(-2.4, -.12, 5, 3, 8, -8, 18, -2, (20, 0, -38), (-6, 0, 22), (58, 0, -62), (0, -.34, .02), F=(-14, 12, 0), cloak=4),
    42: K(-2.3, -.04, 2, 1, 2, -2, 8, 0, (10, 0, -16), (-2, 0, 10), (34, 0, -26), (0, -.12, -.1), F=(-6, 6, 0), cloak=5), 52: K(-1.3, .24, -5, 0, -4, 4, 4, 2, (2, 0, -4), (0, 0, 2), (6, 0, -6), F=(-8, 8, 0), R=(24, -30, 0), HL=(-12, 6, 0), HR=(-14, 6, 0), cloak=8, tail=6), 62: K(-.1, -.08, 1, 1, 3, -4, 0, 0, F=(5, -4, 0), cloak=3), **{f: {'fx_cut': dict(rot=(0, 0, a), scale=k)} for f, a, k in ((25, 70, .001), (26, 60, .7), (27, 42, .95), (28, 21, 1), (30, -20, 1), (31, -36, 1), (32, -48, 1), (34, -56, .9), (37, -62, .5), (40, -66, .001))}},
    fx=[dict(bone='fx_burst', start=28, peak=33, hold=36, end=46)], hit=29,
    ik={'legF.R': {8: 1, 9: (0, 0, 0), 11: 0, 23: off, 24: 0, 27: 1, 43: off, 44: 1, 47: 0, 55: (0, 0, 0), 58: 0, 61: 1},
        **{k: {14: 1, 15: (0, 0, 0), 18: 0, 24: off, 27: 0, 30: 1, 45: off, 46: 1, 49: 0, 55: (0, 0, 0), 58: 0, 61: 1} for k in ('legH.L', 'legH.R')}}, wave=wind(5))
G = K(.10, .0, -30, -4, 8, 6, 14, 20, (4, 0, -4), (6, 0, 0), (26, 34, -8), (.05, -.18, -.05), F=(-6, 20, 14), R=(-58, 62, 20), cloak=-8, tail=14)      # the horse rears up, the scythe lies across, the fire stands before them
k_ = m.clips['attack']['keys']
k_[29]['fx_cut'] = dict(rot=(0, 0, 0), scale=1)
for f, x, a in ((42, -.10, 0), (52, -.45, -24), (57, -.30, -14)):                 # home in a curve, not straight back
    q = k_.setdefault(f, {}).setdefault('hips', dict(rot=(-2, 0, 0), loc=(0, -.6, .10))); q['loc'] = (x, *q['loc'][1:]); q['rot'] = (*q['rot'][:2], a)
m.clip('defend', 64, {5: K(.05, -.12, 3, 2, 6, -4, 0, 0, F=(8, -4, 0)), 12: G, 28: {**G, 'legF1.L': (6, 0, 0), 'legF1.R': (-44, 0, 0), 'neck': (2, 0, 0)}, 42: G, 51: K(0, -.10, 3, 2, 6, -6, 4, 0, F=(8, -6, 0), cloak=3)},
       fx=[dict(bone='fx_wall', start=7, peak=13, hold=40, end=48)], guard=(11, 42), ik={'legF.R': {5: 1, 8: 0, 47: 0, 50: 1}}, wave=wind(4))
S = lambda k, s: {**k, 'hips': {**k['hips'], 'scale': s}}
low = K(0, -1.45, 0, cloak=-14)
m.clip('summon', 78, {0: S(low, .02), 13: S(low, .02), 24: S(K(0, -.42, -16, 0, 14, 10, 0, 10, (16, 0, 0), (14, 0, 0), (20, 0, 0), F=(20, -20, 0), R=(20, -20, 0), HL=(-20, 20, 0), HR=(-20, 20, 0), cloak=-12), .62), 35: S(K(.1, .42, -26, -4, -4, 6, 24, 16, (-8, 0, 10), (-6, 0, 0), (-22, 0, 12), (0, 0, .16), F=(-6, 20, 14), R=(-54, 58, 20), cloak=-10, tail=8), 1.),
                      43: S(K(.1, .10, -22, -4, -2, 6, 22, 14, (-8, 0, 12), (-6, 0, 0), (-26, 0, 14), (0, 0, .16), F=(6, 12, 10), R=(-46, 50, 20), cloak=-6, tail=8), 1.), 53: S(K(0, -.14, 4, 2, 9, -8, 4, 0, (6, 0, 0), (4, 0, 0), (8, 0, 0), F=(8, -8, 0), cloak=5), 1.), 64: S(K(0, -.02, 0, 0, 1, -1, 0, 0, F=(2, 0, 0)), 1.), 78: S(K(), 1.)},
       fx=[dict(bone='fx_rise', start=2, peak=14, hold=30, end=46), dict(bone='fx_sparks', start=24, peak=36, hold=40, end=54)], ik={'legF.R': {0: 0, 48: 0, 52: 1}, 'legH.L': {0: 0, 38: 0, 41: 1}, 'legH.R': {0: 0, 38: 0, 41: 1}}, wave=wind(5))

if __name__ == '__main__':
    m.pure, m.sheets = .95, True; m.finish(card=dict(clip='idle', frame=0, yaw=42, pitch=4, zoom=1.10, fov=36))
