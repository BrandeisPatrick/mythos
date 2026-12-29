"""Charonyx, Ferryman of the Grey River: a gaunt giant in a coat of many weathered layers, high in the stern of a long funeral boat.

The boat is near-black teal wood held by ribs of bone; its prow is a neck of vertebrae with a bird's skull in bone and old gold, its stern a carved fan.
It hangs over a thin sheet of glowing water. Three veiled passengers sit bent in it. Under his hood there is only darkness and a mask of beaten gold;
the lantern on his oar is the one warm light of the whole deck. An open left hand asks for the coin.
Everything is modelled in the boat's own frame: he stands at (0, 0, 0) on the stern deck, the prow points to -Y. `ferry` moves boat, man, oar, lantern,
passengers and water by a few numbers a frame.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk

m = Human('charonyx', 'Charonyx, Ferryman of the Grey River', H=2.78, build=dict(mix=.92, wide=.90, legs=1.10, jaw=.45, heads=8.3, arm=1.0),
          deck='Undead', attribute='DARK', type='Zombie', level=8, role='ace', atk=2700, defense=2700, accent='#4fe0b0', range='ranged',
          lore='He takes one coin for the crossing, and he has never once been asked for the way back. On nights without wind the river comes to him, and '
               'those who hear the oar have already paid.')
m.budget = 120000
U = m.U
K0, K1, K2, K3 = '#091a1c', '#102d2f', '#1d4947', '#4f8a7d'                  # teal wood and cloth, from the shadow to the worn edge
J1, J2, J3 = '#2f6e62', '#5fae98', '#a9d8c6'                                 # the jade of the deck: linings and the robe below
B0, B1, B2 = '#8f8266', '#cdbf9c', '#efe6cd'                                 # bone
G0, G1, G2 = '#6b4a1c', '#b5842f', '#e6bd62'                                 # old gold
AMB, COLD = '#ffab3d', '#7dffd8'
OG = G1
rng = np.random.default_rng(8)

V_OPEN = m.V.copy()                                                          # the open hands, for those that rise from the river
m.hands(left=38, right=232, spread=.35)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the shaft lies where the closed fingers really meet


def gold(g, lo_=None, hi_=None):
    """Old gold: dark in the hollows, light on top."""
    z = g.v[:, 2]
    a, b = (z.min() if lo_ is None else lo_), (z.max() if hi_ is None else hi_)
    g.col[:, :3] = ramp([(0, G0), (.45, G1), (1, G2)], (z - a) / (b - a + 1e-9))
    return g.use('metal')


def torus(R, r, seg=32, sides=10):
    g = ring(R, r, seg, sides); g.sharp = 180
    return g


def coin(R, seg=12, fine=False):
    """A thick worn coin looking along +Z: a rolled rim, a sunk field, a raised eye in the middle."""
    pr = [(.90 * R, -.14 * R), (R, .0), (.93 * R, .13 * R), (.76 * R, .11 * R), (.66 * R, .05 * R), (.30 * R, .13 * R), (0, .16 * R)]
    if fine:
        pr = [(0, -.16 * R), (.30 * R, -.13 * R), (.66 * R, -.05 * R), (.76 * R, -.11 * R), (.93 * R, -.13 * R)] + pr[1:]
    g = lathe(pr, seg, 1, 180)
    r = np.hypot(g.v[:, 0], g.v[:, 1]) / R
    g.col[:, :3] = ramp([(0, G2), (.28, G2), (.55, G0), (.68, G0), (.80, G2), (1, G1)], r)
    return g.use('metal')


def key(L):
    """An old key hanging along -Z from its bow at the origin, flat in XZ."""
    P = [torus(.17 * L, .046 * L, 14, 6).rot(90), torus(.066 * L, .032 * L, 8, 5).rot(90).move(0, 0, -.02 * L),
         rod([(0, 0, -.17 * L), (0, 0, -L)], [.044 * L, .040 * L], 7, 1), torus(.054 * L, .026 * L, 9, 5).move(0, 0, -.26 * L),
         rod([(0, 0, -.94 * L), (.21 * L, 0, -.94 * L)], .042 * L, 6, 1), rod([(0, 0, -.76 * L), (.17 * L, 0, -.76 * L)], .040 * L, 6, 1)]
    return gold(many([g.use('metal') for g in P]), -L, .2 * L)


def fabric(P, thick, closed, cols, inside, W, out, edge=None):
    """Cloth with real thickness. P: rows x around x 3; out: rough outward direction for each point. cols(a, q) colours the outside."""
    nq, na = P.shape[:2]
    dq = np.gradient(P, axis=0)
    da = (np.roll(P, -1, 1) - np.roll(P, 1, 1)) if closed else np.gradient(P, axis=1)
    N = np.cross(da, dq); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    if (N * out).sum() < 0:
        N = -N
    V = np.vstack([(P + N * thick / 2).reshape(-1, 3), (P - N * thick / 2).reshape(-1, 3)])
    n, F = nq * na, []
    J = range(na if closed else na - 1)
    for i in range(nq - 1):
        for j in J:
            a, b, c, d = i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j
            F += [(a, b, c, d), (n + d, n + c, n + b, n + a)]
    for j in J:
        j2 = (j + 1) % na
        F += [(j2, j, n + j, n + j2), ((nq - 1) * na + j, (nq - 1) * na + j2, n + (nq - 1) * na + j2, n + (nq - 1) * na + j)]
    if not closed:
        for i in range(nq - 1):
            F += [(i * na, (i + 1) * na, n + (i + 1) * na, n + i * na), ((i + 1) * na + na - 1, i * na + na - 1, n + i * na + na - 1, n + (i + 1) * na + na - 1)]
    g = Geo(V, F, mat='cloth', sharp=180)
    f = g.f[0]
    if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ N[0, 0] < 0:
        g.f = [q[::-1] for q in g.f]
    g.col[:n, :3] = cols
    g.col[n:, :3] = inside if np.ndim(inside) > 1 else rgb(inside)
    if W is not None:
        g.w = ('map', {b: np.tile(np.broadcast_to(w, (nq, na)).ravel(), 2) for b, w in W.items()}, 0)
    return g


def rags(a, seed, n=9, deep=.5):
    """0..1 around a hem: long soft tongues of worn cloth, no needles."""
    x = .5 + .5 * sin(n * a + seed) * cos((n * .5 - 1.5) * a * 1.0 + 2.1 * seed) + .22 * sin(2 * n * a + 1.7 * seed)
    return 1 - deep * np.clip(x, 0, 1)


# ================================================================ the boat
Y0, Y1 = .56, -1.90                                                          # stern and prow of the hull
CY = -.850                                                                   # its middle, over the middle of the zone
hb = lambda t: .012 + .40 * np.maximum(1 - np.abs(2 * t - 1) ** 2.5, 0) ** .80
hg = lambda t: -.235 + 2.0 * (t - .50) ** 2 + .9 * np.maximum(np.abs(t - .5) - .3, 0) ** 2
hk = lambda t: -.60 + 5.0 * np.abs(t - .5) ** 3
NS = 34


def hull(t, s, off=0.0):
    """Point of the hull: t 0 stern .. 1 prow, s -1 (his right rail) .. 0 keel .. 1 (left rail); off = outwards."""
    t, s, off = np.broadcast_arrays(*(np.asarray(x, float) for x in (t, s, off)))
    f = np.abs(s) * pi / 2
    x = (hb(t) + off) * sin(f) ** .80 * np.sign(s)
    z = hg(t) + (hk(t) - off - hg(t)) * cos(f) ** .92
    return np.stack([x, Y0 + (Y1 - Y0) * t, z], -1)


m.bone('boat', (0, CY, -.30), (0, CY + .5, -.30))
tt = np.linspace(0, 1, NS)
n_st = 5                                                                     # planks a side
ss, lift, shade = [], [], []
for k in range(n_st):                                                        # each plank bulges and laps over the one below
    for q, l in ((.02, .000), (.12, .014), (.70, .013)):
        ss.append((k + q) / n_st); lift.append(l); shade.append((0, .6, 1.0)[(.02, .12, .70).index(q)])
ss, lift, shade = (np.array(x) for x in (ss, lift, shade))
s_ = np.concatenate([-ss[::-1], ss]); l_ = np.concatenate([lift[::-1], lift]); h_ = np.concatenate([shade[::-1], shade])
s_[0], s_[-1] = -1, 1
TT, SS = np.meshgrid(tt, s_, indexing='ij')
P = hull(TT, SS, np.tile(l_, (NS, 1)) * (.35 + .65 * np.minimum(1, hb(TT) / .2)))
OUT_ = np.stack([SS, 0 * SS, -.6 * np.ones_like(SS)], -1)
wood = ramp([(0, '#0b2020'), (.5, K0), (.8, K1), (1, K2)], np.tile(h_, NS))
g = fabric(P, .022, False, wood, K1, None, OUT_)
m.add(g.use('bone').surface('smooth'), 'boat')
for q in (1, -1):                                                            # rails: a round lip of old gold over a bone batten
    R = hull(tt, q * np.ones(NS)) + A(0, 0, .012)
    m.add(gold(rod(R[::3], .024, 8, 2)), 'boat')
    R2 = hull(tt, q * .93 * np.ones(NS), .020)
    c = sweep(R2, np.tile(A(q, 0, .1), (NS, 1)), .019, .010, 0, 8); c.paint(B1).use('bone')
    m.add(c, 'boat')
    for t in np.linspace(.17, .86, 12):                                       # coins nailed along the side: what the dead have paid
        o = hull(np.array(t), np.array(q * .80), .026)
        m.add(coin(.046, seg=11).aim(o, A(q, 0, -.12), UP), 'boat')
u = np.linspace(-1, 1, 21)
for t in (.13, .27, .41, .55, .69, .82):                                      # ribs of bone hold the hull from outside and curl in over the rail
    R = hull(np.full(21, t), u * .985, .030)
    top = [R[0] + A(.045, 0, .065), R[0] + A(-.004, 0, .055)]
    bot = [R[-1] + A(.004, 0, .055), R[-1] + A(-.045, 0, .065)]
    R = np.vstack([top, R, bot])
    w = np.concatenate([[.010, .020], .021 + .012 * (1 - np.abs(u)) ** 1.0, [.020, .010]])
    g = sweep(R, np.vstack([np.tile(A(-1, 0, 0), (2, 1)), np.stack([u, 0 * u, -.7 * (1 - np.abs(u)) - .05], 1), np.tile(A(1, 0, 0), (2, 1))]), w, w * .72, 0, 8)
    g.col[:, :3] = ramp([(0, B0), (.4, B1), (1, B2)], smoothstep(g.v[:, 2], -.62, .15))
    m.add(g.use('bone').surface('smooth'), 'boat')
kt = np.linspace(.02, .98, 30)
g = sweep(hull(kt, 0 * kt, .034), np.tile(A(0, 0, -1), (30, 1)), .026, .024, 0, 10); m.add(gold(g, -.65, .1), 'boat')
# the stern deck he stands on, a step below it, and two benches
b_ = np.linspace(0, 2 * pi, 40, endpoint=False)
dk = lambda k, z: np.stack([.335 * k * sin(b_), .05 - .47 * k * cos(b_), np.full(40, z)], 1)
g = rings([dk(.30, -.07), dk(.92, -.07), dk(1.0, -.045), dk(1.0, -.02), dk(.965, 0), dk(.6, .002), dk(.2, .002)], True)
g.col[:, :3] = ramp([(0, K1), (1, K2)], .5 + .5 * cos(g.v[:, 0] / .067 * pi)); m.add(g.use('bone').surface('smooth'), 'boat')
P = dk(1.012, -.022); m.add(cord(P, P - A(0, .05, 0), .015, 1, True, None, G1, 8), 'boat')
for t in (.50, .655, .80):
    y, w = Y0 + (Y1 - Y0) * t, float(hb(t)) * .66
    m.add(rod([(-w, y, -.355), (0, y, -.345), (w, y, -.355)], np.array([(.085, .022)] * 3), 14, 4).paint(K2).use('bone').surface('smooth'), 'boat')
nx, ny = 11, 34                                                              # the toll: old coins lie thick on the bottom
yy, xx = np.meshgrid(np.linspace(.30, .92, ny), np.linspace(-1, 1, nx), indexing='ij')
Q = hull(yy, xx * .55, -.02); Q[..., 2] = hk(yy) + .075 + .030 * cos(xx * 1.6) + .012 * sin(yy * 70 + xx * 5) * cos(xx * 9)
g = fabric(Q, .012, False, ramp([(0, G0), (1, G1)], (.5 + .5 * sin(yy * 90 + 7 * xx)).ravel()), G0, None, np.tile(UP, (ny, nx, 1)))
m.add(g.use('metal'), 'boat')
for i in range(18):
    t, x = .33 + .56 * ((i * .618) % 1), -1 + 2 * ((i * .381 + .13) % 1)
    o = hull(np.array(t), np.array(x * .5), -.02); o[2] = hk(t) + .098 + .026 * cos(x * 1.5)
    m.add(coin(.042, seg=8).aim(o, (.45 * sin(i * 2.4), .45 * cos(i * 1.7), 1), FRONT), 'boat')

# ---- the prow: a neck of vertebrae that carries the skull of a great wading bird
NK = np.array([(0, -1.70, -.02), (0, -1.90, .16), (0, -2.03, .44), (0, -2.02, .74), (0, -1.93, .98), (0, -1.90, 1.16)])
nk = spline(NK, 10); nn = len(nk)
m.add(rod(NK, [.075, .080, .066, .058, .056, .050], 16, 8).grad(K0, K2, 'z').use('bone').surface('smooth'), 'boat')
nd = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(nk, axis=0), axis=1))])
nat = lambda s: np.array([np.interp(s * nd[-1], nd, nk[:, k]) for k in range(3)])
NV = 11
for i in range(NV):
    s = .16 + .80 * i / (NV - 1)
    p, d = nat(s), unit(nat(min(s + .02, 1)) - nat(s - .02))
    r = (.092 - .030 * s) * (1.0 if i % 4 != 3 else 1.10)
    fr = unit(A(0, -1, 0) - d * (d @ A(0, -1, 0)))
    v = lathe([(.55 * r, -.036), (.95 * r, -.032), (1.0 * r, -.012), (.90 * r, .004), (1.02 * r, .020), (.95 * r, .034), (.55 * r, .036)], 16, 1, 180).aim(p, d, fr)
    if i % 4 == 3:
        m.add(gold(v), 'boat')
        continue
    v.col[:, :3] = ramp([(0, B1), (1, B2)], smoothstep((v.v - p) @ fr, -r, r)); m.add(v.use('bone').surface('smooth'), 'boat')
    bk = petal(p - fr * r * .7, unit(-fr + d * .55), d, .115, .055, -18, bud(7, .55, .8, .3, .1), .030, .1, 10)
    m.add(bk.paint(B1).use('bone').surface('smooth'), 'boat')
    for q in (1, -1):
        m.add(petal(p + A(q * r * .75, 0, 0), unit(A(q, 0, 0) - fr * .3 + d * .3), d, .070, .046, 0, bud(6, .4, .85, .3, .1), .026, 0, 8).paint(B1).use('bone').surface('smooth'), 'boat')

# ---- the skull
SK = A(0, -1.985, 1.235)
B_ = lambda x, y, z: SK + A(x, y, z)
par = [ball((.098, .135, .100), 26, 16).move(*B_(0, .015, .020)), ball((.072, .11, .062), 22, 12).move(*B_(0, -.085, -.012)),
       tube([B_(0, -.10, -.004), B_(0, -.22, .006), B_(0, -.35, -.045), B_(0, -.455, -.150), B_(0, -.490, -.245)], [(.056, .050), (.043, .038), (.030, .027), (.018, .017), (.007, .007)], 16, 7),
       ball((.045, .10, .030), 16, 10).move(*B_(0, -.02, -.080))]
for q in (1, -1):
    par += [rod([B_(q * .068, -.115, .020), B_(q * .098, -.035, .064), B_(q * .085, .070, .070)], [.018, .027, .016], 10, 5), rod([B_(q * .045, -.13, -.030), B_(q * .088, -.02, -.055), B_(q * .070, .085, -.030)], [.013, .018, .014], 10, 5)]
g = fuse([p.paint(B2).use('bone') for p in par], .0085, 5, 3400)
g.col[:, :3] = ramp([(0, B0), (.5, B1), (1, B2)], smoothstep(g.v[:, 2], SK[2] - .10, SK[2] + .09))
g.tint(G1, smoothstep(g.v[:, 1], SK[1] - .30, SK[1] - .345)); m.add(g.use('bone').surface('smooth'), 'boat')
lj = tube([B_(0, .02, -.095), B_(0, -.13, -.075), B_(0, -.27, -.078), B_(0, -.375, -.135), B_(0, -.42, -.205)], [(.050, .020), (.040, .017), (.028, .013), (.016, .010), (.004, .004)], 12, 6)
m.add(lj.paint(B1).use('bone').surface('smooth'), 'boat')
for q in (1, -1):
    o, d = B_(q * .083, -.028, .006), unit(A(q, -.55, .05))
    m.add(ball((.036, .036, .016), 20, 10).aim(o, d).paint('#08201f').use('bone').surface('smooth'), 'boat')          # deep sockets rimmed with gold, one cold spark in each
    m.add(gold(torus(.040, .0095, 28, 8).aim(o + d * .010, d)), 'boat')
    m.add(ball((.011, .011, .008), 12, 8).aim(o + d * .016, d).paint(COLD).use('glow:' + COLD), 'boat')
    m.add(ball((.005, .020, .008), 10, 6).move(*B_(q * .034, -.215, .018)).paint('#1a2320').use('bone'), 'boat')
P = np.array([B_(.0585 * sin(x) * .92, -.150, .003 + .052 * cos(x)) for x in b_]); m.add(cord(P, P - B_(0, -.15, 0), .010, 1, True, None, G1, 8), 'boat')
for i, (a, L) in enumerate(((0, .46), (.42, .40), (-.42, .40), (.85, .31), (-.85, .31))):          # a crest of gold plumes sweeps back over the neck
    g = petal(B_(sin(a) * .055, .055, .075 - .03 * abs(a)), unit(A(sin(a) * .55, .72, .70 - .32 * abs(a))), unit(A(sin(a) * .5, -.6, .8)), L, .105, 46, bud(12, .55, .35, .62, .06), .014, .22, 10, -20, .006)
    tone(g, [(0, G0), (.4, G1), (1, G2)], G0, B1, .10); m.add(g.use('metal'), 'boat')
m.add(gold(lathe([(0, .020), (.022, .018), (.030, .006), (.034, 0), (.030, -.006)], 20, 2, 180).aim(B_(0, -.085, .070), (0, -.55, 1), FRONT)), 'boat')

# ---- the stern: a carved fan of plumes round an hourglass, seen from behind
SP = [(0, .40, .05), (0, .60, .20), (0, .72, .44), (0, .70, .68), (0, .64, .84)]
m.add(rod(SP, [.070, .072, .060, .052, .045], 16, 8).grad(K0, K2, 'z').use('bone').surface('smooth'), 'boat')
for i in (.30, .52, .74):
    p = spline(SP, 20); j = int(i * (len(p) - 1)); m.add(gold(torus(.066, .017, 28, 8).aim(p[j], p[j + 1] - p[j - 1])), 'boat')
FC, FN = A(0, .665, .86), unit(A(0, 1, .10))
for lay_, (n, L, W, o_, cc) in enumerate(((9, .41, .145, 0, (K0, K1, K2)), (8, .315, .120, .5, (B0, B1, B2)), (7, .235, .100, 0, (G0, G1, G2)))):
    for i in range(n):
        a = (i - (n - 1) / 2) * (2.55 / 8)
        d = A(sin(a), 0, cos(a))
        g = petal(FC + d * .05 + FN * .020 * lay_, unit(d - FN * .02), FN, L * (1 - .10 * abs(a)), W, -8, bud(11, .25, .40, .70, .10), .022, .20, 10, 28, .008)
        tone(g, [(0, cc[0]), (.5, cc[1]), (1, cc[2])], cc[0], G1 if lay_ == 0 else None, .14); m.add(g.use('metal' if lay_ == 2 else 'bone').surface('smooth'), 'boat')
at = FC + FN * .055 + A(0, 0, .03)
m.add(gold(lathe([(0, -.02), (.118, -.02), (.128, .0), (.118, .024), (.100, .026), (.092, .014), (0, .012)], 36, 2, 180).aim(at, FN)), 'boat')
hz = [(0, .070), (.050, .068), (.058, .058), (.040, .030), (.008, 0), (.040, -.030), (.058, -.058), (.050, -.068), (0, -.070)]
m.add(lathe(hz, 22, 2, 180).scale(1, .42, 1).move(*(at + FN * .030)).paint(COLD).grad('#2f8f78', '#c9fff0', 'z').use('glow:' + COLD), 'boat')
for z in (.068, -.068):
    m.add(gold(rod([at + FN * .032 + A(-.052, 0, z), at + FN * .032 + A(.052, 0, z)], .012, 10, 1)), 'boat')
at = FC - FN * .035 + A(0, 0, .03)
m.add(gold(lathe([(0, -.02), (.118, -.02), (.128, .0), (.118, .024), (.100, .026), (.092, .014), (0, .012)], 36, 2, 180).aim(at, -FN)), 'boat')

# ================================================================ the ferryman
bone_hand = lambda c: np.where((c.hand > 0)[:, None], np.array(rgb('#1b3130')), np.array(rgb('#122625')))
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37, hi(-c.leg, (c.sh - .80) * 37)), .006, bone_hand, None, mat='skin', relax=1)      # what the coat hides is left out
# mask and hood
eyes_ = _hk.Human.eyes
_hk.Human.eyes = lambda *a, **k: None
MK = m.mask(cols=(G1, G2), eye=COLD, trim=G0, slant=.42, lower=137.8, upper=163, side=1.02, mat='metal', void='#060d0d', holes=1.05, keel=.075, muzzle=.018, jaw=.46, wide=.84)
for x0, z1, z0 in ((0, 146.6, 139.6), (1.25, 146.2, 140.4), (2.5, 145.6, 141.4)):                       # a stern closed mouth: engraved bars
    for q in ((1, -1) if x0 else (1,)):
        MK.seam(lambda c, x=q * x0: c.x - x, lambda c, a=z0, b=z1: lo(c.z - a, b - c.z, -c.y), .038, G0, .010, 'metal')
MK.seam(lambda c: c.z - 156.4 - .30 * c.ax, lambda c: lo(6.2 - c.ax, -c.y), .040, G0, .012, 'metal')
MK.seam(lambda c: c.ax - 1.15 - .05 * np.abs(c.z - 151), lambda c: lo(c.z - 147.4, 156 - c.z, -c.y), .038, G0, .007, 'metal')
hood_ = m.hood((K0, K2), eye=COLD, trim=G1, point=.62, open_=1.10, cowl=False, void='#050b0b', slant=.42, folds=8)
_hk.Human.eyes = eyes_
m.eyes(COLD, z=-.050, x=.165, w=.090, h=.034, slant=.44, lift=.085)

# ---- robe, coat, sleeves
m.shell(lambda c: lo(c.trunk + 3, c.z - 92, 139 - c.z), .040, lambda c: ramp([(0, J1), (1, K2)], (c.z - 95) / 38), None, mat='cloth', relax=6)
m.skirt(101, 4.98, .40, pleats=12, col=(K1, J2), inside=K1, trim=None, off=.06, deep=.060, nb=8, seg=60, prefix='ro', hem=lambda a: .97)
coat_ = lambda a: 1.02 * float(rags(np.array(a), 1.3, 7, .16)) + .05 * float(smoothstep(abs(a), 1.6, 3.0))
m.shell(lambda c: lo(c.trunk + 3, c.z - 99, 138 - c.z, hi(c.ax - 5.2 - .06 * (134 - c.z), c.y - 1.0)), .105, lambda c: ramp([(0, K0), (1, K1)], (c.z - 98) / 38), G1, mat='cloth', trim_r=.014, relax=9)
m.skirt(101, 5.05, 1.02, gap=1.60, pleats=9, col=(K0, K1), inside=J1, trim=K3, pattern=lambda a, q: .9 * float(q > .93), off=.16, deep=.075, nb=8, seg=76, line=False, prefix='co', hem=coat_)
over_ = lambda a: .74 * float(rags(np.array(a), 4.4, 8, .26)) + .06 * float(smoothstep(abs(a), 1.6, 3.0))
m.skirt(103, 5.0, 1.26, gap=1.85, pleats=8, col=(K1, K2), inside=J1, trim=J2, pattern=lambda a, q: .75 * float(.850 < q < .885), off=.24, deep=.080, nb=8, seg=70, line=False, prefix='ov', hem=over_)
m.shell(lambda c: lo((c.up - .02) * 29, (1.06 - c.up) * 29, c.arm + 1), .070, lambda c: ramp([(0, K1), (1, K0)], c.up), None, lift=lambda c: .10 * smoothstep(c.up, .1, .95))
m.shell(lambda c: lo((c.fo + .05) * 24, (.80 - c.fo) * 24, c.arm + 1), .130, lambda c: ramp([(0, K0), (1, K1)], c.fo), None, mat='cloth', lift=lambda c: .07 * smoothstep(c.fo, 0, .8))
m.shell(lambda c: lo((c.fo - .42) * 24, (1.02 - c.fo) * 24, c.arm), .045, lambda c: ramp([(0, B0), (1, B2)], (c.fo - .4) / .6), G1, mat='bone', trim_r=.016, lift=lambda c: .035 * smoothstep(c.fo, .6, 1.0))
SLV = {}
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    E, Wr = m.P['elbow'] * [q, 1, 1], m.P['wrist'] * [q, 1, 1]
    f0 = unit(Wr - E); d0 = unit(-UP - f0 * (-UP @ f0)); s0 = np.cross(f0, d0)
    c0 = E + (Wr - E) * .34
    ch = m.chain('slv' + n_[1], [c0, c0 + d0 * .95 * U, c0 + d0 * 1.95 * U], 'fore' + n_)
    SLV[q] = (f0, d0, s0, ch)
    m.soft.append(dict(bones=[ch[1]], w=.5, gain=.6, amp=2.0, phase=q, most=22))
    nq, na = 12, 30
    qs, aa = np.linspace(0, 1, nq), np.linspace(0, 2 * pi, na, endpoint=False)
    for k, (W_, L_, th, cc, ins, dx, sd) in enumerate(((1.20, 2.05, .125, (K1, K0, K2), J1, 0, 1.1), (1.02, 1.80, .085, (J1, K2, J2), K1, .22, 3.0))):
        AA, QQ = np.meshgrid(aa, qs)
        ln = L_ * rags(AA, sd + q, 5, .24)
        P = c0 + f0 * dx * U + (d0 * ((-.06 + QQ * ln) * U)[..., None]) + f0 * ((sin(AA) * W_ / 2 * (.80 + .20 * QQ)) * U)[..., None] + s0 * ((cos(AA) * th * (1.05 - .25 * QQ) + .020 * QQ * cos(AA * 6 + 4 * QQ)) * U)[..., None]
        out = f0 * sin(AA)[..., None] * .3 + s0 * cos(AA)[..., None]
        w1 = smoothstep(QQ, .30, .75); w0 = 1 - smoothstep(QQ, 0, .10)
        col = ramp([(0, cc[0]), (.55, cc[1]), (.93, cc[2]), (1, K3)], QQ.ravel())
        g = fabric(P, .016, True, col, ins, {'fore' + n_: w0, ch[0]: (1 - w0) * (1 - w1), ch[1]: (1 - w0) * w1}, out)
        m.add(g)

# ---- mantle: three torn layers over the shoulders
nz, ny_ = m.P['neck'][2], m.P['neck'][1]
MN = 96
am = np.linspace(0, 2 * pi, MN, endpoint=False)


def mantle(a, q, L, wide, deepb, z0, sd, tear, n):
    """A round of cloth from the neck over the shoulders: a 0 front .. pi back, q 0 neck .. 1 hem."""
    side, back = np.abs(sin(a)), (1 - cos(a)) / 2
    ln = L * rags(a, sd, n, tear) * (1 + .22 * back - .10 * (1 - back) * (1 - side))
    s = q * ln
    k = 1 - np.exp(-s / .62)
    r = np.stack([(.36 + (wide - .36) * k) * sin(a), -(.30 + (deepb - .30) * k) * cos(a)], -1)
    fold = 1 + .036 * smoothstep(q, .1, 1) * cos(n * 2 * a + sd + 1.2 * q)
    drop = np.where(s < .62, .30 * s ** 1.25, .30 * .62 ** 1.25 + (s - .62) * .96)
    return np.stack([r[..., 0] * fold * U, ny_ + .03 * U + r[..., 1] * fold * U, nz + (z0 - drop) * U], -1)


def mantle_w(P):
    x = np.abs(P[..., 0]); sw = smoothstep(x, .55 * U, 1.25 * U) * .55
    return {'chest': 1 - sw, 'upper.L': sw * (P[..., 0] > 0), 'upper.R': sw * (P[..., 0] <= 0)}


for L, wide, deepb, z0, sd, tear, n, cc, ins, edge in ((2.02, 1.44, 1.10, -.08, .4, .24, 6, (K0, K0, K1), K1, K3), (1.62, 1.60, 1.18, .0, 2.2, .24, 7, (K1, K2, K2), K0, J2), (1.10, 1.76, 1.28, .09, 5.1, .20, 8, (K0, K0, K1), K1, K3)):
    AA, QQ = np.meshgrid(am, np.linspace(0, 1, 10))
    P = mantle(AA, QQ, L, wide, deepb, z0, sd, tear, n)
    f = .5 + .5 * cos(n * 2 * AA + sd + 1.2 * QQ)
    col = ramp([(0, cc[0]), (.55, cc[1]), (1, cc[2])], (.12 + .50 * f * smoothstep(QQ, .1, .7) + .38 * QQ).ravel())
    k = smoothstep(QQ, .90, .985).ravel()[:, None]; col = col * (1 - k) + np.array(rgb(edge)) * k
    m.add(fabric(P, .018, True, col, ins, mantle_w(P), np.stack([sin(AA), -cos(AA), .5 + 0 * AA], -1)))

# ---- raven feathers fan out from under the mantle's top layer: the wide shoulders of a boss
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = np.array([q * .74 * U, ny_ + .02 * U, nz - .20 * U])
    for row_, (n, L, W, up, cc) in enumerate(((7, 1.50, .40, .02, (K0, K1, K3)), (6, 1.12, .36, .30, (K0, K1, K2)))):
        for i in range(n):
            b = (i - (n - 1) / 2) * (2.35 / n)                               # from the front round to the back
            d = unit(A(q * cos(b), sin(b) * .9, up + .10 * cos(b)))
            g = petal(o + d * .10 * U + UP * .06 * row_ * U, d, unit(UP + d * .2), L * U * (1 - .16 * abs(b)), W * U, 62, bud(11, .45, .55, .60, .08), .030 * U, .22, 8, 0, .02 * U)
            tone(g, [(0, cc[0]), (.6, cc[1]), (1, cc[2])], J1, J2 if row_ == 0 else K3, .10, K3, .10)
            g.w = ('map', {'chest': np.full(len(g.v), .5), 'upper' + n_: np.full(len(g.v), .5)}, 0)
            m.add(g.use('bone').surface('smooth'))

# ---- the wide collar: two rows of coins, keys below, a great seal on the back
def on_mantle(a, s, off):
    """Point and normal on the topmost layer, s heads down from the neck."""
    f = lambda a, s: mantle(np.array(a), np.array(s / 1.10), 1.10, 1.76, 1.28, .09, 5.1, 0.0, 8)
    p = f(a, s); d1, d2 = f(a + .02, s) - f(a - .02, s), f(a, s + .02) - f(a, s - .02)
    n = unit(np.cross(d1, d2)); n = n if n @ A(sin(a), -cos(a), .6) > 0 else -n
    return p + n * off, n, unit(d2)


def on_cloth(g, a, p):
    w = mantle_w(p); g.w = ('map', {b: np.full(len(g.v), float(v)) for b, v in w.items()}, 0)
    m.add(g)


a_ = np.linspace(0, 2 * pi, 80, endpoint=False)
P = np.array([on_mantle(x, .10, .030)[0] for x in a_]); c = cord(P, P - A(0, ny_, nz - .4), .040 * U, 1, True, None, G1, 10); c.w = ('map', {'chest': np.ones(len(c.v))}, 0); m.add(c)
for row_, (n, s, r) in enumerate(((22, .26, .125), (26, .52, .145))):
    for i in range(n):
        a = 2 * pi * (i + .5 * row_) / n
        p, nr, dn = on_mantle(a, s, .035 + .006 * (i % 2))
        on_cloth(coin(r * U, seg=12).aim(p, nr + dn * .15, -dn), a, p)
for a, L in ((-1.05, .62), (-.62, .50), (.62, .50), (1.05, .62), (2.0, .55), (-2.0, .55), (2.45, .66), (-2.45, .66)):
    p, nr, dn = on_mantle(a, .66, .060)
    e = unit(dn * .5 - UP); g = key(L * U)
    X = unit(np.cross(nr, e)); Yy = np.cross(-e, X)
    g.v = p + np.outer(g.v[:, 0], X) + np.outer(g.v[:, 1], Yy) + np.outer(g.v[:, 2], -e)
    if np.linalg.det(np.array([X, Yy, -e])) < 0:
        g.f = [q[::-1] for q in g.f]
    on_cloth(g, a, p)
p, nr, dn = on_mantle(pi, .80, .070)
nr = unit(nr * .6 + A(0, 1, 0)); up_ = unit(UP - nr * nr[2])
def seal(o, nr, up_, R, bone):
    m.add(gold(lathe([(0, -.03), (.94, -.03), (1.0, .02), (.97, .10), (.86, .13), (.78, .10), (.74, .05), (0, .04)], 44, 2, 180).scale(R).aim(o, nr, up_)), bone)
    for i in range(12):
        x = 2 * pi * i / 12; d = np.cross(up_, nr) * sin(x) + up_ * cos(x)
        m.add(ball(.045 * R, 10, 6).move(*(o + d * .86 * R + nr * .13 * R)).paint(G2).use('metal'), bone)
    X = np.cross(up_, nr)
    for q in (1, -1):                                                        # crossed oars over an eye of cold light
        t = np.linspace(-.60, .60, 9)
        R_ = o + np.outer(t * R * q * .72, X) + np.outer(t * R, up_) + nr * .085 * R
        w = np.where(t < -.28, .105, .032) * R
        m.add(gold(sweep(R_, nr, w, .030 * R, 0, 10)), bone)
    m.add(ball((.20 * R, .20 * R, .10 * R), 20, 10).aim(o + nr * .12 * R, nr, up_).grad('#2c927a', '#d6fff4', 'z').use('glow:' + COLD), bone)
    m.add(gold(torus(.22 * R, .045 * R, 28, 8).aim(o + nr * .12 * R, nr, up_)), bone)
seal(p, nr, up_, .50 * U, 'chest')
p, nr, dn = on_mantle(0, .98, .055)
nr = unit(nr * .5 + FRONT); up_ = unit(UP - nr * nr[2])
seal(p, nr, up_, .27 * U, 'chest')

for sag, n, r_ in ((.52, 13, .105), (1.05, 17, .115)):                       # two swags of coins across his back
    for i in range(n):
        x = -1 + 2 * (i + .5) / n; a = pi + 1.02 * x
        q = .60 + sag * (1 - x ** 2) + .10
        o = mantle(np.array(a), np.array(1.0), q + .35, 1.80, 1.34, .06, 5.1, 0.0, 8); d = A(sin(a), -cos(a), 0)
        on_cloth(coin(r_ * U, seg=10).aim(o + d * .012, d + UP * .10, UP), a, o)

# ---- belt, the ring of keys, strings of coins
f_ = m.belt(100.5, .26, .215, K1, G1, thick=.05)
def string(a, z, off, n, r, dang, nm):
    """Coins on a cord, hanging from the belt on two bones."""
    o = m.torso(np.array([a]), z, np.array([off * U]))[0]; d = A(sin(a), -cos(a), 0)
    L = n * r * 1.75
    ch = m.chain(nm, [o, o - UP * L / 2 + d * dang * .5, o - UP * L + d * dang], 'hips')
    m.soft.append(dict(bones=ch, w=.6, gain=.5, amp=2.5, phase=a, most=24))
    m.add(rod([o, o - UP * L * .5 + d * dang * .5, o - UP * L + d * dang], .012 * U * 1.2, 6, 3).paint(K0).use('cloth'), bones=ch)
    for i in range(n):
        q = (i + .5) / n
        m.add(coin(r * (1 - .02 * i), seg=12).aim(o - UP * L * q + d * (dang * q + .012 + .004 * (i % 2)), d + UP * .12, UP), ch[0 if q < .5 else 1])
string(.62, 97, .42, 7, .125 * U, .05, 'stA'); string(-.36, 98, .30, 5, .115 * U, .05, 'stB')
o = m.torso(np.array([-.80]), 97, np.array([.52 * U]))[0]; d = A(sin(-.80), -cos(-.80), 0)
ch = m.chain('kr', [o, o - UP * .75 * U + d * .05], 'hips'); m.soft.append(dict(bones=ch, w=.6, gain=.6, amp=3, phase=2, most=26))
m.add(gold(torus(.20 * U, .030 * U, 30, 8).aim(o - UP * .16 * U, d, UP)), ch[0])
for i, (x, L) in enumerate(((-.42, .74), (-.05, .95), (.34, .80))):
    g = key(L * U); X = unit(np.cross(d, -UP)); e = unit(-UP + X * x)
    X2 = np.cross(d, e); g.v = o - UP * .34 * U + X * x * .22 * U + d * (.012 + .010 * i) + np.outer(g.v[:, 0], X2) + np.outer(g.v[:, 1], d) + np.outer(g.v[:, 2], -e)
    if np.linalg.det(np.array([X2, d, -e])) < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(g, ch[0])

# ================================================================ the oar (it waits apart, so that it throws no shade while the colours are baked)
OO = A(-4.0, 0, 0)
O_ = lambda x, y, z: OO + A(x, y, z)
m.bone('oar', O_(0, 0, 0), O_(0, 0, .5))
ZB, ZT = -2.38, 1.36                                                         # blade tip and top of the shaft, from his grip
g = rod([O_(0, 0, z) for z in (-1.55, -.8, 0, .7, ZT)], [.030, .028, .026, .026, .024], 14, 5)
g.col[:, :3] = ramp([(0, K0), (1, K2)], .5 + .5 * sin(g.v[:, 2] * 9)); m.add(g.use('bone').surface('smooth'), 'oar')
h = np.linspace(0, 1, 74)
P = OO + np.stack([.030 * cos(h * 50), .030 * sin(h * 50), -.36 + .72 * h], 1); m.add(cord(P, P - OO * 1.0 - A(0, 0, 1) * P[:, 2:], .0100, 1, False, None, B1, 4, 'cloth'), 'oar')
for z in (-1.42, -.98, -.44, .44, .86, ZT - .03):
    m.add(gold(lathe([(.026, -.040), (.040, -.034), (.046, -.012), (.038, 0), (.046, .012), (.040, .034), (.026, .040)], 14, 1, 180).move(*O_(0, 0, z))), 'oar')
t = np.linspace(0, 1, 26); z = -1.42 + (ZB + 1.42) * t                        # the blade: a long leaf of dark wood, edged with bone, a gold spine
w = .030 + .150 * sin(pi * np.clip(t * .94 + .02, 0, 1)) ** .75 * (1 - .15 * t); w[-1] = .035
P = np.stack([0 * t, 0 * t, z], 1) + OO
g = sweep(P, unit(A(.62, -1, 0)), w, .024 - .010 * t, 0, 18); g.col[:, :3] = ramp([(0, K1), (.6, K1), (.72, K0), (.80, B1), (1, B2)], np.abs(g.u)); m.add(g.use('bone').surface('smooth'), 'oar')
BN = unit(A(.62, -1, 0)); BX = A(BN[1], -BN[0], 0)
for q in (1, -1):
    m.add(gold(sweep(P[:-2] + BN * q * .018, BN * q, .013 * (1 - .5 * t[:-2]), .012, 0, 6)), 'oar')
    for k in range(4):                                                       # carved lines like barbs of a feather
        for s in (1, -1):
            zz = -1.62 - .17 * k; L = .080
            c = np.array([OO + BX * s * (.014 + L * x) + BN * q * (.0245 - .004 * k - .010 * x ** 2) + UP * (zz + .10 * x ** 1.3) for x in np.linspace(0, 1, 5)])
            m.add(cord(c, BN * q, .0055, .7, False, None, G1, 4), 'oar')
HK = [(0, 0, ZT - .05), (0, 0, ZT + .16), (-.05, -.02, ZT + .36), (-.21, -.07, ZT + .47), (-.38, -.12, ZT + .40), (-.42, -.13, ZT + .26), (-.34, -.10, ZT + .20)]
m.add(rod([O_(*q) for q in HK], [.030, .029, .028, .026, .023, .019, .010], 16, 7).grad(B1, B2, 'z').use('bone').surface('smooth'), 'oar')
LH = A(-.395, -.125, ZT + .325)                                              # the lantern hangs here
for q in ((-.02, -.007, ZT + .27), (-.29, -.093, ZT + .460)):
    m.add(gold(torus(.031, .012, 20, 8).aim(O_(*q), (-.35, -.1, 1) if q[0] > -.1 else (-1, -.32, -.25))), 'oar')

# ---- the lantern: old gold, eight ribs, amber light
LO = A(-5.6, 0, 0)
L_ = lambda x, y, z: LO + A(x, y, z)
m.bone('lant', L_(0, 0, 0), L_(0, 0, -.3))
la = lambda g: m.add(g, 'lant')
for i in range(3):
    la(gold(torus(.021, .0065, 14, 6).rot(90, 0, 90 * i).move(*L_(0, 0, -.018 - .031 * i))))
la(gold(lathe([(0, -.105), (.018, -.108), (.030, -.122), (.040, -.135), (.105, -.180), (.142, -.205), (.146, -.216), (.132, -.224), (0, -.222)], 30, 3, 180).move(*LO)))
la(gold(lathe([(0, -.468), (.118, -.468), (.136, -.480), (.130, -.498), (.090, -.520), (.040, -.545), (.022, -.575), (.012, -.600), (0, -.606)], 30, 3, 180).move(*LO)))
for i in range(8):
    x = 2 * pi * (i + .5) / 8; d = A(cos(x), sin(x), 0)
    la(rod([LO + d * .118 - UP * .212, LO + d * .146 - UP * .30, LO + d * .144 - UP * .39, LO + d * .118 - UP * .474], .0088, 8, 4).paint(G1).use('metal'))
la(lathe([(0, -.224), (.060, -.226), (.108, -.262), (.124, -.345), (.106, -.430), (.060, -.468), (0, -.470)], 28, 4, 180).move(*LO).paint('#ff9b2e').grad('#ff7a18', '#ffc661', 'z').use('glow:#ff9a30'))
la(tube([L_(0, 0, -.24), L_(0, 0, -.20)], .02, 8, 1).paint(G0).use('metal'))
# the coin that is always asked for
m.bone('toll', (-5.0, 0, 0), (-5.0, 0, .2)); m.add(coin(.075, seg=28, fine=True).rot(90).move(-5.0, 0, 0), 'toll')


# ================================================================ passengers and water (thin sheets of light)
def loose(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


SOUL = []
for i, (t, x, sc) in enumerate(((.49, .03, 1.12), (.65, -.05, 1.04), (.785, .02, .84))):
    o = A(x, Y0 + (Y1 - Y0) * t + .02, -.36 + .09 * (i == 2))
    n = loose(f'fx_soul{i}', o); SOUL.append((n, o))
    def veil(a, q, k=1.0):
        """A sitting figure bent forward under one long cloth: crown, bowed neck, shoulders, knees, hem."""
        q = np.asarray(q, float)
        x_ = [0, .012, .03, .06, .11, .18, .26, .36, .50, .70, .86, 1]
        cy = np.interp(q, x_, [-.150, -.153, -.156, -.156, -.145, -.105, -.045, -.020, -.045, -.150, -.170, -.150])
        cz = np.interp(q, x_, [.590, .586, .576, .550, .502, .452, .415, .350, .240, .150, .040, -.075])
        rx = np.interp(q, x_, [0, .042, .066, .088, .102, .120, .205, .238, .222, .205, .222, .238])
        ry = np.interp(q, x_, [0, .042, .068, .094, .116, .118, .125, .140, .165, .200, .215, .220])
        f = 1 + .085 * smoothstep(q, .25, .8) * cos(7 * a + i + 2 * q)
        r_ = np.stack([rx * k * f * sin(a), cy - ry * k * f * cos(a), cz + .03 * rx * cos(a) * 0 + .05 * smoothstep(q, .8, 1) * cos(5 * a + i)], -1)
        return o + r_ * sc
    t_ = np.linspace(-pi, pi, 26); rim = veil(np.sin(t_) * .70, .096 - .066 * np.cos(t_), 1.03)                 # the edge of the veil round the hidden face
    g = cord(rim, rim - (o + A(0, -.15, .52) * sc), .0065, 1, True, None, '#f4fff8', 5); g.col[:, 3] = .85; m.add(g.use('fx'), n)
    for lay_, k in ((0, .90), (1, 1.0)):
        a, q = np.linspace(0, 2 * pi, 32, endpoint=False), np.array([.0005, .012, .03, .06, .11, .18, .26, .36, .50, .70, .86, 1])
        Q, AA = np.meshgrid(q, a, indexing='ij'); Pp = veil(AA, Q, k)
        F = [(r * 32 + c, r * 32 + (c + 1) % 32, (r + 1) * 32 + (c + 1) % 32, (r + 1) * 32 + c) for r in range(11) for c in range(32)]
        F.sort(key=lambda f: -cos(a[f[0] % 32]))                             # nearest to the prow last
        fo = .5 + .5 * cos(7 * AA + i + 2 * Q)
        co = ramp([(0, '#1b4f49'), (.45, '#5a9c8c'), (1, '#eef8ee')], (.10 + .62 * fo ** 1.5 * smoothstep(Q, .2, .5) + .75 * smoothstep(Q, .22, .0) + .25 * smoothstep(np.abs(Q - .36), .10, 0)).ravel())
        face_ = smoothstep(cos(AA), .62, .76) * smoothstep(Q, .025, .05) * smoothstep(Q, .175, .14)      # under the veil's edge there is only shadow
        co = co * (1 - .92 * face_.ravel()[:, None]) + np.array(rgb('#06201f')) * .92 * face_.ravel()[:, None]
        al = np.maximum(.85 * face_, 0) + (1 - face_) * ((.16 if lay_ else .42) + .34 * fo ** 2) * smoothstep(Q, 1.0, .66)
        m.add(Geo(Pp.reshape(-1, 3), F, np.concatenate([co, al.reshape(-1, 1)], 1), mat='fx', sharp=180), n)

ZW = 0.0


def pool(rx, ry, w, c0, c1, a0, a1, h, seg=96, wob=.02, ph=0.0):
    """A flat boat-shaped ring of water, alpha from its outer to its inner edge."""
    b = np.linspace(0, 2 * pi, seg, endpoint=False)
    V, C, F = [], [], []
    for q in range(4):
        k = 1 - w * q / 3
        r = k * (1 + wob * sin(9 * b + ph) + wob * .6 * cos(14 * b - ph))
        V.append(np.stack([rx * r * sin(b), CY - ry * r * cos(b), np.full(seg, h)], 1))
        C.append(np.column_stack([np.tile(mix(c0, c1, q / 3), (seg, 1)), np.full(seg, a0 + (a1 - a0) * q / 3)]))
    for q in range(3):
        F += [(q * seg + i, q * seg + (i + 1) % seg, (q + 1) * seg + (i + 1) % seg, (q + 1) * seg + i) for i in range(seg)]
    return Geo(np.vstack(V), F, np.vstack(C), mat='fx', sharp=180)


loose('fx_pool', (0, CY, ZW)); loose('fx_rip0', (0, CY, ZW)); loose('fx_rip1', (0, CY, ZW)); loose('fx_rip2', (0, CY, ZW))
m.add(pool(.84, 1.52, .98, '#17524c', '#0a2c2c', .0, .78, .012, wob=.015), 'fx_pool')
m.add(pool(.56, 1.36, .20, '#9bffe0', '#2fae93', .80, 0, .022, wob=.02, ph=1), 'fx_rip0')
m.add(pool(.72, 1.46, .11, '#d8fff3', '#4fe0b0', .75, 0, .026, wob=.02, ph=2.4), 'fx_rip1')
m.add(pool(.86, 1.54, .07, '#8ff5d6', '#4fe0b0', .50, 0, .030, wob=.02, ph=4.1), 'fx_rip2')

def slim(g, keep):
    w = g.w
    if w[0] == 'map':
        side = sum((np.asarray(x) * (1 if b.endswith('.L') else -1) for b, x in w[1].items() if b[-2:] in ('.L', '.R')), np.zeros(len(g.v)))
        g.p0 = g.v + np.outer(side, [2.0, 0, 0]); old = g.p0.copy()
    g.decimate(int(sum(len(f) - 2 for f in g.f) * keep))
    if w[0] == 'map':
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        ix, iw = [], []
        for v in g.p0:
            n = kd.find_n(v, 4)
            ix.append([x[1] for x in n]); iw.append([1 / (x[2] ** 2 + 1e-8) for x in n])
        ix, iw = np.array(ix), np.array(iw); iw /= iw.sum(1, keepdims=True)
        g.w = ('map', {b: (np.asarray(x)[ix] * iw).sum(1) for b, x in w[1].items()}, 0)
        g.p0 = g.v.copy()


_dress = m._dress


def dress():
    if not m._wear:
        return _dress()
    k0 = len(m.parts)
    _dress()
    for f in m._forms:
        f._dress()
    for i, g in enumerate(m.parts):
        n, b0 = sum(len(f) - 2 for f in g.f), next(iter(g.w[1]))
        if g.fx or n < 130 or g.mat.startswith('glow') or 'ro0' in g.w[1]:            # the robe's two thin skins must not cross
            continue
        new = i >= k0
        keep = (.18 if g.mat == 'skin' else .28 if g.mat == 'metal' else .42) if new and n > 500 else {'metal': .47, 'bone': .55, 'cloth': .45 if b0 == 'head' else .80 if b0 == 'chest' else .70}.get(g.mat, 1)
        if b0 in ('oar', 'toll') or (g.mat == 'metal' and n < 400 and b0 not in ('boat', 'chest')):
            keep = max(keep, .8)
        slim(g, keep)


m._dress = dress


# ---- the wave: see-through sheets that curl over; it lifts the boat and then runs on alone
WAVE = []
WPS = ([(1.75, .0), (1.20, .22), (.70, .66), (.28, 1.18), (-.06, 1.52), (-.36, 1.60), (-.60, 1.46), (-.70, 1.24)],            # the long back of the wave, up to the lip
       [(-.55, 1.42), (-.28, 1.46), (-.02, 1.26), (.10, .92), (.04, .54), (-.22, .24), (-.62, .07), (-1.10, .0)],             # its hollow front, a wall of standing threads
       [(1.35, .0), (.95, .30), (.62, .70), (.36, 1.02), (.12, 1.16), (-.06, 1.10), (-.14, .98)])                             # a smaller one that follows
for j, (wd, dy, c, al) in enumerate(((2.10, 0, ('#0f4a45', '#2a8f7c', '#dffff5'), .80), (2.00, 0, ('#0c3a38', '#238270', '#c4fbe9'), .92), (1.80, .95, ('#17655c', '#4cc9aa', '#f2fffb'), .60))):
    n = loose(f'fx_wave{j}', (0, 0, 0)); WAVE.append(n)
    pr = spline(np.array(WPS[j]), 3); ns, nx = len(pr), 31
    x = np.linspace(-1, 1, nx); s = np.linspace(0, 1, ns)
    X, Q = np.meshgrid(x, s)
    h = (1 - .50 * np.abs(X) ** 3) * (1 + .045 * sin(6 * X + 2 * (j == 2)))
    y = pr[:, 0][:, None] + .09 * sin(3.1 * X) + .42 * X ** 2 + dy
    z = pr[:, 1][:, None] * h * 1.32
    V = np.stack([X * wd, y, z + .01], -1).reshape(-1, 3)
    st = .5 + .5 * sin(30 * X + 3 * Q + 1.4 * sin(5 * X + j) + 2 * j)          # threads of light run up the water
    up_ = 1 - Q if j == 1 else Q
    co = ramp([(0, c[0]), (.55, c[1]), (1, c[2])], np.clip(.04 + .50 * up_ ** 1.6 + .50 * st ** 4 * (.35 + .65 * up_), 0, 1).ravel())
    e = smoothstep(1 - np.abs(X), 0, .20) * smoothstep(up_, -.01, .05)
    A_ = (al * (.58 + .27 * up_ + .30 * st ** 3) * e).ravel()
    F = [(i * nx + k, i * nx + k + 1, (i + 1) * nx + k + 1, (i + 1) * nx + k) for i in range(ns - 1) for k in range(nx - 1)]
    m.add(Geo(V, F, np.column_stack([co, np.clip(A_, 0, .95)]), mat='fx', sharp=180), n)
    if j != 1:
        cr = V.reshape(ns, nx, 3)[-1]                                         # the lip of the wave, a bright rolled edge
        g = rod(cr[2:-2:2], .024, 6, 2); g.col = np.column_stack([np.tile(rgb('#eafff8'), (len(g.v), 1)), .95 * smoothstep(wd * .86 - np.abs(g.v[:, 0]), 0, .8)]); m.add(g.use('fx'), n)
END = A(0, -6.0, 0)
for j, (R0, R1, H_, al) in enumerate(((.55, 1.35, 1.75, .85), (.40, .85, 2.35, .75))):                 # where it breaks: two crowns of thin water
    n = loose(f'fx_crown{j}', END)
    b, q = np.meshgrid(np.linspace(0, 2 * pi, 60, endpoint=False), np.linspace(0, 1, 7)); k_ = 7 + 2 * j
    tg = .62 + .38 * (.5 + .5 * cos(k_ * b)) ** .8
    rr = R0 + (R1 - R0) * q ** 1.7; hh = H_ * tg * (1 - (1 - q) ** 1.8)
    V = END + np.stack([rr * sin(b), -rr * cos(b), hh], -1).reshape(-1, 3)
    co = ramp([(0, '#1f7f70'), (.6, '#7be8cb'), (1, '#f4fffb')], (.75 * q + .25 * (.5 + .5 * cos(k_ * b))).ravel())
    F = [(i * 60 + c, i * 60 + (c + 1) % 60, (i + 1) * 60 + (c + 1) % 60, (i + 1) * 60 + c) for i in range(6) for c in range(60)]
    m.add(Geo(V, F, np.column_stack([co, (al * (1 - .55 * q) * smoothstep(q, 0, .1)).ravel()]), mat='fx', sharp=180), n)
for j, (R, w, c0, c1, al) in enumerate(((1.9, .34, '#eafff8', '#3fbf9f', .95), (1.35, .16, '#ffd89a', '#ff9a30', .9))):
    loose(f'fx_ring{j}', END); m.add(disc_ring(R, w, 72, c0, c1, al, 0).move(*(END + UP * (.03 + .02 * j))), f'fx_ring{j}')
COINS = []
for i in range(9):                                                            # and every coin of the toll jumps
    n = loose(f'fx_coin{i}', END + UP * .5); COINS.append(n)
    g = coin(.085, seg=9); g.move(*(END + UP * .5)); m.add(g.use('fx'), n)
loose('fx_arc', (0, 0, 0))                                                    # the way of the lantern: a warm crescent
for R, w, c, al in ((2.0, .62, ('#ffe2ad', '#ffab3d', '#b8480c'), .85), (2.03, .10, ('#fff6e2', '#ffe2ad', '#ffab3d'), 1.0)):
    g = crescent(R, -62, 66, w, c, 40, al)
    g.v = np.stack([.45 * g.v[:, 0] + .02 * (w < .2), -g.v[:, 1], g.v[:, 0]], 1); m.add(g.use('fx'), 'fx_arc')

# ---- the river of light and the hands that hold the blow
RY = -2.05
loose('fx_river', (0, RY, 0)); RIV = ['fx_river']
x = np.linspace(-1, 1, 41)
for j, (W_, H_, c, al) in enumerate(((2.15, .0, ('#0f4a45', '#2fa389', '#c9fff0'), .85), (2.05, .62, ('#17655c', '#5fd9ba', '#eafff8'), .70), (1.95, .42, ('#1f7f70', '#8ff5d6', '#ffffff'), .60))):
    n = 'fx_river' if not j else loose(f'fx_river{j}', (0, RY, 0))
    if j:
        RIV.append(n)
    q = np.linspace(0, 1, 6 if j else 7); X, Q = np.meshgrid(x, q)
    s_y = .10 * sin(3.2 * X + .6)
    if j:                                                                     # low standing sheets, like the edge of running water
        top = H_ * (1 + .22 * sin(7 * X + 2 * j) + .10 * sin(13 * X)) * (1 - X ** 6)
        V = np.stack([X * W_, RY + s_y + .16 * (1.5 - j) * 2 + .10 * Q ** 2 * (-1), Q * top + .02], -1)
        a_ = al * (.30 + .70 * smoothstep(Q, .55, 1.0)) * smoothstep(1 - np.abs(X), 0, .25)
        t_ = .25 + .75 * smoothstep(Q, .4, 1)
    else:
        V = np.stack([X * W_, RY + s_y + (Q - .5) * .95 * (1 - .5 * X ** 4), .03 + 0 * Q], -1)
        ln_ = .5 + .5 * sin(26 * Q + 3 * sin(4 * X))
        a_ = al * sin(pi * np.clip(Q, .001, .999)) ** .6 * smoothstep(1 - np.abs(X), 0, .25)
        t_ = .15 + .75 * ln_ ** 2
    F = [(i * 41 + k, i * 41 + k + 1, (i + 1) * 41 + k + 1, (i + 1) * 41 + k) for i in range(len(q) - 1) for k in range(40)]
    m.add(Geo(V.reshape(-1, 3), F, np.column_stack([ramp([(0, c[0]), (.5, c[1]), (1, c[2])], np.clip(t_, 0, 1).ravel()), np.clip(a_, 0, .95).ravel()]), mat='fx', sharp=180), n)
fld = np.where((m.C.x > 0) & (m.C.fo > .42) & (m.C.arm > 0), 1, 0)
keep = m.F[(fld[m.F] > 0).all(1)]
ids = np.unique(keep); re_ = np.full(len(m.V), -1); re_[ids] = np.arange(len(ids))
d = unit(m.P['palm'] - m.P['wrist']); pn = unit(m.grip[1][2] - d * (m.grip[1][2] @ d)); ax = np.cross(-pn, d)
HV = (V_OPEN[ids] - m.P['wrist']) @ np.array([ax, -pn, d]).T                  # fingers up, palm to the rival
hand0 = Geo(HV / U, [tuple(f) for f in re_[keep]], sharp=180); hand0.decimate(470)
if np.linalg.det(np.array([ax, -pn, d])) < 0:
    hand0.f = [f[::-1] for f in hand0.f]
HANDS = []
for i, (x_, k_, lean, dy) in enumerate(((-1.35, 1.05, 16, .10), (-.80, 1.35, 7, -.05), (-.25, 1.60, 2, .06), (.32, 1.62, -3, -.06), (.86, 1.32, -9, .07), (1.38, 1.02, -18, -.04))):
    g = hand0.copy()
    if i < 3:
        g.scale(-1, 1, 1)
    g.scale(k_ * .62).rot(0, lean, 0)
    z = g.v[:, 2].copy(); lo0 = z.min()
    N = g.normals()
    li = np.clip(.45 + .35 * N[:, 2] - .30 * N[:, 1] + .15 * N[:, 0], 0, 1)
    fr = 1 - np.abs(N[:, 1])
    g.col = np.column_stack([ramp([(0, '#07302e'), (.45, '#2f8f7b'), (.75, '#86dcc4'), (1, '#f4fffb')], np.clip(1.15 * li - .22 + .42 * fr ** 2, 0, 1)), (.30 + .62 * smoothstep(z, lo0 + .1, .35 * k_)) * smoothstep(z, lo0, lo0 + .22)])
    o = A(x_, RY + dy, 0); g.move(*(o - UP * lo0)); n = loose(f'fx_hand{i}', o); HANDS.append(n); m.add(g.use('fx'), n)

# ---- the dark he comes out of
GC = A(0, 1.05, 1.75)
loose('fx_gate', GC)
b = np.linspace(0, 2 * pi, 64, endpoint=False)
for j, (R, c0, c1, a0, a1, y) in enumerate(((2.05, '#041012', '#020809', .0, .96, .02), (1.62, '#0a2a2a', '#041012', .0, .90, -.05))):
    V, C = [GC + A(0, y, 0)], [[*rgb(c1), a1]]
    for k in (.35, .62, .80, .92, 1.0):
        w = 1 + .05 * k * sin(5 * b + 2 * j) + .035 * k * cos(9 * b)
        V += list(GC + A(0, y, 0) + np.stack([R * .86 * k * w * sin(b), 0 * b, R * k * w * cos(b)], 1)); al = a1 + (a0 - a1) * smoothstep(k, .60, 1.0)
        C += [[*mix(c1, c0, k), al]] * 64
    F = [(0, 1 + i, 1 + (i + 1) % 64) for i in range(64)] + [(1 + 64 * r_ + i, 1 + 64 * (r_ + 1) + i, 1 + 64 * (r_ + 1) + (i + 1) % 64, 1 + 64 * r_ + (i + 1) % 64) for r_ in range(4) for i in range(64)]
    m.add(Geo(np.array(V), F, np.array(C), mat='fx', sharp=180), 'fx_gate')
loose('fx_rim', GC); g = pool(1, 1, .05, '#c9fff0', '#4fe0b0', .70, 0, 0, wob=.012); g.v = GC + np.stack([g.v[:, 0] * 1.70, 0 * g.v[:, 0] - .08, (g.v[:, 1] - CY) * -1.95], 1); m.add(g, 'fx_rim')

# ================================================================ posture: boat, man, oar, lantern, passengers and water by a few numbers a frame
YAW, ZD = 24, .76                                                            # the boat points a little to his left; height of his deck over the zone
FACE = -17                                                                   # he himself looks at the rival
VS = dict(off=(0, 0, 0), rot=(0, 0, 0), long=1.0, face=0.0, soul=1.0, pool=1.0, rip=1.0, toll=1.0, tup=0.0, free=0.0, lpos=(0, 0, 2), lsc=1.0, man=1.0, hull=1.0)
RG = m.grip[-1]
m.soft.append(dict(bones=['lant'], w=.34, z=.22, gain=.9, amp=2.2, most=34))


def ferry(tr, L):
    tab = {}
    for k, b in VS.items():
        v = np.size(b) > 1
        ks = dict(tr.get(k, {})); ks.setdefault(0, b); ks.setdefault(L, b)
        x = sorted(ks)
        tab[k] = np.stack([pchip(x, [ks[i][c] for i in x], np.arange(L + 1)) for c in range(3)], 1) if v else pchip(x, [ks[i] for i in x], np.arange(L + 1))

    def live(a, f):
        p = {k: (v[f] if v.ndim > 1 else float(v[f])) for k, v in tab.items()}
        w = 2 * pi * f / L
        off, r = p['off'], p['rot']
        R = quat((0, 0, YAW + r[2])) @ quat((r[0] + 1.1 * sin(w), r[1] + 1.5 * sin(w + .6) - 1.5 * sin(.6), 0))
        C = Vector((off[0], off[1], ZD + off[2] + .022 * sin(w)))
        c0 = Vector((0, CY, 0))
        to = lambda x: C + R @ (Vector(x) - c0)
        a.put('boat', to(m.bones['boat'][0]), R, (p['hull'], p['hull'] * p['long'], p['hull']))
        a.put('root', to((0, .10 * (p['long'] - 1), 0)), R @ quat((0, 0, FACE + p['face'])), max(p['man'], .001))
        HR_ = a.d('hand.R')
        ax1 = (HR_.to_3x3() @ Vector(RG[1])).normalized(); pn1 = (HR_.to_3x3() @ Vector(RG[2])).normalized()
        X1 = pn1.cross(ax1).normalized()
        a.put('oar', HR_ @ Vector(RG[0]), Matrix((X1, ax1.cross(X1), ax1)).transposed().to_quaternion(), max(p['man'], .001))
        a.put('lant', (a.at('oar', OO + LH)).lerp(Vector(p['lpos']), p['free']), quat((0, 0, 20)), max(p['lsc'], .001))
        HL = a.d('hand.L')
        a.put('toll', HL @ Vector(m.grip[1][0]) + Vector((0, 0, .13 + p['tup'] + .014 * sin(2 * w))), quat((0, 0, 360 * f / L * (2 if L > 70 else 1))), max(p['toll'] * p['man'], .001))
        for q, n_ in ((1, '.L'), (-1, '.R')):                                # the wide sleeves hang from the arm
            f0, d0, s0, ch = SLV[q]
            f1 = (a.d('fore' + n_).to_3x3() @ Vector(f0)).normalized()
            dn = Vector((0, 0, -1)); d1 = dn - f1 * dn.dot(f1)
            d1 = d1.normalized() if d1.length > .05 else (a.d('fore' + n_).to_3x3() @ Vector(d0)).normalized()
            a.turn(ch[0], (Matrix((f1, d1, f1.cross(d1))).transposed() @ Matrix((Vector(f0), Vector(d0), Vector(f0).cross(Vector(d0))))).to_quaternion())
        for i, (n, o) in enumerate(SOUL):
            a.put(n, to(o * A(1, p['long'], 1) + A(0, -CY * (1 - p['long']) * 0, 0)), R @ quat((3 * sin(w + i), 2 * sin(w + 2 * i) , 0)), max(p['soul'], 1e-6))
        for n, k, ph in (('fx_pool', p['pool'], 0), ('fx_rip0', p['rip'], 0), ('fx_rip1', p['rip'], 2.1), ('fx_rip2', p['rip'], 4.2)):
            s = k * (1 + .035 * (sin(w + ph) - sin(ph)) * (n != 'fx_pool'))
            a.put(n, (off[0], off[1], 0), quat((0, 0, YAW + r[2])), (max(s, 1e-6), max(s * p['long'], 1e-6), max(s, 1e-6)) if False else max(s, 1e-6))
    return live


def crew(p, oar, along, left, lal, lpalm, rpalm=(1, .35, 0), rpole=(-.9, .4, -.6), lpole=(.9, .5, -.7)):
    """Oar hand at `oar` with the shaft along `along`; the left hand at `left`."""
    p['root'] = dict(rot=(0, 0, 0), loc=(0, 0, 0), scale=1)
    m.hold(p, -1, oar, along, rpalm, rpole)
    m.hold(p, 1, left, lal, lpalm, lpole)
    return p


OARD = tuple(unit(A(.085, -.10, 1)))
def ready(b=0.0):
    """Tall and still, the oar upright at his right, the open left hand held out for the coin."""
    p = m.stand(-1, 6, .62, 2, .4)
    p['chest'] = (p['chest'][0] + 2 - 1.4 * b, *p['chest'][1:]); p['neck'] = (10, 0, 0); p['head'] = (4 + .8 * b, 0, 2)
    return crew(p, A(-.56, -.24, 1.60 + .008 * b), OARD, A(.40, -.60, 1.50 + .012 * b), (.95, .25, .10), (0, -.12, 1))


READY = ready()
m.stance(dict(READY, boat=dict(loc=(0, 0, ZD), rot=(0, 0, YAW))))
m.pose0 = READY
m.play('idle', 90, {0: READY, 45: ready(1.0)}, m.blink({}, 34, 70), ferry({}, 90), loop=True, step=3)

def act(lead, deep, turn, lean, oar, along, left, lal, lpalm, **kw):
    """He keeps his feet on the small stern deck; the body does the work."""
    p = m.fight(lead, deep, .46, turn, lean)
    p['neck'] = (6, 0, p['neck'][2]); p['head'] = (2 - lean * .5, 0, p['head'][2])
    return crew(p, A(*oar), along, A(*left), lal, lpalm, **kw)


ATT, HIT = 76, 44
CALL = act(1, .04, 10, 2, (-.58, -.20, 1.66), (.08, -.02, 1), (.52, -.62, 1.25), (.9, .2, .1), (0, -.12, 1))
LIFT = act(1, .12, -14, -7, (-.50, .02, 2.02), (-.05, .42, .90), (.58, -.42, 2.22), (.9, .1, .3), (0, -.3, 1), rpole=(-1, .2, -.2), lpole=(1, .3, -.4))
POISE = act(1, .16, -24, -10, (-.42, .10, 2.10), (-.05, .70, .72), (.50, -.66, 2.02), (.9, 0, .2), (0, -.6, .8), rpole=(-1, .1, 0), lpole=(1, .3, -.4))
BLOW = act(1, .34, 26, 20, (-.16, -.98, 1.36), (.06, -.985, -.10), (.56, .10, 1.42), (.6, -.7, 0), (.3, .1, -1), rpole=(-.9, .2, -.5), lpole=(.9, .5, .2))
HOLD = act(1, .30, 22, 16, (-.18, -.92, 1.34), (.06, -.97, -.20), (.56, .06, 1.38), (.6, -.7, 0), (.3, .1, -1), rpole=(-.9, .2, -.5), lpole=(.9, .5, .2))
K = {}
for f_, v in ((0, 1), (20, 1.1), (HIT - 4, 1.7), (HIT + 10, 1.4), (ATT, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
for j, n in enumerate(WAVE):
    d = 2 * j
    show(K, n, (8 + d, (.55, .5, .06), (0, 1.1, 0)), (22 + d, (.95, .95, .80), (0, .75, 0)), (34 + d, (1, 1, 1), (0, -.55, 0)), (HIT - 4 + d // 2, (1, 1, 1.05), (0, -2.7, 0)), (HIT + 1 + d // 2, (.95, 1.05, 1.0), (0, -5.0, 0)), (HIT + 6 + d // 2, (1.0, 1.0, .35), (0, -6.0, 0)), (HIT + 10 + d // 2, (1.05, 1.1, .02), (0, -6.4, 0)))
for j in range(2):
    show(K, f'fx_crown{j}', (HIT - 1 + 2 * j, (.45, .45, .12)), (HIT + 4 + j, (1, 1, 1)), (HIT + 9 + j, (1.25, 1.25, .85)), (HIT + 15 + j, (1.4, 1.4, .03)))
    show(K, f'fx_ring{j}', (HIT, .2), (HIT + 6 + 3 * j, 1.0), (HIT + 15 + 2 * j, 1.35), (HIT + 18 + 2 * j, 0))
for i, n in enumerate(COINS):
    b_, r_ = 2 * pi * i / 9 + .3, 1.0 + .35 * (i % 3)
    P_ = lambda k, h: (r_ * k * cos(b_), r_ * k * sin(b_), h)
    show(K, n, (HIT + 1, .6, P_(.1, 0), (0, 0, 0)), (HIT + 7, 1.2, P_(.65, 1.25 + .3 * (i % 2)), (140, 40 * i, 0)), (HIT + 14, 1.1, P_(1.1, .75), (280, 40 * i, 30)), (HIT + 21, .9, P_(1.4, -.42), (360, 0, 60)), (HIT + 24, 0, P_(1.4, -.42), (360, 0, 60)))
AP = (-.42, -1.75, 2.10)
show(K, 'fx_arc', (HIT - 3, .55, AP, (-40, 0, 0)), (HIT, 1.0, AP, (0, 0, 0)), (HIT + 4, 1.04, AP, (8, 0, 0)), (HIT + 8, 0, AP, (12, 0, 0)))
m.play('attack', ATT, {14: CALL, 27: LIFT, 38: POISE, HIT: BLOW, 55: HOLD}, K,
       ferry(dict(off={14: (0, .15, -.02), 27: (0, .05, .30), 38: (0, -1.35, .62), HIT: (0, -2.25, .40), 55: (0, -2.30, .02), 72: (0, -.05, 0)},
                  rot={14: (0, 0, 0), 27: (-9, 0, -4), 38: (3, 0, -14), HIT: (13, 0, -18), 55: (2, 0, -16)}, long={30: 1, HIT: 1.14, 55: 1.10, 70: 1},
                  toll={9: 1, 14: 0, 64: 0, 72: 1}, rip={27: 1.05, HIT: 1.25, 60: 1}), ATT), hit=HIT)

DEF, GA, GB = 64, 14, 45
WALL = lambda y=0.0, b=0.0: act(-1, .10 + b, 0, 3 - 8 * b, (-.10, -.66 + y, 1.62), (.02, -.04, 1), (.56, -.60 + y, 2.04), (-1, 0, .12), (0, -1, .1), rpalm=(.9, .5, 0), rpole=(-1, .2, -.4), lpole=(1, .3, -.5))
K = m.blink({}, 57)
show(K, RIV[0], (4, (.05, .6, 1)), (12, (1, 1, 1)), (28, (1, 1, 1)), (31, (1.06, 1.2, 1)), (GB, (1, 1, 1)), (GB + 8, (1, .02, 1)))
for j, n in enumerate(RIV[1:]):
    s_ = 1 if j else -1
    show(K, n, (6 + 2 * j, (.4, 1, .05), (-.5 * s_, 0, 0)), (14, (1, 1, 1), (-.16 * s_, 0, 0)), (28, (1, 1, 1.08), (.10 * s_, 0, 0)), (31, (1.02, 1, 1.45), (.12 * s_, .05, 0)), (38, (1, 1, 1), (.18 * s_, 0, 0)), (GB, (1, 1, .95), (.26 * s_, 0, 0)), (GB + 8, (.9, 1, .02), (.4 * s_, 0, 0)))
for i, n in enumerate(HANDS):
    d = abs(i - 2.5) * 1.2; kick = .16 - .03 * d
    show(K, n, (7 + d // 1, (.8, .8, .04)), (14 + d // 1, (1, 1, 1.06)), (28, (1, 1, 1)), (31, (1.05, 1, .92), (0, kick, 0), (-12, 0, 0)), (37, (1, 1, 1), (0, 0, 0), (0, 0, 0)), (GB, (1, 1, 1), (0, 0, 0)), (GB + 8, (.8, .8, .03), (0, 0, 0)))
m.play('defend', DEF, {12: WALL(), 28: WALL(), 31: WALL(.09, .14), 38: WALL(), GB: WALL()}, K,
       ferry(dict(off={12: (0, .12, 0), 28: (0, .12, 0), 31: (0, .26, .03), 38: (0, .12, 0), GB: (0, .12, 0)}, rot={12: (0, 0, -6), 28: (0, 0, -6), 31: (-4, 0, -6), 38: (0, 0, -6), GB: (0, 0, -6)},
                  toll={5: 1, 10: 0, GB + 4: 0, DEF - 5: 1}), DEF), guard=(GA, GB))

# Summon: first only the lantern in the dark; then the beak, the boat, the passengers, and he.
SUM = 62
K = {}
for f_, v in ((0, .04), (34, .04), (39, 1.8), (50, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_gate', (2, .25), (10, 1.0), (32, 1.02), (46, (.9, 1, .9)), (52, 0))
show(K, 'fx_rim', (3, .25), (10, 1.0), (32, 1.03), (44, 1.12), (46, 0))
bx = unit(A(-math.sin(math.radians(YAW)), math.cos(math.radians(YAW)), 0))
AFAR = act(1, .16, 0, 8, (-.40, -.52, 1.52), (.10, -.42, 1), (.40, -.62, 1.36), (.95, .25, .10), (0, -.12, 1))
m.play('summon', SUM, {0: AFAR, 34: AFAR, 48: act(1, .04, 4, -2, (-.55, -.26, 1.62), (.085, -.06, 1), (.42, -.60, 1.56), (.95, .25, .1), (0, -.12, 1)), SUM: READY}, K,
       ferry(dict(off={0: tuple(bx * 2.9), 12: tuple(bx * 2.9), 40: tuple(bx * -.12), 50: (0, 0, 0)}, rot={0: (0, 0, 0), 12: (-3, 0, 0), 30: (2, 0, 0), 42: (-3, 0, 0), 52: (0, 0, 0)},
                  hull={0: .001, 9: .001, 13: 1}, man={0: .001, 17: .001, 21: 1}, soul={0: 0, 14: 0, 20: 1}, pool={0: .05, 12: .10, 40: 1}, rip={0: .05, 12: .10, 42: 1.08, 52: 1}, toll={0: 0, 48: 0, 56: 1},
                  free={0: 1, 27: 1, 42: 0}, lpos={0: (-.30, 1.5, 1.5), 12: (-.35, .35, 1.95), 27: (-.50, .15, 2.65)}, lsc={0: .55, 8: 1.25, 27: 1.1, 40: 1}), SUM))

if '--parts' in sys.argv:
    import re
    sys.argv.remove('--parts')
    m._dress()
    [f._dress() for f in m._forms]
    G_ = {}
    for p_ in m.parts:
        k = (re.sub(r'\d.*|\..*', '', list(p_.w[1])[0]), p_.mat[:5]); G_[k] = G_.get(k, 0) + sum(len(x) - 2 for x in p_.f)
    for k, v in sorted(G_.items(), key=lambda x: -x[1])[:30]:
        print(v, k)
    print('total', sum(G_.values()), 'bones', len(m.bones))
    sys.exit()
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-20, pitch=-2, zoom=1.10, shift=(0, -.02)), ao_tint='#12403a', ao=0 if '--draft' in sys.argv else .5)
