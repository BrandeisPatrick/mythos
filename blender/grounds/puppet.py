"""Puppet, The Midnight Theatre: the duel is played on the stage of an old travelling puppet theatre. Behind the rival the velvet is drawn aside from a world cut out of paper; behind the player lie the empty balconies."""
from ground import *
from skin import *

WINE, DEEP, IVORY, GOLD, NIGHT, WARM = '#7d1f45', '#4a1230', '#efe2c6', '#cf9a3c', '#2c3a78', '#ffcf8a'


def cloth(name, folds, hem=0.05, light='#b03462', dark='#5a1534'):
    """Velvet: lit folds, a broad gold band and a fringe at the hem (v = 0 at the bottom)."""
    def f(u, v):
        k = 0.5 + 0.5 * np.cos(u * T * folds); p = lay(lay(paint(u, WINE), light, 0.75 * k ** 2), dark, 0.75 * (1 - k) ** 2); p = lay(p, dark, 0.35 * ease(v, 0.55, 1.0)); p = lay(p, GOLD, (v < hem) * 1.0); return lay(p, '#f3cf7c', stroke(v - hem * 1.35, hem * 0.10) + 0.55 * (v < hem) * k), None
    return skin(name, f, (1024, 512), 0.75)


def drape(g, x0, x1, y, z0, z1, folds, deep=0.55, pull=0.0, n=9, turn=0.0, at=None):
    """A hanging cloth between x0 and x1, caught to one side at a third of its height by pull metres; its lower end is loose."""
    u = np.linspace(0, 1, folds * 8 + 1); k = len(g.v); rows = []
    for v in np.linspace(0, 1, n):
        w = pull * math.exp(-((v - 0.34) / 0.26) ** 2) if pull else 0; a, b = (x0, x1 - w) if x1 > x0 else (x0, x1 + w); rows.append(np.stack([a + (b - a) * u, y + deep * (1 - 0.35 * v) * np.cos(u * T * folds) * (1 - 0.35 * abs(w) / max(abs(x1 - x0), 1)), u * 0 + z0 + (z1 - z0) * v], -1))
    g.sheet(rows, u=(0, 1), v=(0, 1))
    if turn or at is not None:
        v = np.array(g.v[k:]); c, s = math.cos(turn), math.sin(turn); at = at or (0, 0); g.v[k:] = [(at[0] + x * c - q * s, at[1] + x * s + q * c, z) for x, q, z in v]


def swap(g):  # the sheet runs over the height; the picture wants the height as v
    g.q = [(b, a) for a, b in g.q]


def paper(G, P, y, mat, edge, lift=0.16, rim=0.22, name=None, **kw):
    """A shape cut out of card and painted, with the white cut edge showing all round."""
    P = np.array(P, float); a = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if a > 0 else P[::-1]
    for q, m, d in ((inset(P, -rim), edge, 0.0), (P, mat, -lift)): g = Geo(); g.grid([[(x, y + d + o, z) for x, z in q] for o in (0, 0.12)], (False, True), (True, True)); G.add(g, m, sharp=30, smooth=False, **kw)


def hump(xs, z0, seed, high, rough=0.16):
    n = noise(np.stack([np.array(xs) * rough, np.array(xs) * 0 + seed, np.array(xs) * 0], -1).astype(np.float32), seed); return [(xs[0], z0)] + [(xs[-1], z0)] + [(x, high * (0.75 + 0.45 * float(k))) for x, k in zip(xs[::-1], n[::-1])]


