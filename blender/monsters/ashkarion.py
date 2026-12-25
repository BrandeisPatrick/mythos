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

m = Human('ashkarion', 'Ashkarion, Dragon Knight Ascendant', H=3.14, build=dict(mix=1.05, wide=1.08, legs=1.07, jaw=.6, heads=7.9, arm=1.05),
          deck='Dragon', role='fusion', attribute='FIRE', type='Dragon', level=8, atk=3100, defense=2400, accent='#ff7a3a', range='melee', reach=4.0,
          lore='The wyrm still owed her one scale, and she still owed it a city; on the night both debts were paid, only one shadow left the ashes. '
               'It keeps the jaws shut when it walks, and those who have seen it say that something inside is smiling.')
m.budget = 120000
U = m.U
D0, D1, D2, D3 = '#4a0a16', '#98161f', '#d8342c', '#ff7050'               # crimson, dark to light
HIDE0, HIDE1 = '#4d1220', '#8a2430'                                       # the hide under the plates: a middle tone, never black
L0, L1, L2, L3 = '#1d1318', '#35242c', '#5a4350', '#8a6f7c'               # cooled lava
G0, G1, G2 = '#a8641c', '#f2b63e', '#ffe39a'                              # warm gold
F0, F1, F2, F3 = '#c8281a', '#ff6a1c', '#ffb52e', '#ffe9a0'               # fire
BONE0, BONE1 = '#d8a878', '#fff0d2'
VOID = '#12060a'
GF, GH = 'glow:#ff7a22', 'glow:#ffd06a'
SIDES = ((1, '.L'), (-1, '.R'))
V = lambda x, y, z: A(x, y, z) * U
HC = m.HC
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
    return 1.0 - d * .45, 1.0 + edge * .22 - deep * .46, .012


forge.SURFACES['drake'] = _drake
forge.CALM['drake'] = (1.0, .75)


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


def scale_(o, d, n, L, W, bend=8, cols=(D0, D1, D2), edge=G1, thick=.030, cup=-.24, shape=(12, .45, .60, .55), sides=14, curl=10, crest=.012, size=1.0, rimw=.075, plain=False):
    """One great dragon scale: dark at the root, bright at the free end, a rolled gold rim, small scales baked into it. Lengths in heads."""
    g = petal(o, d, n, L * U, W * U, bend, bud(*shape), thick * U, cup, sides, curl, crest * U)
    tone(g, [(0, cols[0]), (.40, cols[1]), (1, cols[2])], cols[0], edge, rimw, None)
    return (g if plain else g.surface('drake', size)).use('bone')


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


def band(at, d, r0, h=.05, seg=20, face=UP, col=G1):
    """A rolled gold ring of inner radius r0 (heads) round the axis d."""
    return lathe([(r0 * U * .75, -h * U), (r0 * U * 1.12, -h * .9 * U), (r0 * U * 1.24, 0), (r0 * U * 1.12, h * .9 * U), (r0 * U * .75, h * U)], seg, 1, 180).aim(at, d, face).paint(col).use('metal')


