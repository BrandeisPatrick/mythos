"""Kaizuro, White Circuit Samurai: a calm swordsman in a few large, round shells of black lacquer over a dark steel suit, laced with
silver. A wide helmet whose neck guard is one long bell, a broken crescent of light, the iron half mask of a grinning guardian under one
straight line of light, one machine arm, six long skirt plates on a divided coat, and a
sheath almost as long as he is. The blade stays hidden until the one moment it is needed.

Every plate is a `dish`: one curved sheet with round corners, a thick rolled rim and a shallow groove that follows it. What would be more
plates is drawn on them as engraved lines (`etch`), so that the form stays calm from afar and has something to show up close.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch

m = Human('kaizuro', 'Kaizuro, White Circuit Samurai', H=2.6, build='m', attribute='LIGHT', type='Machine Warrior', deck='Tech', level=6, atk=2500, defense=1600,
          range='melee', reach=3.6, accent='#5fe9ff',
          lore='He has drawn his sword nine times. Witnesses describe nine clicks of the sheath, and nothing before them.')
U = m.U
W0, W1, W2 = '#0c0e14', '#20242f', '#4b5467'                             # lacquer shells, from black to the graphite where light falls
K0, K1, K2 = '#07080c', '#12151c', '#2b313d'                             # the void behind the mask, leather, dark cloth
MID, MID2, ETCH = '#39414f', '#525c6e', '#6d788c'                        # the steel suit under the plates; engraved lines
STEEL, CY, CORE = '#cdd5e1', '#35dcff', '#d8fbff'
GL = 'glow:' + CY
lacquer = lambda c, a, b: ramp([(0, W0), (.45, W1), (1, W2)], (c.z - a) / (b - a))

m.hands(left=95, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U + _a * .08 * U, _a, _p)       # the shaft lies where the closed fingers really meet
m.suit(MID)


# ---------------------------------------------------------------- plates of our own
def dish(fn, hw, hh, bone=None, t=.050, col=None, groove=.075, corner=3.0, n=60, crown=.0, shape=None, out=None, weights=None, inner=4, rim_=0.0):
    """One large armour shell on the surface fn(x, y) -> points; x and y run about in heads from -hw..hw and -hh..hh (y down).
    Round corners (corner: 2 = oval, more = squarer), a thick rolled rim, one shallow groove at `groove` heads inside it, a soft swell (crown).
    shape(x, y) -> (x, y) bends the outline. Coloured by col(y -1..1); grey underneath. -> place(x, y, h) for things that lie on it."""
    sh = shape or (lambda x, y: (x, y))
    e = 4e-3

    def place(x, y, h=0.0, raw=False):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        f = (lambda a, b: fn(a, b)) if raw else (lambda a, b: fn(*sh(a, b)))
        P = f(x, y)
        N = np.cross(f(x + e, y) - f(x - e, y), f(x, y + e) - f(x, y - e))
        N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
        N *= np.where((N * out(P)).sum(-1) < 0, -1, 1)[..., None]
        return P + N * (np.asarray(h, float) * U)[..., None], N
    wide = hw >= hh
    L, S = (hw, hh) if wide else (hh, hw)
    a = (np.arange(n) + .5) / n * 2 * pi                                 # symmetric about the long axis, so the middle closes in clean quads
    se = lambda v: np.sign(v) * np.abs(v) ** (2 / corner)
    q = np.stack([L * se(cos(a)), S * se(sin(a))], 1)
    d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))])
    k = (np.arange(n) + .5) / n * d_[-1]                                  # even steps along the rim
    q = np.stack([np.interp(k - (d_[-1] - 0) * 0, d_, np.append(q[:, c], q[0, c])) for c in (0, 1)], 1)
    q = .5 * (q + (q * [1, -1])[::-1])
    core = np.stack([np.clip(q[:, 0], -(L - S * .96), L - S * .96), 0 * q[:, 1]], 1)
    dist = np.linalg.norm(q - core, axis=1, keepdims=True)
    d0 = groove + .016 if groove else t * .85

    def at(i):                                                           # even insets to the groove, then one flowing field to the middle
        f = np.maximum(1 - np.minimum(i, d0) / dist, .1)
        return core + (q - core) * f * (1 - max(i - d0, 0) / (S - d0))
    rim = [(1 - cos(x), sin(x)) for x in np.radians([-90, -50, -10, 30, 60, 90])]
    prof = [(d0 + (S - d0) * x, -t, 'u') for x in ((.93, .6, .25) if groove else np.linspace(.93, .06, inner + 1))] + [(t * 1.3, -t, 'u')] + [(t * .85 * c, -t / 2 + t / 2 * z, 'r') for c, z in rim]
    if groove:
        prof += [(groove - .016, 0, 't'), (groove, -.012, 'g'), (groove + .016, 0, 't')]
    prof += [(d0 + (S - d0) * x, 0, 't') for x in np.linspace(0, .93, inner + 1)[1:]]
    rows, tag, yy = [], [], []
    for ins, h, kind in prof:
        o = at(ins)
        x, y = (o[:, 0], o[:, 1]) if wide else (o[:, 1], o[:, 0])
        sw = crown * (1 - np.clip(1 - np.minimum(ins, S) / S, 0, 1) ** 2) if kind in 'tg' else 0
        rows.append(place(x, y, np.full(n, h + sw))[0]); tag += [kind] * n; yy.append(y / hh)
    g = _stitch(rows, False, 180)
    for r_, flip in ((0, True), (len(rows) - 1, False)):                  # close the two middles
        b = r_ * n
        for j in range(n // 2 - 1):
            f = (b + j, b + j + 1, b + n - 2 - j, b + n - 1 - j)
            g.f.append(f[::-1] if flip else f)
    if sum(g.v[f[0]] @ np.cross(g.v[f[k_]], g.v[f[k_ + 1]]) for f in g.f for k_ in range(1, len(f) - 1)) < 0:      # inside out
        g.f = [f[::-1] for f in g.f]
    tag, yy = np.array(tag), np.concatenate(yy)
    g.col[:, :3] = (col or (lambda y: ramp([(0, W2), (.55, W1), (1, W0)], .5 + .5 * y)))(yy)
    g.tint(ETCH, (tag == 'g') * .85)
    g.tint(MID, (tag == 'u') * 1.0)
    g.tint(STEEL, (tag == 'r') * rim_)
    if weights:
        g.w = ('map', weights(yy), 0)
        m.add(g.use('bone'))
    else:
        m.add(g.use('bone'), bone)

    def draw_(pts, r=.0075, col=ETCH, mat='bone', lift=.0, flat=.35, fine=10):
        """A line on the plate through (x, y) in -1..1: engraved by default, or light with col=CY, mat=GL."""
        c = spline(np.asarray(pts, float), fine) if len(pts) > 2 else np.linspace(pts[0], pts[1], fine)
        P, N = place(c[:, 0] * hw, c[:, 1] * hh, np.full(len(c), lift + crown * (1 - (np.abs(c)).max(1) ** 2)))
        k = np.linspace(0, 1, len(c))
        l_ = cord(P, N, r * U * np.minimum(1, .25 + 7 * np.minimum(k, 1 - k)), flat, False, None, col, 6, mat)
        if weights:
            l_.w = ('map', weights(np.concatenate([np.repeat(c[:, 1], 6), c[[0, -1], 1]])), 0)
            m.add(l_)
        else:
            m.add(l_, bone)
    place.draw = draw_
    return place


def arc(c, r, a0, a1, z=0.0, n=30, ry=1.0):
    """Points and outward normals of an arc round a standing axis; angles: 0 front, + her left. Lengths in heads."""
    a = np.linspace(a0, a1, n)
    d = np.stack([sin(a), -cos(a) * ry, 0 * a], 1)
    return np.asarray(c) + d * r * U + UP * z * U, np.stack([sin(a), -cos(a), 0 * a], 1)


def bolt(p, n, r, bone, light=True):
    """A round joint cover with a ring of light."""
    pf = [(0, -.5), (.98, -.5), (1.04, -.1), (.98, .22), (.80, .30), (.70, .24), (.60, .24), (.52, .34), (0, .42)]
    m.add(lathe([(a * r * U, b * r * U) for a, b in pf], 26, 1, 180).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(W1).use('bone'), bone)
    if light:
        m.add(ring(.65 * r * U, .070 * r * U, 26, 6, None, 180).move(0, 0, .27 * r * U).aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(CY).use(GL), bone)


# ---------------------------------------------------------------- the helmet
EL = -.185                                                               # the height of his gaze
SHAPE = dict(muzzle=.050, keel=.030)
F = human.Form(m, human._helm_shape(m, **SHAPE))
F.shell(lambda c: lo(hi(c.z - 152.7, (c.aa - 1.28) * 9), c.z - 140.6 - 1.2 * cos(c.az * 2)), .035, lambda c: lacquer(c, 142, 166), STEEL, mat='bone', trim_r=.013,
        lift=lambda c: .060 * smoothstep(c.z, 157.5, 152.5) * smoothstep(c.aa, 1.35, .95))                                    # the dome ends in one straight, heavy brow
m.add(rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .010 * U) for e in np.linspace(-1.35, 1.35, 22)], True).paint(K0).use('cloth').surface('smooth', 0, 0), 'head')
k_ = len(m.parts)
m.eyes(CY, z=-.075, slant=0)                                            # the kit's two eyes give the bones; the light on them is one straight bar
del m.parts[k_:]
for q_, n_ in ((1, '.L'), (-1, '.R')):
    az = q_ * np.linspace(-.20, .98, 18)
    P = m.skull(az, np.full(18, EL), .046 * U)
    N = unit(P - m.HC) * [1, 1, 0]
    e = np.minimum(1, .25 + 5 * np.linspace(1, 0, 18)) * np.minimum(1, .30 + 5 * np.linspace(0, 1, 18))
    m.add(cord(P, N, .034 * U * e, .55, False, None, CY, 12, GL), 'eye' + n_)
    m.add(cord(P + N * .012 * U, N, .017 * U * e, .7, False, None, CORE, 10, 'glow:' + CORE), 'eye' + n_)
fn = human._helm_shape(m, **SHAPE)
for k in (-3, -1, 1, 3):                                                # four engraved lines gather under a cap
    az = pi + k * .62
    e = np.linspace(.30, 1.36, 14)
    P = fn(np.full(14, az), e)
    N = unit(P - m.HC)
    m.add(cord(P + N * .034 * U, N, .0085 * U * np.minimum(1, .3 + 4 * np.linspace(0, 1, 14)), .5, False, None, ETCH, 6, 'bone'), 'head')
top_ = fn(np.array(0.), np.array(pi / 2 - 1e-3))
m.add(lathe([(0, .02 * U), (.150 * U, .012 * U), (.160 * U, .040 * U), (.110 * U, .062 * U), (.060 * U, .075 * U), (0, .080 * U)], 28, 2, 180).move(*top_).paint(W1).use('bone'), 'head')
m.add(ring(.108 * U, .010 * U, 28, 8).move(0, 0, .064 * U).move(*top_).paint(CY).use(GL), 'head')


# the half mask: a grinning iron guardian, from the bridge of the nose to the chin
top = lambda x: -.040 - .105 * np.abs(x / .30) ** 1.9                       # upper and lower edge of the grin: the corners run far up
low = lambda x: .118 - .235 * np.abs(x / .30) ** 1.9
def iron(x, y):
    az, el = np.asarray(x, float) / .50, -.74 - np.asarray(y, float) / .52
    P = fn(az, el)
    x_, y_ = np.abs(np.asarray(x, float)), np.asarray(y, float)
    b = lambda a0, e0, sa, se, h: h * np.exp(-((np.abs(az) - a0) / sa) ** 2 - ((el - e0) / se) ** 2)
    h = .050 + b(0, -.38, .11, .14, .075) + b(0, -.50, .15, .075, .110) + b(.17, -.525, .080, .060, .060)      # bridge, tip and wings of the nose
    h = h + b(.62, -.42, .24, .12, .100) + b(.78, -.72, .16, .20, .034)                                          # cheeks pushed up by the grin
    h = h - b(.40, -.60, .09, .10, .030) + b(0, -1.14, .26, .10, .050)                                            # the fold beside the nose, the chin
    h = h - .042 * np.exp(-((y_ - (top(x_) + low(x_)) / 2) / .088) ** 4) * smoothstep(-x_, -.42, -.22)              # the mouth lies deep
    return P + unit(P - m.HC) * (h * U)[..., None]


IRON = dish(iron, .56, .270, 'head', .040, lambda y: ramp([(0, '#7d889b'), (.45, '#566072'), (1, '#39414f')], .5 + .5 * y), 0, 3.0, 96, 0,
            shape=lambda x, y: (x * (1 - .34 * smoothstep(y, -.02, .27)), y + .050 * (1 - np.minimum(np.abs(x) / .56, 1) ** 2) * smoothstep(y, -.10, .20)), out=lambda P: P - m.HC, inner=13)
g = m.parts[-1]
k_ = unit(g.v - m.HC)                                                   # light on what stands out, shade in the folds
az, el = np.arctan2(k_[:, 0], -k_[:, 1]), np.arcsin(k_[:, 2])
g.tint('#c3ccda', smoothstep(g.normals()[:, 2], .10, .85) * .70 * smoothstep(el, -.64, -.50))
g.tint('#171b24', np.exp(-((np.abs(az) - .36) / .10) ** 2 - ((el + .62) / .13) ** 2) * .55 + smoothstep(-g.normals()[:, 2], .15, .85) * .55)


x = np.linspace(-.29, .29, 27)
lips = np.vstack([np.stack([x, top(x)], 1), np.stack([x, low(x)], 1)[::-1][1:-1]])
lips = np.vstack([lips, lips[:1]])
XX, KK = np.meshgrid(np.linspace(-.285, .285, 105), np.linspace(.02, .98, 17))                                            # all teeth are one sheet: relief and colour
i_ = np.floor(XX / .072 + .5)
fx = np.abs(XX / .072 - i_) * 2                                         # 0 in the middle of a tooth, 1 in the gap
row = lambda a, b_: np.clip(1 - np.abs((KK - a) / (b_ - a) * 2 - 1) ** 5, 0, 1)
one = np.clip(1 - fx ** 4, 0, 1)
fang = np.clip(1 - (fx / np.clip(1.05 - .95 * np.clip((KK - .10) / .86, 0, 1) ** 1.5, .05, 1)) ** 4, 0, 1) * (KK < .96)
T_ = np.where(np.abs(i_) == 2, fang, np.maximum(one * row(0, .47), one * row(.53, 1)))
T_ = np.sqrt(T_) * smoothstep(-np.abs(XX), -.285, -.255)
P = iron(XX, top(XX) + (low(XX) - top(XX)) * KK)
P = P + unit(P - m.HC) * ((.040 + .026 * T_) * U)[..., None]
g = Geo(P.reshape(-1, 3), [(i * 105 + j, i * 105 + 105 + j, i * 105 + 106 + j, i * 105 + 1 + j) for i in range(16) for j in range(104)], sharp=180)
if (g.normals()[900] @ (g.v[900] - m.HC)) < 0:
    g.f = [f[::-1] for f in g.f]
g.paint('#05060a').tint('#a3aec0', smoothstep(T_.ravel(), .45, .80))
m.add(g.use('glow:#a3aec0'), 'head')                                    # polished silver that keeps its light under the brim
m.parts[-1].keep = True
P, N = IRON(lips[:, 0], lips[:, 1], np.full(len(lips), .006), True)
m.add(cord(P[:-1], N[:-1], .0085 * U, .9, True, None, '#7f8a9d', 8, 'bone'), 'head')                                           # rolled lips
for q_ in (1, -1):                                                       # laughing folds, and one bolt a side where the mask is fixed
    c = spline(np.array([(q_ * .115, -.115), (q_ * .215, -.140), (q_ * .325, -.175), (q_ * .372, -.085), (q_ * .310, .040)]), 7)
    P, N = IRON(c[:, 0], c[:, 1], np.zeros(len(c)), True)
    k_ = np.linspace(0, 1, len(c))
    m.add(cord(P, N, .012 * U * np.minimum(1, .2 + 5 * np.minimum(k_, 1 - k_)), .7, False, None, '#11141b', 6, 'bone'), 'head')
    bolt(IRON(q_ * .475, -.13, .004, True)[0], IRON(q_ * .475, -.13, 0, True)[1], .050, 'head', False)
H = m.HC
def bell(x, y):                                                         # the neck guard: one long bell behind and beside the head
    a = pi + x / .80
    q = np.clip((y + .30) / .60, 0, 1.1)
    r_ = .56 + .56 * q ** 1.25
    z_ = .10 - .50 * q ** .82 * 1 + (.17 * q + .02) * np.abs(x / 1.70) ** 3
    return H + A(0, .02, 0) * U + np.stack([sin(a) * r_, -cos(a) * r_ * .98, z_], -1) * U


GUARD = dish(bell, 1.70, .30, 'head', .046, lambda y: ramp([(0, W2), (.5, W2), (1, W1)], .5 + .5 * y), .070, 3.4, 104, .012, out=lambda P: (P - H) * [1, 1, 0] + UP * .5)
for y in (-.30, .22):
    GUARD.draw([(x, y) for x in np.linspace(-.80, .80, 13)], .0085, fine=3)
GUARD.draw([(x, .62) for x in np.linspace(-.80, .80, 13)], .0105, CY, GL, .003, .8, 3)
for q_ in (1, -1):
    bolt(GUARD(q_ * 1.52, -.09, .010)[0], GUARD(q_ * 1.52, -.09)[1], .066, 'head')
C0 = H + A(0, -.47, .27) * U                                             # crest: a broken crescent of light in a white socket
for q_ in (1, -1):
    for a0, a1, w0, w1 in ((9, 66, .070, .100), (73, 142, .096, .030)):
        a = np.radians((a0 + a1) / 2 + (a1 - a0) / 2 * sin(np.linspace(-pi / 2, pi / 2, 26)))
        R = .66
        P = C0 + A(0, -.03, R + .06) * U + np.stack([q_ * R * sin(a) * U, .10 * (1 - cos(a)) * U, -R * cos(a) * U], 1)
        k = .5 + .5 * sin(np.linspace(-pi / 2, pi / 2, 26))
        w = (w0 + (w1 - w0) * k) * np.sqrt(np.clip(1.0 - np.abs(2 * k - 1) ** 5, .02, 1)) * U
        g = sweep(P, FRONT, w, .038 * U * np.sqrt(np.clip(1.0 - np.abs(2 * k - 1) ** 5, .06, 1)), 0, 16, .008 * U)
        g.col[:, :3] = ramp([(0, CORE), (.55, CORE), (1, CY)], np.abs(g.u))
        m.add(g.use(GL), 'head')
        g = sweep(P + A(0, .034, 0) * U, FRONT, w * .66, .026 * U, 0, 12, 0, True, .9)
        m.add(g.paint(W1).tint(STEEL, smoothstep(np.abs(g.u), .75, .95) * .8).use('bone'), 'head')
g = petal(C0 + A(0, -.02, -.10) * U, UP - FRONT * .16, FRONT, .44 * U, .25 * U, 0, bud(16, .20, .6, .46, .10), .070 * U, -.10, 20, 0, .01)
m.add(tone(g, [(0, W1), (1, W2)], K1, STEEL, .12).use('bone'), 'head')
m.jewel((C0 + A(0, -.055, .08) * U, unit(FRONT + UP * .16), None), .062, CY, STEEL, 0, 1.35, 'head')
# a long dark cord of cables from the crown, with threads of light
kn = H + A(0, .36, .40) * U
kd = unit(A(0, 1, .55))
m.add(lathe([(.08 * U, -.05 * U), (.145 * U, -.05 * U), (.160 * U, .02 * U), (.140 * U, .10 * U), (.08 * U, .11 * U)], 28, 2, 180).aim(kn, kd, UP).paint(STEEL).use('metal'), 'head')
TP = [kn, kn + A(.04, .34, .10) * U, kn + A(.16, .84, -.12) * U, kn + A(.36, 1.12, -.90) * U, kn + A(.42, 1.16, -1.85) * U, kn + A(.66, 1.46, -2.60) * U]
m._tail('tail', TP, .19 * U, ('#171a22', '#5a6476', '#e3e9f3'), 4, 7)

m.gorget((W0, W2), 1, None, high=139.8, wide=1.04, point=0)
m.shell(lambda c: lo(c.z - 124.0, 138.6 - c.z, c.trunk + 1.2), .036, lambda c: lacquer(c, 118, 139), STEEL, trim_r=.010, mat='bone', relax=10)      # one yoke over collar bones and back


# ---------------------------------------------------------------- body: a smooth white cuirass with lines of light
bust = lambda c: 128.4 - c.z - .15 * np.maximum(c.ax - 9, 0) ** 1.3
m.shell(lambda c: lo(c.z - 109.5 - .16 * np.maximum(9 - c.ax, 0) ** 1.25 * (c.y < 2), bust(c), c.trunk + 1), .062, lambda c: lacquer(c, 104, 131), STEEL, trim_r=.015, mat='bone', relax=12)
m.shell(lambda c: lo(c.z - 96.0, 112.0 - c.z, c.trunk + 2), .040, lambda c: lacquer(c, 93, 114), None, mat='bone', relax=8)      # one smooth waist
for z_ in (100.2, 104.6):
    m.seam(lambda c, z_=z_: c.z - z_, lambda c: c.trunk + 2, .041, ETCH, .0085, 'bone', flat=.4)
for q_ in (1, -1):                                                       # circuit lines: they fall from the shoulders into one spine of light
    m.draw([(q_ * 9.2, 126.4), (q_ * 8.2, 123.2), (q_ * 4.4, 118.6), (q_ * 1.5, 115.0), (q_ * 1.5, 111.0)], off=.082, r=.0095, col=CY, mat=GL, taper=False)
    m.draw([(q_ * 9.2, 126.2), (q_ * 8.4, 121), (q_ * 4.2, 116.5), (q_ * 2.6, 111.5)], back=True, off=.084, r=.0095, col=CY, mat=GL, taper=False)
m.draw([(-12.2, 113.6), (-8, 112.6), (-3.0, 112.3), (3.0, 112.3), (8, 112.6), (12.2, 113.6)], off=.060, r=.0085, col=ETCH, mat='bone')      # engraved: under the ribs, along the collar
m.draw([(-8, 114.2), (0, 113.6), (8, 114.2)], back=True, off=.060, r=.0085, col=ETCH, mat='bone')
p, nn, w = m.spot(0, 123.6)
m.jewel((p + nn * .066 * U, unit(nn + A(0, 0, .1)), w), .060, CY, STEEL, 0, 1.0)
bp = m.torso(pi, 123.0, .10 * U)                                         # the core between the shoulder blades: the back is what the player sees
bolt(bp, A(0, 1, .10), .20, 'chest')
m.jewel((bp + A(0, .055, 0) * U, unit(A(0, 1, .1)), None), .070, CY, STEEL, 0, 1.0, 'chest')

# ---------------------------------------------------------------- right arm: wide layered shoulder guard, armoured sleeve
LE, RI = A(1, 0, 0), A(-1, 0, 0)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    s_ = m.P['shoulder'] * [q_, 1, 1]
    big = q_ < 0                                                         # the sword side carries the big guard, the machine arm a light one
    kr, ln, hx = (1.0, .62, .60) if big else (.90, .46, .52)
    arch = [(-.27, .30), (-.02, .405), (.27, .31), (.445, .06), (.515, -.24), (.560, -.62)]      # its section: out over the shoulder and down
    ac = spline(np.array(arch) * [kr, 1], 12)
    al_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ac, axis=0), axis=1))])

    def cap(x, y, s_=s_, q_=q_, ac=ac, al_=al_, kr=kr, ln=ln):
        u = (np.asarray(y) + ln) / (2 * ln) * (al_[-1] if big else al_[-1] * .80)
        th = np.asarray(x) / (.47 * kr)
        px, pz = np.interp(u, al_, ac[:, 0]), np.interp(u, al_, ac[:, 1])
        k_ = 1 - .72 * (1 - cos(th))                                     # it closes round the arm in front and behind
        return s_ + np.stack([q_ * (px * k_ + .02), -sin(th) * .455 * kr, pz * (1 - .30 * (1 - cos(th)) * (pz > 0))], -1) * U
    PAD = dish(cap, hx, ln, 'upper' + n_, .050, None, .070, 3.0, 66, .014, out=lambda P, s_=s_: P - s_ + UP * .1 * U)
    for y in ((.02, .34) if big else (.12,)):
        PAD.draw([(x, y) for x in np.linspace(-.80, .80, 9)], .0085, fine=3)
    for x_ in (-.42, .42):                                               # silver lacing, one pair of cords a plate
        PAD.draw([(x_, -.22 if big else -.12), (x_, .50)], .0150, STEEL, 'metal', .003, .8, 7)
    PAD.draw([(x, .66) for x in np.linspace(-.78, .78, 9)], .0105, CY, GL, .003, .8, 3)
    bolt(PAD(0, -.40 * ln, .006)[0], PAD(0, -.40 * ln)[1], .125, 'upper' + n_)
R_ = lambda c: -c.x                                                      # her right side only
m.shell(lambda c: lo((c.up - .52) * 29, (.90 - c.up) * 29, c.arm + 1.5, R_(c)), .032, lambda c: lacquer(c, 104, 130), None, mat='bone')
m.shell(lambda c: lo((c.fo - .14) * 24, (.96 - c.fo) * 24, c.arm, R_(c)), .042, lambda c: ramp([(0, W2), (1, W0)], c.fo), STEEL, mat='bone', trim_r=.013, lift=lambda c: .045 * smoothstep(c.fo, .75, .25))
o = m.limb('fore.R', np.array([.60]), np.array([-.2]), np.array([.066 * U]))[0]

# ---------------------------------------------------------------- left arm: a machine, dark core and white segments
L_ = lambda c: c.x
m.shell(lambda c: lo((c.up - .30) * 29, (.94 - c.up) * 29, c.arm + 1.5, L_(c)), .020, lambda c: ramp([(0, MID2), (1, MID)], c.up), None, mat='metal')
m.shell(lambda c: lo((c.fo - .04) * 24, (1.02 - c.fo) * 24, c.arm, L_(c)), .020, lambda c: ramp([(0, MID2), (1, MID)], c.fo), None, mat='metal')
for a, b, nm in ((.46, .84, 'up'), (.17, .90, 'fo')):
    k_ = 29 if nm == 'up' else 24
    m.shell(lambda c, a=a, b=b, nm=nm, k_=k_: lo((c[nm] - a) * k_, (b - c[nm]) * k_, c.arm + 1, L_(c)), .060, lambda c, nm=nm: ramp([(0, W2), (1, W1)], c[nm]), CY, mat='bone', trim_r=.011, trim_mat=GL)
e_, w_, u_ = m.P['elbow'], m.P['wrist'], m.P['shoulder']
m.seam(lambda c: (c.fo - .52) * 24, lambda c: lo(c.arm + 1, L_(c)), .061, ETCH, .0085, 'bone', flat=.4)
ed = unit(np.cross(unit(e_ - u_), unit(w_ - e_) + A(.01, 0, 0)))
for s_ in (1, -1):
    bolt(e_ + ed * s_ * .155 * U, ed * s_, .125, 'fore.L')

# ---------------------------------------------------------------- legs
m.shell(lambda c: lo((c.th - .28) * 40, (.86 - c.th) * 40, c.leg + 2, -c.y + 5), .036, lambda c: ramp([(0, W2), (1, W0)], c.th), STEEL, mat='bone', trim_r=.013)
m.shoes(W1, MID, shaft=.62, trim=None)
m.shell(lambda c: lo((c.sh - .05) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.90 - c.sh) * 37, c.leg), .056, lambda c: ramp([(0, W2), (1, W0)], c.sh), STEEL, mat='bone', trim_r=.014)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.04]), np.array([0.]), np.array([.075 * U]))[0]
    knee = lambda x, y, o=o: o + np.stack([.19 * sin(x / .19), -.035 - .125 * cos(x / .19) * (1 - .55 * (y / .26) ** 2) + .115, -y + .02], -1) * U
    KN = dish(knee, .235, .255, 'shin' + n_, .044, None, .055, 2.5, 44, .020, out=lambda P, o=o: P - o - (0, .15 * U, 0))      # a round knee
    bolt(KN(0, 0, .018)[0], KN(0, 0)[1], .078, 'shin' + n_)
    P = np.array([m.limb('shin' + n_, np.array([t]), np.array([0.]), np.array([.075 * U]))[0] for t in np.linspace(.26, .84, 12)])
    m.add(cord(P, FRONT, .0095 * U, .8, False, None, CY, 6, GL), 'shin' + n_)

# ---------------------------------------------------------------- split armoured skirts over a long divided coat
CL, CF = 3.45, .95
m.skirt(100.5, CL, CF, gap=1.25, pleats=7, seg=66, col=(W0, W2), inside=MID, off=.06, deep=.040, trim=STEEL, nb=12,
        hem=lambda a: (.86 + .16 * float(smoothstep(abs(a), 1.0, 2.4))) * (1 - .12 * float(smoothstep(abs(a), 2.75, 3.1))))
hc = A(0, m.J['hips'][1] * m.S, m.M(A(0, 0, 1.0))[2])
for aa, hw_, ln in ((.62, .27, 1.32), (-.62, .27, 1.32), (1.50, .40, 1.56), (-1.50, .40, 1.56), (2.56, .43, 1.76), (-2.56, .43, 1.76)):
    b = int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12                  # one long curved plate each; it rides on the coat, wherever that swings
    r0 = float(np.linalg.norm((m.torso(np.array([aa]), 100.5, np.array([.0]))[0] - hc)[:2])) / U
    rm = r0 + .115 + CF * .45

    def tas(x, y, aa=aa, ln=ln, r0=r0, rm=rm):
        d = np.asarray(y) + ln / 2 + .06
        r_ = r0 + .125 + CF * 1.06 * (1 - (1 - np.clip(d, 0, 9) / CL / 1.3) ** 1.7)
        a = aa + np.asarray(x) / rm
        return hc + np.stack([sin(a) * r_, -cos(a) * r_ * .97, .06 - d], -1) * U

    def wt(y, b=b, ln=ln):
        k_ = smoothstep(((y + 1) * ln / 2 + .06) / CL, .30, .50)
        return {f'sk{b}': 1 - k_, f'sk{b}b': k_}
    TA = dish(tas, hw_ * rm, ln / 2, None, .048, None, .070, 3.6, 64, .022, shape=lambda x, y, ln=ln: (x * (1 + .10 * y / ln), y), out=lambda P: (P - hc) * [1, 1, 0], weights=wt, rim_=.80 if abs(aa) > 2 else 0)
    for y in (-.36, .10):
        TA.draw([(x, y + .035 * (1 - x * x)) for x in np.linspace(-.76, .76, 7)], .0085, fine=3)
    for x_ in (-.40, .40):
        TA.draw([(x_, -.52), (x_, .44)], .0150, STEEL, 'metal', .003, .8, 9)
    TA.draw([(x, .60 + .035 * (1 - x * x)) for x in np.linspace(-.72, .72, 7)], .0105, CY, GL, .003, .8, 3)
# his crest on the back of the coat: a crescent and an upright blade in a ring of nine strokes, one for every time he drew
coat = next(g for g in m.parts if g.w[0] == 'map' and 'sk6b' in g.w[1] and len(g.f) > 1000)
tree_ = human.BVHTree.FromPolygons([tuple(v) for v in coat.v], coat.f)
near_ = human.KDTree(len(coat.v))
for i, x in enumerate(coat.v):
    near_.insert(x, i)
near_.balance()
C_ = hc + A(0, 0, .06 - 2.42) * U


def stitch(pts, r, fine=8):
    """A silver line pressed into the cloth through (x, z) in heads about the crest's middle; it swings with the coat."""
    c = spline(np.asarray(pts, float), fine) if len(pts) > 2 else np.linspace(pts[0], pts[1], fine)
    P, N = [], []
    for x, z in c:
        h = tree_.ray_cast(Vector(C_ + A(-x, 4, z) * U), Vector((0, -1, 0)))
        P.append(h[0]); N.append(h[1])
    P, N = np.array(P), np.array(N)
    N = N * np.sign(N[:, 1:2])
    k = np.linspace(0, 1, len(c))
    w = np.sin(np.pi * np.clip(k, .04, .96)) ** .6 if np.ndim(r) == 0 else 1
    l_ = cord(P + N * .003 * U, N, r * U * w, .45, False, None, STEEL, 8, 'bone')
    j = [near_.find(p)[1] for p in P]
    j = np.concatenate([np.repeat(j, 8), [j[0], j[-1]]])
    l_.w = ('map', {b: np.broadcast_to(x, len(coat.v))[j] for b, x in coat.w[1].items()}, 0)
    m.add(l_)


