"""Masquerin, the hero himself. One idea: his cloak bursts open, and a storm of masks flies out of it."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import decks.hero_armour as kit
DK = ('#0b0b14', '#1b1b2a', '#4a4a64')                               # black steel
kit.WHITE_D, kit.WHITE, kit.WHITE_L = DK                             # his own face, gloves and boots are dark: the white faces are the ones he throws
kit.FORM['base'] = DK
from decks.hero_armour import *
import decks.hero_enter as he

m = Hero('masquerin', 'Masquerin, the One Who Changes', 'base', H=2.3, role='small', level=4, atk=1600, defense=1400, reach=4.2,
         build=dict(mix=.80, wide=1.0, legs=1.15, jaw=.28, heads=8.0, arm=1.04),
         lore='Seven cities claim his face as their own, and he has given each of them a different one.')
LOD[0] = .85
U, P_ = m.U, m.P
IV, GD, BK, RS = ('#a08f7c', '#efe4cf', '#fffaf0'), ('#6e4a16', '#c89a3c', '#ffe6a0'), ('#0b0b14', '#23222f', '#5a5872'), ('#5a0a34', '#c01a68', '#ff7ab8')
m.shoe, m.trim_, m.c2, m.star = DK, MAG, DK, .55
m.body(hands=(150, 150), thigh=False, out=.20, clasp=1.15, scarf=0, hand=1.08, slim=.92, yoke=False, wraps=False)
m.cuirass(DK, c_low=DK); m.collar_(DK, h=.46)
for q in (1, -1):
    m.leg_(q, DK, c_top=DK); m.vambrace_(q, DK, elbow=.95, w=.26)


def cap(u, v):
    au = np.abs(u); phi = 14 + 32 * sstep(au, .0, .60) * (1 - v) - 40 * sstep(au, .60, .98) * (1 - v) + 170 * v
    az, el = m.over(u * (1.26 - .10 * v), phi)
    return az, el, .055 + .17 * np.exp(-((v - .02) / .05) ** 2) * (1 - .6 * au) + .06 * np.maximum(1 - au / .12, 0)


m.cap_(cap, m.plate(DK, trim=MAG, tw=.05), nu=20, nv=14)


# ---- his stance: wide, one hand holds the cloak open, the other sends
def arms(p, left, right):
    c = m._D(p, 'chest') @ Vector(P_['chest'])
    m.place(p, 'arm.L', c + Vector(left) * U, (1, .4, -.6)); m.place(p, 'arm.R', c + Vector(right) * U, (-1, .3, -.5)); return p


def stand(b=0.):
    p = arms(m.fight(-1, .42 + .03 * b, 1.30, 14, 9 + b), (1.75, -.35, 1.45 + .05 * b), (-1.15, -2.0, -.10 + .04 * b)); p['head'] = (-6, 0, -4); return p


READY = stand(); m.stance(READY)
Dc = m._D(READY, 'chest'); BK_ = np.array(Dc.inverted()); home = lambda x: np.asarray(x, float) @ BK_[:3, :3].T + BK_[:3, 3]
c0 = np.array(Dc @ Vector(P_['chest'])) / U; nk = np.array(Dc @ Vector(P_['neck'])) / U
LEN = lambda w: np.interp(w, [0, .12, .3, .5, .72, .9, 1], [3.5, 3.75, 3.6, 3.5, 4.9, 3.6, 2.3])
A0, A1, TIPS = 96, -168, 8


def polar(u, v):
    w = (u + 1) / 2; k = w * TIPS; return np.radians(A0 + (A1 - A0) * w), .30 + (LEN(w) * (.94 + .05 * np.cos(k * 2 * pi + .6) + .03 * np.cos(k * 1.1 * pi)) - .30) * v, k


def cloak(u, v):
    a, r, k = polar(u, v); ct, st = cos(np.radians(12)), sin(np.radians(12)); x, z = cos(a) * r, sin(a) * r
    y = .62 + .35 * v + 1.25 * np.maximum(-sin(a), 0) ** 1.5 * np.minimum(v * 2.2, 1) - 1.9 * np.abs(u) ** 2.5 * v ** 1.3 + .24 * np.cos(k * 2 * pi) * v ** .8 - .25 * sin(v * 5 + k * .75) * v
    P = np.stack([nk[0] + x * ct - y * st, nk[1] + x * st + y * ct, np.maximum(nk[2] + z, .12)], -1) * U
    return home(P.reshape(-1, 3)).reshape(P.shape)


def cloak_art(t, S):
    a, r, k = polar(S.u, S.v); f = np.cos(k * 2 * pi); o = S.out; L = ('#4a0630', '#b0145c', '#ff5aa0')
    t.paint(t.ramp(S.v, [(0, L[2]), (.30, L[1]), (.75, L[0]), (1, '#12040c')])); t.shade(.55, sstep(f, .0, 1.) * sstep(S.v, .05, .4), '#16020e'); t.light(.25, sstep(-f, .75, 1.) * (1 - S.v), L[2])
    t.paint(t.ramp(S.v, [(0, '#14131d'), (1, '#0b0b14')]), 1 - o); t.light(.24, (1 - o) * sstep(f, .5, 1), '#5a5872')
    W = (np.stack([t.wx, t.wy, t.wz], 1) - BK_[:3, 3]) @ BK_[:3, :3] / U - nk; x, z = (W[:, 0] - 1.45) * U, (W[:, 2] - .55) * U; R = 1.2 * U; q = np.hypot(x, z)                                 # on its back, seen by the rival's side of the table: his two half moons
    t.paint(MAG, (1 - o) * np.maximum(t.soft(emblem('base', x / R, z / R) * R), t.soft(.035 * R - np.abs(q - R)))); t.paint(MAG_D, (1 - o) * t.soft(.045 * U - np.abs(S.d - .26 * U)))
    t.paint(DK[1], t.soft(.10 * U - S.d))


m.cloth_('cloak', cloak, [-.92, -.5, -.05, .42, .88], 3, 'chest', cloak_art, 84, 15, .03 * U, dict(w=.24, gain=.40, amp=1.3, most=16), tuple(np.array([0, -1, 0]) @ BK_[:3, :3].T), v0=.10, bevel=.004)
m._grow = [f'cloak{c}1' for c in 'abcde']


# ---- the masks: six, large, each with a temper of its own; long, with a chin like a blade
def frame_to(n, roll):
    n = unit(n); x = unit(np.cross(A(0, 0, 1), n)); y = np.cross(n, x); r = np.radians(roll); return np.array([x * cos(r) + y * sin(r), y * cos(r) - x * sin(r), n])


def mask(name, c, n, s, roll, col, mood):
    R = frame_to(n, roll); c = np.asarray(c, float) * U; w = lambda v: np.interp(v, [0, .10, .34, .62, .85, 1], [.015, .13, .40, .52, .47, .20])

    def fn(u, v):
        x = u * w(v); z = -1.02 + 1.75 * v + .16 * np.abs(u) ** 2 * (v > .8) * (v - .8) * 5
        y = .42 * np.sqrt(np.maximum(1 - .80 * u * u, 0)) * (.35 + .65 * sin(pi * np.clip(v * .8 + .15, 0, 1))) + .10 * np.exp(-(u / .16) ** 2) * np.exp(-((v - .50) / .13) ** 2)
        return c + (x[..., None] * R[0] + z[..., None] * R[1] + y[..., None] * R[2]) * s * U
    g = slate(outward(fn, R[2]), 14, 17, .035 * s * U, None, bevel=.05, sharp=60)

    def art(t):
        S = Sheet(t, g); q = (np.stack([t.wx, t.wy, t.wz], 1) - c) @ R.T / (s * U); x, z = q[:, 0], q[:, 1]; ax = np.abs(x); px = s * U; el = lambda a: np.sqrt(np.maximum(1 - ((ax - .25) / a) ** 2, 0))
        t.paint(t.ramp(z, [(-1, col[0]), (-.2, col[1]), (.5, col[2])])); t.shade(.35, sstep(ax, .25, .5), '#2a1030')
        cr = t.cracks(.34 * px, .010 * px, 3) if hasattr(t, 'cracks') else 0; t.shade(.35, cr * (z > .15), '#2a1030')
        d = z - (.10 + mood[0] * (ax - .24)); t.paint('#08040a', t.soft((.15 * el(.23) - np.abs(d)) * px)); t.paint(LIT, t.soft((.085 * el(.17) - np.abs(d)) * px)); t.paint('#ffd0e8', t.soft((.035 * el(.12) - np.abs(d)) * px))
        t.paint('#08040a', t.soft((.045 - np.abs(z + .50 - mood[1] * ax * ax)) * px) * (ax < .26) * bool(mood[1]))
        t.paint(MAG, t.soft((.030 - ax) * px) * (z > .38)); t.paint('#0c0810', 1 - S.out); t.paint(RS[1], (1 - S.out) * t.soft((.085 * el(.17) - np.abs(d)) * px))
    m.bone(name, c, c + A(0, 0, .2) * U); m.add(g.brush(art), name); MK.append((name, c, s, g.v.copy())); ROT.append(R)


MK, ROT = [], []
GR, SM, SA, FU = (.75, 0), (.45, 1.6), (-.35, -1.4), (.95, 1.8)
for i, (x, y, z, s, n, roll, col, mood) in enumerate((
        (1.15, -.9, 2.60, .86, (.5, -1.2, .1), 12, GD, SM), (-1.10, -.9, 2.45, 1.00, (.4, -1.2, .1), -14, IV, FU),
        (-2.55, -1.3, 1.45, 1.16, (.6, -1.2, .1), 20, RS, GR), (-3.10, -1.8, -.70, 1.32, (.7, -1.1, .15), -14, IV, SM),
        (-2.75, -2.4, -2.85, 1.46, (.7, -1.2, .25), 16, BK, FU), (-.95, -3.0, -3.30, 1.22, (.4, -1.2, .4), -20, GD, SA))):
    q = c0 + A(x, y, z); q[2] = max(q[2], 1.02 * s + .25); mask(f'mask{i}', q, n, s, roll, col, mood)
N = len(MK); heart = (c0 + A(1.3, .1, 1.4)) * U
m.lines_(); m.ward_(1.9); m.hit_ring(R=1.0)
swirl = lambda i, f, k=1.: (Vector((.10 * sin(2 * pi * (f / 120 + i * .37)), .07 * sin(2 * pi * (f / 120 + i * .21)), .15 * sin(2 * pi * (f / 120 + i * .61)))) * U * k, quat((5 * k * sin(2 * pi * (f / 120 + i * .3)), 0, 8 * k * sin(2 * pi * (f / 120 + i * .53)))))


def storm(way, end=0):
    """live(): way(i, f) -> place (metres), turn and size of mask i, on top of its own quiet drift, which stands on frame end as it does when the idle begins."""
    def live(a, f):
        for i, (n, c, s, _) in enumerate(MK):
            d, q = swirl(i, f - end); p, w, k = way(i, f); a._set(n, w @ q, Vector(p) + d * k - Vector(c), max(k, .001))
    return live


def track(f, *k):
    """Between places in time: k = (frame, place, turn, size)."""
    F = [q[0] for q in k]; f = min(max(f, F[0]), F[-1]); j = min(max(int(np.searchsorted(F, f)) - 1, 0), len(F) - 2); e = float(sstep((f - F[j]) / (F[j + 1] - F[j]), 0, 1))
    a, b = k[j], k[j + 1]; return np.asarray(a[1]) * (1 - e) + np.asarray(b[1]) * e, a[2].slerp(b[2], e), a[3] * (1 - e) + b[3] * e


I_ = Quaternion()
m.play('idle', 120, {0: READY, 60: stand(1)}, live=storm(lambda i, f: (MK[i][1], I_, 1.)), loop=True, step=3)

# ---- attack: he pulls the cloak round, throws it open, and the masks go, one after the other, chin first
K, HIT = {}, 34
PULL = arms(m.fight(-1, .55, 1.2, -34, 6, (0, .3)), (.55, -1.5, .30), (-1.7, .5, .55)); PULL['head'] = (-2, 0, 10)
THROW = arms(m.fight(-1, .95, 1.55, 40, 24, (0, -1.5)), (2.1, .55, 1.2), (-.45, -2.55, .45)); THROW['head'] = (-10, 0, -10)
PAST = arms(m.fight(-1, .98, 1.6, 62, 30, (0, -1.8)), (1.7, 1.35, 1.5), (-1.55, -2.0, -.15)); PAST['head'] = (-14, 0, -16)   # the arm goes on behind the masks
RISE = arms(m.fight(-1, .60, 1.35, 30, 12, (0, -1.4)), (1.9, -.35, .15), (-1.6, -1.35, .55)); RISE['head'] = (-4, 0, -6)
aim = A(-.1, -9.6, 4.3) * U


def shoot(i, f):
    n, c, s, _ = MK[i]; c = np.asarray(c); f1 = HIT - 1 + .6 * i; e = aim + A(((i * 5) % 8 - 3.5) * .42, -.35 * (i % 3), ((i * 3) % 8 - 3.5) * .40) * U
    back = c + A(.5, 1.0, .4) * U; W = Matrix.Rotation(math.radians(-72), 3, 'X').to_quaternion() @ quat((0, 0, 40 * (i % 2) - 20)); far = e + A(((i * 5) % 8 - 3.5) * .35, -1.8, 1.0 + .3 * (i % 3)) * U
    return track(f, (0, c, I_, 1.), (f1 - 13, back, W, 1.02), (f1 - 8, back * .72 + e * .28, W, 1.45), (f1, e, W, 1.65), (f1 + 7, far, W @ quat((0, 0, 90)), 1.55), (f1 + 13, far + A(0, 0, .6) * U, W, .001), (60, heart, I_, .001), (68 + i, (heart + c) / 2, I_, .7), (78 + i * .6, c, I_, 1.))


tp = tuple(aim)
show(K, 'fx_hit', (HIT, .35, tp), (HIT + 5, .95, tp), (HIT + 11, 1.2, tp), (HIT + 15, .7, tp))
m.play('attack', 88, {17: PULL, 22: PULL, HIT - 2: THROW, HIT + 6: PAST, HIT + 18: RISE}, K, storm(shoot), step=1, hit=HIT)

# ---- defend: the masks fly together before him to one wall of faces
K, GA, GB = {}, 14, 48


def guard(b=0.):
    p = arms(m.fight(-1, .85 + .03 * b, 1.35, 10, 10 + b, (0, .1 * b)), (1.0, -1.75, .75), (-1.0, -1.85, .75)); p['head'] = (-2, 0, 0); return p


SPOT = [(.85, 7.2), (-.85, 7.2), (-1.0, 5.2), (.85, 5.3), (-.85, 3.2), (.85, 3.2)]


def wall(i, f):
    n, c, s, _ = MK[i]; c = np.asarray(c); x, z = SPOT[i]; e = A(x * 1.05, -3.1 - .12 * (i % 2), z) * U; k = 1.42 / s; j = .6 * i; hop = A(0, .35 * math.exp(-((f - 30) / 2.5) ** 2), 0) * U
    p, w, q = track(f, (0, c, I_, 1.), (GA - 4 + j * .8, e, W_[i], k), (GB - 2, e, W_[i], k), (60 + j, c, I_, 1.)); return p + hop, w, q


W_ = [Matrix((frame_to(A(.18, -1, .05), 0).T @ R).tolist()).to_quaternion() for R in ROT]                                    # every one looks straight at the rival
at = tuple(A(-.2, -3.9, 5.3) * U)
show(K, 'fx_ward', (GA + 1, .3, at, (0, 0, -40)), (GA + 6, .95, at), (31, 1.0, at, (0, 0, 0)), (GB, .95, at), (GB + 5, .3, at))
m.play('defend', 66, {GA: guard(), 28: guard(), 31: guard(2.5), 37: guard(), GB: guard()}, K, storm(wall), step=2, guard=(GA, GB))

# ---- he comes: down out of the dark in a crouch, rolled up in his cloak; he waits a breath, throws it open, and the masks fly out from under it, once round him, and each finds its place
E, D_ = 69, 13
K = {}; he.cloth(K, m._grow, (0, .34), (D_, .30), (24, .34), (32, 1.14), (39, .97), (45, 1.))
for c_, r_ in zip('abcde', (26, 14, 0, 14, 26)):                               # in the fall it stands up behind him, on the floor it lies round him
    for f, w in ((0, -1.6), (8, -1.8), (D_, -.4), (17, .9), (24, .7), (31, -1.1), (38, .35), (46, 0)):
        K.setdefault(f, {}).setdefault(f'cloak{c_}1', {})['rot'] = (r_ * w * .5 + 14 * w, 0, 0)
m.light_up(K, 2, 20); m.ring_floor(K, D_, 1.5)
for i, n in enumerate(m.ar):                                                   # his armour falls after him and locks on as he lands
    he.part(K, n, (3 + i, A(.25 * (-1) ** i, .3, 1.5) * m.H, (0, 0, 80 * (-1) ** i), .9), (9 + i, A(.05 * (-1) ** i, .05, .5) * m.H, (0, 0, 30 * (-1) ** i)), (D_ + 1 + i, (0, 0, 0)))
LOW = m.kneel(34, 16, 1., 6); LOW = he.arms(m, LOW, (.55, -.95, -.35), (-.50, -1.0, -.30)); DEEP = m.kneel(44, 16, 1., 0); DEEP = he.arms(m, DEEP, (.60, -.95, -.55), (-.55, -1.0, -.50))
OPENS = he.arms(m, m.fight(-1, .60, 1.45, 34, -10), (2.25, .25, 1.05), (-2.05, -.55, .95)); OPENS['head'] = (-10, 0, -8)
AFTER = he.arms(m, m.fight(-1, .50, 1.38, 22, 0), (2.05, -.10, 1.30), (-1.65, -1.45, .35)); AFTER['head'] = (-6, 0, -4)
fall_ = lambda f: 10.5 * (1 - (f / D_) ** 2)


def round_(i, f):
    """Out from under the cloak, three quarters of a circle about him, and home."""
    n, c, s, _ = MK[i]; c = np.asarray(c, float); o = np.array([0., .15 * U]); f0 = 26 + 1.3 * i; e = float(1 - (1 - min(1, max(0, (f - f0) / 27))) ** 2.2)
    r, a = np.hypot(*(c[:2] - o)), math.atan2(*(c[:2] - o)[::-1]); a = a - math.radians(285) * (1 - e); k = min(1, max(.001, (f - f0) / 8))
    return A(o[0] + r * (.35 + .65 * k) * (1 + .22 * sin(pi * e)) * cos(a), o[1] + r * (.35 + .65 * k) * (1 + .22 * sin(pi * e)) * sin(a), heart[2] * .62 * (1 - e) + c[2] * e + .5 * U * sin(pi * e)), quat((0, 0, -285 * (1 - e))), k


m.play('summon', E, {**{f: he.moved(m, LOW, z=fall_(f)) for f in range(0, D_, 3)}, D_: LOW, D_ + 3: DEEP, 24: LOW, 31: OPENS, 38: AFTER, 52: stand(1), E: READY}, K, live=storm(round_, E), step=1)
# ---- he is beaten: the light goes out of the masks' flight, they drop round him, face up
def drop(i, f):
    n, c, s, V = MK[i]; c = np.asarray(c); f0 = 8 + 2.2 * i; T = 9 + 1.5 * c[2] / U; k = min(max((f - f0) / T, 0), 1); W = Matrix.Rotation(math.radians(-88), 3, 'X').to_quaternion() @ quat((0, 0, 0))
    e = A(c[0] * .9, c[1] * 1.05 - .2 * U, .30 * s * U); p = c + (e - c) * [k, k, k ** 1.9]; return p, I_.slerp(W, k), 1.


def fall(a, f):
    for i, (n, c, s, _) in enumerate(MK):
        p, w, k = drop(i, f); d, q = swirl(i, f, max(0., 1 - f / 10)); a._set(n, w @ q, Vector(p) + d - Vector(c), 1.)


m.defeat(L=64, stag=2, live=fall)
m.make(dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=.98, fov=32))