def ember(o, n, r0, tall=1.0, claws=8, up=UP):
    """A burning stone in a rolled gold setting with claws."""
    n = unit(n); u_ = unit(up - n * (up @ n)); sd = np.cross(u_, n); R = r0 * U
    def oval_(g):
        g.v = g.v + np.outer(((g.v - o) @ u_) * (tall - 1), u_)
        return g
    a = lathe([(0, -.5 * R), (1.30 * R, -.45 * R), (1.44 * R, 0), (1.32 * R, .26 * R), (1.10 * R, .28 * R), (.98 * R, .12 * R)], 32, 2, 180).aim(o, n, u_).paint(G1).use('metal')
    b = lathe([(1.03 * R, .05 * R), (.90 * R, .42 * R), (.55 * R, .68 * R), (0, .78 * R)], 28, 2, 180).aim(o, n, u_)
    k, s_ = (b.v - o) @ u_ / R, (b.v - o) @ sd / R
    b.col[:, :3] = ramp([(0, F3), (.45, F2), (.85, F1), (1.1, F0)], np.hypot(k + .15, s_))
    out = [oval_(a), oval_(b.use(GF))]
    for i in range(claws):
        t = 2 * pi * (i + .5) / claws
        d = u_ * cos(t) * tall + sd * sin(t)
        P = np.array([o + d * R * 1.50 + n * .05 * R, o + d * R * 1.42 + n * .42 * R, o + d * R * 1.10 + n * .72 * R, o + d * R * .84 + n * .74 * R])
        out.append(rod(P, np.array([.19, .17, .12, .06]) * R, 8, 3).paint(G1).use('metal'))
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
            g.surface('drake', col.size)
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
m.shell(lambda c: lo(c.headless, 140.4 - c.z, c.trunk + 1.5), .007, Lay(hide, round_trunk), None, mat='skin', relax=1)

# ================================================================ trunk: a breast like a dragon's, a belly of broad scutes
bust = lambda c: 132.0 - c.z - .14 * np.maximum(c.ax - 8.5, 0) ** 1.35
crim = lambda z0, z1, k=1.0: (lambda c: ramp([(0, D0), (.45, D1), (1, D2)], (c.z - z0) / (z1 - z0)))
breast = lambda c: lo(c.z - 110.0 + .42 * np.maximum(10 - c.ax, 0) * (c.y < 2) - .10 * c.ax, bust(c), c.trunk + 1)
m.shell(breast, .050, Lay(crim(104, 131)), G1, mat='bone', relax=16, trim_r=.015,
        lift=lambda c: (.060 * np.exp(-((c.ax - 7.2) / 5.4) ** 2 - ((c.z - 121.5) / 6.5) ** 2) + .035 * np.exp(-(c.ax / 3.2) ** 2)) * (c.y < 0) * smoothstep(c.z, 108, 116))
for j in range(5):                                                       # five lames round the waist, one under the other; in front they turn into belly scutes
    aa = np.linspace(0, 2 * pi, 60, endpoint=False)
    dip = -1.9 * np.maximum(cos(aa), 0) ** 3
    z_ = 95.8 + 3.5 * j
    row = lambda h, o: m.torso(aa, z_ + h + dip, o * U)
    bul = .020 * np.exp(-(((aa + pi) % (2 * pi) - pi) / .42) ** 2)
    rows = [row(h, o + bul) for h, o in ((4.9, .016), (3.4, .050), (1.8, .076), (.5, .088), (-.1, .080), (-.3, .045))]
    g = _stitch(rows, False, 180)
    k_, a_ = np.repeat([0, .2, .55, .9, 1, .2], 60), np.tile((aa + pi) % (2 * pi) - pi, 6)
    g.col[:, :3] = ramp([(0, D0), (.6, D1), (1, D2)], k_)
    g.tint(L1, smoothstep(np.abs(a_), .52, .44)); g.tint(L3, smoothstep(np.abs(a_), .50, .40) * smoothstep(k_, .3, 1) * .55)
    w = float(smoothstep(z_, 95, 110))
    W_ = {'hips': .75 * (1 - w), 'spine': .25 + .35 * w, 'chest': .40 * w}
    wput(g.use('bone'), W_)
    fr = np.linspace(-.47, .47, 20); P_ = m.torso(fr, z_ - .15 - 1.9 * cos(fr) ** 3, (.090 + .020 * np.exp(-(fr / .42) ** 2)) * U)
    wput(cord(P_, np.stack([sin(fr), -cos(fr), 0 * fr], 1), .015 * U * np.minimum(1, 6 * (1 - np.abs(fr) / .47) + .25), .8, False, None, F2, 6, GF), W_)      # a line of heat under each scute
s0 = m.spot(0, 120.5)                                                    # the furnace
hn = unit(s0[1] * [0, 1, .4]); HO_ = s0[0] + hn * .125 * U
for g in ember(HO_, hn, .150, 1.28, 8):
    put(g, 'chest')