for i in range(9):
    a = np.radians(90 + 40 * i + np.linspace(-14, 14, 5))
    stitch(np.stack([.40 * cos(a), .40 * sin(a)], 1), .025, 4)
a = np.radians(np.linspace(-200, 20, 11))
stitch(np.stack([.215 * cos(a), .015 + .215 * sin(a)], 1), .040, 4)
stitch([(0, .27), (.006, .06), (0, -.29)], .021, 10)
m.belt(101.4, .15, .080, MID, STEEL, thick=.036)
f_ = m.torso(np.zeros(1), 101.4, np.array([.135 * U]))[0]
bolt(f_, FRONT, .155, 'hips')
m.panel(0, 99.0, 2.05, .46, (K1, K2), CY, off=.125, tip=.25, flare=.05, inside=MID, emblem=lambda u, q: smoothstep(np.abs(np.abs(u) - .45 * (q > .35) - .0), .07, .03) * (q > .12) * (q < .80) * .9)

# ---------------------------------------------------------------- the sheath on his left hip: long, white, one line of light
MO = hc + A(.80, -.52, .16) * U                                          # its mouth
SD = unit(A(.20, .92, -.30))                                             # and where it runs
SN = unit(np.cross(SD, A(1, 0, 0)))                                      # the edge looks up
LS = 5.6
q = np.linspace(0, 1, 40)
bow = lambda q: -.26 * (q * (1 - q)) * 4 * .5
SP = MO + np.outer(q * LS * U, SD) + np.outer(bow(q) * U, SN)
g = sweep(SP, np.cross(SD, SN), .098 * U * (1 - .16 * q) * np.sqrt(np.clip(1.01 - q ** 40, .05, 1)), .064 * U * (1 - .10 * q), 0, 24, 0, True, 1.0)
g.col[:, :3] = ramp([(0, W2), (.7, W1), (1, W0)], g.t)
g.tint(K2, smoothstep(g.t, .845, .850) + smoothstep(g.t, .060, .055))
m.bone('sheath', MO, MO + SD * .5 * U, 'hips')
m.add(g.use('bone'), 'sheath')
TT, SS, NN = frame_along(SP, np.cross(SD, SN))
for s_ in (1, -1):
    m.add(cord(SP[4:33] + NN[4:33] * s_ * .062 * U, NN * s_ if False else NN[4:33] * s_, .0115 * U, .8, False, None, CY, 6, GL), 'sheath')
