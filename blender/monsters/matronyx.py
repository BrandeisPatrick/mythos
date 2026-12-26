"""Matronyx, the Door behind the Door - Puppet deck. A tall coffin of a cabinet in the shape of a lady, hung on lines of light. Its own two long arms hold its doors open: inside stands a smaller cabinet, open, and in that one a smaller,
and at the end of them all there is only light. There are blades on the doors."""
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
    pts = np.concatenate([[p + (q - p) * j / 4 for j in range(4)] for p, q in zip(P, np.roll(P, -1, 0))])
    w = .050 * (k ** .5)
    shr = lambda s_: pts * (1 - s_ / (np.linalg.norm(pts, axis=1)[:, None] + 1e-6) * 1.12)
    rows = [(pts * .0005, b), (shr(.05 * k), b), (pts, b - .05 * k), (pts, f + .02), (shr(.012), f), (shr(w - .008), f), (shr(w), f + .012), (shr(w), b - .06 * k), (pts * .0005, b - .06 * k)]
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
        for a_, c_ in ((.10, BRASS), (.13, None)):
            t.paint(c_ or VOID, back * t.soft(.006 - np.abs(d - a_)))
        for yy in (f + .07 * k, b - .10 * k):                # iron bands round the box
            g_ = t.soft(.022 * k - np.abs(y - yy)) * (1 - ins) * (1 - S(np.abs(t.n[:, 1]), .5, .8))
            t.paint(GUN, g_).light(.35, g_ * S(t.n[:, 2], -.2, .8), STEEL).raise_(.008, g_)
        t.paint('#0a0410', ins)
        t.paint('#8a22d0', ins * S(y, f, b) * [.22, .45, .9][i])
        if i == 0:
            crack(t, [(-.50, .52), (-.44, .60), (-.47, .66)], .004)
        dusk(t, -1.2, .9, .8, .15)
    m.add(place(g.use('bone'), Rb, O, cab), 'body')
k = LEV[2]['k']
pl = plate([(x * k * .86, z * k * .90) for x, z in HEX], .02, .012, 4)
d_ = np.hypot(pl.v[:, 0] / .20, pl.v[:, 2] / .28)
pl.paint('#9a30e0').tint('#f6dcff', 1 - S(d_, .15, 1.0))
m.add(place(pl.move(0, LEV[2]['b'] - .08, 0).use(VIO), Rb, O), 'body')

