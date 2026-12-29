"""Rotorix, the Bird That Loads Again: a black phoenix that burns from the feathers inward; its tail falls apart into glowing pixels, and out of them it puts itself together."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

U = .046
m = Fine('rotorix', 'Rotorix, the Bird That Loads Again', U, body='bone', attribute='WIND', type='Arcade Phoenix', level=4, atk=1700, defense=1300, accent='#ff8a24', range='melee', reach=4.2,
         lore='Every time it ends, it ends a little brighter, and begins again one feather larger.')
m.letter('r', ['#0b5a98', '#1490c8', '#28bfe8', '#3ad6f8', '#a6f4ff']); m.letter('o', ['#7a2004', '#b83a08', '#f0640e', '#ff8a24', '#ffc070']); m.letter('b', ['#051c4c', '#08306e', '#0c4a98', '#1468c0', '#3c9ce4']); m.letter('w', ['#8ab4d2', '#bcd8ea', '#e0eff7', '#f7fcff', '#ffffff']); m.letter('y', ['#c86a08', '#f09a14', '#ffc030', '#ffd850', '#fff0b0']); m.letter('v', ['#1c1050', '#331a78', '#4c259c', '#6a34b8', '#9a6cdc']); m.letter('m', ['#5a0c2c', '#8a1430', '#c02a28', '#e04420', '#ff8a50']); m.letter('k', ['#0a0e1c', '#111829', '#1a2338', '#27334f', '#43557c'])
m.glow('e', '#ff8210', '#ff9420'); m.glow('i', '#ffd850', '#fff0b0', of='e')
Z = 20                                                                       # the draft stands this many cells above the floor
B = [A_(3, 45), A_(13, 56), A_(23, 61)]
J = lambda n_, a, b, par='root': m.joint_(n_, (a[0], a[1], a[2] + Z), (b[0], b[1], b[2] + Z), par)
m.bone('root', (0, 0, 0), (0, 0, .2)); J('hips', (0, 1, 34), (0, 0, 44)); J('head', (0, 0, 47), (0, -3, 57), 'hips')
for q, s_ in ((1, '.L'), (-1, '.R')):
    J('wing1' + s_, (3 * q, 2, 45), (13 * q, 1, 56), 'hips'); J('wing2' + s_, (13 * q, 1, 56), (23 * q, 0, 61), 'wing1' + s_); J('leg' + s_, (3 * q, 0, 29), (4 * q, -8, 23), 'hips')


def feather(v, a, d, ln, w, y, ramp_, tip=3., slope=.16, x0=8):
    a, d = np.asarray(a, float), np.asarray(d, float) / np.linalg.norm(d)
    for i in range(int(a[0] - ln - 3), int(a[0] + ln + 4)):
        for k in range(int(a[1] - ln - 3), int(a[1] + ln + 4)):
            p = A_(i, k) - a; u = p @ d; s = p @ A_(-d[1], d[0])
            if 0 <= u <= ln and abs(s) <= w * min(1, (ln - u + .8) / tip) + .01:
                l = ramp_[int(min(u / ln + (.05 if (i + k) % 2 else 0), .999) * len(ramp_))]; yy = y - round(slope * max(abs(i) - x0, 0)); v.setdefault((i, yy, k + Z), l)


def body(x, y, z):
    o = empty(x); z = z - Z
    d = np.minimum(limb_(x, y, z, [A_(0, 1, 46), A_(0, 0, 40), A_(0, 2, 32), A_(0, 3, 25)], [4.6, 6.6, 5.4, 2.6]), limb_(x, y, z, [A_(0, 0, 45), A_(0, -1, 50)], [4.2, 3.6])); on_ = d < 0; o[on_] = 'b'
    ch = on_ & (y < 0) & (z < 48); o[ch & (bumps(x, y, z, 6, 4) + (44 - np.abs(z - 38)) * .02 > 1.0)] = 'r'; k = np.abs((x + z) % 6 - 3); o[ch & (np.abs(x) < 4.5) & (np.abs(x) + (z % 5) < 3.2)] = 'o'; o[on_ & (y > 2) & ((x + z) % 4 < 1)] = 'r'; return o


V = grid_fill({}, (-9, -9, 20 + Z), (9, 10, 54 + Z), body); BODY = dict(V)


def head(x, y, z):
    o = empty(x); z = z - Z; d = limb_(x, y, z, [A_(0, -1, 50), A_(0, -2, 54), A_(0, -3, 57)], [3.6, 3.7, 4.0]); o[d < 0] = 'b'
    bk = limb_(x, y, z, [A_(0, -6, 57), A_(0, -10, 56.5), A_(0, -11.5, 54)], [2.0, 1.5, .8], sx=.9); o[bk < 0] = 'o'; o[(bk < 0) & (z < 55)] = 'b'
    for q in (1, -1):
        e = capsule(x, y, z, A_(3.4 * q, -6.2, 57.4), A_(4 * q, -3.6, 58.6), 1.1); o[e < 0] = 'i'; br = capsule(x, y, z, A_(3.0 * q, -7, 59.2), A_(4.2 * q, -2, 61), 1.1); o[br < 0] = 'b'
    return o


HD = grid_fill({}, (-8, -14, 48 + Z), (8, 4, 64 + Z), head)
for x, L, sp in ((0, 17, 0), (2, 13, .22), (-2, 13, -.22), (3, 9, .40), (-3, 9, -.40)):      # the crest: flames laid back
    for k in range(L):
        t = k / L; c = (int(round(x + sp * k)), int(round(-1 + k * .72)), int(round(60 + 6.5 * math.sin(t * 1.9))) + Z)
        for dx in ((0, 1) if x >= 0 and k < L * .6 else (0,)):
            for dz in (0, 1) if k < L * .7 else (0,): HD.setdefault((c[0] + dx * (1 if x > 0 else 0), c[1], c[2] + dz), ('bvmoye' if L > 10 else 'bvmoye')[min(int(t * 6), 5)])
m.skin(HD, 'head'); V = {q: l for q, l in V.items() if q not in HD}
for q in [q for q, l in V.items() if l == 'o' and sum(V.get((q[0] + i, q[1], q[2] + k)) == 'o' for i in (-1, 0, 1) for k in (-1, 0, 1)) < 4]: V[q] = 'r'   # no single sparks on the breast
m.skin(V, 'hips')
W1, W2 = {}, {}
along = lambda t: B[0] * (1 - t * 2) + B[1] * t * 2 if t < .5 else B[1] * (2 - t * 2) + B[2] * (t * 2 - 1)
for a, b, W in ((B[0], B[1], W1), (B[1], B[2], W2)):                         # the arm of the wing
    for t in np.linspace(0, 1, 26):
        p = a + (b - a) * t; y = 2 - round(.16 * max(p[0] - 8, 0))
        for dy in (-1, 0, 1, 2):
            for dz in (-1, 0, 1): W[int(round(p[0])), y + dy, int(p[1]) + dz + Z] = 'b'
for i in range(9):
    t = i / 8; feather(W1 if t < .5 else W2, along(t), (.25 + .6 * t, -1 + .4 * t), 9, 1.8, 2 + i % 2, 'bbrv')
for i in range(7):
    t = i / 6; feather(W1, along(t * .52), (.22 + .50 * t, -1), 19 + 5 * t, 1.9, 4 + i % 2, 'bbbbrvvmmooyyei')
for i, g in enumerate(np.radians([-46, -31, -16, -2, 12, 26, 40, 54])):
    t = i / 7; feather(W2, along(.5 + .5 * t), (np.cos(g), np.sin(g)), (24, 26, 28, 29, 29, 27, 24, 19)[i], 1.9, 4 + i % 2, 'bbbbrvvmmooyyei', 5)
for q, s_ in ((1, '.L'), (-1, '.R')):
    a = {c: l for c, l in W1.items() if c not in BODY and c[0] > 0}; h = {c: l for c, l in W2.items() if c not in a and c not in BODY}
    for W, bone in ((a, 'wing1'), (h, 'wing2')): m.skin({(c[0] * q, c[1], c[2]): l for c, l in W.items()}, bone + s_)

    def leg(x, y, z, q=q):
        o = empty(x); z = z - Z; th = limb_(x, y, z, [A_(3 * q, 0, 30), A_(4 * q, -4, 26)], [2.7, 2.0]); o[th < 0] = 'b'; sh = limb_(x, y, z, [A_(4 * q, -4, 26), A_(4 * q, -9, 23)], [1.3, 1.2]); o[(sh < 0) & (o == '')] = 'o'
        for dx, dz in ((-3, 1.5), (0, 3), (3, 1.5), (0, -3)):
            t = limb_(x, y, z, [A_(4 * q, -9, 23), A_(4 * q + dx * .8, -11.5, 23 + dz)], [1.0, .9]); o[(t < 0) & (o == '')] = 'o'; c = limb_(x, y, z, [A_(4 * q + dx * .8, -12, 23 + dz), A_(4 * q + dx * .9, -14, 23 + dz - 1.6 * np.sign(dz))], [1.0, .5]); o[c < 0] = 'k'
        return o
    m.skin({c: l for c, l in grid_fill({}, (4 * q - 6, -16, 17 + Z), (4 * q + 6, 3, 33 + Z), leg).items() if c not in BODY}, 'leg' + s_)
# ---- the tail: six streamers in three links; the last link has already come apart
rs = np.random.RandomState(5)
TAIL = []
for i, a in enumerate((-40, -24, -8, 8, 24, 40)):
    r = np.radians(a); ln = 34 - abs(a) * .25; pt = lambda k: (np.sin(r) * k + 1.8 * np.sin(k * .22 + i), 4 + i % 2 + .12 * k, 27 - np.cos(r) * k); L = [{}, {}, {}]
    for k in range(int(ln * .80)):
        u = k / ln; x, y, z = pt(k); w = 2.2 * (1 - .30 * u)
        for dx in range(-2, 3):
            if abs(dx) <= w:
                for dy in (0, 1): L[min(int(u / .30), 2)].setdefault((int(round(x)) + dx, int(y) + dy, int(round(z)) + Z), 'bvmooye'[min(int(u * 7.4), 6)])
    for j, k in enumerate((ln * .83, ln * 1.03, ln * 1.25)):       # three blocks, smaller and smaller
        x, y, z = pt(k); s = 3 if j < 2 else 2; x, z = x + rs.uniform(-1.6, 1.6), z + rs.uniform(-1, 1)
        for dx in range(s):
            for dz in range(s):
                for dy in range(min(s, 2)): L[2][int(x) + dx, int(y) + dy, int(z) + dz + Z] = 'eii'[j]
    par = 'hips'
    for j, (k0, C) in enumerate(zip((0, ln * .30, ln * .60), L)):
        x, y, z = pt(k0); x1, y1, z1 = pt(k0 + ln * .3); n_ = f't{i}{j}'; J(n_, (x, y, z), (x1, y1, z1), par); C = {c: l for c, l in C.items() if c not in BODY and (c[2] > -Z)}; m.skin(C, n_); par = n_
    TAIL.append([f't{i}{j}' for j in range(3)])

# ---- effects
COL = ('#fff0b0', '#ffc84a', '#ff7a10', '#e02a10'); Y0 = -4.2
m.bone('fx_claw', (0, Y0, 1.4), (0, Y0, 1.8), 'root')
for i in range(3):
    m.cubes_fx('fx_claw', [(round((-.7 + i * .55 + .5 * t) / .03) * .03, Y0 - .3 * math.sin(math.pi * t), round((2.5 - 2.1 * t) / .03) * .03, .06 + .15 * math.sin(math.pi * min(t * 1.1, 1))) for t in np.linspace(0, 1, 15)], colours=COL, seed=i)
m.bone('fx_burn', (0, Y0, .4), (0, Y0, .8), 'root'); m.fx_crumbs('fx_burn', (0, Y0, .8), 1.4, 36, (.07, .20), flat=1.0, colours=COL); m.fx_ring('fx_burn', (0, Y0, .07), 1.45, 30, .13, colours=COL)
m.bone('fx_guard', (0, 0, .06), (0, 0, .4), 'root'); m.fx_ring('fx_guard', (0, 0, .08), 2.1, 44, .14, colours=COL); m.fx_ring('fx_guard', (0, 0, 1.0), 2.0, 34, .10, step=.10, colours=COL)
m.bone('fx_rise', (0, 0, 1.2), (0, 0, 1.6), 'root'); m.fx_crumbs('fx_rise', (0, 0, 1.6), 1.9, 60, (.06, .17), flat=1.2, seed=9, colours=COL); m.bone('fx_ash', (0, 0, .06), (0, 0, .4), 'root'); m.fx_ring('fx_ash', (0, 0, .08), 1.0, 22, .14, colours=COL); m.fx_ring('fx_ash', (0, 0, .08), .55, 14, .16, colours=COL)

# ---- moves
m.stance({})
M = lambda r: (r[0], -r[1], -r[2])


def P(y=0, z=0, rx=0, w1=(0, 0, 0), w2=(0, 0, 0), head=0, leg=0, hz=0, rz=0, t=(0, 0, 0), fan=0., tl=0.):
    """w1, w2: arm and hand of the left wing about x, y, z, the right one as in a mirror; t: the three links of the tail about x; fan: + spreads the streamers; tl: metres the last links fall away."""
    K = {'hips': dict(loc=(0, y, z), rot=(rx, 0, rz)), 'wing1.L': w1, 'wing1.R': M(w1), 'wing2.L': w2, 'wing2.R': M(w2), 'head': (head, 0, hz), 'leg.L': (leg, 0, 0), 'leg.R': (leg, 0, 0)}
    for i, n_ in enumerate(TAIL):
        q = (i - 2.5) / 2.5
        for j in range(3): K[n_[j]] = dict(rot=(t[j], -fan * q * (1 if j == 0 else .4), 0), loc=(0, 0, -tl * (.5 + .3 * math.sin(i * 2.2)) if j == 2 else 0))
    return K


flow = lambda a, n=1, i0=0: [dict(bones=n_[i0:], axis='y', amp=a, cycles=n, lag=.16, phase=i * .13) for i, n_ in enumerate(TAIL)] + [dict(bones=n_[i0:], axis='x', amp=a * .6, cycles=n, lag=.16, phase=.3 + i * .1) for i, n_ in enumerate(TAIL)]
m.clip('idle', 72, {9: P(0, .10, 1, (0, 9, 6), (0, 8, 5), -1), 18: P(0, .16, 2, (0, 16, 10), (0, 12, 8), -2, 3, 5, t=(-3, -2, 0)), 27: P(0, .06, 0, (0, -4, -4), (0, -10, -6)), 36: P(), 45: P(0, .10, 1, (0, 9, 6), (0, 8, 5), -1), 54: P(0, .16, 2, (0, 16, 10), (0, 12, 8), -2, 3, -5, t=(-3, -2, 0)), 63: P(0, .06, 0, (0, -4, -4), (0, -10, -6))}, loop=True, wave=flow(5))
fold = ((0, 28, 58), (0, 20, 34))
m.clip('attack', 68, {
    8: P(.25, .20, -8, (0, -8, -8), (0, -6, -6), 4, t=(4, 3, 3)), 14: P(.55, 1.05, -6, (0, -14, -10), (0, -10, -8), 10, 20, t=(8, 6, 4)),
    19: P(-.4, 1.25, 52, *fold, -34, 40, t=(6, 4, 2), fan=-16), 24: P(-2.3, .80, 62, *fold, -44, 30, t=(4, 2, 0), fan=-20),
    27: P(-3.0, .30, -10, (0, -8, -14), (0, -10, -12), 6, -24, t=(-20, -12, -8), fan=6), 30: P(-3.1, .16, -16, (0, -12, -16), (0, -14, -14), 10, -30, t=(-26, -14, -10), fan=8, tl=.12),
    38: P(-3.0, .24, -10, (0, 12, 4), (0, 10, 4), 8, -20, t=(-12, -8, -4), tl=.05), 46: P(-2.1, .60, -4, (0, -12, -8), (0, -8, -6)), 57: P(-.7, .35, 2, (0, 12, 8), (0, 8, 6), -2)},
    fx=[dict(bone='fx_claw', start=25, peak=29, hold=32, end=40), dict(bone='fx_burn', start=27, peak=33, hold=36, end=46)], hit=28, wave=flow(5))
G = P(.14, .05, 6, (0, 10, -72), (0, 22, -58), 10, 14, t=(-10, -6, -4), fan=-6)      # it folds the burning feathers before itself like a wall
m.clip('defend', 62, {8: G, 11: P(.16, .03, 7, (0, 11, -76), (0, 23, -60), 11, 14, t=(-10, -6, -4), fan=-6), 26: G, 42: G, 51: P(0, .10, -2, (0, -8, -6), (0, -6, -4), -4)}, fx=[dict(bone='fx_guard', start=6, peak=12, hold=38, end=46)], guard=(9, 42), wave=flow(4))
no = lambda K_, parts, s: {**K_, **{b: {**(K_[b] if isinstance(K_.get(b), dict) else {'rot': K_.get(b, (0, 0, 0))}), 'scale': s} for b in parts}}
WG, TL = ['wing1.L', 'wing1.R', 'wing2.L', 'wing2.R'], [n_[0] for n_ in TAIL]
lowp = P(0, -(34 + Z) * U + .45, 60, *fold, -30, 30)
m.clip('summon', 78, {0: no(no(lowp, ['hips'], .02), WG + TL, .3), 16: no(no(lowp, ['hips'], .02), WG + TL, .3), 24: no(no(P(0, -1.35, 40, (0, 30, 60), (0, 26, 40), -20, 30), ['hips'], .7), WG + TL, .45), 36: no(no(P(0, .35, -8, (0, -10, 20), (0, -4, 10), -16, 10, t=(6, 4, 2)), ['hips'], 1.), WG + TL, .8),
                      45: no(no(P(0, .62, -10, (0, -20, -14), (0, -16, -12), -20, 6, t=(4, 3, 2), fan=6), ['hips'], 1.), WG + TL, 1.08), 55: no(no(P(0, .20, 2, (0, 15, 8), (0, 12, 8), -8), ['hips'], 1.), WG + TL, 1.), 66: no(no(P(0, .10, 0, (0, -4, -2), (0, -6, -4), -2), ['hips'], 1.), WG + TL, 1.), 78: no(no(P(), ['hips'], 1.), WG + TL, 1.)},
       fx=[dict(bone='fx_ash', start=0, peak=7, hold=20, end=34), dict(bone='fx_rise', start=22, peak=38, hold=43, end=56)], wave=flow(5, 1, 1))

if __name__ == '__main__':
    m.pure = .95; m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-2, zoom=1.16, fov=36, shift=(.0, .015)))
