"""Foldenburg, Castle on Page Nine: a pop-up castle and only that. Two halves of an open book, and out of the fold stands a keep of night-violet paper with a stair of
buttresses on all four sides, cut like lace and edged with gilt, with light in every window. It unfolds storey by storey and folds flat again (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('foldenburg', 'Foldenburg, Castle on Page Nine', attribute='EARTH', type='Rock', level=5, atk=1900, defense=2600, range='ranged', reach=6.3, role='medium', accent='#ffd27a',
         lore='The walls are paper, the towers are paper, and there is a light in every window although nobody has ever been seen to light one. It has never been taken. Those who came close enough found that the book was already closing.')
m.budget = 60000
V0_, V1_, V2_, V3_ = '#130b28', '#291655', '#48288f', '#7a50c4'
BW, BD, BH = 1.46, 1.12, .17
Z0 = .24                                                                    # the page
m.bone('book', (0, 0, 0), (0, 0, .3), 'root')
m.bone('half.L', (0, 0, .05), (.6, 0, .05), 'book'); m.bone('half.R', (0, 0, .05), (-.6, 0, .05), 'book')
m.bone('castle', (0, 0, Z0 - .04), (0, 0, Z0 + .3), 'book')


# ---------------------------------------------------------------- the book
def spread_(t):
    u, v = t.wx, -t.wy; f = smoothstep(t.n[:, 2], .3, .6)
    leaf_(t, 1 - .5 * smoothstep(np.abs(u), .22, 0))
    e = np.minimum(BW - .10 - np.abs(u), BD - .10 - np.abs(v))
    script(t, u, v, f * t.soft(e - .05) * t.soft(.18 - np.abs(np.abs(u) - 1.12)) * (np.abs(v) < .62), .105, .75, 5)
    gilt(t, (t.band(e, .02, .022) + t.band(e, -.02, .010)) * f)
    r = np.hypot(u, v * 1.0)                                                 # light falls out of the gate and the windows
    t.paint(t.ramp(r, [(.3, '#ffe6a0'), (.75, '#f2c884'), (1.05, C1)]), smoothstep(r, 1.05, .45) * f * .85)
    for a, b in ((-1.16, .80), (1.16, -.80)):
        initial(t, u, v, a, b, .30, f, R1 if a < 0 else D2)
    edges(t, t.wz, 1 - f, .038)


def boards_(t):
    board(t, np.abs(t.wx) - BW / 2, -t.wy, BW / 2 + .05, BD + .08, .40, 1.0)
    gilt(t, t.soft(np.abs(t.wx) + np.abs(t.wy) - BW - BD + .20), .010)


full = pages(BW, BD, BH, .34, 22, dip=.6)
for q, b in ((1, 'half.L'), (-1, 'half.R')):
    g = block((BW + .07, 2 * BD + .18, .07), bevel=.024, seg=2).use('bone'); g.sharp = 180
    m.add(g.move(q * (BW / 2 + .035), 0, .036).brush(boards_), b)
    x = np.linspace(0, 1, 24); top = .07 + BH * (1 + .34 * np.sin(pi * np.clip(x, 0, 1) ** .55) ** 1.4 - .75 * np.exp(-(x / .07) ** 2))
    y = np.linspace(-1, 1, 9)
    P = np.stack(np.broadcast_arrays((q * x * BW)[None], (y * BD)[:, None], top[None]), -1); Bt = np.stack(np.broadcast_arrays((q * x * BW)[None], (y * BD)[:, None], np.full((1, 24), .068)), -1)
    m.add(sheet(P, Bt, False, None, 40, 'cloth').brush(spread_), b)


# ---------------------------------------------------------------- paper
def lace(t, u, v, mask, s=.17, seed=0):
    """Holes of old lace: rows of pointed eyes and small lozenges, with the light behind them."""
    k = np.floor(v / s); f = v / s - k - .5; x = u / s + .5 * (k % 2); c = x - np.floor(x) - .5
    eye_ = .30 - np.abs(c) - .55 * np.abs(f) * (1 + .3 * (f > 0))
    dot = .085 - np.hypot(np.abs(c) - .5, f)
    h = np.maximum(smoothstep(eye_ * s, -.004, .005), smoothstep(dot * s, -.004, .005)) * mask
    rim = smoothstep(eye_ * s, -.028, -.018) * (1 - h) * mask
    t.paint(A1, rim * .9)
    return t.paint(t.ramp(f, [(-.4, '#fff0b0'), (.4, '#f3a840')]), h).raise_(-.008, h)


def wallp(H, R, seed=0, bands=(), lace_=()):
    def fn(t):
        """Night paper, lighter at the foot where the light of the page reaches it; gilt courses; every second face a shade deeper, as folds are."""
        z = t.wz - Z0; a = np.arctan2(t.x, -t.y); f = np.floor((a + pi / 8) / (pi / 4))
        t.paint(t.ramp(z / H, [(0, V3_), (.16, V2_), (.55, V1_), (1, V0_)])).shade(.45, t.hollow, V0_).shade(.22, (f % 2), V0_)
        for b in bands:
            gilt(t, t.band(z, b, .034)); t.paint(V0_, t.band(z, b - .045, .020) * .8)
        if seed:
            for lo_, hi_ in lace_:
                lace(t, a * R, z, t.soft(z - lo_) * t.soft(hi_ - z), 2 * pi * R / max(8, round(2 * pi * R / .17 / 8) * 8))
        w = 2 * R * math.tan(pi / 8); u = ((a + pi / 8) % (pi / 4) - pi / 8) * R
        gilt(t, t.soft(np.abs(u) - w / 2 + .013) * .9, .003)
    return fn


def roofp(L, R, z0):
    def fn(t):
        k = (t.wz - z0) / L; a = np.arctan2(t.x, -t.y); f = np.floor((a + pi / 8) / (pi / 4)); r = R * (1 - k)
        t.paint(t.ramp(k, [(0, '#3a2078'), (.5, V1_), (1, V0_)])).shade(.22, f % 2, V0_)
        u = ((a + pi / 8) % (pi / 4) - pi / 8)
        s_, rim, n_ = t.scales(a * R * .8, t.wz, .11, 1.2, 3); t.paint(D3, smoothstep(rim, .3, .9) * .28).raise_(.006, s_)
        gilt(t, t.soft(np.abs(u) * r - r * math.tan(pi / 8) + .013) * .95, .004); gilt(t, t.soft(.07 - k * L * 1.0)); gilt(t, t.soft(k - .90))
    return fn


def prism(prof, at_, bone_, art, mat='cloth', n=8):
    g = lathe(prof, n, 1, 20).rot(0, 0, 180 / n).use(mat); g.p0 = g.v.copy()
    m.add(g.move(*at_).brush(art), bone_)


WIN = {}


def window(bone_, p, nrm, w, h):
    """A pointed window of light, a little proud of the wall. All windows of one tower are one part."""
    k = np.linspace(0, 1, 7); arch = [(w / 2 * cos(a_) if 0 else w / 2 * (1 - q ** 1.7), h * .55 + h * .45 * q) for q, a_ in zip(k, k)]
    o = [(-w / 2, 0), (w / 2, 0)] + arch + [(-x, z) for x, z in arch[-2::-1]]
    nrm = unit(nrm); x = unit(np.cross(UP, nrm)); p = np.asarray(p, float)
    fr = lambda pts, d, s: np.array([p + nrm * d + x * a_ * s + UP * (h * .5 + (b - h * .5) * (1 + (s - 1) * w / h * 1.6)) for a_, b in pts])
    k = len(o)
    V_ = np.vstack([fr(o, .020, 1.0), fr(o, -.02, 1.0)]); F = [tuple(range(k))] + [(i, i + k, (i + 1) % k + k, (i + 1) % k) for i in range(k)]
    g = Geo(V_, F, sharp=20); c = g.normals()[0]
    if c @ nrm < 0:
        g.f = [q[::-1] for q in g.f]
    uv = np.array([(a_, b) for a_, b in o] * 2)
    g.p0 = np.stack([uv[:, 0] / w, np.r_[np.zeros(k), np.ones(k)], uv[:, 1] / h], 1)
    WIN.setdefault(bone_, []).append(g)


def glowp(t):
    x, z = t.x, t.z
    t.paint(t.ramp(z, [(0, '#ffe9a0'), (.5, '#ffcf6a'), (1, '#ee9a34')]))
    bar = np.maximum(smoothstep(np.abs(x), .055, .035), np.maximum(smoothstep(np.abs(z - .34), .030, .018), smoothstep(np.abs(z - .62), .030, .018)))
    top = smoothstep(np.abs(np.hypot(x, (z - .74) * 1.6) - .16), .035, .02)
    t.paint(V1_, np.maximum(bar * (z < .66), top) * 1.0); e = t.y > .3
    t.paint(A1, e * 1.0); t.paint('#a8641c', smoothstep(z, .075, .055)); t.paint(A2, smoothstep(np.abs(z - .075), .018, .010))


def tower(name, x, y, R, H, L, bands, wins, spread=1.24, lace_=()):
    """An eight-sided tower with a battlement and a tall roof; its bone stands at its foot and grows with it."""
    m.bone(name, (x, y, Z0 - .02), (x, y, Z0 + .3), 'castle')
    a_ = (x, y, Z0)
    prism([(R * 1.10, -.05), (R * 1.10, .10), (R, .14), (R * .94, H - .20), (R * 1.16, H - .08), (R * 1.18, H + .03), (R * .9, H + .03)], a_, name, wallp(H, R, 1, bands, lace_))
    prism([(R * spread, H), (R * spread * .98, H + .05), (R * .62, H + L * .34), (R * .27, H + L * .70), (0, H + L)], a_, name, roofp(L, R * spread, Z0 + H))
    k = 32; a = np.arange(k) * 2 * pi / k + pi / 8; rr = R * spread * cos(pi / 8) / np.cos((a - pi / 8 + pi / 8) % (pi / 4) - pi / 8) if 0 else R * spread * np.interp((a - pi / 8) % (pi / 4), [0, pi / 8, pi / 4], [1, cos(pi / 8), 1]) * 1.012
    dp = np.where(np.arange(k) % 2, .20, .05) * (R / .43) ** .55                  # a frill of cut paper hangs from the eaves
    ring_ = lambda o: np.array([np.stack([x + (rr - o + (-.05 * R / .43 if i else 0)) * sin(a), y - (rr - o + (-.05 * R / .43 if i else 0)) * cos(a), Z0 + H + .035 - i * dp], 1) for i in (0, .5, 1)])

    def frill(t):
        v = (Z0 + H + .035 - t.wz) / dp.max(); a_ = np.arctan2(t.wx - x, -(t.wy - y)) - pi / 8
        t.paint(D2); d = np.abs(((a_ / (2 * pi) * k / 2) % 1) - .5) * 2                # 0 at the tip of a tooth
        gilt(t, smoothstep(np.abs((1 - v) * .80 + .20 - (1 - d) * -0 - d * .80), .5, .0) * 0 + t.soft(.022 - v * dp.max()) + smoothstep(v - (.25 + .75 * (1 - d)), -.26, -.18))
        t.paint('#ffe08a', smoothstep(np.hypot(d * .55, v - .42), .15, .11))
    m.add(sheet(ring_(0), ring_(.016), True, sharp=30).brush(frill), name)
    for k, z, w, h in wins:
        th = math.radians(k * 45); n = A(sin(th), -cos(th), 0)
        window(name, A(x, y, Z0 + z) + n * R * (1.0 - .05 * z / H) * cos(pi / 8) * 1.0, n, w, h)
    g = turned([(0, -.10), (.030, -.06), (.042, 0), (.020, .05), (.010, .16), (0, .26)], 14, 2, 'metal').move(x, y, Z0 + H + L - .02)
    m.add(g.brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), name)


# the keep, four towers round it, four gates between: the taller the nearer to the fold
tower('keep', 0, 0, .43, 2.35, 1.62, (.30, 1.15, 1.95), [(k, 1.32, .20, .50) for k in range(8)] + [(k, .50, .16, .42) for k in (1, 3, 5, 7)], lace_=((.98, 1.12), (1.90, 2.12)))
for i, (x, y) in enumerate(((.66, -.52), (-.66, -.52), (.66, .52), (-.66, .52))):
    tower(f'tow{i}', x, y, .225, 1.28, 1.02, (.22, .85), [(k, .44, .115, .36) for k in range(8)], lace_=((.88, 1.05),))


def buttress(L, H, n=4):
    """The outline of one lace wall: steps that climb to the keep, each with a pinnacle, and an open arch between it and the page."""
    P = [(.30, 0), (.30, H)]
    for i in range(n):
        x0 = .30 + (L - .30) * i / n; x1 = .30 + (L - .30) * (i + 1) / n; z0 = H * (1 - i / n) ** 1.25 + .10; z1 = H * (1 - (i + 1) / n) ** 1.25 + .16
        w = (x1 - x0)
        c = np.linspace(0, 1, 6)
        P += [(x0 + w * q * .62, z0 - .04 + (z1 - z0) * (1 - (1 - q) ** 2.0)) for q in c[(1 if i == 0 else 0):]]
        P += [(x0 + w * .68, z1 + .02), (x0 + w * .82, z1 + .40 - .05 * i), (x1 - w * .04, z1 + .02), (x1, z1 - .02)]
    P += [(L, 0)]
    k = np.linspace(0, 1, 9)
    a0, a1 = .50, .30 + (L - .30) * .70
    P += [(a1 + (a0 - a1) * q, .50 * sin(pi * q) ** .7 if 0 < q < 1 else 0) for q in k]
    return P


def lacep(H):
    def fn(t):
        x, z = np.abs(t.x), t.z; f = np.abs(t.n @ A(0, 1, 0)) if 0 else 1.0
        t.paint(t.ramp(z / H, [(0, V3_), (.25, V2_), (.8, V1_), (1, V1_)])).shade(.4, t.hollow, V0_)
        lace(t, x, z, t.soft(z - .74) * t.soft(1.78 - z) * smoothstep(x, .42, .46), .215)
        for b in (.70,):
            gilt(t, t.band(z, b, .026) * (x > .40))
        edge_ = np.abs(t.y) < .5
    return fn


for i, (yaw, L, H) in enumerate(((0, 1.30, 1.72), (180, 1.30, 1.72), (90, 1.00, 1.66), (270, 1.00, 1.66))):
    n = f'arm{i}'
    r = math.radians(yaw); d = A(cos(r), sin(r), 0)
    m.bone(n, A(0, 0, Z0 - .02) + d * .3, A(0, 0, Z0 + .3) + d * .3, 'castle')
    o = buttress(L, H)
    up_ = np.array(o[1:-10]); k_ = np.linspace(0, 1, 9); a0, a1 = .50, .30 + (L - .30) * .70   # even strips between the upper edge and the arch
    xs = np.unique(np.round(np.r_[up_[:, 0], np.linspace(a0, a1, 17), L], 4)); xs = xs[np.r_[True, np.diff(xs) > 1e-3]]
    zt = np.interp(xs, up_[:, 0] + np.arange(len(up_)) * 1e-7, up_[:, 1]); zb = np.where((xs > a0) & (xs < a1), .50 * np.maximum(sin(pi * np.clip((xs - a0) / (a1 - a0), 0, 1)), 0) ** .7, 0)
    row = lambda y_: np.array([np.stack([xs, 0 * xs + y_, zb + (zt - zb) * f_], 1) for f_ in (0, .33, .67, 1)])
    g = sheet(row(-.026), row(.026), False, None, 25, 'cloth'); g.p0 = g.v.copy()
    m.add(g.rot(0, 0, yaw).move(0, 0, Z0 - .01).brush(lacep(H)), n)
    c = np.array([p for p in o if p[1] > .02 or p[0] > L - .01]); c = c[1:-9] if 0 else c
    P = np.array(o[1:-10])                                                   # one gilt cord along the whole upper edge
    P3 = np.stack([P[:, 0], 0 * P[:, 0], P[:, 1]], 1)
    q = tube(P3, .020, 6, 1, sharp=180).use('metal')
    m.add(q.rot(0, 0, yaw).move(0, 0, Z0 - .01).brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), n)
for b, gs in WIN.items():
    V_, F, P0_, k = [], [], [], 0
    for g in gs:
        V_.append(g.v); P0_.append(g.p0); F += [tuple(i + k for i in f) for f in g.f]; k += len(g.v)
    G = Geo(np.vstack(V_), F, mat='glow:#ffd98a', sharp=20); G.p0 = np.vstack(P0_)
    m.add(G.brush(glowp), b)

# ---------------------------------------------------------------- effects
HIT = 40
END = A(0, -6.2, 1.4)
LV = [fx_leaf(m, f'fx_leaf{i}', A(0, -.4, 2.6), .32, 1.3) for i in range(8)]
fx_star(m, 'fx_star', END, A(0, .8, .5), 1.6, .9)
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .05, UP, 1.7, .28, (A2, D2), .75)
fx_mist(m, 'fx_burst', END, 1.2, 9, 4, (D0, D2, D3), .75, .5)
fx_ring(m, 'fx_halo', (0, -.1, 2.7), A(0, -1, .15), 1.35, .14, (A2, D2), .75)
fx_star(m, 'fx_ward', A(0, -.75, 1.35), A(0, -1, .12), 1.35, .7)
fx_ring(m, 'fx_pool', (0, 0, .05), UP, 2.1, .24, (A2, D2), .7)

# ---------------------------------------------------------------- moves: the towers are telescopes of paper
T = ['keep', 'tow0', 'tow1', 'tow2', 'tow3', 'arm0', 'arm1', 'arm2', 'arm3']


def P_(keep=1., tow=1., arm=1., flat=1., shut=0, yaw=0, z=0, lean=0, sway=0):
    """How far each part has risen (1 = up); flat < 1 presses the castle into the fold; shut: degrees each half of the book stands up."""
    P = {'keep': dict(scale=(1, keep, 1), rot=(lean, sway, 0)), 'castle': dict(scale=(flat, 1, 1)), 'book': dict(rot=(0, 0, yaw), loc=(0, 0, z)), 'half.L': dict(rot=(0, -shut, 0), loc=(.30 * smoothstep(shut, 10, 85), 0, 0)), 'half.R': dict(rot=(0, shut, 0), loc=(-.30 * smoothstep(shut, 10, 85), 0, 0))}      # shut, there is a back's width between the halves
    for i, n in enumerate(T[1:]):
        k = tow if n[0] == 't' else arm
        P[n] = dict(scale=(1, k[i % 4] if hasattr(k, '__len__') else k, 1))
    return P


m.stance({})
m.move('idle', 96, {0: P_(), 24: P_(1.012, (1.02, .99, 1.0, 1.01), 1.0, sway=.5), 48: P_(1.022, (1.0, 1.02, .99, 1.02), 1.01), 72: P_(1.010, (.99, 1.0, 1.02, 1.0), 1.0, sway=-.5), 96: P_()}, None, (), loop=True, step=3)
K = {0: P_(), 14: P_(.70, .74, .84), 24: P_(.64, .68, .82), 31: P_(1.16, 1.14, 1.05, lean=5), 36: P_(1.10, 1.08, 1.03, lean=4), 46: P_(.97, .98, 1.0, lean=1), 56: P_(1.03, 1.02, 1.0), 76: P_()}
show(K, 'fx_halo', (22, .3, (0, 0, -.8)), (31, 1.0), (36, 1.06), (41, 0))
for i, n in enumerate(LV):                                                   # leaves fly out of the windows
    b = 2 * pi * i / 8; o = A(.95 * cos(b), .1, .85 * sin(b)); st = 29 + i % 4
    show(K, n, (st, .3, (0, .3, -.6), (0, 0, 0)), (st + 4, 1.05, tuple(o + A(0, -1.0, 0)), (0, 45 * i, 0)), (HIT + i % 4 - 1, 1.15, tuple(o * .5 + A(0, -5.0, -1.0)), (14, 45 * i + 200, 0)), (HIT + 1 + i % 4, 0, tuple(A(0, -5.6, -1.1)), (14, 45 * i + 240, 0)))
show(K, 'fx_star', (HIT, .2, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.0, (0, 0, 0), (0, 22, 0)), (HIT + 15, 1.08, (0, 0, 0), (0, 45, 0)), (HIT + 20, 0, (0, 0, 0), (0, 60, 0)))
show(K, 'fx_burst', (HIT, .3), (HIT + 7, 1.0), (HIT + 15, 1.1), (HIT + 20, 0)); show(K, 'fx_ring', (HIT + 1, .2), (HIT + 9, 1.05), (HIT + 14, 1.2), (HIT + 17, 0))
m.move('attack', 76, K, None, (), hit=HIT)
SH = lambda z=.0: P_(.03, .03, .03, .06, 87.5, 90, z)                        # flat, and the book shut over it, its cover to the enemy
K = {0: P_(), 7: P_(.62, .30, .34, .8, 4, 6), 11: P_(.04, .04, .04, .14, 28, 40), 16: SH(), 29: SH(), 33: SH(.03), 40: SH(), 50: SH(), 58: P_(.04, .04, .04, .2, 22, 30), 66: P_(1.06, .72, .80, 1.0, 0, 2), 72: P_(1.02, 1.05, 1.03), 80: P_()}
show(K, 'fx_ward', (13, .3, (0, .2, 0)), (19, 1.0), (29, .97), (33, 1.08), (41, 1.0), (50, 1.0), (56, 0)); show(K, 'fx_pool', (10, .3), (18, 1.0), (50, 1.04), (58, 0))
m.move('defend', 80, K, None, (), guard=(16, 50))
K = {0: P_(.03, .03, .03, .06, 87.5, 90, 3.4), 11: P_(.03, .03, .03, .06, 87.5, 90, .05), 14: P_(.03, .03, .03, .06, 87.5, 88, 0), 20: P_(.03, .03, .03, .06, 84, 70), 30: P_(.03, .03, .03, .9, 0, 0), 38: P_(.45, .03, .72, 1, 0, 0), 47: P_(1.10, (.70, .4, .2, .1), 1.05), 55: P_(.97, (1.10, .98, .8, .62), .98), 63: P_(1.01, (.98, 1.05, 1.06, 1.08), 1.0), 78: P_()}
show(K, 'fx_pool', (11, .3), (22, 1.0), (32, 1.12), (40, 0)); show(K, 'fx_halo', (42, .3, (0, .1, .4)), (54, 1.1, (0, .1, .4)), (64, 1.15, (0, .1, .4)), (70, 0, (0, .1, .4)))
m.move('summon', 78, K, None, ())

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=6, zoom=.88), ao_tint='#2c1a55', soft=0)