# ---- the doors; blades on the first four
DOOR = {}
for i, l in enumerate(LEV):
    k, f = l['k'], l['f']
    for q, sg, op in (('.L', 1, l['op'][0]), ('.R', -1, l['op'][1])):
        name = f'door{i}{q}'
        H = V3(sg * .62 * k, f - .022, .0)
        Ro = turn3(0, 0, sg * op)
        half = [(.004, -.80 * k), (.34 * k, -.80 * k), (.62 * k, .40 * k), (.36 * k, .76 * k), (.004, .76 * k)]
        to = lambda p, Ro=Ro, H=H: at(*(H + Ro @ (np.asarray(p, float) - H)))      # from the closed door to the open one, in the room
        m.bone(name, at(*H), at(*(H + (0, 0, .4 * k))), 'body')
        th = .040 * max(k, .5)
        g = extrude([(sg * x, z) for x, z in half], th, .008, res=1)
        def leaf_(t, half=half, k=k, sg=sg, i=i):
            x, z = t.wx * sg, t.wz
            d = inner(half, x, z)
            out = S(-t.n[:, 1], .4, .8)
            t.paint(LACQ).paint(SHEEN, S((x + z * .5) / k % .7, .12, .24) * (1 - S((x + z * .5) / k % .7, .24, .32)) * .4)
            w = .052 * k ** .6
            e = t.soft(w - d)
            t.paint(GUN, e).light(.35, e * S(z, -.6 * k, .8 * k), STEEL).raise_(.007, e).shade(.9, t.soft(.004 - np.abs(d - w - .002)), VOID)
            t.paint(BRASS, t.soft(.005 * k ** .5 - np.abs(d - w * 1.75)))
            mid = (1 - out) * (1 - e)
            t.paint('#2a0e38', mid * .8).paint('#7a28b0', mid * S(-x, -.45 * k, 0) * .35)
            if i == 0:                                       # rivets
                for zz in (-.72, -.36, 0, .36, .70):
                    r = np.hypot(x - .026, z - zz)
                    t.paint(STEEL, t.soft(.012 - r)).raise_(.006, t.soft(.012 - r))
            dusk(t, -1.1, .9, .85, .2)
        g = g.move(0, f - .022, 0).use('bone')
        g.p0 = g.v.copy()
        g.v = np.array([to(p) for p in g.v])
        # its painter works on the closed door
        def wrap(t, fn=leaf_, R=Rb @ Ro):
            w0, n0 = t.w, t.n
            t.w, t.n = np.stack([t.x, t.y, t.z], 1).astype(np.float32), (t.n @ R).astype(np.float32)
            t.wx, t.wy, t.wz = t.w.T
            fn(t)
            t.w, t.n = w0, n0
        m.add(g.brush(wrap), name)
        zs = {0: (-.52, -.22, .08, .36), 1: (-.24, .02, .24), 2: ()}[i]
        for j, z in enumerate(zs):
            z = z if i == 0 else z
            x = sg * (.13 if i == 0 else .10)
            L = (.42, .27, 0)[i] * (1, .86, 1.05, .9)[j]
            A, B_ = to((x, f, z)), to((x, f + L, z + .02))
            sd = Rb @ V3(0, 0, 1)
            m.add(lathe([(0, 0), (.040 * k ** .4, 0), (.034 * k ** .4, .022), (.018, .034), (0, .034)], 14, 1).aim(A, B_ - A).use('metal').brush(lambda t: iron(t, 0, 2.4)), name)
            long_blade(m, name, [A, A * .6 + B_ * .4, B_], [.020 * k ** .5, .030 * k ** .5, 0], Rb @ Ro @ V3(1, 0, 0), 0, 2.6, .2, 4, (.9, .95))
        DOOR[name] = to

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

# ---- her own two arms hold the doors open
L1, L2 = .70, .66
SHO, WRI, ELB = {}, {}, {}
def ik(A, T, pole):
    d = T - A
    n = float(np.linalg.norm(d))
    u, n = d / n, min(n, (L1 + L2) * .995)
    a = (L1 ** 2 - L2 ** 2 + n * n) / (2 * n)
    p = pole - u * (pole @ u)
    return A + u * a + unit(p) * math.sqrt(max(L1 ** 2 - a * a, 0))
for q, sg in (('.L', 1), ('.R', -1)):
    to = DOOR['door0' + q]
    f = LEV[0]['f']
    z = .20 if sg > 0 else -.02
    SHO[q] = at(sg * .66, .12, .46)
    WRI[q] = to((sg * .235, f - .100, z))
    pole = V3(sg * 1., .55, -.55)
    ELB[q] = ik(SHO[q], WRI[q], pole)
    m.bone('arm1' + q, SHO[q], ELB[q], 'root')
    m.bone('arm2' + q, ELB[q], WRI[q], 'root')
    ball_joint(m, 'body', SHO[q], .120, (0, 1, 0), .5, 2.6)
    bone_(m, 'arm1' + q, SHO[q], ELB[q], .072, .050, 1.15, .4, 2.8, (.105, .072))
    ball_joint(m, 'arm2' + q, ELB[q], .080, (sg, .2, 0), .4, 2.6)
    bone_(m, 'arm2' + q, ELB[q], WRI[q], .064, .042, 1.25, .4, 2.8, (.070, .045))
    ball_joint(m, 'door0' + q, WRI[q], .054, (0, 0, 1), .4, 2.6)
    e = to((sg * .235 - sg, f - .100, z)) - WRI[q]
    u = to((sg * .235, f - 1.100, z)) - WRI[q]
    long_hand(m, 'door0' + q, WRI[q] + unit(e) * .03, unit(e) - unit(u) * .10, u, 1.22, 13, side=sg, lo=.4, hi=2.8, curls=[(14, 46, 50), (10, 40, 54), (12, 48, 48), (18, 44, 44), (20, 24, 20)])
