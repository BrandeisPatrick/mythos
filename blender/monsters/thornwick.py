"""Thornwick, Fencer of the Hedgerow: a slender fencer in a coat of overlapping green leaves. His head is the closed bud of a pale flower with a slit of
light, a ruff of petals round the neck makes him a whole blossom from above. A long thorn is his rapier, woven branches are his buckler.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Human('thornwick', 'Thornwick, Fencer of the Hedgerow', H=1.80, build=dict(BUILD['m'], wide=.89, mix=.86, heads=7.7, legs=1.12, arm=.95), deck='Garden', role='small', attribute='EARTH', type='Plant', level=4,
          atk=1800, defense=1300, accent='#fff0a0', range='melee', reach=3.3,
          lore='Two neighbours planted him to mark where one garden ended and the next began. '
               'He has moved the line a step further every spring, and by now both of them ask him before they come in.')
m.budget = 120000
THIN = .62
U = m.U
G0, G1, G2, G3 = '#14481f', '#2f8433', '#62b84a', '#cdf08c'                # leaf green, dark to light
P0, P1, P2 = '#8a70d8', '#e6defa', '#fffdf4'                              # the flower: violet edge, white
W0, W1, W2 = '#4a2c16', '#8a5a30', '#d9b57c'                              # wood
SUIT = '#2f5a34'
VEST = ('#b9d488', '#eef8c8')
EDGE = '#d9f59c'
EYE = '#fff0a0'
gs = lambda q, s: np.exp(-(q / s) ** 2)

m.hands(left=205, right=232)
for q_ in (1, -1):
    _g, _a, _p = m.grip[q_]
    m.grip[q_] = (_g + q_ * -1 * np.cross(_a, _p) * .155 * U * (1 if q_ < 0 else 1) - _p * .205 * U, _a, _p)
m.suit(SUIT)
# gloves and boots
m.shell(lambda c: lo((c.fo - .70) * 24, c.arm + 1), .014, '#6b4426', W2, mat='skin')

# ---------------------------------------------------------------- the head: a closed bud, leaning back at its tip
PRZ = (np.array([-.66, -.52, -.36, -.16, .06, .28, .50, .72, .90, 1.02]), np.array([.17, .25, .355, .435, .460, .445, .385, .285, .170, .060]))
def surf(az, z, off=0.0):
    """Point of the bud: az 0 = front, z in heads from the middle of the head."""
    az, z, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (az, z, off)))
    r = pchip(*PRZ, np.clip(z, -.66, 1.02).ravel()).reshape(z.shape) + off
    lean = .30 * np.maximum(z - .15, 0) ** 1.7
    return m.HC + np.stack([r * sin(az), -r * 1.05 * cos(az) + lean + .02, z], -1) * U


def patch(z0, z1, a0, a1, off, cols, twist=0.0, nz=15, na=13, thick=.022, roll=.030, edge=P0, ew=.16, bone='head', mat='bone', lift=None, vein=None, tipw=.02):
    """A petal lying on the bud: a0(t), a1(t) are its two sides from bottom (t 0) to top (1); z0(u), z1(u) its ends (u -1..1 across)."""
    t, u = np.linspace(0, 1, nz), np.linspace(-1, 1, na)
    f = lambda q, x: q(x) if callable(q) else np.full(np.shape(x), float(q))
    T, V = np.meshgrid(t, u, indexing='ij')
    Z = f(z0, V) + (f(z1, V) - f(z0, V)) * T
    a, b = f(a0, T), f(a1, T)
    AZ = (a + b) / 2 + (b - a) / 2 * V + twist * T
    o = off + .012 * (1 - V ** 2) + roll * (np.abs(V) ** 6) + (0 if lift is None else lift(T, V))
    X1, X2 = surf(AZ, Z, o + thick / 2), surf(AZ, Z, o - thick / 2)
    rows = [np.vstack([p, q[::-1]]) for p, q in zip(X1, X2)]
    g = _stitch(rows, True, 180)
    vv = np.concatenate([np.tile(np.concatenate([u, u[::-1]]), nz), [0, 0]]); tt = np.concatenate([np.repeat(t, 2 * na), [0, 1]])
    g.col[:, :3] = ramp(cols, tt)
    if vein:
        g.tint(vein, .55 * gs(vv, .06) + .30 * smoothstep(np.abs(((tt * 5 - np.abs(vv) * .9) % 1) - .5), .42, .5) * (np.abs(vv) < .85))
    if vein is None and nz > 14:                                             # fine lines run up the petal
        g.tint(P0, .34 * gs(((vv * 2.5) % 1) - .5, .10) * smoothstep(tt, .02, .30))
    if edge:
        g.tint(edge, smoothstep(np.abs(vv), 1 - ew - .10, 1 - ew + .06))
    return m.add(g.use(mat), bone)


g = rings([surf(np.linspace(-pi, pi, 32, endpoint=False), z, -.055) for z in np.linspace(-.60, .98, 18)], True)
g.paint('#150f22'); g.tint('#6a4fc0', smoothstep((g.v[:, 2] - m.HC[2]) / U, .35, .55)); m.add(g.use('cloth').surface('smooth', 0, 0), 'head')
brow = lambda az: .082 + .120 * np.abs(az)                                  # lower edge of the upper petals: low in the middle, rising outwards
cheek = lambda az: -.035 + .085 * np.abs(az)                                # upper edge of the lower ones
HOODC = [(0, '#f2f6dc'), (.25, P2), (.70, P1), (1, '#a78fe6')]
def TAPER(l, h, t, side):
    """A petal keeps its width up to two thirds of its height and then runs to a point."""
    c, w = (l + h) / 2, (h - l) / 2 * np.maximum(1 - np.clip((t - .62) / .38, 0, 1) ** 1.8, .04)
    return c + (w if side else -w)


TIPS = lambda T, V: .050 * smoothstep(T, .72, 1.0)                          # the points stand a little away from each other
for q in (-1, 1):                                                          # two petals fold over the brow, his left one on top
    a_in, a_out = -.10 * q, 1.42 * q
    lo_, hi_ = (min(a_in, a_out), max(a_in, a_out))
    patch(lambda u, l=lo_, h=hi_: brow((l + h) / 2 + (h - l) / 2 * u), 1.02 - .02 * q, lambda t, l=lo_, h=hi_: TAPER(l, h, t, 0), lambda t, l=lo_, h=hi_: TAPER(l, h, t, 1), .030 if q < 0 else .052, HOODC, twist=.35, nz=20, na=15, lift=TIPS)
for a, w, o in ((2.05, .80, .012), (-2.05, .80, .020), (pi, .95, .040)):       # three petals close the back
    patch(lambda u: -.44 + .16 * u ** 2, 1.03, lambda t, a=a, w=w: TAPER(a - w, a + w, t, 0), lambda t, a=a, w=w: TAPER(a - w, a + w, t, 1), o, HOODC, twist=.35, nz=18, na=11, lift=TIPS)
patch(-.62, lambda u: cheek(1.45 * u), lambda t: -1.45 + 0 * t, lambda t: 1.45 + 0 * t, .020, [(0, G2), (.35, P1), (1, P2)], na=23, nz=12, edge=None)
P = surf(np.linspace(-1.42, 1.42, 41), cheek(np.linspace(-1.42, 1.42, 41)), .038)      # rolled edges of the slit
m.add(cord(P, P - m.HC, .019 * U, 1, False, None, P0, 8, 'bone'), 'head')
for q in (-1, 1):
    a = np.linspace(-.10, 1.40, 27) * q
    P = surf(a, brow(a), .046 if q < 0 else .068)
    m.add(cord(P, P - m.HC, .019 * U, 1, False, None, P0, 8, 'bone'), 'head')
for i, a in enumerate((0, 1.25, -1.25, 2.5, -2.5)):                          # five sepals hold the bud, their tips turn outwards
    top = (-.13, .12, .12, .02, .02)[i]
    patch(-.66, lambda u, top=top: top - .50 * np.abs(u) ** 1.2, lambda t, a=a: a - .66 * (1 - t ** 2.2 * .55), lambda t, a=a: a + .66 * (1 - t ** 2.2 * .55), .045, [(0, G0), (.5, G1), (1, G2)], nz=13, na=11, edge=G3, ew=.10, vein=G3,
          lift=lambda T, V: .055 * T ** 5)
for q, n_ in ((1, '.L'), (-1, '.R')):                                       # the light in the slit
    c = surf(q * .46, .065, 0)
    m.bone('eye' + n_, c, c + A(0, 0, .12 * U), 'head')
    for k, cc, o in ((1.0, tuple(mix(EYE, '#c07818', .45)), -.040), (.72, EYE, -.028), (.36, '#ffffff', -.018)):
        a = .055 + (1.05 - .055) * np.linspace(0, 1, 17)
        mid = (brow(a) + cheek(a)) / 2
        h = .058 * k * sin(np.linspace(.35, pi - .02, 17)) ** .6
        x1, x2 = surf(q * a, mid + h, o), surf(q * a, mid - h, o)
        v = np.vstack([x1, x2]); f = [(i, i + 1, 17 + i + 1, 17 + i)[::-q] for i in range(16)]
        m.add(Geo(v, f, sharp=180).paint(cc).use('glow:' + (EYE if k > .5 else '#ffffff')), 'eye' + n_)
for b in ('mouth', 'shout'):
    m.bone(b, surf(0., -.3), surf(0., -.3) + A(0, 0, .08 * U), 'head')

# ---------------------------------------------------------------- the ruff: two rows of petals, seen from above a whole flower
NK = m.P['neck'] + A(0, -.02, .16) * U
for j, (n, L, W, tilt, dz) in enumerate(((12, 1.00, .56, -17, .0), (12, .80, .48, -3, .045), (9, .52, .38, 16, .075))):
    for i in range(n):
        a = 2 * pi * (i + .5 * j) / n
        r_ = A(sin(a), -cos(a), 0)
        t = math.radians(tilt + (6 if cos(a) < -.4 else 0))
        d = r_ * cos(t) + UP * sin(t)
        nr = UP * cos(t) - r_ * sin(t)
        o = NK + r_ * .20 * U + UP * dz * U
        g = petal(o, d, nr, L * U, W * U, 16, bud(10, .10, .42, .68), .026 * U, .24, 10, 26, .0)
        tone(g, [(0, G2), (.16, P1), (.55, P2), (1, P2)], None, P0, .13)
        g.tint(P0, .40 * gs(g.u, .07) * smoothstep(g.t, .75, .2) * g.top)
        g.w = ('map', {'chest': np.full(len(g.v), .75), 'neck': np.full(len(g.v), .25)}, 0)
        m.add(g.use('bone'))
m.gorget((G0, G1), 1, EDGE, high=140.0, point=1.0, wide=.92, mat='bone')

# ---------------------------------------------------------------- waistcoat and coat
m.shell(lambda c: lo(134 - c.z, c.z - 95, c.trunk + 1, 9 - c.ax, -c.y + 2), .022, lambda c: ramp([(0, VEST[0]), (1, VEST[1])], (c.z - 95) / 38), None, mat='cloth', relax=10)
OPEN = lambda c: c.ax - 2.2 - .16 * np.maximum(c.z - 104, 0) - .20 * np.maximum(104 - c.z, 0)
m.shell(lambda c: lo(134.5 - c.z, c.z - 97, c.trunk + 1.4, OPEN(c) + 60 * (c.y > 1)), .046, lambda c: ramp([(0, G0), (.6, G1), (1, G2)], .15 + .75 * (c.z - 97) / 37), None, mat='bone', relax=14)
for k in range(4):                                                         # buttons: small violet buds
    p, nn, w = m.spot(0, 122 - 6.2 * k)
    g = ball((.036 * U, .036 * U, .028 * U), 14, 9).grad(P0, P1, 'y')
    m._put(g.aim(p + nn * .034 * U, nn, UP).use('bone'), np.tile(w, (len(g.v), 1)))
for q in (1, -1):                                                          # lapels: two long leaves
    for (x0, z0, x1, z1, L, W) in ((3.2, 108, 9.2, 129, .98, .34),):
        p, nn, w = m.spot(q * x0, z0); p2, n2, _ = m.spot(q * x1, z1)
        g = petal(p + nn * .085 * U, p2 + n2 * .05 * U - p - nn * .03 * U, nn + n2 + A(q * .2, 0, 0), L * U, W * U, 2, bud(12, .85, .06, .55), .026 * U, -.20, 14, 0, .012 * U)
        m.fit(tone(g, [(0, G1), (.6, G2), (1, G3)], G0, EDGE, .11, G0, .05).use('bone'))
rowb = [(127.5, 0, .80, .52), (118.5, 0, .76, .46), (110, 0, .70, .40)]
for z, x, L, W in rowb[::-1]:                                               # three great leaves lie down his spine
    for q in ((-1, 1, 0) if z > 112 else (0,)):
        p, nn, w = m.spot(q * 6.5 + .01, z - 1.5 * abs(q), True)
        d = unit(A(q * .30, 0, -1))
        g = petal(p + nn * (.060 + .022 * (q == 0)) * U, d, nn + A(0, .15, .10), L * U, W * U, 2, bud(12, .85, .45, .42), .026 * U, -.22, 14, 16, .016 * U)
        m.fit(tone(g, [(0, G0), (.6, G1), (1, G2)], G0, EDGE, .10, G3, .05).use('bone'))
# ---- sleeves, cuffs of leaves
m.shell(lambda c: lo((c.up - .10) * 29, (.80 - c.fo) * 24, c.arm + 1.5), .030, lambda c: ramp([(0, G1), (1, G0)], c.ar), None, mat='cloth', relax=6)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    for k in range(5):
        aa = 2 * pi * k / 5 + .3
        o = m.limb('fore' + n_, np.array([.86]), np.array([aa]), np.array([.030 * U]))[0]
        e = m.limb('fore' + n_, np.array([.40]), np.array([aa]), np.array([.15 * U]))[0]
        ax_ = m.P['wrist'] * [q_, 1, 1] * .7 + m.P['elbow'] * [q_, 1, 1] * .3
        nr = unit(o - ax_)
        m.add(tone(petal(o, e - o, nr, .46 * U, .27 * U, 8, bud(11, .8, .55, .45), .022 * U, -.22, 12, 18, .010 * U), [(0, G0), (.6, G1), (1, G2)], G0, EDGE, .12, G3, .055).use('bone'), 'fore' + n_)
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .02, 0, .02) * U                # shoulders: three rows of leaves that lie close
    for j, (z, L, W, cnt) in enumerate(((-.42, .62, .42, 3), (-.18, .66, .46, 3), (.05, .72, .60, 1))):
        for k in range(cnt):
            an = math.radians((k - (cnt - 1) / 2) * 58)
            d = unit(A(q_ * cos(an) * .62, sin(an) * .60, -.80))
            r_ = unit(A(q_ * cos(an), sin(an), .55))
            o = c + A(q_ * .10 + q_ * .17 * cos(an), .23 * sin(an), z + .15) * U
            m.add(tone(petal(o, d, r_, L * U, W * U, 10, bud(12, .8, .5, .45), .026 * U, -.10, 14, 10, .014 * U), [(0, G0), (.6, G1), (1, G2)], G0, EDGE, .10, G3, .05).use('bone'), 'upper' + n_)

# ---------------------------------------------------------------- the tails of the coat: rows of leaves over dark cloth, short in front, long behind
LEN, FL = 3.05, .62
hem = lambda a: (.40 + .60 * float(smoothstep(abs(a), .7, 2.3))) * (1 - .10 * abs(sin(a * 6)))
m.skirt(101, LEN, FL, gap=1.0, pleats=9, col=(G0, '#1f6428'), inside=VEST[0], trim=None, off=.075, deep=.012, nb=12, seg=74, hem=hem)


def tail_w(g, a, k):
    """Weights of the coat's own bones at the angle a and the share k of its length."""
    f = (a % (2 * pi)) / (2 * pi) * 12; j = int(f) % 12; r = f % 1
    u, u2 = smoothstep(k, .02, .40), smoothstep(k, .40, .72)
    w = {'hips': 1 - u}
    for b, h in ((j, 1 - r), ((j + 1) % 12, r)):
        w[f'sk{b}'] = u * (1 - u2) * h; w[f'sk{b}b'] = u * u2 * h
    g.w = ('map', w, 0)
    return m.add(g)