for t_, r_ in ((.012, 1.16), (.060, 1.14), (.27, 1.12), (.845, 1.10), (.985, 1.0)):
    i = int(t_ * 39)
    a = np.linspace(0, 2 * pi, 28, endpoint=False)
    P = SP[i] + np.outer(cos(a) * .098 * U * (1 - .16 * t_) * r_, SS[i]) + np.outer(sin(a) * .066 * U * r_, NN[i])
    m.add(cord(P, P - SP[i], .020 * U, .9, True, None, STEEL), 'sheath')
for t_ in (.075, .255):                                                 # the cords that tie it to the belt
    i = int(t_ * 39)
    e = m.torso(np.array([1.25 if t_ < .1 else 2.0]), 101.0, np.array([.12 * U]))[0]
    m.add(rod([SP[i], (SP[i] + e) / 2 - UP * .10 * U, e], .022 * U, 10, 5).paint(STEEL).use('cloth'), 'sheath')

# ---------------------------------------------------------------- the sword, built along the grip of the right hand
g_, ax, pn = m.grip[-1]
side = unit(np.cross(ax, pn))
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
m.bone('sword', B(0, 0, 0), B(0, 0, .3), 'hand.R')
m.bone('blade', B(0, 0, .30), B(0, 0, 1.2), 'sword')
z = np.linspace(0, 1, 24)
hp_ = np.array([B(0, 0, -.62 + .90 * t) for t in z])
g = sweep(hp_, pn, .046 * U, .036 * U, 0, 16)
m.add(g.paint(K1).use('cloth'), 'sword')
for k in range(9):                                                      # the wrap: dark diamonds
    zz = -.54 + .088 * k
    for s_ in (1, -1):
        P = np.array([B(.052 * sin(t) * 1.0, s_ * .040 * cos(t) ** 1 if False else s_ * (.038 * abs(cos(t)) + .004), zz + s_ * .044 * sin(t)) for t in np.linspace(-pi / 2, pi / 2, 9)])
        m.add(cord(P, pn * s_, .0135 * U, .7, False, None, STEEL, 6, 'cloth'), 'sword')
