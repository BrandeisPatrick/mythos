"""Ashkarion, Dragon Knight Ascendant: Dravenna's knight and Cindermaw's fire in one body. Nobody rides here, the dragon is the armour: its closed
jaws are the helmet (his eyes burn between the teeth), its wings the cape, its tail the balance, its furnace the heart. A greatsword of cooled lava
with a glowing core, and behind the shoulders a ring of gold light broken into two halves.

* `drake` is a baked surface: even rows of round scales, laid along each part by its own coordinates (g.p0).
* Wings and tail are posed by formations: one direction for every bone; `lay` turns them into true rotations and lets the tips come later.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import forge
from forge import _stitch
from human import _FING as human_FING

m = Human('ashkarion', 'Ashkarion, Dragon Knight Ascendant', H=3.14, build=dict(mix=1.10, wide=1.15, legs=1.07, jaw=.6, heads=7.9, arm=1.05),
          deck='Dragon', role='fusion', attribute='FIRE', type='Dragon', level=8, atk=3100, defense=2400, accent='#ff9a2e', range='melee', reach=4.0,
          lore='The wyrm still owed her a city, and she still owed it its scales; on the night both debts were paid, only one shadow left the ashes. '
               'It keeps the jaws shut when it walks, and those who have seen it say that something inside is smiling.')
m.budget = 120000
U = m.U
D0, D1, D2, D3 = '#560c18', '#a61922', '#de382e', '#ff7050'               # crimson, dark to light
HIDE0, HIDE1 = '#581524', '#962a36'                                       # the hide under the plates: a middle tone, never black
L0, L1, L2, L3 = '#1d1318', '#35242c', '#5a4350', '#8a6f7c'               # cooled lava
G0, G1, G2 = '#a8641c', '#f2b63e', '#ffe39a'                              # warm gold
F0, F1, F2, F3 = '#c8281a', '#ff6a1c', '#ffb52e', '#ffe9a0'               # fire
BONE0, BONE1 = '#d8a878', '#fff0d2'
VOID = '#12060a'
EDGE = '#ff8c3c'                                                          # the bright end of a scale: ember, not gold, so it stays warm in the shade
GF, GH = 'glow:#ff7a22', 'glow:#ffd06a'
SIDES = ((1, '.L'), (-1, '.R'))
V = lambda x, y, z: A(x, y, z) * U
HC = m.HC
hv = lambda x, y, z: HC + A(x, y, z) * U                                  # a place on the head, in heads from its middle
DRAFT = '--draft' in sys.argv


# ---------------------------------------------------------------- a baked surface of our own: dragon scales in even rows
def _drake(p):
    u, v = p.x * (1 / .078), p.z * (-1 / .058)
    odd = (v * .5).frac().step(.4995, .5005)
    f = v.frac()
    a = ((u + odd * .5).frac() - .5) * 2
    b = ((u + odd * .5 + .5).frac() - .5) * 2
    d0, d1 = f - a * a, f + 1.0 - b * b
    on = d0.step(-.05, .05)
    d = d0 * on + d1 * (1.0 - on)                                          # 0 at the free edge of a scale, 2 deep under the next one
    edge, deep = d.step(.30, .0), d.step(.55, 1.75)
    return 1.0 - d * .45, 1.02 + edge * .34 - deep * .58, .0026


def _plate(p):
    r, tone, amp = _drake(p)
    return r * 0.0, 1.0 + (tone - 1.0) * .52, .0001                        # on armour the same scales are only drawn: relief would break up the painted highlights


forge.SURFACES.update(drake=_drake, plate=_plate)
forge.CALM.update(drake=(1.0, .75), plate=(1.0, 0.0))


def put(g, bone, mirror=False):
    """Add a part to a bone (and its twin to the other side)."""
    m.add(g, bone)
    if mirror:
        h = g.mirrored()
        m.add(h, bone.replace('.L', '.R'))
    return g


def wput(g, w, mirror=False):
    """Add a part with exact weights {bone: number or array}."""
    g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(g.v)).copy() for b, x in w.items()}, 0)
    m.add(g)
    if mirror:
        m.add(g.mirrored() if False else mir_(g))


def mir_(g):
    h = g.copy()
    h.v[:, 0] *= -1
    h.f = [q[::-1] for q in h.f]
    h.w = ('map', {(b[:-2] + ('.R' if b.endswith('.L') else '.L') if b[-2:] in ('.L', '.R') else b): x for b, x in g.w[1].items()}, 0)
    return h


def blend(s, t0, w):
    return s * (1 - w) + t0 * w


def scale_(o, d, n, L, W, bend=8, cols=(D0, D1, D2), edge=EDGE, thick=.030, cup=-.24, shape=(12, .45, .60, .55), sides=14, curl=10, crest=.012, size=1.0, rimw=.062, plain=False):
    """One great dragon scale: dark at the root, bright at the free end, a glowing rim, small scales baked into it. Lengths in heads."""
    g = petal(o, d, n, L * U, W * U, bend, bud(*shape), thick * U, cup, sides, curl, crest * U)
    tone(g, [(0, cols[0]), (.40, cols[1]), (1, cols[2])], cols[0], edge, rimw, None)
    return (g if plain else g.surface('plate', size)).use('bone')


def horn_(P, r, cols=(L0, L1, '#9a4a36', '#ffb27a'), sides=14, res=8, rings_=True, at=(0, .45, .78, 1), tip=.012, fine=62):
    """A horn along P: a thick root, soft growth rings, a round tip. P in metres, r in heads."""
    f = spline(np.asarray(P, float), res)
    q = np.linspace(0, 1, len(f))
    k = 1 + (.045 * np.clip(cos(q * fine), -.2, 1) * smoothstep(q, .08, .2) * smoothstep(q, .85, .6) if rings_ else 0 * q)
    g = tube(f, U * (r * (1 - q ** 1.6) + tip) * k, sides, 1, sharp=180)
    t = np.concatenate([np.repeat(q, sides)]) if len(g.v) == len(f) * sides else np.clip(near_t(g.v, f), 0, 1)
    g.col[:, :3] = ramp(list(zip(at, cols)), t)
    return g.use('bone'), f


def near_t(v, f):
    """Where along the curve f each point lies, 0..1."""
    d = ((v[:, None] - f[None]) ** 2).sum(-1)
    return d.argmin(1) / (len(f) - 1)


def band(at, d, r0, h=.05, seg=18, face=UP, col=G1):
    """A rolled gold ring of inner radius r0 (heads) round the axis d."""
    return _stitch([np.stack([r * r0 * U * cos(an_ := np.linspace(0, 2 * pi, seg, endpoint=False)), r * r0 * U * sin(an_), np.full(seg, z * h * U)], 1) for r, z in ((.95, -1), (1.24, -.72), (1.24, .72), (.95, 1))], False, 180).aim(at, d, face).paint(col).use('metal')


def ember(o, n, r0, tall=1.0, claws=0, up=UP, seg=22):
    """A burning stone in a rolled gold setting; claws: that many round ones hold it."""
    n = unit(n); u_ = unit(up - n * (up @ n)); sd = np.cross(u_, n); R = r0 * U
    def oval_(g):
        g.v = g.v + np.outer(((g.v - o) @ u_) * (tall - 1), u_)
        return g
    a = lathe([(1.02 * R, -.5 * R), (1.34 * R, -.40 * R), (1.44 * R, 0), (1.30 * R, .27 * R), (1.08 * R, .26 * R), (.96 * R, .05 * R)], seg, 1, 180).aim(o, n, u_).paint(G1).use('metal')
    b = lathe([(1.03 * R, .0 * R), (.92 * R, .38 * R), (.60 * R, .66 * R), (.25 * R, .76 * R), (0, .78 * R)], seg, 1, 180).aim(o, n, u_)
    k, s_ = (b.v - o) @ u_ / R, (b.v - o) @ sd / R
    b.col[:, :3] = ramp([(0, F3), (.45, F2), (.85, F1), (1.1, F0)], np.hypot(k + .15, s_))
    out = [oval_(a), oval_(b.use(GF))]
    for i in range(claws):
        t = 2 * pi * (i + .5) / claws
        d = u_ * cos(t) * tall + sd * sin(t); e = unit(d)
        P = np.array([o + d * R * 1.40 + e * R * .30 - n * .20 * R, o + d * R * 1.38 + e * R * .10 + n * .40 * R, o + d * R * 1.08 + n * .82 * R, o + d * R * .74 + n * .90 * R])
        g = rod(P, np.array([.34, .30, .20, .07]) * R, 8, 3); g.col[:, :3] = ramp([(0, G0), (.5, G1), (1, G2)], near_t(g.v, spline(P, 8)))
        out.append(g.use('metal'))
    return out


class Lay:
    """Colour and scale map of a shell: called with the body coordinates it gives the colour; `grid` gives the place in the scale pattern."""
    def __init__(s, col, grid=None, size=1.0):
        s.col, s.grid, s.size = col, grid, size


_paint0 = m._paint


def _paint(g, c, col):
    if isinstance(col, Lay):
        _paint0(g, c, col.col)
        if col.grid:
            x, z = col.grid(c)
            g.p0 = np.stack([x, 0 * x, z], 1)
            g.surface('plate' if g.mat == 'bone' else 'drake', col.size)
        return g
    return _paint0(g, c, col)


m._paint = _paint
SC = m.S / 100                                                            # body centimetres -> metres of the monster


def round_limb(c, arm):
    """Coordinates round a limb, for the scale pattern: across (whole rows close without a seam), along."""
    a, e = (m.J['shoulder'], m.J['wrist']) if arm else (m.J['thigh'], m.J['ankle'])
    d = unit(e - a); f = unit(FRONT - d * (FRONT @ d)); s_ = np.cross(d, f)
    P = np.stack([c.ax, c.y, c.z], 1) / 100 - a
    an = np.arctan2(P @ s_, P @ f)
    return an / (2 * pi) * (.078 * (12 if arm else 16)), (P @ d) * m.S


def round_trunk(c):
    return np.arctan2(c.x, -(c.y - 1.5)) / (2 * pi) * .078 * 30, -c.z * SC


seen = lambda c: np.arctan2(c.x * c.q - 8.5, -c.y)                        # round the shin, 0 in front

m.hands(left=58, right=228)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the grip lies where the closed fingers really meet

# ================================================================ the hide: one skin of small scales from neck to soles
hide = lambda c: ramp([(0, HIDE0), (1, HIDE1)], .5 + .5 * cos((c.z - 60) / 22))
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37, hi(c.arm + 1.2, c.leg + 2.5)), .008, Lay(hide, lambda c: tuple(np.where(c.arm > c.leg, x, y) for x, y in zip(round_limb(c, True), round_limb(c, False)))), None, mat='skin', relax=1)
m.shell(lambda c: lo(c.headless, 140.4 - c.z, c.trunk + 1.5, hi(98.5 - c.z, c.z - 128, (c.ax - 9.5) * (c.z > 116))), .007, Lay(hide, round_trunk), None, mat='skin', relax=1)

# ================================================================ trunk: a breast like a dragon's, a belly of broad scutes
bust = lambda c: 137.6 - c.z - .030 * np.maximum(c.ax - 5.5, 0) ** 1.9
crim = lambda z0, z1, k=1.0: (lambda c: ramp([(0, D0), (.45, D1), (1, D2)], (c.z - z0) / (z1 - z0)))
breast = lambda c: lo(c.z - 110.0 + .42 * np.maximum(10 - c.ax, 0) * (c.y < 2) - .10 * c.ax, bust(c), c.trunk + 1)
m.shell(breast, .052, Lay(crim(104, 131), round_trunk, 1.25), G1, mat='bone', relax=34, trim_r=.016,
        lift=lambda c: (.070 * np.exp(-((c.ax - 7.4) / 5.2) ** 2 - ((c.z - 121.5) / 6.5) ** 2) + .035 * np.exp(-(c.ax / 3.2) ** 2)) * (c.y < 0) * smoothstep(c.z, 108, 116))
NL = 44
for j in range(4):                                                       # four lames round the waist, one under the other; in front they turn into belly scutes
    aa = np.linspace(0, 2 * pi, NL, endpoint=False)
    dip = -2.1 * np.maximum(cos(aa), 0) ** 3
    z_ = 97.2 + 4.3 * j
    row = lambda h, o: m.torso(aa, z_ + h + dip, o * U)
    bul = .026 * np.exp(-(((aa + pi) % (2 * pi) - pi) / .46) ** 2)
    rows = [row(h, o + bul) for h, o in ((5.6, .012), (4.2, .046), (2.3, .080), (.6, .092), (-.1, .080), (-.35, .040))]
    g = _stitch(rows, False, 180)
    k_, a_ = np.repeat([0, .2, .55, .9, 1, .2], NL), np.tile((aa + pi) % (2 * pi) - pi, 6)
    g.col[:, :3] = ramp([(0, D0), (.6, D1), (1, D2)], k_)
    g.tint(L1, smoothstep(np.abs(a_), .62, .50)); g.tint(L3, smoothstep(np.abs(a_), .58, .46) * smoothstep(k_, .3, 1) * .55)
    w = float(smoothstep(z_, 95, 110))
    W_ = {'hips': .75 * (1 - w), 'spine': .25 + .35 * w, 'chest': .40 * w}
    wput(g.use('bone'), W_)
    fr = np.linspace(-.54, .54, 18); P_ = m.torso(fr, z_ - .15 - 2.1 * cos(fr) ** 3, (.094 + .026 * np.exp(-(fr / .46) ** 2)) * U)
    wput(cord(P_, np.stack([sin(fr), -cos(fr), 0 * fr], 1), .017 * U * np.minimum(1, 6 * (1 - np.abs(fr) / .54) + .25), .8, False, None, F2, 6, GF), W_)      # a line of heat under each scute
s0 = m.spot(0, 120.8)                                                    # the furnace: an ember set into a dark column of scutes that runs from the collar down to the belly
hn = unit(s0[1] * [0, 1, .4]); HO_ = s0[0] + hn * .150 * U
for z, L, W, o_ in ((138.4, .50, .40, .085), (133.6, .62, .52, .105), (117.0, .56, .56, .085)):
    p_, n_, _ = m.spot(0, z)
    p2, _, _ = m.spot(0, z - 7)
    d = unit((p2 - p_) * [0, 1, 1]); n_ = unit(n_ * [0, 1, 1]); n_ = unit(n_ - d * (n_ @ d))
    put(scale_(p_ + n_ * o_ * U, unit(d + n_ * .05), n_, L, W, 0, (L0, L1, L2), EDGE, .036, -.22, (13, .62, .45, .50), 18, 4, .030, plain=True, rimw=.08), 'chest')
for g in ember(HO_, hn, .185, 1.16, seg=30):
    put(g, 'chest')
put(ring(1, .075, 36, 8).scale(.350 * U, .350 * 1.12 * U, .30 * U).aim(HO_ - hn * .055 * U, hn, UP).paint(G1).use('metal'), 'chest')       # a second, thinner ring round it
m.draw([(3.9, 132.6), (5.6, 129.2), (8.4, 126.6), (13.0, 125.0)], off=.092, r=.012, col=G1, mirror=True)
aa = np.linspace(.40, 1.66, 22)                                           # under the breast its scales stand free, their roots under a gold edge
for q in (1, -1):
    for a_ in (.54, .85, 1.16, 1.47):
        o, o1 = m.torso(np.array([q * a_] * 2), np.array([118.6, 113.6]), np.array([.050, .074]) * U)
        r_ = unit(A(sin(q * a_), -cos(a_), 0)); d = unit(o1 - o); r_ = unit(r_ - d * (r_ @ d))
        wput(scale_(o, unit(d + r_ * .07), r_, .50, .46, 4, (D0, D1, D2), EDGE, .028, -.26, (10, .55, .55, .62), 12, 6, .016, plain=True, rimw=.09), {'chest': 1.0})
    P = m.torso(q * aa, 117.9 + .5 * sin(5 * aa), .090 * U); N = np.stack([q * sin(aa), -cos(aa), 0 * aa], 1)
    wput(cord(P, N, .021 * U * np.minimum(1, .4 + 5 * np.minimum(np.linspace(0, 1, 22), 1 - np.linspace(0, 1, 22))), .8, False, None, G1, 7), {'chest': 1.0})
zw = lambda z: m.M(np.stack([0 * z, 0 * z, z / 100], -1))[..., 2]
a = np.linspace(0, 2 * pi, 44, endpoint=False)
for i in range(2):                                                       # two collars from the breast up to the jaw
    z1, z0 = 140.4 - 2.6 * i, 135.4 - 2.8 * i
    r1, r0 = .28 + .085 * i, .41 + .135 * i
    dp = 2.6 * i * np.maximum(cos(a), 0) ** 5 + 1.6 * i * np.abs(sin(a)) ** 2
    rows = []
    for q, o in ((0, -.02), (0, .012), (.12, .026), (.5, .020), (.9, .026), (1.0, .012), (1.0, -.02)):
        r = r1 + (r0 - r1) * q ** 1.3 + o
        rows.append(np.stack([r * 1.12 * sin(a) * U, m.P['neck'][1] + .02 * U * (1 - q) - (r * .92 + .05 * q * i * np.maximum(cos(a), 0) ** 5) * cos(a) * U, zw(z1 + (z0 - z1) * q - dp * q)], 1))
    g = rings(rows); g.col[:, :3] = ramp([(0, D0), (1, D2)], np.repeat([0, .3, .5, .6, .9, 1, 0], 44))
    w = .25 + .55 * i
    wput(g.use('bone'), {'chest': w, 'neck': 1 - w})
    wput(cord(rows[5], np.stack([sin(a), -cos(a), 0 * a + .2], 1), .015 * U, 1, True, None, G1), {'chest': w, 'neck': 1 - w})

# ================================================================ the dragon's head is the helmet
def skull_(stations, res=5, cross=3):
    """A solid through half cross-sections, smooth both ways: [(y, [(x, z) from bottom centre to top centre])] in heads from the middle of the head."""
    y = np.array([s[0] for s in stations], float); half = np.array([s[1] for s in stations], float)
    st = spline(np.concatenate([y[:, None], half.reshape(len(y), -1)], 1), res)
    R = []
    for r in st:
        h = spline(r[1:].reshape(-1, 2), cross); h[:, 0] = np.maximum(h[:, 0], 0)
        full = np.vstack([h, (h[1:-1] * (-1, 1))[::-1]])
        R.append(HC + np.stack([full[:, 0], np.full(len(full), r[0]), full[:, 1]], 1) * U)
    g = _stitch(R, True, 180)
    n = len(R[0])
    g.ring = np.concatenate([np.tile(np.minimum(np.arange(n), n - np.arange(n)) / (n / 2), len(R)), [0, 0]])       # 0 at the bottom, 1 on top
    g.y = (g.v[:, 1] - HC[1]) / U
    return g


#          palate     inner lip     lip           cheek        temple       brow edge    crown        top
UPPER = [(.60, [(0, .02), (.05, .02), (.10, .05), (.12, .12), (.12, .20), (.10, .27), (.05, .31), (0, .32)]),
         (.50, [(0, -.12), (.14, -.12), (.26, -.10), (.32, .04), (.31, .20), (.26, .34), (.14, .43), (0, .46)]),
         (.25, [(0, -.10), (.20, -.10), (.38, -.12), (.455, .03), (.44, .22), (.36, .40), (.19, .53), (0, .57)]),
         (.00, [(0, .02), (.24, .00), (.415, -.06), (.485, .07), (.46, .24), (.375, .42), (.19, .55), (0, .595)]),
         (-.24, [(0, .09), (.24, .08), (.405, .055), (.465, .12), (.425, .25), (.365, .395), (.18, .505), (0, .545)]),
         (-.44, [(0, .09), (.20, .09), (.325, .085), (.365, .14), (.315, .23), (.275, .325), (.14, .415), (0, .45)]),
         (-.62, [(0, .05), (.14, .045), (.225, .035), (.255, .11), (.215, .185), (.170, .245), (.09, .310), (0, .335)]),
         (-.80, [(0, .01), (.12, .000), (.185, -.015), (.210, .055), (.185, .125), (.135, .180), (.07, .228), (0, .245)]),
         (-.94, [(0, -.03), (.10, -.050), (.150, -.065), (.170, .005), (.155, .085), (.115, .150), (.06, .185), (0, .185)]),
         (-1.02, [(0, -.03), (.05, -.05), (.085, -.055), (.100, .005), (.090, .060), (.065, .100), (.03, .115), (0, .118)])]
#          under      under side    side          lip          inner lip    floor
LOWER = [(.14, [(0, -.50), (.18, -.49), (.33, -.38), (.36, -.20), (.27, -.18), (0, -.20)]),
         (-.06, [(0, -.59), (.20, -.57), (.37, -.42), (.405, -.225), (.30, -.215), (0, -.27)]),
         (-.26, [(0, -.62), (.19, -.60), (.345, -.44), (.385, -.225), (.28, -.215), (0, -.28)]),
         (-.46, [(0, -.59), (.15, -.56), (.265, -.42), (.300, -.205), (.21, -.195), (0, -.25)]),
         (-.64, [(0, -.50), (.12, -.475), (.200, -.37), (.225, -.195), (.15, -.185), (0, -.22)]),
         (-.80, [(0, -.43), (.09, -.41), (.155, -.325), (.175, -.205), (.11, -.195), (0, -.22)]),
         (-.90, [(0, -.37), (.045, -.36), (.080, -.30), (.090, -.225), (.055, -.215), (0, -.23)])]
m.bone('jaw', HC + V(0, .10, -.16), HC + V(0, -.80, -.30), 'head')
g = skull_(UPPER)
g.col[:, :3] = ramp([(0, D0), (.45, D1), (1, D2)], g.ring)
g.tint(D3, .35 * smoothstep(g.ring, .8, 1) * smoothstep(-g.y, .3, .9)); g.tint(VOID, smoothstep(g.ring, .30, .22) * smoothstep(-g.y, -.1, .0))
put(g.use('bone'), 'head')
g = skull_(LOWER)
g.col[:, :3] = ramp([(0, D0), (.5, D1), (1, D2)], g.ring * 1.35)
g.tint(L1, smoothstep(g.ring, .30, .18) * .9)
g.tint(VOID, smoothstep(g.ring, .74, .82))
put(g.use('bone'), 'jaw')


def edge_(table, k, y):
    t = sorted(table)
    return A(np.interp(y, [q[0] for q in t], [q[1][k][0] for q in t]), y, np.interp(y, [q[0] for q in t], [q[1][k][1] for q in t]))


g = rings([m.skull(np.linspace(-pi, pi, 28, endpoint=False), e, -.010 * U) for e in np.linspace(-1.2, 1.0, 14)], True)
put(g.paint(VOID).use('cloth').surface('smooth', 0, 0), 'head')           # the dark inside
k = np.linspace(0, 1, 9)                                                 # and the throat between the teeth, with a breath of ember in it
g = tube([hv(0, y, -.09) for y in (-.88, -.74, -.58, -.42, -.24)], np.array([(.035, .06), (.075, .085), (.105, .10), (.15, .12), (.20, .13)]) * U, 14, 3, sharp=180)
g.col[:, :3] = ramp([(0, '#3a0c0a'), (1, VOID)], np.abs(g.v[:, 2] - hv(0, 0, -.09)[2]) / (.10 * U)); put(g.use('cloth').surface('smooth', 0, 0), 'head')
m.eyes('#ffc83a', x=.258, z=-.085, w=.118, h=.056, slant=.46, lift=.050)
for table, k, bone, sg, ys in ((UPPER, 2, 'head', -1, np.linspace(-.985, .02, 24)), (LOWER, 3, 'jaw', 1, np.linspace(-.875, .0, 22))):
    for q in (1, -1):                                                     # gold runs along both lips
        P = np.array([HC + (edge_(table, k, y) * [q, 1, 1] + A(q * .012, 0, sg * .004)) * U for y in ys])
        put(cord(P, A(q, -.3, sg * .4), .017 * U, .9, False, None, G1, 8), bone)
TEETH = [(UPPER, 1.7, 'head', -1, ((-.950, .215, .043), (-.80, .13, .034), (-.645, .185, .040), (-.50, .11, .031), (-.06, .10, .030))),
         (LOWER, 3.4, 'jaw', 1, ((-.850, .15, .036), (-.725, .175, .038), (-.575, .12, .032), (-.13, .10, .030)))]
for table, k, bone, sg, row in TEETH:                                     # teeth that lock into each other
    for y, L, r in row:
        a_, b_ = edge_(table, int(k), y), edge_(table, int(k) + 1, y); p = a_ + (b_ - a_) * (k % 1)
        P = [HC + (p + A(0, 0, -sg * .03)) * U, HC + (p + A(.004, -.010, sg * L * .5)) * U, HC + (p + A(-.012, -.002, sg * L)) * U]
        put(rod(P, np.array([r, r * .80, .009]) * U, 7, 3).grad(BONE0, BONE1, (0, 0, sg)).use('bone'), bone, True)


from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def tree_(g):
    return BVHTree.FromPolygons([tuple(v) for v in g.v], [tuple(int(i) for i in f) for f in g.f])


UT, LT_ = tree_(skull_(UPPER)), tree_(skull_(LOWER))


def on_(t, x, y, z, off=0.0):
    """The nearest place on the skull (or jaw) to x, y, z in heads: point and normal."""
    p, n, _, _ = t.find_nearest(Vector(hv(x, y, z))); n = np.array(n); p = np.array(p)
    n = n if n @ (p - hv(0, y, .1)) > 0 else -n
    return p + n * off * U, n


for k, (y, z, L, W) in enumerate(((-.90, .20, .30, .17), (-.74, .27, .38, .235), (-.55, .38, .46, .31), (-.32, .51, .54, .40), (-.05, .60, .60, .47), (.24, .57, .62, .48), (.45, .49, .60, .46))):
    p, n = on_(UT, 0, y, z)                                               # a crest of plates from the nose over the crown to the nape
    p2, _ = on_(UT, 0, y + .16, z + (.06 if y < -.2 else -.04))
    d = unit(p2 - p)
    put(scale_(p - d * .05 * U + n * .004 * U, unit(d + n * (.12 + .035 * k)), n, L, W, 6, (D0, D1, D2), EDGE, .034, -.40, (12, .55, .55, .50), 16, 6, .040, plain=True, rimw=.09), 'head')
for k, (x, y, z, L, W) in enumerate(((0, .58, .34, .56, .46), (.20, .50, .30, .50, .36), (0, .57, .12, .56, .50), (.22, .48, .06, .52, .40))):      # and on down the back of the head
    p, n = on_(UT, x, y, z)
    d = unit(A(x * .25, .10, -1)); d = unit(d - n * (d @ n))
    put(scale_(p - d * .08 * U + n * .004 * U, unit(d + n * .20), n, L, W, 6, (D0, D1, D2), EDGE, .032, -.40, (11, .55, .55, .50), 14, 8, .024, plain=True, rimw=.09), 'head', x > 0)
h, f_ = horn_([hv(0, -.955, .13), hv(0, -.985, .21), hv(0, -.965, .31), hv(0, -.90, .40)], .052, (L1, L1, '#a8583c', '#ffc890'), 12, 6, False, tip=.014)
put(h, 'head')
for q in (1,):
    # the brow: one heavy ridge from the muzzle over the shut eye back to the horn
    P = [hv(.085, -.74, .235), hv(.155, -.60, .295), hv(.255, -.42, .375), hv(.350, -.20, .445), hv(.420, .04, .480), hv(.455, .26, .50)]
    g = tube(np.array(P), np.array([.018, .042, .064, .078, .080, .050]) * U, 14, 7, sharp=180)
    t = near_t(g.v, spline(np.array(P), 12)); g.col[:, :3] = ramp([(0, D1), (.4, D0), (1, L1)], t)
    put(g.use('bone'), 'head', True)
    Q = spline(np.array(P), 8)[4:-8]; N = np.array([unit(A(.75, -.45, .35))] * len(Q))
    put(cord(Q + N * np.interp(np.linspace(0, 1, len(Q)), [0, .4, 1], [.034, .066, .078])[:, None] * U, N, .013 * U, .8, False, None, G1, 6), 'head', True)
    e0, e1 = on_(UT, .335, -.470, .275), on_(UT, .455, -.080, .335)       # the dragon's own eye is shut: a long lid under the brow, a line of ember where it closes
    n = unit(e0[1] + e1[1]); e_ = unit(e1[0] - e0[0]); n = unit(n - e_ * (n @ e_)); u_ = np.cross(n, e_); u_ = u_ if u_[2] > 0 else -u_
    k = np.linspace(0, 1, 13); mid = [on_(UT, *((q_ - HC) / U)) for q_ in (e0[0] + np.outer(k, e1[0] - e0[0]) + n * .02 * U)]
    P = np.array([q_[0] for q_ in mid]); N = np.array([q_[1] for q_ in mid])
    g = sweep(P + N * .004 * U + u_ * .012 * U, N, .078 * U * sin(np.linspace(.25, pi - .12, 13)) ** .7, .042 * U * sin(np.linspace(.3, pi - .15, 13)) ** .6, 0, 14)
    put(g.grad(D0, D1, 'z').use('bone'), 'head', True)
    lw = P + N * .026 * U - u_ * .060 * U * sin(np.linspace(.25, pi - .12, 13))[:, None] ** .7
    put(cord(lw, N, .015 * U * sin(np.linspace(.3, pi - .1, 13)) ** .7, 1, False, None, F1, 7, GF), 'head', True)
    k = np.linspace(-.80, -.16, 13); M_ = [on_(UT, x, y, z) for x, y, z in zip(np.interp(k, [-.8, -.44, -.16], [.22, .36, .46]), k, np.interp(k, [-.80, -.6, -.44, -.16], [.085, .13, .185, .165]))]
    P, N = np.array([q_[0] for q_ in M_]), np.array([q_[1] for q_ in M_])       # a long plate along the lip
    g = sweep(P + N * .008 * U, N, .062 * U * sin(np.linspace(.35, pi - .2, 13)) ** .6, .020 * U, -.10, 12); g.col[:, :3] = ramp([(0, D2), (1, D0)], g.t); g.tint(G1, smoothstep(np.abs(g.u), .74, .90))
    put(g.use('bone'), 'head', True)
    for k, (y, z, L, W) in enumerate(((-.60, -.36, .40, .23), (-.38, -.42, .46, .29), (-.14, -.42, .52, .34))):      # scales along the jaw
        p_, n = on_(LT_, .4, y, z); p2, _ = on_(LT_, .4, y + .12, z + .015)
        d = unit(p2 - p_)
        put(scale_(p_ - d * .06 * U + n * .006 * U, unit(d + n * .16), n, L, W, 6, (D0, D1, D2), EDGE, .030, -.34, (10, .5, .5, .5), 12, 8, .014, plain=True, rimw=.10), 'jaw', True)
    o, n = on_(UT, .115, -.945, .085)                                     # nostril
    put(ring(1, .34, 18, 8).scale(.036 * U, .024 * U, .026 * U).aim(o, n, A(0, 1, .5)).paint(D0).use('bone'), 'head', True)
    put(ball((.034 * U, .021 * U, .014 * U), 14, 8).aim(o, n, A(0, 1, .5)).paint(F1).use(GF), 'head', True)
    # the crown of horns
    for (bx, by, bz_), way, r, sd_, nr_ in (
            ((.31, .12, .44), ((.10, .16, .16), (.26, .52, .34), (.36, 1.02, .50), (.33, 1.46, .86), (.24, 1.62, 1.22)), .148, 16, (2, 9)),
            ((.42, .24, .20), ((.12, .16, .04), (.28, .48, .12), (.36, .86, .24), (.34, 1.10, .46)), .092, 12, (2,)),
            ((.42, .22, -.06), ((.10, .14, -.03), (.22, .40, -.05), (.28, .68, .03), (.27, .86, .16)), .068, 11, (2,))):
        P = [hv(bx, by, bz_)] + [hv(bx + x, by + y, bz_ + z) for x, y, z in way]
        h, f_ = horn_(P, r, sides=sd_ - 2, res=6 if r > .1 else 4, rings_=r > .1, fine=46, tip=.016)
        put(h, 'head', True)
        for i in nr_:
            put(band(f_[i], unit(f_[i + 1] - f_[i - 1]), r * (1.0 - .16 * (i > 5)), .045, 16, A(1, 0, 0)), 'head', True)
    # cheek: a round shield over the hinge, a frill of three scales behind it
    for (y, z), (dy, dz), L, W in (((.26, -.30), (.80, -.55), .56, .34), ((.24, -.10), (.95, -.12), .64, .38), ((.02, .02), (.86, -.42), .66, .52)):
        o = hv(.445 if y > .1 else .470, y - .10, z)
        put(scale_(o, unit(A(.24, dy, dz)), A(1, -.18, .05), L, W, 4, (D0, D1, D2), EDGE, .034, -.32, (13, .50, .50, .50), 16, 12, .016, size=.8), 'head', True)
    o = hv(.488, -.02, -.06)
    for g in ember(o + A(.02, 0, 0), A(1, -.25, .05), .062, 1.0, 0):
        put(g, 'head', True)
    h, _ = horn_([hv(.20, -.30, -.56), hv(.225, -.22, -.64), hv(.24, -.06, -.70)], .060, (D0, D0, '#a8583c', '#ffc890'), 10, 5, False, tip=.014)      # small horns under the jaw
    put(h, 'jaw', True)
h, _ = horn_([hv(0, -.78, -.40), hv(0, -.82, -.50), hv(0, -.74, -.62)], .062, (D0, D0, '#a8583c', '#ffc890'), 10, 5, False, tip=.016)
put(h, 'jaw')

# ================================================================ the wings: directions first, then bones, then skin
rootW = A(.165, .245, 2.47) / 3.14 * m.H
LARM, LFIN = (.70, .84), ((.62, .58, .52), (.76, .70, .64), (.96, .90, .80), (.94, .88, .78))
N3 = lambda M: M / (np.linalg.norm(M, axis=-1, keepdims=True) + 1e-12)


def form(arm, base, tip, follow=.35, over=0.0):
    """One way to hold the left wing: directions of the two arm bones, of the four fingers at the root and at the tip; over: so far the right wing lies in front of the left."""
    out = [N3(A(*d)) for d in arm]
    for i in range(4):
        a, b = N3(A(*base[i])), N3(A(*tip[i])); c = N3(a + b)
        out += [a, c, b]
    return dict(d=np.array(out), follow=follow, over=over)


FORM = dict(
    cape=form(((.50, .46, .73), (.56, -.12, .82)),                        # at rest: high wrists, the fingers fall like a cape
              ((.90, .08, .16), (.80, .14, -.38), (.52, .16, -.80), (.16, .14, -.96)),
              ((.40, .10, -.90), (.16, .02, -.98), (-.02, -.04, -.99), (-.14, -.06, -.98))),
    cape2=form(((.55, .46, .70), (.60, -.16, .78)),                       # and a breath wider
               ((.94, .02, .24), (.84, .08, -.32), (.56, .10, -.78), (.20, .10, -.97)),
               ((.52, .00, -.86), (.27, -.06, -.96), (.07, -.10, -.99), (-.08, -.10, -.99))),
    spread=form(((0.50, 0.50, 0.71), (0.50, 0.18, 0.85)),                     # how he stands: the wings high and swept back, a broad fan over and behind his neighbours
                ((0.62, 0.38, 0.68), (0.80, 0.50, 0.25), (0.64, 0.54, -0.50), (0.28, 0.40, -0.87)),
                ((0.58, 0.52, 0.52), (0.66, 0.66, -0.12), (0.36, 0.56, -0.72), (0.06, 0.36, -0.93))),
    spread2=form(((0.53, 0.48, 0.69), (0.53, 0.16, 0.83)),                    # and a breath wider
                 ((0.66, 0.35, 0.65), (0.84, 0.47, 0.22), (0.68, 0.51, -0.53), (0.32, 0.37, -0.90)),
                 ((0.63, 0.49, 0.49), (0.71, 0.63, -0.15), (0.41, 0.53, -0.75), (0.11, 0.33, -0.96))),
    up=form(((.42, .45, .80), (.62, .10, .78)),                           # lifted before the beat
            ((.62, .30, .72), (.88, .25, .40), (.95, .25, -.12), (.68, .30, -.66)),
            ((.72, .45, .52), (.86, .45, .16), (.80, .40, -.42), (.50, .35, -.78))),
    down=form(((.90, .05, -.05), (.82, -.42, -.36)),                      # beaten down and forward
              ((.70, -.55, -.46), (.60, -.22, -.76), (.42, .15, -.88), (.18, .42, -.88)),
              ((.50, -.35, -.78), (.35, .05, -.93), (.15, .40, -.90), (-.05, .60, -.80)), .5),
    swept=form(((.60, .66, .44), (.70, .42, -.10)),                       # laid back in the dive (seen from the body)
               ((.62, .28, -.74), (.46, .30, -.84), (.30, .32, -.90), (.12, .32, -.94)),
               ((.34, .32, -.88), (.20, .32, -.93), (.06, .32, -.95), (-.06, .30, -.95)), 1.0),
    wide=form(((.70, .38, .60), (.78, .0, .62)),                          # flung open
              ((.84, .02, .54), (.99, .10, .02), (.84, .20, -.50), (.44, .28, -.85)),
              ((.86, .28, .42), (.90, .32, -.28), (.60, .32, -.73), (.18, .28, -.94))),
    close=form(((.88, -.06, .46), (.20, -.96, .20)),                      # shut in front of him like two doors, one over the other
               ((-.80, -.40, -.42), (-.62, -.42, -.66), (-.32, -.36, -.88), (.10, -.12, -.98)),
               ((-.78, .05, -.62), (-.54, .02, -.84), (-.20, .08, -.98), (.02, .24, -.97)), .35, .16),
    egg=form(((.78, .10, .62), (.30, -.90, .30)),                         # wrapped round the kneeling body
             ((-.78, -.46, -.42), (-.62, -.44, -.65), (-.30, -.36, -.88), (.14, -.12, -.98)),
             ((-.68, .25, -.69), (-.50, .20, -.84), (-.18, .20, -.96), (.02, .30, -.95)), .25, .16))


def joints(d, root=rootW, floor=None):
    """Joint positions of the wing for its 14 directions: arm (3 points), four fingers (4 points each). What would go through the floor lies on it."""
    W1 = root + d[0] * LARM[0]; W2 = W1 + d[1] * LARM[1]
    F = []
    for i in range(4):
        P = [W2]
        for k in range(3):
            e = d[2 + 3 * i + k]
            if floor is not None and P[-1][2] + e[2] * LFIN[i][k] < floor:
                z = np.clip((floor - P[-1][2]) / LFIN[i][k], -.98, .98); xy = e[:2] + 1e-3
                e = A(*(xy / np.linalg.norm(xy) * np.sqrt(1 - z * z)), z); d[2 + 3 * i + k] = e
            P.append(P[-1] + e * LFIN[i][k])
        F.append(np.array(P))
    return np.array([root, W1, W2]), F


ARM0, FIN0 = joints(FORM['cape']['d'])
FLANK = np.array([rootW, rootW + A(-.02, .03, -.42), A(.15, .19, 1.70) / 3.14 * m.H])
m.bone('wing1.L', ARM0[0], ARM0[1], 'chest'); m.bone('wing2.L', ARM0[1], ARM0[2], 'wing1.L')
WN = ['wing1.L', 'wing2.L']
for i in range(4):
    par = 'wing2.L'
    for k in range(3):
        par = m.bone(f'f{i}{k}.L', FIN0[i][k], FIN0[i][k + 1], par); WN.append(par)
for b in WN:
    h_, t_, p_ = m.bones[b]
    m.bone(b[:-2] + '.R', h_ * [-1, 1, 1], t_ * [-1, 1, 1], p_[:-2] + '.R' if p_.endswith('.L') else p_)

NAMES = [f'f{i}{k}.L' for i in range(4) for k in range(3)] + ['wing1.L', 'wing2.L', 'chest', 'spine', 'hips']
RIB = []
for i in range(4):
    c = spline(FIN0[i], 16); RIB.append((c, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])))
c = spline(FLANK, 16); RIB.append((c, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])))
ARMC = spline(ARM0, 16)


def rib_at(i, u):
    c, d = RIB[i]
    return np.stack([np.interp(np.asarray(u, float) * d[-1], d, c[:, j]) for j in range(3)], -1)


def soft3(x):
    """Weights of three bones in a row at x = 0..3."""
    a, b = smoothstep(x, .72, 1.28), smoothstep(x, 1.72, 2.28)
    return np.stack([1 - a, a * (1 - b), a * b], -1)


def rib_w(i, u):
    """Weights along rib i at u: rows of NAMES."""
    u = np.atleast_1d(np.asarray(u, float)); w = np.zeros((len(u), len(NAMES)))
    if i < 4:
        L = np.cumsum((0,) + LFIN[i]) / sum(LFIN[i]); x = np.interp(u, L, [0, 1, 2, 3])
        w[:, 3 * i:3 * i + 3] = soft3(x)
    else:
        a, b = smoothstep(u, .25, .55), smoothstep(u, .65, .95)
        w[:, NAMES.index('chest')], w[:, NAMES.index('spine')], w[:, NAMES.index('hips')] = 1 - a, a * (1 - b), a * b
    return w


CR, RO = 16, 21                                                           # columns in a panel, rows from the root to the hem
UU = 1 - (1 - np.linspace(0, 1, RO)) ** 1.15
SCAL = (.17, .19, .21, .26)


def skin_at(i, t, u, o=0.0):
    """Point and weights of the membrane in panel i, t across it (0..1), u from the root to the hem; o lifts it to the outer (back) side."""
    u = np.asarray(u, float)
    k = u * (1 - SCAL[i] * sin(pi * t) ** .85)
    p = rib_at(i, k) * (1 - t) + rib_at(i + 1, k) * t
    w = rib_w(i, k) * (1 - t) + rib_w(i + 1, k) * t
    if i == 3:                                                            # the last panel hangs from the arm itself
        j = np.interp(t, [0, 1], [len(ARMC) - 1, 0])
        q = np.array([np.interp(j, np.arange(len(ARMC)), ARMC[:, x]) for x in range(3)])
        p = p + np.outer((1 - k) ** 2.2, q - (rib_at(3, 0.) * (1 - t) + rib_at(4, 0.) * t))
        e = ((1 - k) ** 2.2)[:, None]
        wa = np.zeros(len(NAMES)); s_ = j / (len(ARMC) - 1) * 2
        v_ = smoothstep(s_, .75, 1.25); wa[NAMES.index('wing2.L')] = v_; wa[NAMES.index('wing1.L')] = (1 - v_) * smoothstep(s_, 0, .25); wa[NAMES.index('chest')] = 1 - wa.sum()
        w = w * (1 - e) + wa * e
    fold = .150 * sin(pi * t) ** .8 * sin(pi * np.minimum(k * .92 + .04, 1)) + .044 * sin(3 * pi * t) * smoothstep(k, .15, .9) * (1 if i < 3 else .7)
    return p, w, fold + o


def out_dir(i, t):
    """Direction out of the panel (the back of the wing)."""
    a = rib_at(i, .6) - rib_at(i, .1); b = rib_at(min(i + 1, 4), .6) - rib_at(i, .6)
    n = unit(np.cross(a, b)); return n if n[1] > 0 else -n


TT = np.interp(np.arange(CR + 1) / CR, np.linspace(0, 1, 60), .45 * np.linspace(0, 1, 60) + .55 * (1 - cos(pi * np.linspace(0, 1, 60))) / 2)      # closer beside the ribs, where the hem turns
COLT = [(i, TT[k]) for i in range(4) for k in range(CR)] + [(3, 1.0)]
ND = []
for i, t in COLT:                                                         # the direction turns smoothly from panel to panel
    x = i + t; j0 = int(np.clip(np.floor(x - .5), 0, 3)); j1 = min(j0 + 1, 3); r = np.clip(x - .5 - j0, 0, 1)
    ND.append(unit(out_dir(j0, 0) * (1 - r) + out_dir(j1, 0) * r))
TH = .0085
QQ, WW = [], []
for (i, t), n in zip(COLT, ND):
    p, w, f = skin_at(i, t, UU); QQ.append(p + np.outer(f, n)); WW.append(w)
QQ, WW = np.array(QQ), np.array(WW)                                       # columns x rows x 3
_i = np.arange(QQ.shape[0] * QQ.shape[1]).reshape(QQ.shape[:2])
_g = Geo(QQ.reshape(-1, 3), [(_i[a, b], _i[a, b + 1], _i[a + 1, b + 1], _i[a + 1, b]) for a in range(len(_i) - 1) for b in range(_i.shape[1] - 1)], sharp=180)
NN = _g.normals().reshape(QQ.shape); NN *= np.sign((NN[:, 4:] * np.array(ND)[:, None]).sum())          # both faces lie on either side of the true surface, also where it turns up to the arm
P1, P2 = QQ + NN * TH, QQ - NN * TH
nc, nr = P1.shape[:2]
idx = np.arange(nc * nr).reshape(nc, nr)
f1 = [(idx[a, b], idx[a, b + 1], idx[a + 1, b + 1], idx[a + 1, b]) for a in range(nc - 1) for b in range(nr - 1)]
g = Geo(P1.reshape(-1, 3), f1, sharp=180)
if (g.normals() * NN.reshape(-1, 3)).sum() < 0:
    f1 = [x[::-1] for x in f1]
n_ = nc * nr
f2 = [tuple(x + n_ for x in f[::-1]) for f in f1]
border = [(idx[a, nr - 1], idx[a + 1, nr - 1]) for a in range(nc - 1)] + [(idx[0, b], idx[0, b + 1]) for b in range(nr - 1)] + [(idx[nc - 1, b], idx[nc - 1, b + 1]) for b in range(nr - 1)] + [(idx[a, 0], idx[a + 1, 0]) for a in range(nc - 1)]
have = {(f[k], f[(k + 1) % 4]) for f in f1 for k in range(4)}
f3 = [((b, a, a + n_, b + n_) if (a, b) in have else (a, b, b + n_, a + n_)) for a, b in border]
g = Geo(np.vstack([P1.reshape(-1, 3), P2.reshape(-1, 3)]), f1 + f2 + f3, mat='cloth', sharp=180)
uu = np.tile(np.tile(UU, nc), 2); rb = np.tile(np.repeat([abs(cos(pi * t)) for _, t in COLT], nr), 2); back = np.arange(2 * n_) < n_
fo = np.tile(np.repeat([.5 + .5 * cos(3 * pi * t) * (1 if True else 0) for _, t in COLT], nr), 2)
g.col[:, :3] = ramp([(0, '#560d19'), (.45, '#8c1722'), (.74, '#bb2626'), (.90, '#e04427'), (1, '#ff7630')], uu - .10 * smoothstep(rb, .55, 1) * (uu < .93) + .15 * (fo - .55) * smoothstep(uu, .25, .75) * smoothstep(uu, 1, .9))
g.col[~back, :3] = ramp([(0, '#4a0d18'), (.45, '#7c1620'), (.76, '#b82e24'), (.91, '#f26a2a'), (1, '#ffb04a')], uu - .16 * smoothstep(rb, .5, 1) * (uu < .95) + .15 * (fo - .55) * smoothstep(uu, .25, .75) * smoothstep(uu, 1, .9))[~back]
g.w = ('map', {b: np.tile(WW[:, :, j].reshape(-1), 2) for j, b in enumerate(NAMES)}, 0)
m.add(g.surface('membrane')); m.add(mir_(g))
for i in range(4):                                                        # two raised folds in every panel, on both sides
    for t in (1 / 3, 2 / 3):
        us = np.linspace(.10, .955, 15); p, w, f = skin_at(i, t, us); n = ND[i * CR + int(np.abs(TT - t).argmin())]
        g = sweep(p + np.outer(f, n), n, np.interp(us, [.1, .3, .955], [.006, .024, .010]), .017, 0, 6, 0, False)
        g.col[:, :3] = ramp([(0, '#5a0d1a'), (.6, '#a01b26'), (1, '#e8642c')], np.repeat(us, 6)); W_ = np.repeat(w, 6, 0)
        g.w = ('map', {b: W_[:, j] for j, b in enumerate(NAMES) if W_[:, j].max() > 0}, 0); m.add(g.use('cloth').surface('smooth')); m.add(mir_(g))
hem = (P1[:, -1] + P2[:, -1]) / 2                                         # a rolled hem of gold
c = cord(hem, np.array(ND), .015, 1, False, None, G1, 7)
hw = np.vstack([np.repeat(WW[:, -1], 7, 0), WW[:1, -1], WW[-1:, -1]])
c.w = ('map', {b: hw[:, j] for j, b in enumerate(NAMES)}, 0)
m.add(c); m.add(mir_(c))


def rib_weights(i, u):
    w = rib_w(i, u); return {b: w[:, j] for j, b in enumerate(NAMES) if w[:, j].max() > 0}


for i in range(4):                                                        # finger bones, with a knuckle at every joint and a claw at the end
    L = np.cumsum((0,) + LFIN[i]) / sum(LFIN[i])
    q = np.linspace(0, 1, 22); P = rib_at(i, q)
    r = np.interp(q, [0, .1, 1], [.050, .044, .017]) + .012 * sum(np.exp(-((q - x) / .022) ** 2) for x in L[1:3])
    g = tube(P, r, 8, 1, sharp=180, cap='flat')
    t = near_t(g.v, P)
    g.col[:, :3] = ramp([(0, D1), (.5, D0), (1, D1)], t)
    g.w = ('map', rib_weights(i, t), 0); m.add(g.use('bone')); m.add(mir_(g))
    d = unit(P[-1] - P[-3]); n = out_dir(min(i, 3), 0)
    e = P[-1]
    h, _ = horn_([e - d * .05, e + d * .05, e + d * .12 - n * .012, e + d * .20 - n * .05], .064, (L1, L1, '#a8583c', '#ffc890'), 8, 3, False, tip=.012)
    put(h, f'f{i}2.L', True)
    for x in L[1:3]:
        x0 = rib_at(i, x); d0 = unit(rib_at(i, x + .02) - rib_at(i, x - .02))
        put(band(x0, d0, .092 - .02 * x, .045, 11, A(0, 1, 0)), f'f{i}{1 if x < .5 else 2}.L', True)
g = tube(ARM0, [.095, .078, .060], 14, 8, sharp=180); g.grad(D0, D1, 'z')  # the arm of the wing under two long shells
g.w = ('map', (lambda x: {'wing1.L': 1 - smoothstep(x, .42, .58), 'wing2.L': smoothstep(x, .42, .58)})(near_t(g.v, spline(ARM0, 20))), 0)
m.add(g.use('skin').surface('drake')); m.add(mir_(g.surface('drake')))
for a_, e_, b_, W_, n0 in ((ARM0[1], ARM0[0], 'wing1.L', .50, 2), (ARM0[2], ARM0[1], 'wing2.L', .40, 3)):
    d = unit(e_ - a_); L_ = np.linalg.norm(e_ - a_)
    fr = unit(FRONT + A(.6, 0, .4)); fr = unit(fr - d * (fr @ d))
    for k in range(n0):                                                   # scales along its leading edge, from the wrist down
        o = a_ + d * (L_ * (n0 - 1 - k) / n0 - .02) + fr * (.050 + .012 * (n0 - k))
        put(scale_(o, unit(d + fr * .10), fr, L_ / n0 / U * 1.42, W_ * (1 - .06 * k), 5, thick=.034, cup=-.42, shape=(12, .35, .55, .50), sides=14, curl=0, crest=.018), b_, True)
w2 = ARM0[2]                                                              # the thumb: a great round claw on the wrist
h, f_ = horn_([w2 + A(-.02, .02, -.10), w2 + A(-.01, -.04, .06), w2 + A(.00, -.16, .20), w2 + A(.02, -.33, .24)], .155, (L0, L1, '#a8583c', '#ffc890'), 14, 7, tip=.020)
put(h, 'wing2.L', True)
put(band(f_[8], unit(f_[9] - f_[7]), .150, .05, 20, A(1, 0, 0)), 'wing2.L', True)
for q in (1, -1):
    h, _ = horn_([w2 + A(.02, .0, .0), w2 + A(.10, .03, .10), w2 + A(.17, .02, .21)], .085, (L0, L1, '#a8583c', '#ffc890'), 10, 5, False, tip=.014)
    put(h, 'wing2.L', True) if q > 0 else None

# ================================================================ shoulders: great scales that wrap a round dome, a horn on each
def dome(C, R, ph0, ph1, W, q, cols=(D0, D1, D2), th=.030, shape=.55, nt=16, nu=17, size=1.0, plain=False, trim=.016, blunt=.34):
    """A scale bent over a ball: from angle ph0 (inward, over the top) to ph1 (outward and down), W wide (radians); its free end is round."""
    t = np.linspace(0, 1, nt); u = np.linspace(-1, 1, nu)
    ph = np.radians(ph0 + (ph1 - ph0) * t)
    wd = W * np.minimum(.62 + .38 * sin(pi / 2 * np.minimum(t / shape, 1)), 1) * np.where(t > shape, (1 - (np.maximum(t - shape, 0) / (1 - shape)) ** 2.3 * (1 - blunt)), 1)
    def sheet(o):
        r = R + o
        w = np.outer(wd, u); p_ = ph[:, None]
        ed = np.outer(np.ones(nt), u ** 4) * .0
        return np.stack([q * (cos(w) * sin(p_)) * r, sin(w) * r, cos(w) * cos(p_) * r + ed], -1) + C
    up, dn = sheet(0.), sheet(-th * U)
    up[:, [0, -1]] -= 0; n = nt * nu
    i = np.arange(n).reshape(nt, nu)
    f1 = [(i[a, b], i[a, b + 1], i[a + 1, b + 1], i[a + 1, b]) for a in range(nt - 1) for b in range(nu - 1)]
    g = Geo(up.reshape(-1, 3), f1, sharp=180)
    if (g.normals() * (g.v - C)).sum() < 0:
        f1 = [x[::-1] for x in f1]
    have = {(f[k], f[(k + 1) % 4]) for f in f1 for k in range(4)}
    loop = [*i[0, :], *i[1:, -1], *i[-1, -2::-1], *i[-2:0:-1, 0]]
    f3 = []
    for a, b in zip(loop, loop[1:] + loop[:1]):
        f3.append((b, a, a + n, b + n) if (a, b) in have else (a, b, b + n, a + n))
    g = Geo(np.vstack([up.reshape(-1, 3), dn.reshape(-1, 3)]), f1 + [tuple(x + n for x in f[::-1]) for f in f1] + f3, mat='bone', sharp=180)
    tt, uu = np.tile(np.repeat(t, nu), 2), np.tile(np.tile(u, nt), 2)
    g.col[:, :3] = ramp([(0, cols[0]), (.35, cols[1]), (1, cols[2])], tt - .12 * np.abs(uu) ** 2)
    g.tint(cols[0], (np.arange(2 * n) >= n) * .8)
    g.p0 = np.stack([uu * np.repeat(np.tile(wd, 1), nu).repeat(1).tolist() * 1 if False else uu * np.tile(np.repeat(wd, nu), 2) * R, 0 * uu, tt * math.radians(ph1 - ph0) * R], 1)
    if not plain:
        g.surface('plate', size)
    rim = np.vstack([up[1:, 0], up[-1, 1:-1], up[1:, -1][::-1]])
    c = cord(rim, unit_(rim - C), trim * U, 1, False, None, G1, 8)
    return g, c


unit_ = lambda M: M / (np.linalg.norm(M, axis=-1, keepdims=True) + 1e-12)
for q, n in SIDES:
    S = m.P['shoulder'] * [q, 1, 1]
    pad = m.bone('pad' + n, S, S + V(q * .5, 0, 0), 'chest')
    C = S + V(q * -.04, .02, -.14)
    for k, (R, a0, a1, W, dx, dz) in enumerate(((.56, 62, 126, 1.05, .06, -.12), (.645, 26, 106, 1.10, .04, -.04), (.735, -50, 80, 1.14, .0, .03))):
        g, c = dome(C + V(q * dx, 0, dz), R * U, a0, a1, W, q, cols=(D0, D1, D2), size=1.15, plain=k == 2, nt=14, nu=13)
        put(g, pad); put(c, pad)
    C2 = C + V(0, 0, .03)
    e = lambda a, w=0.0: A(q * sin(math.radians(a)) * cos(w), sin(w), cos(math.radians(a)) * cos(w))
    for w_ in (-1, 1):                                                    # a line of fire inlaid along each side of the great scale
        P = np.array([C2 + e(-18 + 78 * t, w_ * (.74 - .46 * t ** 2.2)) * .748 * U for t in np.linspace(0, 1, 18)])
        put(cord(P, unit_(P - C2), .013 * U * sin(np.linspace(.3, pi - .15, 18)) ** .5, .8, False, None, F2, 7, GF), pad)
    b = C2 + e(10) * .69 * U
    h, f_ = horn_([b, b + V(q * .06, .02, .17), b + V(q * .20, .12, .42), b + V(q * .24, .34, .66), b + V(q * .16, .56, .78)], .165, sides=13, res=6, tip=.020, fine=36)
    put(h, pad); put(band(f_[4], unit(f_[5] - f_[3]), .160, .055, 18, FRONT), pad)

for q, n in SIDES:                                                        # and down the upper arm, out of the shoulder: a sleeve of scales
    for k, t_ in enumerate((.74, .60, .46)):
        for a_ in np.linspace(-1.95, 1.95, 5 if k % 2 == 0 else 6) + .35:
            o, o1, i_ = m.limb('upper' + n, np.array([t_, t_ + .14, t_]), np.array([a_] * 3), np.array([.036, .044, -.02]) * U)
            r_ = unit(o - i_); d = unit(o1 - o); r_ = unit(r_ - d * (r_ @ d))
            put(scale_(o, unit(d + r_ * .13), r_, .37, .31, 5, (D0, D1, D2), EDGE, .024, -.34, (7, .55, .55, .60), 9, 8, .012, plain=True, rimw=.11), 'upper' + n)

# ================================================================ arms: one long vambrace with three fins, claws of horn on every finger
m.shell(lambda c: lo((c.fo - .14) * 24, (1.03 - c.fo) * 24, c.arm), .046, Lay(lambda c: ramp([(0, D2), (.55, D1), (1, D0)], (c.fo - .12) / .9), lambda c: round_limb(c, True)), G1, mat='bone', trim_r=.015, relax=26, lift=lambda c: .055 * smoothstep(c.fo, .62, .14))
for q, n in SIDES:
    E, Wr = m.P['elbow'] * [q, 1, 1], m.P['wrist'] * [q, 1, 1]
    fd = unit(Wr - E); L = np.linalg.norm(Wr - E) / U
    gm, gax, pn_ = m.grip[q]; kd = unit(-pn_ - fd * (-pn_ @ fd)); sid = np.cross(fd, kd); sid = sid if sid @ -gax > 0 else -sid      # kd: back of the hand, sid: the little finger's side
    out = unit(kd * .55 + sid * .85)
    for k, (t_, l_, w_) in enumerate(((.84, .46, .30), (.56, .58, .38), (.27, .70, .46))):
        o = E + fd * t_ * L * U + out * (.225 + .035 * (2 - abs(k - 1))) * U
        put(scale_(o, unit(-fd * .84 + out * .52), out, l_, w_, 10, (D0, D1, D2), EDGE, .036, -.44, (12, .62, .45, .45), 14, 16, .030, size=.8), 'fore' + n)
    a0, a1 = E + fd * .24 * L * U + kd * .318 * U, E + fd * .93 * L * U + kd * .252 * U              # a dark keel along the outside, a line of fire on it
    k = np.linspace(0, 1, 14); P = a0 + np.outer(k, a1 - a0) + np.outer(.045 * sin(pi * k) * U, kd)
    put(sweep(P, kd, .105 * U * sin(np.linspace(.28, pi - .28, 14)) ** .7, .040 * U, -.10, 14, .010 * U).paint(L1).tint(L2, lambda v, n: smoothstep(n @ kd, .2, 1)).use('bone'), 'fore' + n)
    put(sweep(P[2:-2] + kd * .046 * U, kd, .022 * U * sin(np.linspace(.3, pi - .3, 10)) ** .8, .012 * U, 0, 8).paint(F2).use(GF), 'fore' + n)
    c0 = Wr + fd * .22 * U                                                # back of the hand
    put(scale_(c0 - fd * .16 * U + kd * .105 * U, unit(fd + kd * .02), kd, .46, .40, 10, (D0, D1, D2), EDGE, .032, -.42, (12, .62, .5, .40), 14, 0, .014, plain=True), 'hand' + n)
    for j, ids in enumerate(human_FING[q]):                               # a claw over every finger tip
        vs = [sorted(m.sets[i]) for i in ids]
        last = np.array(sorted(set(vs[2]) | set(vs[3]))); X = m.V[last]
        root_ = m.V[sorted(set(vs[1]) & set(vs[2]))].mean(0) if set(vs[1]) & set(vs[2]) else X.mean(0)
        d = unit(X[np.argmax(((X - root_) ** 2).sum(1))] - root_); tip_ = root_ + d * ((X - root_) @ d).max()
        l0 = np.linalg.norm(tip_ - root_); inn = unit(pn_ - d * (pn_ @ d))
        r = .058 if j else .064
        put(horn_([root_ + d * l0 * .30, root_ + d * l0 * .80, tip_ + d * .055 * U + inn * .010 * U, tip_ + d * .15 * U + inn * .050 * U], r, (L1, L1, '#a8583c', '#ffc890'), 7, 3, False, tip=.012)[0], 'hand' + n)

# ================================================================ hips: a broad belt, coat tails like folded wings, great scales over them
m.belt(97.5, .13, .075, L1, trim=G1, tilt=0, thick=.045, mat='bone')
PN = []
for a_, L, W, fl in ((1.02, 2.45, .92, .46), (-1.02, 2.45, .92, .46), (2.02, 2.95, 1.00, .80), (-2.02, 2.95, 1.00, .80)):
    m.panel(a_, 98.0, L, W, ('#5a0f1c', '#a81f28'), G1, off=.10, flare=fl, tip=.93, inside='#e0702e', prefix=f'tl{len(PN)}x', thick=.030)
    PN.append((a_, f'tl{len(PN)}x0'))
for a_, b in PN:                                                          # one great scale on each tail, a smaller one over it
    r_ = A(sin(a_), -cos(a_), 0); fr = abs(a_) < 1.5
    for k, (L, W, o_, dz) in enumerate(((1.36, .84, .19, -.10), (.86, .72, .24, .02))):
        o = m.torso(np.array([a_ * (1 if fr else .97)]), 98.5, np.array([o_ * U]))[0] + UP * dz * U
        put(scale_(o, unit(-UP + r_ * (.40 if fr else .46)), r_, L * (1 if fr else .92), W, 6, (D0, D1, D2), EDGE, .040, -.30, (12, .55, .55, .55), 14, 12, .022, size=1.15, plain=k == 1), b)
for k in range(3):                                                        # the belly runs on: three dark scutes down the front
    o = m.torso(np.zeros(1), 97.0, np.array([.155 * U]))[0] + (-UP * .42 * (2 - k) + FRONT * (.045 * k + .06 * (2 - k))) * U
    g = scale_(o, unit(-UP + FRONT * .16), FRONT, .80 - .06 * k, .46 + .04 * k, 6, (L0, L1, L2), EDGE, .040, -.26, (14, .70, .42, .5), 18, 6, .030, plain=True, rimw=.09)
    b = 'fr'
    if 'fr0' not in m.bones:
        m.bone('fr0', o, o - UP * .5, 'hips'); m._sk.append(('fr', [0.0], 6)); m.soft.append(dict(bones=['fr0'], w=.5, gain=.4, amp=1.2, axis=(1, 0, 0), most=22))
    put(g, 'fr0')
f_ = m.torso(np.zeros(1), 97.6, np.array([.150 * U]))[0]
for g in ember(f_, FRONT, .110, 1.0, 0):
    put(g, 'hips')
for q in (1, -1):                                                         # the buckle: two small gold wings beside a stone
    for k in range(3):
        d = unit(A(q, .18, .62 - .52 * k))
        put(petal(f_ + d * .09 * U, d, FRONT, (.38 - .05 * k) * U, .135 * U, 12, bud(9, .7, .35, .5), .030 * U, -.3, 9, 26, .010 * U).paint(G1).use('metal'), 'hips')

# ================================================================ legs
m.shell(lambda c: lo((c.th - .10 - .06 * cos(seen(c))) * 40, (.86 + .05 * cos(seen(c)) - c.th) * 40, c.leg + 4), .070, Lay(lambda c: ramp([(0, D0), (.6, D1), (1, D2)], c.th), lambda c: round_limb(c, False), 1.3), G1, mat='bone', trim_r=.014, relax=26, lift=lambda c: .050 * smoothstep(c.th, .75, .35) * smoothstep(cos(seen(c)), -.4, .6))
m.shoes(D1, L0, shaft=None, trim=G1)
m.shell(lambda c: lo((c.sh - .06) * 37 + 4 * cos(seen(c)), (.97 - c.sh) * 37, c.leg), .074, Lay(lambda c: ramp([(0, D2), (.5, D1), (1, D0)], c.sh), lambda c: round_limb(c, False), 1.1), G1, mat='bone', trim_r=.015, relax=26, lift=lambda c: .050 * smoothstep(c.sh, .60, .08))
for q, n in SIDES:
    for t_, a_, L, W in ((.50, .55, .74, .62), (.32, .62, .74, .70), (.14, .68, .74, .74)):                # three great scales down the thigh
        o, o1 = m.limb('thigh' + n, np.array([t_, t_ + .12]), np.array([a_, a_]), np.array([.085, .085]) * U)
        i_ = m.limb('thigh' + n, np.array([t_]), np.array([a_]), np.array([0.0]))[0]; r_ = unit(o - i_); d = unit(o1 - o); r_ = unit(r_ - d * (r_ @ d))
        put(scale_(o, unit(d + r_ * .10), r_, L, W, 4, (D0, D1, D2), EDGE, .036, -.38, (12, .55, .55, .55), 16, 10, .018, plain=True), 'thigh' + n)
    for a_ in (-1.0, 1.0):                                                # and two small ones beside each knee
        o, i_ = m.limb('shin' + n, np.array([.17, .17]), np.array([a_, a_]), np.array([.085, 0]) * U); r_ = unit((o - i_) * [1, 1, 0])
        put(scale_(o, unit(UP + r_ * .26), r_, .46, .34, -4, (D0, D1, D2), EDGE, .032, -.40, (10, .6, .45, .5), 12, 12, .016, plain=True), 'shin' + n)
    Kn = m.limb('shin' + n, np.array([.07]), np.array([.10]), np.array([.085 * U]))[0]
    for k, (dz, y_, L, W) in enumerate(((-.20, .000, .74, .50), (-.13, .035, .50, .42))):              # the knee: two scales that point up
        put(scale_(Kn + V(0, -y_, dz), unit(UP + FRONT * .22), FRONT + A(q * .15, 0, 0), L, W, -8, (D0, D1, D2), EDGE, .040, -.42, (14, .60, .50, .50), 16, 22, .024, plain=True), 'shin' + n)
    lo_, hi_ = (m.limb('shin' + n, np.array([k]), np.array([.05]), np.array([o_ * U]))[0] for k, o_ in ((.90, .084), (.24, .137)))
    k = np.linspace(0, 1, 14); P = hi_ + np.outer(k, lo_ - hi_) + np.outer(.03 * sin(pi * k) * U, FRONT)
    put(sweep(P, FRONT, .110 * U * sin(np.linspace(.35, pi - .25, 14)) ** .7, .038 * U, -.10, 14, .012 * U).paint(L1).tint(L2, lambda v, nn: smoothstep(-nn[:, 1], .2, 1)).use('bone'), 'shin' + n)
    put(sweep(P[2:-2] + FRONT * .046 * U, FRONT, .022 * U * sin(np.linspace(.3, pi - .3, 10)) ** .8, .012 * U, 0, 8).paint(F2).use(GF), 'shin' + n)
    for k, (t_, l_, w_) in enumerate(((.70, .46, .30), (.44, .58, .38))):                              # two spurs on the calf
        o = m.limb('shin' + n, np.array([t_]), np.array([pi]), np.array([.018 * U]))[0]
        r_ = unit((o - (m.P['knee'] * [q, 1, 1] * (1 - t_) + m.P['ankle'] * [q, 1, 1] * t_)) * [1, 1, 0])
        put(scale_(o, unit(UP * .90 + r_ * .42), r_, l_, w_, 8, (D0, D1, D2), EDGE, .034, -.42, (11, .6, .45, .45), 13, 14, .026, size=.8), 'shin' + n)
    an_, to = m.P['ankle'] * [q, 1, 1], m.P['toe'] * [q, 1, 1]
    fd = unit((to - an_) * [1, 1, 0]); sd_ = np.cross(UP, fd)
    for k in range(3):                                                    # the instep
        o2 = an_ * [1, 1, 0] + fd * (.06 + .20 * k) * U + UP * (.315 - .068 * k) * U
        put(scale_(o2, unit(fd - UP * (.42 - .02 * k)), unit(UP + fd * .4), .36, .36 - .015 * k, 16, (D0, D1, D2), EDGE, .030, -.46, (11, .55, .5, .55), 14, 0, .012, plain=True), 'foot' + n)
    for x, l_ in ((-.105, .26), (0, .31), (.105, .26)):                   # three round talons
        o = an_ * [1, 1, 0] + fd * np.linalg.norm((to - an_)[:2]) * (1.14 - 4 * x * x) + sd_ * x * U
        put(horn_([o + UP * .085 * U - fd * .06 * U, o + UP * .100 * U + fd * .07 * U, o + UP * .075 * U + fd * .18 * U, o + UP * .022 * U + fd * l_ * U], .078, (L1, L1, '#a8583c', '#ffc890'), 9, 4, False, tip=.016)[0], 'foot' + n)

# ================================================================ the spine: the row of the tail runs on over the back to the nape
for k in range(8):
    z = 101.5 + 4.75 * k
    p_, n_, w_ = m.spot(0, z, True)
    s_ = .82 + .22 * sin(pi * (k + 1) / 9)
    g = scale_(p_ + n_ * .060 * U, unit(UP * -.90 + n_ * .42), n_, .50 * s_, .50 * s_, 6, (D0, D1, D2), EDGE, .034, -.36, (12, .62, .50, .50), 14, 12, .050, plain=True)
    m._put(g, np.tile(w_, (len(g.v), 1)))
for k, (y, z, L, W) in enumerate(((.44, -.02, .62, .66), (.44, -.30, .66, .74))):                       # and a neck guard under the back of the helmet
    put(scale_(hv(0, y, z), unit(A(0, .42, -.90)), A(0, 1, .35), L, W, -6, (D0, D1, D2), EDGE, .034, -.50, (13, .72, .5, .50), 20, 14, .030, plain=True), 'head' if k == 0 else 'neck')

# ================================================================ the tail
TROOT = A(0, .03, 1.80) / 3.14 * m.H
LT = (.42, .40, .40, .40, .38, .36, .33, .30)
TAILF = {k: N3(np.array(x, float)) for k, x in dict(
    rest=((0, .80, -.60), (.10, .72, -.70), (.30, .72, -.62), (.55, .74, -.38), (.82, .55, -.12), (.96, .15, .06), (.88, -.35, .20), (.66, -.62, .36)),
    rest2=((0, .80, -.60), (.13, .74, -.66), (.36, .74, -.56), (.62, .72, -.30), (.88, .46, -.02), (.95, .02, .26), (.76, -.46, .46), (.42, -.62, .66)),
    trail=((0, .80, -.60), (0, .88, -.46), (.04, .95, -.30), (.05, .98, -.12), (0, 1, .05), (-.08, .98, .18), (-.14, .95, .30), (-.12, .90, .42)),
    lash=((0, .90, -.40), (.05, .96, -.10), (.10, .95, .25), (.15, .80, .58), (.15, .52, .84), (.12, .15, .98), (.05, -.25, .96), (0, -.55, .83)),
    guard=((0, .75, -.66), (.30, .72, -.62), (.70, .62, -.34), (.95, .30, -.08), (.94, -.30, .08), (.70, -.70, .14), (.30, -.94, .14), (-.05, -.98, .18)),
    curl=((.10, .70, -.70), (.45, .75, -.48), (.86, .48, -.16), (.99, -.05, 0), (.78, -.62, 0), (.25, -.97, 0), (-.45, -.89, 0), (-.93, -.36, .05))).items()}


def tail_pts(d, root=TROOT):
    return np.vstack([root, root + np.cumsum(d * np.array(LT)[:, None], 0)])


T0 = tail_pts(TAILF['rest'])
TB = m.chain('tail', T0, 'hips')
tc = spline(T0, 6); tq = np.linspace(0, 1, len(tc))
tT, tS, tN = frame_along(tc, A(0, .5, .86))                               # along, across, up its back
tr_ = np.interp(tq, [0, .14, .5, .85, 1], [.250, .215, .130, .068, .042])


def tail_w(t):
    """Weights along the tail, t 0..1."""
    x = np.asarray(t, float) * 8; w = {}
    for k, b in enumerate(TB):
        a = 1.0 if k == 0 else smoothstep(x, k - .35, k + .35); e = 0.0 if k == 7 else smoothstep(x, k + .65, k + 1.35)
        w[b] = a * (1 - e)
    return w


an = np.linspace(0, 2 * pi, 18, endpoint=False)
g = _stitch([tc[i] + np.outer(cos(an) * tr_[i] * .96, tS[i]) + np.outer(sin(an) * tr_[i], tN[i]) for i in range(len(tc))], True, 180)
tt, au = np.concatenate([np.repeat(tq, 18), [0, 1]]), np.concatenate([np.tile(an, len(tc)), [0, 0]])
g.col[:, :3] = ramp([(0, D0), (.5, D1), (1, D2)], .5 + .5 * sin(au))
g.p0 = np.stack([au / (2 * pi) * .078 * 12, 0 * au, tt * sum(LT)], 1)
g.w = ('map', tail_w(tt), 0)
m.add(g.use('skin').surface('drake'))
fr = np.linspace(-1, 1, 9)
for k in range(15):                                                       # its belly: broad smooth scutes, one over the next
    i0 = k / 15 * .93 + .02; s_ = .93 / 15
    R = []
    for dt, o in ((0, -.4), (.02 * s_, .10), (.5 * s_, .115), (1.0 * s_, .135), (1.12 * s_, .12), (1.12 * s_, -.3)):
        x = min(i0 + dt, 1) * (len(tc) - 1); P, S_, Nn, r = (np.array([np.interp(x, np.arange(len(tc)), a[:, j]) for j in range(3)]) for a in (tc, tS, tN, np.stack([tr_] * 3, 1)))
        b = -pi / 2 + fr * .95
        R.append(P + np.outer(cos(b) * (1 + o * (1 - fr ** 6)), S_) * r + np.outer(sin(b) * (1 + o * (1 - fr ** 6)), Nn) * r)
    v = np.array(R).reshape(-1, 3); f = [(a * 9 + b, a * 9 + b + 1, a * 9 + 10 + b, a * 9 + 9 + b) for a in range(5) for b in range(8)]
    g = Geo(v, f, sharp=180); mid = np.interp(i0 + s_ / 2, tq, np.arange(len(tq))); cen = tc[int(mid)]
    if (g.normals()[9:36] * (g.v[9:36] - cen)).sum() < 0:
        g.f = [x[::-1] for x in g.f]
    g.col[:, :3] = ramp([(0, L1), (.6, L2), (1, L3)], np.repeat([0, .1, .5, 1, .9, 0], 9))
    g.w = ('map', tail_w(np.full(len(g.v), i0 + s_ * .5) + np.repeat([0, 0, .25, .5, .5, .5], 9) * s_), 0)
    m.add(g.use('bone'))
for k in range(12):                                                       # and a row of plates down its back, large to small
    t = .12 + .84 * k / 12; x = t * (len(tc) - 1); j = int(x)
    r = np.interp(t, tq, tr_); s_ = 1 - .62 * t
    g = scale_(tc[j] + tN[j] * r * .90, unit(tT[j] * .93 + tN[j] * .34), tN[j], .92 * s_, .86 * s_, 6, thick=.036 * s_ + .006, cup=-.40, shape=(10, .62, .50, .48), sides=12, curl=12, crest=.060 * s_, plain=True)
    put(g, TB[min(int(t * 8), 7)])
e = tc[-1]; d = tT[-1]                                                    # a blade at the end, round and broad
bz = np.linspace(0, 1, 18); bw_ = np.interp(bz, [0, .10, .28, .5, .75, .93, 1], [.10, .20, .46, .43, .27, .10, .03])
g = sweep(e + np.outer((bz - .08) * 1.36 * U, d), tN[-1], bw_ * U, np.minimum(.075, bw_ * .5) * U, 0, 18, .03 * U)
g.col[:, :3] = ramp([(0, D0), (.5, D1), (1, D2)], g.t); g.tint(G1, smoothstep(np.abs(g.u), .84, .94))
put(g.use('bone'), 'tail8')
for sg in (1, -1):
    put(sweep(e + np.outer(np.linspace(.10, .92, 12) * 1.25 * U, d) + tN[-1] * sg * .075 * U, tN[-1] * sg, .040 * U * sin(np.linspace(.2, pi - .1, 12)) ** .7, .016 * U, 0, 8).paint(F2).use(GF), 'tail8')
put(band(e, d, .118, .06, 18, tN[-1]), 'tail8')

# ================================================================ the ring of the fused, broken into two halves
RO_, RR = HC + A(0, .62, -.42) * U, 1.92 * U
m.bone('halo', RO_, RO_ + UP * .2, 'chest')
for q, n in SIDES:
    b = m.bone('halo' + n, RO_, RO_ + A(q * .2, 0, 0), 'halo')
    a = np.radians(np.linspace(-76, 82, 36)); k = np.linspace(0, 1, 36)
    P = RO_ + np.stack([q * RR * cos(a), 0 * a, RR * sin(a)], 1)
    wd = U * (.030 + .105 * sin(pi * k) ** .75)
    g = sweep(P, FRONT, wd, np.minimum(.050 * U, wd * .75), 0, 14, .0)
    g.col[:, :3] = ramp([(0, G0), (.25, G1), (.5, G2), (.75, G1), (1, G0)], g.t)
    put(g.use('metal'), b)
    for sg in (1, -1):                                                    # light inlaid on both faces
        put(sweep(P[3:-3] + A(0, -sg * .044 * U, 0), FRONT * sg, wd[3:-3] * .42, .014 * U, 0, 6).paint(F3).use(GH), b)
    for e in (0, -1):
        put(ball(.052 * U, 14, 9).move(*P[e]).paint(G2).use('metal'), b)
    for t in np.radians((-48, -16, 16, 48)):                              # tongues of gold that lick back along the ring
        dr = A(q * cos(t), 0, sin(t)); tg = A(-q * sin(t), 0, cos(t))
        g = petal(RO_ + dr * (RR + .075 * U), unit(dr * .75 + tg * .66), FRONT, .40 * U, .20 * U, 0, bud(10, .7, .6, .35), .046 * U, 0, 12, 0, .012 * U)
        g.v += np.outer(((g.v - RO_) @ dr - RR) ** 2 * 2.2, tg)
        g.col[:, :3] = ramp([(0, G1), (1, G2)], g.t); put(g.use('metal'), b)

# ================================================================ the greatsword: two halves of cooled lava round a core that never went out
g_, ax, pn = m.grip[-1]
sd = np.cross(ax, pn)
B = lambda x, y, z: g_ + sd * x + pn * y + ax * z                         # metres: across the blade, out of its face, towards the tip
BL = lambda *q: np.array([B(*v) for v in q])
m.bone('sword', B(0, 0, .05), B(0, 0, 1.6), 'hand.R')
put(rod(BL((0, 0, -.40), (0, 0, .24)), .034, 16, 4).paint(L1).use('skin'), 'sword')
h = np.linspace(0, 1, 54)
put(cord(g_ + np.outer(.036 * cos(h * 44), sd) + np.outer(.036 * sin(h * 44), pn) + np.outer(-.38 + .58 * h, ax), np.outer(cos(h * 44), sd) + np.outer(sin(h * 44), pn), .0095, 1, False, None, D2, 5, 'skin'), 'sword')
for z in (-.40, .235):
    put(band(B(0, 0, z), ax, .105, .055, 20, sd), 'sword')
put(ball(.062, 18, 12).move(*B(0, 0, -.50)).paint(F2).use(GF), 'sword')   # the pommel: a claw round an ember
for k in range(4):
    d = sd * cos(k * pi / 2 + .78) + pn * sin(k * pi / 2 + .78)
    put(rod([B(0, 0, -.41) + d * .02, B(0, 0, -.45) + d * .070, B(0, 0, -.52) + d * .074, B(0, 0, -.575) + d * .030], [.020, .021, .016, .007], 9, 4).grad(G1, G2, tuple(-ax)).use('metal'), 'sword')
for q in (1, -1):                                                         # the guard: two short wings of gold over horns of lava
    h, _ = horn_(BL((q * .02, 0, .285), (q * .16, 0, .275), (q * .31, 0, .33), (q * .40, 0, .47)), .150, (L1, L1, '#a8583c', '#ffc890'), 14, 6, False, tip=.022)
    put(h, 'sword')
    put(band(B(q * .125, 0, .277), sd * q, .150, .05, 20, pn), 'sword')
    for sg in (1, -1):
        put(petal(B(q * .015, sg * .050, .30), unit(sd * q * .85 + ax * .52), pn * sg, .30, .13, 6, bud(11, .6, .5, .5), .022, -.3, 12, 14, .006).paint(G1).use('metal'), 'sword')
for sg in (1, -1):
    for g in ember(B(0, sg * .060, .300), pn * sg, .115, 1.0, 0, ax):
        put(g, 'sword')
ZB0, ZB1 = .34, 2.72
hz = np.concatenate([np.linspace(0, .82, 20), [.87, .91, .945, .97, .988, 1.0]])
hw_ = np.interp(hz, *zip(*spline(np.array([(0, .135), (.10, .165), (.30, .150), (.52, .156), (.72, .186), (.84, .166), (.92, .114), (.97, .058), (1.0, .010)]), 6)))
zb = lambda q: ZB0 + (ZB1 - ZB0) * np.asarray(q, float)
g = sweep(np.array([B(0, 0, z) for z in zb(hz)]), pn, hw_, np.minimum(.040, hw_ * .5), 0, 22, 0, True, .82)
g.col[:, :3] = ramp([(0, L1), (.50, L0), (.84, L2), (.93, '#7a2c26'), (1, '#ff9a48')], np.abs(g.u))
put(g.use('bone'), 'sword')
for sg in (1, -1):
    k = np.linspace(0, 1, 20)
    core = .034 * np.minimum(1, k * 8 + .35) * (1 - k ** 3) ** .8 + .003
    P = np.array([B(0, sg * (.0385 - .022 * q_ ** 10), z) for q_, z in zip(k, zb(.02 + .86 * k))])   # its end sinks into the blade
    put(sweep(P, pn * sg, core * 1.75, .012, 0, 10, 0, True, .8).paint('#a83018').use('bone'), 'sword')       # a red-hot bed
    g = sweep(P + pn * sg * .009, pn * sg, core, .012, 0, 10); g.col[:, :3] = ramp([(0, F3), (.6, F2), (1, F1)], np.abs(g.u)); put(g.use(GF), 'sword')
    for j in range(4):                                                    # veins of heat that leave the core, run beside it and turn out to the edge
        for q in (1, -1):
            z0 = .10 + .185 * j + (.05 if q < 0 else 0); e = np.concatenate([[0, .06], np.linspace(.13, 1, 9)])
            wz = np.interp(z0 + .15, hz, hw_)
            x_ = q * (.014 + (wz * .84 - .014) * (.36 * e + .64 * e ** 3)); z_ = z0 + .155 * e
            th_ = .0405 * np.sqrt(np.maximum(1 - (np.abs(x_) / np.interp(z_, hz, hw_)) ** 2.4, .02))
            dn = .026 * (1 - smoothstep(e, 0, .16))                       # the root lies deep under the core: no inked end shows on the glow
            put(cord(np.array([B(x, sg * (y + .001 - d_), z) for x, y, d_, z in zip(x_, th_, dn, zb(z_))]), pn * sg, .0135 * (1 - e ** 2 * .72), .8, False, None, F2, 5, GF), 'sword')

# ================================================================ posture
S_AT = lambda x, y, z: A(x, y, z) * U


def sword(p, at, along, flat=(1, 0, 0), left=None, pole=(-.9, .5, -.7), lpole=(.9, .5, -.7), lw=None):
    """The right hand at a point (heads), the blade along a direction, the palm (and the face of the blade) towards `flat`; the left hand at a place of its own."""
    m.hold(p, -1, V(*at), unit(A(*along)), A(*flat), pole)
    if left is not None:
        m.place(p, 'arm.L', V(*left), lpole, lw)
    return p


MID = m.P['shoulder'] * [0, 1, 1]


def ch(p, x, y, z):
    """A place seen from the breast, (heads) from the middle between the shoulders, wherever the body is."""
    return np.array(m._D(p, 'chest') @ Vector(MID + V(x, y, z))) / U


def proud(dz=0.0, tilt=0.0):
    """Feet apart, the weight on the left leg, the right foot forward, shoulders turned against the hips, the chin down."""
    p = m.fight(-1, .06, .80, 22, -3)
    p['hips'] = dict(rot=(-1, -4, 17), loc=(.12 * U, .06 * U, (-.15 + dz) * U))
    p['spine'] = (-3, 3, -7); p['chest'] = (-3 + tilt, 5, -14); p['neck'] = (6, -2, 2); p['head'] = (3 - tilt, -3, -2)
    m.place(p, 'leg.L', (.70 * U, .40 * U, m.P['ankle'][2]), (.8, -1, 0), 40)
    m.place(p, 'leg.R', (-.56 * U, -.72 * U, m.P['ankle'][2]), (-.40, -1, .1), -14)
    return p


READY = sword(proud(), (-1.66, -.98, 3.78), (-.44, -.70, -.31), (.3, -.2, 1), left=(1.62, -.62, 3.95), lpole=(.9, .8, -.2))
READY['hand.L'] = (-16, 24, 12)
m.stance(READY)


# ================================================================ formations of wings and tail
def turnto(d0, y0, d1, y1):
    """The rotation that brings direction d0 (with side y0) to d1 (with side y1)."""
    def M(d, y):
        d = unit(d); y = unit(y - d * (y @ d)); return np.array([d, y, np.cross(d, y)]).T
    R = M(d1, y1) @ M(d0, y0).T
    return Matrix(R.tolist()).to_quaternion()


def yaw_of(q):
    f = q @ Vector((0, -1, 0)); return Quaternion((0, 0, 1), math.atan2(f.x, -f.y))


def neighbours(F, i, k, flank):
    """The way across the membrane at joint k + 1 of finger i."""
    a = F[i - 1][k + 1] if i > 0 else F[i][k + 1]
    b = F[i + 1][k + 1] if i < 3 else flank[min(k + 1, 2)]
    return b - a


CRV = lambda t, f: pchip(sorted(t), [t[k] for k in sorted(t)], float(f))


def wings_at(a, f, plan, amp=1.0, beat=None, side=None):
    """Lay both wings: plan {frame: formation}; the tips come later than the arm, and all of it breathes a little."""
    t = sorted(plan)
    cq = a.d('chest').to_quaternion()
    def pick(g):
        j = max([x for x in range(len(t)) if t[x] <= max(g, t[0])]); j1 = min(j + 1, len(t) - 1)
        return FORM[plan[t[j]]], FORM[plan[t[j1]]], float(smoothstep(g, t[j], t[j1])) if j1 > j else 0.0
    d = np.zeros((14, 3)); lag = [0, .6] + [1.2 + .8 * k + .25 * i for i in range(4) for k in range(3)]
    loop = a.loop
    for b in range(14):
        A_, B_, w = pick(f - (0 if loop else lag[b]))
        d[b] = N3(A_['d'][b] * (1 - w) + B_['d'][b] * w)
        d[b] = N3(d[b] + A(0, 1, .25) * amp * .020 * (1 + (b - 2) % 3 if b > 1 else 1) * sin(2 * pi * f / (a.L if loop else 45) - .5 * lag[b]))
    A_, B_, w = pick(f); fol, ov = (A_[k] * (1 - w) + B_[k] * w for k in ('follow', 'over'))
    W = yaw_of(cq).slerp(cq, fol)
    for q, n in SIDES:
        s = A(q, 1, 1)
        r = np.array(a.at('chest', rootW * s))
        D = np.array([W @ Vector(N3(x * s + A(0, -ov, 0) * (b == 1) * (q < 0))) for b, x in enumerate(d)])
        arm, F = joints(D, r, .10)
        flank = [np.array(a.at(b, x * s)) for b, x in zip(('chest', 'spine', 'hips'), FLANK)]
        for b, nm in ((0, 'wing1'), (1, 'wing2')):
            d0 = ARM0[b + 1] - ARM0[b]
            a.turn(nm + n, turnto(d0 * s, (FIN0[3][2] - ARM0[b]) * s, D[b], F[3][2] - arm[b]))      # the side of the arm looks down the skin
        for i in range(4):
            for k in range(3):
                d0 = FIN0[i][k + 1] - FIN0[i][k]
                a.turn(f'f{i}{k}' + n, turnto(d0 * s, neighbours(FIN0, i, k, FLANK) * s, D[2 + 3 * i + k], neighbours(F, i, k, flank)))


def tail_at(a, f, plan, amp=1.0, cycles=1):
    t = sorted(plan); P = np.array(a.at('hips', TROOT))
    hq = yaw_of(a.d('hips').to_quaternion())
    up = A(0, .5, .86)
    for k in range(8):
        g = f - (0 if a.loop else .7 * k)
        j = max([x for x in range(len(t)) if t[x] <= max(g, t[0])]); j1 = min(j + 1, len(t) - 1); w = float(smoothstep(g, t[j], t[j1])) if j1 > j else 0.0
        d = N3(TAILF[plan[t[j]]][k] * (1 - w) + TAILF[plan[t[j1]]][k] * w)
        sw = math.radians(amp * (2.0 + 1.6 * k)) * sin(2 * pi * f * cycles / (a.L if a.loop else 50) - .55 * k)
        d = A(d[0] * cos(sw) - d[1] * sin(sw), d[0] * sin(sw) + d[1] * cos(sw), d[2])
        e = np.array(hq @ Vector(d)); r = np.interp((k + 1) / 8, tq, tr_) + .03
        if P[2] + e[2] * LT[k] < r:                                       # it lies on the floor, never in it
            z = np.clip((r - P[2]) / LT[k], -.98, .98); e = A(*(e[:2] / (np.linalg.norm(e[:2]) + 1e-9) * np.sqrt(1 - z * z)), z)
        P = P + e * LT[k]
        a.turn(TB[k], turnto(TAILF['rest'][k], up, e, np.array(hq @ Vector(up))))


def halo(a, f, plan):
    """The two halves of the ring: {frame: (where, gap)}; behind the shoulders, before the closed wings, round the curled body."""
    t = sorted(plan); j = max(x for x in range(len(t)) if t[x] <= max(f, t[0])); j1 = min(j + 1, len(t) - 1)
    w = float(smoothstep(f, t[j], t[j1])) if j1 > j else 0.0

    def st(v, q):
        name, gap = v
        if name == 'back':
            W = a.d('chest').to_quaternion(); s_ = sin(2 * pi * f / (a.L if a.loop else 90))
            return a.at('chest', RO_) + W @ Vector((q * (gap + .012 + .010 * s_), 0, q * (.055 + gap * .5 + .012 * s_))), W @ Quaternion((0, 1, 0), q * .02 * s_), 1.0
        if name == 'front':
            return Vector((q * gap, FRY, FRZ)), Quaternion((0, 1, 0), f * .02), 1.50
        return Vector((q * gap, EGY, EGZ)), Quaternion((0, 1, 0), f * .02), 1.12
    for q, n in SIDES:
        (p0, W0, s0_), (p1, W1, s1_) = st(plan[t[j]], q), st(plan[t[j1]], q)
        if W0.dot(W1) < 0:
            W1 = -W1
        bow = Vector(dict(front=(q * .55, 0, .85), egg=(q * 1.25, 0, .35), back=(0, 0, 0))[{plan[t[j]][0], plan[t[j1]][0]}.difference({'back'}).pop() if plan[t[j]][0] != plan[t[j1]][0] else 'back']) * math.sin(pi * w)      # over the wings, round the body
        a.put('halo' + n, p0.lerp(p1, w) + bow, W0.slerp(W1, w), s0_ + (s1_ - s0_) * w)


FRY, FRZ, EGY, EGZ = -1.58, 1.80, -1.62, 1.10


def live(wing, tail, ring_, amp=1.0, tamp=1.0, cycles=1):
    def run(a, f):
        for n in ('.L', '.R'):                                            # the shoulders turn a part of the way with the arms
            a.turn('pad' + n, a.d('chest').to_quaternion().slerp(a.d('upper' + n).to_quaternion(), .30))
        wings_at(a, f, wing, amp); tail_at(a, f, tail, tamp, cycles); halo(a, f, ring_)
    return run


# ================================================================ fire and light for the moves
fxb = lambda n, p, d=UP, L=.4: m.bone(n, A(*p), A(*p) + unit(A(*d)) * L, 'root')


def flame(L, W, lean=.35, seed=0):
    """A tongue of fire standing on the origin: white-gold at the foot, crimson and clear at the tip."""
    q = np.linspace(0, 1, 11)
    P_ = np.stack([W * 1.15 * sin(q * 5.2 + seed) * q, lean * L * q ** 1.8, L * q], 1)
    r = W * np.maximum(sin(pi * np.minimum(q ** .48, 1)), .02) ** 1.1 * (1 - .30 * q) + .002
    g = tube(P_, r, 8, 1, sharp=180)
    k = np.clip(g.v[:, 2] / L, 0, 1)
    g.col[:, :3] = ramp([(0, '#fff0b8'), (.30, '#ffc23a'), (.62, '#ff6a1c'), (1, '#c8201c')], k)
    g.col[:, 3] = np.clip(1.25 - 1.15 * k ** 1.5, 0, 1) * smoothstep(k, 0, .24)                      # the foot fades out: no drop hangs under it
    return g.use('fx')


HIT, REACH = 35, 3.8
CUTC = A(-.12, -1.95, 2.02)                                               # the cut: a moon of fire in three parts that light up one after the other
fwd, upw = unit(A(.10, -1, 0)), unit(A(-.30, 0, .95))
nrm = np.cross(fwd, upw)
NA = 45
for j in range(3):
    b = fxb(f'fx_cut{j}', CUTC, FRONT)
    i0, i1 = j * (NA - 1) // 3, (j + 1) * (NA - 1) // 3
    for R, w_, c0, al, dn in ((2.62, .95, ('#ffd060', '#ff5a14', '#b81208'), 1.0, 0), (2.66, .15, ('#fffbe8', F3, F2), 1.0, .02)):
        a_ = np.radians(np.linspace(-38, 118, NA))[i0:i1 + 1]; k = np.linspace(0, 1, NA)[i0:i1 + 1]
        wd = w_ * sin(pi * k ** .85) ** .7
        P, C = [], []
        for u in (0, .12, .45, 1):
            r = (R - wd * u)[:, None]
            P.append(CUTC + fwd * sin(a_)[:, None] * r + upw * cos(a_)[:, None] * r + nrm * dn)
            C.append(np.concatenate([ramp([(0, c0[0]), (.5, c0[1]), (1, c0[2])], np.full(len(k), u)), (al * (1 - u) ** .55 * np.minimum(1, k * 3))[:, None]], 1))
        n_ = len(k)
        m.add(Geo(np.vstack(P), [(u * n_ + i, u * n_ + i + 1, (u + 1) * n_ + i + 1, (u + 1) * n_ + i) for u in range(3) for i in range(n_ - 1)], np.vstack(C), mat='fx', sharp=180), b)
LAND = A(.10, -4.05, .06)
for j, (R, c0, c1) in enumerate(((1.0, F2, F1), (.8, F3, F2))):          # rings of hot air on the floor
    m.add(disc_ring(R, .30, 48, c0, c1, .85, 0), fxb(f'fx_gust{j}', (0, 0, .05)))
st_ = star(1.35, 6, .20, '#fff8dc', F2, 1.0); st_.v = st_.v[:, [0, 2, 1]]; st_.v += LAND + A(0, .25, .30)
m.add(st_, fxb('fx_star', LAND + A(0, .25, .30)))
k = np.linspace(0, 1, 16)
g = sweep(np.stack([.10 + .05 * sin(k * 9), -2.7 - 2.3 * k, 0 * k + .045], 1), UP, .13 * sin(pi * np.clip(k, .02, .98)) ** .6 + .004, .02, 0, 8)      # the floor stays hot where the blade went
g.col[:, :3] = ramp([(0, F3), (.5, F2), (1, F1)], np.abs(g.u)); g.col[:, 3] = .95; m.add(g.use('fx'), fxb('fx_seam', (.10, -3.85, .03)))
FL = []
for i in range(7):                                                        # tongues of fire along it
    y = -2.95 - .33 * i; x = .10 + (.17 if i % 2 else -.17)
    g, g2 = flame(1.05 - .09 * abs(i - 3), .150, .22, i * 1.7), flame(.55, .085, -.25, i * 2.3 + 1).move(.12 if i % 2 else -.12, .07, 0)
    g = Geo(np.vstack([g.v, g2.v]), g.f + [tuple(x + len(g.v) for x in f) for f in g2.f], np.vstack([g.col, g2.col]), mat='fx', sharp=180); g.v += A(x, y, -.04); FL.append(fxb(f'fx_flame{i}', (x, y, .03))); m.add(g, FL[-1])
BIT = []
rnd = np.random.default_rng(4)
for i in range(9):                                                        # sparks, long and round
    a_ = 2 * pi * i / 9 + rnd.uniform(-.2, .2); d = unit(A(cos(a_), .55 * sin(a_) - .15, rnd.uniform(.5, 1.3)))
    g = ball((.028, .028, .10), 8, 6).aim(LAND + UP * .2, d); g.col[:, :3] = ramp([(0, F1), (1, F3)], (((g.v - LAND - UP * .2) @ d) / .2 + .5)); g.col[:, 3] = 1.0
    BIT.append((fxb(f'fx_bit{i}', LAND + UP * .2, d), d)); m.add(g.use('fx'), BIT[-1][0])
FRC = A(0, FRY - .03, FRZ); b = fxb('fx_seal', FRC, FRONT)               # what stands inside the closed ring: a veil of gold light, thin towards the middle
R_ = 1.50 * RR
g = disc_ring(R_ * .985, R_ * .66, 56, F2, F1, .42, .0); g.v = g.v[:, [0, 2, 1]] + FRC; m.add(g, b)
for i in range(16):                                                       # short rays grow inwards from the ring, long and short
    a_ = 2 * pi * i / 16; d = A(cos(a_), 0, sin(a_)); l_ = .46 if i % 2 == 0 else .26
    g = petal(FRC + d * R_ * .97 + A(0, -.01, 0), -d, FRONT, R_ * l_, .085 if i % 2 == 0 else .06, 0, bud(6, .25, .5, .7), .006, 0, 6, 0)
    k = np.clip(g.t, 0, 1); g.col[:, :3] = ramp([(0, F3), (1, F1)], k); g.col[:, 3] = .85 * (1 - k * .8); m.add(g.use('fx'), b)
g = disc_ring(R_ * .95, .16, 48, F3, F2, .9, 0); g.v = g.v[:, [0, 2, 1]] + FRC - A(0, .05, 0); m.add(g, fxb('fx_wave', FRC, FRONT))


# ================================================================ the moves
def air(y, z, pitch, bend, legs, turn=0, head=0):
    """A body in the air: hips moved by (y, z) metres and pitched forward; legs: ankle offsets (x, y, z) from rest in heads, left and right."""
    p = dict(hips=dict(rot=(pitch, 0, turn), loc=(0, y, z)), spine=(bend * .5, 0, 0), chest=(bend * .5, 0, 0), neck=(head * .4, 0, 0), head=(head * .6, 0, 0))
    Dh = m._D(p, 'hips'); Qh = Dh.to_quaternion()
    for n, q, o in (('.L', 1, legs[0]), ('.R', -1, legs[1])):
        p['foot' + n] = (40, 0, 0)
        m.place(p, 'leg' + n, Dh @ Vector(m.P['ankle'] * [q, 1, 1] + A(*o) * U), Qh @ Vector((q * .30, -1, 0)))
    p['shout'] = dict(scale=.001)
    return p


def blow(p, at, along, flat, left, pole=(-.9, .5, -.7), lpole=(.9, .5, -.7)):
    return sword(p, ch(p, *at), along, flat, ch(p, *left), pole, lpole)


BREATH = sword(proud(-.030, -2.5), (-1.68, -.96, 3.74), (-.44, -.70, -.29), (.3, -.2, 1), left=(1.65, -.60, 3.92), lpole=(.9, .8, -.2))
BREATH['hand.L'] = (-16, 28, 12)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 28, 72), live({0: 'spread', 45: 'spread2', 90: 'spread'}, {0: 'rest', 48: 'rest2', 90: 'rest'}, {0: ('back', 0)}, 1.2, 1.5), loop=True, step=3)

L_ = 76
COIL = blow(m.fight(-1, .62, 1.10, 30, 18, (0, .30)), (-1.30, .45, -1.05), (-.42, .80, .28), (.5, .3, 1), (.80, -1.40, -.35))
LEAP = blow(air(-.45, .62, 8, 4, ((.10, .35, .15), (0, -.30, .75)), 8), (-1.15, .15, .55), (-.30, .74, .55), (.8, .2, .3), (1.35, -.75, -.50))
APEX = blow(air(-1.05, 1.05, -2, -16, ((.12, .75, .80), (0, .25, 1.15)), 14, -6), (-.55, -.10, 1.25), (-.22, .66, .72), (1, .1, .2), (1.55, -.55, .15), pole=(-1, .1, .3))
DIVE = blow(air(-1.55, .72, 34, 14, ((.12, .95, .55), (0, .35, .80)), 4, -26), (-.40, -.85, 1.20), (-.12, -.20, .97), (1, .1, .1), (1.45, .10, .10), pole=(-1, .2, .3))
STRIKE = blow(m.fight(-1, .80, 1.40, 14, 28, (0, -3.70)), (-.10, -1.50, -.95), (.10, -.92, -.38), (1, .1, .1), (1.45, .70, -.55), pole=(-1, .2, -.5))
SUNK = blow(m.fight(-1, .92, 1.42, 10, 32, (0, -3.62)), (-.05, -1.42, -1.10), (.16, -.92, -.36), (1, .1, .2), (1.45, .80, -.45), pole=(-1, .2, -.5))
RISE = blow(m.fight(-1, .45, 1.15, 22, 8, (0, -3.10)), (-1.05, -1.05, -.95), (-.36, -.86, -.22), (.7, 0, .7), (1.30, -.45, -1.05))
HOP = blow(air(-.62, .16, -4, 8, ((.10, -.10, .30), (0, -.55, .40)), 12), (-1.35, -.55, -.95), (-.42, -.80, -.12), (.5, -.1, .9), (1.45, -.55, -.80))
TOUCH = sword(proud(-.26, 4), (-1.66, -1.00, 3.55), (-.44, -.72, -.26), (.3, -.2, 1), left=(1.65, -.70, 3.70), lpole=(.9, .8, -.2))
K = m.blink({}, 68)
for e in ('eye.L', 'eye.R'):
    for f, v in ((8, 1), (16, 1.25), (HIT + 8, 1.25), (HIT + 18, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
for f, v in ((0, 0), (10, 0), (20, 6), (27, 24), (32, 22), (HIT, 0), (L_, 0)):       # the jaws open in the air and snap shut with the blow
    K.setdefault(f, {})['jaw'] = dict(rot=(v, 0, 0))
show(K, 'fx_gust0', (18, .4, (0, 0, 0)), (24, 1.9, (0, 0, 0)), (31, 2.6, (0, 0, 0)), (33, 0, (0, 0, 0)))
show(K, 'fx_gust1', (HIT, .3, (0, -3.0, 0)), (HIT + 7, 2.0, (0, -3.0, 0)), (HIT + 13, 2.7, (0, -3.0, 0)), (HIT + 15, 0, (0, -3.0, 0)))
for j in range(3):
    f0 = HIT - 3 + j; S_ = lambda f: .97 + .008 * (f - HIT + 3)            # one after the other they light up, together they fly on
    show(K, f'fx_cut{j}', (f0, S_(f0)), (HIT + 1, S_(HIT + 1), (0, 0, 0)), (HIT + 3, .88, (.05, -.60, -.24)), (HIT + 4, 0, (.07, -.95, -.40)))
show(K, 'fx_star', (HIT, .3), (HIT + 2, 1.2), (HIT + 6, .8), (HIT + 9, 0))
show(K, 'fx_seam', (HIT, (.5, .15, .5)), (HIT + 3, .55), (HIT + 12, .55), (HIT + 19, (.05, .55, .55)))
for i, n in enumerate(FL[2:5]):                                             # three tongues on the short crack, not a wall of fire
    f0 = HIT + 1 + i
    show(K, n, (f0, (.5, .5, .1)), (f0 + 4, (1.05, 1.05, 1.15)), (f0 + 9, (.95, .95, .92)), (f0 + 13, (.8, .8, 1.05)), (f0 + 19, (.12, .12, .25)))
for i, (n, d) in enumerate(BIT):
    q = d * (1.4 + .5 * (i % 3)); f0 = HIT + i % 2
    show(K, n, (f0, .4, (0, 0, 0)), (f0 + 6, 1.3, tuple(q * .8)), (f0 + 13, 1.0, tuple(q * 1.1)), (f0 + 20, 0, tuple(q * 1.15 - A(0, 0, .5))))
m.play('attack', L_, {10: COIL, 15: COIL, 21: LEAP, 27: APEX, 31: DIVE, HIT: STRIKE, HIT + 9: SUNK, 53: RISE, 61: HOP, 68: TOUCH}, K,
       live({0: 'spread', 10: 'up', 15: 'up', 21: 'down', 27: 'up', 32: 'swept', HIT - 1: 'swept', HIT + 5: 'wide', 47: 'wide', 54: 'up', 60: 'down', 72: 'spread'},
            {0: 'rest', 12: 'guard', 24: 'trail', HIT - 2: 'trail', HIT + 6: 'lash', 50: 'lash', 68: 'rest'},
            {0: ('back', 0), 15: ('back', .03), 24: ('back', .16), HIT + 10: ('back', .14), 66: ('back', 0)}, .6), step=1, hit=HIT)

L_, GA, GB = 68, 15, 48
def shield(p, dy=0.0):
    return blow(p, (-.42, -.80 + dy, -1.05), (.22, -.20, .95), (.5, .85, 0), (.42, -.90 + dy, -.05), pole=(-1, .3, -.6), lpole=(1, .3, -.6))
GUARD = shield(m.fight(-1, .52, 1.05, 12, 10, (0, .22)))
SHOCK = shield(m.fight(-1, .68, 1.12, 10, 14, (0, .58)), .10)
K = m.blink({}, 60)
for e in ('eye.L', 'eye.R'):
    for f, v in ((GA, 1), (GA + 5, 1.2), (GB, 1.2), (GB + 6, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
show(K, 'fx_seal', (GA - 2, .3), (GA + 3, 1.05), (GA + 6, 1.0), (30, 1.0, (0, 0, 0)), (33, 1.04, (0, .16, 0)), (39, 1.0, (0, 0, 0)), (GB - 2, 1.0, (0, 0, 0)), (GB + 4, 0, (0, 0, 0)))
show(K, 'fx_wave', (GA + 1, .4), (GA + 7, 1.2), (GA + 11, 0), (30, 0), (31, .4), (37, 1.4), (42, 1.75), (44, 0))
show(K, 'fx_gust0', (GA - 5, .4), (GA + 2, 1.5), (GA + 9, 2.1), (GA + 11, 0))
m.play('defend', L_, {GA - 3: GUARD, 30: GUARD, 33: SHOCK, 40: GUARD, GB: GUARD}, K,
       live({0: 'spread', 2: 'spread', GA: 'close', GB: 'close', GB + 9: 'wide', L_ - 2: 'spread'}, {0: 'rest', GA + 2: 'guard', GB: 'guard', L_ - 4: 'rest'},
            {0: ('back', 0), GA + 1: ('front', .0), 30: ('front', .0), 33: ('front', .10), 38: ('front', .0), GB: ('front', .0), GB + 13: ('back', 0)}, .5), step=1, guard=(GA, GB))

# he comes curled up in his own wings round the ring of light; it breaks, and he opens into the whole of himself
L_, OPN = 64, 27


def kneel(up=0.0, bow=1.0):
    p = m.stand(1, -4, 1, 0, .4)
    p['hips'] = dict(rot=(10 * bow, 0, -6), loc=(0, .15 * U, -(2.05 - up) * U)); p['spine'] = (16 * bow, 0, 2); p['chest'] = (16 * bow, 0, 3)
    p['neck'] = (14 * bow, 0, 0); p['head'] = (18 * bow, 0, 2)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.50 * U, -1.05 * U, an), (.30, -1, .3), 8)
    m.place(p, 'leg.R', (-.45 * U, 1.70 * U, an + .45 * U), (-.20, -1, -.8), quat((56, 0, -6)))
    return p


CURL = blow(kneel(), (-.45, -1.05, -1.25), (.20, -.35, .92), (.6, .8, 0), (.45, -1.05, -1.05), pole=(-1, .1, -.5), lpole=(1, .1, -.5))
STIR = blow(kneel(.22, .72), (-.50, -1.10, -1.05), (.10, -.35, .93), (.6, .8, 0), (.50, -1.10, -.85), pole=(-1, .1, -.5), lpole=(1, .1, -.5))
OPEN = proud(-.12, -13); OPEN['head'] = (-10, -3, -2)
OPEN = blow(OPEN, (-1.55, -.35, .75), (-.46, -.22, .86), (.4, -.9, 0), (1.75, -.50, .20), pole=(-.7, .8, -.6), lpole=(.7, .8, -.6))
K = {}
for e in ('eye.L', 'eye.R'):
    for f, v in ((0, .15), (OPN - 8, .15), (OPN - 2, 1.35), (OPN + 14, 1.2), (L_, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
for f, v in ((0, 0), (OPN, 0), (OPN + 5, 26), (OPN + 14, 24), (OPN + 20, 0), (L_, 0)):
    K.setdefault(f, {})['jaw'] = dict(rot=(v, 0, 0))
for f, v in ((0, .001), (OPN - 1, .001), (OPN + 7, 1.0), (L_, 1.0)):                      # the blade grows out of the fire in his hand
    K.setdefault(f, {})['sword'] = dict(scale=(v, v, v))
at_ = tuple(A(0, EGY - .12, EGZ) - LAND - A(0, .25, .30))
show(K, 'fx_star', (OPN - 3, .2, at_), (OPN + 1, 1.25, at_), (OPN + 5, .9, at_), (OPN + 11, 0, at_))
show(K, 'fx_gust0', (OPN - 1, .5), (OPN + 6, 2.2), (OPN + 13, 3.0), (OPN + 15, 0))
show(K, 'fx_gust1', (2, .3), (12, 1.15), (OPN - 4, 1.05), (OPN + 3, .3), (OPN + 4, 0))
for i, n in enumerate(FL):                                                # a circle of fire springs up where he opens
    a_ = 2 * pi * (i + .5) / 7; h0 = m.bones[n][0]; to = tuple(A(1.15 * sin(a_), -1.05 * cos(a_), .03) - h0); f0 = OPN + i % 3
    show(K, n, (f0, (.5, .5, .1), to), (f0 + 5, (1.25, 1.25, 1.45), to), (f0 + 10, (1.1, 1.1, 1.1), to), (f0 + 15, (.9, .9, 1.25), to), (f0 + 23, (.12, .12, .25), to))
for i, (n, d) in enumerate(BIT):
    o_ = A(0, -.9, 1.0) - LAND - UP * .2; q = d * (1.6 + .5 * (i % 3))
    show(K, n, (OPN - 1, .3, tuple(o_)), (OPN + 7, 1.4, tuple(o_ + q * .8)), (OPN + 16, 1.0, tuple(o_ + q * 1.1)), (OPN + 24, 0, tuple(o_ + q * 1.15 - A(0, 0, .6))))
m.play('summon', L_, {0: CURL, 14: CURL, OPN - 4: STIR, OPN - 1: STIR, OPN + 7: OPEN, OPN + 17: OPEN, L_: READY}, K,
       live({0: 'egg', OPN - 3: 'egg', OPN + 6: 'wide', OPN + 18: 'wide', L_ - 2: 'spread'}, {0: 'curl', OPN - 2: 'curl', OPN + 12: 'trail', L_ - 2: 'rest'},
            {0: ('egg', 0), OPN - 4: ('egg', 0), OPN: ('egg', .10), OPN + 9: ('back', .30), OPN + 19: ('back', .22), L_ - 4: ('back', 0)}, .5), step=1)


SHEETS = ('fx_cut', 'fx_gus', 'fx_sta', 'fx_sea', 'fx_wav')              # sheets of light live from their gradient: they keep every point


def thin(total):
    """Dense tailored parts give up triangles until the whole keeps to its budget: first the hide and the small gold, hardly the large calm
    plates; the skin of the wings and the effects stay as they are."""
    m._dress(); [f._dress() for f in m._forms]
    n = np.array([sum(len(q) - 2 for q in g.f) for g in m.parts], float)
    w = np.array([1.0 if g.mat == 'cloth' or list(g.w[1])[0][:6] in SHEETS or k < (170 if g.mat == 'metal' else 90) else
                  dict(skin=.62, metal=.72, glow=.95).get(g.mat.split(':')[0], 1.75 if k > 800 else 1.10) for g, k in zip(m.parts, n)])
    fix = np.array([g.mat == 'cloth' or list(g.w[1])[0][:6] in SHEETS or k < (170 if g.mat == 'metal' else 90) for g, k in zip(m.parts, n)])
    lo_, hi_ = .05, 1.5
    for _ in range(40):                                                   # the one factor that brings the sum to the budget
        r = (lo_ + hi_) / 2; t = (n * np.where(fix, 1, np.minimum(1, r * w))).sum()
        lo_, hi_ = (r, hi_) if t < total else (lo_, r)
    if '--count' in sys.argv:
        print('thin', round(r, 2), {k: int(sum(x for g, x in zip(m.parts, n) if g.mat.startswith(k))) for k in ('cloth', 'fx', 'bone', 'skin', 'metal', 'glow')})
    for g, k, f_, w_ in zip(m.parts, n, fix, w):
        if f_ or r * w_ >= 1:
            continue
        v0, w0 = g.v.copy(), g.w
        g.decimate(int(k * r * w_))
        if w0 and w0[0] == 'map':
            kd = KDTree(len(v0))
            for i, p in enumerate(v0):
                kd.insert(p, i)
            kd.balance(); near = [kd.find(p)[1] for p in g.v]
            g.w = ('map', {b_: np.broadcast_to(x, len(v0))[near] for b_, x in w0[1].items()}, 0)


CARD = dict(clip='idle', frame=45, yaw=-21, pitch=-5, zoom=2.42, shift=(.004, .15))
for a_ in sys.argv:
    if a_.startswith('--card='):                                          # try another picture: clip,frame,yaw,pitch,zoom,x,y
        c_ = a_[7:].split(',')
        CARD = dict(clip=c_[0], frame=int(c_[1]), yaw=float(c_[2]), pitch=float(c_[3]), zoom=float(c_[4]), shift=(float(c_[5]), float(c_[6])))
if __name__ == '__main__':
    if '--count' in sys.argv:
        m._dress()
        from collections import Counter
        c_ = Counter()
        for g in m.parts:
            c_[g.mat.split(':')[0], list(g.w[1])[0]] += sum(len(f) - 2 for f in g.f)
        thin(67000)
        print(sum(sum(len(f) - 2 for f in g.f) for g in m.parts), sum(c_.values()), c_.most_common(40), len(m.bones)); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = [a for a in sys.argv[2:] if a[:2] != '--'] or ['idle']
        size = next((int(a[7:]) for a in sys.argv if a.startswith('--size=')), 560)
        VIEWS = dict(body=(('body', 14, 4), ('body', 165, 8), ('body', 75, 5), ('body', 45, 58)), top=(('body', -135, 58), ('body', 0, 3), ('body', -50, 5), ('body', 215, 10)),
                     head=(('head', 0, 0), ('head', 35, 4), ('head', 90, 4), ('head', 160, 14)),
                     chest=(((A(0, 0, 2.2), 1.6), 10, 4), ((A(0, 0, 2.2), 1.6), 55, 6), ((A(0, 0, 1.55), 1.6), 10, 4), ((A(0, 0, 2.2), 1.8), 170, 10)),
                     legs=(((A(0, 0, .6), 1.5), 10, 4), ((A(0, 0, .6), 1.5), 150, 6), ((A(-.6, -.4, 1.45), 1.0), -30, 6), ((A(.6, -.2, 1.5), 1.0), 30, 4)))
        v = sum((VIEWS[w] for w in next((a[7:] for a in sys.argv if a.startswith('--view=')), 'body').split('+')), ())
        if len(fr) > 1:
            yw = next((float(a[6:]) for a in sys.argv if a.startswith('--yaw=')), 40)
            v = [((A(0, 0 if clip != 'attack' else -1.2, 1.9), 6.6 if clip == 'attack' else 5.4), yw, 10)] * len(fr)
        if '--thin' in sys.argv:
            thin(67000)
        m.preview(sys.argv[1], v, clip or None, [int(x) for x in fr] if len(fr) > 1 else int(fr[0]) if fr else 0, size=size, spp=4)
        from PIL import Image
        a = Image.open(sys.argv[1]); k = a.width // a.height
        if k > 4:
            o = Image.new('RGB', (4 * a.height, -(-k // 4) * a.height), '#5a5470')
            for i in range(k):
                o.paste(a.crop((i * a.height, 0, (i + 1) * a.height, a.height)), (i % 4 * a.height, i // 4 * a.height))
            o.save(sys.argv[1])
    else:
        thin(67000)
        m.finish(card=CARD, ao_tint='#4a1a14', ao=0 if DRAFT else .42, soft=1)
