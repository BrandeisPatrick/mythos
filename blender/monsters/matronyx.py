"""Matronyx, the Door behind the Door - Puppet deck. A tall coffin of a cabinet in the shape of a lady, hung on lines of light. It is shut, plain and round, and light shines out of the keyhole. When it opens there stands a smaller cabinet inside, and in that one a smaller,
and at the end of them all there is only light."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from marionette import *

m = Puppet('matronyx', 'Matronyx, the Door behind the Door', deck='Puppet', attribute='EARTH', type='Machine', level=4, atk=1300, defense=2000, range='melee', reach=3.2, accent='#c86aff',
           lore='Whoever opens her finds her again, a little smaller. Seven people have looked for the last door. The cabinet has since grown heavier by seven.')
LO, HI = 0, 2.9
O = V3(0, .22, 1.40)
Rb = turn3(-12, 3, 6)
at = lambda x, y, z: O + Rb @ V3(x, y, z)
HEX = [(-.34, -.80), (.34, -.80), (.62, .40), (.36, .76), (-.36, .76), (-.62, .40)]
def rounded(poly, n=3):
    """The same outline with all its corners cut round."""
    p = np.array(poly, float)
    for _ in range(n):
        q = np.roll(p, -1, 0)
        p = np.stack([p * .75 + q * .25, p * .25 + q * .75], 1).reshape(-1, 2)
    return p
HEX = [tuple(q) for q in rounded(HEX) * 1.04]
LEV = [dict(k=1., f=-.30, b=.32, op=(124, 104)), dict(k=.64, f=-.245, b=.24, op=(101, 97)), dict(k=.385, f=-.19, b=.15, op=(108, 84))]
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', O, at(0, 0, .5), 'root')
NECK = at(0, .0, .74)
HO = NECK + V3(-.10, -.10, .36)
Rn = frame3((-.10, -.97, -.12), (-.58, .02, .80))
m.bone('head', NECK, HO, 'body')

def inner(poly, x, z):
    """How far inside a convex outline a point lies."""
    d = np.full(len(x), 9.)
    for p, q in zip(poly, poly[1:] + poly[:1]):
        e = np.array(q, float) - np.array(p, float)
        L = np.linalg.norm(e)
        d = np.minimum(d, ((x - p[0]) * -e[1] + (z - p[1]) * e[0]) / L)
    return d

# ---- three cabinets, one in the other
for i, l in enumerate(LEV):
    k, f, b = l['k'], l['f'], l['b']
    P = np.array(HEX) * k
    pts = P
    w = .050 * (k ** .5)
    shr = lambda s_: pts * (1 - s_ / (np.linalg.norm(pts, axis=1)[:, None] + 1e-6) * 1.12)
    rows = [(pts * .0005, b), (shr(.34 * k), b), (shr(.20 * k), b - .02 * k), (shr(.10 * k), b - .06 * k), (shr(.035 * k), b - .13 * k), (pts, b - .22 * k), (pts, f + .02), (shr(.012), f), (shr(w - .008), f), (shr(w), f + .012), (shr(w), b - .06 * k), (pts * .0005, b - .06 * k)]
    n = len(pts)
    v = np.concatenate([np.column_stack([q[:, 0], np.full(n, y), q[:, 1]]) for q, y in rows])
    g = Geo(v, [(a * n + j, (a + 1) * n + j, (a + 1) * n + (j + 1) % n, a * n + (j + 1) % n) for a in range(len(rows) - 1) for j in range(n)], sharp=30)
    def cab(t, k=k, f=f, b=b, i=i, w=w, P=P):
        x, y, z = t.wx, t.wy, t.wz
        d = inner([tuple(q) for q in P], x, z)
        ins = S(d, w * .80, w * .92) * (y < b - .05 * k)
        back = (y > b - .02 * k)
        t.paint(LACQ)
        a = np.arctan2(x, -y)
        t.paint(SHEEN, S(np.cos(a - .9), .72, .96) * .45 * (1 - ins)).paint('#5a2a7a', S(np.cos(a + 1.9), .80, 1) * .5 * (1 - ins))
        fr = S(-t.n[:, 1], .5, .8) * (1 - ins)
        t.paint(GUN, fr).light(.4, fr * S(z, -.8 * k, .9 * k), STEEL)
        t.paint(BRASS, fr * t.soft(.006 - np.abs(d - w * .55)))
        for a_, w_ in ((.115, .009), (.185, .0065)) if i == 0 else ((.10, .006),):        # the two brass lines of the doors run round the back as well
            t.shade(.6, back * t.soft(w_ * 2 - np.abs(d - a_ - .006)), VOID).paint(BRASS, back * t.soft(w_ - np.abs(d - a_)))
        for yy in (f + .07 * k, b - .10 * k):                # iron bands round the box
            g_ = t.soft(.022 * k - np.abs(y - yy)) * (1 - ins) * (1 - S(np.abs(t.n[:, 1]), .5, .8))
            t.paint(GUN, g_).light(.35, g_ * S(t.n[:, 2], -.2, .8), STEEL).raise_(.008, g_)
        t.paint('#0a0410', ins)
        t.paint('#8a22d0', ins * S(y, f, b) * [.22, .45, .9][i])
        if i == 0:
            crack(t, [(-.50, .52), (-.44, .60), (-.47, .66)], .004)
        dusk(t, -1.2, .9, .8, .15)
    m.add(place(g.use('bone'), Rb, O, cab), 'body')
# ---- the key she is wound up with sticks in her back: her own side of the table looks at that
kr = turn3(0, 28, 0)
kb_ = LEV[0]['b']
key = [tube([(0, kb_ - .03, 0), (0, kb_ + .20, 0)], .042, 12, 2), lathe([(0, -.02), (.125, -.02), (.135, 0), (.11, .028), (.06, .04), (0, .04)], 28, 2, sharp=50).rot(-90, 0, 0).move(0, kb_ - .005, 0)]
key += [ring(.125, .044, 28, 10).move(q_ * .135, kb_ + .30, 0) for q_ in (1, -1)]
for g_ in key:
    m.add(place(g_.use('metal'), Rb @ kr, O + Rb @ V3(0, 0, .06), lambda t: (t.paint(BRASS), t.shade(.45, t.hollow, VOID))), 'body')
k = LEV[2]['k']
pl = plate([(x * k * .86, z * k * .90) for x, z in HEX], .02, .012, 4)
d_ = np.hypot(pl.v[:, 0] / .20, pl.v[:, 2] / .28)
pl.paint('#9a30e0').tint('#f6dcff', 1 - S(d_, .15, 1.0))
m.add(place(pl.move(0, LEV[2]['b'] - .08, 0).use(VIO), Rb, O), 'body')

# ---- the doors: two plain round halves, shut as she stands; every one can open
DOOR = {}
for i, l in enumerate(LEV):
    k, f = l['k'], l['f']
    full = [(x * k, z * k) for x, z in HEX]
    for q, sg in (('.L', 1), ('.R', -1)):
        name = f'door{i}{q}'
        H = V3(sg * .62 * k, f - .022, .0)
        zz = [z for _, z in full]
        half = [(.003, min(zz))] + sorted([p for p in full if p[0] > .01], key=lambda p: math.atan2(p[1], p[0])) + [(.003, max(zz))]
        m.bone(name, at(*H), at(*(H + (0, 0, .4 * k))), 'body')
        th = .040 * max(k, .5)
        o, c = np.array(half), np.array((.27 * k, 0))
        bulge = lambda p: (.17 * k * np.sqrt(np.maximum(1 - (1 - np.clip(inner(full, p[:, 0], p[:, 1]) / (.46 * k), 0, 1)) ** 2, 0)) if i == 0 else 0 * p[:, 0])
        rows = []
        for s_, side, e in [(.0005, -1, 0), (.18, -1, 0), (.36, -1, 0), (.54, -1, 0), (.70, -1, 0), (.83, -1, 0), (.92, -1, 0), (.975, -1, 0), (1, -1, .010), (1, 1, .010), (.95, 1, 0), (.70, 1, 0), (.36, 1, 0), (.0005, 1, 0)]:
            p = c + (o - c) * s_
            rows.append(np.column_stack([sg * p[:, 0], f - .022 + side * (th / 2 - e * np.where(p[:, 0] < .01, .1, 1)) - bulge(p), p[:, 1]]))
        n = len(o)
        g = Geo(np.concatenate(rows), [(a * n + j, a * n + (j + 1) % n, (a + 1) * n + (j + 1) % n, (a + 1) * n + j) for a in range(len(rows) - 1) for j in range(n)], sharp=50)
        if sum(np.dot(g.v[w_[0]] - g.v.mean(0), np.cross(g.v[w_[1]] - g.v[w_[0]], g.v[w_[2]] - g.v[w_[0]])) for w_ in g.f) < 0:
            g.f = [w_[::-1] for w_ in g.f]
        def leaf_(t, full=full, k=k, sg=sg, i=i):
            x, z = t.wx * sg, t.wz
            d = inner(full, x, z)
            out = S(-t.n[:, 1], .0, .3)
            w = .052 * k ** .6
            e = t.soft(w - d)
            t.paint(LACQ).paint('#2c1440', out * S(d, .02 * k, .40 * k))      # plain lacquer, violet in the middle
            t.paint(SHEEN, out * S(1 - np.hypot((t.wx + .30 * k) / (.10 * k), (z - .30 * k) / (.30 * k)), 0, .6) * .75)
            t.paint(GUN, e).light(.35, e * S(z, -.6 * k, .8 * k), STEEL).shade(.9, t.soft(.004 - np.abs(d - w - .002)), VOID)
            t.paint(BRASS, out * t.soft(.009 * k ** .5 - np.abs(d - w * 1.5)))
            if i == 0:                                       # door behind door behind door: her own outline twice more, thinner each time, laid into the lacquer
                for q_, w_ in ((.135, .0075), (.225, .0055)):
                    t.shade(.6, out * t.soft(.016 - np.abs(d - q_ - .006)), VOID).paint(BRASS, out * t.soft(w_ - np.abs(d - q_)))
            t.paint('#7a28b0', (1 - out) * (1 - e) * .45)
            if i == 0:                                       # the seam and the keyhole, with the light behind them
                t.paint('#c044ff', out * t.soft(.007 - x) * S(.62 - np.abs(z), 0, .2))
                for q_, w_ in ((VOID, .030), (BRASS, .020)):
                    t.paint(q_, out * t.soft(np.maximum(.105 + w_ - np.hypot(x, z - .08), np.minimum(.040 + w_ + .16 * np.clip(.06 - z, 0, .3) - x, np.minimum(.08 - z, z + .22 + w_)))))
            dusk(t, -1.1, .9, .85, .2)
        m.add(place(g.use('bone'), Rb, O, leaf_), name)
        if i == 0:                                           # half the keyhole on each door, all light
            a_ = np.linspace(math.radians(-62), math.pi / 2, 14)
            hole = extrude([(sg * .001, -.22), (sg * .085, -.22)] + [(sg * .105 * math.cos(b_), .08 + .105 * math.sin(b_)) for b_ in a_] + [(sg * .001, .185)], .016, .003)
            m.add(place(hole.move(0, f - .022 - th / 2 - .17 * k - .002, 0).paint('#e08cff').use(VIO), Rb, O), name)
        DOOR[name] = lambda p: at(*p)

# ---- neck and head: a tall oval; its face, too, is two doors, and they are not quite shut
def neck(t):
    iron(t, 1.8, 3)
    s_ = t.soft(.006 - np.abs((t.z % .040) - .020))
    t.paint(VOID, s_).raise_(-.010, s_)
m.add(tube([at(0, 0, .80), NECK + V3(-.01, 0, .10), HO + Rn @ V3(0, .04, -.22)], [.085, .060, .052], 16, 5).use('metal').brush(neck), 'head')
sh_ = lathe([(0, .765), (.20, .765), (.24, .775), (.20, .80), (.12, .83), (.09, .87), (0, .87)], 32, 3, sharp=60)
m.add(place(sh_.use('metal'), Rb, O, lambda t: iron(t, .3, .9)), 'body')
ball_joint(m, 'head', HO + Rn @ V3(0, .03, -.235), .078, (1, 0, 0), 1.8, 3)
blank_head(m, 'head', Rn, HO, 1.42, [[(0, .20), (0, .10), (0, 0), (0, -.10), (0, -.185)]] * 2, 1.8, 2.9)

# ---- the skirt under the cabinet: torn wine-dark cloth, and nothing that stands in it
HEM = {'hemF': (0, -1), 'hemB': (0, 1), 'hem.L': (1, 0), 'hem.R': (-1, 0)}
c0 = at(0, 0, -.80)
for n_, (x, y) in HEM.items():
    m.bone(n_, c0 + V3(x * .26, y * .24, -.02), c0 + V3(x * .58, y * .56, -.55), 'body')
SEG, NV = 96, 9
TH = np.linspace(0, 2 * np.pi, SEG, endpoint=False)
rs = np.random.RandomState(6)
T_ = np.where(np.arange(20) % 2, .62 + .2 * rs.rand(20), .90 + .10 * rs.rand(20))
tr = np.interp(TH, np.linspace(0, 2 * np.pi, 21), np.r_[T_, T_[0]])
rw = []
for v_ in np.linspace(0, 1, NV):
    r = np.interp(v_, [0, .15, .6, 1], [1, 1.12, 1.62, 2.05])
    f_ = 1 + S(v_, .05, .7) * (.10 * np.cos(TH * 12) + .05 * np.cos(TH * 5 + 1))
    rw.append(np.stack([c0[0] + .30 * r * f_ * np.cos(TH), c0[1] + .27 * r * f_ * np.sin(TH), c0[2] + .04 - v_ * (.625 * tr)], 1))
sk = Geo(np.concatenate(rw), [(i * SEG + j, (i + 1) * SEG + j, (i + 1) * SEG + (j + 1) % SEG, i * SEG + (j + 1) % SEG) for i in range(NV - 1) for j in range(SEG)], sharp=180)
sk.p0 = np.stack([np.tile(np.cos(TH), NV), np.repeat(np.linspace(0, 1, NV), SEG), np.tile(np.sin(TH), NV)], 1)
sk = velvet(sk.solidify(.014))
def skirt(t):
    a, v_ = np.arctan2(t.z, t.x), t.y
    fd = .5 + .5 * np.cos(a * 12)
    t.paint('#2c0816').paint('#5c1229', S(fd, .55, 1) * .75).shade(.65, (1 - fd) ** 1.4, '#14030c')
    b_ = S(v_, .80, .815) * (1 - S(v_, .875, .89))
    t.paint(BRASS, b_ * .8).shade(.5, b_ * (1 - fd), VOID)
    t.shade(.5, S(-v_, -.25, 0), VOID)
    t.paint(VOID, S(-((t.wx - c0[0]) * t.n[:, 0] + (t.wy - c0[1]) * t.n[:, 1]), -.03, .05))
a_ = np.arctan2(sk.p0[:, 2], sk.p0[:, 0])
low = S(sk.p0[:, 1], .05, .6)
m.own(sk.brush(skirt), ['body', 'hemF', 'hemB', 'hem.L', 'hem.R'], np.stack([1 - low] + [np.clip(np.cos(a_ - b), 0, 1) ** 2 * low for b in (-np.pi / 2, np.pi / 2, 0, np.pi)]))

# ---- the stage
sky(m, (0, 0, 4.6))
m.solid('body', 8, (1.2, .6, 1.5), O, [], 0, fixed=True)
for n_ in DOOR:
    a, b = (np.array(p) for p in m.bones[n_][:2])
    m.solid(n_, 1, (.5, .1, 1), a, [], 0, fixed=True)
    m.bodies[n_].up = 'body'
m.solid('head', .6, (.3, .3, .5), HO, [HO + Rn @ V3(0, 0, .29)], 0)
m.link('head', 'body', NECK, None, 80, 12)
for n_ in HEM:
    a, b = (np.array(p) for p in m.bones[n_][:2])
    m.solid(n_, .2, (.4, .4, .6), None, [b], 0)
    m.link(n_, 'body', a, None, 40, 1.4)
strand(m, 'sL', 'body', at(.52, .05, .56), 1.55, (.04, .1), .010)
strand(m, 'sR', 'body', at(-.52, .05, .56), 1.55, (-.04, .1), .010)
strand(m, 'head', 'head', HO + Rn @ V3(0, .04, .29), 1.35, (-.06, .1), .010)
for v_ in m.threads.values():
    v_['L'] += .9
m.drag, m.air = 5., 1.8

m.stance({})
m.hang(120)
Z = (0, 0, 0)
HINGE = Vector(Rb @ V3(0, 0, 1))                           # the doors turn about the leaning edge of the cabinet
def doors(**k):
    """openness of the doors by frame: 1 wide open, 0 shut, as they stand."""
    out = {}
    for i, l in enumerate(LEV):
        for q, sg, op in (('.L', 1, l['op'][0]), ('.R', -1, l['op'][1])):
            tab = k.get(f'd{i}{q[1]}', k.get(f'd{i}'))
            if tab:
                o = track(tab, 1, 0.)
                out[f'door{i}{q}'] = dict(rot={f: deg(Quaternion(HINGE, math.radians(sg * op * float(o(f))))) for f in range(min(tab), max(tab) + 1)})
    return out
L = 128
m.act('idle', L, move={'body': dict(loc=jerks({0: Z, 50: (0, 0, .04), 100: Z, L: Z}, 6), rot={0: Z, 32: (1.5, 1.5, 0), 64: Z, 96: (-1.5, -1.5, 0), L: Z}),
                       **doors(d0L=jerks({0: 0, 58: .10, 70: 0, L: 0}, 4), d0R=jerks({0: 0, 62: .06, 70: 0, L: 0}, 4))},
      aim={'head': jerks({0: Z, 24: (0, 42, 0), 30: (0, 36, 0), 72: (6, -8, 14), 110: Z, L: Z}, 4)}, loop=True)
# Her strings draw her back and up like a pendulum and pull both doors wide open; she swings in with her spikes and her light in front, the doors reach round him, then she goes over him and they slam.
# Shut, she shakes twice, opens, lets him fall out and swings home.
OPEN_ = {0: 0, 9: .80, 16: 1.30, 21: 1.24, 24: 1.0, 26: .66, 27: .42, 28: .16, 29: 0, 31: .07, 33: 0, 38: 0, 41: .14, 44: .66, 49: 1.0, 55: .5, 61: 0}
m.act('attack', 76, move={'body': dict(loc={0: Z, 6: (0, .10, .02), 14: (0, .72, .42), 17: (0, .74, .43), 22: (0, -.55, -.02), 26: (0, -1.42, .06), 28: (0, -2.22, .04), 30: (0, -2.42, .02), 33: (0, -2.42, .0), 39: (0, -2.34, .02), 43: (0, -1.95, .0), 50: (0, -1.05, -.03), 60: (0, .26, .10), 67: (0, -.06, .01), 73: Z},
                                       rot={0: Z, 6: (-3, 0, 0), 14: (17, 0, 0), 17: (17, 0, 0), 22: (2, 0, 0), 26: (-9, 0, 0), 29: (9, 0, 0), 31: (5, 5, 11), 33: (4, -5, -11), 35: (4, 4, 10), 37: (4, -4, -9), 40: (2, 0, 0), 50: (-9, 0, 0), 60: (9, 0, 0), 67: (-2, 0, 0), 73: Z}),
                          **doors(d0=OPEN_, d1={0: 0, 7: 0, 15: 1.25, 24: 1.2, 28: .3, 30: .05, 39: .05, 47: .7, 54: 0}, d2={0: 0, 9: 0, 16: 1.3, 25: 1.3, 30: .1, 39: .1, 46: .5, 51: 0})},
      aim={'head': {0: Z, 13: (-20, 12, 0), 19: (-10, 8, 0), 27: (24, 0, 0), 33: (28, 0, 0), 36: (24, 18, 0), 40: (24, -18, 0), 46: (10, 0, 0), 62: Z}}, carry=('body', {0: .6}), step=1, hit=26)
m.act('defend', 70, move={'body': dict(loc={0: Z, 12: (0, .12, -.04), 46: (0, .12, -.04), 60: Z}, rot={0: Z, 12: (6, 0, 0), 46: (6, 0, 0), 60: Z}), **doors(d0={0: 0, 6: .22, 13: 0, 15: .05, 17: 0})},
      aim={'head': {0: Z, 13: (22, 0, 0), 46: (22, 0, 0), 60: Z}}, guard=(14, 46))
# summon: the shut case comes up flat like the slab of a grave, its strings set it on its foot, it rocks, stands, and creaks open, door after door, looks out and shuts again
SLAB = {0: (0, .60, -2.7), 6: (0, .60, -1.9), 13: (0, .60, -.92), 17: (0, .60, -.95), 20: (0, .55, -.90), 25: (0, .36, -.52), 30: (0, .10, -.08), 33: (0, 0, .03), 37: (0, .02, -.02), 41: Z}
m.act('summon', 78, move={'body': dict(loc=SLAB, rot={0: (-78, 0, 0), 17: (-78, 0, 0), 20: (-72, 0, 0), 25: (-40, 0, 2), 30: (2, 0, 3), 33: (11, 2, 0), 37: (-6, -2, 0), 41: (2, 0, 0), 45: Z}), **doors(d0L=jerks({0: 0, 32: 0, 36: .20, 39: .12, 45: 1.12, 50: 1, 58: 1, 68: 0}, 4), d0R=jerks({0: 0, 35: 0, 39: .22, 42: .14, 49: 1.12, 54: 1, 61: 1, 72: 0}, 4), d1=jerks({0: 0, 47: 0, 52: 1.1, 57: 1, 64: 0}, 4))},
      aim={'head': jerks({0: (34, 0, 0), 47: (34, 0, 0), 52: (-14, 30, 0), 61: Z}, 4)}, reel={n_: {0: 0, 11: 0, 17: 1} for n_ in m.threads}, floor=lambda t: -8 * (1 - float(S(t, 12, 24))), limp=30, step=1)
m.act('hit', 42, move={'body': dict(loc={0: Z, 5: (0, .30, .02), 15: (0, .14, -.02), 30: Z}, rot={0: Z, 5: (-15, 4, 10), 15: (5, 0, 0), 30: Z}), **doors(d0={0: 0, 7: .32, 14: .10, 20: .18, 28: 0})}, grip={'*': {0: 1, 2: .1, 13: .1, 24: 1}})
m.act('defeat', 92, move={'body': dict(loc={0: Z, 10: (0, 0, .06), 22: (0, 0, .0), 34: (0, .05, -.60), 37: (0, .05, -.56), 40: (0, .05, -.60), 58: (0, .35, -.98), 62: (0, .35, -.95), 65: (0, .35, -.98)}, rot={0: Z, 10: (0, 4, 0), 34: (-4, -3, 0), 42: (-6, -3, 0), 58: (-80, -3, 0), 62: (-76, -3, 0), 65: (-80, -3, 0)}), **doors(d0={0: 0, 34: 0, 58: .9, 66: .8, 74: .06, 77: .14, 80: .04})},
      cut={'sL': 18, 'sR': 22, 'head': 26}, grip={'*': {0: 1, 10: .8, 26: .04}}, size={n_: {0: (1, 1, 1), 24: (1, 1, 1), 36: (1.1, .35, 1.1), 58: (1.1, .6, 1.1)} for n_ in HEM}, end=False)

if __name__ == '__main__':
    m.finish(ao=.45, ao_tint='#0a0612', card=dict(clip='idle', frame=20, yaw=16, pitch=-7, zoom=1.08, fov=40), soft=0)