m.add(lathe([(0, -.06 * U), (.055 * U, -.05 * U), (.060 * U, .03 * U), (0, .04 * U)], 24, 3, 180).aim(B(0, 0, -.64), ax, side).paint(STEEL).use('metal'), 'sword')
# a guard with six soft corners
rr = lambda t: .158 * (1 + .035 * np.cos(6 * t))
t = np.linspace(0, 2 * pi, 48, endpoint=False)
rows = [np.array([B(rr(x) * k * cos(x), rr(x) * k * sin(x), zz) for x in t]) for k, zz in ((.35, .272), (.92, .272), (1.0, .290), (.92, .308), (.35, .308))]
m.add(rings(rows, True).paint(W1).use('bone'), 'sword')
m.add(cord(np.array([B(rr(x) * 1.0 * cos(x), rr(x) * sin(x), .290) for x in t]), ax, .012 * U, 1, True, None, CY, 6, GL), 'sword')
LB = 5.0
z = np.linspace(0, 1, 40)
bp_ = np.array([B(-.24 * q * q, 0, .30 + LB * q) for q in z])
tip = np.sqrt(np.clip(1 - np.clip((z - .90) / .102, 0, 1) ** 2, .004, 1))
bl = sweep(bp_ + side * 0, pn, .072 * U * (1 - .20 * z) * tip, .020 * U * np.maximum(tip, .15), 0, 16, 0, True, 1)
ed_ = 1 if frame_along(bp_, pn)[1][5] @ side > 0 else -1
bl.col[:, :3] = ramp([(0, '#6f7c94'), (.42, '#dfe7f2'), (1, '#ffffff')], .5 + .5 * bl.u * ed_)
m.add(bl.use('bone'), 'blade')
TB, SB, NB = frame_along(bp_, pn)
e = bp_ + SB * (ed_ * .066 * U * (1 - .20 * z) * tip)[:, None]            # the edge of light
m.add(cord(e, NB, .019 * U * np.maximum(tip, .25), 1, False, None, CORE, 8, GL), 'blade')
e2 = bp_ + SB * (ed_ * .030 * U * (1 - .20 * z) * tip)[:, None]
for s_ in (1, -1):
    m.add(cord(e2[2:36] + NB[2:36] * s_ * .0185 * U, NB[2:36] * s_, .0060 * U, .8, False, None, CY, 6, GL), 'blade')


