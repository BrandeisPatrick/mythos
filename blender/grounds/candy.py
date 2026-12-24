"""Candy: the terrace of a lacquered sugar palace at dusk, above a sea of syrup."""
from ground import *


def twisted(G, body, metal, spots, z, h, r, turns=2.4, lobes=3):
    """Columns wound like barley sugar: (x, y)."""
    g, m = Geo(), Geo()
    for x, y in spots:
        n = 17; g.lathe([(r * (1.02 - 0.12 * i / n), 0.9 + (h - 1.7) * i / n) for i in range(n + 1)], (x, y, z), 18, lambda a, t: 1 + 0.24 * np.cos(lobes * (a - t * T * turns / 2)))
        m.lathe([(r * 1.75, 0), (r * 1.75, 0.25), (r * 1.35, 0.4), (r * 1.5, 0.6), (r * 1.2, 0.8), (r * 1.1, 0.98)], (x, y, z), 18); m.lathe([(r * 0.95, h - 0.9), (r * 1.15, h - 0.8), (r * 1.05, h - 0.6), (r * 1.6, h - 0.15), (r * 1.65, h), (r * 0.6, h + 0.05), (r * 0.25, h + 0.3)], (x, y, z), 18)
    G.add(g, body, sharp=80); G.add(m, metal)


def domes(G, wall, glass, metal, light, spots, ribs=10):
    """Drums with windows under ribbed domes of sugar glass: (x, y, foot, radius, height of the drum)."""
    w, d, m, l = Geo(), Geo(), Geo(), Geo()
    for x, y, z, r, h in spots:
        n = 28 if r > 4 else 18; w.lathe([(r * 1.2, 0), (r * 1.12, h * 0.12), (r, h * 0.2), (r * 0.97, h * 0.78), (r * 1.1, h * 0.86), (r * 1.14, h * 0.97), (r * 0.96, h)], (x, y, z), n)
        pr = [(r * 0.98, 0), (r * 1.06, r * 0.28), (r * 1.0, r * 0.62), (r * 0.78, r * 0.98), (r * 0.46, r * 1.26), (r * 0.18, r * 1.46), (r * 0.06, r * 1.7)]; d.lathe(pr, (x, y, z + h), n)
        k = ribs if r > 4 else 6
        for i in range(k): a = (i + 0.5) * T / k; m.tube([(x + q * 1.015 * math.cos(a), y + q * 1.015 * math.sin(a), z + h + v) for q, v in pr], r * 0.026, 5)
        m.lathe([(r * 1.13, h * 0.87), (r * 1.19, h * 0.89), (r * 1.19, h * 0.94), (r * 1.13, h * 0.96)], (x, y, z), n); m.lathe([(r * 0.07, 0), (r * 0.16, r * 0.1), (r * 0.05, r * 0.24), (r * 0.09, r * 0.34), (0.01, r * 0.62)], (x, y, z + h + r * 1.62), 10); f = math.atan2(-y, -x)
        for i in range(-2, 3): a = f + i * 0.52; l.blob((x + r * 0.965 * math.cos(a), y + r * 0.965 * math.sin(a), z + h * 0.56), (min(r * 0.11, 0.42),) * 2 + (min(h * 0.13, 1.5),), n=6, rough=0)
    G.add(w, wall); G.add(d, glass, sharp=80); G.add(m, metal); G.add(l, light)


