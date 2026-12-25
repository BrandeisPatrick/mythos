"""Draft B for mothilde: a tall lady who conducts, and her dress flies off as a storm of moths. A still picture only.
/opt/blender-venv/bin/python blender/decks/draft3/mothilde_b.py --out=build/draft3/b [--texture=1024]"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../..'), os.path.join(HERE, '..')]
from undead import *

m = Folk('mothilde', 'Mothilde', H=2.45, build='f', deck='Undead', role='small', attribute='WIND', type='Spellcaster', level=3, atk=1200, defense=1600, accent=TEAL, range='ranged', lore='Draft.')
m.budget = 400000
U, P = m.U, m.P
m.hands(left=12, right=12)
an, nk = P['ankle'], P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]
rng = np.random.RandomState(8)

FWD = [(.02, .06), (.18, .30), (.42, .50), (.72, .58), (.86, .52), (.74, .30), (.56, .10), (.34, -.02), (.04, -.06)]
HND = [(.03, .02), (.30, .0), (.50, -.10), (.52, -.30), (.40, -.48), (.30, -.62), (.24, -.44), (.10, -.24), (.02, -.10)]

# ---------------------------------------------------------------- the dress: whole on her right, torn into moths on her left
X0 = .30                                                                   # it leans away: the hem is swept to her left
WX = [(.02, .80), (.30, .56), (.70, .27), (1.05, .06), (z0, 0)]
SW = lambda z: np.interp(z, [a for a, _ in WX], [b for _, b in WX])
nu, nv = 96, 30
a = np.linspace(-pi, pi, nu, endpoint=False)
rows, p0 = [], []
for i, k in enumerate(np.linspace(0, 1, nv)):
    z = z0 + .02 - k * (z0 - .02)
    rx = np.interp(k, [0, .08, .3, .65, 1], [.165, .205, .27, .40, .60]); w = 1 + (.10 * k) * np.cos(a * 13 + k * 2.2)
    x = rx * w * np.sin(a); y = -rx * .88 * w * np.cos(a)
    lift_ = .50 * k ** 2.2 * smoothstep(np.sin(a), -.1, 1.)                 # the side that comes undone is already in the air
    rows.append(np.stack([x + SW(z) * k ** .6 + .22 * lift_, y + yw * (1 - k) + .10 * k, z + lift_], 1)); p0.append(np.stack([a, np.zeros(nu), np.full(nu, k)], 1))
g = rings(rows); g.p0 = np.vstack(p0)
if g.normals()[nu * 8][1] > 0 and rows[8][0][1] < 0 or g.normals()[nu * 8 + nu // 2][1] > 0:
    g.f = [f[::-1] for f in g.f]


def gown(t):
    k, u = t.z, t.x
    t.paint(t.ramp(k, [(0, INK2), (.4, INK1), (1, INK0)])).shade(.45, smoothstep(np.cos(u * 13 + k * 2.2), .1, -.95) * smoothstep(k, .1, .5), VIOLET).light(.22, smoothstep(np.cos(u * 13 + k * 2.2), .5, 1) * smoothstep(k, .1, .5), INK4)
    c = u / (2 * pi) * 13; f = (c - np.floor(c) - .5); v = (1 - k) * (z0 - .02)      # the hem: a frieze of pale moths; higher up they are only a shimmer
    for v0, s, col, al in ((.22, .30, BONE2, 1.), (.62, .15, INK3, .9)):
        w = f * 2 * pi / 13 * np.interp(k, [0, .3, .65, 1], [.18, .27, .40, .60]); x, z = np.abs(w) / s, (v - v0) / s
        pad = Pad(t, x, z)
        t.paint(col, al * np.maximum(pad.fill([(a * .62, b * .8) for a, b in FWD], 4), pad.fill([(a * .62, b * .8) for a, b in HND], 4)))
    for v0, w in ((.035, .035), (.085, .010), (.40, .010)): t.paint(BONE2, t.band(v, v0, w))
    t.shade(.5, t.hollow, VIOLET)


m.add(dens(g.paint('#ffffff').use('cloth').brush(gown), 1.3), 'hips')


def bodice(t):
    cloth(t, 1.1, 2.1)
    f = (t.wy < 0) * (np.abs(t.wx) < .26); k = t.wz / .070
    t.paint(BONE2, f * t.soft(.012 - np.hypot(t.wx, (k - np.floor(k) - .5) * .070)))


m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 99), c.arm), 137.5 - c.z, (1.0 - c.fo) * 25), .040, brush=bodice, share=.4, relax=6, lift=lambda c: .12 * np.exp(-((c.up - .35) / .28) ** 2) * smoothstep(c.arm, -2, 5))
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM), share=.26, mat='skin')

# ---------------------------------------------------------------- head: no white face; a dark veil, two lights behind it, and a wide hat that is a moth with open wings


def veil_(t, x, z):
    t.paint(t.ramp(z, [(-.6, INK0), (.5, INK1)])).shade(.35, t.stripes(x, .16, .3), VIOLET)


head_(m, veil_, mat='face', off=.03)
m.eyes(TEAL2, x=.175, z=.00, w=.105, h=.034, slant=.10, lift=.045)
V_ = []
for i in range(11):                                                        # the veil ends in points over her collar
    b = 2 * pi * i / 11; d = A(sin(b), -cos(b), 0)
    V_.append(petal(m.HC + d * .36 * U - UP * .10 * U, unit(-UP + d * .16), d, .80 * U, .30 * U, 6, bud(8, 1., .45, .8), .008, .3, 8))
g = many(V_); m.add(g.paint('#ffffff').use('cloth').brush(lambda t: cloth(t, 1.9, 2.4)), 'head')


def moth_(s, flap, seed=0):
    """A moth lying in x-z, looking up; flap: degrees the wings are folded forward. p0 keeps the wing's own coordinates (y: 0 fore, 1 hind, 2 body)."""
    W = []
    for q in (1, -1):
        for j, o in enumerate((FWD, HND)):
            g = extrude([(x, z) for x, z in spline(np.array([(x, 0, z) for x, z in o + o[:1]], float), 4)[:-1][:, [0, 2]]], .022, 0, 1, sharp=180)
            v = np.asarray(g.v); g.p0 = np.column_stack([v[:, 0], np.full(len(v), float(j)), v[:, 2]])
            c, n_ = math.cos(math.radians(flap)), math.sin(math.radians(flap))
            g.v = np.column_stack([q * v[:, 0] * c, -v[:, 0] * n_ + v[:, 1] + .02 * j, v[:, 2]])
            if q < 0: g.f = [f[::-1] for f in g.f]
            W.append(g)
    b = tube([(0, 0, .20), (0, -.02, .08), (0, -.01, -.12), (0, 0, -.40)], [.03, .06, .055, .004], 8, 3, sharp=180); b.p0 = np.column_stack([np.asarray(b.v)[:, 0], np.full(len(b.v), 2.), np.asarray(b.v)[:, 2]]); W.append(b)
    for q in (1, -1):
        b = tube([(q * .02, -.01, .18), (q * .08, -.03, .34), (q * .22, -.03, .44)], [.012, .016, .004], 6, 3, sharp=180); b.p0 = np.column_stack([np.asarray(b.v)[:, 0], np.full(len(b.v), 3.), np.asarray(b.v)[:, 2]]); W.append(b)
    p = np.vstack([w.p0 for w in W]); g = many(W); g.p0 = p; g.v = np.asarray(g.v) * s
    return g


