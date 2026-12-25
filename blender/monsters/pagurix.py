"""Pagurix, Wreck Hermit: a hermit crab who lives in the carved stern of an old ship. The lit windows and the balcony look back, the crab leans out of
the arch in front, and its great claw is the door. Every window pane has its own bone and slides behind dark glass when the light goes out.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Monster('pagurix', 'Pagurix, Wreck Hermit', attribute='WATER', type='Wreck Crab', deck='Fish', role='small', accent='#ffcf6b',
            lore='The ship had carried a king, and lay on the reef for a hundred years before anyone moved in. The new tenant keeps the lamps burning, and has never once returned what it was asked to look after.',
            level=3, atk=900, defense=2100, range='melee', reach=3.0)
_add, _wts = m.add, m._weights
m._weights = lambda g: g.w[1] if g.w[0] == 'map' else _wts(g)
B0, B1, B2, B3 = '#123f94', '#1f63c4', '#4a92ea', '#a6d2ff'
IV0, IV1 = '#d8c59a', '#fff6e0'
WOOD0, WOOD1 = '#8a6a48', '#c9a677'
CO0, CO1 = '#b5362f', '#ff7a5c'
LAMP = '#ffc65a'
INK = '#0c2558'


def add(g, *a, **kw):
    g = g.copy()
    if g.mat.startswith('glow'):
        g.col[:, :3] *= .85
    elif g.surf is None and not g.mat.startswith('fx'):
        g.surface('smooth')
    return _add(g, *a, **kw)


def strip(P, N, w, h=None, col=GOLD, mat='metal'):
    """A raised line on a surface: an open half-round strip that sinks its edges into what it lies on."""
    P, N = np.asarray(P, float), np.broadcast_to(np.asarray(N, float), np.shape(P))
    T, S, N = frame_along(P, N); w = np.broadcast_to(np.asarray(w, float), len(P)); h = w * .75 if h is None else np.broadcast_to(np.asarray(h, float), len(P))
    rows = np.stack([P + S * (w * x)[:, None] + N * (h * y)[:, None] for x, y in ((-1, -.35), (-.72, .62), (0, 1), (.72, .62), (1, -.35))], 1)
    k = 5; f = [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(len(P) - 1) for j in range(k - 1)]
    g = Geo(rows.reshape(-1, 3), f, sharp=180)
    a, b, c = (g.v[f[0][q]] for q in range(3))
    if np.cross(b - a, c - a) @ N[0] < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(col).use(mat)


def grid(S, out=None, closed=False):
    """An open sheet from an array of points (rows x columns x 3), facing `out` (a direction or point function)."""
    n, k = S.shape[:2]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    g = Geo(S.reshape(-1, 3), f, sharp=180)
    if out is not None:
        N = g.normals()
        if (N * out(g.v)).sum() < 0:
            g.f = [q[::-1] for q in g.f]
    return g


m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('body', (0, .05, .50), (0, .05, .90), 'root')
m.bone('hull', (0, -.05, .42), (0, .50, .55), 'body')
H = 'hull'

# ---------------------------------------------------------------- the hull: the stern of a ship, its broken end an arch
Y0, YL = -.16, 1.02
_t = [0, .3, .7, 1]
Wd = lambda t: pchip(_t, [.375, .470, .465, .420], t)
Zb = lambda t: pchip(_t, [.30, .20, .27, .45], t)
Zt = lambda t: pchip(_t, [.985, 1.00, 1.10, 1.22], t)


def hull(t, a, off=0.0):
    """t = 0 the arch .. 1 the transom; a round the section, 0 = her left at the middle, pi/2 = deck."""
    t, a, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (t, a, off)))
    c, s = cos(a), sin(a); w, zb, zt = (q(t.ravel()).reshape(t.shape) for q in (Wd, Zb, Zt)); h = (zt - zb) / 2
    up = np.sign(s) * np.abs(s) ** .72
    x = w * np.sign(c) * np.abs(c) ** .44 * (1 - .20 * np.maximum(up, 0) ** 2 - .42 * np.maximum(-up, 0) ** 2.2)
    return np.stack([x + off * c, Y0 + YL * t + .13 * t * t * up, (zb + zt) / 2 + h * up + off * s], -1)


def hn(t, a):
    e = 1e-3; n = np.cross(hull(np.asarray(t) + e, a) - hull(np.asarray(t) - e, a), hull(t, np.asarray(a) + e) - hull(t, np.asarray(a) - e))
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    c = np.stack([cos(a) + 0 * np.asarray(t), 0 * np.asarray(a) + 0 * np.asarray(t), sin(a) + 0 * np.asarray(t)], -1)
    return n * np.sign((n * c).sum(-1, keepdims=True))


t = np.linspace(0, 1, 29); a = np.linspace(0, 2 * pi, 60, endpoint=False)
T2, A2 = np.meshgrid(t, a, indexing='ij')
cen = lambda v: v - np.stack([0 * v[:, 0], v[:, 1], np.full(len(v), .66)], 1)
g = grid(hull(T2, A2), cen, True)
s_, c_ = sin(A2).ravel(), cos(A2).ravel(); tt = T2.ravel()
g.col[:, :3] = ramp([(0, B0), (.45, B1), (1, B1)], np.clip(s_ * .5 + .5, 0, 1))
g.tint(B2, .55 * smoothstep(np.abs(s_ - .10), .30, .12)); g.tint(IV1, .9 * smoothstep(np.abs(s_ + .60), .07, .03))              # a light band at the wale, a white line at the water
deck = smoothstep(s_, .955, .975); g.tint(WOOD1, deck); g.tint(WOOD0, deck * .7 * smoothstep(np.abs(((g.v[:, 0] * 13) % 1) - .5), .40, .47))
add(g.use('bone'), H)
for q_ in (1, -1):                                                       # strakes of planking, and a rope swag below the rail
    for sn, w_, col, mat in ((.52, .012, B0, 'bone'), (.02, .011, B0, 'bone'), (-.36, .011, B0, 'bone'), (.83, .017, GOLD, 'metal'), (-.52, .015, GOLD, 'metal')):
        a0 = math.asin(sn); a0 = a0 if q_ > 0 else pi - a0
        x = np.linspace(.015, .985, 26); add(strip(hull(x, a0), hn(x, a0), w_, col=col, mat=mat), H)
    x = np.linspace(.05, .60, 61); sw = np.abs(sin((x - .05) / .55 * pi * 3)); a0 = np.arcsin(.79 - .19 * sw); a0 = a0 if q_ > 0 else pi - a0      # rope in three swags
    P = hull(x, a0) + hn(x, a0) * .014; g = tube(P, .018, 7, 1, sharp=180); g.paint(IV1); g.tint(IV0, smoothstep(sin(np.concatenate([np.repeat(np.arange(len(g.v) // 7), 7), [0] * 9])[:len(g.v)] * 2.1 + np.arange(len(g.v)) * .9), -.2, .4)); add(g.use('skin'), H)
    for x0 in (.05, .2333, .4167, .60):
        a1 = math.asin(.79); a1 = a1 if q_ > 0 else pi - a1; add(ball((.034, .034, .022), 14, 8).aim(hull(x0, a1) + hn(x0, a1) * .02, hn(x0, a1)).paint(GOLD).use('metal'), H)
# inside: a short lit passage, light enough not to read as a hole
a = np.linspace(0, 2 * pi, 44, endpoint=False)
rows = np.stack([hull(0., a) * k + (hull(0., a).mean(0)) * (1 - k) + A(0, y, 0) for k, y in ((.97, .0), (.90, .10), (.80, .22), (.55, .30), (.0005, .32))])
g = grid(rows, lambda v: -cen(v) + A(0, -.6, 0), True); g.col[:, :3] = ramp([(0, '#4f8fe0'), (.55, '#3f7bd0'), (.92, '#e6a552'), (1, '#ffd98c')], np.repeat(np.linspace(0, 1, 5), 44)); add(g.use('glow:' + LAMP), H)
# the arch: a rolled frame of gold round the opening, ivory blocks between
P = hull(0., np.append(a, a[:1])); N = P - P.mean(0) + A(0, -.10, 0)
g = tube(P + A(0, -.01, 0), .040, 12, 1, cap='none', sharp=180); add(g.paint(GOLD).use('metal'), H)
for i in range(16):
    b = pi * (-.06 + 1.12 * i / 15); p = hull(0., b); n = unit(p - hull(0., a).mean(0)); s2 = .036 if i % 5 else .085
    add(ball((.036, .034, .036) if i % 3 else (.052, .040, .052), 14, 8).aim(p + A(0, -.030, 0) + n * .010, n, FRONT).paint(IV1 if i % 3 else GOLD).use('bone' if i % 3 else 'metal'), H)


# ---- the transom: two rows of lit windows, a balcony between them, a crown of carving
ZM, ZH = float((Zb(1.) + Zt(1.)) / 2), float((Zt(1.) - Zb(1.)) / 2)


def tr(u, z, off=0.0):
    """A point on the transom: u metres to her left, z height."""
    u, z, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (u, z, off)))
    k = (z - ZM) / ZH
    return np.stack([u, Y0 + YL + .13 * k + off + .02 * (1 - (u / .4) ** 2), z - .15 * off], -1)


TN = unit(A(0, 1, -.30 * .9))
a = np.linspace(0, 2 * pi, 60, endpoint=False); rim = hull(1., a)
rows = np.stack([np.where(np.full((60, 1), k < 1), tr(rim[:, 0] * k, ZM + (rim[:, 2] - ZM) * k, .0), rim) for k in (1.0, .985, .70, .35, .01)])
g = grid(rows, lambda v: np.tile(A(0, 1, 0), (len(v), 1)), True); g.grad(B1, B2, 'z'); add(g.use('bone'), H)
P = np.vstack([rim, rim[:1]]); add(tube(P + A(0, .01, 0), .026, 10, 1, cap='none', sharp=180).paint(GOLD).use('metal'), H)
WIN = []


def window(p, n, up, w, h, name):
    """An arched window: gold frame, dark glass, a lit pane in front of it on its own bone, gold bars."""
    n, up = unit(n), unit(up - n * (up @ n)); sd = np.cross(up, n)
    k = np.linspace(0, pi, 11); o = np.vstack([[(w, -h * .5)], np.stack([w * cos(k), h * .32 + w * .95 * sin(k)], 1), [(-w, -h * .5)]])
    L = lambda q, d: p + np.outer(o[:, 0] * q, sd) + np.outer(o[:, 1] * q, up) + n * d
    dark = Geo(np.vstack([L(1, .004), [p + n * .006]]), [(i, (i + 1) % len(o), len(o)) for i in range(len(o))], sharp=180)
    if np.cross(dark.v[1] - dark.v[0], dark.v[-1] - dark.v[0]) @ n < 0:
        dark.f = [f[::-1] for f in dark.f]
    add(dark.paint('#22386e').use('skin'), H)
    b = m.bone(f'win{len(WIN)}', p, p + n * .08, H); WIN.append((b, n.copy(), name))
    lit = dark.copy(); lit.v = np.vstack([L(.97, .012), [p + n * .016]]); q = np.append(np.abs(o[:, 0]) / w * .7 + .3, 0)
    lit.col[:, :3] = ramp([(0, '#fff6cf'), (.6, '#ffd672'), (1, '#f2a23a')], q); add(lit.use('glow:' + LAMP), b)
    Q = np.vstack([L(1.04, .012), L(1.04, .012)[:1]]); add(strip(Q, n, .014, .020), H)
    for x0, x1 in (((0, -h * .5), (0, h * .32 + w * .9)), ((-w, h * .06), (w, h * .06))):
        ln = np.linspace(0, 1, 4); add(strip(p + np.outer(x0[0] + (x1[0] - x0[0]) * ln, sd) + np.outer(x0[1] + (x1[1] - x0[1]) * ln, up) + n * .020, n, .0055, .008), H)


for u in (-.225, -.075, .075, .225):
    window(tr(u, .655), TN, UP, .050, .150, 'low')
for u in (-.17, 0, .17):
    window(tr(u, .985), TN, UP, .055, .150, 'high')
for u in (-.30, -.15, 0, .15, .30):                                      # ivory columns between the windows
    if abs(u) < .29:
        P = tr(np.full(5, u), np.linspace(.555, .775, 5), .014); add(rod(P, np.array([.020, .015, .014, .015, .020]), 9, 3).grad(IV0, IV1).use('bone'), H)
for u in (-.255, -.085, .085, .255):
    P = tr(np.full(5, u), np.linspace(.885, 1.105, 5), .014); add(rod(P, np.array([.020, .015, .014, .015, .020]), 9, 3).grad(IV0, IV1).use('bone'), H)
for z, w_ in ((.535, .33), (.795, .36), (1.125, .315)):                  # cornices
    u = np.linspace(-w_, w_, 16); add(strip(tr(u, z, .006), TN, .017, .022), H)
# the balcony
u = np.linspace(-.345, .345, 23); dp = .115 * np.sqrt(np.maximum(1 - (u / .36) ** 4, 0)); zf = .815
fl = np.stack([np.stack([tr(u, zf)[:, 0], tr(u, zf)[:, 1] + dp * k, np.full(23, z)], 1) for k, z in ((0, zf), (1, zf), (1.06, zf - .012), (1, zf - .030), (.0, zf - .075))])
g = grid(fl, lambda v: np.tile(A(0, .5, .2), (len(v), 1))); g.paint(B2); g.tint(WOOD1, np.repeat([1, 1, 0, 0, 0], 23)); add(g.use('bone'), H)
P = np.stack([u, tr(u, zf)[:, 1] + dp * .95, np.full(23, zf + .092)], 1); add(rod(P, .012, 8, 1).paint(GOLD).use('metal'), H)
P2 = P - A(0, 0, .092); add(strip(P2 + A(0, .008, -.012), (0, 1, 0), .013), H)
for i in range(1, 22, 2):
    add(lathe([(.006, 0), (.011, .016), (.0065, .034), (.010, .060), (.006, .090)], 7, 2, 180).move(*P2[i]).grad(IV0, IV1).use('bone'), H)
# carving under it: two waves that roll towards each other
for q_ in (1, -1):
    b = np.linspace(0, 1, 26); r_ = .062 * (1 - b) ** .7 + .006; an = 2 * pi * 1.15 * b + .4
    add(strip(tr(q_ * (.10 - r_ * cos(an) * 1.0 + .03), .505 - .012 + r_ * sin(an) * .55, .008), TN, .011 * (1.1 - .6 * b)), H)

# ---- deck: rail, hatch, a broken mast, the great stern lamp
for q_ in (1, -1):
    x = np.linspace(.03, 1, 22); a0 = math.asin(.94) if q_ > 0 else pi - math.asin(.94)
    P = hull(x, a0) + np.outer(.085 + .05 * x ** 2, UP); add(rod(P, .017, 9, 1).paint(GOLD).use('metal'), H)
    Q = hull(x, a0); g = grid(np.stack([Q - A(0, 0, .015), P])); g2 = g.copy(); g2.f = [f[::-1] for f in g2.f]; off_ = A(q_ * .008, 0, 0)
    for gg, o in ((g, 1), (g2, -1)):
        if (gg.normals()[:, 0].sum()) * q_ * o < 0:
            gg.f = [f[::-1] for f in gg.f]
        gg.move(*(off_ * o)); gg.grad(B1, B2, 'z'); add(gg.use('bone'), H)
    for i in range(1, 22, 5):
        add(ball(.021, 10, 7).move(*(P[i] + UP * .016)).paint(IV1).use('bone'), H)
TR = [hull(1., x) for x in (math.asin(.94), pi - math.asin(.94))]
u = np.linspace(-1, 1, 21); xt = TR[0][0] * u; base = np.stack([xt, np.full(21, TR[0][1]), TR[0][2] + .02 * (1 - u ** 2)], 1); top = base + np.outer(.135 + .085 * (1 - u ** 2) ** .8 + .018 * cos(u * 3 * pi), UP) + A(0, .035, 0)
for o in (1, -1):                                                        # the taffrail, carved in a curve
    g = grid(np.stack([base - A(0, 0, .03), base * .5 + top * .5, top]) + A(0, .012 * o, 0), lambda v, o=o: np.tile(A(0, o, 0), (len(v), 1))); g.grad(B1, B2, 'z'); add(g.use('bone'), H)
add(rod(top, .020, 10, 1).paint(GOLD).use('metal'), H)
SC = A(0, TR[0][1] + .030, TR[0][2] + .055)                              # a scallop in the middle of it
for i in range(9):
    an = math.radians(-76 + 19 * i); add(petal(SC, A(sin(an), .08, cos(an)), (0, 1, 0), .150 - .012 * abs(i - 4) * .6, .050, -6, bud(9, .1, .4, .75), .020, -.3, 10).paint(GOLD if i % 2 else IV1).use('metal' if i % 2 else 'bone'), H)


def lamp(c, k, bone):
    """A ship's lantern: a lit glass in a gold cage with a small roof; c = its foot."""
    g = lathe([(.030, 0), (.062, .03), (.072, .085), (.058, .135), (.03, .15)], 18, 3, 180).scale(k); g.col[:, :3] = ramp([(0, '#f7a93c'), (.45, '#fff3c2'), (1, '#ffd06a')], g.v[:, 2] / (.15 * k)); add(g.move(*c).use('glow:' + LAMP), bone)
    add(lathe([(0, -.025), (.045, -.022), (.052, .0), (.034, .012), (0, .014)], 18, 2, 180).scale(k).move(*c).paint(GOLD).use('metal'), bone)
    add(lathe([(.078, .135), (.070, .152), (.040, .185), (.014, .205), (.018, .225), (0, .240)], 18, 3, 180).scale(k).move(*c).paint(GOLD).use('metal'), bone)
    for i in range(6):
        an = 2 * pi * i / 6; z = np.linspace(.0, .145, 8); r_ = np.interp(z, [0, .03, .085, .135, .15], [.036, .066, .077, .064, .05])
        add(strip(np.asarray(c) + k * np.stack([r_ * cos(an), r_ * sin(an), z], 1), (cos(an), sin(an), 0), .0062 * k, .008 * k), bone)


