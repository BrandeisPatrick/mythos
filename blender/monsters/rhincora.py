"""Rhincora, Bearer of Small Stars: the whale shark. The broadest head in the sea with the mouth right in front, three ridges along each side, and a night sky painted on its back."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#1c56b6', '#112f78', '#66a6ea')

RIDGE = (.30, .58, .82)


def ridges(P, v, y):
    k = smoothstep(y, -1.5, -.6) * smoothstep(-y, -2.5, -1.4)
    b = sum(np.exp(-((v - r) / .035) ** 2) for r in RIDGE) * .040 * k
    c = np.exp(-((y + 2.05) / .22) ** 2 - ((v - .12) / .3) ** 2) * .035            # a swelling that carries the eye
    e = np.sqrt(np.maximum(1 - v * v, 0))
    return P + np.stack([np.sign(P[..., 0]) * (b * e + c), 0 * y, b * v], -1)


hull = Hull([(-2.62, 1.98, .82, .28, .23, 3.0), (-2.25, 1.97, .94, .38, .36, 2.7), (-1.7, 1.95, .97, .50, .50, 2.4), (-1.0, 1.93, .95, .64, .66, 2.2), (-.2, 1.93, .86, .70, .70, 2.1),
             (.7, 1.96, .64, .60, .53, 2), (1.5, 2.01, .38, .40, .31, 2), (2.1, 2.06, .21, .21, .17, 2), (2.7, 2.10, .15, .10, .09, 2)], nose=.30, warp=ridges)
m = Shark('rhincora', 'Rhincora, Bearer of Small Stars', hull, [-1.16, -.55, .05, .65, 1.2, 1.7, 2.2, 2.7], jaw=dict(y0=-2.47, y1=-1.96, w=.82, p=2.9, fade=.7),
          type='Whale Shark', level=7, atk=2500, defense=2400, accent='#ff6a3a', range='ranged',
          lore='No two of them wear the same sky. Old pilots learned the stars of one by heart, and when the clouds came in they followed the fish.')
m.style = dict(yaw=3, tail=8, curve=28, droop=-1.2, lag=.52, gape=14, fins=dict(pec1=1.1, pec2=1.6))

rs = np.random.RandomState(11)
# the places of the great stars, by hand: (x, y, size); lines join some of them to pictures
STARS = [(-.44, -1.72, .052), (-.18, -1.94, .034), (.10, -1.80, .044), (.36, -1.98, .032), (.52, -1.64, .050), (.30, -1.44, .030), (-.08, -1.52, .030),
         (-.60, -.95, .040), (-.70, -.55, .062), (-.46, -.26, .034), (.66, -.98, .034), (.72, -.50, .044), (.50, -.20, .060), (.74, .02, .032),
         (-.36, .42, .050), (-.16, .74, .032), (-.34, 1.02, .040), (-.10, 1.34, .030), (.30, .52, .034), (.20, .92, .052), (.28, 1.24, .030), (.06, 1.66, .036)]
LINES = [(0, 1), (1, 2), (2, 3), (3, 4), (2, 6), (4, 5), (7, 8), (8, 9), (10, 11), (11, 12), (12, 13), (14, 15), (15, 16), (16, 17), (18, 19), (19, 20), (20, 21)]


def sky(t, back):
    """The true pattern of the species, brought into order: pale bars across the back, rows of spots between them; and over it the great stars with their lines."""
    x, y, v = t.wx, t.y, t.x
    up = (t.n[:, 2] > -.05) * back
    body = smoothstep(y, -1.45, -1.15)
    bars = np.zeros(len(y), np.float32)
    for i in range(9):
        c = -1.12 + i * .40
        d = np.abs(y - c - .03 * np.sin(v * 9 + i)) - .015 * np.clip(1.15 - .5 * np.abs(v - .45), .4, 1)
        bars = np.maximum(bars, t.soft(-d) * (v > .02) * (v < .97))
    t.light(.50, bars * body * back, '#bfe2ff')
    dots = np.zeros(len(y), np.float32)
    for i in range(9):                       # rows of spots between the bars: large in the middle of the flank, small towards the ridge
        c = -.92 + i * .40
        for j, vv in enumerate((.10, .44, .70, .92)):
            r = (.050, .036, .026, .016)[j] * (1.05 - .05 * i) * rs.uniform(.75, 1.25)
            half = np.maximum(np.interp(c, hull.q[:, 0], hull.q[:, 3]), .1)
            dots = np.maximum(dots, t.soft(r - np.hypot(y - c - .05 * (j % 2), (v - vv - .02 * math.sin(i * 2.1 + j)) * half * (1.25, 1.1, 1.0, 1.3)[j])))
    t.paint('#dff1ff', dots * body * back * .92).raise_(.003, dots * body * back)
    p, k = t.spots(.125, .017, 5, on=(x, y, y * 0), vary=.7, jitter=.9)
    t.paint('#bfe2ff', p * up * (1 - body) * (k > .25) * .8)
    xy = np.stack([x, y], 1)
    seen = smoothstep(t.n[:, 2], .1, .35) * back
    line, near = np.zeros(len(y), np.float32), np.full(len(y), 9., np.float32)
    for a, b in LINES:
        a, b = np.array(STARS[a][:2]), np.array(STARS[b][:2])
        e = b - a
        q = np.clip(((xy - a) @ e) / (e @ e), 0, 1)
        d = np.hypot(*(xy - a - q[:, None] * e).T)
        line = np.maximum(line, t.soft(.0085 - d) * (q > .12) * (q < .88))
    t.paint('#8fd0ff', line * seen * .85)
    for sx, sy, r in STARS:                  # a great star: a round heart in a quiet dark field, four short rays
        dx, dy = np.abs(x - sx), np.abs(y - sy)
        d = np.hypot(dx, dy)
        t.shade(.6, np.exp(-(d / (r * 2.1)) ** 4) * seen, '#0a2560')
        ray = np.maximum(t.soft(.30 * r * (1 - dx / (r * 2.0)) - dy), t.soft(.30 * r * (1 - dy / (r * 2.0)) - dx)) * (d < r * 2.0)
        s = np.maximum(ray, t.soft(r * .80 - d)) * seen
        t.paint('#fbfeff', s).raise_(.005, s)
    for r in RIDGE:
        k = np.exp(-((v - r) / .022) ** 2) * smoothstep(y, -1.4, -.6) * smoothstep(-y, -2.5, -1.6)
        t.light(.32, k * back, '#bfe2ff')


skin = coat(line=lambda y: -.16 + .04 * np.sin(y * 3), wobble=.07, every=.34, water=0, pattern=sky, gill=dict(y=-1.20, step=.125, low=-.42, high=.34, width=.034), mark=dict(at=(0, -.98), size=.66),
            eyes=(*hull.at(-2.06, .10)[0], .062))
m.body(skin, fine=.055, coarse=.11, cols=88, up=.24, down=.16, inset=.045, throat=1.0, chin=.10)
m.eye(-2.06, .10, .066, sink=.62, brow=8, slit=False, look=(0, -.4, .10), lid=60, pupil=.36)
lamps(m, -1.20, .125, low=-.42, high=.34, r=.014)
drop(m, -.98, .66)

band = lambda t, e: t.paint('#dff1ff', np.maximum(*[t.soft(r - np.hypot((t.x - c) * .62, (t.y - s) * 1.4)) for c, s, r in ((.42, .34, .036), (.58, .60, .026))]) * (t.n[:, 2] > -.2))
top = '#1c56b6'
pec = m.finbones('pec', [(.74, -.62, 1.62), (1.46, -.12, 1.38), (2.08, .46, 1.22)], 'chest')
m.fin('pec', [(.60, -.88, 1.64), (1.22, -.56, 1.47), (1.80, .02, 1.31), (2.20, .66, 1.18)], [(.58, .04, 1.64), (1.06, .16, 1.49), (1.64, .50, 1.33), (2.12, .80, 1.19)], .20,
      finish_fin(top=top, under=MILK, tip=CORAL, tip_at=.89, rays=1, pattern=band), pec, mirror=True, chord=13)
d = m.finbones('dors', [(0, .66, 2.55), (0, .98, 2.98), (0, 1.20, 3.24)], 'tail1', '')
m.fin('dors', [(0, .40, 2.56), (0, .70, 2.86), (0, .95, 3.10), (0, 1.18, 3.26)], [(0, 1.22, 2.42), (0, 1.10, 2.62), (0, 1.12, 2.98), (0, 1.28, 3.24)], .18, finish_fin(top=top, tip=CORAL, tip_at=.80, rays=1, pattern=band), d, chord=13)
m.fin('dors2', [(0, 1.62, 2.38), (0, 1.78, 2.53), (0, 1.92, 2.64)], [(0, 1.98, 2.27), (0, 1.92, 2.42), (0, 2.02, 2.62)], .08, finish_fin(top=top, tip=CORAL, tip_at=.74))
m.fin('pelv', [(.26, 1.00, 1.72), (.52, 1.18, 1.58), (.64, 1.36, 1.51)], [(.20, 1.42, 1.76), (.44, 1.40, 1.62), (.61, 1.47, 1.51)], .08, finish_fin(top=top, under=MILK), mirror=True)
fl = [m.bone('flukeU', (0, 2.70, 2.18), (0, 3.3, 3.10), m.tail[-1]), m.bone('flukeL', (0, 2.70, 2.02), (0, 3.0, 1.30), m.tail[-1])]
m.fin('fluke', [(0, 3.10, 1.02), (0, 2.82, 1.46), (0, 2.46, 1.95), (0, 2.42, 2.20), (0, 2.80, 2.80), (0, 3.46, 3.56)], [(0, 3.22, 1.04), (0, 3.04, 1.62), (0, 2.96, 2.02), (0, 2.99, 2.22), (0, 3.22, 2.80), (0, 3.60, 3.55)],
      .25, finish_fin(top=top, both_ends=True, tip=CORAL, tip_at=.88, rays=1), fl, both_ends=True, spread=.48, chord=13)
m.style['soft'] = [('flukeU', 4.0, 8), ('flukeL', 3.8, 6)]
m.style['hold'] = {'head': (-3, 0, 0), 'neck': (-2, 0, 0)}

pool(m, 2.0)
# what it breathes out: rings of water that grow on their way, and a string of drops
for i, (y, R) in enumerate(((-4.4, .62), (-5.4, .92), (-6.4, 1.22))):
    n = f'fx_ring{i + 1}'
    m.bone(n, (0, y, 1.6), (0, y, 1.95), 'root')
    m.add(hoop(R, .24 * R, .30 * R, '#4fa8ee', waves=9, amp=.02 * R, seg=84, alpha=.75).rot(90, 0, 0).move(0, y, 1.6), n)
m.bone('fx_pull', (0, -3.6, 1.7), (0, -3.6, 2.0), 'root')
m.add(hoop(1.0, .18, .2, '#7fc4f4', waves=7, amp=.04, seg=56, alpha=.6).rot(90, 0, 0).move(0, -3.6, 1.7), 'fx_pull')


def star_(r, seed=0):
    """One star of its back: six points in space, so that it is a star from every side; white in the middle, blue at the tips."""
    P = [A(1, 0, 0), A(-1, 0, 0), A(0, 1, 0), A(0, -1, 0), A(0, 0, 1), A(0, 0, -1)]
    V, C, F = [], [], []
    for a in (1, -1):
        for b in (1, -1):
            for c in (1, -1):
                k = len(V)
                x, y, z = P[0] * a, P[2] * b, P[4] * c
                V += [q * r for q in (x, y, z, (x + y) * .15, (y + z) * .15, (z + x) * .15, (x + y + z) * .12)]        # between two tips it draws in: without that it is a cube
                C += [(*rgb('#8fd0ff'), 1.)] * 3 + [(*rgb('#ffffff'), 1.)] * 4
                F += [(k + p, k + q, k + 6) for p, q in ((0, 3), (3, 1), (1, 4), (4, 2), (2, 5), (5, 0))]
    return Geo(np.array(V), F, np.array(C), mat='fx', sharp=180)


MOUTH, AIM = A(0, -3.05, 1.95), A(0, -6.15, 1.45)
SWARM = 14
for i in range(SWARM):
    n = f'fx_star{i}'
    m.bone(n, tuple(MOUTH), tuple(MOUTH + A(0, 0, .3)), 'root')
    m.add(star_(.62 - .20 * ((i * 5) % 4) / 3).rot(15 * i, 0, 27 * i).move(*MOUTH), n)
m.bone('fx_splash', (0, -6.3, 1.4), (0, -6.3, 1.8), 'root')
m.add(drops(20, 1.3, (.03, .075), 8, shape=lambda r: (lambda a, q: A(math.cos(a) * q, r.uniform(-.7, .5), math.sin(a) * q))(r.uniform(0, 6.28), r.uniform(.5, 1.3))).move(0, -6.3, 1.5), 'fx_splash')

m.stance({})
Z = (0, 0, 0)
m.swim('idle', 114, cycles=1, loop=True, bob=.05)
H = 42          # it draws the water in, its throat swells, it raises its head, and out of the open mouth comes its own sky: a swarm of stars
ring = lambda a, b, d: dict(scale=[(0, 0), (a, 0), (b, 1), (b + 7, 1.25), (b + 12, 0), (84, 0)], loc=[(0, (0, d, .15)), (a, (0, d, .15)), (b, Z), (b + 12, (0, -.5, 0)), (84, (0, -.5, 0))], rot=[(0, Z), (84, (0, 60, 0))])


def star_way(i):
    """One after another out of the mouth, each on its own turn round the line of fire, and at the end they burst apart."""
    go_, there = 32 + i * .85, H + i * .85
    ph = i * 2.4
    side = lambda k, w: A(math.cos(ph + 3.6 * k), 0, math.sin(ph + 3.6 * k)) * w
    L_, S_, R_ = [(0, Z)], [(0, 0), (go_ - .5, 0)], [(0, Z), (84, (0, 700 if i % 2 else -700, 240))]
    for f in range(math.ceil(go_), math.ceil(there)):
        k = (f - go_) / (there - go_)
        L_.append((f, tuple((AIM - MOUTH) * k + side(k, .14 + .62 * math.sin(math.pi * min(1, k * .9))) + A(0, 0, .16 * math.sin(math.pi * k))))); S_.append((f, .5 + 1.5 * min(1, 2.4 * k)))
    e = AIM - MOUTH + side(1, .38)
    out_ = A(math.cos(ph) * 1.4, -.55, .35 + 1.1 * math.sin(ph))
    L_ += [(there, tuple(e)), (there + 4, tuple(e + out_ * .6)), (there + 10, tuple(e + out_ - A(0, 0, .25))), (84, tuple(e + out_ - A(0, 0, .25)))]
    S_ += [(there, 2.1), (there + 4, 1.6), (there + 10, 0), (84, 0)]
    return dict(loc=L_, scale=S_, rot=R_)


m.swim('attack', 84, {
    'body': dict(loc=[(0, Z), (18, (0, .75, .12)), (28, (0, .90, .18)), (33, (0, .10, .16)), (38, (0, -.75, .10)), (H, (0, -.85, .08)), (50, (0, -.34, .06)), (58, (0, .06, .04)), (68, (0, .12, .03)), (84, Z)],
                 rot=[(0, Z), (18, (-8, 0, 0)), (28, (-15, 0, 0)), (34, (-9, 0, 0)), (39, (-3, 0, 0)), (50, (0, 0, 0)), (60, (-4, 0, 0)), (84, Z)]),
    'neck': dict(rot=[(0, Z), (28, (-7, 0, 0)), (36, (-5, 0, 0)), (48, (-4, 0, 0)), (62, (2, 0, 0)), (84, Z)]),
    'head': dict(rot=[(0, Z), (18, (-9, 0, 0)), (28, (-14, 0, 0)), (36, (-9, 0, 0)), (48, (-7, 0, 0)), (62, (3, 0, 0)), (84, Z)]),
    'jaw': dict(rot=[(0, Z), (14, (22, 0, 0)), (24, (26, 0, 0)), (28, (2, 0, 0)), (32, (30, 0, 0)), (36, (42, 0, 0)), (50, (36, 0, 0)), (60, (-6, 0, 0)), (84, Z)]),
    'chest': dict(scale=[(0, 1), (14, 1), (28, (1.12, 1.0, 1.12)), (32, (1.13, 1.0, 1.13)), (40, (.97, 1.0, .97)), (56, 1), (84, 1)]),
    **{b: dict(rot=[(0, Z), (18, (4, 0, 0)), (28, (6, 0, 0)), (38, (-7, 0, 0)), (46, (-3, 0, 5)), (54, (0, 0, -5)), (64, (0, 0, 3)), (84, Z)]) for b in m.tail},
    'pec1.L': dict(rot=[(0, Z), (18, (0, -10, 0)), (28, (0, -20, 0)), (38, (0, 20, 18)), (50, (0, 10, 6)), (60, (0, -6, 0)), (84, Z)]), 'pec1.R': dict(rot=[(0, Z), (18, (0, 10, 0)), (28, (0, 20, 0)), (38, (0, -20, -18)), (50, (0, -10, -6)), (60, (0, 6, 0)), (84, Z)]),
    'fx_pull': dict(scale=[(0, 0), (9, 0), (13, 1.1), (24, .5), (27, 0), (84, 0)], loc=[(0, (0, -1.2, 0)), (9, (0, -1.2, 0)), (26, (0, .75, .15)), (84, (0, .75, .15))], rot=[(0, Z), (84, (0, -120, 0))]),
    'fx_ring1': dict(scale=[(0, 0), (84, 0)]), 'fx_ring2': dict(scale=[(0, 0), (84, 0)]), 'fx_ring3': dict(scale=[(0, 0), (84, 0)]),
    **{f'fx_star{i}': star_way(i) for i in range(SWARM)},
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 6, .7), (H + 14, .9), (H + 19, 0), (84, 0)], loc=[(0, Z), (H, Z), (H + 19, (0, 0, -.5)), (84, (0, 0, -.5))]),
}, cycles=2, gain=[(0, 1), (18, .5), (H, .3), (60, 1), (84, 1)], extra=range(85), step=1, hit=H, rear=[(0, 1), (18, .9), (28, .8), (38, .25), (50, .15), (62, .6), (76, 1), (84, 1)])
guard(m, 68, turn=26, roll=12, back=.6, R=2.25, at=(0, -1.0, 1.9), curl=9, jaw=-5)
rise(m, 78, z=4.4, back=1.0, splash=1.1)

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=38, pitch=34)
