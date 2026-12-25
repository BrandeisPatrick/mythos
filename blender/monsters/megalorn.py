"""Megalorn, Tooth of the First Ocean: the megalodon. A skull like a cliff with barnacles on the brow, two rows of teeth, burning gills, a torn fin; and on its back,
grown into it with coral, the ribs of the galleon it once came up through. Three pale pilot fish dare to swim with it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#28559a', '#122a58', '#6c9ccc')


def brow(P, v, y):
    a = np.exp(-((y + 2.12) / .20) ** 2 - ((v - .58) / .20) ** 2)
    c = np.exp(-((y + 1.45) / .30) ** 2 - ((v + .25) / .30) ** 2)      # the muscle of the jaw
    return P + np.stack([np.sign(P[..., 0]) * (.055 * a + .05 * c), 0 * y, .05 * a], -1)


hull = Hull([(-2.72, 2.00, .66, .36, .24, 2.7), (-2.25, 1.95, .86, .54, .42, 2.6), (-1.7, 1.88, .98, .68, .60, 2.4), (-1.0, 1.86, .97, .78, .74, 2.2), (-.2, 1.86, .90, .80, .76, 2.05),
             (.7, 1.90, .68, .64, .55, 2), (1.5, 1.95, .40, .41, .33, 2), (2.1, 2.0, .22, .20, .17, 2), (2.65, 2.03, .15, .09, .09, 2)], nose=.44, warp=brow)
m = Shark('megalorn', 'Megalorn, Tooth of the First Ocean', hull, [-1.12, -.55, .05, .65, 1.2, 1.7, 2.2, 2.65], jaw=dict(y0=-2.50, y1=-1.46, w=.86, p=2.6, fade=.6),
          type='Megalodon', level=8, atk=3000, defense=2300, accent='#ff6a3a', range='melee', reach=4.6,
          lore='The first maps left a white space in the middle of the sea. It was not that nobody had been there. Nobody had come back to draw it.')
m.style = dict(yaw=4, tail=9, curve=27, droop=-1.5, lag=.55, gape=27, lift=.32, fins=dict(pec1=.9, pec2=1.2))


def tides(t, back):
    """Old tide lines: ribs of dark water that hang from the ridge and run out on the flank, each with a light edge; two bold strokes over each eye."""
    y, v = t.y, t.x
    for i in range(5):          # five broad bars that hang from the ridge and run out on the flank
        c = -.42 + i * .56
        k = np.clip((v + .02 - .05 * (i % 2)) / .98, 0, 1)
        d = np.abs(y - c + .16 * (1 - v)) - (.135 - .014 * i) * k ** .75 + t.noise(.22, 60 + i, 1, on='w') * .025
        t.shade(.72, t.soft(-d, .022) * (k > 0) * back * (np.hypot(t.wx, y + .92) > .40), '#0a1a3c')
    for i in range(2):
        d = np.abs(y + 2.02 - .13 * i + (v - .75) * .5) - .030 * np.sqrt(np.clip(1 - ((v - .78) / .17) ** 2, 0, 1))
        t.paint('#e8f6ff', t.soft(-d) * (np.abs(v - .78) < .17) * back)
    q = None
    for i, (a, b, c) in enumerate(((-.62, .62, .20), (-.50, .66, .12), (-.38, .58, .22))):       # the scar of an old fight
        d = np.abs(y - (a + (v - .4) * .34)) - .024 * np.sin(np.clip((v - c) / (b - c), 0, 1) * math.pi)
        q = t.soft(-d) * (v > c) * (v < b) * (t.wx < 0)
        t.paint(GOLD, q).raise_(-.010, q)
    for x0, y0, x1, y1, w in ((-.42, -2.52, .10, -2.02, .026), (-.30, -2.62, .20, -2.18, .020), (.34, -2.30, .62, -1.86, .024)):       # teeth of its own kind have crossed this snout
        e, l = A(x1 - x0, y1 - y0), math.hypot(x1 - x0, y1 - y0)
        u = np.clip(((t.wx - x0) * e[0] + (y - y0) * e[1]) / l ** 2, 0, 1)
        d = np.hypot(t.wx - x0 - u * e[0], y - y0 - u * e[1])
        q = t.soft(w * np.sin(math.pi * np.clip(u, .02, .98)) ** .6 - d) * smoothstep(t.n[:, 2], .1, .3) * back
        t.shade(.4, np.exp(-(d / (w * 1.8)) ** 2) * back * smoothstep(t.n[:, 2], .1, .3), '#081430')
        t.paint('#c8dcec', q).raise_(-.012, q)


skin = coat(line=lambda y: -.14 + .05 * np.sin(y * 3.4 + 1.4) + .12 * smoothstep(y, .4, 2.2), wobble=.09, every=.34, pattern=tides,
            gill=dict(y=-1.16, step=.125, low=-.52, high=.34, width=.036), mark=dict(at=(0, -.92), size=.74), seam=(-.5, 2.5, .20), eyes=(*hull.at(-2.02, .30)[0], .095), nose=(-2.56, -.30, .10))
m.body(skin, fine=.055, coarse=.11, cols=80, up=.28, down=.16, inset=.05, throat=.45, chin=.27)
m.gums(.042)
m.teeth((20, 18), (.23, .19), wide=.88, thick=.30)
keep = [l.copy() for l in m.lips]
for i, l in enumerate(m.lips):             # a second row waits behind the first
    h = A(0, m.mouth['y1'], 0) - l * A(1, 1, 0)
    l += h / (np.linalg.norm(h, axis=1, keepdims=True) + 1e-9) * .085 + A(0, 0, .02 if i == 0 else -.02)
m.teeth((15, 13), (.13, .11), wide=.86, thick=.30, span=.8)
m.lips = keep
m.eye(-2.02, .30, .092, brow=26)
lamps(m, -1.16, .125, low=-.52, high=.34, r=.018)

drop(m, -.92, .74)

pec = m.finbones('pec', [(.66, -.55, 1.6), (1.40, -.05, 1.36), (2.05, .50, 1.18)], 'chest')
band = lambda t, e: t.light(.45, t.band(t.y + .06 * t.x, .62, .035, .008), '#cfe8ff')
m.fin('pec', [(.55, -.80, 1.62), (1.15, -.48, 1.46), (1.75, .08, 1.28), (2.16, .70, 1.14)], [(.55, .08, 1.62), (1.0, .18, 1.48), (1.62, .54, 1.30), (2.10, .82, 1.15)], .20,
      finish_fin(under=MILK, tip=CORAL, tip_at=.87, rays=1, pattern=band), pec, mirror=True, chord=13)
d = m.finbones('dors', [(0, -.1, 2.6), (0, .28, 3.15), (0, .56, 3.62)], 'chest', '')
m.fin('dors', [(0, -.50, 2.60), (0, -.30, 2.79), (0, -.13, 2.97), (0, .02, 3.14), (0, .16, 3.31), (0, .32, 3.48), (0, .52, 3.68)],
      [(0, .56, 2.52), (0, .44, 2.72), (0, .10, 2.93), (0, .47, 3.04), (0, .19, 3.27), (0, .54, 3.40), (0, .62, 3.67)], .22, finish_fin(tip=CORAL, tip_at=.86, rays=1), d, chord=13)      # torn, with two real cuts


def wood(t):
    t.paint(t.ramp(t.z, [(0, '#2c1d1a'), (.35, '#5a3a2a'), (.9, '#86593a')]))
    t.light(.25, t.stripes(t.around(), .055, .3, .02, .3, 4, .008), '#c89a6a').shade(.45, t.hollow, '#1a0f1c')
    t.paint('#3f9a86', smoothstep(t.noise(.2, 9, 2, on='w'), .25, .6) * .55)


# the wreck: ribs of a galleon that stand out of the back on both sides of the torn fin, and what is left of its rail
tips = {}
for i, (y, up, wide_) in enumerate(((.08, .62, .30), (.50, .80, .34), (.90, .74, .30), (1.26, .58, .24), (1.58, .40, .18))):
    for q in (1, -1):
        cut = 1 if (i, q) not in ((1, -1), (3, 1)) else .55           # two of them are broken off
        P, n = hull.at(y, .30, q)
        top_ = float(hull.pos(y, math.pi / 2)[2])
        pts = [P - n * .16, P + n * .04 + A(0, 0, .02), P + A(q * wide_ * .75, .02, .24 * up / .7), A(P[0] + q * wide_ * .70, y + .06, top_ + up * .40), A(P[0] * .92 + q * wide_ * .28, y + .12, top_ + up)]
        if cut < 1:
            pts = pts[:4]
        r = np.array([.085, .080, .070, .060, .034][:len(pts)]) * (1 - .06 * i)
        m.ride(tube(pts, r, 10, 5, up=(0, 1, 0), sharp=180).use('stone').surface('smooth').paint('#5a3a2a').brush(wood).tile('bark'), y=y)
        tips[i, q] = pts[-1]
rail = [tips[0, 1] + A(-.02, -.34, -.10), tips[0, 1] + A(0, 0, -.12), tips[1, 1] + A(0, 0, -.13), tips[2, 1] + A(0, 0, -.12), tips[2, 1] + A(.02, .20, -.17)]
m.ride(tube(rail, [.030, .048, .052, .046, .022], 10, 6, sharp=180).use('stone').surface('smooth').paint('#5a3a2a').brush(wood).tile('bark'))


def reef(t):
    d = np.hypot(t.x, t.y)
    t.shade(.4, t.hollow, '#5a1a4a')
    _, rim, _ = t.cells(.10, 4, on='w')
    t.light(.4, smoothstep(rim, .1, .5), '#fff0dc').shade(.35, 1 - smoothstep(rim, .0, .14), '#7a2a5a').raise_(.008, smoothstep(rim, 0, .5))


for x, y, r, c in ((.34, .28, .17, '#ff7d5e'), (-.30, .72, .15, '#8f6fd6'), (.20, 1.08, .13, '#ffc65a'), (-.44, .12, .11, '#3cc0a4'), (-.16, 1.42, .10, '#ff7d5e'), (.48, .62, .10, '#f48fb4')):      # the coral that holds the wood
    P = hull.pos(y, math.acos(max(-1, min(1, x / float(hull.row(y)[1])))))
    g = ball((r * 1.35, r * 1.5, r * .80), 24, 14)
    a_ = np.arctan2(g.v[:, 1], g.v[:, 0])
    g.v *= (1 + .16 * np.sin(a_ * 5 + x * 9) * np.hypot(g.v[:, 0], g.v[:, 1]) / (r * 1.4))[:, None]          # lobed like a brain coral, and grown into the skin
    m.ride(g.move(P[0], P[1], P[2] - r * .22).use('stone').surface('smooth').paint(c).brush(reef), y=y)
for x, y, r in ((-.40, -1.90, .075), (-.27, -1.77, .055), (-.50, -1.74, .048), (.46, -1.66, .062), (.33, -1.60, .042)):     # barnacles on the brow
    a = math.acos(max(-1, min(1, x / float(hull.row(y)[1]))))
    P = hull.pos(y, a)
    g = lathe([(r * 1.25, -r * .3), (r * 1.1, r * .2), (r * .62, r * .85), (r * .42, r * .82), (r * .30, r * .35), (0, r * .30)], 14, 2, sharp=180)
    m.ride(g.aim(P, (x * .5, 0, 1)).use('stone').surface('smooth').paint('#cfd6d2').brush(lambda t: t.paint(t.ramp(t.z, [(-.02, '#7f8f98'), (.03, '#dfe4dc'), (.06, '#fbf6e8')])).shade(.7, t.hollow, '#1a2440')), y=y)
m.fin('pelv', [(.24, .98, 1.62), (.52, 1.18, 1.46), (.66, 1.40, 1.38)], [(.20, 1.44, 1.68), (.44, 1.42, 1.52), (.63, 1.52, 1.38)], .09, finish_fin(under=MILK), mirror=True)
fl = [m.bone('flukeU', (0, 2.65, 2.10), (0, 3.2, 2.95), m.tail[-1]), m.bone('flukeL', (0, 2.65, 1.96), (0, 3.0, 1.25), m.tail[-1])]
m.fin('fluke', [(0, 3.10, .98), (0, 2.80, 1.42), (0, 2.42, 1.90), (0, 2.38, 2.12), (0, 2.74, 2.64), (0, 3.36, 3.32)], [(0, 3.22, 1.0), (0, 3.02, 1.56), (0, 2.92, 1.94), (0, 2.94, 2.14), (0, 3.14, 2.66), (0, 3.50, 3.31)],
      .26, finish_fin(both_ends=True, tip=CORAL, tip_at=.86, rays=1), fl, both_ends=True, spread=.5, chord=13)
m.style['soft'] = [('flukeU', 4.0, 8), ('flukeL', 3.8, 6)]
m.style['hold'] = {'head': (-7, 0, 0), 'neck': (-5, 0, 0)}

# pilot fish: small, striped, each on two bones
PILOT = [((1.25, -1.35, 1.25), 0.0), ((-1.35, -.55, 2.35), 2.1), ((1.15, .75, 2.55), 4.2)]
bars = lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, '#ffffff'), (0, '#dfe9f0'), (1, '#a9bccb')])), t.paint('#1c3f86', t.stripes(t.z, .13, .42, soft=.006)),
                  t.paint('#04102a', t.soft(.021 - np.hypot(t.z - .055, t.y - .012))), t.paint(CORAL, t.soft(.030 - np.hypot(t.z - .055, t.y - .012)) - t.soft(.021 - np.hypot(t.z - .055, t.y - .012))))
for i, ((x, y, z), _) in enumerate(PILOT):
    a, b = m.bone(f'pilot{i + 1}', (x, y, z), (x, y + .375, z), 'root'), None
    b = m.bone(f'pilot{i + 1}b', (x, y + .375, z), (x, y + .80, z), a)
    first = len(m.parts)
    f = tube([(x, y - .22, z), (x, y - .16, z), (x, y, z), (x, y + .2, z), (x, y + .36, z), (x, y + .42, z)], [(.0, .0), (.045, .055), (.075, .10), (.055, .075), (.02, .026), (.012, .02)], 16, 4, sharp=180)
    m.add(f.use('bone').surface('smooth').paint(SKY).brush(bars), bones=[a, b], power=3)
    for le, te, th in (([(x, y - .02, z + .08), (x, y + .08, z + .15), (x, y + .16, z + .19)], [(x, y + .2, z + .06), (x, y + .17, z + .11), (x, y + .21, z + .18)], .022),
                       ([(x, y + .56, z - .14), (x, y + .42, z - .05), (x, y + .36, z), (x, y + .42, z + .05), (x, y + .56, z + .14)], [(x, y + .60, z - .14), (x, y + .53, z - .06), (x, y + .49, z), (x, y + .53, z + .06), (x, y + .60, z + .14)], .022)):
        g = m.fin('p', le, te, th, finish_fin(top='#b9cad6', dark='#5a7896'), chord=7, res=4, both_ends=len(le) == 5)
        W = smoothstep(g.v[:, 1], y + .12, y + .38)
        g.w = ('own', [a, b], np.column_stack([1 - W, W]))
    for g in m.parts[first:]:
        g.v = (g.v - A(x, y, z)) * 1.5 + A(x, y, z)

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
    'jaw': dict(rot=[(0, Z), (13, (-20, 0, 0)), (28, (28, 0, 0)), (H - 3, (30, 0, 0)), (H, (-13, 0, 0)), (54, (-14, 0, 0)), (66, (4, 0, 0)), (84, Z)], loc=[(0, Z), (18, Z), (29, (0, -.12, 0)), (H, (0, -.12, .02)), (56, Z), (84, Z)]),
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
    m.done(clip='idle', frame=0, yaw=42, pitch=26)
