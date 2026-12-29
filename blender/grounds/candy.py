"""Candy: the top of a glazed cake at dusk, with macaron stones, candy canes and a palace of chocolate, cream and sugar glass above a sea of syrup."""
from ground import *


def striped(a, b, pts, r, rows=22, pitch=4.2, n=12):
    """A stick wound in two colours: every ring is turned a little further than the last, so the stripes are true edges and stay sharp. a, b: the shapes of the two colours."""
    p = np.array(pts, float); t = np.linspace(0, len(p) - 1, 400); i = np.clip(t.astype(int), 0, len(p) - 2); f = (t - i)[:, None]; g = lambda k: p[np.clip(i + k, 0, len(p) - 1)]
    p = 0.5 * (2 * g(0) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f ** 2 + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * f ** 3); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = np.linspace(0, l[-1], rows)
    q = Geo(); q.tube(np.stack([np.interp(u, l, p[:, k]) for k in range(3)], -1), r, n, twist=T * l[-1] / (rows - 1) / pitch)
    for g in (a, b): g.base = len(g.v); g.v += q.v
    for f in q.f: g = a if (min(f) % n if len(f) == 4 and max(f) % n - min(f) % n == 1 else n - 1) % 6 < 3 else b; g.f.append(tuple(g.base + k for k in f))


def drip(g, x, y, z, r, seed, n=48, deep=0.9, thick=0.12):
    """Glaze that runs down over the edge of a round tier whose upper rim is at height z."""
    a = np.linspace(0, T, n, endpoint=False); k = 0.35 + 0.65 * np.clip(0.5 + 0.9 * noise(np.stack([np.cos(a) * 2.6 + seed, np.sin(a) * 2.6, a * 0 + seed], -1).astype(np.float32), seed), 0, 1) ** 1.5; k = np.where(np.arange(n) % 3 == 0, k, k * 0.45)
    ring = lambda R, h: np.stack([x + R * np.cos(a), y + R * np.sin(a), z + h], -1); o = a * 0
    g.grid([ring(r * 0.9, o + 0.12), ring(r + thick, o - 0.04), ring(r + thick * 1.6, -deep * k), ring(r - 0.02, -deep * k - 0.12)][::-1], (False, True), (False, True))


def dollops(g, x, y, z, r, n, k, near=True):
    """Piped cream along a rim: single dabs, far away one wavy rope."""
    if near:
        for i in range(n): a = i * T / n; g.lathe([(1.0 * k, 0), (0.8 * k, 0.6 * k), (0.02, 1.6 * k)], (x + r * math.cos(a), y + r * math.sin(a), z), 6)
    else: a = np.linspace(0, T, n * 2, endpoint=False); w = np.where(np.arange(n * 2) % 2 == 0, 1.0, 0.55) * k; g.grid([np.stack([x + (r + c * w) * np.cos(a), y + (r + c * w) * np.sin(a), z + h * w], -1) for c, h in ((0.9, 0), (0.7, 0.9), (0, 1.5), (-0.8, 0.5))], (False, True))


def pane(g, x, y, z, a, w, h):
    """A lit window with a round head, turned to a."""
    P = [(-w, 0), (w, 0), (w, h * 0.6), (w * 0.7, h * 0.87), (0, h), (-w * 0.7, h * 0.87), (-w, h * 0.6)]; k = len(g.v); g.v += [(x - math.sin(a) * u, y + math.cos(a) * u, z + v) for u, v in P] + [(x + 0.1 * math.cos(a), y + 0.1 * math.sin(a), z + h * 0.45)]; g.f += [(k + i, k + (i + 1) % 7, k + 7) for i in range(7)]


def macaron(shell, cream, x, y, z, r, turn=0.0, tilt=0.0, n=12):
    """Two smooth shells with a ruffled foot, cream between them. tilt: how far it leans back, 0 lies flat."""
    h = r * 0.82; P = [(0.93, 0.0), (1.0, 0.16), (0.95, 0.34), (1.0, 0.42)]; Q = [(1.0, 0.58), (0.95, 0.66), (1.0, 0.82), (0.84, 0.97), (0.02, 1.04)]; c, s = math.cos(tilt), math.sin(tilt); cw, sw = math.cos(turn), math.sin(turn)
    for g, pr in ((shell, P), (cream, [(0.89, 0.4), (0.89, 0.6)]), (shell, Q)):
        k = len(g.v); g.lathe([(r * a, h * b) for a, b in pr], (0, 0, 0), n); v = np.array(g.v[k:]); v[:, 2] -= h / 2; v = np.stack([v[:, 0] * c + v[:, 2] * s, v[:, 1], v[:, 2] * c - v[:, 0] * s], -1); lift = (r * abs(s) + h / 2 * c)
        g.v[k:] = [(x + p[0] * cw - p[1] * sw, y + p[0] * sw + p[1] * cw, z + p[2] + lift) for p in v]