add(rod([SC + A(0, .02, .12), SC + A(0, .05, .17), SC + A(0, .045, .20)], [.018, .014, .020], 9, 4).paint(GOLD).use('metal'), H)
lamp(SC + A(0, .045, .225), 1.10, H)
for x0 in (-.18, -.09, 0, .09, .18):
    x = np.linspace(.03, .97, 12); P = hull(x, pi / 2); P[:, 0] = x0; add(strip(P + UP * (.001 - .06 * x0 ** 2), UP, .0065, .004, WOOD0, 'skin'), H)
MB = hull(.36, pi / 2)                                                    # the mast, broken off long ago, with a furled pennant
g = rod([MB - UP * .05, MB + A(.0, .02, .20), MB + A(.02, .05, .40)], [.052, .046, .040], 14, 5).grad(WOOD0, WOOD1); add(g.use('skin'), H)
add(lathe([(.036, 0), (.040, .02), (.020, .055), (0, .062)], 12, 2, 180).aim(MB + A(.02, .05, .395), (.05, .15, 1)).paint(GOLD).use('metal'), H)
for z in (.03, .30):
    add(ring(.054 - z * .03, .013, 20, 7, sharp=180).aim(MB + A(.0, .02, 0) * (z / .2) + UP * z, (.04, .10, 1)).paint(GOLD).use('metal'), H)
