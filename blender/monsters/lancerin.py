"""Lancerin, the lance form of the hero: a storm knight; the boast is one great arm and the lance that grows from it."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero import *

m = Hero('lancerin', 'Lancerin, Lance Form', 'lance', H=2.45, level=6, atk=2500, defense=1800, reach=3.6,
         build=dict(mix=1.0, wide=1.10, legs=1.15, jaw=.4, heads=8.3, arm=1.06),
         lore='Lightning, the old people say, never strikes twice in one place. It has not had to, since he learned to aim it.')
U = m.U
m.c2 = ('#2a1a62', '#5a40d0', '#b19cff')
m.shoe, m.trim_ = m.c2, WHITE
DEEP = ('#150d30', '#2c1f6e', '#6a58cc')
ANG[0] = True
STEEL = ('#5a5a86', '#b9bfe0', '#ffffff')
m.body(hands=(150, 150), wraps=True, thigh=False, out=.33, clasp=1.15, scarf=.92)
SH = m.P['shoulder'] / U

# ---- the armour: dark violet, silver rim, his light only in the heart, the gems and the lance
m.cuirass(c_low=DEEP); m.collar_(DEEP, h=.55)
m.belt_(DEEP, tassets=((.50, 1.35, .40), (1.40, 1.75, .56)), front=1.25)
m.helm_()
for q in (1, -1):
    m.leg_(q, wing=.8 if q < 0 else .55, c_top=DEEP, c_knee=STEEL)
    m.vambrace_(q, elbow=1.0 if q > 0 else 1.25, w=.26 if q > 0 else .40, c_el=STEEL)
m.pauldron_(1, L=1.45, w=.62, up=.55, c_low=DEEP)
m.pauldron_(-1, L=2.65, w=1.18, up=1.15, back=.45, c_low=DEEP)
# a second great blade behind the first: the arm of the storm
o = m.P['shoulder'] * [-1, 1, 1] / U
P = o + np.array([(.10, .42, .40), (-.55, .62, .80), (-1.40, .95, 1.55), (-1.95, 1.45, 2.65)])
m.shell_('ar_sho.R', 'chest', blade(P * U, (.35, -.45, 1), [(0, .30 * U), (.30, .66 * U), (.66, .46 * U), (1, .01 * U)], th=.06 * U, cup=.42, ridge=.10 * U, nu=8, nv=13, art=m.plate(STEEL)))

# ---- one horn, a blade from the brow over the crown
H0 = m.HC / U
P = H0 + np.array([(0, -.55, .22), (0, -.40, .68), (0, .20, 1.22), (0, .95, 1.74), (0, 1.62, 2.10)])
m.shell_('ar_crest', 'head', blade(P * U, (1, 0, 0), [(0, .05 * U), (.22, .17 * U), (1, .01 * U)], [(0, .10 * U), (.22, .24 * U), (1, .01 * U)], th=.095 * U, ridge=.05 * U, nu=6, nv=14, art=m.plate(STEEL, trim='#ffffff')))
m.gem_('ar_crest', m.hd(0, .52, .235), (0, -1, .55), size=.095)

# ---- the lance: a true cone, longer than he is tall, fluted, out of a round shield for the hand
cone = pod([(.55 * U, .30 * U, .30 * U), (.80 * U, .36 * U, .36 * U), (2.6 * U, .26 * U, .26 * U), (5.0 * U, .135 * U, .135 * U), (6.9 * U, .040 * U, .040 * U), (7.5 * U, .006 * U, .006 * U)], 24, 2.0, 3, .01 * U)


def cone_art(t):
    z = t.z / U; a = np.arctan2(t.x, -t.y); r = np.interp(z, [.8, 2.6, 5., 6.9], [.36, .26, .135, .04])
    t.paint(tone3(t, STEEL)); f = np.abs(((a / (2 * pi) * 8) % 1) - .5) * 2                    # eight flutes that run together at the point
    t.shade(.75, sstep(f, .45, .95) * (z > .95), '#2a1f66').raise_(-.010, sstep(f, .5, 1.) * (z > .95)); t.light(.5, sstep(f, .25, .02) * (z > .95), '#ffffff')
    for b_ in (1.45, 3.15, 4.75):                                    # three rings in his violet, a line of light in each
        t.paint(tone3(t, m.c2), t.soft((.17 - np.abs(z - b_)) * U)).raise_(.012, t.soft((.17 - np.abs(z - b_)) * U)); t.paint(LIT, t.soft((.045 - np.abs(z - b_)) * U))
    t.paint(BLACK_D, t.soft((.92 - z) * U))


m.hand_('ar_lance', cone.use('metal'), cone_art, frm=A(-1.4, -1.0, 1.4) * m.H, away=m.frame(-1)[1][0])
gd = pod([(.12 * U, .98 * U, .98 * U), (.20 * U, 1.02 * U, 1.02 * U), (.42 * U, .80 * U, .80 * U), (.66 * U, .46 * U, .46 * U), (.86 * U, .30 * U, .30 * U)], 30, 2.0, 2, .03 * U, open_=(1, 0))


def guard_art(t):
    r = np.hypot(t.x, t.y) / U; a = np.arctan2(t.x, -t.y); o = t.z > .05 * U
    t.paint(tone3(t, m.c2)); t.light(.5, np.exp(-((r - .72) / .05) ** 2) * o, '#ffffff'); t.shade(.5, np.exp(-((r - .56) / .08) ** 2) * o, HOLLOW)
    f = np.abs(((a / (2 * pi) * 6) % 1) - .5) * 2
    t.paint(tone3(t, STEEL), o * t.soft((f - (.72 + .5 * np.clip(.9 - r, 0, 1))) * r * .5 * U) * (r > .42)); t.paint(WHITE_L, t.soft((r - .945) * U)); t.paint(LIT, t.soft((.028 - np.abs(r - .90)) * U) * o)
    t.paint(BLACK_D, np.abs(t.z) > CAP * .6)


m.hand_('ar_lance', gd, guard_art)
m.hand_('ar_lance', pod([(-1.75 * U, .015 * U, .015 * U), (-1.35 * U, .11 * U, .11 * U), (-1.1 * U, .07 * U, .07 * U), (.45 * U, .07 * U, .07 * U)], 10, 1.4, 1, .01 * U, sharp=30),
        lambda t: t.paint(tone3(t, (BLACK_D, BLACK, BLACK_L))).paint(tone3(t, STEEL), t.soft(-1.0 * U - t.z)))
o_, R_ = m.frame(-1)

# ---- half a cape of storm cloud, from the great shoulder: dark outside, his colour inside, its hem torn like lightning
ZZ = lambda u: .55 * np.abs(((u * 2.6 + .2) % 1) - .5) * 2 + .28 * np.abs(((u * 4.7) % 1) - .5) * 2


def cape(u, v):
    x = .55 - (1.55 + 2.35 * v ** .8) * (u + 1) / 2 - .10 + .25 * (1 - v) * 0
    L = (4.6 - 1.1 * ((u + 1) / 2) ** 1.5) - ZZ(u) * .9
    y = .74 + .10 * v + 1.75 * v ** 1.5 + .16 * v ** .6 * np.cos(u * 3.6 * pi) - .55 * ((u + 1) / 2) ** 2 * (1 - .7 * v)
    z = SH[2] + .42 - .35 * ((u + 1) / 2) ** 2 * (1 - v) - L * v ** 1.05
    return np.stack([x, y, np.maximum(z, .12)], -1) * U


def cape_art(t, S):
    t.paint(t.ramp(S.v, [(0, '#1a1038'), (.5, '#34248a'), (1, '#6a55e0')]))
    f = np.cos(S.u * 3.6 * pi); t.shade(.5, sstep(-f, .1, 1.) * sstep(S.v, .05, .4), HOLLOW); t.light(.22, sstep(f, .6, 1.), '#b9a8ff')
    t.paint(WHITE, t.soft(.085 * U - S.d) * (S.v > .04)); t.paint('#120a28', t.band(S.d, .125 * U, .05 * U))
    t.paint(t.ramp(S.v, [(0, '#3a0a30'), (.5, MAG_D), (1, MAG)]), 1 - S.out); t.shade(.4, (1 - S.out) * sstep(f, .1, 1), '#2a0430')


m.cloth_('cape', cape, [-.75, 0, .75], 4, 'chest', cape_art, 34, 15, .016 * U, dict(w=.30, gain=.8, amp=2.4, most=32), bevel=.03)
m.lines_(); m.hit_ring(R=.9, c=('#efe6ff', '#8f63ff')); m.hit_ring('fx_hit1', .9, ('#ffd0e4', MAG)); m.ward_(1.9)

# ---- light of the thrust
m.bone('fx_storm', o_, o_ + R_[2] * U, 'hand.R')
for r, l, al, col in ((.62, 7.8, .20, '#7f55ee'), (.42, 8.1, .42, '#b79bff'), (.18, 8.4, .80, '#f0eaff')):
    g = tube([(0, 0, 1.0 * U), (0, 0, 1.8 * U), (0, 0, 5.2 * U), (0, 0, (l + .7) * U)], [.3 * r * U, r * U, r * .66 * U, 0], 18, 5, sharp=180).paint(col).use('fx')
    g.col[:, 3] = al * sstep(g.v[:, 2] / U, .8, 2.6); g.v = g.v @ R_ + o_
    m.add(g, 'fx_storm', fx=True)


def pose(p, at, along, left, face=(0, 0, 1), pole=(-1, .6, -.3)):
    m.wield(p, at, along, face, pole=pole)
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    m.place(p, 'arm.L', c + Vector(left) * U, (1, .5, -.4)); return p


# he leans into the storm: left shoulder ahead, the lance low behind and out, the open hand at the enemy
def ready(b=0.):
    p = m.fight(-1, .50 + .02 * b, 1.52, 40, 10 + 1.2 * b)
    p['head'] = (-14, 0, -26); p['neck'] = (-6, 0, -12)
    pose(p, (-1.55, -.55, 3.55 + .03 * b), (-.66, -.50, .56), (1.95, -1.10, -.42), face=(.3, -.5, .8))
    return p


READY = ready(); m.stance(READY)
m.play('idle', 96, {0: READY, 48: ready(1)}, loop=True, step=3)

# ---- attack: the lance goes far back, two steps, one straight thrust from the hip
K, HIT = {}, 29
AIM = pose(m.fight(1, .45, 1.35, -44, 4, (0, .3)), (-1.05, 1.15, 4.75), (.10, -1, .04), (.75, -1.65, .25))
RUN = pose(m.fight(-1, .40, 1.2, -30, 16, (0, -1.7)), (-1.05, -.80, 4.7), (.10, -1, .02), (1.05, -1.0, .0))
THRUST = pose(m.fight(-1, .90, 1.65, 48, 26, (0, -4.1)), (-.15, -6.75, 4.45), (.03, -1, .02), (1.45, .85, -.15))
HOLD = pose(m.fight(-1, .86, 1.65, 48, 23, (0, -4.1)), (-.15, -6.6, 4.45), (.03, -1, .04), (1.45, .85, -.15))
BACK = pose(m.fight(-1, .34, 1.1, 34, 8, (0, -1.8)), (-1.35, -2.4, 4.1), (-.35, -.85, .30), (1.1, -.6, -.3))
tp = lambda y: tuple(A(0, y, 4.55) * U)
show(K, 'fx_storm', (HIT - 5, (.3, .5, .3)), (HIT, (1, 1, 1)), (HIT + 8, (.9, 1.02, .9)), (HIT + 14, (.05, 1.02, .05)))
show(K, 'fx_hit', (HIT, .3, tp(-13.8)), (HIT + 5, .8, tp(-14.0)), (HIT + 11, 1.05, tp(-14.2)), (HIT + 14, .7, tp(-14.2)))
show(K, 'fx_hit1', (HIT + 3, .3, tp(-10.6)), (HIT + 8, .55, tp(-10.7)), (HIT + 13, .7, tp(-10.8)), (HIT + 16, .45, tp(-10.8)))
m.play('attack', 68, {12: AIM, 21: RUN, HIT: THRUST, 40: HOLD, 54: BACK}, K, step=1, hit=HIT)

# ---- defend: the great shoulder to the front, the lance across him like a bar
K, GA, GB = {}, 12, 44


def bar(b=0.):
    p = m.fight(-1, .70 + .03 * b, 1.40, 58, 14 + 1.5 * b, (0, .10 * b))
    return pose(p, (-1.10, -2.05 + .06 * b, 4.45), (.96, -.10, .28), (1.0, -1.75, .60), (0, -1, 0), (-1, .2, -.5))


at = tuple(A(.1, -3.2, 4.8) * U)
show(K, 'fx_ward', (GA - 3, .3, at, (0, 0, 0)), (GA + 2, 1.0, at), (30, 1.05, at), (GB, 1.0, at), (GB + 5, .3, at))
m.play('defend', 60, {GA: bar(), 28: bar(), 31: bar(2.5), 36: bar(), GB: bar()}, K, step=2, guard=(GA, GB))

ORD = ['ar_shin.L', 'ar_shin.R', 'ar_thi.L', 'ar_thi.R', 'ar_belt', 'ar_tas.L', 'ar_tas.R', 'ar_tasf.L', 'ar_tasf.R', 'ar_belly', 'ar_breast', 'ar_fore.L', 'ar_fore.R', 'ar_hand.L', 'ar_hand.R', 'ar_arm.L', 'ar_arm.R', 'ar_sho.L', 'ar_sho.R', 'ar_crest', 'ar_lance']
assert set(ORD) == set(m.ar), set(m.ar) ^ set(ORD)
m.entrance(order=ORD, stag=1.8, fly=17)
m.defeat(L=64, stag=1)
m.make(dict(clip='idle', frame=0, yaw=24, pitch=-8, zoom=1.10, fov=34, shift=(0, .02)))