for q in (1, -1):                                                        # fire runs from it over the breast in two inlaid lines
    m.draw([(2.8, 117.0), (4.6, 114.8), (7.6, 114.6), (10.4, 116.6), (12.2, 120.0)], off=.095, r=.013, col=F2, mirror=True, mat=GF) if q > 0 else None
m.draw([(3.2, 126.0), (5.6, 128.0), (8.4, 127.8), (10.8, 125.6)], off=.088, r=.010, col=G1, mirror=True)
m.gorget((D0, D2), 2, trim=G1, high=140.2, point=2.4)

# ================================================================ the dragon's head is the helmet
def skull_(stations, res=6, cross=4):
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
         (-.24, [(0, .07), (.24, .06), (.405, .035), (.465, .12), (.425, .25), (.365, .395), (.18, .505), (0, .545)]),
         (-.44, [(0, .07), (.20, .07), (.325, .065), (.365, .14), (.315, .23), (.275, .325), (.14, .415), (0, .45)]),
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
g.tint(VOID, smoothstep(g.ring, .74, .82))
put(g.use('bone'), 'jaw')


def edge_(table, k, y):
    t = sorted(table)
    return A(np.interp(y, [q[0] for q in t], [q[1][k][0] for q in t]), y, np.interp(y, [q[0] for q in t], [q[1][k][1] for q in t]))


g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, -.010 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
put(g.paint(VOID).use('cloth').surface('smooth', 0, 0), 'head')           # the dark inside
m.eyes('#ffd24a', x=.205, z=-.075, w=.118, h=.052, slant=.42, lift=.030)
for table, k, bone, sg, ys in ((UPPER, 2, 'head', -1, np.linspace(-.985, .02, 24)), (LOWER, 3, 'jaw', 1, np.linspace(-.875, .0, 22))):
    for q in (1, -1):                                                     # gold runs along both lips
        P = np.array([HC + (edge_(table, k, y) * [q, 1, 1] + A(q * .012, 0, sg * .004)) * U for y in ys])
        put(cord(P, A(q, -.3, sg * .4), .017 * U, .9, False, None, G1, 8), bone)
TEETH = [(UPPER, 1.7, 'head', -1, ((-.955, .19, .034), (-.83, .115, .026), (-.70, .165, .031), (-.565, .105, .025), (-.44, .105, .025), (-.30, .125, .027), (-.17, .09, .023))),
         (LOWER, 3.4, 'jaw', 1, ((-.845, .125, .026), (-.755, .17, .030), (-.63, .115, .025), (-.505, .105, .024), (-.37, .105, .024), (-.235, .10, .023)))]
for table, k, bone, sg, row in TEETH:                                     # teeth that lock into each other
    for y, L, r in row:
        a_, b_ = edge_(table, int(k), y), edge_(table, int(k) + 1, y); p = a_ + (b_ - a_) * (k % 1)
        P = [HC + (p + A(0, 0, -sg * .03)) * U, HC + (p + A(.004, -.010, sg * L * .5)) * U, HC + (p + A(-.012, -.002, sg * L)) * U]
        put(rod(P, np.array([r, r * .78, .008]) * U, 9, 4).grad(BONE0, BONE1, (0, 0, sg)).use('bone'), bone, True)

# ================================================================ the wings: directions first, then bones, then skin
rootW = A(.165, .245, 2.47) / 3.14 * m.H
LARM, LFIN = (.70, .84), ((.62, .58, .52), (.74, .68, .62), (.88, .82, .74), (.84, .78, .70))
N3 = lambda M: M / (np.linalg.norm(M, axis=-1, keepdims=True) + 1e-12)


def form(arm, base, tip, follow=.35, mid=None):
    """One way to hold the left wing: directions of the two arm bones, of the four fingers at the root and at the tip."""
    out = [N3(A(*d)) for d in arm]
    for i in range(4):
        a, b = N3(A(*base[i])), N3(A(*tip[i])); c = N3(a + b) if mid is None else N3(A(*mid[i]))
        out += [a, c, b]
    return dict(d=np.array(out), follow=follow)


