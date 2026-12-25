"""Kasaguro, Blade in the Rain: a wandering swordsman. A wide straw hat hides everything but two eyes of light, reeds in layers cover his back, and in his
left hand he carries an umbrella of oiled paper with one white ring; its handle is the hilt of a long blade. Rain falls only around him.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk

_ring0 = ring


def torus(*a, **k):
    g = _ring0(*a, **k); g.sharp = 180
    return g


m = Human('kasaguro', 'Kasaguro, Blade in the Rain', H=1.78, build='m', attribute='WATER', type='Warrior', level=4, atk=1800, defense=1000,
          range='melee', reach=3.2, deck='Shadow', role='small', accent='#9fe0ff',
          lore='He asks for shelter in fair weather, and the innkeepers have learned to say yes. '
               'When the rain stops, it is not because the clouds have gone.')
m.budget = 120000
U = m.U
N0, N1, N2, N3 = '#232055', '#3b3785', '#605bb9', '#a4a2e8'             # midnight indigo, dark to light
SIL, SIL2, PALE = '#e4e8f8', '#aab2d6', '#f7f8ff'
INK, RED, RED2 = '#292758', '#d8392f', '#8c1d1d'
ST0, ST1, ST2 = '#6e5a3c', '#b0935f', '#dcc592'                         # old straw
W0, W1, W2, W3 = '#ffffff', '#d3f1ff', '#7cc4f4', '#3558b4'             # rain

m.hands(left=215, right=215)
for q in (1, -1):
    g_, ax, pn = m.grip[q]
    m.grip[q] = (g_ - q * np.cross(ax, pn) * .150 * U - pn * .19 * U, ax, pn)
m.suit(INK, lines=False)
_sl = Human._smooth_line
Human._smooth_line = lambda s, P, N, W, closed, n=10, step=None: _sl(s, P, N, W, closed, n, step or (.050 if isinstance(s, _hk.Form) else .075) * U)
HP = lambda x, y, z: m.HC + A(x, y, z) * U


def stone(at, r, col, bone, set_=SIL):
    p, n, _ = at
    R = r * U
    m.add(torus(R * 1.10, R * .26, 20, 8).aim(p + n * R * .06, n).paint(set_).use('metal'), bone)
    g = ball((R, R, R * .62), 16, 8).grad(tuple(np.array(rgb(col)) * .30), tuple(mix(col, '#ffffff', .12)), 'y')
    m.add(g.aim(p, n, UP - n * n[2] if abs(n[2]) < .9 else FRONT).use('gem'), bone)


def tassel(o, L, side_, parent, nm, col=RED, soft=True):
    """A cord with a bead and a tassel, swinging on two bones."""
    p1, p2 = o + A(side_ * .05, -.01, -.5) * L, o + A(side_ * .07, -.01, -1) * L
    ch = m.chain(nm, [o, p1, p2 - UP * .30 * U], parent)
    m.soft.append(dict(bones=ch, w=.6, gain=.7, amp=4, phase=side_ * 2 + len(nm), most=36))
    m.add(rod([o, p1, p2], .020 * U, 8, 5).paint(col).use('cloth'), bones=ch)
    m.add(ball(.040 * U, 14, 9).move(*p2).paint(SIL).use('metal'), ch[1])
    m.add(lathe([(.014 * U, 0), (.046 * U, -.03 * U), (.062 * U, -.18 * U), (.054 * U, -.32 * U), (0, -.31 * U)], 16, 3, 180).move(*(p2 - UP * .02 * U)).grad(RED2, col, 'z').use('cloth'), ch[1])


# ---------------------------------------------------------------- the head: darkness, two lights, a wound cloth
g = ball((.395 * U, .42 * U, .50 * U), 32, 18).move(*m.HC)
m.add(g.paint('#0a0a1e').use('cloth').surface('smooth', 0, 0), 'head')
m.eyes('#8fdcff', z=-.045, x=.185, w=.112, h=.042, slant=.40, lift=.045)
F = Form(m, _hk._helm_shape(m, keel=.06, muzzle=.05, wide=.96, brow=0, top=.50, jaw=.26), 84, 46)
cl = lambda c: 149.4 + .22 * c.ax + 5.5 * smoothstep(c.aa, 1.1, 1.8)
F.shell(lambda c: lo(cl(c) - c.z, c.z - 138.6), .045, lambda c: ramp([(0, N0), (.5, N1), (1, N2)], .5 + .5 * cos(c.z * .95 + c.ax * .30)), SIL, mat='cloth', trim_r=.013, relax=2,
        lift=lambda c: .020 * cos(c.z * .95 + c.ax * .30))

# ---- the hat: old straw, a lacquer edge, a knot of vermilion cord on the crown
HR, HZ0, HZ1 = 1.34, .79, .30                                            # radius, crown and edge over the middle of the head
hz = lambda t: HZ1 + (HZ0 - HZ1) * (1 - np.asarray(t, float) ** 1.22) - .035 * smoothstep(t, .80, 1.0)
nh = 96
ah = np.linspace(0, 2 * pi, nh, endpoint=False)
TILT = np.array(Euler((math.radians(-4), 0, 0)).to_matrix())
hp = lambda t, dz=0.0, a=ah: (np.stack([HR * t * sin(a), -HR * t * cos(a), np.full(len(a), float(hz(t)) + dz)], 1) @ TILT.T) * U + m.HC
BANDS = (.32, .47, .62, .77)
ts = np.array(sorted([.02, .10, .165, .175, .245, .88, .895, .955, 1.0] + [b + d for b in BANDS for d in (-.017, -.012, .012, .017)]))
g = rings([hp(t, .010 * any(abs(t - b) < .0125 for b in BANDS)) for t in ts] + [hp(1.012, -.022)])
tt = np.repeat(np.append(ts, 1.012), nh)
g.col[:, :3] = ramp([(0, ST1), (.5, ST1), (1, ST2)], tt)
g.tint(ST2, np.tile(np.arange(nh) % 4 < 2, len(ts) + 1) * .40)
g.tint(ST0, np.tile(np.arange(nh) % 4 == 3, len(ts) + 1) * .45)
for t in BANDS:                                                          # rows of stitching
    g.tint(N1, (np.abs(tt - t) < .0125) * .80)
g.tint(N1, smoothstep(tt, .885, .90))
g.tint(N0, (tt < .17) * 1.0)
if (g.normals()[:nh, 2]).mean() < 0:
    g.f = [q[::-1] for q in g.f]
m.add(g.use('skin'), 'head')
tu = np.linspace(.12, 1.0, 7)
g = rings([hp(t, -.040) for t in tu])                                    # its underside is a skin of its own
g.col[:, :3] = ramp([(0, ST0), (.5, ST1), (1, ST2)], np.repeat(tu, nh)); g.tint(ST0, np.tile(np.arange(nh) % 4 == 0, 7) * .4)
if (g.normals()[:nh, 2]).mean() > 0:
    g.f = [q[::-1] for q in g.f]
m.add(g.use('skin'), 'head')
P = hp(1.0, -.018)[::2]
m.add(cord(P, P - m.HC, .030 * U, 1, True, None, N1, 10, 'bone'), 'head')
P = hp(.885, .024)[::2]
m.add(cord(P, UP, .016 * U, .8, True, None, SIL, 8, 'metal'), 'head')
CR = hp(0.0)[0]; cu = unit(TILT @ UP)
m.add(lathe([(0, .10 * U), (.045 * U, .095 * U), (.10 * U, .05 * U), (.17 * U, .012 * U), (.23 * U, -.05 * U)], 28, 3, 180).aim(CR, cu).paint(N1).use('bone'), 'head')
m.add(torus(.175 * U, .030 * U, 32, 10).aim(CR + cu * .012 * U, cu).paint(RED).use('cloth'), 'head')
m.add(ball((.062 * U, .062 * U, .055 * U), 16, 10).aim(CR + cu * .12 * U, cu).paint(RED).use('cloth'), 'head')
for q in (1, -1):                                                        # the cord that ties it runs past the cheeks
    P = spline([HP(q * .42, -.08, .30), HP(q * .455, -.16, .02), HP(q * .36, -.36, -.34), HP(q * .10, -.52, -.52)], 7)
    m.add(cord(P, P - m.HC, .020 * U, 1, False, None, RED, 8, 'cloth'), 'head')
    a_ = math.radians(62) * q
    tassel(hp(.97, -.05, np.array([a_]))[0], .40 * U, q, 'head', 'hatL' if q > 0 else 'hatR')
kn = HP(0, -.56, -.54)
m.add(ball((.058 * U, .042 * U, .050 * U), 14, 9).move(*kn).paint(RED).use('cloth'), 'head')

# ---------------------------------------------------------------- the travelling dress: crossed coat, wide sash, wrapped limbs
lap = lambda c, s_: s_ * c.x - 5.4 + (136 - c.z) * .36
m.shell(lambda c: lo(c.trunk + 3, c.z - 92, 136.4 - c.z + .10 * c.ax), .034, lambda c: ramp([(0, N0), (.6, N1), (1, N2)], (c.z - 95) / 38), None, mat='cloth', relax=6)
for s_, off in ((-1, .052), (1, .068)):                                  # two broad lapels, his left one on top
    m.shell(lambda c, s_=s_: lo(1.95 - np.abs(lap(c, s_)), -c.y + 2.5, 137 - c.z, c.z - 101, (c.z - 124.5) if s_ < 0 else 9), off, lambda c: ramp([(0, SIL2), (1, PALE)], (c.z - 106) / 30), SIL, trim_r=.008, mat='cloth', relax=4)
m.belt(99.4, .50, .072, N0, SIL, thick=.050, mat='cloth')
a = np.linspace(-pi, pi, 44, endpoint=False)
for z in (100.8, 98.0):
    P = m.torso(a, z, .135 * U)
    m.fit(cord(P, np.stack([sin(a), -cos(a), 0 * a], 1), .032 * U, 1, True, None, RED, 8, 'cloth'))
f_ = m.torso(np.array([-.42]), 99.4, np.array([.17 * U]))[0]
for q in (1, -1):
    t = np.linspace(-.42 * pi, 1.42 * pi, 16)
    P = f_ + np.stack([q * (.15 + .13 * sin(t)), -.030 - .02 * cos(t), .012 + .075 * cos(t)], 1) * U
    P[0] = P[-1] = f_ + A(0, -.03, 0) * U
    m.add(tube(P, .024 * U, 8, 2, sharp=180).paint(RED).use('cloth'), 'hips')
    tassel(f_ + A(q * .03, -.03, -.02) * U, .34 * U, q, 'hips', 'knotL' if q > 0 else 'knotR')
m.add(ball((.058 * U, .044 * U, .058 * U), 16, 10).move(*(f_ + A(0, -.035, 0) * U)).paint(RED).use('cloth'), 'hips')
# the coat below the sash: two layers, open in front, a pale band of rain strokes at the hem
stroke = lambda a, q: float(q > .60) * float(q < .92) * float(abs((a * 26 / (2 * pi) + (q - .6) * 1.1) % 1 - .5) < .17)
m.skirt(97.0, 2.35, .62, gap=.95, pleats=8, col=(N0, N1), inside=N2, trim=SIL, off=.10, deep=.055, nb=10, seg=84, line=False, hem=lambda a: .88 + .16 * float(smoothstep(abs(a), .7, 2.6)), pattern=stroke)
m.shell(lambda c: lo((c.up - .12) * 29, (1.06 - c.up) * 29, c.arm + 1), .040, lambda c: ramp([(0, N2), (1, N0)], c.up), None, lift=lambda c: .11 * smoothstep(c.up, .15, .95))
m.shell(lambda c: lo((c.fo + .05) * 24, (.42 - c.fo) * 24, c.arm + 1), .150, lambda c: ramp([(0, N1), (1, N0)], c.fo * 2), SIL, mat='cloth', trim_r=.014, lift=lambda c: .070 * smoothstep(c.fo, -.05, .42))
wrap = lambda c: ramp([(0, N3), (.45, SIL2), (1, SIL)], .35 + .65 * smoothstep(c.z, 8, 42))
m.shell(lambda c: lo((c.fo - .34) * 24, (1.04 - c.fo) * 24, c.arm), .030, lambda c: ramp([(0, SIL2), (.35, SIL), (1, PALE)], np.abs((c.fo * 6 + .02 * c.y) % 1 - .15)), None, mat='cloth', lift=lambda c: .014 * np.abs((c.fo * 6 + .02 * c.y) % 1 - .15))
m.shell(lambda c: lo((c.th + .16) * 40, (1.06 - c.th) * 40, c.leg + 9, 92 - c.z, -c.arm - 2), .036, lambda c: ramp([(0, N0), (1, N1)], .5 + .5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y) * 6)), None,
        lift=lambda c: .11 * (.42 + .58 * smoothstep(c.ax, 4, 10)) * sin(np.clip((c.th + .02) / 1.10, 0, 1) ** 1.35 * pi) ** .8)
m.shell(lambda c: lo((c.sh - .06) * 37, (1.00 - c.sh) * 37, c.leg), .046, wrap, None, mat='cloth', lift=lambda c: .016 * np.abs((c.sh * 6.5) % 1 - .15))
for f0 in (.30, .44, .58, .72, .86):                                      # the turns of the wrapping
    m.seam(lambda c, f0=f0: (c.sh - f0) * 37 + 1.6 * cos(np.arctan2(c.x * c.q - 8, -c.y)), lambda c: c.leg, .068, SIL2, .017, 'cloth', flat=.7)
for f0 in (.10, .16):
    m.seam(lambda c, f0=f0: (c.sh - f0) * 37, lambda c: c.leg, .072, RED, .020, 'cloth')
m.shoes(INK, ST0, trim=None)
for q in (1, -1):                                                        # straw sandals with vermilion ties
    n_ = '.L' if q > 0 else '.R'
    an, to = m.P['ankle'] * [q, 1, 1], m.P['toe'] * [q, 1, 1]
    f = unit((to - an) * [1, 1, 0]); sd = np.cross(UP, f); L = np.linalg.norm((to - an)[:2])
    ox = np.linspace(0, 2 * pi, 36, endpoint=False)
    P = np.array([an * [1, 1, 0] + f * (.55 + .88 * cos(x)) * L + sd * .165 * abs(sin(x)) ** .75 * np.sign(sin(x)) * U + UP * .035 * U for x in ox])
    m.add(cord(P, UP, .034 * U, 1, True, None, ST1, 8, 'skin'), 'foot' + n_)
    for k, (u0, h) in enumerate(((.98, .125), (.60, .185))):
        x = np.linspace(-1, 1, 11)
        P = np.array([an * [1, 1, 0] + f * (u0 - .10 * (1 - y * y)) * L + sd * y * .150 * U + UP * (.045 + h * (1 - abs(y) ** 2.6)) * U for y in x])
        m.add(cord(P, np.stack([0 * x, 0 * x, 0 * x + 1], 1) + np.outer(x, sd), .022 * U, 1, False, None, RED, 8, 'cloth'), 'foot' + n_)

# ---------------------------------------------------------------- the cape of reeds: three rows over the back, one short row round the shoulders
REED = ('#28255f', '#4a469c', '#a9a7ea')
rn = np.random.default_rng(4)
neckz = m.M(A(0, 0, 1.375))[2]
NB = 7
BA = np.linspace(math.radians(78), math.radians(282), NB)
CB = []
for i, b in enumerate(BA):
    r_ = A(sin(b), -cos(b), 0)
    o = A(0, m.P['neck'][1], neckz) + r_ * [1.15, .9, 0] * .62 * U - UP * .38 * U
    p = [o, o + (r_ * .30 - UP * 1.0) * U, o + (r_ * .52 - UP * 2.05) * U, o + (r_ * .66 - UP * 3.0) * U]
    CB.append(m.chain(f'reed{i}_', p, 'chest'))
    m.soft.append(dict(bones=CB[-1], w=.42, gain=.85, amp=1.8, phase=i * .9, most=34, axis=(cos(b), sin(b), 0)))


def reed_w(b, t):
    """b: angle round the body; t: how far down the cape, 0..3 bones."""
    j = np.clip(np.interp(b, BA, np.arange(NB)), 0, NB - 1)
    w = {'chest': 1 - smoothstep(t, 0, .7)}
    for i in range(NB):
        h = max(1 - abs(j - i), 0)
        if h > 0:
            for k, bn in enumerate(CB[i]):
                up = smoothstep(t, 0, .7) if k == 0 else smoothstep(t, k - .5, k + .5)
                w[bn] = up * (1 - (smoothstep(t, k + .5, k + 1.5) if k < 2 else 0)) * h
    return ('map', w, 0)


def cape_at(b, z, off):
    """A point on the bell of the cape: z heads below the neck."""
    r_ = A(sin(b), -cos(b), 0)
    r = np.interp(z, [0, .22, .55, 1.0, 2.0, 3.2], [.34, .62, .90, 1.00, 1.17, 1.32]) + off
    return A(0, m.P['neck'][1] + .02 * U, neckz) + r_ * [1.12, .92, 0] * r * U - UP * z * U, r_


rows = ((14, 1.62, 3.55, .30, .02, 5), (15, .86, 2.45, .29, .10, 5), (15, .20, 1.42, .28, .18, 5))      # number, from, to, width, height over the body, strands
for j, (n, z0, z1, W, off, st) in enumerate(rows):
    for i in range(n):
        b = math.radians(76) + (math.radians(208)) * (i + .5 * (j % 2) * .6 + .2) / n
        e = z1 * rn.uniform(.94, 1.05) - .35 * abs(math.cos(b / 1.0 + 0) * 0)
        t = np.linspace(0, 1, 11)
        zz = z0 + (e - z0) * t
        P = np.array([cape_at(b + .05 * math.sin(3 * x + i) * x, z, off + .05 * x ** 3)[0] for x, z in zip(t, zz)])
        r_ = cape_at(b, 1, 0)[1]
        g = lock(P, r_ + A(0, 0, .25), W * U * rn.uniform(.95, 1.1), .050 * U, REED, st, 60 * j + i, .16, .62, .80, -.10)
        g.tint(ST1, smoothstep(g.t, .78, 1.0) * .55)
        zv = z0 + (e - z0) * g.t
        g.w = reed_w(b, np.clip((zv - .38) / 1.02, 0, 2.999))
        m.add(g)
    # each row is bound with a vermilion cord
    bs = np.linspace(math.radians(74), math.radians(286), 30)
    P = np.array([cape_at(b, z0 + .10, off + .055)[0] for b in bs])
    g = cord(P, P - A(0, m.P['neck'][1], 0) * 1.0 - UP * P[:, 2:3], .024 * U, .9, False, None, RED, 8, 'cloth')
    W_ = [reed_w(b, np.clip((np.full(8, z0 + .10) - .38) / 1.02, 0, 2.999))[1] for b in bs]
    keys = {k for w in W_ for k in w}
    v = {k: np.concatenate([np.concatenate([np.broadcast_to(w.get(k, 0.0), 8) for w in W_]), [np.max(W_[0].get(k, 0.0)), np.max(W_[-1].get(k, 0.0))]]) for k in keys}
    g.w = ('map', v, 0)
    m.add(g)
for i in range(22):                                                      # the collar of short reeds follows the shoulders
    b = 2 * pi * (i + .5) / 22
    front = max(math.cos(b), 0)
    t = np.linspace(0, 1, 10)
    L = 1.02 - .30 * front ** 2
    P = np.array([cape_at(b, .02 + L * x, .235 + .05 * sin(pi * x) - (.10 * front))[0] for x in t])
    r_ = cape_at(b, 1, 0)[1]
    g = lock(P, r_ + A(0, 0, .8), .31 * U, .055 * U, REED, 5, 300 + i, .18, .60, .72, -.12)
    g.tint(ST1, smoothstep(g.t, .78, 1.0) * .55)
    sh = smoothstep(abs(math.sin(b)), .55, .95) * .45                    # one weight for a whole lock: it swings with the shoulder and never stretches
    n_ = len(g.v)
    g.w = ('map', {'chest': np.full(n_, 1 - sh), ('upper.L' if math.sin(b) > 0 else 'upper.R'): np.full(n_, sh)}, 0)
    m.add(g)
b = np.linspace(0, 2 * pi, 40, endpoint=False)
P = np.array([cape_at(x, .02, .235)[0] for x in b])
m.add(cord(P, UP, .055 * U, 1, True, None, ST1, 10, 'skin'), 'chest')
nk = A(0, m.P['neck'][1] - .02 * U, neckz)                               # a wound cloth fills the space between collar and neck
g = rings([P * (1 - k) + (nk + np.stack([sin(b), -cos(b), 0 * b], 1) * .20 * U) * k + UP * h * U for k, h in ((0, -.03), (.12, .05), (.30, .085), (.42, .055), (.50, .10), (.70, .15), (.84, .11), (1.0, .16), (1.05, .30))])
g.col[:, :3] = ramp([(0, N1), (.5, N2), (1, N1)], np.repeat([0, .4, .9, .1, .4, .9, .1, .5, .3], 40))
if (g.normals()[:40, 2]).mean() < 0:
    g.f = [q[::-1] for q in g.f]
g.w = ('map', {'chest': np.repeat([1, 1, 1, .9, .8, .65, .5, .35, .2], 40), 'neck': 1 - np.repeat([1, 1, 1, .9, .8, .65, .5, .35, .2], 40)}, 0)
m.add(g.use('cloth'))
P = np.array([cape_at(x, .10, .270 - .10 * max(math.cos(x), 0))[0] for x in b])
m.add(cord(P, np.stack([sin(b), -cos(b), 0 * b + .5], 1), .026 * U, 1, True, None, RED, 8, 'cloth'), 'chest')

# ---------------------------------------------------------------- the umbrella, built upright on a place of its own; `umb` is where the fist holds it
PU = A(0, 0, 4.4)
AP, LR, NRIB = .640, .545, 12                                            # from the fist to the crown, length of a rib, number of ribs
m.bone('umb', PU, PU + UP * .3, 'root')
m.bone('canopy', PU + UP * AP, PU + UP * (AP + .1), 'umb')
m.bone('stretch', PU + UP * (AP - .10), PU + UP * AP, 'canopy')
OPEN_ = math.radians(66)                                                 # angle between shaft and rib when it is open
top_ = PU + UP * AP
sag = lambda t: .052 * np.asarray(t, float) ** 2.2                       # the ribs bend down towards their ends
RIB = []
for i in range(NRIB):
    b = 2 * pi * i / NRIB
    d = A(sin(b), -cos(b), 0) * math.sin(OPEN_) - UP * math.cos(OPEN_)
    RIB.append(m.bone(f'rib{i}', top_, top_ + d * LR, 'canopy'))


def paper(a, t, dz=0.0):
    a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float))
    k = np.abs(sin(a * NRIB / 2))                                         # 0 on a rib, 1 between two
    r = LR * t * (1 - .040 * k * t ** 2)
    x = r * math.sin(OPEN_) ; z = -r * math.cos(OPEN_) - sag(t) - .020 * k * t
    return top_ + np.stack([x * sin(a), -x * cos(a), z + dz], -1)


def rib_w(a):
    f = (np.asarray(a, float) / (2 * pi) * NRIB) % NRIB
    j, r = np.floor(f + 1e-9).astype(int) % NRIB, (f + 1e-9) % 1
    return ('map', {RIB[i]: ((j == i) * (1 - r) + ((j + 1) % NRIB == i) * r) for i in range(NRIB)}, 0)


na = NRIB * 6
an_ = np.linspace(0, 2 * pi, na, endpoint=False)
tp = np.array([.03, .12, .13, .30, .435, .440, .56, .675, .680, .82, .925, .930, .985, 1.0])
for side_ in (1, -1):                                                    # outside and inside are two skins, each with its own colour
    g = rings([paper(an_, t, 0 if side_ > 0 else -.007) for t in tp])
    tt, aa = np.repeat(tp, na), np.tile(an_, len(tp))
    if side_ > 0:
        g.col[:, :3] = ramp([(0, N1), (.45, N1), (.7, N2), (1, N1)], tt)
        g.tint(PALE, (tt > .437) * (tt < .678))                          # the one white ring
        g.tint(RED, (tt < .125) * 1.0); g.tint(N0, (tt > .927) * .9)
    else:
        g.col[:, :3] = ramp([(0, '#6b66c0'), (1, '#b4b2f0')], tt)
        g.tint(PALE, (tt > .437) * (tt < .678) * .8)
    up = g.normals()[:na, 2].mean() > 0
    if up != (side_ > 0):
        g.f = [q[::-1] for q in g.f]
    g.w = rib_w(aa)
    m.add(g.use('skin'))
P = paper(an_, 1.0, -.0035)
g = cord(P, np.stack([sin(an_), -cos(an_), 0 * an_], 1), .0075, 1, True, None, SIL, 6, 'bone'); g.w = rib_w(np.repeat(an_, 6)); m.add(g)
for i in range(NRIB):
    b = 2 * pi * i / NRIB
    P = np.array([paper(np.array(b), t, .003) for t in np.linspace(.10, 1.02, 9)])
    m.add(sweep(P, UP, .0065, .0050, 0, 6).paint(N0).use('bone'), RIB[i])                 # ridge outside
    P = np.array([paper(np.array(b), t, -.014) for t in np.linspace(.05, 1.0, 9)])
    m.add(sweep(P, -UP, .0070, .0055, 0, 6).paint(ST2).use('skin'), RIB[i])               # bamboo inside
    e = paper(np.array(b), 1.03, -.004)
    m.add(ball(.012, 10, 7).move(*e).paint(RED).use('cloth'), RIB[i])
    P = np.array([top_ + (paper(np.array(b), .46, -.018) - top_) * A(k, k, 1) - UP * (1 - k) * .085 for k in (1, .72, .44, .16)])
    m.add(rod(P, .0055, 6, 3).paint(ST1).use('skin'), 'stretch')                          # stretchers, folded away with the paper
z = lambda x: PU + UP * x
m.add(lathe([(0, AP + .055), (.012, AP + .050), (.018, AP + .030), (.040, AP + .012), (.062, AP - .014), (.060, AP - .022), (0, AP - .020)], 28, 3, 180).move(*PU).paint(N0).use('bone'), 'canopy')
m.add(torus(.044, .0085, 28, 8).move(*z(AP + .012)).paint(RED).use('cloth'), 'canopy')
m.add(rod([z(-.105), z(.1), z(.4), z(AP)], .0165, 16, 3).paint(N0).use('bone'), 'umb')    # the shaft is the sheath
for x, r in ((-.105, .021), (.12, .019), (.44, .0215)):
    m.add(torus(r - .004, .0065, 22, 8).move(*z(x)).paint(SIL).use('metal'), 'umb')
P = np.array([z(.13 + .05 * k) + A(cos(k * 2 * pi), sin(k * 2 * pi), 0) * .0195 for k in np.linspace(0, 3, 34)])
m.add(cord(P, P - z(0) * [1, 1, 0] - UP * P[:, 2:3], .0060, 1, False, None, RED, 6, 'cloth'), 'umb')
# the sword: its hilt sticks out below the fist, the blade sleeps in the shaft (bone `blade` grows as it is drawn)
PS = A(1.4, 0, 4.4)                                                      # the middle of the hilt; the blade points up
m.bone('sword', PS, PS + UP * .2, 'root')
m.bone('blade', PS + UP * .105, PS + UP * .5, 'sword')
s = lambda x, y=0, w=0: PS + A(w, y, x)
m.add(rod([s(-.105), s(-.04), s(.04), s(.098)], [.0165, .0150, .0155, .0175], 16, 4).paint(N0).use('skin'), 'sword')
u = np.linspace(0, 1, 26)
for sg in (1, -1):
    P = np.array([s(-.095 + .180 * k) + A(cos(sg * k * 15), sin(sg * k * 15), 0) * .0165 for k in u])
    m.add(cord(P, (P - PS) * [1, 1, 0], .0048, .8, False, None, RED, 6, 'cloth'), 'sword')
m.add(ball((.0205, .0205, .015), 18, 10).move(*s(-.112)).paint(SIL).use('metal'), 'sword')
m.add(lathe([(.012, .094), (.026, .096), (.028, .102), (.024, .108), (.012, .109)], 26, 2, 180).move(*PS).paint(SIL).use('metal'), 'sword')
o = s(-.122)
m.bone('st1', o, o - UP * .09, 'sword'); m.bone('st2', o - UP * .09, o - UP * .20, 'st1')
m.soft.append(dict(bones=['st1', 'st2'], w=.6, gain=.7, amp=5, phase=1, most=40))
m.add(rod([o, o - UP * .05, o - UP * .09], .0042, 8, 3).paint(RED).use('cloth'), 'st1')
m.add(lathe([(.004, 0), (.013, -.01), (.017, -.055), (.014, -.095), (0, -.092)], 14, 3, 180).move(*(o - UP * .088)).grad(RED2, RED, 'z').use('cloth'), 'st2')
BL = .80
zz = np.linspace(0, 1, 32)
wb = np.maximum(.0165 * (1 - .35 * zz) * (1 - zz ** 12), .002)
cx = -.075 * zz ** 2
P = np.stack([PS[0] + cx, 0 * zz + PS[1], PS[2] + .110 + BL * zz], 1)
g = sweep(P, A(0, 1, 0), wb, np.maximum(.0050 * (1 - zz ** 10), .001), 0, 12, 0, True, .8)
g.col[:, :3] = ramp([(0, SIL2), (.25, SIL), (1, '#ffffff')], g.t)
g.tint('#6f9be6', smoothstep(g.u, -.05, -.6) * .55)
m.add(g.use('metal'), 'blade')


def slim(g, keep):
    """Fewer triangles for a part whose shape is calm; weights come from the nearest old points, left and right kept apart."""
    w = g.w
    if w[0] == 'map':
        side = sum((np.asarray(x) * (1 if b.endswith('.L') else -1) for b, x in w[1].items() if b[-2:] in ('.L', '.R')), np.zeros(len(g.v)))
        g.p0 = g.v + np.outer(side, [2.0, 0, 0])
        old = g.p0.copy()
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
    for g in m.parts[k0:]:
        n = sum(len(f) - 2 for f in g.f)
        if n > 1000 and g.mat in ('skin', 'cloth', 'bone'):
            slim(g, .45 if g.mat == 'skin' else .62)


m._dress = dress


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def drop(o, L, w, k0=0.0):
    """One drop of rain: a long soft bead."""
    x = np.linspace(0, 1, 6)
    g = sweep(np.stack([o[0] + 0 * x, o[1] + 0 * x, o[2] + L * (x - .5)], 1), FRONT, w * np.array([.05, .85, 1, .62, .30, .04]), w * np.array([.05, .85, 1, .62, .30, .04]), 0, 6)
    g.col = np.concatenate([ramp([(0, W0), (.5, W1), (1, W2)], g.t), (.95 - .70 * g.t)[:, None]], 1)
    return g.use('fx')


RAIN, SPL = [], []
rn = np.random.default_rng(21)
for i in range(6):                                                       # the rain that follows him: six groups that fall in turn
    n = fxb(f'fx_rain{i}', (0, 0, 1.0), UP, .3); RAIN.append(n)
    for k in range(12):
        b = 2 * pi * (k + i / 6 + rn.uniform(-.2, .2)) / 12
        r = rn.uniform(.52, 1.12)
        m.add(drop((r * cos(b), r * sin(b), 1.0 + rn.uniform(-.26, .26)), rn.uniform(.17, .27), rn.uniform(.0065, .0100)), n)
for i in range(3):                                                       # and where it lands
    n = fxb(f'fx_splash{i}', (0, 0, .012)); SPL.append(n)
    for k in range(5):
        b = 2 * pi * (k + i / 3) / 5; r = (.62, .88, 1.04)[(k + i) % 3]
        m.add(disc_ring(.085 + .02 * (k % 2), .022, 18, W0, W2, .85, 0).move(r * cos(b), r * sin(b), .012), n)
END = A(0, -3.05, 1.12)
CUTN = unit(A(.16, -.10, .98))
n = fxb('fx_cut', END)
out = unit(np.cross(np.cross(CUTN, FRONT), CUTN))
for j, (R, wd, c, al) in enumerate(((2.25, .46, (W0, W2, W3), .95), (2.30, .085, (W0, W0, W1), 1.0), (1.86, .06, (W1, W2, W3), .8))):
    g = crescent(R, -78, 78, wd, c, 52, al); g.v = g.v + A(0, -1.75, 0)
    m.add(g.aim(END + CUTN * .03 * j, CUTN, -out), n)
fxb('fx_line', END)                                                      # one thin line of light, a breath after the blade
for k, (L, w, c) in enumerate(((2.5, .030, W0), (2.1, .085, W2))):
    P = Geo(np.array([END + A(-L, 0, .16 * L), END + A(0, 0, w), END + A(L, 0, -.16 * L), END - A(0, 0, w)]) + A(0, .02 * k, 0), [(0, 1, 3), (1, 2, 3)], np.array([[*rgb(c), 0], [*rgb(c), .95 - .45 * k], [*rgb(c), 0], [*rgb(c), .95 - .45 * k]]), mat='fx', sharp=180)
    m.add(P, 'fx_line')
fxb('fx_ring', END); fxb('fx_pool', END * [1, 1, 0] + UP * .03)
m.add(disc_ring(1.0, .15, 60, W0, W2, .95, 0).aim(END + A(0, .06, .04), unit(A(0, .85, .5)), UP), 'fx_ring')
m.add(disc_ring(1.0, .22, 60, W1, W3, .9, 0).move(*(END * [1, 1, 0] + UP * .03)), 'fx_pool')
m.add(disc_ring(.66, .06, 48, W0, W2, .8, 0).move(*(END * [1, 1, 0] + UP * .035)), 'fx_pool')
BUR = []
for i in range(3):                                                       # the water that was held back breaks loose
    n = fxb(f'fx_burst{i}', END); BUR.append(n)
    for k in range(13):                                                  # beads and short jets, thrown along the cut and upwards
        b = rn.uniform(-.35, pi + .35)
        d = unit(A(cos(b) * 1.5, rn.uniform(-.5, .3), sin(b) * .9 + .05))
        far, L = rn.uniform(.30, 1.25), rn.uniform(.16, .46)
        x = np.linspace(0, 1, 7)
        q = END + np.outer(far + x * L, d) - np.outer(.22 * (far + x * L) ** 2, UP)
        wd = rn.uniform(.016, .034) * sin(pi * (x * .9 + .08) ** 1.6) + .002
        g = sweep(q, A(0, 1, 0), wd, wd * .8, 0, 6)
        g.col = np.concatenate([ramp([(0, W2), (.5, W1), (1, W0)], g.t), (.15 + .80 * g.t)[:, None]], 1)
        m.add(g.use('fx'), n)
GC = A(.02, -.86, 1.12)                                                  # the middle of the shield
SPRAY = []
for i in range(2):                                                       # drops thrown off by the turning umbrella
    n = fxb(f'fx_spray{i}', GC, FRONT, .3); SPRAY.append(n)
    for k in range(14):
        b = 2 * pi * (k + i / 2) / 14
        d = A(cos(b), 0, sin(b)); tn = A(-sin(b), 0, cos(b))
        x = np.linspace(0, 1, 9)
        q = GC + np.outer(.70 + .34 * x + .05 * (k % 2), d) + np.outer(.30 * x ** 1.4, tn)
        wd = .030 * sin(pi * (x * .9 + .08) ** 1.4) + .002
        g = sweep(q, FRONT, wd, wd * .6, 0, 6)
        g.col = np.concatenate([ramp([(0, W3), (.5, W2), (1, W0)], g.t), (.20 + .75 * g.t)[:, None]], 1)
        m.add(g.use('fx'), n)
fxb('fx_ward', GC)
m.add(disc_ring(.98, .12, 72, W0, W2, .9, 0).aim(GC, FRONT, UP), 'fx_ward')
fxb('fx_floor', (0, 0, .025))
m.add(disc_ring(1.20, .16, 72, W1, W2, .9, 0).move(0, 0, .025), 'fx_floor')


# ---------------------------------------------------------------- umbrella, blade and rain live by a few numbers a frame
VS = dict(dir=(.70, .46, .55), open=1.0, spin=0.0, big=1.0, drawn=0.0, rain=0.0, wet=1.0, long=1.0, slide=0.0)


def weather(tr, L):
    tab = {}
    for k, b in VS.items():
        v = np.size(b) > 1
        ks = dict(tr.get(k, {})); ks.setdefault(0, b); ks.setdefault(L, b if k != 'rain' else ks[max(ks)])
        x = sorted(ks)
        tab[k] = np.stack([pchip(x, [ks[i][c] for i in x], np.arange(L + 1)) for c in range(3)], 1) if v else pchip(x, [ks[i] for i in x], np.arange(L + 1))

    def live(a, f):
        p = {k: (v[f] if v.ndim > 1 else float(v[f])) for k, v in tab.items()}
        HL, HR_ = a.d('hand.L'), a.d('hand.R')
        d = Vector(unit(p['dir']))
        gp = HL @ Vector(m.grip[1][0]) - d * p['slide']
        q = Vector((0, 0, 1)).rotation_difference(d)
        a.put('umb', gp, q)
        a._set('canopy', Quaternion((0, 0, 1), math.radians(p['spin'])), None, (p['big'],) * 3)
        sh = (1 - p['open']) * (math.degrees(OPEN_) - 13.0)
        for i, r in enumerate(RIB):                                      # the ribs swing in to the shaft
            b = 2 * pi * i / NRIB
            a._set(r, Quaternion(Vector((-cos(b), -sin(b), 0)), math.radians(-sh)), None, None)
        st = max(min((p['open'] - .55) * 2.3, 1), .001)
        a._set('stretch', None, None, (st, 1, st))
        p0 = a.at('umb', PU - UP * .215)                                 # the hilt in the shaft
        S1 = np.array(m.grip[-1][1]); N1_ = np.array(m.grip[-1][2])
        ax1 = HR_.to_3x3() @ Vector(S1); pn1 = HR_.to_3x3() @ Vector(N1_)
        p1 = HR_ @ Vector(m.grip[-1][0]) + ax1 * .02
        X = ax1.cross(pn1).normalized()                                  # the back of the blade lies on the palm side
        M1_ = Matrix((X, ax1.cross(X), ax1)).transposed()
        k = p['drawn']
        a.put('sword', p0.lerp(p1, min(k * 4, 1)), q.slerp(M1_.to_quaternion(), min(k * 4, 1)))
        a._set('blade', None, None, (1, max(min((k - .15) * 1.3, 1), .004), 1) if k > .15 else (.004, .004, .004))
        for i, n in enumerate(RAIN):
            c = (p['rain'] + i / 6) % 1
            hid = c < .135 or c > .865
            z_ = 2.35 - 2.15 * np.clip((c - .10) / .80, 0, 1)
            w = p['wet'] * (0 if hid else 1)
            a.put(n, (0, 0, z_), None, (max(w * (1 + .9 * (1 - p['long'])), 1e-6), max(w * p['long'], 1e-6), max(w * (1 + .9 * (1 - p['long'])), 1e-6)))
        for i, n in enumerate(SPL):
            c = (p['rain'] * 2 + i / 3) % 1
            a.put(n, (0, 0, .012), None, max(p['wet'] * (0 if c < .2 or c > .85 or p['long'] < .8 else .4 + 1.0 * c), 1e-6))
    return live


# ---------------------------------------------------------------- posture
def both_hands(p, right, rdir, rpalm, left, ldir, lpalm, rpole=(-.9, .5, -.6), lpole=(.9, .5, -.7)):
    m.hold(p, -1, right, rdir, rpalm, rpole)
    m.hold(p, 1, left, ldir, lpalm, lpole)
    return p


def ready(b=0.0):
    """At ease in the rain: the weight on one leg, the umbrella over the left shoulder, two fingers at the edge of the hat."""
    p = m.stand(-1, 14, 1.20, -12, .4)
    p['head'] = (5 + 1.5 * b, 3, p['head'][2] - 2 * b); p['chest'] = (p['chest'][0] + 2 - 1.5 * b, *p['chest'][1:])
    return both_hands(p, A(-.175, -.265, 1.060 + .006 * b), (.80, -.35, .45), (.25, .95, .1), A(.47, -.24, 1.23 + .01 * b), VS['dir'], (-.55, .75, .1), (-1, .15, -.35), (.9, .5, -.7))


READY = ready()
m.stance(READY)
R4 = 4.0
m.play('idle', 90, {0: READY, 45: ready(1.0)}, m.blink({}, 34, 74), weather(dict(rain={0: 0, 30: R4 / 3, 60: 2 * R4 / 3, 90: R4}, dir={45: (.72, .49, .50)}), 90), loop=True, step=3)

def strike(lead, deep, wide, turn, lean, at, *h, **kw):
    """A fighting pose carried to `at` (metres); the hands are given from there."""
    p = m.fight(lead, deep, wide, turn, lean, (at[0] / U, at[1] / U))
    o = A(at[0], at[1], 0)
    return both_hands(p, o + A(*h[0]), h[1], h[2], o + A(*h[3]), h[4], h[5], **kw)


ATT, HIT = 72, 28
HIP = A(.25, .84, -.42)                                                  # the closed umbrella at his side, like a sheath
hip = lambda left: A(*left) - unit(HIP) * .215                           # where its hilt is then
LH = (.25, -.14, 1.00)
SET = lambda d, y: strike(-1, d, 1.05, 34, 12 + 6 * d, (0, y), hip(LH), HIP, (.75, -.35, .1), LH, tuple(-HIP), (-1, .1, .2), rpole=(-.6, -.7, -.5), lpole=(.7, .8, -.2))
THRU = strike(-1, .80, 1.30, 20, 20, (0, -1.25), (.06, -.80, 1.16), (.30, -.95, .02), (0, 0, -1), (.27, .02, .98), tuple(-HIP), (-1, .1, .2), rpole=(-1, .1, -.2), lpole=(.7, .8, -.2))
CUT = lambda y, d=.95: strike(-1, d, 1.42, 6, 20, (0, y), (-.60, -.46, 1.30), (-.90, -.30, .20), (.1, 0, -1), (.29, .10, .98), tuple(-HIP), (-1, .1, .2), rpole=(-.7, .7, -.3), lpole=(.7, .8, -.2))
FLICK = strike(-1, .45, 1.10, 20, 8, (0, -.50), (-.46, -.36, .96), (-.60, -.60, -.52), (.3, 0, -1), (.27, -.06, 1.02), tuple(-HIP), (-1, .1, .2), rpole=(-.8, .6, -.3), lpole=(.7, .8, -.2))
for p in (CUT(-1.5),):
    pass
K = m.blink({}, 66)
show(K, 'fx_floor', (8, .2), (14, .85), (20, 1.05), (22, 0))
show(K, 'fx_cut', (HIT - 3, (.45, .45, .45), (0, .9, 0), (0, 0, 34)), (HIT, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 5, 1.06, (0, -.06, 0), (0, 0, -5)), (HIT + 11, 0, (0, -.15, 0), (0, 0, -9)))
show(K, 'fx_line', (HIT + 1, (.10, .6, 1)), (HIT + 4, (1, 1, 1)), (HIT + 10, (1.12, .55, 1)), (HIT + 14, 0))
show(K, 'fx_ring', (HIT + 2, .3), (HIT + 9, 1.35), (HIT + 13, 1.6), (HIT + 15, 0))
show(K, 'fx_pool', (HIT + 3, .3), (HIT + 11, 1.4), (HIT + 17, 1.6), (HIT + 19, 0))
for i, n in enumerate(BUR):
    show(K, n, (HIT + 2 + i, .15, (0, 0, 0), (0, 0, 0)), (HIT + 7 + i, 1.10, (0, 0, 0), (0, 8, 0)), (HIT + 12 + i, 1.05, (0, 0, -.12), (0, 13, 0)), (HIT + 18 + i, 0, (0, 0, -.45), (0, 18, 0)))
m.play('attack', ATT, {9: SET(.40, .05), 14: SET(.72, .10), 21: SET(.78, .08), HIT - 2: THRU, HIT: CUT(-1.45), 44: CUT(-1.52, .90), 52: FLICK, 59: SET(.30, .0)}, K,
       weather(dict(open={4: 1, 10: 0, 61: 0, 68: 1.06, 70: 1}, dir={9: tuple(unit(HIP)), 60: tuple(unit(HIP))}, slide={0: 0}, drawn={21: 0, 24: .30, HIT - 1: 1.0, 52: 1.0, 59: .12, 60: 0},
                    rain={0: 0, 21: .92, 25: 1.05, 45: 1.07, ATT: 2.0}, long={20: 1, 25: .26, 44: .26, 48: 1.35, 55: 1}, spin={60: 0, ATT: 30 * 4}), ATT), hit=HIT)

DEF, GA, GB = 66, 12, 46
FD = tuple(unit(A(.02, -.95, .20)))
GUARD = lambda d=.42, l=6, y=.10: strike(1, d, 1.12, 24, l, (0, y), (-.02, -.215, 1.00 - .12 * d), FD, (.6, .1, .7), (.03, -.42, 1.10 - .12 * d), FD, (-.75, .1, .6), rpole=(-.8, .2, -.7), lpole=(.8, .1, -.7))
K = m.blink({}, 27, 58, shut=.35)
for i, n in enumerate(SPRAY):
    show(K, n, (GA - 1 + 2 * i, .35, (0, 0, 0), (0, 0, 0)), (GA + 4 + 2 * i, 1.0, (0, 0, 0), (0, 40, 0)), (24 + i, .92, (0, 0, 0), (0, 90, 0)), (30 + i, 1.22, (0, 0, 0), (0, 130, 0)), (37, .95, (0, 0, 0), (0, 165, 0)), (GB, 1.0, (0, 0, 0), (0, 210, 0)), (GB + 6, 0, (0, 0, 0), (0, 250, 0)))
show(K, 'fx_ward', (GA - 1, .3), (GA + 4, 1.0), (26, .95), (30, 1.16), (36, 1.0), (GB, 1.0), (GB + 5, 0))
show(K, 'fx_floor', (GA - 2, .2), (GA + 5, 1.0), (30, 1.12), (GB, 1.0), (GB + 6, 0))
m.play('defend', DEF, {5: strike(1, .25, 1.05, 20, 3, (0, .05), (-.16, -.30, 1.02), (.6, -.5, .5), (.3, .9, .1), (.24, -.36, 1.16), (.30, -.70, .62), (-.8, .3, .2)), 11: GUARD(), 26: GUARD(), 30: GUARD(.66, 11, .24), 37: GUARD(), GB: GUARD()}, K,
       weather(dict(open={5: .30, 7: .30, 12: 1.08, 15: 1, GB: 1}, dir={5: tuple(unit(A(.30, -.70, .62))), 11: FD, GB: FD}, big={5: 1, 13: 1.30, 26: 1.28, 30: 1.38, 37: 1.28, GB: 1.28, GB + 10: 1}, spin={5: 0, GB: 1260, DEF: 1440}, rain={0: 0, DEF: 3.0}), DEF), guard=(GA, GB))

# Summon: an umbrella stands in the rain and hides whoever is behind it. It turns once, swings aside, and two lights look up.
SUM, SW = 62, 24
SD = tuple(unit(A(.02, -.80, .55)))


def bowed(d):
    p = m.fight(1, .55 + d, .95, 16, 16, (0, .02))
    p['head'] = (26, 0, p['head'][2]); p['neck'] = (12, 0, p['neck'][2])
    return both_hands(p, A(-.05, -.24, 1.02 - .2 * d), SD, (.6, .1, .7), A(.04, -.36, 1.13 - .2 * d), SD, (-.75, .1, .6), (-.8, .2, -.7), (.8, .1, -.7))


RISE = both_hands(m.stand(-1, 10, 1.25, -4, .5), A(-.34, -.30, 1.05), (.5, -.6, .3), (.5, .8, .1), A(.50, -.24, 1.40), (.62, .22, .76), (-.6, .7, .2), (-1, .3, -.3), (1, .3, -.5))
RISE['head'] = (-4, 0, RISE['head'][2])
K = {}
for f_, v in ((0, .05), (25, .05), (29, 1.5), (42, 1.15), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_floor', (4, .2), (12, .8), (22, .7), (30, 1.25), (35, 0))
for i, n in enumerate(SPRAY):
    show(K, n, (15 + i, .4, (0, 0, 0), (0, 0, 0)), (21 + i, .95, (0, .05, .05), (0, 60, 0)), (28 + i, 1.35, (0, .1, .1), (0, 120, 0)), (32 + i, 0, (0, .1, .1), (0, 150, 0)))
m.play('summon', SUM, {0: bowed(.10), 14: bowed(.12), 21: bowed(.16), 32: RISE, 42: RISE, SUM: READY}, K,
       weather(dict(dir={0: SD, 22: SD, 32: (.62, .22, .76), 42: (.62, .22, .76)}, big={0: 1.36, 22: 1.36, 32: 1.05, 42: 1}, spin={0: 0, 13: 20, 29: 620, 40: 720}, wet={0: 0, 3: 0, 14: 1}, rain={0: 0, SUM: 3.0}), SUM))

if '--parts' in sys.argv:
    import re
    sys.argv.remove('--parts')
    m._dress()
    G_ = {}
    for p_ in m.parts:
        k = (re.sub(r'\d.*|\..*', '', list(p_.w[1])[0]), p_.mat[:5]); G_[k] = G_.get(k, 0) + sum(len(x) - 2 for x in p_.f)
    for k, v in sorted(G_.items(), key=lambda x: -x[1])[:30]:
        print(v, k)
    print('total', sum(G_.values()))
    sys.exit()
if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=38, yaw=16, pitch=-8, zoom=1.18), ao_tint='#2a2850', ao=0 if '--draft' in sys.argv else .5, soft=1)