def tail_pt(a, k, o):
    top = m.torso(np.array([a]), 101, np.array([.075 * U]))[0]
    r_ = A(sin(a), -cos(a), 0)
    return top - UP * k * LEN * U + r_ * (FL * (1 - (1 - np.clip(k, 0, 1.3) / 1.3) ** 1.7) * 1.06 + o) * U


z101 = m.torso(np.array([0.]), 101)[0][2]
for j, (k0, n, L, W) in enumerate(((.60, 12, 1.10, .62), (.40, 12, 1.05, .60), (.20, 12, .98, .56), (-.01, 12, .92, .52))):
    for i in range(n):
        a = 2 * pi * (i + .5 * (j % 2)) / n
        a = a if a <= pi else a - 2 * pi
        if abs(a) < .62 or k0 + .16 > hem(a) * .98:
            continue
        r_ = A(sin(a), -cos(a), 0)
        o, e = tail_pt(a, k0, .095 + .012 * j), tail_pt(a, k0 + L / LEN, .165 + .012 * j)
        g = petal(o, e - o, r_ + UP * .2, L * U, W * U, -4, bud(9, .85, .60, .42), .024 * U, -.05, 10, 8, .014 * U)
        tone(g, [(0, G0), (.55, G1), (1, G2)], G0, EDGE, .10, G3, .05)
        tail_w(g.use('bone'), a, np.clip((z101 - g.v[:, 2]) / (LEN * U), 0, 1))
