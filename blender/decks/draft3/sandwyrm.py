"""Two drafts for a new Sandwyrm; stills only, nothing here goes into assets/.
  python blender/decks/draft3/sandwyrm.py a|b --out=build/d3/a      a: the bread serpent that rings its own fire. b: carving knives for wings, ham between them."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
from kitchen import *

W = 'b' if 'b' in sys.argv[1:] else 'a'
m = Monster('sandwyrm', 'Sandwyrm', deck='Kitchen', role='recipe', needs=['loafric', 'emmentail', 'tomatoad'], attribute='FIRE', type='Dragon', level=7, atk=2800, defense=2200, accent='#ff6a2a', range='ranged', lore='Draft.')
lids_as_light(m)
C = np.array((0, 0, 2.15))                                                        # a: where the fire burns
if W == 'a':
    P0 = np.array([(-2.95, .75, 4.30), (-2.55, .85, 3.72), (-2.12, .80, 3.05), (-1.86, .70, 2.15), (-1.36, .60, .92), (0, .50, .32), (1.32, .38, .86), (1.84, .28, 2.10), (1.36, .16, 3.36), (.05, .02, 3.86), (-1.12, -.14, 3.26), (-1.52, -.32, 2.12), (-1.06, -.52, 1.04), (.10, -.74, .60), (1.40, -.92, .92), (2.28, -.98, 1.86), (2.52, -1.0, 2.98), (2.10, -1.12, 3.94), (1.44, -1.46, 4.44), (.98, -1.86, 4.50)])
    RAD = [.015, .06, .11, .16, .20, .235, .26, .28, .30, .32, .335, .345, .35, .35, .34, .32, .285, .25, .225, .205]
    YAW, PITCH = -34, 4
else:
    P0 = np.array([(2.55, .90, .15), (1.98, 1.20, -.22), (1.20, 1.35, -.30), (.42, 1.35, .02), (-.18, 1.22, .55), (-.42, 1.02, 1.22), (-.30, .74, 1.90), (.02, .42, 2.52), (.16, .12, 3.10), (.02, -.10, 3.62), (-.14, -.26, 4.12), (-.10, -.52, 4.58), (.0, -.98, 4.74)])
    RAD = [.012, .05, .09, .135, .18, .23, .29, .355, .38, .31, .25, .215, .20]
    YAW, PITCH = -24, 6
PT, RT = spline(P0, 9), spline(np.array(RAD)[:, None], 9)[:, 0]
DS = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PT, axis=0), axis=1))])
FULL = DS[-1]


def frame(s):
    p = np.array([np.interp(s, DS, PT[:, i]) for i in range(3)])
    a, b = (np.array([np.interp(np.clip(s + e, 0, FULL), DS, PT[:, i]) for i in range(3)]) for e in (-.06, .06))
    t = (b - a) / np.linalg.norm(b - a)
    if W == 'a':                                                                  # the belly lies to the fire all the way round
        d = (p - C) * (1, .25, 1); k = float(smoothstep(s, FULL - 1.5, FULL)); d = d / np.linalg.norm(d) * (1 - k) + np.array((0, 0, 1.)) * k
    else:
        k = float(smoothstep(s, FULL - 1.1, FULL)); u = 1 - float(smoothstep(s, .52 * FULL, .74 * FULL)); d = np.array((.95 * u, (1 - k) * (1 - .55 * u), .15 + k))   # the lower body turns its scored flank to us
    d = d - t * (d @ t); d /= np.linalg.norm(d)
    return p, t, np.cross(t, d), d, float(np.interp(s, DS, RT))


m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('hips', C, C + (0, 0, .3), 'root')
HD = P0[-1] + ((-.06, -.10, .0) if W == 'a' else (0, -.12, .0))
m.bone('head', HD, HD + (0, -.6, -.05), 'hips'); m.bone('jaw', HD + (0, -.02, -.12), HD + (0, -.6, -.22), 'head')
EY = HD + (.165, -.27, .125); m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'head')

# ---- the loaf that became a serpent
n_s, sides = int(FULL / .085), 30
v, f = [], []
SL = .86                                                                          # from one slash of the baker's blade to the next
A = np.linspace(-np.pi, np.pi, sides, endpoint=False)
on_ = lambda s: smoothstep(s, .10 * FULL, .20 * FULL) * smoothstep(s, FULL - .25, FULL - .9)
def slash(s, a):
    """How deep in a slash: long lenses that lie slanting across the back."""
    k = (s / SL + a * .22) % 1 - .5
    return np.clip(1 - np.abs(k) / .25, 0, 1) * np.clip(1 - np.abs(a) / 2.0, 0, 1) ** .5 * on_(s), k
for i in range(n_s + 1):
    s = FULL * i / n_s; p, t, sd, bk, r = frame(s)
    for a in A:
        q, k = slash(s, a); q = r * (1 - .10 * smoothstep(q, .1, .7) + .10 * math.exp(-((k - .34) / .08) ** 2) * float(on_(s)) * max(0, 1 - abs(a) / 2.0) + .05 * math.exp(-((abs(a) - 2.2) / .2) ** 2))
        v.append(p + sd * math.sin(a) * q + bk * math.cos(a) * q)
for i in range(n_s):
    f += [(i * sides + j, (i + 1) * sides + j, (i + 1) * sides + (j + 1) % sides, i * sides + (j + 1) % sides) for j in range(sides)]
for i, rev in ((0, 1), (n_s, 0)):
    c = len(v); v.append(frame(FULL * i / n_s)[0]); f += [(i * sides + j, i * sides + (j + 1) % sides, c)[::-1 if rev else 1] for j in range(sides)]
bag = Geo(v, f, sharp=180)
if sum(np.dot(bag.v[q[0]], np.cross(bag.v[q[1]], bag.v[q[2]])) for q in bag.f) < 0:
    bag.f = [q[::-1] for q in bag.f]
own = [(FULL * i / n_s, a, 0) for i in range(n_s + 1) for a in A] + [(0, 0, 0), (FULL, 0, 0)]
bag.p0 = bag.v.copy()
FS = np.linspace(0, FULL, 420); FR = [frame(s) for s in FS]; FP, FT, FB, FN = (np.array([q[i] for q in FR]) for i in range(4))


def along(t):
    w = np.stack([t.wx, t.wy, t.wz], 1); k = np.zeros(len(w), int)
    for a in range(0, len(w), 40000):
        k[a:a + 40000] = np.argmin(((w[a:a + 40000, None] - FP[None]) ** 2).sum(2), 1)
    d = w - FP[k]; s = FS[k] + (d * FT[k]).sum(1); d -= FT[k] * (d * FT[k]).sum(1)[:, None]
    return s.astype(np.float32), np.arctan2((d * FB[k]).sum(1), (d * FN[k]).sum(1)).astype(np.float32)


def hide(t):
    s, a = along(t); up = np.cos(a)
    t.paint(t.ramp(up + t.noise(.4, 3, 3, on='w') * .35, [(-1, '#3e1a0c'), (-.2, '#5e2a12'), (.4, '#8e4a1c'), (1, '#b87030')]))
    t.paint('#4a1e0e', smoothstep(t.noise(.30, 5, 3, on='w'), .1, .8) * .7)
    m_, _ = t.spots(.10, .012, 7, on='w', vary=.8, jitter=.95); t.light(.3, m_, '#ffd890').raise_(.004, m_)
    q, k = slash(s, a)
    # the oven is still inside: it shows where the crust has burst, most of all towards the fire
    hot = smoothstep(np.abs(a), .9, 2.0) if W == 'a' else smoothstep(s, .35 * FULL, .62 * FULL) * .9
    d, rim, _ = t.cells(.30, 9, on='w', jitter=.95); fl = t.soft(2.2 - np.abs(a), .05) * (1 - smoothstep(q, .0, .1)) * smoothstep(s, .04 * FULL, .15 * FULL)
    t.paint('#1e0a06', t.soft(.10 - rim, .04) * fl * .95).raise_(-.014, t.soft(.10 - rim, .05) * fl)
    t.paint('#ff7a14', t.soft(.075 - rim, .025) * fl * (.45 + .55 * hot)).paint('#ffd070', t.soft(.026 - rim, .015) * fl * hot)
    b = t.soft(np.abs(a) - (2.2 if W == 'a' else 2.35), .04); pl = (s / .17) % 1                             # belly: narrow plates of pale crumb
    t.paint(t.ramp(pl, [(0, '#6a3214'), (.18, '#c98c48'), (.65, '#eac688'), (1, '#ffe4b0')]), b).raise_(.012, pl * b)
    inn = smoothstep(q, .10, .34)                                                   # the slash: torn crumb, one lip burnt and lifted
    crumb(t, inn, 5, .9); t.shade(.30, inn, '#d8944a').shade(.45, inn * smoothstep(k, .05, -.25), '#a85a1c')
    lip = np.exp(-((k - .34) / .055) ** 2) * t.soft(1.9 - np.abs(a), .1) * on_(s)
    t.paint('#24100a', lip * .95).light(.4, np.exp(-((k - .28) / .03) ** 2) * t.soft(1.8 - np.abs(a), .1) * on_(s), '#ffd890').raise_(.014, lip)
    t.shade(.5, t.hollow, '#2a0e08')


m.add(satin(bag, hide), 'hips')

# ---- the crest: thorns of black crust, all swept back
cr = []
n_c = int(FULL / (.50 if W == 'a' else .34))
for i in range(n_c):
    s = FULL * (.06 + .90 * i / (n_c - 1)); p, t, sd, bk, r = frame(s); h = (.16 + 1.15 * r) * (.75 if i % 2 else 1.1)
    g = tube([(0, 0, -.06), (0, -.10 * h, h * .45), (0, -.42 * h, h * .85), (0, -.85 * h, h * 1.05)], [(.040 + .06 * r, .10 + .18 * r), (.035 + .04 * r, .08 + .13 * r), (.02, .05), (0, 0)], 10, 4, up=(0, 1, 0), sharp=180)
    g.p0 = g.v / h; g.v = g.v[:, :1] * sd + g.v[:, 1:2] * t + g.v[:, 2:] * bk + p + bk * r * .92
    if np.dot(np.cross(sd, t), bk) < 0:
        g.f = [q[::-1] for q in g.f]
    cr.append(g)
def thorn(t):
    t.paint(t.ramp(t.z, [(0, '#6a3212'), (.22, '#2e140c'), (.6, '#160c0c'), (1.05, '#0e0809')])); t.light(.5, t.edge(t.y, -.05, .05) * 0 + smoothstep(np.abs(t.n[:, 0]), .55, .1) * .22, '#d99a58')
m.add(satin(join(cr), thorn), 'hips')

# ---- the head: long, narrow, horns laid back
hs = [tube([HD + (0, .22, .0), HD + (0, -.02, .05), HD + (0, -.36, .02), HD + (0, -.74, -.05), HD + (0, -1.06, -.10)], [(.18, .18), (.215, .19), (.155, .13), (.10, .085), (.05, .05)], 20, 5)]
for q in (1, -1):
    hs += [tube([HD + (q * .12, .10, .12), HD + (q * .145, -.22, .155), HD + (q * .08, -.54, .07)], [.065, .07, .025], 10, 4), tube([HD + (q * .165, .10, -.05), HD + (q * .19, -.14, -.05), HD + (q * .11, -.46, -.07)], [.075, .075, .035], 10, 3), ball((.03, .06, .028), 10, 6).move(*(HD + (q * .04, -.99, -.055)))]
sku = fuse(hs, .025, 4, 6000)
def face(t):
    armour(HD[2] - .45, HD[2] + .25, seed=9)(t)
    y, x, z = t.wy - HD[1], np.abs(t.wx - HD[0]), t.wz - HD[2]; up = smoothstep(t.n[:, 2], .1, .5)
    for y0 in (.40, .62, .82):
        d = -y - y0 + .8 * x; t.paint(DARK, t.band(d, 0, .030, .006) * up).raise_(.012, t.soft(d, .008) * t.soft(.18 - d, .06) * up); t.light(.4, t.band(d, .026, .020, .006) * up, '#ffd890')
    t.paint('#1c0a06', t.soft(.10 - np.hypot((y + .28) * .62, (z - .115) * 1.4), .03) * smoothstep(np.abs(t.n[:, 0]), .2, .5) * .9)
    t.paint('#1c0a06', t.soft(.020 - np.hypot(x - .045, (y + 1.02) * .7), .005) * t.soft(z + .09, .01))
m.add(satin(sku, face), 'head')
jw = fuse([tube([HD + (0, .02, -.15), HD + (0, -.36, -.20), HD + (0, -.74, -.215), HD + (0, -.96, -.20)], [(.15, .06), (.105, .045), (.072, .036), (.04, .026)], 16, 5), tube([HD + (0, -.88, -.22), HD + (0, -.96, -.31), HD + (0, -.92, -.44)], [.036, .026, 0], 8, 3)], .023, 4, 1500)
def jaw_p(t):
    armour(HD[2] - .6, HD[2], seed=4)(t); t.paint('#ff7a1e', smoothstep(t.n[:, 2], .35, .7)); t.paint('#ffd070', smoothstep(t.n[:, 2], .6, .9) * t.soft(t.wy - HD[1] + .45, .2))
m.add(satin(jw, jaw_p), 'jaw')
m.add(needles(HD + (0, 0, -.115), ((-.98, .035, .11), (-.86, .062, .15), (-.74, .080, .08), (-.62, .095, .10), (-.50, .110, .065), (-.38, .130, .055)), -1), 'head')
m.add(needles(HD + (0, 0, -.19), ((-.90, .032, .10), (-.78, .054, .07), (-.66, .070, .07), (-.54, .084, .055)), 1), 'jaw')
def both_(fn):
    return [fn(1), fn(-1)]
def eyes(q):
    o = np.array(SLIT) * .125 * (1, 1); e = plate(o, .02, .015, 3, 3, 180).move(0, -.014, 0); r = np.linalg.norm(e.p0[:, [0, 2]] / (.125, .0425), axis=1); e.paint(OVEN).tint('#fff0b8', smoothstep(r, .85, .15))
    if q < 0:
        e.v = e.v * (-1, 1, 1); e.f = [x[::-1] for x in e.f]
    return e.rot(0, q * 14, 0).aim(HD + (q * .158, -.27, .125), (0, 0, 1), (q * .86, -.60, .16)).use('glow:' + OVEN)
for e in both_(eyes):
    m.add(e, 'lids')
for q in (1, -1):
    B = lambda *p: HD + np.array(p) * (q, 1, 1)
    m.add(satin(tube([B(.165, .06, .205), B(.20, -.14, .20), B(.175, -.34, .16), B(.10, -.56, .075)], [(.026, .022), (.040, .028), (.034, .024), (.012, .010)], 8, 4, sharp=180), armour(HD[2] - .3, HD[2] + .4, seed=2)), 'head')
    def horn(t):
        t.paint(t.ramp(t.z * 0 + smoothstep(t.wy, HD[1], HD[1] + 1.6), [(0, '#8a4a1c'), (.35, '#3a1a10'), (1, '#120a0a')])); g = np.sin(t.wy * 60) ; t.light(.25, smoothstep(g, .5, 1) * (t.wy < HD[1] + 1.0), '#d99a58').raise_(.006, g)
    m.add(satin(tube([B(.11, .06, .15), B(.18, .34, .32), B(.27, .82, .42), B(.36, 1.34, .36), B(.42, 1.78, .52)], [.075, .078, .058, .034, 0], 12, 5, sharp=180), horn), 'head')
    m.add(satin(tube([B(.15, .10, .00), B(.26, .38, .06), B(.38, .74, .08), B(.46, 1.06, .20)], [(.045, .075), (.04, .07), (.026, .04), (0, 0)], 10, 4, sharp=180), horn), 'head')
    if W == 'a':                                                                   # long whiskers of the eastern dragon: drawn threads of toffee-dark crust
        m.add(satin(tube([B(.07, -.86, -.08), B(.30, -.70, -.22), B(.56, -.20, -.30), B(.80, .45, -.12), B(1.02, 1.05, -.26)], [.022, .024, .019, .013, 0], 8, 6, sharp=180), lambda t: t.paint('#e0923a')), 'head')

if W == 'a':
    # ---- its own fire, in the middle of the ring
    g = ball(.36, 30, 18).move(*(C + (0, -.16, -.34)))
    def ember(t):
        seared(t, .4, 6, 0); d, rim, k = t.cells(.17, 6, jitter=.95, on='w'); t.paint('#ff6a12', t.soft(.17 - rim, .06)).paint('#ffd884', t.soft(.08 - rim, .04))
    m.add(matt(g, ember), 'hips')
    fl = []
    for x, y, h, w, sw in ((0, .16, 2.0, .47, .20), (-.24, .10, 1.28, .27, -.12), (.26, .06, 1.08, .25, .14)):    # one flame with two tongues
        g = tube([(x * .5, y, -.52), (x * .9, y, -.18), (x * 1.1 + sw * .4, y, h * .28), (x * 1.3 - sw * .5, y, h * .62), (x * 1.5 + sw, y, h)], [(w * .5, .10), (w, .15), (w * .74, .13), (w * .32, .08), (0, 0)], 16, 7, up=(0, 1, 0), sharp=180); g.paint('#ffd070').tint('#ff4206', smoothstep(g.v[:, 2], -.1, h * .8)); fl.append(g.move(*(C + (0, .02, -.22))))
    m.add(join(fl).use('glow:#ff7a1e'), 'hips')
else:
    # ---- wings: five carving knives each, ham between them
    for q in (1, -1):
        S = np.array((q, 1, 1)); W0, W1, W2 = (np.array(p) * S for p in ((.26, .26, 3.12), (1.05, .52, 4.02), (2.05, .42, 4.62)))
        m.add(satin(tube([W0 - np.array((.10, 0, .12)) * S, W0, (W0 + W1) / 2 + np.array((.02, .06, -.05)) * S, W1, (W1 + W2) / 2 + (0, -.03, .05), W2], [.12, .14, .115, .10, .085, .07], 14, 5, sharp=180), armour(2.4, 4.8, cracks=0)), 'hips')
        tips = [W2 + np.array(p) * S for p in ((.95, .10, 1.95), (2.10, .30, .95), (2.35, .55, -.45), (1.55, .75, -1.75), (.25, .85, -2.45))]
        fr = [[W2, W2 * .5 + t_ * .5 + np.array(b) * S, t_] for t_, b in zip(tips, ((-.12, -.05, .06), (.02, -.05, .18), (.12, 0, .16), (.16, .02, .06), (.14, .02, .0)))]
        short = [[a, b * .97 + a * .03, a * .20 + b * .18 + c * .62] for a, b, c in fr]
        mb = membrane(short + [[W2, W1 * .6 + W0 * .4 + np.array((.10, .30, -.60)) * S, W0 + np.array((.05, .45, -1.05)) * S], [W2, W1, W0 + np.array((0, .08, -.10)) * S]], scallop=.12, res=12, cross=9, thick=.022, sag=.12)
        def ham(t, W2=W2, S=S):
            d = np.stack([t.wx, t.wy, t.wz], 1) - W2; L = np.linalg.norm(d, axis=1); a = np.arctan2(d[:, 2], d[:, 0] * S[0])
            t.paint(t.ramp(L / 2.3, [(0, '#5a0a14'), (.3, '#b0242c'), (.65, '#ee5a48'), (1, '#ffa070')]))
            v_ = np.abs(t.noise(.10, 8, 2, on=(a * 1.7, L * .24, L * 0))); fat = t.soft(.07 - v_, .045) * smoothstep(L, .3, .8)
            t.paint('#ffe6cc', fat * .9).raise_(.006, fat); e = np.abs(t.noise(.40, 4, 2, on=(a * 1.3, L * .5, L * 0))); t.shade(.35, smoothstep(e, .4, .05), '#6a0a18')
        m.add(satin(mb, ham), 'hips')
        for c, ww in zip(fr, (.36, .44, .46, .42, .34)):                             # the knives: broad black forged blades, one bright ground edge
            D = c[2] - c[0]; Lk = float(np.linalg.norm(D)) * 1.10; ez = D / np.linalg.norm(D)
            h0 = .40 * Lk; o = np.array([(-.10, h0), (.0, h0 - .01), (.10, h0 + .01), (ww * .85, h0 + .10), (ww, h0 + .22), (ww * .97, .62 * Lk), (ww * .82, .76 * Lk), (ww * .50, .89 * Lk), (-.06, 1.02 * Lk), (-.13, .86 * Lk), (-.14, .64 * Lk), (-.13, .48 * Lk)])
            oo = np.concatenate([np.linspace(o[i], o[(i + 1) % len(o)], 5)[:-1] for i in range(len(o))]); g = plate(oo, .045, .006, 6, 1, 30); g.v[:, 1] *= np.interp(g.v[:, 0], [-.1, ww], [1.25, .35])
            if q > 0:
                g.v = g.v * (-1, 1, 1); g.f = [x[::-1] for x in g.f]; oo = oo * (-1, 1)
            g.p0 = g.v.copy()
            def steel(t, oo=oo, q=q, Lk=Lk, ww=ww):
                d_, _ = t._way(t.x, t.z, oo, True, 1); x = -q * t.x; cut_ = t.soft(x - ww * .10, .03) * t.soft(t.z - .43 * Lk, .02)
                t.paint('#dcd4d8', t.soft(.15 - d_, .010) * cut_).paint('#ffffff', t.soft(.035 - d_, .01) * cut_).paint('#0e0a10', t.band(d_, .158, .016, .006) * cut_)
                m_, _ = t.spots(.13, .03, 4, vary=.8, jitter=.95); t.light(.10, m_ * (1 - cut_), '#c8c0d0')
            hl = tube([(0, 0, -.02), (0, 0, .14 * Lk), (0, 0, .30 * Lk), (0, 0, h0 + .04)], [(.052, .050), (.070, .058), (.060, .052), (.085, .055)], 12, 4, sharp=180)
            m.add(satin(hl, lambda t: (oak(t, 2), t.shade(.35, 1., '#2a120a'))).aim(c[0] + (0, -.13, 0), ez, (0, -1, .1)), 'hips')
            m.add(iron(g, steel).aim(c[0] + (0, -.13, 0), ez, (0, -1, .1)), 'hips')
        m.add(iron(ball(.13, 14, 9).move(*(W2 + (0, -.06, 0)))), 'hips')

m.stance({'head': dict(rot=(PITCH, 0, YAW), scale=1.32 if W == 'a' else 1.28), 'jaw': (20, 0, 0)})
m.clip('idle', 30, {0: {}, 30: {}}, loop=True)
if __name__ == '__main__':
    import battle
    if W == 'b':
        battle.soften = lambda *a, **k: None                                         # the blades must stay flat and sharp
    m.finish(card=dict(clip='idle', frame=0, yaw=-12 if W == 'a' else 14, pitch=0 if W == 'a' else -12, zoom=1.42 if W == 'a' else 1.24, fov=36, shift=(0, 0) if W == 'a' else (.03, 0)), texture=2048)
