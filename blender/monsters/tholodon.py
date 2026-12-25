"""Tholodon, the Column That Uncoils: a fluted column of white marble that is a snake. Below it still stands as a column, light in its seams; further up the marble band comes loose, turn by turn, rounds itself
into a body with scales and carries a head under its own capital, whose two scrolls are the hood. It winds itself shut to defend and strikes like a spring."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *
from forge import _stitch as stitch

m = Beast('tholodon', 'Tholodon, the Column That Uncoils', role='small', attribute='EARTH', type='Reptile', level=3, atk=1000, defense=2100, accent='#ffd76a', range='melee', reach=3.4,
          lore='Every temple rests on one pillar that never moves, and this one has only been pretending.')
NT, NF, HC = 4.6, 12, 5                                                         # turns of the coil, flutes to a turn, bones of the coil - 1
P_, Q1 = .335, .70                                                              # height of a turn when shut; share of the band that is coil
q = np.r_[np.linspace(0, Q1, int(NT * 48), endpoint=False), np.linspace(Q1, 1, 84)]; n = len(q); i0 = int(NT * 48)
kk = np.clip(q / Q1, 0, 1); ph = kk * NT * 2 * pi
loose = lambda k: sst(k, .42, 1.)
z = .42 + np.r_[0, np.cumsum((P_ * (1 + 1.0 * loose(kk)))[:-1] * np.diff(ph) / (2 * pi))]; r = .47 + .30 * loose(kk) ** 1.4 - .03 * kk
C = np.stack([r * sin(ph), -r * cos(ph), z], 1)
e = C[i0 - 1]; v = unit(C[i0 - 1] - C[i0 - 3])
NK = [e, e + v * .42 + UP * .18, A(-.62, -.12, e[2] + .60), A(-.06, .20, e[2] + 1.02), A(.10, .34, e[2] + 1.42), A(.02, -.12, e[2] + 1.78), A(0, -.78, e[2] + 1.58)]
sp = spline(np.array(NK), 24); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]; g_ = np.linspace(0, s_[-1], n - i0 + 1)[1:]
C[i0:] = np.stack([np.interp(g_, s_, sp[:, j]) for j in range(3)], 1)
T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
out = np.stack([sin(ph), -cos(ph), 0 * ph], 1)
N = np.zeros_like(C); N[0] = out[0]
for i in range(1, n):
    w = out[i] if i < i0 else N[i - 1]; N[i] = unit(w - T[i] * (w @ T[i]))
B = np.cross(T, N)
k2 = sst(q, .52, .82)                                                           # from a flat band to a round body
hh = (.1655 * (1 - k2) + .175 * k2) * (1 - .35 * sst(q, .86, 1)); tt = .085 * (1 - k2) + .165 * k2 * (1 - .30 * sst(q, .86, 1))
NS = 20; th = np.linspace(0, 2 * pi, NS, endpoint=False) + pi / NS
rows = []
for i in range(n):
    p = .28 + .72 * k2[i]; a, b_ = np.sign(cos(th)) * np.abs(cos(th)) ** p * hh[i], np.sign(sin(th)) * np.abs(sin(th)) ** p * tt[i]
    fl = -.040 * (1 - sst(q[i], .46, .66)) * max(sin((ph[i] * NF / (2 * pi) % 1) * pi), 0) ** .8 * (b_ > .3 * tt[i])
    rows.append(C[i] + np.outer(a, B[i]) + np.outer(b_ + fl, N[i]))
band = stitch(rows, True, 180); extra = len(band.v) - NS * n
band.p0 = np.vstack([np.stack([np.full(NS, q[i]), np.sin(th), np.cos(th)], 1) for i in range(n)] + ([np.zeros((extra, 3))] if extra else []))

# ---------------------------------------------------------------- bones: the coil hangs on a spring of six bones on its axis, then five for the neck
b = m.bone
b('root', (0, 0, 0), (0, 0, .2)); b('base', (0, 0, 0), (0, 0, .3), 'root'); b('light', (0, 0, .40), (0, 0, .8), 'base'); b('veil', (0, 0, .40), (0, 0, .8), 'base')
ZC = np.interp(np.arange(HC + 1) / HC, kk[:i0], z[:i0]); RC = np.interp(np.arange(HC + 1) / HC, kk[:i0], r[:i0])
for i in range(HC + 1): b(f'coil{i}', (0, 0, ZC[i]), (0, 0, ZC[i] + .3), 'base')
NBN = 5; J = [C[i0 + int(round((n - 1 - i0) * j / NBN))] for j in range(NBN + 1)]
for j in range(NBN): b(f'neck{j}', J[j], J[j + 1], f'coil{HC}' if j == 0 else f'neck{j - 1}')
f0 = unit(A(0, -1, -.16)); O = C[-1] + f0 * .10; k = .92
h, f, u, s = looker(O, 0, -10, k); rr = lambda *v: [x * k for x in v]
b('head', h(-.18, 0), h(.4, 0), f'neck{NBN - 1}'); b('jaw', h(-.05, -.10), h(.45, -.40), 'head'); b('hood', h(-.42, .05), h(-.42, .40), f'neck{NBN - 1}')

NM = [f'coil{i}' for i in range(HC + 1)] + [f'neck{j}' for j in range(NBN)]
pos = np.where(q < Q1, kk * HC, HC + .5 + (q - Q1) / (1 - Q1) * NBN)             # where on that row of bones every ring of the band hangs
Wm = np.stack([np.maximum(0, 1 - np.abs(pos - (i if i <= HC else i))) for i in range(len(NM))], 0)
Wm[:, pos > len(NM) - 1] = 0; Wm[-1, pos > len(NM) - 1] = 1; Wm /= Wm.sum(0)
Wv = {nm: np.r_[np.repeat(Wm[i], NS), np.full(extra, Wm[i, 0 if extra and i == 0 else -1])] for i, nm in enumerate(NM)}
if extra:                                                                        # the two caps, if the kit made any
    for i, nm in enumerate(NM): Wv[nm][-extra:] = np.where(np.linalg.norm(band.v[-extra:] - C[0], axis=1) < .5, Wm[i, 0], Wm[i, -1])
_old = m._weights
m._weights = lambda g: Wv if g.w[0] == 'map' else _old(g)


def skin(t):
    x = t.x; marble(t, 0, 4.0, 9, .7, cut=0)
    fl = 1 - sst(x, .54, .74); inn = sst(-t.y, .2, .7) * (x < .80); fp = np.sin(((x / Q1 * NT * NF) % 1) * pi)
    o = sst(t.y, .1, .5) * fl
    t.shade(.85, o * fp ** 1.6, '#6d5c9a').light(.6, o * sst(fp, .32, .0), '#ffffff')
    t.paint(t.ramp(x, [(0, '#ffd070'), (.6, '#ffbc4a'), (.8, '#d8b8a0')]), inn * .9)       # lit from inside
    sc = sst(x, .60, .78)
    q_, sh, zz = t.scales(np.arctan2(t.y, t.z) * .17, -x * 9.0, .115, 1.1, 3)
    t.shade(.75, sh * sc, '#8676ac').raise_(.012, q_ * sc).light(.3, sst(q_, .6, .95) * sc, '#ffffff'); gold(t, sc * (zz > .91) * 1., .004)
    gold(t, t.soft(.045 - (1 - np.abs(t.z))) * (x < .62) * (t.y > -.2), .003)
    for x0 in (.21, .43, .705): gold(t, t.soft(.0020 - np.abs(x - x0 - .004 * np.sin(t.z * 7)), .0008) * (t.y > -.3), .010)


g = band.use('stone').paint(M2).surface('smooth').brush(skin); g.w = ('map', NM, 0); m.add(g); m.parts[-1].w = ('map', NM, 0)
HL = ZC[3] - .55
m.add(lathe([(0, 0), (.30, 0), (.30, HL * .6), (.24, HL), (0, HL + .05)], 24, 2, 180).move(0, 0, .40).use(EYE).paint('#ffb52e').brush(lambda t: t.paint(t.ramp((t.wz - .4) / HL, [(0, '#fff6cf'), (.5, '#ffe08a'), (1, '#ffc95a')]))), 'light')
for r0, r1, z0_, z1_, al in ((.12, .17, HL - .2, ZC[-1] + .3, .95), (.20, .30, HL - .3, ZC[-1] + .7, .70)):      # above it the light has no edge: two soft veils
    v_ = np.linspace(0, 1, 9); an = np.linspace(0, 2 * pi, 20, endpoint=False)
    gg = stitch([np.stack([(r0 + (r1 - r0) * x) * cos(an), (r0 + (r1 - r0) * x) * sin(an), np.full(20, .40 + z0_ + (z1_ - z0_) * x)], 1) for x in v_], False, 180).use('fx')
    gg.col[:, :3] = mix(rgb('#fff2c0'), rgb('#ffae40'), np.repeat(v_, 20)); gg.col[:, 3] = np.repeat(al * (1 - v_) ** 1.1, 20); m.add(gg, 'veil')
# foot: two square slabs and a cushion
for w_, z0, z1 in ((1.55, 0, .14), (1.30, .14, .26)):
    V = np.array([[x, y, zz] for zz in (z0, z1) for x in np.linspace(-w_ / 2, w_ / 2, 7) for y in np.linspace(-w_ / 2, w_ / 2, 7)]); ix = lambda a, c, l: l * 49 + a * 7 + c
    F = [(ix(a, c, 1), ix(a + 1, c, 1), ix(a + 1, c + 1, 1), ix(a, c + 1, 1)) for a in range(6) for c in range(6)] + [(ix(a, c + 1, 0), ix(a + 1, c + 1, 0), ix(a + 1, c, 0), ix(a, c, 0)) for a in range(6) for c in range(6)]
    for a in range(6): F += [(ix(a, 0, 0), ix(a + 1, 0, 0), ix(a + 1, 0, 1), ix(a, 0, 1)), (ix(a + 1, 6, 0), ix(a, 6, 0), ix(a, 6, 1), ix(a + 1, 6, 1)), (ix(0, a + 1, 0), ix(0, a, 0), ix(0, a, 1), ix(0, a + 1, 1)), (ix(6, a, 0), ix(6, a + 1, 0), ix(6, a + 1, 1), ix(6, a, 1))]
    m.add(Geo(V, F, sharp=40).use('stone').paint(M2).surface('smooth').brush(lambda t: (marble(t, -.3, .5, 3, .6), frieze(t, np.where(np.abs(t.n[:, 0]) > .5, t.wy, t.wx), t.wz, .07, .085, 'key', None, (np.abs(t.n[:, 2]) < .5) * (t.wz < .14)))), 'base')
m.add(lathe([(0, .26), (.60, .26), (.655, .31), (.64, .37), (.56, .42), (0, .425)], 40, 2, 180).use('stone').paint(M2).surface('smooth').brush(lambda t: (marble(t, 0, .6, 4, .3), t.paint(t.ramp(np.hypot(t.wx, t.wy) / .5, [(0, '#ffe9a0'), (1, '#ffbe52')]), t.soft(.50 - np.hypot(t.wx, t.wy)) * (t.n[:, 2] > .5)), gold(t, t.soft(.02 - np.abs(t.wz - .405)), .006))), 'base')

# ---------------------------------------------------------------- the head under its capital
H, JW = Stone(), Stone()
H.limb([h(-.30, -.02), h(0, .03), h(.30, .0), h(.62, -.07)], rr(.17, .235, .19, .085), k=.04, squash=(u, .72))
H.limb([h(-.05, .13, .13), h(.20, .13, .16), h(.38, .055, .12)], rr(.05, .055, .02), k=.03, mirror=True)
H.egg(h(.27, .055, .165), rr(.06, .05, .04), k=.02, cut=True, mirror=True)
JW.limb([h(-.10, -.11), h(.18, -.27), h(.50, -.47)], rr(.12, .115, .05), k=.03, squash=(u, .55))


def skull(t):
    marble(t, 2.2, 4.2, 8, .4, cut=0); a = (t.w - O) @ f / k; b1 = (t.w - O) @ u / k; w = np.abs((t.w - O) @ s) / k
    t.paint('#4a1c30', sst(-(t.n @ u), .25, .6) * (a > .08) * (b1 > -.20)); gold(t, t.soft(.012 - np.abs(w - .03 - .10 * (a + .1))) * (t.n @ u > .3) * (a < .5), .008)


def jawp(t):
    marble(t, 2.2, 4.2, 9, .3, cut=0); t.paint('#4a1c30', sst(t.n @ u, .25, .6) * ((t.w - O) @ f / k > .0))


m.add(H.mesh(.0125, 5000, skull), 'head'); m.add(JW.mesh(.0125, 2200, jawp), 'jaw')
FU, FL = Stone(), Stone()
for q_ in (1, -1):
    FU.limb([h(.53, -.09, q_ * .075), h(.52, -.24, q_ * .080), h(.45, -.38, q_ * .075)], rr(.034, .026, .002), k=.004); FL.limb([h(.40, -.38, q_ * .06), h(.40, -.27, q_ * .06)], rr(.022, .002), k=.004)
    slit(m, H, h(.275, .06, q_ * .19), unit(f * .6 + s * q_ * .8 + u * .15), .085 * k, 'head', up=u, slope=20)
m.add(FU.mesh(.008, 700, None, 'bone', '#fff6e0'), 'head'); m.add(FL.mesh(.007, 240, None, 'bone', '#fff6e0'), 'jaw')
V_ = Stone(); c = h(-.42, .10)
V_.limb([c + s * .52 + u * .10, c + u * .03, c - s * .52 + u * .10], [.17, .15, .17], k=.03, squash=(f, .62))
for q_ in (1, -1): V_.limb([c + s * q_ * .60 - u * .06 - f * .12, c + s * q_ * .60 - u * .06 + f * .12], [.27, .27], k=.02, squash=(f, .5))


def volute(t):
    marble(t, 2.2, 4.4, 12, .5, cut=0); q0 = t.w - c; y = q0 @ u; x = q0 @ s
    for q_ in (1, -1):
        dx, dy = x * q_ - .60, y + .06; R_ = np.hypot(dx, dy); a = np.arctan2(dy, dx) / (2 * pi)
        sp_ = np.abs(((R_ / .088 - a) % 1) - .5) * .088; on = (R_ < .262) * (np.abs(t.n @ f) > .5)
        gold(t, t.soft(.014 - sp_) * on, .010); gold(t, t.soft(.040 - R_) * on, .012)
    gold(t, t.soft(.014 - np.abs(y - .20)) * (np.abs(x) < .74), .006)




def slab(c0, ex, ey, ez, hx, hy, hz, cell=.16):
    """The flat top of the capital, in even squares (long thin faces tear when the card picture is smoothed)."""
    H3 = np.array([hx, hy, hz]); n3 = np.maximum(np.round(2 * H3 / cell).astype(int), 1); at_, V, F = {}, [], []

    def pt(k3):
        if k3 not in at_: at_[k3] = len(V); V.append(-H3 + 2 * H3 * np.array(k3) / n3)
        return at_[k3]
    for ax in range(3):
        a1, a2 = (ax + 1) % 3, (ax + 2) % 3
        for end in (0, int(n3[ax])):
            for i in range(n3[a1]):
                for j in range(n3[a2]):
                    w4 = []
                    for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        k3 = [0, 0, 0]; k3[ax], k3[a1], k3[a2] = end, i + di, j + dj; w4.append(pt(tuple(k3)))
                    F.append(tuple(w4 if end else w4[::-1]))
    V = np.array(V); g = Geo(c0 + np.outer(V[:, 0], ex) + np.outer(V[:, 1], ey) + np.outer(V[:, 2], ez), F, sharp=40); g.p0 = V.copy()
    if np.linalg.det(np.stack([ex, ey, ez])) < 0: g.f = [x[::-1] for x in g.f]
    return g.use('stone').paint(M2).surface('smooth').brush(lambda t: (t.paint(t.ramp(t.y / hy, [(-1, M1), (.2, M2), (1, M3)])), gold(t, t.soft(.016 - np.abs(t.y + hy * .25)) * (np.abs(t.y) < hy * .98), .005)))


m.add(V_.mesh(.0150, 5600, volute), 'hood'); m.add(slab(c + u * .27, s, u, f, .82, .075, .155), 'hood')
# the same capital once more, as the lid of the shut column (it is there only while the snake is not)
LZ = .42 + NT * P_ + .26; b('lid', (0, 0, LZ - .2), (0, 0, LZ + .1), 'base'); L_ = V_.mesh(.0190, 2600, volute)
q1 = np.stack([(L_.v - c) @ s, (L_.v - c) @ u, (L_.v - c) @ f], 1); L_.v = np.stack([q1[:, 0], -q1[:, 2] * 3.0, LZ + q1[:, 1]], 1) @ np.diag([1, 1, 1])


def lidp(t):
    marble(t, .2, 2.6, 12, .5, cut=0); x, y = t.wx, t.wz - LZ
    for q_ in (1, -1):
        dx, dy = x * q_ - .60, y + .06; R_ = np.hypot(dx, dy); a = np.arctan2(dy, dx) / (2 * pi); sp_ = np.abs(((R_ / .088 - a) % 1) - .5) * .088; on = (R_ < .262) * (np.abs(t.n[:, 1]) > .5)
        gold(t, np.maximum(t.soft(.014 - sp_), t.soft(.040 - R_)) * on, .010)
    gold(t, t.soft(.014 - np.abs(y - .20)) * (np.abs(x) < .74), .006)


nk_ = lathe([(0, -.62), (.425, -.62), (.425, -.30), (.445, -.26), (.445, -.20), (.50, -.12), (.52, -.05), (0, -.05)], 36, 1, 40); nk_.p0 = nk_.v.copy()      # the neck under it fills the last half turn
m.add(nk_.move(0, 0, LZ + .02).use('stone').paint(M2).surface('smooth').brush(lambda t: (t.paint(t.ramp(t.z, [(-.6, M1), (-.05, M3)])), t.shade(.8, np.sin((np.arctan2(t.x, t.y) * NF / (2 * pi) % 1) * pi) ** 1.6 * (t.z < -.31), '#6d5c9a'), gold(t, t.soft(.03 - np.abs(t.z + .23)), .006))), 'lid')
m.add(L_.brush(lidp), 'lid'); m.add(slab(A(0, 0, LZ + .27), A(1, 0, 0), UP, A(0, 1, 0), .82, .075, .50), 'lid')

# ---------------------------------------------------------------- how a spring of marble moves
m.soft = []
ZT = .42 + np.arange(HC + 1) / HC * NT * P_                                      # the coil shut: a column again


def ps(open_=1., up=0., lean=0., twist=0., neck=(0, 0, 0, 0, 0), yaw=0., head=0., jaw=0., hood=0., light=1., at=(0, 0, 0), snake=1., coils=None, lid=.002):
    """open_: 0 = a shut column, 1 = as it stands, more = stretched. up: the whole spring lifted at its top, lean: its top pushed to the front, in metres. neck + = down, jaw + = open."""
    p = {'base': dict(loc=at), 'light': dict(scale=light if not np.isscalar(light) else (light, 1, light))}
    g_l = max(light, .01) * (1 - .99 * (lid > .5)); p['veil'] = dict(scale=(min(g_l, 1.3), min(g_l, 1.4), min(g_l, 1.3)))
    for i in range(HC + 1):
        w_ = i / HC; o = open_ if coils is None else coils[i]; z_ = ZT[i] + (ZC[i] - ZT[i]) * o + up * w_ ** 1.5; r_1 = .455 + (RC[i] - .455) * o
        p[f'coil{i}'] = dict(loc=(0, -lean * w_ ** 2, z_ - ZC[i]), rot=(lean * 16 * w_, 0, twist * w_), scale=(r_1 / RC[i], 1, r_1 / RC[i]))
    for j in range(NBN): p[f'neck{j}'] = dict(rot=(neck[j], 0, yaw * .2), scale=snake if j == 0 else 1)
    p['head'] = dict(rot=(head, 0, yaw * .4)); p['lid'] = dict(scale=lid, loc=(0, 0, 0)); p['jaw'] = (jaw, 0, 0); p['hood'] = (hood, 0, yaw * .2)
    return p


m.stance({})
ST = ps(jaw=-6)
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0, 'ring');                                  # plain rings: nothing square stands in a wreath
rings_fx(m, ['fx_g0', 'fx_g1'], 1.0, 'ring')
fxb(m, 'fx_arc', (0, -2.6, 1.2)); m.add((sweep_arc(1.0, 25, 155, .26, .85).rot(0, 90, 0) + sweep_arc(1.0, 205, 335, .26, .85).rot(0, 90, 0)).move(0, -2.55, 1.0), 'fx_arc')
fxb(m, 'fx_shield', (0, -1.15, 1.5), (0, -1, 0)); m.add((disc_ring(1.10, 1.0, 48, GF[0], GF[1], .75, .30) + disc_ring(1.0, .93, 48, GF[1], GF[2], .30, .05)).aim((0, -1.18, 1.5), (0, -1, .05)), 'fx_shield')
dust = Dust(m, 'chip', 10, .055, 13)
m.move('idle', 110, {0: ST, 28: ps(1.10, .05, .02, 5, (2, 2, -3, 2, 2), 9, 3, -9, 3, 1.05), 55: ps(.93, -.03, 0, 0, (-2, -2, 3, -2, 0), 0, -2, -4, -2, .97), 82: ps(1.08, .04, .02, -5, (2, 2, -3, 2, 2), -11, 3, -9, 3, 1.05), 110: ST}, loop=True, step=3)
AT = A(0, -2.55, 0); t3 = tuple(AT)
K = {0: ST, 13: ps(.25, -.06, -.12, -14, (-10, -16, -18, -14, 10), 0, 12, -14, 8, 1.25), 20: ps(.10, -.12, -.20, -20, (-14, -20, -22, -16, 14), 0, 14, 4, 12, 1.5), 25: ps(1.9, .20, .80, 10, (30, 26, 2, -16, -16), 0, -16, 28, -6, 1.6), 28: ps(1.95, .05, 1.05, 14, (40, 36, 4, -20, -22), 0, -16, 24, -8, 1.5),
     34: ps(1.85, .04, .98, 10, (38, 34, 4, -18, -20), 0, -12, -12, -6, 1.3), 42: ps(1.7, .05, .85, 8, (32, 30, 4, -14, -18), 8, -10, -10, -6, 1.2), 56: ps(1.0, 0, .05, 0, (-4, -4, -4, 0, 0), 0, 4, -8, 0, 1.05), 70: ST}
show(K, 'fx_arc', (23, .5), (27, 1.0), (32, 1.1), (37, .2)); show(K, 'fx_w0', (27, .2, t3), (34, 1.15, t3), (45, 1.35, t3), (51, .05, t3)); show(K, 'fx_g0', (27, .2, t3), (36, 1.7, t3), (42, .05, t3))
dust.go(K, 28, AT, 18, 1.0, 1.1)
m.move('attack', 70, K, hit=28)
SHUT = lambda o=0., l=.9: ps(o, 0, 0, -30, (14, 24, 40, 40, 10), 0, 20, -18, 0, l, snake=.02, lid=1.)
K = {0: ST, 6: ps(1.12, .08, 0, 6, (-4, -4, -4, 0, 0), 0, 2, -8, 0, 1.1), 11: ps(.25, 0, 0, -24, (14, 24, 40, 40, 10), 0, 20, -18, 0, 1.4, snake=.35), 14: {**SHUT(), 'lid': dict(scale=1.12, loc=(0, 0, .10))}, 17: SHUT(), 28: SHUT(.02, .95), 42: SHUT(), 46: ps(.5, 0, 0, -10, (0, 6, 10, 10, 0), 0, 6, -10, 0, 1.4, snake=.5), 52: ps(1.12, .06, 0, 6, (-4, -4, -4, 0, 0), 0, 2, -4, 0, 1.1), 62: ST}
show(K, 'fx_shield', (12, .2), (18, 1), (40, 1.03), (47, .05)); show(K, 'fx_w1', (12, .3), (19, 1.35), (40, 1.4), (47, .05))
m.move('defend', 62, K, guard=(14, 43))
# summon: a plain column comes up out of the ground and stands; light runs up its seam; then it lets go, turn by turn from the top, and the snake is there
c_ = lambda *v: list(v)
S0 = lambda z_, l=.05, **kw: ps(0, 0, 0, 0, (10, 20, 30, 30, 10), 0, 20, -18, -30, l, (0, 0, z_), .02, lid=1., **kw)
K = {0: S0(-2.75), 10: S0(.05), 13: S0(0), 20: S0(0, 1.2), 24: {**S0(0, 1.4), 'lid': dict(scale=1., loc=(0, 0, .16))}, 27: ps(0, 0, 0, -10, (0, 0, 10, 20, 10), 0, 20, -18, -20, 1.5, (0, 0, 0), .35, c_(0, 0, 0, .1, .5, 1.1)), 33: ps(1.5, .16, 0, 10, (-14, -14, -14, -10, 0), 0, -10, -10, 0, 1.4, (0, 0, 0), 1.02, c_(0, 0, .5, 1.2, 1.5, 1.6)),
     40: ps(1.2, .10, -.05, 4, (-12, -14, -12, -8, 0), 0, -14, 22, 6, 1.4), 48: ps(1.2, .08, -.05, 2, (-11, -13, -11, -8, 0), 0, -13, 20, 6, 1.3), 62: ST}
show(K, 'fx_w0', (3, .3), (12, 1.3), (30, 1.4), (40, 1.7), (52, .05)); show(K, 'fx_g1', (24, .3), (36, 1.9), (42, .05))
dust.go(K, 7, (0, 0, .1), 18, 1.3, .9)
m.move('summon', 62, K)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=1, zoom=1.0, shift=(.02, 0)), ao_tint='#7a6a9a')