m.belt(101.6, .085, .085, W1, None, thick=.026)
f_ = m.torso(np.zeros(1), 101.6, np.array([.125 * U]))[0]


def blossom(R, seed=0, cols=(P0, P1, P2), n=5, op=18):
    """An open flower of five round petals looking along +Z, with a golden heart."""
    out = []
    for i in range(n):
        a = 2 * pi * i / n + .3 * seed
        o = A(cos(a), sin(a), 0); e = math.radians(op)
        g = petal(o * R * .10, o * cos(e) + UP * sin(e), UP * cos(e) - o * sin(e), R * .95, R * .92, 10, bud(8, -.2 if False else .0, .35, .66), R * .05, .22, 10, -14)
        g.col[:, :3] = ramp([(0, cols[0]), (.30, cols[1]), (.6, cols[2]), (1, cols[2])], g.t)
        out.append(g)
    h = ball((R * .20, R * .20, R * .14), 12, 8).move(0, 0, R * .10).paint('#ffc93c')
    return many(out + [h]).use('bone')


m.add(blossom(.17 * U).aim(f_, FRONT, UP), 'hips')

# ---------------------------------------------------------------- legs: slim boots with a leaf at the knee
m.shoes(W0, '#2a1a10', shaft=.22, toe=W1, trim=W2)
m.shell(lambda c: lo((c.sh - .14) * 37, (.36 - c.sh) * 37, c.leg), .050, W1, None, mat='skin', lift=lambda c: .03 * smoothstep(c.sh, .34, .16))
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.30]), np.array([0.]), np.array([.060 * U]))[0]
    for aa, L in ((-.60, .46), (.60, .46), (0, .66)):
        d = UP * cos(aa) + A(1, 0, 0) * sin(aa)
        m.add(tone(petal(o - FRONT * (.014 * U * (aa != 0)), d, FRONT, L * U, .28 * U, -6, bud(11, .85, .5, .42), .024 * U, -.24, 12, 20, .012 * U), [(0, G0), (.7, G1), (1, G2)], G0, EDGE, .12, G3, .05).use('bone'), 'shin' + n_)

