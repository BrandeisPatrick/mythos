"""Clockwork: the great wheel at the top of a clock tower, at dusk, among slowly lit gears and pendulums."""
from ground import *


def cog(R, teeth, h, n=0.0, x=0.0, y=0.0):
    """The outline of a gear wheel, anticlockwise."""
    return [(x + r * math.cos(a), y + r * math.sin(a)) for i in range(teeth) for f, r in ((0.0, R - h), (0.13, R), (0.5, R), (0.63, R - h)) for a in [(i + f) * T / teeth + n]]


def wheel(g, c, R, teeth, thick, face=None, h=None, rim=0.78, spokes=6, n=0.0):
    """A solid gear. face: the direction it looks at, or None when it lies flat."""
    h = h or R * 0.12; c = np.array(c, float); U, V, W = (np.array(q, float) for q in (((1, 0, 0), (0, 1, 0), (0, 0, 1)) if face is None else ((-math.sin(face), math.cos(face), 0), (0, 0, 1), (math.cos(face), math.sin(face), 0))))
    P = np.array(cog(R, teeth, h, n)); q = P / np.linalg.norm(P, axis=1, keepdims=True); at = lambda Q, w: c + Q[:, :1] * U + Q[:, 1:] * V + w * W; t = thick / 2
    g.grid([at(P * 0.985, t), at(P, t * 0.8), at(P, -t), at(q * R * rim, -t), at(q * R * rim, t * 0.5), at(q * R * (rim + 0.03), t)], (True, True))
    for i in range(spokes): a = i * T / spokes + n; d = math.cos(a) * U + math.sin(a) * V; g.tube([c + d * R * 0.12, c + d * R * 0.45, c + d * R * (rim + 0.03)], [R * 0.085, R * 0.05, R * 0.075], 8)
    if spokes: g.tube([c - W * t * 1.5, c + W * t * 1.5, c + W * t * 2.1], [R * 0.2, R * 0.2, R * 0.13], 16)


def dial(G, frame, glass, hand, c, R, face, hour=10.15):
    """A clock face with light behind it."""
    c = np.array(c, float); U, V, W = np.array((-math.sin(face), math.cos(face), 0)), np.array((0, 0, 1.0)), np.array((math.cos(face), math.sin(face), 0)); a = np.linspace(0, T, 60, endpoint=False); f, l, k = Geo(), Geo(), Geo(); on = lambda r, t, w=0.0: c + (math.cos(t) * U + math.sin(t) * V) * r + W * w
    l.grid([[on(r, t, 0.1) for r in (0.05, R * 0.5, R * 0.97)] for t in a], (True, False))
    for r, w in ((R, R * 0.075), (R * 0.62, R * 0.018), (R * 0.9, R * 0.012)): f.grid([[on(r + w * math.cos(u), t, 0.15 + w * math.sin(u)) for u in np.linspace(0, T, 8, endpoint=False)] for t in a], (True, True))
    for i in range(12): t = i * T / 12; k.tube([on(R * 0.68, t, 0.3), on(R * 0.86, t, 0.3)], R * (0.035 if i % 3 else 0.06), 6)
    for i in range(48): t = i * T / 48; k.tube([on(R * 0.92, t, 0.25), on(R * 0.96, t, 0.25)], R * 0.01, 4)
    up = T / 4
    for t, r, w in ((up + (hour % 12) / 12 * T, R * 0.5, R * 0.05), (up + (hour % 1) * T, R * 0.8, R * 0.035)): k.tube([on(-R * 0.14, t, 0.5), on(0, t, 0.5), on(r * 0.72, t, 0.5), on(r * 0.8, t, 0.5), on(r, t, 0.5)], [w * 0.8, w * 0.7, w * 0.6, w * 1.7, 0.02], 6, 0.5)
    k.blob(on(0, 0, 0.5), (R * 0.08,) * 3, n=8, rough=0); G.add(f, frame); G.add(l, glass, sharp=80); G.add(k, hand)