PN = m.chain('pen', [MB + A(.02, .05, .34), MB + A(.05, .26, .36), MB + A(.04, .46, .30), MB + A(.07, .64, .33)], H)
q = np.linspace(0, 1, 16); P = spline([MB + A(.02, .04, .33), MB + A(.05, .26, .35), MB + A(.04, .46, .29), MB + A(.07, .66, .32)], 5)
wd = .105 * (1 - .72 * q)
for o in (1, -1):
    rows = np.stack([P + np.outer(wd * k, UP) + A(o * .004, 0, 0) for k in (1, .33, -.33, -1)]); g = grid(rows, lambda v, o=o: np.tile(A(o, 0, 0), (len(v), 1))); k = np.repeat([1, .33, -.33, -1], 16)
    g.paint(B2); g.tint(GOLD, smoothstep(np.abs(k), .5, .3)); add(g.use('cloth'), bones=PN, power=6)
g = hull(.62, pi / 2); add(block((.26, .22, .05), .86, .018, 3).move(*(g + UP * .012)).paint(B1).use('bone', 180), H)
for x in (-.07, 0, .07):
    add(strip(g + np.stack([np.full(5, x), np.linspace(-.085, .085, 5), np.full(5, .040)], 1), UP, .009), H)
# the quarter galleries: a small bay with two windows on each side
for q_ in (1, -1):
    c = hull(.74, .10 if q_ > 0 else pi - .10) + A(-q_ * .02, 0, .04)
    g = ball((.085, .165, .175), 20, 14).move(*c); g.grad(B0, B2, 'z'); add(g.use('bone'), H)
    g = lathe([(.185, 0), (.180, .02), (.115, .085), (.030, .125), (.022, .145), (0, .150)], 22, 3, 180).scale(.50, .96, 1).move(*(c + UP * .115)); add(g.paint(GOLD).use('metal'), H)
    g = lathe([(.16, 0), (.12, -.05), (.03, -.10), (.0, -.12)], 20, 3, 180).scale(.5, .96, 1).move(*(c - UP * .115)); add(g.paint(GOLD).use('metal'), H)
    for dy in (-.075, .075):
        n = unit(A(q_, dy * 2.6, 0)); window(c + A(q_ * .078 * math.sqrt(1 - (dy / .165) ** 2) + q_ * .004, dy, .0), n, UP, .040, .115, 'side')
