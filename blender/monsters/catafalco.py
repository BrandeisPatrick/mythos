"""Catafalco, Porter of the Narrow Trunks. Night porter of the academy; he carries one piece of luggage, it is taller than he is, and he never asks what is in it."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('catafalco', 'Catafalco, Porter of the Narrow Trunks', H=2.10, build='m', deck='Undead', role='small', attribute='EARTH', type='Warrior', level=4, atk=1300, defense=2100, accent=TEAL,
         range='melee', reach=3.4, lore='One trunk a guest, one guest a trunk. He carries it to the door, he knocks, and he does not wait for a tip.')
U, P = m.U, m.P
m.hands(left=60, right=60)
an, nk = P['ankle'], P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]


# ---------------------------------------------------------------- a porter's livery: short coat with two rows of buttons, teal piping, a stripe down the leg
def coat(t):
    cloth(t, .8, 1.8)
    arm = t.soft(np.abs(t.wx) - .245, .004)
    f = (1 - arm) * (t.wy < 0) * 1.
    w = np.interp(t.wz, [Z(94), Z(106), Z(128)], [.075, .080, .135])
    e = np.abs(np.abs(t.wx) - w)
    t.paint(INK3, f * t.soft(w - np.abs(t.wx)) * .45).paint(TEAL, f * t.soft(.009 - e))
    k = t.wz / .098
    t.paint(BONE3, f * t.soft(.019 - np.hypot(np.abs(t.wx) - w + .036, (k - np.floor(k) - .5) * .098)))
    for z_ in (Z(97) + .0,):
        t.paint(TEAL, (1 - arm) * t.band(t.wz, z_, .016))


def trousers(t):
    cloth(t, .0, .95)
    t.paint(TEAL, t.soft(.017 - np.abs(t.wy - an[1] - (t.wz - .1) * -.02)) * (np.abs(t.n[:, 0]) > .6) * (np.abs(t.wx) > np.interp(t.wz, [.1, .9], [abs(an[0]), .12])))


m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 93), c.arm), 137.5 - c.z, (.88 - c.fo) * 25), .048, brush=coat, share=.34, relax=6)
m.shell(lambda c: lo(c.arm, (c.fo - .74) * 25, (1.12 - c.fo) * 25), .072, brush=lambda t: (t.paint(BONE3), t.shade(.4, t.hollow, PLUM)), share=.5)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM), share=.26, mat='skin')
m.shell(lambda c: lo(c.leg + 5, 96 - c.z, c.z - 9), .040, brush=trousers, share=.30, relax=5)
shoe(m, .36, .155, .12, BONE2)
# two straps: over the shoulder, down the breast, under the arm and back to the trunk
def strap(q):
    f = lambda a, z, o=.062: m.torso(np.array([a * q]), z, o)[0]
    sh_ = A(q * .150, nk[1] + .02, Z(134.5) + .075)
    P_ = [f(2.55, 121), f(2.60, 130), sh_ + A(0, .075, -.02), sh_, sh_ + A(0, -.085, -.035), f(.62, 126), f(.66, 118), f(.80, 110), f(1.25, 104.5), f(1.9, 104), f(2.5, 107)]
    P_ = spline(np.array(P_), 3)
    c = A(0, yw, 0)
    N = np.array([unit((x - c) * [1, 1, 0] + UP * 2.2 * max(0, 1 - abs(x[1] - nk[1]) / .12) * (x[2] > Z(131))) for x in P_])
    g = sweep(P_, N, .034, .011, 0, 8)
    return g


for q in (1, -1):
    m.add(strap(q).paint('#ffffff').use('skin').brush(lambda t: (t.paint(BONE1), t.paint(INK2, t.soft(.004 - np.abs(np.abs(t.x) - .024))), t.shade(.35, t.hollow, PLUM))), 'chest')
GRIP = {q: m.torso(np.array([.64 * q]), 121.5, .085)[0] for q in (1, -1)}
# a high stiff collar up to the cheek bones
a = np.linspace(-pi, pi, 40, endpoint=False)
rows = []
for r, z, o in ((.125, -.045, 0), (.100, .0, 0), (.112, .09, 0), (.150, .185, 0), (.155, .19, 0), (.140, .185, 0), (.098, .09, 0)):
    gap = np.exp(-(a / .30) ** 2)
    rows.append(np.stack([r * 1.05 * sin(a), nk[1] - .005 - r * cos(a), nk[2] + z - (.13 * gap + .02 * cos(a)) * smoothstep(z, .02, .17)], 1))
m.add(dens(rings(rows).paint('#ffffff').use('cloth').brush(lambda t: (t.paint(t.ramp(t.wz, [(nk[2], BONE1), (nk[2] + .15, BONE3)])), t.paint(TEAL1, t.soft(.010 - np.abs(np.abs(np.arctan2(t.wx, nk[1] - t.wy)) - .52)) * (t.wz > nk[2] + .02)), t.shade(.5, t.hollow, PLUM))), 1.2), 'neck')


# ---------------------------------------------------------------- head: a mask of pressed card with a painted moustache, a flat round cap
def face(t, x, z):
    f = porcelain(t, x, z, wide=.115, high=.060, slant=-.06)
    ax = np.abs(x)
    ln = lambda d, w: t.soft((w - np.abs(d)) * U)
    m1 = t.soft((.052 * np.clip(1 - ((ax - .10) / .125) ** 2, 0, 1) ** .7 - np.abs(z + .245 - .18 * np.maximum(ax - .13, 0) - .25 * (ax - .1) ** 2)) * U) * (ax > .004)
    curl = t.soft((.018 - np.abs(np.hypot(ax - .235, z + .175) - .032)) * U) * (z > -.24)
    t.paint(INK1, f * np.maximum(m1, curl)).paint(INK1, f * ln(z - .115 + .10 * (ax - .17), .014) * (np.abs(ax - .175) < .10))
    t.paint(TEAL1, f * t.soft((.020 - np.hypot(ax - .27, z + .10)) * U) * .0)
    t.paint(PLUM, f * ln(ax - .345, .004) * .6)


head_(m, face)
m.eyes(TEAL2, x=.178, z=.004, w=.076, h=.026, slant=-.06, lift=.022)
coif(m, lambda a, e: .035 + .05 * np.exp(-((e + .1) / .4) ** 2), line=lambda a: np.interp(a, [0, .8, 1.15, 1.35, 1.9, 3.2], [.70, .62, .25, -.35, -.40, -.50]))
CP = m.HC + A(0, .035, .30) * U
cap = lathe([(0, .33), (.30, .33), (.445, .30), (.475, .25), (.455, .20), (.415, .15), (.420, .0), (.405, -.02), (.36, .02), (0, .05)], 40, 1, 180).scale(U)


def livery(t):
    r = np.hypot(t.x, t.y) / U
    top_ = t.soft(t.z - .245 * U)
    t.paint(INK1).paint(BONE3, top_).paint(TEAL, t.soft(.012 - np.abs(t.z - .235 * U))).paint(INK1, top_ * t.soft((.012 - np.abs(r - .35)) * U))
    t.paint(TEAL, t.band(t.z, .065 * U, .045 * U)).paint(BONE2, np.maximum(t.band(t.z, .095 * U, .012 * U), t.band(t.z, .035 * U, .012 * U)))
    sign(t, t.x, -t.y, .56 * U, area=top_ * (r < .33), frame=INK2)


m.add(dens(cap.use('cloth').brush(livery), 1.5).rot(-9, 5, 0).move(*CP), 'head')
vz = np.linspace(-1.05, 1.05, 15)
rows = [np.stack([(.40 + d) * U * np.sin(vz) * (1 - .06 * d), -(.40 + d * np.cos(vz * .9)) * U * np.cos(vz), np.full(15, -.0) * U - d * .42 * U * np.cos(vz)], 1) for d in (0, .11, .20)]
vs = loft(rows, 1, 1, .018); vs.sharp = 180
m.add(vs.paint('#ffffff').use('skin').brush(lambda t: (t.paint(INK1), t.paint(BONE2, t.soft(-t.y - .0 - 9)))).rot(-9, 5, 0).move(*CP), 'head')

# ---------------------------------------------------------------- the trunk: a coffin of ivory with bands of black iron, straps, a handle, and labels from everywhere
CH, CW = 1.98, .80
OL = [(-.20, 0), (.20, 0), (.40, 1.34), (.235, CH), (-.235, CH), (-.40, 1.34)]
m.bone('trunk', (0, 0, 0), (0, 0, .5), 'root')                              # modelled round the origin, its foot on z = 0, lid towards +y
m.bone('lid', (-.33, .13, .7), (-.33, .13, 1.2), 'trunk')


def _d(t):
    d, _ = t._way(t.x, t.z, np.array(OL, float), True, 1)
    return d


LAB = [(-.17, 1.52, .21, 12, 0), (.14, 1.22, .24, -9, 1), (-.17, 1.14, .16, 6, 2), (.10, .33, .17, 14, 3), (-.04, 1.76, .15, -8, 2)]


def trunk(lid):
    def fn(t):
        t.x, t.z = (t.p[:, 0]).astype(np.float32), t.p[:, 2].astype(np.float32)
        fl = (np.abs(t.y) > (.0 if lid else .10)) * 1.
        d = _d(t)
        t.paint(t.ramp(t.z / CH, [(0, BONE1), (.4, BONE2), (1, BONE3)])).shade(.3, t.stripes(t.x, .16, .07) * (d > .03), PLUM)
        for z_ in (.20, 1.34, 1.78):
            t.paint(INK2, t.band(t.z, z_, .085)).paint(INK4, np.maximum(t.band(t.z, z_ - .050, .010), t.band(t.z, z_ + .050, .010)))
        t.paint(INK2, t.soft(.038 - d)).paint(TEAL, t.soft(.007 - np.abs(d - .052)))
        if lid:
            sign(t, -t.x, t.z - .76, .52, frame=INK2, area=fl)
            P_ = Pad(t, t.x, t.z, fl)
            for x, y, s, r, k in LAB:                                      # luggage labels
                c, q = math.cos(math.radians(r)), math.sin(math.radians(r))
                R = lambda p: [((a * c - b * q) * s + x, (a * q + b * c) * s + y) for a, b in p]
                if k == 1:
                    t.paint(TEAL1, P_.dot(x, y, s * .5)).paint(BONE3, np.abs(np.hypot(t.x - x, t.z - y) - s * .40) < .007).paint(BONE3, P_.fill(R([(a * .55, b * .55) for a, b in ARCH]), 1)).paint(TEAL1, P_.fill(R([(a * .55, b * .55) for a, b in FLAME]), 4))
                else:
                    b_ = [(-.5, -.34), (.5, -.34), (.5, .34), (-.5, .34)]
                    t.paint((INK3, TEAL1, BONE3, TEAL)[k], P_.fill(R(b_), 1)).paint((BONE3, BONE3, INK2, BONE3)[k], P_.line(R([(a * .84, b * .80) for a, b in b_]), .009, close=True, res=1))
                    for i, w in enumerate((.30, .22)):
                        t.paint((BONE3, BONE3, INK2, BONE3)[k], P_.line(R([(-w, .09 - .19 * i), (w, .09 - .19 * i)]), .017, res=1))
        t.shade(.45, t.hollow, PLUM)
    return fn


def inside(t):
    t.paint(t.ramp(t.p[:, 2] / CH, [(0, TEAL3), (.5, TEAL2), (1, TEAL)]))


bx = coffin(OL, .24, .022).use('bone', 180)
m.add(dens(bx.brush(trunk(False)), .9), 'trunk')
gl = extrude([(x * .84, .06 + z * .94) for x, z in OL], .02, 0, 1).use('glow:' + TEAL)
m.add(dens(gl.brush(inside), .4).move(0, .122, 0), 'trunk')
ld = coffin(OL, .055, .016).use('bone', 180)
m.add(dens(ld.brush(trunk(True)), 1.3).move(0, .158, 0), 'lid')
hd = [tube([(q * .405, y, .98), (q * .465, y, 1.02), (q * .465, y, 1.18), (q * .405, y, 1.22)], .020, 7, 2, sharp=180) for q in (1, -1) for y in (0,)]
hd.append(tube([(-.10, 0, CH - .01), (-.09, 0, CH + .075), (.09, 0, CH + .075), (.10, 0, CH - .01)], .022, 7, 3, sharp=180))
m.add(many([h.paint('#ffffff').use('metal') for h in hd]).brush(lambda t: t.paint(INK3)), 'trunk')

m.budget = 45000
effects(m, hit=(0, -3.3, .8), ward=(0, -1.2, 0), W=1., H=2., big=1.0, ribs=0, clods=7, pit=(1.35, 1.4), wisps=2, windows=1)
MIST = []
for i in range(4):                                                        # torn mist that is squeezed out from under the trunk
    rnd = np.random.default_rng(20 + i)
    k = np.linspace(0, 1, 9)
    x = .16 * np.sin(k * 5 + i) * k; z = .06 + .34 * k ** 1.4 + .07 * np.sin(k * 7 + i)
    w = .26 * np.sin(pi * np.clip(k, .06, .985)) ** .6 * (1 + rnd.uniform(-.45, .35, 9))
    al = .85 * np.minimum(1, 5 * k) * (1 - k ** 2.2)
    P_ = np.stack([x, -1.35 * k, z], 1)
    U_ = A(.5, 0, .85)
    g = sheet([P_ + U_ * (q * w)[:, None] for q in (-1, -.4, .4, 1)], [TEAL, TEAL2, TEAL2, TEAL], [0 * al, al, al, 0 * al], False)
    n_ = fx_bone(m, f'fx_mist{i}', (0, -2.55, .05), FRONT)
    m.add(g.move(0, -2.55, 0), n_); MIST.append(n_)


# ---------------------------------------------------------------- moves
BACKP, BACKR = A(.0, .262, .30), (-2, 2, 0)                                # how the trunk hangs on his back


def trunk_(tr, L):
    """k: 0 on his back .. 1 set down in front of him, turned so that its lid looks at the rival; y: how far in front; lid: degrees it stands open; z: lifted; tip: leaning."""
    tab = {}
    for n, b in dict(k=0., y=-.75, lid=0., z=0., tip=0.).items():
        ks = {0: b, L: b, **tr.get(n, {})}
        x = sorted(ks)
        tab[n] = pchip(x, [float(ks[i]) for i in x], np.arange(L + 1))

    def live(a, f):
        k = tab['k'][f]
        C = a.d('chest')
        rest = m._D(READY, 'chest')
        M0 = C @ rest.inverted()
        p0 = M0 @ Vector(BACKP); q0 = M0.to_quaternion() @ quat(BACKR)
        hy = a.at('hips', m.bones['hips'][0])[1]
        p1 = Vector((0, tab['y'][f], tab['z'][f])); q1 = quat((tab['tip'][f], 0, 180))
        s = math.sin(pi * k)
        e = Vector((-.95 * s, 0, .32 * s))                                 # it travels round his right side
        a.put('trunk', p0.lerp(p1, k) + e, q0.slerp(q1, k))
        a._set('lid', quat((0, 0, tab['lid'][f])))
        if k > .55:                                                        # both hands on its edges
            w = smoothstep(k, .55, .95)
            D = a.d('trunk')
            for q, n in ((1, '.L'), (-1, '.R')):
                t_ = D @ Vector((-q * .43, -.10, 1.12))
                h0 = a.at('hand' + n, m.bones['hand' + n][0])
                Wr = a.d('hand' + n).to_quaternion()
                a.reach('upper' + n, 'fore' + n, 'hand' + n, h0.lerp(t_, w), Vector((q * .9, .3, -.6)), Wr)
    return live


def heave(tr, lid, L):
    """live() for the attack. tr: {frame: (k, forward, height, tip, up)}: k as in trunk_; the place of his hands, how far the trunk is tipped (+ back over his head, - down on the rival), and how high up its sides he holds it."""
    x = sorted(tr); T_ = [pchip(x, [float(tr[i][j]) for i in x], np.arange(L + 1)) for j in range(5)]
    x = sorted(lid); ld_ = pchip(x, [float(lid[i]) for i in x], np.arange(L + 1))
    side_ = lambda h: np.interp(h, [0, 1.34, CH], [.20, .40, .235]) + .03

    def live(a, f):
        k, gy, gz, tip, h = (v[f] for v in T_)
        M0 = a.d('chest') @ m._D(READY, 'chest').inverted()
        p0 = M0 @ Vector(BACKP); q0 = M0.to_quaternion() @ quat(BACKR)
        q1 = quat((tip, 0, 180))
        p1 = Vector((0, gy, gz)) - q1 @ Vector((0, 0, h))
        s = math.sin(pi * k)
        a.put('trunk', p0.lerp(p1, k) + Vector((-.95 * s, 0, .32 * s)), q0.slerp(q1, k))
        a._set('lid', quat((0, 0, ld_[f])))
        if k > .55:
            w = smoothstep(k, .55, .95)
            D = a.d('trunk')
            for q, n in ((1, '.L'), (-1, '.R')):
                t_ = D @ Vector((-q * side_(h), -.02, h))
                h0 = a.at('hand' + n, m.bones['hand' + n][0])
                Wr = a.d('hand' + n).to_quaternion()
                a.reach('upper' + n, 'fore' + n, 'hand' + n, h0.lerp(t_, w), Vector((q * .9, .3, -.6)), Wr)
    return live


def pose(lean=0, turn=0, go=0., drop=0., head=(0, 0, 0), step=0., wide=.17, hands='straps'):
    p = {'hips': dict(rot=(4 + lean * .45, 0, turn * .5), loc=(0, go, -.02 - drop)), 'spine': (3 + lean * .3, 0, turn * .25), 'chest': (4 + lean * .3, 0, turn * .25), 'neck': (-2 - lean * .3, 0, -turn * .4), 'head': (-9 - lean * .5 + head[0], head[1], head[2] - turn * .5), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * wide, .02 + go - q * step, an[2]), (q * .35, -1, 0), q * 16)
        if hands == 'straps':
            c = m._D(p, 'chest') @ Vector(GRIP[q])
            m.hold(p, q, tuple(c), unit(A(-q * .2, .0, 1)), unit(A(-q * .5, .85, 0)), (q * .95, .15, -.6))
        else:
            c = m._D(p, 'chest') @ Vector((q * .36, P['chest'][1] - .46, Z(104)))
            m.hold(p, q, tuple(c), unit(A(0, -.3, 1)), unit(A(-q, -.1, 0)), (q * .95, .3, -.6))
    return p


READY = pose()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 48: pose(1.5, head=(2, 0, 8)), 70: pose(-1, head=(0, 0, 0)), L: READY}, m.blink({}, 30, 82), trunk_({}, L), loop=True, step=3)
H = 30
# He swings the trunk off his back, takes two heavy steps with it, heaves it over his head and slams it down on the rival, open side first. The lid claps shut, and he shoulders it again.
K = eyes_({}, (0, 1), (14, .5), (H - 2, .5), (H + 2, 1.3), (87, 1))
crumbs(m, K, H, (0, -2.6, .08), 1.2, .55)
for i, n_ in enumerate(MIST):
    r = (-100, -38, 38, 100)[i]
    show(m, K, n_, (H, (.5, .15, .5), (0, 0, 0), (0, 0, r)), (H + 3, (1., .85, 1.), (0, 0, 0), (0, 0, r)), (H + 9, (1.1, 1.25, 1.1), (.25 * math.sin(math.radians(r)), -.25 * math.cos(math.radians(r)), .05), (0, 0, r)), (H + 16, (.5, 1.4, .25), (.5 * math.sin(math.radians(r)), -.5 * math.cos(math.radians(r)), .15), (0, 0, r)))
# where his feet are: each step a stride, the body falls into it
S1 = pose(12, 6, -.34, .10, (2, 0, 0), .16, .20, 'box')
S2 = pose(4, -5, -.70, .05, (0, 0, 0), -.16, .20, 'box')
HIGH = pose(-13, 0, -.86, .02, (-12, 0, 0), .14, .22, 'box')
SLAM = pose(24, 0, -1.12, .24, (-8, 0, 0), .18, .26, 'box')
REST_ = pose(17, 0, -1.10, .18, (-4, 0, 0), .18, .26, 'box')
m.play('attack', 87, {7: pose(12, 14, .06, .10), 13: S1, 18: S2, 24: HIGH, 26: HIGH, H: SLAM, H + 4: REST_, H + 7: SLAM, H + 12: REST_, H + 21: pose(-2, 4, -.70, .05, step=-.10, hands='box'), H + 30: pose(8, -8, -.30, .06, step=.08, hands='box'), H + 42: pose(8, 6, 0, .07), 87: READY}, K,
       heave({0: (0, -.6, 1.2, 0, 1.1), 3: (0, -.6, 1.2, 0, 1.1), 14: (.97, -1.00, 1.25, 4, 1.02), 18: (1, -1.25, 1.45, 8, .90), 24: (1, -1.05, 1.98, 42, .62), 26: (1, -1.08, 2.02, 46, .60), H - 1: (1, -1.72, 1.34, -44, .55), H: (1, -1.76, .94, -72, .55),
              H + 3: (1, -1.74, 1.04, -62, .55), H + 7: (1, -1.76, .92, -75, .55), H + 12: (1, -1.72, 1.02, -60, .60), H + 21: (1, -1.22, 1.32, 2, .95), H + 29: (.92, -.95, 1.30, 6, 1.05), H + 41: (0, -.6, 1.2, 0, 1.1), 87: (0, -.6, 1.2, 0, 1.1)},
             {0: 0, 14: 0, 25: 112, H - 1: 118, H + 3: 96, H + 7: 0, H + 9: 14, H + 11: 0, 87: 0}, 87), step=1, hit=H)
K = eyes_({}, (0, 1), (13, .45), (48, .45), (66, 1))
BH_ = lambda b=0.: pose(8, 0, .28 + b, .20, (8, 0, 0), 0, .22, 'box')
window_(m, K, 15, 47, 29)
crumbs(m, K, 13, (0, -.55, .05), .7, .35)
m.play('defend', 72, {6: pose(8, 10, 0, .06), 14: BH_(), 29: BH_(), 32: BH_(.09), 39: BH_(), 47: BH_(), 60: pose(6, 6, 0, .05), 72: READY}, K,
       trunk_(dict(k={4: 0, 13: 1, 48: 1, 62: 0}, y={0: -.45, 13: -.45, 29: -.45, 32: -.36, 39: -.45, 72: -.45}, z={9: .22, 13: 0, 48: 0, 55: .22, 62: 0}, tip={29: 0, 32: 5, 38: 0}), 72), guard=(15, 47))
# summon: the trunk alone falls out of the sky and stands; it knocks inside, the lid swings open, he steps out of the light in it, and the trunk hops round onto his back
S, YT = 70, .52
K = eyes_({}, (0, .3), (30, .3), (38, 1.35), (S, 1))
crumbs(m, K, 13, (0, YT, .05), 1.0, .5)
ring_(m, K, 12, (0, YT, 0), 1.2, 15)


def coming(L):
    """The trunk stands behind him with its lid to the front, then it rises, turns round and hangs itself on his back."""
    T = np.arange(L + 1); t_ = lambda q: pchip(sorted(q), [float(q[i]) for i in sorted(q)], T)
    ld, up, k_, tip = t_({0: 0, 19: 0, 20: 9, 21: 0, 23: 0, 24: 12, 25: 0, 27: 0, 34: 118, 41: 112, 46: 0, L: 0}), t_({0: 0, 45: 0, 51: .42, 57: 0, L: 0}), t_({0: 0, 46: 0, 57: 1, L: 1}), t_({0: 0, 18: 0, 20: 1.5, 22: 0, 24: -2, 26: 0, L: 0})
    M_ = m._D(READY, 'chest').inverted()

    def live(a, f):
        M0 = a.d('chest') @ M_
        k = k_[f]
        a.put('trunk', Vector((0, YT, 0)).lerp(M0 @ Vector(BACKP), k) + Vector((0, .10 * math.sin(pi * k), up[f] * (1 - .3 * k))), (quat((0, 0, 180 * (1 - k))) @ quat((tip[f], 0, 0))).slerp(M0.to_quaternion() @ quat(BACKR), smoothstep(k, .6, 1)))
        a._set('lid', quat((0, 0, ld[f])))
    return live


STP = lambda go, st: pose(5, 0, go, .04, (4, 0, 0), st, .16)
m.play('summon', S, {0: pose(0, go=YT), 29: pose(0, go=YT), 34: STP(.30, .16), 39: STP(.04, -.14), 44: pose(2, go=-.02), 51: pose(9, go=0, head=(6, 0, 0)), 56: pose(5, go=0), 58: pose(13, drop=.09, go=0, head=(12, 0, 0)), 62: pose(3, 5, head=(-2, 0, 0)), 65: pose(1, -3), S: READY}, K, coming(S), step=1)
for f, p in m.clips['summon']['keys'].items():                              # he is only as large as the trunk while he is in it: he grows as he steps through the light
    k = float(np.interp(f, (0, 29, 37, S), (.46, .46, 1, 1))); k = k if f in range(1, 38) else 1.
    if k < 1 and 'hips' in p:
        h = p['hips'] = dict(p['hips']) if isinstance(p['hips'], dict) else dict(rot=p['hips'])
        c, z = A(0, YT, .10 * smoothstep(1 - k, 0, .5)), A(*m.bones['hips'][0])
        l = z + A(*h.get('loc', (0, 0, 0))) + A(*m._stance.get('hips', {}).get('loc', (0, 0, 0)))
        w = np.interp(f, (29, 37), (YT, .12)); c[1] = l[1]                   # smaller about the place where he stands
        h['loc'] = tuple(A(*h.get('loc', (0, 0, 0))) + (c - l) * (1 - k) * A(0, 0, 1) + A(0, 0, 0)); h['scale'] = k
carry(m, 'summon', {0: (0, 0, 0), 1: (0, 0, 5.6, 0, 4), 4: (0, 0, 5.0, 0, 4), 8: (0, 0, 3.0, 0, 3), 11: (0, 0, .85, 0, 1), 12: (0, 0, .02, 0, 0), 15: (0, 0, .16, 0, -4), 18: (0, 0, 0, 0, 0), S: (0, 0, 0)}, (0, YT, 0))
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=6, zoom=1.08), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
