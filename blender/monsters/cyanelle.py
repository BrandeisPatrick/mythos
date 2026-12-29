"""Cyanelle, Veil of the Current: a dancer of the deep. The glass bell of a jellyfish is her hat, a smooth mask lies under its rim, lights burn
inside. Over blue plate she wears veils and tentacles that float as if under water: each is a ribbon on its own bones (see Veil), light as glass.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _helm_shape

m = Human('cyanelle', 'Cyanelle, Veil of the Current', H=1.78, build='f', attribute='WATER', type='Tide Dancer', deck='Fish', role='small', accent='#ff9bd6',
          lore='Where she has danced the water stays warm for a year, and the wounded wake without a scar. No one has followed the music to its end, for it ends a little deeper than breath.',
          level=4, atk=1600, defense=1500, range='ranged')
m.budget = 120000
U = m.U
B0, B1, B2, B3 = '#123a8c', '#1f63c4', '#4a92ea', '#b4dcff'
P0, P1 = '#d3e2f7', '#ffffff'
SV = '#d6e4f5'
PK, PK2 = '#ff8fd0', '#ffd6ee'
AQ = '#8ff0ff'
SUIT = '#2b4f92'
HC = m.HC
hp = lambda x, y, z: HC + A(x, y, z) * U
mixs = lambda a, b, t: rgb(a) * (1 - t[:, None]) + rgb(b) * t[:, None]
m.hands(left=24, right=24, spread=.5)
m.suit(SUIT, lines=False)


def lens(p, n, r, bone, col=PK, tall=1.0, W=None):
    p, n = np.asarray(p, float), unit(n); R = r * U; up = UP - n * n[2] if abs(n[2]) < .9 else FRONT
    g = ball((R, R * tall, R * .55), 16, 7); g.col[:, :3] = ramp([(0, '#d8408f'), (.5, col), (1, '#ffffff')], .5 + .5 * g.v[:, 1] / (R * tall))
    for q in (ring(R * 1.08, R * .24, 20, 6, sharp=180).scale(1, tall, 1).aim(p + n * R * .05, n, up).paint(SV).use('metal'), g.aim(p, n, up).use('glow:' + col)):
        m.add(q, bone)


def strip(P, N, w, h=None, col=SV, mat='metal'):
    """A raised line on a surface: an open half-round strip whose edges sink into what it lies on."""
    P, N = np.asarray(P, float), np.broadcast_to(np.asarray(N, float), np.shape(P))
    T, S, N = frame_along(P, N); w = np.broadcast_to(np.asarray(w, float), len(P)); h = w * .75 if h is None else np.broadcast_to(np.asarray(h, float), len(P))
    rows = np.stack([P + S * (w * x)[:, None] + N * (h * y)[:, None] for x, y in ((-1, -.35), (-.72, .62), (0, 1), (.72, .62), (1, -.35))], 1)
    f = [(i * 5 + j, i * 5 + j + 1, i * 5 + 6 + j, i * 5 + 5 + j) for i in range(len(P) - 1) for j in range(4)]
    g = Geo(rows.reshape(-1, 3), f, sharp=180); a, b, c = (g.v[f[0][q]] for q in range(3))
    if np.cross(b - a, c - a) @ N[0] < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col).use(mat)


# ---------------------------------------------------------------- the mask, and the lit cap under the glass
F = Form(m, _helm_shape(m, keel=.060, muzzle=.022, wide=.92, brow=.012, top=.50, jaw=.32), 92, 56)
zs = lambda c: 150.4 + .46 * c.ax - .012 * c.ax ** 2
hw = lambda c: .75 + 1.0 * np.exp(-((c.ax - 5.0) / 2.6) ** 2)
F.shell(lambda c: lo(hi(c.z - zs(c) - hw(c), (c.aa - 1.35) * 9), c.z - 140.4 - 1.0 * cos(c.az * 2)), .040, lambda c: ramp([(0, B0), (.5, B1), (1, B2)], (c.z - 142) / 20), None, mat='bone')
F.shell(lambda c: lo(zs(c) - hw(c) - c.z, (1.42 - c.aa) * 9, c.z - 139.2 + .25 * c.ax), .056, lambda c: mixs(P0, P1, smoothstep(c.z, 139, 148)), SV, mat='bone', trim_r=.010)
for k in range(2):
    F.draw([(2.2 + 1.5 * k, 146.2 + .5 * k), (3.0 + 1.5 * k, 144.4 + .5 * k), (4.4 + 1.3 * k, 143.6 + .9 * k)], off=.058, r=.009, col=B2, mirror=True, mat='bone')
g = rings([m.skull(np.linspace(-pi, pi, 36, endpoint=False), e, .010 * U) for e in np.linspace(-1.35, 1.35, 18)], True)
m.add(g.paint('#0a1a40').use('cloth').surface('smooth', 0, 0), 'head')
m.eyes(AQ, x=.195, z=-.050, w=.135, h=.050, slant=.40, F=F, lift=.045)
BC = hp(0, .06, .10)                                                      # the middle of the bell
m.bone('bell', BC, BC + UP * .5 * U, 'head')


def bell(a, k, R=1.22, Hh=.98, lobes=12, dip=.0):
    """The glass: a = round, k = 0 the crown .. 1 the rim, which turns in a little."""
    a, k = np.broadcast_arrays(np.asarray(a, float), np.asarray(k, float))
    th = k * 1.80; r = R * (np.sin(np.minimum(th, pi / 2)) * (1 - .13 * np.maximum(th - pi / 2, 0) / .23))
    z = np.where(th < pi / 2, Hh * np.abs(np.cos(th)) ** .92, -.95 * (th - pi / 2))
    lb = 1 + .030 * np.cos(a * lobes) * k ** 3
    return BC + np.stack([r * lb * sin(a), -r * lb * cos(a) * 1.03, z - .05 * np.cos(a * lobes) * k ** 6 + .16 * k ** 2 * np.cos(a)], -1) * U


a = np.linspace(0, 2 * pi, 60, endpoint=False); ks = np.linspace(.02, 1, 17)
A2, K2 = np.meshgrid(a, ks); S = bell(A2, K2)
f = [(i * 60 + j, i * 60 + (j + 1) % 60, (i + 1) * 60 + (j + 1) % 60, (i + 1) * 60 + j) for i in range(16) for j in range(60)]
k, an = K2.ravel(), A2.ravel()
gl = np.exp(-((an - 5.55) / .30) ** 2 - ((k - .46) / .13) ** 2) + .6 * np.exp(-((an - .95) / .16) ** 2 - ((k - .60) / .12) ** 2)      # two soft lights on the glass
col = ramp([(0, '#dff6ff'), (.45, '#7fc4f5'), (.8, '#5aa4ee'), (1, '#d9f6ff')], k); al = np.clip(.20 + .22 * k ** 2 + .45 * smoothstep(k, .90, 1) + .75 * gl, 0, .95)
g = Geo(S.reshape(-1, 3), f, np.column_stack([col * (1 - np.clip(gl, 0, 1)[:, None]) + np.clip(gl, 0, 1)[:, None], al]), mat='fx', sharp=180); m.add(g, 'bell')
# solid on the glass: fine ribs, a lobed lip with a pearl under every lobe
for i in range(12):
    t = np.linspace(.10, .985, 15); an = np.full(15, 2 * pi * (i + .5) / 12); P = bell(an, t); N = P - (BC - UP * .3 * U); m.add(strip(P, N, U * (.008 + .012 * t), col=B3, mat='bone'), 'bell')
a = np.linspace(0, 2 * pi, 97); P = bell(a, 1.0); g = tube(P, .034 * U, 8, 1, cap='none', sharp=180); m.add(g.paint(P1).use('bone'), 'bell')
P = bell(a, .90, R=1.235); m.add(tube(P, .013 * U, 6, 1, cap='none', sharp=180).paint(PK).use('bone'), 'bell')
for i in range(12):
    an = 2 * pi * (i + .5) / 12; p = bell(an, 1.0) - UP * .045 * U; g = ball((.036 * U, .036 * U, .050 * U), 12, 8).move(*p); g.col[:, :3] = ramp([(0, '#ff6fbf'), (1, '#ffffff')], (g.v[:, 2] - p[2]) / (.1 * U) + .5); m.add(g.use('glow:' + PK), 'bell')
# inside: a cap of blue shell with the four lit rings of a moon jelly
cap = lambda a, k: BC + np.stack([.80 * sin(k * 1.42) * sin(a), -.80 * sin(k * 1.42) * cos(a), .02 + .70 * cos(k * 1.42) + 0 * a], -1) * U
a = np.linspace(0, 2 * pi, 40, endpoint=False); g = rings([cap(a, k) for k in np.linspace(.03, 1, 10)], True); g.grad(B1, B2, 'z'); m.add(g.use('bone'), 'bell')
for i in range(4):
    a0 = 2 * pi * (i + .5) / 4; t = np.linspace(.35, 2 * pi - .35, 24); an = a0 + .52 * sin(t); kk = .60 - .27 * cos(t); P = cap(an, kk); N = P - BC
    m.add(strip(P, N, .052 * U, .045 * U, PK, 'glow:' + PK), 'bell'); m.add(strip(P + (N / np.linalg.norm(N, axis=1, keepdims=True)) * .030 * U, N, .020 * U, .020 * U, '#fff2fa', 'glow:#fff2fa'), 'bell')
g = ball((.13 * U, .13 * U, .07 * U), 16, 8).move(*cap(0., 0.)); g.paint('#fff2fa'); m.add(g.use('glow:' + PK), 'bell')

# ---------------------------------------------------------------- blue plate: few smooth shells
m.gorget((B1, B2), 1, trim=SV, high=140.2, point=3.0)
front = lambda c: 7.4 - 4.4 * smoothstep(c.z, 121, 102) + .8 * smoothstep(c.z, 122, 131) - c.ax
trunk = lambda c: lo(c.z - 93.5 + .60 * np.maximum(9 - c.ax, 0) * (c.y < 0) - .25 * np.maximum(9 - c.ax, 0) * (c.y > 0), 135.5 - c.z, c.trunk + 1)
m.shell(lambda c: lo(trunk(c), hi(-front(c), c.y + 1)), .040, lambda c: ramp([(0, B0), (.55, B1), (1, B2)], (c.z - 93) / 38), SV, mat='bone', relax=16)
m.shell(lambda c: lo(trunk(c), front(c) + 1.1, -c.y + 1), .014, lambda c: ramp([(0, P0), (1, P1)], (c.z - 94) / 32), None, mat='bone', relax=16)
p, nn, w = m.spot(0, 122.6); lens(p + nn * .042 * U, unit(nn + A(0, 0, .12)), .080, 'chest', tall=1.4)
for i, z0 in enumerate((130.0, 123.5, 117.5, 112.0, 107.0)):               # her back is what the player sees: a line of lit pearls between two waves of silver
    p, nn, w = m.spot(0, z0, True); lens(p + nn * .048 * U, nn, .066 - .007 * i, 'chest' if i < 4 else 'spine', tall=1.35)
m.draw([(1.6, 133), (5.4, 127.5), (3.6, 119), (2.2, 111), (2.8, 104.5)], back=True, mirror=True, off=.044, r=.012, col=SV)
m.draw([(7.6, 131), (8.8, 125), (6.6, 117), (4.4, 110)], back=True, mirror=True, off=.044, r=.008, col=B3, mat='bone')
m.shell(lambda c: lo((c.up - .34) * 29, (.86 - c.up) * 29, c.arm + 1.5), .028, lambda c: ramp([(0, B2), (1, B0)], c.up), SV, mat='bone', relax=6, trim_r=.009)
m.shell(lambda c: lo((c.fo - .16) * 24 + 1.6 * cos(np.arctan2(c.x * c.q, c.y)), (1.02 - c.fo) * 24, c.arm), .030, lambda c: ramp([(0, B2), (1, B1)], c.fo), SV, mat='bone', relax=6, trim_r=.009, lift=lambda c: .050 * smoothstep(c.fo, .55, .12))
m.shell(lambda c: lo((c.th - .30) * 40 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 4, (.86 - c.th) * 40, c.leg + 3), .028, lambda c: ramp([(0, B2), (1, B0)], c.th), SV, mat='bone', relax=8, trim_r=.009)
m.shoes(B1, B0, trim=SV)
m.shell(lambda c: lo((c.sh + .08) * 37 + 3.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 2, (.95 - c.sh) * 37, c.leg), .038, lambda c: ramp([(0, B2), (.5, B1), (1, B0)], c.sh), SV, mat='bone', relax=8, trim_r=.010)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'; c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .03, 0, .05) * U
    kn = m.limb('shin' + n_, np.array([-.02]), np.array([0.]), np.array([.052 * U]))[0]; lens(kn, unit(FRONT + UP * .15), .050, 'shin' + n_)
    # shoulders: the small bell of a young jellyfish
    e = unit(A(q_ * .62, -.05, .80)); a = np.linspace(0, 2 * pi, 40, endpoint=False); v = np.linspace(.12, 1.35, 8); R = .46 * U
    rw = lambda x, d: np.stack([(R - d) * sin(x) * cos(a) * (1 + .022 * cos(a * 8) * x), (R - d) * sin(x) * sin(a) * (1 + .022 * cos(a * 8) * x), np.full(40, (R - d) * .78 * cos(x))], 1)
    g = rings([rw(x, 0) for x in v] + [rw(x, .03 * U) for x in v[::-2]], True); g.grad(B1, B2, 'z'); half = lambda q: (setattr(q, 'w', ('map', {'upper' + n_: np.full(len(q.v), .42), 'chest': np.full(len(q.v), .58)}, 0)), m.add(q))      # the cap follows a raised arm only half way
    half(g.aim(c, e, FRONT).use('bone'))
    P = rw(1.35, 0); half(cord(P, P * [1, 1, .3], .020 * U, 1, True, None, SV, 6).aim(c, e, FRONT)); lens(c + e * R * .78, e, .070, 'upper' + n_)
    for q in m.parts[-2:]:
        q.w = ('map', {'upper' + n_: np.full(len(q.v), .42), 'chest': np.full(len(q.v), .58)}, 0)
    # a fin at the ankle like a small wing
    o = m.limb('shin' + n_, np.array([.72]), np.array([1.9]), np.array([.060 * U]))[0]
    for j, (L, up_) in enumerate(((.66, .9), (.46, .35))):
        g = petal(o, A(q_ * .40, .62, up_), A(q_, -.4, 0), L * U, .25 * U, -12, bud(12, .85, .35, .48), .026 * U, -.22, 12); tone(g, [(0, B1), (1, B3)]); m.add(g.use('bone'), 'shin' + n_)
m.belt(100.8, .075, .060, B0, trim=SV, thick=.030)
fp = m.torso(0., 100.8, .12 * U); lens(fp, FRONT, .080, 'hips')


# ---------------------------------------------------------------- veils and tentacles: ribbons of light on bones of their own
class Veil:
    """A ribbon from a point on a body bone. th: which way it leaves (0 front, + her left); L length, out / drop / rise: its free shape in shares of L.
    A clip steers all of them with spread (how far out), swirl (degrees they wind round her) and lift (0 hang .. 1 level)."""
    ALL = []

    def __init__(v, name, bone, p, th, L, W, out, drop, rise, cols, frill=.0, nodes=(0, .30, .58, .82, 1), al=(.85, .35), tent=False, lag=.40, flip=0.0):
        v.name, v.bone, v.p, v.th, v.L, v.out, v.drop, v.rise, v.nodes, v.lag, v.tent, v.flip, v.ph = name, bone, np.asarray(p, float), th, L, out, drop, rise, nodes, lag, tent, flip, len(Veil.ALL) * 2.4
        Veil.ALL.append(v)
        v.M0, v.n = [], []
        for i, r in enumerate(nodes):
            q, M = v.frame(r, 1, 0, 0); v.M0.append(M); v.n.append(m.bone(f'{name}{i}', q, q + M[:, 0] * .1, 'root'))
        nr = 60 if not tent else 26; r = np.linspace(0, 1, nr)
        if tent:
            Q = np.array([v.path(x, 1, 0, 0) for x in r]); g = tube(Q, W * (1 - .80 * r) + .0015, 7, 1, sharp=180); rr = np.concatenate([np.repeat(r, 7), [0] * 8])[:len(g.v)]
            d = np.linalg.norm(g.v[:, None] - Q[None], axis=2); rr = r[d.argmin(1)]; g.col[:, :3] = ramp([(0, cols[0]), (.6, cols[1]), (1, cols[2])], rr); g.col[:, 3] = .95 - .25 * rr; g.use('fx')
        else:
            cu = np.linspace(-1, 1, 9); rows = []
            for x in cu:
                P = np.array([v.frame(y, 1, 0, 0)[0] for y in r]); M = np.array([v.frame(y, 1, 0, 0)[1] for y in r]); w = W * (.30 + .70 * np.sin(pi * np.minimum(r * .62 + .06, 1)) ** .8) * (1 - .75 * smoothstep(r, .72, 1))
                rows.append(P + M[:, :, 1] * (w * x)[:, None] + M[:, :, 2] * (frill * abs(x) ** 2.2 * np.sin(r * 23 + (1.6 if x > 0 else 0)) * np.sin(pi * np.minimum(r * 1.6, 1) / 2 + .0) * (1 - .3 * r) + .10 * w * (x * x - .3))[:, None])
            S = np.stack(rows); f = [(i * nr + j, i * nr + j + 1, (i + 1) * nr + j + 1, (i + 1) * nr + j) for i in range(8) for j in range(nr - 1)]
            rr, uu = np.tile(r, 9), np.repeat(np.abs(cu), nr); c = ramp([(0, cols[0]), (.55, cols[1]), (1, cols[2])], rr); e = smoothstep(uu, .80, 1.0); c = c * (1 - e[:, None]) + rgb('#f2fbff') * e[:, None]
            vein = np.exp(-(uu / .10) ** 2) * .5; c = c * (1 - vein[:, None]) + rgb(cols[2]) * vein[:, None]
            a_ = (al[0] + (al[1] - al[0]) * rr ** 1.2) * (1 - .25 * uu) + .45 * e; g = Geo(S.reshape(-1, 3), f, np.column_stack([c, np.clip(a_ * smoothstep(rr, 1.0, .90) + .0, 0, 1)]), mat='fx', sharp=180)
        fi = np.interp(rr, nodes, np.arange(len(nodes))); Wt = {}
        for i in range(len(nodes)):
            d = np.clip(1 - np.abs(fi - i), 0, 1); Wt[v.n[i]] = .5 * d + .5 * smoothstep(d, 0, 1)
        t = sum(Wt.values()); g.w = ('map', {k: x / t for k, x in Wt.items()}, 0); m.add(g)

    def path(v, r, spread, swirl, lift, base=None):
        d = A(sin(v.th), -cos(v.th), 0); s = math.radians(swirl) * r ** 1.2
        o = d * v.out * spread * r ** .75 + UP * (-v.drop * (1 - lift) * r ** 1.15 + v.rise * r ** 3 + .10 * math.sin(pi * r) * (1 - lift))
        o = A(o[0] * math.cos(s) - o[1] * math.sin(s), o[0] * math.sin(s) + o[1] * math.cos(s), o[2]) * v.L
        return (v.p if base is None else base) + o

    def frame(v, r, *k):
        e = .02; t = unit(v.path(min(r + e, 1), *k) - v.path(max(r - e, 0), *k)); s = math.radians(k[1]) * r; th = v.th + s
        w = A(cos(th), sin(th), 0) * cos(v.flip * r) + UP * sin(v.flip * r); w = unit(w - t * (w @ t))
        return v.path(r, *k), np.stack([t, w, np.cross(t, w)], 1)


for i, (aa, L, W) in enumerate(((.62, 1.45, .66), (1.45, 1.75, .76), (2.45, 1.95, .80))):      # solid fins over the hips, a pale edge on each
    for q_ in (1, -1):
        a1 = aa * q_; o = m.torso(np.array([a1]), 101.3, np.array([.10 * U]))[0]; r_ = A(sin(a1), -cos(a1), 0); nm = f'hf{i}{"L" if q_ > 0 else "R"}'
        m.bone(nm + '0', o, o + (-UP + r_ * .3) * U * L * .6, 'hips'); m._sk.append((nm, [a1 % (2 * pi)], 16)); m.soft.append(dict(bones=[nm + '0'], w=.5, gain=.5, amp=1.6, phase=i, axis=(cos(a1), sin(a1), 0), most=26))
        g = petal(o + UP * .05 * U, -UP + r_ * .50, r_, L * U, W * U, 18, bud(15, .70, .62, .46), .034 * U, -.24, 18); tone(g, [(0, B0), (.4, B1), (1, B2)], P0).tint(B3, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .86, 1)), .82, .96) * g.top * .9)
        u = smoothstep(g.t, .02, .30); g.w = ('map', {'hips': 1 - u, nm + '0': u}, 0); m.add(g.use('bone'))
hipz = lambda th, z, off: m.torso(np.array([th]), z, np.array([off * U]))[0]
DEEP, SKY, ROSE = ('#1f63c4', '#4a9cf0', '#bfeaff'), ('#4a92ea', '#8fd0ff', '#eafaff'), ('#ff8fd0', '#c9a2f5', '#dff2ff')
for i, (th, L, W, out, drop, rise, cols, fr, al) in enumerate((
        (.70, 1.22, .185, .40, .74, .10, DEEP, .022, (.94, .55)), (-.70, 1.22, .185, .40, .74, .10, DEEP, .022, (.94, .55)), (1.50, 1.45, .230, .54, .62, .20, SKY, .026, (.88, .42)), (-1.50, 1.45, .230, .54, .62, .20, SKY, .026, (.88, .42)),
        (2.32, 1.50, .250, .48, .62, .15, DEEP, .026, (.94, .55)), (-2.32, 1.50, .250, .48, .62, .15, DEEP, .026, (.94, .55)), (pi, 1.70, .280, .46, .60, .13, SKY, .030, (.88, .42)))):
    Veil(f'va{i}', 'hips', hipz(th, 100.2, .10), th, L, W, out, drop, rise, cols, fr, al=al)
for i, (q_, L) in enumerate(((1, 1.60), (-1, 1.60))):                    # two ruffled arms of rose light from the shoulders
    Veil(f'vb{i}', 'chest', m.torso(np.array([q_ * 2.5]), 131., np.array([.10 * U]))[0], q_ * 2.35, L, .120, .50, .66, .20, ROSE, .034, al=(.95, .55), flip=.25 * q_)
for i in range(8):                                                       # tentacles from the rim of the bell
    th = (.95 + (2 * pi - 1.9) * i / 7); th = th if th < pi else th - 2 * pi
    Veil(f'tt{i}', 'bell', bell(th, 1.0), th, (.92 if i % 2 else 1.22), .0115, .36, .82, .20, ('#f2fbff', '#9fdcff', PK), nodes=(0, .36, .70, 1), tent=True, lag=.36)


def drift(L, spread={0: 1}, swirl={0: 0}, lift={0: 0}, amp={0: 1}, bellk={0: 1}, loop=False, extra=None):
    """-> live(act, f): lays every ribbon, with a wave that runs down it and a delay that grows towards its end; bellk: width of the bell."""
    st = {}
    val = lambda K, f: float(pchip(sorted(K), [K[t] for t in sorted(K)], float(f))) if len(K) > 1 else next(iter(K.values()))

    def live(a, f):
        bk = val(bellk, f); pu = 1 + .025 * math.sin(2 * pi * f / (45 if not loop else L / 2)); a._set('bell', None, None, (bk * pu, 1 / math.sqrt(bk) / pu, bk * pu))
        sp, sw, li, am = val(spread, f), val(swirl, f), val(lift, f), val(amp, f)
        hq = a.d('hips').to_quaternion(); fw = hq @ Vector((0, -1, 0)); Q = Quaternion((0, 0, 1), math.atan2(fw.x, -fw.y))
        for v in Veil.ALL:
            base = np.array(a.d(v.bone) @ Vector(v.p))
            for i, r in enumerate(v.nodes):
                k = (sp, sw, li) if not v.tent else (1 + (sp - 1) * .6, sw * .7, li * .8)
                p, M = v.frame(r, *k); ph = 2 * pi * f / L * (1 if loop else L / 80) + v.ph - 3.4 * r
                q = p - v.p + (M[:, 2] * math.sin(ph) * .085 + M[:, 1] * math.sin(ph * 1.0 + 1.7) * .055) * am * r ** 1.2 * v.L * .8
                T = Vector(base) + Q @ Vector(q)
                if not loop:
                    key = (v.name, i)
                    if f == 0 or key not in st:
                        st[key] = (T.copy(), Vector((0, 0, 0)))
                    else:
                        pos, vel = st[key]; w = float(1.3 - (v.lag * 2.1) * r ** .8)
                        for _ in range(4):
                            vel = vel + (w * w * (T - pos) - 2 * .70 * w * vel) / 4; pos = pos + vel / 4
                        st[key] = (pos, vel)
                    T = T.lerp(st[key][0], float(smoothstep(L - f, 0, 12)))
                D1 = unit(M[:, 0] - M[:, 2] * math.cos(ph) * .30 * am * r); D2 = unit(M[:, 1] - D1 * (M[:, 1] @ D1)); M1 = np.stack([D1, D2, np.cross(D1, D2)], 1)
                a.put(v.n[i], T, Q @ Matrix((M1 @ v.M0[i].T).tolist()).to_quaternion())
        if extra:
            extra(a, f)
    return live


# ---------------------------------------------------------------- posture: a dancer on the balls of her feet
RZ = lambda t: np.array(Matrix.Rotation(math.radians(t), 3, 'Z'))
AN = float(m.P['ankle'][2])


def pose(turn=0, up=.10, lean=0, side=0, sp=(0, 0, 0), ch=(0, 0, 0), nk=(0, 0, 0), hd=(0, 0, 0), foot=(.05, -.02), toe=42, free=(-.14, .34, .16), ftoe=66, armR=None, armL=None, hips=(0, 0)):
    """Weight on her left foot, heel lifted; the right leg trails with a pointed toe. All places are given facing front and turned by `turn` degrees."""
    R = RZ(turn); p = dict(hips=dict(rot=(lean, side, turn), loc=tuple(R @ A(hips[0], hips[1], 0) + A(0, 0, up))), spine=sp, chest=ch, neck=nk, head=hd, shout=dict(scale=.001))
    m.place(p, 'leg.L', R @ A(foot[0], foot[1], AN + .30 * U * math.sin(math.radians(toe))), R @ A(.15, -1, 0), quat((0, 0, turn)) @ quat((toe, 0, 10)))
    m.place(p, 'leg.R', R @ A(free[0], free[1], AN + free[2]), R @ A(-.45, -1, .1), quat((0, 0, turn)) @ quat((ftoe, 0, -22)))
    for n, k in (('arm.R', armR), ('arm.L', armL)):
        at, pole, rot = k; m.place(p, n, R @ A(*at), R @ A(*pole), quat((0, 0, turn)) @ quat(rot))
    return p


def ready(turn=0, b=0.0):
    """One arm lifted in a curve over the bell, the other low and open."""
    return pose(turn, .085 + .012 * b, 0, -3, (-3, 3, 2), (-5 - 2 * b, 5, 6), (3, -2, -2), (2 + b, -4, -6), armR=((-.47, -.16, 1.80 + .015 * b), (-1, .5, -.1), (0, 48, 14)), armL=((.50, -.24, 1.04 + .02 * b), (.8, .7, -.1), (-14, -16, -16)))


READY = ready(); m.stance(READY)
m.play('idle', 90, {0: READY, 45: ready(0, 1)}, m.blink({}, 34, 78), drift(90, loop=True), loop=True, step=3)

# ---------------------------------------------------------------- effects
W0, W1, W2 = '#ffffff', '#9ff0ff', '#3f97ee'


def fxb(n, p=(0, 0, 0), d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def water(rows, al, foam=.16, c=(W0, W1, W2), closed=False):
    """A sheet of water: rows from its crest (0) to its foot (1); white crisp crest, clear body. al(t, k) -> alpha along t and down k."""
    R = np.asarray(rows, float)
    n, k = R.shape[:2]
    K, T_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k), indexing='ij')
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    cl = ramp([(0, c[0]), (foam, c[0]), (foam + .10, c[1]), (1, c[2])], K.ravel())
    return Geo(R.reshape(-1, 3), f, np.column_stack([cl, np.clip(al(T_.ravel(), K.ravel()), 0, 1)]), mat='fx', sharp=180)


def crown(n, R, H_, seed=0, tilt=.62):
    """A splash about +Z: one ring of water whose lip rises in n rounded tongues, tall and short, and leans outwards."""
    k = n * 9
    a = np.linspace(0, 2 * pi, k, endpoint=False)
    w = np.abs(cos(a * n / 2))
    rnd = np.random.default_rng(seed)
    tall = np.array([.72, 1.0, .62, .9])[(np.round(a * n / (2 * pi)).astype(int)) % 4] * (1 + .10 * np.interp(a, np.linspace(0, 2 * pi, 7), rnd.uniform(-1, 1, 7)))
    h = H_ * (.36 + .64 * tall * w ** 2)
    rows = []
    for q in np.linspace(1, 0, 9):
        z = h * q * (1 - .20 * q ** 3)
        rr = R + h * tilt * q ** 1.8
        rows.append(np.stack([rr * cos(a), rr * sin(a), z], 1))
    return water(rows, lambda T_, K: np.where(K < .14, 1, .82 - .62 * K), .13, closed=True)


MID = A(0, 0, 1.05); END = A(0, -6.2, 1.25)


def halo_ring(R, w, c0, c1, c2, n=72):
    """A ring of light with body: a bright core between two soft sheets, slightly dished."""
    a = np.linspace(0, 2 * pi, n, endpoint=False); rows = [np.stack([r * cos(a), r * sin(a), np.full(n, z)], 1) for r, z in ((R + w, w * .5), (R + w * .28, w * .1), (R, 0), (R - w * .28, w * .1), (R - w, w * .5))]
    g = rings(rows); g.col = np.column_stack([ramp([(0, c1), (.5, c0), (1, c2)], np.repeat(np.linspace(0, 1, 5), n)), np.repeat([0, .75, 1, .75, 0], n)]); return g.use('fx')


fxb('fx_ring', MID); m.add(halo_ring(.92, .20, W0, W1, PK).move(*MID), 'fx_ring')
for k in range(3):                                                       # ribbons that ride on the ring
    an = np.linspace(0, 1.75, 30) + 2 * pi * k / 3; q = np.linspace(0, 1, 30); rows = [np.stack([(.92 + .06 * x) * cos(an), (.92 + .06 * x) * sin(an), .10 * sin(q * 6) + x * .075 * sin(pi * q)], 1) + MID for x in (-1, 0, 1)]
    g = Geo(np.vstack(rows), [(i * 30 + j, i * 30 + j + 1, i * 30 + 31 + j, i * 30 + 30 + j) for i in range(2) for j in range(29)], mat='fx', sharp=180); g.col = np.column_stack([ramp([(0, PK), (.5, '#fff2fa'), (1, W1)], np.repeat([0, .5, 1], 30)), np.repeat([.2, 1, .2], 30) * np.tile(np.sin(pi * q) ** .5, 3)]); m.add(g, 'fx_ring')
for j in range(3):
    fxb(f'fx_wake{j}', MID); m.add(halo_ring(.80, .10, W0, W1, W2, 56).move(*MID), f'fx_wake{j}')
fxb('fx_star', END); m.add(star(1.5, 8, .10, W0, PK).aim(END, (0, 1, .5), UP).move(0, .15, .1), 'fx_star')
for j in range(3):
    fxb(f'fx_hit{j}', END); m.add(disc_ring(.95, .16, 64, W0, PK if j == 1 else W2, 1, 0).aim(END, (0, 1, .3), UP), f'fx_hit{j}')
fxb('fx_bloom', END, (0, 1, .3)); m.add(crown(12, .16, .80, 1, .95).aim(END, (0, 1, .3), UP), 'fx_bloom')
DR = []
for i, d in enumerate(fib(9, .4)):
    fxb(f'fx_drop{i}', END); DR.append(unit(d * [1, .6, 1] + A(0, .3, .3))); m.add(ball(.034 + .014 * (i % 3), 10, 6).grad(PK if i % 2 else '#7fd4f5', '#ffffff').move(*END).use('fx'), f'fx_drop{i}')
fxb('fx_pool'); m.add(disc_ring(1.10, .16, 64, W0, W1, 1, 0, .03), 'fx_pool'); m.add(disc_ring(.88, .045, 64, PK, PK, .9, .2, .03), 'fx_pool')
for k in range(2):
    fxb(f'fx_sick{k}'); m.add(crescent(1.12, -75 + 180 * k, 75 + 180 * k, .28, (W0, W1 if k else PK2, W2 if k else PK), 32).move(0, 0, .55 + .55 * k), f'fx_sick{k}')
# the bell grown to a dome: the same glass, ribs, rim and lit rings
fxb('fx_dome')
dm = lambda a, k: np.stack([1.02 * sin(k * pi / 2) * (1 + .022 * cos(a * 12) * k ** 3) * sin(a), -1.02 * sin(k * pi / 2) * (1 + .022 * cos(a * 12) * k ** 3) * cos(a), .06 + 2.05 * np.abs(cos(k * pi / 2)) ** .9 + 0 * a], -1)
a = np.linspace(0, 2 * pi, 96, endpoint=False); ks = np.linspace(.004, 1, 22); A2, K2 = np.meshgrid(a, ks); g = rings([dm(a, k) for k in ks]); k, an = K2.ravel(), A2.ravel()
rb = smoothstep(np.abs(((an / (2 * pi) * 12 + .5) % 1) - .5), .10, .02) * smoothstep(k, .06, .2); rim_ = smoothstep(k, .93, .99); pkl = np.exp(-((k - .87) / .018) ** 2)
lp = np.exp(-((np.hypot(((an + pi / 4) % (pi / 2) - pi / 4) / .46, (k - .40) / .20) - 1) / .13) ** 2)      # the four lit rings
c = ramp([(0, '#d9f4ff'), (.5, '#6fb8f5'), (1, '#4f9cf0')], k); 
for w, cl in ((rb * .8, '#e6faff'), (np.clip(lp + pkl, 0, 1), '#ff9bd6'), (rim_, '#ffffff')):
    c = c * (1 - w[:, None]) + rgb(cl) * w[:, None]
g.col = np.column_stack([c, np.clip(.20 + .10 * k + .35 * rb + .60 * np.clip(lp + pkl, 0, 1) + .75 * rim_, 0, .97)]); m.add(g.use('fx'), 'fx_dome')
MT = []
for i in range(10):                                                      # small lights that rise and give life back
    an = 2 * pi * i / 10; p = A(.62 * cos(an), .62 * sin(an), .15); MT.append(an); fxb(f'fx_mote{i}', p); m.add(ball(.024 + .010 * (i % 3), 8, 6).grad(PK if i % 2 else '#7dffd0', '#ffffff').move(*p).use('fx'), f'fx_mote{i}')


# ---- attack: one full turn; the veils whip out, a ring of light leaves them and flies
ATT, SPIN0, HIT = 72, 12, 36


def whirl(t, reach_=1.0, low_=0.0):
    """Both arms open, veils level, seen `t` degrees into the turn."""
    return pose(t, .10 - low_, 2, 0, (0, 0, 4), (-4, 0, 6), (0, 0, 0), (0, 0, 8), foot=(.02, .0), toe=48, free=(-.10, .22, .30), ftoe=68, armR=((-.60 * reach_, -.12, 1.42), (-.8, .8, -.2), (0, 10, 24)), armL=((.60 * reach_, -.12, 1.50), (.8, .8, -.2), (0, -14, -24)))


GATHER = pose(-38, -.02, 8, 0, (6, 0, -8), (6, 0, -12), (0, 0, 10), (2, 0, 20), foot=(.06, -.04), toe=16, free=(-.20, .22, .02), ftoe=30, armR=((-.10, -.36, 1.22), (-1, .2, -.4), (0, 0, 50)), armL=((.12, -.34, 1.10), (1, .2, -.4), (0, 0, -50)))
SEND = pose(360, .06, 8, 0, (2, 0, 3), (2, 0, 6), (-2, 0, -3), (-4, 0, -6), foot=(.04, -.22), toe=30, free=(-.16, .42, .22), ftoe=66, armR=((-.24, -.56, 1.46), (-1, .3, -.3), (-60, 0, 10)), armL=((.36, -.48, 1.36), (1, .4, -.3), (-50, 0, -20)))
K = m.blink({}, 60)
show(K, 'fx_ring', (20, (.55, .4, .55), (0, 0, 0), (0, 0, 0)), (25, (1.05, 1, 1.05), (0, 0, .08), (0, 0, 110)), (28, (1.12, 1, 1.12), (0, -.5, .18), (72, 0, 0)), (HIT, (.95, 1, .95), tuple(END - MID), (88, 0, 0)), (HIT + 3, (1.5, .4, 1.5), tuple(END - MID), (90, 0, 0)), (HIT + 6, 0, tuple(END - MID), (90, 0, 0)))
for j in range(3):
    t0 = 29 + 2 * j; at = tuple((END - MID) * (.24 + .24 * j) + A(0, 0, .10)); show(K, f'fx_wake{j}', (t0, .5, at, (84, 0, 0)), (t0 + 5, 1.05, at, (84, 0, 0)), (t0 + 10, 1.4, at, (84, 0, 0)), (t0 + 12, 0, at, (84, 0, 0)))
for k in range(2):
    show(K, f'fx_sick{k}', (SPIN0 + 1, .5, (0, 0, 0), (0, 0, 0)), (SPIN0 + 7, 1.0, (0, 0, .05), (0, 0, 170)), (26, 1.12, (0, 0, .1), (0, 0, 330)), (30, 0, (0, 0, .1), (0, 0, 390)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0)); show(K, 'fx_bloom', (HIT - 1, .15), (HIT + 4, 1.05), (HIT + 9, (1.35, .9, 1.35)), (HIT + 14, (1.6, .04, 1.6)))
for j in range(3):
    show(K, f'fx_hit{j}', (HIT + 2 * j, .2), (HIT + 6 + 2 * j, 1.1), (HIT + 11 + 2 * j, 1.5), (HIT + 13 + 2 * j, 0))
for i, d in enumerate(DR):
    s_ = .7 + .25 * (i % 3); show(K, f'fx_drop{i}', (HIT, .4, (0, 0, 0)), (HIT + 6, 1.2, tuple(d * s_)), (HIT + 14, 1.0, tuple(d * s_ * 1.4 + A(0, 0, .10))), (HIT + 19, .7, tuple(d * s_ * 1.55 + A(0, 0, .05))), (HIT + 21, 0, tuple(d * s_ * 1.6)))
END_ = ready(360)
m.play('attack', ATT, {9: GATHER, 12: GATHER, 16: whirl(70), 20: whirl(180), 24: whirl(285), 28: SEND, 40: SEND, ATT: END_}, K,
       drift(ATT, {0: 1, 10: .75, 16: 1.35, 27: 1.55, 34: 1.2, 56: 1}, {0: 0, 10: 40, 17: -70, 25: -95, 33: 30, 44: -10, 60: 0}, {0: 0, 10: 0, 17: .75, 27: .95, 36: .35, 54: 0}, {0: 1, 15: .5, 26: .5, 40: 1.3, 60: 1}, {0: 1, 10: .92, 18: 1.10, 28: 1.0}), hit=HIT)

# ---- defend: she sinks and folds; the bell comes down over her as a dome of glass
DEF, GA, GB = 68, 15, 48
FOLD = pose(0, -.20, 10, 0, (10, 0, 0), (8, 0, 0), (6, 0, 0), (8, 0, 0), foot=(.10, -.12), toe=10, free=(-.14, .26, .04), ftoe=46, armR=((-.10, -.30, 1.10), (-1, .1, -.5), (-30, 0, 60)), armL=((.10, -.31, 1.06), (1, .1, -.5), (-30, 0, -60)))
BRACE = pose(0, -.25, 13, 0, (12, 0, 0), (9, 0, 0), (6, 0, 0), (6, 0, 0), foot=(.10, -.12), toe=8, free=(-.14, .28, .03), ftoe=46, armR=((-.10, -.28, 1.02), (-1, .1, -.5), (-30, 0, 60)), armL=((.10, -.29, .98), (1, .1, -.5), (-30, 0, -60)))
K = m.blink({}, 29, 58, shut=.35)
show(K, 'fx_dome', (GA - 8, (.30, .24, .30), (0, 0, 1.30), (0, 0, 0)), (GA, (1.03, 1.03, 1.03), (0, 0, 0), (0, 0, 20)), (GA + 4, 1.0, (0, 0, 0), (0, 0, 26)), (28, 1.0, (0, 0, 0), (0, 0, 40)), (32, (1.08, .95, 1.08), (0, 0, 0), (0, 0, 44)), (37, 1.0, (0, 0, 0), (0, 0, 50)), (GB, 1.0, (0, 0, 0), (0, 0, 62)), (GB + 6, (.55, .40, .55), (0, 0, 1.0), (0, 0, 70)), (GB + 9, 0, (0, 0, 1.3), (0, 0, 74)))
show(K, 'fx_pool', (GA - 4, .3), (GA + 1, 1.0), (28, .98), (33, 1.18), (GB, 1.0), (GB + 8, 1.25), (GB + 10, 0))
for i, an in enumerate(MT):
    show(K, f'fx_mote{i}', (GA + 1 + i, .3, (0, 0, 0)), (GA + 8 + i, 1.0, (0, 0, .35)), (GA + 20 + i, .8, (-.1 * cos(an), -.1 * sin(an), 1.0)), (GA + 27 + i, 0, (-.2 * cos(an), -.2 * sin(an), 1.3)))
m.play('defend', DEF, {GA - 2: FOLD, 26: FOLD, 31: BRACE, 37: FOLD, GB: FOLD}, K,
       drift(DEF, {0: 1, 7: 1.3, GA + 2: .66, GB: .66, GB + 10: 1.15, 62: 1}, {0: 0, GA + 2: 55, GB: 65, 62: 0}, {0: 0, 8: .4, GA + 2: 0, GB + 8: .35, 62: 0}, {0: 1, GA: .5, 30: .5, 33: 1.0, GB: .5, 60: 1}, {0: 1, GA: 1.16, 30: 1.14, 33: 1.24, GB: 1.14, 60: 1}), guard=(GA, GB))

# ---- summon: she drifts down like a jellyfish, folded under the bell, opens in half a turn, and the lights rise round her
SUM = 65


def bud_(t, z, open_=0.0):
    return pose(t, z, 12, 0, (14, 0, 0), (12, 0, 0), (8, 0, 0), (12, 0, 0), foot=(.05, -.05), toe=56, free=(-.06, .08, .10), ftoe=60, armR=((-.12, -.27, 1.10 + z * .9), (-1, .1, -.5), (-30, 0, 60)), armL=((.12, -.28, 1.06 + z * .9), (1, .1, -.5), (-30, 0, -60)))


def lifted(p, z):
    """Carry the feet up with the body while she floats."""
    for k in ('leg.L', 'leg.R'):
        t_, po = p['_ik'][k]; W = m._D(p, 'foot' + k[3:]).to_quaternion(); m.place(p, k, (t_[0], t_[1], t_[2] + z), po, W)
    return p


S0, S1 = lifted(bud_(-200, .80), .80), lifted(bud_(-120, .32), .34)
OPEN = pose(0, .13, -4, 0, (-5, 0, 0), (-9, 0, 0), (-2, 0, 0), (-8, 0, 0), foot=(.04, -.02), toe=50, free=(-.12, .32, .22), ftoe=68, armR=((-.52, -.10, 1.80), (-1, .4, .1), (0, 40, 10)), armL=((.52, -.10, 1.80), (1, .4, .1), (0, -40, -10)))
K = {}
for f_, v in ((0, .06), (22, .06), (30, 1.2), (44, 1.05), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_pool', (4, .2, (0, 0, 0), (0, 0, 0)), (16, .80, (0, 0, 0), (0, 0, 120)), (26, .75, (0, 0, 0), (0, 0, 200)), (33, 1.25, (0, 0, 0), (0, 0, 260)), (42, 1.6, (0, 0, 0), (0, 0, 300)), (44, 0))
for k in range(2):
    show(K, f'fx_sick{k}', (16, .4, (0, 0, .5), (0, 0, -60)), (24, .85, (0, 0, .25), (0, 0, 80)), (31, 1.15, (0, 0, .1), (0, 0, 220)), (36, 0, (0, 0, .1), (0, 0, 290)))
show(K, 'fx_ring', (27, (.4, .5, .4), (0, 0, -.15), (0, 0, 0)), (34, (1.15, 1, 1.15), (0, 0, .05), (0, 0, 80)), (41, (1.7, .7, 1.7), (0, 0, .20), (0, 0, 130)), (45, 0, (0, 0, .25), (0, 0, 150)))
for i, an in enumerate(MT):
    t0 = 26 + i; show(K, f'fx_mote{i}', (t0, .3, (0, 0, 0)), (t0 + 7, 1.2, (.12 * cos(an), .12 * sin(an), .55)), (t0 + 17, 1.0, (.05 * cos(an + .8), .05 * sin(an + .8), 1.35)), (t0 + 23, .6, (-.1 * cos(an), -.1 * sin(an), 1.8)), (t0 + 25, 0, (-.1 * cos(an), -.1 * sin(an), 1.95)))
m.play('summon', SUM, {0: S0, 12: lifted(bud_(-160, .50), .52), 23: S1, 34: OPEN, 44: OPEN, SUM: READY}, K,
       drift(SUM, {0: .55, 20: .60, 32: 1.45, 44: 1.2, 58: 1}, {0: 30, 20: 40, 32: -30, 46: 10, 60: 0}, {0: -.10, 18: .55, 24: .35, 33: .85, 45: .25, 58: 0}, {0: .8, 30: .7, 45: 1.3, 60: 1}, {0: .92, 8: 1.12, 14: .92, 23: 1.14, 30: .94, 36: 1.15, 46: 1.0}))

_dress0 = m._dress


def slim(g, share):
    """Thin a plain shell and give every point the weights of the old point next to it."""
    old, W = g.v.copy(), g.w; g.decimate(int(sum(len(f) - 2 for f in g.f) * share)); kd = KDTree(len(old))
    for i, v in enumerate(old):
        kd.insert(v, i)
    kd.balance(); near = [kd.find(v)[1] for v in g.v]; g.w = ('map', {b: np.broadcast_to(w, len(old))[near] for b, w in W[1].items()}, 0)


def _dress():
    n0 = len(m.parts); _dress0()
    for f in m._forms:
        f._dress()
    for g in m.parts[n0:]:
        if g.w[0] == 'map' and g.mat in ('bone', 'skin') and len(g.f) > 500:
            slim(g, .55)


m._dress = _dress
_report0 = m._report


def _report(body, fx):
    """Veils and glass are effect parts on purpose and always visible: the kit's warning about that would fill the json."""
    r = _report0(body, fx); r['_warn'] = [w for w in r['_warn'] if not w.startswith('fx part on bone')]; return r


m._report = _report
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=45, yaw=-28, pitch=4, zoom=1.04, shift=(.0, .015)), ao_tint='#1a2f6e', ao=0 if '--draft' in sys.argv else .5, soft=1)
