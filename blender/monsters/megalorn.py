"""Megalorn, Tooth of the First Ocean: the megalodon. Broad blunt head, a throat like a cave with two rows of saw-edged teeth, a long strong body with two real fins on its back;
old marks of tide lines on the flanks, and three pilot fish that dare to swim with it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *


def brow(P, v, y):
    a = np.exp(-((y + 2.12) / .20) ** 2 - ((v - .58) / .20) ** 2)
    c = np.exp(-((y + 1.45) / .30) ** 2 - ((v + .25) / .30) ** 2)      # the muscle of the jaw
    return P + np.stack([np.sign(P[..., 0]) * (.055 * a + .05 * c), 0 * y, .05 * a], -1)


hull = Hull([(-2.75, 2.02, .36, .26, .16, 2.3), (-2.25, 1.95, .56, .43, .34, 2.3), (-1.7, 1.88, .74, .58, .54, 2.2), (-1.0, 1.86, .88, .76, .74, 2.1), (-.2, 1.86, .87, .80, .76, 2.05),
             (.7, 1.90, .66, .64, .55, 2), (1.5, 1.95, .39, .41, .33, 2), (2.1, 2.0, .21, .20, .17, 2), (2.65, 2.03, .15, .09, .09, 2)], nose=.42, warp=brow)
m = Shark('megalorn', 'Megalorn, Tooth of the First Ocean', hull, [-1.12, -.55, .05, .65, 1.2, 1.7, 2.2, 2.65], jaw=dict(y0=-2.38, y1=-1.42, w=.66, p=2.4, fade=.6),
          type='Megalodon', level=8, atk=3000, defense=2300, accent='#ff6a3a', range='melee', reach=4.6,
          lore='The first maps left a white space in the middle of the sea. It was not that nobody had been there. Nobody had come back to draw it.')
m.style = dict(yaw=4, tail=9, curve=13, droop=-1.5, lag=.55, gape=20, fins=dict(pec1=.9, pec2=1.2))


def tides(t, back):
    """Old tide lines: ribs of dark water that hang from the ridge and run out on the flank, each with a light edge; two bold strokes over each eye."""
    y, v = t.y, t.x
    r = np.zeros(len(y), np.float32)
    for i in range(9):
        c = .35 + i * .27
        low = .02 + .05 * (i % 2) + .03 * i
        k = np.clip((v - low) / (1 - low), 0, 1)
        d = np.abs(y - c + .55 * (1 - v) ** 1.5 * .5) - (.075 - .004 * i) * k ** .8
        q = t.soft(-d, .01) * (v > low)
        t.light(.40, np.exp(-((d - .022) / .016) ** 2) * (v > low + .03) * back, '#a8d8ff')
        r = np.maximum(r, q)
    t.shade(.75, r * back, '#081f58').raise_(.006, r * back)
    for i in range(2):
        d = np.abs(y + 2.02 - .13 * i + (v - .75) * .5) - .030 * np.sqrt(np.clip(1 - ((v - .78) / .17) ** 2, 0, 1))
        t.paint('#e8f6ff', t.soft(-d) * (np.abs(v - .78) < .17) * back)
    q = None
    for i, (a, b, c) in enumerate(((-.62, .62, .20), (-.50, .66, .12), (-.38, .58, .22))):       # the scar of an old fight
        d = np.abs(y - (a + (v - .4) * .34)) - .020 * np.sin(np.clip((v - c) / (b - c), 0, 1) * math.pi)
        q = t.soft(-d) * (v > c) * (v < b) * (t.wx < 0)
        t.light(.7, q, '#d8ecfc').raise_(-.010, q)


skin = coat(line=lambda y: -.14 + .05 * np.sin(y * 3.4 + 1.4) + .12 * smoothstep(y, .4, 2.2), wobble=.09, every=.34, top='#154a9c', pattern=tides, cape=(.70, 1.4, .10),
            gill=dict(y=-1.16, step=.125, low=-.52, high=.34, width=.036), mark=dict(at=(0, -.92), size=.70), seam=(-.5, 2.5, .20), eyes=(.495, -2.10, 2.13, .095), nose=(-2.56, -.30, .10))
m.body(skin, fine=.055, coarse=.11, cols=80, up=.26, down=.12, inset=.05, throat=.45)
m.gums(.042)
m.teeth((20, 18), (.20, .165), wide=.86, thick=.30)
keep = [l.copy() for l in m.lips]
for i, l in enumerate(m.lips):             # a second row waits behind the first
    h = A(0, m.mouth['y1'], 0) - l * A(1, 1, 0)
    l += h / (np.linalg.norm(h, axis=1, keepdims=True) + 1e-9) * .085 + A(0, 0, .02 if i == 0 else -.02)
m.teeth((15, 13), (.13, .11), wide=.86, thick=.30, span=.8)
m.lips = keep
m.eye(-2.10, .33, .088, brow=24)

drop(m, -.92, .70)

pec = m.finbones('pec', [(.66, -.55, 1.6), (1.40, -.05, 1.36), (2.05, .50, 1.18)], 'chest')
band = lambda t, e: t.light(.45, t.band(t.y + .06 * t.x, .62, .035, .008), '#cfe8ff')
m.fin('pec', [(.55, -.80, 1.62), (1.15, -.48, 1.46), (1.75, .08, 1.28), (2.16, .70, 1.14)], [(.55, .08, 1.62), (1.0, .18, 1.48), (1.62, .54, 1.30), (2.10, .82, 1.15)], .20,
      finish_fin(top='#1b57b0', under=MILK, tip=CORAL, tip_at=.87, rays=1, pattern=band), pec, mirror=True, chord=13)
d = m.finbones('dors', [(0, -.1, 2.6), (0, .28, 3.15), (0, .56, 3.62)], 'chest', '')
m.fin('dors', [(0, -.50, 2.60), (0, -.12, 2.98), (0, .20, 3.36), (0, .52, 3.68)], [(0, .56, 2.52), (0, .40, 2.74), (0, .42, 3.20), (0, .60, 3.67)], .22, finish_fin(top='#1b57b0', tip=CORAL, tip_at=.80, rays=1, pattern=band), d, chord=13)
m.fin('dors2', [(0, 1.30, 2.36), (0, 1.52, 2.58), (0, 1.74, 2.78)], [(0, 1.76, 2.24), (0, 1.70, 2.42), (0, 1.86, 2.76)], .10, finish_fin(top='#1b57b0', tip=CORAL, tip_at=.76, rays=1))
m.fin('pelv', [(.24, .98, 1.62), (.52, 1.18, 1.46), (.66, 1.40, 1.38)], [(.20, 1.44, 1.68), (.44, 1.42, 1.52), (.63, 1.52, 1.38)], .09, finish_fin(top='#1b57b0', under=MILK), mirror=True)
fl = [m.bone('flukeU', (0, 2.65, 2.10), (0, 3.2, 2.95), m.tail[-1]), m.bone('flukeL', (0, 2.65, 1.96), (0, 3.0, 1.25), m.tail[-1])]
m.fin('fluke', [(0, 3.10, .98), (0, 2.80, 1.42), (0, 2.42, 1.90), (0, 2.38, 2.12), (0, 2.74, 2.64), (0, 3.36, 3.32)], [(0, 3.22, 1.0), (0, 3.02, 1.56), (0, 2.92, 1.94), (0, 2.94, 2.14), (0, 3.14, 2.66), (0, 3.50, 3.31)],
      .26, finish_fin(top='#1b57b0', both_ends=True, tip=CORAL, tip_at=.86, rays=1), fl, both_ends=True, spread=.5, chord=13)
m.style['soft'] = [('flukeU', 4.0, 8), ('flukeL', 3.8, 6)]
m.style['hold'] = {'head': (-7, 0, 0), 'neck': (-5, 0, 0)}

# pilot fish: small, striped, each on two bones
PILOT = [((1.25, -1.35, 1.25), 0.0), ((-1.35, -.55, 2.35), 2.1), ((1.15, .75, 2.55), 4.2)]
bars = lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, '#ffffff'), (-.1, MILK), (.15, '#8cc4f4'), (1, '#4a94e4')])), t.shade(.85, t.stripes(t.z, .105, .46, soft=.006), '#071a4a'),
                  t.paint('#04102a', t.soft(.021 - np.hypot(t.z - .055, t.y - .012))), t.paint(CORAL, t.soft(.030 - np.hypot(t.z - .055, t.y - .012)) - t.soft(.021 - np.hypot(t.z - .055, t.y - .012))))
for i, ((x, y, z), _) in enumerate(PILOT):
    a, b = m.bone(f'pilot{i + 1}', (x, y, z), (x, y + .25, z), 'root'), None
    b = m.bone(f'pilot{i + 1}b', (x, y + .25, z), (x, y + .52, z), a)
    f = tube([(x, y - .22, z), (x, y - .16, z), (x, y, z), (x, y + .2, z), (x, y + .36, z), (x, y + .42, z)], [(.0, .0), (.045, .055), (.075, .10), (.055, .075), (.02, .026), (.012, .02)], 16, 4, sharp=180)
    m.add(f.use('bone').surface('smooth').paint(SKY).brush(bars), bones=[a, b], power=3)
    for le, te, th in (([(x, y - .02, z + .08), (x, y + .08, z + .15), (x, y + .16, z + .19)], [(x, y + .2, z + .06), (x, y + .17, z + .11), (x, y + .21, z + .18)], .022),
                       ([(x, y + .56, z - .14), (x, y + .42, z - .05), (x, y + .36, z), (x, y + .42, z + .05), (x, y + .56, z + .14)], [(x, y + .60, z - .14), (x, y + .53, z - .06), (x, y + .49, z), (x, y + .53, z + .06), (x, y + .60, z + .14)], .022)):
        g = m.fin('p', le, te, th, finish_fin(tip=CORAL if th == 0 else None), chord=7, res=4, both_ends=len(le) == 5)
        W = smoothstep(g.v[:, 1], y + .12, y + .38)
        g.w = ('own', [a, b], np.column_stack([1 - W, W]))

pool(m, 1.9)
m.bone('fx_bite', (0, -5.0, 1.9), (0, -5.0, 2.3), 'root')
m.bone('fx_bite2', (0, -5.0, 1.9), (0, -5.0, 2.3), 'root')
m.bone('fx_wave', (0, -4.2, .04), (0, -4.2, .4), 'root')
m.bone('fx_wave2', (0, -4.2, .04), (0, -4.2, .4), 'root')
m.bone('fx_splash', (0, -4.4, .3), (0, -4.4, .8), 'root')
m.bone('fx_guard', (0, -1.6, 1.8), (0, -1.6, 2.2), 'root')
m.add(crescent(1.05, 1.62, 20, 160, seg=36).rot(14, 0, 0).move(0, -5.0, 1.9), 'fx_bite')
m.add(crescent(1.05, 1.62, 200, 340, seg=36).rot(-14, 0, 0).move(0, -5.0, 1.9), 'fx_bite2')
m.add(hoop(1.5, .34, .16, '#3f9ae8', waves=9, amp=.05, seg=64).move(0, -4.2, .04), 'fx_wave')
m.add(hoop(1.05, .20, .10, '#3f9ae8', waves=7, amp=.04, seg=56).move(0, -4.2, .04), 'fx_wave2')
m.add(drops(22, 1.6, (.035, .085), 8, shape=lambda r: (lambda a, q: A(math.cos(a) * q, math.sin(a) * q * .7, r.uniform(.2, 1.7)))(r.uniform(0, 6.28), r.uniform(.8, 1.7))).move(0, -4.4, .1), 'fx_splash')
m.add(shell(2.2, seg=34, rows=18).move(0, -1.0, 1.8), 'fx_guard')

m.stance({})
Z = (0, 0, 0)


def shoal(L, away=()):
    """The three keep their places beside the great one, and slip behind it when it fights."""
    out = {}
    for i, ((x, y, z), p) in enumerate(PILOT):
        fr = range(0, L + 1, 3)
        w = lambda f: 2 * math.pi * f / L + p
        h = (lambda f: float(pchip([q[0] for q in away], [q[1] for q in away], f))) if away else (lambda f: 0)
        out[f'pilot{i + 1}'] = dict(loc=[(f, (.10 * (math.sin(w(f)) - 0 * p) - x * .35 * h(f), .16 * math.sin(w(f) + 1) + (2.2 + .3 * i - y * .5) * h(f), .08 * math.sin(2 * w(f)) + .5 * h(f))) for f in fr],
                                    rot=[(f, (0, 0, 7 * math.sin(4 * w(f)))) for f in fr])
        out[f'pilot{i + 1}b'] = dict(rot=[(f, (0, 0, 22 * math.sin(4 * w(f) - 1.1))) for f in fr])
    return out


m.swim('idle', 108, shoal(108), cycles=1, loop=True, bob=.05)
H = 36
m.swim('attack', 84, {**shoal(84, [(0, 0), (14, .8), (30, 1), (60, 1), (80, 0), (84, 0)]),
    'body': dict(loc=[(0, Z), (15, (0, .9, .1)), (28, (0, -.9, 1.35)), (H, (0, -2.1, -.02)), (H + 4, (0, -2.2, -.22)), (50, (0, -1.9, .0)), (68, (0, -.5, .12)), (84, Z)],
                 rot=[(0, Z), (15, (13, 0, 0)), (28, (-38, 0, 0)), (H, (14, 0, 0)), (H + 4, (16, 0, 0)), (50, (6, 0, 6)), (66, (-2, 0, -3)), (84, Z)]),
    'neck': dict(rot=[(0, Z), (15, (9, 0, 0)), (28, (-12, 0, 0)), (H, (4, 0, 0)), (H + 6, (0, 0, 9)), (H + 11, (0, 0, -9)), (H + 16, (0, 0, 5)), (60, Z), (84, Z)]),
    'head': dict(rot=[(0, Z), (15, (9, 0, 0)), (28, (-26, 0, 0)), (H - 3, (-24, 0, 0)), (H, (4, 0, 0)), (H + 6, (4, 0, 14)), (H + 11, (4, 0, -14)), (H + 16, (2, 0, 8)), (60, Z), (84, Z)]),
    'jaw': dict(rot=[(0, Z), (13, (-17, 0, 0)), (28, (36, 0, 0)), (H - 3, (38, 0, 0)), (H, (-18, 0, 0)), (54, (-16, 0, 0)), (66, (4, 0, 0)), (84, Z)], loc=[(0, Z), (18, Z), (29, (0, -.12, 0)), (H, (0, -.12, .02)), (56, Z), (84, Z)]),
    'gum': dict(loc=[(0, Z), (18, Z), (29, (0, -.14, -.09)), (H, (0, -.10, -.05)), (56, Z), (84, Z)]),
    **{b: dict(rot=[(0, Z), (15, (5, 0, 5)), (28, (9, 0, -4)), (H, (-9, 0, 0)), (H + 8, (-3, 0, 0)), (62, (2, 0, 0)), (84, Z)]) for b in m.tail},
    'pec1.L': dict(rot=[(0, Z), (15, (0, -14, 0)), (28, (0, -28, 0)), (H, (0, 24, 12)), (52, (0, 8, 0)), (84, Z)]), 'pec1.R': dict(rot=[(0, Z), (15, (0, 14, 0)), (28, (0, 28, 0)), (H, (0, -24, -12)), (52, (0, -8, 0)), (84, Z)]),
    'fx_bite': dict(scale=[(0, 0), (H - 5, 0), (H, 1), (H + 6, 1.1), (H + 10, 0), (84, 0)], loc=[(0, (0, 0, .5)), (H - 5, (0, 0, .5)), (H, Z), (84, Z)]),
    'fx_bite2': dict(scale=[(0, 0), (H - 5, 0), (H, 1), (H + 6, 1.1), (H + 10, 0), (84, 0)], loc=[(0, (0, 0, -.4)), (H - 5, (0, 0, -.4)), (H, Z), (84, Z)]),
    'fx_wave': dict(scale=[(0, 0), (H - 1, 0), (H + 8, 1), (H + 18, 1.45), (H + 24, 0), (84, 0)], rot=[(0, Z), (84, (0, 0, 60))]),
    'fx_wave2': dict(scale=[(0, 0), (H + 3, 0), (H + 12, 1), (H + 22, 1.5), (H + 27, 0), (84, 0)], rot=[(0, Z), (84, (0, 0, -60))]),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 5, 1), (H + 13, 1.3), (H + 18, 0), (84, 0)], loc=[(0, Z), (H, Z), (H + 6, (0, 0, .4)), (H + 18, (0, 0, -.4)), (84, (0, 0, -.4))]),
}, cycles=2, gain=[(0, 1), (15, .5), (H, .3), (56, 1), (84, 1)], extra=(H - 3, H, H + 1), hit=H)
m.swim('defend', 66, {**shoal(66, [(0, 0), (12, .9), (50, .9), (64, 0), (66, 0)]),
    'body': dict(loc=[(0, Z), (13, (.1, .5, .1)), (28, (.1, .55, .1)), (32, (.1, .85, .12)), (40, (.1, .55, .1)), (50, (.1, .45, .1)), (66, Z)], rot=[(0, Z), (13, (-9, 12, 26)), (50, (-9, 12, 26)), (66, Z)]),
    'head': dict(rot=[(0, Z), (13, (3, 0, -14)), (50, (3, 0, -14)), (66, Z)]), 'neck': dict(rot=[(0, Z), (13, (0, 0, -9)), (50, (0, 0, -9)), (66, Z)]),
    'jaw': dict(rot=[(0, Z), (13, (-15, 0, 0)), (28, (-15, 0, 0)), (32, (6, 0, 0)), (42, (-12, 0, 0)), (66, Z)]),
    **{b: dict(rot=[(0, Z), (13, (0, 0, 9)), (50, (0, 0, 9)), (66, Z)]) for b in m.tail[:5]},
    'pec1.L': dict(rot=[(0, Z), (13, (0, 24, -24)), (50, (0, 24, -24)), (66, Z)]),
    'fx_guard': dict(scale=[(0, 0), (7, 0), (14, 1), (30, 1), (33, 1.08), (39, 1), (50, 1), (56, 0), (66, 0)]),
}, cycles=1, gain=[(0, 1), (13, .4), (50, .4), (66, 1)], guard=(13, 50))
rise(m, 76, z=4.4, back=1.0, splash=1.1)
for f, k in m.clips['summon']['keys'].items():      # the pilot fish come out of the ring after it
    u = float(smoothstep(f, 34, 70))
    for i, ((x, y, z), p) in enumerate(PILOT):
        g = shoal(76)[f'pilot{i + 1}']['loc']
        c = [float(np.interp(f, [q[0] for q in g], [q[1][j] for q in g])) for j in range(3)]
        w = 2 * math.pi * f / 76 + p
        k[f'pilot{i + 1}'] = dict(loc=(c[0] - x * .8 * (1 - u), c[1] + (1 - y) * .5 * (1 - u), c[2] - (z + .6) * (1 - u)), rot=(-50 * math.sin(math.pi * u), 0, 7 * math.sin(4 * w)))
        k[f'pilot{i + 1}b'] = dict(rot=(0, 0, 22 * math.sin(4 * w - 1.1)))

if __name__ == '__main__':
    m.done(clip='attack', frame=32, yaw=38, pitch=8)
