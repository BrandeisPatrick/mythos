"""Attefax, Stride of Eight Winds: a heavy northern horse with eight legs. Of the fjord horse it has the short arched neck, the dark stripe that runs from the forelock through the
mane to the tail, the pale muzzle and the bars on the legs; dapples like snow on ice. Iron on the brow, a saddle cloth with the sign, and hooves that leave frost.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('attefax', 'Attefax, Stride of Eight Winds', deck='Norse', attribute='WIND', type='Beast', level=6, role='medium', atk=2300, defense=2000, accent='#8fdcff', range='melee', reach=4.2,
          lore='Four legs for the road, three for the ice between the worlds. Nobody has ever found out what the eighth is for, though everyone who asked was standing behind it.')
SIDES = ((1, '.L'), (-1, '.R'))
bb = m.bone
# ================================================================ bones
bb('root', (0, 0, 0), (0, 0, .3))
bb('body', (0, .25, 1.55), (0, -.10, 1.55), 'root')
bb('chest', (0, -.05, 1.55), (0, -.66, 1.55), 'body')
bb('loin', (0, .25, 1.55), (0, .95, 1.56), 'body')
bb('neck1', (0, -.70, 1.72), (0, -.98, 2.06), 'chest')
bb('neck2', (0, -.98, 2.06), (0, -1.20, 2.40), 'neck1')
bb('head', (0, -1.20, 2.42), (0, -1.72, 2.04), 'neck2')
bb('jaw', (0, -1.24, 2.22), (0, -1.60, 1.96), 'head')
LEGS = {}
for f, y, x in (('fa', -.70, .205), ('fb', -.34, .262)):
    LEGS[f] = (A(x, y + .02, 1.32), A(x + .012, y - .035, .76), A(x + .010, y + .015, .25), A(x + .010, y - .045, 0))
for f, y, x in (('ha', .52, .262), ('hb', .92, .205)):
    LEGS[f] = (A(x - .02, y, 1.42), A(x + .015, y - .20, 1.10), A(x, y + .15, .66), A(x, y + .085, 0))
for q, n in SIDES:
    s = A(q, 1, 1)
    for f, (a, b, c, p) in LEGS.items():
        bb(f + '1' + n, a * s, b * s, 'chest' if f[0] == 'f' else 'loin'); bb(f + '2' + n, b * s, c * s, f + '1' + n); bb(f + '3' + n, c * s, (p + A(0, -.06, .05)) * s, f + '2' + n)
        m.leg(f + n, (f + '1' + n, f + '2' + n, f + '3' + n), p * s, c * s, (q * .04, -1, .05))
    bb('ear' + n, (q * .075, -1.17, 2.50), (q * .10, -1.15, 2.70), 'head')
TA = np.array([(0, 1.08, 1.68), (0, 1.34, 1.62), (0, 1.50, 1.32), (0, 1.56, .98), (0, 1.62, .62)])
TAIL = m.chain('tail', TA, 'loin')
MA = [m.chain('mane', [(.20, -1.02, 2.10), (.34, -.98, 1.82), (.38, -.96, 1.52)], 'neck1')][0]
m.soft = [dict(bones=TAIL, w=.36, amp=3.0, axis=(0, 0, 1), most=30), dict(bones=MA, w=.40, amp=2.5, axis=(0, 1, 0), most=26)]
TRUNK = ['chest', 'loin', 'body', 'neck1', 'neck2']

# ================================================================ body
tr = lambda P, r, s=24: tube(P, r, s, 5, sharp=180)
parts = [ball((.330, .42, .44), 28, 20).move(0, -.50, 1.47), ball((.24, .26, .30), 20, 14).move(0, -.80, 1.50),
         tr([(0, -.55, 1.56), (0, -.10, 1.50), (0, .35, 1.50), (0, .80, 1.56)], [(.30, .39), (.345, .385), (.335, .365), (.28, .33)]),
         ball((.335, .42, .37), 26, 18).move(0, .74, 1.55),
         tr([(0, -.50, 1.72), (0, -.78, 1.84), (0, -1.00, 2.10), (0, -1.12, 2.32), (0, -1.21, 2.47)], [(.20, .36), (.195, .35), (.165, .275), (.135, .205), (.110, .150)])]
for q, _ in SIDES:
    for f, (a, b, c, p) in LEGS.items():
        parts.append(tr([a * [q * .80, 1, 1] + A(0, 0, .26), a * [q, 1, 1] + A(0, 0, .02), a * [q, 1, 1] * .55 + b * [q, 1, 1] * .45], [(.15, .20), (.150, .19), (.105, .13)] if f[0] == 'f' else [(.16, .23), (.155, .22), (.125, .165)], 18))
trunk = fuse(parts, .036, 7, 6200)


def horse(t):
    up = t.n[:, 2]
    z, y, x = t.wz, t.wy, np.abs(t.wx)
    t.paint(t.ramp(z + .22 * up, [(.55, IR1), (.80, ICE0), (1.10, ICE1), (1.42, ICE2), (1.85, ICE3), (2.4, ICE3)]))
    t.paint(ICE1, smoothstep(up, -.45, -.8) * .7)
    d, rim, k = t.cells(.17, 5, on=(t.wx * 1.0, t.wy, t.wz), jitter=.55)   # dapples: pale rounds in a darker net
    w = np.maximum(smoothstep(np.hypot((y - .72) / .55, (z - 1.52) / .45), 1.15, .5), smoothstep(np.hypot((y + .50) / .45, (z - 1.50) / .42), 1.1, .5) * .8) * smoothstep(z, .95, 1.15)
    t.shade(.42, w * smoothstep(d, .30, .52), NIGHT).light(.45, w * smoothstep(d, .42, .16), ICE4)
    st = smoothstep(x, .085, .055) * smoothstep(up, .2, .5) * (y > -.75)     # the stripe along the back
    t.paint(IR1, st)
    for s_ in (-.42, ):                                                   # the bar over the shoulder
        b = smoothstep(np.abs(y + .42 + (z - 1.6) * .25), .045, .025) * smoothstep(z, 1.45, 1.62) * smoothstep(z, 1.99, 1.9)
        t.paint(IR1, b * .8)
    coat(t, np.arctan2(t.wx, z - 1.45) * .36, -y - .2 * z, .13, 3.0, .28 * smoothstep(np.abs(y - .1), .3, .7))
    t.shade(.6, t.hollow, NIGHT)


m.add(trunk.paint('#ffffff').use('hair').brush(horse), bones=TRUNK, power=5)
S = Skin(trunk, far=1.5)


def leg_(t):
    z = t.wz
    horse(t)
    c = None
    for f, (a_, b_, c_, p_) in LEGS.items():                              # bars on the forearm, as wild horses have them
        near = np.abs(t.wy - np.interp(z, [p_[2], c_[2], b_[2], a_[2]], [p_[1], c_[1], b_[1], a_[1]])) < .16
        s = t.stripes(z + .10 * np.cos(np.arctan2(np.abs(t.wx) - a_[0], t.wy - a_[1])), .115, .42, taper=np.clip(smoothstep(z, .62, .72) * smoothstep(z, 1.12, 1.0), 0, 1))
        t.paint(IR1, s * near * smoothstep(z, .62, .72) * smoothstep(z, 1.12, 1.0) * .75)
    hoof = smoothstep(z, .135, .128)
    t.paint(t.ramp(z, [(0, IR0), (.10, IR2), (.13, PALE1)]), hoof).raise_(-.008, t.band(z, .132, .014))
    g = t.band(z, .105, .013) * hoof
    t.paint(LIGHT, g)


for f, (a, b, c, p) in LEGS.items():
    if f[0] == 'f':
        pa = [tr([a + A(0, 0, .10), a * .5 + b * .5, b + A(0, 0, .05), b + A(0, -.005, -.04), b * .5 + c * .5, c], [(.105, .145), (.088, .115), (.072, .082), (.068, .078), (.050, .058), (.062, .066)], 20)]
    else:
        pa = [tr([a + A(0, 0, .06), a * .5 + b * .5 + A(0, .02, 0), b, b * .5 + c * .5 + A(0, .02, 0), c + A(0, .01, .02), c * .55 + (p + A(0, .06, .25)) * .45, p + A(0, .045, .25)], [(.13, .20), (.125, .185), (.110, .145), (.072, .095), (.062, .080), (.050, .060), (.062, .066)], 20)]
    fet = c if f[0] == 'f' else p + A(0, .045, .25)
    pa += [tr([fet, fet * .5 + (p + A(0, .0, .13)) * .5, p + A(0, 0, .135)], [(.060, .064), (.050, .054), (.074, .080)], 18), lathe([(0, .0), (.105, .0), (.103, .02), (.080, .135), (0, .14)], 22, 2, 180).move(*(p + A(0, .0, .0)))]
    g = fuse(pa, .021, 3, 1250)
    g.v[:, 2] = np.maximum(g.v[:, 2], 0)
    m.add(dens(g.paint('#ffffff').use('hair').brush(leg_), .8), bones=[f + '1.L', f + '2.L', f + '3.L'], power=7, mirror=True)
    E = [dict(p=fet + A(.045 * sin(b_), .045 * cos(b_), .06), n=(sin(b_), cos(b_), .25), d=(sin(b_) * .25, cos(b_) * .35, -1), l=.24, w=.135, lift=.20, curl=.10) for b_ in (-1.9, -.65, .65, 1.9)]
    m.add(dens(locks(E, rows=6).brush(fur(ICE1, ICE3, ICE4)), .6), f + '3.L', mirror=True)

# ================================================================ head: long, dry, with a straight nose; local frame along the nose
O = A(0, -1.235, 2.415)
FW = unit(A(0, -.74, -.62)); UPH = unit(np.cross(A(1, 0, 0), FW)); UPH = UPH if UPH[2] > 0 else -UPH
loc = lambda x, f, u: O + A(1, 0, 0) * x + FW * f + UPH * u
hp = [tr([loc(0, -.06, -.02), loc(0, .10, -.01), loc(0, .30, -.005), loc(0, .48, -.01), loc(0, .62, -.02), loc(0, .70, -.045)], [(.115, .140), (.128, .150), (.098, .118), (.078, .090), (.086, .088), (.066, .064)], 24)]
for q, _ in SIDES:
    hp += [ball((.052, .150, .130), 18, 12).aim(loc(q * .075, .08, -.085), UPH, -FW), ball((.030, .085, .030), 14, 9).aim(loc(q * .098, .17, .055), UPH, -FW), ball((.030, .055, .034), 12, 8).aim(loc(q * .058, .645, .0), UPH, -FW)]
skull = fuse(hp, .0145, 4, 3600)
HS = Skin(skull)


def face(t):
    p = np.stack([t.wx, t.wy, t.wz], 1) - O
    f, u, x = p @ FW, p @ UPH, np.abs(t.wx)
    t.paint(t.ramp(f, [(-.05, ICE3), (.25, ICE2), (.45, ICE1), (.56, '#4d6475'), (.62, ICE3), (.72, ICE4)]))      # mealy muzzle behind a darker band
    t.shade(.35, smoothstep(u, -.05, -.16), NIGHT)
    k = np.hypot((f - .17) / .060, (u - .020) / .036)
    t.paint(IR0, smoothstep(k, 1.45, 1.05) * (x > .05))
    ns = np.hypot((f - .665) / .026, (u - .008) / .020)
    t.paint('#101820', smoothstep(ns, 1.1, .8) * (x > .04)).raise_(-.010, smoothstep(ns, 1.1, .8) * (x > .04))
    ml = t.soft(.005 - np.abs(u + .072 - .02 * smoothstep(f, .5, .7))) * (f > .47) * (np.abs(t.n[:, 0]) > .2)
    t.shade(.8, ml, NIGHT).raise_(-.005, ml)
    j = np.abs(np.hypot(f - .08, u + .075) - .135)                       # the edge of the round cheek
    t.shade(.35, smoothstep(j, .016, .004) * (f > .08) * (x > .05), NIGHT)
    t.shade(.6, t.hollow, NIGHT)


m.add(dens(skull.paint('#ffffff').use('hair').brush(face), 1.7), 'head')
m.bones['jaw'] = (loc(0, .10, -.11), loc(0, .5, -.10), 'head')
for q, n in SIDES:
    p, nn = HS.ray(loc(q * .05, .175, .022), A(q, 0, 0) + UPH * .25 + FW * .15)
    bb('eye' + n, p, p + nn * .06, 'head')
    m.add(eye_(p + nn * .004, nn, -FW * 1.0 + UPH * .45, .050, .025, UPH), 'eye' + n)

    def ear_(t):
        t.paint(t.ramp(t.z / .22, [(0, ICE2), (.6, ICE3), (1, IR1)])).shade(.55, (t.y < .05) * smoothstep(np.abs(t.x), .05, .01), NIGHT)
    g = petal((q * .070, -1.185, 2.500), (q * .22, .02, 1), (q * .55, .85, 0), .225, .100, 4, bud(9, .85, .60, .40), .018, -.75, 14)
    g.p0[:, 1] = np.where(g.top, 0, .1)
    m.add(g.paint('#ffffff').use('hair').brush(ear_), 'ear' + n)


# ================================================================ iron on the brow
def plate_(t):
    p = np.stack([t.wx, t.wy, t.wz], 1) - O
    f, u, x = p @ FW, p @ UPH, t.wx
    iron(t, f, .55, -.05, (IR0, IR1, IR2), .75, .12)
    w = np.interp(f, [0, .10, .30, .50], [.105, .092, .066, .050])
    e = t.soft(.007 - np.abs(np.abs(x) - w * .86)) * (f < .50)
    t.paint(PALE, e).raise_(.006, e)
    belt(t, f, x, .050, 2, line=.009, deep=.008, area=smoothstep(f, .235, .245) * smoothstep(f, .485, .478))
    knot(t, x, f - .135, .078, deep=.009)


nu, nv = 13, 18
V, P0 = [], []
for j in range(nv):
    f = .005 + .505 * j / (nv - 1)
    w = float(np.interp(f, [0, .06, .12, .30, .46, .51], [.050, .098, .094, .070, .054, .020]))
    for i in range(nu):
        x = (i / (nu - 1) * 2 - 1) * w
        h, nn = HS.ray(loc(x * .8, f, .03), UPH * 1.0 + A(x * 3.5, 0, 0))
        V.append(h + nn * .016)
ix = np.arange(nu * nv).reshape(nv, nu)
g = Geo(np.array(V), [(ix[j, i], ix[j, i + 1], ix[j + 1, i + 1], ix[j + 1, i]) for j in range(nv - 1) for i in range(nu - 1)], mat='metal', sharp=180)
c = g.v[list(g.f[60])]
if np.cross(c[2] - c[0], c[3] - c[1]) @ UPH < 0:
    g.f = [q[::-1] for q in g.f]
m.add(dens(g.solidify(.020).paint('#ffffff').brush(plate_), 1.9), 'head')

# ================================================================ saddle cloth, straps, the sign on the breast
ny, na = 15, 25
V, P0 = [], []
AY = np.linspace(-.12, .52, ny)
AN_ = np.linspace(-1.42, 1.42, na)
for y in AY:
    d = 0
    last = None
    row = []
    for a in AN_:
        h, nn = S.ray((0, y, 1.50), (sin(a), 0, cos(a)))
        row.append(h + nn * .022)
    row = np.array(row)
    arc_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(row, axis=0), axis=1))]); arc_ -= arc_[na // 2]
    V.append(row); P0.append(np.stack([arc_, np.zeros(na), np.full(na, y - AY.mean())], 1))
ix = np.arange(ny * na).reshape(ny, na)
g = Geo(np.vstack(V), [(ix[j, i], ix[j, i + 1], ix[j + 1, i + 1], ix[j + 1, i]) for j in range(ny - 1) for i in range(na - 1)], mat='cloth', sharp=180)
c = g.v[list(g.f[(ny // 2) * (na - 1) + na // 2])]
if np.cross(c[2] - c[0], c[3] - c[1])[2] < 0:
    g.f = [q[::-1] for q in g.f]
g.p0 = np.vstack(P0)
HX, HY = float(np.abs(g.p0[:, 0]).max()), .32


def cloth_(t):
    x, y = t.x, t.z
    t.paint(t.ramp(np.abs(x) / HX, [(0, IR1), (.5, '#22384a'), (1, '#2f4d63')]))
    ex, ey = HX - np.abs(x), HY - np.abs(y)
    # a border of interlace on all four sides, brown on dark; the sign in the middle, on the back
    side_ = ex < ey
    s = np.where(side_, y, x); d = np.where(side_, ex, ey)
    belt(t, s, d - .062, .048, 3, (BR2, BR3), BR0, .011, .006, period=.32)
    e = t.soft(.012 - np.minimum(ex, ey))
    t.paint(PALE1, e)
    knot(t, x, y, .175, deep=.012)
    for q in (1, -1):
        P_ = Pad(t, y * q, -np.abs(x) + .44, (x * q > 0) * 1.)
        shine(t, mark(t, P_, 0, 0, 0, .23, 0, .026), mark(t, P_, 0, 0, 0, .23, 0, .06))


m.add(dens(g.solidify(.022).paint('#ffffff').brush(cloth_), 1.3), bones=['body', 'chest', 'loin'], power=4)


def strap_(t):
    t.paint(LE1); band_(t, t.x, 0, .036, .010, BR3, .004); t.shade(.5, t.hollow, NIGHT)


gi = strap(S, [A(0, -.02, 1.45)] * 22, [A(sin(x), 0, cos(x)) for x in np.linspace(0, 2 * pi, 22, endpoint=False)], .10, .046, .024, True, 3)
m.add(gi.use('skin').brush(strap_), bones=['body', 'chest'], power=4)
aa = np.linspace(-1.75, 1.75, 17)
br = strap(S, [A(0, -.50, 1.62 - .16 * cos(a_ * .8)) for a_ in aa], [A(sin(a_), -cos(a_), .0) for a_ in aa], .165, .022, .034, False, 3)


def breast(t):
    iron(t, np.full(len(t.p), .5)); belt(t, t.z - br.long / 2, t.x, .080, 3, line=.014, deep=.012)


m.add(dens(br.use('metal').brush(breast), 1.3), bones=['chest'], power=4)
p, nn = S.ray((0, -.50, 1.47), (0, -1, 0))
R = .165
m.add(dens(brooch(R).brush(sign(R)).aim(p + nn * .075, unit(nn + A(0, 0, .10)), UP), 1.6), 'chest')

# ================================================================ mane, forelock, tail
rnd = np.random.default_rng(11)
L = []
crest = spline(np.array([(0, -.50, 2.06), (0, -.70, 2.18), (0, -.88, 2.36), (0, -1.02, 2.51), (0, -1.15, 2.585)]), 6)
for j, (n, l, w, side) in enumerate(((9, .74, .25, 1), (8, .58, .22, 1), (8, .46, .22, -1))):
    for i in range(n):
        k = (i + .5 * (j == 1)) / (n - 1 + .5 * (j == 1)) * .97
        p = crest[int(k * (len(crest) - 1))]
        q = S.near(p)[0] * [0, 1, 1]
        o = q + A(side * .015, 0, -.035)
        L.append(dict(p=o, n=unit(A(side * .55, .05, 1)), d=unit(A(side * 1.0, .42, .34 - .10 * j)), l=l * rnd.uniform(.9, 1.1), w=w, th=.055, lift=.05, curl=.0, drop=.86 - .16 * j, side=side * .10 + rnd.uniform(-.08, .08)))
g = locks(L, .5)
k = np.clip((2.35 - g.v[:, 2]) / .75, 0, 1) * smoothstep(g.v[:, 0], .10, .24)
b0 = smoothstep(g.v[:, 1], -.86, -1.06)
cw = smoothstep(g.v[:, 1], -.80, -.52)                                   # the last ones lie on the withers
g.w = ('map', {b: x * (1 - cw) + cw * (b == 'chest') for b, x in {'chest': 0 * k, 'neck1': (1 - k) * (1 - b0), 'neck2': (1 - k) * b0, MA[0]: k * (1 - smoothstep(k, .4, .9)), MA[1]: k * smoothstep(k, .4, .9)}.items()}, 0)
dark = lambda t: [(smoothstep(np.abs(t.wx), .13, .05), (IR0, IR1, ICE1))]
m.add(dens(g.brush(fur(ICE0, ICE3, ICE4, region=dark)), .8))
H = [dict(p=A(x, -1.17, 2.565), n=(0, -.3, 1), d=(x * 2.2, -.82, .10), l=l, w=.13, lift=.10, curl=.02, drop=.50, side=x * 1.5) for x, l in ((-.045, .30), (.045, .32), (0, .38))]
m.add(dens(locks(H).brush(fur(IR0, ICE1, ICE4)), .9), 'head')
C = spline(TA, 8)
TL = []
for i in range(24):
    k = (i // 6) / 3.6
    a = 2 * pi * (i % 6) / 6 + (i // 6) * .5
    j = int(k * (len(C) - 1) * .72)
    T = unit(C[min(j + 2, len(C) - 1)] - C[max(j - 2, 0)])
    s1 = A(1, 0, 0); s2 = np.cross(T, s1)
    d0 = s1 * cos(a) + s2 * sin(a)
    TL.append(dict(p=C[j] + d0 * np.interp(k, [0, .4, 1], [.045, .10, .09]), n=d0, d=unit(T + d0 * .10 - UP * .3 * (k < .2)), l=.72, w=.21, lift=.10, curl=.10, drop=.30 * (k < .3), side=rnd.uniform(-.1, .1)))
m.add(tube(TA, [.075, .085, .08, .035, .008], 12, 4, sharp=180).paint(IR1).use('hair'), bones=TAIL, power=5)
m.add(dens(locks(TL).brush(fur(ICE0, ICE2, ICE4, region=lambda t: [(smoothstep(t.wy, 1.42, 1.25) * smoothstep(np.abs(t.wx), .09, .02) * (t.wz > 1.4), (IR0, IR1, ICE1))])), .65), bones=TAIL, power=5)

# ================================================================ stance and moves
ST0 = {'fa': (.0, -.16), 'fb': (0, .10), 'ha': (0, -.14), 'hb': (0, .12)}
m.aim = 33000
m.base = {f + n: A(0, y * (1 if (q > 0) == (f in ('fa', 'ha')) else .1), 0) for f, (_, y) in ST0.items() for q, n in SIDES}
m.stance({'body': dict(loc=(0, 0, -.045)), 'neck1': (4, 0, 0), 'neck2': (6, 0, 0), 'head': (4, 0, 0)})
X = effects(m, hit=(0, -3.95, .8), ward=(0, -2.2, 1.45), R=1.3, big=1.05, mouth=loc(0, .74, .02))


def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), loin=(0, 0, 0), neck=(0, 0, 0), neck2=None, head=(0, 0, 0), ear=0, tail=(0, 0, 0)):
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'loin': loin, 'neck1': neck, 'neck2': neck2 or tuple(.6 * x for x in neck), 'head': head}
    for q, n_ in SIDES:
        k['ear' + n_] = (-ear, 0, 0)
    for i, b in enumerate(TAIL):
        k[b] = tuple(x * (1 - .15 * i) for x in tail)
    return k


def lids(*ks):
    return {f: {e: dict(scale=(1, 1, v)) for e in ('eye.L', 'eye.R')} for f, v in ks}


STILL = ps()
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: {}}, **e)

else:
    IDLE = 100
    m.move('idle', IDLE, merge({0: STILL, 25: ps(at=(0, 0, .010), neck=(-3, 0, 3), head=(-3, 0, 4), ear=-8, tail=(0, 0, 7)), 50: ps(at=(0, 0, -.010), chest=(1, 0, 0), neck=(4, 0, 4), head=(5, 0, 3), ear=6, tail=(2, 0, -5)),
                                66: ps(at=(0, 0, .006), neck=(-2, 0, -4), head=(8, 0, -5), ear=-6, tail=(0, 0, -8)), 75: ps(at=(0, 0, .008), neck=(-3, 0, -4), head=(-6, 0, -5), ear=-4, tail=(0, 0, 4)), IDLE: STILL}, lids((0, 1), (56, 1), (60, .1), (65, 1), (IDLE, 1))), loop=True, step=3)

    ATT, HIT, LAND = 84, 41, -2.05                                       # two strides, he rears with four hooves in the air, and comes down on them
    ST = {}
    for l in m.legs:
        i = 1 if l[-1] == 'L' else 0
        g = 0 if l[1] == 'a' else 1                                      # the second pair a little later
        if l[0] == 'f':
            t = {0: (0, 0, 0, 0), 6 + i + g: (0, 0, 0, 0), 11 + i + g: (0, -.55, .34, 40), 17 + i + g: (0, -1.10, 0, 0), 21: (0, -1.10, .02, 10), 27 + i: (0, -1.35 - .10 * i, 1.05 - .12 * g, 70), 33 + i: (0, -1.78 - .16 * i, 1.38 - .20 * g, 40), 38: (0, LAND - .42 + .06 * g, .55, 8), HIT: (0, LAND - .30 + .10 * g, 0, 0), 56 + 2 * i: (0, LAND - .30 + .10 * g, 0, 0)}
            y1 = LAND - .30 + .10 * g
        else:
            t = {0: (0, 0, 0, 0), 9 + i + g: (0, 0, 0, 0), 14 + i + g: (0, -.90, .26, 35), 20 + i + g: (0, LAND + .20, 0, 0), HIT + 1: (0, LAND + .20, 0, 0), 56 + 2 * i: (0, LAND + .20, 0, 0)}
            y1 = LAND + .20
        a_ = 58 + 3 * i + 2 * g + (0 if l[0] == 'f' else 4)
        t[a_] = (0, y1, 0, 0); t[a_ + 5] = (0, y1 * .75, .16, 25); t[a_ + 9] = (0, y1 * .5, 0, 0); t[a_ + 11] = (0, y1 * .5, 0, 0); t[a_ + 15] = (0, y1 * .22, .14, 20); t[ATT - 1] = (0, 0, 0, 0); t[ATT] = (0, 0, 0, 0)
        ST[l] = track({k_: v for k_, v in t.items() if k_ <= ATT})
    UPK = ps(body=(-40, 0, 0), at=(0, LAND + .32, .46), chest=(-6, 0, 0), loin=(12, 0, 0), neck=(6, 0, 0), head=(12, 0, 0), ear=26, tail=(26, 0, 0))
    K = merge({0: STILL, 7: ps(body=(3, 0, 0), at=(0, .12, -.10), neck=(10, 0, 0), head=(-6, 0, 0), ear=16, tail=(4, 0, 0)), 15: ps(body=(-4, 0, 0), at=(0, -.95, .04), neck=(4, 0, 0), head=(-8, 0, 0), ear=18, tail=(-14, 0, 0)),
               22: ps(body=(-14, 0, 0), at=(0, LAND + .45, .08), loin=(6, 0, 0), neck=(4, 0, 0), head=(4, 0, 0), ear=24, tail=(4, 0, 0)), 29: UPK, 34: ps(body=(-42, 0, 0), at=(0, LAND + .24, .50), chest=(-7, 0, 0), loin=(12, 0, 0), neck=(2, 0, 0), head=(4, 0, 0), ear=26, tail=(24, 0, 0)),
               HIT: ps(body=(8, 0, 0), at=(0, LAND, -.16), chest=(3, 0, 0), neck=(22, 0, 0), head=(-4, 0, 0), ear=30, tail=(-16, 0, 0)), 47: ps(body=(6, 0, 0), at=(0, LAND, -.14), chest=(2, 0, 0), neck=(18, 0, 6), head=(-2, 0, 6), ear=28, tail=(-10, 0, 0)),
               57: ps(at=(0, LAND * .96, -.04), neck=(6, 0, 0), ear=8), 70: ps(at=(0, LAND * .45, -.01), neck=(3, 0, 4), head=(0, 0, 4), tail=(0, 0, 8)), 82: ps(at=(0, 0, -.01)), ATT: STILL}, lids((0, 1), (24, 1.2), (HIT, .5), (54, 1), (ATT, 1)))
    MF = m.track(ATT, K, ST)
    blow(m, K, HIT, stay=18)
    whirl(m, K, 6, 30, 1.0, (0, -.8, 0))
    frost(m, K, HIT + 3, lambda f: MF(f, 'head', X.mouth), (14, 0, 0), 2, .55)
    m.move('attack', ATT, K, ST, hit=HIT)

    DEF, GA, GB = 68, 16, 48
    DG = {}
    for l in m.legs:
        i = 1 if l[-1] == 'L' else 0
        y_ = {'fa': -.10, 'fb': -.02, 'ha': .04, 'hb': .16}[l[:2]]
        s0 = 2 + 2 * i + (l[1] == 'b')
        DG[l] = track({0: (0, 0, 0, 0), s0: (0, 0, 0, 0), s0 + 4: (0, y_ * .5, .14, 20), s0 + 8: (0, y_, 0, 0), 52 + i: (0, y_, 0, 0), 56 + i: (0, y_ * .5, .08, 12), 61: (0, 0, 0, 0), DEF: (0, 0, 0, 0)})
    LOWK = ps(body=(4, 0, 0), at=(0, .10, -.17), chest=(3, 0, 0), neck=(20, 0, 0), head=(22, 0, 0), ear=30, tail=(10, 0, 0))
    HITK = ps(body=(5, 0, 0), at=(0, .20, -.21), chest=(4, 0, 0), neck=(24, 0, 0), head=(26, 0, 0), ear=34, tail=(14, 0, 0))
    K = merge({0: STILL, 7: ps(body=(-3, 0, 0), at=(0, .04, .02), neck=(-8, 0, 4), head=(-4, 0, 0), ear=14), 14: LOWK, 27: LOWK, 32: HITK, 39: LOWK, GB: LOWK, 60: ps(at=(0, .02, -.03), neck=(4, 0, 0)), DEF: STILL}, lids((0, 1), (14, .7), (32, .4), (42, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 29)
    m.move('defend', DEF, K, DG, guard=(GA, GB))

    SUM = 72                                                             # he comes trotting out of the snow, tosses his head and stamps
    UPS = {}
    for l in m.legs:
        i, g = (1 if l[-1] == 'L' else 0), (0 if l[1] == 'a' else 1)
        ph = (i + g + (l[0] == 'h')) % 2
        t = {0: (0, 2.4, 0, 0)}
        for j in range(3):
            a_ = 1 + 11 * j + 5 * ph
            y0, y1 = 2.4 * (1 - j / 3), 2.4 * (1 - (j + 1) / 3)
            t[a_] = (0, y0, 0, 0); t[a_ + 4] = (0, (y0 + y1) / 2, .26, 30); t[a_ + 8] = (0, y1, 0, 0)
        t[44] = (0, 0, 0, 0)
        if l == 'fa.R':
            t.update({46: (0, 0, 0, 0), 51: (0, -.22, .46, 35), 56: (0, -.04, 0, 0), 59: (0, 0, 0, 0)})
        t[SUM] = (0, 0, 0, 0)
        UPS[l] = track(t)
    K = merge({0: ps(at=(0, 2.4, .0), neck=(4, 0, 0), head=(-2, 0, 0), tail=(-10, 0, 0))}, {4 + 6 * j: ps(at=(0, 2.4 - 2.4 * (4 + 6 * j) / 38, .04 * (j % 2)), neck=(2 + 4 * (j % 2), 0, 0), head=(-2, 0, 0), tail=(-10, 0, 6 * (-1) ** j)) for j in range(6)},
              {41: ps(at=(0, .02, -.04), neck=(10, 0, 0), head=(4, 0, 0)), 50: ps(body=(-6, 0, 0), at=(0, .06, .02), neck=(-14, 0, 0), head=(-10, 0, 8), ear=20, tail=(4, 0, 10)), 57: ps(body=(1, 0, 0), at=(0, 0, -.03), neck=(12, 0, 0), head=(10, 0, 0), ear=10, tail=(0, 0, -8)), SUM: STILL}, lids((0, 1), (48, 1.1), (57, .6), (SUM, 1)))
    MF = m.track(SUM, K, UPS)
    whirl(m, K, 1, 40, 1.5, (0, .6, 0))
    frost(m, K, 50, lambda f: MF(f, 'head', X.mouth), (-10, 0, 0), 2, .6)
    show(m, K, 'fx_ring', (55, .15, (.2, -.75, 0)), (60, .8, (.2, -.75, 0)), (66, 1.1, (.2, -.75, 0)), (68, .02, (.2, -.75, 0)))
    m.move('summon', SUM, K, UPS)


def card():
    p = ps(body=(-24, 0, 0), at=(0, .16, .26), chest=(-5, 0, 3), loin=(8, 0, 0), neck=(6, 0, 10), head=(8, 0, 10), ear=8, tail=(18, 0, -10))
    st = {'fa.L': (0, -.30, .80, 50), 'fa.R': (0, -.48, 1.06, 30), 'fb.L': (0, -.34, .62, 40), 'fb.R': (0, -.16, .52, 60)}
    m.move('card', 8, {0: p, 4: dict(p), 8: p}, {k_: (lambda f, v=v: A(*v)) for k_, v in st.items()}, soft=[])


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=48, pitch=3, zoom=1.12), ao_tint=NIGHT)
