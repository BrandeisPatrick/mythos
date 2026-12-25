"""Obsequia, Headmistress of the Last Bell. The hem of her gown is a churchyard with its fence, a rose window stands behind her head,
and with a key as tall as a door she unlocks the ground."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('obsequia', 'Obsequia, Headmistress of the Last Bell', H=3.10, build='f', deck='Undead', role='ace', attribute='DARK', type='Spellcaster', level=8, atk=2800, defense=2500, accent=TEAL,
         range='ranged', lore='Nobody has ever left her academy early. A few have left it late, and she wrote each of them a very good reference.')
U, P = m.U, m.P
m.hands(left=40, right=125)
an = P['ankle']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]

# ---------------------------------------------------------------- the gown: damask, a train of white lace on which the graves stand
yw = P['waist'][1]
z0 = Z(103)
RH = 1.36
PROF = [(z0 + .03, .215, .165, yw), (z0 - .16, .33, .28, yw + .01), (z0 - .50, .50, .47, yw + .03), (1.02, .64, .63, .06), (.62, .76, .76, .06), (.34, .88, .88, .06), (.19, 1.02, 1.02, .06), (.10, 1.18, 1.18, .06), (.035, RH, RH, .06)]


def gown(t):
    u, v = t.x, t.z                                                       # metres round the hem and above it
    k = 1.36 * 2 * pi
    cloth(t, .1, 2.1)
    r = np.clip(np.hypot(t.wx, t.wy - .06) / RH, .16, 1)
    damask(t, u, v, k / 20, INK3, area=smoothstep(v, .62, .80) * (1 - smoothstep(v, 1.35, 1.75)), k=.80, deep=.006)
    t.light(.16, smoothstep(np.cos(u / 1.36 * 16), .5, 1.) * smoothstep(v, .5, .8), INK4)
    climb(t, 1.75, u / 1.36 * 16 + pi, k=.62)                              # the light of the graves climbs into the folds
    t.paint(TEAL0, smoothstep(v, .58, .40) * .55)
    # half way up a band of lancet lace
    lace(t, u, v - .88, .25, k / 26, area=1. * (v > .875))
    t.paint(BONE2, t.band(v, .885, .022))
    lace(t, u, v, .27, k / 32, area=1., deep=.007)
    t.paint(BONE2, t.band(v, .60, .030)).paint(TEAL, t.band(v, .655, .014))


G_ = m.gown(PROF, gown, seg=112, pleats=16, deep=.030, nb=10, rows=18, dens_=1.15, fold=.6, from_=.30)
C0 = A(0, .06, 0)

# graves on the hem
g_all = None
rnd = np.random.default_rng(4)
SPOTS = [(28, .40, .54, 0), (72, .34, .44, 1), (112, .40, .60, 0), (152, .32, .42, 1), (200, .42, .58, 0), (244, .34, .46, 1), (288, .40, .54, 0), (333, .32, .43, 1)]
stones = []
for a, w, h, kind in SPOTS:
    o = arch_(w, h, -.06, 6) if not kind else [(-w / 2, -.06), (w / 2, -.06), (w / 2, h - w * .5)] + [(w / 2 * math.cos(b), h - w * .5 + w / 2 * math.sin(b)) for b in np.linspace(.3, pi - .3, 6)] + [(-w / 2, h - w * .5)]
    s = extrude(o, .10, .022, 1).use('stone', 180)
    s.p0 = s.v.copy() + A(0, 0, 0)
    stones.append(s.rot(-7, rnd.uniform(-4, 4), a).move(1.00 * math.sin(math.radians(a)), C0[1] - 1.00 * math.cos(math.radians(a)), .16))


def grave_paint(t):
    bone(t, t.wz, .1, .7, (BONE1, BONE2, BONE3))
    w = t.soft(.030 - np.abs(t.x)) * t.soft(.075 - np.abs(t.z - .27)) + t.soft(.030 - np.hypot(t.x, t.z - .345))
    w = np.clip(w, 0, 1) * (np.abs(t.y) > .035)
    t.paint(INK0, np.clip(t.soft(.045 - np.abs(t.x)) * t.soft(.09 - np.abs(t.z - .27)) + t.soft(.045 - np.hypot(t.x, t.z - .35)), 0, 1) * (np.abs(t.y) > .035)).paint(TEAL2, w)


gs = stones[0]
for s in stones[1:]:
    gs = gs + s
m.add(dens(gs.brush(grave_paint), 1.0), 'gown')

# the fence round it: one part, a lancet gate in front
FR = 1.22
fence = []
n = 16
for i in range(n):
    a = 2 * pi * (i + .5) / n
    if abs((a + pi) % (2 * pi) - pi) < .30:
        continue
    p = C0 + A(FR * sin(a), -FR * cos(a), .06)
    h = .46 + .05 * (i % 2)
    b = tube([p, p + UP * h, p + UP * (h + .035), p + UP * (h + .07), p + UP * (h + .17)], [.026, .026, .022, .058, 0.], 6, 1, 'none', sharp=180)
    fence.append(b)
a = np.linspace(.24, 2 * pi - .24, 64)
for z in (.17, .44):
    fence.append(tube(C0 + np.stack([FR * sin(a), -FR * cos(a), np.full(64, z)], 1), .025, 6, 1, sharp=180))
ga = np.array(arch_(.60, .98, 0, 7)[1:] + [(-.30, 0)])
gate = np.column_stack([ga[:, 0], np.full(len(ga), C0[1] - FR + .02), ga[:, 1] + .05])
fence.append(tube(gate, .038, 8, 2, sharp=180))
for x in (-.11, .11):
    fence.append(tube([(x, C0[1] - FR + .02, .05), (x, C0[1] - FR + .02, .66 + .12)], .022, 5, 1, sharp=180))
fence.append(tube([(-.29, C0[1] - FR + .02, .40), (.29, C0[1] - FR + .02, .40)], .024, 5, 1, sharp=180))
m.add(many(fence).paint('#ffffff').use('metal').brush(lambda t: t.paint(t.ramp(t.wz, [(.05, INK1), (.36, INK3), (.50, INK4), (.60, BONE2)]))), 'gown')

# ---------------------------------------------------------------- bodice, sleeves, cuffs, a white lace pelerine


def bodice(t):
    cloth(t, 1.2, 2.7)
    arm = t.soft(np.abs(t.wx) - .34, .004)
    damask(t, t.wx * (1 - arm) + arm * t.wz, t.wz * (1 - arm) + arm * t.wx, .26, INK3, k=.55, area=1. * (1 - arm * .4))
    f = (t.wy < 0) * (np.abs(t.wx) < .3)
    for i in range(7):
        t.paint(BONE2, f * t.soft(.018 - np.hypot(t.wx, t.wz - Z(100) - .085 * i))).raise_(.006, f * t.soft(.018 - np.hypot(t.wx, t.wz - Z(100) - .085 * i)))


m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 99), c.arm), 137.5 - c.z, (.96 - c.fo) * 25), .045, brush=bodice, share=.40, relax=7,
        lift=lambda c: .13 * np.exp(-((c.up - .42) / .30) ** 2) * smoothstep(c.arm, -2, 5) + .10 * np.exp(-((c.fo - .60) / .28) ** 2) * smoothstep(c.fo, 0, .3))
m.shell(lambda c: lo(c.arm, (c.fo - .70) * 25, (1.12 - c.fo) * 25), .10, brush=lambda t: (t.paint(BONE3), t.shade(.4, t.hollow, PLUM), t.paint(INK1, t.stripes(t.wx, .05, .22) * .6)), share=.5)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(INK1).shade(.5, t.hollow, VIOLET).light(.2, t.n[:, 2] > .3, INK4), share=.26, mat='skin')
nk = P['neck']


def pelerine(t):
    a = np.arctan2(t.wx, -(t.wy - nk[1]))
    d = t.z                                                               # 0 at the neck .. 1 at the edge
    t.paint(t.ramp(d, [(0, BONE1), (.4, BONE2), (1, BONE3)])).shade(.5, t.hollow, PLUM)
    v = (1 - d) * .46
    k = 2 * pi * .50
    f = (a / (2 * pi) * 22) % 1 - .5
    lan = t.soft(np.minimum(.040 * np.sqrt(np.clip(1 - np.clip((v - .15) / .06, 0, 1), 0, 1)) - np.abs(f) * k / 22, v - .065))
    g = (a / (2 * pi) * 22 + .5) % 1 - .5
    e = np.maximum(t.soft(.020 - np.hypot(g * k / 22, v - .115)), t.soft(.012 - np.hypot(g * k / 22, v - .05)))
    t.paint(INK1, np.maximum(lan, e) * .9).raise_(-.006, np.maximum(lan, e)).paint(INK2, t.soft(.007 - np.abs(v - .245))).shade(.3, t.soft(.010 - np.abs(v - .29)), PLUM)


a = np.linspace(-pi, pi, 88, endpoint=False)
rows, p0 = [], []
for d, o in ((0, 0), (.12, 0), (.3, 0), (.5, 0), (.7, 0), (.88, 0), (1, 0), (1, -.02), (.6, -.03)):
    sc = d * (1 + .05 * np.abs(cos(a * 11)) * (d > .8))
    rx, ry = np.interp(sc, [0, .3, .6, 1, 1.1], [.115, .31, .48, .63, .66]), np.interp(sc, [0, .3, .6, 1, 1.1], [.115, .26, .335, .395, .41])
    z = np.interp(sc, [0, .3, .6, 1, 1.1], [Z(139.5), Z(137.0), Z(134.0), Z(122.5), Z(120)]) - .02 * cos(a) ** 2
    rows.append(np.stack([(rx + o) * sin(a), nk[1] + .015 - (ry + o) * cos(a), z + o * .3], 1)); p0.append(np.stack([a, 0 * a, np.full(88, d if o == 0 else .98)], 1))
g = rings(rows); g.p0 = np.vstack(p0)
m.fit(dens(g.paint('#ffffff').use('cloth').brush(pelerine), 1.4))
br = plate(arch_(.19, .30, 0, 6), .03, .012, 3).use('bone', 180).brush(lambda t: sign(t, t.x, t.z - .148, .265, frame=BONE3))
p_, n_, _ = m.spot(0, 127)
m.add(dens(br.rot(-14, 0, 0).move(0, nk[1] - .405, Z(121.5)), 2.), 'chest')

# ---------------------------------------------------------------- head: a white mask under a gable hood, a rose window behind it


def face(t, x, z):
    f = porcelain(t, x, z, wide=.125, high=.072, slant=.22)
    line = lambda d, w: t.soft(w - d)
    t.paint(INK1, f * line(np.abs(z - .125 - .30 * (np.abs(x) - .16)) * U, .008) * (np.abs(np.abs(x) - .17) < .105))
    t.paint(INK1, f * t.soft((.060 - np.abs(x)) * U) * t.soft((.026 * (1 - (x / .065) ** 2) - np.abs(z + .285)) * U))
    t.paint(TEAL2, f * line(np.hypot(x, z - .30) * U, .012))
    for q in (-.055, .055):
        t.paint(TEAL1, f * line(np.hypot(x - q, z - .27) * U, .008))


head_(m, face)
m.add(lathe([(.125, -.05), (.105, 0), (.098, .10), (.108, .20), (.095, .20)], 24, 2, 180).move(0, nk[1] - .005, nk[2] - .02).use('cloth').brush(lambda t: t.paint(BONE2).paint(INK1, t.band(t.wz, nk[2] + .10, .016)).shade(.5, t.hollow, PLUM)), 'neck')
m.eyes(TEAL2, x=.178, z=.014, w=.080, h=.026, slant=.22, lift=.022)


def hood(t):
    x, z, y = t.wx / U, (t.wz - m.HC[2]) / U, (t.wy - m.HC[1]) / U
    cloth(t, m.HC[2] - .3, m.HC[2] + .35)
    e = t.z                                                               # 0 at the front rim
    t.paint(t.ramp(z, [(-.5, BONE2), (.6, BONE3)]), t.soft(.105 - e)).paint(INK2, t.band(e, .112, .012))
    t.paint(TEAL1, t.soft(.018 - np.abs(np.abs((np.arctan2(x, z + .1) * 3.2) % 1 - .5) - 0) * .10) * t.soft(.022 - np.abs(e - .055)))
    damask(t, t.y * 1., e, .20, INK3, k=.6, area=t.soft(e - .14))


pt = [(.375, -.62), (.40, -.30), (.445, .02), (.43, .22), (.23, .47), (0, .68)]
half_ = np.array(pt)
ol = np.vstack([half_, (half_ * [-1, 1])[::-1][1:]])
ol = spline_row(np.column_stack([ol[:, 0], 0 * ol[:, 0], ol[:, 1]]), 45)
rows, p0 = [], []
acc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ol, axis=0), axis=1))]) * U
for y, k, dz, e in ((-.22, .90, .0, -.03), (-.40, .97, .0, -.01), (-.44, 1.03, .0, 0), (-.40, 1.08, 0, .02), (-.18, 1.09, 0, .11), (.05, 1.08, .0, .20), (.28, 1.02, -.02, .30), (.44, .82, -.05, .40), (.53, .48, -.08, .50), (.56, .10, -.10, .58)):
    q = ol * [k, 1, k] + [0, y, dz + (.05 if y > .2 else 0)]
    if y > .2:
        q[:, 2] = np.where(ol[:, 2] < 0, ol[:, 2] * (k * .4 + .6), q[:, 2])
    rows.append(m.HC + q * U); p0.append(np.stack([0 * acc, acc - acc.mean(), np.full(45, max(e, 0) * 1.)], 1))
nq = 45
g = Geo(np.vstack(rows), [(i * nq + j, i * nq + j + 1, (i + 1) * nq + j + 1, (i + 1) * nq + j) for i in range(len(rows) - 1) for j in range(nq - 1)], sharp=180)
if (g.normals()[4 * nq + 22])[2] < 0:
    g.f = [f[::-1] for f in g.f]
g.p0 = np.vstack(p0)
m.add(dens(g.paint('#ffffff').use('cloth').brush(hood), 1.5), 'head')
# the veil that falls from the hood down her back
q = np.linspace(0, 1, 9); u = np.linspace(-1, 1, 19)
rows = [np.stack([u * (.38 + .55 * k) * U, m.HC[1] + (.52 - .20 * u ** 2 + 1.02 * smoothstep(k, 0, .62) - .22 * k) * U + .03 * cos(u * 9) * k, np.full(19, m.HC[2] + (.10 - 2.0 * k) * U) - .06 * U * u ** 2], 1) for k in q]
g = loft(rows, 1, 1, .016)
g.sharp = 180
m.bone('veil', m.HC + A(0, .7 * U, -.5 * U), m.HC + A(0, 1.0 * U, -1.9 * U), 'chest')
kk = np.clip((m.HC[2] + .10 * U - g.v[:, 2]) / (2.0 * U), 0, 1)
weigh(g, head=1 - smoothstep(kk, .05, .40), veil=smoothstep(kk, .05, .40))
m.soft.append(dict(bones=['veil'], w=.4, gain=.7, amp=1.2, most=18))
ze = m.HC[2] - 1.9 * U
m.add(dens(g.paint('#ffffff').use('cloth').brush(lambda t: (cloth(t, ze - .2, ze + .9), damask(t, t.wx, t.wz, .24, INK3, k=.55, area=smoothstep(t.wz, ze + .10, ze + .25)), sign(t, -t.wx, t.wz - ze - .30, .30, area=(t.n[:, 1] > 0) * 1.), lace(t, t.wx, t.wz - ze + .06 * U * (t.wx / (.93 * U)) ** 2, .15, .13))), 1.))

RW = .74
HW = m.HC + A(0, .62 * U, .28 * U)
m.bone('window', HW, HW + A(0, .3, 0), 'chest')
tilt = lambda g: g.rot(90, 0, 0).rot(-5, 0, 0).move(*HW)
disc = lathe([(0, .022), (RW * .5, .022), (RW * .985, .022), (RW * .985, -.022), (RW * .5, -.022), (0, -.022)], 48, 1, 180).use('glow:' + TEAL)
m.add(dens(tilt(disc.brush(lambda t: rosewindow(t, t.x, t.y, RW))), 1.6), 'window')
fr = ring(RW, .1, 64, section=[(-.045, -.045), (.02, -.060), (.055, -.03), (.055, .03), (.02, .060), (-.045, .045)], sharp=180).use('bone')
for i in range(8):                                                        # eight little gables on the frame, one part with it
    b = 2 * pi * i / 8
    c = tube([(RW + .03, 0, 0), (RW + .10, 0, 0), (RW + .17, 0, 0)], [(.075, .040), (.050, .034), (0, 0)], 6, 1, 'none', sharp=180).rot(0, 0, math.degrees(b) + 22.5)
    fr = fr + c
m.add(tilt(fr.brush(lambda t: bone(t, t.wz, HW[2] - RW, HW[2] + RW * .6))), 'window')
for q in (1, -1):                                                         # two ribs carry it
    m.add(tube([(q * .10, nk[1] + .13, Z(118)), (q * .20, nk[1] + .30, Z(130)), (q * .30, HW[1] - .02 + .10, HW[2] - RW * .86)], [.030, .028, .024], 8, 3, sharp=180).use('bone').brush(lambda t: bone(t, t.wz, 2., 2.8)), 'chest')

# ---------------------------------------------------------------- the key
KG = A(-1.02, -.42, 1.78)                                                 # where she holds it
m.bone('key', KG, KG + UP * .5, 'root')
k_ = lambda x, z, y=0.: KG + A(x, y, z - 1.78)
sh = tube([k_(0, .02), k_(0, .10), k_(0, .22), k_(0, 1.0), k_(0, 1.70), k_(0, 1.95), k_(0, 2.10)], [.050, .062, .036, .030, .036, .060, .044], 12, 2, sharp=180)
bit = extrude([(0, .14), (.36, .14), (.36, .27), (.27, .27), (.27, .33), (.36, .33), (.36, .52), (.27, .52), (.27, .46), (.18, .46), (.18, .52), (0, .52)], .055, .012, 1).use('bone', 180).move(*(KG - A(0, 0, 1.78)))
m.add(dens((sh.use('bone') + bit).brush(lambda t: (bone(t, t.wz, -.4, 2.), t.paint(INK2, np.maximum(t.band(t.wz, .62, .028), t.band(t.wz, .70, .014)) * 1.), t.paint(INK2, np.maximum(t.band(t.wz, 1.90, .028), t.band(t.wz, 1.98, .014))))), 1.2), 'key')
bow_ = tube(np.array([(x, 0, z) for x, z in np.array(arch_(.46, .66, 0, 7)[1:] + [(-.23, 0), (0, 0), (.229, 0)])]) + k_(0, 2.12), .036, 9, 1, sharp=180).use('bone')
m.add(bow_.brush(lambda t: bone(t, t.wz, 1.9, 2.8)), 'key')
gl = plate(arch_(.42, .62, 0, 7), .03, .0, 2).use('glow:' + TEAL).move(*k_(0, 2.135))
C1 = k_(0, 2.135)


def pane(t):
    x, z = t.wx - C1[0], t.wz - C1[2] - .31
    t.paint(t.ramp(z, [(-.3, TEAL1), (.25, TEAL2)]))
    P_ = Pad(t, x, z)
    t.paint(TEAL3, P_.fill([(a * .62, b * .62 - .03) for a, b in FLAME], 4)).paint(INK0, np.maximum(P_.line([(0, -.32), (0, -.17)], .022, res=1), P_.line([(-.22, -.17), (.22, -.17)], .022, res=1)))


m.add(dens(gl.brush(pane), 1.4), 'key')

m.budget = 70000
effects(m, hit=(0, -6.2, 1.2), ward=(0, -1.75, 0), W=1.15, H=2.5, big=1.45, ribs=7, clods=6, pit=(2.7, 2.7), wisps=2, windows=3)

# ---------------------------------------------------------------- moves
gr, gx, gp = m.grip[-1]


def pose(key=(0, 0, 0), turn=0, lean=0, head=(0, 0, 0), left=0., at=(0, 0), arm=0.):
    """key: how far the hand (and the key) are from their place; left: 0 folded before her, 1 raised with the open palm."""
    p = {'hips': dict(rot=(lean * .3, 0, turn * .4), loc=(at[0], at[1], -.02)), 'spine': (-2 + lean * .3, 0, turn * .2), 'chest': (2 + lean * .4, 0, turn * .4), 'neck': (3, 0, 0), 'head': dict(rot=(1 + head[0], head[1], head[2]), scale=1.25), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .12 + at[0], .02 + at[1], an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, -1, KG + A(*key), UP, (.95, .1, 0), (-.8, .6, -.7))
    p['hand.R'] = dict(p['hand.R'], scale=1.18)
    h = A(.10, -.40, 1.72) * (1 - left) + A(.62, -.62, 2.30) * left
    al = unit(A(-.55, -.25, .75) * (1 - left) + A(.10, .10, 1) * left)
    m.hold(p, 1, h, al, unit(A(-.1, 1, -.15) * (1 - left) + A(-.15, -1, .25) * left), (.95, .35, -.6))
    p['hand.L'] = dict(p['hand.L'], scale=1.18)
    return p


def key(tr, L):
    """turn: degrees round the shaft, tip: how far it leans, win: turn of the window."""
    tab = {}
    for n, b in dict(turn=0., tip=0., win=0.).items():
        ks = dict(tr.get(n, {})); ks.setdefault(0, b); ks.setdefault(L, b)
        x = sorted(ks)
        tab[n] = pchip(x, [float(ks[i]) for i in x], np.arange(L + 1))

    def live(a, f):
        g = a.at('hand.R', gr)
        a.put('key', g, quat((tab['tip'][f], 0, 0)) @ quat((0, 0, -35 + tab['turn'][f])))
        ax = Quaternion(Vector((0, -math.cos(math.radians(5)), math.sin(math.radians(5)))), math.radians(tab['win'][f]))
        a._set('window', ax)
    return live


READY = pose()
m.stance(READY)
D = m._D(READY, 'hand.R') @ Vector(gr)
m._stance['key'] = dict(rot=(0, 0, -35), loc=tuple(D - Vector(KG)))
_play = m.play
m._stance.pop('key')                                                      # the key is placed by true position in every frame


def eyes_(K, *v):
    for f, k in v:
        K.setdefault(f, {}).update({'eye.L': dict(scale=(1, k, 1)), 'eye.R': dict(scale=(1, k, 1))})
    return K


L = 100
m.play('idle', L, {0: READY, 50: pose(lean=2, head=(-2, 0, 5)), L: READY}, m.blink({}, 34, 82), key(dict(win={50: 6}), L), loop=True, step=3)
H = 38
K = eyes_({}, (0, 1), (16, .4), (H - 2, .4), (H + 2, 1.5), (H + 16, 1.2), (84, 1))
ribs_up(m, K, H + 1, 15)
crumbs(m, K, H - 2, (0, -6.2, .1), 1.2, 1.0)
ring_(m, K, H - 13, (KG[0], KG[1], 0), .8, 14)
whisper(m, K, H - 6, (KG[0], KG[1], .2), .9, 28)
UPK, DOWN = (0, -.10, .48), (0, -.12, -.02)
m.play('attack', 84, {13: pose(UPK, -5, -3, (-6, 0, -6)), 20: pose(UPK, -5, -3, (-6, 0, -6)), 25: pose(DOWN, 3, 5, (6, 0, 0)), 31: pose(DOWN, 3, 5, (4, 0, 0)), H: pose(DOWN, 8, 5, (0, -9, 4), .15), H + 16: pose(DOWN, 8, 4, (0, -9, 4), .15), 72: pose((0, -.04, .06)), 84: READY}, K,
       key(dict(turn={0: 0, 31: 0, H: 90, H + 16: 90, 72: 0}, win={0: 0, 31: 0, H: 45, H + 16: 45, 74: 0}), 84), hit=H)
K = eyes_({}, (0, 1), (14, .55), (48, .55), (66, 1))
window_(m, K, 14, 48, 30)
OPEN = lambda y=0., b=0.: pose((0, .02 + y, .02), -4, -2 - b, (2 + b, 0, -4), 1., (0, y))
m.play('defend', 66, {12: OPEN(), 29: OPEN(), 32: OPEN(.10, 4), 39: OPEN(), 48: OPEN(), 66: READY}, K, key({}, 66), guard=(14, 48))
S = 66
K = eyes_({}, (0, .04), (42, .04), (48, 1.5), (S, 1))
open_grave(m, K, 1, 46)
crumbs(m, K, 15, (0, 0, .05), 1.9, .7)
whisper(m, K, 40, (KG[0], KG[1], .2), .9, 26)
BOW = pose((0, 0, .0), 0, 3, (17, 0, 0))
m.play('summon', S, {0: BOW, 40: BOW, 50: pose((0, 0, .03), 0, -2, (-4, 0, 0)), S: READY}, K, key(dict(turn={0: -90, 30: -90, 44: 0}, win={0: -90, 30: -90, 50: 0}), S), root={0: (0, 0, -4.1), 4: (0, 0, -4.05), 32: (0, 0, .03), 36: (0, 0, 0), S: (0, 0, 0)})
if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=18, yaw=22, pitch=6, zoom=1.1), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
