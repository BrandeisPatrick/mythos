"""Cinderin, the ember form of the hero: a great bow of two flames; he fights from afar."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero_armour import *

m = Hero('cinderin', 'Cinderin, Ember Form', 'ember', H=2.3, build=dict(mix=1.0, wide=1.08, legs=1.13, jaw=.35, heads=8.2, arm=1.05), level=5, atk=2200, defense=1700, range='ranged',
         lore='He never carries arrows. He draws the string, thinks of every hearth that ever went cold, and lets one of them burn again.')
ANG[0], LOD[0] = True, .70
U = m.U
m.c2 = ('#7a1608', '#ef5a14', '#ffc25c')
DEEP = ('#1c0a12', '#4a1520', '#a8483a')
SUN = ('#e0701a', '#ffb93c', '#fff0b0')
m.shoe, m.trim_, m.hollow_ = DEEP, '#ffd772', '#7a0c10'
m.body(hands=(105, 150), scarf=.90, thigh=False, out=.33, clasp=1.15)
SH = m.P['shoulder'] / U
TIP = ('#e08a1c', '#ffd25e', '#fff0b8')

# ---- the bow: two flames that grow from one grip. Frame of the hand: -Y to the rival, +Z up
def tongue(*o):
    return [(a, b * U) for a, b in o]


LIMB = np.array([(0, -.02, .16), (0, -.42, .85), (0, -.55, 1.55), (0, -.22, 2.35), (0, .55, 3.05), (0, .92, 3.62)])
for s_ in (1, -1):
    P = LIMB * [1, 1, s_] * U
    out = tongue((0, .10), (.16, .26), (.34, .40), (.40, .20), (.55, .32), (.66, .36), (.72, .15), (.88, .15), (1, .01))    # flames lick to the front in two tongues
    inn = tongue((0, .09), (.3, .15), (.6, .15), (.85, .09), (1, .01))
    g = blade(P, (1, 0, 0), out if s_ < 0 else inn, inn if s_ < 0 else out, th=.06 * U, ridge=.07 * U, nu=8, nv=30, art=m.plate(tip=SUN, tw=.05))
    m.hand_('ar_bow', g, frm=A(-1.6, -.8, 1.3) * m.H, away=m.frame(-1)[1][0])
gp = pod([(-.30 * U, .10 * U, .13 * U), (-.18 * U, .075 * U, .085 * U), (.18 * U, .075 * U, .085 * U), (.30 * U, .10 * U, .13 * U)], 16, 2.2, 1, .02 * U)
m.hand_('ar_bow', gp, lambda t: t.paint(tone3(t, (BLACK_D, BLACK, BLACK_L))).paint(MAG, t.soft((np.abs(t.z) - .22 * U))))
tips = [m.hold_at(np.array([0, .86, 3.45 * s_]) * U) for s_ in (1, -1)]
# the string: two threads of light from the tips to the drawing hand
for i in range(2):
    b = f'fx_str{i}'
    m.bone(b, (0, 0, 0), (0, 0, 1.))
    g = tube([(0, 0, 0), (0, 0, .5), (0, 0, 1.)], .022 * U, 6, 1, sharp=180).paint('#ffd9a0', alpha=.95).use('fx'); m.add(g, b, fx=True)

# ---- the armour: burnt dark plates, their rims still glowing
m.cuirass(c_low=DEEP); m.collar_(DEEP, h=.62, flare=.42)
m.belt_(DEEP, tassets=((.50, 1.15, .40), (1.35, 1.35, .48)), front=1.0)
m.helm_(brow=.17)
H0 = m.HC / U
for x, L in ((0, 1.), (1, .72), (-1, .72)):                          # three flames that lie back over the crown
    P = H0 + np.array([(x * .16, -.52 + .10 * abs(x), .26), (x * .30, -.28, .70), (x * .42, .25 * L, .78 + .28 * L), (x * .46, .90 * L, .74 + .50 * L), (x * .40, 1.40 * L, .74 + .95 * L)])
    m.shell_('ar_crest', 'head', blade(P * U, (x * .6, -.5, 1), [(0, .04 * U), (.28, .19 * U), (.50, .20 * U), (.55, .10 * U), (.75, .13 * U), (1, .01 * U)], th=.05 * U, ridge=.06 * U, nu=6, nv=14, art=m.plate(tip=SUN, tw=.04)))
m.gem_('ar_crest', m.hd(0, .50, .245), (0, -1, .5), size=.095)
for q, n in ((1, '.L'), (-1, '.R')):
    m.leg_(q, c_top=DEEP, c_knee=SUN, knee=.75 if q < 0 else .12)
    m.vambrace_(q, elbow=1.0, w=.28, c_el=SUN)
    m.pauldron_(q, L=1.75, w=.74, up=.80, c_low=DEEP)

# ---- the fan: four plates of fire that stand open behind him, one shell
BK = A(0, m.P['chest'][1] / U + .60, m.P['shoulder'][2] / U + .02)
for i, a in enumerate((-86, -48, 48, 86)):
    r = np.radians(a); L = (2.9, 3.1, 3.1, 2.9)[i]
    d = unit(A(sin(r), .50, cos(r) * .75 + .26)); nr = unit(A(-sin(r) * .35, .25, .9) - d * (A(-sin(r) * .35, .25, .9) @ d))
    P = np.array([BK + d * .15, BK + d * L * .40 + nr * .04, BK + d * L * .75 - nr * .02, BK + d * L + nr * .22])
    w = tongue((0, .10), (.30, .50), (.48, .60), (.54, .34), (.72, .38), (.78, .16), (1, .01))
    w2 = tongue((0, .10), (.30, .50), (.60, .54), (.66, .28), (.84, .26), (.88, .11), (1, .01))
    m.shell_('ar_fan', 'chest', blade(P * U, nr, w if i % 2 else w2, w2 if i % 2 else w, th=.05 * U, ridge=.07 * U, nu=8, nv=24, art=m.plate(tip=SUN, tw=.06)), at=BK * U, frm=A(0, 2.0, .8) * m.H, away=(0, 1, .4))



# ---- the mantle: one broad shell of fire down his back, its hem three tongues
def mantle(u, v):
    au = np.abs(u)
    hem = 2.45 + .85 * np.maximum(1 - au / .34, 0) ** .9 + .62 * np.maximum(1 - np.abs(au - .72) / .30, 0) ** .9
    w = .62 + .86 * v ** .8
    return np.stack([u * w, BK[1] + .22 + .62 * v ** 1.3 - .34 * au ** 2.2 * (1 - .4 * v) + .10 * v * np.cos(u * 3.4 * pi), BK[2] + .14 - hem * v], -1) * U


def mantle_art(t, S):
    f = np.cos(S.u * 3.4 * pi); t.shade(.30, sstep(-f, .2, 1.) * sstep(S.v, .10, .5), '#7a1420'); t.light(.16, sstep(f, .6, 1.))
    e = emblem('ember', S.x / (.52 * U), -(S.z - .36 * S.L) / (.52 * U)) * .52 * U
    t.paint(BLACK, t.soft(e + .07 * U)); t.paint(WHITE_L, t.soft(e))


m.shell_('ar_mantle', 'chest', slate(outward(mantle, (0, 1, 0)), 40, 12, .055 * U, m.plate(DEEP, tip=m.c2, tw=.07, art=mantle_art), bevel=.045, us=np.linspace(-1, 1, 27)), frm=A(0, 1.9, .3) * m.H, away=(0, 1, 0))


m.lines_(); m.ward_(1.75); m.hit_ring(R=.9, c=('#ffe2a8', '#f2701c')); m.hit_ring('fx_hit1', .9, ('#ffd0e4', MAG))

# ---- the arrow of embers: a slim flame, point to the front (-y)
m.bone('fx_arrow', (0, 0, 0), (0, -.2, 0))
for r, l, al, c_ in ((.24, 1.0, .30, '#f2701c'), (.15, .92, .65, '#ffb347'), (.07, .84, .95, '#fff0c8')):
    g = tube([(0, -.55 * U * l, 0), (0, -.35 * U * l, 0), (0, .35 * U, 0), (0, 1.5 * U * l, 0), (0, 2.8 * U * l, 0)], [0, r * U, r * .8 * U, r * .42 * U, 0], 14, 5, sharp=180).paint(c_).use('fx')
    g.col[:, 3] = al * (1 - .85 * sstep(g.v[:, 1] / U, .2, 2.7)); m.add(g, 'fx_arrow', fx=True)

GL = m.grip[1][0]


def string(drawn=lambda f: 0.):
    """live(): the string runs from the tips to the left hand while it draws (drawn(f) 0..1), else straight from tip to tip."""
    def live(a, f):
        T = [np.array(a.at('ar_bow', t)) for t in tips]
        mid = (T[0] + T[1]) / 2; x = mid + (np.array(a.at('hand.L', GL)) - mid) * drawn(f)
        for i in range(2):
            d = x - T[i]; L = np.linalg.norm(d)
            a.put(f'fx_str{i}', T[i], Vector((0, 0, 1)).rotation_difference(Vector(d / L)), (1, L, 1))
    return live


def pose(p, at, along, left, face=(0, -1, 0), pole=(-1, .3, -.4), lp=(1, .6, .1)):
    m.wield(p, at, along, face, pole=pole)
    m.hold(p, 1, A(*left) * U, (0, -.25, 1), (-1, 0, 0), lp); return p


def ready(b=0.):
    """The archer on one knee: the bow already drawn, a flame on the string, the point a hand's breadth above the enemy's head."""
    p = m.fight(-1, 1.0, 1, 62, 0)
    p['hips'] = dict(rot=(0, 0, 58), loc=(0, .25 * U, (-(m.P['thigh'][2] / U - 2.84) + .02 * b) * U))
    p['spine'] = (-4, 0, 6); p['chest'] = (-6, 0, 6); p['neck'] = (0, 0, -26); p['head'] = (2, 0, -38)
    an = m.P['ankle'][2] / U
    m.place(p, 'leg.R', A(-.75, -1.55, an) * U, (-.4, -1, .3), -10)
    m.place(p, 'leg.L', A(1.05, 1.95, .96) * U, (.25, -.75, -.75), quat((44, 0, 34)))
    z = m.P['chest'][2] / U - (m.P['thigh'][2] / U - 2.55) + 1.35
    d = unit(A(0, -1, .20)); g = A(-.45, -2.30, z + .35); h = g - d * (2.72 + .05 * b)
    up = unit(A(-.24, .19, 1))
    return pose(p, tuple(g), tuple(up), tuple(h), face=tuple(d), lp=(1, .9, .35))


READY = ready(); m.stance(READY)
ONE = lambda f: 1.
qg = A(-.45, -2.30, m.P['chest'][2] / U - (m.P['thigh'][2] / U - 2.55) + 1.70); qd = unit(A(0, -1, .20))
AR = (tuple((qg - qd * 1.35) * U), (math.degrees(math.asin(-qd[2])), 0, 0))   # the arrow that waits on the string
K0 = {f: {'fx_arrow': dict(scale=s_, loc=AR[0], rot=AR[1])} for f, s_ in ((0, .95), (24, 1.05), (48, .95), (72, 1.05), (96, .95))}
m.play('idle', 96, {0: READY, 48: ready(1)}, K0, live=string(ONE), loop=True, step=3)

# ---- attack: he raises the bow, draws the light back to the cheek, holds, lets go
K, REL, HIT = {}, 33, 39
CH = 5.85
SET = pose(m.fight(-1, .22, 1.35, 60, 0), (-.18, -2.05, CH - .35), (-.06, 0, 1), (.10, -1.55, CH - .35))
FULL = pose(m.fight(-1, .34, 1.45, 74, -3, (0, .1)), (-.14, -2.20, CH), (-.10, 0, 1), (.34, .52, CH), lp=(1, .9, .25))
AIMD = pose(m.fight(-1, .36, 1.45, 76, -3, (0, .1)), (-.14, -2.22, CH), (-.10, 0, 1), (.36, .60, CH), lp=(1, .9, .25))
LOOSE = pose(m.fight(-1, .34, 1.45, 72, 0, (0, .1)), (-.14, -2.32, CH - .03), (-.10, .10, 1), (.75, 1.15, CH + .1), lp=(1, .9, .1))
DOWN = pose(m.fight(-1, .20, 1.3, 44, 2), (-.70, -1.55, 4.9), (-.25, 0, 1), (1.15, -.10, 4.4))
dk = lambda f: float((f <= REL) or f >= 66)
Y0, Z0, X0 = -.95 * U, CH * U, -.05 * U
aim = A(.0, -6.3, 1.45)
K[0] = {'fx_arrow': dict(scale=.95, loc=AR[0], rot=AR[1])}
K[74] = {'fx_arrow': dict(scale=.95, loc=AR[0], rot=AR[1])}; K[66] = {'fx_arrow': dict(scale=.01, loc=AR[0], rot=AR[1])}
show(K, 'fx_arrow', (1, .95, AR[0], AR[1]), (24, 1., (X0, Y0, Z0), (0, 0, 0)), (REL, 1.0, (X0, Y0 + .06 * U, Z0)), (HIT, 1.15, tuple(aim)), (HIT + 2, .4, tuple(aim)))
e = tuple(aim)
show(K, 'fx_hit', (HIT, .3, e), (HIT + 5, .95, e), (HIT + 12, 1.25, e), (HIT + 15, .8, e))
show(K, 'fx_hit1', (HIT + 3, .25, e), (HIT + 9, .65, e), (HIT + 15, .85, e), (HIT + 18, .5, e))
m.play('attack', 74, {12: SET, 24: FULL, REL - 1: AIMD, REL + 3: LOOSE, 46: LOOSE, 60: DOWN}, K, string(dk), step=1, hit=HIT)

# ---- defend: the bow stands before him, and a pane of embers between its limbs
K, GA, GB = {}, 13, 46


def shield(b=0.):
    p = m.fight(-1, .52 + .03 * b, 1.2, 40, 6 + b, (0, .10 * b))
    return pose(p, (-.25, -2.05 + .06 * b, 4.35), (.30, .05, 1), (.75, -1.45, 4.2))


at = tuple(A(-.1, -2.75, 4.35) * U)
show(K, 'fx_ward', (GA - 3, .3, at, (0, 0, -40)), (GA + 2, 1.0, at), (30, 1.05, at, (0, 0, 0)), (GB, 1.0, at), (GB + 5, .3, at))
m.play('defend', 60, {GA: shield(), 28: shield(), 31: shield(2.5), 36: shield(), GB: shield()}, K, string(lambda f: float(1 - sstep(f, 2, 8) + sstep(f, 52, 58))), step=2, guard=(GA, GB))

ORD = sorted(m.ar, key=lambda n: (m.ar[n]['c'][2] if n not in ('ar_crest', 'ar_fan', 'ar_bow') else 90 + len(n) + (n == 'ar_bow') * 9))
LK = int(16 + 1.8 * (len(ORD) - 1)) + 18
m.entrance(order=ORD, stag=1.8, fly=16, live=lambda a, f: string(lambda f: float(sstep(f, LK + 4, LK + 12)))(a, f) if f >= LK else None)
m.defeat(L=62, stag=1)
m.make(dict(clip='idle', frame=0, yaw=52, pitch=-6, zoom=1.10, fov=36))