def build(G):
    k = Sky(); k.fade((-1, '#2a0e20'), (-0.12, '#48223c'), (0.0, '#e09c94', 1.1), (0.08, '#a05c7c'), (0.24, '#54305f'), (0.5, '#25173c'), (1, '#120a24')); k.stars(1600, power=1.0); k.light((-17, 12, 9), '#ffe4ec', 3.0, 0.6, 5, 9); k.clouds('#ffb8c0', '#5a2c54', 0.5, 1.8, 0.0, 0.7, 21, 3); k.hills('#432440', 8, -4, 1.4, haze='#9c6078', sharp=0); G.panorama(k, 0.8)
    G.sun((-5, -11, 17), '#ffeae8', 3.2); G.haze = ('#5c3454', 0.55); G.calm = 0.86; G.tone = 0.056; rnd = G.rnd
    slab, wall, lacquer, rose, glaze, glass, light = stone('slab', '#726e72', '#58545a', 0.16, 0.6, 0.06, cracks=0), marble('wall', '#74485c', '#523044', '#c090a4', 0.3, 0.5, 0.08, 0.15), stone('lacquer', '#4c2034', '#341424', 0.18, 0.8, 0.05, cracks=0), plain('rosegold', '#e8a48c', 1, 0.24, bump=0.03), plain('glaze', '#c8648a', 0, 0.12), plain('sugarglass', '#e494b0', 0, 0.12, glow=0.2), plain('light', '#ffd4b4', glow=1.0)
    a = np.linspace(0, T, 216, endpoint=False); P = (13.85 + 1.25 * np.abs(np.sin(a * 9)) ** 0.8)[:, None] * np.stack([np.cos(a), np.sin(a)], -1)
    G.floor(slab, MID('panel', '#5f5d62', '#535156'), rose, star=9, layout='rings', step=1.7, shape=P, rim=False); m = Geo(); lace = lambda r, h, n, w: m.band([polar(r + h * abs(math.sin(t * n / 2)) + w, t)[:2] for t in np.linspace(0, T, n * 8, endpoint=False)], [polar(r + h * abs(math.sin(t * n / 2)) - w, t)[:2] for t in np.linspace(0, T, n * 8, endpoint=False)], -0.1, 0.02, 0.005)
    lace(11.75, 0.5, 36, 0.03); lace(12.95, 0.95, 18, 0.05); [m.band(circle(r + w, 160), circle(r - w, 160), -0.1, 0.02, 0.005) for r, w in ((11.55, 0.05), (12.6, 0.03))]
    for i in range(36): m.band(circle(0.1, 10, *polar(11.95, (i + 0.5) * T / 36)[:2]), circle(0.03, 10, *polar(11.95, (i + 0.5) * T / 36)[:2]), -0.1, 0.02, 0.004)
    G.add(m, rose, 'floor', ink=True); G.edge(lacquer, rose, 3.0, 3, 0.42); g = Geo()  # the glaze that runs over the rim
    Q = inset(P, -0.1); u = Q / np.linalg.norm(Q, axis=1, keepdims=True); g.grid([[(*(Q[i] + u[i] * 0.2 * math.cos(t)), -0.12 + 0.15 * math.sin(t)) for t in np.linspace(0, T, 6, endpoint=False)] for i in range(0, len(Q), 2)], (True, True))
    for i in range(3, len(Q), 6): n = rnd.uniform(0.5, 1.9); q = Q[i] + u[i] * 0.16; g.tube([(*q, -0.1), (*(q + u[i] * 0.06), -0.1 - n * 0.55), (*(q + u[i] * 0.05), -0.12 - n), (*(q + u[i] * 0.05), -0.24 - n)], [0.19, 0.13, 0.17, 0.04], 6)
    G.add(g, glaze, sharp=80); q = Geo(); q.lathe([(4, -12), (6.5, -8.6), (11, -5.4), (13.4, -3.6), (14.6, -2.9)], (0, 0, 0), 36, lambda t, h: 1 + 0.05 * np.abs(np.sin(t * 9))); G.add(q, lacquer)
    G.ground(liquid('syrup', '#381024', '#c87890', 0.13, 0.06, 0.5, 0.3, 0.08), lambda x, y, r, a: -7.5 + 0.7 * swell(x, y, 0.16), r0=5)
    barley = stone('barley', '#b4788c', '#74385a', 0.18, 0.6, 0.05, cracks=0); twisted(G, barley, rose, [polar(17.3, t)[:2] for t in (0.12, 0.47, 0.82, 2.32, 2.67, 3.02)] + [(sg * 17.0, -6.2) for sg in (-1, 1)], -3.4, 11.2, 0.72); q = Geo(); q.lathe([(15.6, -8), (18.6, -5), (18.9, -3.6), (18.7, -3.35), (15, -3.3)], (0, 0, 0), 48); G.add(q, lacquer); v = Geo()
    for t in ((0.12, 0.47), (0.47, 0.82), (2.32, 2.67), (2.67, 3.02)): v.arc(16.7, 17.9, 7.7, 8.3, t[0] - 0.05, t[1] + 0.05, 10, 0.12)
    G.add(v, wall)
    # The palace: a great dome over the gate, two lesser ones, stairs of glazed terraces.
    domes(G, wall, glass, rose, light, [(0, 29, -2, 6.6, 10.5), (-11.2, 27.5, -4, 3.3, 10.5), (11.2, 27.5, -4, 3.3, 10.5)] + [(*far(t, r), -8, w, h + 8) for t, r, w, h in ((0.16, 33, 2.8, 7), (0.5, 36, 3.6, 12), (2.64, 36, 3.6, 13), (2.98, 33, 2.8, 6), (3.5, 34, 3.4, 9), (4.4, 38, 4.6, 9), (5.02, 38, 4.6, 11), (5.9, 34, 3.4, 9))])
    arches(G, wall, rose, [(0, 21.8, T / 4)], 6.6, 9.8, -3, 0.62); arches(G, wall, rose, [(sg * 6.6, 22.4, T / 4) for sg in (-1, 1)], 4.4, 7.0, -3, 0.46)
    sp = Geo()  # slim turrets of dark sugar, drawn out like threads
    for q in [(sg * 21.5, 20.5, 1.7, 15) for sg in (-1, 1)] + [(sg * 24.5, 17.0, 1.2, 10) for sg in (-1, 1)] + [(*far(t, r), w, h) for t, r, w, h in ((0.0, 29, 1.6, 13), (math.pi, 29, 1.6, 13), (3.8, 33, 1.7, 14), (4.05, 36, 2.2, 21), (4.71, 41, 2.4, 25), (5.38, 36, 2.2, 21), (5.63, 33, 1.7, 14))]:
        x, y, w, h = q; sp.lathe([(w * 1.5, 0), (w, h * 0.14), (w * 0.72, h * 0.34), (w * 0.8, h * 0.4), (w * 0.5, h * 0.47), (w * 0.3, h * 0.66), (w * 0.4, h * 0.7), (w * 0.16, h * 0.76), (0.02, h)], (x, y, -8), 16, lambda a, u: 1 + 0.1 * np.cos(4 * (a - u * T * 0.8)))
    G.add(sp, barley, sharp=80)
    falls(G, streaks('sugar', '#a84468', '#f0c4cc', 0.3), [(sg * 15.6, 27.0, 5.2, -7.5, 3.0, -T / 4) for sg in (-1, 1)] + [(*far(t, 31), h, -7.4, w, t + math.pi) for t, h, w in ((3.85, 6.5, 3.4), (5.58, 7.0, 3.4))]); s2 = Geo(); s2.box((-15.6, 28.6, -8), (4.2, 3, 13.4), 0, 0.5); s2.box((15.6, 28.6, -8), (4.2, 3, 13.4), 0, 0.5); G.add(s2, lacquer)
    cr = Geo()  # sugar crystals that grow out of the syrup
    for i in range(16):
        t = rnd.uniform(0, T); x, y = far(t, rnd.uniform(20, 27)); x, y = (x, y) if abs(y) < 28 else polar(26, 0.2 + i)[:2]
        for j in range(3): h = rnd.uniform(1.6, 3.6) * (0.5 if j else 1); r = h * 0.17; cr.lathe([(r * 0.8, 0), (r, h * 0.3), (r * 0.95, h * 0.72), (0.02, h)], (x + rnd.uniform(-0.7, 0.7), y + rnd.uniform(-0.7, 0.7), -7.6), 6, lean=(rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35)))
    G.add(cr, glass, sharp=20); lanterns(G, rose, light, [polar(12.1, t)[:2] for t in (0.0, 0.87, 2.27, math.pi, -0.87, -2.27)], '#ffc8b8', 60)
    G.info.update(fill=['#e8c4d4', '#5a2840', 0.72], fog=['#643a5a', 52, 140], shade='#14040c', specks=dict(n=130, color='#ffc8d8', light=0.9, speed=0.2, size=0.07, sway=1.0))
