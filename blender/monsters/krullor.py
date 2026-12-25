"""Krullor: a ring doughnut on two short legs with the arms of a prize-fighter. The hole stays a hole."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#3f56d6', '#1a1a68', '#93a8ff'
m = Monster('krullor', 'Krullor, Ring of Knuckles', deck='Candy', role='small', attribute='FIRE', type='Warrior', level=4,
            atk=1800, defense=1200, accent='#ff9fc8', range='melee', reach=3.2,
            lore='They fried him twice and he asked for a third time. The hole in the middle is where his fear used to be.')
RR, r_, Z = .52, .265, 1.38                                                # the ring: radius to the middle of the dough, its thickness, its height
HIP, FOOT, SH, EL, WR, H, S = (.24, .72), (.40, .18), (.72, 1.52), (1.12, 1.42), (1.52, 1.32), .235, .19
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .72), (0, 0, .95), 'root')
m.bone('body', (0, 0, .95), (0, 0, 1.6), 'hips')
m.bone('head', (0, 0, 1.75), (0, 0, 2.1), 'body')
biped(m, HIP, FOOT, SH, EL, WR)
m.mirror_bones()
m.bone('fx_burst', (0, -2.7, 1.25), (0, -2.7, 1.6), 'root')
m.bone('fx_ring', (0, -2.7, 1.25), (0, -2.7, 1.6), 'root')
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
    seal(t, (0, .90), .21, 'back', FRUIT)
    t.shade(.45, t.hollow, WINE)


rg = ring(RR, r_, 72, 26, sharp=180).rot(90)
rg.p0 = rg.v.copy()
m.add(place(dough(rg, fried)), 'body')

# glaze on the front, over the top it runs down the back
n, k_, th = 168, 18, .034
A = np.linspace(0, 2 * np.pi, n, endpoint=False)
top = np.clip(np.sin(A), 0, 1)
out_ = drips(13, 1.45, (.0, .55), .12, 4)(A) + top ** 1.6 * .95               # how far it goes over the outer edge, in radians round the dough; 0 = front
inn = drips(9, 1.25, (.0, .45), .16, 7)(A)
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
    mask(t, t.x, t.y - RR + .005, .47, smoothstep(-t.n[:, 1], .15, .3))
    seal(t, (0, .92), .19, 'front', FRUIT)


m.add(place(icing(gl, glaze(sprinkles=['#fff6e6', FRUIT, '#ffd45e', '#fff6e6'], every=.23, more=front))), 'body')
_e = np.array((.20, -.285, .53))
_c, _s = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
eyes(m, 'body', (_e[0], _e[1] * _c - _e[2] * _s, Z + _e[1] * _s + _e[2] * _c), (.16, -1, .14), .125, -18, socket=1.15)

# on top: a rosette with three blueberries
sw, core = swirl(.25, .20, 1.5, .10, n=6, res=3)
for g in (sw, core):
    m.add(whip(g, cream(2.0, 2.35, 6, '#ff9cc2', '#fffaf4', .6, '#f0659c')).move(0, .10, Z + RR + r_ - .055), 'body')


def blue(t):
    up = t.n[:, 2]
    t.paint(t.ramp(up, [(-1, WET), (0, FRUIT), (.9, LITE)]))
    t.light(.25, smoothstep(t.noise(.07, 2, 2), 0, .7), '#dfe6ff')
    a, q = np.arctan2(t.y, t.x), np.hypot(t.x, t.y)
    s = t.soft(.036 * (1 + .35 * np.cos(a * 5)) - q, .004) * t.soft(t.z, .01)
    t.paint(WET, s).raise_(-.008, s)


bs = []
for x, y, s_, tx, ty in ((-.115, -.02, .118, 20, -34), (.12, -.03, .112, 20, 34), (0, .10, .125, -14, 0)):
    b = ball((s_, s_, s_ * .92), 20, 12)
    m.add(icing(b, blue).rot(tx, ty, 0).move(x, .10 + y, Z + RR + r_ + .20 + (.05 if x == 0 else 0)), 'body')

limbs(m, HIP, FOOT, SH, EL, WR, arm=(.20, .165, .15), leg=(.20, .165, .15), hand=H, shoe=S, n=3, lo=.2, hi=1.7, root=.20, glove=marzipan(FRUIT, WET, LITE), coat=twisted(3), ridge=.42, turns=420, sole=marzipan('#6b3520', '#2e1008', '#a8654a'))

burst(m, 'fx_burst', (0, -2.7, 1.25), 18, 1.0, .075, (FRUIT, CREAM, PINK, '#ffd45e'))
for r0, w in ((.62, .085), ):
    m.add(ring(r0, w, 56, 10).rot(90).move(0, -2.7, 1.25).paint(PINK, alpha=.8).use('fx'), 'fx_ring')
doily(m, 'fx_ward', (0, -1.25, 1.3), 1.15)

# ---- moves
m.stance(P(m, stand(m, {'hips': dict(loc=(0, 0, -.07), rot=(3, 0, 20)), 'body': (4, 0, 18)}, (.44, -.18, .19), (-.40, .20, .19), (14, -18)),
           L=(1.02, -.62, 1.36), R=(-.30, -1.04, 1.36), out=(.9, .3, -.5), hold=0))
m.ik('foot.L', ('leg1.L', 'leg2.L', 'foot.L'))
m.ik('foot.R', ('leg1.R', 'leg2.R', 'foot.R'))
B = dict(out=(.9, .3, -.5), hold=0)
m.clip('idle', 60, {15: P(m, {'hips': dict(loc=(0, 0, .02), rot=(0, 0, 2)), 'body': (0, 0, 2)}, L=(1.02, -.62, 1.42), R=(-.30, -1.05, 1.39), **B),
                    30: P(m, {'hips': dict(loc=(0, 0, -.03))}, L=(1.00, -.64, 1.32), R=(-.30, -1.06, 1.35), **B),
                    45: P(m, {'hips': dict(loc=(0, 0, .02), rot=(0, 0, -2)), 'body': (0, 0, -2)}, L=(1.04, -.60, 1.39), R=(-.31, -1.02, 1.39), **B)}, loop=True)
punch = lambda d, h: P(m, {'hips': dict(loc=(0, -.95 - d, -.10), rot=(14, 0, 18)), 'body': (12, 0, 8)}, L=(.92, -.80, 1.05), R=(-.02, -2.35 - d, 1.28 + h), **B)
m.clip('attack', 60, {
    11: P(m, {'hips': dict(loc=(0, .20, -.12), rot=(-4, 0, -34)), 'body': (-6, 0, -20)}, L=(.50, -.85, 1.40), R=(-1.02, .62, 1.30), **B),
    19: punch(0, 0), 28: punch(.05, -.02),
    42: P(m, {'hips': dict(loc=(0, -.4, .02), rot=(0, 0, 6))}, L=(.70, -1.05, 1.36), R=(-.70, -1.05, 1.30), **B),
}, fx=[dict(bone='fx_burst', start=18, peak=27, hold=28, end=36), dict(bone='fx_ring', start=18, peak=25, hold=26, end=32)], hit=19,
    ik={'foot.L': {12: (0, 0, 0), 15: (0, -.5, .16), 19: (0, -.95, 0), 33: (0, -.95, 0), 39: (0, -.45, .12), 45: (0, 0, 0)},
        'foot.R': {14: (0, 0, 0), 20: (0, -.4, .05), 24: (0, -.5, 0), 34: (0, -.5, 0), 41: (0, -.2, .08), 47: (0, 0, 0)}})
wall = lambda y: P(m, {'hips': dict(loc=(0, y, -.12), rot=(6, 0, -18)), 'body': (10, 0, -14)}, L=(-.16, -.74 + y, 1.62), R=(.16, -.84 + y, 1.42), **B)
m.clip('defend', 54, {8: wall(0), 20: wall(.13), 38: wall(.03)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
down = P(m, {'hips': dict(loc=(0, 0, -.30), rot=(24, 0, -16)), 'body': (22, 0, -12)}, L=(.62, -.92, .30), R=(-.60, -.86, .30), **B)
beat = lambda x: P(m, {'hips': dict(loc=(0, 0, .03), rot=(-2, 0, -14)), 'body': (0, 0, -10)}, L=(x, -.86, 1.55), R=(-x, -.86, 1.50), **B)
m.clip('summon', 62, {0: down, 13: down, 25: beat(.95), 31: beat(.32), 37: beat(.72), 43: beat(.32), 48: beat(.40)})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=5, zoom=1.15))
