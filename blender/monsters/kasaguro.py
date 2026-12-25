"""Kasaguro, Blade in the Rain: he sits still under his straw and lets the umbrella work. It stands behind him like a red sun, and every one of its twelve ribs runs out
into a sword; it turns slowly, and when it leaves its place it is a saw (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

SC = .72                                                                     # drawn at a comfortable size, then made as small as a monster of level 4


class Small(Yokai):
    """Everything is given in the units of the drawing; geometry, bones and what the painters read are scaled here in one place."""
    def bone(s, name, a, b, parent=None, *r, **k):
        return super().bone(name, np.asarray(a, float) * SC, np.asarray(b, float) * SC, parent, *r, **k)

    def add(s, geo, *a, **kw):
        geo = geo.copy(); p0 = np.asarray(geo._p0(), float).copy(); geo.v = geo.v * SC; geo.p0 = p0
        if geo.art:
            fn = geo.art

            def art(t, fn=fn):
                t.wx, t.wy, t.wz = t.wx / SC, t.wy / SC, t.wz / SC; fn(t)
            art.__name__ = getattr(fn, '__name__', 'art'); geo.art = art
        return super().add(geo, *a, **kw)


m = Small('kasaguro', 'Kasaguro, Blade in the Rain', attribute='WATER', type='Warrior', level=4, atk=1800, defense=1000, range='melee', reach=3.2, role='small', accent='#ff8a5a',
          lore='He asks for shelter in fair weather, and the innkeepers have learned to say yes. When the umbrella opens behind him, nobody asks about the rain any more.')
m.budget = 45000
STEEL = '#eef3ff'
S0, S1, S2 = '#141226', '#4b3d3c', '#b2935f'                                # straw
N_, R, OFF = 12, 1.10, pi / 12
C = A(0, .78, 1.98); NV = unit(A(0, -1, .10)); X = A(1, 0, 0); Z = unit(np.cross(X, NV)); Z = Z if Z[2] > 0 else -Z
pt = lambda a, r, h: C + np.multiply.outer(r * sin(a), X) + np.multiply.outer(r * cos(a), Z) + np.multiply.outer(h, NV)
DISH = lambda k: .30 * np.asarray(k, float) ** 1.7                           # how deep the umbrella is at k of its radius

m.bone('body', (0, -.30, .10), (0, -.30, .70), 'root'); m.bone('torso', (0, -.30, .80), (0, -.30, 1.40), 'body'); m.bone('head', (0, -.32, 1.46), (0, -.32, 1.80), 'torso')
HEM = []
for n, x, y in (('hem.L', .62, -.30), ('hemf', 0, -.88), ('hemb', 0, .24)):
    m.bone(n, (x * .7, -.30 + (y + .30) * .7, .72), (x * 1.4, -.30 + (y + .30) * 1.4, .20), 'body')
m.bone('wheel', C, C + UP * .3, 'root'); m.bone('spin', C, C + UP * .3, 'wheel')
RB = [2 * pi * i / N_ + OFF for i in range(N_)]
for i, b in enumerate(RB):
    m.bone(f'rib{i}', pt(np.array(b), np.array(.05 * R), np.array(0.)), pt(np.array(b), np.array(R), np.array(.30)), 'spin')
RAX = [Vector(unit(np.cross(sin(b) * X + cos(b) * Z, NV))) for b in RB]      # about this axis a rib folds forward
m.mirror_bones()


def straw(L, seed=0, c=(S0, S1, S2), at=None):
    """Bundles of straw that hang down: t.x = angle, t.z = metres from the upper edge."""
    def fn(t):
        a, z = t.x, t.z
        if at is not None: a = np.arctan2(t.wx - at[0], -(t.wy - at[1]))          # closed layers: the angle from the place in space, no seam
        u, w = np.sin(a) * .45, np.cos(a) * .45
        n = t.noise(.035, seed, 2, on=(u, w, z), stretch=(1, 1, 12)); n2 = t.noise(.10, seed + 4, 1, on=(u, w, z), stretch=(1, 1, 7))
        t.paint(t.ramp(np.clip(z / L + .22 * n2, 0, 1), [(0, c[0]), (.40, c[1]), (.88, c[2]), (1, c[1])])).shade(.55, t.hollow, INK)
        t.shade(.55, smoothstep(n, .10, .55), c[0]).light(.25, smoothstep(-n, .3, .8), P2).raise_(.012, smoothstep(-n, -.1, .7))
        t.paint(INK, (t.y > .5) * .9)
    return fn


def cloak(rows, wind, seed, tip=.16, n=88, thick=.02, at=(0, 0), open_=0.0):
    """A layer of the rain cloak. rows = (radius x, radius y, height); wind(q) = how far it is blown towards +x; its lower edge is torn into points."""
    a = np.linspace(open_, 2 * pi - open_, n) if open_ else np.linspace(0, 2 * pi, n, endpoint=False); rn = np.random.default_rng(seed); j = rn.uniform(.35, 1.0, n) * np.where(np.arange(n) % 3 == 0, 1.0, .35)
    q = np.linspace(0, 1, 14); K = np.linspace(0, 1, len(rows)); rx, ry, z = (np.interp(q, K, [r[i] for r in rows]) for i in range(3))

    def lay(o):
        R = []
        for i, k in enumerate(q):
            f = 1 + .05 * k * np.sin(a * 9 + seed) + .03 * k * np.sin(a * 17 + 2 * seed)
            x = (rx[i] * f - o) * sin(a); y = -(ry[i] * f - o) * cos(a)
            blow = wind(k) * (.55 + .45 * sin(a)); lift = .28 * wind(k) * np.clip(sin(a), 0, 1) ** 1.5
            R.append(np.stack([at[0] + x + blow, at[1] + y + .10 * wind(k), z[i] + lift - tip * j * smoothstep(k, .80, 1.0)], 1))
        return np.array(R)
    L = rows[0][2] - rows[-1][2] + tip
    uv = np.stack(np.broadcast_arrays(a[None], (rows[0][2] - z)[:, None] + tip * j[None] * smoothstep(q, .8, 1.0)[:, None]), -1)
    if not open_:
        g = sheet(lay(0), lay(thick), True); g.p0 = np.vstack([np.stack([uv[..., 0].ravel(), np.full(uv[..., 0].size, float(k)), uv[..., 1].ravel()], 1) for k in (0, 1)])
    else:
        g = sheet(lay(0), lay(thick), False, uv)
    return g.use('cloth').brush(straw(L, seed, at=None if open_ else at))


def hat(at, R, tilt, crest_=True, bone='head'):
    g = turned([(0, .56 * R), (.06 * R, .545 * R), (.30 * R, .40 * R), (.66 * R, .17 * R), (R, -.02 * R), (R, -.05 * R), (.62 * R, .10 * R), (.30 * R, .20 * R), (0, .22 * R)], 56, 2, 'bone'); g.p0 = g.v.copy()

    def fn(t):
        r = np.hypot(t.x, t.y); a = np.arctan2(t.x, -t.y); up = t.n[:, 2] > -.1
        wash(t, r / R, [(0, N1), (.6, N0), (1, INK)], INK, .4); k = np.abs(((a / (2 * pi) * 18) % 1) - .5); t.shade(.5, smoothstep(k, .44, .5) * up, INK)
        t.paint(V1, t.soft(r - R + .05 * R) * up); gold(t, t.band(r, .935 * R, .014 * R) * up); gold(t, t.soft(.07 * R - r) * up); t.paint(INK, (~up) * 1.0)
        if crest_: crest(t, 0, -.58 * R, .17 * R, (t.x, t.y, up * 1.0), col=P1)
    m.add(g.rot(*tilt).move(*at).brush(fn), bone)


def head(at, s=1.0, yaw=0, lights=True):
    at = np.asarray(at, float)
    m.add(ball((.15 * s, .16 * s, .20 * s), 18, 12).move(*at).use('cloth').brush(lambda t: t.paint('#05050c')), 'head')
    if lights:
        for q in (1, -1):
            r = math.radians(yaw + q * 20); g = ball((.040 * s, .014 * s, .011 * s), 14, 8); g.p0 = g.v.copy()
            m.add(g.rot(0, -q * 14, 0).rot(0, 0, yaw + q * 20).move(*(at + A(.155 * s * sin(r), -.163 * s * cos(r), .01 * s))).use('glow:#ffc76a').brush(lambda t: t.paint(t.ramp(np.abs(t.x) / (.04 * s), [(0, '#fff0c4'), (1, '#ffb04a')]))), 'head')


def sword(a, d, flat, L, w=.05, curve=.0, edge=STEEL, back=(INK, N0, N1), bone='root'):
    """A blade from its guard at a towards d. flat = the way its broad side looks."""
    a, d = np.asarray(a, float), unit(d); flat = unit(np.asarray(flat, float) - d * (np.asarray(flat, float) @ d)); side = np.cross(d, flat)
    k = np.linspace(0, 1, 26); B = a + np.outer(L * k, d) + np.outer(curve * k ** 2, side)
    g = sweep(B, flat, w * np.interp(k, [0, .1, .70, .90, 1], [.90, 1, .92, .52, .01]), np.interp(k, [0, .9, 1], [.014, .010, .001]), 0, 10).use('metal'); s = -1.0 if np.dot(g.v[np.argmax(g.u * (np.abs(g.t - .5) < .06))] - B[13], side) > 0 else 1.0

    def fn(t):
        v = t.x / w * s
        t.paint(t.ramp(v, [(-1, back[0]), (.0, back[1]), (.35, back[2])])); t.paint(t.ramp(v, [(.1, N3), (.7, edge)]), t.soft((v - .28 - .10 * np.sin(t.z * 19) - .05 * np.sin(t.z * 43)) * w, .002))
    m.add(g.brush(fn), bone)


# ---------------------------------------------------------------- the umbrella: a sun of paper inside, the storm outside, a sword on every rib
na = N_ * 8; a = np.linspace(0, 2 * pi, na, endpoint=False); q = np.linspace(.04, 1, 12); M = len(q); mid = np.abs(sin((a - OFF) * N_ / 2)) ** 1.3
lay = lambda o: np.array([pt(a, k * R * (1 - .085 * mid * k ** 2), DISH(k) - .035 * mid * k - o + 0 * a) for k in q])
g = sheet(lay(0), lay(.016), True); g.p0 = np.vstack([np.stack([np.tile(a, M), np.full(na * M, float(k)), np.repeat(q, na)], 1) for k in (0, 1)])


def paper_sun(t):
    p = np.stack([t.wx, t.wy, t.wz], 1) - C; x, z = p @ X, p @ Z; r = np.hypot(x, z); an = np.arctan2(x, z); q_ = r / R; ins = t.y < .5
    k = np.abs((((an - OFF) / (2 * pi) * N_ + .5) % 1) - .5) * 2 * pi / N_ * r
    t.paint(t.ramp(q_, [(0, '#2c0a14'), (.22, '#5a1018'), (.55, V0), (.85, V1), (1, '#f0683c')]))
    t.shade(.55, smoothstep(k, .05, 0), '#2c0a14').shade(.25, smoothstep(np.abs(k - np.pi / N_ * r), .06, 0), '#2c0a14')
    for R_, w, c in ((.62, .012, G1), (.655, .005, G1), (.94, .030, P1)): t.paint(c, t.band(r, R_ * R, w))
    o = (~ins) * 1.0                                                         # outside: night, one ring of sea, the crest of the house
    t.paint(t.ramp(q_, [(0, N2), (.5, N1), (1, N0)]), o); surf(t, an * .62, R - r, .26, .10, 2 * pi * .62 / 6, 9, INK, P1, P2, o, lines=3, step=.046, relief=.008)
    t.shade(.55, smoothstep(k, .030, 0) * o, INK); t.paint(V1, t.band(r, .52, .028) * o); crest(t, 0, 0, .36, (x, z, o), col=P1); t.paint(V1, t.soft(r - R + .045) * o); gold(t, t.band(r, R - .060, .010) * o)


f = (np.tile(np.tile(a, M), 2) - OFF) / (2 * pi) * N_ % N_; j, w1 = f.astype(int) % N_, f % 1; s = np.tile(np.repeat(q, na), 2)
W = {f'rib{i}': ((j == i) * (1 - w1) + ((j + 1) % N_ == i) * w1) * smoothstep(s, .03, .16) for i in range(N_)}; W['spin'] = 1 - smoothstep(s, .03, .16); g.w = ('map', W, 0)
m.add(g.brush(paper_sun))
goldp = lambda t: gold(t, 1 + 0 * t.x, relief=0)
for i, b in enumerate(RB):
    p = [pt(np.array(b), np.array(k * R), DISH(k) + .012) for k in (.05, .5, .9, 1.0)]; d = unit(p[3] - p[2]); d = unit(d - NV * (d @ NV) * .45); bn = f'rib{i}'
    m.add(tube(p, [.012, .014, .016, .018], 8, 3, sharp=180).use('bone').brush(lambda t: wash(t, t.n[:, 2], [(-1, INK), (1, N1)], INK)), bn)
    sword(p[3] - d * .10, d, NV, .86 if i % 2 == 0 else .72, .064, .06, bone=bn)
    m.add(turned([(0, -.03), (.034, -.03), (.044, 0), (.034, .03), (0, .03)], 14, 2, 'metal').aim(p[3] - d * .10, d, NV).brush(goldp), bn)
m.add(turned([(0, -.05), (.10, -.05), (.095, .0), (.045, .03), (.035, .16), (0, .20)], 18, 2, 'metal').aim(C - NV * .02, -NV, UP).brush(goldp), 'spin')      # the crown at the back, a boss in front
m.add(turned([(0, 0), (.085, 0), (.075, .05), (.030, .07), (.028, .22), (0, .24)], 18, 2, 'metal').aim(C, NV, UP).brush(goldp), 'spin')

# ---------------------------------------------------------------- the one who sits: straw, a hat, two lights
hb = lambda g: (lambda an: {'hem.L': np.clip(sin(an), 0, 1) ** 2, 'hem.R': np.clip(-sin(an), 0, 1) ** 2, 'hemf': np.clip(cos(an), 0, 1) ** 2, 'hemb': np.clip(-cos(an), 0, 1) ** 2})(np.arctan2(g.v[:, 0], -(g.v[:, 1] + .30)))
g = cloak([(.17, .15, 1.42), (.34, .28, 1.24), (.52, .46, .82), (.80, .68, .34), (1.04, .90, .15)], lambda k: 0 * k, 3, .13, 96, at=(0, -.30))
up_ = smoothstep(g.v[:, 2], .70, 1.10); lo_ = smoothstep(g.v[:, 2], .72, .25); g.w = ('map', {'torso': up_, 'body': (1 - up_) * (1 - lo_), **{k: (1 - up_) * lo_ * w for k, w in hb(g).items()}}, 0); m.add(g)
g = cloak([(.15, .14, 1.47), (.33, .29, 1.32), (.47, .42, 1.08), (.54, .49, .93)], lambda k: 0 * k, 8, .10, 80, at=(0, -.31)); m.add(g, 'torso')
head(A(0, -.33, 1.60), 1.0); hat(A(0, -.33, 1.74), .62, (-5, 0, 0))
b = np.linspace(0, 2 * pi, 29)
m.add(tube(np.stack([.155 * sin(b), -.32 - .15 * cos(b), 1.475 - .03 * cos(b)], 1), [(.045, .075)] * 29, 12, 1, cap='none', sharp=180).use('cloth').brush(lambda t: (wash(t, t.n[:, 2], [(-1, V0), (.1, V1), (1, V2)], V0), fold(t, ((t.wz + np.arctan2(t.wx, -t.wy) * .03) / .05 % 1 - .5) * .05, .018, .25, .004))), 'torso')

# ---------------------------------------------------------------- effects: rain, and the cut of the saw
HIT = 34
END = A(0, -3.05, .9) / SC; G_ = END * [1, 1, 0]
fx_cut(m, 'fx_cut', A(0, -2.75, 1.9), unit(A(1, -.06, .06)), A(0, -1, -.15), 2.15, .62, 86, ('#eaf6ff', N3, N1))
fx_cut(m, 'fx_cut2', A(.10, -2.70, 1.9), unit(A(1, .10, -.06)), A(0, -1, .1), 1.75, .26, 80, ('#ffb48a', V1, V0), .85)
fx_mist(m, 'fx_burst', END, 1.15, 8, 5, (N1, N2, N3), .6, .5)
fx_drops(m, 'fx_drops', END, 14, 1.35, .075, col=(N0, N3))
fx_ring(m, 'fx_ring', G_ + UP * .05, UP, 1.4, .24, (P1, V1), .8)
fx_ring(m, 'fx_pool', (0, -.2, .04), UP, 1.45, .18, (P1, N2), .7)
fx_mist(m, 'fx_fog', (0, -.1, .14), 1.5, 8, 2, (N1, N2, N3), .5, .14)
fx_drops(m, 'fx_splash', (0, -2.1, 1.7), 13, 1.25, .070, 5, (N0, N3), (0, -.5, .3))


def sh(K, n, *k):
    show(K, n, *[(q[0], q[1], *([tuple(np.asarray(q[2], float) * SC)] if len(q) > 2 else []), *q[3:]) for q in k])


# ---------------------------------------------------------------- moves
def P_(lean=0, tw=0, z=0, y=0, head=(0, 0, 0), wl=(0, 0, 0), wr=(0, 0, 0), sq=1.0, ws=1.0):
    """The sitter: lean, turn, height; the wheel: wl from its place, wr its turn."""
    return {'body': dict(loc=(0, y * SC, z * SC), rot=(lean * .4, 0, tw * .4), scale=(1 + .10 * (1 - sq), sq, 1 + .10 * (1 - sq))), 'torso': (lean * .6, 0, tw * .6), 'head': head, 'wheel': dict(loc=tuple(np.asarray(wl, float) * SC), rot=wr, scale=ws)}


def live_(L, spin, fold_):
    """spin = {frame: degrees}, fold_ = {frame: degrees each rib leans forward}."""
    T = np.arange(L + 1); xs, xf = sorted(spin), sorted(fold_); S = pchip(xs, [spin[k] for k in xs], T) if len(xs) > 2 else np.interp(T, xs, [spin[k] for k in xs]); F = pchip(xf, [fold_[k] for k in xf], T)

    def live(a, f):
        a._set('spin', Quaternion(Vector(NV), math.radians(S[f])))
        for i in range(N_):
            a._set(f'rib{i}', Quaternion(RAX[i], math.radians(F[f])))
    return live


m.stance({})
SOFT = [dict(bones=[b_], w=.42, gain=.7, amp=2.0, phase=i * 1.4, most=22) for i, b_ in enumerate(('hem.L', 'hemf', 'hem.R', 'hemb'))]
S0 = lambda b=0.0, t=0.0: P_(0, t, .012 * b, 0, (-1.5 * b, 0, 1.2 * t))
m.move('idle', 120, {0: S0(), 40: S0(1, 5), 80: S0(.6, -5), 120: S0()}, live_(120, {0: 0, 120: 60}, {0: 0, 60: 5, 120: 0}), SOFT, loop=True, step=3)      # a sixth of a turn, and it looks the same again
# The wheel gathers speed, rises over him, turns its edge to the enemy and comes down as a saw; he only bows his head.
K = {0: S0(), 10: P_(5, 0, 0, .05, (8, 0, 0), (0, .15, .05), (0, 0, 0)), 21: P_(-2, 0, 0, .30, (-4, 0, 0), (0, -.30, 2.30), (0, 0, 55)), 27: P_(6, 0, 0, .62, (10, 0, 0), (0, -1.25, 2.20), (0, 0, 88)),
     30: P_(9, 0, 0, .86, (12, 0, 0), (0, -2.55, 1.75), (0, 0, 90)), 54: P_(7, 0, 0, .62, (6, 0, 0), (0, -2.45, 1.75), (0, 0, 84)),
     HIT: P_(12, 0, 0, .98, (14, 0, 0), (0, -2.74, -.12), (0, 0, 90)), 41: P_(12, 0, 0, .98, (14, 0, 0), (0, -2.98, -.14), (0, 0, 90)), 48: P_(11, 0, 0, .96, (12, 0, 0), (0, -2.92, -.10), (0, 0, 90)), 60: P_(3, 0, 0, .40, (2, 0, 0), (0, -.90, 2.30), (0, 0, 60)), 70: P_(0, 0, 0, .10, (0, 0, 0), (0, .34, .75), (0, 0, 10)), 80: S0()}
sh(K, 'fx_cut', (HIT - 4, .35, (0, .9, 1.0)), (HIT, 1.0, (0, 0, 0)), (HIT + 7, 1.06, (0, -.10, 0)), (HIT + 13, 0, (0, -.25, 0)))
sh(K, 'fx_cut2', (HIT, .4), (HIT + 4, 1.0), (HIT + 10, 1.06), (HIT + 15, 0)); sh(K, 'fx_burst', (HIT, .3), (HIT + 7, 1.0, (0, 0, 0), (0, 0, 40)), (HIT + 15, 1.1, (0, 0, .1), (0, 0, 80)), (HIT + 20, 0, (0, 0, .2), (0, 0, 100)))
sh(K, 'fx_drops', (HIT, .2), (HIT + 7, 1.0), (HIT + 13, 1.1, (0, 0, -.3)), (HIT + 17, 0, (0, 0, -.55))); sh(K, 'fx_ring', (HIT + 1, .2), (HIT + 8, 1.05), (HIT + 13, 1.2), (HIT + 16, 0))
m.move('attack', 80, K, live_(80, {0: 0, 10: 60, 21: 400, 50: 1360, 62: 1590, 80: 1680}, {0: 0, 10: 14, 21: -4, 27: -16, 50: -16, 64: 6, 80: 0}), SOFT, hit=HIT)      # laid quite flat it is a blade, not an umbrella
# Guard: the wheel goes round to the front and leans its swords at whoever comes.
G = lambda y=0.0, x=0.0: P_(8 + x, 0, 0, .35 + y, (8, 0, 0), (0, -2.37 + y, .04), (-4 + x, 0, 0))
K = {0: S0(), 7: P_(-3, 0, 0, .12, (-3, 0, 0), (0, -.45, 2.25), (-30, 0, 0)), 14: G(), 27: G(), 31: G(.20, 5), 39: G(), 48: G(), 58: P_(0, 0, 0, .18, (0, 0, 0), (0, -.65, 2.25), (-24, 0, 0)), 72: S0()}
sh(K, 'fx_splash', (28, .3), (34, 1.0), (40, 1.12, (0, -.1, -.4)), (44, 0, (0, -.1, -.8))); sh(K, 'fx_pool', (10, .3), (17, 1.0), (48, 1.1), (58, 0)); sh(K, 'fx_fog', (8, .3), (17, 1.0, (0, 0, 0), (0, 0, 40)), (48, 1.05, (0, 0, 0), (0, 0, 120)), (58, 0, (0, 0, 0), (0, 0, 150)))
m.move('defend', 72, K, live_(72, {0: 0, 14: 90, 48: 330, 72: 420}, {0: 0, 14: 34, 27: 34, 31: 24, 39: 34, 48: 34, 60: 4, 72: 0}), SOFT, guard=(14, 49))
# Arrival: a hat on a heap of straw, and behind it, upright in the ground, a closed umbrella full of swords. It opens.
SHUT = 66
LOW = lambda sq, wz, wx, **k: {**P_(0, 0, 0, 0, k.pop('head', (12, 0, 0)), (0, .05, wz), (wx, 0, 0), sq)}
K = {0: LOW(.42, .9, -84), 13: LOW(.42, -1.52, -84), 17: LOW(.40, -1.58, -84), 26: LOW(.50, -1.45, -84), 38: LOW(1.04, .30, -10, head=(-4, 0, 0)), 47: LOW(.98, -.04, 4, head=(-2, 0, 0)), 56: LOW(1.0, .02, 0, head=(0, 0, 0)), 70: S0()}
sh(K, 'fx_pool', (12, .2), (20, 1.1), (28, 1.4), (34, 0)); sh(K, 'fx_fog', (11, .3), (20, 1.0, (0, 0, 0), (0, 0, 30)), (40, 1.15, (0, 0, 0), (0, 0, 80)), (54, 0, (0, 0, .1), (0, 0, 110))); sh(K, 'fx_splash', (36, .3, (0, 1.6, .5)), (43, 1.2, (0, 1.4, .5)), (50, 1.35, (0, 1.4, .1)), (54, 0, (0, 1.4, -.3)))
m.move('summon', 70, K, live_(70, {0: 0, 26: 30, 40: 300, 54: 450, 70: 480}, {0: SHUT, 26: SHUT, 38: -6, 47: 8, 56: 0, 70: 0}), SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=12, pitch=-5, zoom=.94), ao_tint='#2a2850', soft=1)