# ---------------------------------------------------------------- posture
mouth = lambda p: np.array(m._D(p, 'hips') @ Vector(MO))
hipdir = lambda p, d: np.array(m._D(p, 'hips').to_3x3() @ Vector(d))


def saya(p):
    """The left hand holds the sheath just behind its mouth."""
    d = hipdir(p, SD)
    m.hold(p, 1, mouth(p) + d * .34 * U + A(.02, 0, .02) * U, -d, (0, 0, -1), (.9, .7, -.3))
    return p


# ---------------------------------------------------------------- where the sword lives
E0 = side * ed_                                                          # the edge
fr3 = lambda x, y: Matrix([list(x), list(y), list(np.cross(x, y))]).transposed()
WS = (fr3(SD, SN) @ fr3(ax, unit(E0 - ax * (E0 @ ax))).transposed()).to_quaternion()   # hand rest -> lying in the sheath
B0 = B(0, 0, 0)
HILT = MO - np.array(WS @ Vector(ax)) * .285 * U                          # where the grip sits while the sword sleeps


def hilt(p, pole=(-.7, .3, -.7)):
    """The right hand lies on the hilt, the left holds the sheath."""
    saya(p)
    al = hipdir(p, SD)
    m.hold(p, -1, np.array(m._D(p, 'hips') @ Vector(HILT)), al, np.array(m._D(p, 'hips').to_quaternion() @ (WS @ Vector(pn))), pole)
    return p


