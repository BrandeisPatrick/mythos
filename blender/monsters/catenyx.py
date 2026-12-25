"""Catenyx, the Hopf Link: two rings, each through the other. The front one carries the head, the hind one the tail; nothing joins them, and nothing parts them."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from topology import *

m = Topo('catenyx', 'Catenyx, Linked Pair', attribute='DARK', level=4, atk=1700, defense=1400, range='melee', reach=3.0,
         lore='Two rings that have never touched and never been apart. One of them bites; the other one makes sure of it.')

K, R, r, LEAN = .70, .78, .150, 46
c, s_ = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
EX, EU, EN = np.array((1., 0, 0)), np.array((0, s_, c)), np.array((0, -c, s_))      # across, up in the plane, out of the plane
A = np.array((-.42, -.02, 1.30))
D = unit(.93 * EX - .36 * EU)                                   # the way from the heart of the first ring to the heart of the second
B = A + D * R                                                   # a Hopf link: each circle runs through the heart of the other
one = lambda q: A + R * (np.multiply.outer(np.cos(q), EX) + np.multiply.outer(np.sin(q), EU))
two = lambda q: B + R * (np.multiply.outer(np.cos(q), D) + np.multiply.outer(np.sin(q), EN))
tan = lambda k, q: unit(k(q + .01) - k(q - .01))

q0 = 2.15                                                       # where the neck joins the first ring
H, HD = A + np.array((.04, -.74, 1.26)), unit((.02, 1, -.30))
ahead = np.stack([H - HD * q + np.array((0, 0, -.32)) * q for q in np.linspace(2.4, 0, 50)])
w1 = Way(ahead, np.vstack([hermite(H, HD * 1.5, one(q0), tan(one, q0) * 1.9), one(np.linspace(q0, q0 + TAU, 500))[1:]]), smooth=60, bends=[one(q0)])
L1 = w1.L
r1 = lambda s: r * (.86 + .14 * smoothstep(s, .1, .6)) * (1 - .35 * smoothstep(s, L1 - .35, L1))
t0 = -.62                                                       # where the tail leaves the second
tip = B + D * 1.05 + EN * -.75 + np.array((.25, .75, .55))
w2 = Way(None, np.vstack([two(np.linspace(t0 - TAU, t0, 500)), hermite(two(t0), tan(two, t0) * 1.8, tip, unit((.2, .4, 1)) * 1.0)[1:]]),
         tip + np.multiply.outer(np.linspace(0, .4, 9), unit((.2, .4, 1))), up=EU, smooth=20, bends=[two(t0)], reach=.30)
L2 = w2.L
r2 = lambda s: r * (.55 + .45 * smoothstep(s, 0, .40)) * (1 - .84 * smoothstep(s, TAU * R + .05, L2))

m.bone('body', A, A + (0, 0, .3), 'root')
m.bone('link', B, B + (0, 0, .3), 'body')
m.spine(w1, 24, 0, L1)
m.spine(w2, 24, 0, L2 - .02, name='b', parent='link')
m.along(sweep(w1, r1, -.05, L1, 165, 22, tail=.06).brush(skin(r1, L1, turns=1.5, phase=PI, half=.75, every=0.25, around=6)))
base = skin(r2, L2, turns=1, phase=0, half=2.65, every=0.25, around=6)     # the second ring has the colours of the first the other way round
m.along(sweep(w2, r2, 0, L2, 170, 22, nose=.06, tail=.04).brush(base), 'b')
P, F = w1.at(0.)
F0 = np.array(F)
m.put_head(P, F, 'body', K, wears='swept', keen=True)
lames(m, w1, r1, .12, 3, .27, size=.8)
seam(m, w1, r1, L1, 1.5, PI, .75, .75)
seam(m, w2, r2, L2, 1, 0, 2.65, .3, name='b')
pair_fins(m, w1, .40, .66, r, name='fin')
blade(m, w2, L2 - .08, .78, 'b')

m.stance({'jaw': (0, 0, 0)})
A1, A2 = m.spines['s'][1], m.spines['b'][1]
FREE = smoothstep(A2, TAU * R - .1, L2)


def pose(x, glide=0., glide2=0., sway=1.):
    k = m.lay_spine('s', A1 - glide + .03 * np.sin(TAU * (x - A1 / 1.6)), scale=1 + .05 * np.sin(TAU * (x - A1 / 1.3)))
    p, f = w1.at(-glide + .03 * math.sin(TAU * x))
    k |= m.rigid_key('head', p, f, F0)
    off = np.multiply.outer(.14 * sway * np.sin(TAU * (x - A2 / 2.2)) * FREE, EX)
    return k | m.lay_spine('b', np.clip(A2 - glide2, 0, None), off, scale=1 + .05 * np.sin(TAU * (x - A2 / 1.3)))


def spin(axis, deg):
    return tuple(math.degrees(a) for a in Matrix(about(axis, deg).tolist()).to_euler('XYZ'))


NB = unit(np.cross(D, EN))


def idle(f, L=96):
    x = f / L
    k = pose(x, .09 * math.sin(TAU * x))
    k['link'] = dict(rot=spin(NB, 13 * math.sin(TAU * x + .9)), loc=tuple(EN * .03 * math.sin(TAU * x)))
    k['body'] = dict(loc=(0, 0, .055 * math.sin(TAU * x - .7)))
    k['jaw'] = (.8 - .8 * math.cos(TAU * x), 0, 0)
    return k | both('fin', 0, 11 * math.sin(TAU * x - .5), 0) | both('ear', 0, 0, 5 * math.sin(TAU * x)) | {'blade': (0, 0, 14 * math.sin(TAU * x - 1.4))}


def attack(f, L=66):
    x = f / L
    k = pose(x, float(kf(f, (0, 0), (15, -.28), (26, .85), (34, .9), (60, 0))))
    k['link'] = dict(rot=spin(NB, float(kf(f, (0, 0), (15, -45), (33, 375), (44, 360), (66, 360)))))      # the second ring races round, its tail like a whip
    k['body'] = dict(loc=(0, float(kf(f, (0, 0), (15, .4), (26, -1.35), (36, -1.3), (62, 0))), 0), rot=(float(kf(f, (0, 0), (15, -10), (27, 9), (38, 5), (62, 0))), 0, float(kf(f, (0, 0), (15, -16), (28, 14), (40, 6), (62, 0)))))
    k['jaw'] = (float(kf(f, (0, 0), (15, 6), (22, 42), (26, 36), (28, -4), (38, -4), (54, 0))), 0, 0)
    return k | both('fin', 0, 0, float(kf(f, (0, 0), (15, -14), (27, 36), (40, 20), (60, 0)))) | both('ear', 0, 0, float(kf(f, (0, 0), (18, 20), (36, 20), (60, 0))))


def defend(f, L=60):
    x, g_ = f / L, float(kf(f, (0, 0), (12, 1), (42, 1), (58, 0)))
    k = pose(x, -.22 * g_)
    k['link'] = dict(rot=spin(NB, 90 * g_), loc=tuple(EN * .10 * g_))
    k['body'] = dict(rot=(-14 * g_, 0, 16 * g_), loc=(0, .22 * g_, .05 * g_))
    twist(k, 'head', (12 * g_, 0, 0))
    return k | both('fin', 0, -20 * g_, -34 * g_) | both('ear', 0, 0, 20 * g_) | {'jaw': (-6 * g_, 0, 0)}


def summon(f, L=68):
    g_ = float(kf(f, (0, 1), (52, 0), ease=lambda q: 1 - (1 - q) ** 2.4))
    k = pose(0, -.2 * g_)
    k['link'] = dict(rot=spin(NB, -400 * g_))
    k['body'] = dict(rot=(0, 0, 300 * g_), loc=(0, 1.0 * g_, 1.5 * g_ * (1 - g_)), scale=1 - .9 * g_ ** 1.5)
    return k


for i in range(2):
    m.light(f'fx_ring{i}', hoop(.5, .028 - .006 * i) + veil(.5, .7), (-.25, -3.3 - .3 * i, 1.75))
m.light('fx_guard', hoop(.8, .028).move(-.40, 0, 0) + hoop(.8, .028).move(.40, 0, .0) + veil(.8, .75).move(-.40, 0, 0) + veil(.8, .75).move(.40, 0, 0), (0, -.95, 1.35))

m.bake('idle', idle, 96, 4, loop=True)
m.bake('attack', attack, 66, 2, hit=27, fx=[dict(bone=f'fx_ring{i}', start=25 + 3 * i, peak=32 + 4 * i, end=45 + 4 * i, hold=37 + 4 * i, scale=1.2 - .3 * i) for i in range(2)])
m.bake('defend', defend, 60, 3, guard=(12, 42), fx=[dict(bone='fx_guard', start=6, peak=14, end=52, hold=40)])
m.bake('summon', summon, 68, 2)

if __name__ == '__main__':
    m.finish(ao=.30, card=dict(clip='attack', frame=60, yaw=16, pitch=14, zoom=1.35, fov=38))