FORM = dict(
    cape=form(((.46, .46, .76), (.50, -.12, .86)),
              ((.90, .10, .16), (.80, .20, -.38), (.52, .30, -.78), (.16, .32, -.93)),
              ((.40, .24, -.88), (.16, .22, -.96), (-.02, .20, -.98), (-.16, .16, -.97))))


def joints(d, root=rootW):
    """Joint positions of the wing for its 14 directions: arm (3 points), four fingers (4 points each)."""
    W1 = root + d[0] * LARM[0]; W2 = W1 + d[1] * LARM[1]
    F = []
    for i in range(4):
        P = [W2]
        for k in range(3):
            P.append(P[-1] + d[2 + 3 * i + k] * LFIN[i][k])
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


CR, RO = 12, 22                                                           # columns in a panel, rows from the root to the hem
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
    fold = .135 * sin(pi * t) ** .8 * sin(pi * np.minimum(k * .92 + .04, 1)) + .034 * sin(3 * pi * t) * smoothstep(k, .15, .9) * (1 if i < 3 else .7)
    return p, w, fold + o


def out_dir(i, t):
    """Direction out of the panel (the back of the wing)."""
    a = rib_at(i, .6) - rib_at(i, .1); b = rib_at(min(i + 1, 4), .6) - rib_at(i, .6)
    n = unit(np.cross(a, b)); return n if n[1] > 0 else -n


COLT = [(i, k / CR) for i in range(4) for k in range(CR)] + [(3, 1.0)]
ND = []
for i, t in COLT:                                                         # the direction turns smoothly from panel to panel
    x = i + t; j0 = int(np.clip(np.floor(x - .5), 0, 3)); j1 = min(j0 + 1, 3); r = np.clip(x - .5 - j0, 0, 1)
    ND.append(unit(out_dir(j0, 0) * (1 - r) + out_dir(j1, 0) * r))
TH = .0085
P1, P2, WW = [], [], []
for (i, t), n in zip(COLT, ND):
    p, w, f = skin_at(i, t, UU); q = p + np.outer(f, n)
    P1.append(q + n * TH * (1.0)); P2.append(q - n * TH); WW.append(w)
P1, P2, WW = (np.array(x) for x in (P1, P2, WW))                          # columns x rows x 3
nc, nr = P1.shape[:2]
idx = np.arange(nc * nr).reshape(nc, nr)
f1 = [(idx[a, b], idx[a, b + 1], idx[a + 1, b + 1], idx[a + 1, b]) for a in range(nc - 1) for b in range(nr - 1)]
g = Geo(P1.reshape(-1, 3), f1, sharp=180)
if (g.normals() * np.repeat(np.array(ND), nr, 0)).sum() < 0:
    f1 = [x[::-1] for x in f1]
