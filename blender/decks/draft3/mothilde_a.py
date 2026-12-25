"""Draft A for mothilde: a giant moth whose wings are church windows; their stone tracery ends in scythe blades. A still picture only.
/opt/blender-venv/bin/python blender/decks/draft3/mothilde_a.py --out=build/draft3/a [--texture=1024]"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '../..'), os.path.join(HERE, '..')]
from undead import *

m = Token('mothilde', 'Mothilde', deck='Undead', role='small', attribute='WIND', type='Spellcaster', level=3, atk=1200, defense=1600, accent=TEAL, range='ranged', lore='Draft.')
m.budget = 400000
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('body', (0, 0, 1.6), (0, 0, 2.0), 'root')
PITCH = Matrix.Rotation(math.radians(12), 3, 'Y')


def put(g, mat, fn, d=1.2):
    m.add(dens(g.paint('#ffffff').use(mat).brush(fn), d), 'body')


# ---------------------------------------------------------------- the wings: panes set between ribs of stone, each pane a lancet
def wing(q, o, a0, a1, reach, n, back, deep=.20):
    """q: side; o: shoulder; from angle a0 to a1 (degrees, 0 = outwards, 90 = up); reach(k 0..1): how far; n lancets."""
    o = A(*o)

    def at(k, r, off=0.):
        """k 0..1 across the wing, r 0..1 outwards"""
        k, r = np.asarray(k, float), np.asarray(r, float)
        c = k * n; u = np.abs(2 * (c - np.floor(np.clip(c, 0, n - 1e-6))) - 1)
        R = reach(k) * (1 - deep * (.75 * u + .25 * u ** 3.0)) * r
        a = np.radians(a0 + (a1 - a0) * k) + .16 * r ** 2 * (a1 > 0)
        x, z = R * np.cos(a), R * np.sin(a)
        return np.stack([o[0] + q * x, o[1] + off + back * x - .10 * np.sin(np.clip(r, 0, 1) * pi) * 1., o[2] + z], -1)
    nu, nr = n * 14 + 1, 22
    K, r = np.linspace(0, 1, nu), np.linspace(.04, 1, nr)
    A_, B_ = np.vstack([at(K, np.full(nu, x), -.012) for x in r]), np.vstack([at(K, np.full(nu, x), .012) for x in r])
    f = [(i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j) for i in range(nr - 1) for j in range(nu - 1)]
    N = nu * nr
    g = Geo(np.vstack([A_, B_]), f + [tuple(x + N for x in t[::-1]) for t in f], sharp=180)
    p = np.concatenate([np.column_stack([K, 0 * K, np.full(nu, x)]) for x in r]); g.p0 = np.vstack([p, p + [0, 1, 0]])
    if g.normals()[N // 2][1] > 0:
        g.f = [t[::-1] for t in g.f]

    def glass(t):
        k, r_ = t.x, t.z
        c = k * n; i = np.clip(np.floor(c), 0, n - 1); s = c - i; R = reach(k)
        w = R * r_ * math.radians(abs(a1 - a0)) / n                         # width of the pane here, metres
        x = (s - .5) * w
        t.paint(t.ramp(r_, [(0, TEAL3), (.09, TEAL2), (.20, TEAL1), (.36, TEAL0), (.56, INK1), (1, INK0)]))
        t.paint(INK0, (.15 + .22 * np.sin(i * 2.4 + 1) + .14 * np.sin(np.floor(r_ * 9) * 5.1 + i * 3 + (x > 0) * 2)).clip(0, 1) * (r_ > .2))
        lead = np.maximum(t.soft(.010 - np.abs(x)) * (r_ < .62) * (r_ > .16), t.soft(.009 - np.abs((r_ * 9 - np.round(r_ * 9)) / 9 * R)) * (r_ > .15) * (r_ < .62))
        z = .42 * R; pad = Pad(t, x / z * .5, (r_ - .74) * R / z * .5)                # in the head of every lancet burns the flame of the house
        t.paint(TEAL1, .85 * np.exp(-(x / (.17 * z)) ** 2 - ((r_ - .74) * R / (.40 * z)) ** 2) * (r_ > .5))
        t.paint(TEAL2, pad.fill([(a * .5, b * .5) for a, b in FLAME], 4)).paint(TEAL3, pad.fill([(a * .27, b * .3 - .02) for a, b in FLAME], 4))
        t.paint(INK0, lead).paint(INK0, t.soft(.030 - (w / 2 - np.abs(x))))
    put(g, 'glow:' + TEAL, glass, 1.2)
    P = lambda k, r, off=0.: at(np.array([k]), np.array([r]), off)[0]
    ribs, tips = [], []
    for i in range(1, n):
        ribs.append(tube([P(i / n, x) for x in np.linspace(.03, 1, 9)], [.034, .032, .030, .028, .026, .025, .024, .023, .022], 8, 2, sharp=180))
    ks = np.linspace(0, 1, n * 14 + 1)
    ribs.append(tube([P(k, 1.0) for k in ks], .026, 8, 1, sharp=180))
    ribs.append(tube([P(0, x) for x in np.linspace(.03, 1, 9)], .028, 8, 2, sharp=180))
    ribs.append(tube([P(k, .47) + A(0, -.012, 0) for k in np.linspace(0, 1, n * 6 + 1)], .015, 6, 1, sharp=180))
    put(many(ribs), 'bone', lambda t: (t.paint(t.ramp(t.wz, [(.2, BONE1), (1.6, BONE2), (3, BONE3)])), t.shade(.5, t.hollow, PLUM)), 1.1)
    for i in range(n):                                                     # every arch runs out into a blade
        k = (i + .5) / n; b = P(k, .96); d = unit(P(k, 1) - P(k, .8)); L = .10 + .10 * reach(np.array(k))
        tips.append(blade_([b - d * .05, b + d * L * .5 + UP * .01, b + d * L + A(0, 0, .04 * (a1 > 0))], A(0, -1, 0), .058, .024, 8, lambda s: np.interp(s, [0, .3, 1], [1, .8, .01])))
    g = many(tips); g.p0 = np.vstack([x.p0 for x in tips]); put(g, 'bone', lambda t: t.paint(t.ramp(t.z, [(0, BONE1), (.2, BONE3)])), 1.)
    return P


for q in (1, -1):
    F = wing(q, (q * .13, .02, 1.92), 2, 64, lambda k: np.interp(k, [0, .25, .6, .85, 1], [1.45, 1.72, 2.05, 2.35, 2.45]), 5, .27)
    H_ = wing(q, (q * .12, .10, 1.72), -84, -8, lambda k: np.interp(k, [0, .16, .45, 1], [2.05, 1.95, 1.40, 1.22]), 4, .30)
    # the scythe: the front edge of the wing goes on beyond it
    P = [F(1, x, -.02) for x in (.02, .3, .6, .85, 1.0)]; d = P[-1] - P[-2]
    P += [P[-1] + d * .9 + A(q * .16, -.03, -.02), P[-1] + d * 1.3 + A(q * .52, -.08, -.20), P[-1] + d * 1.25 + A(q * .92, -.12, -.52)]
    b = blade_(P, A(0, -1, 0), .19, .035, 10, lambda s: np.interp(s, [0, .25, .55, .72, .88, 1], [.30, .42, .62, 1.0, .55, .01]))

    def steel(t, L=None):
        L = t.z.max(); k = t.z / L; W = np.interp(k, [0, .25, .55, .72, .88, 1], [.30, .42, .62, 1.0, .55, .01]) * .19
        t.paint(t.ramp(k, [(0, INK0), (.5, INK1), (1, INK2)])).light(.25, np.exp(-((np.abs(t.x) / np.maximum(W, 1e-3) - .3) / .2) ** 2), INK4)
        t.paint(BONE3, t.soft(.030 - (W - np.abs(t.x))) * (k > .45)).paint(BONE2, t.soft(.010 - (W - np.abs(t.x)))).paint(TEAL2, t.soft(.007 - np.abs(t.x)) * (k > .1) * (k < .8))
    put(b, 'metal', steel, 1.3)

# ---------------------------------------------------------------- the body: a dark spindle in furs, ribs of ivory round it like the vault of a nave, a long sting
S = spline([(0, -.02, 2.10), (0, -.03, 1.86), (0, .00, 1.60), (0, .02, 1.25), (0, -.10, .86), (0, -.34, .52), (0, -.62, .34)], 6)
s = np.linspace(0, 1, len(S))
R = np.interp(s, [0, .10, .22, .34, .42, .60, .78, .90, 1], [.10, .19, .22, .15, .19, .17, .10, .045, .002]) * (1 + .05 * np.abs(np.cos(s * 34)) * (s > .38))
put(tube(S, list(R), 26, 1, sharp=180), 'cloth', lambda t: (t.paint(t.ramp(t.wz, [(.3, INK0), (1.2, INK1), (2.1, INK2)])), t.paint(BONE2, (t.stripes(t.wz, .115, .20)) * (t.wz < 1.36) * (t.wz > .56)), t.paint(BONE3, t.soft(.52 - t.wz)), t.shade(.5, t.hollow, VIOLET)), 1.4)
tf = []
for z, n, L, w, dn, r in ((2.03, 15, .46, .16, .62, .09), (2.09, 13, .36, .14, .05, .09), (2.12, 11, .27, .12, -.75, .13), (1.52, 13, .34, .13, 1.3, .11)):   # collar and belt of long fur
    for i in range(n):
        a = 2 * pi * (i + .5 * (n == 13)) / n; d = A(sin(a), -cos(a), 0)
        tf.append(petal(A(0, 0, z) + d * r, unit(d - UP * dn), unit(UP + d * .4), L * (1 + .12 * math.sin(i * 5)), w, 14, bud(8, .8, .7, .40), .035, -.3, 8, -16))
g = many(tf); g.p0 = np.vstack([x.p0 for x in tf])
put(g, 'hair', lambda t: (t.paint(t.ramp(t.z, [(0, INK3), (.12, BONE1), (.26, BONE3)])), t.shade(.35, t.stripes(t.x, .024, .25), PLUM), t.shade(.5, t.hollow, VIOLET)))
HC = A(0, -.17, 2.21)                                                      # a small dark head, two great calm lights
put(ball(.155, 30, 20).scale(.95, 1.0, 1.02).move(*HC), 'cloth', lambda t: (t.paint(t.ramp(t.wz, [(2.05, INK0), (2.4, INK2)])), t.shade(.4, t.stripes(t.wx, .03, .25), VIOLET)), 1.4)
for q in (1, -1):
    n_ = unit(A(q * .72, -.72, .10)); c = HC + n_ * .122 + UP * .015
    e = ball(.075, 26, 16).scale(1.0, .6, .50); e.v = np.asarray(e.v) @ np.array(Matrix.Rotation(q * math.radians(-22), 3, 'Y').transposed()) @ np.array(Matrix.Rotation(q * math.radians(45), 3, 'Z').transposed()) ; e.move(*c)
    put(e, 'glow:' + TEAL2, lambda t, c=c: t.paint(t.ramp(np.hypot(t.wx - c[0], t.wz - c[2]), [(0, TEAL3), (.05, TEAL2), (.10, TEAL)])), 1.5)
    o = HC + A(q * .06, -.04, .13)
    P = spline([o, o + A(q * .10, -.08, .26), o + A(q * .30, -.10, .52), o + A(q * .62, -.06, .66), o + A(q * .92, .0, .60)], 5)
    k = np.linspace(0, 1, len(P))
    put(sweep(P, A(-q * .3, -1, .3), np.interp(k, [0, .10, .5, .85, 1], [.014, .05, .115, .07, .004]), .014, .10, 10), 'cloth', lambda t: (t.paint(t.ramp(t.z / t.z.max(), [(0, BONE1), (1, BONE3)])), t.shade(.75, t.stripes(t.z - np.abs(t.x) * .9, .036, .42), INK2), t.paint(INK1, t.soft(.007 - np.abs(t.x)))), 1.3)
    for a, b, c_, d in (((.10, -.10, 1.78), (.42, -.42, 1.92), (.52, -.66, 1.42), (.40, -.80, 1.02)), ((.10, -.05, 1.62), (.36, -.30, 1.52), (.42, -.42, 1.00), (.28, -.50, .62))):
        put(tube([A(*p) * [q, 1, 1] for p in (a, b, c_, d)], [.034, .030, .024, .002], 8, 4, sharp=180), 'metal', lambda t: (t.paint(INK1), t.paint(BONE2, t.stripes(t.wz, .16, .16))), .9)
for p in m.parts:                                                          # the whole creature banks to one side
    c = np.array([0, 0, 1.5]); p.v = (np.asarray(p.v) - c) @ np.array(PITCH.transposed()) + c + [0, 0, .35]
m.stance({})
m.clip('idle', 4, {0: {}, 4: {}}, loop=True)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-24, pitch=2, zoom=1.0, size=1500), ao_tint='#3a2f63', ao=.45, soft=0)
