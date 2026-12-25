"""Mothilde, Moth of the Lost Chapel. A great moth: her wings are church windows, dark glass between ribs of ivory with a flame in every lancet, and the front edge of
each forewing runs out into a scythe."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Token('mothilde', 'Mothilde, Moth of the Lost Chapel', deck='Undead', role='small', attribute='WIND', type='Zombie', level=3, atk=1200, defense=1600, accent=TEAL,
          range='melee', reach=4.0, lore='One night the windows of the chapel flew away, and they took the scythes along.')
m.budget = 45000
K_ = .66                                                                   # everything below is drawn 5 m high and made smaller when it is added
FLY = A(0, 0, .56)                                                         # so far above the drawing she hovers
PT = lambda *p: (A(*p) + FLY) * K_
B1, B2, B3, B4 = (0, -.02, 1.60), (0, .02, 1.25), (0, -.10, .86), (0, -.34, .52)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', PT(*B1), PT(0, 0, 1.98), 'root')
m.bone('head', PT(0, -.06, 2.10), PT(0, -.17, 2.36), 'body')
m.bone('tail1', PT(*B1), PT(*B2), 'body'); m.bone('tail2', PT(*B2), PT(*B3), 'tail1'); m.bone('tail3', PT(*B3), PT(0, -.62, .34), 'tail2')
FO, HO = A(.13, .02, 1.92), A(.12, .10, 1.72)                               # the shoulders of the two wings
m.bone('fore1.L', PT(*FO), PT(.75, .15, 2.95), 'body'); m.bone('fore2.L', PT(.75, .15, 2.95), PT(1.35, .25, 3.95), 'fore1.L')
m.bone('hind1.L', PT(*HO), PT(.62, .20, 1.05), 'body'); m.bone('hind2.L', PT(.62, .20, 1.05), PT(.95, .26, .30), 'hind1.L')
m.bone('horn1.L', PT(.06, -.21, 2.34), PT(.30, -.27, 2.84), 'head'); m.bone('horn2.L', PT(.30, -.27, 2.84), PT(.92, -.2, 2.92), 'horn1.L')
LEGS = (((.10, -.10, 1.78), (.42, -.42, 1.92), (.52, -.66, 1.42), (.40, -.80, 1.02)), ((.10, -.05, 1.62), (.36, -.30, 1.52), (.42, -.42, 1.00), (.28, -.50, .62)))
for i, q in enumerate(LEGS): m.bone(f'leg{i}a.L', PT(*q[0]), PT(*q[1]), 'body'); m.bone(f'leg{i}b.L', PT(*q[1]), PT(*q[3]), f'leg{i}a.L')
m.mirror_bones()
m.soft += [dict(bones=['tail1', 'tail2', 'tail3'], w=.42, gain=.7, amp=2.5, most=26), *[dict(bones=[f'horn1.{q}', f'horn2.{q}'], w=.5, gain=.6, amp=1.5, most=22) for q in 'LR'], *[dict(bones=[f'leg{i}a.{q}', f'leg{i}b.{q}'], w=.6, gain=.5, amp=1, most=18) for q in 'LR' for i in (0, 1)]]


def put(g, mat, fn, d=1.2, bone='body', bones=None, wing=None):
    """wing: (which, side, shoulder, reach): the outer half bends a little later than the inner one."""
    g = g.paint('#ffffff').use(mat); v = np.asarray(g.v, float); g.p0 = np.array(g._p0(), float); g.v = (v + FLY) * K_
    if wing:
        n, q, o, R = wing; w = smoothstep(np.linalg.norm(v - o * [q, 1, 1], axis=1) / R, .42, .85); k = '_L' if q > 0 else '_R'
        weigh(g, **{n + '1' + k: 1 - w, n + '2' + k: w}); bone = None

    def big(t):
        t.wx, t.wy, t.wz = t.wx / K_, t.wy / K_, t.wz / K_ - FLY[2]
        fn(t)
    g = dens(g.brush(big), d)
    m.add(g, None if wing or bones else bone, bones, 5) if not wing else m.parts.append(_own(g))


def _own(g):
    g.fx = False
    return g


# ---------------------------------------------------------------- the wings: panes set between ribs of stone, each pane a lancet
def wing(name, q, o, a0, a1, reach, n, back, deep=.20):
    """q: side; o: shoulder; from angle a0 to a1 (degrees, 0 = outwards, 90 = up); reach(k 0..1): how far; n lancets."""
    o = A(*o); W_ = (name, q, A(abs(o[0]), o[1], o[2]), float(reach(np.array(.6)))) 

    def at(k, r, off=0.):
        """k 0..1 across the wing, r 0..1 outwards"""
        k, r = np.asarray(k, float), np.asarray(r, float)
        c = k * n; u = np.abs(2 * (c - np.floor(np.clip(c, 0, n - 1e-6))) - 1)
        R = reach(k) * (1 - deep * (.75 * u + .25 * u ** 3.0)) * r
        a = np.radians(a0 + (a1 - a0) * k) + .16 * r ** 2 * (a1 > 0)
        x, z = R * np.cos(a), R * np.sin(a)
        return np.stack([o[0] + q * x, o[1] + off + back * x - .10 * np.sin(np.clip(r, 0, 1) * pi) * 1., o[2] + z], -1)
    nu, nr = n * 12 + 1, 13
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
    put(g, 'glow:' + TEAL, glass, 1.2, wing=W_)
    P = lambda k, r, off=0.: at(np.array([k]), np.array([r]), off)[0]
    ribs, tips = [], []
    for i in range(1, n):
        ribs.append(tube([P(i / n, x) for x in np.linspace(.03, 1, 9)], [.034, .032, .030, .028, .026, .025, .024, .023, .022], 7, 1, sharp=180))
    ks = np.linspace(0, 1, n * 14 + 1)
    ribs.append(tube([P(k, 1.0) for k in ks], .026, 7, 1, sharp=180))
    ribs.append(tube([P(0, x) for x in np.linspace(.03, 1, 9)], .028, 7, 1, sharp=180))
    ribs.append(tube([P(k, .47) + A(0, -.012, 0) for k in np.linspace(0, 1, n * 6 + 1)], .015, 5, 1, sharp=180))
    for i in range(n):                                                     # every arch runs out into a blade
        k = (i + .5) / n; b = P(k, .96); d = unit(P(k, 1) - P(k, .8)); L = .10 + .10 * reach(np.array(k))
        tips.append(blade_([b - d * .05, b + d * L * .5 + UP * .01, b + d * L + A(0, 0, .04 * (a1 > 0))], A(0, -1, 0), .058, .024, 8, lambda s: np.interp(s, [0, .3, 1], [1, .8, .01])))
    g = fuse(ribs + tips, .014, 3, 3000 if n > 4 else 2500)                # the tracery is one piece of ivory
    put(g, 'bone', lambda t: (t.paint(t.ramp(np.sqrt((t.wx - o[0]) ** 2 + (t.wz - o[2]) ** 2), [(.1, BONE1), (.9, BONE2), (1.9, BONE3)])), t.shade(.5, t.hollow, PLUM)), 1.1, wing=W_)
    return P, W_


for q in (1, -1):
    F, WF = wing('fore', q, (q * .13, .02, 1.92), 2, 64, lambda k: np.interp(k, [0, .25, .6, .85, 1], [1.45, 1.72, 2.05, 2.35, 2.45]), 5, .27)
    wing('hind', q, (q * .12, .10, 1.72), -84, -8, lambda k: np.interp(k, [0, .16, .45, 1], [2.05, 1.95, 1.40, 1.22]), 4, .30)
    # the scythe: the front edge of the wing goes on beyond it
    P = [F(1, x, -.02) for x in (.02, .3, .6, .85, 1.0)]; d = P[-1] - P[-2]
    P += [P[-1] + d * .9 + A(q * .16, -.03, -.02), P[-1] + d * 1.3 + A(q * .52, -.08, -.20), P[-1] + d * 1.25 + A(q * .92, -.12, -.52)]
    b = blade_(P, A(0, -1, 0), .19, .035, 10, lambda s: np.interp(s, [0, .25, .55, .72, .88, 1], [.30, .42, .62, 1.0, .55, .01]))

    def steel(t, L=None):
        L = t.z.max(); k = t.z / L; W = np.interp(k, [0, .25, .55, .72, .88, 1], [.30, .42, .62, 1.0, .55, .01]) * .19
        t.paint(t.ramp(k, [(0, INK0), (.5, INK1), (1, INK2)])).light(.25, np.exp(-((np.abs(t.x) / np.maximum(W, 1e-3) - .3) / .2) ** 2), INK4)
        t.paint(BONE3, t.soft(.030 - (W - np.abs(t.x))) * (k > .45)).paint(BONE2, t.soft(.010 - (W - np.abs(t.x)))).paint(TEAL2, t.soft(.007 - np.abs(t.x)) * (k > .1) * (k < .8))
    put(b, 'metal', steel, 1.3, wing=WF)

# ---------------------------------------------------------------- the body: a dark spindle in furs, ribs of ivory round it like the vault of a nave, a long sting
S = spline([(0, -.02, 2.10), (0, -.03, 1.86), (0, .00, 1.60), (0, .02, 1.25), (0, -.10, .86), (0, -.34, .52), (0, -.62, .34)], 6)
s = np.linspace(0, 1, len(S))
R = np.interp(s, [0, .10, .22, .34, .42, .60, .78, .90, 1], [.10, .19, .22, .15, .19, .17, .10, .045, .002]) * (1 + .05 * np.abs(np.cos(s * 34)) * (s > .38))
put(tube(S, list(R), 26, 1, sharp=180), 'cloth', lambda t: (t.paint(t.ramp(t.wz, [(.3, INK0), (1.2, INK1), (2.1, INK2)])), t.paint(BONE2, (t.stripes(t.wz, .115, .20)) * (t.wz < 1.36) * (t.wz > .56)), t.paint(BONE3, t.soft(.52 - t.wz)), t.shade(.5, t.hollow, VIOLET)), 1.4, bones=['body', 'tail1', 'tail2', 'tail3'])
tf = []
for z, n, L, w, dn, r in ((2.03, 11, .46, .21, .62, .09), (2.09, 9, .36, .19, .05, .09), (2.12, 7, .27, .17, -.75, .13), (1.52, 9, .34, .18, 1.3, .11)):   # collar and belt of long fur
    for i in range(n):
        a = 2 * pi * (i + .5 * (n == 9)) / n; d = A(sin(a), -cos(a), 0)
        tf.append(petal(A(0, 0, z) + d * r, unit(d - UP * dn), unit(UP + d * .4), L * (1 + .12 * math.sin(i * 5)), w, 14, bud(6, .8, .7, .40), .035, -.3, 6, -16))
g = many(tf); g.p0 = np.vstack([x.p0 for x in tf])
put(g, 'hair', lambda t: (t.paint(t.ramp(t.z, [(0, INK3), (.12, BONE1), (.26, BONE3)])), t.shade(.35, t.stripes(t.x, .024, .25), PLUM), t.shade(.5, t.hollow, VIOLET)))
HC = A(0, -.17, 2.21)                                                      # a small dark head, two great calm lights
put(ball(.155, 30, 20).scale(.95, 1.0, 1.02).move(*HC), 'cloth', lambda t: (t.paint(t.ramp(t.wz, [(2.05, INK0), (2.4, INK2)])), t.shade(.4, t.stripes(t.wx, .03, .25), VIOLET)), 1.4, 'head')
for q in (1, -1):
    n_ = unit(A(q * .72, -.72, .10)); c = HC + n_ * .122 + UP * .015
    e = ball(.075, 26, 16).scale(1.0, .6, .50); e.v = np.asarray(e.v) @ np.array(Matrix.Rotation(q * math.radians(-22), 3, 'Y').transposed()) @ np.array(Matrix.Rotation(q * math.radians(45), 3, 'Z').transposed()) ; e.move(*c)
    put(e, 'glow:' + TEAL2, lambda t, c=c: t.paint(t.ramp(np.hypot(t.wx - c[0], t.wz - c[2]), [(0, TEAL3), (.05, TEAL2), (.10, TEAL)])), 1.5, 'head')
    o = HC + A(q * .06, -.04, .13)
    P = spline([o, o + A(q * .10, -.08, .26), o + A(q * .30, -.10, .52), o + A(q * .62, -.06, .66), o + A(q * .92, .0, .60)], 5)
    k = np.linspace(0, 1, len(P))
    put(sweep(P, A(-q * .3, -1, .3), np.interp(k, [0, .10, .5, .85, 1], [.014, .05, .115, .07, .004]), .014, .10, 10), 'cloth', lambda t: (t.paint(t.ramp(t.z / t.z.max(), [(0, BONE1), (1, BONE3)])), t.shade(.75, t.stripes(t.z - np.abs(t.x) * .9, .036, .42), INK2), t.paint(INK1, t.soft(.007 - np.abs(t.x)))), 1.3, bones=[f'horn1.{"L" if q > 0 else "R"}', f'horn2.{"L" if q > 0 else "R"}'])
    for i, L_ in enumerate(LEGS):
        put(tube([A(*p) * [q, 1, 1] for p in L_], [.034, .030, .024, .002], 7, 3, sharp=180), 'metal', lambda t: (t.paint(INK1), t.paint(BONE2, t.stripes(t.wz, .16, .16))), .9, bones=[f'leg{i}{j}.{"L" if q > 0 else "R"}' for j in 'ab'])

# ---------------------------------------------------------------- light: the grave, the window, two cuts, and five single moths that come up before her
HIT = A(0, -4.0, 1.25)
effects(m, hit=tuple(HIT), ward=(0, -1.35, 0), W=1.15, H=2.3, big=.95, ribs=0, clods=4, pit=(1.5, .9), wisps=1)
for i, q in enumerate((1, -1)):                                            # the path of a scythe: one clean sickle of light
    n = fx_bone(m, f'fx_cut{i}', HIT); a = np.radians(np.linspace(-62, 74, 26)); w = np.sin(np.linspace(0, pi, 26)) ** .8
    P = lambda r: np.column_stack([q * r * np.cos(a) - q * .55, -.25 * np.cos(a), r * np.sin(a)]) + HIT
    m.add(sheet([P(1.42 - .34 * w), P(1.42 - .12 * w), P(1.42 + .0 * w), P(1.42 + .05 * w)], [TEAL1, TEAL2, TEAL3, TEAL2], [0., .75, 1., 0.], False), n)
MO = []
for i in range(5):
    n = fx_bone(m, f'fx_moth{i}', (0, 0, 0)); MO.append(n); s_ = .34
    for q in (1, -1):
        k = np.array([(q * .02, .10), (q * .30, .42), (q * .60, .46), (q * .52, .18), (q * .30, -.02), (q * .36, -.22), (q * .20, -.42), (q * .03, -.18)]); c = np.array([q * .20, .06])
        m.add(sheet([np.column_stack([(c + (k - c) * f)[:, 0], -np.abs((c + (k - c) * f)[:, 0]) * .5, (c + (k - c) * f)[:, 1]]) * s_ for f in (.05, .62, 1.)], [BONE3, TEAL3, TEAL2], [1., 1., .95]), n)


# ---------------------------------------------------------------- moves. f, h: degrees the fore and the hind wings are swept forward (below 0: thrown back)
def W(f, h=None, tip=None, up=0.):
    h = f * .7 if h is None else h; tip = f * .30 if tip is None else tip
    return {**both('fore1', 0, up, -f), **both('fore2', 0, 0, -tip), **both('hind1', 0, up * .4, -h), **both('hind2', 0, 0, -h * .3)}


def B(z=0., y=0., rot=(0, 0, 0), x=0.):
    return {'body': dict(loc=(x, y, z), rot=rot)}


def key(*ds): return {k: v for d in ds for k, v in d.items()}


m.stance({'body': (0, 12, 0)})                                             # she banks a little, always
L = 90
m.move('idle', L, {0: key(W(0), B()), 12: key(W(17), B(.05)), 28: key(W(-9), B(-.03)), 45: key(W(0), B(0.)), 57: key(W(17), B(.05)), 73: key(W(-9), B(-.03)), L: key(W(0), B()), 34: {'head': (0, 0, 0)}, 40: {'head': (4, 0, 22)}, 60: {'head': (4, 0, 22)}, 66: {'head': (0, 0, 0)}}, loop=True)

H, L = 36, 78                                                              # wings thrown wide, a plunge, and both scythes close like shears
K = {0: key(W(0), B()), 8: key(W(20), B(-.14, .10, (4, 0, 0))), 18: key(W(-42, -30, -8), B(.52, .42, (-16, -10, 0))), 25: key(W(-46, -34, -12), B(.58, .30, (-14, -12, 0))), 31: key(W(-20, -20, -18), B(.32, -1.45, (16, -12, 0))),
     H: key(W(56, 26, 34), B(.02, -2.40, (24, -12, 0))), 39: key(W(82, 34, 40), B(-.02, -2.55, (22, -12, 0))), 46: key(W(78, 30, 34), B(.02, -2.45, (16, -10, 0))), 56: key(W(-14), B(.40, -1.30, (-8, 0, 0))), 64: key(W(22), B(.14, -.25, (-4, 0, 0))), 71: key(W(-6), B(-.03)), L: key(W(0), B()),
     30: {'head': (-14, 0, 0)}, 44: {'head': (-10, 0, 0)}, 58: {'head': (0, 0, 0)}}
for i, (n, t) in enumerate((('fx_cut0', H - 3), ('fx_cut1', H - 1))):
    show(m, K, n, (t, (.5, .5, .5), (0, .3, 0), (0, 0, 0)), (t + 4, 1.05, (0, 0, 0), (0, 0, 0)), (t + 9, 1.18, (0, -.15, 0), (0, 0, 0)), (t + 14, (1.25, .05, .05), (0, -.2, 0), (0, 0, 0)))
ring_(m, K, H, (0, HIT[1], 0), 1.15, 16)
whisper(m, K, H + 2, (0, HIT[1], .3), .8, 22)
m.move('attack', L, K, hit=H)

G0, G1, L = 13, 45, 63                                                     # the wings close before her like the two halves of a church door
SH = lambda z=0., y=0., d=0.: key(W(74 + d, 60 + d, 20), B(z - .10, y, (6, -12, 0)), {'head': (16, 0, 0)})
K = {0: key(W(0), B()), 6: key(W(-14), B(.06)), G0: SH(), 27: SH(.03), 30: SH(0, .16, 5), 37: SH(.02), G1: SH(), 54: key(W(-10), B(.04), {'head': (0, 0, 0)}), L: key(W(0), B())}
window_(m, K, G0, G1, 28)
m.move('defend', L, K, guard=(G0, G1))

S = 72                                                                     # five moths come out of the grave first; then she, with folded wings, and opens them
K = {0: key(W(80, 64, 24), B(-4.2)), 18: key(W(80, 64, 24), B(-4.2)), 38: key(W(78, 62, 24), B(.30, 0, (-8, 0, 0))), 46: key(W(-34, -26, -10), B(.10, 0, (4, 0, 0))), 55: key(W(16), B(-.05)), 63: key(W(-6), B(.02)), S: key(W(0), B())}
open_grave(m, K, 1, 48)
crumbs(m, K, 19, (0, 0, .05), 1.0, .6)
for i, n in enumerate(MO):
    a, t0 = 2 * pi * i / 5 + .5, 6 + 2 * i; ks = [(t0, .05, (0, 0, -.1), (0, 0, 0))]
    for j in range(1, 14):
        k = j / 13; f = t0 + 3 * j; r = .35 + 1.35 * k; b = a + 2.3 * k
        ks.append((f, (.35 + .75 * abs(math.cos(j * 1.25 + i)), 1., 1.) if j < 13 else .02, (r * sin(b), -r * cos(b) * .7 - .2, .25 + 2.9 * k ** .8 + .12 * math.sin(j * 1.1 + i)), (0, 18 * math.sin(j * .9 + i), math.degrees(b) * .25)))
    show(m, K, n, *ks)
m.move('summon', S, K)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-24, pitch=2, zoom=1.14), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=0)
