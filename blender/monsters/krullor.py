"""Krullor: one giant glazed ring that rolls and cuts like a saw. Fried dough, dark chocolate glaze, teeth of burnt sugar round the rim, still hot."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

m = Monster('krullor', 'Krullor, the Ring That Rolls', deck='Candy', role='small', attribute='FIRE', type='Warrior', level=4,
            atk=1800, defense=1200, accent='#ffb04a', range='melee', reach=3.4,
            lore='They fried it twice, and it rolled out of the pan. Behind it lies a clean cut through three villages, and the air still smells of sugar.')
RR, r_, Z = .72, .36, 1.42                                                 # the ring: radius to the middle of the dough, its thickness, height of the axle
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, Z), (0, 0, Z + .4), 'root')
m.bone('lean', (0, 0, Z), (0, 0, Z + .4), 'hips')
m.bone('wheel', (0, 0, Z), (0, 0, Z + .4), 'lean')
m.bone('fx_burst', (0, -3.0, .9), (0, -3.0, 1.3), 'root')
m.bone('fx_cut', (0, -3.0, 1.2), (0, -3.0, 1.6), 'root')
m.bone('fx_ward', (0, -1.1, 1.4), (0, -1.1, 1.8), 'root')


def fried(t):
    """Gold, darker where it lay in the fat, the pale line of a well risen ring round its rim, blisters and a crust with fine cracks."""
    q = np.hypot(t.x, t.z) - RR
    k = t.y / r_
    t.paint(t.ramp(k, [(-.4, '#e8a850'), (.1, '#c98038'), (.6, '#a85f24'), (1, '#8a4818')]))
    t.paint('#7a3c14', smoothstep(t.noise(.22, 5, 2), .15, .9) * .5)
    ln = t.edge(-np.abs(t.y - .02), -.070, .014, .022, .16) * t.soft(q, .02)
    t.paint(t.ramp(t.noise(.1, 3, 2), [(-1, '#e8b468'), (1, '#ffe6b0')]), ln)
    m_, _ = t.spots(.13, .016, 8, vary=.6, jitter=.95)
    t.shade(.45, m_, '#5a2410').raise_(-.006, m_)
    n_, _ = t.spots(.30, .045, 12, vary=.5, jitter=.95)
    t.light(.18, n_ * (1 - ln), '#ffd898').raise_(.012, n_)
    c, rim, _ = t.cells(.17, 6, jitter=.95)
    t.shade(.28, smoothstep(rim, .06, 0) * (1 - ln), '#5a2410').raise_(-.004, smoothstep(rim, .06, 0))
    s, _ = t.spots(.035, .0065, 21, vary=.6, jitter=.95)                          # sugar
    t.paint('#fff6e6', s * smoothstep(t.noise(.3, 9, 1), .1, .5) * .8)
    t.shade(.5, t.hollow, '#4a1c10')


rg = ring(RR, r_, 88, 26, sharp=180).rot(90)
a_ = np.arctan2(rg.v[:, 2], rg.v[:, 0])
rg.v[:, 1] *= .92 + .03 * np.sin(a_ * 3 + 1) + .02 * np.sin(a_ * 7)               # made by hand
rg.p0 = rg.v.copy()
m.add(dough(rg, fried).move(0, 0, Z), 'wheel')

# ---- the glaze: over the front, out to the rim, in long runs that the turning drew aside
n, k_, th = 176, 16, .042
A = np.linspace(0, 2 * np.pi, n, endpoint=False)
out_ = drips(17, 1.22, (.0, .62), .105, 4)(A)
inn = drips(9, 1.20, (.05, .55), .19, 7)(A)
vs, ps, fs = [], [], []
for i, a in enumerate(A):
    for u in np.linspace(-1, 1, k_ + 1):
        w = np.sign(u) * (1 - (1 - abs(u)) ** 1.35)
        f = w * (out_[i] if w > 0 else inn[i])
        gap = ((out_[i] if u > 0 else inn[i]) - abs(f)) * r_
        q = th * (np.sqrt(np.clip(1 - (1 - min(gap / (th * 1.5), 1)) ** 2, 0, 1)) * 1.12 - .12) + th * .40 * math.exp(-((gap - .06) / .04) ** 2)
        rho = r_ + q
        rad, tw = RR + rho * math.sin(f), a + .10 * max(f - 1.0, 0)
        vs.append((rad * math.cos(tw), -rho * math.cos(f) * .94, rad * math.sin(tw)))
        ps.append((rad * math.cos(a), rad * math.sin(a), gap))
for i in range(n):
    for j in range(k_):
        b, c = i * (k_ + 1) + j, ((i + 1) % n) * (k_ + 1) + j
        fs.append((b, b + 1, c + 1, c))
gl = Geo(vs, fs, sharp=180)
gl.p0 = np.array(ps)
if (gl.normals() * (gl.v - np.stack([RR * np.cos(np.repeat(A, k_ + 1)), 0 * gl.v[:, 0], RR * np.sin(np.repeat(A, k_ + 1))], 1))).sum() < 0:
    gl.f = [q[::-1] for q in gl.f]


def choc(t):
    a, q = np.arctan2(t.y, t.x), np.hypot(t.x, t.y) - RR
    f = -t.n[:, 1]
    t.paint(t.ramp(f, [(-.2, '#1c070a'), (.35, '#3a1416'), (.8, '#5c2824'), (1, '#74382e')]))
    t.light(.55, t.band(t.z, .065, .028, .018), '#ffd2b0')
    for ph, col, wd in ((0., '#ffb0cc', .021),):                                    # one thread thrown to and fro over the turning ring
        w = q - .235 * np.sin(a * 11 + ph * 6.283)
        d = np.abs(w) / np.sqrt(1 + (.235 * 11 * np.cos(a * 11 + ph * 6.283) / (RR + q)) ** 2)
        b = t.soft(wd - d, .004) * smoothstep(f, .25, .5)
        t.shade(.5, t.soft(wd + .014 - d, .010) * smoothstep(f, .25, .5), '#14040a').paint(col, b).raise_(.014, b * np.sqrt(np.clip(1 - (d / wd) ** 2, 0, 1)))
    t.shade(.45, t.hollow, '#14040a')


m.add(icing(gl, choc).move(0, 0, Z), 'wheel')

# ---- the teeth: burnt sugar, drawn out while it was hot, all lean into the turn
N_, tt = 20, []
for i in range(N_):
    a = 2 * math.pi * i / N_
    big = 1.0 if i % 2 == 0 else .72
    e = lambda rad, da: np.array((rad * math.cos(a + da), .02, rad * math.sin(a + da)))
    g = tube([e(RR + r_ - .10, -.06), e(RR + r_ + .03, -.02), e(RR + r_ + .16 * big, .07), e(RR + r_ + .34 * big, .26 * big)], [(.085, .055), (.095, .050), (.058, .032), (0, 0)], 6, 3, section=[(1, 0), (.35, .8), (-.6, .8), (-1, 0), (-.6, -.8), (.35, -.8)], sharp=30, up=(0, 1, 0))
    rad = np.hypot(g.v[:, 0], g.v[:, 2]) - RR - r_
    g.p0 = np.column_stack([rad, np.zeros(len(rad)), np.zeros(len(rad))])
    tt.append(g)
hot = join(tt)
m.add(hot.paint('#ffffff').use('glow:#ff9a2e').surface('smooth').brush(lambda t: t.paint(t.ramp(t.x, [(-.02, '#5a1606'), (.05, '#c8480c'), (.14, '#ff9a24'), (.30, '#ffe9a0')])).shade(.35, smoothstep(np.abs(t.n[:, 1]), .3, .9), '#a83408')).move(0, 0, Z), 'wheel')

# ---- effects: a cut through the air, crumbs and sparks of sugar
m.add(arc(.75, 1.55, -70, 95, 30).paint('#ffb850').rot(0, 0, 90).move(0, -3.0, 1.2), 'fx_cut', fx=True)
burst(m, 'fx_burst', (0, -3.0, .9), 20, 1.25, .075, ('#ffb850', '#c98038', '#5c2824', CREAM))
doily(m, 'fx_ward', (0, -1.1, 1.4), 1.45, '#ffd9a0')

# ---- moves: it is always turning; angles run on to whole turns, so every clip joins up
m.stance({'lean': (0, 0, 0), 'hips': dict(rot=(-9, -7, 24))})
turn = lambda d: {'wheel': dict(rot=(0, d, 0))}
m.clip('idle', 120, {**{f: turn(-360 * f / 120) for f in range(20, 121, 20)}, 60: {**turn(-180), 'hips': dict(loc=(0, 0, .035), rot=(-2, 2, 0))}}, loop=True)
at = lambda y, z, d, s=0, l=(0, 0, 0): {'hips': dict(loc=(0, y, z), rot=(9, 7, s)), 'lean': dict(rot=l), **turn(-d)}
SIDE = 62                                                                 # it turns its edge to the enemy
m.clip('attack', 74, {8: at(.35, .06, 60, 20), 14: at(.62, .02, 260, SIDE), 18: at(-.4, .02, 560, SIDE + 4), 22: at(-1.75, .02, 900, SIDE + 4, (0, 0, 0)), 30: at(-1.95, -.02, 1500, SIDE + 4), 38: at(-1.85, .02, 1980, SIDE + 4),
                      50: at(-.7, .10, 2340, SIDE - 20), 62: at(0, .03, 2460, 12), 74: turn(-2520)},
       fx=[dict(bone='fx_cut', start=20, peak=25, hold=28, end=36), dict(bone='fx_burst', start=22, peak=32, hold=34, end=44)], hit=23)
wall = lambda y, d: {'hips': dict(loc=(0, y, -.02), rot=(5, 7, -24)), **turn(-d)}
m.clip('defend', 60, {9: wall(-.10, 160), 22: wall(.10, 420), 42: wall(-.02, 640), 60: turn(-720)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=42, end=51)], guard=(9, 44))
far = lambda x, y, z, d, r=(0, 0, 0): {'hips': dict(loc=(x, y, z), rot=r), **turn(d)}
m.clip('summon', 70, {0: far(0, 1.7, 1.4, 900), 6: far(0, 1.45, .9, 800), 14: far(0, 1.0, -.02, 640), 22: far(0, .5, .42, 460), 31: far(0, .12, -.02, 280, (8, 0, 6)), 38: far(0, 0, .14, 170, (-12, 4, 0)), 46: far(0, 0, -.01, 80, (7, -3, 0)), 55: far(0, 0, .02, 25, (-3, 2, 0)), 70: turn(0)})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=8, pitch=-4, zoom=1.0, fov=40))