# ---------------------------------------------------------------- the rapier: one long thorn, its guard a curled tendril
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
F_ = lambda *q: np.array([B(*x) for x in q])
BL = 1.18 / U
m.bone('sword', B(0, 0, .16), B(0, 0, 3.6), 'hand.R')
m.add(rod(F_((0, 0, -.26), (0, 0, .22)), .038 * U, 14, 3).paint(W0).use('skin'), 'hand.R')
h = np.linspace(0, 1, 60)
m.add(cord(g_ + np.outer(.042 * U * cos(h * 40), side) + np.outer(.042 * U * sin(h * 40), pn) + np.outer((-.22 + .40 * h) * U, ax), np.outer(cos(h * 40), side) + np.outer(sin(h * 40), pn), .010 * U, 1, False, None, W2, 6, 'bone'), 'hand.R')
m.add(ball((.075 * U, .075 * U, .095 * U), 18, 12).grad(G1, G3, 'z').aim(B(0, 0, -.33), -ax, side).use('bone'), 'hand.R')
z = np.linspace(0, 1, 34)
bl = tube(np.array([B(.10 * (1 - (1 - q) ** 2) * q, 0, .20 + BL * q) for q in z]), U * np.maximum(.082 * (1 - z) ** .75, .006) * (1 + .25 * gs(z, .05)), 14, 1, sharp=180)
zz = np.concatenate([np.repeat(np.concatenate([[0] * 3, z, [1] * 3]), 14), [0, 1]])[:len(bl.v)]
bl.col[:, :3] = ramp([(0, G1), (.05, G2), (.12, W1), (.45, W2), (.8, '#f6e6bc'), (1, '#fffdf0')], zz)
m.add(bl.use('bone'), 'sword')
for k, (zk, s_) in enumerate(((.62, 1), (1.12, -1), (1.62, 1))):              # three small thorns near the guard
    m.add(rod(F_((s_ * .05, 0, zk - .05), (s_ * .11, 0, zk + .02), (s_ * .15, 0, zk + .13)), np.array([.036, .024, .006]) * U, 10, 4).grad(W1, W2, tuple(ax)).use('bone'), 'sword')
for k in range(3):                                                         # the basket
    b0 = 2 * pi * k / 3 + .5
    P = F_(*[(.27 * sin(pi * q) ** .8 * cos(b0 + 1.7 * q), .27 * sin(pi * q) ** .8 * sin(b0 + 1.7 * q), .24 - .56 * q) for q in np.linspace(0, 1, 12)])
    m.add(rod(P, .019 * U, 8, 3).paint(G1 if k else G2).use('bone'), 'hand.R')
a = np.linspace(0, 2 * pi * 1.3, 30); R = .30 - .20 * a / a[-1]              # a tendril curls round the guard and ends in a spiral
P = np.array([B(r_ * cos(b), r_ * sin(b), .22 + .03 * sin(b)) for r_, b in zip(R, a)])
m.add(cord(P, np.tile(ax, (30, 1)), .022 * U * np.linspace(.6, 1.1, 30), 1, False, None, G2, 8, 'bone'), 'hand.R')
for k in range(4):
    b0 = 2 * pi * k / 4 + .4
    d = side * cos(b0) + pn * sin(b0)
    m.add(tone(petal(B(0, 0, .22), d + ax * .10, ax, .30 * U, .20 * U, 0, bud(10, .8, .4, .45), .016 * U, .25, 12, 30, .01 * U), [(0, G0), (1, G2)], G0, EDGE, .14, G3, .06).use('bone'), 'hand.R')

# ---------------------------------------------------------------- the buckler: branches woven round spokes, one blossom in the middle
fw, fe = m.P['wrist'], m.P['elbow']
fd = unit(fw - fe)
SN = unit(np.cross(fd, A(0, 1, 0))); SN = SN if SN[0] > 0 else -SN
SC = fw + fd * .30 * U + SN * .30 * U
up_ = -fd
sd = np.cross(up_, SN)
m.bone('shield', SC, SC + SN * .3 * U, 'hand.L')
RS = .98
dome = lambda r: .20 * (1 - (r / RS) ** 2)
on_ = lambda r, t, h=0.0: SC + (sd * cos(t) + up_ * sin(t)) * r * U + SN * (dome(r) + h) * U
NS = 14
for i in range(NS):                                                        # spokes
    t = 2 * pi * i / NS
    m.add(rod(np.array([on_(r, t + .10 * r) for r in (.10, .35, .62, RS)]), np.array([.026, .026, .024, .022]) * U, 7, 3).paint(W0).use('bone'), 'shield')
for j, r in enumerate(np.linspace(.27, .88, 7)):                              # weavers go over and under
    t = np.linspace(0, 2 * pi, 4 * NS, endpoint=False)
    P = np.array([on_(r, x + .10 * r, .036 * cos(x * NS / 2 + pi * j)) for x in t])
    m.add(cord(P, np.tile(SN, (len(t), 1)), .044 * U, 1, True, None, (W1, W2, '#a8743f')[j % 3], 6, 'bone'), 'shield')
for s_ in (0, pi):                                                         # the rim: two branches twisted together
    t = np.linspace(0, 2 * pi, 76, endpoint=False)
    P = np.array([on_(RS + .032 * cos(9 * x + s_), x, .032 * sin(9 * x + s_)) for x in t])
    m.add(cord(P, np.tile(SN, (76, 1)), .038 * U, 1, True, None, W1 if s_ else G1, 7, 'bone'), 'shield')
m.add(lathe([(0, .02 * U), (.16 * U, .02 * U), (.23 * U, -.04 * U), (.20 * U, -.10 * U)], 24, 2, 180).aim(on_(0, 0, .04), SN, up_).paint(G1).use('bone'), 'shield')
m.add(blossom(.30 * U, 1).aim(on_(0, 0, .07), SN, up_), 'shield')
for i in range(5):
    t = 2 * pi * i / 5 + .35
    d = sd * cos(t) + up_ * sin(t)
    m.add(tone(petal(on_(.14, t, .05), d, SN, .36 * U, .19 * U, 6, bud(10, .85, .5, .42), .020 * U, -.2, 10, 10, .01 * U), [(0, G0), (.6, G1), (1, G2)], G0, EDGE, .13, G3, .06).use('bone'), 'shield')