def sword(sleep, edge=lambda f: 0.0):
    """Live touch: sleep(f) 1 = in the sheath, 0 = in the hand; edge(f) = how much of the blade is out (0..1)."""
    def live(a, f):
        if sleep(f) > .5:
            D = a.d('sheath')
            W = D.to_quaternion() @ WS
            a.put('sword', D @ Vector(HILT), W)
        a._set('blade', None, None, (1, max(edge(f), .001), 1) if edge(f) > .01 else .001)
    return live


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


ORG = A(0, -.55, 1.52)                                                   # the cut turns about this point
for n, R, w, z_, al in (('fx_cut', 2.75, .62, 0, .97), ('fx_cut2', 2.35, .16, .10, .9), ('fx_cut3', 3.02, .10, -.08, .9)):
    fxb(n, ORG)
    m.add(crescent(R, -80, 80, w, ('#ffffff', '#a6f4ff', '#1b9be8'), 72, al).rot(0, 0, 180).move(*(ORG + UP * z_)), n)
HITP = A(0, -3.45, 1.50)
fxb('fx_line', HITP)                                                     # one long line of light where it lands
for r, w, c, al in ((1.9, .060, '#59dcff', .55), (1.7, .022, '#ffffff', 1)):
    a = np.linspace(-1, 1, 41)
    v = np.concatenate([np.stack([a * r, 0 * a, w * (1 - a * a)], 1), np.stack([a * r, 0 * a, -w * (1 - a * a)], 1)])
    f = [(j, j + 1, 42 + j, 41 + j) for j in range(40)]
    m.add(Geo(v, f, np.tile([*rgb(c), al], (82, 1)), 'fx', 180).aim(HITP, unit(A(.12, 0, 1)), A(0, 1, 0)), 'fx_line')