def arms(W):
    out = {}
    for q, sg in (('.L', 1), ('.R', -1)):
        A, T = np.array(spot(W, 'body', SHO[q])), np.array(spot(W, 'door0' + q, WRI[q]))
        pole = np.array(W['body'][0] @ Vector((sg * 1., .55, -.55)))
        E_ = ik(A, T, pole)
        for n_, a0, e0, a, e in (('arm1' + q, SHO[q], ELB[q], A, E_), ('arm2' + q, ELB[q], WRI[q], E_, T)):
            d0, d = Vector(e0 - a0), Vector(e - a)
            out[n_] = dict(rot=deg(d0.rotation_difference(d)), loc=tuple(a - a0), scale=(1, d.length / d0.length, 1))
    return out
m.hooks.append(arms)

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
strand(m, 'dL', 'door0.L', DOOR['door0.L']((.03, LEV[0]['f'] - .02, .77)), 1.6, (.10, .05), .010)
strand(m, 'dR', 'door0.R', DOOR['door0.R']((-.03, LEV[0]['f'] - .02, .77)), 1.6, (-.10, .05), .010)
for v_ in m.threads.values():
    v_['L'] += .9
m.drag, m.air = 5., 1.8

m.stance({})
m.hang(120)
Z = (0, 0, 0)
HINGE = Vector(Rb @ V3(0, 0, 1))                           # the doors turn about the leaning edge of the cabinet
def doors(**k):
    """openness of the doors by frame: 1 as they stand, 0 shut."""
    out = {}
    for i, l in enumerate(LEV):
        for q, sg, op in (('.L', 1, l['op'][0]), ('.R', -1, l['op'][1])):
            tab = k.get(f'd{i}{q[1]}', k.get(f'd{i}'))
            if tab:
                o = track(tab, 1, 1.)
                out[f'door{i}{q}'] = dict(rot={f: deg(Quaternion(HINGE, math.radians(sg * op * (float(o(f)) - 1)))) for f in range(min(tab), max(tab) + 1)})
    return out
L = 128
m.act('idle', L, move={'body': dict(loc=jerks({0: Z, 50: (0, 0, .04), 100: Z, L: Z}, 6), rot={0: Z, 32: (1.5, 1.5, 0), 64: Z, 96: (-1.5, -1.5, 0), L: Z}),
                       **doors(d0L=jerks({0: 1, 36: .90, 84: 1, L: 1}, 4), d0R=jerks({0: 1, 58: 1.12, 104: 1, L: 1}, 4), d1=jerks({0: 1, 44: .55, 50: .60, 76: 1, L: 1}, 4), d2=jerks({0: 1, 66: .30, 92: 1, L: 1}, 4))},
      aim={'head': jerks({0: Z, 24: (0, 42, 0), 30: (0, 36, 0), 72: (6, -8, 14), 110: Z, L: Z}, 4)}, loop=True)
# Her strings draw her back and up like a pendulum and pull both doors wide open; she swings in with her spikes and her light in front, the doors reach round him, then she goes over him and they slam.
# Shut, she shakes twice, opens, lets him fall out and swings home.
OPEN_ = {0: 1, 9: 1.22, 16: 1.30, 21: 1.24, 24: 1.0, 26: .66, 27: .42, 28: .16, 29: 0, 31: .07, 33: 0, 38: 0, 41: .14, 44: .66, 49: 1.18, 56: 1.0}
m.act('attack', 76, move={'body': dict(loc={0: Z, 6: (0, .10, .02), 14: (0, .72, .42), 17: (0, .74, .43), 22: (0, -.55, -.02), 26: (0, -1.42, .06), 28: (0, -2.22, .04), 30: (0, -2.42, .02), 33: (0, -2.42, .0), 39: (0, -2.34, .02), 43: (0, -1.95, .0), 50: (0, -1.05, -.03), 60: (0, .26, .10), 67: (0, -.06, .01), 73: Z},
                                       rot={0: Z, 6: (-3, 0, 0), 14: (17, 0, 0), 17: (17, 0, 0), 22: (2, 0, 0), 26: (-9, 0, 0), 29: (9, 0, 0), 31: (5, 5, 11), 33: (4, -5, -11), 35: (4, 4, 10), 37: (4, -4, -9), 40: (2, 0, 0), 50: (-9, 0, 0), 60: (9, 0, 0), 67: (-2, 0, 0), 73: Z}),
                          **doors(d0=OPEN_, d1={0: 1, 14: 1.25, 24: 1.2, 28: .3, 30: .05, 39: .05, 48: 1.1, 57: 1}, d2={0: 1, 14: 1.3, 25: 1.3, 30: .1, 39: .1, 49: 1.2, 58: 1})},
      aim={'head': {0: Z, 13: (-20, 12, 0), 19: (-10, 8, 0), 27: (24, 0, 0), 33: (28, 0, 0), 36: (24, 18, 0), 40: (24, -18, 0), 46: (10, 0, 0), 62: Z}}, carry=('body', {0: .6}), step=1, hit=26)