m.add(rod(np.array([on_(.30, pi / 2, -.10), SC - SN * .10 * U, on_(.30, -pi / 2, -.10)]), .035 * U, 10, 5).paint(W0).use('skin'), 'shield')
W0_ = Matrix([list(SN), list(up_), list(np.cross(SN, up_))]).transposed()


def facing(n, u=UP):
    n = unit(n); u = unit(np.asarray(u, float) - n * np.dot(n, u))
    return (Matrix([list(n), list(u), list(np.cross(n, u))]).transposed() @ W0_.transposed()).to_quaternion()


# ---------------------------------------------------------------- posture and moves
def arms(p, tip, sword, palm=(0, 0, -1), left=None, look=(0, -1, 0), lpole=(.9, .5, -.5), pole=(-.8, .5, -.7), W=None):
    """The rapier hand at `sword`, the thorn along `tip`; the left wrist at `left`, the buckler looking to `look`."""
    m.hold(p, -1, sword, tip, palm, pole)
    m.place(p, 'arm.L', left, lpole)
    m._turn(p, 'shield', facing(look))
    n = unit(look); D_ = m._D(p, 'shield'); c = np.array(D_ @ Vector(SC))
    over = max((np.array(m._D(p, b) @ Vector(x)) - c) @ n + k * U for b, x, k in (('hand.L', m.grip[1][0], .22), ('fore.L', m.P['wrist'], .17)))
    if over > 0:
        p['shield']['loc'] = tuple(m._D(p, 'hand.L').to_3x3().inverted() @ Vector(n * over))
    return p


READY = arms(m.stand(1, 6, 1.15, -8), (-.30, -.52, -.80), A(-.42, -.24, .92), (.9, -.3, 0), A(.36, -.12, .98), (.80, -.60, .10), lpole=(1, .7, -.1))
m.stance(READY)
BREATH = arms(m.stand(1, 8, 1.15, 2), (-.30, -.52, -.80), A(-.425, -.245, .932), (.9, -.3, 0), A(.365, -.125, .995), (.80, -.60, .10), lpole=(1, .7, -.1))
BREATH['hips']['loc'] = (.11 * U, 0, -.016 * U); BREATH['chest'] = (-1.6, 5, 6); BREATH['head'] = (-5, -2, 5)


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


BIG = 2.5                                                                  # large things wait small and grow by their bones
O, END = A(-.03, -1.75, 1.20), A(-.03, -3.0, 1.18)
AX = unit(END - O)
ex, ey = unit(np.cross(AX, UP)), unit(np.cross(np.cross(AX, UP), AX))
LOOK = unit(A(0, .30, 1))
FIN = [(0, '#ffffff'), (.5, '#f2ffd0'), (1, '#b8f06a')]
fxb('fx_line', O, AX, 1.0)                                                 # the thrust: a long bright thorn
t = np.linspace(0, 1, 18); k = np.interp(t, (0, .25, .5, .8, 1), (.02, .4, 1, .5, 0))
g = sweep(O + np.outer(t * 2.0, AX), UP, .060 * np.maximum(k, .01), .060 * np.maximum(k, .01), 0, 12); g.col[:, :3] = ramp(FIN, g.t)
m.add(g.use('glow:#eaffb8'), 'fx_line')
g = sweep(O + np.outer(t * 1.9, AX), UP, .16 * np.maximum(k, .01), .16 * np.maximum(k, .01), 0, 14); g.col[:, :3] = ramp([(0, '#eaffb8'), (1, '#8fdc4a')], g.t); g.col[:, 3] = np.interp(g.t, (0, .7, 1), (.5, .42, .1))
m.add(g.use('fx'), 'fx_line')
for j in range(2):                                                         # leaves that whirl round it
    n = fxb(f'fx_helix{j}', O, AX, 1.0)
    for i in range(8):
        q = (i + .5) / 8
        a_ = 2 * pi * (1.25 * q + j / 2)
        out_ = ex * cos(a_) + ey * sin(a_); tn = -ex * sin(a_) + ey * cos(a_)
        o = O + AX * q * 1.7 + out_ * (.10 + .24 * sin(pi * q ** .8))
        m.add(tone(petal(o, unit(AX * .8 + tn * .7), out_, .30 - .10 * q, .125, 20, bud(9, .85, .5, .42), .012, -.2, 10, 20), [(0, G1), (.6, G2), (1, G3)], G0, EDGE, .13, G3, .06).use('bone'), n)
fxb('fx_bloom', END, LOOK)                                                 # where it lands a pale flower breaks open
FL = lambda n, L, W, op, c: many([(lambda a: (lambda g: (setattr(g, 'col', np.column_stack([ramp(c, g.t), np.ones(len(g.v))])), g)[1])(
    petal(A(cos(a), sin(a), 0) * .05, A(cos(a), sin(a), 0) * cos(math.radians(op)) + UP * sin(math.radians(op)), UP * cos(math.radians(op)) - A(cos(a), sin(a), 0) * sin(math.radians(op)), L, W, 14, bud(9, .15, .4, .62), .018, .22, 12, 22)))(2 * pi * i / n + .4 * op) for i in range(n)])
UPF = unit(FRONT - LOOK * (FRONT @ LOOK))
for (n, L, W, op, c) in ((7, .40, .24, 6, [(0, P0), (.45, P1), (1, P2)]), (6, .29, .19, 32, [(0, P0), (.5, P2), (1, '#ffffff')]), (5, .18, .13, 58, [(0, '#ffc93c'), (1, P2)])):
    m.add(FL(n, L, W, op, c).use('bone').aim(END, LOOK, UPF), 'fx_bloom')
fxb('fx_star', END, LOOK)
m.add(star(1.35, 8, .12, '#ffffff', '#e8ffb0').aim(END + LOOK * .1, LOOK, UPF), 'fx_star')
for j in range(2):
    fxb(f'fx_ring{j}', END, LOOK)
    m.add(disc_ring(1.05, .13, 64, '#ffffff', '#a8ec62', 1, .15).aim(END, LOOK, UPF), f'fx_ring{j}')
