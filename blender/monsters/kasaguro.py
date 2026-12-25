"""Kasaguro, Blade in the Rain: a masterless swordsman under a cone hat, with two lights where a face should be. Behind his shoulder stands a war umbrella as wide as he is
tall, red as a sun inside, the storm and the eye of the house outside; it is his shield. The blade is what was hidden in its shaft (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Person('kasaguro', 'Kasaguro, Blade in the Rain', H=1.86, build=dict(mix=1.05, wide=1.16, legs=1.0, jaw=.6, heads=7.0, arm=1.06), attribute='WATER', type='Warrior', level=4, atk=1800, defense=1000,
           range='melee', reach=3.2, role='small', accent='#9fe0ff',
           lore='He asks for shelter in fair weather, and the innkeepers have learned to say yes. When the rain stops, it is not because the clouds have gone.')
m.budget = 45000
U, HC = m.U, m.HC
SUIT, TOP, TRO, GRE, ARM, OBI, TAS = '#ff0010', '#00ff10', '#0010ff', '#ffff00', '#00ffff', '#ff00ff', '#80ff00'
m.hands(left=215, right=225)
for q in (1, -1):
    g_, ax, pn = m.grip[q]
    m.grip[q] = (g_ + q * -np.cross(ax, pn) * .14 * U - pn * .19 * U, ax, pn)
ZN, ZH = m.P['neck'][2], m.P['hips'][2]


# ---------------------------------------------------------------- paint
def suit_(t):
    wash(t, t.wz, [(0, INK), (ZN, N0)], INK, .5)


def top_(t):
    x, z = t.wx, t.wz
    wash(t, z, [(ZH, N0), (ZN - .8 * U, N1), (ZN + .2 * U, N2)], INK, .55)
    fr = smoothstep(-t.n[:, 1], -.25, .0)
    for sx, w, c in ((-1, .34, P1), (1, .34, P1), (-1, .15, V1), (1, .15, V1)):
        p = [(sx * .34 * U, ZN + .30 * U), (sx * .27 * U, ZN - .20 * U), (0, ZN - 1.02 * U), (-sx * .22 * U, ZN - 1.60 * U)]
        d_, _ = t._way(x, z, p if sx > 0 else p[:3], False, 8)
        k = t.soft(w * U / 2 - d_) * fr
        t.paint(c, k).raise_(.006, k).paint(INK, t.band(d_, w * U / 2, .009) * fr * .8)
    crest(t, 0, ZN - .75 * U, .30 * U, 'back', col=P2)


def trousers(t):
    x = np.abs(t.wx); z = t.wz; c = m.P['knee'][0]
    wash(t, z, [(.15, INK), (.45, N0), (.9, N1)], INK, .55)
    a = np.arctan2(x - c, -t.wy) * .16
    for k in (-.22, -.075, .075, .22):
        fold(t, a - k * (1.4 - z), .035, .30, .006)
    surf(t, a, z, .46, .045, .34, 4, INK, P1, P2, lines=3, step=.034, relief=.005)


def plate_(t):
    z = t.wz; x = np.abs(t.wx)
    wash(t, t.n[:, 2], [(-1, INK), (0, N0), (1, N1)], INK)
    z0, z1 = np.quantile(z, .02), np.quantile(z, .98)
    t.paint(V1, t.soft(z - z1 + .030)); gold(t, t.band(z, z1 - .038, .010))
    gold(t, t.band(np.abs(x - np.median(x)), .045, .012) * (t.wy < 0) * (z < z1 - .05))


def obi(t):
    a = turn(t, .3); c = (t.wz.max() + t.wz.min()) / 2; v = t.wz - c
    wash(t, v, [(-.08, V0), (.04, V1)], V0); gold(t, t.band(v, 0, .022))


def tas(t):
    a = turn(t, .4, (0, m.P['hips'][1])); lo_ = t.wz.min()
    lames(t, a, t.wz - lo_, .115, .15, cord='#5a57ac')
    t.paint(V1, t.band(t.wz, lo_ + .025, .045)); gold(t, t.band(t.wz, lo_ + .055, .010))
    k = np.abs(((a / .4 / (2 * pi) * 6) % 1) - .5) * 2 * pi * .4 / 6
    t.shade(.9, t.soft(k - (.5 * 2 * pi * .4 / 6 - .012)), INK); t.paint(V0, inner(t, (0, m.P['hips'][1])))


m.brushes = {SUIT: suit_, TOP: top_, TRO: trousers, GRE: plate_, ARM: plate_, OBI: obi, TAS: tas}
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37), .006, SUIT, None, mat='skin', relax=1)
m.shell(lambda c: lo(c.headless, 138.5 - c.z + .30 * c.ax, hi(c.z - 94, -9 + 0 * c.z), (.55 - c.up) * 29 + 99 * (c.arm < 0), hi(c.trunk, c.arm) + 2), .10, TOP, None, relax=14, sink=.06)
m.shell(lambda c: lo(c.leg + 3, (.52 - c.sh) * 37, 98 - c.z), .24, TRO, None, relax=16, sink=.10, lift=lambda c: .16 * smoothstep(c.sh, -.6, .2) * smoothstep(c.sh, .54, .25))
m.shell(lambda c: lo(c.leg, (c.sh - .36) * 37, (.96 - c.sh) * 37), .130, GRE, None, mat='bone', relax=12)
m.shell(lambda c: lo(c.arm, (c.fo - .14) * 24, (.94 - c.fo) * 24), .115, ARM, None, mat='bone', relax=12)
m.shoes(N0, INK, trim=None)
m.belt(102.0, .50, .17, OBI, None, thick=.08, mat='cloth')
m.skirt(97, 1.25, .42, pleats=6, deep=.020, off=.20, col=TAS, trim=None, inside=V0, line=False, nb=8, mat='bone', thick=.05, seg=66)


# ---------------------------------------------------------------- one great plate on the sword shoulder, a smaller one on the other
def shoulder(t):
    w = np.abs(t.x).max(); L = np.quantile(t.z, .995)
    lames(t, t.x, L - t.z, .105, .12, cord='#5a57ac')
    t.paint(N0, t.soft(.075 - t.z)); t.h = t.h * (t.z > .075); gold(t, t.band(t.z, .078, .012))
    t.paint(V1, np.maximum(t.soft(np.abs(t.x) - w + .026), t.soft(t.z - L + .026))).paint(V0, (t.y > .5) * 1.0)


for q, n, k in ((1, '.L', .82), (-1, '.R', 1.22)):
    S0 = m.P['shoulder'] * [q, 1, 1]

    def fn(u, v, q=q, S0=S0, k=k):
        th = u * .98; r = .88 * U * (1 + .22 * v) * k
        out_ = np.stack([q * np.cos(th) * r, np.sin(th) * r * 1.10, 0 * u], -1)
        return S0 + A(-q * .10, 0, .40) * U + out_ * (np.sin(np.clip(v * 2.6 + .42, 0, pi / 2)))[..., None] + np.multiply.outer(v, A(q * .75, 0, -1.10) * U * k) + np.stack([0 * u, 0 * u, -.14 * U * u ** 2 + .10 * U * v ** 2], -1)
    m.add(cloth(fn, 15, 11, .05 * U, (1.5 * U * k, 1.5 * U * k), 'bone').brush(shoulder), 'upper' + n)

# ---------------------------------------------------------------- hat, darkness, two lights, a scarf up to the cheekbones
V = lambda x, y, z: HC + A(x, y, z) * U
hd = ball((.42 * U, .43 * U, .47 * U), 20, 14).move(*V(0, 0, 0))
m.add(hd.use('skin').brush(lambda t: t.paint(t.ramp(t.wz, [(HC[2] - .4 * U, INK), (HC[2] + .3 * U, '#07070f')]))), 'head')
guard = tube([V(0, -.05, -.42), V(0, -.34, -.32), V(0, -.56, -.16)], [(.40 * U, .24 * U), (.35 * U, .25 * U), (.04 * U, .07 * U)], 18, 4, sharp=180).use('bone')


def halfmask(t):
    """A guard of lacquer over mouth and nose, one keel, one trim line."""
    wash(t, t.wz, [(HC[2] - .6 * U, V0), (HC[2] - .1 * U, V1)], V0)
    gold(t, t.band(t.wz - .42 * (-(t.wy - HC[1]) - .30 * U), HC[2] - .145 * U, .014)); gold(t, t.band(t.wx, 0, .010) * (t.wy < HC[1] - .3 * U))


m.add(guard.brush(halfmask), 'head')
slits(m, 'head', V(0, -.415, .075), .100 * U, .032 * U, .165 * U, 14, 22)
RH = 1.30 * U
hat = turned([(0, .72 * U), (.05 * U, .70 * U), (.30 * U, .52 * U), (.74 * U, .22 * U), (RH, -.02 * U), (RH, -.05 * U), (.70 * U, .14 * U), (.36 * U, .28 * U), (0, .30 * U)], 44, 2); hat.p0 = hat.v.copy()


def hatp(t):
    r = np.hypot(t.x, t.y); a = np.arctan2(t.x, -t.y); up = t.n[:, 2] > -.1
    wash(t, r, [(0, N2), (.6 * RH, N1), (RH, N0)], INK, .4)
    k = np.abs(((a / (2 * pi) * 16) % 1) - .5) * 2 * pi / 16 * r
    t.shade(.5, t.soft(.007 - np.abs(k - .5 * 2 * pi / 16 * r)) * up, INK)
    crest(t, 0, -.60 * RH, .19 * RH, (t.x, t.y, up * 1.0), col=P1)
    t.paint(V1, t.soft(r - RH + .024) * up); gold(t, t.band(r, RH - .030, .009) * up); t.paint(INK, (~up) * 1.0); gold(t, t.soft(.030 - r) * up)


m.add(hat.rot(2, 0, 0).move(*V(0, -.05, .155)).brush(hatp), 'head')
b = np.linspace(0, 2 * pi, 33); SC_ = np.stack([(.53 + .02 * sin(3 * b)) * U * sin(b), m.P['neck'][1] - .50 * U * cos(b) - .02 * U, ZN + (.26 - .10 * cos(b)) * U], 1)


def scarf(t):
    wash(t, t.n[:, 2], [(-1, V0), (.1, V1), (1, V2)], V0)
    fold(t, ((t.wz * 1.0 + np.arctan2(t.wx, -t.wy) * .03) / .045 % 1 - .5) * .045, .018, .25, .004)


m.add(tube(SC_, [(.115 * U, .25 * U)] * 33, 14, 1, cap='none', sharp=180).use('cloth').brush(scarf), 'chest')
SF = []
for i, (x, L) in enumerate(((.16, 1.0), (-.10, .72))):                      # its two ends stand in the wind
    p0 = A(x, m.P['neck'][1] + .58 * U, ZN + .20 * U)
    P = spline(np.array([p0, p0 + A(.10 * L * np.sign(x), .28, .10) * L, p0 + A(.22 * np.sign(x), .60, .06) * L, p0 + A(.30 * np.sign(x), .92, .20) * L]), 6)
    c = m.chain(f'scarf{i}_', [P[k] for k in (0, 6, 12, 18)], 'chest'); SF.append(c); k = np.linspace(0, 1, len(P))
    g = sweep(P, A(.9 * np.sign(x), 0, .7), .085 * np.interp(k, [0, .3, .85, 1], [.6, 1, 1.15, .1]), .009, .2, 10).use('cloth')
    m.add(chain_w(m, g, c, k[np.clip((g.t * (len(P) - 1)).round().astype(int), 0, len(P) - 1)] * 3).brush(lambda t: (wash(t, t.z / t.z.max(), [(0, V0), (.4, V1), (1, V2)], V0), t.paint(P1, t.band(t.z / t.z.max(), .84, .05)))), 'chest' if 0 else None)

# ---------------------------------------------------------------- the war umbrella
PU, sx_, sy_, ax_ = frame(m, 1)
sy_ = np.cross(ax_, sx_)
NR, ZT, LR, OPEN = 12, .80, .86, math.radians(66)
at_ = lambda p: PU(0, 0, 0) + np.multiply.outer(np.asarray(p, float)[..., 0], sx_) + np.multiply.outer(np.asarray(p, float)[..., 1], sy_) + np.multiply.outer(np.asarray(p, float)[..., 2], ax_)
RA = [2 * pi * (i + .5) / NR for i in range(NR)]
rib = lambda a, s: np.stack([s * sin(OPEN) * sin(a), -s * sin(OPEN) * cos(a), ZT - s * cos(OPEN) + .16 * s * s - .13 * s + 0 * a], -1)
m.bone('crown', at_(A(0, 0, ZT)), at_(A(0, 0, ZT + .2)), 'hand.L')
for i, a in enumerate(RA):
    m.bone(f'rib{i}', at_(rib(np.array(a), np.array(.03))), at_(rib(np.array(a), np.array(LR))), 'crown')


def canopy(t):
    a, q = t.x, t.z; r = q * LR; out = t.y < .5; x, y = r * sin(a), -r * cos(a)
    u = a * .55
    wash(t, q, [(0, N2), (.5, N1), (1, N0)], INK, .35)
    v = (1 - q) * LR
    surf(t, u, v, .20, .085, .50, 9, INK, P1, P2, out * 1.0, lines=3, step=.040, relief=.008)
    ribs = np.abs(((a / (2 * pi) * NR) % 1) - .5) * 2 * pi / NR * r
    t.shade(.6, smoothstep(np.abs(ribs), .024, .0) * out, INK)
    # the eye of the house: an almond of paper cut by a slit, in one ring
    yy = y - .0; al_ = .165 * (1 - (np.abs(x) / .37) ** 1.7) - np.abs(yy)
    t.paint(V1, t.band(np.hypot(x, y), .455, .030) * out); t.paint(INK, t.soft(al_ + .022) * out); t.paint(P1, t.soft(al_) * out)
    d = np.hypot(x, yy); t.paint(t.ramp(d, [(0, G2), (.07, G1), (.13, V1)]), t.soft(np.minimum(al_ - .008, .135 - d)) * out); t.paint(INK, t.soft(.020 * (1 - (yy / .15) ** 2) - np.abs(x)) * (np.abs(yy) < .15) * out)
    hem(t, .022, v, .030)
    in_ = (~out) * 1.0                                                       # inside: a red sun, its ribs the rays
    t.paint(t.ramp(q, [(0, '#5a1018'), (.35, V0), (.8, V1), (1, '#e8583a')]), in_)
    t.paint(INK, t.soft(.010 - np.abs(ribs)) * in_); gold(t, t.band(r, .40, .012) * in_); t.paint(P1, t.band(r, LR - .02, .022) * in_)


M, NA = 9, NR * 6
q = np.linspace(.03, 1, M); a = np.linspace(0, 2 * pi, NA, endpoint=False); mid = np.abs(sin((a - RA[0]) * NR / 2)) ** 1.3


def lay(o):
    P = np.array([rib(a, np.full(NA, s * LR)) for s in q]); P[..., 2] -= mid[None] * .035 * q[:, None] + o; P[..., :2] *= (1 - .07 * mid[None] * q[:, None] ** 2 - o)[..., None]
    return at_(P)


g = sheet(lay(0), lay(.014), True); n_ = NA * M
g.p0 = np.vstack([np.stack([np.tile(np.where(a > pi, a - 2 * pi, a), M), np.full(n_, float(k)), np.repeat(q, NA)], 1) for k in (0, 1)])
f = (np.tile(np.tile(a, M), 2) / (2 * pi) * NR - .5) % NR; j, w1 = f.astype(int) % NR, f % 1; s = np.tile(np.repeat(q, NA), 2)
W = {f'rib{i}': ((j == i) * (1 - w1) + ((j + 1) % NR == i) * w1) * smoothstep(s, .02, .16) for i in range(NR)}; W['crown'] = 1 - smoothstep(s, .02, .16)
g.w = ('map', W, 0)
SEAM = [g]


def canopy_(t):
    """The angle runs over a seam: painted from the place in space instead."""
    p = np.stack([t.wx, t.wy, t.wz], 1) - PU(0, 0, 0); x, y = p @ sx_, p @ sy_
    t.x = np.arctan2(x, -y); t.z = np.clip(t.z, 0, 1); canopy(t)


m.add(g.brush(canopy_))
m.add(tube([at_(A(0, 0, z)) for z in (-.34, 0, .40, ZT + .02)], .020, 10, 3, sharp=180).use('bone').brush(lambda t: (wash(t, t.n[:, 2], [(-1, INK), (1, N1)], INK), t.paint(V1, t.soft(.050 - np.abs(t.z - .34))), gold(t, t.soft(.03 - t.z)))), 'hand.L')
m.add(turned([(0, -.03), (.075, -.03), (.070, .02), (.030, .05), (.016, .12), (0, .21)], 16, 2, 'metal').aim(at_(A(0, 0, ZT)), ax_, sx_).brush(lambda t: gold(t, 1 + 0 * t.x, relief=0)), 'crown')
RIBAX = [Vector(cos(an) * sx_ + sin(an) * sy_) for an in RA]

TIP = blade_in(m, -1, 1.16, .030, .15)

# ---------------------------------------------------------------- effects: rain and ink
END = A(0, -2.95, 1.0)
fx_cut(m, 'fx_cut', END, unit(A(-.45, -.15, .85)), A(.10, -1, 0), 1.45, .44, 84, ('#eaf6ff', N3, N1))
fx_cut(m, 'fx_cut2', END + A(0, .1, .05), unit(A(.70, -.2, .60)), A(0, -1, .2), 1.15, .28, 78, (N3, N2, N0), .85)
fx_mist(m, 'fx_burst', END, .8, 7, 5, (N1, N2, N3), .6, .5)
fx_drops(m, 'fx_drops', END, 12, .95, .055, col=(N0, N3))
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .04, UP, 1.0, .18, (P1, N2), .75)
fx_ring(m, 'fx_pool', (0, 0, .03), UP, 1.0, .14, (P1, N2), .7)
fx_mist(m, 'fx_fog', (0, 0, .10), 1.05, 7, 2, (N1, N2, N3), .5, .14)
fx_drops(m, 'fx_splash', (0, -1.0, 1.1), 12, .85, .050, 5, (N0, N3), (0, -.4, .3))

# ---------------------------------------------------------------- moves
SOFT = [dict(bones=c, w=.36, gain=.8, amp=7, phase=i * 1.2, most=45, axis=(.6, 0, .8)) for i, c in enumerate(SF)]


def pose(p, at, along, palm, um, ual, upalm=(-1, .2, .2), pole=(-.9, .5, -.5), up=(.9, .4, -.6), spin=0):
    m.hold(p, -1, at, along, palm, pole); m.hold(p, 1, um, ual, upalm, up)
    p['head'] = dict(rot=p['head'], scale=1.0)
    q = Quaternion(Vector(ax_), math.radians(spin)); p['crown'] = deg(q) if spin < 170 else (0, 0, 0)
    return p


def live_(L, dg):
    x = sorted(dg); D = pchip(x, [dg[k] for k in x], np.arange(L + 1))

    def live(a, f):
        for i in range(NR):
            a._set(f'rib{i}', Quaternion(RIBAX[i], math.radians(-(D[f] + 1.2 * math.sin(2 * pi * f / 48 + i * 2.1) * (abs(D[f]) < 20)))))
    return live


def ready(b=0.0):
    p = m.fight(1, .42, 1.22, 26, 13 - b)
    p['head'] = (p['head'][0] - 9, p['head'][1], p['head'][2])
    return pose(p, A(-.62, -.34, .90 + .008 * b), (-.50, -.66, -.42), (.7, -.5, .1), A(.36, -.20, 1.22 + .012 * b), (-.16, .93, .30))


m.stance(ready())
m.play('idle', 96, {0: ready(), 48: ready(1.6)}, {}, live_(96, {0: 0, 48: 3, 96: 0}), SOFT, loop=True, step=3)
HIT = 28
DRAW = pose(m.fight(1, .75, 1.1, 46, 20, (0, .20 / U)), A(-.50, .34, 1.05), (-.35, .85, .30), (-.6, .3, .7), A(.42, -.46, 1.06), (.10, -.62, .78))
CUT = lambda y=-1.20: pose(m.fight(-1, .72, 1.25, 30, 20, (0, y / U)), A(-.26, y - .60, 1.12), (.62, -.78, .06), (.1, -.1, -1), A(.52, y + .32, 1.20), (.35, .86, .36))
OVER = lambda y=-1.24: pose(m.fight(-1, .74, 1.25, 14, 20, (0, y / U)), A(.18, y - .46, .92), (.96, -.20, -.10), (0, -.2, -1), A(.52, y + .32, 1.18), (.35, .86, .36))
BACK = pose(m.fight(1, .45, 1.0, 26, 10, (0, -.4 / U)), A(-.56, -.66, 1.0), (-.45, -.60, -.10), (.7, -.5, .1), A(.38, -.60, 1.20), (-.10, .90, .36))
K = {}
show(K, 'fx_cut', (HIT - 2, .35, (.5, .7, 0)), (HIT + 1, 1.0, (0, 0, 0)), (HIT + 7, 1.07, (-.05, -.10, 0)), (HIT + 13, 0, (-.1, -.25, 0)))
show(K, 'fx_cut2', (HIT + 3, .4), (HIT + 6, 1.0), (HIT + 10, 1.06), (HIT + 14, 0))
show(K, 'fx_burst', (HIT, .3), (HIT + 6, 1.0, (0, 0, 0), (0, 0, 40)), (HIT + 13, 1.1, (0, 0, .1), (0, 0, 80)), (HIT + 18, 0, (0, 0, .2), (0, 0, 100)))
show(K, 'fx_drops', (HIT, .2), (HIT + 6, 1.0), (HIT + 11, 1.1, (0, 0, -.25)), (HIT + 14, 0, (0, 0, -.45))); show(K, 'fx_ring', (HIT + 1, .2), (HIT + 7, 1.05), (HIT + 11, 1.2), (HIT + 14, 0))
m.play('attack', 68, {11: DRAW, 21: DRAW, HIT: CUT(), 32: OVER(), 42: OVER(-1.26), 54: BACK}, K, live_(68, {0: 0, 11: 6, 21: 8, 27: -14, 42: -12, 54: 4, 68: 0}), SOFT, hit=HIT)
W_ = lambda y=.05, d=.62: pose(m.fight(1, d, 1.1, 20, 12, (0, y / U)), A(-.58, .10 + y, .86), (-.40, .30, -.70), (.8, .3, .1), A(.10, -.62 + y, 1.02), (.0, -.97, .22), (-1, 0, .2), up=(1, .2, -.4))
K = {}
show(K, 'fx_splash', (27, .3), (33, 1.0), (39, 1.12, (0, -.1, -.3)), (43, 0, (0, -.1, -.55))); show(K, 'fx_pool', (9, .3), (16, 1.0), (46, 1.1), (55, 0)); show(K, 'fx_fog', (8, .3), (16, 1.0, (0, 0, 0), (0, 0, 40)), (46, 1.05, (0, 0, 0), (0, 0, 120)), (55, 0, (0, 0, 0), (0, 0, 150)))
m.play('defend', 66, {12: W_(), 26: W_(), 30: W_(.20, .74), 38: W_(), 46: W_()}, K, live_(66, {0: 0, 12: 10, 26: 10, 30: 16, 38: 10, 46: 10, 66: 0}), SOFT, guard=(12, 47))


def kneel(b=1.0):
    p = m.fight(1, .5, .9, 8, 16 * b)
    p['hips'] = dict(rot=(10 * b, 0, 0), loc=(0, .06, -.60 * m.P['hips'][2])); p['spine'] = (12 * b, 0, 0); p['chest'] = (10 * b, 0, 0); p['neck'] = (10 * b, 0, 0); p['head'] = (12 * b, 0, 0)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.22, -.30, an), (.5, -1, .4), 12); m.place(p, 'leg.R', (-.22, .38, an + .14), (-.4, -1, -.6), quat((50, 0, -8)))
    return pose(p, A(-.40, -.36, .52), (-.55, -.80, -.05), (.1, .1, -1), A(.24, -.30, .74), (-.10, .10, 1.0), up=(1, .3, -.4))


K = {}
show(K, 'fx_pool', (3, .2), (14, 1.1), (30, 1.4), (36, 0)); show(K, 'fx_drops', (29, .3, (0, 2.9, .4)), (35, 1.2, (0, 2.9, .4)), (42, 1.3, (0, 2.9, .0)), (46, 0, (0, 2.9, -.2)))
show(K, 'fx_fog', (2, .4), (14, 1.0, (0, 0, 0), (0, 0, 30)), (36, 1.15, (0, 0, 0), (0, 0, 80)), (50, 0, (0, 0, .1), (0, 0, 110)))
m.play('summon', 66, {0: kneel(), 15: kneel(1.08), 28: pose(m.fight(1, .40, 1.0, 20, 4), A(-.56, -.30, .95), (-.60, -.50, .20), (.7, -.5, .1), A(.36, -.36, 1.22), (0, .25, .97)), 36: pose(m.fight(1, .30, 1.1, 22, 2), A(-.70, -.30, 1.16), (-.75, -.45, .48), (.3, -.7, .4), A(.44, -.30, 1.22), (.10, .60, .80)), 48: pose(m.fight(1, .32, 1.15, 24, 4), A(-.70, -.32, 1.12), (-.75, -.45, .44), (.3, -.7, .4), A(.40, -.26, 1.24), (-.06, .85, .50))},
       K, live_(66, {0: -44, 24: -44, 34: 12, 42: -3, 66: 0}), SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=-3, zoom=1.08), ao_tint='#2a2850', soft=1)
