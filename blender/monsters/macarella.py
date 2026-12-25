"""Macarella: a duchess who fights with fans. Three macarons are her skirt and hover, half a macaron lies on each shoulder; closed helm, two war fans of lime glass."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#8cc92e', '#3f6a12', '#d2f07a'
m = Monster('macarella', 'Macarella, Duchess of Layers', deck='Candy', role='medium', attribute='LIGHT', type='Spellcaster', level=5,
            atk=2000, defense=2200, accent='#c8fff2', range='ranged',
            lore='At her court nobody has ever seen a blade drawn. They have only heard the fan close, and counted the empty chairs.')
SH, EL, WR, H = (.46, 1.70), (.80, 1.56), (1.12, 1.48), .115
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .30), (0, 0, .66), 'root')
m.bone('skirt', (0, 0, .62), (0, 0, 1.0), 'hips')
m.bone('waist', (0, 0, 1.02), (0, 0, 1.36), 'skirt')
m.bone('body', (0, 0, 1.40), (0, 0, 1.72), 'waist')
m.bone('head', (0, 0, 1.86), (0, 0, 2.20), 'body')
m.bone('curl', (0, .02, 2.32), (0, .10, 2.62), 'head')
m.chain('arm', [(SH[0], 0, SH[1]), (EL[0], .03, EL[1]), (WR[0], 0, WR[1])], 'body', '.L')
d = np.subtract(WR, EL) / np.linalg.norm(np.subtract(WR, EL))
m.bone('hand.L', (WR[0], 0, WR[1]), (WR[0] + d[0] * .2, 0, WR[1] + d[1] * .2), 'arm2.L')
g = grip(WR, EL, H)
m.bone('fan.L', g, g + (0, 0, .3), 'hand.L')
m.mirror_bones()
for s_, x in (('A', .55), ('B', -.55)):
    m.bone('fx_disc' + s_, (x, -1.2, 1.7), (x, -1.2, 2.0), 'root')
m.bone('fx_burst', (0, -6.2, 1.4), (0, -6.2, 1.8), 'root')
m.bone('fx_ring', (0, -6.2, 1.4), (0, -6.2, 1.8), 'root')
m.bone('fx_ward', (0, -1.35, 1.45), (0, -1.35, 1.9), 'root')

# ---- the macarons
low = macaron(.92, .56, .16, .15, 56, 1)


def court(t):
    """Only the lower skirt carries a pattern: swags of piped cream with a pearl where they meet."""
    a = np.arctan2(t.y, t.x)
    u, r = a * .70, np.hypot(t.x, t.y)
    span = 2 * np.pi * .70 / 8
    w = (u / span) % 1 - .5
    on = t.soft(t.n[:, 2], .05)
    at_ = .715 + .075 * (1 - 4 * w * w)
    k = t.band(r, at_, .034, .005) * on
    t.shade(.4, t.band(r, at_ + .02, .06, .02) * on, WINE).paint(CREAM, k).raise_(.012, k)
    c = np.round(u / span - .5) + .5
    q = np.hypot((u - c * span) * r / .70, r - .700)
    p = t.soft(.036 - q, .004) * on
    t.shade(.4, t.soft(.048 - q, .01) * on, WINE).paint(FRUIT, p).raise_(.012, p)
    t.light(.6, t.soft(.012 - np.hypot(u - c * span + .01, r - .690), .004) * on, '#ffffff')


m.add(whip(low, shell_and_foot(low.size, '#c03f7c', '#f58fba', '#ffbcd8', jam=FRUIT, more=court)).move(0, 0, .40), 'hips')
mid = macaron(.62, .46, .17, .16, 44, 3)
m.add(whip(mid, shell_and_foot(mid.size, '#5fa58c', '#a5dcc4', '#d4f5e6', jam=FRUIT)).rot(3, 3).move(0, 0, .86), 'skirt')
hi_ = macaron(.40, .32, .17, .16, 32, 5)
m.add(whip(hi_, shell_and_foot(hi_.size, '#7a1c4a', '#c23a78', '#f58fba', jam=FRUIT)).rot(-3).move(0, 0, 1.18), 'waist')

# ---- the gown: long plates that run down over the tiers like glaze, each to a point
for an, L_, w in ((38, .98, .17), (92, .92, .18), (146, 1.02, .19)):
    o = np.array([(-w * .55, .06), (0, .10), (w * .55, .06), (w, -L_ * .45), (w * .55, -L_ * .78), (0, -L_), (-w * .55, -L_ * .78), (-w, -L_ * .45)])
    q = shell(o, .035, .06, .022, tone=lambda t: t.paint(t.ramp(t.z, [(-1, '#5a1238'), (-.45, '#a82a62'), (.05, '#f58fba')])).shade(.3, t.hollow, WINE), rings=4, res=3)
    q.v[:, 1] += .16 * np.sin(np.clip(-q.v[:, 2] / L_, 0, 1) * np.pi) - .02
    m.add(q.rot(-51).rot(0, 0, an).move(.24 * math.sin(math.radians(an)), -.22 * math.cos(math.radians(an)), 1.46), bones=['waist', 'skirt', 'hips'], power=3, mirror=True)

# ---- the bodice: chocolate, narrow, with a breastplate and a stone of lime
tr = fuse([tube([(0, 0, 1.22), (0, 0, 1.36), (0, 0, 1.52), (0, 0, 1.70), (0, .01, 1.82)], [(.17, .14), (.135, .115), (.20, .155), (.27, .18), (.15, .13)], 20, 4, up=(0, 1, 0)), tube([(-.42, 0, 1.70), (0, .01, 1.73), (.42, 0, 1.70)], [.095, .14, .095], 14, 3), tube([(0, .02, 1.75), (0, .0, 2.02)], [.115, .09], 12, 2)], .032, 4, 1500)
m.add(dough(tr, noir(.9, 2.1)), bones=['waist', 'body'], power=5)
br = [(-.23, .14), (-.10, .20), (0, .17), (.10, .20), (.23, .14), (.20, -.06), (0, -.34), (-.20, -.06)]
m.add(shell(br, .04, .10, .024).rot(-8).move(0, -.13, 1.68), 'body')
m.add(shell(br, .04, .07, .024, lambda t, d: seal(t, (0, -.02), .125, 'back', FRUIT, on=None)).rot(0, 0, 180).rot(8).move(0, .13, 1.68), 'body')
st, ge = gemstone(.072, None, FRUIT, WET, LITE, '#c8ff5a')
for q in (st, ge):
    m.add(q.rot(-10).move(0, -.265, 1.64), 'body')
# a high collar of two shells that stand behind the head
co = np.array([(-.02, -.10), (.10, -.12), (.27, .02), (.36, .24), (.34, .50), (.20, .34), (.05, .16)])
m.add(shell(co, .025, .05, .020, tone=lambda t: t.paint(t.ramp(t.z, [(-.1, '#7a1c4a'), (.5, PINK)])), rings=3, res=2).rot(12, 0, -28).move(.02, .15, 1.80), 'body', mirror=True)
# shoulders: a macaron each, cut in half
SA = np.array((.74, .02, .67))
ms = macaron(.235, .24, .18, .18, 24, 7)
m.add(whip(ms, shell_and_foot(ms.size, jam=FRUIT)).aim(np.array((SH[0] - .02, .0, SH[1] + .02)), SA, (0, -1, 0)), 'arm1.L', mirror=True)
s0 = np.array((SH[0] - .02, .0, SH[1] + .02)) + SA * .10
m.add(horn([s0, s0 + SA * .08, s0 + SA * .20 + (.01, .05, .07), s0 + SA * .22 + (0, .12, .24)], [.07, .06, .036, 0], (.14,)), 'arm1.L', mirror=True)

# ---- the helm, with one tall crest of cream that is blown back
HC, HS = np.array((0, -.03, 2.13)), .98
hl = helm(keel=FRUIT, beak=.03).scale(HS).move(*HC)
m.add(hl.copy(), 'head')
slits(m, 'head', hl, HC + (.064, -.19, .048), (.40, -1, .05), .050, -14, .36, colour='#d8ff6a', core='#fbffe0', socket=1.0)
hh = lambda x, y, z: tuple(HC + np.array((x, y, z)) * HS)
m.add(whip(rope([hh(0, -.10, .17), hh(0, -.03, .30), hh(0, .08, .46), hh(0, .26, .58), hh(0, .50, .56), hh(0, .66, .42)], [.05, .11, .115, .09, .05, 0], 7, .30, 380, 4), cream(2.3, 2.8, 7, '#ff9cc2', '#fffaf4', .6, '#f0659c')), bones=['head', 'curl'], power=6)
m.add(horn([hh(.10, -.08, .15), hh(.20, .02, .24), hh(.27, .18, .32), hh(.28, .38, .52)], [.040, .036, .024, 0], (.16,)), 'head', mirror=True)

# ---- arms in plate, two war fans of lime glass
knight(m, None, (0, 1.2), SH, EL, WR, H, .1, trunk=False, legs=False, suit=noir(.9, 2.1))
LIME = [('#2f5a0c', '#a8e02a'), ('#4a7a14', '#d8ff6a'), ('#244a0a', '#86c820'), ('#8a1c50', '#ff86b4')]
fg, fr_ = glass_fan(.80, 12, 168, 7, 3, LIME, .13, 3, .026, '#c8ff5a', cup=.08, inner=.13, rib=.020)
fg.v[:, 1] *= -1
fg.f = [q[::-1] for q in fg.f]
fr_.v[:, 1] *= -1
fr_.f = [q[::-1] for q in fr_.f]
for q in (fg, fr_):
    m.add(q.move(*(g + (0, 0, .08))), 'fan.L', mirror=True)
hb = icing(lathe([(0, -.05), (.07, -.045), (.10, 0), (.07, .045), (0, .05)], 18, 2), lambda t: (temper(t), t.paint(TRIM, t.soft(np.hypot(t.x, t.y) - .085, .004)))).rot(90)
m.add(hb.move(*(g + (0, 0, .13))), 'fan.L', mirror=True)
m.add(icing(tube([tuple(g + (0, 0, -.20)), tuple(g), tuple(g + (0, 0, .10))], [.030, .034, .036], 10, 2), temper), 'fan.L', mirror=True)

# ---- effects: two macarons fly
for s_, x in (('A', .55), ('B', -.55)):
    q = macaron(.24, .20, .2, .17, 24, 2)
    z, r = np.abs(q.v[:, 2]), np.hypot(q.v[:, 0], q.v[:, 1])
    q.paint(PINK, 1.).tint('#ffd3e6', smoothstep(q.v[:, 2], 0, .1)).tint(CREAM, (z < .03) * (r > .2))
    m.add(q.rot(16).move(x, -1.2, 1.7).use('fx'), 'fx_disc' + s_)
    m.add(arc(.27, .40, 20, 200, 20).rot(90).rot(16).move(x, -1.2, 1.7).paint(LITE).use('fx'), 'fx_disc' + s_)
burst(m, 'fx_burst', (0, -6.2, 1.4), 18, 1.1, .085, (FRUIT, CREAM, PINK))
m.add(ring(.85, .045, 56, 8).rot(90).move(0, -6.2, 1.4).paint(LITE, alpha=.75).use('fx'), 'fx_ring')
doily(m, 'fx_ward', (0, -1.35, 1.45), 1.4, '#ffd3e6', n=18)

# ---- moves
UP = lambda s, a=0., f=-1.: ((s * math.sin(math.radians(a)), -.12, math.cos(math.radians(a))), (s * -.12, f, 0))
B = dict(out=(.7, .25, -.6), hold=.35)
m.stance(P(m, {'hips': (0, 0, -10), 'waist': (3, 0, -4), 'body': (-6, 0, 2), 'head': (5, 0, 12)}, L=(.72, -.58, 1.34), R=(-.86, -.20, 1.98), fan_L=UP(1, 62), fan_R=UP(-1, 26), **B))
sway = [dict(bones=['skirt', 'waist', 'body'], axis='y', amp=2, cycles=1, lag=.12)]
m.clip('idle', 84, {42: P(m, {'waist': (2, 0, 0), 'hips': dict(loc=(0, 0, .03))}, L=(.70, -.62, 1.42), R=(-.88, -.20, 1.92), fan_L=UP(1, 50), fan_R=UP(-1, 34), **B)}, wave=sway, loop=True)
W = lambda z, p, lt, rt, fl, fr: P(m, {'hips': dict(rot=(p, 0, z), loc=(0, -.02 * p, .02)), 'waist': (p * .5, 0, 8), 'body': (p * .5, 0, 6)}, L=lt, R=rt, fan_L=fl, fan_R=fr, **B)


def spun(z, reach, h, p=0.):
    """A pirouette: hips turned by z, both arms held out from the turned body."""
    c, s = math.cos(math.radians(z)), math.sin(math.radians(z))
    at_ = lambda x, y: (x * c - y * s, x * s + y * c)
    l, r = at_(reach, -.25), at_(-reach, -.25)
    up = lambda q: ((q[0] * .8, q[1] * .8, .45), (-s, -c, 0))
    pose = {'hips': dict(rot=(0, 0, z), loc=(0, 0, .06)), 'body': (p, 0, 0)}
    return P(m, pose, L=(*l, h), R=(*r, h), fan_L=up(l), fan_R=up(r), out=(c * .1, .2, -1), hold=.3)


m.clip('attack', 70, fly(fly({
    10: spun(-70, .80, 1.55), 15: spun(20, 1.02, 1.62), 20: spun(130, 1.05, 1.66), 25: spun(240, 1.05, 1.66), 30: spun(345, .95, 1.64),
    34: P(m, {'hips': dict(rot=(7, 0, 366), loc=(0, -.06, .02)), 'body': (6, 0, 0), 'head': (-8, 0, 0)}, L=(.42, -1.02, 1.62), R=(-.42, -1.02, 1.66), fan_L=((.5, -.9, .3), (0, -.3, -1)), fan_R=((-.5, -.9, .3), (0, -.3, -1)), **B),
    46: P(m, {'hips': dict(rot=(5, 0, 364), loc=(0, -.05, .02)), 'body': (5, 0, 0), 'head': (-6, 0, 0)}, L=(.50, -.95, 1.55), R=(-.50, -.95, 1.62), fan_L=((.6, -.9, .4), (0, -.3, -1)), fan_R=((-.6, -.9, .4), (0, -.3, -1)), **B),
    70: {'hips': dict(rot=(0, 0, 360))}},
    'fx_discA', (27, 30, 41, 43), (.2, .2, 0), (-.40, -4.7, -.25), .35), 'fx_discB', (30, 33, 43, 45), (-.2, .2, 0), (.40, -4.7, -.35), .30),
    fx=[dict(bone='fx_discA', start=27, peak=30, hold=41, end=43), dict(bone='fx_discB', start=30, peak=33, hold=43, end=45),
        dict(bone='fx_burst', start=41, peak=51, hold=52, end=60), dict(bone='fx_ring', start=41, peak=49, hold=50, end=56)], wave=[dict(bones=['curl'], axis='x', amp=5, cycles=3)], hit=42)
shut = lambda y: P(m, {'hips': dict(loc=(0, y, -.04), rot=(4, 0, 6)), 'waist': (5, 0, 0), 'body': (6, 0, 0), 'head': (6, 0, 0)}, L=(.20, -.72 + y, 1.66), R=(-.20, -.80 + y, 1.62),
                   fan_L=((.5, -.1, 1), (0, -1, 0)), fan_R=((-.5, -.1, 1), (0, -1, 0)), **B)
m.clip('defend', 56, {9: shut(0), 21: shut(.12), 40: shut(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=40, end=48)], wave=sway, guard=(8, 42))
curt = P(m, {'hips': dict(loc=(0, 0, -.03), rot=(10, 0, 0)), 'waist': (18, 0, 0), 'body': (20, 0, 0), 'head': (16, 0, 0)}, L=(.92, .10, 1.10), R=(-.40, -.75, 1.20), fan_L=((.9, .2, .3), (0, -1, 0)), fan_R=((.4, -.3, 1), (0, -1, 0)), **B)
rise = lambda k: P(m, {'hips': dict(loc=(0, 0, .04), rot=(-3, 0, 4)), 'body': (-8, 0, 0), 'head': (-6, 0, -4)}, L=(.95, -.25, 1.98 - k), R=(-.95, -.25, 1.98 - k), fan_L=UP(1, 30), fan_R=UP(-1, 30), **B)
m.clip('summon', 62, {0: curt, 15: curt, 32: rise(0), 45: rise(.04)}, wave=sway)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=26, pitch=-5, zoom=1.22, fov=40))
