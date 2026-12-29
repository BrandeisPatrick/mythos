"""Two more drafts for Sandwyrm, no dragon any more; stills only.
  python blender/decks/draft3/sandwyrm_cd.py c|d --out=build/d3/c      c: a black bun, sprung open like a trap round one molten sun. d: a lance whose cone is the sandwich."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
from kitchen import *

W = 'd' if 'd' in sys.argv[1:] else 'c'
m = Monster('sandwyrm', 'Sandwyrm', deck='Kitchen', role='recipe', needs=['loafric', 'emmentail', 'tomatoad'], attribute='FIRE', type='Dragon', level=7, atk=2800, defense=2200, accent='#ff8a1e', range='ranged', lore='Draft.')
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('hips', (0, 0, 1), (0, 0, 1.3), 'root')
FIRE, HOT = '#ff7a12', '#ffe9a0'


def sweep_(path, rad, section, across, res=8):
    """A profile drawn along a curve. rad: (width, thickness), across: direction of the thickness. Own coordinates: (width -1..1, thickness -1..1, 0..1 along)."""
    P = spline(np.asarray(path, float), res); R = np.maximum(spline(np.asarray(rad, float), res), 1e-4); n, sec = len(P), np.asarray(section, float); K = len(sec)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Y = np.asarray(across, float); v, own = [], []
    for i in range(n):
        yy = Y[min(i * len(Y) // n, len(Y) - 1)] if Y.ndim == 2 else Y; s = np.cross(yy, T[i]); s /= np.linalg.norm(s); y = np.cross(T[i], s)
        for a, b in sec:
            v.append(P[i] + s * a * R[i, 0] + y * b * R[i, 1]); own.append((a, b, i / (n - 1)))
    f = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n - 1) for j in range(K)]
    for i, rev in ((0, 1), (n - 1, 0)):
        c = len(v); v.append(P[i]); own.append((0, 0, i / (n - 1))); f += [(i * K + j, i * K + (j + 1) % K, c)[::-1 if rev else 1] for j in range(K)]
    g = Geo(v, f, sharp=40)
    if sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]])) for q in g.f) < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.array(own); return g


SPEAR = [(-1, 0), (-.66, .34), (-.33, .67), (0, 1), (.33, .67), (.66, .34), (1, 0), (.66, -.34), (.33, -.67), (0, -1), (-.33, -.67), (-.66, -.34)]
A_ = np.linspace(0, 2 * np.pi, 100, endpoint=False)
hand = lambda R, k=.010, s=0: circle(R, 100) * (1 + k * np.sin(3 * A_ + s) + k * .7 * np.sin(5 * A_ + s * 2 + 1))[:, None]


def black_bun(R, seeds=True, seed=3):
    """Charcoal dough: black with a warm gloss, the oven alive in its cracks, pale gold sesame."""
    def fn(t):
        v = t.noise(.6, seed, 3, on='w'); up = np.abs(t.n[:, 2])
        t.paint(t.ramp(v + up * .5, [(-.8, '#140c0a'), (0, '#2c1812'), (.6, '#4a2818'), (1.2, '#6c3c20')]))
        d, rim, _ = t.cells(.46, seed + 2, on='w', jitter=.95); w = smoothstep(t.noise(.9, seed + 4, 2, on='w'), -.25, .35)
        t.paint('#050304', t.soft(.075 - rim, .03) * w).raise_(-.022, t.soft(.09 - rim, .05) * w); t.paint('#e04a08', t.soft(.042 - rim, .02) * w).paint('#ffb43c', t.soft(.016 - rim, .010) * w)
        if seeds:
            sesame(t, .21, .052, 3, smoothstep(up + t.noise(.4, 9, 1) * .12, .28, .5) * (1 - t.soft(.10 - rim, .03) * w))
        t.shade(.5, t.hollow, '#050304')
    return fn


def heart(t, R, seed=4):
    """The cut face: crumb, golden and glowing in the middle, burnt to coal at the rim."""
    q = np.hypot(t.x, t.y) / R; crumb(t, 1., seed, 1.7, '#f0b45a'); w = q + t.noise(.35, seed, 3) * .10
    t.shade(.45, 1., '#a8561c'); t.paint('#8a4416', smoothstep(w, .68, .86) * .85); t.paint('#3a180c', smoothstep(w, .88, .97))


if W == 'c':
    R, HY, HZ = 1.85, 1.62, 1.55
    half = lambda up: (lambda g: g.move(0, -HY, 0).rot(up, 0, 0).move(0, HY, HZ))
    UP, LOW = half(-54), half(15)
    def skin(face_up):
        b = black_bun(R, True)
        def fn(t):
            b(t); q = np.hypot(t.x, t.y) / R; k = t.soft((t.z - .80 if face_up else .035 - t.z), .02) * t.soft(.985 - q, .02); c0, h0 = t.col.copy(), t.h.copy(); heart(t, R, 4 + face_up)
            t.col[:] = c0 * (1 - k[:, None]) + t.col * k[:, None]; t.h[:] = h0 * (1 - k) + t.h * k
        return fn
    lo = lathe([(0, .84), (R * .5, .84), (R * .93, .85), (R * .99, .80), (R * 1.0, .62), (R * .97, .36), (R * .82, .12), (R * .55, .01), (0, 0)], 90, 3, 180); lo.p0 = lo.v.copy(); m.add(LOW(matt(lo, skin(True)).move(0, 0, -.86)), 'hips')
    tp = lathe([(0, 0), (R * .5, 0), (R * .95, -.005), (R * 1.01, .06), (R * 1.03, .26), (R * .97, .62), (R * .80, .98), (R * .52, 1.24), (R * .25, 1.34), (0, 1.36)], 90, 3, 180); tp.p0 = tp.v.copy(); m.add(UP(matt(tp, skin(False)).move(0, 0, .03)), 'hips')
    # the rim of both halves: a black iron band with swept saw teeth, ground bright
    for T_, s, n in ((UP, 1, 17), (LOW, -1, 17)):
        band = ring(R * 1.03, .085, 90, 10); m.add(T_(iron(band, forged).move(0, 0, .05 * s)), 'hips')
        te = []
        for i in range(n):
            a = 2 * math.pi * (i + (.5 if s < 0 else 0)) / n
            if math.cos(a - math.pi / 2) > .86:
                continue
            c, e = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
            te.append(sweep_([c * R * 1.05 - e * .02, c * (R + .32) + e * .03, c * (R + .58) + e * .16 - (0, 0, .05 * s), c * (R + .74) + e * .38 - (0, 0, .14 * s)], [(.30, .06), (.22, .05), (.12, .035), (0, 0)], SPEAR, (0, 0, 1), 6))
        def tooth(t):
            e = np.abs(t.x); t.paint('#c9c2c6', t.soft(e - .62, .05) * smoothstep(t.z, .10, .25)).paint('#fff8ee', t.soft(e - .86, .04) * smoothstep(t.z, .12, .3)); t.light(.5, smoothstep(t.z, .7, 1), '#ffffff')
        m.add(T_(iron(join(te), tooth)).move(0, 0, .0), 'hips')
    hg = [tube([(-.62, HY + .22, HZ), (0, HY + .22, HZ), (.62, HY + .22, HZ)], [.17, .17, .17], 18, 2, cap='flat', sharp=40)]; m.add(iron(join(hg), forged), 'hips')
    # the sun between them, and the cheese that will not let go
    S = np.array((0, -.22, 2.02)); k = ball(.58, 48, 30); d = k.v / .58; k.v *= (1 + .035 * np.sin(d[:, :1] * 6 + 1) * np.cos(d[:, 2:] * 5) + .02 * np.sin(d[:, 1:2] * 11)); q = np.sin(d[:, 0] * 5 + d[:, 2] * 4) * .5 + np.sin(d[:, 2] * 9 - d[:, 0] * 3) * .5
    k.paint('#ff9a1c').tint('#ffd860', smoothstep(q, -.2, .8)).tint('#fffbe2', smoothstep(-d[:, 1] * .8 + d[:, 0] * .35 + d[:, 2] * .3, .45, 1.)); m.add(k.move(*S).use('glow:' + FIRE), 'hips')
    for T_, z, sd in ((UP, -.045, 2), (LOW, .045, 5)):                               # molten cheese has run over both faces
        rr = 1.02 + .16 * np.sin(A_ * 5 + sd) + .10 * np.sin(A_ * 9 + sd * 2) + .05 * np.sin(A_ * 17 + sd); o = circle(1., 100) * rr[:, None]
        g = slab(o, [(0, 0, .055), (.6, 0, .055), (.92, 0, .045), (1, .0, .015), (1, 0, -.02), (.6, 0, -.03), (0, 0, -.03)]); q = np.hypot(g.v[:, 0], g.v[:, 1]); g.paint('#ffd24a').tint('#f07a08', smoothstep(q, .45, 1.15))
        if z < 0:
            g.v[:, 2] *= -1; g.f = [x[::-1] for x in g.f]
        g.p0 = g.v.copy()
        def pool(t):
            q = np.hypot(t.x, t.y); t.paint(t.ramp(q, [(.2, '#ffc23a'), (.6, '#ee9414'), (1.0, '#c9640c'), (1.2, '#a84a08')])); t.shade(.3, t.hollow, '#6a2408')
        m.add(T_(wet(g, pool).move(0, 0, z)), 'hips')
    th = []; rs = np.random.RandomState(4)
    for i in range(9):
        a = 2 * math.pi * (i + rs.uniform(-.2, .2)) / 9; u = np.array((math.cos(a), math.sin(a), 0)); w = rs.uniform(.045, .10)
        for T_, z in ((UP, -.05), (LOW, .05)):
            e = Geo([tuple(u * rs.uniform(.70, .92))], []); e.v = e.v + (0, 0, z); p = T_(e).v[0]; b = S + (p - S) / np.linalg.norm(p - S) * .47
            th.append(tube([p + (p - b) * .10, p * .86 + b * .14, p * .45 + b * .55 - (0, 0, .04), b], [w * 2.6, w * 1.1, w * .55, w * 2.4], 10, 6, sharp=180))
    def pull(t):
        t.paint(t.ramp(t.n[:, 2], [(-1, '#d96a0c'), (0, '#f59a18'), (1, '#ffd45a')])); t.light(.4, smoothstep(np.linalg.norm(np.stack([t.wx, t.wy, t.wz], 1) - S, axis=1), 1.1, .65), '#fff0b0')
    m.add(wet(join(th), pull), 'hips')
    CARD = dict(yaw=-44, pitch=6, zoom=1.25, fov=36)
else:
    TILT = -50; T_ = lambda g: g.rot(0, TILT, 0).rot(0, 0, 14).move(0, 0, 2.2)
    def add(g): m.add(T_(g), 'hips')
    # the shaft: one spit of iron from pommel to point
    add(iron(tube([(0, 0, -2.9), (0, 0, -1.6), (0, 0, -.2), (0, 0, 3.4)], [.075, .085, .11, .11], 14, 3), forged)); add(iron(ring(.27, .062, 28, 10).rot(90, 0, 0).move(0, 0, -3.18), forged))
    gr = tube([(0, 0, -2.30), (0, 0, -2.1), (0, 0, -1.4), (0, 0, -.95), (0, 0, -.82)], [.14, .19, .16, .20, .16], 16, 5, sharp=180); add(satin(gr, lambda t: (oak(t, 2), t.shade(.7, t.band((t.z * 6) % 1, .5, .16, .03), '#0c0606')))); add(iron(lathe([(0, -.95), (.20, -.95), (.24, -.88), (.20, -.80), (0, -.80)], 24, 1, 40)))
    # the cone: every layer smaller than the last, towards the point
    def leaf_(R, z, sd):
        g = lettuce(circle(R, 90), inner=.6, out=.22 * R ** .5, waves=12, amp=.075, droop=.16, seed=sd, seg=130, rows=5); a = g.art; g.art = lambda t: (a(t), t.shade(.82, 1., '#12301e'), t.paint('#3a2412', smoothstep(t.y + t.noise(.14, 3, 2) * .12, .84, 1.) * .8)); add(g.move(0, 0, z))
    def patty_(R, z, sd, h=.32):
        wv = lambda s, k: ((.030 * np.sin(s * 44 + sd) + .022 * np.sin(s * 94 + 2 * sd)) * (k > .7), 0); add(matt(cutlet(hand(R, .014, sd), h, .42, 5, wave=wv), lambda t: seared(t, R, 4 + sd)).move(0, 0, z))
    def cheese_(R, z, sd, ln):
        dr = drips(11, 0, ln, .075, sd); add(satin(melt(circle(R, 150), [(0, .04), (R * .5, .04), (R * .9, .04), (R * .97, .01), (R * 1.01, -.08), (R * 1.03, -.20), (R * 1.04, -.34), (R * 1.05, -.62)], lambda a: R * 1.05 + dr(a), .052, rows=13), amber()).move(0, 0, z))
    def bread_(R, z, h=.26):
        o = hand(R, .012, z); add(satin(cutlet(o, h, .4, 5), lambda t: toasted(t, o, 5)).move(0, 0, z))
    def ham__(R, z, sd):
        g = frill(circle(R, 90), inner=.6, out=.20, waves=9, amp=.09, droop=.12, seed=sd, seg=120, rows=6)
        def fn(t):
            t.paint(t.ramp(t.y, [(0, '#7c1c22'), (.6, '#a02c30'), (.88, '#c85a4c'), (.95, '#ffe0c8'), (1, '#e8b48c')])); s = np.abs(t.noise(.10, 5, 2, on=(t.x, t.y * .3, t.x * 0))); t.paint('#ffd0c0', t.soft(.05 - s, .04) * .7); t.shade(.45, t.hollow, '#5a0e18')
        add(satin(g, fn).move(0, 0, z))
    RG = 1.62; lo = bun_low(hand(RG, .010), .78, 6)                                # the lower bun is the guard for the hand
    def low_p(t):
        brioche(t, -.1, 1.2, 3); q = np.hypot(t.x, t.y) / RG; t.paint(t.ramp(q, [(.80, '#e8b66a'), (.92, '#a55c22'), (.98, '#4a200c')]), smoothstep(t.n[:, 2], .6, .85)); t.paint('#f0c47c', t.band(t.z, .76, .06, .015) * .8 * (t.n[:, 2] < .7))
    add(wet(lo, low_p).move(0, 0, -.62))
    leaf_(1.46, .20, 4); patty_(1.44, .24, 1); cheese_(1.45, .55, 3, (.05, .50)); ham__(1.20, .70, 2); bread_(1.24, .76); leaf_(1.02, 1.08, 8); patty_(1.04, 1.10, 5, .30); cheese_(1.05, 1.39, 6, (.04, .40)); ham__(.80, 1.52, 5); bread_(.84, 1.57, .22); patty_(.70, 1.82, 7, .24); cheese_(.71, 2.05, 9, (.03, .30))
    tp = bun_top(hand(.62, .010, 2), .62, res=6, lip=.10)
    def crown(t):
        brioche(t, .0, .55, 7); sesame(t, .13, .034, 3, smoothstep(t.n[:, 2], .15, .4))
    add(wet(tp, crown).move(0, 0, 2.13))
    # the point: a long blade, black at the bread, white-hot at the end
    add(iron(lathe([(0, 2.62), (.26, 2.62), (.30, 2.70), (.24, 2.80), (.17, 2.92), (0, 2.92)], 24, 2, 40), forged))
    bl = sweep_([(0, 0, z) for z in (2.78, 3.1, 3.7, 4.6, 5.6, 6.5, 7.3)], [(.13, .11), (.44, .15), (.62, .14), (.50, .12), (.32, .09), (.15, .05), (0, 0)], SPEAR, (0, 1, 0), 9)
    def point_(t):
        e = np.abs(t.x); d, _, _ = t.cells(.16, 4, on='w', jitter=.9); t.light(.14, smoothstep(d, .5, .1), '#a8a0b0'); t.paint('#d8d0d4', t.soft(e - .70, .04) * t.soft(.55 - t.z, .1)); h = smoothstep(t.z + t.noise(.3, 4, 2, on='w') * .05 + e * .05, .22, .95)
        t.paint('#8a1804', smoothstep(h, .05, .30) * .9).paint('#f05408', smoothstep(h, .28, .55)).paint('#ffb42e', smoothstep(h, .55, .80)).paint('#fff2c0', smoothstep(h, .82, 1.))
    add(iron(bl, point_))
    fl = []                                                                       # the fire stands round the root of the blade like a torch
    for i in range(9):
        a = 2 * math.pi * i / 9 + .3; h = (1.75, 1.15, 1.45)[i % 3]; c, d = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); z = np.array((0, 0, 1.)); b = z * 2.72
        g = sweep_([b + c * .22, b + c * .52 + z * h * .18, b + c * .66 + d * .05 + z * h * .42, b + c * .50 + d * .16 + z * h * .74, b + c * .62 + d * .22 + z * h * 1.05], [(.12, .06), (.25, .09), (.24, .08), (.12, .05), (0, 0)], [(math.cos(x), math.sin(x)) for x in np.arange(12) * math.pi / 6], c, 6)
        g.paint('#ffd44a').tint('#ff6a08', smoothstep(g.p0[:, 2], .15, .60)).tint('#d42c02', smoothstep(g.p0[:, 2], .55, 1.)); fl.append(g)
    add(join(fl).use('glow:' + FIRE)); CARD = dict(yaw=-14, pitch=4, zoom=1.15, fov=34)

m.clip('idle', 30, {0: {}, 30: {}}, loop=True)
if __name__ == '__main__':
    import battle
    battle.soften = lambda *a, **k: None
    m.finish(card=dict(clip='idle', frame=0, **CARD), texture=2048)