m.act('defend', 70, move={'body': dict(loc={0: Z, 12: (0, .12, -.04), 46: (0, .12, -.04), 60: Z}, rot={0: Z, 12: (6, 0, 0), 46: (6, 0, 0), 60: Z}), **doors(d2={0: 1, 6: 0, 54: 0, 62: 1}, d1={0: 1, 9: .0, 50: 0, 59: 1}, d0={0: 1, 3: 1.05, 13: 0, 15: .05, 17: 0, 46: 0, 56: 1})},
      aim={'head': {0: Z, 13: (22, 0, 0), 46: (22, 0, 0), 60: Z}}, guard=(14, 46))
m.act('summon', 88, move={'body': dict(loc={0: (0, 0, 2.7), 16: (0, 0, -.06), 21: (0, 0, .03), 26: Z}, rot={0: (0, 6, 60), 16: (0, -3, -8), 24: (0, 2, 3), 32: Z}), **doors(d0=jerks({0: 0, 38: .14, 46: .10, 54: 1.12, 60: 1}, 4), d1=jerks({0: 0, 63: 1.1, 68: 1}, 4), d2=jerks({0: 0, 71: 1.15, 76: 1}, 4))},
      aim={'head': jerks({0: (30, 0, 0), 46: (0, 30, 0), 58: Z}, 3)}, carry=('body', {0: .7, 30: .4}), limp=30)
m.act('hit', 42, move={'body': dict(loc={0: Z, 5: (0, .30, .02), 15: (0, .14, -.02), 30: Z}, rot={0: Z, 5: (-15, 4, 10), 15: (5, 0, 0), 30: Z}), **doors(d0={0: 1, 6: .62, 14: 1.15, 24: .95, 32: 1}, d1={0: 1, 7: .4, 16: 1.1, 28: 1}, d2={0: 1, 8: .2, 18: 1})}, grip={'*': {0: 1, 2: .1, 13: .1, 24: 1}})
m.act('defeat', 92, move={'body': dict(loc={0: Z, 10: (0, 0, .06), 22: (0, 0, .0), 34: (0, .05, -.60), 37: (0, .05, -.56), 40: (0, .05, -.60), 58: (0, .35, -.98), 62: (0, .35, -.95), 65: (0, .35, -.98)}, rot={0: Z, 10: (0, 4, 0), 34: (-4, -3, 0), 42: (-6, -3, 0), 58: (-80, -3, 0), 62: (-76, -3, 0), 65: (-80, -3, 0)}), **doors(d0={0: 1, 34: .8, 58: 1.2, 66: 1.0, 74: .06, 77: .14, 80: .04}, d1={0: 1, 60: 1, 70: .05}, d2={0: 1, 58: 1, 66: .05})},
      cut={'dL': 8, 'dR': 12, 'sL': 18, 'sR': 22, 'head': 26}, grip={'*': {0: 1, 10: .8, 26: .04}}, size={n_: {0: (1, 1, 1), 24: (1, 1, 1), 36: (1.1, .35, 1.1), 58: (1.1, .6, 1.1)} for n_ in HEM}, end=False)

if __name__ == '__main__':
    m.finish(ao=.45, ao_tint='#0a0612', card=dict(clip='idle', frame=20, yaw=16, pitch=-7, zoom=1.08, fov=40), soft=0)