fxb('fx_flash', HITP)
m.add(star(.95, 4, .10, '#ffffff', '#7fe9ff').aim(HITP + A(0, -.05, .05), (0, -.45, .9), UP), 'fx_flash')


def hexa(R, rim=.10, c='#8feaff', al=.30, edge='#ffffff', bow=0.0):
    """A six-sided pane with a bright border, looking along +Z."""
    a = np.radians(np.arange(6) * 60 + 30)
    d = np.stack([cos(a), sin(a), 0 * a], 1)
    v = np.vstack([[0, 0, 0], d * R * (1 - rim), d * R * (1 - rim), d * R])
    k = np.vstack([[*rgb(c), al * .35], np.tile([*rgb(c), al], (6, 1)), np.tile([*rgb(edge), .95], (6, 1)), np.tile([*rgb(CY), .95], (6, 1))])
    f = [(0, 1 + i, 1 + (i + 1) % 6) for i in range(6)] + [(7 + i, 13 + i, 13 + (i + 1) % 6, 7 + (i + 1) % 6) for i in range(6)]
    return Geo(v, f, k, 'fx', 180)


FLY = []
for i in range(9):                                                      # white splinters: small panes that fly from the cut
    n = fxb(f'fx_bit{i}', HITP)
    a = 2 * pi * i / 9 + .2
    FLY.append(unit(A(cos(a) * 1.1, -.35 + .3 * (i % 3), sin(a) * .7 + .25)))
    m.add(hexa(.085 + .03 * (i % 3), .30, '#dffaff', .9).aim(HITP, unit(A(.3 * cos(a), -.5, .8)), UP), n)
GC = A(0, -1.02, 1.42)                                                   # the white screen: nineteen panes on a curved wall
HR = .335
for i, (u, v_) in enumerate([(u, v_) for u in range(-2, 3) for v_ in range(-2, 3) if abs(u + v_) <= 2]):
    k = max(abs(u), abs(v_), abs(u + v_))
    n = f'fx_hex{k}'
    if n not in m.bones:
        fxb(n, GC)
    x, z_ = math.sqrt(3) * (u + v_ / 2) * HR, 1.5 * v_ * HR
    an = x / 1.7
    o = GC + A(1.7 * sin(an), 1.7 * (1 - cos(an)) + .10 * z_ * z_, z_)
    m.add(hexa(HR * .955, .085, al=.34).aim(o, unit(A(sin(an), -cos(an), .22 * z_)), UP), n)
fxb('fx_ripple', GC + A(0, -.06, .05))
m.add(disc_ring(1.0, .15, 72, '#ffffff', '#59dcff', 1, 0).aim(GC + A(0, -.06, .05), FRONT, UP), 'fx_ripple')
m.add(star(.55, 6, .16, '#ffffff', '#a6f4ff').aim(GC + A(0, -.09, .05), FRONT + UP * .5, UP), 'fx_ripple')

# ---------------------------------------------------------------- posture and moves
smooth_ = lambda f, a, b: float(smoothstep(np.array(float(f)), a, b)) if b > a else 1 - float(smoothstep(np.array(float(f)), b, a))


def rest(turn=-8, lift=0.0, chest=(0, 4, 8), head=6):
    p = saya(m.stand(1, turn, 1.10, head))
    p['chest'] = chest
    p['hips']['loc'] = tuple(np.array(p['hips']['loc']) + A(0, 0, lift * U))
    m.place(p, 'arm.R', np.array(m._D(p, 'chest') @ Vector(m.P['shoulder'] * [-1, 1, 1])) + A(-.74, -.42, -1.90) * U, (-.8, .9, -.1))
    p['hand.R'] = (-10, -6, 0)
    return saya(p)


READY = rest()
m.stance(READY)
BREATH = rest(-6, .022, (-2, 4, 9), 3)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 76), sword(lambda f: 1), loop=True, step=3)

ATT, HIT = 78, 36
COIL = hilt(m.fight(-1, .62, 1.05, 34, 16, (0, .05)))
STILL = hilt(m.fight(-1, .74, 1.08, 38, 19, (0, .10)))


def cut(at, tip, hand, turn=-25, lean=12, deep=.85, palm=(0, 0, -1), left=None):
    p = m.fight(-1, deep, 1.35, turn, lean, at)
    m.hold(p, -1, hand, tip, palm, (-.6, .5, -.8))
    if left is None:
        saya(p)
    else:
        m.place(p, 'arm.L', left, (.8, .6, -.5))
    return p


