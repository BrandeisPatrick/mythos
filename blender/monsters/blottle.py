"""Blottle, Imp of the Last Drop: an inkwell on a closed book, and the ink has come out to look. One smooth body of violet ink, a pen
nib for a beak, two quills laid back like the ears of an owl, a cork for a hat, two long arms and a quill that it uses as a spear (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('blottle', 'Blottle, Imp of the Last Drop', attribute='WATER', type='Fiend', level=4, atk=1700, defense=1400, range='ranged', reach=6.2, role='small', accent='#c39cff',
         lore='Every contract signed with its ink has a second page. It never lies about this, but it does wait, very politely, until it has been asked.')
BZ = .30
m.bone('book', (0, .05, 0), (0, .05, .3), 'root')
m.bone('glass', (0, .02, BZ), (0, .02, BZ + .4), 'book')
CP = np.array([(0, .02, .62), (0, .03, .90), (0, .0, 1.16), (0, -.04, 1.38)])
bb = m.chain('b', CP, 'glass')
HD = A(0, -.06, 1.52)
m.bone('head', (0, -.03, 1.36), (0, -.05, 1.7), bb[-1])
AR = [A(.17, 0, 1.12), A(.44, .02, .98), A(.60, -.20, 1.02)]
m.bone('arm1.L', AR[0], AR[1], bb[1]); m.bone('arm2.L', AR[1], AR[2], 'arm1.L'); m.bone('hand.L', AR[2], AR[2] + A(.03, -.14, 0), 'arm2.L')
m.mirror_bones()


def cover(t):
    x, y = t.x, t.y
    out = np.abs(t.n[:, 2]) > .5
    board(t, x, -y, .62, .50, None, 1.0)
    gilt(t, t.soft(np.abs(x) + np.abs(y) - .96), .008)
    chart(t, x, -y, .40, out * 1.0, A1, 4, 9, .8)


def block_(t):
    leaf_(t); edges(t, t.z, 1.0, .040)


def spine(t):
    t.paint(t.ramp(t.z, [(-.14, D0), (.12, D2)]))
    for x in (-.42, 0, .42):
        gilt(t, t.band(t.x, x, .045), .010)


for z in (.030, .265):
    g = block((1.24, 1.00, .050), bevel=.018, seg=2).use('bone'); g.p0, g.sharp = g.v.copy(), 180
    m.add(g.move(0, .05, z).brush(cover), 'book')
g = block((1.16, .92, .19), bevel=.008, seg=1).use('cloth'); g.p0, g.sharp = g.v.copy(), 180
m.add(g.move(0, .02, .148).brush(block_), 'book')
g = tube([(-.62, 0, 0), (.62, 0, 0)], [(.06, .145)] * 2, 18, 2, cap='flat', sharp=180).use('bone'); g.p0 = g.v.copy()
m.add(g.move(0, .54, .148).brush(spine), 'book')


def glass(t):
    z = t.wz - BZ; a = np.arctan2(t.wx, -(t.wy - .02))
    t.paint(t.ramp(z, [(0, INKV), (.25, D1), (.42, D2)])).shade(.4, t.hollow, INKV)
    e = .16 + .045 * np.sin(a * 5) + .02 * np.sin(a * 11 + 1)                 # what has run over
    t.paint(INKV, t.soft(z - .36 + e * .4)).raise_(.008, t.soft(z - .36 + e * .4, .01))
    b = t.soft(.62 - np.abs(a)) * t.soft(.125 - np.abs(z - .185)) * (t.wy < 0)       # the label
    leaf_page = np.maximum(b, 0)
    t.paint(C1, leaf_page); script(t, a * .36, z, leaf_page * t.soft(.50 - np.abs(a)), .075, .8, 3)
    gilt(t, (t.band(np.abs(a) * .36, .62 * .36, .020) * t.soft(.135 - np.abs(z - .185)) + t.band(np.abs(z - .185), .125, .020) * t.soft(.63 - np.abs(a))) * (t.wy < 0))
    star_sign(t, t.wx, z - .20, .11, (t.wy > .02) * 1.0)


g = turned([(0, 0), (.30, .0), (.345, .035), (.35, .12), (.335, .24), (.26, .33), (.205, .355), (.205, .40), (.245, .42), (.245, .455), (.20, .465), (.17, .42), (0, .42)], 34, 3, 'gem')
m.add(g.move(0, .02, BZ).brush(glass), 'glass')


def inkp(t):
    z = t.wz
    t.paint(t.ramp(z, [(.6, INKV), (.85, D1), (1.2, D2), (1.65, '#8f5ad8')])).shade(.5, t.hollow, INKV)
    s, k = t.spots(.17, .024, 5, vary=.7)
    t.paint(D3, s * smoothstep(t.n[:, 2], -.1, .4) * .8)
    x, zz = np.abs(t.wx), z - HD[2]
    f = smoothstep(-t.n[:, 1], .05, .3) * (z > 1.32)
    t.paint(INKV, t.soft(.125 - np.hypot(x, (zz + .062) * 1.15)) * f)       # the ink is darkest where the nib comes out of it
    for i in range(3):                                                       # and runs from the corners of the eyes
        t.paint(D0, t.soft(.011 - np.abs(x - .150 - .026 * i)) * t.soft(zz + .10 + .035 * i) * (zz < .0) * f)
    star_sign(t, t.wx, z - 1.06, .10, (t.wy < 0) * 1.0)


parts = [tube([(0, .02, .66), (0, .03, .82), (0, .01, 1.04), (0, -.03, 1.28), (0, -.05, 1.42)], [(.165, .165), (.170, .165), (.205, .180), (.135, .130), (.12, .12)], 24, 5), ball((.225, .225, .205), 26, 16).move(*HD),
         tube([HD + A(0, .04, .04), HD + A(0, .22, .10), HD + A(0, .38, .07), HD + A(0, .50, -.05)], [.185, .135, .065, .010], 18, 5)]
for q in (1, -1):
    f = A(q, 1, 1)
    parts += [tube([AR[0] * f + A(-q * .06, 0, .02), (AR[0] + AR[1]) / 2 * f, AR[1] * f, (AR[1] + AR[2]) / 2 * f, AR[2] * f], [.075, .056, .055, .058, .050], 14, 5),
              ball((.075, .085, .065), 14, 9).move(*(AR[2] * f + A(q * .01, -.07, 0))),
              ]
    for i, x in enumerate((-.045, .0, .045)):
        parts.append(tube([AR[2] * f + A(q * .01 + x, -.10, .02), AR[2] * f + A(q * .01 + x * 1.2, -.19, .015), AR[2] * f + A(q * .01 + x * 1.2, -.20, -.055)], .023, 8, 3))
g = fuse(parts, .017, 4, 9000); g.p0 = g.v.copy()
g.paint('#ffffff').skin([*bb, 'head'] + [b + s for b in ('arm1', 'arm2', 'hand') for s in ('.L', '.R')], 5)
W = m._weights(g); x, z = g.v[:, 0], g.v[:, 2]
for b in W:
    if b[-2:] in ('.L', '.R'):
        W[b] = W[b] * smoothstep(x * (1 if b[-1] == 'L' else -1), .10, .24) * smoothstep(z, 1.34, 1.26)
W[bb[1]] = W[bb[1]] + 1e-4; tot = sum(W.values()); g.w = ('map', {b: w / tot for b, w in W.items()}, 0)
m.add(g.brush(inkp), None)
for q in (1, -1):
    m.add(eye(.078, .22, iris=.80).rot(0, 0, q * 22).move(*(HD + A(q * .100, -.180, .035))), 'head')
    m.add(lid_shell((.092, .080, .092)).rot(-26, 0, 0).rot(0, -q * 22, 0).rot(0, 0, q * 22).move(*(HD + A(q * .100, -.175, .035))).brush(lambda t: (t.paint(t.ramp(t.z, [(0, D1), (.09, D2)])), gilt(t, t.soft(.016 - t.z)))), 'head')
# ---- the beak: a gilt nib with its slit and its hole, and the last drop hanging from it
P = spline(np.array([HD + A(0, -.13, -.045), HD + A(0, -.27, -.055), HD + A(0, -.42, -.095), HD + A(0, -.56, -.175), HD + A(0, -.63, -.265)]), 6); k = np.linspace(0, 1, len(P))
g = sweep(P, A(0, -.35, -1), np.interp(k, [0, .30, .48, .80, 1], [.080, .105, .100, .040, .004]), np.interp(k, [0, .5, 1], [.030, .020, .008]), .55, 16).use('metal'); g.sharp = 180
NL_ = float(g.p0[:, 2].max())


def beak(t):
    v = t.z / NL_
    gilt(t, 1 + 0 * t.x, 0); t.shade(.35, smoothstep(v, .15, 0), INKV)
    t.paint(INKV, np.maximum(t.soft(.0065 - np.abs(t.x)) * (v > .46), t.soft(.022 - np.hypot(t.x, t.z - .45 * NL_))))
    t.paint(D2, t.band(v, .24, .05)); t.paint(INKV, t.soft((v - .90) * NL_))


m.add(g.brush(beak), 'head')
dp = turned([(0, -.050), (.026, -.036), (.032, -.014), (.020, .016), (.006, .046), (0, .060)], 14, 2, 'gem')
m.add(dp.move(*(P[-1] + A(0, 0, -.035))).brush(lambda t: t.paint(t.ramp(t.z, [(-.05, D2), (.05, INKV)]))), 'head')
for q in (1, -1):                                                           # two quills laid back
    P = spline(np.array([HD + A(q * .12, .06, .14), HD + A(q * .19, .20, .27), HD + A(q * .27, .40, .36), HD + A(q * .36, .62, .36)]), 6); k = np.linspace(0, 1, len(P))
    g = sweep(P, A(q * .9, -.3, .8), .085 * np.interp(k, [0, .12, .5, .85, 1], [.22, .62, 1, .66, .03]) * (1 - .12 * (np.arange(len(P)) % 6 == 3)), .010, .2, 12).use('cloth')

    def ear(t, L=float(g.p0[:, 2].max())):
        v = t.z / L
        t.paint(t.ramp(v, [(0, D1), (.40, D2), (.62, C1), (1, C2)])); t.shade(.30, smoothstep(np.abs((((t.z - np.abs(t.x) * .9) / .060) % 1) - .5) * 2, .70, .95), D0); gilt(t, t.band(t.x, 0, .014))
    m.add(g.brush(ear), 'head')
ck = turned([(0, 0), (.085, 0), (.105, .10), (.10, .115), (0, .115)], 20, 1, 'cloth').rot(-8, 12, 0).move(*(HD + A(.02, .03, .20)))
m.add(ck.brush(lambda t: (leaf_(t, .4 + 0 * t.x), t.paint('#b07a4a', .75), gilt(t, t.band(t.z, .035, .018)))), 'head')
# ---- the quill: a feather of paper with a nib of gilt, held like a spear
G0_ = AR[2] * [-1, 1, 1] + A(-.01, -.12, -.01)
QD = unit(A(-.10, -.30, 1))
qp = lambda s, b=0.0: G0_ + QD * s + A(0, 1, .3) * b
m.add(tube([qp(-.66), qp(-.55), qp(0), qp(.55), qp(1.05, .10)], [.004, .020, .020, .017, .008], 10, 4, sharp=180).use('cloth').brush(lambda t: leaf_(t, .8 + 0 * t.x)), 'hand.R')
nib = tube([qp(-.50), qp(-.60), qp(-.74), qp(-.84)], [.024, .040, .026, .002], 10, 4, sharp=180).use('metal')
m.add(nib.brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), 'hand.R')
P = np.array([qp(.16), qp(.45, .01), qp(.80, .05), qp(1.10, .14), qp(1.30, .26)]); P = spline(P, 6)
k = np.linspace(0, 1, len(P))
g = sweep(P, A(.2, -1, -.2), .165 * np.interp(k, [0, .12, .5, .85, 1], [.10, .75, 1, .62, .02]) * (1 - .10 * (np.arange(len(P)) % 6 == 3)), .010, .18, 14).use('cloth')


def plume(t):
    v = t.z / t.z.max()
    t.paint(t.ramp(v, [(0, D2), (.35, '#8f5ad8'), (.6, C1), (1, C2)]))
    t.shade(.30, smoothstep(np.abs((((t.z - np.abs(t.x) * .9) / .070) % 1) - .5) * 2, .70, .95), D0)
    gilt(t, t.band(t.x, 0, .018))


m.add(g.brush(plume), 'hand.R')

# ---------------------------------------------------------------- effects and moves
HIT = 32
C_ = A(0, -.9, 1.1); END = A(0, -6.0, 1.2)
DR = []
for i in range(5):
    n = fx_bone(m, f'fx_drop{i}', C_); DR.append(n); s = (1.25, .85, .85, .7, .7)[i]; q = np.linspace(0, 1, 11)
    g = tube(C_ + np.stack([.03 * sin(q * 7), -.16 * s + q * .85 * s, 0 * q], 1), list(.135 * s * np.sin(pi * np.clip(q * .84 + .10, 0, 1)) ** .8 * (1 - q) ** .7 * (q > 0)), 12, 1, sharp=180)
    g.col[:, :3] = ramp([(0, D3), (.3, D2), (1, INKV)], smoothstep(g.v[:, 1], C_[1] - .15, C_[1] + .5)); g.col[:, 3] = .97
    m.add(g.use('fx'), n)
fx_drops(m, 'fx_splat', END, 15, 1.2, .085, 3, (INKV, D2))
fx_mist(m, 'fx_burst', END, .95, 8, 5, (INKV, D1, D2), .9, .5)
fx_star(m, 'fx_star', END, A(0, .8, .5), .85, .8)
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .04, UP, 1.15, .2, (D3, D1), .8)
fx_ring(m, 'fx_pool', (0, .05, .03), UP, 1.05, .16, (A2, D2), .7)
fx_star(m, 'fx_ward', A(0, -.95, 1.0), A(0, -1, .2), .80, .8)
fx_drops(m, 'fx_up', A(0, .02, .8), 10, .75, .05, 6, (INKV, D2), (0, 0, .6))


def P_(lean=0, rise=0, tw=0, head=(0, 0, 0), L=None, R=None, sq=1.0, book=None, y=0):
    P = {'b1': dict(rot=(lean * .4, 0, tw * .3), loc=(0, y, rise), scale=(1 / sq ** .5, sq, 1 / sq ** .5)), 'b2': (lean * .4, 0, tw * .4), 'b3': (lean * .3, 0, tw * .3), 'head': head}
    for s, v in (('.L', L), ('.R', R)):
        for b, r in zip(('arm1', 'arm2', 'hand'), v or ((0, 0, 0),) * 3):
            P[b + s] = r
    if book:
        P['book'] = book
    return P


m.stance({'arm1.L': (0, 16, 0), 'arm2.L': (0, 0, 20), 'head': (4, 0, 0)})
m.move('idle', 84, {0: P_(), 28: P_(-3, .02, 6, (0, 8, 10), ((0, -8, 0), (0, 0, -20), (0, 0, 0)), sq=1.05), 56: P_(3, -.01, -6, (0, -8, -10), sq=.97), 84: P_()}, None, (), loop=True, step=3)
TH = ((0, -58, 40), (0, 0, 30), (0, 0, 0)); TF = ((0, 10, 78), (0, 0, -10), (30, 0, 0))
K = {0: P_(), 11: P_(14, -.16, -20, (-6, 0, 10), sq=.80), 21: P_(-26, .16, -34, (12, 0, 26), ((0, -30, -30), (0, 0, -30), (0, 0, 0)), ((30, 60, -50), (-40, 0, 0), (0, 0, 0)), 1.16), 26: P_(-28, .18, -36, (12, 0, 28), ((0, -32, -30), (0, 0, -30), (0, 0, 0)), ((34, 64, -54), (-40, 0, 0), (0, 0, 0)), 1.18),
     30: P_(34, .02, 30, (-18, 0, -22), ((0, 10, 40), (0, 0, 0), (0, 0, 0)), ((-20, 10, 60), (20, 0, 0), (30, 0, 0)), 1.05), 40: P_(30, 0, 26, (-16, 0, -20), ((0, 10, 36), (0, 0, 0), (0, 0, 0)), ((-18, 10, 54), (18, 0, 0), (26, 0, 0))), 52: P_(4, -.05, 4, sq=.92), 66: P_()}
for i, n in enumerate(DR):
    b = 2 * pi * i / 5 + .4; o = A(.55 * cos(b), 0, .40 * sin(b)) * (i > 0); st = 27 + i
    show(K, n, (st, .25, (0, .3, .4)), (st + 2, 1.0, tuple(o * .8 + A(0, -.8, .25))), (HIT + i - 1, 1.1, tuple(o * .5 + A(0, -4.8, .1))), (HIT + 1 + i, 0, tuple(A(0, -5.0, .1))))
show(K, 'fx_splat', (HIT, .2), (HIT + 6, 1.0), (HIT + 13, 1.12, (0, 0, -.35)), (HIT + 17, 0, (0, 0, -.6)))
show(K, 'fx_burst', (HIT, .3), (HIT + 6, 1.0), (HIT + 14, 1.1), (HIT + 18, 0)); show(K, 'fx_ring', (HIT + 1, .2), (HIT + 8, 1.05), (HIT + 12, 1.2), (HIT + 15, 0)); show(K, 'fx_star', (HIT + 1, .2), (HIT + 6, 1.0), (HIT + 11, 1.1), (HIT + 14, 0))
m.move('attack', 66, K, None, (), hit=HIT)
IN = P_(0, -.07, 0, (4, 0, 0), ((0, 52, 40), (0, 0, 60), (0, 0, 0)), ((0, -52, -40), (0, 0, -60), (0, 0, 0)), .36)          # back into the bottle up to the eyes
I2 = P_(0, -.10, 0, (6, 0, 0), ((0, 52, 40), (0, 0, 60), (0, 0, 0)), ((0, -52, -40), (0, 0, -60), (0, 0, 0)), .32, dict(loc=(0, .10, 0)))
K = {0: P_(), 5: P_(-6, .06, sq=1.10), 12: IN, 26: IN, 30: I2, 38: IN, 46: IN, 54: P_(-8, .08, sq=1.12), 64: P_()}
show(K, 'fx_ward', (9, .3, (0, .3, -.3)), (15, 1.0, (0, 0, -.3)), (27, .97, (0, 0, -.3)), (31, 1.1, (0, 0, -.3)), (38, 1.0, (0, 0, -.3)), (46, 1.0, (0, 0, -.3)), (53, 0, (0, 0, -.3))); show(K, 'fx_pool', (9, .3), (16, 1.0), (46, 1.05), (55, 0)); show(K, 'fx_up', (47, .3), (53, 1.0), (59, 1.1, (0, 0, -.2)), (63, 0, (0, 0, -.4)))
m.move('defend', 64, K, None, (), guard=(12, 47))
Z = P_(0, -.62, 0, (0, 0, 0), ((0, 60, 40), (0, 0, 60), (0, 0, 0)), ((0, -60, -40), (0, 0, -60), (0, 0, 0)), .30); Z['head'] = dict(rot=(0, 0, 0), scale=.35)
Z['hand.R'] = dict(rot=(0, 0, 0), scale=.02); Z2 = {**Z, 'glass': (0, 0, 8)}; Z3 = {**Z, 'glass': (0, 0, -8)}
TA = P_(-14, .24, 0, (10, 0, 0), ((0, -60, -20), (0, 0, -30), (0, 0, 0)), ((0, 60, 20), (0, 0, 30), (0, 0, 0)), 1.25); TA['head'] = dict(rot=(10, 0, 0), scale=1.0); TA['hand.R'] = dict(rot=(0, 0, 0), scale=1.0)
K = {0: Z, 10: Z, 14: Z2, 18: Z3, 22: Z, 32: TA, 42: P_(6, -.05, 0, (-4, 0, 0), sq=.92), 60: P_()}
show(K, 'fx_up', (22, .3), (30, 1.15), (38, 1.25, (0, 0, -.15)), (43, 0, (0, 0, -.4))); show(K, 'fx_pool', (2, .3), (14, 1.0), (32, 1.25), (38, 0))
m.move('summon', 60, K, None, ())

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=28, yaw=24, pitch=5, zoom=.92), ao_tint='#2c1a55', soft=1)