def lolly(a, b, stick, x, y, z, h, r, face, n=18, m=6, wind=1.35):
    """A great flat lollipop with a spiral in two colours."""
    ux, uy, fx, fy = -math.sin(face), math.cos(face), math.cos(face), math.sin(face); stick.tube([(x, y, z), (x, y, z + h)], 0.11 * r + 0.05, 8); c = (x, y, z + h + r * 0.92)
    for sd in (-1, 1):
        q = np.zeros((m + 1, n, 3))
        for i in range(m + 1):
            u = i / m; t = np.arange(n) * T / n + sd * u * wind * T / 2; w = sd * r * 0.2 * math.sqrt(max(0, 1 - u ** 2.6)); q[i] = np.stack([c[0] + ux * np.cos(t) * r * u + fx * w, c[1] + uy * np.cos(t) * r * u + fy * w, c[2] + np.sin(t) * r * u], -1)
        for g, o in ((a, 0), (b, 1)):
            k = len(g.v); g.v += [tuple(p) for p in q.reshape(-1, 3)]
            for i in range(m):
                for j in range(n):
                    if (j * 6 // n * 1 + o) % 2 == 0: f = (k + i * n + j, k + i * n + (j + 1) % n, k + (i + 1) * n + (j + 1) % n, k + (i + 1) * n + j); g.f.append(f[::-1] if sd > 0 else f)


def tiers(G, M, x, y, z, layers, seed, dome=None, windows=7, near=True):
    """A cake as a building: layers (radius, height) from below, each with glaze, cream on its rim and lit windows; on top a dome of sugar glass or cream with a cherry."""
    for i, (r, h) in enumerate(layers):
        body = M['sponge'] if i % 2 else M['choc']; n = 32 if r > 4 and near else 16; body.lathe([(r * 1.03, 0), (r, h * 0.08), (r, h)], (x, y, z), n); M['cream'].lathe([(r * 1.0, h * 0.44), (r * 1.035, h * 0.46), (r * 1.035, h * 0.52), (r * 1.0, h * 0.54)], (x, y, z), n)
        drip(M['glaze'], x, y, z + h, r, seed + i * 3, max(18, int(r * (9 if near else 6)) // 3 * 3), min(h * 0.42, 1.5), 0.05 * r ** 0.5 + 0.04); dollops(M['cream'], x, y, z + h + 0.1, r * 0.93, max(8, int(r * 5.2)) if near else 12, min(0.42, r * 0.12), near); f = math.atan2(-y, -x); m = windows if r > 3 else 3
        for j in range(m): a = f + (j - m // 2) * (0.36 if r > 3 else 0.6); pane(M['light'], x + r * 1.004 * math.cos(a), y + r * 1.004 * math.sin(a), z + h * 0.13, a, min(r * 0.075, 0.36), min(h * 0.27, 1.7))
        z += h + 0.1
    r = layers[-1][0] * 0.72
    if dome:
        pr = [(r * 0.98, 0), (r * 1.08, r * 0.3), (r * 1.0, r * 0.68), (r * 0.76, r * 1.04), (r * 0.42, r * 1.3), (r * 0.12, r * 1.44)]; M['glass'].lathe(pr, (x, y, z), 24 if r > 3 else 14); k = 12 if r > 3 else 7
        for i in range(k): a = i * T / k; M['cream'].tube([(x + q * 1.015 * math.cos(a), y + q * 1.015 * math.sin(a), z + v) for q, v in pr], r * 0.035, 3)
        z += r * 1.36; r *= 0.2
    M['cream'].lathe([(r * 1.6, 0), (r * 1.6, r * 0.6), (r * 0.7, r * 1.7), (0.02, r * 2.3)], (x, y, z), 9); M['cherry'].lathe([(0.02, -r), (r * 0.8, -r * 0.7), (r * 1.1, 0), (r * 0.8, r * 0.75), (0.02, r)], (x, y, z + r * 2.9), 9)


def build(G):
    k = Sky(); k.fade((-1, '#2a1018'), (-0.12, '#5a2c40'), (0.0, '#f4b4a4', 1.1), (0.08, '#c87c94'), (0.24, '#74466f'), (0.5, '#33224a'), (1, '#150e28')); k.light((-17, 12, 9), '#ffeef0', 3.0, 0.6, 5, 9); k.clouds('#ffd0d4', '#8a4a72', 0.58, 1.7, 0.0, 0.72, 21, 3); k.hills('#6a3c50', 7, -4, 1.4, haze='#c88896', sharp=0); G.panorama(k, 0.85)
    G.sun((-5, -11, 17), '#fff0e6', 3.3); G.haze = ('#8a5668', 0.5); G.calm = 0.5; G.tone = 0.058; G.lift = dict(floor=(0.03, 0.6), land=(0.06, 0.6), prop=(0.05, 0.62)); rnd = G.rnd
    choc, slab, icing, sponge, glaze, glass, light = stone('choc', '#5c3426', '#44241a', 0.2, 0.5, 0.04, cracks=0), stone('slab', '#6a4c40', '#523a32', 0.22, 0.7, 0.05, cracks=0), plain('icing', '#fbeadc', 0, 0.35), stone('sponge', '#e8c08c', '#d4a670', 0.8, 1.2, 0.1, cracks=0), plain('glaze', '#e0608e', 0, 0.1), plain('sugarglass', '#ff9cc0', 0, 0.1, glow=0.16), plain('light', '#ffdca8', glow=1.0)
    red, white, cherry, gold = plain('candyred', '#d8284c', 0, 0.12), plain('candywhite', '#fff2ea', 0, 0.16), plain('cherry', '#c01834', 0, 0.08), plain('gold', '#f0c078', 0.8, 0.28)
    pastel = [plain('mint', '#a4dcb8', 0, 0.4), plain('rose', '#f4a0b8', 0, 0.4), plain('lilac', '#c0a4e0', 0, 0.4), plain('vanilla', '#f8dfa0', 0, 0.4)]
    # The field is a slab of dark chocolate in squares, its lines are piped icing; a doily of sugar runs round it.
    a = np.linspace(0, T, 144, endpoint=False) + 1e-4; P = (13.9 + 1.1 * np.abs(np.sin(a * 9)) ** 0.62)[:, None] * np.stack([np.cos(a), np.sin(a)], -1)
    G.floor(slab, MID('panel', '#5e5654', '#504846'), icing, star=9, layout='diamond', step=1.5, shape=P, rim=False); m = Geo(); lace = lambda r, h, n, w: m.band([polar(r + h * abs(math.sin(t * n / 2)) + w, t)[:2] for t in np.linspace(0, T, n * 8, endpoint=False)], [polar(r + h * abs(math.sin(t * n / 2)) - w, t)[:2] for t in np.linspace(0, T, n * 8, endpoint=False)], -0.1, 0.02, 0.005)
    lace(11.35, 0.5, 36, 0.035); lace(12.35, 0.7, 36, 0.045); [m.band(circle(r + w, 160), circle(r - w, 160), -0.1, 0.02, 0.005) for r, w in ((11.15, 0.06), (12.12, 0.04))]
    for i in range(36): m.band(circle(0.13, 10, *polar(11.6, (i + 0.5) * T / 36)[:2]), circle(0.03, 10, *polar(11.6, (i + 0.5) * T / 36)[:2]), -0.1, 0.02, 0.004); m.band(circle(0.09, 10, *polar(12.62, (i + 0.5) * T / 36)[:2]), circle(0.02, 10, *polar(12.62, (i + 0.5) * T / 36)[:2]), -0.1, 0.02, 0.004)
    G.add(m, icing, 'floor', ink=True); G.edge(choc, icing, 3.0, 3, 0.42); g = Geo()  # the glaze that runs over the rim
    Q = inset(P, -0.1); u = Q / np.linalg.norm(Q, axis=1, keepdims=True); g.grid([[(*(Q[i] + u[i] * 0.3 * math.cos(t)), -0.14 + 0.2 * math.sin(t)) for t in np.linspace(0, T, 5, endpoint=False)] for i in range(0, len(Q))], (True, True))
    for i in range(3, len(Q), 5): n = rnd.uniform(0.5, 2.3); q = Q[i] + u[i] * 0.2; w = rnd.uniform(0.8, 1.25); g.tube([(*q, -0.1), (*(q + u[i] * 0.08), -0.1 - n * 0.55), (*(q + u[i] * 0.07), -0.12 - n), (*(q + u[i] * 0.06), -0.3 - n)], np.array([0.26, 0.18, 0.23, 0.05]) * w, 6)
    G.add(g, glaze, sharp=80); q = Geo(); q.lathe([(4, -12), (6.5, -8.6), (11, -5.4), (13.4, -3.6), (14.6, -2.9)], (0, 0, 0), 36, lambda t, h: 1 + 0.05 * np.abs(np.sin(t * 9))); G.add(q, choc)
    G.ground(liquid('syrup', '#6a2038', '#ffa8b4', 0.15, 0.06, 0.5, 0.3, 0.1), lambda x, y, r, a: -7.5 + 0.7 * swell(x, y, 0.16), r0=5)
    # Macarons stand in every lobe of the rim like a low wall.
    shells, cream = [Geo() for _ in pastel], Geo()
    for i in range(18):
        t = (i + 0.5) * T / 18; x, y, _ = polar(13.75, t); macaron(shells[i % 4], cream, x, y, 0, 0.66, t)
        if y > -9: macaron(shells[(i + 2) % 4], cream, *polar(13.7, t)[:2], 0.54, 0.5, t)
    for i, (x, y, r, z) in enumerate([(-20, 12, 2.6, -7.8), (20.5, 11, 2.8, -7.8), (-19.5, -8, 2.4, -7.8), (20, -9, 2.5, -7.8), (-28, 2, 3.4, -7.8), (28.5, -1, 3.2, -7.8), (-13, -30, 3.4, -7.8), (15, -31, 3.6, -7.8), (-24, 20, 3.0, -7.8), (25, 20, 3.2, -7.8)]):  # and lie in stacks in the syrup
        for j in range(2 + i % 2): macaron(shells[(i + j) % 4], cream, x + 0.25 * math.sin(j * 2 + i), y + 0.25 * math.cos(j * 3 + i), z + j * r * 0.8, r * (1 - 0.06 * j), j * 1.0, 0.05 * math.sin(i + j), 14)
    for q, mt in zip(shells, pastel): G.add(q, mt, sharp=70)
    # Candy canes all round, bowing outwards; great lollipops between them.
    c1, c2 = Geo(), Geo()
    for t in (0.1, 0.46, 0.82, 2.32, 2.68, 3.04): x, y, _ = polar(16.6, t); o = np.array([math.cos(t), math.sin(t), 0]); b = np.array([x, y, -4.0]); striped(c1, c2, [b, b + [0, 0, 4], b + [0, 0, 8.6], b + [0, 0, 10.4] + o * 0.35, b + [0, 0, 11.3] + o * 1.6, b + [0, 0, 10.7] + o * 2.9, b + [0, 0, 9.3] + o * 3.2], 0.46, 22, 2.9)
    for x, y, h, d in [(*far(t, r), h, t) for t, r, h in ((3.55, 30, 12), (4.15, 35, 15), (5.3, 35, 15), (5.88, 30, 12), (0.28, 31, 13), (2.86, 31, 13))]: o = np.array([math.cos(d), math.sin(d), 0]); b = np.array([x, y, -8.0]); striped(c1, c2, [b, b + [0, 0, h * 0.6], b + [0, 0, h], b + [0, 0, h + 2.4] + o * 0.8, b + [0, 0, h + 3.4] + o * 2.8, b + [0, 0, h + 2.2] + o * 4.8, b + [0, 0, h] + o * 5.2], 0.9, 18, 5.4)
    st, l1, l2 = Geo(), Geo(), Geo()
    for i, (x, y, z, h, r) in enumerate([(-15.8, 11.4, -3.4, 7.4, 1.7), (15.8, 11.4, -3.4, 7.4, 1.7), (-19, -3.5, -7.5, 9.5, 2.0), (19, -3.5, -7.5, 9.5, 2.0), (-22.5, 7.5, -7.5, 13, 2.4), (22.5, 7.5, -7.5, 13, 2.4), (-9, -31.5, -7.5, 12, 3.0), (9.5, -31.5, -7.5, 14, 3.0), (-27, -13, -7.5, 11, 2.6), (27, -13, -7.5, 11, 2.6)]): lolly(l1 if i % 4 < 2 else c1, l2 if i % 4 < 2 else c2, st, x, y, z, h, r, math.atan2(-y, -x))
    G.add(c1, red, sharp=60, turn=False); G.add(c2, white, sharp=60, turn=False); G.add(l1, plain('berry', '#d4589c', 0, 0.12), sharp=60, turn=False); G.add(l2, plain('cream2', '#ffe4f0', 0, 0.16), sharp=60, turn=False); G.add(st, white)
    # The palace: a great cake with a dome of sugar glass, two lesser ones, and more in the haze.
    M = {n: Geo() for n in ('sponge', 'choc', 'cream', 'glaze', 'light', 'glass', 'cherry')}; tiers(G, M, 0, 30, -4, [(8.6, 5.6), (6.6, 4.6), (4.7, 3.6)], 3, True); [tiers(G, M, sg * 13.4, 27.4, -6, [(4.0, 6.5), (3.0, 4.2), (2.0, 2.6)], 5 + sg, True, 5, False) for sg in (-1, 1)]
    for i, (x, y, r, h) in enumerate([(*far(t, r), w, h) for t, r, w, h in ((0.52, 37, 4.4, 9), (2.6, 37, 4.4, 10), (3.86, 40, 5.4, 9), (4.7, 42, 6.4, 11), (5.62, 40, 5.4, 9))]): tiers(G, M, x, y, -8, [(r, h * 0.85), (r * 0.7, h * 0.6)], 11 + i, i % 2 == 0, 5, False)
    arches(G, choc, icing, [(0, 20.6, T / 4)], 6.0, 8.0, -3, 0.6); M['cherry'].blob((0, 20.6, 6.1), (0.8, 0.8, 0.8), 1, 0.02, 6)
    for n, mt in dict(sponge=sponge, choc=choc, cream=icing, glaze=glaze, light=light, glass=glass, cherry=cherry).items(): G.add(M[n], mt, sharp=60, turn=n != 'light')
    G.add(cream, icing); b = Geo()  # bars of chocolate that rise from the syrup
    for x, y, h, w, t, l in ((-24, 13.5, 13, 5, 0.5, 0.1), (24.5, 14, 12, 5, -0.5, -0.12), (-33, -8, 15, 6, 0.2, 0.08), (33, -9, 16, 6, -0.3, -0.1), (0, -40, 14, 7, 0, 0.1)):
        a_ = math.atan2(-y, -x); b.box((x, y, -9), (1.1, w, h), a_, 0.12)
        for i in range(3):
            for j in range(int(h / 2.1)): f = (i - 1) * w / 3.15; b.grid([[(x + d * math.cos(a_) - (f + u * k) * math.sin(a_), y + d * math.sin(a_) + (f + u * k) * math.cos(a_), -7.9 + j * 2.1 + v * k) for u, v in ((w / 6.8, 0.95), (-w / 6.8, 0.95), (-w / 6.8, -0.95), (w / 6.8, -0.95))][::-1] for d, k in ((0.5, 1), (0.95, 0.72))], (False, True), (False, True))
    G.add(b, choc); falls(G, streaks('sugar', '#d0587c', '#ffd8dc', 0.4, speed=0.6, shine=0.85), [(sg * 7.6, 24.6, 1.4, -7.4, 2.4, -T / 4) for sg in (-1, 1)] + [(*far(t, 33), h, -7.4, w, t + math.pi) for t, h, w in ((3.86, 1.0, 3.4), (5.62, 1.0, 3.4))])
    lanterns(G, gold, light, [polar(12.15, t)[:2] for t in (0.0, 0.87, 2.27, math.pi, -0.87, -2.27)], '#ffd4b8', 60)
    G.info.update(fill=['#f0d0d4', '#6a3844', 0.75], fog=['#7a4a60', 52, 140], shade='#180608', flow=dict(do='water', speed=0.05, far=0.03, glint='#ffe0e4', shine=0.4), specks=dict(n=130, color='#ffe4ea', light=0.9, speed=-0.2, size=0.08, sway=1.0))