n_ = nc * nr
f2 = [tuple(x + n_ for x in f[::-1]) for f in f1]
border = [(idx[a, nr - 1], idx[a + 1, nr - 1]) for a in range(nc - 1)] + [(idx[0, b], idx[0, b + 1]) for b in range(nr - 1)] + [(idx[nc - 1, b], idx[nc - 1, b + 1]) for b in range(nr - 1)] + [(idx[a, 0], idx[a + 1, 0]) for a in range(nc - 1)]
have = {(f[k], f[(k + 1) % 4]) for f in f1 for k in range(4)}
f3 = [((b, a, a + n_, b + n_) if (a, b) in have else (a, b, b + n_, a + n_)) for a, b in border]
g = Geo(np.vstack([P1.reshape(-1, 3), P2.reshape(-1, 3)]), f1 + f2 + f3, mat='cloth', sharp=180)
uu = np.tile(np.tile(UU, nc), 2); rb = np.tile(np.repeat([abs(cos(pi * t)) for _, t in COLT], nr), 2); back = np.arange(2 * n_) < n_
fo = np.tile(np.repeat([.5 + .5 * cos(3 * pi * t) * (1 if True else 0) for _, t in COLT], nr), 2)
g.col[:, :3] = ramp([(0, '#5a0d1a'), (.45, '#8e1622'), (.80, '#c42a26'), (.95, '#f0682c'), (1, '#ffb04a')], uu - .10 * smoothstep(rb, .55, 1) * (uu < .93) - .06 * fo * smoothstep(uu, .2, .8) * (uu < .9))
g.col[~back, :3] = ramp([(0, '#7a1a1c'), (.40, '#c23a26'), (.78, '#f0762e'), (1, '#ffc862')], uu - .16 * smoothstep(rb, .5, 1) * (uu < .95) - .10 * fo * smoothstep(uu, .1, .7) * (uu < .9))[~back]
g.w = ('map', {b: np.tile(WW[:, :, j].reshape(-1), 2) for j, b in enumerate(NAMES)}, 0)
m.add(g); m.add(mir_(g))
hem = (P1[:, -1] + P2[:, -1]) / 2                                         # a rolled hem of gold
c = cord(hem, np.array(ND), .015, 1, False, None, G1, 7)
hw = np.vstack([np.repeat(WW[:, -1], 7, 0), WW[:1, -1], WW[-1:, -1]])
c.w = ('map', {b: hw[:, j] for j, b in enumerate(NAMES)}, 0)
m.add(c); m.add(mir_(c))


def rib_weights(i, u):
    w = rib_w(i, u); return {b: w[:, j] for j, b in enumerate(NAMES) if w[:, j].max() > 0}


for i in range(4):                                                        # finger bones, with a knuckle at every joint and a claw at the end
    L = np.cumsum((0,) + LFIN[i]) / sum(LFIN[i])
    q = np.linspace(0, 1, 26); P = rib_at(i, q)
    r = np.interp(q, [0, .1, 1], [.050, .044, .017]) + .012 * sum(np.exp(-((q - x) / .022) ** 2) for x in L[1:3])
    g = tube(P, r, 10, 1, sharp=180, cap='flat')
    t = near_t(g.v, P)
    g.col[:, :3] = ramp([(0, D1), (.5, D0), (1, D1)], t)
    g.w = ('map', rib_weights(i, t), 0); m.add(g.use('bone')); m.add(mir_(g))
    d = unit(P[-1] - P[-3]); n = out_dir(min(i, 3), 0)
    e = P[-1]
    h, _ = horn_([e - d * .05, e + d * .05, e + d * .12 - n * .012, e + d * .20 - n * .05], .064, (L1, L1, '#a8583c', '#ffc890'), 9, 4, False, tip=.012)
    put(h, f'f{i}2.L', True)
    for x in L[1:3]:
        x0 = rib_at(i, x); d0 = unit(rib_at(i, x + .02) - rib_at(i, x - .02))
        put(band(x0, d0, .092 - .02 * x, .045, 14, A(0, 1, 0)), f'f{i}{1 if x < .5 else 2}.L', True)
g = tube(ARM0, [.095, .078, .060], 14, 8, sharp=180); g.grad(D0, D1, 'z')  # the arm of the wing under two long shells
g.w = ('map', (lambda x: {'wing1.L': 1 - smoothstep(x, .42, .58), 'wing2.L': smoothstep(x, .42, .58)})(near_t(g.v, spline(ARM0, 20))), 0)
m.add(g.use('skin').surface('drake')); m.add(mir_(g.surface('drake')))
for a_, e_, b_, W_, n0 in ((ARM0[1], ARM0[0], 'wing1.L', .60, 2), (ARM0[2], ARM0[1], 'wing2.L', .52, 3)):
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

