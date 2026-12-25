"""Krullor: a ring doughnut as the trunk of a brawler: horned helm low between the shoulders, gauntlets of chocolate, a lit rose window where his fear used to be."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#3f56d6', '#1a1a68', '#93a8ff'
m = Monster('krullor', 'Krullor, Ring of Knuckles', deck='Candy', role='small', attribute='FIRE', type='Warrior', level=4,
            atk=1800, defense=1200, accent='#ff9fc8', range='melee', reach=3.2,
            lore='They fried him twice and he asked for a third time. The hole in the middle is where his fear used to be.')
RR, r_, Z = .52, .265, 1.56                                                # the ring: radius to the middle of the dough, its thickness, its height
HIP, FOOT, SH, EL, WR, H, S = (.25, .92), (.44, .215), (.74, 1.74), (1.13, 1.64), (1.50, 1.54), .27, .215
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .90), (0, 0, 1.13), 'root')
m.bone('body', (0, 0, 1.13), (0, 0, 1.78), 'hips')
m.bone('head', (0, 0, 2.05), (0, 0, 2.4), 'body')
biped(m, HIP, FOOT, SH, EL, WR)
m.mirror_bones()
m.bone('fx_burst', (0, -2.7, 1.42), (0, -2.7, 1.6), 'root')
m.bone('fx_ring', (0, -2.7, 1.42), (0, -2.7, 1.6), 'root')
m.bone('fx_ward', (0, -1.25, 1.3), (0, -1.25, 1.7), 'root')

TILT = -4                                                                    # he leans back a little: chest out


def place(g):
    return g.rot(TILT).move(0, 0, Z)


def fried(t):
    """Gold all round, darker where it lay in the fat, with the pale line that a well risen ring keeps round its middle."""
    q = np.hypot(t.x, t.z) - RR
    up = t.n[:, 2]
    t.paint(t.ramp(up, [(-1, '#9c5420'), (-.1, '#d08a3c'), (.8, '#f0b866')]))
    t.paint('#b56a2c', smoothstep(t.noise(.2, 5, 2), .1, .9) * .45)
    ln = t.edge(-np.abs(t.y + .02), -.062, .012, .018, .16) * t.soft(q, .02)
    t.paint(t.ramp(up, [(-1, '#e0a862'), (0, '#ffe0a4'), (1, '#fff0c8')]), ln)
    m_, _ = t.spots(.11, .013, 8, vary=.6, jitter=.95)
    t.shade(.4, m_ * (1 - ln), '#7a3420').raise_(-.005, m_)
    seal(t, (0, 1.08), .21, 'back', FRUIT)
    t.shade(.45, t.hollow, WINE)


rg = ring(RR, r_, 72, 26, sharp=180).rot(90)
rg.p0 = rg.v.copy()
m.add(place(dough(rg, fried)), 'body')

# glaze on the front, over the top it runs down the back
n, k_, th = 116, 12, .034
A = np.linspace(0, 2 * np.pi, n, endpoint=False)
top = np.clip(np.sin(A), 0, 1)
out_ = drips(13, 1.45, (.0, .55), .12, 4)(A) + top ** 1.6 * .95               # how far it goes over the outer edge, in radians round the dough; 0 = front
inn = drips(9, 1.25, (.0, .16), .16, 7)(A)
vs, ps, fs = [], [], []
for i, a in enumerate(A):
    for u in np.linspace(-1, 1, k_ + 1):
        w = np.sign(u) * (1 - (1 - abs(u)) ** 1.35)
        f = w * (out_[i] if w > 0 else inn[i])
        gap = ((out_[i] if u > 0 else inn[i]) - abs(f)) * r_
        q = th * (np.sqrt(np.clip(1 - (1 - min(gap / (th * 1.5), 1)) ** 2, 0, 1)) * 1.12 - .12) + th * .35 * math.exp(-((gap - .05) / .035) ** 2)
        rho = r_ + q
        rad = RR + rho * math.sin(f)
        vs.append((rad * math.cos(a), -rho * math.cos(f), rad * math.sin(a)))
        ps.append((rad * math.cos(a), rad * math.sin(a), gap))
for i in range(n):
    for j in range(k_):
        b, c = i * (k_ + 1) + j, ((i + 1) % n) * (k_ + 1) + j
        fs.append((b, b + 1, c + 1, c))
gl = Geo(vs, fs, sharp=180)
gl.p0 = np.array(ps)
if (gl.normals() * (gl.v - np.stack([RR * np.cos(np.repeat(A, k_ + 1)), 0 * gl.v[:, 0], RR * np.sin(np.repeat(A, k_ + 1))], 1))).sum() < 0:
    gl.f = [q[::-1] for q in gl.f]


def front(t):
    a = np.arctan2(t.y, t.x)
    q = np.hypot(t.x, t.y)
    w = t.soft(.020 - np.abs(q - RR - .10 * np.sin(a * 9)), .004) * smoothstep(-t.n[:, 1], .2, .5)             # one thread of dark chocolate, thrown to and fro
    t.shade(.4, t.soft(.034 - np.abs(q - RR - .10 * np.sin(a * 9) + .008), .010) * smoothstep(-t.n[:, 1], .2, .5), WINE).paint('#4a1a22', w).raise_(.012, w)


m.add(place(icing(gl, glaze('#d8407c', '#861346', '#ff86b4', more=front))), 'body')

# ---- in the hole, where his fear used to be: a rose window of blueberry sugar, lit
BLUE = [('#141458', '#4f6cff'), ('#1c1c78', '#8ea8ff'), ('#10104a', '#3048e0'), ('#5a0f4a', '#ff7ab8')]
gw, gr_ = glass_fan(.315, 0, 360, 8, 2, BLUE, 0, 3, .03, '#6a86ff', cup=0., inner=.22, rib=.016)
m.add(place(gw), 'body')
m.add(place(gr_.move(0, -.012, 0)), 'body')
st, ge = gemstone(.085, None, FRUIT, WET, LITE, '#6a86ff')
for q in (st, ge):
    m.add(place(q.move(0, -.05, 0)), 'body')

# ---- the head: low between the shoulders, a horned helm of chocolate
HC, HS = np.array((0, -.20, Z + RR + .185)), 1.12
hl = helm(keel=PINK, beak=.02).scale(HS).move(*HC)
m.add(hl.copy(), 'head')
slits(m, 'head', hl, HC + (.074, -.20, .056), (.40, -1, .05), .064, -14, .42, socket=1.0, out=.002)
hh = lambda x, y, z: tuple(HC + np.array((x, y, z)) * HS)
m.add(horn([hh(.12, .0, .10), hh(.27, .02, .16), hh(.40, .08, .30), hh(.40, .20, .52)], [.075, .070, .045, 0], (.14,)), 'head', mirror=True)
m.add(icing(lathe([(0, 0), (.30, .0), (.33, .05), (.29, .13), (.20, .17), (0, .17)], 30, 2), lambda t: (temper(t), t.paint(TRIM, t.band(t.z, .15, .03, .004)))).rot(10).move(0, -.12, Z + RR - .06), 'head')

# ---- shoulders, arms, legs
SA = np.array((.80, .05, .60))
for q in storey(.30, .22, 7, (FRUIT, WET, LITE), 4, (.0, .09), .22, 34):
    m.add(q.aim(np.array((SH[0] - .02, .02, SH[1] + .02)), SA, (0, -1, 0)), 'arm1.L', mirror=True)
s0 = np.array((SH[0] - .02, .02, SH[1] + .02)) + SA * .20
m.add(horn([s0, s0 + SA * .14 + (.02, .02, .03), s0 + SA * .27 + (0, .08, .14), s0 + SA * .28 + (-.02, .18, .32)], [.11, .09, .055, 0], (.12,)), 'arm1.L', mirror=True)
knight(m, HIP, FOOT, SH, EL, WR, H, S, bulk=1.0, trunk=False, suit=noir(.4, 2.2), cuff=1.12, shut=True, root=.3)
m.add(dough(ball((.27, .25, .26), 16, 10).move(SH[0] - .05, .02, SH[1]), noir(.4, 2.2)), 'body', mirror=True)
m.add(dough(fuse([tube([(0, .0, 1.02), (0, .0, .94), (0, .0, .82)], [(.22, .13), (.27, .18), (.20, .16)], 18, 3, up=(0, 1, 0)), tube([(-.24, .0, .92), (0, 0, .94), (.24, 0, .92)], [.17, .18, .17], 14, 3)], .04, 4, 900), noir(.2, 1.4)), 'hips')
d_ = np.subtract((WR[0], 0, WR[1]), (EL[0], .03, EL[1]))
d_ = d_ / np.linalg.norm(d_)
kn = talons([[(-.02 * H, y * H, .95 * H), (.02 * H, y * 1.35 * H, 1.45 * H), (.10 * H, y * 1.85 * H, 1.98 * H)] for y in (-.47, 0, .47)], .27 * H)
m.add(kn.aim((WR[0], 0, WR[1]), d_, (0, 0, 1)), 'hand.L', mirror=True)
bp = np.array([(-.13, .12), (0, .15), (.13, .12), (.11, -.10), (0, -.30), (-.11, -.10)])
for x, y, a_ in ((0, -.215, 0), (.20, -.12, 50)):
    m.add(shell(bp, .03, .05, .022, rings=3, res=2).rot(-10).rot(0, 0, a_).move(x, y, .96), 'hips', mirror=x > 0)

burst(m, 'fx_burst', (0, -2.7, 1.42), 18, 1.0, .075, (FRUIT, CREAM, PINK, '#ffd45e'))
for r0, w in ((.62, .085), ):
    m.add(ring(r0, w, 56, 10).rot(90).move(0, -2.7, 1.42).paint(PINK, alpha=.8).use('fx'), 'fx_ring')
doily(m, 'fx_ward', (0, -1.25, 1.3), 1.15)

# ---- moves
UP = .18
m.stance(P(m, stand(m, {'hips': dict(loc=(0, 0, -.07), rot=(3, 0, 20)), 'body': (4, 0, 18)}, (.54, -.32, .215), (-.52, .32, .215), (14, -18)),
           L=(1.02, -.62, 1.36 + UP), R=(-.30, -1.04, 1.36 + UP), out=(.9, .3, -.5), hold=0))
m.ik('foot.L', ('leg1.L', 'leg2.L', 'foot.L'))
m.ik('foot.R', ('leg1.R', 'leg2.R', 'foot.R'))
B = dict(out=(.9, .3, -.5), hold=0)
m.clip('idle', 60, {15: P(m, {'hips': dict(loc=(0, 0, .02), rot=(0, 0, 2)), 'body': (0, 0, 2)}, L=(1.02, -.62, 1.42 + UP), R=(-.30, -1.05, 1.39 + UP), **B),
                    30: P(m, {'hips': dict(loc=(0, 0, -.03))}, L=(1.00, -.64, 1.32 + UP), R=(-.30, -1.06, 1.35 + UP), **B),
                    45: P(m, {'hips': dict(loc=(0, 0, .02), rot=(0, 0, -2)), 'body': (0, 0, -2)}, L=(1.04, -.60, 1.39 + UP), R=(-.31, -1.02, 1.39 + UP), **B)}, loop=True)
punch = lambda d, h: P(m, {'hips': dict(loc=(0, -.95 - d, -.10), rot=(14, 0, 18)), 'body': (12, 0, 8)}, L=(.92, -.80, 1.05 + UP), R=(-.02, -2.35 - d, 1.28 + h + UP), **B)
m.clip('attack', 60, {
    11: P(m, {'hips': dict(loc=(0, .20, -.12), rot=(-4, 0, -34)), 'body': (-6, 0, -20)}, L=(.50, -.85, 1.40 + UP), R=(-1.02, .62, 1.30 + UP), **B),
    19: punch(0, 0), 28: punch(.05, -.02),
    42: P(m, {'hips': dict(loc=(0, -.4, .02), rot=(0, 0, 6))}, L=(.70, -1.05, 1.36 + UP), R=(-.70, -1.05, 1.30 + UP), **B),
}, fx=[dict(bone='fx_burst', start=18, peak=27, hold=28, end=36), dict(bone='fx_ring', start=18, peak=25, hold=26, end=32)], hit=19,
    ik={'foot.L': {12: (0, 0, 0), 15: (0, -.5, .16), 19: (0, -.95, 0), 33: (0, -.95, 0), 39: (0, -.45, .12), 45: (0, 0, 0)},
        'foot.R': {14: (0, 0, 0), 20: (0, -.4, .05), 24: (0, -.5, 0), 34: (0, -.5, 0), 41: (0, -.2, .08), 47: (0, 0, 0)}})
wall = lambda y: P(m, {'hips': dict(loc=(0, y, -.12), rot=(6, 0, -18)), 'body': (10, 0, -14)}, L=(-.16, -.74 + y, 1.62 + UP), R=(.16, -.84 + y, 1.42 + UP), **B)
m.clip('defend', 54, {8: wall(0), 20: wall(.13), 38: wall(.03)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
down = P(m, {'hips': dict(loc=(0, 0, -.42), rot=(24, 0, -16)), 'body': (22, 0, -12)}, L=(.62, -.92, .30), R=(-.60, -.86, .30), **B)
beat = lambda x: P(m, {'hips': dict(loc=(0, 0, .03), rot=(-2, 0, -14)), 'body': (0, 0, -10)}, L=(x, -.86, 1.55 + UP), R=(-x, -.86, 1.50 + UP), **B)
m.clip('summon', 62, {0: down, 13: down, 25: beat(.95), 31: beat(.32), 37: beat(.72), 43: beat(.32), 48: beat(.40)})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=-5, zoom=1.22, fov=40))
