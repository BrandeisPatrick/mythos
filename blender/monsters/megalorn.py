"""Megalorn, Tooth of the First Ocean: the megalodon as the king of drowned ships. Its skull is a helm of ship's armour with a hard brow and burning slits; from its shoulders rise the ribs
of the galleon it once came up through, swept back like wings, with what is left of the black sails between them. One row of teeth in three sizes, gills that burn, a torn fin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#24508f', '#0e1f45', '#6a9acb')


def brow(P, v, y):
    a = np.exp(-((y + 2.12) / .20) ** 2 - ((v - .58) / .20) ** 2)
    c = np.exp(-((y + 1.45) / .30) ** 2 - ((v + .25) / .30) ** 2)      # the muscle of the jaw
    return P + np.stack([np.sign(P[..., 0]) * (.055 * a + .05 * c), 0 * y, .05 * a], -1)


hull = Hull([(-2.72, 2.00, .66, .36, .24, 2.7), (-2.25, 1.95, .86, .54, .42, 2.6), (-1.7, 1.88, .98, .68, .60, 2.4), (-1.0, 1.86, .97, .78, .74, 2.2), (-.2, 1.86, .90, .80, .76, 2.05),
             (.7, 1.90, .68, .64, .55, 2), (1.5, 1.95, .40, .41, .33, 2), (2.1, 2.0, .22, .20, .17, 2), (2.65, 2.03, .15, .09, .09, 2)], nose=.44, warp=brow)
m = Shark('megalorn', 'Megalorn, Tooth of the First Ocean', hull, [-1.12, -.55, .05, .65, 1.2, 1.7, 2.2, 2.65], jaw=dict(y0=-2.50, y1=-1.46, w=.86, p=2.6, fade=.6),
          type='Megalodon', level=8, atk=3000, defense=2300, accent='#ff6a3a', range='melee', reach=4.6,
          lore='The first maps left a white space in the middle of the sea. It was not that nobody had been there. Nobody had come back to draw it.')
m.style = dict(yaw=4, tail=9, curve=19, droop=-1.5, lag=.55, gape=27, lift=.32, fins=dict(pec1=.9, pec2=1.2))


def tides(t, back):
    """Old tide lines: ribs of dark water that hang from the ridge and run out on the flank, each with a light edge; two bold strokes over each eye."""
    y, v = t.y, t.x
    for i in range(5):          # five broad bars that hang from the ridge and run out on the flank
        c = -.42 + i * .56
        k = np.clip((v + .02 - .05 * (i % 2)) / .98, 0, 1)
        d = np.abs(y - c + .16 * (1 - v)) - (.135 - .014 * i) * k ** .75 + t.noise(.22, 60 + i, 1, on='w') * .025
        t.shade(.72, t.soft(-d, .022) * (k > 0) * back * (np.hypot(t.wx, y + .92) > .40), '#0a1a3c')
    for x0, y0, x1, y1, w in ((-.42, -2.52, .10, -2.02, .026), (-.30, -2.62, .20, -2.18, .020), (.34, -2.30, .62, -1.86, .024)):       # teeth of its own kind have crossed this snout
        e, l = A(x1 - x0, y1 - y0), math.hypot(x1 - x0, y1 - y0)
        u = np.clip(((t.wx - x0) * e[0] + (y - y0) * e[1]) / l ** 2, 0, 1)
        d = np.hypot(t.wx - x0 - u * e[0], y - y0 - u * e[1])
        q = t.soft(w * np.sin(math.pi * np.clip(u, .02, .98)) ** .6 - d) * smoothstep(t.n[:, 2], .1, .3) * back
        t.shade(.4, np.exp(-(d / (w * 1.8)) ** 2) * back * smoothstep(t.n[:, 2], .1, .3), '#081430')
        t.paint('#c8dcec', q).raise_(-.012, q)


def deep(t, back):
    tides(t, back)
    rings(t, .22, -.36, -1.1, 2.3)
    k = smoothstep(-t.y, 1.75, 2.1)
    t.paint(t.ramp(t.n[:, 2] + .12 * t.noise(.2, 3, 2, on='w'), [(-.8, '#0c1c40'), (0, '#1c4078'), (.8, PAL['main'])]), k * .9)


skin = coat(line=lambda y: -.20 + .05 * np.sin(y * 3.4 + 1.4) + .12 * smoothstep(y, .4, 2.2) - .42 * smoothstep(-y, 1.1, 1.9) - .55 * smoothstep(-y, 1.9, 2.25), water=0, wobble=.09, every=.34, pattern=deep, belly='#dbe6ee',
            gill=dict(y=-1.02, step=.125, low=-.55, high=.22, width=.040), nose=(-2.56, -.30, .10), eyes=(*hull.at(-1.96, .33)[0], .17))
m.body(skin, fine=.055, coarse=.11, cols=80, up=.28, down=.16, inset=.05, throat=.45, chin=.27, guard_=.62)
m.rails((.075, .055), out=.015)
m.teeth((17, 16), (.30, .25), wide=.62, thick=.36, hook=.42, lean=.34, sink=.02)
m.armour(-2.72, -.98, [(0, 70), (.18, 74), (.34, 66), (.46, 58), (.60, 66), (.78, 84), (1, 92)], H=.085, crest=.16, horn=.62, sweep=.10, flare=.14, brow=(-1.95, .13, .34), at=.74, rows=36, cols=53, ends=(.6, 1), paint=plating(line=.040, at=.085))
m.armour(-1.10, -.30, [(0, 60), (.5, 66), (1, 58)], H=.07, crest=.07, horn=.34, flare=.13, at=.62, sweep=.16, paint=plating(line=.036, at=.08, keel=False, mark=dict(at=(0, -.62), size=.44)))
m.slit(-1.96, .37, long=.34, high=.40, tilt=24, sink=.05)
m.gem(-2.30, .15, out=.20)
lamps(m, -1.02, .125, low=-.55, high=.22, r=.022)

pec = m.finbones('pec', [(.66, -.55, 1.6), (1.40, -.05, 1.36), (2.05, .50, 1.18)], 'chest')
m.fin('pec', [(.55, -.80, 1.62), (1.15, -.48, 1.46), (1.75, .08, 1.28), (2.16, .70, 1.14)], [(.55, .08, 1.62), (1.0, .18, 1.48), (1.62, .54, 1.30), (2.10, .82, 1.15)], .20,
      finish_fin(under=MILK, rays=1, pattern=edge), pec, mirror=True, chord=13)
d = m.finbones('dors', [(0, -.1, 2.6), (0, .28, 3.15), (0, .56, 3.62)], 'chest', '')
m.fin('dors', [(0, -.20, 2.58), (0, .10, 2.90), (0, .36, 3.18), (0, .62, 3.44), (0, .92, 3.66)],
      [(0, .74, 2.50), (0, .60, 2.72), (0, .36, 2.92), (0, .76, 3.16), (0, .98, 3.65)], .18, finish_fin(rays=1, pattern=edge), d, chord=13)      # a sickle with one old cut


def wood(t):
    u = t.z
    t.paint(t.ramp(t.n[:, 2], [(-.8, '#130d14'), (.1, '#35231f'), (1, '#6e4a34')]))
    t.light(.22, t.stripes(t.around(), .06, .3, .02, .3, 4, .008), '#b98a5a').shade(.5, t.hollow, '#0b0812')


def cap(t):
    t.paint(t.ramp(t.n[:, 2], [(-.6, '#6e4418'), (.3, '#c08a34'), (1, '#f4cf7c')]))


def sail(t):
    """What is left of the sails: nearly black, worn to a cold blue at the torn edge, one gold seam, folds that fall from the yard."""
    r = np.linalg.norm(np.stack([np.abs(t.wx) - .5, t.wy + .5, t.wz - 2.5], 1), axis=1)
    t.paint(t.ramp(r, [(.2, '#070b1c'), (1.2, '#111b3c'), (2.1, '#1f3a6a'), (2.7, '#3f74a8')]))
    f = t.noise(.16, 5, 2, on='w', stretch=(1, 1, 4))
    t.light(.16, np.clip(f, 0, 1), '#6aa0d8').shade(.35, np.clip(-f, 0, 1), '#04060f')
    k = t.band(r, 1.62, .035, .004)
    t.paint(GOLD, k * .8)


# the crown of the wreck: five ribs on each side, rooted in the shoulders, all swept up and back; torn sailcloth between them
TIPS = [(1.02, .62, 4.55), (1.72, 1.10, 4.30), (2.22, 1.62, 3.78), (2.38, 2.02, 3.12), (2.05, 2.25, 2.46)]
wing = [m.bone('wing1.L', (.50, -.55, 2.50), (1.10, .05, 3.35), 'chest'), m.bone('wing2.L', (1.10, .05, 3.35), (1.75, .95, 4.05), 'wing1.L')]
for b in ('wing1.L', 'wing2.L'):
    h, tt, p = m.bones[b]
    f = A(-1, 1, 1)
    m.bones[b[:-2] + '.R'] = (h * f, tt * f, 'chest' if p == 'chest' else p[:-2] + '.R')


def carried(g):
    """Skin of ribs and sails: the root goes with the back, then the two bones of the wing."""
    r = np.linalg.norm(g.v - A(.50, -.55, 2.50), axis=1)
    b, o = 1 - smoothstep(r, .10, .55), smoothstep(r, .9, 2.0)
    W = m.spine(np.clip(g.v[:, 1], -1.0, .1)) * b[:, None]
    return m.own(g, np.column_stack([W, (1 - b) * (1 - o), (1 - b) * o]), [q for q, _ in m.row_] + wing)


ribs = []
for i, T in enumerate(TIPS):
    P, n = hull.at(-.92 + .20 * i, .70 - .05 * i)
    T = A(*T)
    d = T - P
    ribs.append([P - n * .12, P + d * .22 + A(.16, -.10, .16), P + d * .60 + A(.20, -.16, .26), T])
    c = spline(ribs[-1], 8)
    r = np.array([.115, .105, .070, .0]) * (1 - .07 * i)
    m._put(carried(tube(ribs[-1], r, 10, 7, up=(0, 1, 0), sharp=180).use('stone').surface('smooth').paint('#35231f').brush(wood).tile('bark')), True)
    k = int(len(c) * .66)       # the last third is shod with bronze
    q = c[k:]
    m._put(carried(tube(q[[0, len(q) // 3, 2 * len(q) // 3, -1]], [r[2] * 1.02, r[2] * .86, r[2] * .52, 0], 10, 4, up=(0, 1, 0), sharp=180).use('metal').surface('smooth').paint(GOLD).brush(cap)), True)
cloth = membrane([spline(q, 8)[3:-2] for q in ribs], scallop=.42, res=10, cross=6, thick=.014, sag=.10)
m._put(carried(cloth.use('cloth').surface('smooth').paint('#111b3c').brush(sail)), True)


m.fin('pelv', [(.24, .98, 1.62), (.52, 1.18, 1.46), (.66, 1.40, 1.38)], [(.20, 1.44, 1.68), (.44, 1.42, 1.52), (.63, 1.52, 1.38)], .09, finish_fin(under=MILK), mirror=True)
fl = [m.bone('flukeU', (0, 2.65, 2.10), (0, 3.2, 2.95), m.tail[-1]), m.bone('flukeL', (0, 2.65, 1.96), (0, 3.0, 1.25), m.tail[-1])]
m.fin('fluke', [(0, 3.10, .98), (0, 2.80, 1.42), (0, 2.42, 1.90), (0, 2.38, 2.12), (0, 2.74, 2.64), (0, 3.36, 3.32)], [(0, 3.22, 1.0), (0, 3.02, 1.56), (0, 2.92, 1.94), (0, 2.94, 2.14), (0, 3.14, 2.66), (0, 3.50, 3.31)],
      .26, finish_fin(both_ends=True, rays=1, pattern=edge), fl, both_ends=True, spread=.5, chord=13)
m.style['soft'] = [('flukeU', 4.0, 8), ('flukeL', 3.8, 6)]
m.style['hold'] = {'head': (-7, 0, 0), 'neck': (-5, 0, 0)}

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


flap = lambda k: {'wing1.L': dict(rot=[(f, (0, -v * k, v * k * .4)) for f, v in ((0, 0), (27, 4), (81, -4), (108, 0))]), 'wing1.R': dict(rot=[(f, (0, v * k, -v * k * .4)) for f, v in ((0, 0), (27, 4), (81, -4), (108, 0))])}
m.swim('idle', 108, flap(1), cycles=1, loop=True, bob=.05)
H = 36
m.swim('attack', 84, {'wing1.L': dict(rot=[(0, Z), (15, (0, 26, 10)), (28, (0, -30, -8)), (H, (0, 34, 16)), (52, (0, 10, 6)), (84, Z)]), 'wing1.R': dict(rot=[(0, Z), (15, (0, -26, -10)), (28, (0, 30, 8)), (H, (0, -34, -16)), (52, (0, -10, -6)), (84, Z)]),
    'wing2.L': dict(rot=[(0, Z), (17, (0, 14, 0)), (30, (0, -18, 0)), (H + 2, (0, 18, 0)), (56, Z), (84, Z)]), 'wing2.R': dict(rot=[(0, Z), (17, (0, -14, 0)), (30, (0, 18, 0)), (H + 2, (0, -18, 0)), (56, Z), (84, Z)]),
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
m.swim('defend', 66, {'wing1.L': dict(rot=[(0, Z), (13, (0, 16, -30)), (50, (0, 16, -30)), (66, Z)]), 'wing1.R': dict(rot=[(0, Z), (13, (0, -16, 30)), (50, (0, -16, 30)), (66, Z)]),
    'body': dict(loc=[(0, Z), (13, (.1, .5, .1)), (28, (.1, .55, .1)), (32, (.1, .85, .12)), (40, (.1, .55, .1)), (50, (.1, .45, .1)), (66, Z)], rot=[(0, Z), (13, (-9, 12, 26)), (50, (-9, 12, 26)), (66, Z)]),
    'head': dict(rot=[(0, Z), (13, (3, 0, -14)), (50, (3, 0, -14)), (66, Z)]), 'neck': dict(rot=[(0, Z), (13, (0, 0, -9)), (50, (0, 0, -9)), (66, Z)]),
    'jaw': dict(rot=[(0, Z), (13, (-15, 0, 0)), (28, (-15, 0, 0)), (32, (6, 0, 0)), (42, (-12, 0, 0)), (66, Z)]),
    **{b: dict(rot=[(0, Z), (13, (0, 0, 9)), (50, (0, 0, 9)), (66, Z)]) for b in m.tail[:5]},
    'pec1.L': dict(rot=[(0, Z), (13, (0, 24, -24)), (50, (0, 24, -24)), (66, Z)]),
    'fx_guard': dict(scale=[(0, 0), (7, 0), (14, 1), (30, 1), (33, 1.08), (39, 1), (50, 1), (56, 0), (66, 0)]),
}, cycles=1, gain=[(0, 1), (13, .4), (50, .4), (66, 1)], guard=(13, 50))
rise(m, 76, z=4.4, back=1.0, splash=1.1)
if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=36, pitch=8, fill=1.0)