FLY = []
for i in range(12):
    n = fxb(f'fx_fl{i}', END)
    a_ = 2 * pi * i / 12 + .2
    FLY.append(unit(A(cos(a_), sin(a_) * .8, .30 + .45 * (i % 3))))
    if i % 3 == 2:
        g = petal(END - FLY[-1] * .08, FLY[-1], UP, .20, .10, 26, bud(8, .85, .5, .42), .010, -.2, 10, 20)
        m.add(tone(g, [(0, G1), (1, G3)], G0).use('bone'), n)
    else:
        m.add(blossom(.115, i).aim(END, unit(FLY[-1] + UP * .4), UPF), n)
HC_, HD = [], 1.12                                                         # the hedge: five pieces that shoot up in an arc before him
rnd = np.random.default_rng(7)
for i in range(5):
    a_ = math.radians(-58 + 29 * i)
    r_, tn = A(sin(a_), -cos(a_), 0), A(cos(a_), sin(a_), 0)
    o = r_ * HD + A(0, -.05, 0); HC_.append(o)
    n = fxb(f'fx_hedge{i}', o)
    hh = (1.28, 1.48, 1.62, 1.48, 1.28)[i] / BIG
    S = 1 / BIG
    for j in range(3):                                                     # stems twist round each other
        q = np.linspace(0, 1, 12)
        P = o + np.outer(q * hh, UP) + np.outer((.11 * sin(q * 5.5 + 2.1 * j) + (j - 1) * .10 * (1 - .4 * q)) * S * 1.35, tn) + np.outer(.075 * cos(q * 5.5 + 2.1 * j) * S * 1.35, r_)
        g = tube(P, .044 * S * (1 - .72 * q) + .002, 8, 1, sharp=180); m.add(g.grad(W0, W1, 'z').use('bone'), n)
    for j in range(15):
        q = .10 + .90 * j / 14
        s_ = (-1, 1, .25)[j % 3]
        p_ = o + UP * hh * q + tn * s_ * .10 * S
        d = unit(tn * s_ * (1.0 if q < .95 else .2) + UP * (.55 + .5 * q) + r_ * (.35 if j % 2 else -.10))
        m.add(tone(petal(p_, d, unit(r_ + UP * .25), (.46 - .10 * q) * S, .27 * S, 18, bud(7, .85, .5, .42), .022 * S, -.2, 8, 18), [(0, G0), (.55, G1), (1, G2)], G0, EDGE, .13, G3, .06).use('bone'), n)
    for q, s_ in ((.38, .8), (.66, -.9), (.93, .3)):
        m.add(blossom(.145 * S, i).aim(o + UP * hh * q + tn * s_ * .15 * S + r_ * .13 * S, unit(r_ + UP * .5), UP), n)
fxb('fx_floor', A(0, -.35, .015))
m.add(disc_ring(1.30, .10, 72, '#eaffb8', '#7fd04a', 1, .8).move(0, -.35, .015), 'fx_floor')
fxb('fx_wave', A(0, -1.35, .9), FRONT)
m.add(disc_ring(1.0, .14, 64, '#ffffff', '#a8ec62', 1, .2).aim(A(0, -1.35, .9), unit(A(0, -1, .35)), UP), 'fx_wave')
CAL = []                                                                   # the great leaves he steps out of
for i in range(6):
    a_ = 2 * pi * (i + .5) / 6
    r_ = A(sin(a_), -cos(a_), 0)
    o = r_ * (.42 + .022 * (i % 2)) + UP * .02
    n = fxb(f'fx_calyx{i}', o); CAL.append((n, r_, a_))
    g = petal(o, unit(r_ * .42 + UP), r_, 2.15 / BIG, .86 / BIG, 62, bud(14, .7, .45, .45), .04 / BIG, -.30, 16, -10, .02 / BIG)
    v = np.abs(((g.t - np.abs(g.u) * .14) * 7) % 1 - .5)
    tone(g, [(0, G0), (.5, G1), (1, G2)], G0, EDGE, .08, G3, .045); g.tint(G2, .45 * smoothstep(v, .42, .5) * g.top)
    m.add(g.use('bone'), n)

# ---------------------------------------------------------------- moves
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 28, 71), loop=True, step=3)


def bowing(k, sword, tip, left, look=(.5, -.8, -.1), w=1):
    """A courtly bow from the hips, one foot drawn back."""
    p = m.stand(w, 4, 1.05, 0)
    p['hips'] = dict(rot=(16 * k, 0, 0), loc=(.05 * U, .22 * k * U, -.10 * k * U))
    p['spine'] = (15 * k, 0, 0); p['chest'] = (13 * k, 0, 0); p['neck'] = (8 * k, 0, 0); p['head'] = (12 * k, 0, 0)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.14, .22 * k, an), (.4, -1, 0), 26)
    m.place(p, 'leg.R', (-.10, -.24, an), (-.15, -1, 0), -6)
    return arms(p, tip, sword, (.6, -.2, -.6), left, look, lpole=(1, .2, -.3), pole=(-1, .5, -.1))


ATT, HIT = 70, 38
IN = (.2, 0, -1)
BOW = bowing(1.0, A(-.60, -.12, .98), (-.80, -.10, -.42), A(.13, -.52, .90))
GARDE = arms(m.fight(-1, .30, .85, 48, 0, (0, .15)), (.06, -1, .10), A(-.30, -.50, 1.18), IN, A(.40, .26, 1.42), (.6, .1, .8), lpole=(.6, .6, -.6))
COIL = arms(m.fight(-1, .52, .80, 56, -4, (0, .45)), (.04, -1, .06), A(-.36, -.12, 1.26), IN, A(.42, .34, 1.44), (.6, .1, .8), lpole=(.6, .6, -.6), pole=(-1, .6, .2))
LUNGE = arms(m.fight(-1, 1.0, 1.55, 62, 12, (0, -1.9)), (0, -1, 0), A(-.03, -1.36, 1.20), IN, A(.44, .20, .98), (.7, .3, .6), lpole=(.5, .4, .8), pole=(-.7, .2, -.7))
HOLD = arms(m.fight(-1, .97, 1.55, 66, 13, (0, -1.95)), (.02, -1, .02), A(-.03, -1.41, 1.21), IN, A(.46, .24, .96), (.7, .3, .6), lpole=(.5, .4, .8), pole=(-.7, .2, -.7))
BACK = arms(m.fight(-1, .22, .70, 26, 2, (0, -.45)), (-.40, -.70, .45), A(-.38, -.52, 1.10), (.8, -.2, -.4), A(.38, -.16, 1.08), (.8, -.5, .1), lpole=(1, .5, -.2))
K = m.blink({}, 9, 58)
show(K, 'fx_line', (HIT - 4, (.2, .35, .2)), (HIT, (1, 1, 1)), (HIT + 5, (1.1, 1.05, 1.1)), (HIT + 10, (.05, 1.1, .05)))
for j in range(2):
    show(K, f'fx_helix{j}', (HIT - 4, (.4, .15, .4), (0, 0, 0), (0, 0, 0)), (HIT, (1, 1, 1), (0, 0, 0), (0, 80, 0)), (HIT + 8, (1.3, 1.08, 1.3), (0, 0, 0), (0, 190, 0)), (HIT + 14, (.1, 1.0, .1), (0, 0, 0), (0, 250, 0)))