def dust(pale):
    """The painter of a moth: ivory wings with an ink rim and one eye of teal, or the dark ones, still half dress."""
    A0, A1, A2, RIM = (BONE1, BONE2, BONE3, INK1) if pale else (INK0, INK1, INK2, BONE2)

    def fn(t):
        x, z = np.abs(t.x), t.z; r = np.hypot(x, z)
        t.paint(t.ramp(r, [(0, A0), (.35, A1), (.9, A2)])).shade(.35, t.stripes(np.arctan2(z, x), .16, .22) * (r > .12), PLUM if pale else VIOLET)
        fore, hind = t.y < .5, (t.y > .5) * (t.y < 1.5); pad = Pad(t, x, z)
        for o, w in ((FWD, fore), (HND, hind)): t.paint(RIM, (1 - pad.fill(o, 4, grow=-.045)) * w)
        for (cx, cz, R), w in (((.56, .36, .105), fore), ((.34, -.24, .085), hind)):
            d = np.hypot(x - cx, z - cz); t.paint(INK0, t.soft(R - d) * w).paint(TEAL2, t.soft(R * .62 - d) * w).paint(TEAL3, t.soft(R * .25 - d) * w)
        t.paint(INK1 if pale else BONE1, (t.y > 1.5) * 1.)
    return fn


