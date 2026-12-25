"""Galerin, the swift form of the hero: blades of wind on forearms and heels, a crest swept back."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero_armour import *

m = Hero('galerin', 'Galerin, Swift Form', 'swift', H=2.15, level=5, atk=2300, defense=1500, reach=3.4,
         lore='The guards at the north gate swear that nobody passed. Then the banners turned, all at once, towards the south.')
ANG[0], LOD[0] = True, .70
U = m.U
m.c2 = ('#466a10', '#a9d62a', '#efffaa')
DEEP = ('#0f1712', '#26382a', '#6c9a62')
WG = (WHITE_D, WHITE, WHITE_L)
m.shoe, m.trim_, m.hollow_ = DEEP, WHITE, '#0c4a38'
m.body(hands=(150, 150), thigh=False, out=.33, clasp=1.12, scarf=1.25, stretch=True)
TIP = ('#c9d8b0', '#f4ffe0', '#ffffff')

# ---- light armour: dark at the body, lime where the wind meets it
m.cuirass(DEEP, belly=2, keel=.08, wide=.4)
m.belt_(DEEP, tassets=((1.25, 1.15, .34),), front=.8, spread=.55)
m.helm_(brow=.14)
H0 = m.HC / U
P = (np.array([(0, -.56, .20), (0, -.34, .60), (0, .40, .86), (0, 1.35, .80), (0, 2.35, 1.10)]) + H0) * U
m.shell_('ar_crest', 'head', blade(P, (0, -.6, 1), [(0, .03 * U), (.20, .24 * U), (.55, .20 * U), (1, .01 * U)], th=.06 * U, cup=.7, ridge=.14 * U, nu=8, nv=13, art=m.plate(tip=TIP)), away=(0, 0, 1))
m.gem_('ar_crest', m.hd(0, .50, .225), (0, -1, .5), size=.09)
for q, n in ((1, '.L'), (-1, '.R')):
    m.leg_(q, c_top=DEEP, c_knee=WG, knee=.85)
    m.pauldron_(q, L=1.50, w=.44, up=.30, back=1.60, c_low=DEEP)
    m.vambrace_(q, DEEP, elbow=0)
    wr, el = (m.P[k] * [q, 1, 1] / U for k in ('wrist', 'elbow'))
    d = unit(el - wr); o = unit(A(q * .75, .30, .55) - d * (A(q * .75, .30, .55) @ d))
    P = np.array([wr + o * .16 - d * .35, wr + d * .55 + o * .34, el + o * .55 + d * .20, el + o * .85 + d * 1.55, el + o * 1.65 + d * 3.10])
    side = unit(np.cross(d, o))
    g = blade(P * U, side * q, [(0, .03 * U), (.20, .40 * U), (.55, .62 * U), (.60, .46 * U), (1, .01 * U)], [(0, .05 * U), (.3, .10 * U), (.7, .06 * U), (1, .01 * U)], th=.05 * U, cup=.1, ridge=.06 * U, nu=8, nv=18, art=m.plate(tip=TIP))
    g.nrm = o
    m.shell_('ar_fore' + n, 'fore' + n, g, frm=A(q * 1.7, 1.0, .5) * m.H, away=side * q)

    kn, an = (m.P[k] * [q, 1, 1] / U for k in ('knee', 'ankle'))
    P = np.array([an + A(q * .10, .10, .05), an + A(q * .30, .50, .40), an + A(q * .72, 1.12, .95), an + A(q * 1.35, 2.05, 1.62)])
    g = blade(P * U, (q * -.35, -.35, 1), [(0, .06 * U), (.3, .33 * U), (.6, .30 * U), (1, .01 * U)], [(0, .05 * U), (.3, .24 * U), (.6, .16 * U), (1, .01 * U)], th=.045 * U, ridge=.05 * U, nu=8, nv=16, art=m.plate(tip=TIP))
    m.shell_('ar_shin' + n, 'shin' + n, g, frm=A(q * 1.5, 1.2, .1) * m.H, away=(q, 0, 0))


yb = lambda z: m._chest(np.array([pi]), np.array([z]), 0.)[0] / U
P = np.array([yb(134) + [0, .20, .10], yb(124) + [0, .30, 0], yb(112) + [0, .34, 0], yb(100) + [0, .72, -.10], yb(94) + [0, 1.55, -.42]])


def fin_art(t, S):
    for a in (.24, .44, .64):
        cut(t, t.band(np.abs(S.x) * .55 - (S.z - a * S.L), 0, .035 * U) * t.soft(S.d - .20 * U), .007, .65)
    e = emblem('swift', S.x / (.34 * U), -(S.z - .36 * S.L) / (.34 * U)) * .34 * U
    t.paint(BLACK, t.soft(e + .06 * U)); t.paint(WHITE_L, t.soft(e))


m.shell_('ar_fin', 'chest', blade(P * U, (0, 1, .25), [(0, .22 * U), (.22, .86 * U), (.45, .72 * U), (.70, .46 * U), (1, .01 * U)], th=.07 * U, cup=.30, ridge=.26 * U, nu=10, nv=20, art=m.plate(tip=TIP, tw=.07, art=fin_art)), frm=A(0, 1.9, .5) * m.H, away=(0, 1, .2))
m.lines_(); m.hit_ring(R=.7, c=('#f2ffd0', '#b4de2e'))

# ---- light: two arcs of wind for the cut, and the wall of wind of his guard
for i, (r, w, a) in enumerate(((3.0, .55, 118), (2.6, .30, 92))):
    m.bone(f'fx_cut{i}', (0, 0, 0), (0, 0, .2))
    m.add(crescent(r * U, -a / 2, a / 2, w * U, ('#fbffe8', '#d8f77a', '#8fc01e'), 48, .85).use('fx'), f'fx_cut{i}', fx=True)
for i in range(3):
    m.bone(f'fx_wind{i}', (0, 0, 0), (0, 0, .2))
    m.add(crescent((1.75 - .12 * i) * U, -105, 105, (.62 - .06 * i) * U, ('#fbffe8', '#d8f77a', '#8fc01e'), 48, .75).use('fx'), f'fx_wind{i}', fx=True)
def low(b=0.):
    """The runner before the start: the whole body one line from the back foot to the brow, both blades swept back."""
    p = m.fight(-1, .80 + .02 * b, 1.85, 24, 36 + b)
    p['hips']['rot'] = (36 + b, 0, 22); p['spine'] = (14, 0, 3); p['chest'] = (8, 0, 4)
    p['neck'] = (-26, 0, -8); p['head'] = (-30, 0, -16)
    m.place(p, 'leg.L', A(1.25, 2.35, m.P['ankle'][2] / U + .28) * U, (.6, -.8, .1), quat((26, 0, 40)))
    m.place(p, 'leg.R', A(-.75, -1.35, m.P['ankle'][2] / U) * U, (-.45, -1, .1), -10)
    c = m._D(p, 'chest') @ Vector(m.P['shoulder'] * [0, 1, 1])
    m.place(p, 'arm.R', c + Vector((-1.35, 1.15, .10 + .04 * b)) * U, (-1, .3, .9)); m.place(p, 'arm.L', c + Vector((1.75, 1.05, .35 + .04 * b)) * U, (1, .3, .9))
    return p


READY = low(); m.stance(READY)
m.play('idle', 72, {0: READY, 36: low(1)}, loop=True, step=3)


def arms(p, r, l):
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    m.place(p, 'arm.R', c + Vector(r) * U, (-1, .5, .2)); m.place(p, 'arm.L', c + Vector(l) * U, (1, .5, .1)); return p


# ---- attack: he sinks, is there, and draws one cut across with the blade of the right arm; the blade of the left follows
K, HIT = {}, 25
COIL = arms(m.fight(-1, .70, 1.25, 58, 24, (0, .35)), (.75, -.95, -.10), (1.10, .55, -.40))
DASH = arms(m.fight(1, .55, 1.35, 30, 34, (0, -2.6)), (.95, -.85, .00), (1.05, .75, .10))
CUT = arms(m.fight(-1, .72, 1.40, -46, 18, (0, -5.4)), (-1.55, -.95, .55), (.85, -1.15, -.20))
SLIDE = arms(m.fight(-1, .80, 1.45, -62, 16, (0, -6.0)), (-1.75, -.10, .70), (.45, -1.45, .05))
BACK = m.fight(-1, .30, 1.0, 20, 8, (0, -2.6))
o = A(0, -6.0, m.P['chest'][2] / U - .75) * U
for i, (f, dz, tilt) in enumerate(((HIT - 2, .30, 40), (HIT + 2, -.35, -36))):
    s_ = -1 if i else 1
    p = tuple(o + A(0, 0, dz) * U)
    # it opens to the front (-y) and sweeps from his left to his right
    show(K, f'fx_cut{i}', (f, .55, p, (0, tilt, 180 + 70 * s_)), (f + 3, 1.0, p, (0, tilt, 180 + 6 * s_)), (f + 7, 1.12, p, (0, tilt, 180 - 26 * s_)), (f + 11, .8, p, (0, tilt, 180 - 40 * s_)))
m.play('attack', 60, {9: COIL, 17: DASH, HIT: CUT, 32: SLIDE, 46: BACK}, K, step=1, hit=HIT)

# ---- defend: he turns low on the spot, and three rings of wind go round him
K, GA, GB = {}, 11, 42


def lee(b=0.):
    return arms(m.fight(-1, .66 + .03 * b, 1.2, 30, 16 + b, (0, .10 * b)), (.30, -1.45, .42), (-.25, -1.65, .10))


for i in range(3):
    p = (0, -.2 * U, (1.3 + 1.75 * i) * U); a0 = 120 * i
    rot = lambda k: (24 * (1 - i) + 6, 0, a0 + 420 * k)
    ks = [(GA - 4 + i, .3, p, rot(0))] + [(int(GA + i + (GB - GA) * j / 12), 1.0 + .10 * i, p, rot((j + 1) / 14)) for j in range(13)] + [(GB + 5 + i, .3, p, rot(1))]
    show(K, f'fx_wind{i}', *ks)
m.play('defend', 56, {GA: lee(), 27: lee(), 30: lee(2), 35: lee(), GB: lee()}, K, step=2, guard=(GA, GB))

ORD = sorted(m.ar, key=lambda n: (m.ar[n]['c'][2] if 'crest' not in n else 99))
m.entrance(order=ORD, stag=1.8, fly=16); m.defeat(L=62, stag=1)
m.make(dict(clip='idle', frame=0, yaw=38, pitch=-5, zoom=1.12, fov=36))
