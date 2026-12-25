"""Galerin, the swift form of the hero: blades of wind on forearms and heels, a crest swept back."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero import *

m = Hero('galerin', 'Galerin, Swift Form', 'swift', H=2.15, level=5, atk=2300, defense=1500, reach=3.4,
         lore='The guards at the north gate swear that nobody passed. Then the banners turned, all at once, towards the south.')
U = m.U
m.body(hands=(150, 150), scarf=1.12, stretch=True)
TIP = ('#c9d8b0', '#f4ffe0', '#ffffff')

# ---- the crest: one long blade from the brow, far out behind the head
H0 = m.HC / U
P = (np.array([(0, -.52, .22), (0, -.40, .52), (0, .04, .70), (0, .72, .62), (0, 1.55, .56)]) + H0) * U


def crest_art(t, S):
    for a in (.35, .62):                                             # two cuts that follow the wind
        cut(t, t.band(np.abs(S.x) - (S.z - a * S.L) * .32, .06 * U, .035 * U) * t.soft(S.d - .10 * U) * (S.v > a - .02), .006, .6)


m.shell_('ar_crest', 'head', blade(P, (0, -.7, 1), [(0, .06 * U), (.20, .38 * U), (.5, .36 * U), (.8, .22 * U), (1, .01 * U)], th=.05 * U, cup=.75, ridge=.10 * U, nu=10, nv=20,
                                   art=lacquer(m, both=True, tip=TIP, tw=.065, art=crest_art)), frm=A(0, 1.7, .7) * m.H, away=(0, 0, 1))
for q in (1, -1):                                                    # two cheek blades that carry the line on
    P = np.array([m.hd(q * 1.02, -.12, .06), m.hd(q * 1.45, .12, .13), m.hd(q * 1.95, .25, .26), m.hd(q * 2.35, .34, .62)])
    m.shell_('ar_crest', 'head', blade(P, (q, 0, .1), [(0, .05 * U), (.35, .15 * U), (.7, .12 * U), (1, .01 * U)], th=.035 * U, ridge=.03 * U, nu=6, nv=12, art=lacquer(m, both=True, tip=TIP, line=False, tw=.05)))

# ---- blades on the outside of the forearms, swept back past the elbow; heel blades
for q, n in ((1, '.L'), (-1, '.R')):
    wr, el = (m.P[k] * [q, 1, 1] / U for k in ('wrist', 'elbow'))
    d = unit(el - wr); o = unit(A(q * .75, .30, .55) - d * (A(q * .75, .30, .55) @ d))
    P = np.array([wr + o * .20 - d * .10, wr + d * .55 + o * .34, el + o * .52 + d * .10, el + o * .78 + d * 1.05, el + o * 1.28 + d * 2.05])
    side = unit(np.cross(d, o))
    g = blade(P * U, side * q, [(0, .08 * U), (.25, .44 * U), (.6, .54 * U), (1, .01 * U)], [(0, .05 * U), (.3, .10 * U), (.7, .06 * U), (1, .01 * U)], th=.05 * U, cup=.1, ridge=.06 * U, nu=8, nv=18, art=lacquer(m, both=True, tip=TIP, tw=.07))
    g.nrm = o
    m.shell_('ar_blade' + n, 'fore' + n, g, frm=A(q * 1.7, 1.0, .5) * m.H, away=side * q)

    def cuff(u, v, n=n):
        au = np.abs(u); t0 = .16 + .30 * au ** 1.2; t1 = .92 - .06 * au
        return m.limb_('fore' + n, u * 1.7 + 2.0, t0 + (t1 - t0) * v, (.075 + .05 * (1 - au)) * U)
    m.shell_('ar_blade' + n, 'fore' + n, slate(outward(cuff, o), 12, 10, .04 * U, lacquer(m, line=False, tw=.06), bevel=.08))

    kn, an = (m.P[k] * [q, 1, 1] / U for k in ('knee', 'ankle'))
    P = np.array([an + A(q * .10, .10, .05), an + A(q * .30, .50, .40), an + A(q * .72, 1.12, .95), an + A(q * 1.35, 2.05, 1.62)])
    g = blade(P * U, (q * -.35, -.35, 1), [(0, .06 * U), (.3, .33 * U), (.6, .30 * U), (1, .01 * U)], [(0, .05 * U), (.3, .24 * U), (.6, .16 * U), (1, .01 * U)], th=.045 * U, ridge=.05 * U, nu=8, nv=16, art=lacquer(m, both=True, tip=TIP, tw=.065))
    m.shell_('ar_heel' + n, 'shin' + n, g, frm=A(q * 1.5, 1.2, .1) * m.H, away=(q, 0, 0))

    def shin(u, v, n=n):
        au = np.abs(u); t0 = -.18 + .34 * au ** 1.1; t1 = 1.0 - .30 * au
        return m.limb_('shin' + n, u * 3.05, t0 + (t1 - t0) * v, (.135 + .07 * np.exp(-((v - .04) / .12) ** 2)) * U)
    m.shell_('ar_heel' + n, 'shin' + n, slate(outward(shin, FRONT), 14, 14, .04 * U, lacquer(m, tw=.065), bevel=.07))

    # shoulders: one small shell, laid back like a wing case of wind
    c = m.P['shoulder'] * [q, 1, 1] / U
    P = c + np.array([(-.10 * q, -.46, .16), (q * .34, -.16, .44), (q * .78, .30, .46), (q * 1.30, .95, .52)])
    m.shell_('ar_sho' + n, 'upper' + n, blade(P * U, (q * .75, 0, 1), [(0, .10 * U), (.35, .56 * U), (.65, .44 * U), (1, .01 * U)], th=.06 * U, cup=.5, ridge=.05 * U, nu=8, nv=14, art=lacquer(m, both=True, tip=TIP, tw=.07)), frm=A(q * 1.6, .9, .8) * m.H, away=(q * .6, 0, 1))
# ---- the fin: one great lime shell from the nape to the waist, its keel standing up, its tip beyond the body
yb = lambda z: m._chest(np.array([pi]), np.array([z]), 0.)[0] / U
P = np.array([yb(134) + [0, .20, .10], yb(124) + [0, .30, 0], yb(112) + [0, .34, 0], yb(100) + [0, .72, -.10], yb(94) + [0, 1.55, -.42]])


def fin_art(t, S):
    for a in (.24, .44, .64):
        cut(t, t.band(np.abs(S.x) * .55 - (S.z - a * S.L), 0, .035 * U) * t.soft(S.d - .20 * U), .007, .65)
    e = emblem('swift', S.x / (.34 * U), -(S.z - .36 * S.L) / (.34 * U)) * .34 * U
    t.paint(BLACK, t.soft(e + .06 * U)); t.paint(WHITE_L, t.soft(e))


m.shell_('ar_fin', 'chest', blade(P * U, (0, 1, .25), [(0, .22 * U), (.22, .86 * U), (.45, .72 * U), (.70, .46 * U), (1, .01 * U)], th=.07 * U, cup=.30, ridge=.26 * U, nu=10, nv=20, art=lacquer(m, both=True, tip=TIP, tw=.09, art=fin_art)), frm=A(0, 1.9, .5) * m.H, away=(0, 1, .2))
m.lines_(); m.hit_ring(R=.7, c=('#f2ffd0', '#b4de2e'))

# ---- light: two arcs of wind for the cut, and the wall of wind of his guard
for i, (r, w, a) in enumerate(((3.0, .55, 118), (2.6, .30, 92))):
    m.bone(f'fx_cut{i}', (0, 0, 0), (0, 0, .2))
    m.add(crescent(r * U, -a / 2, a / 2, w * U, ('#fbffe8', '#d8f77a', '#8fc01e'), 48, .85).use('fx'), f'fx_cut{i}', fx=True)
for i in range(3):
    m.bone(f'fx_wind{i}', (0, 0, 0), (0, 0, .2))
    m.add(crescent((1.75 - .12 * i) * U, -105, 105, (.62 - .06 * i) * U, ('#fbffe8', '#d8f77a', '#8fc01e'), 48, .75).use('fx'), f'fx_wind{i}', fx=True)
HANDS = ((1.25, .15, -.55), (-.62, -1.35, .12))


def low(b=0.):
    p = m.guardpose(b, .72, 1.45, 34, 13, hands=HANDS)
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

m.entrance(order=['ar_heel.L', 'ar_heel.R', 'ar_blade.L', 'ar_blade.R', 'ar_sho.L', 'ar_sho.R', 'ar_fin', 'ar_crest'], stag=3)
m.defeat()
m.make(dict(clip='idle', frame=0, yaw=34, pitch=5, zoom=.98))