# ================================================================ the tail
TROOT = A(0, .20, 1.66) / 3.14 * m.H
LT = (.36, .38, .38, .38, .36, .34, .32, .30)
TAILF = dict(rest=N3(np.array([(0, .72, -.69), (.12, .72, -.68), (.30, .72, -.62), (.55, .74, -.38), (.82, .55, -.12), (.96, .15, .06), (.88, -.35, .20), (.66, -.62, .36)], float)))


def tail_pts(d, root=TROOT):
    return np.vstack([root, root + np.cumsum(d * np.array(LT)[:, None], 0)])


T0 = tail_pts(TAILF['rest'])
TB = m.chain('tail', T0, 'hips')
tc = spline(T0, 9); tq = np.linspace(0, 1, len(tc))
tT, tS, tN = frame_along(tc, A(0, .5, .86))                               # along, across, up its back
tr_ = np.interp(tq, [0, .12, .5, .85, 1], [.205, .185, .118, .062, .040])


def tail_w(t):
    """Weights along the tail, t 0..1."""
    x = np.asarray(t, float) * 8; w = {}
    for k, b in enumerate(TB):
        a = 1.0 if k == 0 else smoothstep(x, k - .35, k + .35); e = 0.0 if k == 7 else smoothstep(x, k + .65, k + 1.35)
        w[b] = a * (1 - e)
    return w


an = np.linspace(0, 2 * pi, 22, endpoint=False)
g = _stitch([tc[i] + np.outer(cos(an) * tr_[i] * .96, tS[i]) + np.outer(sin(an) * tr_[i], tN[i]) for i in range(len(tc))], True, 180)
tt, au = np.concatenate([np.repeat(tq, 22), [0, 1]]), np.concatenate([np.tile(an, len(tc)), [0, 0]])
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
for k in range(13):                                                       # and a row of plates down its back, large to small
    t = .04 + .92 * k / 13; x = t * (len(tc) - 1); j = int(x)
    r = np.interp(t, tq, tr_); s_ = 1 - .62 * t
    g = scale_(tc[j] + tN[j] * r * .72, unit(tT[j] * .88 + tN[j] * .46), tN[j], .58 * s_, .50 * s_, 6, thick=.034 * s_ + .006, cup=-.36, shape=(10, .72, .45, .45), sides=12, curl=12, crest=.055 * s_)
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
    a = np.radians(np.linspace(-76, 82, 52)); k = np.linspace(0, 1, 52)
    P = RO_ + np.stack([q * RR * cos(a), 0 * a, RR * sin(a)], 1)
    wd = U * (.030 + .105 * sin(pi * k) ** .75)
    g = sweep(P, FRONT, wd, np.minimum(.050 * U, wd * .75), 0, 16, .0)
    g.col[:, :3] = ramp([(0, G0), (.25, G1), (.5, G2), (.75, G1), (1, G0)], g.t)
    put(g.use('metal'), b)
    for sg in (1, -1):                                                    # light inlaid on both faces
        put(sweep(P[4:-4] + A(0, -sg * .044 * U, 0), FRONT * sg, wd[4:-4] * .42, .014 * U, 0, 8).paint(F3).use(GH), b)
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
h = np.linspace(0, 1, 60)
put(cord(g_ + np.outer(.036 * cos(h * 44), sd) + np.outer(.036 * sin(h * 44), pn) + np.outer(-.38 + .58 * h, ax), np.outer(cos(h * 44), sd) + np.outer(sin(h * 44), pn), .0085, 1, False, None, D2, 6, 'skin'), 'sword')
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
hz = np.concatenate([np.linspace(0, .86, 26), [.90, .935, .96, .98, .992, 1.0]])
hw_ = np.interp(hz, *zip(*spline(np.array([(0, .135), (.10, .165), (.30, .150), (.55, .158), (.76, .196), (.88, .170), (.95, .110), (.985, .056), (1.0, .010)]), 6)))
zb = lambda q: ZB0 + (ZB1 - ZB0) * np.asarray(q, float)
g = sweep(np.array([B(0, 0, z) for z in zb(hz)]), pn, hw_, np.minimum(.040, hw_ * .5), 0, 28, 0, True, .82)
g.col[:, :3] = ramp([(0, L1), (.55, L0), (.78, L2), (.90, '#a83a26'), (1, '#ffb45a')], np.abs(g.u))
put(g.use('bone'), 'sword')
for sg in (1, -1):
    k = np.linspace(0, 1, 26)
    core = .034 * np.minimum(1, k * 8 + .35) * (1 - k ** 3) ** .8 + .003
    P = np.array([B(0, sg * .0385, z) for z in zb(.02 + .86 * k)])
    put(sweep(P, pn * sg, core * 1.75, .012, 0, 10, 0, True, .8).paint('#a83018').use('bone'), 'sword')       # a red-hot bed
    g = sweep(P + pn * sg * .009, pn * sg, core, .012, 0, 10); g.col[:, :3] = ramp([(0, F3), (.6, F2), (1, F1)], np.abs(g.u)); put(g.use(GF), 'sword')
    for j in range(5):                                                    # veins of heat that run from the core towards the edge
        for q in (1, -1):
            z0 = .10 + .155 * j; e = np.linspace(0, 1, 9)
            wz = np.interp(z0 + .10, hz, hw_)
            x_ = q * (.030 + (wz * .80 - .030) * e); z_ = z0 + .115 * e ** .75
            th_ = .0405 * np.sqrt(np.maximum(1 - (np.abs(x_) / np.interp(z_, hz, hw_)) ** 2.4, .02))
            put(cord(np.array([B(x, sg * (y + .001), z) for x, y, z in zip(x_, th_, zb(z_))]), pn * sg, .0125 * (1 - e ** 2 * .75), .8, False, None, F2, 6, GF), 'sword')