# shells that settled on the hull
for tq, aq, R in ((.20, .02, .085), (.33, -.30, .060), (.16, pi + .05, .075), (.46, pi + .32, .062)):
    p, n = hull(tq, aq), hn(tq, aq); up = unit(UP - n * n[2])
    for i in range(7):
        an = math.radians(-66 + 22 * i); d = up * cos(an) + np.cross(n, up) * sin(an); add(petal(p - up * R * .4, d, n, R * 1.45, R * .52, 16, bud(8, .1, .35, .75), R * .20, -.5, 9).grad(CO1 if tq in (.20, .46) else IV0, IV1, d).use('bone'), H)

# ---------------------------------------------------------------- the crab
SH0, SH1, SH2 = '#17479f', '#3a80dc', '#8cc0fa'
g = fuse([ball((.255, .30, .165), 24, 14).move(0, -.16, .50), ball((.215, .17, .150), 22, 12).move(0, -.36, .50)], .026, 5, 1500)
g.grad('#dbe7f7', SH1, 'z', .36, .58); add(g.use('skin'), 'body')
m.bone('head', (0, -.40, .55), (0, -.62, .56), 'body')
# a shield over the brow like the visor of a helmet, a second plate behind it
for k, (y, z, L, W, bend) in enumerate(((-.14, .650, .43, .50, 40), (-.28, .635, .40, .46, 62))):
    g = petal((0, y, z), (0, -1, .10), UP, L, W, bend, bud(20, .42, .72, .50), .040, -.36, 28)
    tone(g, [(0, SH0), (.5, SH1), (1, SH2)], '#a9c3e6'); g.tint(GOLD, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .84, 1.0)), .90, .96)); g.tint(SH0, .6 * smoothstep(np.abs(np.abs(g.u) - .42 + .15 * g.t), .05, .02) * g.top * smoothstep(g.t, .95, .8)); add(g.use('bone'), 'head' if k else 'body')
for q_ in (1, -1):                                                       # cheek plates and the mouth behind them
    g = petal((q_ * .165, -.40, .545), (q_ * -.18, -.62, -.62), (q_, -.45, .10), .27, .17, 34, bud(15, .55, .55, .42), .032, -.3, 18); tone(g, [(0, SH0), (1, SH1)], '#a9c3e6'); g.tint(GOLD, smoothstep(np.abs(g.u), .84, .94) * .95); add(g.use('bone'), 'head')
    for k, (dx, L, W) in enumerate(((.050, .190, .080), (.105, .165, .070))):      # jaw plates that close like a visor, dark with a gold edge
        g = petal((q_ * dx, -.525 + .035 * k, .520), (q_ * -.05, -.42, -1), (q_ * .25 * k, -1, 0), L, W, 26, bud(13, .75, .7, .35), .030, -.30, 14); tone(g, [(0, SH1), (.6, SH0), (1, SH0)], SH0); g.tint(GOLD, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .85, 1)), .84, .95)); add(g.use('bone'), 'head')
    # eyes: narrow lit slits under heavy lids on short thick stalks
    e0 = A(q_ * .098, -.50, .600); e1 = A(q_ * .150, -.620, .715)
    m.bone('stalk' + ('L' if q_ > 0 else 'R'), e0, e1, 'head'); st = 'stalk' + ('L' if q_ > 0 else 'R')
    add(rod([e0, (e0 + e1) / 2 + UP * .008, e1], [.034, .028, .040], 14, 5).grad(SH0, SH2, 'z').use('skin'), st)
    n = unit(A(q_ * .16, -1, .06)); upv = unit(UP - n * n[2]); c = e1 + A(q_ * .004, -.012, .012); en = 'eye' + ('L' if q_ > 0 else 'R'); m.bone(en, c, c + upv * .06, st)
    add(ball((.062, .056, .058), 20, 12).aim(c, upv, n).paint(SH0).use('bone'), st)
    add(ball((.056, .016, .034), 20, 7).aim(c + n * .046 - upv * .006, upv, n).paint(INK).use('skin'), st)
    g = ball((.054, .020, .025), 20, 8); g.col[:, :3] = ramp([(0, '#fffbe0'), (.5, LAMP), (1, '#e8862a')], np.hypot(g.v[:, 0] / .054, g.v[:, 2] / .025)); sl = quat((0, -q_ * 20, 0)); g.v = g.v @ np.array(sl.to_matrix()).T; add(g.aim(c + n * .052 - upv * .008, upv, n).use('glow:' + LAMP), en)
    sd = np.cross(upv, n) * (1 if q_ > 0 else 1); k = np.linspace(-1, 1, 14)
    g = petal(c + n * -.062 + upv * .056 - A(q_, 0, 0) * .004, n - upv * .05, upv + A(q_, 0, 0) * .10 - n * .10, .150, .155, 40, bud(12, .15, .75, .55), .024, -.45, 16); tone(g, [(0, SH0), (.6, SH1), (1, SH1)], SH0); g.tint(GOLD, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .86, 1)), .90, .97)); add(g.use('bone'), st)
    # long feelers of coral red, and short ones
    P = [A(q_ * .13, -.52, .545), A(q_ * .27, -.70, .60), A(q_ * .50, -.84, .78), A(q_ * .74, -.80, 1.00), A(q_ * .98, -.62, 1.10)]
    f = spline(P, 8); C = m.chain('fe' + ('L' if q_ > 0 else 'R'), [f[0], f[8], f[18], f[-1]], 'head'); g = tube(P, np.array([.017, .013, .010, .008, .005]), 8, 7, sharp=180); g.grad(CO0, CO1, 'z'); add(g.use('skin'), bones=C, power=6)
    add(rod([(q_ * .03, -.56, .575), (q_ * .06, -.68, .64), (q_ * .09, -.76, .66)], [.011, .009, .004], 7, 5).grad(CO0, CO1, 'y').use('skin'), 'head')

# ---- legs: hip, knee and foot; two shells and a dark tip each
LEGS = {}
for q_, s_ in ((1, 'L'), (-1, 'R')):
    for i, (h, k, f) in enumerate(((A(.185, -.30, .47), A(.56, -.52, .66), A(.80, -.74, .0)), (A(.205, -.19, .47), A(.66, -.22, .70), A(1.00, -.14, .0)), (A(.200, -.10, .45), A(.64, .02, .60), A(.92, .36, .0)))):
        h, k, f = (v * [q_, 1, 1] for v in (h, k, f)); n = f'leg{s_}{i}'; e = f + unit(k - f) * .06
        m.bone(n + 'a', h, k, 'body'); m.bone(n + 'b', k, e, n + 'a'); m.bone(n + 'c', e, f, n + 'b'); LEGS[n] = (f, k, i, q_)
        d = unit(k - h); L = np.linalg.norm(k - h); up = unit(np.cross(np.cross(d, UP), d)); s0 = 1 - .10 * i
        g = rod([h - d * .03, h + d * L * .35 + up * .015, h + d * L * .75 + up * .02, k], np.array([(.042, .05), (.056, .072), (.054, .068), (.040, .046)]) * s0, 16, 6, up=up); g.col[:, :3] = ramp([(0, SH0), (.7, SH1), (1, SH2)], np.clip((g.v - h) @ d / L, 0, 1)); g.tint('#dbe7f7', smoothstep((g.v - h) @ up, .0, -.05)); add(g.use('bone'), n + 'a')
        P = np.array([h + d * L * x + up * z for x, z in ((.12, .062), (.4, .090), (.7, .091), (.93, .062))]); add(strip(spline(P, 4), up, .011), n + 'a')
        add(ball(.050 * s0, 14, 9).move(*k).paint(SH2).use('bone'), n + 'a'); add(ring(.050 * s0, .010, 18, 6, sharp=180).aim(k - d * .035, d).paint(GOLD).use('metal'), n + 'a')
        d2 = unit(f - k); L2 = np.linalg.norm(f - k); o = unit(A(q_, 0, .2) - d2 * (A(q_, 0, .2) @ d2))
        g = rod([k, k + d2 * L2 * .30 + o * .025, k + d2 * L2 * .66 + o * .018, f], np.array([(.036, .036), (.048, .052), (.030, .032), (.009, .009)]) * s0, 16, 6, up=o); x = np.clip((g.v - k) @ d2 / L2, 0, 1); g.col[:, :3] = ramp([(0, SH2), (.35, SH1), (.62, SH0), (.68, IV1), (1, IV0)], x); add(g.use('bone'), n + 'b')


