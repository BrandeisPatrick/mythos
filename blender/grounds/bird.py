"""Bird, the Cloud Eyrie: a nest as wide as an arena on a needle of rock above the clouds, in the light of a clear morning; other needles all round."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paint import *


def twigs(g, r, n, thick, rnd, z=(0.0, 1.0), at=(0, 0, 0), high=lambda a: 1.0, long=(0.5, 1.0), sides=7, step=9, wide=0.8):
    """A nest: thick boughs that run round and dive over and under each other. high(angle): how high its wall is there."""
    for i in range(n):
        a0, w, k, turn = i * T / n * 3.0 + rnd.uniform(-0.1, 0.1), rnd.uniform(*long), thick * rnd.uniform(0.7, 1.3), rnd.choice((-1, 1)); lev = (i * 0.618) % 1; ph = rnd.uniform(0, T); o = rnd.uniform(-1, 1) * wide; P, R = [], []
        for j in range(step):
            u = j / (step - 1); a = a0 + turn * (u - 0.5) * w; e = abs(2 * u - 1) ** 4; h = high(a); q = r + (o + 0.45 * wide * math.sin(ph + u * 5)) * (1.1 - 0.5 * lev) + e * rnd.uniform(-0.1, 0.9) * thick * 3
            P.append((at[0] + q * math.cos(a), at[1] + q * math.sin(a), at[2] + mix(z[0], z[1], lev) * h + 0.3 * thick * math.sin(ph * 2 + u * 9) + e * thick * (0.4 + 0.9 * lev) * (1 if h > 0.6 else 0.3))); R.append(k * (1 - 0.6 * e))
        g.tube(P, R, sides)


def feather(g, foot, high, wide, face, lean=0.3, bend=0.35):
    """A great feather, stuck upright into the nest; it stirs in the wind."""
    u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, 15)); u = -u; w = wide * np.clip((v - 0.1) / 0.12, 0, 1) ** 0.6 * (1 - 0.35 * v) * np.clip((1.004 - v) / 0.28, 0, 1) ** 0.55 + 0.05; side = u * w + bend * high * v ** 2.2; out = lean * high * v ** 1.8 - 0.16 * w * (1 - np.abs(u))
    c, s = math.cos(face), math.sin(face); z = high * (v - 0.12 * v ** 3) - 0.18 * np.abs(u) * w; P = np.stack([foot[0] - s * side + c * out, foot[1] + c * side + s * out, foot[2] + z], -1); K = np.stack([u, v ** 1.6], -1); g.grid(P, t=K); g.grid((P + [c * 0.05, s * 0.05, 0])[:, ::-1], t=K[:, ::-1])


def needle(g, x, y, r, top, seed, foot=-12, lean=(0, 0), n=22, waist=0.72):
    """A pillar of rock: narrow under its head, wide where the clouds hide it."""
    h = top - foot; prof = [(1.75, 0), (1.42, 0.2), (1.2, 0.36), (1.24, 0.42), (0.98, 0.5), (waist + 0.06, 0.66), (waist, 0.74), (0.86, 0.79), (0.8, 0.87), (0.9, 0.95), (0.86, 0.985), (0.66, 1.004), (0.02, 1.02)]; a = np.linspace(0, T, n, endpoint=False); rows = []
    for k, z in prof: q = r * k * (1 + (0.3 * noise(np.stack([np.cos(a) * 1.3 + seed, np.sin(a) * 1.3, a * 0 + z * 1.6], -1).astype(np.float32), seed) + 0.12 * noise(np.stack([np.cos(a) * 3 + seed, np.sin(a) * 3, a * 0 + z * 5], -1).astype(np.float32), seed)) * (k > 0.1)); rows.append(np.stack([x + q * np.cos(a) + lean[0] * z ** 2, y + q * np.sin(a) + lean[1] * z ** 2, np.full(n, foot + h * z)], -1))
    g.grid(rows, (False, True), (False, True)); return x + lean[0], y + lean[1], top


def egg(g, x, y, z, r, tilt=0.3, turn=0.0, n=18):
    v = np.linspace(0, math.pi, 13); k = len(g.v); g.lathe([(max(r * math.sin(q) * (1 - 0.13 * math.cos(q + math.pi)), 0.005), r * 1.28 * (1 - math.cos(q))) for q in v], (0, 0, 0), n); p = np.array(g.v[k:]); c, s = math.cos(tilt), math.sin(tilt); p[:, 2] -= r * 1.1; p = np.stack([p[:, 0] * c + p[:, 2] * s, p[:, 1], p[:, 2] * c - p[:, 0] * s + r * 1.1], -1); c, s = math.cos(turn), math.sin(turn)
    g.v[k:] = [(x + a * c - b * s, y + a * s + b * c, z + h) for a, b, h in p]


def plume(turn, long=1.02, wide=0.3, n=12):
    """The outline of one curved feather of the sign."""
    P = []
    for sd in (1, -1):
        for i in range(n + 1) if sd > 0 else range(n, -1, -1): u = i / n; w = wide * math.sin(math.pi * min(1, u * 0.93 + 0.05)) ** 0.8 * (0.55 + 0.45 * u) * (1 if sd > 0 else 0.55) + 0.012; a = turn + 1.15 * u ** 1.3; r = 0.14 + long * u * 0.9; P.append((r * math.cos(a) - sd * w * math.cos(a + 0.75 + T / 4) * 0.9, r * math.sin(a) - sd * w * math.sin(a + 0.75 + T / 4) * 0.9))
    return P


def build(G):
    k = Sky(); k.fade((-1, '#6aa8dc'), (-0.1, '#a8d4f0'), (0.0, '#dcecf4', 0.92), (0.07, '#a4d8f4', 0.95), (0.25, '#58aeea', 0.9), (0.55, '#2c7cd0', 0.85), (1, '#1c58a8', 0.8)); k.light((-12, -10, 15), '#fff6dc', 3, 0.35, 4, 8); k.clouds('#f4faff', '#8cbce4', 0.5, 1.5, 0.02, 0.62, 8, 3.2); k.hills('#b4d4ee', 9, -4, 3.2, 4, haze='#e4f0f8', sharp=0, steps=4); G.panorama(k, 0.62); rnd = G.rnd
    G.sun((-9, -8, 16), '#fff2d8', 3.6); G.haze = ('#b4d8f4', 0.32); G.calm = 0.15; G.tone = 0.132; G.lift = dict(floor=(0.075, 0.6), land=(0.1, 0.6), prop=(0.16, 0.55))
    # The floor is wound like a basket: broad flat coils of reed, stitched here and there.
    def coil(t):
        q = t.r / 0.78 + t.angle / T; row = q.floor(); f = (q.fract() - 0.5).abs(); c = t.mix('#a88c5e', '#947a50', t.noise(1.0, t.vec(row * 3.1, t.angle * 3.0, 0.0), 2).ease(0.35, 0.65)); c = t.mix(c, '#5c452f', f.ease(0.36, 0.49) * 0.5); s = t.line(t.angle * 40 / T + row * 0.5, 0.05); return t.mix(c, '#b09a70', s * (1 - f.ease(0.3, 0.42)) * 0.4)
    reed, ivory, ringed = paint('reed', coil, 0.85), plain('ivory', '#e8dcc0', 0, 0.4), plain('sky', '#6cb4dc', 0, 0.4)
    G.floor(reed, MID('panel', '#6a635a', '#5e5850'), ivory, layout='rock', shape=circle(14.3, 96), rim=False); d, m = carve(G, ivory, [plume(T / 4 + i * T / 3) for i in range(3)]); G.add(d, MID('disc', '#4a6474', '#40586a'), 'floor', False); G.add(m, ivory, 'floor', False, ink=True); b = Geo()
    for r, w in ((11.6, 0.09), (11.95, 0.03)): b.band(circle(r + w, 160), circle(r - w, 160), -0.1, 0.02, 0.005)
    G.add(b, ringed, 'floor', ink=True)
    # The wall of the nest, low before the player, high behind the rival.
    bark, straw = wood('bough', '#e6b878', '#bc8450', '#7c4c38'), wood('straw', '#fbe6ac', '#e6c078', '#b88850'); high = lambda a: 0.62 + 0.55 * ease(math.sin(a), -0.75, 0.3) + 0.5 * ease(math.sin(a), 0.55, 1.0); g, s = Drawn(), Drawn()
    twigs(g, 15.0, 60, 0.4, rnd, (-0.9, 1.35), high=high, long=(0.5, 0.95), sides=8, step=10, wide=0.95); twigs(s, 14.6, 34, 0.17, rnd, (-0.1, 1.3), high=high, long=(0.35, 0.7), sides=6, step=8, wide=1.1); q = Drawn(); q.arc(13.95, 16.2, -2.2, 0.28, n=96, ch=0.35); lay(G, q, wood('bed', '#dcb87c', '#c09860', '#94683f'), sharp=80)
    # Feathers of the great ones that sleep here.
    def vane(t):
        w = t.u * 2 - 1; e = w.abs(); barb = t.line(t.v * 17 - e * 2.4 + t.seed, 0.09, 1.5); c = t.mix('#f2f8fc', '#a4daf8', t.v.ease(0.2, 0.62)); c = t.mix(c, '#4ea6e2', (t.v + e * 0.12).ease(0.66, 0.70)); c = t.mix(c, '#f8fcff', (t.v + e * 0.12).ease(0.84, 0.87)); c = t.mix(c, '#5aa4d8', barb * 0.4); return t.mix(c, '#fff4dc', e.ease(0.12, 0.06) * (1 - t.v.ease(0.8, 0.95)))
    f = Drawn(); [feather(f, (*polar(15.2, a)[:2], 0.5), h, 0.21 * h, mix(a if a < 4 else a - T, T / 4, 0.7) if a < 2.9 else (2.3 if a < 4 else 0.8), 0.22, bd * 0.3) for a, h, bd in ((0.62, 6.4, 1), (0.74, 4.8, -1), (2.9, 4.6, -1), (3.5, 4.2, 1), (5.95, 4.6, -1), (2.02, 6.4, 1), (1.14, 5.6, -1))]; lay(G, f, paint('vane', vane, 0.7), sharp=89, turn=False, move=dict(do='sway', amp=0.22))
    # Three eggs in a nest of their own on the left, an old pine bent by the wind on the right: both on shoulders of the rock.
    cliff = rock('cliff', '#f4cc9c', '#d89478', '#84648c', '#a4d068'); R = Drawn(); R.lathe([(9.0, -14), (8.4, -9), (9.6, -5.4), (12.4, -3.0), (15.0, -1.7), (15.9, -0.7), (15.4, -0.2)], (0, 0, 0), 48, lambda a, h: 1 + 0.06 * np.sin(a * 5 + h * 3) + 0.035 * np.sin(a * 11 + h * 7)); E = Drawn(); spec = lambda t: t.mix(t.mix('#e4d4bc', '#fff8ea', (t.nz + 0.6).ease(0, 1.2)), '#6c7c98', (0.42 - t.cells(1.7)[0] - t.cells(1.7)[1] * 0.2).ease(0.0, 0.05) * 0.9)
    needle(R, -20.6, 8.4, 4.0, -1.4, 3); twigs(g, 3.3, 24, 0.3, rnd, (-1.4, 0.1), (-20.6, 8.4, 0), long=(1.0, 2.2), sides=6, step=9, wide=0.45); [egg(E, *polar(q, a)[:2], z, r, t, b) for q, a, z, r, t, b in ((14.0, 2.60, 0.1, 1.22, 0.3, 2.2), (13.9, 2.785, 0.1, 1.15, 0.35, 3.6), (16.1, 2.70, 0.7, 1.2, 0.2, 1.0))]
    D = Drawn(); [D.blob((*polar(14.0 + rnd.uniform(-0.12, 0.3), i * T / 18 + 0.17 * math.sin(i * 7))[:2], 0.0), (w * 1.2, w * 1.2, w * 0.5), i, 0.1, 7, 1.6) for i, w in ((i, rnd.uniform(0.42, 0.78)) for i in range(18))]; lay(G, D, puff('down', '#ffffff', '#f0f4f8', '#c4dcee'), sharp=89)
    needle(R, 21.0, 7.6, 3.8, -1.6, 5); tr = Drawn(); tr.tube([(20.2, 7.4, -2.4), (20.6, 8.0, 0.8), (22.2, 8.9, 3.2), (21.8, 10.2, 6.0), (24.2, 11.4, 8.6)], [1.15, 0.8, 0.66, 0.5, 0.28], 10, smooth=4); tr.tube([(21.9, 9.3, 4.0), (20.2, 9.0, 5.6), (18.6, 9.2, 6.2)], [0.42, 0.3, 0.16], 8, smooth=4); tr.tube([(20.3, 7.6, 0), (18.9, 6.2, -1.2), (18.4, 5.6, -2.2)], [0.6, 0.4, 0.15], 7, smooth=3); L = Drawn()
    for i, (x, y, z, w) in enumerate([(24.6, 11.8, 9.4, 3.4), (18.2, 9.2, 7.0, 2.4), (22.4, 9.6, 7.6, 2.5), (27.0, 10.8, 7.4, 2.3)]): L.blob((x, y, z), (w, w * 0.85, w * 0.42), i, 0.16, 11, 1.5)
    # Behind the rival a shelf of rock with a perch for the lord of the air, and ribbons in the wind.
    needle(R, 0, 22.0, 6.4, -2.2, 8, n=30); [R.blob((x, y, -2.1), (w * 1.2, w, w * 0.8), i, 0.2, 8, 1.4) for i, (x, y, w) in enumerate([(-3.4, 18.4, 0.7), (-2.4, 17.8, 0.45), (3.9, 18.9, 0.9), (1.4, 24.0, 0.8)])]; p = Drawn(); [p.tube([(sg * 5.0, 21.4, -2.6), (sg * 5.2, 21.3, 1.5), (sg * 4.7, 21.3, 4.6), (sg * 5.6, 21.2, 6.8)], [0.62, 0.48, 0.42, 0.16], 9, smooth=4) for sg in (-1, 1)]; [p.tube([(sg * 4.75, 21.3, 4.2), (sg * 4.0, 21.3, 5.4), (sg * 3.7, 21.4, 6.6)], [0.34, 0.24, 0.1], 7, smooth=3) for sg in (-1, 1)]; p.tube([(-7.4, 21.0, 4.7), (-4.8, 21.0, 4.35), (0, 21.0, 4.1), (4.8, 21.0, 4.4), (7.2, 21.0, 4.95)], [0.24, 0.42, 0.5, 0.42, 0.2], 10, smooth=4)
    B = Drawn()
    for x, l, w in ((-6.3, 3.6, 0.7), (-3.4, 2.6, 0.55), (3.3, 2.9, 0.6), (6.2, 3.9, 0.7)): u, v = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(0, 1, 9)); B.grid(np.stack([x + u * w / 2 + 0.25 * np.sin(v * 5 + x) * v, 20.5 - 0.2 * np.sin(v * 7 + x), 4.35 - v * l - 0.35 * np.abs(u) * (v > 0.98)], -1), t=np.stack([u, v ** 1.3], -1))
    lay(G, B, paint('ribbon', lambda t: t.mix(t.mix('#e8743c', '#f8a45c', t.v.ease(1, 0)), '#fff0d8', t.v.ease(0.80, 0.82) * t.v.ease(0.92, 0.90))), sharp=89, turn=False, move=dict(do='sway', amp=0.35))
    # Needles near and far, some with a nest of their own.
    far_ = [(0.33, 31, 2.8, 4, 1), (0.72, 36, 3.6, 11, 0), (1.12, 37, 3.4, 6, 1), (2.06, 38, 3.8, 9, 0), (2.42, 35, 3.3, 5, 1), (2.8, 31, 2.6, 8, 0), (3.36, 29, 3.0, 2, 1), (3.75, 36, 3.8, 9, 0), (4.35, 37, 4.4, 7, 1), (5.05, 39, 4.4, 12, 0), (5.62, 36, 3.6, 5, 1), (6.05, 29, 2.8, 6, 0)]
    for i, (a, r, w, top, nest) in enumerate(far_):
        x, y = far(a, r); X, Y, Z = needle(R, x, y, w, top, 11 + i, lean=(rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5)), n=18)
        if nest: twigs(g, w * 0.95, 9, w * 0.13, rnd, (0.0, 0.9), (X, Y, Z), long=(1.4, 2.4), sides=5, step=7, wide=0.3); egg(E, X + 0.3, Y, Z, w * 0.42, 0.25, i, 12)
        else: tr.tube([(X, Y, Z - 0.5), (X + 0.6, Y, Z + w * 0.8), (X + 1.5, Y + 0.4, Z + w * 1.35)], [w * 0.16, w * 0.11, w * 0.06], 6, smooth=2); [L.blob((X + 1.2 + e * w, Y + 0.3, Z + w * h), (w * q, w * q * 0.9, w * q * 0.45), i, 0.16, 7, 1.5) for e, h, q in ((0.15, 1.5, 0.85), (-0.55, 1.15, 0.55))]
    for i, (x, y, w, z) in enumerate([(-24.5, -4.5, 2.4, -4.5), (25.5, -5.0, 2.6, -5.0), (-13.5, 21.5, 2.2, -4.0), (14.0, 22.5, 2.4, -4.6), (-17.8, -14.5, 1.9, -5.6), (18.4, -14.5, 1.8, -5.2)]): needle(R, x, y, w, z, 40 + i, n=16)
    # The apex: a needle like a raised wing behind the perch.
    for sg, h, x in ((-1, 15, -8.5), (1, 19, 6.5)): a = np.linspace(0, 1, 9); R.tube([(x + sg * 6.5 * q ** 2.2, 37 + 2 * q, -12 + (h + 12) * math.sin(q * 1.45) / math.sin(1.45)) for q in a], 4.6 * (1 - a * 0.93) ** 0.8, 14)
    lay(G, R, cliff, sharp=75); lay(G, g, bark, sharp=80); lay(G, s, straw, sharp=80); lay(G, p, bark, sharp=80); lay(G, tr, bark, sharp=80); lay(G, E, paint('egg', spec, 0.45), sharp=80); lay(G, L, leafy('pine', '#a8d87c', '#5cac68', '#2c7070', 0.7), sharp=89, move=dict(do='sway', amp=0.07))
    # The sea of clouds, heaped up round the needles.
    G.ground(puff('sea', '#fbfdff', '#c0ddf4', '#84b4e0'), lambda x, y, r, a: -8.4 + 2.6 * (1 - np.abs(swell(x, y, 0.17))) ** 2 + 1.0 * (1 - np.abs(swell(x, y, 0.42, 3))) ** 2, r0=6, n=(128, 34)); C = Drawn()
    for i in range(11):
        a = i * T / 11 + 0.2 + rnd.uniform(-0.12, 0.12); x, y = far(a, rnd.uniform(26, 38)); w = rnd.uniform(2.6, 4.0)
        for e, h, q in ((0, 0.35, 1.0), (1.05, 0.0, 0.75), (-1.0, 0.05, 0.7)): C.blob((x - math.sin(a) * e * w, y + math.cos(a) * e * w, -6.4 + h * w), (w * q * 1.1, w * q, w * q * 0.8), i * 3, 0.13, 8, 1.6)
    lay(G, C, puff('heap', '#ffffff', '#cce4f6', '#8cbae4'), sharp=89, move=dict(do='bob', amp=0.25))
    # A few white birds circle far out.
    W = Drawn()
    for i, (a, r, z) in enumerate([(0.3, 27, 13), (0.42, 28.5, 14), (0.38, 25.6, 14.6), (2.9, 29, 16), (3.05, 27.6, 15)]):
        x, y, _ = polar(r, a); c, s = math.cos(a), math.sin(a)
        for sg in (-1, 1): W.grid([[(x + c * sg * q * 1.5 - s * (o - 0.35 * q), y + s * sg * q * 1.5 + c * (o - 0.35 * q), z + 0.55 * math.sin(q * 2.2)) for o in (0.32 * (1 - q * 0.8), -0.3 * (1 - q * 0.8))] for q in np.linspace(0, 1, 5)])
        W.tube([(x - s * o, y + c * o, z) for o in (-0.8, -0.2, 0.4, 0.8)], [0.05, 0.17, 0.17, 0.04], 6)
    lay(G, W, plain('gull', '#ffffff', 0, 0.7, glow=0.35), sharp=80, turn=False, move=dict(do='turn', at=[0, 0, 0], axis=[0, 0, 1], speed=0.05))
    G.info.update(fill=['#dcecfa', '#8c8474', 0.8], fog=['#b4d8f2', 55, 150], shadow=0.42, shade='#1c2440', flow=dict(do='mist', speed=0.04, far=0.02), specks=dict(n=70, color='#ffffff', light=0.6, speed=-0.18, size=0.09, sway=1.6))