# ================================================================ posture
S_AT = lambda x, y, z: A(x, y, z) * U


def sword(p, at, along, flat=(1, 0, 0), left=None, pole=(-.9, .5, -.7), lpole=(.9, .5, -.7), both=False, lw=None):
    """The right hand at a point (heads), the blade along a direction, its face towards `flat`; the left hand on the grip or at a place of its own."""
    al = unit(A(*along)); m.hold(p, -1, V(*at), al, A(*flat), pole)
    if both:
        m.hold(p, 1, V(*at) - al * .30, al, A(*flat) * [-1, 1, 1], lpole)
    elif left is not None:
        m.place(p, 'arm.L', V(*left), lpole, lw)
    return p


def proud(dz=0.0, tilt=0.0):
    """Feet apart, the weight on the left leg, the right foot forward, shoulders turned against the hips, the chin down."""
    p = m.fight(-1, .06, .80, 22, -3)
    p['hips'] = dict(rot=(-1, -4, 17), loc=(.12 * U, .06 * U, (-.13 + dz) * U))
    p['spine'] = (-3, 3, -7); p['chest'] = (-3 + tilt, 5, -14); p['neck'] = (6, -2, 2); p['head'] = (3 - tilt, -3, -2)
    m.place(p, 'leg.L', (.66 * U, .36 * U, m.P['ankle'][2]), (.8, -1, 0), 40)
    m.place(p, 'leg.R', (-.50 * U, -.66 * U, m.P['ankle'][2]), (-.40, -1, .1), -14)
    return p


READY = sword(proud(), (-1.62, -.95, 3.75), (-.52, -.62, -.30), (.3, -.2, 1), left=(1.55, -.55, 3.85), lpole=(.9, .8, -.2), lw=None)
READY['hand.L'] = (-14, 22, 10)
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
    A_, B_, w = pick(f); fol = A_['follow'] * (1 - w) + B_['follow'] * w
    W = yaw_of(cq).slerp(cq, fol)
    for q, n in SIDES:
        s = A(q, 1, 1)
        r = np.array(a.at('chest', rootW * s))
        D = np.array([W @ Vector(x * s) for x in d])
        arm, F = joints(D, r)
        flank = [np.array(a.at(b, x * s)) for b, x in zip(('chest', 'spine', 'hips'), FLANK)]
        z0 = FIN0[0][3] - FIN0[3][3]; z1 = F[0][3] - F[3][3]
        for b, nm in ((0, 'wing1'), (1, 'wing2')):
            d0 = ARM0[b + 1] - ARM0[b]
            a.turn(nm + n, turnto(d0 * s, z0 * s, D[b], z1))
        for i in range(4):
            for k in range(3):
                d0 = FIN0[i][k + 1] - FIN0[i][k]
                a.turn(f'f{i}{k}' + n, turnto(d0 * s, neighbours(FIN0, i, k, FLANK) * s, D[2 + 3 * i + k], neighbours(F, i, k, flank)))


