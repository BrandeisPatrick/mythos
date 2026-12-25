"""Obsequia, Headmistress of the Last Bell. The hem of her gown is a churchyard with its fence, a rose window stands behind her head,
and with a key as tall as a door she unlocks the ground."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('obsequia', 'Obsequia, Headmistress of the Last Bell', H=3.10, build='f', deck='Undead', role='ace', attribute='DARK', type='Spellcaster', level=8, atk=2800, defense=2500, accent=TEAL,
         range='ranged', lore='Nobody has ever left her academy early. A few have left it late, and she wrote each of them a very good reference.')
U, P = m.U, m.P
m.hands(left=62, right=125, spread=1.2)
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


# breastplate, gorget and shoulders of dark enamel with one ivory line; the stone where her force comes from
def plate_(t):
    z = t.wz
    t.paint(t.ramp(z, [(Z(100), INK0), (Z(118), INK2), (Z(134), INK3)])).shade(.5, t.hollow, VIOLET)
    x = np.abs(t.wx)
    for i in range(4):                                                     # four ribs a side, ivory, drawn into the plate
        c = Z(121.5 - 4.6 * i) - x * .45 + .9 * x ** 2
        b = t.soft(.024 - np.abs(z - c)) * t.soft(x - .065) * t.soft(np.interp(z, [Z(100), Z(122)], [.17, .26]) - x)
        t.paint(BONE2, b).raise_(.010, b)
    t.paint(BONE2, t.soft(.016 - np.abs(z - Z(131.5) + .55 * x ** 1.5)))


m.shell(lambda c: lo(c.trunk - 1, c.z - 100, 132.5 - c.z - .12 * c.ax), .085, brush=plate_, mat='bone', share=.5, relax=6)
pauldrons(m, 3, 1.15, .40, .62, .42, .14, cols=(BONE1, BONE2, BONE3), line=INK2, step=.17, droop=28)
gem(m, A(0, m.spot(0, 122)[0][1] - .075, Z(124.5)), A(0, -1, .12), .30)
claws(m, 1, .115, .019); claws(m, -1, .095, .019)
gt = []
for q, n in ((1, 'L'), (-1, 'R')):                                         # a cuff that ends in a blade towards the elbow
    e, w_ = m.P['elbow'] * [q, 1, 1], m.P['wrist'] * [q, 1, 1]
    d = unit(e - w_); o = unit(np.cross(d, A(0, 1, 0)) * q); o = o if o[0] * q > 0 else -o
    b = blade_([w_ + o * .075, w_ + d * .22 + o * .105, w_ + d * .42 + o * .15, w_ + d * .60 + o * .26], o, .075, .022)
    m.add(dens(b.paint('#ffffff').use('metal').brush(trim_(line=BONE2, w=.014)), 1.1), 'fore.' + n)

# ---------------------------------------------------------------- head: a white mask under a gable hood, a rose window behind it


darkness(m, .092, .024, .36, .165, .03)
CR = []
for a_, L_, w_ in ((0, 1.25, .115), (24, 1.02, .10), (-24, 1.02, .10), (47, .78, .085), (-47, .78, .085)):
    r = math.radians(a_)
    o = m.HC + A(.40 * math.sin(r), -.40, .10 + .50 * math.cos(r)) * U
    d = unit(A(math.sin(r) * .85, .36, math.cos(r)))
    CR.append(blade_([o - d * .06 * U, o + d * L_ * .4 * U - A(0, .03, 0) * U, o + d * L_ * U + A(0, .10, 0) * U], unit(A(0, -1, .3)), w_ * U, .035 * U))
    CR[-1].p0[:, 2] += 4 * (len(CR) - 1)


def crown(t):
    i = np.floor((t.z + 1) / 4); z = t.z - 4 * i
    L_ = np.array([1.25, 1.02, 1.02, .78, .78, .78])[np.clip(i.astype(int), 0, 5)] * U
    t.paint(t.ramp(z / L_, [(0, BONE1), (.5, BONE2), (1, BONE3)])).shade(.45, t.soft(.007 - np.abs(t.x)) * (z / L_ < .75), PLUM)
    t.paint(INK2, t.soft(.012 - np.abs(z / L_ - .20)) + t.soft(.012 - np.abs(z / L_ - .27)))


m.add(dens(many(CR).paint('#ffffff').use('bone').brush(crown), 1.2), 'head')
# the veil in front: black lace from the brow of the hood to the breast; only the slits shine over it
u_, q_ = np.linspace(-1, 1, 15), np.linspace(0, 1, 7)
vpos = lambda u, k, o: np.stack([u * (.33 + .10 * k) * U, m.HC[1] - (.46 + .10 * k - .20 * u ** 2) * U - o, m.HC[2] + (-.13 - 1.10 * k + .05 * u ** 2) * U], -1)
vl = leaf_sheet(vpos, 15, 7, .012, lancets(5, .10))


def veil(t):
    t.paint(t.ramp(t.z, [(0, INK0), (1, INK1)]))
    x, z = t.x * .38 * U, (1 - t.z) * 1.10 * U
    damask(t, x, z, .16, INK4, area=1. * (t.y < .5), k=.55)
    t.paint(BONE2, t.soft(.018 - (1 - t.z) * .8 * U)).paint(BONE2, t.soft(.007 - np.abs(t.z - .05) * U))


m.add(dens(vl.brush(veil), 1.3), bones=['head', 'chest'], power=2)


def hood(t):
    x, z, y = t.wx / U, (t.wz - m.HC[2]) / U, (t.wy - m.HC[1]) / U
    cloth(t, m.HC[2] - .3, m.HC[2] + .35)
    e = t.z                                                               # 0 at the front rim
    t.paint(BONE2, t.soft(.040 - e)).paint(BONE2, t.soft(.007 - np.abs(e - .062)))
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
RW = .92
HW = m.HC + A(0, .74 * U, .42 * U)
m.bone('window', HW, HW + A(0, .3, 0), 'chest')
tilt = lambda g: g.rot(90, 0, 0).rot(-5, 0, 0).move(*HW)
disc = lathe([(0, .022), (RW * .5, .022), (RW * .985, .022), (RW * .985, -.022), (RW * .5, -.022), (0, -.022)], 48, 1, 180).use('glow:' + TEAL)
m.add(dens(tilt(disc.brush(lambda t: rosewindow(t, t.x, t.y, RW))), 1.6), 'window')
fr = ring(RW, .1, 64, section=[(-.045, -.045), (.02, -.060), (.055, -.03), (.055, .03), (.02, .060), (-.045, .045)], sharp=180).use('bone')
for i in range(16):                                                       # rays: long lancets between short ones, one part with the frame
    b = 2 * pi * i / 16
    lg = i % 2 == 0
    c = tube([(RW + .02, 0, 0), (RW + (.20 if lg else .08), 0, 0), (RW + (.62 if lg else .26), 0, 0)], [(.060, .034), (.085 if lg else .055, .030), (0, 0)], 6, 2, 'none', sharp=180).rot(0, 0, math.degrees(b) + 22.5)
    fr = fr + c
m.add(tilt(fr.brush(lambda t: bone(t, t.wz, HW[2] - RW, HW[2] + RW * .6)).use('metal')), 'window')
for q in (1, -1):                                                         # two ribs carry it
    m.add(tube([(q * .10, nk[1] + .13, Z(118)), (q * .20, nk[1] + .30, Z(130)), (q * .30, HW[1] - .02 + .10, HW[2] - RW * .86)], [.030, .028, .024], 8, 3, sharp=180).use('bone').brush(lambda t: bone(t, t.wz, 2., 2.8)), 'chest')

# ---------------------------------------------------------------- the key
KG = A(-1.10, -.52, 1.84)                                                 # where she holds it
m.bone('key', KG, KG + UP * .5, 'root')
k_ = lambda x, z, y=0.: KG + A(x, y, z - 1.78)
sh = tube([k_(0, .02), k_(0, .10), k_(0, .22), k_(0, 1.0), k_(0, 1.70), k_(0, 1.95), k_(0, 2.10)], [.050, .062, .036, .030, .036, .060, .044], 12, 2, sharp=180)
bit = extrude([(0, .10), (.50, .02), (.62, .14), (.56, .27), (.36, .27), (.36, .35), (.60, .37), (.68, .52), (.56, .74), (.40, .62), (.24, .56), (.22, .72), (0, .76)], .060, .016, 1).use('bone', 180).move(*(KG - A(0, 0, 1.78)))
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

def mpos(u, k, o):
    a_ = u * (1.50 + .12 * k)
    r = .26 + .10 * k + 1.12 * k ** .85 + o
    z_ = Z(135.5) - .06 * np.abs(u) - k * (1.95 - .42 * np.abs(u) ** 1.5)
    return np.stack([r * np.sin(a_) * 1.18, nk[1] + .06 + r * .80 * np.cos(a_) + .05 * k * np.cos(u * 7 * pi), z_], -1)


mg = leaf_sheet(mpos, 43, 11, .020, lancets(7, .10))
m.add(dens(hang(m, mg.brush(mantle_(7, .10, 1., (3.0, 1.95), .34, crest=(.62, .52), w=.040)), mpos, 'chest', name='mt', most=16, gain=.5), 1.05))
m.budget = 70000
effects(m, hit=(0, -6.2, 1.2), ward=(0, -1.75, 0), W=1.15, H=2.5, big=1.45, ribs=7, clods=6, pit=(2.7, 2.7), wisps=2, windows=3)

# ---------------------------------------------------------------- moves
gr, gx, gp = m.grip[-1]


TL = dict(tilt=0.)


def pose(key=(0, 0, 0), turn=0, lean=0, head=(0, 0, 0), left=0., at=(0, 0), arm=0., tilt=1.):
    """key: how far the hand (and the key) are from their place; left: 0 folded before her, 1 raised with the open palm."""
    p = {'hips': dict(rot=(4 + lean * .3, -3, 6 + turn * .4), loc=(.05 + at[0], at[1], -.02)), 'spine': (1 + lean * .3, 3, 5 + turn * .2), 'chest': (4 + lean * .4, 5, 7 + turn * .4), 'neck': (3, 0, 0), 'head': dict(rot=(-7 + head[0], -3 + head[1], -14 + head[2]), scale=1.15), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .12 + at[0], .02 + at[1], an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, -1, KG + A(*key), unit(A(-.20, -.12, .95) * tilt + UP * (1 - tilt)), (.95, .1, .3), (-.8, .6, -.7))
    p['hand.R'] = dict(p['hand.R'], scale=1.18)
    h = A(.66, -.74, 1.86) * (1 - left) + A(.62, -.66, 2.34) * left
    al = unit(A(-.30, -.10, .95) * (1 - left) + A(.10, .10, 1) * left)
    m.hold(p, 1, h, al, unit(A(-.25, -.55, .80) * (1 - left) + A(-.15, -1, .25) * left), (.95, .35, -.6))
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
        z_ = (a.d('hand.R').to_quaternion() @ Vector(unit(gx))).normalized()
        a.put('key', g, Vector((0, 0, 1)).rotation_difference(z_) @ quat((0, 0, 200 + tab['turn'][f])))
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
m.play('attack', 84, {13: pose(UPK, -5, -3, (-6, 0, -6)), 20: pose(UPK, -5, -3, (-6, 0, -6)), 25: pose(DOWN, 3, 5, (6, 0, 0), tilt=0.), 31: pose(DOWN, 3, 5, (4, 0, 0), tilt=0.), H: pose(DOWN, 8, 5, (0, -9, 4), .15, tilt=0.), H + 16: pose(DOWN, 8, 4, (0, -9, 4), .15, tilt=0.), 72: pose((0, -.04, .06)), 84: READY}, K,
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
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=-9, zoom=1.38, shift=(0, .11), fov=42), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