hat = moth_(1.55 * U * 1.35, -14); hat.rot(-68, 0, 0).rot(0, 6, 0).move(*(m.HC + A(0, .10, .46) * U)); m.add(dens(hat.paint('#ffffff').use('bone').brush(dust(True)), 1.6), 'head')

# ---------------------------------------------------------------- the storm: from the torn hem behind her, up and round over her raised hand
C = spline([(.75, -.10, .35), (1.30, .05, .55), (1.75, .10, 1.15), (1.75, .05, 1.95), (1.30, -.05, 2.70), (.55, -.10, 3.20), (-.25, -.20, 3.30), (-.95, -.45, 3.02), (-1.35, -.70, 2.62)], 16)
s_ = np.linspace(0, 1, len(C))
PALE, DARK, LIT = [], [], []
for i in range(98):
    k = min(.999, rng.beta(1.0, 1.35)); j = k * (len(C) - 1); c = C[int(j)]; d = unit(C[min(int(j) + 2, len(C) - 1)] - C[max(int(j) - 2, 0)])
    wd = np.interp(k, [0, .2, .6, 1], [.40, .36, .24, .05]); off = rng.normal(0, 1, 3) * wd * A(.55, .55, .55)
    s = np.interp(k, [0, .4, 1], [.42, .37, .24]) * math.exp(rng.normal(0, .28))
    g = moth_(s, rng.uniform(5, 62)); up = math.degrees(math.atan2(d[0], d[2])) + rng.normal(0, 24)
    g.rot(rng.uniform(-30, 12), 0, rng.uniform(-35, 35)).rot(0, up, 0).move(*(c + off))
    (LIT if i % 8 == 3 else DARK if rng.uniform() < np.interp(k, [0, .25, .6], [.75, .40, .12]) else PALE).append(g)
for i in range(30):                                                        # and on the hem itself, still half cloth
    q = rng.uniform(.10, 1.); b = rng.uniform(-1.2, 1.9); ki = int(np.interp(q, [0, 1], [18, 29])); v = rows[ki][int((b + pi) / (2 * pi) * nu) % nu]
    if rng.uniform() > smoothstep(math.sin(b), -.5, .5): continue
    g = moth_(rng.uniform(.18, .30), rng.uniform(5, 40)); g.rot(-10, 0, math.degrees(b) * .8).rot(0, rng.uniform(20, 90), 0).move(*(v + A(sin(b), -cos(b), 0) * .05)); (DARK if rng.uniform() < .6 else PALE).append(g)
for L, pale in ((PALE, True), (DARK, False)):
    for i in range(0, len(L), 12):
        p = np.vstack([g.p0 for g in L[i:i + 12]]); g = many(L[i:i + 12]); g.p0 = p; m.add(dens(g.paint('#ffffff').use('bone' if pale else 'cloth').brush(dust(pale)), 1.0), 'root')


for i in range(0, len(LIT), 12):                                           # a few of them are already nothing but light
    p = np.vstack([g.p0 for g in LIT[i:i + 12]]); g = many(LIT[i:i + 12]); g.p0 = p
    m.add(dens(g.paint('#ffffff').use('glow:' + TEAL).brush(lambda t: (t.paint(t.ramp(np.hypot(t.x, t.z), [(0, TEAL3), (.35, TEAL2), (.8, TEAL)])), t.paint(TEAL1, t.stripes(np.arctan2(t.z, np.abs(t.x)), .20, .16) * (t.y < 1.5)))), 1.), 'root')


# ---------------------------------------------------------------- she conducts: one arm thrown up into the storm, one drawn down and back
def pose():
    p = {'hips': dict(rot=(-2, 7, -8), loc=(-.02, 0, 0)), 'spine': (-5, 7, -6), 'chest': (-7, 8, -8), 'neck': (3, -6, 6), 'head': (6, -10, 10), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')): m.place(p, 'leg.' + k, (q * .10, .02, an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, 1, A(.80, -.30, 2.36), unit(A(-.5, -.5, .7)), unit(A(.3, -.8, .3)), (1, .3, -.5))
    m.hold(p, -1, A(-.74, -.34, 1.42), unit(A(.3, -.9, .2)), unit(A(.1, -.2, -1)), (-.9, .5, -.2))
    return p


m.stance(pose())
m.play('idle', 6, {0: pose(), 6: pose()}, loop=True)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-10, pitch=2, zoom=1.0, size=1500), ao_tint='#3a2f63', ao=.45, soft=0)