def build(G):
    k = Sky(); k.fade((-1, '#2a1a14'), (-0.12, '#7a4a30'), (0.0, '#f0a050', 1.2), (0.1, '#c87850'), (0.28, '#6a5464'), (0.55, '#33384e'), (1, '#161c2c')); k.stars(500, power=0.5); k.light((-20, 8, 4), '#ffd08a', 2.6, 0.9, 5, 9); k.clouds('#ffc080', '#5a3c40', 0.55, 1.8, 0.0, 0.7, 11, 3); k.hills('#6a4436', 7, -4, 2.2, haze='#d8905a'); G.panorama(k, 0.75)
    G.sun((-5, -11, 17), '#ffe2ba', 3.4); G.haze = ('#a06a44', 0.55); G.calm = 0.82; G.tone = 0.062; rnd = G.rnd
    slab, wall, brass, copper, iron = stone('slab', '#747274', '#5a585b', 0.4, 0.7, 0.08, cracks=0), stone('wall', '#7c6858', '#564840', 0.8, 0.7, 0.3, cracks=0.3), plain('brass', '#d89c4c', 1, 0.28, bump=0.04), plain('copper', '#c08058', 1, 0.34, bump=0.05), plain('iron', '#4a4644', 0.7, 0.45, bump=0.05); glass, warm = plain('glass', '#ffd49a', glow=0.8), plain('warm', '#ffc070', glow=1.0)
    # The platform is a gear wheel; rings of plates, rivets, and smaller wheels inlaid beside the field.
    G.floor(slab, MID('panel', '#535156', '#48464b'), brass, star=12, layout='rings', step=1.6, shape=cog(15.2, 20, 1.5, 0.06), rim=False); m, d = Geo(), Geo()
    for r, w in ((12.35, 0.07), (13.35, 0.05)): m.band(circle(r + w, 160), circle(r - w, 160), -0.1, 0.025, 0.006)
    for i in range(60): a = i * T / 60; q = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]); o = np.array(polar(12.85, a)[:2]); m.band(np.array(rrect(0, 0, 0.5, 0.09, 0.03, 1)) @ q + o, np.array(rrect(0, 0, 0.1, 0.03, 0.01, 1)) @ q + o, -0.1, 0.02, 0.004)
    for sx in (-1, 1):
        for y, R, t in ((3.6, 1.25, 14), (5.72, 0.98, 11), (-3.6, 1.25, 14), (-5.72, 0.98, 11)):
            c = np.array((sx * 9.35, y)); O = np.array(cog(R, t, R * 0.16, 0.1)); m.band(c + O, c + O / np.linalg.norm(O, axis=1, keepdims=True) * R * 0.74, -0.1, 0.022, 0.005); m.band(circle(R * 0.24, 24, *c), circle(R * 0.1, 24, *c), -0.1, 0.022, 0.005)
    for i in range(20):
        for u in (0.2, 0.43): d.blob((*polar(14.55, (i + u) * T / 20 + 0.06)[:2], 0), (0.1, 0.1, 0.05), n=5, rough=0)
    G.add(m, copper, 'floor', ink=True); G.add(d, brass, 'floor', ink=True); G.edge(iron, brass, 1.3, 1, 0.18); q = Geo(); q.lathe([(6, -14), (8.5, -9), (9.5, -4.6), (12.4, -2.6), (13.2, -1.2)], (0, 0, 0), 32); G.add(q, wall)
    def runs(mat, c, R, teeth, thick, face, speed, **kw):  # a wheel that turns in the game
        q = Geo(); wheel(q, c, R, teeth, thick, face, **kw); G.add(q, mat, sharp=40, move=dict(do='turn', at=[float(v) for v in c], axis=[0, 0, 1] if face is None else [round(math.cos(face), 3), round(math.sin(face), 3), 0], speed=speed))
    g, b = Geo(), Geo(); runs(brass, (0, 0, -3.4), 19.6, 40, 1.3, None, 0.05, h=1.2, rim=0.84, spokes=0); runs(copper, (21.5, -9.5, -3.6), 7.4, 18, 1.1, None, -0.12, h=1.1); runs(copper, (-21.5, -9.5, -3.6), 7.4, 18, 1.1, None, -0.12, h=1.1, n=0.1)  # the wheels that turn below
    G.ground(stone('steam', '#e0d0c4', '#b8a498', 1, 0.2, 0.05, cracks=0), lambda x, y, r, a: -8.6 + 1.3 * swell(x, y, 0.13) + 0.45 * swell(x, y, 0.3, 3), r0=5)
    for sg in (-1, 1):  # trains of gears on both sides, in iron frames
        f = 0 if sg < 0 else math.pi; X = sg * 18.5
        for y, z, R, t, o, w, v in ((9.5, 4.2, 5.2, 22, 0.0, copper, 0.12), (1.9, 1.6, 2.9, 13, 0.0, brass, -0.203), (4.6, 8.6, 2.6, 12, 0.9, brass, -0.22), (-3.9, 3.6, 3.4, 15, 0.9, copper, 0.176)): runs(w, (X + sg * o, y, z), R, t, 0.75, f, v * sg, n=0.12 * R)
        for y, z, R, t, o in ((14.6, 9.6, 2.4, 11, 0.9), (-8.6, 0.4, 2.3, 11, 0.9)): wheel(g, (X + sg * o, y, z), R, t, 0.75, f, n=0.12 * R)
        e = Geo()
        for y, h in ((-6.4, 7.5), (4.6, 12.5), (15.8, 14)): e.box((X + sg * 2.4, y, -8), (0.9, 0.9, 8 + h), 0, 0.08); e.box((X + sg * 2.4, y, h), (1.3, 1.3, 0.5), 0, 0.08)
        for z, y0, y1 in ((3.9, -7, 16.4), (8.9, 4, 16.4)): e.box((X + sg * 2.4, (y0 + y1) / 2, z), (0.6, y1 - y0, 0.7), 0, 0.06)
        for y, z in ((9.5, 4.2), (1.9, 1.6), (4.6, 8.6), (14.6, 9.6), (-3.9, 3.6)): e.tube([(X - sg * 0.5, y, z), (X + sg * 2.6, y, z)], 0.24, 8)
        G.add(e, iron); p = Geo()  # copper pipes
        for o, r in ((0.0, 0.3), (0.9, 0.2)): p.tube([(sg * (15.6 + o), 15.5 + o, -8), (sg * (15.6 + o), 15.5 + o, 5 + o), (sg * (14.4 + o), 16.6 + o, 7 + o), (sg * (11.2 + o), 18.6 + o, 7.2 + o), (sg * 9.6, 21 + o, 7.2 + o)], r, 9, smooth=5)
        p.lathe([(0.42, 0), (0.46, 0.1), (0.46, 0.4), (0.42, 0.5)], (sg * 15.6, 15.5, 1.5), 12); G.add(p, copper)
    # Behind the rival: the great clock, lit from within, between two turrets; pendulums at its feet.
    y = 26.5; w = Geo(); w.box((0, y + 1.6, -9), (20.5, 3, 26.5), 0, 0.2); w.box((0, y + 1.4, 17), (22, 3.8, 0.9), 0, 0.12); w.box((0, y + 1.2, -0.8), (21.4, 3.8, 0.7), 0, 0.1)
    w.grid([[(-10.4, yy, 17.8), (10.4, yy, 17.8), (0, yy, 24.5)] for yy in (y, y + 3)], (False, True), (True, True)); G.add(w, wall); dial(G, brass, glass, iron, (0, y, 8.4), 7.7, -T / 4); G.lamp((0, y - 4, 8), '#ffc888', 900, 3)
    towers(G, wall, copper, warm, [(sg * 12.6, y + 1.5, 2.1, 15.5) for sg in (-1, 1)], -9, 'cone', 14, 3); runs(brass, (-7.6, y - 0.6, 18.4), 3.2, 14, 0.8, -T / 4, 0.25); runs(copper, (7.6, y - 0.6, 18.4), 3.2, 14, 0.8, -T / 4, -0.25); P, L = Geo(), Geo()
    def pendulum(x, y, top, long, R, a, P=P, L=L):
        s = -1 if y > 0 else 1; e = (x + long * math.sin(a), y, top - long * math.cos(a)); P.tube([(x, y, top), e], R * 0.07, 8); P.grid([[(e[0] + math.cos(t) * r, y + s * o * R, e[2] + math.sin(t) * r) for t in np.linspace(0, T, 28, endpoint=False)] for r, o in ((0.05 * R, 0.24), (0.55 * R, 0.2), (0.9 * R, 0.09), (R, 0), (0.9 * R, -0.09), (0.05 * R, -0.2))], (False, True), (True, True)); L.blob((e[0], y + s * 0.24 * R, e[2]), (R * 0.22,) * 3, n=8, rough=0); P.blob((x, y, top), (0.4, 0.4, 0.4), n=7, rough=0)
    for sg in (-1, 1): p, l = Geo(), Geo(); pendulum(sg * 9.4, 20.5, 14, 12.5, 1.7, 0, p, l); go = dict(do='swing', at=[sg * 9.4, 20.5, 14], axis=[0, 1, 0], amp=0.16, speed=1.25, phase=1.57 * (sg + 1)); G.add(p, brass, move=go); G.add(l, warm, move=go)
    e = Geo(); e.box((0, 20.9, 13.8), (22, 0.7, 0.8), 0, 0.08); [e.box((sg * 10.9, 20.9, -8), (0.8, 0.8, 22), 0, 0.08) for sg in (-1, 1)]
    # Behind the player: a second movement, larger and lost in the haze.
    for sg in (-1, 1): e.box((sg * 15, -34, -9), (1.4, 1.4, 31), 0, 0.12); pendulum(sg * 8.6, -33, 20.5, 16.5, 2.6, -sg * 0.2); wheel(b if sg > 0 else g, (sg * 20.5, -32.5, 9), 7.4, 22, 1.2, T / 4)
    e.box((0, -34, 20.5), (33, 1.3, 1.6), 0, 0.12); G.add(e, iron); wheel(g, (0, -35, 8.2), 6.4, 20, 1.1, T / 4); wheel(b, (0, -34, 20.8), 3.4, 14, 1.0, T / 4); G.add(P, brass); G.add(L, warm); G.add(g, brass, sharp=40); G.add(b, copper, sharp=40)
    towers(G, wall, copper, warm, [(*far(a, r), q, h) for a, r, q, h in ((0.12, 34, 2.6, 13), (0.42, 37, 3, 20), (0.8, 36, 2.4, 14), (2.34, 36, 2.4, 15), (2.72, 37, 3, 21), (3.02, 34, 2.6, 12), (3.5, 34, 3, 15), (3.85, 38, 2.6, 19), (5.57, 38, 2.6, 18), (5.92, 34, 3, 16))], -9, 'cone', 9, 2)
    lanterns(G, brass, warm, [polar(12.85, a)[:2] for a in (0.0, 0.78, 2.36, math.pi, -0.8, -2.34)], '#ffc27a', 70)
    G.info.update(fill=['#d8c4b4', '#5a4030', 0.7], fog=['#a87048', 52, 140], shade='#140a04', specks=dict(n=150, color='#ffdcb4', light=0.7, speed=0.3, size=0.1, sway=1.2))