OUT = cut((0, -1.0), (.80, -.62, .02), A(.10, -1.12, 1.30), 20)
THRU = cut((0, -1.55), (-.45, -.90, .03), A(-.32, -1.72, 1.44), -12)
END = cut((0, -1.65), (-.98, .05, .16), A(-.98, -1.12, 1.52), -30, 13)
HOLD = cut((0, -1.68), (-.97, .10, .19), A(-1.00, -1.06, 1.50), -32, 14)
BACK = cut((0, -.55), (-.60, -.70, -.35), A(-.62, -.80, 1.25), 0, 6, .40, (.3, -.2, -1))
HOME = hilt(m.fight(-1, .22, .75, 24, 6, (0, -.10)))
K = m.blink({}, 30, 64)
show(K, 'fx_cut', (HIT - 3, .55, (0, 0, 0), (0, 0, 55)), (HIT, 1.0, (0, 0, 0), (0, 4, 0)), (HIT + 4, 1.06, (0, -.06, 0), (0, 5, -14)), (HIT + 9, (1.10, 1.10, .3), (0, -.12, 0), (0, 5, -24)), (HIT + 10, 0, (0, -.12, 0), (0, 5, -26)))
show(K, 'fx_cut2', (HIT - 1, .8, (0, 0, 0), (0, 0, 30)), (HIT + 3, 1.05, (0, 0, 0), (0, -6, -6)), (HIT + 11, 1.15, (0, -.1, 0), (0, -6, -30)))
show(K, 'fx_cut3', (HIT, .85, (0, 0, 0), (0, 0, 20)), (HIT + 4, 1.03, (0, 0, 0), (0, 8, -10)), (HIT + 12, 1.14, (0, -.1, 0), (0, 8, -34)))
show(K, 'fx_line', (HIT - 1, (.2, 1, 1)), (HIT + 2, (1.1, 1, 1.3)), (HIT + 7, (1.25, 1, .7)), (HIT + 11, (1.35, 1, .05)))
show(K, 'fx_flash', (HIT, .5), (HIT + 2, 1.25), (HIT + 5, .9, (0, 0, 0), (0, 0, 14)), (HIT + 9, 0, (0, 0, 0), (0, 0, 30)))
for i, d in enumerate(FLY):
    r = .95 + .35 * (i % 3)
    show(K, f'fx_bit{i}', (HIT + 1, .6, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.25, tuple(d * .8 * r), (60, 30 * i, 40)), (HIT + 16, 1.0, tuple(d * 1.15 * r - A(0, 0, .10)), (130, 40 * i, 90)), (HIT + 23, 0, tuple(d * 1.3 * r - A(0, 0, .35)), (200, 50 * i, 140)))
m.play('attack', ATT, {11: COIL, 17: STILL, 31: STILL, 33: OUT, 35: THRU, HIT + 1: END, HIT + 14: HOLD, 58: BACK, 67: HOME, 71: HOME}, K,
       sword(lambda f: float(f <= 31 or f >= 67), lambda f: smooth_(f, 30, 33) * smooth_(f, 67, 61)), hit=HIT)

DEF, GA, GB = 66, 16, 48
GRAB = hilt(m.fight(-1, .30, .85, 28, 8, (0, .05)))


def guard(at, z_=1.30, y=-.74, lean=6):
    """The blade upright before him, the machine hand open behind it."""
    p = m.fight(-1, .50, 1.05, 22, lean, at)
    m.hold(p, -1, A(-.04, y, z_ - .06), (.10, -.10, 1), (.25, 1, 0), (-.9, .1, -.7))
    m.hold(p, 1, A(.03, y + .10, z_ + .56), (-1, .1, .35), (0, -1, 0), (.9, .3, -.6))
    return p


UPR, PUSH = guard((0, .05)), guard((0, .28), 1.27, -.62, 11)
K = m.blink({}, 30, 58, shut=.35)
for k in range(3):
    t = 2 * k
    show(K, f'fx_hex{k}', (GA - 5 + t, .2, (0, .3, 0)), (GA + t, 1.05, (0, 0, 0)), (GA + 3 + t, 1.0), (28, .97, (0, .05, 0)), (32, 1.04, (0, .10, 0)), (36, 1.0, (0, 0, 0)), (GB - t, 1.0, (0, 0, 0)), (GB + 6 - t, 0, (0, .25, 0)))
show(K, 'fx_ripple', (27, .2), (30, 1.0), (34, 1.5), (37, 0))
m.play('defend', DEF, {8: GRAB, 14: UPR, 26: UPR, 30: PUSH, 36: UPR, GB: UPR, 58: GRAB}, K,
       sword(lambda f: float(f <= 8 or f >= 58), lambda f: smooth_(f, 8, 12) * smooth_(f, 57, 52)), guard=(GA, GB))

# summon: he kneels with bowed head, rises, one arc of light to clear the air, the blade stands for a breath and goes home
KNEEL = hilt(m.fight(-1, 1.02, .82, 26, 20, (0, .10)))
KNEEL['head'], KNEEL['neck'] = (16, 0, -8), (10, 0, -6)
hilt(KNEEL)
RISE = hilt(m.fight(-1, .30, .80, 30, 6, (0, 0)))
SWEEP = cut((0, -.05), (-.86, -.30, .42), A(-.86, -.52, 1.62), -14, 2, .22)
SALUTE = cut((0, .0), (.06, -.20, 1), A(-.30, -.66, 1.34), 4, 0, .10, (.2, 1, 0))
SUM = 60
K = {0: {'eye.L': dict(scale=(1, .10, 1)), 'eye.R': dict(scale=(1, .10, 1))}, 9: {'eye.L': dict(scale=(1, .10, 1)), 'eye.R': dict(scale=(1, .10, 1))}, 14: {'eye.L': dict(scale=(1, 1.25, 1)), 'eye.R': dict(scale=(1, 1.25, 1))}, 20: {'eye.L': dict(scale=1), 'eye.R': dict(scale=1)}}
show(K, 'fx_cut2', (22, .45, (0, 0, .1), (0, -14, 40)), (26, .70, (0, 0, .1), (0, -14, 0)), (33, .78, (0, 0, .1), (0, -14, -26)))
show(K, 'fx_cut3', (23, .42, (0, 0, .1), (0, -14, 30)), (27, .62, (0, 0, .1), (0, -14, -6)), (35, .72, (0, 0, .1), (0, -14, -34)))
m.play('summon', SUM, {0: KNEEL, 11: KNEEL, 20: RISE, 25: SWEEP, 29: SWEEP, 37: SALUTE, 43: SALUTE, 51: hilt(rest()), SUM: READY}, K,
       sword(lambda f: float(f <= 21 or f >= 51), lambda f: smooth_(f, 21, 24) * smooth_(f, 51, 46)))

def thin():
    """The kit cuts its garments very finely; the big calm forms keep their curve with fewer triangles."""
    m._dress()
    for f in m._forms:
        f._dress()
    for g in m.parts:
        k = sum(len(f) - 2 for f in g.f)
        if g.fx or g.mat == 'hair' or k < 300 or getattr(g, 'keep', False):
            continue
        v0, w0 = g.v.copy(), g.w
        if g.mat == 'bone' and w0[0] == 'map' and 1200 < k < 3000 and set(w0[1]) >= {'chest', 'spine'}:
            continue                                                    # breast, waist and yoke keep their clean borders
        g.decimate(int(k * (.45 if k > 9000 else .62 if k > 3000 else .82)))
        if w0[0] == 'map':
            kd = human.KDTree(len(v0))
            for i, x in enumerate(v0):
                kd.insert(x, i)
            kd.balance()
            i = [kd.find(x)[1] for x in g.v]
            g.w = ('map', {b: np.broadcast_to(x, len(v0))[i] for b, x in w0[1].items()}, 0)


if __name__ == '__main__':
    thin()
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 5), ('body', 155, 25), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='attack', frame=59, yaw=22, pitch=-3, zoom=1.17, shift=(-.085, 0)), ao=0 if '--draft' in sys.argv else .4, ao_tint='#20242e', soft=1)
