"""Sandwyrm: a banh mi that is a lindworm. A thin crackling baguette, slit along the back; cucumber, carrot and coriander stand in the slit as its crest."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('sandwyrm', 'Sandwyrm, the Crackling Coil', deck='Kitchen', role='recipe', needs=['loafric', 'emmentail', 'tomatoad'], attribute='FIRE', type='Dragon', level=7,
            atk=2800, defense=2200, accent='#ff6a4d', range='ranged',
            lore='You hear it before you see it: the crust breaks at every turn. The chilli you only notice when it is too late to be polite.')
# the way of the body, from the tail end over the coil up to the neck
P0 = np.array([(1.02, 1.12, .36), (.72, 1.62, .37), (.05, 1.86, .39), (-.66, 1.56, .41), (-.84, .92, .42), (-.42, .42, .43), (.16, .20, .50), (.30, -.16, .78), (.12, -.38, 1.22), (0, -.42, 1.68), (0, -.56, 2.06)])
RAD = [.27, .33, .375, .40, .405, .40, .385, .36, .335, .315, .30]
BASE = 5
PT, RT = spline(P0, 9), spline(np.array(RAD)[:, None], 9)[:, 0]
DS = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PT, axis=0), axis=1))])
FULL = DS[-1]


def frame(s):
    """At s metres along the body: place, direction, side, back, radius."""
    p = np.array([np.interp(s, DS, PT[:, i]) for i in range(3)])
    a, b = (np.array([np.interp(np.clip(s + e, 0, FULL), DS, PT[:, i]) for i in range(3)]) for e in (-.06, .06))
    t = (b - a) / np.linalg.norm(b - a)
    k = float(smoothstep(p[2], .55, 1.35))
    d = np.array((0, k * 1.0, 1 - k * .92))
    d -= t * (d @ t)
    d /= np.linalg.norm(d)
    return p, t, np.cross(d, t) * -1, d, float(np.interp(s, DS, RT))


m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', P0[BASE], P0[BASE] + (0, 0, .3), 'root')
m.bone('cr', P0[BASE] + (0, 0, .1), P0[BASE] + (0, 0, .5), 'hips')                # the filling has a spine of its own, so that it can drop in
S, T = m.chain('s', P0[BASE:], 'hips'), m.chain('t', P0[BASE::-1], 'hips')
CS, CT = m.chain('cs', P0[BASE:], 'cr'), m.chain('ct', P0[BASE::-1], 'cr')
N = P0[-1]
nt = frame(FULL)[1]
LAY = []
for i in range(3):
    q = N + nt * (.02 + .10 * i)
    LAY.append(m.bone(f'lay{i + 1}', q, q + nt * .1, LAY[-1] if LAY else S[-1]))
HD = np.array((0, -.80, 2.36))
m.bone('head', HD, HD + (0, -.5, 0), 'lay3')
m.bone('jaw', HD + (0, -.10, -.12), HD + (0, -.6, -.22), 'head')
EY = HD + (.225, -.24, .165)
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'head')
tip = [P0[0], (1.12, .80, .34), (1.36, .42, .30), (1.74, .22, .36)]
m.chain('tip', tip, T[-1])
SH, EL, WR = (.27, -.50, 1.30), (.62, -.52, 1.02), (.70, -.98, 1.10)
m.chain('arm', [SH, EL, WR], S[3], '.L')
m.bone('hand.L', WR, (WR[0], WR[1] - .2, WR[2]), 'arm2.L')
m.bone('fan.L', (.25, -.28, 1.52), (.70, -.10, 1.95), S[3])
m.mirror_bones()
for i in range(3):
    m.bone(f'fx_glob{i + 1}', (0, -1.75, 2.15), (0, -1.75, 2.45), 'root')
m.bone('fx_burst', (0, -6.3, 1.2), (0, -6.3, 1.7), 'root')
m.bone('fx_ring', (0, -6.3, .02), (0, -6.3, .4), 'root')
m.bone('fx_ward', (0, -2.0, 1.7), (0, -2.0, 2.3), 'root')

# ---- the baguette
SL0, SL1 = .42, FULL - .30                                                       # from where to where it is slit
open_ = lambda s: smoothstep(s, SL0, SL0 + .45) * smoothstep(s, SL1, SL1 - .35)
n_s, sides = 84, 40
v, own, f = [], [], []
A = np.linspace(-np.pi, np.pi, sides, endpoint=False)
for i in range(n_s + 1):
    s = FULL * i / n_s
    p, t, sd, bk, r = frame(s)
    o_ = float(open_(s))
    for a in A:                                                                  # a = 0 on the back
        w = math.exp(-(a / .42) ** 4) * o_
        lip = math.exp(-((abs(a) - .66) / .17) ** 2) * o_
        q = r * (1 - .42 * w + .10 * lip)
        v.append(p + sd * math.sin(a) * q + bk * math.cos(a) * q)
        own.append((a, s, r))
for i in range(n_s):
    f += [(i * sides + j, (i + 1) * sides + j, (i + 1) * sides + (j + 1) % sides, i * sides + (j + 1) % sides) for j in range(sides)]
for i, rev in ((0, 1), (n_s, 0)):                                                # its cut ends
    c = len(v)
    v.append(frame(FULL * i / n_s)[0])
    own.append((9., FULL * i / n_s, .3))
    f += [(i * sides + j, i * sides + (j + 1) % sides, c)[::-1 if rev else 1] for j in range(sides)]
bag = Geo(v, f, sharp=180)
vol = sum(np.dot(bag.v[q[0]], np.cross(bag.v[q[1]], bag.v[q[2]])) for q in bag.f)
if vol < 0:
    bag.f = [q[::-1] for q in bag.f]
bag.p0 = bag.v.copy()
FS = np.linspace(0, FULL, 220)
FR = [frame(s) for s in FS]
FP, FT, FB, FN = (np.array([q[i] for q in FR]) for i in range(4))
FO, FRd = open_(FS), np.array([q[4] for q in FR])


def along(t):
    """-> for each pixel: metres along the body, angle from the back."""
    w = np.stack([t.wx, t.wy, t.wz], 1)
    k = np.zeros(len(w), int)
    for a in range(0, len(w), 60000):
        k[a:a + 60000] = np.argmin(((w[a:a + 60000, None] - FP[None]) ** 2).sum(2), 1)
    d = w - FP[k]
    s = FS[k] + (d * FT[k]).sum(1)
    d -= FT[k] * (d * FT[k]).sum(1)[:, None]
    return s.astype(np.float32), np.arctan2((d * FB[k]).sum(1), (d * FN[k]).sum(1)).astype(np.float32), np.linalg.norm(d, axis=1).astype(np.float32), k


def baguette(t):
    s, a, r, k = along(t)
    up = np.cos(a)
    crust(t, 1, 1.15, 3, up=np.clip(up + t.n[:, 2] * .3, -1, 1), dust=.45)
    o_ = FO[k]
    inn = t.soft(.50 - np.abs(a) + .05 * t.noise(.12, 3, 2), .04) * smoothstep(o_, .1, .4)
    crumb(t, inn, 5, 1.0)
    t.shade(.5, inn * smoothstep(np.abs(a), .30, .0), '#b0702a')
    lip = np.exp(-((np.abs(a) - .62) / .09) ** 2) * o_
    t.paint('#9c4f1a', lip * .8).light(.4, np.exp(-((np.abs(a) - .74) / .06) ** 2) * o_, '#ffd890').raise_(.008, lip)
    for i in range(12):                                                           # the scoring down both sides, one lifted ear after the other
        s0 = .62 + i * .455
        for sg in (-1, 1):
            d = (s - s0 - sg * (a - sg * 1.42) * .30) * .9
            score(t, d, .12 * np.sqrt(np.clip(1 - ((np.abs(a) - 1.42) / .50) ** 2, .02, 1)), t.soft(.50 - np.abs(np.abs(a) - 1.42), .03) * (a * sg > 0), seed=3 + i)
    e = t.soft(np.abs((t.n * FT[k]).sum(1)) - .8, .08) * (t.soft(.03 - s, .02) + t.soft(s - FULL + .03, .02))
    crumb(t, e, 6)
    sash(t, a * .33, s, FULL - .60, .20, .078, 1 - inn * 0)


m.add(satin(bag, baguette), bones=S + T, power=7)
kp, kt, ks, kb, kr = frame(FULL - .60)
m.add(knot(.14).aim(kp + kb * (kr * .95), kt, tuple(kb)), S[-1])


# ---- what stands in the slit: two leaves, cucumber, carrot
def leaf_strip(sg, seed):
    n, rows, v, ow = 150, 6, [], []
    q = np.random.RandomState(seed).uniform(0, 6, 3)
    for i in range(n + 1):
        s = SL0 + .16 + (SL1 - SL0 - .30) * i / n
        p, t, sd, bk, r = frame(s)
        o_ = float(open_(s)) * .75 + .25
        wv = math.sin(s * 15 + q[0] + math.sin(s * 5 + q[1]))
        w2 = math.sin(s * 31 + q[2])
        for sgn in (1, -1):
            for j in range(rows):
                u = j / (rows - 1) if sgn > 0 else 1 - j / (rows - 1)
                h = r * .55 + (.36 * u - .10 * u ** 3) * o_
                x = sg * (.05 + (.26 * u ** 1.5 + .06 * wv * u ** 2 + .02 * w2 * u ** 2) * o_)
                h += (.055 * math.cos(s * 15 + q[0]) + .02 * w2) * u ** 2 * o_
                v.append(p + sd * x + bk * h + sd * sgn * .011 * (1 - .7 * u ** 3))
                ow.append((s, u, 0))
    K = rows * 2
    g = Geo(v, [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n) for j in range(K)], sharp=180)
    g.p0 = np.array(ow)
    return satin(g, lambda t: leafy(t, t.y, t.x))


for sg in (-1, 1):
    g = leaf_strip(sg, 3 + sg)
    if sg < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(g, bones=CS + CT, power=7)


def put(g, s, h, tilt=0., x=0.):
    """Stands a thing on the back at s: its own z up, its own y along the body."""
    p, t, sd, bk, r = frame(s)
    g.rot(tilt, 0, 0)
    g.v = g.v[:, :1] * sd + g.v[:, 1:2] * t + g.v[:, 2:] * bk + p + bk * (r * .55 + h) + sd * x
    if np.dot(np.cross(sd, t), bk) < 0:
        g.f = [q[::-1] for q in g.f]
    return g


CR = .235
cu, ca = [], []
for i in range(11):
    s = SL0 + .42 + i * (SL1 - SL0 - .80) / 10
    k = .82 + .30 * math.sin(math.pi * i / 10)
    g = cutlet(circle(CR * k, 24), .065, .4, 3)
    q = g.p0 / (k, k, 1)
    g.rot(90, 0, 0).rot(0, 0, 16 * (-1) ** i)
    put(g, s, .24 * k, -14)
    g.p0 = q
    cu.append(g)
for i in range(10):                                                               # the carrots: cut sticks, three together, leaning back like spines
    s = SL0 + .42 + (i + .5) * (SL1 - SL0 - .80) / 10
    k = .80 + .34 * math.sin(math.pi * (i + .5) / 10)
    for j, (x, tl, L) in enumerate(((-.05, 30, .44), (.05, 38, .40))):
        g = block((.070, .070, L * k), .8, .012, 1)
        g.move(0, 0, L * k / 2)
        ca.append(put(g, s, .10, tl, x))


def cucumber(t):
    q, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
    t.paint(t.ramp(q / CR, [(0, '#e9f3b4'), (.45, '#d3e994'), (.80, '#b9dc72'), (.88, '#5da83a'), (1, '#1f6a30')]))
    s = np.abs((a / 6.2832 * 3) % 1 - .5) * 2
    t.light(.4, t.soft(.10 - s, .06) * t.soft(CR * .5 - q, .02), '#ffffff')
    n = 9
    k = np.round(a / 6.2832 * n) * 6.2832 / n
    d = np.hypot((q - CR * .44) * .5, (a - k) * q)
    sd = t.soft(CR * .060 - d, .004)
    t.paint('#fbf7cf', sd).shade(.3, t.soft(CR * .10 - d, .008) * (1 - sd), '#5da83a')
    t.shade(.3, t.hollow, '#1f5a34')


def carrot(t):
    t.paint(t.ramp(t.n[:, 2] + t.noise(.2, 3, 2) * .2, [(-1, '#d9560f'), (0, '#ff8420'), (1, '#ffab4a')]))
    t.shade(.25, t.hollow, '#a8320a')


m.add(wet(join(cu), cucumber), bones=CS + CT, power=9)
m.add(satin(join(ca), carrot), bones=CS + CT, power=9)

# ---- the neck: cheese, tomato, a collar of lettuce; at the tail end a leaf and the coral tip
fw = lambda g, d: g.aim(N + nt * d, nt, (0, -1, 0))
r1 = circle(.31, 60)
m.add(fw(melt(r1, [(0, .06), (.16, .06), (.28, .06), (.305, .03), (.315, -.03), (.325, -.30)], lambda a: .35 + drips(7, 0, (.02, .20), .20, 4)(a), .034, rows=9), -.02), 'lay1')
tg = cutlet(circle(.39, 48), .085, .5)
tg.p0 = tg.p0 / (.39, .39, 1)
R_ = .39


def slice_(t):
    q = np.hypot(t.x, t.y) * R_
    t.paint(t.ramp(t.n[:, 2], [(-1, RED_D), (0, '#e0281c'), (1, '#ff5a3e')]))
    tomato_cut(t, t.x * R_, t.y * R_, R_, t.soft(R_ * .96 - q, .01), 6)
    t.shade(.4, t.hollow, RED_D)


m.add(fw(wet(tg, slice_), .055), 'lay2')
m.add(fw(lettuce(circle(.36, 60), inner=.4, out=.26, waves=8, amp=.075, droop=-.02, seed=5, seg=110, rows=7), .165), 'lay3')
e0, et = P0[0], -frame(0)[1]
m.add(lettuce(circle(.27, 50), inner=.4, out=.15, waves=7, amp=.045, droop=0., seed=8, seg=76, rows=5).aim(e0 + et * .02, et, (0, 0, 1)), T[-1])
tp = tube([e0 - et * .1, e0 + et * .12, tip[1], (1.22, .60, .32), tip[2], (1.55, .28, .32), tip[3]], [.20, .195, .165, .135, .10, .06, 0], 18, 5, sharp=180)
m.add(satin(tp, skin_(0, .7, belly=lambda t: smoothstep(-t.n[:, 2], .3, .65))), bones=[T[-1], 'tip1', 'tip2', 'tip3'], power=5)

# ---- head
sk = skin_(1.7, 2.75, belly=lambda t: smoothstep(-t.n[:, 2], .3, .7) * .85)
B_ = lambda r, x, y, z: ball(r, 22, 14).move(HD[0] + x, HD[1] + y, HD[2] + z)
neck = tube([N - nt * .05, N + nt * .16, HD + (0, .06, -.04), HD + (0, -.12, .02)], [.23, .24, .25, .22], 22, 5, sharp=180)
m.add(satin(neck, sk), bones=['lay3', 'head'], power=4)
sku = fuse([B_((.285, .30, .235), 0, -.10, .02), tube([HD + (0, -.20, 0), HD + (0, -.50, -.045), HD + (0, -.80, -.075), HD + (0, -.93, -.095)], [(.23, .165), (.185, .115), (.165, .10), (.11, .06)], 24, 5), B_((.12, .16, .11), .20, -.20, .145), B_((.12, .16, .11), -.20, -.20, .145),
            B_((.065, .08, .06), .085, -.82, .0), B_((.065, .08, .06), -.085, -.82, .0)], .032, 7, 4600)


def face(t):
    sk(t)
    y, x, z = t.wy - HD[1], np.abs(t.wx), t.wz - HD[2]
    n = t.soft(.030 - np.hypot((x - .088) * .9, (z + .005) * 1.1 + (y + .87) * .3), .006) * t.soft(-y - .80, .02) * t.soft(z + .06, .02)
    t.paint('#6e1420', n).raise_(-.012, n)
    for i in range(4):                                                            # folds over the muzzle
        k = t.band(y, -.42 - .10 * i, .022, .010) * smoothstep(t.n[:, 2], .35, .7)
        t.shade(.35, k, WINE).raise_(-.008, k)
    t.paint(t.ramp(t.wz, [(HD[2] - .2, '#f3c9a4'), (HD[2] - .1, CREAM)]), t.soft(-.105 - z + .03 * (y + .9), .012) * t.soft(-y - .28, .06) * .9)


m.add(satin(sku, face), 'head')
jw = fuse([tube([HD + (0, -.02, -.18), HD + (0, -.40, -.235), HD + (0, -.80, -.23)], [(.22, .075), (.17, .065), (.115, .05)], 22, 5), B_((.09, .07, .055), 0, -.80, -.225)], .03, 5, 1300)
m.add(satin(jw, skin_(1.6, 2.4, belly=lambda t: smoothstep(HD[2] - .20 - t.wz, 0, .05) * .9)), 'jaw')


def fangs(z, sg, rows):
    gs = []
    for y, x, h in rows:
        for s in (-1, 1):
            gs.append(tube([HD + (s * x, y, z - sg * .04), HD + (s * x, y - .005, z + sg * h * .5), HD + (s * x * .97, y, z + sg * h)], [.026, .024, 0], 8, 2, sharp=180))
    return wet(join(gs), lambda t: t.paint(t.ramp((t.wz - HD[2] - z) * sg / .1, [(0, '#e6b88c'), (.7, CREAM)])))


m.add(fangs(-.125, -1, ((-.88, .070, .10), (-.74, .130, .065), (-.62, .142, .055), (-.50, .155, .065))), 'head')
m.add(fangs(-.205, 1, ((-.81, .065, .085), (-.68, .115, .05))), 'jaw')
eye(m, 'head', 'lids', EY, .122, (.46, -1, -.06), 24, skin_(1.9, 2.75), open_=28)


# two whole young carrots as horns, their green at the root
def horn(t):
    t.paint(t.ramp(t.z, [(0, '#ffa040'), (.35, '#ff8420'), (.75, '#ffb060')]))
    d = (t.z / .085 + .12 * np.sin(np.arctan2(t.y, t.x) * 2)) % 1
    k = t.soft(.13 - np.abs(d - .5), .07)
    t.shade(.35, k, '#b8380a').raise_(-.007, k)
    t.shade(.3, t.hollow, '#a8320a')


hr = tube([HD + (.12, -.02, .16), HD + (.19, .12, .30), HD + (.27, .36, .42), HD + (.30, .62, .42), HD + (.27, .80, .36)], [.082, .088, .070, .042, 0], 14, 5, sharp=180)
m.add(satin(hr, horn), 'head', mirror=True)
ck = lettuce(circle(.13, 30), inner=.3, out=.11, waves=5, amp=.035, droop=-.02, seed=9, seg=50, rows=5)
m.add(ck.rot(0, 78, 0).rot(0, 0, -20).move(*(HD + (.25, .04, -.04))), 'head', mirror=True)

# ---- arms, and the fans of carrot: five long sticks over a slice of cucumber
m.add(satin(tube([(.10, -.44, 1.36), SH, EL, WR], [.13, .145, .105, .080], 16, 5, sharp=180), skin_(.6, 1.6)), bones=['arm1.L', 'arm2.L'], power=6, mirror=True)
for g in paw(.135, 3, 1.7, 1.0):
    m.add(g.rot(-28, 0, 0).move(WR[0], WR[1], WR[2]), 'hand.L', mirror=True)
fan, o0 = [], np.array((.25, -.28, 1.52))
for i, (el, L) in enumerate(((8, .80), (27, 1.02), (46, 1.14), (64, 1.10), (82, .92))):
    e = math.radians(el)
    d = np.array((math.cos(e) * .92, .30, math.sin(e)))
    d /= np.linalg.norm(d)
    g = tube([(0, 0, .02), (0, 0, L * .5), (0, 0, L)], [(.055, .05), (.066, .055), (.050, .042)], res=2, cap='flat', section=[(1, .55), (.55, 1), (-.55, 1), (-1, .55), (-1, -.55), (-.55, -1), (.55, -1), (1, -.55)], sharp=180)
    fan.append(g.aim(o0, d, (0, -1, 0)))
m.add(satin(join(fan), lambda t: (carrot(t), t.light(.35, t.soft(np.hypot(t.wx, t.wz - 1.52) - 1.0, .08), '#ffe0a0'))), 'fan.L', mirror=True)
bs = cutlet(circle(.20, 24), .10, .45, 3)
q = bs.p0 / (.20 / CR, .20 / CR, 1)
bs.rot(90, 0, 0)
bs.p0 = q
m.add(wet(bs, cucumber).rot(0, 0, 25).move(.30, -.30, 1.56), 'fan.L', mirror=True)

# ---- effects: hot sauce
for i, (r, h) in enumerate(((.24, .85), (.19, .65), (.14, .5))):
    g = tube([(0, h * .75, .05), (0, h * .3, .02), (0, -.10, 0), (0, -.24, 0)], [0, r * .55, r, 0], 14, 5, sharp=180).move(0, -1.75, 2.15)
    g.paint('#e3261a', 1.).tint('#ff7a4a', smoothstep(g.v[:, 2], 2.15, 2.15 + r))
    m.add(g.use('fx'), f'fx_glob{i + 1}', fx=True)
crumbs(m, 'fx_burst', (0, -6.3, 1.2), 20, 1.4, .12, ('#e3261a', '#ff7a4a', '#ffab4a', LEAF), 1.)
shock(m, 'fx_ring', (0, -6.3, .02), 1.2, .09, '#ff6a4d')
napkin(m, 'fx_ward', (0, -2.0, 1.7), 1.45)

# ---- moves
def sp(up=(), tail=(), pose=None):
    """The same bend for the bread and for its filling. up: five turns from the coil to the neck; tail: five from the coil to the tail end."""
    out = {}
    for A_, B2, r in ((S, CS, up), (T, CT, tail)):
        for a, b, k in zip(A_, B2, r):
            out[a] = out[b] = tuple(k)
    return merge(out, pose or {})


Q = lambda x, y=0, z=0: [(x * k, y * k, z * k) for k in (.35, .55, 1, 1.2, 1.2)]
m.stance({'hips': dict(loc=(0, 0, .08), rot=(0, 0, -4)), 'head': (6, 0, 6), 'jaw': (3, 0, 0)})
WV = [dict(bones=[a[i] for i in range(1, 5)], axis='y', amp=2.2, lag=.10) for a in (S, CS)] + [dict(bones=['tip1', 'tip2', 'tip3'], axis='z', amp=12, lag=.12)]
m.clip('idle', 90, {0: {}, 45: {'head': (3, 0, -5), 'jaw': (6, 0, 0), **both('fan', 0, 6, 0), **both('arm1', 5, 4, 0), 'lids': shut(0)}, 50: {'lids': shut(1)}, 55: {'lids': shut(0)}, 90: {}}, loop=True, wave=WV)
back = sp(Q(-13), (), {'head': (30, 0, 0), 'jaw': (0, 0, 0), **both('fan', 0, -16, 10), **both('arm1', 0, -14, 14), 'lids': (14, 0, 0)})
spit = sp(Q(11), (), {'hips': dict(loc=(0, -.12, 0)), 'head': (-44, 0, 0), 'jaw': (30, 0, 0), **both('fan', 0, 24, 26), **both('arm1', 24, 10, 20), 'lids': (6, 0, 0)})
K = {13: back, 18: merge(back, {'head': (34, 0, 0)}), 23: spit, 30: merge(spit, sp(Q(10), (), {'jaw': (34, 0, 0)})), 38: merge(spit, sp(Q(7), (), {'jaw': (22, 0, 0), 'head': (-24, 0, 0)})), 52: sp(Q(-3), (), {'head': (2, 0, 0), 'jaw': (3, 0, 0), 'lids': (0, 0, 0)})}
FXG = []
for i, st in enumerate((22, 25, 28)):
    fr = (st, st + 2, st + 9, st + 11)
    fly(K, f'fx_glob{i + 1}', fr, (0, -.50, -.66), (.0 + .25 * (i - 1), -4.4, -.95), .30)
    FXG.append(dict(bone=f'fx_glob{i + 1}', start=fr[0], peak=fr[1], hold=fr[2], end=fr[3]))
m.clip('attack', 68, K, fx=FXG + [dict(bone='fx_burst', start=30, peak=41, hold=43, end=53), dict(bone='fx_ring', start=30, peak=40, hold=41, end=50, scale=1.25)], hit=31, wave=WV[2:])
cov = lambda k: sp(Q(-9 * k), (), {'head': (24 * k, 0, 0), 'lids': (18, 0, 0), **both('fan', 0, -6, -62), **both('arm1', 0, -8, -10)})
m.clip('defend', 58, {9: cov(1), 22: cov(1.25), 42: cov(1.05)}, fx=[dict(bone='fx_ward', start=6, peak=12, hold=42, end=50)], guard=(9, 44), wave=WV[2:])
K = {}
H0 = 1e-6
K[0] = {'cr': dict(loc=(0, 0, 3.2))}
K[4] = {'cr': dict(loc=(0, 0, 3.2))}
K[11] = {'cr': dict(loc=(0, 0, 0))}
K[13] = {'cr': dict(loc=(0, 0, -.05))}
K[17] = {'cr': dict(loc=(0, 0, 0))}
last = stack_in(K, LAY, 11, 5, 6, 1.2, .03)
hid = {'head': dict(scale=H0), 'lids': shut(1), 'tip1': dict(scale=H0), **{b + s: dict(scale=H0) for b in ('fan', 'arm1') for s in ('.L', '.R')}}
K[0], K[last + 4] = merge(K[0], hid), merge(K.get(last + 4, {}), hid)
K[last + 11] = merge(K.get(last + 11, {}), {'head': dict(scale=1, rot=(24, 0, 0)), 'tip1': dict(scale=1), **both('arm1', 0, 0, 0, scale=1), **both('fan', 0, 0, -60, scale=.5)}, sp(Q(6)))
K[last + 19] = sp(Q(-7), (), {**both('fan', 0, -12, 14, scale=1), 'head': (6, 0, 0), 'lids': shut(1), 'jaw': (0, 0, 0)})
K[last + 23] = {'lids': (-6, 0, 0), 'jaw': (24, 0, 0), 'head': (-14, 0, 0)}
K[last + 32] = sp(Q(3), (), {'lids': (0, 0, 0), 'jaw': (18, 0, 0), 'head': (-8, 0, 0), **both('fan', 0, 8, 6)})
m.clip('summon', last + 46, K, wave=[dict(bones=['tip2', 'tip3'], axis='z', amp=12, lag=.12)])   # a waved bone keeps the size it starts with: not tip1
dn = sp([(5, 0, 8), (16, 6, 8), (28, 0, 0), (13, 0, 0), (3, 0, 0)], (), {'head': (-30, 0, 20), 'jaw': (12, 0, 0), 'lids': shut(1), 'cr': dict(loc=(.30, .05, .10), rot=(0, 14, 5)), 'lay2': dict(loc=(.10, -.06, -.05), rot=(0, 10, 0)), **both('fan', 0, 50, 10), **both('arm1', 0, 26, 0)})
m.clip('defeat', 58, {10: sp(Q(-10), (), {'head': (20, 0, 0), 'jaw': (26, 0, 0)}), 25: dn, 28: merge(dn, sp([(5, 0, 8), (14, 6, 8), (25, 0, 0), (13, 0, 0), (3, 0, 0)])), 34: dn, 58: dn})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=8, zoom=1.35))