# ---- the claws. Built at the origin: the wrist at 0, pointing to -y, the back up (+z); then set on their bones
def claw(K, big):
    """-> (palm with the fixed finger, moving finger, trim) of size K."""
    n = 26 if big else 18; k_ = 36 if big else 22
    y = np.linspace(0, 1, n); a = np.linspace(0, 2 * pi, k_, endpoint=False)
    w = K * pchip([0, .10, .35, .62, .82, 1], [.10, .24, .43, .40, .24, .03], y); up = K * pchip([0, .10, .35, .55, .66, 1], [.09, .20, .34, .30, .12, .02], y); dn = K * pchip([0, .10, .35, .62, .85, 1], [.09, .20, .30, .27, .17, .02], y); zc = K * (.02 - .10 * smoothstep(y, .5, 1))
    rows = [np.stack([w[i] * np.sign(cos(a)) * np.abs(cos(a)) ** .86, np.full(k_, -K * 1.18 * y[i]), zc[i] + np.where(sin(a) > 0, up[i], dn[i]) * np.sign(sin(a)) * np.abs(sin(a)) ** .92], 1) for i in range(n)]
    p = rings(rows, True); yy = np.clip(-p.v[:, 1] / (K * 1.18), 0, 1); zz = p.v[:, 2] / K
    p.col[:, :3] = ramp([(0, SH2), (.32, SH1), (.6, SH1), (1, SH2)], np.clip(zz / .7 + .5, 0, 1)); p.tint(SH0, .6 * smoothstep(yy, .25, .0)); p.tint(IV1, smoothstep(yy, .84, .95))
    y = np.linspace(0, 1, n); w = K * pchip([0, .15, .5, .8, 1], [.20, .27, .22, .13, .02], y); th = K * pchip([0, .15, .5, .8, 1], [.10, .17, .14, .08, .015], y)
    cy, cz = -K * (.60 + .66 * y), K * (.17 + .15 * sin(pi * y * .9) - .20 * y ** 2.2)
    rows = [np.stack([w[i] * cos(a), np.full(k_, cy[i]) - .25 * th[i] * sin(a) * 0, cz[i] + th[i] * sin(a)], 1) for i in range(n)]
    f = rings(rows, True); x = np.clip((-f.v[:, 1] / K - .60) / .66, 0, 1); f.col[:, :3] = ramp([(0, SH0), (.35, SH1), (.78, SH2), (.86, IV1), (1, IV1)], x)
    return p.use('bone'), f.use('bone')


def palm(K, x, y):
    """Height of the back of the claw at x (share of the width), y (0..1 along)."""
    w = K * pchip([0, .10, .35, .62, .82, 1], [.10, .24, .43, .40, .24, .03], y); up = K * pchip([0, .10, .35, .55, .66, 1], [.09, .20, .34, .30, .12, .02], y); zc = K * (.02 - .10 * smoothstep(y, .5, 1))
    s = np.abs(np.clip(x, -.999, .999)) ** (1 / .86); return np.stack([w * x, -K * 1.18 * y, zc + up * np.sqrt(1 - s ** 2) ** .92], -1)


CLAW = {}
for s_, q_, big, K, sh, el, wr, dr in (('R', -1, True, .66, A(-.20, -.36, .50), A(-.60, -.44, .56), A(-.60, -.74, .46), A(.30, -1, .02)), ('L', 1, False, .27, A(.20, -.38, .49), A(.50, -.54, .50), A(.42, -.76, .42), A(-.35, -1, .10))):
    ce = wr + unit(dr) * .10; m.bone('arm' + s_, sh, el, 'body'); m.bone('fore' + s_, el, wr, 'arm' + s_); m.bone('claw' + s_, wr, wr + unit(dr) * K, 'fore' + s_)
    y_ = -unit(dr); z_ = unit(UP - y_ * y_[2]); R_ = np.stack([np.cross(y_, z_), y_, z_], 1); set_ = lambda g: (setattr(g, 'v', g.v @ R_.T + wr), g)[1]
    hinge = R_ @ (A(0, -.60, .10) * K) + wr; m.bone('pinch' + s_, hinge, hinge + unit(dr) * K * .5, 'claw' + s_)
    CLAW[s_] = dict(R=R_, wr=wr, sh=sh, el=el, K=K)
    p, f = claw(K, big); add(set_(p), 'claw' + s_); add(set_(f), 'pinch' + s_)
    k = .5 if big else .27
    g = rod([sh, sh * .5 + el * .5 + UP * .03, el], np.array([.055, .078, .062]) * (1 if big else .72), 16, 6); g.grad(SH0, SH1, 'z'); add(g.use('bone'), 'arm' + s_)
    g = rod([el, el * .5 + wr * .5 + UP * .015, wr], np.array([.066, .088, .064]) * (1 if big else .68), 16, 6); g.grad('#cfe0f6', SH1, 'z'); add(g.use('bone'), 'fore' + s_)
    add(ball(.074 * (1 if big else .7), 16, 10).move(*el).paint(SH2).use('bone'), 'arm' + s_)
    N_ = lambda P: np.tile(A(0, 0, 1), (len(P), 1)) + np.stack([P[:, 0] / K * 1.8, 0 * P[:, 0], 0 * P[:, 0]], 1)
    for sg in (1, -1):                                                   # gold lines that follow the shell
        y = np.linspace(.10, .56, 20); P = palm(K, sg * .56 * np.sin(np.linspace(.6, 1.45, 20)), y); g = strip(P, N_(P), .012 * K / .6 + .003); add(set_(g), 'claw' + s_)
    for yy in ((.22, .36, .50) if big else (.30,)):                      # bands across the underside, where the raised claw shows it
        th = np.linspace(pi * 1.20, pi * 1.80, 18); y = np.full(18, yy) + .05 * sin(np.linspace(0, pi, 18)); w = K * pchip([0, .10, .35, .62, .82, 1], [.10, .24, .43, .40, .24, .03], y); dn = K * pchip([0, .10, .35, .62, .85, 1], [.09, .20, .30, .27, .17, .02], y)
        P = np.stack([w * np.sign(cos(th)) * np.abs(cos(th)) ** .86, -K * 1.18 * y, K * .02 - dn * np.abs(sin(th)) ** .92], 1); add(set_(strip(P, np.stack([cos(th), 0 * th, sin(th)], 1), .016 * K / .6, .012, GOLD if yy == .36 or not big else IV1, 'metal' if yy == .36 or not big else 'bone')), 'claw' + s_)
    add(set_(ring(.105 * K, .030 * K, 20, 7, sharp=180).aim(A(0, .004, .0), (0, 1, 0)).paint(GOLD).use('metal')), 'claw' + s_)
    if big:                                                              # the door: a carved shield with a ring to knock
        th = np.linspace(.0, 2 * pi, 34); P = palm(K, .30 * cos(th), .335 + .125 * sin(th)); add(set_(strip(P, N_(P), .013)), 'claw' + s_)
        for i in range(7):
            an = math.radians(-72 + 24 * i); P0 = palm(K, np.array([0.]), np.array([.41]))[0] + A(0, 0, .004)
            q = np.linspace(0, 1, 7); P = palm(K, .25 * sin(an) * q, .425 - .165 * cos(an) * q); add(set_(strip(P, N_(P), .0155 * (.35 + .65 * q), .012, IV1 if i % 2 else GOLD, 'bone' if i % 2 else 'metal')), 'claw' + s_)
        P0 = palm(K, np.array([0.]), np.array([.445]))[0]; g = ball((.034, .034, .022), 16, 8); g.col[:, :3] = ramp([(0, '#fffbe0'), (.6, LAMP), (1, '#e8862a')], np.hypot(g.v[:, 0], g.v[:, 1]) / .034); add(set_(g.move(*(P0 + A(0, 0, .012))).use('glow:' + LAMP)), 'claw' + s_); add(set_(ring(.038, .010, 20, 7, sharp=180).move(*(P0 + A(0, 0, .010))).paint(GOLD).use('metal')), 'claw' + s_)
    for i in range(4 if big else 3):                                     # blunt teeth between the fingers
        yy = .70 + .075 * i; r_ = K * (.050 - .006 * i); add(set_(ball((r_, r_, r_ * .9), 12, 8).move(K * .02, -K * 1.18 * yy, K * (.075 - .06 * i * .4)).paint(IV1).use('bone')), 'claw' + s_)

