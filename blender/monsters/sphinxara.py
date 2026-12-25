"""Sphinxara, the sphinx of the causeway: a lion of sandstone under a cloth of inlaid feathers, a golden mask in the royal striped cloth, two great wings."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *
from forge import _stitch

m = Quad('sphinxara', 'Sphinxara, Riddle of the Causeway', deck='Egypt', role='boss', attribute='EARTH', type='Beast', level=7, atk=2700, defense=2600, accent='#ffc63a', range='melee', reach=3.6,
         lore='She has only one riddle, and the answer has been worn off the wall for a thousand years. She still remembers it. Nobody has asked.')
HD = A(0, -1.02, 2.42)                                                      # the middle of the mask
m.frame((0, .82, 1.42), (0, -.50, 1.56), (0, -.80, 1.86), (0, -.95, 2.22), (0, -.95, 2.85),
        ((.27, -.58, 1.42), (.30, -.40, .86), (.285, -.56, .26), (.285, -.76, .0)), ((.26, .82, 1.32), (.34, .52, .82), (.31, 1.10, .44), (.30, .88, .0)),
        [(0, 1.10, 1.48), (0, 1.48, 1.40), (0, 1.84, 1.24), (0, 2.14, 1.34), (0, 2.30, 1.66), (0, 2.26, 1.98)])
body = m.hull([(-.95, 1.60, .10, .14), (-.80, 1.60, .27, .36), (-.46, 1.52, .35, .44), (.0, 1.45, .32, .36), (.44, 1.42, .295, .315), (.84, 1.40, .32, .345), (1.12, 1.42, .16, .19)],
              (.205, .145, .108, .165), (.29, .175, .098, .160), neck=[((0, -.56, 1.70), .32), ((0, -.80, 1.96), .255), ((0, -.94, 2.24), .20)], voxel=.036, smooth=7, tris=17000)


def lion(t):
    x, y, z = t.wx, t.wy, t.wz
    ax = np.abs(x)
    stone(t, np.clip(.10 + z * .36 + .22 * t.n[:, 2], 0, 1), .6)
    # the lines a sculptor cuts: shoulder and haunch, three ribs
    for p, w in (([(-.86, 1.05), (-.62, 1.24), (-.32, 1.12), (-.20, .82)], .032), ([(.36, .80), (.34, 1.14), (.56, 1.44), (.88, 1.56)], .032),
                 ([(-.06, 1.14), (.0, 1.02), (.08, .98)], .022), ([(.10, 1.17), (.16, 1.05), (.24, 1.01)], .022)):
        l = t.line(p, w, 'side', soft=.008, taper=.8)
        t.shade(.55, l, '#7a2a1a'); t.raise_(-.010, l)
    # the cloth of feathers on her back
    a = np.arctan2(ax, z - 1.28) * .42
    e_ = .62 - .16 * np.clip((y + .1) / .8, 0, 1) + .02 * np.cos(y * 6)
    d = np.minimum(np.minimum(e_ - a, y + .62), .92 - y)
    zone = smoothstep(z, 1.02, 1.10)
    on = t.soft(d) * zone
    lapis(t2(t, on), .8 + 0 * z)
    plumage(t, y + .5, -a, .165, 1.35, on * t.soft(a - .115), rows=[BLUES, GREENS, BLUES, REDS])
    column(t, x, -y, .20, on, '#ffe9b8', LAP0, 6, .172)
    b = on * t.soft(.075 - d); t.paint(LAP0, b)
    inlay(t, .024 - np.abs(d - .046), GREENS, on * t.soft(.026 - np.abs(d - .046)), .010)
    ridge(t, d - .010, .030, .010, zone); ridge(t, d - .080, .022, .008, on)
    # gold on the legs, and claws in lapis
    for q, m_ in ((.36, y < 0), (.62, y > .3)):
        bands(t, z, q, m_ * t.soft(.62 - np.abs(z - q)), .044, .016)
    g = t.soft(.13 - z + .03 * np.cos(x * 40)); gold(t, g); t.raise_(.006, g)
    for q in (-.062, 0, .062):
        c0 = np.where(y < 0, .285, .30)
        l = t.soft(.009 - np.abs(ax - c0 - q - .031 * 0)) * t.soft(.16 - z) * (t.n[:, 1] < -.15); t.shade(.85, l, '#3a1a10'); t.raise_(-.008, l)
    necklace(t, (0, -.86, 2.10), (0, -.50, .87), .50, .30, 34)


def t2(t, on):
    """Paints only where `on` is: a small stand-in for the brush."""
    class M:
        def __getattr__(s, k):
            return getattr(t, k)

        def paint(s, c, m_=1.):
            t.paint(c, np.asarray(m_, np.float32) * on); return s

        def shade(s, a, m_=1., tint='#6a2f6e'):
            t.shade(a, np.asarray(m_, np.float32) * on, tint); return s

        def light(s, a, m_=1., tint='#fff0d8'):
            t.light(a, np.asarray(m_, np.float32) * on, tint); return s
    return M()


body.brush(lion)

# ---- the mask: calm, closed, of gold; an adult face as the old masters cut it
q_ = lambda x, y, z: HD + A(x, y, z)
sk = [ball((.235, .245, .315), 36, 26).move(*q_(0, .0, .03)), ball((.165, .150, .150), 26, 18).move(*q_(0, -.055, -.185)),                      # skull, jaw
      ball((.062, .050, .045), 16, 10).move(*q_(0, -.180, -.285)),                                                                                 # chin
      tube([q_(0, -.225, .070), q_(0, -.262, .0), q_(0, -.300, -.062), q_(0, -.262, -.092)], [(.024, .026), (.027, .030), (.040, .034), (.030, .018)], 16, 6),   # nose
      tube([q_(-.070, -.196, -.158), q_(-.028, -.236, -.144), q_(0, -.236, -.150), q_(.028, -.236, -.144), q_(.070, -.196, -.158)], [.010, .019, .017, .019, .010], 12, 5),
      tube([q_(-.060, -.196, -.168), q_(0, -.230, -.184), q_(.060, -.196, -.168)], [.010, .023, .010], 12, 6)]
for s_ in (1, -1):
    sk += [ball((.075, .055, .070), 16, 12).move(*q_(s_ * .125, -.150, -.075)), tube([q_(s_ * .035, -.228, .085), q_(s_ * .105, -.225, .112), q_(s_ * .185, -.150, .085)], [.018, .022, .012], 12, 5)]


def mask(t):
    x, y, z = np.abs(t.wx), t.wy - HD[1], t.wz - HD[2]
    gold(t, 1., v=np.clip(.55 + z * .8 + .22 * t.n[:, 2] - .10 * (t.n[:, 1] > 0), 0, 1))
    t.shade(.45, t.hollow, '#6a2a10')
    F = (x, y, z)
    for pts, w in (([(.030, .096), (.105, .128), (.195, .096)], .026), ([(.030, .012), (.075, .050), (.125, .050), (.170, .022), (.235, .030)], .022), ([(.030, .012), (.080, -.004), (.130, .000), (.170, .022)], .018)):
        l = t.line(pts, w, 'front', on=F, soft=.004, taper=.5); t.paint(LAP0, l); t.raise_(.004, l)
    lp = t.line([(0, -.166), (.035, -.163), (.070, -.160)], .010, 'front', on=F, soft=.003); t.shade(.8, lp, '#4a1008'); t.raise_(-.005, lp)
    ed = t.soft((x / .175) ** 2 + ((z + .17) / .062) ** 2 - 1) * 0
    red = t.line([(-.055, -.150), (0, -.150), (.055, -.150)], .020, 'front', on=(t.wx, y, z), soft=.006) + t.line([(-.045, -.182), (0, -.186), (.045, -.182)], .026, 'front', on=(t.wx, y, z), soft=.006)
    t.paint(CARN, np.clip(red, 0, 1) * .55)


m.add(beast(sk, .0165, 4, 7000).brush(mask), 'head')
for s_ in (1, -1):
    almond(m, q_(s_ * .100, -.212, .024), (s_ * .34, -.94, .02), (-s_ * .02, 0, 1), 'head', .120)
br = tube([q_(0, -.185, -.300), q_(0, -.215, -.42), q_(0, -.235, -.56), q_(0, -.285, -.66)], [(.040, .034), (.043, .036), (.050, .042), (.026, .024)], 18, 6, sharp=180)


def plait(t):
    t.paint(LAP); f = ((t.z + np.abs(t.x) * .5) / .060) % 1
    g = t.soft(.12 - np.abs(f - .5), .06); gold(t, g); t.raise_(.006, g)
    gold(t, t.soft(.035 - t.z))


m.add(br.paint('#ffffff').use('bone').surface('smooth').brush(plait), 'head')

# ---- the royal cloth: broad wings beside the cheeks, two lappets on the breast, a plait on the back
N = 72
an = np.linspace(-pi, pi, N, endpoint=False); aa = np.abs(an)
# how far down each strand reaches from the crown: to the brow before the face, on the breast, over the shoulder, on the back
T_ = .225 + (1.18 - .225) * smoothstep(aa, .70, .78) + (.92 - 1.18) * smoothstep(aa, 1.36, 1.55) + (1.24 - .92) * smoothstep(aa, 2.0, 2.6)
top = HD[2] + .395
ks = np.concatenate([[0, .03, .09, .18, .30], np.linspace(.42, 1, 12)])
rows, qs = [], []


def hang(k, o=0.0):
    d = np.where(T_ < .42, k * T_, np.where(k < .42, k / .42 * .40, .40 + (k - .42) / .58 * (T_ - .40)))
    zz = top - d
    X_, G_ = [0, .02, .06, .13, .24, .40, .62, .80, 1.0, 1.4], np.interp
    r = G_(d, X_, [.015, .10, .175, .235, .275, .315, .395, .420, .370, .33])
    side = np.abs(sin(an))
    x = sin(an) * (r * (1 + .16 * side ** 3 * G_(d, [.2, .6, .9, 1.4], [0, 1, .6, 0])) - o)
    ry = G_(d, X_, [.015, .10, .175, .235, .268, .285, .28, .29, .34, .42])
    back = G_(d, [0, .3, .8, 1.3], [0, .02, .06, .20])
    Y = -cos(an) * (ry - o + np.where(cos(an) > 0, 0, back)) + HD[1] + .045
    lap = smoothstep(d, .52, .86) * smoothstep(aa, 1.62, 1.40) * (aa > .5)      # the two lappets draw together on the breast
    xl = np.sign(an) * (.085 + np.clip((aa - .74) / .66, 0, 1) * .235)
    yl = HD[1] - .175 + o + .16 * np.clip((aa - .74) / .66, 0, 1) ** 2 + .05 * smoothstep(d, .8, 1.2)
    return np.stack([x * (1 - lap) + xl * lap, Y * (1 - lap) + yl * lap, zz], 1)


for k in ks:
    rows.append(hang(k)); qs.append(k)
rows.append(hang(1.0, .025)); qs.append(1.0)
for k, o in ((1.0, .040), (.80, .045), (.55, .045)):
    rows.append(hang(k, o)); qs.append(1.05)
g = _stitch(rows, True, 180)
q = np.concatenate([np.repeat(qs, N), [0, 1.05]])
ed = np.concatenate([np.tile(top - T_, len(rows)), [0, 0]])
g.p0 = np.stack([ed, 0 * q, q], 1)
zv = g.v[:, 2]; lw = smoothstep(zv, HD[2] - .28, HD[2] - .80)
g.w = ('map', {'head': (1 - lw) ** 2, 'neck': 2 * lw * (1 - lw), 'chest': lw ** 2}, 0)


def cloth(t):
    x, y = t.wx, t.wy - HD[1] - .045
    a = np.arctan2(x, -y); dn = top - t.wz
    fan = np.hypot(np.abs(x), dn * .9 + .02)                                  # stripes fan out from the crown, then run level on the lappets
    s = np.where(dn < .55, fan, .55 + (dn - .55) * 1.0 + np.abs(x) * .25)
    s = fan * (1 - smoothstep(dn, .45, .75)) + (dn + .10) * smoothstep(dn, .45, .75)
    nemes(t, s, .108, 1., .010)
    b = t.soft(.036 - np.abs(t.wz - HD[2] - .215 - .02 * np.cos(a))) * (np.cos(a) > .2) * 0
    e = t.soft(.045 - (t.wz - t.x)); gold(t, e); t.raise_(.008, e)
    bands(t, t.wz - t.x, .135, t.soft(-t.wy + HD[1] - .03) * t.soft(HD[2] - .5 - t.wz), .036, .014)
    t.shade(.4, t.hollow, '#1a0a40'); t.shade(.7, smoothstep(t.z, 1.0, 1.03), '#140a30')


m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(cloth))
# the band on the brow and the small cobra that rises from it
a_ = np.linspace(-1.25, 1.25, 30)
bp = np.stack([.292 * sin(a_), HD[1] + .045 - .287 * cos(a_), HD[2] + .165 + .03 * cos(a_)], 1)
bn = np.stack([sin(a_), -cos(a_), 0 * a_], 1)
m.add(sweep(bp, bn, .036, .013, 0, 12).use('bone').surface('smooth').brush(lambda t: (gold(t), inlay(t, np.minimum(.020 - np.abs(t.x), cells(t.z, t.z, .066, 9)[0]), [BLUES, REDS, GREENS], t.soft(.022 - np.abs(t.x)) * (t.y < .05), .009, (np.floor(t.z / .066) % 3 + .5) / 3))), 'head')
ur = tube([q_(0, -.245, .19), q_(0, -.305, .24), q_(0, -.300, .32), q_(0, -.285, .385), q_(0, -.315, .43), q_(0, -.375, .425)], [(.024, .020), (.034, .022), (.062, .020), (.040, .022), (.028, .024), (.012, .012)], 16, 6, up=(0, 1, 0), sharp=180)
m.add(ur.use('bone').surface('smooth').brush(lambda t: (gold(t), inlay(t, .030 - np.hypot(t.wx, (t.wz - HD[2] - .315) * .55), REDS, t.soft(.034 - np.hypot(t.wx, (t.wz - HD[2] - .315) * .55)) * (t.n[:, 1] < 0), .010))), 'head')

# ---- the wings
W0 = A(.24, -.34, 1.86)
nf = 17
S1 = np.linspace(0, 1, nf * 4 + 1)
E_ = spline([W0, W0 + A(.48, .18, .62), W0 + A(1.18, .36, 1.12), W0 + A(1.95, .52, 1.06)], 40)
e_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(E_, axis=0), axis=1))]); WL = e_[-1]
E_ = np.stack([np.interp(S1 * WL, e_, E_[:, i]) for i in range(3)], 1)
ang = np.radians(np.interp(S1, [0, .35, .7, 1], [-2, 16, 36, 74]))
D_ = np.stack([sin(ang) * .92, .42 * np.ones_like(ang), -cos(ang)], 1); D_ /= np.linalg.norm(D_, axis=1, keepdims=True)
LN0 = np.interp(S1, [0, .2, .55, .85, 1], [.85, 1.10, 1.50, 1.50, .95])
LN = LN0 * (1 - .085 * (2 * np.abs((S1 * nf) % 1 - .5)) ** 2.2)
V1 = np.linspace(0, 1, 12)
pts = np.stack([E_ + D_ * (LN * v)[:, None] + A(0, .12, 0) * sin(v * pi) for v in V1], 1)
uv = np.stack([np.stack([S1 * WL, LN * v], 1) for v in V1], 1)
wing = sheet(pts, uv, (.060 - .034 * V1)[None])


def pinion(t):
    u, v = t.x, t.z
    end_ = np.interp(u / WL, S1, LN0); top_ = .42 * end_
    lowr = t.soft(v - top_)
    quills(t, u, v, WL / nf, top_, end_, lowr, BLUES, GREENS)
    plumage(t, u, -v, .150, 1.35, 1 - lowr, rows=[REDS, BLUES, GREENS, BLUES])
    ridge(t, v - top_, .034, .012)
    n = t.soft(.062 - v); gold(t, n); t.raise_(.012, n)
    bands(t, v, .115, 1 - lowr, .030, .012, u, .09)


i1 = int(np.argmin(np.abs(S1 - .45)))
b_ = smoothstep(wing.p0[:, 0] / WL, .30, .62)
for s_, sd in ((1, '.L'), (-1, '.R')):
    f = A(s_, 1, 1)
    m.bone('wing1' + sd, W0 * f, E_[i1] * f, 'chest'); m.bone('wing2' + sd, E_[i1] * f, E_[-1] * f, 'wing1' + sd)
wing.w = ('map', {'wing1.L': 1 - b_, 'wing2.L': b_}, 0)
wing.brush(pinion)
m.add(wing, mirror=False)
r_ = wing.copy(); r_.v[:, 0] *= -1; r_.f = [x[::-1] for x in r_.f]; r_.w = ('map', {'wing1.R': 1 - b_, 'wing2.R': b_}, 0)
m.add(r_)

# ---- the tail with its tuft
tp = [m.bones[b][0] for b in m.tail] + [m.bones[m.tail[-1]][1]]
tl = tube([A(0, .90, 1.44)] + tp + [tp[-1] + A(0, -.10, .22)], [.090, .085, .066, .056, .054, .070, .125, .010], 18, 6, sharp=180); TLN = tl.p0[:, 2].max()


def tuft(t):
    k = t.z / TLN
    stone(t, .45 + .35 * t.n[:, 2])
    s_ = t.soft((k - .775) * TLN); t.paint(t.ramp(k, [(.77, LAP0), (.88, LAP), (1, LAP2)]), s_)
    u = np.arctan2(t.x, t.y); f = (u / (2 * np.pi) * 10 + k * 3) % 1; t.shade(.45, s_ * smoothstep(np.abs(f - .5), .30, .5), '#0a0a40')
    bands(t, t.z, .715 * TLN, 1, .036, .014)


m.add(tl.paint('#ffffff').use('bone').surface('smooth').brush(tuft), bones=['hips'] + m.tail, power=5)

# ---------------------------------------------------------------- effects
for i in range(4):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.80 + .30 * i, .6, .40 - .03 * i, 48, i).move(0, 0, .5), f'fx_wave{i}')
for i in range(3):
    fxbone(m, f'fx_claw{i}'); m.add(crescent(1.55, -62, 58, .32, ('#fff2c0', '#ffc34a', '#d2762a'), 40, .88).move(0, 0, .5), f'fx_claw{i}')
fxbone(m, 'fx_ring'); m.add(sunring(1.45, .24).move(0, 0, .5), 'fx_ring'); m.add(sunring(1.08, .07, al=.75).move(0, 0, .5), 'fx_ring')
for i in range(16):
    a = 2 * pi * i / 16; P_ = np.array([(1.52 * cos(a) * k, 0, 1.52 * sin(a) * k) for k in (1.0, 1.06, 1.12, 1.18)])
    c = cord(P_, np.tile(FRONT, (4, 1)), .026, .3, False, None, '#fff2c0', 4, 'fx'); c.col[:, 3] = .9; c.sharp = 180; m.add(c.move(0, 0, .5), 'fx_ring')
for i in range(2):
    fxbone(m, f'fx_swirl{i}'); m.add(swirl(1.7, 1.3, 3.0, .24, 48, phase=pi * i, taper=.7).move(0, 0, .5), f'fx_swirl{i}')
    fxbone(m, f'fx_grain{i}'); m.add(grains(18, .65, .046, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement
def merged(keys, extra):
    out = {f: dict(p) for f, p in keys.items()}
    for f, p in extra.items():
        out.setdefault(f, {}).update(p)
    return out


def wings(up=0, back=0, fold=0):
    return {**both('wing1', 0, -up, back), **both('wing2', 0, fold, back * .3)}


m.stance({'hips': dict(rot=(-2, 0, 0), loc=(0, 0, -.06)), 'chest': (2, 0, 3), 'neck': (-2, 0, 4), 'head': (4, 0, 7), **wings(26, 34, 8)})
sway = lambda amp, cyc: dict(bones=m.tail, axis='z', amp=amp, cycles=cyc, lag=.12)
m.clip('idle', 108, {0: {}, 54: {'hips': dict(loc=(0, 0, .018)), 'chest': (-1.5, 0, 0), 'neck': (1, 0, -2), 'head': (.5, 0, -5), **wings(5, -3, -3)}, 108: {}}, wave=[sway(8, 1)], loop=True)

D = 1.35
ATT, HIT = 74, 34


def track(hold, move):
    t = dict(hold)
    for f, v in move.items():
        while f in t:
            f += 1
        t[f] = v
    return t


GATHER = {'hips': dict(loc=(0, .22, -.24), rot=(6, 0, 0)), 'spine': (2, 0, 0), 'chest': (6, 0, 0), 'neck': (4, 0, 0), 'head': (-16, 0, 0), **wings(14, 4, -6)}
REAR = {'hips': dict(loc=(0, -.42, -.08), rot=(-36, 0, -8)), 'spine': (-8, 0, -4), 'chest': (-4, 0, -8), 'neck': (14, 0, 6), 'head': (24, 0, 8), 'fup.R': (-88, 0, -26), 'flo.R': (-34, 0, 0), 'ffoot.R': (26, 0, 0), 'fup.L': (-44, 0, 0), 'flo.L': (-50, 0, 0), 'ffoot.L': (22, 0, 0), **wings(30, -12, -16)}
SLAM = {'hips': dict(loc=(0, -D, -.14), rot=(4, 0, 6)), 'spine': (6, 0, 3), 'chest': (12, 0, 7), 'neck': (0, 0, -5), 'head': (-18, 0, -8), **wings(-30, -6, 10)}
HOLD_ = {**SLAM, 'hips': dict(loc=(0, -D, -.20), rot=(5, 0, 6)), **wings(-36, -2, 14)}
BACK = {'hips': dict(loc=(0, -D * .45, -.04), rot=(0, 0, 0)), 'chest': (2, 0, 0), 'head': (-4, 0, 0), **wings(6, 0, 0)}
fx = {}
HP = A(0, -3.05, .02)
for i in range(4):
    show(fx, f'fx_wave{i}', (HIT + 2 * i, .4, to(HP)), (HIT + 5 + 2 * i, 1.05, to(HP)), (HIT + 14 + 2 * i, (1.5, 1.5, .6), to(HP)), (HIT + 19 + 2 * i, (1.7, 1.7, .03), to(HP)))
for i in range(3):
    p = A(-.35 + .26 * i, -2.45, 1.25)
    show(fx, f'fx_claw{i}', (HIT - 4 + i, .55, to(p), (0, 0, 88)), (HIT - 1 + i, 1.0, to(p), (34, 0, 90)), (HIT + 5 + i, 1.06, to(p), (52, 0, 90)), (HIT + 10 + i, (1.1, 1.1, .05), to(p), (56, 0, 90)))
for i in range(2):
    show(fx, f'fx_grain{i}', (HIT, .4, to(HP + A(0, 0, .3))), (HIT + 8, 1.5, to(HP + A(0, 0, .95))), (HIT + 18, 1.9, to(HP + A(0, 0, .55))), (HIT + 23, .05, to(HP)))
o_ = lambda y, z=0: (0, y, z)
front = track({0: 1, 13: 1, 17: 0, HIT - 5: 0, HIT: 1, 52: 1}, {2: o_(0), 14: o_(0), 19: o_(-D * 1.12), HIT + 2: o_(-D * 1.12), 50: o_(-D * 1.12), 56: o_(-D * .5, .22), 63: o_(0), 68: o_(0)})
hind = lambda k: track({}, {2: o_(0), 17 + k: o_(0), 22 + k: o_(-D * .5, .20), 27 + k: o_(-D), 52 + k: o_(-D), 57 + k: o_(-D * .5, .20), 62 + k: o_(0), 70: o_(0)})
m.clip('attack', ATT, merged({12: GATHER, 16: GATHER, 26: REAR, HIT: SLAM, HIT + 8: HOLD_, 50: HOLD_, 60: BACK}, fx), wave=[sway(8, 2)], ik={'fl': front, 'fr': front, 'hl': hind(0), 'hr': hind(4)}, hit=HIT)

DEF, GA, GB = 66, 14, 50
COVER = {'hips': dict(loc=(0, .10, -.34), rot=(-2, 0, 0)), 'chest': (6, 0, 0), 'neck': (4, 0, 0), 'head': (-10, 0, 0), **both('wing1', 0, 34, -92), **both('wing2', 0, 16, -52)}
PUSH = {**COVER, 'hips': dict(loc=(0, .24, -.42), rot=(-2, 0, 0)), **both('wing1', 0, 32, -86), **both('wing2', 0, 18, -46)}
fx = {}
RP = A(0, -2.05, 1.55)
show(fx, 'fx_ring', (GA - 1, .3, to(RP), (0, 0, 0)), (GA + 6, 1.0, to(RP), (0, 12, 0)), (GB - 2, 1.02, to(RP), (0, 45, 0)), (GB + 7, 1.35, to(RP), (0, 52, 0)), (GB + 8, .03, to(RP)))
show(fx, 'fx_wave2', (8, .5, to((0, 0, .02))), (14, 1.2, to((0, 0, .02))), (23, (1.6, 1.6, .5), to((0, 0, .02))), (27, (1.8, 1.8, .03), to((0, 0, .02))))
m.clip('defend', DEF, merged({GA: COVER, 28: COVER, 31: PUSH, 39: COVER, GB: COVER}, fx), wave=[sway(6, 1)], guard=(GA, GB))

SUM = 66
LIE = {'hips': dict(loc=(0, .10, -.98), rot=(0, 0, 0)), 'chest': (0, 0, 0), 'neck': (4, 0, -4), 'head': (6, 0, -7), **both('wing1', 0, 62, 0), **both('wing2', 0, 34, 10), 'tail1': (28, 0, 0), 'tail2': (10, 0, 0)}
WIDE = {'hips': dict(loc=(0, .0, .05), rot=(-6, 0, 0)), 'chest': (-4, 0, 0), 'neck': (2, 0, 0), 'head': (4, 0, -5), **wings(4, -40, -20)}
fx = {}
for i in range(2):
    show(fx, f'fx_swirl{i}', (4 + 3 * i, (1, 1, .1), to((0, .1, 0))), (18 + 3 * i, (1.05, 1.05, .8), to((0, .1, 0)), (0, 0, 100)), (34, (1.2, 1.2, 1), to((0, .1, 0)), (0, 0, 200)), (46, (1.7, 1.7, .05), to((0, .1, 0)), (0, 0, 260)))
show(fx, 'fx_wave3', (26, .6, to((0, 0, .02))), (33, 1.2, to((0, 0, .02))), (43, (1.6, 1.6, .5), to((0, 0, .02))), (48, (1.8, 1.8, .03), to((0, 0, .02))))
paw = track({}, {1: o_(-.42), 16: o_(-.42), 24: o_(-.2, .10), 31: o_(0), 60: o_(0)})
m.clip('summon', SUM, merged({0: LIE, 15: LIE, 36: WIDE, 48: WIDE}, fx), wave=[sway(6, 1)], ik={'fl': paw, 'fr': paw})

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=14, yaw=30, pitch=5, zoom=1.08), ao=0 if '--draft' in sys.argv else .5)
