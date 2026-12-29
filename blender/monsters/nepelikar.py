"""Nepelikar, Maiden of the Sweet Well: one pitcher as tall as a gate that opens like an iron maiden. Two doors of its own rind, thorns on their inner side, thorns behind them,
and between them the light of the acid. A lid like an upper jaw stands over the ribbed lip."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('nepelikar', 'Nepelikar, Maiden of the Sweet Well', deck='Garden', role='small', attribute='WATER', type='Plant', level=4, atk=1600, defense=1800, accent='#b8ff2a',
            range='ranged', reach=5.9, lore='It smells of honey, it stands open day and night, and it has never let a guest go.')
WINE = ('#0c0206', '#2c0614', '#5c0e24', '#8c2434')
ACID = '#b8ff2a'
KZ = .80                                                                      # the draft was a head taller
zz = np.array([0, .12, .45, .95, 1.5, 2.0, 2.45, 2.75, 2.95]) * KZ; rr = np.array([.42, .62, .84, .95, .92, .80, .68, .66, .74]) * .86
TOP = 2.95 * KZ
_s = spline(np.stack([zz, rr], 1), 14)
RZ = lambda z: np.interp(z, _s[:, 0], _s[:, 1])
OP = .80
Hq = lambda q: A_(q * math.sin(OP) * .69, -math.cos(OP) * .69, 0)
HL_ = A_(0, .69, TOP + .03)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', (0, 0, .05), (0, 0, .8), 'root')
m.bone('doorL', Hq(1) + UP * .2, Hq(1) + UP * 1.2, 'body'); m.bone('doorR', Hq(-1) + UP * .2, Hq(-1) + UP * 1.2, 'body')
m.bone('lid', HL_, HL_ + A_(0, -.1, .4), 'body')
A = Actor(m, arms=(), legs=())


def wall(hot):
    def fn(t):
        a, inn, z = t.x, smoothstep(-t.y, -.2, .2), t.z / KZ
        k = np.abs((a * 8 / pi) % 1 - .5) * 2; n = t.noise(.30, 5, 2, on=(a * .8, a * 0, z), stretch=(1, 1, 1.6)); v = 1 - smoothstep(np.abs(n), .02, .10)
        t.paint(t.ramp(z, [(0, WINE[1]), (1.0, WINE[2]), (2.2, WINE[1]), (2.95, WINE[3])])).shade(.75, smoothstep(k, .72, 1), WINE[0]).shade(.6, v, WINE[0]).light(.20, smoothstep(-k, -.25, 0), '#f08a5a').raise_(.012, 1 - v)
        s, _ = t.spots(.16, .03, 4, on=(a * .8, a * 0, z), vary=.8); t.paint('#a83a3a', s * .5 * (1 - inn))
        for q in (.32, 1.45, 2.55):
            t.paint('#c8883a', t.band(z, q, .075, .008) * (1 - inn)).raise_(.02, t.band(z, q, .1, .02))
        t.paint(t.ramp(z, [(0, '#9cce30'), (1.0, '#4f8a1a'), (2.6, '#1f3e10')]) if hot else t.ramp(z, [(0, '#5a7a1a'), (.7, '#2c2010'), (2.8, '#1c0810')]), inn).shade(.5, inn * smoothstep(k, .6, 1), '#0a1404').shade(.6, smoothstep(t.hollow, .3, .95) * (1 - inn), WINE[0])
    return fn


def shell(a0, a1, n=22, nz=22, lo=0., hi=TOP, hot=1, th=.10):
    """A piece of the wall between two angles, thick, with closed edges. 0 looks at the enemy."""
    A2, Z = np.linspace(a0, a1, n), np.linspace(lo, hi, nz); W_, F0, f = [], [], []
    for sd, off in ((1, 0.), (-1, -th)):
        for z in Z:
            r = RZ(z) + off; W_.append(np.stack([r * np.sin(A2), -r * np.cos(A2), np.full(n, z)], 1)); F0.append(np.stack([A2, np.full(n, float(sd)), np.full(n, z)], 1))
    N1 = n * nz
    for j in range(nz - 1):
        for i in range(n - 1):
            a = j * n + i; f += [(a, a + 1, a + n + 1, a + n), (N1 + a, N1 + a + n, N1 + a + n + 1, N1 + a + 1)]
        for i, fl in ((0, 1), (n - 1, -1)):
            a = j * n + i; f.append((a, a + n, N1 + a + n, N1 + a)[::fl])
    for j, fl in ((0, -1), (nz - 1, 1)):
        for i in range(n - 1):
            a = j * n + i; f.append((a, a + 1, N1 + a + 1, N1 + a)[::fl])
    g = Geo(np.vstack(W_), f, sharp=50); g.p0 = np.vstack(F0); k = (nz // 2) * n + n // 2
    if g.normals()[k] @ (g.v[k] * [1, 1, 0]) < 0: g.f = [q[::-1] for q in g.f]
    return matt(g).brush(wall(hot))


TH = dict(cols=('#3a2408', '#e8c070', '#fffbe0'))
OPEN = 104
m.add(shell(OP, 2 * pi - OP, n=52), 'body')
turnz = lambda b: np.array(Matrix.Rotation(math.radians(b), 3, 'Z'))
for q, b in ((1, 'doorL'), (-1, 'doorR')):                                     # the doors, modelled open
    g = shell(*sorted((0., q * OP)), n=13, lo=.10 * KZ, hi=2.82 * KZ, hot=0); M_ = turnz(q * OPEN); g.v = (g.v - Hq(q)) @ M_.T + Hq(q); m.add(g, b)
    for i, z in enumerate((.50, .88, 1.26, 1.64, 2.02, 2.40)):
        for a in ((.18, .55) if i % 2 else (.36,)):
            r = RZ(z * KZ) - .08; p = (A_(q * math.sin(a) * r, -math.cos(a) * r, z * KZ) - Hq(q)) @ M_.T + Hq(q); thorn(m, p, M_ @ A_(-q * math.sin(a), math.cos(a), 0), .40, .055, b, **TH)
for i, z in enumerate((.95, 1.65, 2.35)):
    for a in np.radians((168, 192)):
        r = RZ(z * KZ) - .08; thorn(m, (math.sin(a) * r, -math.cos(a) * r, z * KZ), (-math.sin(a), math.cos(a), 0), .48, .058, 'body', **TH)

# ---- the back, which its own player sees: two tall splits in the rind, the acid shines out, thorns stand along the seams
on = lambda b, z, h=0.: A_(math.sin(b) * (RZ(z * KZ) + h), -math.cos(b) * (RZ(z * KZ) + h), z * KZ)
for s_, q in ((135, 1), (225, -1)):
    b0 = math.radians(s_); Zs = np.linspace(.42, 2.40, 19); wd = lambda z: .155 * max(math.sin(pi * (z - .42) / 1.98), 0) ** .75 / RZ(z * KZ); bow = lambda z: b0 + q * .10 * math.sin(pi * (z - .42) / 1.98 * 2)
    G_ = np.array([[on(bow(z) + wd(z) * u, z, .012 + .02 * (1 - u * u)) for u in np.linspace(-1, 1, 7)] for z in Zs])
    f = [(j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7) for j in range(18) for i in range(6)]
    g = Geo(G_.reshape(-1, 3), f, sharp=180)
    if g.normals()[9 * 7 + 3] @ A_(math.sin(b0), -math.cos(b0), 0) < 0: g.f = [k[::-1] for k in g.f]
    g.col[:, :3] = mix('#b6dc48', '#356b12', smoothstep(np.tile(np.abs(np.linspace(-1, 1, 7)), 19), .0, .8)); m.add(g.use('glow:#4c7a16'), 'body')  # a dim light: brighter it burns the whole back white
    E = [on(bow(z) + (wd(z) + .035), z, .02) for z in Zs] + [on(bow(z) - (wd(z) + .035), z, .02) for z in Zs[::-1]]; E.append(E[0])
    m.add(matt(tube(E, .052, 9, 1, sharp=180)).brush(lambda t: (t.paint('#7a1428').light(.4, smoothstep(t.n[:, 2], -.2, .9), '#f08a4a').shade(.6, smoothstep(np.abs((t.z / .06) % 1 - .5), .3, .5), '#1c0208'))), 'body')
    for z in (.78, 1.38, 1.98):
        for u in (1, -1):
            b = bow(z) + u * (wd(z) + .06); d = A_(math.sin(b), -math.cos(b), 0); thorn(m, on(b, z, .02), unit(d + A_(math.cos(b), math.sin(b), 0) * u * -.55 + UP * .25), .40, .058, 'body', **TH)

# ---- the acid
m.bone('acid', (0, .05, .22), (0, .05, .5), 'body'); m.bone('glow', (0, .50, 1.2), (0, .50, 1.5), 'body')
m.add(alight(ball((.54, .50, .14), 26, 14).move(0, .05, .24), '#a6e030', '#3f7a10', (0, -.1, .38), .50), 'acid')


def glands(t):
    """The inner wall of the well, not a lamp any more: dark green flesh with ribs that run up, veins, and rows of glands of which only the drops shine."""
    x, z = t.x, t.z + .90; k = np.abs((x / .13) % 1 - .5) * 2; n = t.noise(.22, 5, 2, stretch=(1, 1, 1.6)); v = 1 - smoothstep(np.abs(n), .02, .10)
    t.paint(t.ramp(z, [(0, '#a8dc2c'), (.45, '#5f9a1c'), (1.1, '#35661a'), (1.8, '#1c3a12')])).shade(.55, smoothstep(k, .45, 1), '#0c1e08').light(.22, smoothstep(-k, -.35, 0), '#c8f060').shade(.45, v, '#0f2408').raise_(.014, 1 - k)
    q = np.round(z / .21); u = x / .13 + .5 * (q % 2); d = np.hypot((u - np.floor(u) - .5) * .13, z - q * .21)
    t.shade(.7, smoothstep(-d, -.050, -.034), '#123008').paint('#e6ff8a', smoothstep(-d, -.034, -.026) * smoothstep(-z, -1.62, -1.45)).raise_(.02, smoothstep(-d, -.045, -.02))


gl = ball((.39, .14, .86), 34, 28); gl.p0 = gl.v.copy()
m.add(matt(gl.move(0, .50, 1.10)).brush(glands), 'glow')


# ---- lip and lid
def lipart(t):
    k = np.abs((t.z / .055) % 1 - .5) * 2
    t.paint('#7a1428').light(.45, smoothstep(-k, -.4, 0), '#f08a4a').shade(.7, smoothstep(k, .55, 1), '#1c0208').raise_(.012, 1 - k)


m.add(matt(tube([A_(math.sin(b) * .67, -math.cos(b) * .67, TOP + .03) for b in np.linspace(OP, 2 * pi - OP, 36)], .125, 12, 1, sharp=180)).brush(lipart), 'body')
for i in range(12):
    b = OP + (2 * pi - 2 * OP) * (i + .5) / 12
    if abs(b - pi) < .5: continue
    d = A_(math.sin(b), -math.cos(b), 0); thorn(m, d * .71 + UP * (TOP + .09), unit(d * .6 + UP), .44, .055, 'body', bend=tuple(-d * .14))
LD = [A_(0, .71, TOP + .03), A_(0, .68, TOP + .64), A_(0, .16, TOP + 1.0), A_(0, -.66, TOP + .97)]; LS = lambda t: np.sin(pi * np.clip(t * .92 + .08, 0, 1) ** .9) ** .55
lay = Lay(LD, (0, .3, 1), -.44, (.03, .8), 0, 1.62)
m.add(strip(lay, (0, .3, 1), 1.62, LS, thick=.09, n=16, k=13).use('cloth').brush(armourart(lay.L, 1.62, LS, cols=WINE, trim='#c8883a', wide=.035, ribs=6, inner=.07)), 'lid')
for x, y in ((0, -.34), (.34, -.12), (-.34, -.12), (.18, .18), (-.18, .18)):
    thorn(m, (x, y, TOP + .90 - .12 * abs(x)), (0, -.05, -1), .42, .058, 'lid', **TH)
roots(m, (0, 0, 0), 'root', 7, 1.12, .17, .45, ('#080504', '#241a16', '#6a5240'))

# ---- effects: a gulp of acid; where it lands two walls of thorn stand up and shut
MO = A_(0, -.55, 1.35); HITP = A_(0, -5.9, 0)
DR = []
for i in range(4):
    b = fxbone(m, f'fx_drop{i}', MO); r = (.24, .15, .12, .09)[i]
    m.add(alight(ball((r, r * 1.25, r), 16, 10).move(*MO), '#fbffd8', ACID, MO + A_(0, -.06, .04), r * 1.4), b); DR.append(b)
for q, b in ((1, 'fx_a'), (-1, 'fx_b')):
    p = HITP + A_(q * .95, 0, 0); fxbone(m, b, p)
    g = shell(-.75, .75, n=13, nz=11, hot=0); k = .62; g.v = ((g.v * k) @ turnz(q * 90).T) + HITP + A_(q * .30, 0, 0); m.add(g, b)
    for i, z in enumerate((.45, .95, 1.4)):
        for a in ((-.35, .35) if i % 2 else (0.,)):
            r = RZ(z * KZ / k * .62) * k - .04; v = turnz(q * 90) @ A_(math.sin(a), -math.cos(a), 0); thorn(m, HITP + A_(q * .30, 0, 0) + v * r + UP * z, -v, .36, .05, b, **TH)
fxbone(m, 'fx_guard', (0, 0, .04)); m.add(fxring(1.75, .20, '#fbffd8', ACID, .7).move(0, 0, .04), 'fx_guard')

ACC = ('#fdffd8', '#d6ff5a', '#8fd41e')
J0, J1 = A_(0, -.85, 1.75), A_(0, -5.8, .45)                                 # one thick jet in a bow, in five pieces that lie half over one another, so that it stays closed however far away the enemy stands
bow_ = lambda q: J0 + (J1 - J0) * q + UP * 1.35 * 4 * q * (1 - q)
JET = [jetpiece(m, f'fx_jet{i}', [bow_((i + j / 4 * 2) / 6) for j in range(5)], .17 + .025 * i, .20 + .025 * i, ACC) for i in range(5)]
SPL = splash(m, 'fx_splash', HITP + UP * .05, .72, 1.25, ACC)

# ---- moves: it stands open and waits; everything it does is a door
doors = lambda k: {'doorL': (0, 0, -OPEN * k), 'doorR': (0, 0, OPEN * k)}       # 0 open, 1 shut, below 0 flung wide
A.ready = doors(0) | {'root': (0, 0, 0), '@root': (0, 0, 0), 'body': (0, 0, 0), '*body': (1, 1, 1), 'lid': (0, 0, 0), '*acid': (1, 1, 1), '*glow': (1, 1, 1)}
A.play('idle', 112, {28: doors(.10) | {'lid': (7, 0, 0), '*glow': (1.10, 1.03, 1.10), 'body': (0, 1, 0)}, 56: doors(-.05) | {'lid': (-4, 0, 0), '*glow': (.92, .98, .92), 'body': (1, 0, 0)}, 84: doors(.12) | {'lid': (8, 0, 0), '*glow': (1.10, 1.03, 1.10), 'body': (0, -1, 0)}}, loop=True, step=4)
HIT = 45
shut = doors(.99) | {'lid': (40, 0, 0), '*glow': (.7, .7, .7), 'body': (-7, 0, 0), '*body': (1.04, .97, 1.04)}
burst = doors(-.22) | {'lid': (-22, 0, 0), '*glow': (1.35, 1.1, 1.2), '*acid': (1.1, 1.1, 1.1), 'body': (13, 0, 0), '*body': (.97, 1.04, .97), '@root': (0, -.18, 0)}
K = {}
for i, b in enumerate(JET):
    f = 21 + int(1.5 * i); show(K, b, (f, (.6, .05, .6)), (f + 1, (1, .5, 1)), (f + 2, 1.0), (f + 9, 1.05), (f + 11, (.75, 1, .75)), (f + 13, (.04, 1, .04)))
for i, b in enumerate(DR):                                                   # drops that fly beside it
    f = 23 + 2 * i; x = (.25, -.28, .30, -.22)[i]; Q = [bow_(j / 9) + A_(x * (j / 9), 0, .25 - .3 * (j / 9) ** 2) - MO for j in range(10)]
    show(K, b, (f, .3, tuple(Q[0])), *[(f + j, (1.1, 1.5, 1.8, 2.)[i], tuple(Q[j])) for j in range(1, 10)], (f + 11, .02, tuple(Q[-1])))
show(K, SPL, (28, (.4, .08, .4)), (30, (.9, 1.0, .9)), (33, (1.05, 1.05, 1.05)), (36, (1.1, .5, 1.1)), (39, (1.1, .04, 1.1)))
G = 1.62                                                                     # and out of the wet ground a jug as high as he is comes up round him and shuts like the one it came from
for q, b in ((1, 'fx_a'), (-1, 'fx_b')):
    show(K, b, (HIT - 13, G, (q * .42, 0, -2.6), (0, q * 14, 0)), (HIT - 9, G, (q * .42, 0, -1.2), (0, q * 24, 0)), (HIT - 5, G, (q * .42, 0, 0), (0, q * 27, 0)), (HIT - 3, G, (q * .44, 0, 0), (0, q * 28, 0)), (HIT, G * 1.03, (-q * .08, 0, 0), (0, -q * 3, 0)), (HIT + 3, (G * .93, G * 1.05, G * .93), (-q * .02, 0, 0), (0, q * 1, 0)),
         (HIT + 7, (G * 1.05, G * .95, G * 1.05), (-q * .08, 0, 0), (0, -q * 2, 0)), (HIT + 11, (G * .95, G * 1.03, G * .95), (-q * .04, 0, 0), (0, 0, 0)), (HIT + 17, G, (-q * .05, 0, 0), (0, 0, 0)), (HIT + 25, G, (-q * .05, 0, -.3), (0, 0, 0)), (HIT + 33, G, (-q * .05, 0, -2.7), (0, 0, 0)))
gulp = lambda d, k: doors(d) | {'*body': (1 + k, 1 - k * .8, 1 + k), '*glow': (1 + 2 * k, 1 + k, 1 + 2 * k)}
A.play('attack', 96, {11: shut, 17: shut | {'body': (-10, 0, 0), '*body': (1.10, .90, 1.10)}, 21: burst, 26: burst | {'body': (16, 0, 0), '*body': (.93, 1.08, .93)}, 33: burst | {'body': (11, 0, 0), 'lid': (-16, 0, 0)}, 39: burst | {'body': (4, 0, 0), 'lid': (-6, 0, 0)}, HIT: shut | {'lid': (42, 0, 0), 'body': (6, 0, 0)},
                      51: gulp(.97, .10) | {'lid': (44, 0, 0), 'body': (-3, 0, 0)}, 57: gulp(.95, -.05) | {'lid': (36, 0, 0), 'body': (-8, 0, 0)}, 64: gulp(.92, .06) | {'lid': (40, 0, 0), 'body': (-4, 0, 0)}, 80: doors(-.10) | {'lid': (-8, 0, 0)}}, hit=HIT, fxkeys=gone(K, 96))
g_ = doors(1.) | {'lid': (44, 0, 0), '*glow': (.6, .6, .6), '*body': (1.03, .98, 1.03)}
K = {}
show(K, 'fx_guard', (8, .4), (17, 1.0), (32, .94), (50, 1.0), (58, .02))
A.play('defend', 70, {11: g_, 14: g_ | {'body': (-3, 0, 0)}, 22: g_, 50: g_, 60: doors(-.08) | {'lid': (-6, 0, 0)}}, guard=(12, 51), fxkeys=K)
K = {}
show(K, 'fx_guard', (0, .3), (14, 1.0), (28, .9), (42, 1.2), (48, .02))
A.play('summon', 78, {0: g_ | {'*root': .04, 'root': (0, 0, -150)}, 12: g_ | {'*root': .55, 'root': (0, 0, -80), '*body': (1.15, .8, 1.15)}, 28: g_ | {'*root': 1., 'root': (0, 0, 0), '*body': (.95, 1.06, .95)}, 38: g_ | {'*root': 1.}, 48: burst | {'*root': 1., 'body': (-4, 0, 0), '@root': (0, 0, 0)}, 58: doors(-.12) | {'*root': 1., 'lid': (-12, 0, 0), '*glow': (1.2, 1.05, 1.15)}, 78: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=16, pitch=4, zoom=.95, fov=36), ao_tint='#0a0608', ao=.5)