# the lantern that hangs before the arch
AR = hull(0., pi / 2) + A(0, -.03, .02)
add(rod([AR + A(0, .06, .0), AR + A(0, -.03, .13), AR + A(0, -.17, .17), AR + A(0, -.24, .13)], [.020, .017, .014, .012], 9, 6).paint(GOLD).use('metal'), H)
LP = AR + A(0, -.24, .13); m.bone('lamp', LP, LP - UP * .2, H); add(ring(.017, .005, 14, 5, sharp=180).aim(LP - UP * .012, (1, 0, 0)).paint(GOLD).use('metal'), 'lamp'); lamp(LP - UP * .235, .88, 'lamp')

# ---------------------------------------------------------------- movement
LB = {s_: (Vector(CLAW[s_]['sh']), Vector(CLAW[s_]['wr'])) for s_ in 'LR'}
val = lambda K, f: pchip(sorted(K), [K[t] for t in sorted(K)], np.asarray(f, float)) if len(K) > 1 else np.full(np.shape(f), next(iter(K.values())))


def vec(K, f):
    K = {t: np.atleast_1d(np.asarray(v, float)) for t, v in K.items()}
    return np.array([float(val({t: v[i] for t, v in K.items()}, f)) for i in range(len(next(iter(K.values()))))])


REST = dict(R=((0, 0, 0), (0, 0, 0)), L=((0, 0, 0), (0, 0, 0)))


def crawl(L, body, R, Lc, pinchR, pinchL, lights=None, gait=6, tuck=None, loop=False, stalk={0: 0}, shut={0: 0}):
    """body: {frame: (x, y, z, rx, ry, rz)} offsets of the body; R, Lc: {frame: (x, y, z, rx, ry, rz)} of the claws in the body's space, from their rest;
    pinch: degrees the finger opens; lights(i, f): 1 lit .. 0 dark; tuck: {frame: 0..1} legs drawn in under the hull. Feet step by themselves when the body moves."""
    tuck = tuck or {0: 0}
    ground = lambda f: (lambda v: Matrix.Translation((v[0], v[1], 0)) @ Matrix.Rotation(math.radians(v[5]), 4, 'Z'))(vec(body, np.clip(f, 0, L)))
    foot = lambda n, f: ground(f) @ Vector(LEGS[n][0])

    def live(a, f):
        v = vec(body, f); w = sin(2 * pi * f / L * (2 if loop else round(L / 45)))
        Q = quat((v[3], v[4], v[5])); a._set('body', Q, Vector((v[0], v[1], v[2] + .008 * w)))
        a._set('hull', None, Vector((0, -.40 * float(val(shut, f)), 0)))
        C = a.d('body'); tk = float(val(tuck, f))
        for n, (ft, kn, i, q_) in LEGS.items():
            ph = ((i + (q_ > 0)) % 2) * gait / 2; c = (f + ph) / gait; k = math.floor(c); u = c - k
            p0, p1 = foot(n, k * gait - ph + gait * .25), foot(n, (k + 1) * gait - ph + gait * .25)
            st = float(smoothstep(u, .45, 1.0)) if not loop else 0
            d = (p1 - p0).length; T = p0.lerp(p1, st) if not loop else foot(n, 0); T.z += min(.22, d * .8) * math.sin(pi * st) if not loop else 0
            T = T.lerp(C @ Vector((q_ * (.12 + .06 * i), -.34 + .10 * i, .26 + .03 * i)), tk * .9)
            low = Vector((0, 0, 1)); tip = T + (C.to_quaternion() @ Vector(unit(kn - ft))).normalized() * .06
            pole = C.to_quaternion() @ Vector((q_ * .5, 0, 1)).lerp(Vector((q_ * .15, 1, .25)), tk)
            a.reach(n + 'a', n + 'b', n + 'c', tip, pole); a.turn(n + 'c', (Vector(ft) - Vector(ft + unit(kn - ft) * .06)).rotation_difference(T - tip))
        for s_, K, pk in (('R', R, pinchR), ('L', Lc, pinchL)):
            v = vec(K, f); wr = C @ (LB[s_][1] + Vector(v[:3]) + Vector((0, 0, .010 * sin(2 * pi * f / L * (1 if loop else 2) + 1))))
            W = C.to_quaternion() @ quat(tuple(v[3:6])); q_ = -1 if s_ == 'R' else 1
            a.reach('arm' + s_, 'fore' + s_, 'claw' + s_, wr, C.to_quaternion() @ Vector((q_ * 1.0, .1, .35)).lerp(Vector((q_ * .5, .9, -.2)), tk), W)
            a._set('pinch' + s_, Quaternion(Vector(CLAW[s_]['R'][:, 0]), math.radians(-float(val(pk, f)))))
        for i, (b, n, _) in enumerate(WIN):
            x = 1.0 if lights is None else float(np.clip(lights(i, f), 0, 1)); a._set(b, None, Vector(n) * (-.030 * (1 - x)))
        sk = float(val(stalk, f))
        for s_, q_ in (('L', 1), ('R', -1)):
            a._set('stalk' + s_, quat((sk * 38 + 3 * w, q_ * (4 * sin(2 * pi * f / L + q_)), 0)), Vector((0, sk * .06, -sk * .04)))
    return live


SOFT = [dict(bones=['feL1', 'feL2', 'feL3'], w=.34, z=.24, amp=5, phase=0, lag=.8, most=45), dict(bones=['feR1', 'feR2', 'feR3'], w=.34, z=.24, amp=5, phase=1.5, lag=.8, most=45), dict(bones=['lamp'], w=.22, z=.12, amp=4, phase=.6, most=55), dict(bones=PN, w=.40, amp=6, axis=(0, 0, 1), phase=2, lag=1.0, most=50)]