def build(G):
    k = Sky(); k.fade((-1, '#3a1626'), (-0.1, '#5e2238'), (0.0, '#8a3a4c', 1.0), (0.16, '#7a3352', 1.0), (0.34, '#4e3470', 1.0), (0.6, '#34408a', 1.0), (1, '#2a3678')); d = k.d; el, az = np.degrees(np.arcsin(np.clip(d[..., 2], -1, 1))), k.az  # the painted ceiling is a night of gold stars
    for e, w in ((33, 0.55), (35, 0.22), (62, 0.3)): k.lay(lin('#d9a54a') * 0.8, stroke(el - e, w))
    rnd = G.rnd
    for i in range(46):
        a, e, r = rnd.uniform(-math.pi, math.pi), rnd.uniform(38, 80), rnd.uniform(0.45, 1.5); c = np.array([math.cos(math.radians(e)) * math.cos(a), math.cos(math.radians(e)) * math.sin(a), math.sin(math.radians(e))]); u = np.cross(c, (0, 0, 1)); u /= np.linalg.norm(u); v = np.cross(u, c); m = (d @ c) > 0.98; x, y = np.degrees(d[m] @ u), np.degrees(d[m] @ v); t = np.arctan2(y, x); q = np.zeros(d.shape[:2], np.float32); q[m] = 1 - ease(np.hypot(x, y) - r * (0.62 + 0.38 * np.cos(t * 5)), -0.12, 0.12); k.lay(lin('#ffd98c') * 0.9, q)
    G.panorama(k, 1.35); G.sun((-6, -11, 17), '#ffe9cc', 3.0); G.haze = ('#6e3350', 0.34); G.calm = 0.35; G.tone = 0.060; G.lift = dict(floor=(0.03, 0.6), land=(0.06, 0.55), prop=(0.10, 0.6))
    slab, gold, ivory, wine, wood, dark, warm = stone('slab', '#80604c', '#6a4d3e', 0.5, 0.6, 0.04, cracks=0), plain('gold', GOLD, 0.7, 0.32), plain('ivory', IVORY, 0, 0.45), plain('wine', WINE, 0, 0.7), stone('wood', '#9a6a44', '#7a5034', 0.5, 0.8, 0.05, cracks=0), plain('dark', '#3a2030', 0, 0.7), plain('warm', WARM, glow=0.9)
    # The stage: planks, a turntable let into them, and the lamps of the ramp along a round front edge. Nothing stands on it.
    a = np.linspace(-0.88, 0.88, 40); front = [(14.6 * math.sin(t) / math.sin(0.88), -11.4 - 3.3 * (math.cos(t) - math.cos(0.88)) / (1 - math.cos(0.88))) for t in a]; P = dense(np.array(front + [(14.6, 14.4), (-14.6, 14.4)]), 0.7); G.floor(slab, MID('panel', '#5d504c', '#524642'), gold, star=0, layout='plank', step=2.5, shape=P, rim=False, lines=False); bpy.data.materials['joint'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = rgb('#33241f'); m, o = Geo(), Geo()
    m.band(inset(P, 0.32), inset(P, 0.46), -0.1, 0.022, 0.005); o.band(inset(P, 0.62), inset(P, 0.80), -0.1, 0.022, 0.005)
    for r, w in ((10.55, 0.05), (10.85, 0.022)): m.band(circle(r + w, 180), circle(r - w, 180), -0.1, 0.022, 0.005)
    def stick(p, q, w, g=m): p, q = np.array(p), np.array(q); d_ = (q - p) / np.linalg.norm(q - p); s_ = np.array([-d_[1], d_[0]]); g.grid([[(*(c + s_ * e), z) for c, e in ((p, -w), (q, -w), (q, w), (p, w))] for z in (-0.1, 0.035)], (False, True), (False, True))
    for t in (T / 8, 3 * T / 8): c = np.array([math.cos(t), math.sin(t)]); stick(-c * 0.92, c * 0.92, 0.085); [m.band(circle(0.16, 24, *(c * s)), circle(0.07, 24, *(c * s)), -0.1, 0.04, 0.01) for s in (-1.0, 1.0)]
    for t in (0, T / 4, T / 2, 3 * T / 4): c = np.array([math.cos(t), math.sin(t)]); stick(c * 0.30, c * 1.02, 0.02)
    G.add(m, gold, 'floor', ink=True); G.add(o, plain('winefloor', '#8c2850', 0, 0.6), 'floor', ink=True); G.edge(dark, gold, 3.2, 1, 0.15)
    q, l = Geo(), Geo()
    for i in range(11):
        x = (i - 5) * 2.35; y = float(np.interp(x, [p[0] for p in front], [p[1] for p in front])) + 0.55; q.lathe([(0.44, 0), (0.42, 0.04), (0.33, 0.07), (0.30, 0.04)], (x, y, 0), 20); l.lathe([(0.31, 0.03), (0.24, 0.07), (0.02, 0.09)], (x, y, 0), 16)
        if i % 2: G.lamp((x, y + 0.2, 0.8), '#ffcf90', 34)
    G.add(q, gold); G.add(l, warm)
    # Behind the rival the stage goes on; the front of the little theatre: a gilded arch, the velvet drawn aside, a swag with a fringe.
    b = Skin(); b.sheet([[(x, y, z) for x, z in ((21, -6), (21, -0.15), (-21, -0.15), (-21, -6))] for y in (14.3, 37)]); put(G, b, skin('boards', lambda u, v: (lay(lay(paint(u, '#8a6248'), '#6f4d39', 0.6 * (np.floor(u * 26) * 0.37 % 1)), '#3e2a20', stroke(every(u, 26) * 26, 0.05)), None), (512, 64), 0.6), sharp=30)
    c = Skin(); [drape(c, sg * 16.8, sg * 6.0, 18.9, 0.0, 15.2, 7, 0.62, 5.2, 12) for sg in (-1, 1)]; swap(c); velvet = cloth('velvet', 7); put(G, c, velvet, turn=False, sharp=80)
    s = Skin(); n = 97; u = np.linspace(-1, 1, n)
    for i, h in enumerate(np.linspace(0, 1, 6)): pass
    s.sheet([np.stack([u * 17.2, 17.7 + 0.45 * np.cos(u * T * 6.5), 16.9 - (1 - h) * (2.5 + 2.1 * np.abs(np.sin(u * math.pi * 2.5)) ** 0.7)], -1) for h in np.linspace(0, 1, 6)]); swap(s); put(G, s, cloth('swag', 13, 0.13), turn=False, sharp=80)
    f, iv, gd = Geo(), Geo(), Geo()
    for sg in (-1, 1): iv.lathe([(1.35, 0), (1.35, 0.9), (1.0, 1.2), (0.92, 1.6), (0.86, 13.4), (1.1, 13.9), (1.4, 14.5), (1.4, 15.2)], (sg * 18.2, 17.4, -0.15), 24, lambda t, h: 1 - 0.07 * (np.cos(t * 10) > 0) * (0.12 < h < 0.86)); [gd.lathe([(r, 0), (r + 0.16, 0.1), (r + 0.16, 0.32), (r, 0.42)], (sg * 18.2, 17.4, z), 24) for r, z in ((1.0, 1.15), (0.88, 4.6), (0.9, 12.9), (1.36, 14.6))]
    A = [(20.0 * math.cos(t), 17.3, 15.2 + 6.4 * math.sin(t)) for t in np.linspace(0, math.pi, 40)]; Ai = [(17.0 * math.cos(t), 17.3, 15.2 + 4.0 * math.sin(t)) for t in np.linspace(0, math.pi, 40)]; g = Skin(); g.sheet([[(o_[0], y, o_[2]), (i_[0], y, i_[2])] for y in (17.0,) for o_, i_ in zip(A, Ai)]); g.sheet([[(i_[0], 17.0, i_[2]), (i_[0], 18.4, i_[2])] for i_ in Ai], u=(0, 1), v=(0.98, 0.99))
    def front_(u, v): p = lay(paint(u, WINE), DEEP, 0.4 * v); t = every(u, 11) * 11; r = np.hypot(t * 1.5, (v - 0.5) * 1.0); p = lay(p, GOLD, stroke(r - 0.34, 0.03) + stroke(np.abs(v - 0.5) - 0.44, 0.022)); star_ = np.arctan2((v - 0.5), t * 1.5); return lay(p, '#f3d592', 1 - ease(r - 0.24 * (0.62 + 0.38 * np.cos(star_ * 5 + T / 4)), -0.02, 0.02)), None
    put(G, g, skin('arch', front_, (2048, 128), 0.5), turn=False, sharp=40); gd.tube(A, 0.34, 10); gd.tube(Ai, 0.26, 10); G.add(iv, ivory, sharp=50)
    # The world of paper: a painted night, a moon on threads, hills, a little town, waves on a slat.
    edge, m1, m2, m3, m4 = plain('cut', '#fbf3e2', 0, 0.8), plain('hill1', '#4a62ae', 0, 0.8), plain('hill2', '#7a4a86', 0, 0.8), plain('town', '#c9566e', 0, 0.8), plain('wave', '#3f8fb4', 0, 0.8); back = Skin(); back.sheet([[(x, 34, z) for x in (-19, 19)] for z in (-0.2, 24)])
    def night(u, v):  # u: height, v: across
        p = lay(lay(paint(u, '#2f3f8c'), '#8a5aa6', 1 - ease(u, 0.0, 0.42)), '#f0a07c', 0.8 * (1 - ease(u, 0.0, 0.2))); r = random.Random(4)
        for i in range(34):
            a_, b_, s_ = r.uniform(0.3, 0.98), r.uniform(0.04, 0.96), r.uniform(0.006, 0.014); x, y = (v - b_) * 38 / 24, u - a_; t = np.arctan2(y, x); p = lay(p, '#ffe2a0', 1 - ease(np.hypot(x, y) - s_ * (0.62 + 0.38 * np.cos(t * 5 - T / 4)), -0.0015, 0.0015))
        return p, None
    put(G, back, skin('night', night, (1024, 1024), 0.9), turn=False); xs = np.linspace(-15, 15, 34); paper(G, hump(xs, 0, 3, 7.0), 31.6, m1, edge); paper(G, hump(xs, 0, 8, 4.6, 0.22), 28.6, m2, edge)
    for j, (x0, w, h, roof) in enumerate( ((9.4, 1.6, 3.4, 1.6), (7.0, 2.2, 2.6, 0), (4.6, 2.0, 5.0, 2.4), (2.2, 2.2, 3.0, 1.2), (-0.2, 2.2, 6.6, 3.0), (-2.6, 2.2, 3.4, 1.4), (-4.8, 1.9, 4.8, 2.2), (-7.0, 2.2, 2.4, 0), (-9.4, 1.6, 3.6, 1.7))): paper(G, [(x0 - w / 2, 0), (x0 + w / 2, 0), (x0 + w / 2, h)] + ([(x0, h + roof)] if roof else []) + [(x0 - w / 2, h)], 25.6 + 0.35 * (j % 2), m3 if j % 2 else plain('house', '#dd7f62', 0, 0.8), edge, rim=0.14)  # every house its own card
    win = Geo(); [win.box((x, 25.3, z), (0.5, 0.1, 0.8), 0, 0) for x, z in ((9.4, 1.9), (4.6, 1.6), (4.6, 3.3), (2.2, 1.5), (-0.2, 1.7), (-0.2, 3.3), (-0.2, 4.9), (-2.6, 1.7), (-4.8, 1.7), (-4.8, 3.2), (-9.4, 1.9))]; G.add(win, warm, smooth=False)
    xw = np.linspace(-10.5, 10.5, 85); paper(G, [(-10.5, 0), (10.5, 0)] + [(x, 1.0 + 0.5 * abs(math.sin(x * 1.2))) for x in xw[::-1]], 22.8, m4, edge, rim=0.13)
    t = np.linspace(0, T, 40, endpoint=False); moon = [(4.0 + 2.5 * math.cos(v), 15.2 + 2.5 * math.sin(v)) for v in np.linspace(0.75, T - 0.75, 30)] + [(5.45 + 1.95 * math.cos(v), 15.2 + 1.95 * math.sin(v)) for v in np.linspace(T - 1.05, 1.05, 24)]; go = dict(do='swing', at=[4.0, 27, 26], axis=[0, 1, 0], amp=0.035, speed=0.6, phase=0.0); paper(G, moon, 27.0, plain('moon', '#ffd98a', 0, 0.7, glow=0.35), edge, rim=0.18, move=go); r = Geo(); [r.tube([(x, 27, z), (x, 27, 26)], 0.035, 5) for x, z in ((3.2, 17.7), (4.8, 17.6))]; G.add(r, edge, move=go)
    for i, (x, z, w, y) in enumerate(((-5.2, 12.6, 2.6, 24.4), (6.8, 10.4, 2.1, 23.6))):
        C = [(x + w * 1.15 * math.cos(v) * (1 + 0.10 * math.cos(v * 5)), z + w * 0.42 * math.sin(v) * (1 + 0.28 * abs(math.sin(v * 2.5)))) for v in t]; go = dict(do='swing', at=[x, y, 26], axis=[0, 1, 0], amp=0.03, speed=0.5, phase=1.6 + i); paper(G, C, y, plain(f'cloud{i}', '#dfe6fa', 0, 0.8), edge, rim=0.15, move=go); r = Geo(); [r.tube([(x + e * w, y, z + 0.4), (x + e * w, y, 26)], 0.03, 5) for e in (-0.6, 0.6)]; G.add(r, edge, move=go)
    G.lamp((0, 21, 9), '#ffd9a8', 1500, 3); G.lamp((-3, 20.5, 13), '#e8ecff', 1100, 3); G.lamp((8, 23, 4), '#ffb890', 500, 2)
    # High above, the crosses from which everything is moved; their threads end in open rings, nobody hangs there tonight.
    cr, th = Geo(), Geo()
    for x, y, z, a_, s in ((-9.6, 9.5, 14.2, 0.5, 1.5), (9.8, 8.8, 13.4, -0.4, 1.5), (-19.5, 13.5, 12.0, 0.9, 1.2), (20.0, 13.0, 12.6, -0.8, 1.2)):
        q, h, e_, go = Geo(), Geo(), Geo(), dict(do='swing', at=[x, y, 24], axis=[0, 1, 0], amp=0.03, speed=0.7, phase=x); ax, bx = (math.cos(a_), math.sin(a_)), (-math.sin(a_), math.cos(a_)); q.box((x, y, z), (5.0 * s, 0.62 * s, 0.34 * s), a_, 0.12); q.box((x, y, z + 0.34 * s), (0.62 * s, 3.4 * s, 0.34 * s), a_, 0.12); h.tube([(x, y, z), (x, y, 26)], 0.06, 6)
        for u_, v_, l_ in ((-2.3, 0, 4.6), (2.3, 0, 5.2), (0, -1.5, 3.6), (0, 1.5, 4.2)): px, py = x + s * (u_ * ax[0] + v_ * bx[0]), y + s * (u_ * ax[1] + v_ * bx[1]); h.tube([(px, py, z), (px, py, z - l_)], 0.035, 5); e_.blob((px, py, z - l_ - 0.2), (0.24, 0.24, 0.28), n=8, rough=0)
        G.add(q, wood, move=go); G.add(h, ivory, move=go); G.add(e_, gold, move=go)
    # Wings at both sides, and the house: a floor of wine carpet, rows of empty seats, three balconies all round.
    w = Skin(); [drape(w, -3.6, 3.6, 0, -4.4, 13.5, 5, 0.5, 0, 9, turn=sg * T / 4, at=(sg * 19.4, 8.6)) for sg in (-1, 1)]; swap(w); put(G, w, velvet, turn=False, sharp=80)
    a0, a1 = -math.pi - 0.42, 0.42; n = 78; th_ = np.linspace(a0, a1, n); wall, rail = Skin(), Skin()
    for lv in range(3):
        z0, R = -4.6 + 7.2 * lv, 27.5 + 2.2 * lv; pos = lambda r, z: np.stack([(r + 1.5) * np.cos(th_), (r + 5.5 * (np.sin(th_) < 0)) * np.sin(th_), th_ * 0 + z], -1)
        wall.sheet(np.stack([pos(R + 4.4, z0), pos(R + 4.4, z0 + 5.4)], 1), u=(0, 13)); rail.sheet(np.stack([pos(R + 4.4, z0 + 5.3), pos(R + 0.3, z0 + 5.5), pos(R - 0.25, z0 + 5.9), pos(R - 0.55, z0 + 6.6), pos(R - 0.2, z0 + 7.4), pos(R - 0.35, z0 + 7.65), pos(R + 0.25, z0 + 7.75), pos(R + 0.6, z0 + 7.2), pos(R + 6.6, z0 + 7.2)], 1), u=(0, 26))
    def boxes(u, v):  # one bay of the wall behind a balcony: an arch with warm light and two small curtains
        x = np.abs(u - 0.5); p = lay(paint(u, '#6b1f3e'), '#54162f', 0.6 * (1 - v)); top = np.where(v > 0.55, np.hypot(x, (v - 0.55) * 0.72), x); p = lay(p, GOLD, 1 - ease(top - 0.335, 0, 0.012)); inn = 1 - ease(top - 0.30, 0, 0.012); p = lay(p, '#e39a58', inn); p = lay(p, '#ffd59a', inn * (1 - ease(np.hypot(x, (v - 0.55) * 0.8), 0.02, 0.26))); cur = inn * ease(x - 0.13 - 0.10 * np.abs(v - 0.42), 0, 0.02); p = lay(p, '#a32c54', cur); return p, 0.42 * inn * (1 - cur)
    def rails(u, v):
        p = lay(paint(u, IVORY), '#c9a884', 0.6 * (1 - ease(v, 0.26, 0.42))); x = np.abs(u - 0.5); d_ = np.maximum(x / 0.40, np.abs(v - 0.44) / 0.07); p = lay(p, WINE, (1 - ease(d_, 0.94, 1.0))); p = lay(p, GOLD, stroke(d_ - 1.05, 0.07)); p = lay(p, GOLD, 1 - ease(np.hypot((u - 0.5) * 0.55, (v - 0.44)) - 0.028, 0, 0.006)); p = lay(p, GOLD, ((v > 0.55) & (v < 0.66)) * 1.0); return lay(lay(p, '#5a2236', (v < 0.25) * 1.0), '#5a1a34', (v > 0.72) * 1.0), None
    put(G, wall, skin('boxes', boxes, (256, 256), 0.7), turn=False); put(G, rail, skin('rails', rails, (128, 1024), 0.5), turn=False, sharp=70)
    seats = Geo(); [seats.arc(r, r + 0.7, -4.6, -2.7, -math.pi + 0.12, -0.12, 54, 0.28) for r in (18.6, 21.4, 24.2)]; G.add(seats, plain('seat', '#9c2a52', 0, 0.75), sharp=60)
    def carpet(x, y): r = np.hypot(x, y); t = np.arctan2(y, x); c_ = lay(paint(x, '#7a2444'), '#9a3658', 0.7 * stroke(every(t / T, 36) * 36, 0.22)); return np.concatenate([lay(c_, GOLD, 0.7 * stroke(r - 16.9, 0.10)), np.ones(x.shape + (1,), np.float32)], -1)
    G.ground(painted(plain('carpet', '#7a2444', 0, 0.85), 46, carpet, 1200), lambda x, y, r, a: x * 0 - 4.6, r0=8); G.add(gd, gold)
    for t in (-0.15, -1.2, -T / 4, -1.95, -math.pi + 0.15): x, y = far(t, 24, 26); G.lamp((x, y, 6), '#ffc48a', 1100, 3)
    G.info.update(fill=['#f0d8cc', '#5a2c3c', 0.75], fog=['#6e3350', 60, 170], shade='#1a0810', specks=dict(n=80, color='#ffe2b0', light=0.6, speed=-0.08, size=0.06, sway=0.7))
