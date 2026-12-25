"""Megalorn, Tooth of the First Ocean: the megalodon, a real shark and nothing else. A skull as broad as a door, jaws that open like a gate, the neck of a bull, a long body that thins to a hard
keel and a great crescent of a tail; an old cut in the fin, the white marks of other teeth across the snout. It leans into a tight turn, already on its way back."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#1d4f9c', '#0c2450', '#62a0dc')


def flesh(P, v, y):
    """The muscles under the skin: brow, cheek, the hump behind the skull, the hard keel before the tail."""
    s_ = np.sign(P[..., 0])
    g = lambda y0, w, v0, h: np.exp(-((y - y0) / w) ** 2 - ((v - v0) / h) ** 2)
    a = g(-2.10, .24, .56, .20)
    keel = np.exp(-((v - .02) / .16) ** 2) * smoothstep(y, 1.5, 2.1) * smoothstep(-y, -2.95, -2.5)
    return P + np.stack([s_ * (.070 * a + .095 * g(-1.50, .30, -.18, .34) - .040 * g(-2.02, .16, .20, .16) + .035 * g(-.62, .34, .30, .30) + .070 * keel), 0 * y,
                         .055 * a + .085 * g(-1.05, .40, 1.0, .40) - .03 * g(-1.66, .22, 1.0, .35)], -1)


hull = Hull([(-2.85, 2.00, .50, .33, .20, 2.5), (-2.35, 1.95, .80, .52, .40, 2.5), (-1.75, 1.88, .95, .68, .62, 2.3), (-1.05, 1.86, .96, .80, .78, 2.15), (-.35, 1.86, .88, .80, .78, 2.05),
             (.5, 1.90, .68, .66, .60, 2), (1.3, 1.95, .44, .46, .38, 2), (2.0, 2.0, .25, .25, .21, 2), (2.55, 2.03, .16, .13, .12, 2), (3.0, 2.05, .12, .08, .08, 2)], nose=.50, warp=flesh)
m = Shark('megalorn', 'Megalorn, Tooth of the First Ocean', hull, [-1.12, -.55, .05, .70, 1.32, 1.90, 2.45, 3.0], jaw=dict(y0=-2.52, y1=-1.46, w=.82, p=2.4, fade=.6),
          type='Megalodon', level=8, atk=3000, defense=2300, accent='#ff6a3a', range='melee', reach=4.6,
          lore='The first maps left a white space in the middle of the sea. It was not that nobody had been there. Nobody had come back to draw it.')
m.style = dict(yaw=4, tail=8, curve=29, droop=-1.5, lag=.55, gape=36, lift=.30, rear=17, bank=-13, fins=dict(pec1=.9, pec2=1.2))


def scars(t, back):
    """Four broad bars that hang from the ridge and fade out on the flank, and the marks of old fights: three teeth across the snout, one long furrow on the shoulder."""
    y, v = t.y, t.x
    for i in range(5):
        c = -.30 + i * .60
        k = np.clip((v - .04 - .06 * (i % 2)) / .9, 0, 1)
        d = np.abs(y - c + .22 * (1 - v)) - (.150 - .016 * i) * k ** .7 + t.noise(.30, 60 + i, 1, on='w') * .03
        t.shade(.55, t.soft(-d, .020) * (k > 0) * back * smoothstep(k, 0, .35), '#0a1a3c')
    up = smoothstep(t.n[:, 2], .1, .3) * back
    for x0, y0, x1, y1, w in ((-.40, -2.50, .06, -2.06, .024), (-.24, -2.60, .20, -2.20, .018), (.36, -2.26, .62, -1.86, .022), (-.62, -.70, -.34, .05, .026)):
        e, l = A(x1 - x0, y1 - y0), math.hypot(x1 - x0, y1 - y0)
        u = np.clip(((t.wx - x0) * e[0] + (y - y0) * e[1]) / l ** 2, 0, 1)
        d = np.hypot(t.wx - x0 - u * e[0] + .02 * np.sin(u * 5), y - y0 - u * e[1])
        t.shade(.45, np.exp(-(d / (w * 1.7)) ** 2) * up, '#081430')
        q = t.soft(w * np.sin(math.pi * np.clip(u, .02, .98)) ** .6 - d) * up
        t.paint('#b9d2e6', q).raise_(-.012, q)


skin = coat(line=lambda y: -.10 + .08 * np.sin(y * 3.1 + 1.4) + .10 * smoothstep(y, .4, 2.2) - .10 * smoothstep(-y, 1.6, 2.2), wobble=.16, every=.36, pattern=scars, water=0,
            gill=dict(y=-1.10, step=.130, low=-.58, high=.42, width=.044), mark=dict(at=(0, -.92), size=.74), eyes=(*hull.at(-2.02, .30)[0], .082), nose=(-2.56, -.30, .10))
m.body(skin, fine=.055, coarse=.11, cols=80, up=.28, down=.16, inset=.05, throat=.45, chin=.30)
m.gums(.040, colour='#a8384c')
m.teeth((17, 16), (.33, .27), wide=.66, thick=.38, hook=.42, lean=.32, sizes=(1., .74, .90, .66))
m.eye(-2.02, .30, .080, brow=28, sink=.74)

pec = m.finbones('pec', [(.66, -.55, 1.6), (1.40, -.05, 1.36), (2.05, .50, 1.18)], 'chest')
m.fin('pec', [(.58, -.92, 1.60), (1.22, -.66, 1.42), (1.90, -.12, 1.22), (2.40, .58, 1.06), (2.56, 1.00, 1.00)], [(.58, .10, 1.60), (1.05, .12, 1.45), (1.66, .44, 1.26), (2.24, .84, 1.08), (2.52, 1.06, 1.00)], .20,
      finish_fin(under=MILK, tip=CORAL, tip_at=.90, rays=1), pec, mirror=True, chord=13)
d = m.finbones('dors', [(0, -.1, 2.6), (0, .34, 3.20), (0, .74, 3.72)], 'chest', '')
m.fin('dors', [(0, -.60, 2.60), (0, -.28, 2.90), (0, -.04, 3.14), (0, .18, 3.37), (0, .42, 3.58), (0, .74, 3.80)],
      [(0, .62, 2.50), (0, .46, 2.72), (0, .40, 2.94), (0, .20, 3.10), (0, .56, 3.30), (0, .79, 3.78)], .22, finish_fin(tip=CORAL, tip_at=.86, rays=1), d, chord=13)      # one old bite is missing from it
m.fin('dors2', [(0, 1.72, 2.26), (0, 1.90, 2.44), (0, 2.08, 2.55)], [(0, 2.06, 2.20), (0, 2.02, 2.36), (0, 2.13, 2.54)], .07, finish_fin())
m.fin('pelv', [(.22, .98, 1.56), (.50, 1.18, 1.40), (.66, 1.42, 1.32)], [(.18, 1.46, 1.62), (.42, 1.42, 1.46), (.63, 1.52, 1.32)], .09, finish_fin(under=MILK), mirror=True)
fl = [m.bone('flukeU', (0, 3.0, 2.12), (0, 3.62, 3.10), m.tail[-1]), m.bone('flukeL', (0, 3.0, 1.98), (0, 3.44, 1.16), m.tail[-1])]
m.fin('fluke', [(0, 3.60, .84), (0, 3.18, 1.34), (0, 2.80, 1.88), (0, 2.74, 2.16), (0, 3.12, 2.78), (0, 3.84, 3.58)], [(0, 3.70, .86), (0, 3.42, 1.50), (0, 3.28, 1.94), (0, 3.29, 2.18), (0, 3.54, 2.78), (0, 3.96, 3.57)],
      .26, finish_fin(both_ends=True, tip=CORAL, tip_at=.90, rays=1), fl, both_ends=True, spread=.5, chord=13)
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


m.swim('idle', 108, cycles=1, loop=True, bob=.05)
H = 36
m.swim('attack', 84, {
    'body': dict(loc=[(0, Z), (15, (0, .9, .1)), (28, (0, -.9, 1.35)), (H, (0, -2.1, -.02)), (H + 4, (0, -2.2, -.22)), (50, (0, -1.9, .0)), (68, (0, -.5, .12)), (84, Z)],
                 rot=[(0, Z), (15, (13, 0, 0)), (28, (-38, 0, 0)), (H, (14, 0, 0)), (H + 4, (16, 0, 0)), (50, (6, 0, 6)), (66, (-2, 0, -3)), (84, Z)]),
    'neck': dict(rot=[(0, Z), (15, (9, 0, 0)), (28, (-12, 0, 0)), (H, (4, 0, 0)), (H + 6, (0, 0, 9)), (H + 11, (0, 0, -9)), (H + 16, (0, 0, 5)), (60, Z), (84, Z)]),
    'head': dict(rot=[(0, Z), (15, (9, 0, 0)), (28, (-26, 0, 0)), (H - 3, (-24, 0, 0)), (H, (4, 0, 0)), (H + 6, (4, 0, 14)), (H + 11, (4, 0, -14)), (H + 16, (2, 0, 8)), (60, Z), (84, Z)]),
    'jaw': dict(rot=[(0, Z), (13, (-28, 0, 0)), (28, (18, 0, 0)), (H - 3, (20, 0, 0)), (H, (-20, 0, 0)), (54, (-21, 0, 0)), (66, (4, 0, 0)), (84, Z)], loc=[(0, Z), (18, Z), (29, (0, -.12, 0)), (H, (0, -.12, .02)), (56, Z), (84, Z)]),
    'gum': dict(loc=[(0, Z), (18, Z), (29, (0, -.14, -.09)), (H, (0, -.10, -.05)), (56, Z), (84, Z)]),
    **{b: dict(rot=[(0, Z), (15, (5, 0, 5)), (28, (9, 0, -4)), (H, (-9, 0, 0)), (H + 8, (-3, 0, 0)), (62, (2, 0, 0)), (84, Z)]) for b in m.tail},
    'pec1.L': dict(rot=[(0, Z), (15, (0, -14, 0)), (28, (0, -28, 0)), (H, (0, 24, 12)), (52, (0, 8, 0)), (84, Z)]), 'pec1.R': dict(rot=[(0, Z), (15, (0, 14, 0)), (28, (0, 28, 0)), (H, (0, -24, -12)), (52, (0, -8, 0)), (84, Z)]),
    'fx_bite': dict(scale=[(0, 0), (H - 5, 0), (H, 1), (H + 6, 1.1), (H + 10, 0), (84, 0)], loc=[(0, (0, 0, .5)), (H - 5, (0, 0, .5)), (H, Z), (84, Z)]),
    'fx_bite2': dict(scale=[(0, 0), (H - 5, 0), (H, 1), (H + 6, 1.1), (H + 10, 0), (84, 0)], loc=[(0, (0, 0, -.4)), (H - 5, (0, 0, -.4)), (H, Z), (84, Z)]),
    'fx_wave': dict(scale=[(0, 0), (H - 1, 0), (H + 8, 1), (H + 18, 1.45), (H + 24, 0), (84, 0)], rot=[(0, Z), (84, (0, 0, 60))]),
    'fx_wave2': dict(scale=[(0, 0), (H + 3, 0), (H + 12, 1), (H + 22, 1.5), (H + 27, 0), (84, 0)], rot=[(0, Z), (84, (0, 0, -60))]),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 5, 1), (H + 13, 1.3), (H + 18, 0), (84, 0)], loc=[(0, Z), (H, Z), (H + 6, (0, 0, .4)), (H + 18, (0, 0, -.4)), (84, (0, 0, -.4))]),
}, cycles=2, gain=[(0, 1), (15, .5), (H, .3), (56, 1), (84, 1)], extra=(H - 3, H, H + 1), hit=H)
m.swim('defend', 66, {
    'body': dict(loc=[(0, Z), (13, (.1, .5, .1)), (28, (.1, .55, .1)), (32, (.1, .85, .12)), (40, (.1, .55, .1)), (50, (.1, .45, .1)), (66, Z)], rot=[(0, Z), (13, (-9, 12, 26)), (50, (-9, 12, 26)), (66, Z)]),
    'head': dict(rot=[(0, Z), (13, (3, 0, -14)), (50, (3, 0, -14)), (66, Z)]), 'neck': dict(rot=[(0, Z), (13, (0, 0, -9)), (50, (0, 0, -9)), (66, Z)]),
    'jaw': dict(rot=[(0, Z), (13, (-15, 0, 0)), (28, (-15, 0, 0)), (32, (6, 0, 0)), (42, (-12, 0, 0)), (66, Z)]),
    **{b: dict(rot=[(0, Z), (13, (0, 0, 9)), (50, (0, 0, 9)), (66, Z)]) for b in m.tail[:5]},
    'pec1.L': dict(rot=[(0, Z), (13, (0, 24, -24)), (50, (0, 24, -24)), (66, Z)]),
    'fx_guard': dict(scale=[(0, 0), (7, 0), (14, 1), (30, 1), (33, 1.08), (39, 1), (50, 1), (56, 0), (66, 0)]),
}, cycles=1, gain=[(0, 1), (13, .4), (50, .4), (66, 1)], guard=(13, 50))
rise(m, 76, z=4.4, back=1.0, splash=1.1)
if __name__ == '__main__':
    m.done(clip='attack', frame=31, yaw=58, pitch=16)