def clip(name, L, keys, live, loop=False, step=2, **ev):
    m.clip(name, L, Act(m, L, keys, live, SOFT, loop, step).done(), loop=loop, **ev)


def blink(K, *fr, shut=.12):
    for f in fr:
        for g_, k in ((f - 3, 1), (f, shut), (f + 4, 1)):
            for e in ('eyeL', 'eyeR'):
                K.setdefault(g_, {})[e] = dict(scale=(1, k, 1))
    return K


Z6 = (0,) * 6
clip('idle', 90, blink({}, 30, 76), crawl(90, {0: Z6, 45: (.012, 0, .012, 1, 1.2, 0)}, {0: Z6, 45: (0, .02, .03, -4, 0, 2)}, {0: Z6, 30: (0, -.02, .03, 0, 0, 6), 60: (0, 0, .0, 0, 0, -4)}, {0: 8, 45: 14}, {0: 8, 22: 22, 30: 6, 38: 22, 46: 8}, loop=True), True, 3)

# ---------------------------------------------------------------- effects
W0, W1, W2 = '#ffffff', '#8fe9ff', '#2b86e6'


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


END = A(.02, -2.86, 0)
fxb('fx_splash', END); add(crown(12, .28, .95, 2, .85).move(*END), 'fx_splash')
fxb('fx_splash2', END); add(crown(15, .62, .50, 5, .65).move(*END), 'fx_splash2')
fxb('fx_star', END); add(star(1.35, 8, .09, W0, LAMP).aim(END + A(0, .1, .25), (0, 1, .9), UP), 'fx_star')
for j in range(3):
    fxb(f'fx_ring{j}', END); add(disc_ring(1.05, .18, 64, W0, W2 if j else LAMP, 1, 0, .03 + .02 * j).move(*END), f'fx_ring{j}')
ARC = A(-.08, -1.68, .62)
cv = crescent(1.0, -40, 118, .32, (W0, W1, W2), 34); cv.v = np.stack([0 * cv.v[:, 0], cv.v[:, 0], cv.v[:, 1]], 1) * 1.22 + ARC; fxb('fx_arc', ARC); add(cv, 'fx_arc')
DR = []
for i in range(9):
    fxb(f'fx_drop{i}', END); an = 2 * pi * i / 9; DR.append(A(cos(an) * (.7 + .2 * (i % 3)), sin(an) * (.7 + .2 * (i % 2)), .75 + .25 * (i % 3)))
    add(ball(.036 + .014 * (i % 3), 10, 6).grad('#7fd4f5', '#ffffff').move(*END).use('fx'), f'fx_drop{i}')
for q_, s_ in ((1, 'L'), (-1, 'R')):                                      # the wash his run throws up on both sides
    fxb('fx_wash' + s_); t = np.linspace(0, 1, 22); rows = []
    for k in np.linspace(0, 1, 8):
        R = .05 + .24 * t ** .8 * (1 - .5 * smoothstep(t, .7, 1)); an = np.radians(-60 + 225 * (1 - k)); rows.append(np.stack([q_ * (.55 + .35 * t ** .7 + R * 1.15 * sin(an)), -.75 + 1.9 * t, np.maximum(R * (.62 - cos(an)), .01)], 1))
    add(water(rows, lambda T_, K: (1 - .55 * K) * np.minimum(1, T_ * 7 + .15) * smoothstep(T_, 1, .7)), 'fx_wash' + s_)
fxb('fx_pool'); add(disc_ring(1.25, .18, 64, W0, W1, 1, 0, .03), 'fx_pool'); add(disc_ring(1.02, .045, 64, LAMP, LAMP, .9, .2, .03), 'fx_pool')
fxb('fx_collar'); add(crown(14, 1.02, .70, 3, .42), 'fx_collar')
for k in range(2):
    fxb(f'fx_sick{k}'); add(crescent(1.30, -75 + 180 * k, 75 + 180 * k, .32, (W0, W1, W2), 30).move(0, 0, .42 + .34 * k), f'fx_sick{k}')
DO = A(0, -.42, .66)                                                      # before the door
fxb('fx_gleam', DO); add(star(1.0, 8, .10, '#fff6cf', LAMP).aim(DO, (0, -1, .35), UP), 'fx_gleam')
fxb('fx_halo', DO); add(disc_ring(.62, .10, 56, '#fff6cf', LAMP, .95, 0).aim(DO, (0, -1, .12), UP), 'fx_halo')
MT = []
for i in range(8):                                                        # sparks of gold that rise from the open house
    fxb(f'fx_mote{i}', DO); an = 2 * pi * i / 8; MT.append(A(cos(an) * .55, -.35 - .18 * (i % 2), .30 + .55 * abs(sin(an * .5)) + .2 * (i % 3))); add(ball(.026, 8, 5).grad('#ffb63a', '#fffbe0').move(*DO).use('fx'), f'fx_mote{i}')

# ---- attack: it runs sideways behind the raised claw and brings it down like a hammer
ATT, HIT = 64, 28
K = blink({}, 54)
show(K, 'fx_arc', (HIT - 4, (1, .6, .6), (0, 0, 0), (-50, 0, 0)), (HIT, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 4, (1, 1.05, 1.05), (0, 0, 0), (10, 0, 0)), (HIT + 8, (.2, 1.1, 1.1), (0, 0, 0), (16, 0, 0)))
for s_ in 'LR':
    show(K, 'fx_wash' + s_, (6, (.8, .5, .1), (0, .1, 0), (0, 0, 0)), (13, (1, 1, 1), (0, -.45, 0)), (20, (1.05, 1.1, 1.1), (0, -1.05, 0)), (27, (1.2, 1, .6), (0, -1.25, 0)), (32, (1.35, .9, .04), (0, -1.3, 0)))
show(K, 'fx_splash', (HIT - 1, .15), (HIT + 4, 1.05), (HIT + 10, (1.35, .9, 1.35)), (HIT + 15, (1.6, .04, 1.6)))
show(K, 'fx_splash2', (HIT + 1, (.5, .3, .5)), (HIT + 6, 1.05), (HIT + 11, (1.45, .6, 1.45)), (HIT + 16, (1.7, .04, 1.7)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 7, 0))
show(K, 'fx_ring0', (HIT, .2), (HIT + 6, 1.1), (HIT + 12, 1.6), (HIT + 14, 0)); show(K, 'fx_ring1', (HIT + 3, .3), (HIT + 10, 1.3), (HIT + 15, 1.6), (HIT + 17, 0)); show(K, 'fx_ring2', (HIT + 6, .3), (HIT + 13, 1.0), (HIT + 17, 1.3), (HIT + 19, 0))
for i, d in enumerate(DR):
    show(K, f'fx_drop{i}', (HIT, .4, (0, 0, .15)), (HIT + 6, 1.2, tuple(d * [.8, .8, 1])), (HIT + 13, 1.0, tuple(d * [1.2, 1.2, .7])), (HIT + 17, .7, tuple(d * [1.35, 1.35, .25])), (HIT + 19, 0, tuple(d * [1.4, 1.4, .1])))