def tail_at(a, f, plan, amp=1.0, cycles=1):
    t = sorted(plan)
    hq = yaw_of(a.d('hips').to_quaternion())
    up = A(0, .5, .86)
    for k in range(8):
        g = f - (0 if a.loop else .7 * k)
        j = max([x for x in range(len(t)) if t[x] <= max(g, t[0])]); j1 = min(j + 1, len(t) - 1); w = float(smoothstep(g, t[j], t[j1])) if j1 > j else 0.0
        d = N3(TAILF[plan[t[j]]][k] * (1 - w) + TAILF[plan[t[j1]]][k] * w)
        sw = math.radians(amp * (2.0 + 1.6 * k)) * sin(2 * pi * f * cycles / (a.L if a.loop else 50) - .55 * k)
        d = A(d[0] * cos(sw) - d[1] * sin(sw), d[0] * sin(sw) + d[1] * cos(sw), d[2])
        a.turn(TB[k], turnto(TAILF['rest'][k], up, np.array(hq @ Vector(d)), np.array(hq @ Vector(up))))


def live(wing, tail, ring_=None, amp=1.0, tamp=1.0, cycles=1):
    def run(a, f):
        wings_at(a, f, wing, amp); tail_at(a, f, tail, tamp, cycles)
        if ring_:
            ring_(a, f)
    return run


def halo_rest(a, f):
    for q, n in SIDES:
        s_ = sin(2 * pi * f / (a.L if a.loop else 90))
        a._set('halo' + n, Quaternion((0, 1, 0), q * .02 * s_), Vector((q * .010 * s_, 0, q * (.055 + .012 * s_))))


BREATH = sword(proud(-.030, -2.5), (-1.64, -.93, 3.71), (-.52, -.62, -.28), (.3, -.2, 1), left=(1.58, -.53, 3.82), lpole=(.9, .8, -.2))
BREATH['hand.L'] = (-14, 26, 10)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 28, 72), live({0: 'cape'}, {0: 'rest'}, halo_rest), loop=True, step=3)

CARD = dict(clip='idle', frame=0, yaw=16, pitch=-4, zoom=1.2, shift=(0, 0))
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
        print(sum(c_.values()), c_.most_common(40), len(m.bones)); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = [a for a in sys.argv[2:] if a[:2] != '--'] or ['idle']
        size = next((int(a[7:]) for a in sys.argv if a.startswith('--size=')), 560)
        VIEWS = dict(body=(('body', 14, 4), ('body', 165, 8), ('body', 60, 5), ('body', 45, 58)),
                     head=(('head', 0, 0), ('head', 35, 4), ('head', 90, 4), ('head', 160, 14)),
                     chest=(((A(0, 0, 2.2), 1.5), 10, 4), ((A(0, 0, 2.2), 1.5), 50, 6), ((A(0, 0, 1.6), 1.5), 10, 4), ((A(0, 0, 2.2), 1.7), 170, 10)))
        v = VIEWS[next((a[7:] for a in sys.argv if a.startswith('--view=')), 'body')]
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if len(fr) > 1 else v, clip or None, [int(x) for x in fr] if len(fr) > 1 else int(fr[0]) if fr else 0, size=size, spp=4)
    else:
        m.finish(card=CARD, ao_tint='#4a1a14', ao=0 if DRAFT else .42, soft=1)
