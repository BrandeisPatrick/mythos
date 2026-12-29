"""Cerbaros, Three at the Gate: a gate of black bronze with fire behind it, and one hound with three heads that bursts out of it. The leaves hang torn on their hinges. When it defends the gate slams shut on the hounds;
when it is called the gate stands there, something throws itself against it from inside, and it gives way."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *
from forge import _stitch as stitch

m = Beast('cerbaros', 'Cerbaros, Three at the Gate', role='medium', attribute='DARK', type='Beast', level=6, atk=2400, defense=2100, accent='#ffb52e', range='melee', reach=4.6,
          lore='One head watches the road in, one watches the road out. The third has never been seen to sleep, and nobody who asked what it was watching has walked away on either road.')
N0, N1, N2, N3 = '#0a0b15', '#15172a', '#20243c', '#2c3252'
FIRE = [(0, '#fff6cf'), (.30, '#ffdf86'), (.62, '#ffa62e'), (1, '#c84a06')]
b = m.bone
b('root', (0, 0, 0), (0, 0, .3)); b('gate', (0, .3, 0), (0, .3, .5), 'root'); b('fire', (0, .45, .2), (0, .45, .7), 'gate'); b('fireA', (0, .2, .1), (0, .2, .6), 'gate'); b('fireB', (0, .2, .1), (0, .2, .6), 'gate')
b('pack', (0, .30, 1.1), (0, .30, 1.5), 'gate'); b('body', (0, .50, 1.35), (0, -.30, 1.45), 'pack')

# ---------------------------------------------------------------- the hounds
S = Stone(); HD, LK = {}, []


def hound(n, o, yaw, pitch, k, root, long=.84, wide=1.06):
    h, f, u, s = looker(o, yaw, pitch, k); r = lambda *v: [x * k for x in v]
    war_skull(S, h, f, u, s, k, n, long, wide)
    S.limb([h(.05, .17), h(.30, .115), h(.55, .035), h(.80, -.005)], r(.10, .085, .070, .060), k=.05 * k); S.egg(h(long + .01, -.035), r(.060, .078, .052), k=.020 * k)
    for q in (1, -1):
        S.limb([h(.41, .085, q * .075), h(.345, .150, q * .155), h(.19, .180, q * .250), h(.02, .13, q * .285)], r(.045, .064, .052, .020), k=.055 * k)
        S.limb([h(-.08, -.03, q * .215), h(.10, -.115, q * .225), h(.24, -.165, q * .190)], r(.10, .105, .06), k=.08 * k)
        S.limb([h(.38, -.005, q * .165), h(.56, -.060, q * .150), h(.72, -.120, q * .120)], r(.040, .062, .050), k=.035 * k)
        S.limb([h(-.05, .16, q * .19), h(-.20, .30, q * .285), h(-.45, .42, q * .325), h(-.70, .50, q * .315)], r(.095, .115, .075, .004), k=.030 * k, squash=(unit(u * .8 + s * q * .6), .42))
    root = np.asarray(root, float); e = h(-.12, -.10); mid = (root + e) / 2 + UP * .10
    S.limb([root, mid, e], [.48 * k, .40 * k, .27 * k], k=.12)
    rs = np.random.default_rng(int(abs(yaw)) + 3); ax = unit(e - root); e1 = unit(np.cross(ax, UP)); e2 = np.cross(e1, ax)
    for row in range(3):
        for j in range(9):
            a = 2 * pi * (j + .5 * row) / 9; d = e1 * cos(a) + e2 * sin(a); c = root * (.14 + .24 * row) + e * (.86 - .24 * row); ro = (.24 + .07 * row) * k; l_ = .46 * k * rs.uniform(.8, 1.3); LK.append(f'lock{len(S.locks)}')
            S.limb([c + d * ro * .8 + ax * .06, c + d * (ro + .07) - ax * l_ * .3, c + d * (ro + .15 + .08 * max(d[2], 0)) - ax * l_ * .75, c + d * (ro + .22 + .12 * max(d[2], 0)) - ax * l_ * 1.2], [.09, .11, .075, .003], k=.02, tag=LK[-1], res=3, squash=(d, .55))
    HD[n] = dict(h=h, f=f, u=u, s=s, k=k, root=root, mid=mid, long=long, wide=wide)
    b('neck' + n, root, mid, 'body'); b('nape' + n, mid, h(-.15, -.06), 'neck' + n); b('head' + n, h(-.15, -.02), h(.80, -.02), 'nape' + n); b('jaw' + n, h(.0, -.24), h(.62, -.47), 'head' + n)


hound('C', A(0, -1.95, 1.62), 0, -6, 1.42, (0, .15, 1.30)); hound('L', A(1.22, -1.45, 2.32), 32, 4, 1.16, (.50, .15, 1.70)); hound('R', A(-1.22, -1.45, 2.32), -32, 4, 1.16, (-.50, .15, 1.70))
PF = A(.82, -1.28, .10); SH, EL, WR = A(.42, .10, 1.02), A(.78, -.42, 1.04), PF + A(0, .14, .42)
S.limb([SH, EL, WR, PF + UP * .13], [.30, .23, .17, .15], k=.10, mirror=True); talons(S, PF, .25, turn=6)
b('up.L', SH, EL, 'body'); b('low.L', EL, WR, 'up.L'); b('paw.L', WR, PF + A(0, -.20, .08), 'low.L'); m.mirror_bones()
for q in '.L', '.R': m.leg('f' + q, 'up' + q, 'low' + q, 'paw' + q, (0, .5, 1))

S._add(lambda P: .34 - P[:, 1], (-2, .30, 0), (2, 1.6, 3.2), .01, True, '', False)                       # they end in the fire, before its back


def coat(t):
    marble(t, -.1, 2.9, 5, vein=.5, deep=N0, mid=N1, light=N2, top=N3, cut=.10); t.light(.22, sst(t.n[:, 2], .40, .95) * (1 - t.hollow), '#7f8cc8'); t.shade(.6, sst(t.hollow, .2, .8), '#05060c'); S.relief(t); talon_paint(t, S)
    fire = sst(t.wy, -.95, .1) * sst(t.n[:, 1] * .7 + .3, .1, .9); t.paint(t.ramp(fire, [(0, '#5a1c08'), (1, '#ff8a28')]), fire * .85)
    for i, H in enumerate(HD.values()):
        h, f, u, s, k = (H[x] for x in ('h', 'f', 'u', 's', 'k')); war_mouth(t, h, f, u, s, k, H['long'], H['wide'])
        for q in (1, -1):
            for j in range(3):
                w = draw3(t, [[h(.70 - .10 * j, .045 + .028 * j, q * .035), h(.64 - .10 * j, .020 + .03 * j, q * .105), h(.60 - .09 * j, -.055 + .02 * j, q * .155)]], .026 * k, on=S); t.shade(.8, w, '#04040a').raise_(-.010, w)
        joint(t, h(-.25, .05, .1), f * .5 + s * .7 + UP * .4, .42, .034, 3 + i)


m.add(S.mesh(.0185, 25000, coat), bones=['body'] + [x + n for n in HD for x in ('neck', 'nape', 'head', 'jaw')] + [x + q for x in ('up', 'low', 'paw') for q in ('.L', '.R')], power=5)
for n, H in HD.items():
    h, f, u, s, k = (H[x] for x in ('h', 'f', 'u', 's', 'k'))
    for q in (1, -1): slit(m, S, h(.33, .055, q * .225), unit(f * .66 + s * q * .74 + u * .05), .088 * k, 'head' + n, up=u, slope=22, tall=.42)
    fangs(m, h, f, u, s, k, 'head' + n, 'jaw' + n, H['long'], H['wide'], col='#f3ead6')

# ---------------------------------------------------------------- the gate
def dark(t):
    bronze(t, 0, 3.6); t.paint(t.ramp(t.wz / 3.6 + .25 * t.n[:, 2], [(0, '#0c0d12'), (.5, '#1b1d26'), (1, '#343846')])); t.shade(.6, sst(t.hollow, .2, .7), '#05060a')


def frame(t):
    dark(t); fr = (np.abs(t.n[:, 1]) > .6) * 1.
    frieze(t, t.wz, np.abs(t.wx), 1.72, .20, 'key', None, fr * (t.wz < 3.0) * (t.wz > .35)); frieze(t, t.wx, t.wz, 3.27, .20, 'key', None, fr * (t.wz > 3.05))
    gold(t, np.maximum(t.soft(.018 - np.abs(np.abs(t.wx) - 1.47)) * (t.wz < 3.0), t.soft(.018 - np.abs(t.wz - 3.09))) * fr, .008)


gate = lambda g, fn: m.add(g.use('metal').paint(B0).surface('smooth').brush(fn), 'gate')
for q in (1, -1):
    gate(brick((min(q * 1.46, q * 1.98), .005, 0), (max(q * 1.46, q * 1.98), .555, 3.05), .26), frame); gate(brick((min(q * 1.37, q * 2.07), -.10, 0), (max(q * 1.37, q * 2.07), .62, .30), .24), dark)
gate(brick((-2.15, -.09, 3.06), (2.15, .61, 3.48), .23), frame)
an_ = math.atan2(.80, 2.35)
for q in (1, -1):                                                              # two heavy slabs for a roof, a dark field under them
    sl = brick((-1.29, -.49, -.075), (1.29, .49, .075), .22); sl.rot(0, q * math.degrees(an_), 0)
    gate(sl.move(q * 1.19, .24, 3.94), lambda t: (dark(t), gold(t, np.maximum(t.soft(.055 - np.abs(t.y + .49)), t.soft(.055 - np.abs(t.y - .49))), .008)))
    V = np.array([(q * x, y, 3.47 + zz) for y in (.05, .43) for x, zz in ((0, 0), (.55, 0), (1.1, 0), (1.65, 0), (2.2, 0), (1.65, .20), (1.1, .39), (.55, .58), (0, .77))]); F = []
    for l in (0, 9):
        for a in ((0, 1, 7, 8), (1, 2, 6, 7), (2, 3, 5, 6), (3, 4, 5)): F.append(tuple(l + x for x in (a if (l == 0) == (q > 0) else a[::-1])))
    gate(Geo(V, F, sharp=40), lambda t: (dark(t), t.paint('#0b0c13', .6), gold(t, t.soft(.022 - np.abs((3.47 + .77 - .35 * np.abs(t.wx) - t.wz) - .13)), .006)))
gate(brick((-2.15, -.77, 0), (2.15, .75, .11), .26), lambda t: (marble(t, -.2, .6, 5, .3, deep=N0, mid=N1, light=N2, top=N3), t.paint('#ff9a3a', sst(t.n[:, 2], .5, .9) * np.clip(1 - np.hypot(t.wx * .6, t.wy) / 1.05, 0, 1) * .8)))
m.add(brick((-1.47, .47, .11), (1.47, .53, 3.06), .25).use(EYE).paint('#ffb52e').brush(lambda t: t.paint(t.ramp(np.hypot(t.wx * .55, (t.wz - 1.3) * .42) + .16 * t.noise(.45, 4, 2, 'w'), FIRE))), 'fire')
O_ = [(0, 0), (.95, .05), (1.30, .55), (1.05, .95), (1.42, 1.30), (1.14, 1.75), (1.50, 2.15), (1.22, 2.55), (1.42, 2.88), (0, 2.90)]                                   # torn edges, the left leaf fits the right one
REST_, LEAFS = 128, []
for q, n in SIDES:
    b('leaf' + n, (q * 1.45, -.03, .12), (q * 1.45, -.03, .62), 'gate')
    zs = np.linspace(0, 2.90, 21); edge = np.interp(zs, [p[1] for p in O_[1:-1]], [p[0] for p in O_[1:-1]]); edge = edge if q > 0 else 2.78 - edge; us = np.linspace(0, 1, 6)
    P = np.array([[[uu * e_, zz] for uu in us] for zz, e_ in zip(zs, edge)]); a = math.radians(REST_); d = A(-q * cos(a), -sin(a), 0); nn = np.cross(d, UP); V, F = [], []
    for y in (-.05, .05): V += [A(q * 1.45, -.03, .12) + d * x + UP * zz + nn * y for row in P for x, zz in row]
    L = 21 * 6; ix = lambda i, j, l: l * L + i * 6 + j
    for i in range(20):
        for j in range(5): F += [(ix(i, j, 0), ix(i, j + 1, 0), ix(i + 1, j + 1, 0), ix(i + 1, j, 0)), (ix(i + 1, j, 1), ix(i + 1, j + 1, 1), ix(i, j + 1, 1), ix(i, j, 1))]
        F += [(ix(i, 5, 0), ix(i, 5, 1), ix(i + 1, 5, 1), ix(i + 1, 5, 0)), (ix(i + 1, 0, 0), ix(i + 1, 0, 1), ix(i, 0, 1), ix(i, 0, 0))]
    for j in range(5): F += [(ix(0, j, 1), ix(0, j + 1, 1), ix(0, j + 1, 0), ix(0, j, 0)), (ix(20, j, 0), ix(20, j + 1, 0), ix(20, j + 1, 1), ix(20, j, 1))]
    g = Geo(np.array(V), F, sharp=40); g.p0 = np.array([[x, y, zz] for y in (0, 1) for row in P for x, zz in row])
    if g.normals()[ix(10, 2, 0)] @ -nn < 0: g.f = [x[::-1] for x in g.f]
    ed_ = lambda z_, zs=zs, edge=edge: np.interp(z_, zs, edge)

    def leaf(t, ed_=ed_):
        dark(t); x, z = t.x, t.z; rim = ed_(z) - x
        gold(t, np.maximum(t.soft(.018 - np.abs(x - .09)), t.soft(.018 - np.abs((z / .725 + .5) % 1 - .5) * .725)), .010)
        c_ = np.hypot(((x / .36) % 1 - .5) * .36, ((z / .3625) % 1 - .5) * .3625); gold(t, t.soft(.042 - c_) * (rim > .08), .022)
        t.paint(t.ramp(rim / .22, [(0, '#ffd878'), (.4, '#ff8a28'), (1, '#6a2008')]), sst(.20 - rim, 0, .16) * .85)
    m.add(g.use('metal').paint(B0).surface('smooth').brush(leaf), 'leaf' + n)


def tongue(p, L, w, d, seed, al, bn):
    """A flame: broad at the root, clear at the tip."""
    v_ = np.linspace(0, 1, 8); d = unit(d); s = unit(np.cross(d, A(.2, 1, .1))); u = np.cross(s, d); ph = seed * 1.7; an = np.linspace(0, 2 * pi, 7, endpoint=False)
    for k, a_ in ((1, al * .55), (.55, al)):
        g = stitch([np.asarray(p) + d * L * v + s * .16 * L * sin(ph + v * 4) * v + u * .10 * L * sin(ph * 2 + v * 5) * v + (np.outer(cos(an), s) + np.outer(sin(an), u)) * w * k * (sin(pi * min(v * .9 + .16, 1)) ** .8 + .01) for v in v_], False, 180).use('fx')
        g.col[:, :3] = mix(rgb('#fff0b0'), rgb('#ff6a14'), np.repeat(np.clip(v_ * 1.2, 0, 1), 7)); g.col[:, 3] = np.repeat(a_ * (1 - v_) ** .8, 7); m.add(g, bn)


rs = np.random.default_rng(4)
for i in range(16): x = rs.uniform(-1.3, 1.3); tongue((x, rs.uniform(.14, .32), rs.uniform(.1, 1.7)), rs.uniform(.5, 1.0), rs.uniform(.10, .18), A(x * .2, -.10, 1), i, .8, 'fireA' if i % 2 else 'fireB')

# ---------------------------------------------------------------- moves
m.soft = []; NK = 'CLR'; MOOD = dict(C=0, L=-10, R=-3)


def ps(at=(0, 0, 0), body=0, turn=0, neck=0, nape=0, head=0, jaw=0, yaw=0, leaf=REST_, shake=0., fire=1., fl=0., gate=(0, 0, 0), tilt=0, pack=1., **each):
    """leaf: how wide the leaves stand, 0 = shut. pack: size of the hounds (they shrink away into the fire). Angles + = down, jaw + = open."""
    fire = min(fire, 1 + .30 * (fire - 1)) if fire > 1 else fire
    p = {'gate': dict(loc=gate, rot=(tilt, 0, 0)), 'pack': dict(scale=pack), 'body': dict(rot=(body, 0, turn), loc=at), 'fire': dict(scale=1), 'leaf.L': (0, 0, -(REST_ - leaf - shake)), 'leaf.R': (0, 0, REST_ - leaf + shake),
         'fireA': dict(scale=(1, max(fire * (1 + fl), .01), 1)), 'fireB': dict(scale=(1, max(fire * (1 - fl), .01), 1))}
    for n in NK:
        o = {**dict(jaw=MOOD[n]), **{k_: v + (MOOD[n] if k_ == 'jaw' else 0) for k_, v in each.get(n, {}).items()}}; g_ = lambda k_, v: v + o.get(k_, 0)
        p['neck' + n] = (g_('neck', neck), 0, g_('yaw', yaw) * .5); p['nape' + n] = (g_('nape', nape), 0, g_('yaw', yaw) * .3); p['head' + n] = (g_('head', head), 0, g_('yaw', yaw) * .4); p['jaw' + n] = (max(g_('jaw', jaw), -20), 0, 0)
    return p


m.plant = {'f.L': (.0, -.20, 0, 0), 'f.R': (.0, .08, 0, 0)}
m.stance({})
ST = ps()
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0, 'ring'); rings_fx(m, ['fx_g0', 'fx_g1'], 1.0, 'ring')
BITE = {'C': A(0, -3.75, 1.35), 'L': A(.95, -3.5, 1.65), 'R': A(-.95, -3.5, 1.65)}
for n, p in BITE.items():
    fxb(m, 'fx_bite' + n, p); m.add((sweep_arc(.85, 25, 155, .20, .85).rot(0, 90, 0) + sweep_arc(.85, 205, 335, .20, .85).rot(0, 90, 0)).move(*p), 'fx_bite' + n)
dust = Dust(m, 'chip', 14, .085, 9)
Z_ = (0, 0, 0, 0)
m.move('idle', 96, {0: ST, 24: ps(at=(0, -.03, -.02), body=2, L=dict(yaw=10, head=4), R=dict(yaw=6, neck=3), C=dict(neck=-3, head=3, jaw=-8), fl=.22, shake=2), 48: ps(at=(0, .02, .015), body=-1, L=dict(yaw=-6, jaw=-6), R=dict(yaw=-12, head=-4), C=dict(neck=2, yaw=7), fl=-.15),
                    72: ps(at=(0, -.02, -.01), body=1, L=dict(neck=4), R=dict(jaw=-10), C=dict(yaw=-6), fl=.18, shake=-2), 96: ST}, loop=True, step=3)
# attack: back into the fire, then the whole pack out of the gate, and three bites
FT = {'f.L': {0: Z_, 10: Z_, 15: (0, .25, .35, 0), 21: (0, -.45, .45, 14), 25: (0, -.70, 0, 0), 48: (0, -.70, 0, 0), 54: (0, -.35, .20, 0), 60: Z_, 74: Z_}, 'f.R': {0: Z_, 11: Z_, 16: (0, .20, .40, 0), 22: (0, -.60, .45, 14), 27: (0, -.98, 0, 0), 50: (0, -.98, 0, 0), 56: (0, -.45, .20, 0), 63: Z_, 74: Z_}}
K = {0: ST, 13: ps(at=(0, .03, -.08), body=-4, pack=.86, neck=-16, nape=-8, head=12, jaw=4, leaf=112, fire=1.35), 20: ps(at=(0, -.35, .18), body=-8, neck=-8, jaw=16, leaf=140, fire=1.7), 26: ps(at=(0, -.95, -.05), body=8, neck=8, head=4, jaw=6, C=dict(neck=6, nape=6, jaw=-20), L=dict(neck=-18, jaw=14), R=dict(neck=-16, jaw=14), leaf=150, fire=1.8, tilt=2),
     33: ps(at=(0, -1.0, -.04), body=7, neck=6, jaw=6, C=dict(jaw=-14), L=dict(neck=14, yaw=-30, nape=8, jaw=-14), R=dict(neck=-16, jaw=16), leaf=146, fire=1.5), 40: ps(at=(0, -1.0, -.04), body=8, neck=6, jaw=4, C=dict(jaw=-12), L=dict(neck=4, yaw=-10, jaw=-10), R=dict(neck=14, yaw=30, nape=8, jaw=-18), leaf=146, fire=1.4),
     48: ps(at=(0, -.8, 0), body=5, neck=2, jaw=-6, leaf=140, fire=1.2), 61: ps(at=(0, -.06, .02), neck=-4, jaw=-5), 74: ST}
for n, f in (('C', 26), ('L', 33), ('R', 40)): show(K, 'fx_bite' + n, (f - 4, .7), (f, 1.0), (f + 4, 1.12), (f + 9, .2))
W1 = (0, -3.4, 0)
show(K, 'fx_w0', (25, .2, W1), (32, 1.3, W1), (46, 1.6, W1), (53, .05, W1)); show(K, 'fx_g0', (25, .2, W1), (33, 2.0, W1), (39, .05, W1)); dust.go(K, 26, W1, 20, 1.1, 1.3)
m.move('attack', 74, K, FT, hit=26)
# defend: they draw back into the fire and the gate slams shut; light in the crack
IN = lambda t_=0.: {'f.L': {0: Z_, 4: Z_, 9: (-.25, .95, .55, 0), 48: (-.25, .95, .55, 0), 55: Z_, 64: Z_}, 'f.R': {0: Z_, 5: Z_, 10: (.25, .75, .55, 0), 47: (.25, .75, .55, 0), 56: Z_, 64: Z_}}
SH_ = lambda fire=.5, shake=0.: ps( neck=10, head=6, jaw=-10, leaf=1, pack=.03, fire=fire, shake=shake)
K = {0: ST, 6: ps(at=(0, 0, .03), body=-5, neck=-10, head=8, leaf=116, fire=1.2, pack=.84), 10: ps(neck=-4, head=6, leaf=84, fire=1.3, pack=.48), 13: ps( leaf=34, pack=.10, fire=1.), 15: {**SH_(.6), 'gate': dict(loc=(0, 0, 0), rot=(-1.6, 0, 0))}, 18: SH_(), 27: SH_(.7, 1.4), 30: SH_(.5), 42: SH_(),
     46: ps( leaf=50, pack=.12, fire=1.2), 50: ps(body=-4, neck=-6, leaf=120, pack=.75, fire=1.5), 54: ps(at=(0, -.10, 0), body=3, neck=-4, jaw=8, leaf=136, pack=1.02, fire=1.3), 64: ST}
show(K, 'fx_w1', (12, .4), (18, 2.3), (40, 2.38), (47, .05)); dust.go(K, 14, (0, -.4, .1), 16, 1.7, .7)
m.move('defend', 64, K, IN(), guard=(15, 43))
# summon: the shut gate comes up; twice something throws itself against it; then it gives way
IS = {'f.L': {0: (-.25, .95, .55, 0), 31: (-.25, .95, .55, 0), 37: (0, -.10, .40, 10), 40: Z_, 68: Z_}, 'f.R': {0: (.25, .75, .55, 0), 32: (.25, .75, .55, 0), 38: (0, -.05, .40, 10), 42: Z_, 68: Z_}}
UPG = lambda z, **kw: {**SH_(**kw), 'gate': dict(loc=(0, 0, z), rot=(0, 0, 0))}
CALL = ps(at=(0, -.12, .06), body=-6, neck=-16, nape=-10, head=-18, jaw=18, leaf=140, fire=1.9)
K = {0: UPG(-4.5, fire=.3), 9: UPG(.04, fire=.3), 12: UPG(0, fire=.4), 15: {**SH_(1.0), 'leaf.L': (0, 0, -(REST_ - 13)), 'leaf.R': (0, 0, REST_ - 13), 'gate': dict(loc=(0, 0, 0), rot=(1.8, 0, 0))}, 18: SH_(.5), 22: {**SH_(1.3), 'leaf.L': (0, 0, -(REST_ - 22)), 'leaf.R': (0, 0, REST_ - 22), 'gate': dict(loc=(0, 0, 0), rot=(2.4, 0, 0))}, 26: SH_(.6), 29: SH_(.6),
     33: ps(body=-4, neck=-6, leaf=126, pack=.55, fire=2.0), 37: ps(at=(0, -.35, .06), body=6, neck=4, jaw=12, leaf=156, pack=1.03, fire=2.1), 45: CALL, 54: CALL, 68: ST}
show(K, 'fx_w0', (3, .5), (12, 2.0), (28, 2.1), (40, 2.5), (52, .05)); show(K, 'fx_g1', (31, .4), (44, 2.7), (50, .05)); dust.go(K, 32, (0, -.6, .8), 20, 1.9, 1.5)
m.move('summon', 68, K, IS)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=26, pitch=-3, zoom=1.10), ao_tint='#7a6a9a')