show(K, 'fx_bloom', (HIT - 1, .15 * BIG, (0, 0, 0), (0, 0, 0)), (HIT + 4, 1.08 * BIG, (0, 0, 0), (0, 0, 20)), (HIT + 7, .98 * BIG, (0, 0, 0), (0, 0, 28)), (HIT + 14, 1.0 * BIG, (0, 0, .03), (0, 0, 45)), (HIT + 20, 0, (0, 0, .10), (0, 0, 100)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 7, 0))
for j in range(2):
    show(K, f'fx_ring{j}', (HIT + 3 * j, .3), (HIT + 6 + 3 * j, 1.3), (HIT + 10 + 3 * j, 1.6), (HIT + 13 + 3 * j, 0))
for i, d in enumerate(FLY):
    s_ = 1.0 + .35 * (i % 3)
    show(K, f'fx_fl{i}', (HIT + 1, .4, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.35, tuple(d * .85 * s_), (60, 30 * i, 50)), (HIT + 16, 1.2, tuple(d * 1.25 * s_ - A(0, 0, .12)), (130, 30 * i, 130)), (HIT + 26, 0, tuple(d * 1.45 * s_ - A(0, 0, .55)), (200, 30 * i, 220)))
m.play('attack', ATT, {9: BOW, 13: BOW, 21: GARDE, 23: GARDE, HIT - 7: COIL, HIT - 5: COIL, HIT - 1: LUNGE, HIT + 11: HOLD, 58: BACK}, K, hit=HIT)

DEF, GA, GB = 66, 14, 46
CALL = arms(m.fight(1, .40, .95, 26, 4, (0, .25)), (-.10, -.15, 1), A(-.34, -.30, 1.40), (.8, -.6, 0), A(.24, -.42, 1.10), (.15, -1, .15), lpole=(1, .1, -.4), pole=(-1, .3, -.3))
WALL = arms(m.fight(1, .66, 1.05, 30, 10, (0, .40)), (-.42, .10, .90), A(-.44, .16, 1.10), (.8, -.6, 0), A(.12, -.42, 1.04), (.05, -1, .18), lpole=(1, .1, -.4), pole=(-1, .4, -.2))
PUSH = arms(m.fight(1, .78, 1.08, 32, 14, (0, .52)), (-.42, .16, .90), A(-.44, .24, 1.04), (.8, -.6, 0), A(.12, -.34, .98), (.05, -1, .18), lpole=(1, .1, -.4), pole=(-1, .4, -.2))
K = m.blink({}, 26, 56, shut=.4)
for i in range(5):
    l = abs(i - 2)
    show(K, f'fx_hedge{i}', (GA - 7 + l, (.8, .04, .8), (0, 0, 0), (0, 0, 0)), (GA - 1 + l, (2.3, 2.75, 2.3)), (GA + 3 + l, (2.6, 2.42, 2.6)), (GA + 6 + l, (2.5, 2.5, 2.5)), (25, (2.5, 2.5, 2.5)),
         (28, (2.6, 2.38, 2.6), tuple(A(0, .06, 0)), (-6, 0, 0)), (33, (2.5, 2.55, 2.5), (0, 0, 0), (2, 0, 0)), (GB - l, (2.5, 2.5, 2.5), (0, 0, 0), (0, 0, 0)), (GB + 8 - l, (1.2, .04, 1.2)))
show(K, 'fx_floor', (GA - 8, .2), (GA, 1.05), (24, 1.0), (GB, 1.0), (GB + 7, 0))
show(K, 'fx_wave', (27, .4), (33, 1.35), (37, 1.65), (40, 0))
for i, d in enumerate(FLY):
    b_ = A(sin(i * 2.4) * .8, -1.15, .45 + .1 * i) - END
    show(K, f'fx_fl{i}', (28, .3, tuple(b_), (0, 0, 0)), (34, 1.0, tuple(b_ + d * .45), (60, 30 * i, 60)), (43, .9, tuple(b_ + d * .65 - A(0, 0, .2)), (130, 30 * i, 140)), (52, 0, tuple(b_ + d * .75 - A(0, 0, .6)), (200, 30 * i, 220)))
m.play('defend', DEF, {9: CALL, 11: CALL, GA + 3: WALL, 25: WALL, 28: PUSH, 35: WALL, GB: WALL}, K, guard=(GA, GB))

