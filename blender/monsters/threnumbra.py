"""Threnumbra, Duet for a Coffin Organ. The fusion of threnold and umbrisse: his music has become her body. A queen twice as big as any of them rises out of the organ,
its keyboards are the tiers of her skirt, ten coffins stand open behind her like the wings of a black angel, and the umbrella is a lance."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('threnumbra', 'Threnumbra, Duet for a Coffin Organ', H=3.25, build='f', deck='Undead', role='fusion', attribute='DARK', type='Spellcaster', level=8, atk=2900, defense=2300, accent=TEAL, range='ranged',
         lore='He plays what she cannot forget, and she beats the time with her umbrella. The audience has been lying down since the second bar.')
U, P = m.U, m.P
m.hands(left=58, right=125, spread=1.4)
BZ = 1.12                                                                  # the floor of the figure lies so far above the floor of the room
nk = P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]
an = P['ankle']

# ---------------------------------------------------------------- the organ is her skirt: black silk, then three keyboards in tiers, then the case with rose window and lancets
KEYS = [(.80, .945), (.965, 1.11), (1.13, 1.285)]                             # radius from .. to of each keyboard
KZ = [.10, -.13, -.36]
prof = [(z0 + .03, .205, .155, yw), (z0 - .12, .29, .25, yw), (z0 - .40, .41, .39, .02), (.86, .53, .52, .04), (.46, .68, .67, .05), (.20, .80, .79, .05), (.085, .85, .83, .05)]


def silk(t):
    u, v = t.x, t.z
    cloth(t, 0, 2.0, (INK0, INK1, INK2))
    r = .84
    climb(t, 1.35, u / r * 16 + pi, k=.75)
    k = r * 2 * pi / 16
    f = np.abs(u / k - np.round(u / k)) * k
    t.paint(BONE2, t.soft(.011 - f) * smoothstep(v, 1.75, 1.2) * (np.round(u / k).astype(int) % 2 == 0))       # long ivory seams
    damask(t, u, v, k, INK3, area=smoothstep(v, .30, .5) * smoothstep(v, 1.4, 1.0), k=.6)
    lace(t, u, v, .17, k / 2)


m.gown(prof, silk, seg=80, pleats=16, deep=.022, nb=0, rows=12, dens_=1.0, from_=.35)
a = np.linspace(-pi, pi, 80, endpoint=False)
SX, SY, CY = 1.12, 1.0, .05
tier = [(.70, .10)]
for (r0, r1), z in zip(KEYS, KZ):
    tier += [(r0, z), (r1, z - .035), (r1 + .025, z - .045), (r1 + .025, z - .085), (r1 + .005, z - .10)]
tier += [(1.26, -.50), (1.25, -.98), (1.33, -1.02), (1.42, -1.07), (1.44, -BZ + .004), (1.34, -BZ + .004)]
rows, p0 = [], []
for i, (r, z) in enumerate(tier):
    rows.append(np.stack([r * SX * sin(a), CY - r * SY * cos(a), np.full(80, z)], 1)); p0.append(np.stack([a, np.full(80, r), np.full(80, z)], 1))
g = rings(rows); g.p0 = np.vstack(p0)
if g.normals()[80 * 8][0:2] @ (g.v[80 * 8][0:2] - [0, CY]) < 0:
    g.f = [f[::-1] for f in g.f]


def organ(t):
    a = np.arctan2(t.wx / SX, (CY - t.wy) / SY)
    r = np.hypot(t.wx / SX, (CY - t.wy) / SY)
    z = t.wz
    t.paint(t.ramp((z + BZ) / BZ, [(0, INK0), (.55, INK1), (1, INK2)]))
    fr = np.abs(a)
    span = 1.62                                                            # the keys run round the front and end under the wings
    for (r0, r1), kz in zip(KEYS, KZ):
        n = int(round(2 * span * r1 / .070))
        on = t.soft(r - r0 - .004) * t.soft(r1 + .004 - r) * (np.abs(z - kz + .018) < .035)
        t.paint(INK1, on)
        k = (a / span + 1) / 2 * n
        f = np.abs(k - np.floor(k) - .5) * 2 * span * r / n
        w = on * (fr < span)
        t.paint(t.ramp((r - r0) / (r1 - r0), [(0, BONE1), (.5, BONE2), (1, BONE3)]), w)
        gap = np.abs(k - np.round(k)) * 2 * span * r / n
        t.paint(INK2, w * t.soft(.0045 - gap))
        i = np.round(k).astype(int) % 7
        bl = np.isin(i, [1, 2, 4, 5, 6]) * w * t.soft(.0165 - gap) * t.soft(r0 + (r1 - r0) * .60 - r)
        t.paint(INK0, bl).raise_(.007, bl)
        lip = (np.abs(z - kz + .065) < .030) * t.soft(r - r1 - .008)
        t.paint(BONE2, lip * t.soft(.012 - np.abs(z - kz + .066))).paint(TEAL, lip * t.soft(.004 - np.abs(z - kz + .066)))
    c = (z < -.50) * (z > -1.0)                                            # the case: the rose in front, lancets round it
    s = a * 1.29
    v = z + .75
    t.paint(BONE2, c * np.maximum(t.soft(.012 - np.abs(z + .53)), t.soft(.012 - np.abs(z + .965))))
    keep = t.col.copy()
    m_ = c * t.soft(.200 - np.hypot(s, v))
    rosewindow(t, s, v, .185)
    t.col = keep * (1 - m_[:, None]) + t.col * m_[:, None]
    t.paint(BONE3, c * t.soft(.012 - np.abs(np.hypot(s, v) - .20)))
    N = 14
    k = np.round(a / (2 * pi) * N)
    sx = (a - k / N * 2 * pi) * 1.29
    sign(t, sx, v, .36, area=c * (np.abs(k) > .5))
    t.shade(.5, t.hollow, VIOLET)
    hem = z < -1.0
    t.paint(TEAL0, hem * 1.); lace(t, a * 1.4, 1.445 - r, .10, 1.4 * 2 * pi / 38, area=hem * 1.)


m.add(dens(g.paint('#ffffff').use('bone').brush(organ), 1.25), 'root')

# ---------------------------------------------------------------- armour: a rib cage of ivory over ink, stone, shoulders, gauntlets


def corset(t):
    z, x = t.wz, np.abs(t.wx)
    t.paint(t.ramp(z, [(Z(98), INK0), (Z(118), INK1), (Z(134), INK3)])).shade(.45, t.hollow, VIOLET)
    fr = t.wy < .12
    for i in range(6):
        c = Z(127.5 - 4.5 * i) + .30 * np.sqrt(np.clip(x, 0, 1)) * .35 - x * .62
        b = t.soft((.030 - .002 * i) * np.clip(1.15 - x / .40, .2, 1) - np.abs(z - c)) * t.soft(x - .035)
        t.paint(BONE2, b).raise_(.014, b).shade(.35, b * smoothstep(c - z, .0, .025), PLUM)
    s = t.soft(.026 - x) * fr
    t.paint(BONE3, s).raise_(.014, s)


m.shell(lambda c: lo(c.trunk - 1, c.z - 97, 133.5 - c.z), .07, brush=corset, mat='bone', share=.55, relax=6)


def sleeve(t):
    cloth(t, 1.2, 2.5)
    pinstripe(t, t.wz, .075, .014, k=.6)


m.shell(lambda c: lo(c.arm + 1, 137 - c.z, (.95 - c.fo) * 25), .040, brush=sleeve, share=.34, relax=6)
m.shell(lambda c: lo(c.arm, (c.fo - .45) * 25, (1.14 - c.fo) * 25), .075, brush=lambda t: (t.paint(t.ramp(t.wz, [(1.1, INK3), (1.6, INK1)])), t.paint(BONE2, t.stripes(t.wz * .8 + np.abs(t.wx) * .3, .13, .20))), share=.45, mat='metal')
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .012, brush=lambda t: t.paint(INK1).shade(.5, t.hollow, VIOLET).light(.25, smoothstep(t.n[:, 2], .3, .9), INK4), share=.26, mat='skin')
claws(m, 1, .125, .020); claws(m, -1, .10, .020)
pauldrons(m, 3, 1.25, .42, .62, .35, .14, cols=(BONE1, BONE2, BONE3), line=INK2, step=.17, droop=28)
gem(m, A(0, m.spot(0, 122)[0][1] - .085, Z(126)), A(0, -1, .12), .30)
for q, n in ((1, 'L'), (-1, 'R')):
    e, w_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
    d = unit(e - w_); o = unit(np.cross(d, A(0, 1, 0)) * q); o = o if o[0] * q > 0 else -o
    b = blade_([w_ + o * .075, w_ + d * .24 + o * .115, w_ + d * .46 + o * .17, w_ + d * .68 + o * .30], o, .080, .022)
    m.add(dens(b.paint('#ffffff').use('metal').brush(trim_(line=BONE2, w=.014)), 1.1), 'fore.' + n)
# the collar: a ruff of long lancets, open in front
RU = []
for i in range(11):
    r = math.radians(-125 + 25 * i) + pi
    k = .5 + .5 * math.cos(r - pi)
    d = unit(A(math.sin(r), -math.cos(r), .30 + .75 * k))
    o = A(0, nk[1], nk[2] - .02) + A(math.sin(r), -math.cos(r), 0) * .10
    b = blade_([o, o + d * .22, o + d * (.42 + .30 * k) + UP * .05], unit(np.cross(d, np.cross(UP, d))), .085, .016)
    b.p0[:, 2] += 4 * i
    RU.append(b)


def ruffle(t):
    i = np.floor((t.z + 1) / 4); z = t.z - 4 * i
    t.paint(t.ramp(z, [(0, BONE1), (.25, BONE2), (.6, BONE3)])).shade(.45, t.soft(.008 - np.abs(t.x)) * (z < .5), PLUM).paint(TEAL1, t.soft(.006 - np.abs(np.abs(t.x) - .038)) * (z < .30)).shade(.5, t.hollow, VIOLET)


m.add(dens(many(RU).paint('#ffffff').use('cloth').brush(ruffle), 1.2), 'chest')

# ---------------------------------------------------------------- no face: a helm of black iron with a beak-like ridge, two slits, and a crown of organ pipes
darkness(m, .092, .024, .40, .160, .01)
F = Mask_ = None
hz = m.HC
hl = []
az = np.linspace(-2.55, 2.55, 31)
for e in np.linspace(-.30, 1.50, 12):                                      # the dome, cut straight over the eyes
    lift_ = .075 + .05 * np.exp(-((e - .30) / .16) ** 2) * np.exp(-(az / 1.0) ** 2)
    cut = np.maximum(e, .17 + .20 * np.clip(np.abs(az) - .15, 0, .9) * (np.abs(az) < 1.15) - 9. * (np.abs(az) >= 1.15))
    hl.append(m.skull(az, cut, lift_ * U))
hg = loft(hl, 1, 1, .016 * U); hg.sharp = 180


def helm(t):
    x, z = (t.wx - hz[0]) / U, (t.wz - hz[2]) / U
    t.paint(t.ramp(z, [(-.3, INK0), (.2, INK2), (.55, INK3)])).paint(BONE2, t.soft((.020 - np.abs(x)) * U) * (t.wy < hz[1])).shade(.4, t.hollow, VIOLET)
    t.paint(BONE2, t.soft((.020 - np.abs(z - .125 - .19 * np.clip(np.abs(x) - .05, 0, 1))) * U) * (t.wy < hz[1]))


m.add(dens(hg.brush(helm).use('metal'), 1.4), 'head')
jw = blade_([hz + A(0, -.47, -.10) * U, hz + A(0, -.56, -.36) * U, hz + A(0, -.44, -.78) * U], A(0, -1, 0), .20 * U, .10 * U, 10)      # a long guard before mouth and chin
m.add(dens(jw.paint('#ffffff').use('metal').brush(trim_(line=BONE2, w=.008)), 1.4), 'head')
PI_ = []
for i, (x, h) in enumerate(((0, 1.45), (.13, 1.25), (-.13, 1.25), (.255, 1.02), (-.255, 1.02), (.365, .78), (-.365, .78))):
    d = unit(A(x * 1.5, .22, 1))
    o = hz + A(x, -.12 + .45 * abs(x), .46 - .55 * x * x) * U
    PI_.append(tube([o, o + d * h * .16 * U, o + d * h * .20 * U, o + d * h * .24 * U, o + d * h * U], [.058 * U, .064 * U, .040 * U, .064 * U, .066 * U], 9, 1, 'flat', sharp=180))


def pipes(t):
    z = (t.wz - hz[2]) / U
    t.paint(t.ramp(z, [(.4, BONE1), (.9, BONE2), (1.7, BONE3)]))


m.add(dens(many([x.paint('#ffffff').use('metal') for x in PI_]).brush(pipes), 1.1), 'head')
# black lace falls from the helm down her back
vpos = lambda u, k, o: np.stack([u * (.46 + 1.15 * k ** 1.2) * U, hz[1] + (.40 - .16 * u ** 2 + 1.35 * k ** .8) * U + o + .03 * k * np.cos(u * 9), hz[2] + (.30 - 4.3 * k - .10 * u ** 2) * U], -1)
vg = leaf_sheet(vpos, 27, 9, .014, lancets(5, .08))
m.add(dens(hang(m, vg.brush(mantle_(5, .08, 1., (1.4, 1.75), .26, crest=(.42, .56), w=.026, lining=(INK0, INK1, INK1))), vpos, 'head', xs=(-.6, .6), name='vl', most=20), 1.))

# ---------------------------------------------------------------- the wings: five coffins a side, spread like feathers from a spine of bone
WP = A(0, .34, Z(124))
COF = [(24, 1.95, 2.05), (47, 1.95, 1.95), (70, 1.80, 1.72), (94, 1.55, 1.45), (119, 1.25, 1.12)]       # degrees from upright, how far out the head stands, length
PB = []
for q, n in ((1, 'L'), (-1, 'R')):
    m.bone('wing.' + n, WP + A(q * .10, 0, 0), WP + A(q * .50, .05, .2), 'chest')
    arc_ = []
    for i, (dg, far, h) in enumerate(COF):
        r = math.radians(dg)
        d = unit(A(q * math.sin(r), .20, math.cos(r)))
        w = .64 - .045 * i
        o = WP + A(q * .16, .03 + .045 * i, 0) + d * (far - h + .40 + .035 * i)
        arc_.append(o + d * .10)
        ol = [(-.26 * w, 0), (.26 * w, 0), (.5 * w, h * .70), (.24 * w, h), (-.24 * w, h), (-.5 * w, h * .70)]
        dark = i % 2 == 1

        def art(t, w=w, h=h, dark=dark, ol=ol):
            d_, _ = t._way(t.x, t.z, np.array(ol, float), True, 1)
            fc = (np.abs(t.n @ np.array([0, -1, 0], np.float32)) > .45) * 1.
            c = (INK0, INK1, INK3) if dark else (BONE1, BONE2, BONE3)
            t.paint(t.ramp(t.z / h, [(0, c[0]), (.5, c[1]), (1, c[2])]))
            l1, l2 = (BONE2, TEAL) if dark else (INK2, TEAL1)
            t.paint(l1, fc * t.soft(.016 - np.abs(d_ - .042))).paint(l1, (1 - fc) * t.soft(.028 - np.abs(t.y)))
            t.paint(l1, t.band(t.z, h * .86, .060)).paint(l2, t.band(t.z, h * .86, .016))
            sign(t, t.x, t.z - h * .60, w * 1.05, area=fc, frame=BONE3 if dark else INK2)
            for z_ in (.16, .25, .34):
                t.paint(l1, fc * t.band(t.z, h * z_, .018) * t.soft(d_ - .055))
            t.shade(.4, t.hollow, PLUM)
        g = coffin(ol, .17)
        z_ = d; x_ = unit(np.cross(A(0, 1, 0), z_)); x_ = x_ * (1 if x_ @ A(math.cos(r), 0, -q * math.sin(r)) > 0 else -1); y_ = np.cross(z_, x_)
        g.v = o + np.outer(g.v[:, 0], x_) + np.outer(g.v[:, 1], y_) + np.outer(g.v[:, 2], z_)
        if np.linalg.det(np.array([x_, y_, z_])) < 0:
            g.f = [f[::-1] for f in g.f]
        b = m.bone(f'cof{i}.{n}', o, o + d * .5, 'wing.' + n)
        m.add(dens(g.use('bone', 180).brush(art), .95), b)
        PB.append((o + d * h, d, b))
    rib_ = [WP + A(q * .05, .04, -.30), WP + A(q * .12, .06, .15)] + [p + A(0, .06, 0) for p in arc_] + [arc_[-1] + A(q * .10, .05, -.42)]
    m.add(dens(tube(rib_, [.050, .062] + [.060, .056, .052, .046, .040] + [0.], 8, 3, 'none', sharp=180).paint('#ffffff').use('bone').brush(lambda t: (bone(t, t.wz, 1., 3.), t.shade(.45, t.stripes(t.z, .13, .16), PLUM))), 1.), 'wing.' + n)
    m.soft.append(dict(bones=['wing.' + n], w=.5, gain=.25, amp=.8, axis=(0, 0, q), most=14))

# ---------------------------------------------------------------- the lance: her umbrella, shut, its ribs are blades
O = A(*m.grip[-1][0])
m.bone('lance', O, O + UP * .5, 'root')
L0, L1 = 1.35, 2.15
sh = tube([O - UP * L0, O, O + UP * (L1 - 1.1)], [.030, .030, .030], 8, 1, sharp=180)
hk = tube(O + np.array([(0, 0, -L0 + .02), (0, 0, -L0 - .10), (0, -.07, -L0 - .19), (0, -.17, -L0 - .14), (0, -.21, -L0 + .04)]), [.034, .040, .042, .032, 0.], 8, 3, 'none', sharp=180)
m.add(many([x.paint('#ffffff').use('metal') for x in (sh, hk)]).brush(lambda t: (bone(t, t.wz, .4, 2.4), t.paint(INK2, np.maximum.reduce([t.band(t.wz, O[2] + z, .05) for z in (-.24, .24, .62)])))), 'lance')
aa = np.linspace(0, 2 * pi, 64, endpoint=False)
s8 = np.abs(np.cos(aa * 4))
prf = [(L1 - 1.18, .06, 0), (L1 - 1.12, .20, 1), (L1 - .98, .205, 1), (L1 - .60, .155, .9), (L1 - .20, .085, .7), (L1 + .10, .040, .3), (L1 + .52, .002, 0)]
rows = [np.stack([r * (1 - .42 * f * (1 - s8)) * sin(aa), -r * (1 - .42 * f * (1 - s8)) * cos(aa), z - .11 * f * (s8 ** 2) * (i == 1)], 1) + O for i, (z, r, f) in enumerate(prf)]
g = rings(rows, True)


def shut(t):
    a = np.arctan2(t.wx - O[0], O[1] - t.wy); z = t.wz - O[2]
    f = np.abs(np.cos(a * 4))
    t.paint(t.ramp(z, [(.9, INK2), (1.6, INK1), (2.2, INK2)])).shade(.5, 1 - f, VIOLET).paint(BONE2, smoothstep(f, .955, .985) * (z < 2.25)).paint(BONE3, z > 2.16)
    lace(t, a * .2, z - L1 + 1.24, .13, .2 * 2 * pi / 8, area=(z < L1 - .95) * 1.)


m.add(dens(g.paint('#ffffff').use('cloth').brush(shut), 1.2), 'lance')
# the flame over her open claw
m.bone('flame', A(*m.grip[1][0]), A(*m.grip[1][0]) + UP * .3, 'root')
for g in flame(.42, .105):
    m.add(g.move(*m.grip[1][0]), 'flame')

m.budget = 70000
HIT = A(0, -6.2, 1.2)
effects(m, hit=tuple(HIT), ward=(0, -2.0, 0), W=1.2, H=2.7, big=1.5, ribs=7, clods=6, pit=(3.3, 3.1), wisps=0, windows=3)
NO = []
for i, (top, d, b) in enumerate(PB):
    n = fx_bone(m, f'fx_note{i}', top + [0, 0, BZ], d); NO.append(n)
    m.add(wisp(.95, .085, .7, .15, 12, phase=i * 1.7).aim((0, 0, 0), d).move(*(top + [0, 0, BZ])), n)

# ---------------------------------------------------------------- moves
GR = A(-.98, -.55, 1.84)


def pose(at=(0, 0, 0), along=(-.42, -.18, .90), claw=0., lean=0, turn=0, head=(0, 0, 0), wing=0., lift_=0.):
    """at: the lance hand from its place, claw: 0 open at the hip towards the rival .. 1 raised high, wing: degrees both wings close to the front, lift_: she rises."""
    p = {'hips': dict(rot=(5 + lean * .3, -3, 8 + turn * .4), loc=(.05, 0, -.02 + lift_)), 'spine': (2 + lean * .3, 3, 6 + turn * .2), 'chest': (4 + lean * .4, 5, 8 + turn * .4), 'neck': (0, 0, -4), 'head': (-9 + head[0], -4 + head[1], -18 + head[2]), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .12, .02, an[2]), (q * .2, -1, 0), q * 8)
        p['wing.' + k] = (0, 0, -q * wing)
    m.hold(p, -1, GR + A(*at) + A(0, 0, lift_), unit(A(*along)), (.95, .1, .3), (-.8, .6, -.7))
    h = (A(.74, -.84, 2.04) * (1 - claw) + A(.64, -.55, 2.80) * claw) + A(0, 0, lift_)
    m.hold(p, 1, h, unit(A(-.35, -.05, .93)), unit(A(-.20, -.50, .85) * (1 - claw) + A(-.1, -.95, .3) * claw), (.95, .35, -.6))
    return p


def live_(tr, L):
    ks = {0: 1., L: 1., **tr}
    x = sorted(ks); v = pchip(x, [float(ks[i]) for i in x], np.arange(L + 1))
    c = carried(m, 'lance')

    def live(a, f):
        c(a, f)
        h = a.at('hand.L', m.grip[1][0])
        R = a.d('hand.L').to_quaternion() @ Vector(m.grip[1][2])
        s = max(v[f] * (1 + .05 * math.sin(f * 2 * pi / 16)), .001)
        a.put('flame', h + R * .06 + Vector((0, 0, .10)), None, s)
    return live


READY = pose()
m.stance(READY)
play_ = lambda n, L, poses, K, tr=None, root=None, **kw: m.play(n, L, poses, K, live_(tr or {}, L), root=root or {0: (0, 0, BZ), L: (0, 0, BZ)}, **kw)
L = 96
play_('idle', L, {0: READY, 48: pose(lean=-3, head=(2, 0, 6), wing=-5, lift_=.02), L: READY}, m.blink({}, 34, 82), loop=True, step=3)
H = 37
K = eyes_({}, (0, 1), (16, .5), (H - 3, .5), (H + 2, 1.5), (87, 1))
ribs_up(m, K, H, 16)
crumbs(m, K, H - 2, (0, HIT[1], .1), 1.3, 1.0)
ring_(m, K, H - 5, (0, -.2, 0), 1.6, 16)
for i, (top, d, b) in enumerate(PB):                                       # every coffin sounds: it shoots out and falls back
    t = H - 6 + (i * 3) % 9
    for f, z in ((t - 2, -.05), (t + 2, .30), (t + 6, -.03), (t + 10, .06), (t + 14, 0), (H + 30, 0)):
        K.setdefault(f, {})[b] = dict(loc=tuple(d * z))
    show(m, K, NO[i], (t, (.5, .1, .5)), (t + 5, 1.), (t + 13, (1.15, 1.2, 1.15), tuple(d * .35), (0, 0, 60)), (t + 21, (.3, .4, .3), tuple(d * .95), (0, 0, 100)))
RISE = pose((-.05, .12, .32), (-.30, .30, .90), 1., -7, -14, (-6, 0, 0), -16, .10)
CUT = pose((.35, -.52, .10), (.10, -.88, .30), .2, 9, 26, (6, 0, 4), 14, .02)
play_('attack', 87, {14: RISE, 25: RISE, 33: CUT, H + 18: CUT, 72: pose(wing=-4), 87: READY}, K, {14: 1.7, 30: 1.7, H: .3, 72: 1}, hit=H)
K = eyes_({}, (0, 1), (14, .5), (48, .5), (64, 1))
window_(m, K, 14, 48, 30)
SH = lambda b=0: pose((.62, -.18, -.05), (.80, -.10, .45), .15, 6 + b, 4, (8, 0, 8), 74 - b, -.05)
play_('defend', 66, {12: SH(), 29: SH(), 32: SH(6), 39: SH(), 48: SH(), 66: READY}, K, {12: .6, 48: .6}, guard=(14, 48))
S = 66
K = eyes_({}, (0, .05), (43, .05), (49, 1.5), (S, 1))
open_grave(m, K, 1, 44)
crumbs(m, K, 15, (0, 0, .05), 2.2, .7)
for i, (top, d, b) in enumerate(PB):
    t = 30 + 2 * (i % 5)
    for f, z in ((0, -.85), (t, -.85), (t + 5, .10), (t + 9, -.02), (t + 12, 0), (S, 0)):
        K.setdefault(min(f, S), {})[b] = dict(loc=tuple(d * z))
SL = pose((.45, -.05, .0), (.30, -.05, .95), 0, 8, 0, (22, 0, 14), 60, -.12)
play_('summon', S, {0: SL, 38: SL, 50: pose((-.05, .05, .15), (-.40, .05, .92), .8, -6, 0, (-6, 0, 0), -18, .08), S: READY}, K, {0: .02, 44: .02, 51: 1.6},
      root={0: (0, 0, BZ - 5.2), 4: (0, 0, BZ - 5.1), 32: (0, 0, BZ + .03), 36: (0, 0, BZ), S: (0, 0, BZ)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=-9, zoom=1.42, shift=(0, .13), fov=42), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
