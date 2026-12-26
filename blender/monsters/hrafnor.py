"""Hrafnor, Messenger of the Black Fell: a raven as tall as a man. The three things that make a raven and not a crow: the heavy curved beak with bristles at its root, the shaggy
throat, the wedge-shaped tail. Blue-black feathers with light edges, an iron collar with the sign, one mark of light on each wing.
The wings are cut from one sheet each and really fold: three joints, and the sheet follows.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('hrafnor', 'Hrafnor, Messenger of the Black Fell', deck='Norse', attribute='WIND', type='Winged Beast', level=4, role='small', atk=1800, defense=1200, accent='#8fdcff', range='melee', reach=3.5,
          lore='He flies out every morning to see what the world has done, and is back by breakfast with all of it. What he does not say is worth more than what he does. He has never been asked twice.')
m.aim, m.size = 27000, 1.22
SIDES = ((1, '.L'), (-1, '.R'))
bb = m.bone
K0, K1, K2, K3 = '#142436', '#25486a', '#4d83ab', '#bcdcf0'                # raven: blue-black with ice on the edges
bb('root', (0, 0, 0), (0, 0, .3))
bb('body', (0, .10, .92), (0, -.12, 1.12), 'root')
bb('chest', (0, -.12, 1.10), (0, -.24, 1.34), 'body')
bb('neck', (0, -.24, 1.34), (0, -.30, 1.56), 'chest')
bb('head', (0, -.30, 1.56), (0, -.62, 1.62), 'neck')
bb('jaw', (0, -.42, 1.56), (0, -.80, 1.50), 'head')
bb('tail1', (0, .36, .82), (0, .66, .66), 'body'); bb('tail2', (0, .66, .66), (0, 1.06, .46), 'tail1')
LG = (A(.155, .10, .82), A(.175, -.06, .56), A(.175, .10, .20)); FT = A(.175, .02, 0)
SH, EL, WR, TP = A(.23, -.16, 1.30), A(.78, .10, 1.42), A(1.36, -.12, 1.52), A(2.05, .10, 1.52)      # the wing at rest is open, to the side
for q, n in SIDES:
    s = A(q, 1, 1)
    bb('la' + n, LG[0] * s, LG[1] * s, 'body'); bb('lb' + n, LG[1] * s, LG[2] * s, 'la' + n); bb('lc' + n, LG[2] * s, (FT + A(0, -.05, .05)) * s, 'lb' + n)
    m.leg('l' + n, ('la' + n, 'lb' + n, 'lc' + n), FT * s, LG[2] * s, (q * .1, -1, .1))
    bb('wa' + n, SH * s, EL * s, 'chest'); bb('wb' + n, EL * s, WR * s, 'wa' + n); bb('wc' + n, WR * s, TP * s, 'wb' + n)
m.soft = []

# ================================================================ body
tr = lambda P, r, s=24: tube(P, r, s, 5, sharp=180)
trunk = fuse([ball((.30, .40, .34), 26, 18).rot(-38, 0, 0).move(0, -.02, 1.06), tr([(0, -.10, 1.18), (0, -.24, 1.38), (0, -.30, 1.56), (0, -.32, 1.66)], [(.255, .26), (.195, .20), (.155, .165), (.10, .11)]),
              tr([(0, .10, .96), (0, .34, .82), (0, .52, .72)], [(.24, .25), (.165, .15), (.09, .06)]), ball((.160, .185, .150), 22, 14).move(0, -.36, 1.615)]
             + [ball((.115, .15, .20), 16, 10).move(q * .15, .06, .84) for q in (1, -1)], .024, 6, 5200)


def plume(t):
    up = t.n[:, 2]
    t.paint(t.ramp(t.wz + .12 * up, [(.6, K0), (.95, K1), (1.35, K2), (1.62, K1), (1.8, K0)]))
    u = np.arctan2(t.wx, -(t.wy + .05)) * .26
    r, rim, k = t.scales(u, t.wz + .35 * t.wy * smoothstep(t.wy, 0, .3) * -1, .115, 1.5)
    w = smoothstep(t.wz, .70, .95) * smoothstep(t.wz, 1.56, 1.40)
    t.shade(.6 * w, rim, NIGHT).raise_(.009, r * w)
    e = smoothstep(r, .30, .42) * smoothstep(r, .58, .46)                 # a light edge on every feather
    t.paint(K3, e * w * smoothstep(rim, .5, .1) * .40)
    t.paint(K3, smoothstep(up, .5, .95) * .18)
    t.shade(.6, t.hollow, NIGHT)


m.add(trunk.paint('#ffffff').use('hair').tile('hair').brush(plume), bones=['body', 'chest', 'neck', 'head', 'tail1'], power=5)
S = Skin(trunk, far=1.)


def leg_(t):
    t.paint(t.ramp(t.wz, [(0, IR1), (.4, IR3), (.6, K1)]))
    f = (t.wz / .055) % 1
    t.shade(.5, smoothstep(np.abs(f - .5), .36, .48) * smoothstep(t.wz, .08, .12) * smoothstep(t.wz, .50, .44), NIGHT).shade(.5, t.hollow, NIGHT)
    k = smoothstep(np.hypot((np.abs(t.wx) - FT[0]) / 1, t.wy - FT[1]), .205, .225) * (t.wz < .12)
    t.paint(IR0, k)


pa = [tr([LG[0] + A(0, 0, .06), LG[0] * .5 + LG[1] * .5, LG[1], LG[1] * .5 + LG[2] * .5, LG[2], FT + A(0, .02, .08)], [(.13, .15), (.10, .115), (.062, .066), (.042, .044), (.042, .046), (.046, .050)], 18)]
for a_, l in ((-32, .24), (0, .28), (32, .24), (180, .19)):
    d = A(sin(math.radians(a_)), -cos(math.radians(a_)), 0)
    pa.append(tr([FT + UP * .055, FT + d * l * .5 + UP * .055, FT + d * l * .85 + UP * .035, FT + d * (l + .055) + UP * .008], [.040, .034, .028, .009], 12))
g = fuse(pa, .0145, 2, 1900); g.v[:, 2] = np.maximum(g.v[:, 2], .002)
m.add(dens(g.paint('#ffffff').use('skin').brush(leg_), .8), bones=['la.L', 'lb.L', 'lc.L'], power=7, mirror=True)

# ================================================================ head: the beak is half of it
bk = fuse([tr([(0, -.40, 1.635), (0, -.56, 1.640), (0, -.74, 1.615), (0, -.90, 1.560), (0, -.965, 1.500)], [(.098, .072), (.080, .070), (.060, .058), (.036, .038), (.012, .014)], 20)], .0115, 2, 1500)
lw = fuse([tr([(0, -.40, 1.548), (0, -.56, 1.548), (0, -.74, 1.530), (0, -.875, 1.498)], [(.078, .034), (.064, .034), (.045, .028), (.014, .012)], 18)], .0115, 2, 900)


def beak(t):
    y, z = -t.wy, t.wz
    t.paint(t.ramp(y, [(.42, IR0), (.60, IR1), (.80, IR2), (.95, ICE1)])).light(.45, smoothstep(t.n[:, 2], .6, .95), ICE3)
    P_ = Pad(t, y, z, np.abs(t.n[:, 0]) > .25)
    l = P_.line([(.46, 1.612), (.62, 1.612), (.78, 1.580), (.90, 1.520)], .016, taper=.4)       # one carved line along the beak
    t.paint(PALE, l).raise_(.005, l)
    ns = P_.fill([(.52, 1.645), (.58, 1.655), (.60, 1.642), (.54, 1.632)])
    t.paint('#05080c', ns).raise_(-.006, ns).shade(.5, t.hollow, NIGHT)


m.add(dens(bk.paint('#ffffff').use('bone').brush(beak), 1.7), 'head')
m.add(dens(lw.paint('#ffffff').use('bone').brush(beak), 1.4), 'jaw')
for q, n in SIDES:
    p, nn = S.ray((q * .05, -.44, 1.665), (q, -.45, .12))
    bb('eye' + n, p, p + nn * .05, 'head')
    m.add(eye_(p + nn * .003, nn, (q * .3, 1, .30), .043, .020), 'eye' + n)
F_ = fur(K0, K1, K3, strands=3, sheen=.55)
L = [dict(p=S.ray((0, -.36, 1.62), (sin(a), -cos(a) * .4, cos(a) * .9 + .15))[0], n=(sin(a), -.2, cos(a)), d=(sin(a) * .20, -1, cos(a) * .10), l=.13, w=.07, lift=.06, curl=.08) for a in np.linspace(-1.0, 1.0, 5)]      # bristles over the beak
m.add(locks(L, rows=6).brush(F_), 'head')
rnd = np.random.default_rng(2)
L = []
for j, (z, l, n_) in enumerate(((1.30, .34, 9), (1.42, .30, 8), (1.52, .24, 7))):      # the shaggy throat
    for a in np.linspace(-1.35, 1.35, n_):
        p, nn = S.ray((0, -.24 - .05 * j, z), (sin(a), -cos(a), .05))
        L.append(dict(p=p - nn * .012, n=nn, d=(sin(a) * .25, -.12, -1), l=l * rnd.uniform(.9, 1.1) * (1 - .2 * abs(a)), w=.125, lift=.24, curl=.16))
m.add(dens(locks(L).brush(F_), .8), bones=['chest', 'neck'], power=5)
L = []
for j, (z, l, n_) in enumerate(((1.30, .42, 8), (1.46, .36, 7))):          # a cape of long feathers on the shoulders and back
    for a in np.linspace(-1.75, 1.75, n_):
        p, nn = S.ray((0, -.14 - .08 * j, z), (sin(a), cos(a), .25))
        L.append(dict(p=p - nn * .012, n=nn, d=(sin(a) * .35, .55, -.85), l=l, w=.20, lift=.14, curl=.12))
m.add(dens(locks(L).brush(F_), .8), bones=['chest', 'neck', 'body'], power=5)

# ================================================================ iron: the collar and the sign on the breast
a = np.linspace(0, 2 * pi, 18, endpoint=False)
ND = unit(A(0, -.30, 1)); e2 = unit(np.cross(A(1, 0, 0), ND))
col = strap(S, [A(0, -.265, 1.435)] * 18, [A(1, 0, 0) * sin(x) + e2 * cos(x) for x in a], .105, .042, .030, True, 3)


def collar(t):
    iron(t, np.full(len(t.p), .5)); belt(t, t.z, t.x, .052, 3, count=(5, col.long), line=.013, deep=.009)


m.add(dens(col.use('metal').brush(collar), 1.5), bones=['neck', 'chest'], power=3)
p, nn = S.ray((0, -.20, 1.26), (0, -1, .05))
m.add(dens(brooch(.105).brush(sign(.105)).aim(p + nn * .085, unit(nn + A(0, 0, .1)), UP), 1.8), 'chest')


# ================================================================ wings and tail: sheets, feathers painted and cut into the edge
def sheet(top, L_, cut, bow, th=.016, nu=41, nv=9, tip=.40):
    """A wing: top(k) -> (point on the arm, direction of the feather) for k 0..1; L_(k) length; feathers = `cut` of them. p0: (k * cut, side, way down in share), t.z in 0..1."""
    V, P0 = [], []
    ks, qs = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
    for k in ks:
        p, d = top(k)
        f = (k * cut) % 1 if k < 1 else 1
        edge = 1 - tip * (np.abs(f - .5) * 2) ** 1.25                       # round ends with notches between
        nrm = unit(np.cross(A(1, .1, .1), d)); nrm = nrm if nrm[1] * 0 + nrm[2] > 0 else -nrm
        for v in qs:
            V.append(p + d * L_(k) * edge * v + nrm * bow * sin(pi * v) + nrm * .012 * abs(f - .5) * v)
            P0.append((k * cut, 0, v * edge))
    ix = np.arange(nu * nv).reshape(nu, nv)
    F = [(ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]) for i in range(nu - 1) for j in range(nv - 1)]
    g = Geo(np.array(V), F, mat='hair', sharp=180); g.p0 = np.array(P0)
    if g.normals()[nu * nv // 2][2] < 0:
        g.f = [x[::-1] for x in g.f]
    g.k = np.repeat(ks, nv)
    g.w = None
    return g


def quills(cut, marks=True):
    """Every feather is a sword: a fuller down the middle, two bevels, a bright edge that ends in a round point; the coverts are the guards."""
    def fn(t):
        c = np.floor(t.x); f = t.x - c - .5; v = t.z
        r = np.abs(np.sin(c * 12.9898) * 43758.5) % 1
        tp = .40 * (np.abs(f) * 2) ** 1.25
        rim = (.5 - np.abs(f)) * .16                                      # metres from the edge of the blade
        tip_ = (1 - tp - v) * .8 + .0
        t.paint(t.ramp(np.clip(v, 0, 1), [(0, IR1), (.35, ICE0), (.8, ICE1), (1, ICE2)]))
        t.light(.34, (f > 0) * smoothstep(v, .2, .5), ICE3).shade(.30, (f < 0) * smoothstep(v, .2, .5), NIGHT)      # two bevels
        e = np.maximum(smoothstep(rim, .019, .010), smoothstep(tip_, .045, .025)) * smoothstep(v, .26, .34)
        t.paint(PALE, e).raise_(-.005, e)
        s = smoothstep(np.abs(f), .105, .075) * smoothstep(v, .24, .30) * smoothstep(v, .80, .72)
        t.paint(IR0, s).raise_(-.006, s)                                  # the fuller
        l = smoothstep(np.abs(f), .040, .022) * smoothstep(v, .30, .36) * smoothstep(v, .72, .62) * (c % 3 == 1)
        t.paint(LIGHT, l).paint(LIGHT1, l ** 2 * .7)                       # light in every third blade
        for v0, sz in ((.30, 1.0), (.17, 1.0)):
            g = (t.x * sz + .5 * (v0 < .2)) % 1 - .5
            b_ = v0 - .060 * (np.abs(g) * 2) ** 1.6
            in_ = smoothstep(b_ - v, -.004, .004)
            t.shade(.6, smoothstep(v - b_, .035, .0) * (1 - in_), NIGHT)
            t.paint(t.ramp(v / v0, [(0, IR0), (.6, IR1), (1, IR2)]), in_).paint(PALE, in_ * smoothstep(b_ - v, .020, .012)).raise_(.007, in_)
        t.shade(.4, t.hollow * .6, NIGHT)
    return fn


ARM = spline(np.array([SH + A(-.06, .03, .02), SH * .5 + EL * .5 + A(0, -.02, .02), EL, EL * .5 + WR * .5 + A(0, -.03, 0), WR, WR * .5 + TP * .5, TP]), 8)
sA = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ARM, axis=0), axis=1))]); sA /= sA[-1]
top = lambda k: (np.array([np.interp(min(k * 1.02, 1), sA, ARM[:, i]) for i in range(3)]), unit(A(np.interp(k, [0, .4, .7, 1], [-.02, .05, .45, 1.6]), 1, np.interp(k, [0, 1], [-.32, -.10]))))
WL = lambda k: float(np.interp(k, [0, .25, .55, .80, 1], [.62, .72, .84, .98, .92]))
CUT = 13
wing = sheet(top, WL, CUT, .035, nu=CUT * 5 + 1, nv=9)
xe, xw = float(np.interp(EL[0], ARM[:, 0], sA)), float(np.interp(WR[0], ARM[:, 0], sA))
k = wing.k
w1, w2 = smoothstep(k, xe - .09, xe + .09), smoothstep(k, xw - .08, xw + .08)
wing.solidify(.014)
k = np.interp(np.arange(len(wing.v)), np.arange(len(wing.v)), np.array([sA[np.argmin(np.linalg.norm(ARM - v, axis=1))] for v in wing.v])) if len(k) != len(wing.v) and len(wing.v) != 2 * len(k) else np.concatenate([k, k])
w1, w2 = smoothstep(k, xe - .09, xe + .09), smoothstep(k, xw - .08, xw + .08)
wing.w = ('map', {'wa.L': 1 - w1, 'wb.L': w1 * (1 - w2), 'wc.L': w1 * w2}, 0)


def wing_(t):
    quills(CUT)(t)
    c = t.x - CUT * .30
    P_ = Pad(t, c * .11, .16 - t.z * .7, (np.abs(c) < 2.2) & (t.z < .55))      # the mark on the arm
    shine(t, mark(t, P_, 0, 0, -.02, .20, 0, .022), mark(t, P_, 0, 0, -.02, .20, 0, .05))


m.add(wing.paint('#ffffff').use('bone').tile('brushed', plain=True).brush(wing_), mirror=True)
arm = tr([SH + A(-.12, .04, -.02), SH, (SH + EL) / 2, EL, (EL + WR) / 2, WR, (WR + TP) / 2, TP], [(.10, .12), (.090, .095), (.066, .070), (.060, .062), (.050, .048), (.046, .044), (.032, .028), (.010, .010)], 14)


def arm_(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, K0), (0, K1), (1, K2)])).shade(.5, t.hollow, NIGHT)
    r, rim, k_ = t.scales(t.around(), t.z, .07, 1.5)
    t.shade(.5, rim, NIGHT).raise_(.006, r)


m.add(dens(arm.paint('#ffffff').use('hair').brush(arm_), .7), bones=['chest', 'wa.L', 'wb.L', 'wc.L'], power=6, mirror=True)
TC = 7
ttop = lambda k: (A((k - .5) * .16, .40, .815 - .05 * abs(k - .5)), unit(A((k - .5) * 1.05, 1, -.52)))
tail = sheet(ttop, lambda k: .92 - .75 * abs(k - .5), TC, .03, nu=TC * 5 + 1, nv=9, tip=.34).solidify(.014)
m.add(tail.paint('#ffffff').use('bone').tile('brushed', plain=True).brush(quills(TC)), bones=['tail1', 'tail2'], power=4)

# ================================================================ stance: how a wing folds
X = effects(m, hit=(0, -2.9, .75), ward=(0, -1.45, 1.15), R=1.0, big=.85, ice=6, flakes=6, crumb=quill_)


def wings(open_=0., up=0., sweep=0., twist=0.):
    """open_ 0 folded on the back .. 1 stretched; up: degrees it is lifted; sweep: degrees it is swept back."""
    f = 1 - open_
    k = {}
    for q, n in SIDES:
        k['wa' + n] = (twist + 0 * f, q * (66 * f - up), q * (30 * f + sweep))
        k['wb' + n] = (0, 0, q * (-118 * f - 6))
        k['wc' + n] = (0, 0, q * (112 * f + 4))
    return k


BASE = wings(.34, 56, 10)


def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=0, tail=0, w=None):
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'neck': neck, 'head': head, 'jaw': (jaw, 0, 0), 'tail1': (tail, 0, 0), 'tail2': (tail * .6, 0, 0)}
    w = w or BASE
    return {**k, **w}


m.stance({})
m.base = {'l.L': A(.02, -.05, 0), 'l.R': A(-.02, .07, 0)}
STILL = ps(neck=(4, 0, 0), head=(-2, 0, 0))
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: STILL, 10: STILL}, **e)
else:
    lids = lambda *ks: {f: {e: dict(scale=(1, 1, v)) for e in ('eye.L', 'eye.R')} for f, v in ks}
    IDLE = 90
    m.move('idle', IDLE, merge({0: STILL, 20: ps(at=(0, 0, .010), neck=(0, 0, 10), head=(-2, 8, 14), w=wings(.36, 60, 10)), 45: ps(at=(0, 0, -.008), chest=(2, 0, 0), neck=(6, 0, 4), head=(0, 0, 6), tail=3, w=wings(.33, 53, 10)),
                                56: ps(at=(0, 0, .004), neck=(2, 0, -10), head=(-2, -9, -14), jaw=0, w=wings(.35, 57, 10)), 70: ps(at=(0, 0, .010), neck=(0, 0, -8), head=(-4, -6, -10), jaw=9, tail=-3, w=wings(.36, 60, 10)), IDLE: STILL},
                               lids((0, 1), (48, 1), (51, .08), (55, 1), (IDLE, 1))), loop=True, step=3)

    ATT, HIT = 74, 33                                                    # two beats straight up, he tips over and falls on him beak first with half closed wings, goes through, opens them wide and swings off
    ST = {}
    for l, i in (('l.L', 1), ('l.R', 0)):                                # the feet hang, then lie back under the tail
        ST[l] = track({0: (0, 0, 0, 0), 8: (0, 0, 0, 0), 12: (0, .02, .62, 50), 17: (0, -.02, 1.45, 60), 21: (0, .28, 1.95, 78), 26: (0, -.35, 1.75, 95), 30: (0, -1.10, 1.35, 95), HIT: (0, -1.60, 1.02, 90), 37: (0, -2.0, .55, 55), 41: (0, -2.30, .38, 20), 46: (0, -2.05, .62, 30),
                       53: (0, -1.25, .85, 40), 60: (0, -.40, .42, 20), 65 + i: (0, 0, 0, 0), ATT: (0, 0, 0, 0)})
    K = merge({0: STILL, 6: ps(body=(8, 0, 0), at=(0, .06, -.21), chest=(6, 0, 0), neck=(8, 0, 0), head=(-12, 0, 0), tail=10, w=wings(.9, 66, 6)), 10: ps(body=(-14, 0, 0), at=(0, .02, .30), chest=(-4, 0, 0), neck=(4, 0, 0), head=(4, 0, 0), tail=-14, w=wings(1, -30, -6)),
               14: ps(body=(-12, 0, 0), at=(0, .02, .82), neck=(6, 0, 0), head=(4, 0, 0), tail=8, w=wings(1, 60, 4)), 18: ps(body=(-2, 0, 0), at=(0, 0, 1.40), neck=(12, 0, 0), head=(4, 0, 0), jaw=8, tail=-10, w=wings(1, -22, -4)),
               22: ps(body=(26, 0, 0), at=(0, -.12, 1.66), chest=(8, 0, 0), neck=(14, 0, 0), head=(-2, 0, 0), jaw=18, tail=4, w=wings(.86, 34, 22)), 26: ps(body=(52, 0, 0), at=(0, -.62, 1.40), chest=(8, 0, 0), neck=(2, 0, 0), head=(-12, 0, 0), jaw=8, tail=2, w=wings(.52, 26, 44)),
               30: ps(body=(56, 0, 0), at=(0, -1.42, .92), chest=(6, 0, 0), neck=(-4, 0, 0), head=(-20, 0, 0), jaw=0, tail=0, w=wings(.40, 20, 52)), HIT: ps(body=(50, 0, 0), at=(0, -1.98, .52), chest=(6, 0, 0), neck=(-4, 0, 0), head=(-22, 0, 0), jaw=0, tail=-4, w=wings(.44, 22, 50)),
               36: ps(body=(34, 0, 0), at=(0, -2.34, .24), chest=(8, 0, 0), neck=(10, 0, 0), head=(-8, 0, 0), jaw=2, tail=-22, w=wings(.80, 44, 24)), 40: ps(body=(4, 0, 0), at=(0, -2.42, .30), chest=(-2, 0, 0), neck=(2, 0, 6), head=(-4, 0, 8), jaw=20, tail=-24, w=wings(1, 70, -4)),
               44: ps(body=(-12, 0, 0), at=(0, -2.24, .52), neck=(6, 0, 6), head=(0, 0, 8), jaw=22, tail=14, w=wings(1, -26, -8)), 49: ps(body=(-12, 0, 0), at=(0, -1.72, .74), neck=(8, 0, 0), tail=16, w=wings(1, 58, 0)), 54: ps(body=(-10, 0, 0), at=(0, -1.12, .78), neck=(6, 0, 0), tail=14, w=wings(1, -18, 0)),
               60: ps(body=(-6, 0, 0), at=(0, -.40, .36), neck=(6, 0, 0), tail=12, w=wings(1, 54, 0)), 66: ps(body=(4, 0, 0), at=(0, 0, -.11), neck=(4, 0, 0), tail=4, w=wings(.7, 44, 8)), ATT: STILL}, lids((0, 1), (18, 1), (24, .7), (HIT, .3), (40, 1), (ATT, 1)))
    spray(m, K, HIT, m.track(ATT, K, ST)(HIT, 'head', (0, -1.0, 1.5)), (0, -.45, .8), .95, 1.9, 1.35)
    m.move('attack', ATT, K, ST, hit=HIT, step=1)

    DEF, GA, GB = 62, 13, 44                                             # he closes both wings before himself like a cloak
    CLOAK = lambda k=0: ps(body=(8, 0, 0), at=(0, .10 + .06 * k, -.20 - .03 * k), chest=(6, 0, 0), neck=(14 + 4 * k, 0, 0), head=(-12, 0, 0), jaw=8 * k, tail=8, w=wings(.86, 6 - 4 * k, -58 - 5 * k))
    K = merge({0: STILL, 6: ps(body=(-4, 0, 0), at=(0, .04, .04), w=wings(.95, 48, 6)), 12: CLOAK(), 24: CLOAK(), 28: CLOAK(1), 35: CLOAK(), GB: CLOAK(), 53: ps(at=(0, .02, -.04), w=wings(.7, 34, 4)), DEF: STILL}, lids((0, 1), (12, .75), (28, .35), (38, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 25)
    m.move('defend', DEF, K, guard=(GA, GB))

    SUM = 66                                                             # he comes gliding down out of the snow, brakes with three beats, and calls
    UPS = {l: track({0: (0, 2.0, 1.75, 40), 10: (0, 1.3, 1.25, 40), 20: (0, .45, .55, 10), 27 + i: (0, 0, .0, 0), SUM: (0, 0, 0, 0)}) for l, i in (('l.L', 1), ('l.R', 0))}
    K = merge({0: ps(body=(18, 0, 0), at=(0, 2.0, 1.9), neck=(-6, 0, 0), w=wings(1, 22, 6)), 8: ps(body=(10, 0, 0), at=(0, 1.4, 1.40), neck=(-2, 0, 0), w=wings(1, 26, 6)), 13: ps(body=(-14, 0, 0), at=(0, .95, 1.05), neck=(10, 0, 0), tail=20, w=wings(1, 62, -4)),
               18: ps(body=(-22, 0, 0), at=(0, .55, .72), neck=(16, 0, 0), tail=26, w=wings(1, -16, -10)), 23: ps(body=(-16, 0, 0), at=(0, .22, .30), neck=(12, 0, 0), tail=20, w=wings(1, 58, 0)), 30: ps(body=(8, 0, 0), at=(0, .02, -.18), neck=(8, 0, 0), tail=6, w=wings(.9, 36, 4)),
               40: ps(body=(-8, 0, 0), at=(0, 0, .02), chest=(-6, 0, 0), neck=(-14, 0, 0), head=(-10, 0, 0), jaw=22, tail=-4, w=wings(.92, 52, 4)), 50: ps(body=(-8, 0, 0), at=(0, 0, .02), chest=(-6, 0, 0), neck=(-12, 0, 0), head=(-8, 0, 0), jaw=18, tail=-4, w=wings(.90, 48, 4)), SUM: STILL}, lids((0, 1), (30, .7), (40, 1.1), (SUM, 1)))
    whirl(m, K, 1, 36, 1.2)
    show(m, K, 'fx_ring', (25, .2), (32, 1.2), (38, 1.5), (41, .02))
    m.move('summon', SUM, K, UPS)


def card():
    p = ps(body=(4, 0, 0), at=(0, 0, .02), chest=(-2, 0, 0), neck=(4, 0, 12), head=(0, 0, 12), jaw=16, tail=-4, w=wings(.80, 50, 6))
    m.move('card', 8, {0: p, 4: dict(p), 8: p}, soft=[])


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=62, pitch=4, zoom=1.2), ao_tint=NIGHT)
