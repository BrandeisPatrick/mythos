"""Lancerin, the lance form of the hero: one heavy arm, one long lance, the colour of a storm."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero import *
import decks.hero_enter as he

m = Hero('lancerin', 'Lancerin, Lance Form', 'lance', H=2.25, level=6, atk=2500, defense=1800, reach=3.4,
         lore='Lightning, the old people say, never strikes twice in one place. It has not had to, since he learned to aim it.')
U = m.U
m.body(hands=(140, 150))
SH = m.P['shoulder'] / U

# ---- the lance: a long cone with a cup for the hand
L0, L1 = -1.55, 6.3
cone = pod([(.62 * U, .43 * U, .43 * U), (1.0 * U, .37 * U, .37 * U), (2.8 * U, .27 * U, .27 * U), (4.9 * U, .15 * U, .15 * U), (L1 * U, .018 * U, .018 * U)], 22, 2.0, 5, .02 * U)


def cone_art(t):
    z = t.z / U; a = np.arctan2(t.x, -t.y)
    t.paint(tone3(t, m.c2)); t.paint(tone3(t, (WHITE_D, WHITE, WHITE_L)), sstep(z, 3.0, 5.6))
    w = np.abs(((z * .62 - .05 * z * z + a / (2 * pi)) % 1) - .5)                    # one white band that winds up to the point, a line of light in it
    t.paint(WHITE, t.soft((w - .36) * 1.2 * U)).raise_(.005, t.soft((w - .36) * 1.2 * U)); t.paint(MAG, t.soft((w - .445) * 1.2 * U))
    t.paint(BLACK, t.band(z, .74, .07))


m.hand_('ar_lance', cone, cone_art, frm=A(-1.4, -1.0, 1.4) * m.H, away=m.frame(-1)[1][0])
cup = pod([(.10 * U, .17 * U, .17 * U), (.30 * U, .60 * U, .60 * U), (.44 * U, .70 * U, .70 * U), (.68 * U, .46 * U, .46 * U)], 26, 2.0, 4, .03 * U)


def cup_art(t):
    z = t.z / U
    t.paint(tone3(t, (WHITE_D, WHITE, WHITE_L))); t.paint(tone3(t, m.c2), t.soft((z - .47) * U)); t.paint(MAG, t.band(z, .47, .055)); t.paint(BLACK, t.soft((.20 - z) * U))


m.hand_('ar_lance', cup, cup_art)
m.hand_('ar_lance', pod([(L0 * U, .05 * U, .05 * U), ((L0 + .12) * U, .11 * U, .11 * U), ((L0 + .34) * U, .11 * U, .11 * U), ((L0 + .42) * U, .065 * U, .065 * U), (.2 * U, .065 * U, .065 * U)], 14, 2.0, 1, .015 * U),
        lambda t: t.paint(tone3(t, (BLACK_D, BLACK, BLACK_L))).paint(tone3(t, (WHITE_D, WHITE, WHITE_L)), t.soft((-.80 * U - t.z))).paint(MAG, t.band(t.z, -.80 * U, .05 * U)))

# ---- the heavy arm: a great shoulder dome in one piece with a rising edge, a broad sleeve
c = m.P['shoulder'] * [-1, 1, 1] / U


def dome(u, v):
    a, e = u * 2.95, -.55 + 2.0 * v
    k = 1 + .10 * np.exp(-((v - .06) / .08) ** 2)
    d = np.stack([-sin(e) * .55 - cos(e) * cos(a) * .85, cos(e) * sin(a), sin(e) * 1.0 - .16 * cos(e) * cos(a)], -1)
    return (c + A(-.26, 0, .02) + d * A(1.02, 1.02, .90) * k[..., None]) * U


def dome_art(t, S):
    r = np.hypot(S.x, S.z - .46 * S.L)                               # the sign, large, on the outside of the shoulder
    t.paint(BLACK, t.soft(.46 * U - r)); t.paint(WHITE, t.band(r, .46 * U, .06 * U))
    t.paint(WHITE_L, t.soft(emblem('lance', S.x / (.40 * U), (S.z - .46 * S.L) / (.40 * U)) * .40 * U))


m.shell_('ar_dome', 'upper.R', slate(outward(dome, (-1, 0, .5)), 26, 16, .07 * U, lacquer(m, tw=.10, art=dome_art), bevel=.06), frm=A(-1.9, .3, 1.0) * m.H, away=(-1, 0, .5))
def over(u, v):                                                    # the same shell runs on over the spine, broad at the shoulder, to a point at the other hip
    a = pi + 1.10 - 2.15 * v ** .95
    z = 127 - 19 * v ** 1.2 + (13.5 * np.minimum(1, (1 - v) * 2.4) ** .7 + .3) * u
    return m._chest(a, np.clip(z, 84, 136.8), (.34 - .10 * v + .13 * np.maximum(1 - np.abs(u) * 1.5, 0)) * U)


def over_art(t, S):
    e = emblem('lance', S.x / (.56 * U), (S.z - .56 * S.L) / (.56 * U)) * .56 * U
    t.paint(BLACK, t.soft(e + .07 * U) * S.out); t.paint(WHITE_L, t.soft(e) * S.out)


m.shell_('ar_back', 'chest', slate(outward(over, (0, 1, 0)), 12, 18, .07 * U, lacquer(m, tw=.10, art=over_art), bevel=.08), frm=A(-.9, 1.7, .6) * m.H, away=(0, 1, 0))


def sleeve(u, v):
    au = np.abs(u)
    t0 = -.10 + .20 * au; t1 = .95
    return m.limb_('fore.R', u * 2.3 + 2.0, t0 + (t1 - t0) * v, (.15 + .20 * (1 - v) ** 1.5 + .06 * np.exp(-((v - .95) / .08) ** 2)) * U)


m.shell_('ar_sleeve', 'fore.R', slate(outward(sleeve, unit(A(-.7, .2, .6))), 20, 14, .055 * U, lacquer(m, tw=.09), bevel=.07), frm=A(-1.8, -.3, .3) * m.H, away=(-1, 0, .4))

# ---- helmet: a cowl shell and one solid horn, wound like the lance
def cap(u, v):
    au = np.abs(u)
    phi = 23 + 36 * sstep(au, .0, .5) * (1 - v) - 26 * sstep(au, .60, .95) * (1 - v) + 146 * v
    az, el = m.over(u * (1.18 - .26 * v), phi)
    return az, el, .070 + .05 * np.exp(-((v - .04) / .06) ** 2)


m.cap_(cap, lacquer(m, line=False, tw=.08), nu=20, nv=16)
H0 = m.HC / U
horn = tube([(H0 + A(0, y, z)) * U for y, z in ((-.40, .26), (-.44, .50), (-.24, .82), (.22, 1.06), (.86, 1.14))], [.26 * U, .235 * U, .19 * U, .12 * U, .012 * U], 18, 5, sharp=180)   # one solid horn, swept back


def horn_art(t):
    z = t.z / U; t.paint(tone3(t, m.c2)); t.paint(tone3(t, (WHITE_D, WHITE, WHITE_L)), sstep(z, .75, 1.6))
    w = np.abs((z / .46 + np.arctan2(t.x, t.y) / (2 * pi)) % 1 - .5)
    t.paint(WHITE, t.soft((w - .38) * .46 * U)); t.paint(MAG, t.soft((w - .455) * .46 * U)); t.paint(BLACK, t.soft((.16 - z) * U))


m.shell_('ar_crest', 'head', horn.use('bone'), horn_art)

# ---- half a breast shell from the heavy shoulder down to the other hip; shins
def breast(u, v):
    au = np.abs(u)
    z = 118.5 - 2.0 * au + (97 + 14.0 * au ** 1.0 - 118.5 + 2.0 * au) * v
    return m._chest(u * 1.30 - .12 * v, z, (.10 + .03 * sin(pi * v)) * U)


m.shell_('ar_breast', 'chest', slate(outward(breast, FRONT), 18, 12, .05 * U, lacquer(m, tw=.08), bevel=.07), frm=A(0, -1.7, .2) * m.H, away=FRONT)
for q, n in ((1, '.L'), (-1, '.R')):
    def shin(u, v, n=n):
        au = np.abs(u); t0 = -.26 + .46 * au ** 1.0; t1 = 1.0 - .20 * au
        return m.limb_('shin' + n, u * 3.05, t0 + (t1 - t0) * v, (.14 + .08 * np.exp(-((v - .04) / .12) ** 2)) * U)
    m.shell_('ar_shin' + n, 'shin' + n, slate(outward(shin, FRONT), 14, 14, .05 * U, lacquer(m, tw=.08), bevel=.07), frm=A(q * 1.4, -1.0, .1) * m.H, away=FRONT)
m.lines_(); m.hit_ring(R=.9, c=('#efe6ff', '#8f63ff')); m.hit_ring('fx_hit1', .9, ('#ffd0e4', MAG)); m.ward_(1.7)

# ---- light of the thrust: a slim cone of storm light round the lance, longer than it
o, R_ = m.frame(-1)
m.bone('fx_storm', o, o + R_[2] * U, 'hand.R')
for r, l, al, col in ((.62, 7.6, .20, '#7f55ee'), (.42, 7.9, .42, '#b79bff'), (.20, 8.2, .80, '#f0eaff')):
    g = tube([(0, 0, .8 * U), (0, 0, 1.6 * U), (0, 0, 4.2 * U), (0, 0, l * U)], [.3 * r * U, r * U, r * .66 * U, 0], 22, 6, sharp=180).paint(col).use('fx')
    g.col[:, 3] = al * sstep(g.v[:, 2] / U, .8, 2.6); g.v = g.v @ R_ + o
    m.add(g, 'fx_storm', fx=True)


def pose(p, at, along, left, face=(0, 0, 1), pole=(-1, .6, -.3)):
    m.wield(p, at, along, face, pole=pole)
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    m.place(p, 'arm.L', c + Vector(left) * U, (1, .5, -.4)); return p


ready = lambda b=0.: pose(m.fight(-1, .60 + .02 * b, 1.46, 34, 7 + b), (-1.22, -.66, 3.58 + .04 * b), (-.72, -.58, .36), (1.10, -.45, -.60))
READY = ready(); m.stance(READY)
m.play('idle', 96, {0: READY, 48: ready(1)}, loop=True, step=3)

# ---- attack: the lance goes far back, two steps, one straight thrust from the hip
K, HIT = {}, 29
AIM = pose(m.fight(1, .40, 1.25, -44, 2, (0, .3)), (-.98, 1.15, 4.35), (.10, -1, .06), (.65, -1.55, .15))
RUN = pose(m.fight(-1, .35, 1.15, -30, 14, (0, -1.6)), (-.98, -.70, 4.30), (.10, -1, .04), (.95, -1.0, .0))
THRUST = pose(m.fight(-1, .90, 1.55, 48, 27, (0, -3.9)), (-.15, -6.15, 3.30), (.03, -1, -.26), (1.35, .85, -.15))
DEEP = pose(m.fight(-1, .94, 1.6, 54, 29, (0, -4.2)), (-.12, -6.70, 3.15), (.03, -1, -.24), (1.45, 1.05, -.10))
OUT = pose(m.fight(-1, .52, 1.35, 6, 6, (0, -3.1)), (-1.00, -2.65, 4.05), (.04, -1, .03), (.85, -1.35, .10))              # drawn out again with the whole back
BACK = pose(m.fight(-1, .24, 1.0, 34, 6, (0, -1.7)), (-1.05, -2.3, 3.95), (-.25, -.85, .42), (1.1, -.4, -.5))
tp = lambda y: tuple(A(0, y, 1.95) * U)
show(K, 'fx_storm', (HIT - 5, (.3, .5, .3)), (HIT, (1, 1, 1)), (HIT + 4, (.9, 1.02, .9)), (HIT + 9, (.05, .8, .05)))
show(K, 'fx_hit', (HIT, .3, tp(-12.2)), (HIT + 4, .65, tp(-12.6)), (HIT + 8, .8, tp(-13.0)), (HIT + 10, .5, tp(-13.0)))
m.play('attack', 68, {12: AIM, 21: RUN, HIT: THRUST, HIT + 4: DEEP, HIT + 11: OUT, 54: BACK}, K, step=1, hit=HIT)

# ---- defend: the heavy shoulder to the front, the lance across him like a bar
K, GA, GB = {}, 12, 44


def bar(b=0.):
    p = m.fight(-1, .60 + .03 * b, 1.25, 52, 12 + 1.5 * b, (0, .10 * b))
    return pose(p, (-.85, -1.85 + .06 * b, 4.15), (.97, -.10, .24), (.95, -1.55, .55), (0, -1, 0), (-1, .2, -.5))


at = tuple(A(.1, -2.9, 4.4) * U)
show(K, 'fx_ward', (GA - 3, .3, at, (0, 0, 0)), (GA + 2, 1.0, at), (30, 1.05, at), (GB, 1.0, at), (GB + 5, .3, at))
m.play('defend', 60, {GA: bar(), 28: bar(), 31: bar(2.5), 36: bar(), GB: bar()}, K, step=2, guard=(GA, GB))

# ---- he comes running: his armour hangs in the air on his way and he runs into it, piece after piece; three strides, and he stops with the lance thrust out
E, Y0, STOP = 69, 4.0, 31
yb = lambda f: float(np.interp(f, [0, 8, 16, 24, STOP, 200], [Y0, 3.1, 1.95, .8, 0, 0]))
K = {}; m.light_up(K, 1, 24)
for n, f1 in (('ar_shin.R', 9), ('ar_shin.L', 13), ('ar_breast', 16), ('ar_back', 19), ('ar_sleeve', 21), ('ar_dome', 24), ('ar_crest', 27)):
    fr_ = sorted({2, 5, *range(6, f1, 2)})
    he.part(K, n, (1, A(0, -(yb(1) - yb(f1)) * U - .5 * U, 0), (0, 0, 40), .3), *[(f, A(0, -(yb(f) - yb(f1)) * U - .5 * U * (1 - f / f1), 0), (0, 0, 40 * (1 - f / f1)), min(1, .3 + f * .12)) for f in fr_ if f < f1 and f > 1], (f1, (0, 0, 0)))
he.part(K, 'ar_lance', (22, A(.1, -2.2, .5) * U, (40, 0, 0), .5), (26, A(0, -.9, .2) * U, (16, 0, 0), 1), (29, (0, 0, 0)))


def dash(y, q, air=0):
    """q (1 left) lands in front; air: between two strides, the other knee comes through."""
    p = m.fight(-1, .20, .8, -14 * q, 20, (0, y)); a_, b_ = ('L', 'R') if q > 0 else ('R', 'L')
    if air:
        p = he.feet(m, p, **{a_: (q * .22, y + .95, .10, 48, q * 5), b_: (-q * .24, y - .75, 1.15, 14, -q * 5)}); p = he.moved(m, p, z=.12)
    else:
        p = he.feet(m, p, **{a_: (q * .24, y - 1.15, 0, -10, q * 5), b_: (-q * .24, y + 1.35, .45, 62, -q * 5)})
    s_ = q * (.2 if air else 1); p = he.arms(m, p, (.75, -.35 + .95 * s_, -.95), (-.75, -.35 - .95 * s_, -.95), (1, .9, -.3), (-1, .9, -.3)); p['head'] = (-8, 0, 0); return p


STAB = pose(m.fight(-1, .66, 1.5, 44, 20), (-.55, -2.55, 4.55), (.05, -1, .16), (1.35, .75, .05)); STAB['head'] = (-6, 0, -8)
PULL_ = pose(m.fight(-1, .60, 1.45, 38, 13), (-.70, -2.05, 4.55), (.04, -1, .20), (1.35, .45, -.10)); PULL_['head'] = (-6, 0, -8)
REACH = pose(he.moved(m, m.fight(-1, .30, 1.2, -10, 14), y=.45), (-.85, -.85, 4.5), (.08, -1, .12), (.9, -.9, .0))
m.play('summon', E, {0: dash(4.0, 1), 4: dash(3.55, 1, 1), 8: dash(3.0, -1), 12: dash(2.45, -1, 1), 16: dash(1.9, 1), 20: dash(1.35, 1, 1), 25: REACH, STOP: STAB, 34: pose(m.fight(-1, .70, 1.52, 46, 22), (-.52, -2.70, 4.50), (.05, -1, .15), (1.4, .85, .05)), 42: PULL_, 54: ready(1), E: READY}, K, step=1)
m.defeat(L=60)
m.make(dict(clip='idle', frame=0, yaw=30, pitch=4, zoom=.98))
