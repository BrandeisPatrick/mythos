"""Sandwyrm: a dragon baked as a baguette. The crust has torn into scales with the oven still glowing between them, the filling stands in the split back
as its crest, and the wings are leaves of cured ham on ribs of breadstick."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('sandwyrm', 'Sandwyrm, the Crackling Coil', deck='Kitchen', role='recipe', needs=['loafric', 'emmentail', 'tomatoad'], attribute='FIRE', type='Dragon', level=7,
            atk=2800, defense=2200, accent='#ff6a4d', range='ranged',
            lore='You hear it before you see it: the crust breaks at every turn. The chilli you only notice when it is too late to be polite.')
lids_as_light(m)
# the way of the body, from the tip of the tail over the back up the neck
P0 = np.array([(.95, 2.75, .52), (1.12, 2.25, .34), (.80, 1.78, .42), (.28, 1.38, .72), (0, .86, 1.02), (0, .30, 1.20), (0, -.26, 1.34), (0, -.72, 1.72), (0, -.86, 2.26), (0, -1.02, 2.72), (0, -1.40, 2.94)])
RAD = [.02, .09, .16, .25, .37, .44, .46, .36, .27, .235, .20]
BASE = 5
PT, RT = spline(P0, 9), spline(np.array(RAD)[:, None], 9)[:, 0]
DS = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PT, axis=0), axis=1))])
FULL = DS[-1]
AT = [float(DS[9 * i]) for i in range(len(P0))]


def frame(s):
    """At s metres along the body: place, direction, side, back, radius."""
    p = np.array([np.interp(s, DS, PT[:, i]) for i in range(3)])
    a, b = (np.array([np.interp(np.clip(s + e, 0, FULL), DS, PT[:, i]) for i in range(3)]) for e in (-.06, .06))
    t = (b - a) / np.linalg.norm(b - a)
    k = float(smoothstep(s, AT[6] - .1, AT[8]) * (1 - smoothstep(s, AT[8], AT[10])))
    d = np.array((0, k, 1 - k * .8))
    d -= t * (d @ t)
    d /= np.linalg.norm(d)
    return p, t, np.cross(t, d), d, float(np.interp(s, DS, RT))


m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', P0[BASE], P0[BASE] + (0, 0, .3), 'root')
S, T = m.chain('s', P0[BASE:], 'hips'), m.chain('t', P0[BASE::-1], 'hips')
m.bone('cr', P0[BASE] + (0, 0, .1), P0[BASE] + (0, 0, .5), 'hips')
CS, CT = m.chain('cs', P0[BASE:], 'cr'), m.chain('ct', P0[BASE::-1], 'cr')
HD = P0[-1] + (0, -.10, .02)
m.bone('head', HD, HD + (0, -.6, -.05), S[-1])
m.bone('jaw', HD + (0, -.02, -.12), HD + (0, -.6, -.22), 'head')
EY = HD + (.165, -.27, .125)
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'head')
F, B = ((.36, -.30, 1.16), (.70, -.18, .72), (.62, -.46, .24)), ((.36, .72, .98), (.72, .52, .66), (.66, .92, .24))
quad_bones(m, F, B, dict(f=S[0], b='hips'))
WG = [(.26, -.02, 1.62), (.95, .30, 2.55), (1.75, .42, 3.42)]
m.chain('wing', WG, S[0], '.L')
m.bone('wtip.L', WG[2], (2.5, .75, 3.6), 'wing2.L')
m.mirror_bones()
for i in range(3):
    m.bone(f'fx_glob{i + 1}', (0, -2.1, 2.75), (0, -2.1, 3.05), 'root')
m.bone('fx_burst', (0, -6.3, 1.2), (0, -6.3, 1.7), 'root')
m.bone('fx_ring', (0, -6.3, .02), (0, -6.3, .4), 'root')
m.bone('fx_ward', (0, -2.4, 1.8), (0, -2.4, 2.4), 'root')

# ---- the baguette
SL0, SL1 = AT[2] + .20, FULL - .34
open_ = lambda s: smoothstep(s, SL0, SL0 + .7) * smoothstep(s, SL1, SL1 - .5)
n_s, sides = 78, 32
v, own, f = [], [], []
A = np.linspace(-np.pi, np.pi, sides, endpoint=False)
for i in range(n_s + 1):
    s = FULL * i / n_s
    p, t, sd, bk, r = frame(s)
    o_ = float(open_(s))
    for a in A:
        w = math.exp(-(a / .42) ** 4) * o_
        lip = math.exp(-((abs(a) - .64) / .15) ** 2) * o_
        q = r * (1 - .38 * w + .13 * lip)
        v.append(p + sd * math.sin(a) * q + bk * math.cos(a) * q)
for i in range(n_s):
    f += [(i * sides + j, (i + 1) * sides + j, (i + 1) * sides + (j + 1) % sides, i * sides + (j + 1) % sides) for j in range(sides)]
for i, rev in ((0, 1), (n_s, 0)):
    c = len(v)
    v.append(frame(FULL * i / n_s)[0])
    f += [(i * sides + j, i * sides + (j + 1) % sides, c)[::-1 if rev else 1] for j in range(sides)]
bag = Geo(v, f, sharp=180)
if sum(np.dot(bag.v[q[0]], np.cross(bag.v[q[1]], bag.v[q[2]])) for q in bag.f) < 0:
    bag.f = [q[::-1] for q in bag.f]
bag.p0 = bag.v.copy()
FS = np.linspace(0, FULL, 240)
FR = [frame(s) for s in FS]
FP, FT, FB, FN = (np.array([q[i] for q in FR]) for i in range(4))
FO, FRd = open_(FS), np.array([q[4] for q in FR])


def along(t):
    w = np.stack([t.wx, t.wy, t.wz], 1)
    k = np.zeros(len(w), int)
    for a in range(0, len(w), 60000):
        k[a:a + 60000] = np.argmin(((w[a:a + 60000, None] - FP[None]) ** 2).sum(2), 1)
    d = w - FP[k]
    s = FS[k] + (d * FT[k]).sum(1)
    d -= FT[k] * (d * FT[k]).sum(1)[:, None]
    return s.astype(np.float32), np.arctan2((d * FB[k]).sum(1), (d * FN[k]).sum(1)).astype(np.float32), k


def hide(t):
    s, a, k = along(t)
    up = np.cos(a)
    r = np.maximum(FRd[k], .10)
    o_ = FO[k]
    t.paint(t.ramp(up, [(-1, '#5a2812'), (-.3, TOAST), (.3, MID), (.9, PALE)]))
    t.paint('#7c3a14', smoothstep(t.noise(.35, 3, 3, on='w'), -.05, .8) * .6)
    # crust torn into scales: each has a lifted, burnt lip, and the oven glows underneath
    size = .20
    rel, sh, idn = t.scales(a * .38, s, size, 1.25, 3)
    on = t.soft(np.abs(a) - .80, .05) * t.soft(2.25 - np.abs(a), .05)
    on = np.maximum(on, (1 - smoothstep(o_, .02, .2)) * t.soft(2.25 - np.abs(a), .05))
    glow = smoothstep(s, AT[5], AT[7]) * smoothstep(np.abs(a), .7, 1.6) * .9
    t.shade(.20, idn * on, DARK).light(.30, on * smoothstep(rel, .62, .95), '#ffd890').raise_(.016, rel * on)
    t.paint('#2e120a', sh * on * .9)
    t.paint('#ff8a1e', smoothstep(sh, .22, .5) * on * glow).paint('#ffe08a', smoothstep(sh, .55, .8) * on * glow)
    # belly: broad plates of pale crumb, one row
    b = t.soft(np.abs(a) - 2.25, .04)
    pl = (s / .19) % 1
    t.paint(t.ramp(pl, [(0, '#7a3d18'), (.16, '#d9a45c'), (.6, '#f4d59a'), (1, '#ffe9bc')]), b).raise_(.014, pl * b)
    t.paint('#4a2010', t.band(np.abs(a), 2.25, .06, .02))
    # the split
    inn = t.soft(.50 - np.abs(a) + .05 * t.noise(.12, 3, 2), .04) * smoothstep(o_, .1, .4)
    crumb(t, inn, 5, 1.1)
    t.shade(.6, inn * smoothstep(np.abs(a), .30, .0), '#a85a1c')
    lip = np.exp(-((np.abs(a) - .60) / .08) ** 2) * o_
    t.paint(DARK, lip * .9).light(.35, np.exp(-((np.abs(a) - .72) / .05) ** 2) * o_, '#ffd890').raise_(.010, lip)
    t.shade(.5, t.hollow, '#3a120c')


m.add(satin(bag, hide), bones=S + T, power=7)


# ---- the filling as crest: dark lettuce both sides, slices of tomato as plates, carrots as spines, cheese that ran over the crust
def leaf_strip(sg, seed):
    n, rows, v, ow = 116, 5, [], []
    q = np.random.RandomState(seed).uniform(0, 6, 3)
    for i in range(n + 1):
        s = SL0 + .16 + (SL1 - SL0 - .30) * i / n
        p, t, sd, bk, r = frame(s)
        o_ = (float(open_(s)) * .75 + .25) * (.6 + r)
        wv, w2 = math.sin(s * 15 + q[0] + math.sin(s * 5 + q[1])), math.sin(s * 31 + q[2])
        for sgn in (1, -1):
            for j in range(rows):
                u = j / (rows - 1) if sgn > 0 else 1 - j / (rows - 1)
                h = r * .58 + (.36 * u - .12 * u ** 3) * o_ + (.055 * math.cos(s * 15 + q[0]) + .02 * w2) * u ** 2 * o_
                x = sg * (.05 + (.30 * u ** 1.5 + .06 * wv * u ** 2 + .02 * w2 * u ** 2) * o_)
                v.append(p + sd * x + bk * h + sd * sgn * .011 * (1 - .7 * u ** 3))
                ow.append((s, u, 0))
    K = rows * 2
    g = Geo(v, [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n) for j in range(K)], sharp=180)
    if sg < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.array(ow)

    def fn(t):
        leafy(t, t.y, t.x)
        t.shade(.42, 1., '#16502e')
        t.light(.3, smoothstep(t.y, .9, 1), '#d8f08a')
    return satin(g, fn)


for sg in (-1, 1):
    m.add(leaf_strip(sg, 3 + sg), bones=CS + CT, power=7)


def put(g, s, h, tilt=0., x=0.):
    p, t, sd, bk, r = frame(s)
    g.rot(tilt, 0, 0)
    g.v = g.v[:, :1] * sd + g.v[:, 1:2] * t + g.v[:, 2:] * bk + p + bk * (r * .55 + h) + sd * x
    if np.dot(np.cross(sd, t), bk) < 0:
        g.f = [q[::-1] for q in g.f]
    return g


NP = 9
to, ca = [], []
for i in range(NP):
    s = SL0 + .50 + i * (SL1 - SL0 - .85) / (NP - 1)
    k = .55 + .55 * math.sin(math.pi * min(i / (NP - 1) * .85 + .12, 1))
    R_ = .30
    g = cutlet(circle(R_ * k, 20), .070, .4, 3)
    q = g.p0 / (R_ * k, R_ * k, 1)
    g.rot(90, 0, 0)
    put(g, s, .20 * k, 24)
    g.p0 = q
    to.append(g)
    if i < NP - 1:                                                               # a pointed carrot behind every slice, all swept back
        s2 = s + .5 * (SL1 - SL0 - .85) / (NP - 1)
        L = .72 * k
        c = tube([(0, 0, -.05), (0, .0, L * .4), (0, -.07 * L, L * .75), (0, -.20 * L, L)], [.070, .062, .036, 0], 10, 3, sharp=180)
        ca.append(put(c, s2, .06, 40))


def tomato(t):
    q = np.hypot(t.x, t.y)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#7c0c12'), (0, '#c81e18'), (1, '#f0452c')]))
    tomato_cut(t, t.x * .30, t.y * .30, .30, t.soft(.96 - q, .03), 6)
    t.shade(.4, t.hollow, RED_D)


def carrot(t):
    t.paint(t.ramp(t.n[:, 2] + t.noise(.2, 3, 2) * .2, [(-1, '#a83a08'), (0, '#e8681a'), (1, '#ff9c3c')]))
    d_ = (t.z / .085 + .12 * np.sin(np.arctan2(t.y, t.x) * 2)) % 1
    k = t.soft(.13 - np.abs(d_ - .5), .07)
    t.shade(.35, k, '#8a2606').raise_(-.007, k)
    t.shade(.3, t.hollow, '#8a2606')


m.add(wet(join(to), tomato), bones=CS + CT, power=9)
m.add(satin(join(ca), carrot), bones=CS + CT, power=9)
# the cheese
n, rows, v, ow = 120, 5, [], []
for sg in (-1, 1):
    for i in range(n + 1):
        s = SL0 + .55 + (SL1 - SL0 - 1.0) * i / n
        p, t, sd, bk, r = frame(s)
        ln = .92 + .10 * math.sin(s * 7 + sg) + .55 * max(0, math.sin(s * 5.2 + sg * 1.3)) ** 5 + .35 * max(0, math.sin(s * 8.7 - sg)) ** 7
        ln = .48 + (ln - .48) * min(1, i / 8, (n - i) / 8)
        for sgn in (1, -1):
            for j in range(rows):
                u = j / (rows - 1) if sgn > 0 else 1 - j / (rows - 1)
                a = .46 + (ln - .46) * u
                q = r * (1 + .13 * math.exp(-((a - .64) / .15) ** 2)) + (.034 if sgn > 0 else -.012) * (1 - u ** 4 * .8)
                v.append(p + sd * sg * math.sin(a) * q + bk * math.cos(a) * q)
                ow.append((s, 0, (1 - u) * .25))
K = rows * 2
f = [(o0 + i * K + j, o0 + i * K + (j + 1) % K, o0 + (i + 1) * K + (j + 1) % K, o0 + (i + 1) * K + j) for o0 in (0, (n + 1) * K) for i in range(n) for j in range(K)]
half = len(f) // 2
g = Geo(v, [q[::-1] for q in f[:half]] + f[half:], sharp=180)
if (g.normals()[(n + 1) * K + 5 * K + 1] @ (g.v[(n + 1) * K + 5 * K + 1] - frame(SL0 + .6)[0])) < 0:
    g.f = [q[::-1] for q in g.f]
g.p0 = np.array(ow)
m.add(satin(g, cheese()), bones=CS + CT, power=7)

# ---- the head: a wedge of crust plates, hard brow, clean jaw
hs = [tube([HD + (0, .22, .0), HD + (0, -.02, .04), HD + (0, -.34, .02), HD + (0, -.66, -.04), HD + (0, -.92, -.09)], [(.20, .20), (.235, .20), (.185, .145), (.13, .10), (.075, .06)], 20, 5),
      tube([HD + (.13, .10, .12), HD + (.155, -.22, .155), HD + (.10, -.48, .085)], [.07, .075, .03], 10, 4), tube([HD + (-.13, .10, .12), HD + (-.155, -.22, .155), HD + (-.10, -.48, .085)], [.07, .075, .03], 10, 4),
      tube([HD + (.18, .08, -.06), HD + (.21, -.14, -.05), HD + (.13, -.42, -.07)], [.08, .085, .04], 10, 3), tube([HD + (-.18, .08, -.06), HD + (-.21, -.14, -.05), HD + (-.13, -.42, -.07)], [.08, .085, .04], 10, 3),
      ball((.035, .06, .03), 10, 6).move(*(HD + (.05, -.86, -.045))), ball((.035, .06, .03), 10, 6).move(*(HD + (-.05, -.86, -.045)))]
sku = fuse(hs, .026, 4, 5200)


def face(t):
    armour(2.55, 3.15, more=None, seed=9)(t)
    y, x, z = t.wy - HD[1], np.abs(t.wx), t.wz - HD[2]
    up = smoothstep(t.n[:, 2], .1, .5)
    c = t.edge(-y, .20 - 1.1 * x * 0 + .9 * x, .008) * up                          # two plates over the muzzle, their rims burnt and lifted
    for y0 in (.40, .62):
        d = -y - y0 + .8 * x
        t.paint(DARK, t.band(d, 0, .030, .006) * up).raise_(.012, t.soft(d, .008) * t.soft(.18 - d, .06) * up)
        t.light(.4, t.band(d, .026, .020, .006) * up, '#ffd890')
    for s in (-1, 1):                                                              # a glowing crack from the eye to the cheek
        l = t.line([(HD[1] - .10, HD[2] + .02), (HD[1] + .02, HD[2] - .03), (HD[1] + .10, HD[2] + .01), (HD[1] + .20, HD[2] - .05)], .030, 'side', taper=.8)
        t.paint(DARK, l)
        t.paint('#ff8a1e', t.line([(HD[1] - .10, HD[2] + .02), (HD[1] + .02, HD[2] - .03), (HD[1] + .10, HD[2] + .01), (HD[1] + .20, HD[2] - .05)], .014, 'side', taper=.8))
    sk = t.soft(.10 - np.hypot((y + .28) * .62, (z - .115) * 1.4), .03) * smoothstep(np.abs(t.n[:, 0]), .2, .5)
    t.paint('#1c0a06', sk * .9)                                                    # the eye lies in shade
    n = t.soft(.020 - np.hypot(x - .055, (y + .895) * .7), .005) * t.soft(z + .09, .01)
    t.paint('#1c0a06', n)
    t.paint(DARK, t.soft(-.10 - z - .10 * (y + .9) * -.4, .012) * t.soft(-y - .18, .04) * .85)       # the hard dark edge the teeth grow from


m.add(satin(sku, face), 'head')
jw = fuse([tube([HD + (0, .02, -.15), HD + (0, -.34, -.205), HD + (0, -.66, -.215), HD + (0, -.84, -.205)], [(.165, .065), (.125, .05), (.095, .042), (.055, .03)], 16, 5), tube([HD + (0, -.78, -.23), HD + (0, -.86, -.30), HD + (0, -.84, -.40)], [.045, .032, 0], 8, 3)], .024, 4, 1300)


def jaw_p(t):
    armour(2.3, 2.95, seed=4)(t)
    t.paint('#2a0a0e', smoothstep(t.n[:, 2], .35, .7))


m.add(satin(jw, jaw_p), 'jaw')


def fangs(z, sg, rows):
    gs = []
    for y, x, h in rows:
        for s in (-1, 1):
            gs.append(tube([HD + (s * x, y, z - sg * .03), HD + (s * x, y + .004, z + sg * h * .55), HD + (s * x * .97, y + .03, z + sg * h)], [.021, .018, 0], 8, 2, sharp=180))
    return satin(join(gs), lambda t: t.paint(t.ramp((t.wz - HD[2] - z) * sg / .1, [(0, '#c9925a'), (.7, '#fff0d2')])))


m.add(fangs(-.125, -1, ((-.86, .052, .085), (-.75, .085, .125), (-.64, .105, .075), (-.53, .125, .065), (-.42, .145, .055))), 'head')
m.add(fangs(-.185, 1, ((-.80, .050, .080), (-.69, .078, .055), (-.58, .092, .055), (-.47, .105, .045))), 'jaw')
slits(m, 'head', EY, .125, (.86, -.60, .16), 14, depth=.12, socket=False)
bw = tube([HD + (.185, .06, .215), HD + (.215, -.14, .205), HD + (.195, -.32, .165), HD + (.125, -.50, .085)], [(.030, .024), (.044, .030), (.038, .026), (.014, .012)], 8, 4, sharp=180)
m.add(satin(bw, armour(2.7, 3.3, seed=2)), 'head', mirror=True)
# four horns: two long carrots, two cheek blades of crust
hr = tube([HD + (.12, .06, .15), HD + (.20, .26, .30), HD + (.30, .62, .44), HD + (.36, 1.02, .46), HD + (.34, 1.36, .36)], [.085, .088, .066, .038, 0], 14, 5, sharp=180)
m.add(satin(hr, carrot), 'head', mirror=True)
ck = tube([HD + (.17, .06, -.06), HD + (.27, .24, -.04), HD + (.38, .48, .04), HD + (.44, .72, .16)], [(.05, .085), (.045, .085), (.03, .05), (0, 0)], 10, 4, sharp=180)
m.add(satin(ck, armour(2.6, 3.2, seed=6)), 'head', mirror=True)
rf = lettuce(circle(.24, 60), inner=.5, out=.26, waves=8, amp=.05, droop=.10, seed=5, seg=80, rows=5)
a_ = rf.art
rf.art = lambda t: (a_(t), t.shade(.42, 1., '#16502e'))
rf.warp(lambda v: v * np.where(v[:, 1:2] < 0, .62, 1.12))                       # hardly a bib below, a mane above
m.add(rf.rot(66, 0, 0).move(*(P0[-1] + (0, .16, -.02))), S[-1])


# ---- wings: ribs of breadstick, skin of cured ham
def rib(pts, r):
    return tube(pts, r, 10, 5, sharp=180)


W0, W1, W2 = (np.array(q) for q in WG)
tips = [W2 + (.95, .55, .50), W2 + (1.10, .95, -.45), W2 + (.62, 1.25, -1.30), W2 + (-.18, 1.25, -1.88)]
arm_ = [W0 - (.06, .0, .14), W0, (W0 + W1) / 2 + (.02, .06, -.06), W1, (W1 + W2) / 2 + (.0, -.04, .06), W2]
m.add(satin(rib(arm_, [.10, .115, .095, .085, .070, .062]), armour(1.2, 3.4, ends=None)), bones=['wing1.L', 'wing2.L'], power=7, mirror=True)
fr = [[W2, W2 * .45 + q * .55 + np.array(b), q] for q, b in zip(tips, ((.02, -.08, .16), (.12, -.05, .14), (.14, .0, .14), (.08, .02, .10)))]
for q in fr:
    m.add(satin(rib(q, [.052, .040, 0]), armour(1.6, 3.8)), bones=['wing2.L', 'wtip.L'], power=5, mirror=True)
m.add(iron(claw(.05, .30, .5)).aim(W2, (-.1, -.45, 1), (0, -1, 0)), 'wing2.L', mirror=True)
root = [W2, W1 * .6 + W0 * .4 + np.array((.05, .55, -.35)), W0 + (.02, .95, -.35)]
root[2] = W0 + (.02, .95, -.45)
mb = membrane(fr + [root, [W2, W1, W0 + (.0, .10, -.05)]], scallop=.24, res=9, cross=7, thick=.020, sag=.10)
# own coordinates: x across from rib to rib, z from the hand outwards
RW = len(mb.v)


def ham_skin(t):
    p = np.stack([t.wx, t.wy, t.wz], 1)
    c = np.array((1., 1., 1.))
    x = np.abs(t.wx)
    q = np.sqrt((x - W2[0]) ** 2 + (t.wy - W2[1]) ** 2 + (t.wz - W2[2]) ** 2)
    a = np.arctan2(t.wz - W2[2], x - W2[0])
    t.paint(t.ramp(q / 2.0, [(0, '#5a0c1c'), (.35, '#a81e30'), (.75, '#d8404a'), (1, '#f07a72')]))
    v = np.abs(t.noise(.10, 8, 2, on=(a * 1.6, q * .22, q * 0)))                     # streaks of fat run out from the hand like veins
    fat = t.soft(.075 - v, .05) * smoothstep(q, .25, .7)
    t.paint('#ffdcc8', fat * .85).raise_(.006, fat)
    e = np.abs(t.noise(.35, 4, 2, on=(a * 1.2, q * .5, q * 0)))
    t.shade(.35, smoothstep(e, .5, .05), '#4a0a1e')
    t.shade(.35, t.hollow, '#4a0a1e')


m.add(satin(mb, ham_skin), bones=['wing1.L', 'wing2.L', 'wtip.L'], power=4, mirror=True)

# ---- four legs of baked crust, iron claws
for p, pts, r, st in (('f', F, (.19, .215, .16, .125), .24), ('b', B, (.20, .235, .155, .12), .24)):
    h, k, a = (np.asarray(q, float) for q in pts)
    m.add(satin(tube([h + (-.14, 0, .06), h, h * .5 + k * .5, k], [r[0], r[1], r[1] * .95, r[2]], 16, 4, sharp=180), armour(.2, 1.5, .18, .6)), bones=[p + 'leg1.L'], mirror=True)
    m.add(satin(tube([k + (0, 0, .02), k * .8 + a * .2, k * .5 + a * .5, a], [r[2] * .9, r[2] * 1.25, r[2] * 1.05, r[3]], 16, 4, sharp=180), armour(0., 1.1, .16, .6)), bones=[p + 'leg2.L'], mirror=True)
    m.add(iron(claw(.055, .30, .3)).aim(k + (.02, .10, .02), (.25, 1, .35), (0, 0, -1)), p + 'leg2.L', mirror=True)
    for g in talon(st, 3, 28, 1.5, .85, armour(-.2, .9)):
        m.add(g.rot(0, 0, 14).move(*a), p + 'foot.L', mirror=True)

# ---- effects: hot sauce
for i, (r, h) in enumerate(((.24, .85), (.19, .65), (.14, .5))):
    g = tube([(0, h * .75, .05), (0, h * .3, .02), (0, -.10, 0), (0, -.24, 0)], [0, r * .55, r, 0], 14, 5, sharp=180).move(0, -2.1, 2.75)
    g.paint('#e3261a', 1.).tint('#ffb03a', smoothstep(g.v[:, 2], 2.75, 2.75 + r))
    m.add(g.use('fx'), f'fx_glob{i + 1}', fx=True)
crumbs(m, 'fx_burst', (0, -6.3, 1.2), 18, 1.4, .12, ('#e3261a', '#ff7a4a', '#ffab4a', LEAF), 1.)
shock(m, 'fx_ring', (0, -6.3, .02), 1.2, .09, '#ff6a4d')
napkin(m, 'fx_ward', (0, -2.4, 1.8), 1.5)

# ---- moves
def sp(up=(), tail=(), pose=None):
    out = {}
    for A_, B2, r in ((S, CS, up), (T, CT, tail)):
        for a, b, k in zip(A_, B2, r):
            out[a] = out[b] = tuple(k)
    return merge(out, pose or {})


W_ = lambda u, v=0., tip=0.: {**both('wing1', 0, -u, 0), **both('wing2', 0, -v, 0), **both('wtip', 0, -tip, 0)}
N_ = lambda x, z=0.: [(0, 0, 0), (x * .5, 0, z * .3), (x, 0, z), (x * .7, 0, z), (x * .3, 0, z * .5)]
ST = merge(sp(N_(-5, 9), [(0, 0, 0), (0, 0, -6), (0, 0, -8), (0, 0, -8), (0, 0, -6)]), W_(3, 0), {'hips': dict(loc=(0, 0, .0), rot=(0, 0, -14)), 'head': (4, 0, 12), 'jaw': (24, 0, 0)})
m.stance(ST)
plant(m)
TW = [dict(bones=[a[i] for i in range(1, 5)], axis='z', amp=4, lag=.12) for a in (T, CT)]
m.clip('idle', 90, {0: {}, 45: merge(sp(N_(3, -5)), W_(7, -4, -3), {'hips': dict(loc=(0, 0, -.035)), 'head': (-4, 0, -9), 'jaw': (4, 0, 0)}), 90: {}}, loop=True, wave=TW)
back = merge(sp(N_(-15)), W_(22, 10, 6), {'hips': dict(loc=(0, .22, -.02), rot=(-7, 0, 6)), 'head': (26, 0, 0), 'jaw': (-20, 0, 0)})
spit = merge(sp(N_(17)), W_(-16, -14, -8), {'hips': dict(loc=(0, -.30, -.10), rot=(6, 0, 12)), 'head': (-36, 0, -4), 'jaw': (22, 0, 0)})
K = {13: back, 18: merge(back, W_(25, 14, 8)), 23: spit, 32: merge(spit, {'jaw': (26, 0, 0)}), 40: merge(spit, sp(N_(12)), {'jaw': (10, 0, 0), 'head': (-24, 0, 0)}), 54: merge(sp(N_(-3)), W_(4), {'head': (2, 0, 0), 'jaw': (0, 0, 0)})}
FXG = []
for i, st in enumerate((22, 25, 28)):
    fr_ = (st, st + 2, st + 9, st + 11)
    fly(K, f'fx_glob{i + 1}', fr_, (0, -.35, -.55), (.25 * (i - 1), -4.1, -1.45), .30)
    FXG.append(dict(bone=f'fx_glob{i + 1}', start=fr_[0], peak=fr_[1], hold=fr_[2], end=fr_[3]))
m.clip('attack', 70, K, fx=FXG + [dict(bone='fx_burst', start=30, peak=41, hold=43, end=53), dict(bone='fx_ring', start=30, peak=40, hold=41, end=50, scale=1.25)], hit=31, wave=TW)
cov = lambda k: merge(sp(N_(-8 * k)), W_(-30 * k, -34, -20), both('wing1', -10, 30 * k, -34 * k), {'hips': dict(loc=(0, .10, -.16)), 'head': (22, 0, 0), 'jaw': (-20, 0, 0)})
m.clip('defend', 58, {9: cov(1), 22: cov(1.1), 42: cov(1.02)}, fx=[dict(bone='fx_ward', start=6, peak=12, hold=42, end=50)], guard=(9, 44), wave=TW)
H0 = 1e-6
WB = ['wing1.L', 'wing1.R']
hid = {'head': dict(scale=H0, rot=(0, 0, 0)), **{b: dict(scale=H0) for b in WB}}
K = {0: merge(hid, {'cr': dict(loc=(0, 0, 3.0)), 'hips': dict(loc=(0, 0, -.42), rot=(0, 0, 0))}), 4: {'cr': dict(loc=(0, 0, 3.0))}, 12: {'cr': dict(loc=(0, 0, 0))}, 14: {'cr': dict(loc=(0, 0, -.05))}, 18: {'cr': dict(loc=(0, 0, 0))}}
K[20] = merge(hid, sp(N_(16)), {'hips': dict(loc=(0, 0, -.42))})
K[28] = merge({'head': dict(scale=1, rot=(30, 0, 0)), 'lids': shut(1)}, {b: dict(scale=.6, rot=(0, (60 if b[-1] == 'L' else -60), 0)) for b in WB})
K[38] = merge(sp(N_(-9)), {b: dict(scale=1, rot=(0, (-22 if b[-1] == 'L' else 22), 0)) for b in WB}, both('wing2', 0, -10, 0), {'hips': dict(loc=(0, 0, .04)), 'head': (6, 0, 0), 'lids': shut(1), 'jaw': (-20, 0, 0)})
K[42] = {'lids': (0, 0, 0), 'jaw': (20, 0, 0), 'head': (-22, 0, 0)}
K[54] = merge(sp(N_(4)), {b: dict(scale=1, rot=(0, (-10 if b[-1] == 'L' else 10), 0)) for b in WB}, both('wing2', 0, -4, 0), {'jaw': (14, 0, 0), 'head': (-18, 0, 0)})
m.clip('summon', 74, K, wave=TW)
dn = merge(sp([(2, 0, 4), (24, 0, 8), (34, 0, 10), (16, 0, 0), (0, 0, 0)]), both('wing1', 0, 46, 24), both('wing2', 0, 20, 10), {'hips': dict(loc=(0, 0, -.62), rot=(0, 0, 0)), 'head': (-40, 0, 16), 'jaw': (14, 0, 0), 'lids': shut(1), 'cr': dict(loc=(.34, .05, .02), rot=(0, 16, 4)),
          **both('fleg1', 0, -40, -20), **both('bleg1', 0, -40, 20)})
loose(m, 'defeat', 60, {10: merge(sp(N_(-12)), W_(20, 14), {'head': (16, 0, 0), 'jaw': (34, 0, 0)}), 26: merge(dn, {'cr': dict(loc=(.1, 0, .06))}), 29: merge(dn, {'hips': dict(loc=(0, 0, -.57)), 'cr': dict(loc=(.2, .02, .04), rot=(0, 8, 2))}), 36: dn, 60: dn})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-30, pitch=-7, zoom=1.32, fov=42, shift=(-.075, 0)))