UPR = (.02, .34, .80, -112, 0, 10)
clip('attack', ATT, K, crawl(ATT, {0: Z6, 5: (0, .12, -.05, -4, 0, 34), 9: (0, -.05, .02, -5, 0, 66), 20: (.04, -1.08, .05, -9, 4, 60), 24: (.04, -1.25, .13, -13, 0, 34), HIT: (0, -1.42, -.06, 13, 0, 4), 38: (0, -1.42, -.05, 11, 0, 2), 46: (0, -1.0, 0, 2, 0, -6), 58: (0, -.06, 0, 0, 0, 0), ATT: Z6},
     {0: Z6, 7: (.02, .16, .34, -50, 0, 6), 13: UPR, 23: (.06, .40, .84, -124, 0, 12), HIT: (.34, -.24, .10, 20, 0, 6), 38: (.34, -.24, .11, 18, 0, 6), 48: (.05, .02, .12, -14, 0, 2), 60: Z6},
     {0: Z6, 10: (.04, .16, .16, -30, 0, -10), 24: (.10, .20, .24, -40, 0, -20), HIT: (.10, .12, .02, 10, 0, 10), 40: (.06, .06, .04, 0, 0, 6), 58: Z6}, {0: 8, 12: 34, 23: 38, HIT: 2, 40: 4, 58: 8}, {0: 8, 12: 24, 26: 30, 40: 8}, stalk={0: 0, 12: -.12, HIT: .30, 40: .1, 56: 0}), hit=HIT)

# ---- defend: back into the house, the claw shuts the arch, the lamps in the windows go out one by one
DEF, GA, GB = 72, 15, 50
SHUT = (.61, .06, -.10, -90, 0, 163.3)
ORDER = np.argsort(np.random.default_rng(4).random(len(WIN)))
out_ = lambda i, f, a, b: 1 - float(smoothstep(f, a + 1.5 * ORDER[i], a + 1.5 * ORDER[i] + 2.5)) + float(smoothstep(f, b + .8 * ORDER[i], b + .8 * ORDER[i] + 3))
K = {}
show(K, 'fx_pool', (GA - 6, .3), (GA + 1, 1.02), (28, 1.0), (32, 1.12), (GB, 1.0), (GB + 8, 1.25), (GB + 10, 0))
show(K, 'fx_collar', (GA - 3, (1, .08, 1)), (GA + 4, (1.05, 1.0, 1.05)), (GA + 9, (1.05, .58, 1.05)), (28, (1.05, .56, 1.05)), (32, (1.12, .95, 1.12)), (38, (1.08, .56, 1.08)), (GB, (1.05, .5, 1.05)), (GB + 7, (1.2, .04, 1.2)))
for k in range(2):
    show(K, f'fx_sick{k}', (4, .5, (0, 0, -.2), (0, 0, -160)), (11, 1.0, (0, 0, 0), (0, 0, -40)), (18, 1.05, (0, 0, .1), (0, 0, 70)), (22, 0, (0, 0, .1), (0, 0, 120)))
IN = (0, .40, -.17, 0, 0, 0)
clip('defend', DEF, K, crawl(DEF, {0: Z6, 5: (0, -.02, .05, -3, 0, 0), GA: IN, 27: IN, 31: (0, .46, -.17, -2, 0, 0), 36: IN, GB: IN, 64: Z6}, {0: Z6, 6: (.1, .05, .15, -45, 0, 40), GA: SHUT, GB: SHUT, GB + 7: (.12, -.02, .10, -40, 0, 40), 66: Z6},
     {0: Z6, GA: (-.24, .40, .02, 0, 0, -20), GB: (-.24, .40, .02, 0, 0, -20), 64: Z6}, {0: 8, GA - 2: 0, GB: 0, 62: 8}, {0: 8, GA: 0, GB: 0, 62: 8}, lambda i, f: out_(i, f, 12, GB + 2), tuck={0: 0, 6: 0, GA: 1, GB: 1, 62: 0}, stalk={0: 0, 11: 1, GB: 1, 62: 0}, shut={0: 0, 5: 0, GA: 1, GB: 1, 63: 0}), guard=(GA, GB))

# ---- summon: a dark wreck on the sea floor; one window after another lights up, the door opens, the owner looks out
SUM, OPN = 64, 25
K = {}
show(K, 'fx_pool', (2, .3), (12, .95), (OPN, .9), (OPN + 8, 1.35), (OPN + 14, 1.6), (OPN + 16, 0))
show(K, 'fx_collar', (OPN - 1, (.8, .08, .8)), (OPN + 6, (1.05, 1.2, 1.05)), (OPN + 11, (1.2, .8, 1.2)), (OPN + 18, (1.45, .03, 1.45)))
for k in range(2):
    show(K, f'fx_sick{k}', (3, .6, (0, 0, -.35), (0, 0, 0)), (13, .98, (0, 0, -.2), (0, 0, 150)), (OPN, .92, (0, 0, .1), (0, 0, 290)), (OPN + 6, 1.15, (0, 0, .2), (0, 0, 380)), (OPN + 10, 0, (0, 0, .2), (0, 0, 430)))
show(K, 'fx_gleam', (OPN, .2, (0, .1, 0), (0, 0, 0)), (OPN + 5, 1.15, (0, -.1, .05), (0, 0, 0)), (OPN + 12, 0, (0, -.2, .1), (0, 20, 0)))
show(K, 'fx_halo', (OPN + 1, .3, (0, .1, 0)), (OPN + 8, 1.3, (0, -.2, .05)), (OPN + 13, 1.7, (0, -.35, .1)), (OPN + 15, 0, (0, -.35, .1)))
for i, d in enumerate(MT):
    show(K, f'fx_mote{i}', (OPN + 1, .3, (0, .1, 0)), (OPN + 8, 1.1, tuple(d * .8)), (OPN + 17, .9, tuple(d * 1.2 + A(0, 0, .15))), (OPN + 23, .6, tuple(d * 1.4 + A(0, 0, .3))), (OPN + 25, 0, tuple(d * 1.45 + A(0, 0, .35))))
HI = (-.02, .20, .74, -96, 0, 176)
clip('summon', SUM, K, crawl(SUM, {0: IN, OPN: IN, OPN + 9: (0, -.04, .06, -8, 0, -4), 44: (0, -.02, .04, -6, 0, -3), 58: Z6}, {0: SHUT, OPN - 2: SHUT, OPN + 5: (.22, -.08, .22, -88, 0, 172), OPN + 12: HI, 45: HI, 52: (0, .04, .34, -50, 0, 80), 61: Z6},
     {0: (-.24, .40, .02, 0, 0, -20), OPN: (-.24, .40, .02, 0, 0, -20), OPN + 11: (.16, .06, .06, -18, 0, 12), 45: (.16, .06, .06, -18, 0, 12), 58: Z6}, {0: 0, OPN + 2: 0, OPN + 12: 34, 44: 26, 58: 8}, {0: 0, OPN: 0, OPN + 10: 30, 40: 6, 46: 24, 58: 8},
     lambda i, f: float(smoothstep(f, 5 + 1.5 * ORDER[i], 8 + 1.5 * ORDER[i])), tuck={0: 1, OPN: 1, OPN + 9: 0}, stalk={0: 1, OPN + 3: 1, OPN + 13: -.1, 58: 0}, shut={0: 1, OPN: 1, OPN + 9: 0}))

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=45, yaw=32, pitch=6, zoom=1.14, shift=(-.055, .02)), ao_tint='#14255c', ao=0 if '--draft' in sys.argv else .5, soft=1)