SUM = 60
SAL = arms(m.stand(1, 2, 1.0, 0), (.02, -.10, 1), A(-.10, -.40, 1.26), (.95, .1, 0), A(.36, -.06, .96), (.80, -.60, .10), lpole=(1, .7, -.1), pole=(-1, 0, -.6))
SAL0 = arms(m.stand(1, 2, 1.0, 0), (.02, -.06, -1), A(-.12, -.30, 1.22), (.6, .6, 0), A(.36, -.06, .94), (.80, -.60, .10), lpole=(1, .7, -.1), pole=(-1, 0, -.6))
SAL0['head'] = (22, 0, 0); SAL0['neck'] = (10, 0, 0)
FLOU = arms(m.stand(1, 10, 1.15, -14), (-.88, -.25, .35), A(-.60, -.22, 1.20), (.3, -.3, -.8), A(.40, -.10, 1.02), (.80, -.60, .10), lpole=(1, .7, -.1), pole=(-1, .4, -.3))
K = {}
for f_, v in ((1, .05), (22, .05), (27, 1.3), (36, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
for i, (n, r_, a_) in enumerate(CAL):
    ax_ = Vector((cos(a_), sin(a_), 0))                                    # turns a leaf outwards about its foot
    R = lambda q: deg(Quaternion(ax_, math.radians(q)))
    l = i % 3
    show(K, n, (1, (2.5, 2.5, 2.5), (0, 0, 0), R(0)), (10 + l, (2.5, 2.56, 2.5), (0, 0, 0), R(-2)), (15 + l, (2.6, 2.42, 2.6), (0, 0, 0), R(3)), (24 + l, (2.5, 2.4, 2.5), (0, 0, 0), R(58)), (31 + l, (2.3, 2.2, 2.3), (0, 0, 0), R(76)), (41 + l, (.9, .1, .9), (0, 0, -.03), R(84)))
show(K, 'fx_floor', (14, .3, (0, .35, 0)), (26, 1.05, (0, .35, 0)), (36, 1.3, (0, .35, 0)), (42, 0, (0, .35, 0)))
for i, d in enumerate(FLY):
    b_ = A(0, -.05, 1.0) - END
    d2 = unit(d * [1, 1, .5])
    show(K, f'fx_fl{i}', (17, .3, tuple(b_), (0, 0, 0)), (26, 1.0, tuple(b_ + d2 * .85), (60, 30 * i, 60)), (38, .9, tuple(b_ + d2 * 1.1 - A(0, 0, .25)), (140, 30 * i, 150)), (50, 0, tuple(b_ + d2 * 1.2 - A(0, 0, .8)), (220, 30 * i, 240)))
m.play('summon', SUM, {0: SAL0, 20: SAL0, 29: SAL, 34: SAL, 43: FLOU, 46: FLOU, SUM: READY}, K)


# ---------------------------------------------------------------- leave out what can never be seen
def lighten(rays=22):
    """Rigid parts of one bone hide each other for good: drop the faces that are closed in on every side, and thin the densest pieces."""
    from mathutils.bvhtree import BVHTree
    m._dress()
    for f in m._forms:
        f._dress()
    m._forms.clear(); m._dress = lambda: None
    count = lambda: sum(len(q) - 2 for g in m.parts for q in g.f)
    k = np.arange(rays) + .5
    ph, th_ = np.arccos(1 - 2 * k / rays), np.pi * (1 + 5 ** .5) * k
    dirs = [Vector(q) for q in np.stack([cos(th_) * sin(ph), sin(th_) * sin(ph), cos(ph)], 1)]
    n0, groups = count(), {}
    for g in m.parts:
        if g.fx:
            continue
        if g.w[0] == 'map' and max(v.max() for v in g.w[1].values()) > .985 and max(np.ptp(v) for v in g.w[1].values()) < .02:
            g.w = ('rigid', [max(g.w[1], key=lambda q: g.w[1][q].max())], 0)
        if g.w[0] == 'rigid':
            groups.setdefault(g.w[1][0], []).append(g)
    def thin(g, n):
        """Fewer triangles for a soft part, its weights carried over from the nearest old points."""
        if sum(len(q) - 2 for q in g.f) <= n:
            return
        if g.w[0] == 'map':
            v0, w0_ = g.v.copy(), g.w[1]
            kd = KDTree(len(v0))
            for i, p in enumerate(v0):
                kd.insert(p, i)
            kd.balance()
            g.decimate(n)
            near = [kd.find_n(p, 3) for p in g.v]
            ix = np.array([[x[1] for x in q] for q in near]); ds = np.array([[1 / (x[2] + 1e-5) for x in q] for q in near]); ds /= ds.sum(1, keepdims=True)
            g.w = ('map', {b: (np.asarray(v)[ix] * ds).sum(1) for b, v in w0_.items()}, 0)
        else:
            g.decimate(n)

    dense = lambda g: sum(len(q) - 2 for q in g.f)
    for g in m.parts:
        if g.fx or getattr(g, 'keep', False):
            continue
        c_ = dense(g)
        if g.mat == 'skin' and c_ > 5000:
            thin(g, 5200)
        elif g.mat == 'skin' and c_ > 3000:
            thin(g, 1700)
        elif c_ > 900 and g.w[0] == 'map' and g.mat in ('cloth', 'metal'):
            thin(g, int(c_ * THIN))
    for gs_ in groups.values():
        v, f, n = [], [], 0
        for g in gs_:
            v.append(g.v); f += [tuple(i + n for i in q) for q in g.f]; n += len(g.v)
        tr = BVHTree.FromPolygons([tuple(p) for p in np.vstack(v)], f)
        for g in gs_:
            keep = []
            for q in g.f:
                p = g.v[list(q)]; c = p.mean(0)
                nn_ = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                l = np.linalg.norm(nn_)
                if l < 1e-13:
                    continue
                nn_ = Vector(nn_ / l)
                if not all(tr.ray_cast(Vector(x) + nn_ * .0012, d, 4)[0] is not None for x in (c, *(c + (p - c) * .8)) for d in dirs if d.dot(nn_) > .08):
                    keep.append(q)
            if 0 < len(keep) < len(g.f):
                ids = sorted({i for q in keep for i in q}); mp_ = {i: j for j, i in enumerate(ids)}
                p0_ = g._p0()[ids]
                g.v, g.col, g.f = g.v[ids], g.col[ids], [tuple(mp_[i] for i in q) for q in keep]
                g.p0 = p0_
    print('  hidden triangles left out:', n0 - count())
    if '--count' in sys.argv:
        by = {}
        for g in m.parts:
            k_ = (g.mat, list(g.w[1])[0] if g.w[0] == 'rigid' else '*' + list(g.w[1])[0]); by[k_] = by.get(k_, 0) + sum(len(q) - 2 for q in g.f)
        print('   ', sorted(((v, k_) for k_, v in by.items()), reverse=True)[:22])
        for g in sorted(m.parts, key=lambda g: -len(g.f))[:28]:
            print('   ', sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[:3], np.round(g.v.mean(0), 2))
        for mt in ('hair', 'metal', 'bone', 'cloth', 'skin'):
            print('   ', mt, sum(len(q) - 2 for g in m.parts if g.mat == mt for q in g.f))



if '--draft' not in sys.argv or '--count' in sys.argv:
    lighten()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = [x for x in sys.argv[2:] if x[:2] != '--'] or ['']
        v = (('body', 25, 5), ('body', 160, 10), ((m.HC, .62), 22, 0), ((m.HC - A(0, 0, .30), .8), 15, 5), ((m.HC - A(0, 0, .3), 1.3), 45, 55))
        m.preview(sys.argv[1], [('body', 28, 2)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 640)
    else:
        m.finish(card=dict(clip='summon', frame=45, yaw=14, pitch=-3, zoom=1.42, shift=(-.055, 0)), ao_tint='#2a4a2a', ao=0 if '--draft' in sys.argv else .5, soft=1)
